#!/usr/bin/env python3
"""Emit verified external test outcomes at synchronous Stop for Codex and Antigravity.

Scans unread host session transcripts under a per-slot lock, classifies pytest /
test-cache.sh runs without persisting raw commands, and posts verified outcomes
to ``POST /v1/harness/outcome`` (``verification_source="external_signal"``).
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import errno
import fnmatch
try:
  import fcntl
except ImportError:
  fcntl=None
import hashlib
import http.client
import inspect
import json
import math
import os
import re
import shlex
import signal
import socket
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime,timezone
from pathlib import Path
from typing import Any,Callable,Mapping
sys.path.insert(0,str(Path(__file__).resolve().parent))
from _http_auth import InsecureBearerTransportError,_http_origin,_is_loopback_host,authorization_safe_urlopen,governance_json_headers,read_limited_response
from _session_cache_io import home_session_mirror_is_valid,read_cache_generation_unlocked
from _session_lookup import _slot_filename,load_subagent_proof_csid_map
from activity_observer import _lock_timeout_s,_read_state,_truthy
from edit_hook_event import _AGY_EDIT_TOOLS
from governance_call_inject import CODEX_REWRITE_SUFFIXES,PROOF_FIELDS
from governance_tool_name import CODEX_GOVERNANCE_SERVER_ALIASES
from stop_hook_event import _AGY_GOVERNANCE_SERVERS,_AGY_ONBOARD_TOOLS,_AGY_TRANSCRIPT_TAIL_BYTES,_UUID_RE,_agy_current_turn_slice_detailed,_agy_driver_onboard_call_meta,_agy_extract_planner_gov_tool_suffix,_agy_governance_call_sent_csid,_agy_transcript_candidates,_coerce_bool_arg,_compute_agy_turn_fp_from_lines,_dir_is_safe_owned,_extract_agy_generic_dead_binding_objs,_extract_dead_binding_transport_objs,_extract_onboard_response_from_generic,_extract_onboard_response_from_generic_detailed,_extract_top_level_json_dicts,_filter_dead_binding_candidate_objs,_has_conflicting_agy_slot_ids,_is_agy_stop_hook_block,_is_proven_identity_csid_canonicalization,_match_agy_pretool_injected_csid,_open_regular_transcript_fd,_parse_onboard_json_lines,_parse_onboard_json_lines_detailed,_read_agy_full_spilled_text,_extract_agy_step_timestamp_iso,_unwrap_agy_arg_string,_unwrap_agy_system_message_strict,_unwrap_json_text_blocks,load_agy_pretool_injections
from tool_outcomes import READ_BOUND_BYTES,_read_range,_slot_hash
SCHEMA_VERSION=20

def _write_state(path:Path,state:Mapping[str,Any])->None:
  path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
  data=(json.dumps(dict(state),indent=2,sort_keys=True)+'\n').encode('utf-8')
  tmp_path=path.parent/f'.{path.name}.{os.getpid()}.{time.monotonic_ns()}.tmp'
  flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0)
  fd=os.open(str(tmp_path),flags,0o600)
  try:
    try:
      if hasattr(os,'fchmod'):
        os.fchmod(fd,0o600)
      os.write(fd,data)
    finally:
      os.close(fd)
    os.replace(str(tmp_path),str(path))
  except BaseException:
    try:
      tmp_path.unlink(missing_ok=True)
    except OSError:
      pass
    raise
CLASSIFIER_VERSION='v21-2026-12-25'
CURSOR_DIRNAME='test-outcomes'
RESOLUTION_WINDOW_S=24*3600
MAX_COMPLETED_TEST_IDS=1024
MAX_PENDING_TASKS=16
MAX_POSTS_PER_STOP=8
MAX_POST_RETRY_ATTEMPTS=5
_AGY_TEST_EDIT_TOOLS=frozenset(_AGY_EDIT_TOOLS)|{'multi_edit'}
MAX_TRACKED_TURNS=32
MAX_EXCLUDED_TURNS=64
MAX_LOGGED_POST_FAILURES=64
MAX_GAP_BIND_SCAN_BYTES=64*1024*1024
GAP_SCAN_CHUNK_BYTES=512*1024
TOTAL_HELPER_BUDGET_S=2.0
COOPERATIVE_DEADLINE_S=1.65
MAX_LOCK_WAIT_S=0.35
MIN_POST_TIMEOUT_S=0.25
MAX_OUTPUT_TAIL_CHARS=16000
MAX_COMMAND_SCAN_CHARS=32768
MAX_HEREDOC_INPUT_CHARS=524288
SPILLED_HEAD_BYTES=2048
SPILLED_TAIL_BYTES=32768
HEADER_BOUND_BYTES=1024*1024
_AFFIRMATIVE_VALUES=frozenset({'1','true','yes','on'})
_CODEX_GOVERNANCE_SERVERS=CODEX_GOVERNANCE_SERVER_ALIASES
_UNTRUSTED_ENV_KEYS=frozenset({'PATH','FPATH','CDPATH','PYTHONPATH','PYTHONHOME','PYTHONSTARTUP','PYTHONUSERBASE','PYTHONEXECUTABLE','PYTEST_PLUGINS','UV_PYTHON','UV_PROJECT_ENVIRONMENT','ZDOTDIR','LD_PRELOAD','LD_LIBRARY_PATH','DYLD_INSERT_LIBRARIES','DYLD_FRAMEWORK_PATH','DYLD_LIBRARY_PATH','BASH_ENV','ENV'})
_ANSI_ESCAPE_RE=re.compile('\\x1b\\[[0-9;]*[A-Za-z]')
_HEREDOC_DELIM_RE=re.compile('^<<(-?)[ \\t]*(?:([\'\\"])([A-Za-z0-9_.-]+)\\2|\\\\([A-Za-z0-9_.-]+)|([A-Za-z0-9_.-]+))')
_SUMMARY_ITEM='\\d+[ \\t]+(?:passed|failed|errors?|skipped|deselected|xfailed|xpassed|warnings?|rerun|subtests?[ \\t]+passed)'
_SUMMARY=re.compile(f'^[ \\t]*(?:[✅❌][ \\t]+)?(?:=+[ \\t]+)?({_SUMMARY_ITEM}(?:,[ \\t]*{_SUMMARY_ITEM})*)[ \\t]+in[ \\t]+\\d+(?:\\.\\d+)?[ \\t]*s(?:[ \\t]+\\([0-9:]+\\))?(?:[ \\t]+=+)?[ \\t]*\\r?$',re.MULTILINE)
_COUNT=re.compile('\\b(\\d+)[ \\t]+(passed|failed|errors?|skipped)\\b')
_TEST_CACHE_HIT_RE=re.compile('(?:^|\\n)\\[test-cache\\]\\s+(?:HIT\\b|cache hit\\b)',re.IGNORECASE)
_TEST_CACHE_MISS_RE=re.compile('(?:^|\\n)\\[test-cache\\]\\s+MISS\\b',re.IGNORECASE)
_NO_TESTS_RAN_RE=re.compile('\\bno\\s+tests\\s+ran\\b',re.IGNORECASE)
_PYTEST_FAILURE_EVIDENCE=re.compile('(?:^INTERNALERROR>|^ERROR\\s+collecting\\s+|^FAILED\\s+\\S+::|^ERROR\\s+\\S+::|Interrupted:\\s+\\d+\\s+errors?\\s+during\\s+collection|Fatal Python error:)',re.MULTILINE)
_TEST_PREFILTER=re.compile('(?:\\b|-[A-Za-z]*m)py\\.?test\\b|test-cache\\.sh')
_CLEAN_TARGET_RE=re.compile('^([A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\\.py(?:::[A-Za-z_][A-Za-z0-9_:]*)?)(\\[.*\\])?$')
_SAFE_DIR_ARG_RE=re.compile('^[A-Za-z0-9_./-]{1,200}$')
_TARGET_SCRUB_RE=re.compile('(?:^|[\\s=])[A-Za-z0-9_./-]*test[A-Za-z0-9_./-]*\\.py(?:::[^\\s;|&)]+)?')
_K_SELECTOR_RE=re.compile('(?:^|\\s)-k\\s+(?:\'[^\']*\'|\\"[^\\"]*\\"|\\S+)')
_WRITE_CALL=re.compile('write_text\\(|\\bopen\\([^)]*,\\s*[\'\\"][wax+]|\\.write\\(|\\.writelines\\(|\\bshutil\\.(?:copy|move)\\b')
_INDUCED=re.compile('(?:^|[\\s#;])(?:simulate\\s+(?:a\\s+)?(?:fail(?:ure)?|regression|break|error)\\b|deliberately\\b|induce[sd]?\\b|expect(?:ed|ing)?[\\s_-]*(?:to\\s+|a\\s+)?fail(?:ure|s|ing|ed)?\\b|regression\\s+this\\s+test\\b)|\\bgit\\s+stash(?:\\s+(?:push|save)\\b|\\s*$|\\s+-[A-Za-z-])|\\.bak\\b',re.IGNORECASE)
_TOKEN_LINE_RE=re.compile('^[ \\t]*(?:export[ \\t]+)?UNITARES_OPERATOR_TOKEN[ \\t]*=[ \\t]*(.*?)[ \\t]*$')
_OUTCOME_TOKEN_LINE_RE=re.compile('^[ \\t]*(?:export[ \\t]+)?UNITARES_OUTCOME_TOKEN[ \\t]*=[ \\t]*(.*?)[ \\t]*$')
_APPLY_PATCH_FILE_RE=re.compile('^\\*\\*\\*[ \\t]+(?:Add File|Update File|Move to):[ \\t]*(.+?)[ \\t]*\\r?$',re.MULTILINE)
_PATCH_PATH_TOKEN_RE=re.compile('[a-z0-9_./\\\\-]*(?:/|\\\\|\\.py\\b)[a-z0-9_./\\\\-]*')
_CODEX_HASHED_FALLBACK_SLOT_RE=re.compile('^codex-(?:thread_id|conversation_id|transcript_path)-[0-9a-f]{16}$')
_PYTEST_FAILED_NODE_RE=re.compile('^[ \\t]*(?:\\[gw\\d+\\][ \\t]+)?(?:FAILED|ERROR)(?:[ \\t]+\\[gw\\d+\\])?(?:[ \\t]+collecting)?[ \\t]+([^\\s:]+\\.py)(?:::\\S+|[ \\t]*$|[ \\t]+-)|^[ \\t]*(?:\\[gw\\d+\\][ \\t]+)?([^\\s:]+\\.py)::\\S+[ \\t]+(?:FAILED|ERROR)\\b|^[ \\t]*([^\\s:]+\\.py)[ \\t]+([.sFxXEw]+)(?:[ \\t]+\\[\\s*\\d+%\\])?[ \\t]*\\r?$',re.MULTILINE)
_ENV_KV_LINE_RE=re.compile('^(?:export[ \\t]+)?([A-Za-z_][A-Za-z0-9_]*)[ \\t]*=[ \\t]*(.*)$')
_AGY_HEADER_EXIT_CODE_RE=re.compile('^Command exited with code (-?\\d+)\\.[ \\t]*\\r?$',re.MULTILINE)
_AGY_STEP_META_PREFIX_RE=re.compile('^(?:[ \\t\\r\\n]*(?:Created At|Completed At):[ \\t]*[^\\r\\n]*(?:\\r?\\n|$))+[ \\t\\r\\n]*')
_AGY_COMPLETED_AT_RE=re.compile('^[ \\t]*Completed At:[ \\t]*(\\S+)',re.MULTILINE)
_AGY_CREATED_AT_RE=re.compile('^[ \\t]*Created At:[ \\t]*(\\S+)',re.MULTILINE)
_AGY_MSG_TS_RE=re.compile('\\[Message\\]\\s+timestamp=(\\S+)')
_AGY_BG_TASK_RE=re.compile('^[ \\t]*Tool is running as a background task with task id:[ \\t]*([^\\s\\"\'<>]+)')
_AGY_TRUNCATION_SPILL_RE=re.compile('^\\s*The tool\'s output was truncated(?: due to being too long)?\\.(?:[ \\t]+|\\r?\\n[ \\t]*)You can find the full output in a file at file://(/[^\\s\\"\'<>]+)')
_AGY_AUTH_TASK_DONE_RE=re.compile('^\\[Message\\](?:\\s+timestamp=\\S+)?\\s+sender=(\\S+)(?:\\s+priority=\\S+)?\\s+content=Task id "([^"]+)" finished with result:(?:\\r?\\n|$)')
_ENV_ASSIGN_TOKEN_RE=re.compile('^([A-Za-z_][A-Za-z0-9_]*)(\\+?)=(.*)$',re.DOTALL)
_PYTHON_BIN_RE=re.compile('^python(?:\\d+(?:\\.\\d+)*)?$')
_PY_TOKEN_SPLIT_RE=re.compile('[\\s\'\\"`()\\[\\]{},;:=<>|&]+')
_SHORT_BOOL_CLUSTER_RE=re.compile('^-[qvsxl]+$')
_SHORT_REPORT_CLUSTER_RE=re.compile('^-r[A-Za-z]+$')
_SHORT_XDIST_CLUSTER_RE=re.compile('^-n(?:\\d+|auto)$')
_PYTEST_BOOL_FLAGS=frozenset({'-q','-qq','-v','-vv','-vvv','-s','-x','-l','--quiet','--verbose','--exitfirst','--showlocals','--lf','--last-failed','--ff','--failed-first','--nf','--new-first','--sw','--stepwise','--stepwise-skip','--strict-markers','--strict-config','--strict','--no-cov','--no-header','--no-summary','--pdb','--trace','--cache-clear','--runxfail','--disable-warnings','--doctest-modules','--cov-branch','--cov-append','--no-cov-on-fail','--no-fold-skipped','--setup-show','--forked','--quick','--full','--fresh'})
_KNOWN_VALUE_PYTEST_FLAGS=frozenset({'-k','-m','-c','-o','--override-ini','-p','-r','-W','-n','--rootdir','--confcutdir','--basetemp','--cov','--cov-config','--cov-report','--cov-fail-under','--junitxml','--junit-xml','--log-file','--log-level','--log-format','--log-cli-level','--deselect','--ignore','--ignore-glob','--tb','--maxfail','--dist','--durations','--durations-min','--import-mode','--capture','--color','--code-highlight','--verbosity','--asyncio-mode','--timeout','--timeout-method','--reruns','--numprocesses'})
_SELECTION_VALUE_FLAGS=frozenset({'-k','-m','-c','-o','-p','-W','-n','--numprocesses','--dist','--override-ini','--import-mode','--rootdir','--confcutdir','--basetemp','--cov','--cov-config','--cov-fail-under','--asyncio-mode','--deselect','--ignore','--ignore-glob','--maxfail','--timeout','--timeout-method','--reruns'})
_SELECTION_BOOL_FLAGS=frozenset({'-x','--exitfirst','--lf','--last-failed','--ff','--failed-first','--nf','--new-first','--sw','--stepwise','--stepwise-skip','--strict-markers','--strict-config','--strict','--doctest-modules','--forked','--runxfail','--quick','--full','--fresh'})
_COLLECTION_FILTER_VALUE_FLAGS=frozenset({'-k','-m','--deselect','--ignore','--ignore-glob','-c','--rootdir','--confcutdir'})
_COLLECTION_FILTER_BOOL_FLAGS=frozenset({'--lf','--last-failed','--sw','--stepwise','--stepwise-skip','--quick'})
_FILE_SUBSET_VALUE_FLAGS=frozenset({'-k','-m','--deselect'})
_FILE_SUBSET_BOOL_FLAGS=frozenset({'--lf','--last-failed','--sw','--stepwise','--stepwise-skip'})
_COLLECTION_INI_KEYS=frozenset({'addopts','testpaths','norecursedirs','python_files','python_functions','python_classes'})
_PKG_RUN_BOOL_FLAGS=frozenset({'-q','--quiet','-v','--verbose','--frozen','--locked','--no-sync','--isolated','--no-project','--no-dev','--only-dev','--all-extras','--all-groups','--no-default-groups','--offline','--no-cache'})
_PKG_RUN_VALUE_FLAGS=frozenset({'--python','-p','--group','--extra','--package'})
_PYTEST_OUTPUT_PATH_FLAGS=frozenset({'--junitxml','--junit-xml','--log-file','--basetemp','--cov-report','-o','--override-ini'})
_PYTEST_OUTPUT_INI_KEYS=frozenset({'log_file','cache_dir','basetemp','junit_xml','junitxml','result_log'})
_PYTEST_READONLY_INI_KEYS=frozenset({'asyncio_default_fixture_loop_scope','asyncio_mode','consider_namespace_packages','console_output_style','doctest_encoding','doctest_optionflags','empty_parameter_set_mark','faulthandler_timeout','filterwarnings','junit_duration_report','junit_family','junit_log_passing_tests','junit_logging','junit_suite_name','log_auto_indent','log_cli','log_cli_date_format','log_cli_format','log_cli_level','log_date_format','log_file_date_format','log_file_format','log_file_level','log_file_mode','log_format','log_level','markers','minversion','norecursedirs','python_classes','python_files','python_functions','pythonpath','required_plugins','testpaths','tmp_path_retention_count','tmp_path_retention_policy','truncation_limit_chars','truncation_limit_lines','usefixtures','verbosity_assertions','verbosity_test_cases','xfail_strict'})
_SAFE_SET_O_OPTIONS=frozenset({'pipefail','errexit','nounset','xtrace'})

def _is_safe_shell_set_args(rest:list[str])->bool:
  if not rest:
    return False
  idx=0
  n=len(rest)
  while idx<n:
    tok=rest[idx]
    if not tok.startswith('-') or tok in {'-','--'} or tok.startswith('--'):
      return False
    cluster=tok[1:]
    for(pos,ch) in enumerate(cluster):
      if ch in {'e','u','x'}:
        continue
      if ch=='o' and pos==len(cluster)-1:
        if idx+1>=n or rest[idx+1] not in _SAFE_SET_O_OPTIONS:
          return False
        idx+=1
        break
      return False
    idx+=1
  return True

def _is_untrusted_env_key(name:str)->bool:
  upper=name.upper()
  return upper in _UNTRUSTED_ENV_KEYS or upper=='VIRTUAL_ENV' or upper.startswith(('UV_','POETRY_','PIPENV_','PDM_','HATCH_'))
_NON_EXECUTING_PYTEST_FLAGS=frozenset({'--collect-only','--co','--version','-V','--help','-h','--fixtures','--fixtures-per-test','--markers','--setup-plan','--setup-only'})

class _HelperBudgetTimeout(BaseException):
  """BaseException raised by ITIMER_REAL so broad `except Exception` blocks never swallow it."""

def _disarm_itimer()->None:
  if hasattr(signal,'ITIMER_REAL') and hasattr(signal,'setitimer'):
    try:
      signal.setitimer(signal.ITIMER_REAL,0.0)
    except OSError:
      pass

@contextmanager
def _pause_itimer():
  rem=0.0
  has_it=hasattr(signal,'ITIMER_REAL') and hasattr(signal,'getitimer') and hasattr(signal,'setitimer')
  if has_it:
    try:
      rem=float(signal.getitimer(signal.ITIMER_REAL)[0])
      if rem>0.0:
        signal.setitimer(signal.ITIMER_REAL,0.0)
    except OSError:
      rem=0.0
  try:
    yield
  finally:
    if has_it and rem>0.0:
      try:
        signal.setitimer(signal.ITIMER_REAL,max(0.005,rem))
      except OSError:
        pass

def _explicit_opt_in(raw:str|None)->bool:
  return(raw or '').strip().lower() in _AFFIRMATIVE_VALUES

def _server_is_loopback(server_url:str)->bool:
  origin=_http_origin(server_url)
  if origin is None:
    return False
  (_scheme,host,_port)=origin
  return _is_loopback_host(host)

def enabled(host:str)->bool:
  if os.environ.get('UNITARES_CHECKINS','on').strip().lower()=='off':
    return False
  if not _truthy(os.environ.get('UNITARES_TEST_OUTCOMES'),default=True):
    return False
  return host in {'codex','agy'}

def _analysis_dir(home:Path)->Path:
  configured=os.environ.get('UNITARES_ANALYSIS_DIR')
  if configured:
    return Path(configured).expanduser().resolve()
  return home/'.unitares'/'analysis'

def cursor_path(home:Path,slot:str,host:str)->Path:
  configured=os.environ.get('UNITARES_TEST_OUTCOMES_DIR')
  root=Path(configured).expanduser().resolve() if configured else home/'.unitares'/CURSOR_DIRNAME
  return root/f"cursor-{_slot_hash(f'{host}:{slot}')}.json"

def _effective_cursor_slot(payload:Mapping[str,Any]|None,slot:str,host:str)->str|None:
  if host=='agy':
    if not isinstance(payload,Mapping):
      return None
    return _resolve_agy_raw_session_id_for_slot(payload,slot)
  return slot

def _trusted_codex_session_roots(home:Path|None=None)->tuple[Path,...]:
  roots:list[Path]=[]
  uid=os.geteuid()
  def _append_resolved_subroots(base_dir:Path)->None:
    for sub_name in('sessions','archived_sessions'):
      cand_sub=base_dir/sub_name
      try:
        if os.path.islink(cand_sub) and os.lstat(cand_sub).st_uid!=uid:
          continue
        roots.append(cand_sub.resolve())
      except OSError:
        continue
  resolved_home=(home or Path.home()).expanduser()
  try:
    dot_codex=resolved_home.resolve()/'.codex'
    if not os.path.islink(dot_codex) or os.lstat(dot_codex).st_uid==uid:
      _append_resolved_subroots(dot_codex.resolve())
  except OSError:
    pass
  raw_codex_home=(os.environ.get('CODEX_HOME') or '').strip()
  if raw_codex_home:
    try:
      raw_env_path=Path(raw_codex_home).expanduser()
      if not os.path.islink(raw_env_path) or os.lstat(raw_env_path).st_uid==uid:
        _append_resolved_subroots(raw_env_path.resolve())
    except OSError:
      pass
  return tuple(roots)

def _open_trusted_codex_jsonl_fd(path:Any,*,home:Path|None=None)->int|None:
  if not isinstance(path,str) or not path.startswith('/') or(not path.endswith('.jsonl')) or('..' in Path(path).parts):
    return None
  try:
    real_tp=Path(os.path.realpath(path))
  except OSError:
    return None
  matched_root:Path|None=None
  for cand_root in _trusted_codex_session_roots(home):
    if cand_root in real_tp.parents:
      matched_root=cand_root
      break
  if matched_root is None:
    return None
  cur_dir=real_tp.parent
  while True:
    if not _dir_is_safe_owned(cur_dir):
      return None
    if cur_dir==matched_root:
      break
    if cur_dir.parent==cur_dir:
      return None
    cur_dir=cur_dir.parent
  if not _dir_is_safe_owned(matched_root.parent):
    return None
  return _open_regular_transcript_fd(str(real_tp),check_write_bits=True)

def _normalize_host_cwd(raw_cwd:Any)->tuple[str|None,bool]:
  if raw_cwd is None or(isinstance(raw_cwd,str) and(not raw_cwd.strip())):
    return(None,False)
  if not isinstance(raw_cwd,str):
    return(None,True)
  val=raw_cwd.strip()
  if val.startswith('file://'):
    parts=urllib.parse.urlsplit(val)
    if parts.scheme=='file' and parts.netloc in {'','localhost'} and(not parts.query) and(not parts.fragment):
      decoded=urllib.parse.unquote(parts.path)
      if decoded.startswith('/') and '\x00' not in decoded:
        return(os.path.normpath(decoded),False)
    return(None,True)
  if val.startswith('/') and '\x00' not in val:
    return(os.path.normpath(val),False)
  return(None,True)

def _parse_entry_timestamp(raw:Any)->float|None:
  if isinstance(raw,(int,float)) and(not isinstance(raw,bool)):
    val=float(raw)
    if not math.isfinite(val):
      return None
    return val/1000.0 if val>1000000000000.0 else val
  if isinstance(raw,str) and raw.strip():
    text=raw.strip()
    try:
      fval=float(text)
    except ValueError:
      fval=None
    if fval is not None and math.isfinite(fval):
      return fval/1000.0 if fval>1000000000000.0 else fval
    if text.endswith('Z'):
      text=text[:-1]+'+00:00'
    try:
      dt=datetime.fromisoformat(text)
      if dt.tzinfo is None:
        dt=dt.replace(tzinfo=timezone.utc)
      return dt.timestamp()
    except ValueError:
      return None
  return None

def _extract_agy_header_pattern_timestamp(content:str,pattern:re.Pattern[str])->float|None:
  if not content:
    return None
  header_only=content.partition('\n\nCommand output:\n')[0]
  prefix_match=_AGY_STEP_META_PREFIX_RE.match(header_only)
  if prefix_match is None:
    return None
  match=pattern.search(prefix_match.group(0))
  if match:
    return _parse_entry_timestamp(match.group(1).rstrip('.,;)'))
  return None

def _extract_agy_step_start_and_end_ts(entry:Mapping[str,Any],content:str)->tuple[float|None,float|None]:
  created_ts=_parse_entry_timestamp(entry.get('created_at')) or _extract_agy_header_pattern_timestamp(content,_AGY_CREATED_AT_RE)
  completed_ts=_parse_entry_timestamp(entry.get('completed_at') or entry.get('timestamp')) or _extract_agy_header_pattern_timestamp(content,_AGY_COMPLETED_AT_RE)
  end_ts=completed_ts if completed_ts is not None else created_ts
  return(created_ts,end_ts)

def _extract_agy_sysmsg_timestamp(content:str)->float|None:
  if not content:
    return None
  inner=_unwrap_agy_system_message_strict(content)
  if inner is None:
    return None
  stripped=inner.lstrip()
  if not stripped.startswith('[Message]'):
    return None
  first_line=stripped.split('\n',1)[0][:256]
  match=_AGY_MSG_TS_RE.match(first_line)
  if match:
    return _parse_entry_timestamp(match.group(1).rstrip('.,;)'))
  return None

def _read_private_file_text(path:Path,*,max_bytes:int=65536)->str:
  flags=os.O_RDONLY|os.O_NONBLOCK|getattr(os,'O_NOFOLLOW',0)
  try:
    fd=os.open(str(path),flags)
  except(OSError,ValueError):
    return ''
  try:
    st=os.fstat(fd)
    if not stat.S_ISREG(st.st_mode):
      return ''
    if hasattr(os,'geteuid') and st.st_uid!=os.geteuid():
      return ''
    if os.name!='nt' and st.st_mode&63!=0:
      return ''
    raw=os.read(fd,max_bytes)
  except OSError:
    return ''
  finally:
    try:
      os.close(fd)
    except OSError:
      pass
  return raw.decode('utf-8',errors='replace')

def _slot_home_binding_metadata(*,home:Path,slot:str,agent_uuid:str,client_session_id:str,expected_raw_session_id:str='',host:str='')->tuple[bool,float|None,str,int]:
  if not slot or not agent_uuid or(not client_session_id):
    return(False,None,'',0)
  home_cand=home/'.unitares'/_slot_filename(slot)
  if not home_session_mirror_is_valid(home_cand):
    return(False,None,'',0)
  cache_gen=read_cache_generation_unlocked(home_cand)
  raw=_read_private_file_text(home_cand)
  if not raw:
    return(False,None,'',cache_gen)
  try:
    data=json.loads(raw)
  except ValueError:
    return(False,None,'',cache_gen)
  if not isinstance(data,dict):
    return(False,None,'',cache_gen)
  data_slot=str(data.get('slot') or '').strip()
  if not data_slot or(data_slot!=slot and _slot_filename(data_slot)!=_slot_filename(slot)) or data.get('schema_version')!=2 or(data.get('prior_process') is True):
    return(False,None,'',cache_gen)
  cached_hsid=str(data.get('host_session_id') or '').strip()
  if cached_hsid:
    if expected_raw_session_id and cached_hsid!=expected_raw_session_id:
      return(False,None,'',cache_gen)
  elif expected_raw_session_id:
    if data_slot!=expected_raw_session_id or(('_' in data_slot or len(data_slot)>=64) and not _CODEX_HASHED_FALLBACK_SLOT_RE.fullmatch(data_slot)):
      return(False,None,'',cache_gen)
  if str(data.get('uuid') or '')!=agent_uuid or str(data.get('client_session_id') or '')!=client_session_id:
    return(False,None,'',cache_gen)
  raw_bound_at=data.get('bound_at')
  bind_tag=str(raw_bound_at).strip() if isinstance(raw_bound_at,(str,int,float)) and(not isinstance(raw_bound_at,bool)) else ''
  if 'bound_at' in data and raw_bound_at not in(None,''):
    parsed_bind=_parse_entry_timestamp(raw_bound_at)
    if parsed_bind is None:
      return(False,None,'',cache_gen)
    return(True,parsed_bind,bind_tag,cache_gen)
  return(True,None,bind_tag,cache_gen)

def _slot_home_refusal_cutoff(home:Path,slot:str)->tuple[float|None,bool]:
  home_cand=home/'.unitares'/_slot_filename(slot)
  raw=_read_private_file_text(home_cand)
  if not raw:
    return(None,False)
  try:
    data=json.loads(raw)
  except ValueError:
    return(None,False)
  if not isinstance(data,dict):
    return(None,False)
  is_auto=str(data.get('onboard_origin') or '').strip() in {'harness_backstop','orchestrated_resume'}
  raw_ts=data.get('bound_at') or data.get('cache_bound_at')
  cutoff=_parse_entry_timestamp(raw_ts) if raw_ts not in(None,'') else None
  return(cutoff,is_auto)

def _is_unrestored_backstop_binding(home:Path,slot:str)->bool:
  home_cand=home/'.unitares'/_slot_filename(slot)
  raw=_read_private_file_text(home_cand)
  if not raw:
    return False
  try:
    data=json.loads(raw)
  except ValueError:
    return False
  return isinstance(data,dict) and str(data.get('onboard_origin') or '')=='harness_backstop' and(data.get('bound_at') in(None,''))

def _parse_single_token_value(raw_val:str)->tuple[str,bool]:
  val=raw_val.strip()
  if not val:
    return('',True)
  if val[0] in("'",'"'):
    quote=val[0]
    chars:list[str]=[]
    idx=1
    closed=False
    while idx<len(val):
      ch=val[idx]
      if quote=='"' and ch=='\\' and(idx+1<len(val)) and(val[idx+1] in('"','\\')):
        chars.append(val[idx+1])
        idx+=2
        continue
      if ch==quote:
        closed=True
        idx+=1
        break
      chars.append(ch)
      idx+=1
    if not closed:
      return('',True)
    trailing=val[idx:].strip()
    if trailing and(not trailing.startswith('#')):
      return('',True)
    return(''.join(chars),True)
  for(c_idx,c_ch) in enumerate(val):
    if c_ch=='#' and(c_idx==0 or val[c_idx-1].isspace()):
      val=val[:c_idx]
      break
  return(val.strip(),True)

def _parse_token_from_env_text_detailed(text:str,*,allow_bare:bool=False)->tuple[str,bool]:
  for pat in(_OUTCOME_TOKEN_LINE_RE,_TOKEN_LINE_RE):
    for line in text.splitlines():
      stripped=line.strip()
      if not stripped or stripped.startswith('#'):
        continue
      match=pat.match(line)
      if match:
        return _parse_single_token_value(match.group(1))
  if allow_bare:
    lines=[ln.strip() for ln in text.splitlines() if ln.strip() and(not ln.strip().startswith('#'))]
    if len(lines)==1:
      candidate=lines[0]
      kv=_ENV_KV_LINE_RE.match(candidate)
      if kv is None or(not candidate.lstrip().startswith('export ') and kv.group(2) in {'','='}):
        return(candidate,True)
  return('',False)

def _parse_token_from_env_text(text:str,*,allow_bare:bool=False)->str:
  return _parse_token_from_env_text_detailed(text,allow_bare=allow_bare)[0]

def resolve_operator_token(home:Path|None=None)->str:
  """Resolve UNITARES_OUTCOME_TOKEN or UNITARES_OPERATOR_TOKEN fail-closed without cross-source fallback."""
  if 'UNITARES_OUTCOME_TOKEN' in os.environ:
    return(os.environ.get('UNITARES_OUTCOME_TOKEN') or '').strip()
  if 'UNITARES_OUTCOME_TOKEN_FILE' in os.environ:
    out_tok_file=(os.environ.get('UNITARES_OUTCOME_TOKEN_FILE') or '').strip()
    if not out_tok_file:
      return ''
    text=_read_private_file_text(Path(out_tok_file).expanduser())
    return _parse_token_from_env_text(text,allow_bare=True)
  if 'UNITARES_OPERATOR_TOKEN' in os.environ:
    return(os.environ.get('UNITARES_OPERATOR_TOKEN') or '').strip()
  if 'UNITARES_OPERATOR_TOKEN_FILE' in os.environ:
    token_file=(os.environ.get('UNITARES_OPERATOR_TOKEN_FILE') or '').strip()
    if not token_file:
      return ''
    text=_read_private_file_text(Path(token_file).expanduser())
    return _parse_token_from_env_text(text,allow_bare=True)
  if 'UNITARES_SECRETS_ENV' in os.environ:
    secrets_env=(os.environ.get('UNITARES_SECRETS_ENV') or '').strip()
    if not secrets_env:
      return ''
    text=_read_private_file_text(Path(secrets_env).expanduser())
    return _parse_token_from_env_text(text,allow_bare=False)
  if 'UNITARES_SECRETS_FILE' in os.environ:
    secrets_file=(os.environ.get('UNITARES_SECRETS_FILE') or '').strip()
    if not secrets_file:
      return ''
    text=_read_private_file_text(Path(secrets_file).expanduser())
    return _parse_token_from_env_text(text,allow_bare=False)
  resolved_home=home or Path.home()
  xdg_root_raw=(os.environ.get('XDG_CONFIG_HOME') or '').strip()
  default_cfg=resolved_home/'.config'
  xdg_root=Path(xdg_root_raw).expanduser() if xdg_root_raw else default_cfg
  cand_paths:list[Path]=[]
  for p_cand in(xdg_root/'unitares'/'secrets.env',xdg_root/'cirwel'/'secrets.env',default_cfg/'unitares'/'secrets.env',default_cfg/'cirwel'/'secrets.env',resolved_home/'.unitares'/'secrets.env'):
    if p_cand not in cand_paths:
      cand_paths.append(p_cand)
  for candidate in cand_paths:
    text=_read_private_file_text(candidate)
    if not text:
      continue
    (parsed,matched_key)=_parse_token_from_env_text_detailed(text,allow_bare=False)
    if matched_key or parsed:
      return parsed
  return ''

def _extract_py_paths_linear(text:str)->list[str]:
  bounded=text[:MAX_COMMAND_SCAN_CHARS]
  found:list[str]=[]
  for raw_tok in _PY_TOKEN_SPLIT_RE.split(bounded):
    tok=raw_tok.rstrip('.')
    if 4<=len(tok)<=240 and tok.endswith('.py') and all((ch.isalnum() or ch in '_./-' for ch in tok)):
      found.append(tok)
  return found

def _scan_line_for_unquoted_heredoc(line:str,*,in_single:bool=False,in_double:bool=False)->tuple[tuple[int,str,bool,bool]|None,bool,bool,bool]:
  found:tuple[int,str,bool,bool]|None=None
  malformed=False
  idx=0
  n=len(line)
  while idx<n:
    ch=line[idx]
    if in_single:
      if ch=="'":
        in_single=False
      idx+=1
      continue
    if in_double:
      if ch=='\\' and idx+1<n:
        idx+=2
        continue
      if ch=='"':
        in_double=False
      idx+=1
      continue
    if ch=='\\' and idx+1<n:
      idx+=2
      continue
    if ch=="'":
      in_single=True
      idx+=1
      continue
    if ch=='"':
      in_double=True
      idx+=1
      continue
    if ch=='$' and idx+1<n and(line[idx+1] in("'",'"')):
      malformed=True
      break
    if ch=='#' and(idx==0 or line[idx-1] in ' \t\r;()|&'):
      break
    if ch=='<' and idx+1<n and(line[idx+1]=='<'):
      if idx+2<n and line[idx+2]=='<':
        idx+=3
        continue
      prefix_before=line[:idx]
      if prefix_before.count('((')>prefix_before.count('))'):
        idx+=2
        continue
      match=_HEREDOC_DELIM_RE.match(line[idx:])
      if match:
        if found is None:
          is_dash=bool(match.group(1))
          q_delim=match.group(3) or match.group(4)
          delim_quoted=q_delim is not None
          delimiter=q_delim if q_delim is not None else match.group(5) or ''
          found=(idx,delimiter,is_dash,delim_quoted)
        else:
          malformed=True
        idx+=match.end()
        continue
      malformed=True
      idx+=2
      continue
    idx+=1
  return(found,in_single,in_double,malformed)

def _find_unquoted_heredoc(line:str)->tuple[int,str]|None:
  (found,_s,_d,_m)=_scan_line_for_unquoted_heredoc(line)
  if found is None:
    return None
  return(found[0],found[1])

def _strip_heredocs(command:str)->tuple[str,list[tuple[str,str]],bool]:
  oversized=len(command)>MAX_HEREDOC_INPUT_CHARS
  bounded=command[:MAX_HEREDOC_INPUT_CHARS]
  lines=bounded.split('\n')
  kept:list[str]=[]
  bodies:list[tuple[str,str]]=[]
  in_single=False
  in_double=False
  idx=0
  while idx<len(lines):
    line=lines[idx]
    kept.append(line)
    (found,in_single,in_double,malformed_hd)=_scan_line_for_unquoted_heredoc(line,in_single=in_single,in_double=in_double)
    if malformed_hd:
      oversized=True
    if found is not None:
      if in_single or in_double:
        oversized=True
      (h_start,delimiter,is_dash,delim_quoted)=found
      prefix=line[:h_start]
      body:list[str]=[]
      body_chars=0
      idx+=1
      closed=False
      while idx<len(lines):
        cand_line=lines[idx].rstrip('\r')
        exact_close=cand_line.lstrip('\t')==delimiter if is_dash else cand_line==delimiter
        if exact_close:
          closed=True
          break
        if cand_line.strip()==delimiter:
          oversized=True
        if not delim_quoted and('$(' in cand_line or '`' in cand_line):
          oversized=True
        if body_chars<MAX_COMMAND_SCAN_CHARS:
          chunk=lines[idx][:MAX_COMMAND_SCAN_CHARS-body_chars]
          body.append(chunk)
          body_chars+=len(chunk)+1
        else:
          oversized=True
        idx+=1
      if not closed:
        oversized=True
      bodies.append((prefix,'\n'.join(body)))
    idx+=1
  if in_single or in_double:
    oversized=True
  joined_kept='\n'.join(kept)
  if len(joined_kept)>MAX_COMMAND_SCAN_CHARS:
    oversized=True
  return(joined_kept[:MAX_COMMAND_SCAN_CHARS],bodies,oversized)

def _split_shell_clauses_with_redirects(text:str,*,clause_io_out:list[tuple[list[str],list[int]]]|None=None)->tuple[list[list[str]],set[str],list[str],bool,bool]:
  clauses:list[list[str]]=[]
  operators:set[str]=set()
  pending_seq_ops:set[str]=set()
  output_redirects:list[str]=[]
  current_redirects:list[str]=[]
  current_hdocs:list[int]=[]
  heredoc_ord=0
  has_cmd_subst=False
  has_var_expansion=False
  current_clause:list[str]=[]
  buf:list[str]=[]
  token_started=False
  token_had_quote=False
  clause_had_redirect=False
  in_single=False
  in_double=False
  idx=0
  length=min(len(text),MAX_COMMAND_SCAN_CHARS)
  def flush_token()->None:
    nonlocal buf,token_started,token_had_quote
    if token_started:
      current_clause.append(''.join(buf))
      buf=[]
      token_started=False
      token_had_quote=False
  def flush_clause()->None:
    nonlocal current_clause,clause_had_redirect,current_redirects,current_hdocs
    flush_token()
    if current_clause or clause_had_redirect:
      if clauses and pending_seq_ops:
        operators.update(pending_seq_ops)
      pending_seq_ops.clear()
      clauses.append(current_clause if current_clause else['__redir_only__'])
      if clause_io_out is not None:
        clause_io_out.append((list(current_redirects),list(current_hdocs)))
      current_clause=[]
      current_redirects=[]
      current_hdocs=[]
      clause_had_redirect=False
  def read_redirect_word(pos:int)->tuple[str,int]:
    nonlocal has_cmd_subst,has_var_expansion
    while pos<length and text[pos] in ' \t\r':
      pos+=1
    rbuf:list[str]=[]
    r_single=False
    r_double=False
    while pos<length:
      rc=text[pos]
      if r_single:
        if rc=="'":
          r_single=False
        else:
          rbuf.append(rc)
        pos+=1
        continue
      if r_double:
        if rc=='\\' and pos+1<length and(text[pos+1] in {'"','\\','$','`'}):
          rbuf.append(text[pos+1])
          pos+=2
          continue
        if rc=='"':
          r_double=False
        else:
          if rc=='`':
            has_cmd_subst=True
          elif rc=='$' and pos+1<length:
            if text[pos+1]=='(':
              has_cmd_subst=True
            elif not text[pos+1].isspace() and text[pos+1]!='"':
              has_var_expansion=True
          rbuf.append(rc)
        pos+=1
        continue
      if rc=='\\' and pos+1<length:
        if text[pos+1]!='\n':
          rbuf.append(text[pos+1])
        pos+=2
        continue
      if rc=="'":
        r_single=True
        pos+=1
        continue
      if rc=='"':
        r_double=True
        pos+=1
        continue
      if rc in ' \t\r\n;()|&<>':
        break
      if rc=='`':
        has_cmd_subst=True
      elif rc=='$' and pos+1<length:
        if text[pos+1] in('(',"'",'"'):
          has_cmd_subst=True
        elif not text[pos+1].isspace():
          has_var_expansion=True
      rbuf.append(rc)
      pos+=1
    if r_single or r_double:
      has_cmd_subst=True
    return(''.join(rbuf),pos)
  while idx<length:
    ch=text[idx]
    if in_single:
      if ch=="'":
        in_single=False
      else:
        buf.append(ch)
      idx+=1
      continue
    if in_double:
      if ch=='\\' and idx+1<length and(text[idx+1] in {'"','\\','$','`'}):
        buf.append(text[idx+1])
        idx+=2
        continue
      if ch=='"':
        in_double=False
      else:
        if ch=='`':
          has_cmd_subst=True
        elif ch=='$' and idx+1<length:
          if text[idx+1]=='(':
            has_cmd_subst=True
          elif not text[idx+1].isspace() and text[idx+1]!='"':
            has_var_expansion=True
        buf.append(ch)
      idx+=1
      continue
    if ch=='\\' and idx+1<length:
      if text[idx+1]!='\n':
        buf.append(text[idx+1])
        token_started=True
      idx+=2
      continue
    if ch=="'":
      in_single=True
      token_started=True
      token_had_quote=True
      idx+=1
      continue
    if ch=='"':
      in_double=True
      token_started=True
      token_had_quote=True
      idx+=1
      continue
    if ch=='#' and(not token_started):
      nl=text.find('\n',idx)
      if nl<0:
        break
      flush_clause()
      if clauses:
        pending_seq_ops.add('\n')
      idx=nl+1
      continue
    if ch=='`':
      has_cmd_subst=True
    elif ch=='$' and idx+1<length:
      if text[idx+1] in('(',"'",'"'):
        has_cmd_subst=True
      elif not text[idx+1].isspace():
        has_var_expansion=True
    if ch in ' \t\r':
      flush_token()
      idx+=1
      continue
    if ch in '\n;()':
      flush_clause()
      if ch in ';\n':
        if clauses:
          pending_seq_ops.add(ch)
      else:
        operators.add('(')
      idx+=1
      continue
    if ch in '<>':
      prefix_str=''.join(buf)
      has_amp_prefix=not token_had_quote and prefix_str=='&' and(ch=='>')
      is_fd_or_amp=not token_had_quote and(not token_started or prefix_str.isdigit() or has_amp_prefix)
      if is_fd_or_amp:
        buf=[]
        token_started=False
        token_had_quote=False
      else:
        flush_token()
      rem=text[idx:length]
      if rem.startswith(('<<<','<<-')):
        (op_str,op_len)=(rem[:3],3)
      elif rem[:2] in {'<<','>>','<&','>&','<>','>|'}:
        (op_str,op_len)=(rem[:2],2)
      else:
        (op_str,op_len)=(ch,1)
      idx+=op_len
      clause_had_redirect=True
      (target_word,idx)=read_redirect_word(idx)
      is_dup_fd=op_str=='>&' and(target_word=='-' or target_word.isdigit())
      if op_str in {'<<','<<-'}:
        current_hdocs.append(heredoc_ord)
        heredoc_ord+=1
      elif(op_str in {'>','>>','>|','<>'} or has_amp_prefix or(op_str=='>&' and(not is_dup_fd))) and target_word:
        output_redirects.append(target_word)
        current_redirects.append(target_word)
      continue
    if ch in '|&':
      next_ch=text[idx+1] if idx+1<length else ''
      if ch=='&' and next_ch=='>' and(not token_started):
        buf.append(ch)
        token_started=True
        idx+=1
        continue
      flush_clause()
      if idx+1<length and text[idx+1]==ch:
        operators.add(ch*2)
        idx+=2
      else:
        operators.add(ch)
        idx+=1
      continue
    buf.append(ch)
    token_started=True
    idx+=1
  if in_single or in_double:
    has_cmd_subst=True
  flush_clause()
  return(clauses,operators,output_redirects,has_cmd_subst,has_var_expansion)

def _split_shell_clauses(text:str)->tuple[list[list[str]],set[str]]:
  (clauses,operators,_redirs,_cs,_ve)=_split_shell_clauses_with_redirects(text)
  return(clauses,operators)

def _looks_like_test_path(path:str)->bool:
  cleaned=path.strip().strip('\'"')
  if not cleaned.endswith('.py') or cleaned.startswith('/dev/'):
    return False
  base=cleaned.rsplit('/',1)[-1].lower()
  return base.startswith('test_') or base.endswith('_test.py') or base=='conftest.py' or('/tests/' in cleaned) or cleaned.startswith('tests/')

def _edited_test_token(raw_path:Any,base_cwd:str|None)->str|None:
  if not isinstance(raw_path,str):
    return None
  cleaned=raw_path.strip().strip('\'"').replace('\\','/')
  while cleaned.startswith('./'):
    cleaned=cleaned[2:]
  if not cleaned or not _looks_like_test_path(cleaned):
    return None
  full_p=os.path.normpath(cleaned) if cleaned.startswith('/') else(os.path.normpath(f'{base_cwd}/{cleaned}') if base_cwd else os.path.normpath(cleaned))
  f_sha=hashlib.sha256(full_p.encode('utf-8')).hexdigest()[:24]
  ancs:list[str]=[hashlib.sha256(os.path.basename(full_p).encode('utf-8')).hexdigest()[:12]]
  cur_d=os.path.dirname(full_p)
  for _ in range(16):
    if not cur_d or cur_d=='/':
      break
    d_sha=hashlib.sha256(cur_d.encode('utf-8')).hexdigest()[:12]
    if d_sha not in ancs:
      ancs.append(d_sha)
    nxt_d=os.path.dirname(cur_d)
    if nxt_d==cur_d:
      break
    cur_d=nxt_d
  return f"{f_sha}:{','.join(ancs)}"

def _extract_apply_patch_test_tokens(raw_args:Any,base_cwd:str|None)->list[str]:
  patch_txt=''
  if isinstance(raw_args,str):
    s_arg=raw_args.strip()
    if s_arg.startswith('{'):
      try:
        dec_arg=json.loads(s_arg)
      except ValueError:
        dec_arg=None
      if isinstance(dec_arg,Mapping):
        patch_txt=str(dec_arg.get('command') or dec_arg.get('patch') or dec_arg.get('input') or '')
      else:
        patch_txt=raw_args
    else:
      patch_txt=raw_args
  elif isinstance(raw_args,Mapping):
    patch_txt=str(raw_args.get('command') or raw_args.get('patch') or raw_args.get('input') or '')
  if not patch_txt or '*** ' not in patch_txt:
    return[]
  out_toks:list[str]=[]
  for m_ap in _APPLY_PATCH_FILE_RE.finditer(patch_txt[:MAX_HEREDOC_INPUT_CHARS]):
    tok_ap=_edited_test_token(m_ap.group(1),base_cwd)
    if tok_ap:
      _append_bounded_unique(out_toks,tok_ap,64)
  return out_toks

def _parse_maxfail_arg(raw_val:str)->tuple[bool,bool]:
  cleaned=raw_val.strip().strip('\'"')
  try:
    n_val=int(cleaned)
  except ValueError:
    return(False,True)
  return(n_val>0,False)

def _codex_apply_patch_text_succeeded(txt:str)->bool:
  lines=[line.strip() for line in txt.strip().splitlines() if line.strip()]
  if not lines:
    return False
  first_line_lower=lines[0].lower()
  if first_line_lower=='success' or first_line_lower.startswith(('success.','success:','updated the following files')):
    return True
  lowered='\n'.join(lines).lower()
  if first_line_lower.startswith(('error','fail','fatal','denied','refused','declined','aborted','rejected','cancelled','canceled')):
    return False
  scrubbed=_PATCH_PATH_TOKEN_RE.sub(' ',lowered)
  bad_markers=('verification failed','patch failed','failed to','error:','rejected','permission denied','no such file','invalid patch','corrupt patch','cannot ','traceback (most recent call last)','aborted','declined')
  if any((marker in scrubbed for marker in bad_markers)):
    return False
  return True

def _codex_apply_patch_output_succeeded(raw_ap_out:Any)->bool:
  if raw_ap_out is None or isinstance(raw_ap_out,bool):
    return False
  obj:Any=raw_ap_out
  if isinstance(raw_ap_out,str):
    s_trim=raw_ap_out.strip()
    if not s_trim:
      return False
    if s_trim.startswith('{') and s_trim.endswith('}'):
      try:
        obj=json.loads(s_trim)
      except ValueError:
        return False
  if isinstance(obj,Mapping):
    if obj.get('isError') is True or obj.get('is_error') is True or obj.get('success') is False:
      return False
    if obj.get('error') not in(None,'',False):
      return False
    st_v=obj.get('status')
    if isinstance(st_v,str) and st_v.strip().lower() in('failed','error','declined','cancelled','canceled','aborted'):
      return False
    meta_v=obj.get('metadata')
    for src_d in(obj,meta_v if isinstance(meta_v,Mapping) else {}):
      for ck in('exit_code','returncode','exitCode','code'):
        if ck in src_d and src_d[ck] is not None:
          cv=src_d[ck]
          if isinstance(cv,bool):
            return False
          if isinstance(cv,int):
            if cv!=0:
              return False
          elif isinstance(cv,str) and cv.strip():
            try:
              if int(cv.strip())!=0:
                return False
            except ValueError:
              return False
          else:
            return False
    inner_out=obj.get('output') if obj.get('output') is not None else obj.get('content')
    if isinstance(inner_out,str):
      return _codex_apply_patch_text_succeeded(inner_out)
    if isinstance(inner_out,list):
      if any((isinstance(it,Mapping) and(it.get('isError') is True or it.get('is_error') is True) for it in inner_out)):
        return False
      txts=[str(it.get('text') or '') for it in inner_out if isinstance(it,Mapping)]
      return _codex_apply_patch_text_succeeded('\n'.join(txts)) if txts else bool(obj.get('success') is True)
    return bool(obj.get('success') is True or(isinstance(meta_v,Mapping) and meta_v.get('exit_code')==0))
  if isinstance(obj,str):
    return _codex_apply_patch_text_succeeded(obj)
  return False

def _is_file_excluded_by_pytest_ignores(raw_file:str,eff_cwd:str|None,ignores:list[str],ignore_globs:list[str])->bool:
  tf=raw_file.split('::',1)[0].strip()
  while tf.startswith('./'):
    tf=tf[2:]
  if not tf:
    return False
  norm_f=os.path.normpath(tf) if tf.startswith('/') else(os.path.normpath(f'{eff_cwd}/{tf}') if eff_cwd else os.path.normpath(tf))
  base_f=os.path.basename(norm_f)
  for ig in ignores:
    ig_c=str(ig or '').strip().strip('\'"')
    while ig_c.startswith('./'):
      ig_c=ig_c[2:]
    if not ig_c:
      continue
    norm_ig=os.path.normpath(ig_c) if ig_c.startswith('/') else(os.path.normpath(f'{eff_cwd}/{ig_c}') if eff_cwd else os.path.normpath(ig_c))
    if norm_f==norm_ig or norm_f.startswith(norm_ig.rstrip('/')+'/') or(not eff_cwd and not ig_c.startswith('/') and base_f==os.path.basename(norm_ig)):
      return True
  for pat in ignore_globs:
    pat_c=str(pat or '').strip().strip('\'"')
    if not pat_c:
      continue
    if fnmatch.fnmatch(base_f,pat_c) or fnmatch.fnmatch(norm_f,pat_c) or fnmatch.fnmatch(tf,pat_c):
      return True
  return False

def _build_test_match_shas(raw_files:list[str],raw_dirs:list[str],has_extra_pos:bool,eff_cwd:str|None,*,ignores:list[str]|None=None,ignore_globs:list[str]|None=None,collection_filtered:bool=False)->tuple[list[str],list[str],list[str],bool]:
  has_pos=bool(raw_files or raw_dirs or has_extra_pos)
  ig_list=list(ignores or[])
  igl_list=list(ignore_globs or[])
  f_shas:set[str]=set()
  b_shas:set[str]=set()
  d_shas:set[str]=set()
  for rf in raw_files:
    if not isinstance(rf,str) or not rf:
      continue
    if(ig_list or igl_list) and _is_file_excluded_by_pytest_ignores(rf,eff_cwd,ig_list,igl_list):
      continue
    tf=rf.split('::',1)[0].strip()
    while tf.startswith('./'):
      tf=tf[2:]
    if not tf:
      continue
    full_f=os.path.normpath(tf) if tf.startswith('/') else(os.path.normpath(f'{eff_cwd}/{tf}') if eff_cwd else os.path.normpath(tf))
    f_shas.add(hashlib.sha256(full_f.encode('utf-8')).hexdigest()[:24])
    if not eff_cwd and not tf.startswith('/'):
      b_shas.add(hashlib.sha256(os.path.basename(full_f).encode('utf-8')).hexdigest()[:12])
  if not collection_filtered:
    for rd in raw_dirs:
      if not isinstance(rd,str) or not rd:
        continue
      td=rd.strip()
      while td.startswith('./'):
        td=td[2:]
      if td in('','.'):
        if eff_cwd:
          d_shas.add(hashlib.sha256(os.path.normpath(eff_cwd).encode('utf-8')).hexdigest()[:12])
      elif td.startswith('/'):
        d_shas.add(hashlib.sha256(os.path.normpath(td).encode('utf-8')).hexdigest()[:12])
      elif eff_cwd:
        d_shas.add(hashlib.sha256(os.path.normpath(f'{eff_cwd}/{td}').encode('utf-8')).hexdigest()[:12])
    if not has_pos and eff_cwd:
      d_shas.add(hashlib.sha256(os.path.normpath(eff_cwd).encode('utf-8')).hexdigest()[:12])
  return(sorted(f_shas)[:32],sorted(b_shas)[:32],sorted(d_shas)[:32],has_pos)

def _extract_failed_test_shas_from_output(output:str|None,effective_cwd:str|None,*,rootdir:str|None=None,explicit_targets:Any=None)->tuple[set[str],set[str]]:
  if not isinstance(output,str) or not output.strip():
    return(set(),set())
  clean_text=_ANSI_ESCAPE_RE.sub('',output[:65536])
  observed_file_shas:set[str]=set()
  observed_base_shas:set[str]=set()
  base_dir=rootdir or effective_cwd
  clean_explicit=[str(t).split('::',1)[0].strip().replace('\\','/') for t in(explicit_targets or[]) if isinstance(t,str) and str(t).strip()]
  for match in _PYTEST_FAILED_NODE_RE.finditer(clean_text):
    progress_chars=match.group(4)
    if progress_chars is not None and('F' not in progress_chars and 'E' not in progress_chars):
      continue
    raw_test_path=(match.group(1) or match.group(2) or match.group(3) or '').strip().replace('\\','/')
    while raw_test_path.startswith('./'):
      raw_test_path=raw_test_path[2:]
    if not raw_test_path or not _looks_like_test_path(raw_test_path):
      continue
    if raw_test_path.startswith('/'):
      normalized_path=os.path.normpath(raw_test_path)
    else:
      chosen_rel=raw_test_path
      used_cwd=base_dir
      if not rootdir and clean_explicit and(raw_test_path not in clean_explicit):
        suffix_hits={et for et in clean_explicit if et.endswith('/'+raw_test_path)}
        if len(suffix_hits)==1:
          chosen_rel=next(iter(suffix_hits))
          used_cwd=effective_cwd
      normalized_path=os.path.normpath(f'{used_cwd}/{chosen_rel}') if used_cwd else os.path.normpath(chosen_rel)
    observed_file_shas.add(hashlib.sha256(normalized_path.encode('utf-8')).hexdigest()[:24])
    if not base_dir and not raw_test_path.startswith('/'):
      observed_base_shas.add(hashlib.sha256(os.path.basename(normalized_path).encode('utf-8')).hexdigest()[:12])
  return(observed_file_shas,observed_base_shas)

def _consume_matching_dirty_tests(dirty_tokens:list[str],cmd_meta:Mapping[str,Any],cmd_cwd:str|None,*,outcome_emit:str|None=None,output:str|None=None)->bool:
  if not dirty_tokens or not cmd_meta.get('has_test_cmd') or cmd_meta.get('ambiguous_shell') or cmd_meta.get('non_executing_flag'):
    return False
  if outcome_emit=='test_passed' and cmd_meta.get('file_subset_filtered'):
    return False
  effective_cwd=str(cmd_meta.get('effective_cwd') or '').strip() or cmd_cwd
  raw_rootdir=str(cmd_meta.get('rootdir') or '').strip()
  resolved_rootdir=os.path.normpath(raw_rootdir if raw_rootdir.startswith('/') else f'{effective_cwd}/{raw_rootdir}') if(raw_rootdir and(raw_rootdir.startswith('/') or effective_cwd)) else None
  if outcome_emit=='test_failed':
    (observed_file_shas,observed_base_shas)=_extract_failed_test_shas_from_output(output,effective_cwd,rootdir=resolved_rootdir,explicit_targets=cmd_meta.get('targets'))
    if observed_file_shas or observed_base_shas:
      dirty_file_shas:set[str]=set()
      dirty_base_shas:set[str]=set()
      remaining_tokens:list[str]=[]
      matched_observed=False
      for tok in dirty_tokens:
        if not isinstance(tok,str) or ':' not in tok:
          continue
        (file_sha,ancestor_part)=tok.split(':',1)
        ancestor_shas=ancestor_part.split(',') if ancestor_part else[]
        dirty_file_shas.add(file_sha)
        if ancestor_shas:
          dirty_base_shas.add(ancestor_shas[0])
        if(observed_file_shas and file_sha in observed_file_shas) or(observed_base_shas and ancestor_shas and ancestor_shas[0] in observed_base_shas):
          matched_observed=True
        else:
          remaining_tokens.append(tok)
      if matched_observed:
        dirty_tokens[:]=remaining_tokens
      all_failures_dirty=bool(matched_observed and(observed_file_shas<=dirty_file_shas if not observed_base_shas else(observed_file_shas<=dirty_file_shas or observed_base_shas<=dirty_base_shas)))
      return all_failures_dirty
  if 'has_pos_filter' in cmd_meta:
    cand_f_shas={str(x) for x in(cmd_meta.get('match_file_shas') or[]) if isinstance(x,str) and x}
    cand_b_shas={str(x) for x in(cmd_meta.get('match_base_shas') or[]) if isinstance(x,str) and x}
    cand_d_shas={str(x) for x in(cmd_meta.get('match_dir_shas') or[]) if isinstance(x,str) and x}
  else:
    (f_l,b_l,d_l,_)=_build_test_match_shas([str(t).split('::',1)[0] for t in(cmd_meta.get('targets') or[]) if isinstance(t,str)],[],False,effective_cwd)
    (cand_f_shas,cand_b_shas,cand_d_shas)=(set(f_l),set(b_l),set(d_l))
  if outcome_emit=='test_failed' and cmd_meta.get('early_abort') and not(cand_f_shas or cand_b_shas):
    cand_d_shas=set()
  if not(cand_f_shas or cand_b_shas or cand_d_shas):
    return False
  kept:list[str]=[]
  matched=False
  for tok in dirty_tokens:
    if not isinstance(tok,str) or ':' not in tok:
      continue
    (f_s,anc_s)=tok.split(':',1)
    anc_parts=anc_s.split(',') if anc_s else[]
    if(cand_f_shas and f_s in cand_f_shas) or(cand_b_shas and anc_parts and anc_parts[0] in cand_b_shas) or(cand_d_shas and any((d_s in anc_parts[1:] for d_s in cand_d_shas))):
      matched=True
    else:
      kept.append(tok)
  if matched:
    dirty_tokens[:]=kept
  return matched

def _strip_agy_step_timestamps(text:str)->str:
  return _AGY_STEP_META_PREFIX_RE.sub('',text,count=1)
_TRUSTED_SYSTEM_BIN_DIRS=frozenset({'/usr/bin','/bin','/usr/local/bin','/opt/homebrew/bin','/opt/local/bin'})
_UNTRUSTED_TMP_ROOTS=('/tmp','/private/tmp','/var/tmp','/private/var/tmp','/var/folders','/private/var/folders')
_UNTRUSTED_TMP_PREFIXES=('/tmp/','/private/tmp/','/var/tmp/','/private/var/tmp/','/var/folders/','/private/var/folders/')

def _is_untrusted_tmp_dir(path_str:str|None)->bool:
  if not path_str:
    return False
  norm=os.path.normpath(path_str)
  return norm in _UNTRUSTED_TMP_ROOTS or norm.startswith(_UNTRUSTED_TMP_PREFIXES)

def _arg_resolves_to_untrusted_tmp(raw_path:str,effective_cwd:str|None)->bool:
  cleaned=raw_path.strip().strip('\'"')
  if not cleaned:
    return False
  file_part=cleaned.split('::',1)[0].split('[',1)[0]
  if not file_part:
    return False
  if file_part.startswith('~'):
    file_part=os.path.expanduser(file_part)
  if _is_untrusted_tmp_dir(file_part):
    return True
  if file_part.startswith('/'):
    try:
      return _is_untrusted_tmp_dir(os.path.realpath(file_part))
    except OSError:
      return False
  if effective_cwd:
    joined=os.path.normpath(os.path.join(effective_cwd,file_part))
    if _is_untrusted_tmp_dir(joined):
      return True
    try:
      if os.path.lexists(joined) and _is_untrusted_tmp_dir(os.path.realpath(joined)):
        return True
    except OSError:
      pass
  return False

def _runner_path_is_trusted(head:str,base:str,*,effective_cwd:str|None=None,cwd_unknown:bool=False)->bool:
  if not head:
    return False
  if cwd_unknown or _is_untrusted_tmp_dir(effective_cwd):
    return False
  if '/' not in head:
    return base!='test-cache.sh'
  if head.startswith('~') or '..' in Path(head).parts:
    return False
  norm=os.path.normpath(head)
  if _is_untrusted_tmp_dir(norm):
    return False
  if not head.startswith('/'):
    if cwd_unknown or _is_untrusted_tmp_dir(effective_cwd):
      return False
    if base=='test-cache.sh':
      clean=head[2:] if head.startswith('./') else head
      return clean=='scripts/dev/test-cache.sh'
    return Path(norm).parts in {('.venv','bin',base),('venv','bin',base)}
  if base=='test-cache.sh':
    if cwd_unknown or not effective_cwd or _is_untrusted_tmp_dir(effective_cwd):
      return False
    return norm==os.path.normpath(os.path.join(effective_cwd,'scripts/dev/test-cache.sh'))
  if os.path.dirname(norm) in _TRUSTED_SYSTEM_BIN_DIRS and os.path.basename(norm)==base:
    return True
  parts=Path(norm).parts
  if len(parts)==8 and parts[:5]==('/','Library','Frameworks','Python.framework','Versions') and(parts[6]=='bin') and(parts[7]==base):
    return True
  if len(parts)==6 and parts[:3]==('/','nix','store') and(parts[4]=='bin') and(parts[5]==base):
    return True
  if effective_cwd and(not cwd_unknown) and(not _is_untrusted_tmp_dir(effective_cwd)):
    norm_cwd=os.path.normpath(effective_cwd)
    if norm in {os.path.normpath(f'{norm_cwd}/.venv/bin/{base}'),os.path.normpath(f'{norm_cwd}/venv/bin/{base}')}:
      return True
  return False

def _relativize_display_target(target:str,effective_cwd:str|None)->str|None:
  if not target.startswith('/'):
    return target
  (file_part,sep,node_part)=target.partition('::')
  norm_fp=os.path.normpath(file_part)
  if effective_cwd:
    norm_cwd=os.path.normpath(effective_cwd)
    if norm_fp.startswith(norm_cwd.rstrip('/')+'/'):
      rel_fp=os.path.relpath(norm_fp,norm_cwd)
      if '..' not in Path(rel_fp).parts:
        return f'{rel_fp}{sep}{node_part}'
  if '/tests/' in norm_fp:
    rel_fp='tests/'+norm_fp.split('/tests/',1)[1]
    if '..' not in Path(rel_fp).parts:
      return f'{rel_fp}{sep}{node_part}'
  return None

def _extract_pytest_output_dest(flag:str,val:str)->str:
  cleaned=val.strip().strip('\'"')
  if not cleaned:
    return ''
  if flag=='--cov-report':
    return cleaned.partition(':')[2].strip() if ':' in cleaned else ''
  if flag in('-o','--override-ini'):
    (ini_k,has_ini_eq,ini_v)=cleaned.partition('=')
    if not has_ini_eq:
      return ''
    clean_k=ini_k.strip().lower()
    clean_v=ini_v.strip().strip('\'"')
    if not clean_v:
      return ''
    if clean_k in _PYTEST_READONLY_INI_KEYS:
      return ''
    if clean_k in _PYTEST_OUTPUT_INI_KEYS or _looks_like_test_path(clean_v):
      return clean_v
    return ''
  return cleaned

def _normalize_runner_context(raw_exec:str,effective_cwd:str|None)->str:
  cleaned=raw_exec.strip()
  if '/' not in cleaned:
    return cleaned
  norm=os.path.normpath(cleaned)
  if norm.startswith('/') and effective_cwd:
    norm_cwd=os.path.normpath(effective_cwd)
    if norm.startswith(norm_cwd.rstrip('/')+'/'):
      return os.path.relpath(norm,norm_cwd)
  return norm

def _parse_runner_args_detailed(raw_args:list[str],*,effective_cwd:str|None=None,require_cwd_for_scope:bool=False,env_selectors:list[str]|None=None,scope_ambiguous:bool=False,runner_context:str='',is_test_cache:bool=False,_addopts_depth:int=0,match_out:dict[str,Any]|None=None)->tuple[list[str],list[str],bool,bool,set[str]]:
  args=list(raw_args)
  targets:list[str]=[]
  raw_match_files:list[str]=[]
  target_scopes:list[tuple[str,str]]=[]
  dir_args:list[str]=[]
  extra_pos_digests:list[str]=[]
  norm_env_selectors:list[str]=sorted(env_selectors or[])
  bool_selectors:set[str]=set()
  ordered_value_selectors:list[str]=[]
  output_paths:set[str]=set()
  ignore_paths:list[str]=[]
  ignore_globs:list[str]=[]
  rootdir_val:str|None=None
  collection_filtered=False
  file_subset_filtered=False
  early_abort=False
  has_non_exec=False
  has_unknown_flag=any((t.startswith('@') for t in args))
  consumed_wrapper_ddash=False
  after_double_dash=False
  idx=0
  n=len(args)
  while idx<n:
    tok=args[idx]
    if not after_double_dash and tok=='--':
      if is_test_cache and(not consumed_wrapper_ddash):
        consumed_wrapper_ddash=True
      else:
        after_double_dash=True
      idx+=1
      continue
    if not after_double_dash and tok.startswith('-'):
      (flag_name,has_eq,eq_val)=tok.partition('=')
      if flag_name in _NON_EXECUTING_PYTEST_FLAGS:
        has_non_exec=True
      if has_eq:
        if '$' in flag_name or('$' in eq_val and(flag_name in _PYTEST_OUTPUT_PATH_FLAGS or flag_name in {'-p','--import-mode','-o','--override-ini'})):
          has_unknown_flag=True
        if flag_name in {'-c','--rootdir','--confcutdir','--cov-config'} and _arg_resolves_to_untrusted_tmp(eq_val,effective_cwd):
          has_unknown_flag=True
        if flag_name in('-o','--override-ini'):
          if '=' not in eq_val:
            has_unknown_flag=True
          else:
            (ao_k,_,ao_v)=eq_val.strip().strip('\'"').partition('=')
            ao_kl=ao_k.strip().lower()
            if ao_kl in _COLLECTION_INI_KEYS:
              collection_filtered=True
            if ao_kl=='addopts':
              (ao_ne,ao_bad)=_inspect_pytest_addopts(ao_v,effective_cwd=effective_cwd,_depth=_addopts_depth+1,match_out=match_out)
              has_non_exec=has_non_exec or ao_ne
              has_unknown_flag=has_unknown_flag or ao_bad
            elif ao_kl=='testpaths' and any((_arg_resolves_to_untrusted_tmp(tp,effective_cwd) for tp in re.split('[\\s,]+',ao_v) if tp)):
              has_unknown_flag=True
        if flag_name=='--rootdir':
          rootdir_val=eq_val.strip().strip('\'"')
        if flag_name=='--ignore':
          ignore_paths.append(eq_val)
        elif flag_name=='--ignore-glob':
          ignore_globs.append(eq_val)
        if flag_name in _COLLECTION_FILTER_VALUE_FLAGS:
          collection_filtered=True
        if flag_name in _FILE_SUBSET_VALUE_FLAGS:
          file_subset_filtered=True
        if flag_name=='--maxfail':
          (mf_ea,mf_bad)=_parse_maxfail_arg(eq_val)
          early_abort=early_abort or mf_ea
          has_unknown_flag=has_unknown_flag or mf_bad
        if flag_name in _PYTEST_OUTPUT_PATH_FLAGS:
          dest=_extract_pytest_output_dest(flag_name,eq_val)
          if dest:
            output_paths.add(dest)
        if flag_name in _SELECTION_VALUE_FLAGS:
          norm_flag='-n' if flag_name=='--numprocesses' else flag_name
          ordered_value_selectors.append(f'{norm_flag}={eq_val}')
        elif flag_name in _PYTEST_BOOL_FLAGS or flag_name in _NON_EXECUTING_PYTEST_FLAGS:
          has_unknown_flag=True
        elif flag_name not in _KNOWN_VALUE_PYTEST_FLAGS:
          has_unknown_flag=True
        idx+=1
        continue
      if '$' in tok:
        has_unknown_flag=True
        idx+=1
        continue
      if tok in _NON_EXECUTING_PYTEST_FLAGS:
        has_non_exec=True
        idx+=1
        continue
      if tok in _PYTEST_BOOL_FLAGS:
        if tok in _SELECTION_BOOL_FLAGS:
          bool_selectors.add('-x' if tok=='--exitfirst' else tok)
        if tok in _COLLECTION_FILTER_BOOL_FLAGS:
          collection_filtered=True
        if tok in _FILE_SUBSET_BOOL_FLAGS:
          file_subset_filtered=True
        if tok in('-x','--exitfirst'):
          early_abort=True
        idx+=1
        continue
      if _SHORT_BOOL_CLUSTER_RE.match(tok):
        if 'x' in tok[1:]:
          bool_selectors.add('-x')
          early_abort=True
        idx+=1
        continue
      if _SHORT_REPORT_CLUSTER_RE.match(tok):
        idx+=1
        continue
      if _SHORT_XDIST_CLUSTER_RE.match(tok):
        ordered_value_selectors.append(f'-n={tok[2:]}')
        idx+=1
        continue
      if tok.startswith('-W') and len(tok)>2:
        ordered_value_selectors.append(f'-W={tok[2:]}')
        idx+=1
        continue
      if tok.startswith('-p') and len(tok)>2:
        ordered_value_selectors.append(f'-p={tok[2:]}')
        idx+=1
        continue
      if tok in _KNOWN_VALUE_PYTEST_FLAGS:
        if idx+1<n and(not args[idx+1].startswith('-')):
          val=args[idx+1]
          if '$' in val and(tok in _PYTEST_OUTPUT_PATH_FLAGS or tok in {'-p','--import-mode','-o','--override-ini'}):
            has_unknown_flag=True
          if tok in {'-c','--rootdir','--confcutdir','--cov-config'} and _arg_resolves_to_untrusted_tmp(val,effective_cwd):
            has_unknown_flag=True
          if tok in('-o','--override-ini'):
            if '=' not in val:
              has_unknown_flag=True
            else:
              (ao_k2,_,ao_v2)=val.strip().strip('\'"').partition('=')
              ao_kl2=ao_k2.strip().lower()
              if ao_kl2 in _COLLECTION_INI_KEYS:
                collection_filtered=True
              if ao_kl2=='addopts':
                (ao_ne2,ao_bad2)=_inspect_pytest_addopts(ao_v2,effective_cwd=effective_cwd,_depth=_addopts_depth+1,match_out=match_out)
                has_non_exec=has_non_exec or ao_ne2
                has_unknown_flag=has_unknown_flag or ao_bad2
              elif ao_kl2=='testpaths' and any((_arg_resolves_to_untrusted_tmp(tp,effective_cwd) for tp in re.split('[\\s,]+',ao_v2) if tp)):
                has_unknown_flag=True
          if tok=='--rootdir':
            rootdir_val=val.strip().strip('\'"')
          if tok=='--ignore':
            ignore_paths.append(val)
          elif tok=='--ignore-glob':
            ignore_globs.append(val)
          if tok in _COLLECTION_FILTER_VALUE_FLAGS:
            collection_filtered=True
          if tok in _FILE_SUBSET_VALUE_FLAGS:
            file_subset_filtered=True
          if tok=='--maxfail':
            (mf_ea2,mf_bad2)=_parse_maxfail_arg(val)
            early_abort=early_abort or mf_ea2
            has_unknown_flag=has_unknown_flag or mf_bad2
          if tok in _PYTEST_OUTPUT_PATH_FLAGS:
            dest=_extract_pytest_output_dest(tok,val)
            if dest:
              output_paths.add(dest)
          if tok in _SELECTION_VALUE_FLAGS:
            norm_tok='-n' if tok=='--numprocesses' else tok
            ordered_value_selectors.append(f'{norm_tok}={val}')
          idx+=2
          continue
        if tok!='--cov':
          has_unknown_flag=True
        idx+=1
        continue
      has_unknown_flag=True
      idx+=1
      continue
    if tok.startswith('-') or '$' in tok or _arg_resolves_to_untrusted_tmp(tok,effective_cwd):
      has_unknown_flag=True
      idx+=1
      continue
    match=_CLEAN_TARGET_RE.match(tok)
    matched_target=False
    if match:
      target=match.group(1)
      param_suffix=match.group(2) or ''
      file_part=target.split('::',1)[0]
      if len(target)<=200 and '..' not in Path(file_part).parts and _looks_like_test_path(file_part):
        disp_target=_relativize_display_target(target,effective_cwd)
        if disp_target is not None:
          targets.append(disp_target)
        raw_match_files.append(os.path.normpath(file_part) if target.startswith('/') else file_part)
        if '::' in target or param_suffix:
          file_subset_filtered=True
        norm_scope_target=os.path.normpath(file_part)+('::'+target.split('::',1)[1] if '::' in target else '') if target.startswith('/') else target
        target_scopes.append((norm_scope_target,param_suffix))
        matched_target=True
    if not matched_target:
      if _SAFE_DIR_ARG_RE.match(tok) and(not tok.endswith('.py')) and('..' not in Path(tok).parts):
        dir_args.append(os.path.normpath(tok))
      else:
        extra_pos_digests.append(hashlib.sha256(tok.encode('utf-8')).hexdigest()[:16])
    idx+=1
  if has_unknown_flag:
    return([],[],has_non_exec,True,output_paths)
  if match_out is not None:
    match_out.setdefault('files',[]).extend(raw_match_files)
    match_out.setdefault('dirs',[]).extend(dir_args)
    match_out.setdefault('ignores',[]).extend(ignore_paths)
    match_out.setdefault('ignore_globs',[]).extend(ignore_globs)
    if collection_filtered:
      match_out['collection_filtered']=True
    if file_subset_filtered:
      match_out['file_subset_filtered']=True
    if early_abort:
      match_out['early_abort']=True
    if rootdir_val:
      match_out['rootdir']=rootdir_val
    if extra_pos_digests:
      match_out['extra_pos']=True
  dedup_targets=sorted(set(targets))[:32]
  if scope_ambiguous or(require_cwd_for_scope and(not effective_cwd)):
    return(dedup_targets,[],has_non_exec,False,output_paths)
  cwd_tag=os.path.normpath(effective_cwd) if effective_cwd else '<default_cwd>'
  norm_targets=[f'{t}{p}' for(t,p) in sorted(set(target_scopes))]
  norm_dirs=sorted(set(dir_args))
  composite_material=json.dumps({'bool_selectors':sorted(bool_selectors),'cli_selectors':ordered_value_selectors,'cwd':cwd_tag,'dirs':norm_dirs,'env_selectors':norm_env_selectors,'extra_pos':sorted(set(extra_pos_digests)),'runner_ctx':runner_context or 'pytest','targets':norm_targets},sort_keys=True,separators=(',',':'))
  composite_key=f"scope:{hashlib.sha256(composite_material.encode('utf-8')).hexdigest()[:24]}"
  return(dedup_targets,[composite_key],has_non_exec,False,output_paths)

def _parse_runner_args(raw_args:list[str],*,effective_cwd:str|None=None,require_cwd_for_scope:bool=False,env_selectors:list[str]|None=None,scope_ambiguous:bool=False)->tuple[list[str],list[str],bool]:
  (tgs,sks,non_exec,_unknown,_out_paths)=_parse_runner_args_detailed(raw_args,effective_cwd=effective_cwd,require_cwd_for_scope=require_cwd_for_scope,env_selectors=env_selectors,scope_ambiguous=scope_ambiguous)
  return(tgs,sks,non_exec)

def _inspect_pytest_addopts(raw_addopts:str|None,*,effective_cwd:str|None=None,_depth:int=0,match_out:dict[str,Any]|None=None)->tuple[bool,bool]:
  if _depth>2:
    return(False,True)
  if raw_addopts is None or not raw_addopts.strip():
    return(False,False)
  if len(raw_addopts)>MAX_COMMAND_SCAN_CHARS:
    return(False,True)
  (clauses,ops,redirs,cmd_subst,_var_exp)=_split_shell_clauses_with_redirects(raw_addopts)
  if ops or redirs or cmd_subst or(len(clauses)>1):
    return(False,True)
  if not clauses:
    return(False,False)
  (_tgs,_sks,non_exec,unknown_flag,out_paths)=_parse_runner_args_detailed(clauses[0],effective_cwd=effective_cwd,_addopts_depth=_depth,match_out=match_out)
  return(non_exec,bool(unknown_flag or out_paths))

def _parse_python_interpreter_invocation(tokens:list[str],pos:int,*,py_trusted:bool,untrusted_env:bool,eff_cwd:str|None,eff_req_cwd:bool,env_selectors:list[str],scope_ambiguous:bool,match_out:dict[str,Any]|None=None)->tuple[set[str],str|None,int,list[str],list[str],bool,bool,set[str]]:
  py_head_norm=_normalize_runner_context(tokens[pos],eff_cwd)
  py_cli_opts:list[str]=[]
  idx=pos+1
  n=len(tokens)
  while idx<n:
    tok=tokens[idx]
    if tok in {'-','--'} or not tok.startswith('-'):
      return({'other'},None,0,[],[],False,untrusted_env,set())
    if tok.startswith('--'):
      if tok in {'--version','--help','--help-env','--help-xoptions','--help-all'}:
        return({'other'},None,0,[],[],False,untrusted_env,set())
      if tok.startswith('--check-hash-based-pycs='):
        py_cli_opts.append(tok)
        idx+=1
        continue
      if tok=='--check-hash-based-pycs':
        if idx+1>=n:
          return({'other'},None,0,[],[],False,untrusted_env,set())
        py_cli_opts.append(f'{tok}={tokens[idx + 1]}')
        idx+=2
        continue
      return({'other'},None,0,[],[],False,untrusted_env,set())
    cluster=tok[1:]
    c_pos=0
    advance_idx=1
    while c_pos<len(cluster):
      ch=cluster[c_pos]
      if ch in 'bBdEiIOqsSuv':
        py_cli_opts.append(f'-{ch}')
        c_pos+=1
        continue
      if ch in 'Vh?':
        return({'other'},None,0,[],[],False,untrusted_env,set())
      if ch in 'WX':
        rest_in_tok=cluster[c_pos+1:]
        if not rest_in_tok:
          if idx+1>=n:
            return({'other'},None,0,[],[],False,untrusted_env,set())
          py_cli_opts.append(f'-{ch}={tokens[idx + 1]}')
          advance_idx=2
        else:
          py_cli_opts.append(f'-{ch}={rest_in_tok}')
        break
      if ch=='c':
        rest_in_tok=cluster[c_pos+1:]
        if rest_in_tok:
          code=rest_in_tok
        elif idx+1<n:
          code=tokens[idx+1]
        else:
          code=''
        written_py=set(_extract_py_paths_linear(code)) if _WRITE_CALL.search(code) else set()
        return({'other'},None,0,[],[],False,untrusted_env,written_py)
      if ch=='m':
        rest_in_tok=cluster[c_pos+1:]
        if rest_in_tok:
          mod_name=rest_in_tok
          pytest_args=tokens[idx+1:]
        elif idx+1<n:
          mod_name=tokens[idx+1]
          pytest_args=tokens[idx+2:]
        else:
          return({'other'},None,0,[],[],False,untrusted_env,set())
        if mod_name not in {'pytest','py.test'}:
          return({'other'},None,0,[],[],False,untrusted_env,set())
        if not py_trusted or not eff_cwd or _is_untrusted_tmp_dir(eff_cwd):
          return({'test'},mod_name,1,[],[],False,True,set())
        py_runner_ctx=f"py:{py_head_norm}:{' '.join(py_cli_opts)}:{mod_name}"
        (tgs,sks,non_exec,unk_flag,out_paths)=_parse_runner_args_detailed(pytest_args,effective_cwd=eff_cwd,require_cwd_for_scope=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=scope_ambiguous,runner_context=py_runner_ctx,match_out=match_out)
        is_bad=bool(untrusted_env or unk_flag)
        return({'test'},mod_name,1,[] if unk_flag else tgs,[] if is_bad else sks,non_exec,is_bad,out_paths)
      return({'other'},None,0,[],[],False,untrusted_env,set())
    idx+=advance_idx
  return({'other'},None,0,[],[],False,untrusted_env,set())

def _build_env_selectors(env_map:Mapping[str,str])->list[str]:
  out:list[str]=[]
  for(key,val) in sorted(env_map.items()):
    if key=='PYTEST_ADDOPTS':
      out.append(f'PYTEST_ADDOPTS={val}')
    else:
      digest=hashlib.sha256(val.encode('utf-8')).hexdigest()[:16]
      out.append(f'env:{key}={digest}')
  return out

def _inspect_clause(tokens:list[str],*,depth:int=0,is_argv:bool=False,working_cwd:str|None=None,cwd_unknown:bool=False,require_cwd_for_scope:bool=False,persisted_env:Mapping[str,str]|None=None,env_ambiguous:bool=False,unconditional_seq:bool=False,match_out:dict[str,Any]|None=None)->tuple[set[str],str|None,int,list[str],list[str],bool,bool,set[str],str|None,bool,dict[str,str],bool]:
  pos=0
  n=len(tokens)
  untrusted_env=False
  base_env=dict(persisted_env or {})
  clause_env=dict(base_env)
  clause_env_ambig=env_ambiguous
  while not is_argv and pos<n:
    env_match=_ENV_ASSIGN_TOKEN_RE.match(tokens[pos])
    if not env_match:
      break
    (k_name,k_plus,k_val)=(env_match.group(1),env_match.group(2),env_match.group(3))
    if _is_untrusted_env_key(k_name):
      untrusted_env=True
    elif k_plus=='+':
      if k_name in clause_env:
        clause_env[k_name]=clause_env[k_name]+k_val
      else:
        clause_env[k_name]=k_val
        clause_env_ambig=True
        if k_name=='PYTEST_ADDOPTS':
          untrusted_env=True
    else:
      clause_env[k_name]=k_val
    pos+=1
  if pos>=n:
    return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,clause_env,clause_env_ambig)
  saw_exec_wrapper=False
  while pos<n:
    w_head=tokens[pos]
    base=w_head.rsplit('/',1)[-1]
    if base in {'command','builtin'}:
      if '/' in w_head or base=='command':
        saw_exec_wrapper=True
      if '/' in w_head:
        untrusted_env=True
      pos+=1
      continue
    if base in {'time','nohup'}:
      saw_exec_wrapper=True
      if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
        untrusted_env=True
      pos+=1
      continue
    if base=='env':
      saw_exec_wrapper=True
      if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
        untrusted_env=True
      pos+=1
      while pos<n:
        tok=tokens[pos]
        if tok in {'-i','-0'}:
          if tok=='-i':
            untrusted_env=True
          pos+=1
        elif tok=='-u' and pos+1<n:
          u_var=tokens[pos+1]
          if _is_untrusted_env_key(u_var):
            untrusted_env=True
          else:
            clause_env.pop(u_var,None)
          pos+=2
        else:
          env_match=_ENV_ASSIGN_TOKEN_RE.match(tok)
          if env_match:
            (k_name,k_plus,k_val)=(env_match.group(1),env_match.group(2),env_match.group(3))
            if _is_untrusted_env_key(k_name):
              untrusted_env=True
            elif k_plus=='+':
              if k_name in clause_env:
                clause_env[k_name]=clause_env[k_name]+k_val
              else:
                clause_env[k_name]=k_val
                clause_env_ambig=True
                if k_name=='PYTEST_ADDOPTS':
                  untrusted_env=True
            else:
              clause_env[k_name]=k_val
            pos+=1
          else:
            break
      continue
    if base=='nice':
      saw_exec_wrapper=True
      if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
        untrusted_env=True
      pos+=1
      if pos+1<n and tokens[pos]=='-n':
        pos+=2
      continue
    if base=='timeout':
      saw_exec_wrapper=True
      if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
        untrusted_env=True
      pos+=1
      while pos<n and tokens[pos].startswith('-'):
        if tokens[pos] in {'-k','-s','--kill-after','--signal'} and pos+1<n:
          pos+=2
        else:
          pos+=1
      if pos<n:
        pos+=1
      continue
    if base=='unitares-github':
      saw_exec_wrapper=True
      if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
        untrusted_env=True
      if '--' in tokens[pos+1:]:
        pos=tokens.index('--',pos+1)+1
        continue
      return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    break
  if pos>=n:
    return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
  head=tokens[pos]
  base=head.rsplit('/',1)[-1]
  rest=tokens[pos+1:]
  is_shell_builtin='/' not in head and(not saw_exec_wrapper)
  if base=='cd':
    if not is_shell_builtin:
      return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    args_no_flags=[a for a in rest if not a.startswith('-')]
    if not unconditional_seq and len(rest)==1 and(len(args_no_flags)==1) and(rest[0]!='-') and(not rest[0].startswith('~')) and(not any((ch in rest[0] for ch in '$`*?[\n\r'))):
      dest=rest[0]
      if dest.startswith('/'):
        next_cwd:str|None=os.path.normpath(dest)
        next_unknown=False
      elif working_cwd and(not cwd_unknown):
        next_cwd=os.path.normpath(os.path.join(working_cwd,dest))
        next_unknown=False
      else:
        next_cwd=None
        next_unknown=True
    else:
      next_cwd=None
      next_unknown=True
    return({'setup'},None,0,[],[],False,untrusted_env,set(),next_cwd,next_unknown,base_env,env_ambiguous)
  if base in {'pushd','popd'}:
    if not is_shell_builtin:
      return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    return({'setup'},None,0,[],[],False,untrusted_env,set(),None,True,base_env,env_ambiguous)
  if base in {'export','unset'}:
    if not is_shell_builtin:
      return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    next_env=dict(base_env)
    next_env_ambig=env_ambiguous
    for arg in rest:
      if arg.startswith('-'):
        continue
      (var_raw,has_eq,var_val)=arg.partition('=')
      is_append=has_eq and var_raw.endswith('+')
      var_name=var_raw[:-1] if is_append else var_raw
      if not re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',var_name):
        untrusted_env=True
        next_env_ambig=True
        continue
      if _is_untrusted_env_key(var_name):
        untrusted_env=True
      elif base=='unset':
        next_env.pop(var_name,None)
      elif has_eq:
        if is_append:
          if var_name in next_env:
            next_env[var_name]=next_env[var_name]+var_val
          else:
            next_env[var_name]=var_val
            next_env_ambig=True
            if var_name=='PYTEST_ADDOPTS':
              untrusted_env=True
        else:
          next_env[var_name]=var_val
      else:
        next_env_ambig=True
    return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,next_env,next_env_ambig)
  if base in {'set','source','.','ulimit','umask'}:
    if not is_shell_builtin:
      return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    if base in {'source','.'}:
      untrusted_env=True
    elif base=='set' and(not _is_safe_shell_set_args(rest)):
      untrusted_env=True
    return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
  eff_cwd=None if cwd_unknown else working_cwd
  eff_req_cwd=require_cwd_for_scope or cwd_unknown
  env_selectors=_build_env_selectors(clause_env)
  ao_env_match:dict[str,Any]={}
  (addopts_non_exec,addopts_ambig)=_inspect_pytest_addopts(clause_env.get('PYTEST_ADDOPTS'),effective_cwd=eff_cwd,match_out=ao_env_match)
  def _fold_ao_match()->None:
    if match_out is None or not ao_env_match:
      return
    match_out.setdefault('files',[]).extend(ao_env_match.get('files') or[])
    match_out.setdefault('dirs',[]).extend(ao_env_match.get('dirs') or[])
    match_out.setdefault('ignores',[]).extend(ao_env_match.get('ignores') or[])
    match_out.setdefault('ignore_globs',[]).extend(ao_env_match.get('ignore_globs') or[])
    for fk in('collection_filtered','file_subset_filtered','early_abort','extra_pos'):
      if ao_env_match.get(fk):
        match_out[fk]=True
    if ao_env_match.get('rootdir') and 'rootdir' not in match_out:
      match_out['rootdir']=ao_env_match['rootdir']
  if addopts_ambig:
    untrusted_env=True
  if base in {'pytest','py.test','test-cache.sh'}:
    if not _runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
      return({'test'},base,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    if match_out is not None:
      match_out.setdefault('cwds',[]).append(eff_cwd)
      _fold_ao_match()
    (tgs,sks,non_exec,unk_flag,out_paths)=_parse_runner_args_detailed(rest,effective_cwd=eff_cwd,require_cwd_for_scope=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=clause_env_ambig,runner_context=_normalize_runner_context(head,eff_cwd),is_test_cache=base=='test-cache.sh',match_out=match_out)
    is_bad=bool(untrusted_env or unk_flag)
    return({'test'},base,1,[] if unk_flag else tgs,[] if is_bad else sks,bool(non_exec or addopts_non_exec),is_bad,out_paths,working_cwd,cwd_unknown,base_env,env_ambiguous)
  if base in {'sh','bash','zsh','dash','ksh'}:
    sh_trusted=_runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown)
    if len(rest)>=2 and rest[0] in {'-c','-lc'} and(depth<2):
      if not sh_trusted or len(rest[1])>MAX_COMMAND_SCAN_CHARS:
        return({'test'},None,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
      (sub_stripped,sub_heredocs,sub_oversized)=_strip_heredocs(rest[1])
      (sub_clauses,sub_ops,sub_redirs,sub_cmd_subst,sub_var_exp)=_split_shell_clauses_with_redirects(sub_stripped)
      kinds:set[str]=set()
      runner:str|None=None
      t_count=0
      targets:list[str]=[]
      scopes:list[str]=[]
      non_exec=False
      inner_ambig=sub_oversized or untrusted_env or sub_cmd_subst or bool(sub_ops&{'|','||','&','('})
      written:set[str]=set(sub_redirs)
      for(sub_p,sub_b) in sub_heredocs:
        (_,_,sub_pref_redirs,_spcs,_spve)=_split_shell_clauses_with_redirects(sub_p)
        written.update(sub_pref_redirs)
        if _WRITE_CALL.search(sub_b):
          written.update(_extract_py_paths_linear(sub_b))
      sub_cwd=working_cwd
      sub_unknown=cwd_unknown
      sub_env=dict(clause_env)
      sub_env_ambig=clause_env_ambig or sub_var_exp
      sub_uncond=bool(sub_ops&{';','\n'})
      saw_sub_test=False
      sub_clause_after_test=False
      for sub in sub_clauses:
        (sk,sr,stc,st,ssc,sne,sia,sw,sub_cwd,sub_unknown,sub_env,sub_env_ambig)=_inspect_clause(sub,depth=depth+1,working_cwd=sub_cwd,cwd_unknown=sub_unknown,require_cwd_for_scope=require_cwd_for_scope,persisted_env=sub_env,env_ambiguous=sub_env_ambig,unconditional_seq=sub_uncond,match_out=match_out)
        if saw_sub_test and sk:
          sub_clause_after_test=True
        if 'test' in sk:
          saw_sub_test=True
        kinds.update(sk)
        t_count+=stc
        if runner is None and sr is not None:
          runner=sr
        targets.extend(st)
        scopes.extend(ssc)
        non_exec=non_exec or sne
        inner_ambig=inner_ambig or sia
        written.update(sw)
      has_unexpanded_sub_redir=any((any((ch in p for ch in('$','`','*','?','['))) for p in written))
      inner_ambig=bool(inner_ambig or has_unexpanded_sub_redir or t_count>1 or sub_clause_after_test)
      return(kinds or {'setup'},runner,t_count,targets,[] if inner_ambig else scopes,non_exec,inner_ambig,written,working_cwd,cwd_unknown,base_env,env_ambiguous)
    safe_sh_flags={'--','-e','-u','-x','-eu','-eux'}
    bad_sh_flag=False
    for(idx,arg) in enumerate(rest):
      if arg=='--':
        idx+=1
        if idx<len(rest):
          arg=rest[idx]
        else:
          break
      elif arg.startswith('-'):
        if arg not in safe_sh_flags:
          bad_sh_flag=True
          break
        continue
      if arg.rsplit('/',1)[-1]=='test-cache.sh':
        if bad_sh_flag or not sh_trusted or(not _runner_path_is_trusted(arg,'test-cache.sh',effective_cwd=working_cwd,cwd_unknown=cwd_unknown)):
          return({'test'},'test-cache.sh',1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        if match_out is not None:
          match_out.setdefault('cwds',[]).append(eff_cwd)
          _fold_ao_match()
        sh_ctx=f'sh:{_normalize_runner_context(head, eff_cwd)}:{_normalize_runner_context(arg, eff_cwd)}'
        (tgs,sks,non_exec,unk_flag,out_paths)=_parse_runner_args_detailed(rest[idx+1:],effective_cwd=eff_cwd,require_cwd_for_scope=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=clause_env_ambig,runner_context=sh_ctx,is_test_cache=True,match_out=match_out)
        is_bad=bool(untrusted_env or unk_flag)
        return({'test'},'test-cache.sh',1,[] if unk_flag else tgs,[] if is_bad else sks,bool(non_exec or addopts_non_exec),is_bad,out_paths,working_cwd,cwd_unknown,base_env,env_ambiguous)
      break
    if bad_sh_flag and any((tok.rsplit('/',1)[-1]=='test-cache.sh' for tok in rest)):
      return({'test'},'test-cache.sh',1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
  if _PYTHON_BIN_RE.match(base):
    py_trusted=_runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown)
    (pk,pr,ptc,ptg,psk,pne,pia,pwr)=_parse_python_interpreter_invocation(tokens,pos,py_trusted=py_trusted,untrusted_env=untrusted_env,eff_cwd=eff_cwd,eff_req_cwd=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=clause_env_ambig,match_out=match_out)
    if 'test' in pk and match_out is not None:
      match_out.setdefault('cwds',[]).append(eff_cwd)
      _fold_ao_match()
    return(pk,pr,ptc,ptg,[] if pia else psk,bool(pne or(addopts_non_exec and 'test' in pk)),pia,pwr,working_cwd,cwd_unknown,base_env,env_ambiguous)
  if base in {'uv','poetry','pipenv','pdm','hatch'}:
    pkg_trusted=_runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown)
    if rest and rest[0]=='run' and(depth<2):
      if not pkg_trusted:
        return({'test'},None,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
      pkg_env=dict(clause_env)
      pkg_env[f'_PKG_RUNNER_{depth}']=_normalize_runner_context(head,eff_cwd)
      pkg_opts:list[str]=[]
      pkg_bad=False
      idx=1
      while idx<len(rest) and rest[idx].startswith('-'):
        ptok=rest[idx]
        if ptok=='--':
          idx+=1
          break
        (pflag,phas_eq,peq_val)=ptok.partition('=')
        if phas_eq:
          if pflag not in _PKG_RUN_VALUE_FLAGS:
            pkg_bad=True
            break
          pval=peq_val
          idx+=1
        elif ptok in _PKG_RUN_BOOL_FLAGS:
          pkg_opts.append(ptok)
          idx+=1
          continue
        elif ptok in _PKG_RUN_VALUE_FLAGS and idx+1<len(rest):
          pflag=ptok
          pval=rest[idx+1]
          idx+=2
        else:
          pkg_bad=True
          break
        if pflag in {'--python','-p'} and('/' in pval or pval.startswith(('.','~'))):
          py_base=pval.rsplit('/',1)[-1]
          if not _PYTHON_BIN_RE.match(py_base) or not _runner_path_is_trusted(pval,py_base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
            pkg_bad=True
            break
        pkg_opts.append(f'{pflag}={pval}')
      pkg_env[f'_PKG_OPTS_{depth}']=json.dumps(pkg_opts,separators=(',',':'))
      if pkg_bad:
        return({'test'},None,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
      if idx<len(rest):
        (sk,sr,stc,st,ssc,sne,sia,sw,ncwd,nunk,_nadd,_namb)=_inspect_clause(rest[idx:],depth=depth+1,is_argv=is_argv,working_cwd=working_cwd,cwd_unknown=cwd_unknown,require_cwd_for_scope=require_cwd_for_scope,persisted_env=pkg_env,env_ambiguous=clause_env_ambig,match_out=match_out)
        return(sk,sr,stc,st,ssc,sne,untrusted_env or sia,sw,ncwd,nunk,base_env,env_ambiguous)
    return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
  inline_written:set[str]=set()
  if base=='tee':
    for arg in rest:
      if not arg.startswith('-'):
        inline_written.update(_extract_py_paths_linear(arg))
  elif base in {'cp','mv','install'}:
    non_opts=[arg for arg in rest if not arg.startswith('-')]
    if len(non_opts)>=2:
      inline_written.update(_extract_py_paths_linear(non_opts[-1]))
  elif base=='sed' and any((arg=='-i' or arg.startswith('-i') for arg in rest)):
    for arg in rest:
      if not arg.startswith('-'):
        inline_written.update(_extract_py_paths_linear(arg))
  return({'other'},None,0,[],[],False,untrusted_env,inline_written,working_cwd,cwd_unknown,base_env,env_ambiguous)

def _is_real_tree_write_target(path:str)->bool:
  cleaned=path.strip().strip('\'"')
  if not cleaned or cleaned.startswith('&') or cleaned.startswith('/dev/'):
    return False
  if cleaned.startswith(('/tmp/','/private/tmp/','/var/folders/')) and(not cleaned.endswith('.py')):
    return False
  return True

def _command_has_induced_marker(command:str)->bool:
  bounded=command[:MAX_COMMAND_SCAN_CHARS]
  scrubbed=_TARGET_SCRUB_RE.sub(' ',bounded)
  scrubbed=_K_SELECTOR_RE.sub(' ',scrubbed)
  return bool(_INDUCED.search(scrubbed))

def _argv_has_induced_marker(argv:list[str])->bool:
  quoted_parts:list[str]=[]
  idx=0
  n=len(argv)
  while idx<n:
    part=str(argv[idx])
    base=part.rsplit('/',1)[-1]
    if base in {'sh','bash','zsh','dash','ksh'} and idx+2<n and(str(argv[idx+1]) in {'-c','-lc'}):
      (script_stripped,_,_)=_strip_heredocs(str(argv[idx+2]))
      if _command_has_induced_marker(script_stripped):
        return True
      idx+=3
      continue
    quoted_parts.append(shlex.quote(part))
    idx+=1
  return bool(quoted_parts) and _command_has_induced_marker(' '.join(quoted_parts))

def extract_command_metadata(raw_command:str|list[str],*,cwd:str|None=None,cwd_unknown:bool=False,require_cwd_for_scope:bool=False)->dict[str,Any]:
  """Reduce a shell string or argv list in memory to secret-free metadata."""
  (parsed_cwd,parsed_cwd_bad)=_normalize_host_cwd(cwd)
  norm_cwd=None if cwd_unknown or parsed_cwd_bad else parsed_cwd
  init_cwd_unknown=bool(cwd_unknown or parsed_cwd_bad)
  if isinstance(raw_command,list):
    argv_oversized=sum((len(str(part)) for part in raw_command))>MAX_COMMAND_SCAN_CHARS
    if len(raw_command)>=3 and raw_command[1] in {'-c','-lc'} and(raw_command[0].rsplit('/',1)[-1] in {'sh','bash','zsh','dash','ksh'}):
      sh_base=raw_command[0].rsplit('/',1)[-1]
      if not _runner_path_is_trusted(raw_command[0],sh_base,effective_cwd=norm_cwd,cwd_unknown=init_cwd_unknown):
        return {'has_test_cmd':True,'test_clause_count':1,'has_other_cmd':False,'ambiguous_shell':True,'non_executing_flag':False,'pytest_only_in_heredoc':False,'runner':None,'targets':[],'scope_keys':[],'wrote_test':False,'tree_modified':False,'induced':False}
      return extract_command_metadata(raw_command[2],cwd=norm_cwd,cwd_unknown=init_cwd_unknown,require_cwd_for_scope=require_cwd_for_scope)
    m_argv:dict[str,Any]={}
    (ck,cr,ctc,ct,csc,cne,cia,cw,_wc,_cu,_ad,_aa)=_inspect_clause(raw_command,is_argv=True,working_cwd=norm_cwd,cwd_unknown=init_cwd_unknown,require_cwd_for_scope=require_cwd_for_scope,match_out=m_argv)
    has_unexpanded_argv_redir=any((any((ch in p for ch in('$','`','*','?','['))) for p in cw))
    written={p for p in cw if _is_real_tree_write_target(p)}
    is_ambig=bool('other' in ck or cia or has_unexpanded_argv_redir or(ctc>1) or argv_oversized)
    a_cwds=m_argv.get('cwds') or[]
    (amf,amb,amd,ahp)=_build_test_match_shas(m_argv.get('files') or[],m_argv.get('dirs') or[],bool(m_argv.get('extra_pos')),a_cwds[0] if len(a_cwds)==1 else norm_cwd,ignores=m_argv.get('ignores'),ignore_globs=m_argv.get('ignore_globs'),collection_filtered=bool(m_argv.get('collection_filtered'))) if('test' in ck and not is_ambig) else([],[],[],False)
    return {'has_test_cmd':'test' in ck,'test_clause_count':ctc,'has_other_cmd':'other' in ck,'ambiguous_shell':is_ambig,'non_executing_flag':cne,'pytest_only_in_heredoc':False,'runner':cr,'targets':sorted(set(ct))[:32] if not argv_oversized else[],'scope_keys':list(dict.fromkeys(csc))[:16] if not is_ambig else[],'wrote_test':any((_looks_like_test_path(p) for p in written)),'tree_modified':bool(written),'induced':_argv_has_induced_marker(raw_command) if 'test' in ck else False,'match_file_shas':amf,'match_base_shas':amb,'match_dir_shas':amd,'has_pos_filter':ahp,'file_subset_filtered':bool(m_argv.get('file_subset_filtered')),'early_abort':bool(m_argv.get('early_abort'))}
  (stripped,heredocs,oversized)=_strip_heredocs(raw_command)
  (clauses,operators,lexed_redirects,has_cmd_subst,has_var_expansion)=_split_shell_clauses_with_redirects(stripped)
  kinds:set[str]=set()
  runner:str|None=None
  test_clause_count=0
  targets_accum:list[str]=[]
  scopes_accum:list[str]=[]
  non_exec=False
  inner_ambig=has_cmd_subst
  inline_written:set[str]=set()
  saw_test_clause=False
  clause_after_test=False
  working_cwd=norm_cwd
  cur_cwd_unknown=init_cwd_unknown
  persisted_env:dict[str,str]={}
  env_ambiguous=has_var_expansion
  top_uncond=bool(operators&{';','\n'})
  m_shell:dict[str,Any]={}
  for clause in clauses:
    (ck,cr,ctc,ct,csc,cne,cia,cw,working_cwd,cur_cwd_unknown,persisted_env,env_ambiguous)=_inspect_clause(clause,working_cwd=working_cwd,cwd_unknown=cur_cwd_unknown,require_cwd_for_scope=require_cwd_for_scope,persisted_env=persisted_env,env_ambiguous=env_ambiguous,unconditional_seq=top_uncond,match_out=m_shell)
    if saw_test_clause and ck:
      clause_after_test=True
    if 'test' in ck:
      saw_test_clause=True
    kinds.update(ck)
    test_clause_count+=ctc
    if runner is None and cr is not None:
      runner=cr
    targets_accum.extend(ct)
    scopes_accum.extend(csc)
    non_exec=non_exec or cne
    inner_ambig=inner_ambig or cia
    inline_written.update(cw)
  raw_redirects=list(lexed_redirects)
  for(prefix,body) in heredocs:
    (_,_,prefix_redirs,_pcs,_pve)=_split_shell_clauses_with_redirects(prefix)
    raw_redirects.extend(prefix_redirs)
    if _WRITE_CALL.search(body):
      raw_redirects.extend(_extract_py_paths_linear(body))
  raw_redirects.extend(inline_written)
  has_unexpanded_redirect=any((any((ch in path for ch in('$','`','*','?','['))) for path in raw_redirects))
  has_test_cmd='test' in kinds
  has_other_cmd='other' in kinds
  ambiguous_shell=bool(oversized or has_other_cmd or inner_ambig or has_unexpanded_redirect or(test_clause_count>1) or clause_after_test or(operators&{'|','||','&','('}))
  pytest_only_in_heredoc=not has_test_cmd and(not bool(_TEST_PREFILTER.search(stripped))) and any((_TEST_PREFILTER.search(body) for(_,body) in heredocs))
  written={path for path in raw_redirects if _is_real_tree_write_target(path)}
  wrote_test=any((_looks_like_test_path(path) for path in written))
  s_cwds=m_shell.get('cwds') or[]
  resolved_test_cwd=s_cwds[0] if len(s_cwds)==1 else norm_cwd
  (smf,smb,smd,shp)=_build_test_match_shas(m_shell.get('files') or[],m_shell.get('dirs') or[],bool(m_shell.get('extra_pos')),resolved_test_cwd,ignores=m_shell.get('ignores'),ignore_globs=m_shell.get('ignore_globs'),collection_filtered=bool(m_shell.get('collection_filtered'))) if(has_test_cmd and not ambiguous_shell) else([],[],[],False)
  return {'has_test_cmd':has_test_cmd,'test_clause_count':test_clause_count,'has_other_cmd':has_other_cmd,'ambiguous_shell':ambiguous_shell,'non_executing_flag':non_exec,'pytest_only_in_heredoc':pytest_only_in_heredoc,'runner':runner,'targets':sorted(set(targets_accum))[:32] if not oversized else[],'scope_keys':list(dict.fromkeys(scopes_accum))[:16] if not ambiguous_shell else[],'wrote_test':wrote_test,'tree_modified':bool(written),'induced':_command_has_induced_marker(stripped) if has_test_cmd else False,'match_file_shas':smf,'match_base_shas':smb,'match_dir_shas':smd,'has_pos_filter':shp,'file_subset_filtered':bool(m_shell.get('file_subset_filtered')),'early_abort':bool(m_shell.get('early_abort')),'effective_cwd':resolved_test_cwd,'rootdir':m_shell.get('rootdir')}

def _extract_shell_written_test_tokens(raw_command:Any,base_cwd:str|None)->list[str]:
  if isinstance(raw_command,list):
    if not raw_command:
      return[]
    parts_s=[str(x) for x in raw_command]
    if sum((len(x) for x in parts_s))>MAX_COMMAND_SCAN_CHARS:
      return[]
    if not any(('test' in x.lower() or 'conftest' in x.lower() for x in parts_s)):
      return[]
    if len(parts_s)>=3 and parts_s[1] in {'-c','-lc'} and(parts_s[0].rsplit('/',1)[-1] in {'sh','bash','zsh','dash','ksh'}):
      return _extract_shell_written_test_tokens(parts_s[2],base_cwd)
    (_ck,_cr,_ctc,_ct,_csc,_cne,_cia,cw,_wc,_cu,_ad,_aa)=_inspect_clause(parts_s,is_argv=True,working_cwd=base_cwd,cwd_unknown=base_cwd is None)
    out_av:list[str]=[]
    for p_w in sorted(cw):
      if _is_real_tree_write_target(p_w) and(not any((ch in p_w for ch in('$','`','*','?','[')))):
        tok_w=_edited_test_token(p_w,base_cwd)
        if tok_w:
          _append_bounded_unique(out_av,tok_w,64)
    return out_av
  if not isinstance(raw_command,str) or not raw_command.strip():
    return[]
  probe_low=raw_command[:MAX_HEREDOC_INPUT_CHARS].lower()
  if 'test' not in probe_low and 'conftest' not in probe_low:
    return[]
  (stripped,heredocs,oversized)=_strip_heredocs(raw_command)
  if oversized:
    return[]
  clause_io:list[tuple[list[str],list[int]]]=[]
  (clauses,operators,_lexed_redirects,_hcs,_hve)=_split_shell_clauses_with_redirects(stripped,clause_io_out=clause_io)
  cur_cwd=base_cwd
  cur_unk=base_cwd is None
  top_unc=bool(operators&{';','\n'})
  cand_pairs:list[tuple[str,str|None]]=[]
  p_env:dict[str,str]={}
  e_amb=False
  seen_hdocs:set[int]=set()
  for(c_idx,clause) in enumerate(clauses):
    clause_cwd=None if cur_unk else cur_cwd
    (_ck,_cr,_ctc,_ct,_csc,_cne,_cia,cw,cur_cwd,cur_unk,p_env,e_amb)=_inspect_clause(clause,working_cwd=cur_cwd,cwd_unknown=cur_unk,persisted_env=p_env,env_ambiguous=e_amb,unconditional_seq=top_unc)
    for p_c in sorted(cw):
      cand_pairs.append((p_c,clause_cwd))
    (c_redirs,c_hdocs)=clause_io[c_idx] if c_idx<len(clause_io) else([],[])
    for lr in c_redirs:
      cand_pairs.append((lr,clause_cwd))
    for h_i in c_hdocs:
      seen_hdocs.add(h_i)
      if 0<=h_i<len(heredocs) and _WRITE_CALL.search(heredocs[h_i][1]):
        for bp in _extract_py_paths_linear(heredocs[h_i][1]):
          cand_pairs.append((bp,clause_cwd))
  eff_redir_cwd=None if cur_unk else cur_cwd
  for(h_i,(_h_pref,h_body)) in enumerate(heredocs):
    if h_i not in seen_hdocs and _WRITE_CALL.search(h_body):
      for bp in _extract_py_paths_linear(h_body):
        cand_pairs.append((bp,eff_redir_cwd))
  out_sh:list[str]=[]
  for(raw_p,p_cwd) in cand_pairs:
    if _is_real_tree_write_target(raw_p) and(not any((ch in raw_p for ch in('$','`','*','?','[')))):
      tok_s=_edited_test_token(raw_p,p_cwd)
      if tok_s:
        _append_bounded_unique(out_sh,tok_s,64)
  return out_sh

def _coerce_command_metadata(raw:Mapping[str,Any]|str|list[str],*,cwd:str|None=None)->dict[str,Any]:
  if isinstance(raw,(str,list)):
    return extract_command_metadata(raw,cwd=cwd)
  targets=[str(t) for t in raw.get('targets') or[] if isinstance(t,str) and _CLEAN_TARGET_RE.match(t) and _looks_like_test_path(t.split('::',1)[0])]
  scopes=[str(s) for s in raw.get('scope_keys') or[] if isinstance(s,str) and len(s)<=220]
  runner=raw.get('runner')
  if runner not in('pytest','py.test','test-cache.sh'):
    runner=None
  try:
    tcc=max(0,int(raw.get('test_clause_count',1 if raw.get('has_test_cmd') else 0)))
  except(TypeError,ValueError):
    tcc=1 if raw.get('has_test_cmd') else 0
  out_meta:dict[str,Any]={'has_test_cmd':bool(raw.get('has_test_cmd')),'test_clause_count':tcc,'has_other_cmd':bool(raw.get('has_other_cmd')),'ambiguous_shell':bool(raw.get('ambiguous_shell') or raw.get('has_other_cmd')),'non_executing_flag':bool(raw.get('non_executing_flag')),'pytest_only_in_heredoc':bool(raw.get('pytest_only_in_heredoc')),'runner':runner,'targets':sorted(set(targets))[:32],'scope_keys':scopes[:16],'wrote_test':bool(raw.get('wrote_test')),'prior_test_edit':bool(raw.get('prior_test_edit')),'tree_modified':bool(raw.get('tree_modified')),'induced':bool(raw.get('induced'))}
  if 'has_pos_filter' in raw:
    out_meta['has_pos_filter']=bool(raw.get('has_pos_filter'))
    out_meta['file_subset_filtered']=bool(raw.get('file_subset_filtered'))
    out_meta['early_abort']=bool(raw.get('early_abort'))
    for mk,ml in(('match_file_shas',24),('match_base_shas',12),('match_dir_shas',12)):
      out_meta[mk]=[str(x) for x in(raw.get(mk) or[]) if isinstance(x,str) and len(x)==ml][:32]
  raw_launch_ts=raw.get('launch_ts')
  if isinstance(raw_launch_ts,(int,float)) and(not isinstance(raw_launch_ts,bool)):
    out_meta['launch_ts']=float(raw_launch_ts)
  raw_effective_cwd=raw.get('effective_cwd') or raw.get('_eff_cwd')
  if isinstance(raw_effective_cwd,str) and raw_effective_cwd.strip().startswith('/'):
    out_meta['effective_cwd']=os.path.normpath(raw_effective_cwd.strip())
  raw_rootdir=raw.get('rootdir')
  if isinstance(raw_rootdir,str) and raw_rootdir.strip():
    out_meta['rootdir']=raw_rootdir.strip()
  return out_meta

def _parse_counts(clean_output:str)->tuple[dict[str,int|None],int]:
  matches=_SUMMARY.findall(clean_output)
  counts:dict[str,int|None]={'passed':None,'failed':None,'errors':None}
  if not matches:
    return(counts,0)
  totals={'passed':0,'failed':0,'errors':0}
  seen_keys:set[str]=set()
  for summary in matches:
    for(value,word) in _COUNT.findall(summary):
      key='errors' if word.startswith('error') else word
      if key in totals:
        totals[key]+=int(value)
        seen_keys.add(key)
  for key in seen_keys:
    counts[key]=totals[key]
  return(counts,len(matches))
_LEDGER_FILE_RE=re.compile('^test-ledger-[0-9a-f]{32}\\.json$')
_LEDGER_TMP_RE=re.compile('^\\.test-ledger-[0-9a-f]{32}\\.json\\.\\d+\\.\\d+\\.tmp$')
_CURSOR_FILE_RE=re.compile('^cursor-[0-9a-f]{32}\\.json(?:\\.disabled)?$')
_CURSOR_TMP_RE=re.compile('^\\.cursor-[0-9a-f]{32}\\.json(?:\\.disabled)?\\.\\d+\\.\\d+\\.tmp$')
_CURSOR_LOCK_RE=re.compile('^\\.cursor-[0-9a-f]{32}\\.lck$')

def _resolution_ledger_path(analysis_dir:Path,ledger_scope:str)->Path:
  return analysis_dir/f'test-ledger-{_slot_hash(ledger_scope)}.json'

def _prune_stale_resolution_ledgers(analysis_dir:Path,*,now:float|None=None)->None:
  cur_now=float(now) if now is not None else time.time()
  uid=os.getuid()
  total_dentries=0
  matched_count=0
  try:
    with os.scandir(str(analysis_dir)) as it:
      for dent in it:
        total_dentries+=1
        if total_dentries>4096 or matched_count>=256:
          break
        name=dent.name
        is_ledger_tmp=_LEDGER_TMP_RE.match(name) is not None
        is_ledger=_LEDGER_FILE_RE.match(name) is not None
        if not(is_ledger or is_ledger_tmp):
          continue
        matched_count+=1
        try:
          if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
            continue
          st=dent.stat(follow_symlinks=False)
          if st.st_uid!=uid:
            continue
          ttl_s=3600.0 if is_ledger_tmp else float(RESOLUTION_WINDOW_S)
          if cur_now-float(st.st_mtime)>=ttl_s:
            os.unlink(dent.path)
        except OSError:
          continue
  except OSError:
    return

def _load_resolution_ledger(path:Path,*,now:float|None=None)->dict[str,float]:
  try:
    data=json.loads(path.read_text(encoding='utf-8'))
  except Exception:
    return {}
  if not isinstance(data,dict):
    return {}
  out:dict[str,float]={}
  for(key,value) in data.items():
    if not isinstance(value,(int,float)) or isinstance(value,bool):
      continue
    fval=float(value)
    if now is not None and float(now)-fval>=RESOLUTION_WINDOW_S:
      continue
    out[str(key)]=fval
  if now is not None and data and(not out):
    try:
      path.unlink(missing_ok=True)
    except OSError:
      pass
  return out

def _save_resolution_ledger(path:Path,ledger:dict[str,float])->None:
  try:
    if not ledger:
      path.unlink(missing_ok=True)
    else:
      _write_state(path,ledger)
  except Exception:
    pass
  _prune_stale_resolution_ledgers(path.parent)
_RESOLVED_LEDGER_PREFIX='__resolved__:'

def _apply_ledger_transition(ledger:Mapping[str,float],*,emit_type:str,scope_keys:list[str],now:float|None)->tuple[dict[str,float],float|None]:
  updated=dict(ledger)
  if now is None or not scope_keys:
    return(updated,None)
  now_f=float(now)
  for skey in list(updated.keys()):
    if now_f-updated[skey]>=RESOLUTION_WINDOW_S:
      updated.pop(skey,None)
  if emit_type=='test_failed':
    for skey in scope_keys:
      res_wm=updated.get(f'{_RESOLVED_LEDGER_PREFIX}{skey}')
      if res_wm is not None and now_f<=res_wm:
        continue
      prev_f=updated.get(skey)
      updated[skey]=max(prev_f,now_f) if prev_f is not None else now_f
    return(updated,None)
  if emit_type=='test_passed':
    ages:list[float]=[]
    for skey in list(scope_keys):
      if skey in updated and now_f>=updated[skey]:
        ages.append(now_f-updated.pop(skey))
      res_k=f'{_RESOLVED_LEDGER_PREFIX}{skey}'
      prev_res=updated.get(res_k)
      updated[res_k]=max(prev_res,now_f) if prev_res is not None else now_f
    resolved=round(max(ages),1) if ages else None
    return(updated,resolved)
  return(updated,None)

def classify_test_command(*,command:str|list[str]|Mapping[str,Any],output:str,exit_code:str,slot:str,home:Path|None=None,now:float|None=None,cwd:str|None=None,cache_hit:bool=False,cache_miss:bool|None=None,apply_ledger:bool=True)->dict[str,Any]:
  """Classify one completed shell invocation for external_signal test outcomes."""
  meta=_coerce_command_metadata(command,cwd=cwd)
  result:dict[str,Any]={'emit':'none','kind':None,'suppress_reason':None,'runner':meta['runner'],'passed':None,'failed':None,'errors':None,'targets':list(meta['targets']),'_scope_keys':list(meta['scope_keys']),'tree_modified_in_command':bool(meta['tree_modified']),'resolved_after_s':None}
  if not meta['has_test_cmd']:
    if meta['pytest_only_in_heredoc']:
      result['suppress_reason']='pytest_only_inside_heredoc'
      result['kind']='not_a_test_run'
    result.pop('_scope_keys',None)
    return result
  if meta['non_executing_flag']:
    result['suppress_reason']='non_executing_pytest_flag'
    result['kind']='no_run'
    result.pop('_scope_keys',None)
    return result
  try:
    code_int=int(str(exit_code).strip())
  except(TypeError,ValueError):
    result['suppress_reason']='missing_exit_code'
    result['kind']='no_run'
    result.pop('_scope_keys',None)
    return result
  raw_output=output or ''
  full_clean_head=_ANSI_ESCAPE_RE.sub('',raw_output[:4096])
  clean_output=_ANSI_ESCAPE_RE.sub('',_compact_test_output_preserving_evidence(raw_output))
  if '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in clean_output:
    result['suppress_reason']='oversized_output_prefix_unscanned'
    result['kind']='ambiguous_output'
    result.pop('_scope_keys',None)
    return result
  saw_cache_hit=cache_hit or bool(_TEST_CACHE_HIT_RE.search(full_clean_head) or _TEST_CACHE_HIT_RE.search(clean_output))
  if saw_cache_hit:
    result['suppress_reason']='test_cache_hit'
    result['kind']='no_run'
    result.pop('_scope_keys',None)
    return result
  if meta['runner']=='test-cache.sh' and code_int==0:
    saw_miss=cache_miss if cache_miss is not None else bool(_TEST_CACHE_MISS_RE.search(full_clean_head) or _TEST_CACHE_MISS_RE.search(clean_output))
    if not saw_miss:
      (counts_probe,sum_probe)=_parse_counts(clean_output)
      if sum_probe==0:
        result['suppress_reason']='no_pytest_summary'
      else:
        result['suppress_reason']='test_cache_without_miss_banner'
      result['kind']='no_run'
      result.pop('_scope_keys',None)
      return result
  (counts,summary_count)=_parse_counts(clean_output)
  result.update(counts)
  has_summary=summary_count>0
  has_counted_failure=bool((counts['failed'] or 0)>0 or(counts['errors'] or 0)>0)
  has_explicit_failure=bool(_PYTEST_FAILURE_EVIDENCE.search(clean_output))
  has_clean_pass_summary=bool(has_summary and(not has_counted_failure) and((counts['passed'] or 0)>0))
  if meta['test_clause_count']==1 and(not meta['ambiguous_shell']) and(code_int!=5 and summary_count>1 or(code_int==0 and(has_counted_failure or has_explicit_failure)) or(has_clean_pass_summary and has_explicit_failure)):
    if code_int==0:
      result['suppress_reason']='exit_zero_with_nested_failure_text'
    elif summary_count>1:
      result['suppress_reason']='multiple_pytest_summaries_in_output'
    else:
      result['suppress_reason']='clean_pytest_summary_with_contradictory_failure_text'
    result['kind']='ambiguous_output'
    result.pop('_scope_keys',None)
    return result
  is_failed=has_counted_failure or has_explicit_failure
  if meta['wrote_test']:
    result['kind']='red_step'
    result['suppress_reason']='wrote_test_file_in_same_command'
    result.pop('_scope_keys',None)
    return result
  if meta['induced']:
    result['kind']='induced'
    result['suppress_reason']='explicit_induced_or_controlled_marker'
    result.pop('_scope_keys',None)
    return result
  if meta['ambiguous_shell']:
    result['suppress_reason']='compound_command_with_non_test_clause'
    result['kind']='ambiguous_compound'
    result.pop('_scope_keys',None)
    return result
  if code_int==5:
    result['suppress_reason']='pytest_no_tests_collected'
    result['kind']='no_run'
    result.pop('_scope_keys',None)
    return result
  if is_failed and meta.get('prior_test_edit'):
    result['kind']='red_step'
    result['suppress_reason']='edited_test_first_failure_red_step'
    result.pop('_scope_keys',None)
    return result
  if not is_failed:
    if code_int==5 or _NO_TESTS_RAN_RE.search(clean_output):
      result['suppress_reason']='pytest_no_tests_collected'
      result['kind']='no_run'
      result.pop('_scope_keys',None)
      return result
    if code_int!=0:
      if has_summary:
        result['suppress_reason']='nonzero_exit_with_clean_pytest_summary'
        result['kind']='ambiguous_compound'
      else:
        result['suppress_reason']='nonzero_exit_without_failure_evidence'
        result['kind']='no_run'
      result.pop('_scope_keys',None)
      return result
    if not has_summary:
      result['suppress_reason']='no_pytest_summary'
      result['kind']='no_run'
      result.pop('_scope_keys',None)
      return result
    if(counts['passed'] or 0)<=0:
      result['suppress_reason']='no_passed_tests_recorded'
      result['kind']='no_run'
      result.pop('_scope_keys',None)
      return result
  scope_keys=list(meta['scope_keys'])
  result['kind']='failure' if is_failed else 'pass'
  result['emit']='test_failed' if is_failed else 'test_passed'
  if apply_ledger:
    result.pop('_scope_keys',None)
    if slot and now is not None and scope_keys:
      analysis_root=_analysis_dir(home or Path.home())
      lpath=_resolution_ledger_path(analysis_root,slot)
      cur_ledger=_load_resolution_ledger(lpath,now=float(now))
      (next_ledger,resolved_s)=_apply_ledger_transition(cur_ledger,emit_type=result['emit'],scope_keys=scope_keys,now=now)
      result['resolved_after_s']=resolved_s
      _save_resolution_ledger(lpath,next_ledger)
  return result
MAX_WITHHELD_LEDGER_BYTES=2*1024*1024

def _append_withheld_ledger(*,home:Path,agent_uuid:str,host:str,verdict:Mapping[str,Any],now:float|None=None)->None:
  path=_analysis_dir(home)/'outcome-tracker-withheld.jsonl'
  ts_iso=datetime.fromtimestamp(time.time() if now is None else float(now),timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
  record={'ts':ts_iso,'agent_uuid':agent_uuid,'host':host,'runner':verdict.get('runner'),'kind':verdict.get('kind'),'suppress_reason':verdict.get('suppress_reason'),'passed':verdict.get('passed'),'failed':verdict.get('failed'),'errors':verdict.get('errors'),'targets':list(verdict.get('targets') or[])}
  if verdict.get('dropped_commands') is not None:
    record['dropped_commands']=int(verdict['dropped_commands'])
  try:
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
      st_cur=os.lstat(path)
      if stat.S_ISREG(st_cur.st_mode) and st_cur.st_size>=MAX_WITHHELD_LEDGER_BYTES:
        os.replace(str(path),f'{path}.1')
    except FileNotFoundError:
      pass
    flags=os.O_WRONLY|os.O_CREAT|os.O_APPEND|getattr(os,'O_NOFOLLOW',0)
    fd=os.open(str(path),flags,0o600)
    try:
      os.write(fd,(json.dumps(record,sort_keys=True)+'\n').encode('utf-8'))
    finally:
      os.close(fd)
  except OSError:
    pass

def _entries_with_spans(data:bytes)->list[tuple[int,int,dict[str,Any]]]:
  out:list[tuple[int,int,dict[str,Any]]]=[]
  pos=0
  for raw_line in data.splitlines(keepends=True):
    if not raw_line.endswith(b'\n'):
      break
    next_pos=pos+len(raw_line)
    stripped=raw_line.strip()
    if stripped:
      try:
        parsed=json.loads(stripped)
      except(ValueError,RecursionError):
        parsed=None
      if isinstance(parsed,dict):
        out.append((pos,next_pos,parsed))
      else:
        out.append((pos,next_pos,{'__corrupt_jsonl__':True}))
    pos=next_pos
  return out

def _flatten_codex_args(m:Mapping[str,Any],*,check_proof_conflicts:bool=True)->dict[str,Any]|None:
  flat={k:v for(k,v) in m.items() if k!='kwargs'}
  layer:Mapping[str,Any]=m
  for _ in range(10):
    if 'kwargs' not in layer:
      return flat
    kw=layer.get('kwargs')
    if kw is None or(isinstance(kw,str) and(not kw.strip())):
      return flat
    if isinstance(kw,str) and kw.strip():
      try:
        kw=json.loads(kw)
      except ValueError:
        return None
    if not isinstance(kw,Mapping):
      return None
    if check_proof_conflicts:
      for pk in('client_session_id','continuity_token','agent_uuid'):
        (ov,iv)=(flat.get(pk),kw.get(pk))
        has_o=ov is not None and(not(isinstance(ov,str) and(not ov.strip())))
        has_i=iv is not None and(not(isinstance(iv,str) and(not iv.strip())))
        if has_o and has_i and(not isinstance(ov,str) or not isinstance(iv,str) or ov.strip()!=iv.strip()):
          return None
    flat.update({k:v for(k,v) in kw.items() if k!='kwargs'})
    layer=kw
  return None

def _codex_driver_onboard_call_meta(name:Any,args_raw:Any,*,server_hint:Any=None)->dict[str,str]|None:
  if not isinstance(name,str) or not name.strip():
    return None
  clean=name.strip().casefold()
  matched_tool=''
  args_obj:Any=args_raw
  if isinstance(args_raw,str) and args_raw.strip():
    try:
      args_obj=json.loads(args_raw)
    except ValueError:
      args_obj=None
  if args_obj is None:
    args_obj={}
  if not isinstance(args_obj,Mapping):
    return None
  def _unwrap_codex_use_tool(outer_map:Mapping[str,Any])->tuple[str,dict[str,Any]]|None:
    outer_flat=_flatten_codex_args(outer_map)
    if outer_flat is None:
      return None
    raw_inner_name=str(outer_flat.get('tool_name') or outer_flat.get('name') or '').strip().casefold()
    inner=raw_inner_name
    for pfx in('mcp__','mcp_'):
      if inner.startswith(pfx):
        rest_i=inner[len(pfx):]
        for g_srv in sorted(_CODEX_GOVERNANCE_SERVERS|_AGY_GOVERNANCE_SERVERS,key=len,reverse=True):
          for sep_i in('__','_'):
            t_i=f'{g_srv}{sep_i}'
            if rest_i.startswith(t_i):
              cand_i=rest_i[len(t_i):]
              if cand_i:
                inner=cand_i
                break
          if inner!=raw_inner_name:
            break
    if inner not in _AGY_ONBOARD_TOOLS:
      return None
    inner_args=outer_flat.get('arguments') if 'arguments' in outer_flat else outer_flat.get('args')
    if inner_args is None or(isinstance(inner_args,str) and(not inner_args.strip())):
      inner_args={}
    elif isinstance(inner_args,str) and inner_args.strip():
      try:
        inner_args=json.loads(inner_args)
      except ValueError:
        return None
    if not isinstance(inner_args,Mapping):
      return None
    inner_flat=_flatten_codex_args(inner_args)
    if inner_flat is None:
      return None
    skip_aid=inner=='bind_session'
    for pk in('client_session_id','agent_uuid','continuity_token','agent_id'):
      if pk=='agent_id' and skip_aid:
        continue
      ov=outer_flat.get(pk)
      iv=inner_flat.get(pk)
      if ov is not None and(not isinstance(ov,str)) or(iv is not None and(not isinstance(iv,str))):
        return None
      has_ov=bool(ov and ov.strip())
      has_iv=bool(iv and iv.strip())
      if has_ov and has_iv and(ov.strip()!=iv.strip()):
        return None
    for fwd_pk in('client_session_id','continuity_token','agent_id'):
      if fwd_pk=='agent_id' and skip_aid:
        continue
      outer_v=outer_flat[fwd_pk].strip() if isinstance(outer_flat.get(fwd_pk),str) else ''
      if fwd_pk not in inner_flat and outer_v:
        inner_flat[fwd_pk]=outer_v
    return(inner,inner_flat)
  flat_top=_flatten_codex_args(args_obj)
  if flat_top is None:
    return None
  args_obj=flat_top
  if server_hint is not None and(not isinstance(server_hint,str)):
    return None
  if isinstance(server_hint,str) and server_hint.strip():
    srv=server_hint.strip().casefold()
    if srv not in _CODEX_GOVERNANCE_SERVERS:
      return None
    if clean in _AGY_ONBOARD_TOOLS:
      matched_tool=clean
    elif clean=='use_tool':
      unwrapped=_unwrap_codex_use_tool(args_obj)
      if unwrapped is None:
        return None
      (matched_tool,args_obj)=unwrapped
    elif clean.startswith('mcp__'):
      tag=f'{srv}__'
      rest=clean[len('mcp__'):]
      if rest.startswith(tag):
        suffix=rest[len(tag):]
        if suffix in _AGY_ONBOARD_TOOLS:
          matched_tool=suffix
        elif suffix=='use_tool':
          unwrapped=_unwrap_codex_use_tool(args_obj)
          if unwrapped is None:
            return None
          (matched_tool,args_obj)=unwrapped
    if not matched_tool:
      return None
  if not matched_tool and clean.startswith('mcp__'):
    rest=clean[len('mcp__'):]
    for srv in sorted(_CODEX_GOVERNANCE_SERVERS,key=len,reverse=True):
      tag=f'{srv}__'
      if not rest.startswith(tag):
        continue
      suffix=rest[len(tag):]
      if suffix in _AGY_ONBOARD_TOOLS:
        matched_tool=suffix
        break
      if suffix=='use_tool':
        unwrapped=_unwrap_codex_use_tool(args_obj)
        if unwrapped is None:
          return None
        (matched_tool,args_obj)=unwrapped
        break
  if not matched_tool:
    return None
  spawn_reason=str(args_obj.get('spawn_reason') or '').strip().casefold()
  if spawn_reason=='subagent':
    return None
  raw_req_csid=args_obj.get('client_session_id')
  if raw_req_csid is not None and(not isinstance(raw_req_csid,str)):
    return None
  req_csid=raw_req_csid.strip() if isinstance(raw_req_csid,str) else ''
  has_legacy_resume=bool(matched_tool=='identity' and(_coerce_bool_arg(args_obj.get('resume')) or bool(str(args_obj.get('continuity_token') or '').strip()) or bool(req_csid)))
  out_cmeta={'tool':matched_tool,'requested_csid':req_csid}
  if has_legacy_resume:
    out_cmeta['legacy_identity_resume']='1'
  return out_cmeta

def _is_codex_readonly_identity_lookup(name:Any,args_raw:Any,*,server_hint:Any=None)->bool:
  cmeta=_codex_driver_onboard_call_meta(name,args_raw,server_hint=server_hint)
  if cmeta is None or cmeta.get('tool')!='identity' or cmeta.get('legacy_identity_resume')=='1':
    return False
  args_obj:Any=args_raw
  if isinstance(args_raw,str) and args_raw.strip():
    try:
      args_obj=json.loads(args_raw)
    except ValueError:
      return False
  if not isinstance(args_obj,Mapping):
    return False
  flat_ro=_flatten_codex_args(args_obj,check_proof_conflicts=False)
  if flat_ro is None:
    return False
  flat=flat_ro
  outer_ro_lookup=False
  if 'tool_name' in flat or('name' in flat and('arguments' in flat or 'args' in flat)):
    outer_ro_lookup=bool(str(flat.get('agent_uuid') or '').strip() or str(flat.get('uuid') or '').strip())
    nested=flat.get('arguments') if 'arguments' in flat else flat.get('args')
    if nested is None or(isinstance(nested,str) and(not nested.strip())):
      nested={}
    elif isinstance(nested,str) and nested.strip():
      try:
        nested=json.loads(nested)
      except ValueError:
        nested=None
    if isinstance(nested,Mapping):
      nested_peeled=_flatten_codex_args(nested,check_proof_conflicts=False)
      if nested_peeled is not None:
        flat=nested_peeled
  if _coerce_bool_arg(flat.get('force_new')):
    return False
  return bool(outer_ro_lookup or str(flat.get('name') or '').strip() or str(flat.get('agent_uuid') or '').strip() or str(flat.get('uuid') or '').strip())

def _response_created_new_identity(resp:Mapping[str,Any]|None)->bool:
  return bool(resp is not None and resp.get('_positive_mint') is True)
_CODEX_AUTO_INJECT_TOOLS=tuple(sorted(CODEX_REWRITE_SUFFIXES))

def _codex_governance_call_sent_csid(tool_name:Any,raw_args:Any,*,server_hint:Any=None)->tuple[bool,str,bool]:
  if not isinstance(tool_name,str) or not tool_name.strip():
    return(False,'',False)
  clean=tool_name.strip().casefold()
  matched_tool=''
  if server_hint is not None and(not isinstance(server_hint,str)):
    return(False,'',False)
  if isinstance(server_hint,str) and server_hint.strip():
    srv=server_hint.strip().casefold()
    if srv not in _CODEX_GOVERNANCE_SERVERS:
      return(False,'',False)
    if clean.startswith('mcp__'):
      tag=f'{srv}__'
      rest=clean[len('mcp__'):]
      if not rest.startswith(tag):
        return(False,'',False)
      matched_tool=rest[len(tag):]
    else:
      matched_tool=clean
  elif clean.startswith('mcp__'):
    rest=clean[len('mcp__'):]
    for srv in sorted(_CODEX_GOVERNANCE_SERVERS,key=len,reverse=True):
      tag=f'{srv}__'
      if rest.startswith(tag):
        matched_tool=rest[len(tag):]
        break
  if not matched_tool:
    return(False,'',False)
  args_obj=raw_args
  if isinstance(args_obj,str):
    args_str=args_obj.strip()
    if not args_str:
      args_obj={}
    else:
      try:
        args_obj=json.loads(args_str)
      except ValueError:
        return(True,'',False)
  elif args_obj is None:
    args_obj={}
  if not isinstance(args_obj,Mapping):
    return(True,'',False)
  def _has_proof(m:Mapping[str,Any])->bool:
    return any((isinstance(m.get(pk),str) and bool(m[pk].strip()) or(m.get(pk) is not None and(not isinstance(m.get(pk),str))) for pk in PROOF_FIELDS))
  flat=_flatten_codex_args(args_obj)
  if flat is None:
    return(True,'',False)
  outer_csid=flat['client_session_id'].strip() if isinstance(flat.get('client_session_id'),str) else ''
  if matched_tool=='use_tool':
    inner_raw=flat.get('arguments') if 'arguments' in flat else flat.get('args')
    if isinstance(inner_raw,str) and inner_raw.strip():
      try:
        inner_raw=json.loads(inner_raw)
      except ValueError:
        return(True,'',False)
    elif isinstance(inner_raw,str):
      inner_raw={}
    inner_flat=_flatten_codex_args(inner_raw) if isinstance(inner_raw,Mapping) else {} if inner_raw is None else None
    if inner_flat is None:
      return(True,'',False)
    inner_csid=inner_flat['client_session_id'].strip() if isinstance(inner_flat.get('client_session_id'),str) else ''
    if outer_csid and inner_csid and(outer_csid!=inner_csid):
      return(True,'',False)
    inner_has_csid_key=isinstance(inner_raw,Mapping) and 'client_session_id' in inner_raw or 'client_session_id' in inner_flat
    return(True,inner_csid if inner_has_csid_key else outer_csid,False)
  def _nested_kw_has_proof(m:Mapping[str,Any])->bool:
    cur_layer:Any=m
    for _ in range(10):
      if not isinstance(cur_layer,Mapping) or 'kwargs' not in cur_layer:
        return False
      kw_v=cur_layer.get('kwargs')
      if kw_v is None or(isinstance(kw_v,str) and(not kw_v.strip())):
        return False
      if isinstance(kw_v,str):
        try:
          kw_v=json.loads(kw_v)
        except ValueError:
          return True
      if not isinstance(kw_v,Mapping):
        return True
      if any((pk in kw_v for pk in PROOF_FIELDS)):
        return True
      cur_layer=kw_v
    return True
  auto_inj=bool(matched_tool in _CODEX_AUTO_INJECT_TOOLS and(not _has_proof(args_obj)) and(not _has_proof(flat)) and(not _nested_kw_has_proof(args_obj)))
  return(True,outer_csid,auto_inj)

def _extract_codex_tool_response_text(obj:Any,_depth:int=0)->str:
  if _depth>4:
    return obj if isinstance(obj,str) else ''
  if _depth==0 and any((_binding_json_is_refused(d) for d in _unwrap_json_text_blocks(obj))):
    return ''
  if isinstance(obj,str):
    stripped=obj.strip()
    if stripped and stripped[0] in('{','['):
      try:
        decoded=json.loads(stripped)
      except(ValueError,RecursionError):
        return obj
      if isinstance(decoded,list):
        unwrapped_l=_extract_codex_tool_response_text(decoded,_depth+1)
        return unwrapped_l if unwrapped_l else obj
      if isinstance(decoded,Mapping):
        if decoded.get('isError') is True or decoded.get('is_error') is True or 'Err' in decoded or _binding_json_is_refused(decoded):
          return ''
        str_is_direct_app=any((k in decoded for k in('agent_uuid','uuid','client_session_id','is_new','bound_identity','raw_governance','credentials_withheld','archived','lineage_rejected','lineage_state','lineage_disposition','rebind_refused','identity_status','identity_assurance','identity_context','resumed')))
        str_wrapper_keys=('content','structuredContent','output','result') if str_is_direct_app else('content','structuredContent','output','result','text')
        if any((k in decoded for k in str_wrapper_keys)):
          unwrapped_d=_extract_codex_tool_response_text(decoded,_depth+1)
          return unwrapped_d if unwrapped_d else obj
    return obj
  if isinstance(obj,Mapping):
    if obj.get('isError') is True or obj.get('is_error') is True or 'Err' in obj or _binding_json_is_refused(obj):
      return ''
    is_direct_app=any((k in obj for k in('agent_uuid','uuid','client_session_id','is_new','bound_identity','raw_governance','refused','resume_failed','unbound_reason','surface_context','credentials_withheld','archived','lineage_rejected','lineage_state','lineage_disposition','rebind_refused','identity_status','identity_assurance','identity_context','resumed')))
    combined_parts:list[str]=[]
    if is_direct_app:
      try:
        combined_parts.append(json.dumps({k:v for(k,v) in obj.items() if k not in('structuredContent','content','output','result')}))
      except(TypeError,ValueError):
        pass
    if isinstance(obj.get('structuredContent'),(Mapping,list,str)):
      unwrapped_sc=_extract_codex_tool_response_text(obj['structuredContent'],_depth+1)
      if unwrapped_sc:
        combined_parts.append(unwrapped_sc)
    content=obj.get('content')
    if isinstance(content,list):
      for it in content:
        if isinstance(it,Mapping) and isinstance(it.get('text'),str):
          p=_extract_codex_tool_response_text(it.get('text'),_depth+1)
        elif isinstance(it,(Mapping,list,str)):
          p=_extract_codex_tool_response_text(it,_depth+1)
        else:
          p=''
        if p:
          combined_parts.append(p)
    elif isinstance(content,(Mapping,str)):
      unwrapped_c=_extract_codex_tool_response_text(content,_depth+1)
      if unwrapped_c:
        combined_parts.append(unwrapped_c)
    wrapper_keys=('output','result') if is_direct_app else('output','result','text')
    for key in wrapper_keys:
      val=obj.get(key)
      if isinstance(val,(str,Mapping,list)):
        unwrapped_v=_extract_codex_tool_response_text(val,_depth+1)
        if unwrapped_v:
          combined_parts.append(unwrapped_v)
    if combined_parts:
      return '\n'.join(combined_parts)
    try:
      return json.dumps(dict(obj))
    except(TypeError,ValueError):
      return ''
  if isinstance(obj,list):
    parts=[_extract_codex_tool_response_text(x,_depth+1) for x in obj]
    return '\n'.join((p for p in parts if p))
  return ''

def _binding_json_is_refused(raw_obj:Mapping[str,Any])->bool:
  canon=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),Mapping) else {}
  raw_surf=raw_obj.get('surface_context') if isinstance(raw_obj.get('surface_context'),Mapping) else {}
  canon_surf=canon.get('surface_context') if isinstance(canon.get('surface_context'),Mapping) else {}
  if raw_obj.get('_outer_envelope_failed') is True or canon.get('_outer_envelope_failed') is True or raw_obj.get('refused') is True or(canon.get('refused') is True) or(raw_obj.get('resume_failed') is True) or(canon.get('resume_failed') is True) or(raw_obj.get('bound') is False) or(canon.get('bound') is False) or(raw_obj.get('rebound') is False) or(canon.get('rebound') is False) or(raw_obj.get('success') is False) or(canon.get('success') is False) or bool(raw_obj.get('rebind_refused') or canon.get('rebind_refused')) or(raw_obj.get('isError') is True) or(raw_obj.get('is_error') is True) or(canon.get('isError') is True) or(canon.get('is_error') is True) or isinstance(raw_obj.get('unbound_reason'),Mapping) or isinstance(canon.get('unbound_reason'),Mapping) or(str(raw_obj.get('identity_status') or '').strip().lower()=='unbound') or(str(canon.get('identity_status') or '').strip().lower()=='unbound') or bool(str(raw_surf.get('resume_rejected_reason') or '').strip()) or bool(str(canon_surf.get('resume_rejected_reason') or '').strip()) or bool(str(raw_obj.get('error_code') or '').strip()) or bool(str(canon.get('error_code') or '').strip()):
    return True
  refused_statuses={'rebind_refused','duplicate_mint_refused','refused','error'}
  for raw_st in(raw_obj.get('status'),canon.get('status')):
    if str(raw_st or '').strip().lower() in refused_statuses:
      return True
  return False

def _parse_valid_binding_json_lines(text:str,*,fallback_csid:str='',allow_empty_csid:bool=False,tool_hint:str='')->dict[str,Any]|None:
  if not text:
    return None
  decoded_objs=_extract_top_level_json_dicts(text)
  if not decoded_objs:
    return None
  for raw_obj in decoded_objs:
    if _binding_json_is_refused(raw_obj):
      return None
    chk_canon=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),dict) else {}
    if raw_obj.get('_has_surrounding_prose') is True or chk_canon.get('_has_surrounding_prose') is True:
      return None
    if('bound_identity' in raw_obj and raw_obj['bound_identity'] is not None and(not isinstance(raw_obj['bound_identity'],dict))) or('bound_identity' in chk_canon and chk_canon['bound_identity'] is not None and(not isinstance(chk_canon['bound_identity'],dict))):
      return None
    chk_bound_id=raw_obj.get('bound_identity') if isinstance(raw_obj.get('bound_identity'),dict) else {}
    chk_canon_bound_id=chk_canon.get('bound_identity') if isinstance(chk_canon.get('bound_identity'),dict) else {}
    chk_uuids=[v.strip() for v in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),chk_canon.get('agent_uuid'),chk_canon.get('uuid'),chk_bound_id.get('agent_uuid'),chk_bound_id.get('uuid'),chk_canon_bound_id.get('agent_uuid'),chk_canon_bound_id.get('uuid')) if isinstance(v,str) and v.strip()]
    if len(set(chk_uuids))>1:
      return None
    chk_csids=[v.strip() for v in(raw_obj.get('client_session_id'),chk_canon.get('client_session_id'),chk_bound_id.get('client_session_id'),chk_canon_bound_id.get('client_session_id')) if isinstance(v,str) and v.strip()]
    if len(set(chk_csids))>1:
      return None
  parsed_results:list[dict[str,Any]]=[]
  extra_uuids:set[str]=set()
  extra_csids:set[str]=set()
  saw_bad_id_type=False
  csidless_non_binding=False
  csidless_pos_mint=False
  csidless_not_new=False
  csidless_weak=False
  csidless_lineage_rej=False
  csidless_archived=False
  csidless_resumed_false=False
  for raw_obj in decoded_objs:
    canon_pre=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),dict) else {}
    bound_id_pre=raw_obj.get('bound_identity') if isinstance(raw_obj.get('bound_identity'),dict) else {}
    canon_bound_pre=canon_pre.get('bound_identity') if isinstance(canon_pre.get('bound_identity'),dict) else {}
    pre_succ=raw_obj.get('success')
    if pre_succ is None:
      pre_succ=canon_pre.get('success',True)
    if pre_succ is True:
      for(src_pre,k_pre) in((raw_obj,'agent_uuid'),(raw_obj,'uuid'),(canon_pre,'agent_uuid'),(canon_pre,'uuid'),(bound_id_pre,'agent_uuid'),(bound_id_pre,'uuid'),(canon_bound_pre,'agent_uuid'),(canon_bound_pre,'uuid'),(raw_obj,'client_session_id'),(canon_pre,'client_session_id'),(bound_id_pre,'client_session_id'),(canon_bound_pre,'client_session_id')):
        if k_pre in src_pre and src_pre[k_pre] is not None and(not isinstance(src_pre[k_pre],str)):
          saw_bad_id_type=True
      for raw_u_cand in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),canon_pre.get('agent_uuid'),canon_pre.get('uuid'),bound_id_pre.get('agent_uuid'),bound_id_pre.get('uuid'),canon_bound_pre.get('agent_uuid'),canon_bound_pre.get('uuid')):
        if isinstance(raw_u_cand,str) and _UUID_RE.fullmatch(raw_u_cand.strip()):
          extra_uuids.add(raw_u_cand.strip())
      for raw_c_cand in(raw_obj.get('client_session_id'),canon_pre.get('client_session_id'),bound_id_pre.get('client_session_id'),canon_bound_pre.get('client_session_id')):
        if isinstance(raw_c_cand,str) and raw_c_cand.strip():
          extra_csids.add(raw_c_cand.strip())
      pre_id_status=str(raw_obj.get('identity_status') or canon_pre.get('identity_status') or '').strip().lower()
      pre_st_o=str(raw_obj.get('identity_status') or '').strip().lower()
      pre_st_c=str(canon_pre.get('identity_status') or '').strip().lower()
      if pre_st_o and pre_st_c and(pre_st_o!=pre_st_c):
        return None
      pre_id_status=pre_st_o or pre_st_c
      if(isinstance(raw_obj.get('is_new'),bool) and isinstance(canon_pre.get('is_new'),bool) and(raw_obj.get('is_new')!=canon_pre.get('is_new'))) or(isinstance(raw_obj.get('resumed'),bool) and isinstance(canon_pre.get('resumed'),bool) and(raw_obj.get('resumed')!=canon_pre.get('resumed'))):
        return None
      pre_created=bool(raw_obj.get('_outer_claims_created') is True or raw_obj.get('is_new') is True or canon_pre.get('is_new') is True or pre_id_status=='created')
      if pre_created and bool(raw_obj.get('_outer_claims_not_new') is True or raw_obj.get('is_new') is False or canon_pre.get('is_new') is False or raw_obj.get('resumed') is True or canon_pre.get('resumed') is True or pre_id_status=='resumed'):
        return None
      pre_id_ctx=raw_obj.get('identity_context') if isinstance(raw_obj.get('identity_context'),dict) else {}
      pre_canon_ctx=canon_pre.get('identity_context') if isinstance(canon_pre.get('identity_context'),dict) else {}
      pre_assur=[d for d in(raw_obj.get('identity_assurance'),canon_pre.get('identity_assurance'),pre_id_ctx.get('identity_assurance'),pre_canon_ctx.get('identity_assurance')) if isinstance(d,dict)]
      pre_weak=bool(raw_obj.get('_outer_weak_assurance') is True or any((d.get('caller_proven') is False or str(d.get('proof_origin') or '').strip().lower()=='server_inferred' or str(d.get('tier') or '').strip().lower()=='weak' for d in pre_assur)))
      pre_withheld=bool(raw_obj.get('credentials_withheld') or canon_pre.get('credentials_withheld'))
      pre_arch=bool(raw_obj.get('archived') or canon_pre.get('archived') or pre_id_status=='archived')
      pre_res_false=bool(raw_obj.get('_outer_resumed_false') is True or((raw_obj.get('resumed') is False or canon_pre.get('resumed') is False) and(not pre_created)))
      pre_summary=raw_obj.get('state_summary') if isinstance(raw_obj.get('state_summary'),dict) else {}
      pre_canon_sum=canon_pre.get('state_summary') if isinstance(canon_pre.get('state_summary'),dict) else {}
      pre_lin_st=str(raw_obj.get('lineage_state') or canon_pre.get('lineage_state') or pre_summary.get('lineage_state') or pre_canon_sum.get('lineage_state') or raw_obj.get('lineage_disposition') or canon_pre.get('lineage_disposition') or '').strip().lower()
      pre_lin_rej=pre_lin_st.startswith('rejected') or pre_lin_st in {'denied','invalid','failed','error'} or bool(raw_obj.get('lineage_rejected') or canon_pre.get('lineage_rejected'))
      has_pre_signal=bool(any((isinstance(v,str) and _UUID_RE.fullmatch(v.strip()) for v in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),canon_pre.get('agent_uuid'),canon_pre.get('uuid'),bound_id_pre.get('agent_uuid'),bound_id_pre.get('uuid'),canon_bound_pre.get('agent_uuid'),canon_bound_pre.get('uuid')))) or pre_withheld or pre_arch or pre_res_false or pre_id_status or pre_assur or pre_lin_rej)
      if has_pre_signal:
        csidless_non_binding=csidless_non_binding or bool(pre_withheld or pre_arch or pre_res_false)
        csidless_pos_mint=csidless_pos_mint or bool(pre_created and not(pre_withheld or pre_arch or pre_res_false))
        csidless_not_new=csidless_not_new or bool(raw_obj.get('is_new') is False or canon_pre.get('is_new') is False or raw_obj.get('resumed') is True or canon_pre.get('resumed') is True or pre_id_status=='resumed')
        csidless_weak=csidless_weak or pre_weak
        csidless_lineage_rej=csidless_lineage_rej or pre_lin_rej
        csidless_archived=csidless_archived or pre_arch
        csidless_resumed_false=csidless_resumed_false or bool(pre_res_false or raw_obj.get('is_new') is False or canon_pre.get('is_new') is False)
    parsed=_parse_onboard_json_lines(json.dumps(raw_obj),fallback_csid=fallback_csid,allow_bound_identity=tool_hint=='bind_session')
    if parsed is not None:
      parsed_results.append(parsed)
      continue
    if allow_empty_csid:
      canon=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),dict) else {}
      obs_bi_e=raw_obj.get('bound_identity') if isinstance(raw_obj.get('bound_identity'),dict) else {}
      obs_cbi_e=canon.get('bound_identity') if isinstance(canon.get('bound_identity'),dict) else {}
      bound_id=obs_bi_e if tool_hint=='bind_session' else {}
      canon_bound_id=obs_cbi_e if tool_hint=='bind_session' else {}
      bad_id_field=False
      for(src_m,k_id) in((raw_obj,'agent_uuid'),(raw_obj,'uuid'),(canon,'agent_uuid'),(canon,'uuid'),(obs_bi_e,'agent_uuid'),(obs_bi_e,'uuid'),(obs_cbi_e,'agent_uuid'),(obs_cbi_e,'uuid'),(raw_obj,'client_session_id'),(canon,'client_session_id'),(obs_bi_e,'client_session_id'),(obs_cbi_e,'client_session_id')):
        if k_id in src_m and src_m[k_id] is not None and(not isinstance(src_m[k_id],str)):
          bad_id_field=True
          break
      if bad_id_field:
        continue
      exp_c_vals=[v.strip() for v in(raw_obj.get('client_session_id'),canon.get('client_session_id'),obs_bi_e.get('client_session_id'),obs_cbi_e.get('client_session_id')) if isinstance(v,str) and v.strip()]
      if exp_c_vals:
        continue
      has_err=bool(str(raw_obj.get('error') or canon.get('error') or raw_obj.get('lineage_error') or canon.get('lineage_error') or '').strip())
      if has_err:
        continue
      id_status=str(raw_obj.get('identity_status') or canon.get('identity_status') or '').strip().lower()
      id_ctx_d=raw_obj.get('identity_context') if isinstance(raw_obj.get('identity_context'),dict) else {}
      canon_id_ctx_d=canon.get('identity_context') if isinstance(canon.get('identity_context'),dict) else {}
      assur_list=[d for d in(raw_obj.get('identity_assurance'),canon.get('identity_assurance'),id_ctx_d.get('identity_assurance'),canon_id_ctx_d.get('identity_assurance')) if isinstance(d,dict)]
      prim_assur=assur_list[0] if assur_list else {}
      assur_weak=bool(raw_obj.get('_outer_weak_assurance') is True or any((d.get('caller_proven') is False or str(d.get('proof_origin') or '').strip().lower()=='server_inferred' or str(d.get('tier') or '').strip().lower()=='weak' for d in assur_list)))
      creds_withheld=bool(raw_obj.get('credentials_withheld') or canon.get('credentials_withheld'))
      archived_r=bool(raw_obj.get('archived') or canon.get('archived') or id_status=='archived')
      raw_created_r=bool(raw_obj.get('is_new') is True or canon.get('is_new') is True or id_status=='created')
      resumed_false_r=bool(raw_obj.get('_outer_resumed_false') is True or((raw_obj.get('resumed') is False or canon.get('resumed') is False) and(not raw_created_r)))
      non_binding_r=bool(creds_withheld or archived_r or resumed_false_r)
      pos_mint_r=bool(not non_binding_r and raw_created_r)
      explicit_unproven_r=bool(non_binding_r or(assur_weak and(not pos_mint_r)))
      res_src_r=str(raw_obj.get('session_resolution_source') or canon.get('session_resolution_source') or prim_assur.get('session_source') or '').strip().lower()
      server_proven_r=bool(not non_binding_r and(not assur_weak) and(any((d.get('caller_proven') is True or str(d.get('tier') or '').strip().lower()=='strong' for d in assur_list)) or raw_obj.get('rebound') is True or canon.get('rebound') is True or(res_src_r in {'continuity_token','explicit_client_session_id','explicit_client_session_id_scoped'})))
      bound_ok_r=bool(not non_binding_r and(not assur_weak) and(raw_obj.get('bound') is True or canon.get('bound') is True) and(not bool(raw_obj.get('rebind_refused') or canon.get('rebind_refused'))))
      if tool_hint=='bind_session':
        pos_ok=not non_binding_r and(not assur_weak) and(bound_ok_r or raw_obj.get('rebound') is True or canon.get('rebound') is True)
      elif tool_hint=='identity':
        pos_ok=not non_binding_r and(pos_mint_r or server_proven_r)
      else:
        pos_ok=not non_binding_r and(pos_mint_r or server_proven_r or bound_ok_r or(not assur_weak and bool(bound_id)))
      if not pos_ok:
        continue
      exp_u_vals=[str(v).strip() for v in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),canon.get('agent_uuid'),canon.get('uuid'),bound_id.get('agent_uuid'),bound_id.get('uuid'),canon_bound_id.get('agent_uuid'),canon_bound_id.get('uuid')) if isinstance(v,str) and v.strip()]
      if len(set(exp_u_vals))>1:
        return None
      u_val=exp_u_vals[0] if exp_u_vals else ''
      if _UUID_RE.fullmatch(u_val):
        summary_d=raw_obj.get('state_summary') if isinstance(raw_obj.get('state_summary'),dict) else {}
        canon_summary_d=canon.get('state_summary') if isinstance(canon.get('state_summary'),dict) else {}
        lineage_st=str(raw_obj.get('lineage_state') or canon.get('lineage_state') or summary_d.get('lineage_state') or canon_summary_d.get('lineage_state') or raw_obj.get('lineage_disposition') or canon.get('lineage_disposition') or '').strip().lower()
        lineage_rej=lineage_st.startswith('rejected') or lineage_st in {'denied','invalid','failed','error'} or bool(raw_obj.get('lineage_rejected') or canon.get('lineage_rejected'))
        is_new_v=raw_obj.get('is_new') if 'is_new' in raw_obj else canon.get('is_new')
        if is_new_v is None and(not non_binding_r):
          if id_status=='created':
            is_new_v=True
          elif raw_obj.get('resumed') is True or canon.get('resumed') is True or id_status=='resumed':
            is_new_v=False
        parsed_results.append({'uuid':u_val,'client_session_id':fallback_csid.strip(),'_is_new':is_new_v,'_identity_status':id_status,'_positive_mint':pos_mint_r,'_server_proven_identity':server_proven_r,'_explicitly_unproven':explicit_unproven_r,'_non_binding':non_binding_r,'_bound_ok':bound_ok_r,'_lineage_rejected':lineage_rej})
  if not parsed_results:
    return None
  chosen_res=dict(parsed_results[0])
  if saw_bad_id_type or any((u!=chosen_res['uuid'] for u in extra_uuids)):
    return None
  chosen_csid=str(chosen_res.get('client_session_id') or '').strip()
  if len(extra_csids)>1 or(chosen_csid and any((c!=chosen_csid for c in extra_csids))) or(not chosen_csid and bool(extra_csids)):
    return None
  for alt in parsed_results[1:]:
    if alt['uuid']!=chosen_res['uuid']:
      return None
    ch_cr=bool(chosen_res.get('_positive_mint') or chosen_res.get('_is_new') is True or chosen_res.get('_identity_status')=='created')
    al_cr=bool(alt.get('_positive_mint') or alt.get('_is_new') is True or alt.get('_identity_status')=='created')
    ch_nn=bool(chosen_res.get('_is_new') is False or chosen_res.get('_identity_status')=='resumed')
    al_nn=bool(alt.get('_is_new') is False or alt.get('_identity_status')=='resumed')
    if(ch_cr and al_nn) or(al_cr and ch_nn):
      return None
    alt_csid=str(alt.get('client_session_id') or '').strip()
    if chosen_csid and alt_csid and(alt_csid!=chosen_csid):
      return None
    if not chosen_csid and alt_csid:
      chosen_csid=alt_csid
      chosen_res['client_session_id']=alt_csid
    if alt.get('_lineage_rejected'):
      chosen_res['_lineage_rejected']=True
    if alt.get('_non_binding'):
      chosen_res['_non_binding']=True
    if alt.get('_explicitly_unproven'):
      chosen_res['_explicitly_unproven']=True
    chosen_res['_positive_mint']=bool(not chosen_res.get('_non_binding') and chosen_res.get('_positive_mint') and alt.get('_positive_mint'))
    chosen_res['_server_proven_identity']=bool(not chosen_res.get('_non_binding') and(not chosen_res.get('_explicitly_unproven')) and chosen_res.get('_server_proven_identity') and alt.get('_server_proven_identity'))
    chosen_res['_bound_ok']=bool(not chosen_res.get('_non_binding') and(not chosen_res.get('_explicitly_unproven')) and chosen_res.get('_bound_ok') and alt.get('_bound_ok'))
    if chosen_res.get('_is_new')!=alt.get('_is_new'):
      chosen_res['_is_new']=False if chosen_res.get('_is_new') is False or alt.get('_is_new') is False else None
    if chosen_res.get('_identity_status')!=alt.get('_identity_status'):
      if chosen_res.get('_non_binding') and 'archived' in(chosen_res.get('_identity_status'),alt.get('_identity_status')):
        chosen_res['_identity_status']='archived'
      elif not chosen_res['_positive_mint'] and chosen_res.get('_identity_status')=='created':
        chosen_res['_identity_status']=str(alt.get('_identity_status') or '')
  if csidless_lineage_rej:
    chosen_res['_lineage_rejected']=True
    if chosen_res.get('_used_fallback_csid'):
      return None
  if csidless_non_binding:
    chosen_res['_non_binding']=True
    chosen_res['_explicitly_unproven']=True
    chosen_res['_positive_mint']=False
    chosen_res['_server_proven_identity']=False
    chosen_res['_bound_ok']=False
    if csidless_archived:
      chosen_res['_identity_status']='archived'
    elif chosen_res.get('_identity_status')=='created':
      chosen_res['_identity_status']=''
  if(csidless_not_new and bool(chosen_res.get('_positive_mint') or chosen_res.get('_is_new') is True or chosen_res.get('_identity_status')=='created')) or(csidless_pos_mint and bool(chosen_res.get('_is_new') is False or chosen_res.get('_identity_status')=='resumed')):
    return None
  if csidless_resumed_false and chosen_res.get('_is_new') is not False:
    chosen_res['_is_new']=False
    chosen_res['_positive_mint']=False
  if csidless_weak:
    if not chosen_res.get('_positive_mint'):
      chosen_res['_explicitly_unproven']=True
    chosen_res['_server_proven_identity']=False
    chosen_res['_bound_ok']=False
  return chosen_res

def _extract_valid_agy_binding_response(entry:Mapping[str,Any],transcript_path:str,*,fallback_csid:str='',allow_empty_csid:bool=False,tool_hint:str='')->dict[str,Any]|None:
  if entry.get('status') in('RUNNING','ERROR') or entry.get('error'):
    return None
  content=str(entry.get('content') or '')
  if not content.strip():
    return None
  (is_spilled,spilled_text)=_read_agy_full_spilled_text(content,transcript_path)
  if is_spilled:
    if spilled_text is None:
      return None
    effective_content=spilled_text
  else:
    effective_content=content
  for raw_obj in _extract_top_level_json_dicts(effective_content):
    if _binding_json_is_refused(raw_obj):
      return None
  step_ts=_extract_agy_step_timestamp_iso(entry)
  resp=_parse_onboard_json_lines(effective_content,fallback_csid=fallback_csid,allow_bound_identity=tool_hint=='bind_session')
  if resp is not None:
    if step_ts:
      resp['_step_bound_at']=step_ts
    return resp
  if allow_empty_csid:
    empty_resp=_parse_valid_binding_json_lines(effective_content,fallback_csid=fallback_csid,allow_empty_csid=True,tool_hint=tool_hint)
    if empty_resp is not None and step_ts:
      empty_resp['_step_bound_at']=step_ts
    return empty_resp
  return None
_SIBLING_AMBIGUOUS_TAG='|sibling_ambiguous'
_EVICTION_TAINT_TAG='|evicted'

def _predates_auto_origin_cutoff(evt_ts:float|None,evt_has_subsec:bool,*,is_auto_origin:bool,refusal_cutoff_ts:float|None,last_target_bind_ts:float|None,initial_auto_scan:bool=False)->bool:
  if not is_auto_origin or refusal_cutoff_ts is None or(last_target_bind_ts is not None and last_target_bind_ts>=refusal_cutoff_ts) or(evt_ts is None):
    return False
  if evt_has_subsec:
    return evt_ts<refusal_cutoff_ts
  floor_cut=float(math.floor(refusal_cutoff_ts))
  if initial_auto_scan:
    return evt_ts<=floor_cut
  return evt_ts<floor_cut

def _is_positive_target_gov_response(raw_out:Any,*,target_agent_uuid:str,target_csid:str,input_matched_target_csid:bool)->bool:
  if not target_csid:
    return False
  cand_objs=_extract_dead_binding_transport_objs(raw_out)
  if not cand_objs:
    return False
  try:
    from stale_binding import _unwrap_mcp_envelope as _gov_unwrap
  except Exception:
    _gov_unwrap=None
  saw_positive=False
  for obj in cand_objs:
    d=_gov_unwrap(obj) if _gov_unwrap is not None else obj
    if not isinstance(d,Mapping):
      continue
    if _binding_json_is_refused(d) or d.get('error') or d.get('error_code'):
      return False
    d_bi=d.get('bound_identity') if isinstance(d.get('bound_identity'),Mapping) else {}
    for cand_u_v in(d.get('agent_uuid'),d.get('uuid'),d_bi.get('agent_uuid'),d_bi.get('uuid')):
      u_s=str(cand_u_v or '').strip()
      if u_s and target_agent_uuid and(u_s!=target_agent_uuid):
        return False
    for cand_c_v in(d.get('client_session_id'),d.get('session_key'),d_bi.get('client_session_id'),d_bi.get('session_key')):
      c_s=str(cand_c_v or '').strip()
      if c_s and c_s!=target_csid:
        return False
    resp_u=str(d.get('agent_uuid') or d.get('uuid') or d_bi.get('agent_uuid') or d_bi.get('uuid') or '').strip()
    resp_c=str(d.get('client_session_id') or d.get('session_key') or '').strip()
    positive_marker=bool(d.get('success') is True or d.get('status') in('ok','proceed','guide','pause','recorded') or isinstance(d.get('verdict'),str) or isinstance(d.get('metrics'),Mapping) or isinstance(d.get('coherence'),(int,float)))
    if positive_marker and bool(target_agent_uuid and resp_u==target_agent_uuid) and(resp_c==target_csid or input_matched_target_csid):
      saw_positive=True
  return saw_positive

def _csid_sha(val:str)->str:
  clean=(val or '').strip()
  return hashlib.sha256(clean.encode('utf-8')).hexdigest()[:32] if clean else ''

def _pair_csid_token(val:str)->str:
  clean=(val or '').strip()
  if not clean:
    return ''
  if clean.startswith('sha256:') and len(clean)==39:
    return clean[7:]
  return _csid_sha(clean)
_PREFIX_BLOCK_BYTES=64*1024*1024

class _PrefixHashDeadlineExceeded(Exception):
  def __init__(self,pos:int,partial_sha:str)->None:
    super().__init__('prefix hash deadline exceeded')
    self.pos=pos
    self.partial_sha=partial_sha

class _PrefixVerifyDeferred(Exception):
  def __init__(self,next_block:int,blocks:list[str],head_sha:str='',dirty_before:int=0,mtime_ns:int=0,ctime_ns:int=0,file_size:int=0)->None:
    super().__init__('prefix block verification deferred')
    self.next_block=next_block
    self.blocks=blocks
    self.head_sha=head_sha
    self.dirty_before=dirty_before
    self.mtime_ns=mtime_ns
    self.ctime_ns=ctime_ns
    self.file_size=file_size
_PREFIX_SHA_MEMO:dict[tuple[int,int,int,int,int],str]={}
_PREFIX_HASHER_CACHE:dict[tuple[int,int,int,int],tuple[int,Any]]={}
_REWIND_BLOCKS_MEMO:dict[int,list[str]]={}
_PREFIX_MEMO_DEPTH=0

def _combine_block_shas(blocks:list[str])->str:
  if not blocks:
    return ''
  if len(blocks)==1:
    return blocks[0]
  return hashlib.sha256(':'.join(blocks).encode('ascii')).hexdigest()[:32]

def _valid_block_shas_for_offset(raw_blocks:Any,offset:int,expected_sha:str)->list[str]|None:
  if offset<=0 or not expected_sha or expected_sha.startswith('partial:'):
    return None
  b_sz=max(4096,int(_PREFIX_BLOCK_BYTES))
  need=(offset+b_sz-1)//b_sz
  if isinstance(raw_blocks,list) and len(raw_blocks)==need and all((isinstance(x,str) and len(x)==32 for x in raw_blocks)):
    if _combine_block_shas(raw_blocks)==expected_sha:
      return list(raw_blocks)
  if need==1 and len(expected_sha)==32:
    return[expected_sha]
  return None

def _fd_range_sha256(fd:int,start_pos:int,end_pos:int,*,deadline:float|None=None,allow_abort:bool=False,allow_immediate_abort:bool=False)->str:
  if end_pos<=start_pos:
    return ''
  if start_pos==0 and(not allow_abort):
    return _fd_prefix_sha256(fd,end_pos,deadline=deadline,allow_immediate_abort=allow_immediate_abort)
  hasher=hashlib.sha256()
  pos=start_pos
  saw=False
  eff_dl=(deadline if allow_immediate_abort else max(deadline,time.monotonic()+0.15)) if deadline is not None else None
  min_span=0 if allow_immediate_abort else 262144 if allow_abort else 4*1024*1024
  while pos<end_pos:
    if eff_dl is not None and(allow_abort or allow_immediate_abort) and(pos-start_pos>=min_span) and(time.monotonic()>=eff_dl):
      raise _PrefixHashDeadlineExceeded(pos,hasher.copy().hexdigest()[:32] if saw and start_pos==0 else '')
    step=min(262144,end_pos-pos)
    chunk=_read_range(fd,pos,pos+step)
    if not chunk:
      break
    saw=True
    hasher.update(chunk)
    pos+=len(chunk)
    if len(chunk)<step:
      break
  return hasher.hexdigest()[:32] if saw and pos==end_pos else ''

def _fd_prefix_sha256(fd:int,end_offset:int,*,deadline:float|None=None,allow_immediate_abort:bool=False)->str:
  if end_offset<=0:
    return ''
  file_key:tuple[int,int,int,int]|None=None
  memo_key:tuple[int,int,int,int,int]|None=None
  hasher=hashlib.sha256()
  saw_bytes=False
  pos=0
  if _PREFIX_MEMO_DEPTH>0:
    try:
      st=os.fstat(fd)
      if stat.S_ISREG(st.st_mode) and st.st_size>=end_offset:
        file_key=(st.st_dev,st.st_ino,st.st_mtime_ns,st.st_size)
        memo_key=(file_key[0],file_key[1],file_key[2],file_key[3],end_offset)
        hit=_PREFIX_SHA_MEMO.get(memo_key)
        if hit is not None:
          return hit
        res_entry=_PREFIX_HASHER_CACHE.get(file_key)
        if res_entry is not None and 0<res_entry[0]<=end_offset:
          pos=res_entry[0]
          hasher=res_entry[1].copy()
          saw_bytes=True
    except OSError:
      file_key=None
      memo_key=None
  eff_dl=(deadline if allow_immediate_abort else max(deadline,time.monotonic()+0.15)) if deadline is not None else None
  min_abort_pos=0 if allow_immediate_abort else 4*1024*1024
  while pos<end_offset:
    if eff_dl is not None and pos>=min_abort_pos and(time.monotonic()>=eff_dl):
      if file_key is not None and saw_bytes and(pos>0):
        if len(_PREFIX_HASHER_CACHE)>=16:
          _PREFIX_HASHER_CACHE.pop(next(iter(_PREFIX_HASHER_CACHE)))
        _PREFIX_HASHER_CACHE[file_key]=(pos,hasher.copy())
      raise _PrefixHashDeadlineExceeded(pos,hasher.copy().hexdigest()[:32] if saw_bytes and pos>0 else '')
    step=min(262144,end_offset-pos)
    chunk=_read_range(fd,pos,pos+step)
    if not chunk:
      break
    saw_bytes=True
    hasher.update(chunk)
    pos+=len(chunk)
    if len(chunk)<step:
      break
  digest=hasher.hexdigest()[:32] if saw_bytes else ''
  if memo_key is not None and file_key is not None and digest and(pos==end_offset):
    if len(_PREFIX_SHA_MEMO)>=32:
      _PREFIX_SHA_MEMO.pop(next(iter(_PREFIX_SHA_MEMO)))
    _PREFIX_SHA_MEMO[memo_key]=digest
    prev_h=_PREFIX_HASHER_CACHE.get(file_key)
    if prev_h is None or end_offset>=prev_h[0]:
      if len(_PREFIX_HASHER_CACHE)>=16 and file_key not in _PREFIX_HASHER_CACHE:
        _PREFIX_HASHER_CACHE.pop(next(iter(_PREFIX_HASHER_CACHE)))
      _PREFIX_HASHER_CACHE[file_key]=(end_offset,hasher.copy())
  return digest

def _fd_compute_block_shas(fd:int,end_offset:int,file_size:int,*,known_full_blocks:list[str]|None=None,deadline:float|None=None,allow_partial:bool=True)->tuple[str,list[str]]:
  if end_offset<=0:
    return('',[])
  b_sz=max(4096,int(_PREFIX_BLOCK_BYTES))
  num_segs=(end_offset+b_sz-1)//b_sz
  if num_segs==1:
    try:
      s0=_fd_prefix_sha256(fd,end_offset,deadline=deadline)
    except _PrefixHashDeadlineExceeded as exc:
      if not allow_partial:
        raise
      return(f'partial:{exc.pos}:{exc.partial_sha}:{file_size}' if 0<end_offset<=file_size else '',[])
    return(s0,[s0] if len(s0)==32 else[])
  full_needed=end_offset//b_sz
  known=list(known_full_blocks or[])
  reused=min(len(known),full_needed)
  out_blocks:list[str]=known[:reused]
  for b_idx in range(reused,num_segs):
    seg_s=b_idx*b_sz
    seg_e=min(seg_s+b_sz,end_offset)
    try:
      if seg_s==0:
        seg_sha=_fd_prefix_sha256(fd,seg_e,deadline=deadline)
      else:
        seg_sha=_fd_range_sha256(fd,seg_s,seg_e,deadline=deadline,allow_abort=b_idx>reused)
    except _PrefixHashDeadlineExceeded as exc:
      if not allow_partial:
        raise
      if seg_s==0:
        return(f'partial:{exc.pos}:{exc.partial_sha}:{file_size}' if 0<end_offset<=file_size else '',[])
      return(f'partial:0::{file_size}' if 0<end_offset<=file_size else '',[])
    if len(seg_sha)!=32:
      return('',[])
    out_blocks.append(seg_sha)
  return(_combine_block_shas(out_blocks),out_blocks)

def _fd_or_partial_prefix_sha256(fd:int,end_offset:int,file_size:int,*,deadline:float|None=None)->str:
  return _fd_compute_block_shas(fd,end_offset,file_size,deadline=deadline,allow_partial=True)[0]

def _verify_cursor_prefix(fd:int,info:os.stat_result,offset:int,expected_sha:str,*,prev_blocks_raw:Any=None,next_block_raw:Any=0,prev_head_sha:str='',prev_dirty_raw:Any=0,prev_mtime_ns:Any=None,prev_ctime_ns:Any=None,prev_fsize:Any=None,deadline:float|None=None)->tuple[str,list[str]]:
  if not expected_sha or offset<=0:
    return('mismatch',[])
  if expected_sha.startswith('partial:'):
    return(_cursor_prefix_sha_status(fd,info,offset,expected_sha,deadline=deadline),[])
  blocks=_valid_block_shas_for_offset(prev_blocks_raw,offset,expected_sha)
  if blocks is None:
    return('match' if len(expected_sha)==32 and _fd_prefix_sha256(fd,offset,deadline=deadline)==expected_sha else 'mismatch',[])
  b_sz=max(4096,int(_PREFIX_BLOCK_BYTES))
  num_segs=len(blocks)
  start_blk=next_block_raw if isinstance(next_block_raw,int) and(not isinstance(next_block_raw,bool)) and(0<next_block_raw<num_segs) else 0
  prev_dirty=prev_dirty_raw if isinstance(prev_dirty_raw,int) and(not isinstance(prev_dirty_raw,bool)) and(0<prev_dirty_raw<=num_segs) else 0
  cur_mtime=int(getattr(info,'st_mtime_ns',0))
  cur_ctime=int(getattr(info,'st_ctime_ns',0))
  cur_fsize=int(info.st_size)
  has_prev_meta=bool(isinstance(prev_mtime_ns,int) and(not isinstance(prev_mtime_ns,bool)) and isinstance(prev_ctime_ns,int) and(not isinstance(prev_ctime_ns,bool)) and isinstance(prev_fsize,int) and(not isinstance(prev_fsize,bool)))
  inode_unchanged=bool(has_prev_meta and prev_mtime_ns==cur_mtime and(prev_ctime_ns==cur_ctime) and(prev_fsize==cur_fsize))
  dirty_before=(prev_dirty if inode_unchanged else max(prev_dirty,start_blk)) if start_blk>0 else 0
  head_len=min(offset,65536)
  if start_blk>0 and len(prev_head_sha)==32:
    if _fd_range_sha256(fd,0,head_len)!=prev_head_sha:
      return('mismatch',[])
  req_wrap=min(dirty_before,start_blk)
  order=[(b_idx,'main') for b_idx in range(start_blk,num_segs)]+[(b_idx,'req') for b_idx in range(0,req_wrap)]
  for(step_i,(b_idx,phase)) in enumerate(order):
    if step_i>0 and deadline is not None and(time.monotonic()>=deadline):
      if phase=='req':
        return('reverify',[])
      h_sha=prev_head_sha if len(prev_head_sha)==32 else _fd_range_sha256(fd,0,head_len)
      raise _PrefixVerifyDeferred(b_idx,blocks,h_sha,dirty_before,cur_mtime,cur_ctime,cur_fsize)
    seg_s=b_idx*b_sz
    seg_e=min(seg_s+b_sz,offset)
    try:
      seg_sha=_fd_range_sha256(fd,seg_s,seg_e,deadline=deadline,allow_abort=step_i>0)
    except _PrefixHashDeadlineExceeded:
      if phase=='req':
        return('reverify',[])
      h_sha=prev_head_sha if len(prev_head_sha)==32 else _fd_range_sha256(fd,0,head_len)
      raise _PrefixVerifyDeferred(b_idx,blocks,h_sha,dirty_before,cur_mtime,cur_ctime,cur_fsize)
    if seg_sha!=blocks[b_idx]:
      return('mismatch',[])
  return('match',blocks[:offset//b_sz])

def _cursor_prefix_sha_status(fd:int,info:os.stat_result,offset:int,expected_sha:str,*,deadline:float|None=None)->str:
  if not expected_sha or offset<=0:
    return 'mismatch'
  if expected_sha.startswith('partial:'):
    parts=expected_sha.split(':',3)
    if len(parts)!=4:
      return 'mismatch'
    try:
      hashed_pos=int(parts[1])
      min_sz=int(parts[3])
    except ValueError:
      return 'mismatch'
    part_sha=parts[2]
    if not 0<=hashed_pos<offset<=min_sz<=info.st_size:
      return 'mismatch'
    if hashed_pos==0:
      return 'reverify' if part_sha=='' else 'mismatch'
    if len(part_sha)==32 and _fd_prefix_sha256(fd,hashed_pos,deadline=deadline)==part_sha:
      return 'reverify'
    return 'mismatch'
  blocks=_valid_block_shas_for_offset(None,offset,expected_sha)
  if blocks is not None and len(blocks)==1:
    return 'match' if _fd_prefix_sha256(fd,offset,deadline=deadline)==expected_sha else 'mismatch'
  if len(expected_sha)==32 and _fd_prefix_sha256(fd,offset,deadline=deadline)==expected_sha:
    return 'match'
  return 'mismatch'

def _cursor_prefix_sha_matches(fd:int,info:os.stat_result,offset:int,expected_sha:str)->bool:
  return _cursor_prefix_sha_status(fd,info,offset,expected_sha)=='match'

def _file_prefix_tail_blocks(transcript_path:str,end_offset:int,*,known_full_blocks:list[str]|None=None,deadline:float|None=None,allow_partial:bool=False)->tuple[str,list[str]]:
  if end_offset<=0 or not transcript_path:
    return('',[])
  fd=_open_regular_transcript_fd(transcript_path,check_write_bits=True)
  if fd is None:
    return('',[])
  try:
    st_p=os.fstat(fd)
    return _fd_compute_block_shas(fd,end_offset,st_p.st_size,known_full_blocks=known_full_blocks,deadline=deadline,allow_partial=allow_partial)
  except OSError:
    return('',[])
  finally:
    try:
      os.close(fd)
    except OSError:
      pass

def _file_prefix_tail_sha256(transcript_path:str,end_offset:int,*,deadline:float|None=None,allow_partial:bool=False)->str:
  return _file_prefix_tail_blocks(transcript_path,end_offset,deadline=deadline,allow_partial=allow_partial)[0]

def _apply_slot_binding_event(resp_info:Mapping[str,Any]|None,*,tool:str,prior_seen_uuid:str,target_agent_uuid:str='',target_client_session_id:str='',prior_tainted:bool=False,legacy_identity_resume:bool=False)->tuple[bool,bool,str,bool]:
  if resp_info is None:
    return(False,prior_tainted,prior_seen_uuid,False)
  raw_u=resp_info.get('uuid')
  raw_c=resp_info.get('client_session_id')
  if not isinstance(raw_u,str) or(raw_c is not None and(not isinstance(raw_c,str))):
    return(False,prior_tainted,prior_seen_uuid,False)
  cand_uuid=raw_u.strip()
  cand_csid=raw_c.strip() if isinstance(raw_c,str) else ''
  if not _UUID_RE.fullmatch(cand_uuid):
    return(False,prior_tainted,prior_seen_uuid,False)
  target_csid_tok=_pair_csid_token(target_client_session_id)
  cand_csid_tok=_pair_csid_token(cand_csid)
  target_pair=f'{target_agent_uuid}:{target_csid_tok}' if target_agent_uuid and target_client_session_id else target_agent_uuid
  had_eviction_tag=prior_seen_uuid.endswith(_EVICTION_TAINT_TAG)
  stripped_evict=prior_seen_uuid[:-len(_EVICTION_TAINT_TAG)] if had_eviction_tag else prior_seen_uuid
  had_sibling_tag=stripped_evict.endswith(_SIBLING_AMBIGUOUS_TAG)
  base_prior_seen=stripped_evict[:-len(_SIBLING_AMBIGUOUS_TAG)] if had_sibling_tag else stripped_evict
  same_uuid_sibling_taint=bool(prior_tainted and bool(target_client_session_id) and(had_sibling_tag or(base_prior_seen.startswith(f'{target_agent_uuid}:') and base_prior_seen!=target_pair)))
  is_current_sibling=bool(target_agent_uuid and target_client_session_id and(cand_uuid==target_agent_uuid) and bool(cand_csid_tok) and(cand_csid_tok!=target_csid_tok))
  matches_target=bool(target_agent_uuid and cand_uuid==target_agent_uuid and(not target_client_session_id or(bool(cand_csid_tok) and cand_csid_tok==target_csid_tok) or(not cand_csid and(not same_uuid_sibling_taint) and(not(prior_tainted and had_eviction_tag)))))
  eff_csid_tok=cand_csid_tok if cand_csid_tok else target_csid_tok if matches_target else ''
  cand_pair=f'{cand_uuid}:{eff_csid_tok}' if target_client_session_id else cand_uuid
  def _tainted_pair(pair:str,*,preserve_eviction:bool=False)->str:
    base_p=pair
    if base_p.endswith(_EVICTION_TAINT_TAG):
      base_p=base_p[:-len(_EVICTION_TAINT_TAG)]
    if base_p.endswith(_SIBLING_AMBIGUOUS_TAG):
      base_p=base_p[:-len(_SIBLING_AMBIGUOUS_TAG)]
    if same_uuid_sibling_taint or is_current_sibling:
      base_p=f'{base_p}{_SIBLING_AMBIGUOUS_TAG}'
    if preserve_eviction and had_eviction_tag:
      base_p=f'{base_p}{_EVICTION_TAINT_TAG}'
    return base_p
  is_new=resp_info.get('_is_new')
  non_binding=bool(resp_info.get('_non_binding'))
  explicitly_unproven=bool(resp_info.get('_explicitly_unproven'))
  positive_mint=bool(not non_binding and(is_new is True or resp_info.get('_positive_mint') is True or resp_info.get('_identity_status')=='created'))
  if non_binding:
    return(False,prior_tainted,prior_seen_uuid,False)
  if resp_info.get('_lineage_rejected'):
    if target_agent_uuid and(not matches_target):
      return(False,True,_tainted_pair(cand_pair,preserve_eviction=True),False)
    if not prior_tainted and positive_mint and(tool in {'onboard','start_session','identity'}) and(not target_agent_uuid or matches_target):
      return(True,False,cand_pair,True)
    return(False,prior_tainted,_tainted_pair(prior_seen_uuid,preserve_eviction=True) if prior_tainted else base_prior_seen,False)
  is_fresh_mint=bool(not non_binding and(not explicitly_unproven) and(tool in {'onboard','start_session'} and is_new is not False or(tool=='identity' and positive_mint)))
  legacy_resume_ok=bool(tool=='identity' and legacy_identity_resume and(not non_binding) and(not explicitly_unproven) and bool(cand_csid))
  if tool=='identity':
    proven_bind=bool(not non_binding and(positive_mint or(not explicitly_unproven and resp_info.get('_server_proven_identity') is True) or(legacy_resume_ok and(not(prior_tainted and had_eviction_tag)))))
  elif tool=='bind_session':
    proven_bind=bool(not non_binding and(not explicitly_unproven) and(not(prior_tainted and had_eviction_tag) or not target_client_session_id or bool(cand_csid)) and(resp_info.get('_bound_ok') is True or(not(prior_tainted and had_eviction_tag) and bool(cand_csid) and(not resp_info.get('_used_fallback_csid')))))
  elif prior_tainted:
    proven_bind=bool(not non_binding and(positive_mint or(not explicitly_unproven and resp_info.get('_server_proven_identity') is True)))
  else:
    proven_bind=bool(not non_binding and(not explicitly_unproven) and(is_fresh_mint or resp_info.get('_server_proven_identity') is True))
  if target_agent_uuid:
    if not matches_target:
      if not(proven_bind or legacy_resume_ok) and tool=='identity':
        return(False,prior_tainted,_tainted_pair(prior_seen_uuid,preserve_eviction=True) if prior_tainted else base_prior_seen,False)
      return(False,True,_tainted_pair(cand_pair,preserve_eviction=True),False)
    if not proven_bind:
      return(False,prior_tainted,_tainted_pair(prior_seen_uuid,preserve_eviction=True) if prior_tainted else base_prior_seen,False)
    if is_fresh_mint or(tool=='bind_session' and base_prior_seen!=target_pair and(not prior_tainted)) or(base_prior_seen and base_prior_seen!=target_pair and(not prior_tainted)):
      return(True,False,cand_pair,True)
    return(False,False,cand_pair,True)
  if not proven_bind:
    return(False,prior_tainted,prior_seen_uuid,False)
  if is_fresh_mint:
    return(True,False,cand_pair,True)
  if base_prior_seen and cand_pair!=base_prior_seen:
    return(True,False,cand_pair,True)
  return(False,False,cand_pair or base_prior_seen,True)

def _codex_raw_command_passes_prefilter(raw_cmd:Any)->str|list[str]|None:
  if isinstance(raw_cmd,str):
    return raw_cmd if _TEST_PREFILTER.search(raw_cmd[:MAX_HEREDOC_INPUT_CHARS]) else None
  if isinstance(raw_cmd,list) and raw_cmd and all((isinstance(part,str) for part in raw_cmd)):
    if len(raw_cmd)>=3 and raw_cmd[1] in {'-c','-lc'} and(raw_cmd[0].rsplit('/',1)[-1] in {'sh','bash','zsh','dash','ksh'}):
      return list(raw_cmd) if _TEST_PREFILTER.search(raw_cmd[2][:MAX_HEREDOC_INPUT_CHARS]) else None
    if any((_TEST_PREFILTER.search(part[:1024]) for part in raw_cmd[:16])):
      return list(raw_cmd)
  return None

def _compact_test_output_preserving_evidence(text:str)->str:
  if len(text)<=MAX_OUTPUT_TAIL_CHARS:
    return text
  cut=max(0,len(text)-(MAX_OUTPUT_TAIL_CHARS-1024))
  nl=text.find('\n',cut)
  if 0<=nl<len(text)-1:
    split_at=nl+1
  elif nl==len(text)-1:
    pnl=text.rfind('\n',0,nl)
    split_at=pnl+1 if pnl>=0 else 0
  else:
    pnl=text.rfind('\n',0,cut)
    split_at=pnl+1 if pnl>=0 else 0
  if split_at<=0:
    c1=_ANSI_ESCAPE_RE.sub('',text[:MAX_HEREDOC_INPUT_CHARS])
    ev1:list[str]=[]
    if '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in c1:
      ev1.append('__UNITARES_OUTPUT_PREFIX_OVERFLOW__')
    for ms in _SUMMARY.finditer(c1):
      ev1.append(ms.group(0).strip()[:240])
      if len(ev1)>=4:
        break
    for mf in _PYTEST_FAILURE_EVIDENCE.finditer(c1):
      ls=c1.rfind('\n',0,mf.start())+1
      le=c1.find('\n',mf.end())
      ev1.append(c1[ls:len(c1) if le<0 else le].strip()[:240])
      if len(ev1)>=6:
        break
    h1='\n'.join(ev1)+'\n' if ev1 else ''
    return h1+text[-(MAX_OUTPUT_TAIL_CHARS-len(h1)):]
  pre=text[:split_at]
  tail=text[split_at:]
  ev:list[str]=[]
  if '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in pre[:1024]:
    ev.append('__UNITARES_OUTPUT_PREFIX_OVERFLOW__')
  pos=0
  lim=min(len(pre),8*1024*1024)
  while pos<lim and len(ev)<6:
    end=min(lim,pos+262144)
    if end<lim:
      cnl=pre.rfind('\n',pos,end)
      if cnl>=pos:
        end=cnl+1
    chk=_ANSI_ESCAPE_RE.sub('',pre[pos:end])
    if '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in chk and '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' not in ev:
      ev.append('__UNITARES_OUTPUT_PREFIX_OVERFLOW__')
    for ms in _SUMMARY.finditer(chk):
      ev.append(ms.group(0).strip()[:240])
      if len(ev)>=6:
        break
    if len(ev)<6:
      for mf in _PYTEST_FAILURE_EVIDENCE.finditer(chk):
        ls=chk.rfind('\n',0,mf.start())+1
        le=chk.find('\n',mf.end())
        ln=chk[ls:len(chk) if le<0 else le].strip()[:240]
        if ln not in ev:
          ev.append(ln)
        if len(ev)>=6:
          break
    pos=end
  if len(pre)>lim and '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' not in ev:
    ev.append('__UNITARES_OUTPUT_PREFIX_OVERFLOW__')
  if not ev:
    return text[-MAX_OUTPUT_TAIL_CHARS:]
  hdr='\n'.join(ev)+'\n'
  return hdr+tail if len(hdr)+len(tail)<=MAX_OUTPUT_TAIL_CHARS else hdr+tail[-(MAX_OUTPUT_TAIL_CHARS-len(hdr)):]

def _codex_command_output_and_cache_flags(item:Mapping[str,Any])->tuple[str,bool,bool]:
  agg=item.get('aggregated_output')
  if isinstance(agg,str) and agg:
    full=agg
  else:
    parts=[str(item.get(key)) for key in('stdout','stderr','output') if isinstance(item.get(key),str) and item.get(key)]
    full='\n'.join(parts)
  head_clean=_ANSI_ESCAPE_RE.sub('',full[:8192])
  hit=bool(_TEST_CACHE_HIT_RE.search(head_clean))
  miss=bool(_TEST_CACHE_MISS_RE.search(head_clean))
  return(_compact_test_output_preserving_evidence(full),hit,miss)

def _append_bounded_unique(seq:list[str],item:str,cap:int)->None:
  if item in seq:
    seq.remove(item)
  seq.append(item)
  if len(seq)>cap:
    del seq[:-cap]
_CODEX_BIND_GAP_MARKERS=(b'task_started',b'item_started',b'start_session',b'onboard',b'bind_session',b'identity',b'use_tool',b'mcp_tool_call',b'McpToolCall',b'mcp_tool_call_output',b'function_call_output',b'custom_tool_call',b'custom_tool_call_output',*(s.encode('utf-8') for s in sorted(_CODEX_GOVERNANCE_SERVERS)),*(t.encode('utf-8') for t in _CODEX_AUTO_INJECT_TOOLS))
_AGY_ONBOARD_GAP_MARKERS=(b'start_session',b'onboard',b'bind_session',b'identity',b'use_tool',b'call_mcp_tool',*(s.encode('utf-8') for s in sorted(_AGY_GOVERNANCE_SERVERS)))
_CODEX_TEST_GAP_MARKERS=(b'pytest',b'py.test',b'test-cache.sh')

def _scan_codex_gap_candidate_rows(fd:int,gap_start:int,gap_end:int,*,deadline:float|None=None)->tuple[list[tuple[int,int,dict[str,Any]]],int,bool]:
  if gap_end<=gap_start:
    return([],gap_end,False)
  scan_limit=min(gap_end,gap_start+MAX_GAP_BIND_SCAN_BYTES)
  rows:list[tuple[int,int,dict[str,Any]]]=[]
  saw_corrupt=False
  cur=gap_start
  scanned_end=gap_start
  rem=b''
  rem_overflow=False
  rem_head=b''
  rem_has_bind_marker=False
  max_single_line_buf=8*1024*1024
  while cur<scan_limit or(scanned_end==gap_start and cur<gap_end):
    if deadline is not None:
      io_cut=deadline if cur==gap_start else deadline-0.02
      if time.monotonic()>=io_cut:
        return(rows,scanned_end,saw_corrupt)
    upper_bound=scan_limit if cur<scan_limit else gap_end
    chunk_end=min(upper_bound,cur+GAP_SCAN_CHUNK_BYTES)
    chunk=_read_range(fd,cur,chunk_end)
    if not chunk:
      scanned_end=cur
      break
    cur=chunk_end
    if rem_overflow:
      nl_pos=chunk.find(b'\n')
      window_check=rem[-64:]+(chunk[:nl_pos] if nl_pos>=0 else chunk)
      if not rem_has_bind_marker and any((m in window_check for m in _CODEX_BIND_GAP_MARKERS)):
        rem_has_bind_marker=True
      if nl_pos<0:
        rem=window_check[-64:]
        if cur==gap_end:
          break
        continue
      ov_end=cur-len(chunk)+nl_pos+1
      tail_s=window_check.rstrip()
      if not rem_head.lstrip().startswith(b'{') or not tail_s.endswith(b'}') or rem_has_bind_marker:
        saw_corrupt=True
        rows.append((scanned_end,ov_end,{'__corrupt_jsonl__':True}))
      scanned_end=ov_end
      rem=b''
      rem_overflow=False
      rem_head=b''
      rem_has_bind_marker=False
      after_nl=chunk[nl_pos+1:]
      if not after_nl:
        if scanned_end>gap_start and cur>=scan_limit:
          break
        continue
      buf=after_nl
    else:
      buf=rem+chunk
    parts=buf.split(b'\n')
    has_partial=not buf.endswith(b'\n')
    rem=parts.pop() if has_partial else b''
    if len(rem)>max_single_line_buf:
      rem_overflow=True
      rem_head=rem[:64]
      rem_has_bind_marker=any((m in rem for m in _CODEX_BIND_GAP_MARKERS))
      rem=rem[-64:]
    if not has_partial and parts and(parts[-1]==b''):
      parts.pop()
    for raw_line in parts:
      l_start=scanned_end
      l_end=l_start+len(raw_line)+1
      scanned_end=l_end
      stripped=raw_line.strip()
      if not stripped:
        continue
      if not(stripped.startswith(b'{') and stripped.endswith(b'}')):
        saw_corrupt=True
        rows.append((l_start,l_end,{'__corrupt_jsonl__':True}))
        continue
      is_bind_or_turn=any((m in raw_line for m in _CODEX_BIND_GAP_MARKERS))
      is_test_cmd=b'CommandExecution' in raw_line and any((tm in raw_line for tm in _CODEX_TEST_GAP_MARKERS))
      is_test_edit=b'apply_patch' in raw_line or b'FileChange' in raw_line or b'function_call_output' in raw_line or b'custom_tool_call_output' in raw_line or(b'CommandExecution' in raw_line and(b'test' in raw_line or b'TEST' in raw_line or b'conftest' in raw_line))
      if not is_bind_or_turn and(not is_test_cmd) and(not is_test_edit):
        continue
      try:
        parsed=json.loads(stripped)
      except(ValueError,RecursionError):
        saw_corrupt=True
        rows.append((l_start,l_end,{'__corrupt_jsonl__':True}))
        continue
      if isinstance(parsed,dict):
        rows.append((l_start,l_end,parsed))
      else:
        saw_corrupt=True
        rows.append((l_start,l_end,{'__corrupt_jsonl__':True}))
  return(rows,min(scanned_end,gap_end),saw_corrupt)

def _scan_agy_gap_onboard_entries(fd:int,gap_start:int,gap_end:int,*,deadline:float|None=None)->tuple[list[tuple[int,int,dict[str,Any]]],int,bool]:
  if gap_end<=gap_start:
    return([],gap_end,False)
  scan_limit=min(gap_end,gap_start+MAX_GAP_BIND_SCAN_BYTES)
  entries:list[tuple[int,int,dict[str,Any]]]=[]
  cur=gap_start
  line_offset=gap_start
  rem=b''
  rem_overflow=False
  rem_head=b''
  rem_has_marker=False
  max_single_line_buf=8*1024*1024
  capture_batch=False
  while cur<scan_limit or(line_offset==gap_start and cur<gap_end):
    if deadline is not None:
      io_cut=deadline if cur==gap_start else deadline-0.02
      if time.monotonic()>=io_cut:
        return(entries,line_offset,False)
    upper_bound=scan_limit if cur<scan_limit else gap_end
    chunk_end=min(upper_bound,cur+GAP_SCAN_CHUNK_BYTES)
    chunk=_read_range(fd,cur,chunk_end)
    if not chunk:
      break
    cur=chunk_end
    if rem_overflow:
      nl_pos=chunk.find(b'\n')
      window_check=rem[-64:]+(chunk[:nl_pos] if nl_pos>=0 else chunk)
      if not rem_has_marker and(capture_batch or b'USER_INPUT' in window_check or b'SYSTEM_MESSAGE' in window_check or any((m in window_check for m in _AGY_ONBOARD_GAP_MARKERS)) or any((tm in window_check for tm in _CODEX_TEST_GAP_MARKERS))):
        rem_has_marker=True
      if nl_pos<0:
        rem=window_check[-64:]
        if cur==gap_end:
          return(entries,gap_end,True)
        continue
      ov_end=cur-len(chunk)+nl_pos+1
      tail_s=window_check.rstrip()
      if not rem_head.lstrip().startswith(b'{') or not tail_s.endswith(b'}') or rem_has_marker:
        return(entries,gap_end,True)
      line_offset=ov_end
      rem=b''
      rem_overflow=False
      rem_head=b''
      rem_has_marker=False
      after_nl=chunk[nl_pos+1:]
      if not after_nl:
        if line_offset>gap_start and cur>=scan_limit:
          break
        continue
      buf=after_nl
    else:
      buf=rem+chunk
    parts=buf.split(b'\n')
    has_trailing_partial=cur<gap_end and(not buf.endswith(b'\n'))
    rem=parts.pop() if has_trailing_partial else b''
    if len(rem)>max_single_line_buf:
      rem_overflow=True
      rem_head=rem[:64]
      rem_has_marker=capture_batch or b'USER_INPUT' in rem or b'SYSTEM_MESSAGE' in rem or any((m in rem for m in _AGY_ONBOARD_GAP_MARKERS)) or any((tm in rem for tm in _CODEX_TEST_GAP_MARKERS))
      rem=rem[-64:]
    if not has_trailing_partial and parts and(parts[-1]==b''):
      parts.pop()
    for raw_line in parts:
      l_start=line_offset
      l_end=l_start+len(raw_line)+1
      line_offset=l_end
      stripped=raw_line.strip()
      if not stripped:
        continue
      if not(stripped.startswith(b'{') and stripped.endswith(b'}')):
        return(entries,gap_end,True)
      is_turn_or_sys=b'USER_INPUT' in raw_line or b'SYSTEM_MESSAGE' in raw_line
      is_edit_cand=any((et.encode('utf-8') in raw_line for et in _AGY_TEST_EDIT_TOOLS)) or(b'run_command' in raw_line and(b'test' in raw_line or b'TEST' in raw_line or b'conftest' in raw_line))
      is_planner_cand=b'PLANNER_RESPONSE' in raw_line and(any((m in raw_line for m in _AGY_ONBOARD_GAP_MARKERS)) or is_edit_cand or(b'run_command' in raw_line and any((tm in raw_line for tm in _CODEX_TEST_GAP_MARKERS))))
      if not capture_batch and(not is_planner_cand) and(not is_turn_or_sys):
        continue
      try:
        ent=json.loads(stripped)
      except(ValueError,RecursionError):
        return(entries,gap_end,True)
      if not isinstance(ent,dict):
        return(entries,gap_end,True)
      stype=ent.get('type')
      if stype=='PLANNER_RESPONSE':
        has_ob=bool(_agy_driver_onboard_call_meta(ent))
        has_gov=False
        has_test_rc=False
        rc_list=ent.get('tool_calls')
        if not has_ob and isinstance(rc_list,list):
          for rc in rc_list:
            if isinstance(rc,Mapping) and _agy_governance_call_sent_csid(rc)[0]:
              has_gov=True
              break
            if isinstance(rc,dict):
              rc_nm=str(rc.get('name') or '').strip()
              if rc_nm in _AGY_TEST_EDIT_TOOLS:
                has_test_rc=True
                break
              if rc_nm=='run_command':
                rargs=rc.get('args') if isinstance(rc.get('args'),Mapping) else {}
                rcmd=_unwrap_agy_arg_string(rargs.get('CommandLine'))
                if isinstance(rcmd,str) and(_TEST_PREFILTER.search(rcmd[:MAX_HEREDOC_INPUT_CHARS]) or 'test' in rcmd[:MAX_HEREDOC_INPUT_CHARS].lower() or 'conftest' in rcmd[:MAX_HEREDOC_INPUT_CHARS].lower()):
                  has_test_rc=True
                  break
        if has_ob or has_gov or has_test_rc:
          capture_batch=True
          entries.append((l_start,l_end,ent))
        else:
          if capture_batch:
            entries.append((l_start,l_end,ent))
          capture_batch=False
      elif capture_batch:
        entries.append((l_start,l_end,ent))
        if stype not in('GENERIC','SYSTEM_MESSAGE'):
          capture_batch=False
      elif stype in('USER_INPUT','SYSTEM_MESSAGE'):
        entries.append((l_start,l_end,ent))
  return(entries,min(line_offset,gap_end),False)

def collect_codex_commands(transcript_path:Any,state:Mapping[str,Any]|None,*,slot:str,home:Path|None=None,target_agent_uuid:str='',target_client_session_id:str='',bind_ts:float|None=None,refusal_cutoff_ts:float|None=None,is_auto_origin:bool=False,identity_changed:bool=False,ignore_pre_turn_binds:bool=False,skip_watermark_only:bool=False,read_bound:int=READ_BOUND_BYTES,deadline:float|None=None)->tuple[list[dict[str,Any]],dict[str,Any]]|None:
  """Extract unread Codex CommandExecution items for ``slot``."""
  fd=_open_trusted_codex_jsonl_fd(transcript_path,home=home)
  if fd is None:
    return None
  gap_rows:list[tuple[int,int,dict[str,Any]]]=[]
  gap_scanned_end=0
  gap_corrupt=False
  cold_test_spans:list[list[int]]=[]
  prior_cold_rows:list[tuple[int,int,dict[str,Any]]]=[]
  disabled_skip_until=0
  codex_verified_full_blocks:list[str]=[]
  codex_prev_valid_blocks:list[str]|None=None
  subagent_codex_map={k:u for(k,u) in load_subagent_proof_csid_map(slot,home=home).items() if(not target_agent_uuid or u!=target_agent_uuid)}
  if target_client_session_id:
    subagent_codex_map.pop(_csid_sha(target_client_session_id),None)
  try:
    info=os.fstat(fd)
    header=_read_range(fd,0,min(info.st_size,HEADER_BOUND_BYTES))
    (line,separator,_)=header.partition(b'\n')
    if not separator:
      return None
    meta=json.loads(line)
    meta_payload=meta.get('payload',{})
    if meta.get('type')!='session_meta' or not isinstance(meta_payload,dict):
      return None
    ids=[meta_payload[k] for k in('id','session_id') if k in meta_payload]
    if not ids or any((v!=slot for v in ids)):
      return None
    raw_meta_cwd=meta_payload.get('cwd')
    previous=dict(state or {})
    same=previous.get('inode')==info.st_ino and previous.get('device')==info.st_dev
    offset=previous.get('offset',0) if same else 0
    if not isinstance(offset,int) or offset<0 or offset>info.st_size:
      (offset,same)=(0,False)
    raw_prev_rev_cdx=previous.get('reverify_cmd_floor',0) if same else 0
    reverify_cmd_floor=raw_prev_rev_cdx if isinstance(raw_prev_rev_cdx,int) and(not isinstance(raw_prev_rev_cdx,bool)) and(0<raw_prev_rev_cdx<=info.st_size) else 0
    prev_codex_cursor_sha=str(previous.get('cursor_prefix_sha256') or '') if isinstance(previous.get('cursor_prefix_sha256'),str) else ''
    has_prev_codex_sha_key='cursor_prefix_sha256' in previous
    if same and offset>0 and(has_prev_codex_sha_key or prev_codex_cursor_sha):
      (c_sha_st,codex_verified_full_blocks)=_verify_cursor_prefix(fd,info,offset,prev_codex_cursor_sha,prev_blocks_raw=previous.get('cursor_block_shas'),next_block_raw=previous.get('prefix_verify_next_block',0),prev_head_sha=str(previous.get('prefix_verify_head_sha') or ''),prev_dirty_raw=previous.get('prefix_verify_dirty_before',0),prev_mtime_ns=previous.get('prefix_verify_mtime_ns'),prev_ctime_ns=previous.get('prefix_verify_ctime_ns'),prev_fsize=previous.get('prefix_verify_fsize'),deadline=deadline)
      if c_sha_st=='mismatch':
        (offset,same,reverify_cmd_floor,codex_verified_full_blocks)=(0,False,0,[])
      elif c_sha_st=='reverify':
        reverify_cmd_floor=max(reverify_cmd_floor,offset)
        (offset,codex_verified_full_blocks)=(0,[])
      else:
        codex_prev_valid_blocks=_valid_block_shas_for_offset(previous.get('cursor_block_shas'),offset,prev_codex_cursor_sha)
    prev_dis_incomplete=bool(previous.get('disabled_scan_incomplete') is True)
    prev_dis_pending_eof=bool(previous.get('disabled_pending_eof') is True)
    raw_prev_dis_fsize=previous.get('disabled_file_size',0)
    prev_dis_fsize=raw_prev_dis_fsize if isinstance(raw_prev_dis_fsize,int) and(not isinstance(raw_prev_dis_fsize,bool)) and(raw_prev_dis_fsize>0) else 0
    prev_dis_tail_sha=str(previous.get('disabled_tail_sha256') or '') if isinstance(previous.get('disabled_tail_sha256'),str) else ''
    raw_any_prev_dis=previous.get('disabled_skip_until_offset',0)
    had_prior_dis=bool(prev_dis_fsize>0 or prev_dis_incomplete or prev_dis_pending_eof or(isinstance(raw_any_prev_dis,int) and(not isinstance(raw_any_prev_dis,bool)) and(raw_any_prev_dis>0)))
    if same and prev_dis_fsize>0 and prev_dis_tail_sha:
      if info.st_size<prev_dis_fsize:
        (offset,same,reverify_cmd_floor)=(0,False,0)
      elif _fd_prefix_sha256(fd,prev_dis_fsize,deadline=deadline)!=prev_dis_tail_sha:
        (offset,same,reverify_cmd_floor)=(0,False,0)
    raw_prev_dis=raw_any_prev_dis if same else 0
    prev_disabled_skip=raw_prev_dis if isinstance(raw_prev_dis,int) and(not isinstance(raw_prev_dis,bool)) and(0<=raw_prev_dis<=info.st_size) else 0
    if prev_dis_pending_eof:
      prev_disabled_skip=max(prev_disabled_skip,info.st_size)
    if not same:
      rot_prefix_matched=False
      if prev_dis_fsize>0 and prev_dis_tail_sha and(info.st_size>=prev_dis_fsize):
        if _fd_prefix_sha256(fd,prev_dis_fsize,deadline=deadline)==prev_dis_tail_sha:
          prev_disabled_skip=max(prev_disabled_skip,prev_dis_fsize)
          rot_prefix_matched=True
      if not rot_prefix_matched and had_prior_dis:
        prev_disabled_skip=max(prev_disabled_skip,info.st_size)
    disabled_skip_until=max(prev_disabled_skip,info.st_size) if skip_watermark_only else prev_disabled_skip
    if skip_watermark_only or prev_dis_pending_eof:
      disabled_file_size=disabled_skip_until
      disabled_tail_sha256=_fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline) if disabled_skip_until>0 else ''
    elif disabled_skip_until>0:
      disabled_file_size=disabled_skip_until
      disabled_tail_sha256=prev_dis_tail_sha if same and prev_dis_fsize==disabled_skip_until and prev_dis_tail_sha else _fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline)
    else:
      disabled_file_size=prev_dis_fsize if prev_dis_incomplete else 0
      disabled_tail_sha256=prev_dis_tail_sha if prev_dis_incomplete else ''
    raw_cl_start=previous.get('cold_last_turn_start',0) if same and previous.get('cold_gap_scan') is True else 0
    cold_last_turn_start=raw_cl_start if isinstance(raw_cl_start,int) and(not isinstance(raw_cl_start,bool)) and(raw_cl_start>=0) else 0
    raw_prev_dis_ts=previous.get('disabled_skip_until_ts')
    disabled_skip_until_ts:float|None=float(raw_prev_dis_ts) if isinstance(raw_prev_dis_ts,(int,float)) and(not isinstance(raw_prev_dis_ts,bool)) else None
    if same and previous.get('cold_gap_scan') is True and isinstance(previous.get('cold_test_spans'),list):
      for raw_sp in previous['cold_test_spans'][-32:]:
        if isinstance(raw_sp,list) and len(raw_sp)==2 and isinstance(raw_sp[0],int) and(not isinstance(raw_sp[0],bool)) and isinstance(raw_sp[1],int) and(not isinstance(raw_sp[1],bool)) and(0<=raw_sp[0]<raw_sp[1]<=offset) and(raw_sp[1]-raw_sp[0]<=1024*1024):
          cold_test_spans.append([raw_sp[0],raw_sp[1]])
    start=max(offset,info.st_size-read_bound)
    data=_read_range(fd,start,info.st_size)
    if start>offset:
      cut=data.find(b'\n')
      if cut<0:
        (data,start)=(b'',start+len(data))
      else:
        (data,start)=(data[cut+1:],start+cut+1)
      (gap_rows,gap_scanned_end,gap_corrupt)=_scan_codex_gap_candidate_rows(fd,offset,start,deadline=deadline)
    else:
      gap_scanned_end=start
    if cold_test_spans and(not(start>offset and gap_scanned_end<start)):
      for(sp_s,sp_e) in cold_test_spans:
        sp_bytes=_read_range(fd,sp_s,sp_e).strip()
        if sp_bytes.startswith(b'{') and sp_bytes.endswith(b'}'):
          try:
            sp_row=json.loads(sp_bytes)
          except(ValueError,RecursionError):
            sp_row=None
          if isinstance(sp_row,dict):
            prior_cold_rows.append((sp_s,sp_e,sp_row))
  except(OSError,ValueError,TypeError,AttributeError,RecursionError):
    return None
  finally:
    os.close(fd)
  completed=[str(x) for x in previous.get('completed',[])][-MAX_COMPLETED_TEST_IDS:] if isinstance(previous.get('completed'),list) else[]
  known_turn_ids=[str(x) for x in previous.get('known_turn_ids',[]) if isinstance(x,str) and x][-MAX_TRACKED_TURNS:] if same and isinstance(previous.get('known_turn_ids'),list) else[]
  disabled_turn_ids=[str(x) for x in previous.get('disabled_turn_ids',[]) if isinstance(x,str) and x][-MAX_EXCLUDED_TURNS:] if isinstance(previous.get('disabled_turn_ids'),list) else[]
  excluded_turn_ids=[str(x) for x in previous.get('excluded_turn_ids',[]) if isinstance(x,str) and x][-MAX_EXCLUDED_TURNS:] if same and isinstance(previous.get('excluded_turn_ids'),list) else[]
  for dtid in disabled_turn_ids:
    _append_bounded_unique(excluded_turn_ids,dtid,MAX_EXCLUDED_TURNS)
  if skip_watermark_only or prev_dis_pending_eof:
    for open_tid in known_turn_ids:
      _append_bounded_unique(disabled_turn_ids,open_tid,MAX_EXCLUDED_TURNS)
      _append_bounded_unique(excluded_turn_ids,open_tid,MAX_EXCLUDED_TURNS)
    known_turn_ids=[]
  reverify_from_bof=bool(same and offset==0 and(reverify_cmd_floor>0))
  awaiting_post_rebind_turn=bool(same and(previous.get('awaiting_post_rebind_turn') is True))
  active_in_flight_ids=[str(x) for x in previous.get('active_in_flight_ids',[]) if isinstance(x,str) and x][-64:] if same and(not reverify_from_bof) and isinstance(previous.get('active_in_flight_ids'),list) else[]
  tainted_call_ids=[str(x) for x in previous.get('tainted_call_ids',[]) if isinstance(x,str) and x][-128:] if isinstance(previous.get('tainted_call_ids'),list) else[]
  incomplete_call_ids=[str(x) for x in previous.get('incomplete_call_ids',[]) if isinstance(x,str) and x][-128:] if same and(not reverify_from_bof) and(not identity_changed) and isinstance(previous.get('incomplete_call_ids'),list) else[]
  seen_bound_uuid=str(previous.get('seen_bound_uuid') or '') if not identity_changed and(not reverify_from_bof) else ''
  dirty_test_shas=[str(x) for x in previous.get('dirty_test_shas',[]) if isinstance(x,str) and ':' in x][-64:] if same and(not identity_changed) and(not reverify_from_bof) and(not previous.get('foreign_tainted')) and isinstance(previous.get('dirty_test_shas'),list) else[]
  (norm_meta_cwd,_meta_cwd_bad)=_normalize_host_cwd(raw_meta_cwd)
  foreign_tainted=bool(previous.get('foreign_tainted')) if not identity_changed and(not reverify_from_bof) else False
  scan_incomplete=bool(same and(not reverify_from_bof) and(not identity_changed) and(previous.get('scan_incomplete') is True))
  raw_prev_bind_ts=previous.get('last_target_bind_ts') if not identity_changed and(not reverify_from_bof) else None
  last_target_bind_ts:float|None=float(raw_prev_bind_ts) if isinstance(raw_prev_bind_ts,(int,float)) and(not isinstance(raw_prev_bind_ts,bool)) else None
  raw_prev_auto_cut=previous.get('auto_origin_cmd_cutoff_ts') if not identity_changed and(not reverify_from_bof) else None
  auto_origin_cmd_cutoff_ts:float|None=float(raw_prev_auto_cut) if isinstance(raw_prev_auto_cut,(int,float)) and(not isinstance(raw_prev_auto_cut,bool)) else None
  pending_codex_id_calls:dict[str,dict[str,str]]={}
  if same and(not reverify_from_bof) and isinstance(previous.get('pending_codex_id_calls'),Mapping):
    for(pk,pv) in list(previous['pending_codex_id_calls'].items())[-32:]:
      if isinstance(pk,str) and pk and isinstance(pv,Mapping) and isinstance(pv.get('tool'),str):
        req_sha=str(pv.get('requested_csid_sha') or '').strip()
        if not req_sha and pv.get('requested_csid'):
          req_sha=_csid_sha(str(pv.get('requested_csid') or ''))
        pending_codex_id_calls[pk]={'tool':str(pv['tool']),'requested_csid_sha':req_sha,'legacy_identity_resume':str(pv.get('legacy_identity_resume') or ''),'readonly_lookup':str(pv.get('readonly_lookup') or '')}
  pending_codex_gov_calls:dict[str,dict[str,Any]]={}
  if same and(not reverify_from_bof) and isinstance(previous.get('pending_codex_gov_calls'),Mapping):
    for(gk,gv) in list(previous['pending_codex_gov_calls'].items())[-32:]:
      if isinstance(gk,str) and gk and isinstance(gv,Mapping):
        prev_csha=str(gv.get('exp_csid_sha') or '').strip()
        if not prev_csha and gv.get('exp_csid'):
          prev_csha=_csid_sha(str(gv.get('exp_csid') or ''))
        pending_codex_gov_calls[gk]={'exp_csid_sha':prev_csha,'auto_match':bool(gv.get('auto_match')),'auto_inj':bool(gv.get('auto_inj',gv.get('auto_match')))}
  pending_codex_edit_calls:dict[str,list[str]]={}
  if same and(not reverify_from_bof) and(not identity_changed) and(not previous.get('foreign_tainted')) and isinstance(previous.get('pending_codex_edit_calls'),Mapping):
    for(ek,ev) in list(previous['pending_codex_edit_calls'].items())[-32:]:
      if isinstance(ek,str) and ek and isinstance(ev,list):
        etoks=[str(x) for x in ev if isinstance(x,str) and ':' in x][:64]
        if etoks:
          pending_codex_edit_calls[ek]=etoks
  last_nl=data.rfind(b'\n')
  end=start+last_nl+1 if last_nl>=0 else start
  entries=_entries_with_spans(data) if last_nl>=0 else[]
  awaiting_in_delta_bind=bool(identity_changed or(same and previous.get('awaiting_in_delta_bind') is True))
  if identity_changed:
    for old_tid in known_turn_ids:
      _append_bounded_unique(excluded_turn_ids,old_tid,MAX_EXCLUDED_TURNS)
    known_turn_ids=[]
    for inflight_cid in active_in_flight_ids:
      _append_bounded_unique(tainted_call_ids,inflight_cid,128)
    active_in_flight_ids=[]
    awaiting_post_rebind_turn=True
    awaiting_in_delta_bind=True
  def _with_codex_disabled_meta(st_dict:dict[str,Any])->dict[str,Any]:
    cur_off=st_dict.get('offset',0)
    is_cgs=bool(st_dict.get('cold_gap_scan') is True)
    if skip_watermark_only or prev_dis_pending_eof:
      dis_inc=bool(is_cgs or not isinstance(cur_off,int) or cur_off<info.st_size)
    else:
      dis_inc=bool(prev_dis_incomplete and(is_cgs or(disabled_skip_until>0 and(not isinstance(cur_off,int) or cur_off<disabled_skip_until))))
    keep_codex_dis_fp=bool(dis_inc or disabled_skip_until>0)
    st_dict['disabled_scan_incomplete']=dis_inc
    st_dict['disabled_pending_eof']=False
    st_dict['disabled_file_size']=disabled_file_size if keep_codex_dis_fp else 0
    st_dict['disabled_tail_sha256']=disabled_tail_sha256 if keep_codex_dis_fp else ''
    if 'last_folded_disabled_marker_id' in previous:
      st_dict['last_folded_disabled_marker_id']=previous['last_folded_disabled_marker_id']
    st_dict.setdefault('pending_codex_gov_calls',pending_codex_gov_calls)
    st_dict.setdefault('pending_codex_edit_calls',{} if st_dict.get('foreign_tainted') else pending_codex_edit_calls)
    st_dict.setdefault('auto_origin_cmd_cutoff_ts',auto_origin_cmd_cutoff_ts)
    st_dict.setdefault('incomplete_call_ids',incomplete_call_ids)
    st_dict['dirty_test_shas']=[] if st_dict.get('foreign_tainted') else dirty_test_shas[-64:]
    if reverify_cmd_floor>0 and isinstance(cur_off,int) and(cur_off<reverify_cmd_floor):
      st_dict['reverify_cmd_floor']=reverify_cmd_floor
    else:
      st_dict.pop('reverify_cmd_floor',None)
    for pv_k in('prefix_verify_next_block','prefix_verify_head_sha','prefix_verify_dirty_before','prefix_verify_mtime_ns','prefix_verify_ctime_ns','prefix_verify_fsize'):
      st_dict.pop(pv_k,None)
    if 'cursor_prefix_sha256' not in st_dict:
      b_sz_cdx=max(4096,int(_PREFIX_BLOCK_BYTES))
      if same and isinstance(cur_off,int) and(cur_off==offset) and(len(prev_codex_cursor_sha)==32) and(codex_prev_valid_blocks is not None):
        st_dict['cursor_prefix_sha256']=prev_codex_cursor_sha
        st_dict['cursor_block_shas']=codex_prev_valid_blocks
      elif isinstance(cur_off,int) and cur_off>0:
        sha_fd=_open_trusted_codex_jsonl_fd(transcript_path,home=home)
        if sha_fd is not None:
          try:
            known_cdx=codex_verified_full_blocks if same and cur_off>=len(codex_verified_full_blocks)*b_sz_cdx else None
            (c_sha_out,c_blks_out)=_fd_compute_block_shas(sha_fd,cur_off,info.st_size,known_full_blocks=known_cdx,deadline=deadline,allow_partial=True)
            st_dict['cursor_prefix_sha256']=c_sha_out
            if c_blks_out:
              st_dict['cursor_block_shas']=c_blks_out
            else:
              st_dict.pop('cursor_block_shas',None)
          except OSError:
            st_dict['cursor_prefix_sha256']=''
            st_dict.pop('cursor_block_shas',None)
          finally:
            try:
              os.close(sha_fd)
            except OSError:
              pass
        else:
          st_dict['cursor_prefix_sha256']=''
          st_dict.pop('cursor_block_shas',None)
      else:
        st_dict['cursor_prefix_sha256']=''
        st_dict.pop('cursor_block_shas',None)
    return st_dict
  if last_nl<0 and(not gap_rows) and(not prior_cold_rows) and(not(same and previous.get('cold_gap_scan') is True)) and(not gap_corrupt) and(gap_scanned_end>=start):
    return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':start,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':disabled_skip_until_ts,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':disabled_turn_ids,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'incomplete_call_ids':incomplete_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
  excluded_set=set(excluded_turn_ids)
  disabled_turn_set=set(disabled_turn_ids)
  invocations:list[dict[str,Any]]=[]
  cur_turn_id=known_turn_ids[-1] if known_turn_ids else ''
  is_cold_scan=not same or(offset==0 and reverify_cmd_floor==0) or bool(previous.get('cold_gap_scan') is True)
  continuous_cursor=not is_cold_scan
  initial_codex_auto_scan=bool(offset==0 and reverify_cmd_floor==0 or not same or identity_changed or bool(previous.get('cold_gap_scan') is True))
  ever_active_under_target=bool(not awaiting_in_delta_bind and(not foreign_tainted) and((offset>0 or reverify_cmd_floor>0) and same and(not identity_changed) or(bool(target_agent_uuid and target_client_session_id) and seen_bound_uuid==f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}')))
  scan_incomplete_dropped=0
  codex_foreign_tainted_dropped=0
  max_codex_corrupt_offset:int|None=start-1 if gap_corrupt else None
  def _on_codex_binding_response(parsed_resp:Mapping[str,Any]|None,tool_name:str,row_payload:Mapping[str,Any],evt_ts:float|None,*,evt_has_subsec:bool=False,allow_activate_turn:bool=True,evt_entry_start:int=0,legacy_identity_resume:bool=False)->None:
    nonlocal foreign_tainted,scan_incomplete,seen_bound_uuid,awaiting_post_rebind_turn,awaiting_in_delta_bind,last_target_bind_ts,auto_origin_cmd_cutoff_ts,ever_active_under_target
    if _predates_auto_origin_cutoff(evt_ts,evt_has_subsec,is_auto_origin=is_auto_origin,refusal_cutoff_ts=refusal_cutoff_ts,last_target_bind_ts=last_target_bind_ts,initial_auto_scan=initial_codex_auto_scan):
      if parsed_resp is None:
        return
      cand_u=str((parsed_resp or {}).get('uuid') or(parsed_resp or {}).get('agent_uuid') or '').strip()
      cand_c=str((parsed_resp or {}).get('client_session_id') or '').strip()
      if not(target_agent_uuid and cand_u==target_agent_uuid and(not target_client_session_id or cand_c==target_client_session_id)):
        for inflight_cid in active_in_flight_ids:
          _append_bounded_unique(tainted_call_ids,inflight_cid,128)
        active_in_flight_ids.clear()
        cold_test_spans.clear()
        invocations.clear()
        dirty_test_shas.clear()
        pending_codex_edit_calls.clear()
        if refusal_cutoff_ts is not None:
          eff_auto_cut=refusal_cutoff_ts+1e-06 if initial_codex_auto_scan and refusal_cutoff_ts==math.floor(refusal_cutoff_ts) else refusal_cutoff_ts
          auto_origin_cmd_cutoff_ts=eff_auto_cut if auto_origin_cmd_cutoff_ts is None else max(auto_origin_cmd_cutoff_ts,eff_auto_cut)
        return
    was_tainted=foreign_tainted
    was_awaiting=awaiting_in_delta_bind
    had_prior_seen=bool(seen_bound_uuid and(not foreign_tainted))
    (changed,foreign_tainted,seen_bound_uuid,confirmed)=_apply_slot_binding_event(parsed_resp,tool=tool_name,prior_seen_uuid=seen_bound_uuid,target_agent_uuid=target_agent_uuid,target_client_session_id=target_client_session_id,prior_tainted=foreign_tainted,legacy_identity_resume=legacy_identity_resume)
    establishes_codex_bind=bool(confirmed and(changed or was_tainted or was_awaiting or(not had_prior_seen and(bind_ts is None or(evt_ts is not None and bind_ts>=evt_ts)))))
    if changed or foreign_tainted or establishes_codex_bind:
      for inflight_cid in active_in_flight_ids:
        _append_bounded_unique(tainted_call_ids,inflight_cid,128)
      active_in_flight_ids.clear()
      cold_test_spans.clear()
    if changed or foreign_tainted or(establishes_codex_bind and(was_tainted or was_awaiting or not ever_active_under_target)):
      dirty_test_shas.clear()
      pending_codex_edit_calls.clear()
    if changed or(establishes_codex_bind and(not was_tainted or not ever_active_under_target)):
      invocations.clear()
    if establishes_codex_bind and evt_ts is not None:
      last_target_bind_ts=evt_ts if last_target_bind_ts is None else max(last_target_bind_ts,evt_ts)
    if confirmed:
      ever_active_under_target=True
      if max_codex_corrupt_offset is None or evt_entry_start>max_codex_corrupt_offset:
        scan_incomplete=False
      awaiting_in_delta_bind=False
      if allow_activate_turn:
        awaiting_post_rebind_turn=False
        active_turn=cur_turn_id or str(row_payload.get('turn_id') or '').strip()
        if active_turn and(not skip_watermark_only) and(evt_entry_start>=disabled_skip_until) and(active_turn not in disabled_turn_set):
          excluded_set.discard(active_turn)
          if active_turn in excluded_turn_ids:
            excluded_turn_ids.remove(active_turn)
          _append_bounded_unique(known_turn_ids,active_turn,MAX_TRACKED_TURNS)
  def _parse_codex_bind_text(resp_text:str,cmeta:Mapping[str,str])->dict[str,Any]|None:
    tool_n=str(cmeta.get('tool') or '')
    is_rebind=tool_n in {'bind_session','identity'}
    is_bs=tool_n=='bind_session'
    raw_fb=str(cmeta.get('requested_csid') or '').strip() if is_rebind else ''
    req_sha=str(cmeta.get('requested_csid_sha') or '').strip() or _csid_sha(raw_fb) if is_rebind else ''
    fb_csid=''
    if is_bs:
      if raw_fb:
        fb_csid=raw_fb
      elif req_sha and target_client_session_id and(req_sha==_csid_sha(target_client_session_id)):
        fb_csid=target_client_session_id
    parsed=_parse_valid_binding_json_lines(resp_text,fallback_csid=fb_csid,allow_empty_csid=is_bs,tool_hint=tool_n)
    if parsed is None:
      return None
    if is_rebind and req_sha:
      explicit_c=str(parsed.get('client_session_id') or '').strip()
      if explicit_c:
        if _csid_sha(explicit_c)!=req_sha and not(tool_n=='identity' and _is_proven_identity_csid_canonicalization(str(parsed.get('uuid') or ''),explicit_c,server_proven=bool(parsed.get('_server_proven_identity')),positive_mint=bool(parsed.get('_positive_mint')))):
          return None
      elif is_bs:
        parsed={**parsed,'client_session_id':target_client_session_id if target_client_session_id and req_sha==_csid_sha(target_client_session_id) else f'sha256:{req_sha}','_used_fallback_csid':True}
      else:
        return None
    return parsed
  def _raw_ts_has_subsecond(raw_ts_val:Any)->bool:
    if isinstance(raw_ts_val,float):
      return True
    if isinstance(raw_ts_val,int) and(not isinstance(raw_ts_val,bool)):
      return raw_ts_val>=10**11
    if isinstance(raw_ts_val,str):
      return '.' in raw_ts_val or ',' in raw_ts_val
    return False
  def _check_codex_dead_binding_output(raw_out_obj:Any,*,exp_csid:str='',exp_csid_sha:str='',auto_match:bool,auto_inj:bool=False,allow_positive_recovery:bool=True,evt_ts:float|None=None,evt_has_subsec:bool=False,evt_entry_start:int=0)->None:
    nonlocal foreign_tainted,seen_bound_uuid,scan_incomplete,auto_origin_cmd_cutoff_ts,last_target_bind_ts,ever_active_under_target
    eff_exp_sha=exp_csid_sha or _csid_sha(exp_csid)
    if eff_exp_sha and eff_exp_sha in subagent_codex_map:
      return
    target_csid_sha=_csid_sha(target_client_session_id)
    has_exp_csid=bool(eff_exp_sha)
    if _predates_auto_origin_cutoff(evt_ts,evt_has_subsec,is_auto_origin=is_auto_origin,refusal_cutoff_ts=refusal_cutoff_ts,last_target_bind_ts=last_target_bind_ts,initial_auto_scan=initial_codex_auto_scan):
      has_foreign_pre_gov=bool(has_exp_csid and target_csid_sha and(eff_exp_sha!=target_csid_sha))
      if not has_foreign_pre_gov and target_agent_uuid:
        for g_obj in _unwrap_json_text_blocks(raw_out_obj):
          g_bi=g_obj.get('bound_identity') if isinstance(g_obj.get('bound_identity'),Mapping) else {}
          g_u=str(g_bi.get('agent_uuid') or g_obj.get('agent_uuid') or '').strip()
          if g_u and _UUID_RE.fullmatch(g_u) and(g_u!=target_agent_uuid) and('verdict' in g_obj or 'bound_identity' in g_obj or 'continuity_health' in g_obj):
            has_foreign_pre_gov=True
            break
      if has_foreign_pre_gov:
        for inflight_cid in active_in_flight_ids:
          _append_bounded_unique(tainted_call_ids,inflight_cid,128)
        active_in_flight_ids.clear()
        cold_test_spans.clear()
        invocations.clear()
        if refusal_cutoff_ts is not None:
          eff_g_cut=refusal_cutoff_ts+1e-06 if initial_codex_auto_scan and refusal_cutoff_ts==math.floor(refusal_cutoff_ts) else refusal_cutoff_ts
          auto_origin_cmd_cutoff_ts=eff_g_cut if auto_origin_cmd_cutoff_ts is None else max(auto_origin_cmd_cutoff_ts,eff_g_cut)
      return
    if not target_client_session_id or(foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)):
      return
    eff_cut=last_target_bind_ts if last_target_bind_ts is not None else refusal_cutoff_ts
    if eff_cut is not None and evt_ts is not None:
      cmp_cut=eff_cut if evt_has_subsec else float(math.floor(eff_cut))
      if evt_ts<cmp_cut:
        return
    if last_target_bind_ts is None and is_auto_origin and(not has_exp_csid) and(refusal_cutoff_ts is None or evt_ts is None):
      return
    dead_c_objs=_filter_dead_binding_candidate_objs(_extract_dead_binding_transport_objs(raw_out_obj))
    in_match=eff_exp_sha==target_csid_sha if has_exp_csid else bool(auto_match and(not foreign_tainted))
    if not dead_c_objs:
      if not allow_positive_recovery:
        return
      pos_in_match=eff_exp_sha==target_csid_sha if has_exp_csid else bool((auto_match or auto_inj) and(not awaiting_in_delta_bind) and(not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)) and(not seen_bound_uuid.endswith(_SIBLING_AMBIGUOUS_TAG)))
      if not awaiting_in_delta_bind and _is_positive_target_gov_response(raw_out_obj,target_agent_uuid=target_agent_uuid,target_csid=target_client_session_id,input_matched_target_csid=pos_in_match):
        if foreign_tainted and(not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)):
          foreign_tainted=False
          seen_bound_uuid=f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}' if target_agent_uuid else seen_bound_uuid
          ever_active_under_target=True
          for inflight_cid in active_in_flight_ids:
            _append_bounded_unique(tainted_call_ids,inflight_cid,128)
          active_in_flight_ids.clear()
          cold_test_spans.clear()
          invocations.clear()
          dirty_test_shas.clear()
          pending_codex_edit_calls.clear()
          if evt_ts is not None:
            last_target_bind_ts=evt_ts if last_target_bind_ts is None else max(last_target_bind_ts,evt_ts)
        if scan_incomplete and(not foreign_tainted) and(max_codex_corrupt_offset is None or evt_entry_start>max_codex_corrupt_offset):
          scan_incomplete=False
      return
    try:
      from stale_binding import classify_dead_binding_response as _codex_cls_dead
    except Exception:
      return
    for d_obj in dead_c_objs:
      if _codex_cls_dead(d_obj,cached_csid=target_client_session_id,input_matches_cached_csid=in_match) is not None:
        foreign_tainted=True
        if not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG):
          seen_bound_uuid=f'{seen_bound_uuid}{_EVICTION_TAINT_TAG}'
        for inflight_cid in active_in_flight_ids:
          _append_bounded_unique(tainted_call_ids,inflight_cid,128)
        active_in_flight_ids.clear()
        cold_test_spans.clear()
        dirty_test_shas.clear()
        pending_codex_edit_calls.clear()
        break
  def _codex_target_active_for_auto_inject()->bool:
    if foreign_tainted or awaiting_in_delta_bind or(not target_client_session_id):
      return False
    if not seen_bound_uuid:
      return True
    target_p=f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}' if target_agent_uuid else ''
    base_seen=seen_bound_uuid
    if base_seen.endswith(_EVICTION_TAINT_TAG):
      base_seen=base_seen[:-len(_EVICTION_TAINT_TAG)]
    if base_seen.endswith(_SIBLING_AMBIGUOUS_TAG):
      base_seen=base_seen[:-len(_SIBLING_AMBIGUOUS_TAG)]
    return not target_p or base_seen==target_p
  def _is_ignored_codex_subagent_bind(resp_text:str,cmeta:Mapping[str,str])->bool:
    if not subagent_codex_map:
      return False
    tool_s=str(cmeta.get('tool') or '')
    req_s=str(cmeta.get('requested_csid_sha') or '').strip() or _csid_sha(str(cmeta.get('requested_csid') or ''))
    if resp_text and _parse_onboard_json_lines_detailed(resp_text,fallback_csid='',allow_bound_identity=tool_s=='bind_session')[1]:
      return False
    cand_s=_parse_valid_binding_json_lines(resp_text,fallback_csid='',allow_empty_csid=False,tool_hint=tool_s) if resp_text else None
    resp_c_sha=_csid_sha(str(cand_s.get('client_session_id') or '')) if cand_s is not None else ''
    resp_u=str(cand_s.get('uuid') or '').strip() if cand_s is not None else ''
    if req_s:
      exp_sub_u=subagent_codex_map.get(req_s)
      if not exp_sub_u:
        if tool_s in('bind_session','identity') and(not target_client_session_id or req_s!=_csid_sha(target_client_session_id)):
          rot_c=cand_s if cand_s is not None else(_parse_valid_binding_json_lines(resp_text,fallback_csid='',allow_empty_csid=True,tool_hint=tool_s) if(resp_text and tool_s=='bind_session') else None)
          rot_u=str((rot_c or {}).get('uuid') or '').strip()
          rot_ok=bool(rot_c is not None and(rot_c.get('_bound_ok') is True if tool_s=='bind_session' else(rot_c.get('_server_proven_identity') is True and cmeta.get('readonly_lookup')!='1')))
          if rot_ok and rot_c is not None and(not rot_c.get('_non_binding')) and(not rot_c.get('_explicitly_unproven')) and(rot_c.get('_positive_mint') is not True) and rot_u and(not target_agent_uuid or rot_u!=target_agent_uuid) and rot_u in set(subagent_codex_map.values()) and(cand_s is None or resp_c_sha==req_s):
            subagent_codex_map[req_s]=rot_u
            return True
        return False
      if cand_s is not None:
        return bool(resp_c_sha==req_s and resp_u==exp_sub_u)
      cand_e=_parse_valid_binding_json_lines(resp_text,fallback_csid='',allow_empty_csid=True,tool_hint=tool_s) if resp_text else None
      return bool(cand_e is None or str(cand_e.get('uuid') or '').strip()==exp_sub_u)
    return bool(cand_s is not None and resp_c_sha in subagent_codex_map and(resp_u==subagent_codex_map[resp_c_sha]))
  def _taint_if_contradictory_codex_onboard(resp_text:str,cmeta:Mapping[str,str])->bool:
    nonlocal foreign_tainted,scan_incomplete
    tool_n_c=str(cmeta.get('tool') or '')
    is_rebind_c=tool_n_c in {'bind_session','identity'}
    is_bs_c=tool_n_c=='bind_session'
    raw_fb_c=str(cmeta.get('requested_csid') or '').strip() if is_rebind_c else ''
    req_sha_c=str(cmeta.get('requested_csid_sha') or '').strip() or _csid_sha(raw_fb_c) if is_rebind_c else ''
    fb_csid_c=''
    if is_bs_c:
      if raw_fb_c:
        fb_csid_c=raw_fb_c
      elif req_sha_c and target_client_session_id and(req_sha_c==_csid_sha(target_client_session_id)):
        fb_csid_c=target_client_session_id
    has_contradiction=bool(resp_text and _parse_onboard_json_lines_detailed(resp_text,fallback_csid=fb_csid_c,allow_bound_identity=is_bs_c)[1])
    if not has_contradiction and resp_text and is_rebind_c and req_sha_c:
      unc_c=_parse_valid_binding_json_lines(resp_text,fallback_csid='',allow_empty_csid=False,tool_hint=tool_n_c)
      if unc_c is not None and(not unc_c.get('_non_binding')):
        exp_rc=str(unc_c.get('client_session_id') or '').strip()
        has_contradiction=bool(exp_rc and _csid_sha(exp_rc)!=req_sha_c and not(tool_n_c=='identity' and _is_proven_identity_csid_canonicalization(str(unc_c.get('uuid') or ''),exp_rc,server_proven=bool(unc_c.get('_server_proven_identity')),positive_mint=bool(unc_c.get('_positive_mint')))))
    if not has_contradiction:
      return False
    foreign_tainted=True
    scan_incomplete=True
    for inflight_cid in active_in_flight_ids:
      _append_bounded_unique(tainted_call_ids,inflight_cid,128)
    active_in_flight_ids.clear()
    cold_test_spans.clear()
    invocations.clear()
    dirty_test_shas.clear()
    pending_codex_edit_calls.clear()
    return True
  def _process_codex_binding_record(entry_obj:Mapping[str,Any],p_obj:Mapping[str,Any],*,allow_activate_turn:bool=True,entry_start_offset:int=0)->tuple[bool,bool]:
    etype_val=entry_obj.get('type')
    if etype_val=='response_item':
      r_tid=p_obj.get('thread_id') or entry_obj.get('thread_id')
      if isinstance(r_tid,str) and r_tid.strip() and(r_tid.strip()!=slot):
        return(True,False)
      ptype_val=p_obj.get('type')
      if ptype_val in('function_call','mcp_tool_call','custom_tool_call'):
        cid=str(p_obj.get('call_id') or p_obj.get('id') or '').strip()
        t_name=p_obj.get('name') or p_obj.get('tool_name') or p_obj.get('tool')
        t_args=p_obj.get('arguments') or p_obj.get('input')
        t_srv=p_obj.get('server')
        cmeta=_codex_driver_onboard_call_meta(t_name,t_args,server_hint=t_srv)
        if cmeta is not None and _is_codex_readonly_identity_lookup(t_name,t_args,server_hint=t_srv):
          cmeta={**cmeta,'readonly_lookup':'1'}
        (is_g,exp_c,auto_c)=_codex_governance_call_sent_csid(t_name,t_args,server_hint=t_srv)
        if cid and is_g and(target_client_session_id or target_agent_uuid):
          pending_codex_gov_calls[cid]={'exp_csid_sha':_csid_sha(exp_c),'auto_match':bool(auto_c and _codex_target_active_for_auto_inject()),'auto_inj':bool(auto_c)}
          while len(pending_codex_gov_calls)>32:
            pending_codex_gov_calls.pop(next(iter(pending_codex_gov_calls)))
        if cid and cmeta is not None:
          pending_codex_id_calls[cid]={'tool':str(cmeta['tool']),'requested_csid_sha':_csid_sha(str(cmeta.get('requested_csid') or '')),'legacy_identity_resume':str(cmeta.get('legacy_identity_resume') or ''),'readonly_lookup':str(cmeta.get('readonly_lookup') or '')}
          while len(pending_codex_id_calls)>32:
            pending_codex_id_calls.pop(next(iter(pending_codex_id_calls)))
          return(True,False)
        return(True,False)
      if ptype_val in('function_call_output','mcp_tool_call_output','custom_tool_call_output'):
        cid=str(p_obj.get('call_id') or p_obj.get('id') or '').strip()
        cmeta=pending_codex_id_calls.pop(cid,None) if cid else None
        gmeta=pending_codex_gov_calls.pop(cid,None) if cid else None
        raw_out=p_obj.get('output')
        raw_ts_ri=p_obj.get('completed_at_ms') or entry_obj.get('timestamp')
        evt_ts=_parse_entry_timestamp(raw_ts_ri)
        evt_sub_ri=_raw_ts_has_subsecond(raw_ts_ri)
        if cmeta is not None:
          resp_text=_extract_codex_tool_response_text(raw_out)
          if _is_ignored_codex_subagent_bind(resp_text,cmeta):
            return(True,False)
          parsed_resp=_parse_codex_bind_text(resp_text,cmeta)
          if cmeta.get('readonly_lookup')=='1' and(not _response_created_new_identity(parsed_resp)):
            return(True,False)
          if parsed_resp is None and _taint_if_contradictory_codex_onboard(resp_text,cmeta):
            return(True,True)
          _on_codex_binding_response(parsed_resp,cmeta['tool'],p_obj,evt_ts,evt_has_subsec=evt_sub_ri,allow_activate_turn=allow_activate_turn,evt_entry_start=entry_start_offset,legacy_identity_resume=cmeta.get('legacy_identity_resume')=='1')
          if parsed_resp is None and gmeta is not None:
            _check_codex_dead_binding_output(raw_out,exp_csid_sha=str(gmeta.get('exp_csid_sha') or ''),auto_match=bool(gmeta.get('auto_match')),auto_inj=bool(gmeta.get('auto_inj')),allow_positive_recovery=False,evt_ts=evt_ts,evt_has_subsec=evt_sub_ri,evt_entry_start=entry_start_offset)
          return(True,True)
        if gmeta is not None:
          _check_codex_dead_binding_output(raw_out,exp_csid_sha=str(gmeta.get('exp_csid_sha') or ''),auto_match=bool(gmeta.get('auto_match')),auto_inj=bool(gmeta.get('auto_inj')),evt_ts=evt_ts,evt_has_subsec=evt_sub_ri,evt_entry_start=entry_start_offset)
      return(True,False)
    if etype_val!='event_msg':
      return(False,False)
    ptype_val=p_obj.get('type')
    if ptype_val=='mcp_tool_call_end':
      m_tid=p_obj.get('thread_id') or entry_obj.get('thread_id')
      if isinstance(m_tid,str) and m_tid.strip() and(m_tid.strip()!=slot):
        return(True,False)
      inv_obj=p_obj.get('invocation')
      if isinstance(inv_obj,Mapping):
        m_tool=inv_obj.get('tool') or inv_obj.get('name')
        m_args=inv_obj.get('arguments')
        m_srv=inv_obj.get('server')
        cmeta=_codex_driver_onboard_call_meta(m_tool,m_args,server_hint=m_srv)
        if cmeta is not None and _is_codex_readonly_identity_lookup(m_tool,m_args,server_hint=m_srv):
          cmeta={**cmeta,'readonly_lookup':'1'}
        (is_g,exp_c,auto_c)=_codex_governance_call_sent_csid(m_tool,m_args,server_hint=m_srv)
        res_obj=p_obj.get('result')
        raw_ts_mce=p_obj.get('completed_at_ms') or entry_obj.get('timestamp')
        evt_ts=_parse_entry_timestamp(raw_ts_mce)
        evt_sub_mce=_raw_ts_has_subsecond(raw_ts_mce)
        if cmeta is not None:
          if isinstance(res_obj,Mapping) and('Err' in res_obj or res_obj.get('isError') is True or res_obj.get('is_error') is True):
            ok_res=None
          else:
            ok_res=res_obj.get('Ok') if isinstance(res_obj,Mapping) else res_obj
          resp_text=_extract_codex_tool_response_text(ok_res) if ok_res is not None else ''
          if _is_ignored_codex_subagent_bind(resp_text,cmeta):
            return(True,False)
          parsed_resp=_parse_codex_bind_text(resp_text,cmeta)
          if cmeta.get('readonly_lookup')=='1' and(not _response_created_new_identity(parsed_resp)):
            return(True,False)
          if parsed_resp is None and _taint_if_contradictory_codex_onboard(resp_text,cmeta):
            return(True,True)
          _on_codex_binding_response(parsed_resp,cmeta['tool'],p_obj,evt_ts,evt_has_subsec=evt_sub_mce,allow_activate_turn=allow_activate_turn,evt_entry_start=entry_start_offset,legacy_identity_resume=cmeta.get('legacy_identity_resume')=='1')
          if parsed_resp is None and is_g:
            _check_codex_dead_binding_output(res_obj,exp_csid=exp_c,auto_match=bool(auto_c and _codex_target_active_for_auto_inject()),auto_inj=bool(auto_c),allow_positive_recovery=False,evt_ts=evt_ts,evt_has_subsec=evt_sub_mce,evt_entry_start=entry_start_offset)
          return(True,True)
        if is_g:
          _check_codex_dead_binding_output(res_obj,exp_csid=exp_c,auto_match=bool(auto_c and _codex_target_active_for_auto_inject()),auto_inj=bool(auto_c),evt_ts=evt_ts,evt_has_subsec=evt_sub_mce,evt_entry_start=entry_start_offset)
      return(True,False)
    if ptype_val=='item_completed' and p_obj.get('thread_id')==slot:
      it_obj=p_obj.get('item')
      if isinstance(it_obj,dict) and it_obj.get('type') in('McpToolCall','mcp_tool_call'):
        i_tool=it_obj.get('tool') or it_obj.get('name')
        i_args=it_obj.get('arguments')
        i_srv=it_obj.get('server')
        cmeta=_codex_driver_onboard_call_meta(i_tool,i_args,server_hint=i_srv)
        if cmeta is not None and _is_codex_readonly_identity_lookup(i_tool,i_args,server_hint=i_srv):
          cmeta={**cmeta,'readonly_lookup':'1'}
        (is_g,exp_c,auto_c)=_codex_governance_call_sent_csid(i_tool,i_args,server_hint=i_srv)
        raw_ts_ic=p_obj.get('completed_at_ms') or it_obj.get('completed_at_ms') or it_obj.get('completed_at') or entry_obj.get('timestamp')
        evt_ts=_parse_entry_timestamp(raw_ts_ic)
        evt_sub_ic=_raw_ts_has_subsecond(raw_ts_ic)
        if cmeta is not None and it_obj.get('status')=='completed' and(not it_obj.get('error')):
          resp_text=_extract_codex_tool_response_text(it_obj.get('result'))
          if _is_ignored_codex_subagent_bind(resp_text,cmeta):
            return(True,False)
          parsed_resp=_parse_codex_bind_text(resp_text,cmeta)
          if cmeta.get('readonly_lookup')=='1' and(not _response_created_new_identity(parsed_resp)):
            return(True,False)
          if parsed_resp is None and _taint_if_contradictory_codex_onboard(resp_text,cmeta):
            return(True,True)
          _on_codex_binding_response(parsed_resp,cmeta['tool'],p_obj,evt_ts,evt_has_subsec=evt_sub_ic,allow_activate_turn=allow_activate_turn,evt_entry_start=entry_start_offset,legacy_identity_resume=cmeta.get('legacy_identity_resume')=='1')
          if parsed_resp is None and is_g:
            _check_codex_dead_binding_output(it_obj.get('result'),exp_csid=exp_c,auto_match=bool(auto_c and _codex_target_active_for_auto_inject()),auto_inj=bool(auto_c),allow_positive_recovery=False,evt_ts=evt_ts,evt_has_subsec=evt_sub_ic,evt_entry_start=entry_start_offset)
          return(True,True)
        if is_g:
          _check_codex_dead_binding_output(it_obj.get('result') if it_obj.get('result') is not None else it_obj.get('error'),exp_csid=exp_c,auto_match=bool(auto_c and _codex_target_active_for_auto_inject()),auto_inj=bool(auto_c),evt_ts=evt_ts,evt_has_subsec=evt_sub_ic,evt_entry_start=entry_start_offset)
        if cmeta is not None:
          return(True,False)
    return(False,False)
  win_entries:list[tuple[int,int,dict[str,Any]]]=[(start+rs,start+re,row) for(rs,re,row) in entries]
  partial_gap=bool(start>offset and gap_scanned_end<start)
  cold_last_turn_id=str(previous.get('cold_last_turn_id') or '').strip() if same and previous.get('cold_gap_scan') is True else ''
  raw_cl_ts=previous.get('cold_last_turn_ts') if same and previous.get('cold_gap_scan') is True else None
  cold_last_turn_ts:float|None=float(raw_cl_ts) if isinstance(raw_cl_ts,(int,float)) and(not isinstance(raw_cl_ts,bool)) else None
  def _is_codex_binding_row(entry_obj:Mapping[str,Any],p_obj:Mapping[str,Any])->bool:
    et_b=entry_obj.get('type')
    if et_b=='response_item':
      return p_obj.get('type') in('function_call','mcp_tool_call','custom_tool_call','function_call_output','mcp_tool_call_output','custom_tool_call_output')
    if et_b=='event_msg':
      pt_b=p_obj.get('type')
      if pt_b=='mcp_tool_call_end':
        return True
      if pt_b=='item_completed' and p_obj.get('thread_id')==slot:
        it_b=p_obj.get('item')
        return isinstance(it_b,dict) and it_b.get('type') in('McpToolCall','mcp_tool_call')
    return False
  if not continuous_cursor:
    if partial_gap:
      cold_processed_end=offset
      hit_cold_deadline=False
      for(c_idx,(_gs,_ge,row)) in enumerate(gap_rows):
        if c_idx>0 and deadline is not None and(time.monotonic()>=deadline):
          hit_cold_deadline=True
          break
        if row.get('__corrupt_jsonl__') is True:
          if not ignore_pre_turn_binds:
            for inflight_cid in active_in_flight_ids:
              _append_bounded_unique(tainted_call_ids,inflight_cid,128)
            active_in_flight_ids.clear()
            cold_test_spans.clear()
            scan_incomplete=True
          cold_processed_end=_ge
          continue
        p=row.get('payload')
        if not isinstance(p,dict):
          cold_processed_end=_ge
          continue
        if _gs<disabled_skip_until:
          obs_ts=_parse_entry_timestamp(row.get('timestamp') or p.get('completed_at_ms') or p.get('started_at_ms') or p.get('timestamp'))
          if obs_ts is not None:
            disabled_skip_until_ts=obs_ts if disabled_skip_until_ts is None else max(disabled_skip_until_ts,obs_ts)
        if row.get('type')=='event_msg' and p.get('type')=='task_started':
          tid=p.get('turn_id')
          if isinstance(tid,str) and tid.strip():
            clean_old_tid=tid.strip()
            if cold_last_turn_id and cold_last_turn_id!=clean_old_tid:
              excluded_set.add(cold_last_turn_id)
              _append_bounded_unique(excluded_turn_ids,cold_last_turn_id,MAX_EXCLUDED_TURNS)
            for inflight_cid in active_in_flight_ids:
              _append_bounded_unique(tainted_call_ids,inflight_cid,128)
            active_in_flight_ids.clear()
            cold_test_spans.clear()
            cold_last_turn_id=clean_old_tid
            cold_last_turn_start=_gs
            cold_last_turn_ts=_parse_entry_timestamp(row.get('timestamp') or p.get('timestamp'))
            cur_turn_id=clean_old_tid
            if skip_watermark_only or _gs<disabled_skip_until:
              disabled_turn_set.add(clean_old_tid)
              _append_bounded_unique(disabled_turn_ids,clean_old_tid,MAX_EXCLUDED_TURNS)
              excluded_set.add(clean_old_tid)
              _append_bounded_unique(excluded_turn_ids,clean_old_tid,MAX_EXCLUDED_TURNS)
        elif not skip_watermark_only and _gs>=disabled_skip_until and row.get('type')=='response_item' and cold_last_turn_id and(not foreign_tainted) and(not scan_incomplete) and(not awaiting_in_delta_bind) and(_gs<_ge) and(_ge-_gs<=1024*1024) and(p.get('type') in('function_call_output','custom_tool_call_output') or(p.get('type') in('function_call','custom_tool_call') and str(p.get('name') or p.get('tool_name') or '').strip()=='apply_patch')):
          cold_test_spans=(cold_test_spans+[[_gs,_ge]])[-32:]
          if not ignore_pre_turn_binds:
            _process_codex_binding_record(row,p,allow_activate_turn=False,entry_start_offset=_gs)
          cold_processed_end=_ge
          continue
        elif not ignore_pre_turn_binds and _process_codex_binding_record(row,p,allow_activate_turn=False,entry_start_offset=_gs)[0]:
          cold_processed_end=_ge
          continue
        elif ignore_pre_turn_binds and _is_codex_binding_row(row,p):
          if not skip_watermark_only and _gs>=disabled_skip_until and cold_last_turn_id and(_gs<_ge) and(_ge-_gs<=1024*1024):
            cold_test_spans=(cold_test_spans+[[_gs,_ge]])[-32:]
          cold_processed_end=_ge
          continue
        elif row.get('type')=='event_msg' and p.get('type')=='item_started' and(p.get('thread_id')==slot):
          it_pre=p.get('item')
          if isinstance(it_pre,dict) and it_pre.get('type')=='CommandExecution':
            cid_pre=it_pre.get('id')
            if isinstance(cid_pre,str) and cid_pre:
              s_ts_pre=_parse_entry_timestamp(p.get('started_at_ms') or it_pre.get('started_at_ms') or it_pre.get('started_at') or it_pre.get('created_at') or row.get('timestamp'))
              s_tid_pre=str(p.get('turn_id') or '').strip()
              if skip_watermark_only or _gs<disabled_skip_until or(not cold_last_turn_id) or(s_tid_pre and s_tid_pre!=cold_last_turn_id) or foreign_tainted or scan_incomplete or awaiting_in_delta_bind or(bind_ts is not None and s_ts_pre is not None and(s_ts_pre<bind_ts)) or(last_target_bind_ts is not None and s_ts_pre is not None and(s_ts_pre<last_target_bind_ts)) or(auto_origin_cmd_cutoff_ts is not None and s_ts_pre is not None and(s_ts_pre<auto_origin_cmd_cutoff_ts)):
                _append_bounded_unique(tainted_call_ids,cid_pre,128)
              else:
                _append_bounded_unique(active_in_flight_ids,cid_pre,64)
        elif row.get('type')=='event_msg' and p.get('type')=='item_completed' and(p.get('thread_id')==slot):
          it_done=p.get('item')
          it_tid=str(p.get('turn_id') or '').strip()
          if(skip_watermark_only or _gs<disabled_skip_until) and isinstance(it_done,dict) and(it_done.get('type')=='CommandExecution'):
            dis_cid=it_done.get('id')
            if isinstance(dis_cid,str) and dis_cid and(_codex_raw_command_passes_prefilter(it_done.get('command')) is not None):
              dis_key=hashlib.sha256(dis_cid.encode('utf-8')).hexdigest()
              _append_bounded_unique(completed,dis_key,MAX_COMPLETED_TEST_IDS)
          if not skip_watermark_only and _gs>=disabled_skip_until and isinstance(it_done,dict) and(it_done.get('type') in('CommandExecution','FileChange')) and cold_last_turn_id and(not it_tid or it_tid==cold_last_turn_id) and(not foreign_tainted) and(not scan_incomplete) and(not awaiting_in_delta_bind) and(_gs<_ge) and(_ge-_gs<=1024*1024):
            cold_test_spans=(cold_test_spans+[[_gs,_ge]])[-32:]
        cold_processed_end=_ge
      if skip_watermark_only:
        for inflight_cid in active_in_flight_ids:
          _append_bounded_unique(tainted_call_ids,inflight_cid,128)
        active_in_flight_ids.clear()
      return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':cold_processed_end if hit_cold_deadline else gap_scanned_end,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':disabled_skip_until_ts,'cold_gap_scan':True,'cold_last_turn_id':cold_last_turn_id,'cold_last_turn_start':cold_last_turn_start,'cold_last_turn_ts':cold_last_turn_ts,'cold_test_spans':cold_test_spans,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':disabled_turn_ids,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':awaiting_in_delta_bind,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    combined_cold=gap_rows+win_entries
    if last_nl<0 and(not combined_cold) and(not cold_last_turn_id):
      return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':start,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':disabled_skip_until_ts,'cold_gap_scan':False,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':disabled_turn_ids,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    last_turn_idx:int|None=None
    for index in range(len(combined_cold)-1,-1,-1):
      row=combined_cold[index][2]
      p=row.get('payload',{})
      if row.get('type')=='event_msg' and isinstance(p,dict) and(p.get('type')=='task_started'):
        last_turn_idx=index
        break
    if last_turn_idx is not None:
      if cold_last_turn_id:
        excluded_set.add(cold_last_turn_id)
        _append_bounded_unique(excluded_turn_ids,cold_last_turn_id,MAX_EXCLUDED_TURNS)
      for inflight_cid in active_in_flight_ids:
        _append_bounded_unique(tainted_call_ids,inflight_cid,128)
      active_in_flight_ids.clear()
      for(_as,_ae,row) in combined_cold[:last_turn_idx]:
        if row.get('__corrupt_jsonl__') is True:
          if not ignore_pre_turn_binds:
            for inflight_cid in active_in_flight_ids:
              _append_bounded_unique(tainted_call_ids,inflight_cid,128)
            active_in_flight_ids.clear()
            scan_incomplete=True
          continue
        p=row.get('payload')
        if not isinstance(p,dict):
          continue
        if row.get('type')=='event_msg' and p.get('type')=='task_started':
          tid=p.get('turn_id')
          if isinstance(tid,str) and tid.strip():
            clean_old_tid=tid.strip()
            cur_turn_id=clean_old_tid
            excluded_set.add(clean_old_tid)
            _append_bounded_unique(excluded_turn_ids,clean_old_tid,MAX_EXCLUDED_TURNS)
        elif not ignore_pre_turn_binds and _process_codex_binding_record(row,p,allow_activate_turn=False,entry_start_offset=_as)[0]:
          continue
        elif row.get('type')=='event_msg' and p.get('type')=='item_started' and(p.get('thread_id')==slot):
          it_pre=p.get('item')
          if isinstance(it_pre,dict) and it_pre.get('type')=='CommandExecution':
            cid_pre=it_pre.get('id')
            if isinstance(cid_pre,str) and cid_pre:
              _append_bounded_unique(tainted_call_ids,cid_pre,128)
      (start_row_start,_start_row_end,start_row)=combined_cold[last_turn_idx]
      start_row_p=start_row.get('payload',{})
      if isinstance(start_row_p,dict):
        cur_tid=start_row_p.get('turn_id')
        if isinstance(cur_tid,str) and cur_tid.strip():
          clean_tid=cur_tid.strip()
          cur_turn_id=clean_tid
          start_turn_ts=_parse_entry_timestamp(start_row.get('timestamp') or start_row_p.get('timestamp'))
          if skip_watermark_only or start_row_start<disabled_skip_until or(awaiting_in_delta_bind and(not(bind_ts is not None and start_turn_ts is not None and(start_turn_ts>=bind_ts)))):
            if skip_watermark_only or start_row_start<disabled_skip_until:
              disabled_turn_set.add(clean_tid)
              _append_bounded_unique(disabled_turn_ids,clean_tid,MAX_EXCLUDED_TURNS)
            excluded_set.add(clean_tid)
            _append_bounded_unique(excluded_turn_ids,clean_tid,MAX_EXCLUDED_TURNS)
            if start_turn_ts is not None and start_row_start<disabled_skip_until:
              disabled_skip_until_ts=start_turn_ts if disabled_skip_until_ts is None else max(disabled_skip_until_ts,start_turn_ts)
          elif clean_tid not in excluded_set:
            _append_bounded_unique(known_turn_ids,clean_tid,MAX_TRACKED_TURNS)
            awaiting_post_rebind_turn=False
            awaiting_in_delta_bind=False
        elif not awaiting_in_delta_bind:
          awaiting_post_rebind_turn=False
      initial_processed_end=combined_cold[last_turn_idx][1]
      active_entries=combined_cold[last_turn_idx+1:]
    elif cold_last_turn_id:
      cur_turn_id=cold_last_turn_id
      if skip_watermark_only or cold_last_turn_start<disabled_skip_until or(awaiting_in_delta_bind and(not(bind_ts is not None and cold_last_turn_ts is not None and(cold_last_turn_ts>=bind_ts)))):
        if skip_watermark_only or cold_last_turn_start<disabled_skip_until:
          disabled_turn_set.add(cold_last_turn_id)
          _append_bounded_unique(disabled_turn_ids,cold_last_turn_id,MAX_EXCLUDED_TURNS)
        excluded_set.add(cold_last_turn_id)
        _append_bounded_unique(excluded_turn_ids,cold_last_turn_id,MAX_EXCLUDED_TURNS)
      elif cold_last_turn_id not in excluded_set:
        _append_bounded_unique(known_turn_ids,cold_last_turn_id,MAX_TRACKED_TURNS)
        awaiting_post_rebind_turn=False
        awaiting_in_delta_bind=False
      initial_processed_end=offset
      active_entries=prior_cold_rows+combined_cold
    else:
      for(_as,_ae,row) in combined_cold:
        if row.get('__corrupt_jsonl__') is True:
          for inflight_cid in active_in_flight_ids:
            _append_bounded_unique(tainted_call_ids,inflight_cid,128)
          active_in_flight_ids.clear()
          scan_incomplete=True
          continue
        p=row.get('payload')
        if not isinstance(p,dict):
          continue
        if _process_codex_binding_record(row,p,allow_activate_turn=False,entry_start_offset=_as)[0]:
          continue
        if row.get('type')=='event_msg' and p.get('type')=='item_started' and(p.get('thread_id')==slot):
          it_pre=p.get('item')
          if isinstance(it_pre,dict) and it_pre.get('type')=='CommandExecution':
            cid_pre=it_pre.get('id')
            if isinstance(cid_pre,str) and cid_pre:
              _append_bounded_unique(tainted_call_ids,cid_pre,128)
      return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':end,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':disabled_skip_until_ts,'cold_gap_scan':False,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':disabled_turn_ids,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
  else:
    initial_processed_end=offset
    if partial_gap:
      active_entries=gap_rows
    else:
      active_entries=gap_rows+win_entries
      if last_nl<0 and(not active_entries):
        return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':start,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':disabled_skip_until_ts,'cold_gap_scan':False,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':disabled_turn_ids,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
  seen=set(completed)
  processed_end=initial_processed_end
  loop_hit_deadline=False
  rem_cold_spans:list[list[int]]=[]
  for(entry_idx,(entry_start,entry_end,entry)) in enumerate(active_entries):
    if(not partial_gap or entry_idx>0) and deadline is not None and(time.monotonic()>=deadline):
      loop_hit_deadline=True
      rem_cold_spans=[[s_rem,e_rem] for(s_rem,e_rem,_) in active_entries[entry_idx:] if e_rem<=offset]
      break
    if entry.get('__corrupt_jsonl__') is True:
      for inflight_cid in active_in_flight_ids:
        _append_bounded_unique(incomplete_call_ids,inflight_cid,128)
      active_in_flight_ids.clear()
      scan_incomplete=True
      max_codex_corrupt_offset=entry_start if max_codex_corrupt_offset is None else max(max_codex_corrupt_offset,entry_start)
      processed_end=max(processed_end,entry_end)
      continue
    etype=entry.get('type')
    p=entry.get('payload')
    if not isinstance(p,dict):
      processed_end=max(processed_end,entry_end)
      continue
    if entry_start<disabled_skip_until:
      obs_e_ts=_parse_entry_timestamp(entry.get('timestamp') or p.get('completed_at_ms') or p.get('started_at_ms') or p.get('timestamp'))
      if obs_e_ts is not None:
        disabled_skip_until_ts=obs_e_ts if disabled_skip_until_ts is None else max(disabled_skip_until_ts,obs_e_ts)
    elif not skip_watermark_only and etype=='response_item':
      ri_pt=p.get('type')
      ri_cid=str(p.get('call_id') or p.get('id') or '').strip()
      if ri_pt in('function_call','custom_tool_call') and str(p.get('name') or p.get('tool_name') or '').strip()=='apply_patch':
        ap_call_ok=bool(not foreign_tainted and(not awaiting_in_delta_bind) and(not awaiting_post_rebind_turn) and(not(cur_turn_id and(cur_turn_id in excluded_set or cur_turn_id in disabled_turn_set))))
        ap_toks=_extract_apply_patch_test_tokens(p.get('input') if p.get('input') is not None else p.get('arguments'),norm_meta_cwd) if ap_call_ok else[]
        if ap_toks and ri_cid:
          pending_codex_edit_calls[ri_cid]=ap_toks
          while len(pending_codex_edit_calls)>32:
            pending_codex_edit_calls.pop(next(iter(pending_codex_edit_calls)))
      elif ri_pt in('function_call_output','custom_tool_call_output') and ri_cid and ri_cid in pending_codex_edit_calls:
        prev_ap_toks=pending_codex_edit_calls.pop(ri_cid,[])
        ap_ts=_parse_entry_timestamp(entry.get('timestamp') or p.get('timestamp'))
        ap_active=bool(not foreign_tainted and(not awaiting_in_delta_bind) and(not awaiting_post_rebind_turn) and(not(cur_turn_id and(cur_turn_id in excluded_set or cur_turn_id in disabled_turn_set))) and(not any((c_ts is not None and ap_ts is not None and ap_ts<c_ts for c_ts in(bind_ts,last_target_bind_ts,auto_origin_cmd_cutoff_ts)))) and(not(disabled_skip_until_ts is not None and ap_ts is not None and ap_ts<=disabled_skip_until_ts)))
        if ap_active and _codex_apply_patch_output_succeeded(p.get('output')) and prev_ap_toks:
          for t_ap in prev_ap_toks:
            _append_bounded_unique(dirty_test_shas,t_ap,64)
    if _process_codex_binding_record(entry,p,entry_start_offset=entry_start)[0]:
      processed_end=max(processed_end,entry_end)
      continue
    if etype!='event_msg':
      processed_end=max(processed_end,entry_end)
      continue
    ptype=p.get('type')
    if skip_watermark_only or entry_start<disabled_skip_until:
      raw_dis_tid=p.get('turn_id')
      if isinstance(raw_dis_tid,str) and raw_dis_tid.strip():
        clean_dis_tid=raw_dis_tid.strip()
        disabled_turn_set.add(clean_dis_tid)
        _append_bounded_unique(disabled_turn_ids,clean_dis_tid,MAX_EXCLUDED_TURNS)
        excluded_set.add(clean_dis_tid)
        _append_bounded_unique(excluded_turn_ids,clean_dis_tid,MAX_EXCLUDED_TURNS)
        if clean_dis_tid in known_turn_ids:
          known_turn_ids.remove(clean_dis_tid)
    if ptype=='task_started':
      tid=p.get('turn_id')
      clean_tid=tid.strip() if isinstance(tid,str) and tid.strip() else ''
      if clean_tid:
        cur_turn_id=clean_tid
      turn_ts=_parse_entry_timestamp(entry.get('timestamp') or p.get('timestamp'))
      if skip_watermark_only or entry_start<disabled_skip_until or(awaiting_in_delta_bind and(not(bind_ts is not None and turn_ts is not None and(turn_ts>=bind_ts)))):
        if clean_tid:
          if skip_watermark_only or entry_start<disabled_skip_until:
            disabled_turn_set.add(clean_tid)
            _append_bounded_unique(disabled_turn_ids,clean_tid,MAX_EXCLUDED_TURNS)
          excluded_set.add(clean_tid)
          _append_bounded_unique(excluded_turn_ids,clean_tid,MAX_EXCLUDED_TURNS)
      else:
        awaiting_post_rebind_turn=False
        awaiting_in_delta_bind=False
        if clean_tid and clean_tid not in excluded_set:
          _append_bounded_unique(known_turn_ids,clean_tid,MAX_TRACKED_TURNS)
      processed_end=max(processed_end,entry_end)
      continue
    if ptype=='item_started' and p.get('thread_id')==slot:
      s_item=p.get('item')
      if isinstance(s_item,dict) and s_item.get('type')=='CommandExecution':
        s_cid=s_item.get('id')
        if isinstance(s_cid,str) and s_cid:
          s_ts=_parse_entry_timestamp(p.get('started_at_ms') or s_item.get('started_at_ms') or s_item.get('started_at') or s_item.get('created_at') or entry.get('timestamp'))
          s_tid_raw=p.get('turn_id')
          s_tid=s_tid_raw.strip() if isinstance(s_tid_raw,str) else ''
          turn_blocked=bool(awaiting_post_rebind_turn or awaiting_in_delta_bind or(s_tid and s_tid in excluded_set) or((known_turn_ids or excluded_set) and(not s_tid)))
          if skip_watermark_only or entry_start<disabled_skip_until or foreign_tainted or turn_blocked or(bind_ts is not None and s_ts is not None and(s_ts<bind_ts)) or(last_target_bind_ts is not None and s_ts is not None and(s_ts<last_target_bind_ts)) or(auto_origin_cmd_cutoff_ts is not None and s_ts is not None and(s_ts<auto_origin_cmd_cutoff_ts)):
            _append_bounded_unique(tainted_call_ids,s_cid,128)
          elif scan_incomplete:
            _append_bounded_unique(incomplete_call_ids,s_cid,128)
          else:
            _append_bounded_unique(active_in_flight_ids,s_cid,64)
      processed_end=max(processed_end,entry_end)
      continue
    if ptype!='item_completed' or p.get('thread_id')!=slot:
      processed_end=max(processed_end,entry_end)
      continue
    item=p.get('item')
    if awaiting_post_rebind_turn or awaiting_in_delta_bind:
      processed_end=max(processed_end,entry_end)
      continue
    item_tid_raw=p.get('turn_id')
    item_tid=item_tid_raw.strip() if isinstance(item_tid_raw,str) and item_tid_raw.strip() else ''
    is_disabled_turn_item=bool(item_tid and item_tid in disabled_turn_set)
    if known_turn_ids or excluded_set:
      if not item_tid or(item_tid in excluded_set and(not is_disabled_turn_item)):
        processed_end=max(processed_end,entry_end)
        continue
      if known_turn_ids and item_tid not in known_turn_ids and(not is_disabled_turn_item):
        processed_end=max(processed_end,entry_end)
        continue
    elif item_tid and item_tid in excluded_set and(not is_disabled_turn_item):
      processed_end=max(processed_end,entry_end)
      continue
    if isinstance(item,dict) and item.get('type')=='FileChange' and(not skip_watermark_only) and(entry_start>=disabled_skip_until) and(not is_disabled_turn_item) and(not foreign_tainted) and(item.get('status') not in('failed','declined')):
      fc_ts=_parse_entry_timestamp(p.get('started_at_ms') or p.get('completed_at_ms') or entry.get('timestamp'))
      fc_cut_ok=not any((c_ts is not None and fc_ts is not None and fc_ts<c_ts for c_ts in(bind_ts,last_target_bind_ts,auto_origin_cmd_cutoff_ts))) and(not(disabled_skip_until_ts is not None and fc_ts is not None and fc_ts<=disabled_skip_until_ts))
      fc_cwd,_=_normalize_host_cwd(item.get('cwd') or p.get('cwd') or raw_meta_cwd)
      fc_paths:list[Any]=[]
      if fc_cut_ok and isinstance(item.get('path'),str):
        fc_paths.append(item['path'])
      raw_chgs=item.get('changes') if fc_cut_ok else None
      if isinstance(raw_chgs,list):
        for chg_it in raw_chgs:
          if isinstance(chg_it,Mapping):
            fc_paths.append(chg_it.get('path') or chg_it.get('file_path'))
      elif isinstance(raw_chgs,Mapping):
        fc_paths.extend(raw_chgs.keys())
      for fp_cand in fc_paths:
        fc_tok=_edited_test_token(fp_cand,fc_cwd or norm_meta_cwd)
        if fc_tok:
          _append_bounded_unique(dirty_test_shas,fc_tok,64)
      processed_end=max(processed_end,entry_end)
      continue
    if not isinstance(item,dict) or item.get('type')!='CommandExecution':
      processed_end=max(processed_end,entry_end)
      continue
    status=item.get('status')
    if status not in('completed','failed'):
      processed_end=max(processed_end,entry_end)
      continue
    call_id=item.get('id')
    if not isinstance(call_id,str) or not call_id:
      processed_end=max(processed_end,entry_end)
      continue
    raw_code=item.get('exit_code')
    if not(isinstance(raw_code,int) and(not isinstance(raw_code,bool))):
      processed_end=max(processed_end,entry_end)
      continue
    if status=='failed' and raw_code==0:
      processed_end=max(processed_end,entry_end)
      continue
    pre_binding_snapshot={'known_turn_ids':list(known_turn_ids[-MAX_TRACKED_TURNS:]),'excluded_turn_ids':list(excluded_turn_ids[-MAX_EXCLUDED_TURNS:]),'disabled_turn_ids':list(disabled_turn_ids[-MAX_EXCLUDED_TURNS:]),'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':awaiting_in_delta_bind,'active_in_flight_ids':list(active_in_flight_ids[-64:]),'tainted_call_ids':list(tainted_call_ids[-128:]),'incomplete_call_ids':list(incomplete_call_ids[-128:]),'pending_codex_id_calls':dict(pending_codex_id_calls),'pending_codex_gov_calls':dict(pending_codex_gov_calls),'pending_codex_edit_calls':dict(pending_codex_edit_calls),'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'dirty_test_shas':list(dirty_test_shas[-64:])}
    if call_id in active_in_flight_ids:
      active_in_flight_ids.remove(call_id)
    was_tainted_start=call_id in tainted_call_ids
    if was_tainted_start:
      tainted_call_ids.remove(call_id)
    was_incomplete_start=call_id in incomplete_call_ids
    if was_incomplete_start:
      incomplete_call_ids.remove(call_id)
    item_started_ts=_parse_entry_timestamp(p.get('started_at_ms') or item.get('started_at_ms') or item.get('started_at') or item.get('created_at'))
    item_completed_ts=_parse_entry_timestamp(p.get('completed_at_ms') or item.get('completed_at_ms') or item.get('completed_at') or entry.get('timestamp'))
    eff_codex_ts=item_started_ts if item_started_ts is not None else item_completed_ts
    if bind_ts is not None and item_started_ts is not None and(item_started_ts<bind_ts):
      was_tainted_start=True
    if last_target_bind_ts is not None and(eff_codex_ts is None or eff_codex_ts<last_target_bind_ts):
      was_tainted_start=True
    if auto_origin_cmd_cutoff_ts is not None and(eff_codex_ts is None or eff_codex_ts<auto_origin_cmd_cutoff_ts):
      was_tainted_start=True
    if disabled_skip_until_ts is not None and eff_codex_ts is not None and(eff_codex_ts<=disabled_skip_until_ts):
      was_tainted_start=True
    if entry_start<reverify_cmd_floor:
      processed_end=max(processed_end,entry_end)
      continue
    exit_code=str(raw_code)
    key=hashlib.sha256(call_id.encode('utf-8')).hexdigest()
    chosen_raw_cwd:Any=None
    for cand_cwd in(item.get('cwd'),p.get('cwd'),raw_meta_cwd):
      if cand_cwd is not None and(not(isinstance(cand_cwd,str) and(not cand_cwd.strip()))):
        chosen_raw_cwd=cand_cwd
        break
    (item_cwd,item_cwd_bad)=_normalize_host_cwd(chosen_raw_cwd)
    if key in seen:
      if dirty_test_shas and(not skip_watermark_only) and(entry_start>=disabled_skip_until) and(not is_disabled_turn_item) and(not foreign_tainted) and(not scan_incomplete) and(not was_incomplete_start) and(not was_tainted_start):
        seen_raw_cmd=_codex_raw_command_passes_prefilter(item.get('command'))
        if seen_raw_cmd is not None:
          (s_out,s_hit,s_miss)=_codex_command_output_and_cache_flags(item)
          s_meta=extract_command_metadata(seen_raw_cmd,cwd=item_cwd,cwd_unknown=item_cwd_bad,require_cwd_for_scope=True)
          s_pr=classify_test_command(command=s_meta,output=s_out,exit_code=exit_code,slot='',home=home,cache_hit=s_hit,cache_miss=s_miss,apply_ledger=False)
          if s_pr.get('emit') in('test_passed','test_failed'):
            _consume_matching_dirty_tests(dirty_test_shas,s_meta,item_cwd,outcome_emit=str(s_pr.get('emit')),output=s_out)
      processed_end=max(processed_end,entry_end)
      continue
    raw_cmd=_codex_raw_command_passes_prefilter(item.get('command'))
    if raw_cmd is None:
      if raw_code==0 and(not skip_watermark_only) and(entry_start>=disabled_skip_until) and(not is_disabled_turn_item) and(not foreign_tainted) and(not was_tainted_start):
        for sh_tok in _extract_shell_written_test_tokens(item.get('command'),item_cwd if not item_cwd_bad else norm_meta_cwd):
          _append_bounded_unique(dirty_test_shas,sh_tok,64)
      processed_end=max(processed_end,entry_end)
      continue
    (output,cache_hit,cache_miss)=_codex_command_output_and_cache_flags(item)
    seen.add(key)
    completed.append(key)
    processed_end=max(processed_end,entry_end)
    if skip_watermark_only or entry_start<disabled_skip_until or is_disabled_turn_item or foreign_tainted or scan_incomplete or was_incomplete_start or was_tainted_start:
      if not skip_watermark_only and entry_start>=disabled_skip_until and(not is_disabled_turn_item):
        if(scan_incomplete or was_incomplete_start) and(not foreign_tainted) and(not was_tainted_start):
          probe_v=classify_test_command(command=extract_command_metadata(raw_cmd,cwd=item_cwd,cwd_unknown=item_cwd_bad,require_cwd_for_scope=True),output=output,exit_code=exit_code,slot='',home=home,apply_ledger=False)
          if probe_v.get('emit') in('test_passed','test_failed') or probe_v.get('kind') is not None:
            scan_incomplete_dropped+=1
        elif foreign_tainted:
          probe_ft=classify_test_command(command=extract_command_metadata(raw_cmd,cwd=item_cwd,cwd_unknown=item_cwd_bad,require_cwd_for_scope=True),output=output,exit_code=exit_code,slot='',home=home,apply_ledger=False)
          if probe_ft.get('emit') in('test_passed','test_failed') or probe_ft.get('kind') is not None:
            codex_foreign_tainted_dropped+=1
      continue
    if bind_ts is not None and eff_codex_ts is not None and(eff_codex_ts>=bind_ts):
      ever_active_under_target=True
    cdx_cmd_meta=extract_command_metadata(raw_cmd,cwd=item_cwd,cwd_unknown=item_cwd_bad,require_cwd_for_scope=True)
    if not cdx_cmd_meta['has_test_cmd'] and raw_code==0:
      for sh_tok2 in _extract_shell_written_test_tokens(raw_cmd,item_cwd if not item_cwd_bad else norm_meta_cwd):
        _append_bounded_unique(dirty_test_shas,sh_tok2,64)
    elif dirty_test_shas:
      cdx_probe=classify_test_command(command=cdx_cmd_meta,output=output,exit_code=exit_code,slot='',home=home,cache_hit=cache_hit,cache_miss=cache_miss,apply_ledger=False)
      if cdx_probe.get('emit') in('test_passed','test_failed') and _consume_matching_dirty_tests(dirty_test_shas,cdx_cmd_meta,item_cwd,outcome_emit=str(cdx_probe.get('emit')),output=output):
        cdx_cmd_meta['prior_test_edit']=True
    invocations.append({'command':cdx_cmd_meta,'output':output,'exit_code':exit_code,'cache_hit':cache_hit,'cache_miss':cache_miss,'ts':item_completed_ts,'start_ts':item_started_ts,'cursor_start':entry_start,'cursor_end':entry_end,'call_key':key,'pre_binding_state':pre_binding_snapshot})
  broke_on_deadline=bool(loop_hit_deadline or partial_gap)
  if loop_hit_deadline:
    final_codex_offset=offset if rem_cold_spans else processed_end
  elif partial_gap:
    final_codex_offset=max(processed_end,gap_scanned_end)
  else:
    final_codex_offset=end
  if skip_watermark_only:
    for inflight_cid in active_in_flight_ids:
      _append_bounded_unique(tainted_call_ids,inflight_cid,128)
    active_in_flight_ids.clear()
  ret_codex_state:dict[str,Any]={'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':final_codex_offset,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':disabled_skip_until_ts,'cold_gap_scan':bool(rem_cold_spans),'completed':completed[-MAX_COMPLETED_TEST_IDS:],'known_turn_ids':known_turn_ids[-MAX_TRACKED_TURNS:],'excluded_turn_ids':excluded_turn_ids[-MAX_EXCLUDED_TURNS:],'disabled_turn_ids':disabled_turn_ids[-MAX_EXCLUDED_TURNS:],'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':awaiting_in_delta_bind if broke_on_deadline else False,'active_in_flight_ids':active_in_flight_ids[-64:],'tainted_call_ids':tainted_call_ids[-128:],'incomplete_call_ids':incomplete_call_ids[-128:],'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}
  if scan_incomplete_dropped>0:
    ret_codex_state['_scan_incomplete_withheld']=scan_incomplete_dropped
  if codex_foreign_tainted_dropped>0:
    ret_codex_state['_foreign_tainted_withheld']=codex_foreign_tainted_dropped
  if rem_cold_spans:
    ret_codex_state['cold_last_turn_id']=cur_turn_id
    ret_codex_state['cold_last_turn_start']=cold_last_turn_start
    ret_codex_state['cold_last_turn_ts']=cold_last_turn_ts
    ret_codex_state['cold_test_spans']=rem_cold_spans[-32:]
  return(invocations,_with_codex_disabled_meta(ret_codex_state))

def _read_agy_spilled_head_and_tail(header_text:str,transcript_path:str)->tuple[str,str]:
  if not transcript_path or 'file://' not in header_text:
    return('','')
  match=_AGY_TRUNCATION_SPILL_RE.match(_strip_agy_step_timestamps(header_text))
  if not match:
    return('','')
  spilled_path=match.group(1).rstrip('.,;:)')
  if not spilled_path or '..' in Path(spilled_path).parts:
    return('','')
  try:
    steps_root=Path(os.path.realpath(transcript_path)).parent.parent/'steps'
    spilled_real=Path(os.path.realpath(spilled_path))
    if steps_root not in spilled_real.parents or spilled_real.name!='output.txt':
      return('','')
    if not _dir_is_safe_owned(steps_root) or not _dir_is_safe_owned(spilled_real.parent):
      return('','')
    fd=_open_regular_transcript_fd(spilled_path,check_write_bits=True)
    if fd is None:
      return('','')
    try:
      size=os.lseek(fd,0,os.SEEK_END)
      os.lseek(fd,0,os.SEEK_SET)
      if size<=8*1024*1024:
        chunks:list[bytes]=[]
        rem_b=size
        while rem_b>0:
          blk=os.read(fd,min(rem_b,262144))
          if not blk:
            break
          chunks.append(blk)
          rem_b-=len(blk)
        full_raw=b''.join(chunks)
        head_s=full_raw[:SPILLED_HEAD_BYTES].decode('utf-8',errors='replace')
        full_s=full_raw.decode('utf-8',errors='replace')
        if '\n\nCommand output:\n' in full_s:
          (sp_h,sp_sep,sp_b)=full_s.partition('\n\nCommand output:\n')
          return(head_s,sp_h+sp_sep+_compact_test_output_preserving_evidence(sp_b))
        return(head_s,_compact_test_output_preserving_evidence(full_s))
      head_raw=os.read(fd,min(size,SPILLED_HEAD_BYTES))
      start=max(0,size-SPILLED_TAIL_BYTES)
      os.lseek(fd,start,os.SEEK_SET)
      tail_raw=os.read(fd,SPILLED_TAIL_BYTES)
    finally:
      try:
        os.close(fd)
      except OSError:
        pass
    return(head_raw.decode('utf-8',errors='replace'),'__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n'+tail_raw.decode('utf-8',errors='replace'))
  except OSError:
    return('','')

def _parse_agy_output_and_exit_code(entry:Mapping[str,Any],content:str,transcript_path:str)->tuple[str,str,bool,bool]|None:
  (header_part,sep,stdout_part)=content.partition('\n\nCommand output:\n')
  if not sep:
    return None
  hdr_match=_AGY_HEADER_EXIT_CODE_RE.search(header_part)
  raw_ec=entry.get('exit_code')
  if isinstance(raw_ec,int) and(not isinstance(raw_ec,bool)):
    exit_code=str(raw_ec)
    if hdr_match and hdr_match.group(1)!=exit_code:
      return None
  elif raw_ec is not None or not hdr_match:
    return None
  else:
    exit_code=hdr_match.group(1)
  stripped_hdr=_strip_agy_step_timestamps(header_part)
  is_spilled=bool(_AGY_TRUNCATION_SPILL_RE.match(stripped_hdr) or stripped_hdr.lstrip().startswith("The tool's output was truncated"))
  (spilled_head,spilled_tail)=_read_agy_spilled_head_and_tail(header_part,transcript_path) if is_spilled else('','')
  if is_spilled and(not spilled_tail):
    return None
  if spilled_tail:
    if '\n\nCommand output:\n' in spilled_head:
      sp_hdr_m=_AGY_HEADER_EXIT_CODE_RE.search(spilled_head.partition('\n\nCommand output:\n')[0])
      if sp_hdr_m and sp_hdr_m.group(1)!=exit_code:
        return None
    spilled_body=spilled_tail.partition('\n\nCommand output:\n')[2] if '\n\nCommand output:\n' in spilled_tail else spilled_tail
    spilled_head_body=spilled_head.partition('\n\nCommand output:\n')[2] if '\n\nCommand output:\n' in spilled_head else spilled_head
    head_probe=_ANSI_ESCAPE_RE.sub('',spilled_head_body)
    combined=spilled_body
  else:
    head_probe=_ANSI_ESCAPE_RE.sub('',stdout_part[:4096])
    combined=stdout_part
  cache_hit=bool(_TEST_CACHE_HIT_RE.search(head_probe))
  cache_miss=bool(_TEST_CACHE_MISS_RE.search(head_probe))
  return(_compact_test_output_preserving_evidence(combined),exit_code,cache_hit,cache_miss)

def _extract_authenticated_agy_task_completion(content:str,slot:str)->tuple[str,str]|None:
  inner=_unwrap_agy_system_message_strict(content)
  if inner is None:
    return None
  stripped=inner.lstrip()
  match=_AGY_AUTH_TASK_DONE_RE.match(stripped)
  if not match:
    return None
  (sender_id,task_id)=(match.group(1),match.group(2))
  if sender_id!=task_id or not task_id.startswith(f'{slot}/task-'):
    return None
  return(task_id,stripped[match.end():])

def _resolve_agy_payload_cwd(payload:Mapping[str,Any])->tuple[str|None,bool]:
  for key in('cwd','workspace_dir','workspaceDir'):
    val=payload.get(key)
    if val is not None and(not(isinstance(val,str) and(not val.strip()))):
      return _normalize_host_cwd(val)
  workspaces=payload.get('workspacePaths')
  if workspaces is not None and(not isinstance(workspaces,list)):
    return(None,True)
  if isinstance(workspaces,list) and workspaces:
    parsed_ws=[_normalize_host_cwd(w) for w in workspaces]
    valid=[cw for(cw,bad) in parsed_ws if cw is not None and(not bad)]
    if len(valid)==1 and all((not bad for(_cw,bad) in parsed_ws)):
      return(valid[0],False)
    return(None,True)
  return(None,False)

def _resolve_agy_run_command_cwd(args:Mapping[str,Any],default_cwd:str|None,default_bad:bool=False)->tuple[str|None,bool]:
  for key in('Cwd','cwd','WorkingDirectory','working_directory'):
    if key in args:
      raw_val=_unwrap_agy_arg_string(args.get(key))
      if raw_val is None or(isinstance(raw_val,str) and(not raw_val.strip())):
        return(default_cwd,default_bad)
      return _normalize_host_cwd(raw_val)
  return(default_cwd,default_bad)

def _resolve_agy_raw_session_id_for_slot(payload:Mapping[str,Any],slot:str)->str|None:
  if _has_conflicting_agy_slot_ids(payload):
    return None
  raw_sid=payload.get('session_id')
  raw_cid=payload.get('conversationId')
  raw_session_id=str(raw_cid or raw_sid or '').strip()
  if isinstance(raw_sid,str) and raw_sid.strip():
    canonical_slot=raw_sid.strip()
  elif isinstance(raw_cid,str) and raw_cid.strip():
    canonical_slot=''.join((c if c.isalnum() or c in('-','_') else '_' for c in raw_cid.strip()))[:64]
  else:
    canonical_slot=''
  if not raw_session_id or '/' in raw_session_id or raw_session_id in('.','..') or(raw_session_id!=slot and canonical_slot!=slot):
    return None
  return raw_session_id

def collect_agy_commands(payload:Mapping[str,Any],state:Mapping[str,Any]|None,*,slot:str,home:Path|None=None,target_agent_uuid:str='',target_client_session_id:str='',bind_ts:float|None=None,refusal_cutoff_ts:float|None=None,is_auto_origin:bool=False,identity_changed:bool=False,ignore_pre_turn_binds:bool=False,skip_watermark_only:bool=False,read_bound:int=_AGY_TRANSCRIPT_TAIL_BYTES,deadline:float|None=None)->tuple[list[dict[str,Any]],dict[str,Any]]|None:
  """Extract unread Antigravity run_command executions for ``slot``."""
  raw_session_id=_resolve_agy_raw_session_id_for_slot(payload,slot)
  if raw_session_id is None:
    return None
  subagent_agy_map={k:u for(k,u) in load_subagent_proof_csid_map(raw_session_id,home=home).items() if(not target_agent_uuid or u!=target_agent_uuid)}
  if target_client_session_id:
    subagent_agy_map.pop(_csid_sha(target_client_session_id),None)
  (agy_cwd,agy_cwd_bad)=_resolve_agy_payload_cwd(payload)
  agy_pretool_records=load_agy_pretool_injections(raw_session_id) if target_client_session_id else[]
  transcript_path=''
  fd:int|None=None
  for cand in _agy_transcript_candidates(payload,raw_session_id,require_slot_bound=True):
    opened=_open_regular_transcript_fd(cand,check_write_bits=True)
    if opened is not None:
      transcript_path=cand
      fd=opened
      break
  if fd is None:
    return None
  gap_agy_entries:list[tuple[int,int,dict[str,Any]]]=[]
  gap_agy_scanned_end=0
  gap_agy_corrupt=False
  tail_has_unterminated_only=False
  agy_cold_spans:list[list[int]]=[]
  prior_agy_cold_entries:list[tuple[int,int,dict[str,Any]]]=[]
  disabled_skip_until=0
  agy_verified_full_blocks:list[str]=[]
  agy_prev_valid_blocks:list[str]|None=None
  try:
    info=os.fstat(fd)
    previous=dict(state or {})
    prev_raw_sid=str(previous.get('raw_session_id') or '').strip()
    if prev_raw_sid and prev_raw_sid!=raw_session_id:
      if not identity_changed:
        return None
      previous={}
    same=previous.get('inode')==info.st_ino and previous.get('device')==info.st_dev
    prev_offset=previous.get('offset',0) if same else 0
    if not isinstance(prev_offset,int) or prev_offset<0 or prev_offset>info.st_size:
      (prev_offset,same)=(0,False)
    raw_prev_rev_agy=previous.get('reverify_cmd_floor',0) if same else 0
    reverify_agy_floor=raw_prev_rev_agy if isinstance(raw_prev_rev_agy,int) and(not isinstance(raw_prev_rev_agy,bool)) and(0<raw_prev_rev_agy<=info.st_size) else 0
    prev_cursor_sha=str(previous.get('cursor_prefix_sha256') or '') if isinstance(previous.get('cursor_prefix_sha256'),str) else ''
    has_prev_sha_key='cursor_prefix_sha256' in previous
    if same and prev_offset>0 and(has_prev_sha_key or prev_cursor_sha):
      (agy_sha_st,agy_verified_full_blocks)=_verify_cursor_prefix(fd,info,prev_offset,prev_cursor_sha,prev_blocks_raw=previous.get('cursor_block_shas'),next_block_raw=previous.get('prefix_verify_next_block',0),prev_head_sha=str(previous.get('prefix_verify_head_sha') or ''),prev_dirty_raw=previous.get('prefix_verify_dirty_before',0),prev_mtime_ns=previous.get('prefix_verify_mtime_ns'),prev_ctime_ns=previous.get('prefix_verify_ctime_ns'),prev_fsize=previous.get('prefix_verify_fsize'),deadline=deadline)
      if agy_sha_st=='mismatch':
        (prev_offset,same,reverify_agy_floor,agy_verified_full_blocks)=(0,False,0,[])
      elif agy_sha_st=='reverify':
        reverify_agy_floor=max(reverify_agy_floor,prev_offset)
        (prev_offset,agy_verified_full_blocks)=(0,[])
      else:
        agy_prev_valid_blocks=_valid_block_shas_for_offset(previous.get('cursor_block_shas'),prev_offset,prev_cursor_sha)
    prev_agy_dis_inc=bool(previous.get('disabled_scan_incomplete') is True)
    prev_agy_dis_pending_eof=bool(previous.get('disabled_pending_eof') is True)
    raw_prev_agy_fsize=previous.get('disabled_file_size',0)
    prev_agy_dis_fsize=raw_prev_agy_fsize if isinstance(raw_prev_agy_fsize,int) and(not isinstance(raw_prev_agy_fsize,bool)) and(raw_prev_agy_fsize>0) else 0
    prev_agy_dis_sha=str(previous.get('disabled_tail_sha256') or '') if isinstance(previous.get('disabled_tail_sha256'),str) else ''
    raw_any_prev_agy_dis=previous.get('disabled_skip_until_offset',0)
    had_prior_agy_dis=bool(prev_agy_dis_fsize>0 or prev_agy_dis_inc or prev_agy_dis_pending_eof or(isinstance(raw_any_prev_agy_dis,int) and(not isinstance(raw_any_prev_agy_dis,bool)) and(raw_any_prev_agy_dis>0)))
    if same and prev_agy_dis_fsize>0 and prev_agy_dis_sha:
      if info.st_size<prev_agy_dis_fsize:
        (prev_offset,same,reverify_agy_floor)=(0,False,0)
      elif _fd_prefix_sha256(fd,prev_agy_dis_fsize,deadline=deadline)!=prev_agy_dis_sha:
        (prev_offset,same,reverify_agy_floor)=(0,False,0)
    raw_prev_agy_dis=raw_any_prev_agy_dis if same else 0
    prev_agy_disabled_skip=raw_prev_agy_dis if isinstance(raw_prev_agy_dis,int) and(not isinstance(raw_prev_agy_dis,bool)) and(0<=raw_prev_agy_dis<=info.st_size) else 0
    if prev_agy_dis_pending_eof:
      prev_agy_disabled_skip=max(prev_agy_disabled_skip,info.st_size)
    if not same:
      rot_agy_prefix_matched=False
      if prev_agy_dis_fsize>0 and prev_agy_dis_sha and(info.st_size>=prev_agy_dis_fsize):
        if _fd_prefix_sha256(fd,prev_agy_dis_fsize,deadline=deadline)==prev_agy_dis_sha:
          prev_agy_disabled_skip=max(prev_agy_disabled_skip,prev_agy_dis_fsize)
          rot_agy_prefix_matched=True
      if not rot_agy_prefix_matched and had_prior_agy_dis:
        prev_agy_disabled_skip=max(prev_agy_disabled_skip,info.st_size)
    disabled_skip_until=max(prev_agy_disabled_skip,info.st_size) if skip_watermark_only else prev_agy_disabled_skip
    if skip_watermark_only or prev_agy_dis_pending_eof:
      agy_dis_fsize=disabled_skip_until
      agy_dis_sha=_fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline) if disabled_skip_until>0 else ''
    elif disabled_skip_until>0:
      agy_dis_fsize=disabled_skip_until
      agy_dis_sha=prev_agy_dis_sha if same and prev_agy_dis_fsize==disabled_skip_until and prev_agy_dis_sha else _fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline)
    else:
      agy_dis_fsize=prev_agy_dis_fsize if prev_agy_dis_inc else 0
      agy_dis_sha=prev_agy_dis_sha if prev_agy_dis_inc else ''
    if same and previous.get('agy_cold_gap_scan') is True and isinstance(previous.get('agy_cold_spans'),list):
      for raw_asp in previous['agy_cold_spans'][-256:]:
        if isinstance(raw_asp,list) and len(raw_asp)==2 and isinstance(raw_asp[0],int) and(not isinstance(raw_asp[0],bool)) and isinstance(raw_asp[1],int) and(not isinstance(raw_asp[1],bool)) and(0<=raw_asp[0]<raw_asp[1]<=prev_offset) and(raw_asp[1]-raw_asp[0]<=1024*1024):
          agy_cold_spans.append([raw_asp[0],raw_asp[1]])
    win_start=max(0,info.st_size-read_bound)
    data=_read_range(fd,win_start,info.st_size)
    if win_start>0:
      cut=data.find(b'\n')
      if cut<0:
        tail_has_unterminated_only=True
        data=b''
      else:
        (data,win_start)=(data[cut+1:],win_start+cut+1)
    if not tail_has_unterminated_only and win_start>prev_offset:
      (gap_agy_entries,gap_agy_scanned_end,gap_agy_corrupt)=_scan_agy_gap_onboard_entries(fd,prev_offset,win_start,deadline=deadline)
    elif not tail_has_unterminated_only:
      gap_agy_scanned_end=win_start
    if agy_cold_spans and(not tail_has_unterminated_only):
      for(sp_s,sp_e) in agy_cold_spans:
        sp_bytes=_read_range(fd,sp_s,sp_e).strip()
        if sp_bytes.startswith(b'{') and sp_bytes.endswith(b'}'):
          try:
            sp_ent=json.loads(sp_bytes)
          except(ValueError,RecursionError):
            sp_ent=None
          if isinstance(sp_ent,dict):
            prior_agy_cold_entries.append((sp_s,sp_e,sp_ent))
  except OSError:
    return None
  finally:
    try:
      os.close(fd)
    except OSError:
      pass
  reverify_agy_bof=bool(same and prev_offset==0 and(reverify_agy_floor>0))
  completed=[str(x) for x in previous.get('completed',[])][-MAX_COMPLETED_TEST_IDS:] if isinstance(previous.get('completed'),list) else[]
  pending_tasks={str(k):_coerce_command_metadata(v) for(k,v) in previous.get('pending_tasks',{}).items() if isinstance(v,Mapping)} if same and(not reverify_agy_bof) and(not identity_changed) and isinstance(previous.get('pending_tasks'),Mapping) else {}
  agy_dirty_test_shas=[str(x) for x in previous.get('dirty_test_shas',[]) if isinstance(x,str) and ':' in x][-64:] if same and(not identity_changed) and(not reverify_agy_bof) and(not previous.get('foreign_tainted')) and isinstance(previous.get('dirty_test_shas'),list) else[]
  seen_bound_uuid=str(previous.get('seen_bound_uuid') or '') if not identity_changed and(not reverify_agy_bof) else ''
  foreign_tainted=bool(previous.get('foreign_tainted')) if not identity_changed and(not reverify_agy_bof) else False
  scan_incomplete=bool(same and(not reverify_agy_bof) and(not identity_changed) and(previous.get('scan_incomplete') is True))
  raw_prev_agy_bts=previous.get('last_target_bind_ts') if not identity_changed and(not reverify_agy_bof) else None
  last_target_bind_ts:float|None=float(raw_prev_agy_bts) if isinstance(raw_prev_agy_bts,(int,float)) and(not isinstance(raw_prev_agy_bts,bool)) else None
  raw_prev_agy_auto_cut=previous.get('auto_origin_cmd_cutoff_ts') if not identity_changed and(not reverify_agy_bof) else None
  agy_auto_origin_cmd_cutoff_ts:float|None=float(raw_prev_agy_auto_cut) if isinstance(raw_prev_agy_auto_cut,(int,float)) and(not isinstance(raw_prev_agy_auto_cut,bool)) else None
  awaiting_in_delta_bind=bool(identity_changed or(not reverify_agy_bof and previous.get('awaiting_in_delta_bind') is True))
  is_agy_cold=bool(not same or(prev_offset==0 and reverify_agy_floor==0) or previous.get('agy_cold_gap_scan') is True)
  established_cursor=bool(same and(prev_offset>0 or reverify_agy_floor>0) and(not is_agy_cold))
  initial_agy_auto_scan=bool(prev_offset==0 and reverify_agy_floor==0 or not same or identity_changed or bool(previous.get('agy_cold_gap_scan') is True))
  ever_active_under_target=bool(not awaiting_in_delta_bind and(not foreign_tainted) and((prev_offset>0 or reverify_agy_floor>0) and same and(not identity_changed) or(bool(target_agent_uuid and target_client_session_id) and seen_bound_uuid==f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}')))
  agy_scan_incomplete_dropped=0
  turn_noid_occ:dict[str,int]={}
  cur_noid_tfp=''
  agy_user_turn_ord=0
  if established_cursor and(not reverify_agy_bof) and(not identity_changed):
    raw_saved_uto=previous.get('agy_user_turn_ord',0)
    if isinstance(raw_saved_uto,int) and(not isinstance(raw_saved_uto,bool)) and(raw_saved_uto>=0):
      agy_user_turn_ord=raw_saved_uto
    raw_saved_nfp=previous.get('turn_noid_fp')
    if isinstance(raw_saved_nfp,str):
      cur_noid_tfp=raw_saved_nfp
    raw_saved_nocc=previous.get('turn_noid_occ')
    if isinstance(raw_saved_nocc,Mapping):
      for(nk,nv) in list(raw_saved_nocc.items())[-64:]:
        if isinstance(nk,str) and nk and isinstance(nv,int) and(not isinstance(nv,bool)) and(nv>0):
          turn_noid_occ[nk]=nv
  elif established_cursor and(not reverify_agy_bof):
    raw_saved_uto_id=previous.get('agy_user_turn_ord',0)
    if isinstance(raw_saved_uto_id,int) and(not isinstance(raw_saved_uto_id,bool)) and(raw_saved_uto_id>=0):
      agy_user_turn_ord=raw_saved_uto_id
  agy_cold_saw_boundary=bool(same and previous.get('agy_cold_gap_scan') is True and(previous.get('agy_cold_saw_boundary') is True))
  prior_in_tx_bind=bool(established_cursor and(not reverify_agy_bof) and(not identity_changed) and(not foreign_tainted) and(previous.get('post_in_tx_bind') is True))
  max_corrupt_offset:int|None=win_start-1 if gap_agy_corrupt else None
  def _step_int(ent:Mapping[str,Any])->int|None:
    val=ent.get('step_index')
    return val if isinstance(val,int) and(not isinstance(val,bool)) else None
  def _agy_span_turn_fp(b_ent:Mapping[str,Any]|None,b_off:int|None,b_step:int|None)->str:
    b_txt=json.dumps(b_ent,sort_keys=True,separators=(',',':')) if b_ent is not None else ''
    if b_step is not None:
      mat=f'step:{b_step}:{b_txt}'
    elif b_off is not None:
      mat=f'off:{b_off}:{b_txt}'
    else:
      mat=f'tail:{b_txt}'
    return hashlib.sha256(mat.encode('utf-8')).hexdigest()[:16]
  def _is_agy_subagent_req(ob_meta:Mapping[str,str])->bool:
    if ob_meta.get('subagent_mint')=='1':
      return True
    if not subagent_agy_map:
      return False
    req_c=str(ob_meta.get('requested_csid') or '').strip()
    return bool(req_c and _csid_sha(req_c) in subagent_agy_map)
  def _is_ignored_agy_subagent_bind(ent:Mapping[str,Any],ob_meta:Mapping[str,str])->bool:
    tool_s=str(ob_meta.get('tool') or '')
    if ob_meta.get('subagent_mint')=='1':
      if ent.get('status') not in('RUNNING','ERROR') and(not ent.get('error')):
        sub_m=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=False,tool_hint=tool_s)
        if sub_m is not None and(not sub_m.get('_non_binding')) and sub_m.get('_positive_mint') is True and sub_m.get('_is_new') is not False and sub_m.get('_resumed') is not True:
          sm_sha=_csid_sha(str(sub_m.get('client_session_id') or ''))
          sm_u=str(sub_m.get('uuid') or '').strip()
          if sm_sha and sm_u and(not target_agent_uuid or sm_u!=target_agent_uuid) and(not target_client_session_id or sm_sha!=_csid_sha(target_client_session_id)) and(not seen_bound_uuid or not seen_bound_uuid.startswith(f'{sm_u}:')):
            subagent_agy_map[sm_sha]=sm_u
      return True
    if not subagent_agy_map:
      return False
    req_c=str(ob_meta.get('requested_csid') or '').strip()
    req_sha_a=_csid_sha(req_c)
    if ent.get('status') not in('RUNNING','ERROR') and(not ent.get('error')) and _extract_onboard_response_from_generic_detailed(ent,transcript_path,fallback_csid='',allow_bound_identity=tool_s=='bind_session')[1]:
      return False
    unc_a=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=False,tool_hint=tool_s)
    resp_sha_a=_csid_sha(str(unc_a.get('client_session_id') or '')) if unc_a is not None else ''
    resp_u_a=str(unc_a.get('uuid') or '').strip() if unc_a is not None else ''
    if req_sha_a:
      exp_sub_ua=subagent_agy_map.get(req_sha_a)
      if not exp_sub_ua:
        if tool_s in('bind_session','identity') and(not target_client_session_id or req_sha_a!=_csid_sha(target_client_session_id)):
          rot_ca=unc_a if unc_a is not None else(_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=True,tool_hint=tool_s) if tool_s=='bind_session' else None)
          rot_ua=str((rot_ca or {}).get('uuid') or '').strip()
          rot_oka=bool(rot_ca is not None and(rot_ca.get('_bound_ok') is True if tool_s=='bind_session' else(rot_ca.get('_server_proven_identity') is True and ob_meta.get('readonly_lookup')!='1')))
          if rot_oka and rot_ca is not None and(not rot_ca.get('_non_binding')) and(not rot_ca.get('_explicitly_unproven')) and(rot_ca.get('_positive_mint') is not True) and rot_ua and(not target_agent_uuid or rot_ua!=target_agent_uuid) and rot_ua in set(subagent_agy_map.values()) and(unc_a is None or resp_sha_a==req_sha_a):
            subagent_agy_map[req_sha_a]=rot_ua
            return True
        return False
      if unc_a is not None:
        return bool(resp_sha_a==req_sha_a and resp_u_a==exp_sub_ua)
      emp_a=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=True,tool_hint=tool_s)
      return bool(emp_a is None or str(emp_a.get('uuid') or '').strip()==exp_sub_ua)
    if unc_a is not None and resp_sha_a in subagent_agy_map and(resp_u_a==subagent_agy_map[resp_sha_a]):
      return True
    if tool_s in {'bind_session','identity'}:
      emp_u=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=True,tool_hint=tool_s)
      if emp_u is not None and str(emp_u.get('uuid') or '').strip() in set(subagent_agy_map.values()):
        return True
    return False
  def _agy_rebind_has_csid_mismatch(ent:Mapping[str,Any],*,tool_n:str,requested_csid:str,parsed_info:Mapping[str,Any]|None)->bool:
    if tool_n not in('bind_session','identity') or not requested_csid or ent.get('status') in('RUNNING','ERROR') or ent.get('error'):
      return False
    def _mis(d_i:Mapping[str,Any])->bool:
      c_i=str(d_i.get('client_session_id') or '').strip()
      if not c_i or c_i==requested_csid:
        return False
      return not(tool_n=='identity' and _is_proven_identity_csid_canonicalization(str(d_i.get('uuid') or ''),c_i,server_proven=bool(d_i.get('_server_proven_identity')),positive_mint=bool(d_i.get('_positive_mint'))))
    unc_r=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=False,tool_hint=tool_n)
    if unc_r is not None and(not unc_r.get('_non_binding')) and _mis(unc_r):
      return True
    if parsed_info is not None and(not parsed_info.get('_non_binding')) and _mis(parsed_info):
      return True
    return False
  def _apply_agy_onboard_entry(ent:Mapping[str,Any],ob_meta:Mapping[str,str],*,ent_start:int=0)->tuple[dict[str,Any]|None,bool]:
    nonlocal foreign_tainted,scan_incomplete,seen_bound_uuid,last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts,awaiting_in_delta_bind,ever_active_under_target
    is_ro_ob=ob_meta.get('readonly_lookup')=='1'
    is_uuid_ro_ob=ob_meta.get('uuid_only_lookup')=='1'
    if ent.get('status') not in {'RUNNING','ERROR'} and(not ent.get('error')):
      (ob_is_sp,ob_sp_txt)=_read_agy_full_spilled_text(str(ent.get('content') or ''),transcript_path)
      if ob_is_sp and ob_sp_txt is None:
        if not is_uuid_ro_ob and(not _is_agy_subagent_req(ob_meta)):
          foreign_tainted=True
          scan_incomplete=True
          pending_tasks.clear()
          agy_dirty_test_shas.clear()
        return(None,False)
    if _is_ignored_agy_subagent_bind(ent,ob_meta):
      return(None,False)
    tool_n=str(ob_meta.get('tool') or '')
    is_bs_a=tool_n=='bind_session'
    req_c_a=str(ob_meta.get('requested_csid') or '').strip() if tool_n in {'bind_session','identity'} else ''
    fb_csid=req_c_a if is_bs_a else ''
    resp_info=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid=fb_csid,allow_empty_csid=is_bs_a,tool_hint=tool_n)
    if not is_uuid_ro_ob and ent.get('status') not in('RUNNING','ERROR') and(not ent.get('error')) and(_agy_rebind_has_csid_mismatch(ent,tool_n=tool_n,requested_csid=req_c_a,parsed_info=resp_info) or(resp_info is None and _extract_onboard_response_from_generic_detailed(ent,transcript_path,fallback_csid=fb_csid,allow_bound_identity=is_bs_a)[1])):
      foreign_tainted=True
      scan_incomplete=True
      pending_tasks.clear()
      agy_dirty_test_shas.clear()
      return(None,False)
    if is_ro_ob and(not _response_created_new_identity(resp_info)):
      return(None,False)
    (_ob_st,ob_end_ts)=_extract_agy_step_start_and_end_ts(ent,str(ent.get('content') or ''))
    raw_sl_iso=_extract_agy_step_timestamp_iso(ent)
    sl_has_subsec='.' in raw_sl_iso or ',' in raw_sl_iso
    if _predates_auto_origin_cutoff(ob_end_ts,sl_has_subsec,is_auto_origin=is_auto_origin,refusal_cutoff_ts=refusal_cutoff_ts,last_target_bind_ts=last_target_bind_ts,initial_auto_scan=initial_agy_auto_scan):
      if resp_info is None:
        return(None,False)
      cand_sl_u=str((resp_info or {}).get('uuid') or(resp_info or {}).get('agent_uuid') or '').strip()
      cand_sl_c=str((resp_info or {}).get('client_session_id') or '').strip()
      if not(target_agent_uuid and cand_sl_u==target_agent_uuid and(not target_client_session_id or cand_sl_c==target_client_session_id)):
        pending_tasks.clear()
        agy_dirty_test_shas.clear()
        if refusal_cutoff_ts is not None:
          eff_sl_cut=refusal_cutoff_ts+1e-06 if initial_agy_auto_scan and refusal_cutoff_ts==math.floor(refusal_cutoff_ts) else refusal_cutoff_ts
          agy_auto_origin_cmd_cutoff_ts=eff_sl_cut if agy_auto_origin_cmd_cutoff_ts is None else max(agy_auto_origin_cmd_cutoff_ts,eff_sl_cut)
        return(None,False)
    was_agy_tainted=foreign_tainted
    was_sl_awaiting=awaiting_in_delta_bind
    had_sl_prior_seen=bool(seen_bound_uuid and(not foreign_tainted))
    (changed,foreign_tainted,seen_bound_uuid,confirmed)=_apply_slot_binding_event(resp_info,tool=ob_meta['tool'],prior_seen_uuid=seen_bound_uuid,target_agent_uuid=target_agent_uuid,target_client_session_id=target_client_session_id,prior_tainted=foreign_tainted,legacy_identity_resume=ob_meta.get('legacy_identity_resume')=='1')
    establishes_sl_bind=bool(confirmed and(changed or was_agy_tainted or was_sl_awaiting or(not had_sl_prior_seen and(bind_ts is None or(ob_end_ts is not None and bind_ts>=ob_end_ts)))))
    if changed or establishes_sl_bind:
      pending_tasks.clear()
    if changed or foreign_tainted or(establishes_sl_bind and(was_agy_tainted or was_sl_awaiting or not ever_active_under_target)):
      agy_dirty_test_shas.clear()
    if establishes_sl_bind and ob_end_ts is not None:
      last_target_bind_ts=ob_end_ts if last_target_bind_ts is None else max(last_target_bind_ts,ob_end_ts)
    if confirmed:
      ever_active_under_target=True
      awaiting_in_delta_bind=False
      if max_corrupt_offset is None or ent_start>max_corrupt_offset:
        scan_incomplete=False
    return(resp_info,establishes_sl_bind)
  def _has_binding_ob(ob_dict:Mapping[str,Mapping[str,str]])->bool:
    live_slot_active=bool(target_agent_uuid and target_client_session_id and(not awaiting_in_delta_bind) and(not foreign_tainted))
    for m in ob_dict.values():
      if m.get('uuid_only_lookup')=='1' or _is_agy_subagent_req(m):
        continue
      if live_slot_active and m.get('bare_identity')=='1':
        continue
      return True
    return False
  def _check_agy_pre_cutoff_foreign_gov(ent_g:Mapping[str,Any],exp_csid_g:str,obs_inj_g:str,inv_list:list[dict[str,Any]]|None=None)->bool:
    nonlocal agy_auto_origin_cmd_cutoff_ts
    raw_g_iso=_extract_agy_step_timestamp_iso(ent_g)
    g_has_subsec='.' in raw_g_iso or ',' in raw_g_iso
    (_g_st,g_end_ts)=_extract_agy_step_start_and_end_ts(ent_g,str(ent_g.get('content') or ''))
    if not _predates_auto_origin_cutoff(g_end_ts,g_has_subsec,is_auto_origin=is_auto_origin,refusal_cutoff_ts=refusal_cutoff_ts,last_target_bind_ts=last_target_bind_ts,initial_auto_scan=initial_agy_auto_scan):
      return False
    eff_sent_c=exp_csid_g or obs_inj_g
    has_foreign_pre_gov=bool(eff_sent_c and target_client_session_id and(eff_sent_c!=target_client_session_id))
    if not has_foreign_pre_gov and target_agent_uuid:
      g_raw_c=str(ent_g.get('content') or '')
      (g_sp,g_full_txt)=_read_agy_full_spilled_text(g_raw_c,transcript_path)
      g_chk_txt=g_full_txt if g_sp and g_full_txt is not None else g_raw_c
      for g_obj in _unwrap_json_text_blocks(g_chk_txt):
        g_bi=g_obj.get('bound_identity') if isinstance(g_obj.get('bound_identity'),Mapping) else {}
        g_u=str(g_bi.get('agent_uuid') or g_obj.get('agent_uuid') or '').strip()
        if g_u and _UUID_RE.fullmatch(g_u) and(g_u!=target_agent_uuid) and('verdict' in g_obj or 'bound_identity' in g_obj or 'continuity_health' in g_obj):
          has_foreign_pre_gov=True
          break
    if has_foreign_pre_gov:
      if inv_list is not None:
        inv_list.clear()
      pending_tasks.clear()
      agy_dirty_test_shas.clear()
      if refusal_cutoff_ts is not None:
        eff_ag_cut=refusal_cutoff_ts+1e-06 if initial_agy_auto_scan and refusal_cutoff_ts==math.floor(refusal_cutoff_ts) else refusal_cutoff_ts
        agy_auto_origin_cmd_cutoff_ts=eff_ag_cut if agy_auto_origin_cmd_cutoff_ts is None else max(agy_auto_origin_cmd_cutoff_ts,eff_ag_cut)
    return True
  def _agy_refusal_predates_target_bind(ent_obj:Mapping[str,Any],exp_csid_val:str)->bool:
    raw_r_iso=_extract_agy_step_timestamp_iso(ent_obj)
    r_has_subsec='.' in raw_r_iso or ',' in raw_r_iso
    (_r_st,r_end_ts)=_extract_agy_step_start_and_end_ts(ent_obj,str(ent_obj.get('content') or ''))
    eff_cut=last_target_bind_ts if last_target_bind_ts is not None else bind_ts if bind_ts is not None else refusal_cutoff_ts
    if eff_cut is not None and r_end_ts is not None:
      cmp_cut=eff_cut if r_has_subsec else float(math.floor(eff_cut))
      if r_end_ts<cmp_cut:
        return True
    if last_target_bind_ts is None and is_auto_origin and(not exp_csid_val) and(eff_cut is None or r_end_ts is None):
      return True
    return False
  def _scan_agy_binding_slice(slice_entries:list[tuple[int,int,Mapping[str,Any]]],*,init_state:tuple[dict[str,dict[str,str]],int,int|None,bool]|None=None,stop_when_empty:bool=False)->tuple[dict[str,dict[str,str]],int,int|None,bool]:
    nonlocal foreign_tainted,seen_bound_uuid,scan_incomplete
    if init_state is not None:
      (p_ob,g_idx,p_step,exp_stepless)=(dict(init_state[0]),init_state[1],init_state[2],init_state[3])
    else:
      p_ob={}
      g_idx=0
      p_step=None
      exp_stepless=False
    p_gov:dict[str,tuple[str,bool,str,str]]={}
    p_edit:dict[str,tuple[str,list[str]]]={}
    sl_rem_by_turn:dict[str,dict[str,int]]={}
    if agy_pretool_records:
      scan_tfp=_agy_span_turn_fp(None,0,None) if slice_entries and slice_entries[0][0]==0 else ''
      for(_ss,_se,s_pre) in slice_entries:
        stp_p=s_pre.get('type')
        if stp_p=='USER_INPUT':
          scan_tfp=_agy_span_turn_fp(s_pre,_ss,_step_int(s_pre))
        if established_cursor and _se<=prev_offset:
          continue
        if stp_p=='PLANNER_RESPONSE':
          rc_pre=s_pre.get('tool_calls')
          if isinstance(rc_pre,list):
            for gc_pre in rc_pre:
              if isinstance(gc_pre,Mapping):
                cid_p=str(gc_pre.get('id') or gc_pre.get('toolUseId') or '').strip()
                if cid_p:
                  continue
                (ig_p,sc_p,ac_p)=_agy_governance_call_sent_csid(gc_pre)
                if ig_p and ac_p and(not sc_p):
                  sf_p=_agy_extract_planner_gov_tool_suffix(gc_pre).casefold()
                  tmap=sl_rem_by_turn.setdefault(scan_tfp,{})
                  tmap[sf_p]=tmap.get(sf_p,0)+1
    sl_consumed_pretool:set[int]=set()
    sl_last_logged_step:int|None=None
    sl_batch_prev_step:int|None=None
    sl_batch_planner_step:int|None=None
    sl_batch_id=0
    sl_target_batch_id=0
    sl_turn_fp=_agy_span_turn_fp(None,0,None) if slice_entries and slice_entries[0][0]==0 else ''
    for(s_start,s_end,s_ent) in slice_entries:
      if stop_when_empty and(not p_ob) and(not p_gov) and(not p_edit):
        break
      c_step=_step_int(s_ent)
      if s_ent.get('type')=='USER_INPUT':
        sl_turn_fp=_agy_span_turn_fp(s_ent,s_start,c_step)
      prev_sl_logged=sl_last_logged_step
      if c_step is not None:
        sl_last_logged_step=c_step
      if established_cursor and s_end<=prev_offset:
        continue
      s_type=s_ent.get('type')
      if s_type=='PLANNER_RESPONSE':
        sl_batch_id+=1
        sl_batch_prev_step=prev_sl_logged
        sl_batch_planner_step=c_step
        if _has_binding_ob(p_ob):
          foreign_tainted=True
          sl_target_batch_id=0
          pending_tasks.clear()
        p_ob={}
        p_gov={}
        p_edit={}
        g_idx=0
        p_step=None
        exp_stepless=False
        if stop_when_empty:
          break
        ob_map=_agy_driver_onboard_call_meta(s_ent,include_subagents=True)
        for(ob_i,ob_m) in ob_map.items():
          p_ob[str(ob_i)]=ob_m
        raw_c=s_ent.get('tool_calls')
        if isinstance(raw_c,list):
          for(g_i,g_c) in enumerate(raw_c):
            if isinstance(g_c,Mapping):
              if target_client_session_id or target_agent_uuid:
                (is_g_s,sent_c_s,auto_c_s)=_agy_governance_call_sent_csid(g_c)
                if is_g_s:
                  g_cid_s=str(g_c.get('id') or g_c.get('toolUseId') or '').strip()
                  g_suf_s=_agy_extract_planner_gov_tool_suffix(g_c)
                  p_gov[str(g_i)]=(sent_c_s,auto_c_s,g_cid_s,g_suf_s)
              if not skip_watermark_only and s_start>=disabled_skip_until:
                gc_nm=str(g_c.get('name') or '').strip()
                gc_args=g_c.get('args') if isinstance(g_c.get('args'),Mapping) else {}
                if gc_nm in _AGY_TEST_EDIT_TOOLS:
                  ge_p=_unwrap_agy_arg_string(gc_args.get('Path') or gc_args.get('TargetFile') or gc_args.get('file_path') or gc_args.get('path'))
                  ge_t=_edited_test_token(ge_p,agy_cwd if not agy_cwd_bad else None)
                  if ge_t:
                    p_edit[str(g_i)]=('tool',[ge_t])
                elif gc_nm=='run_command':
                  gc_cmd=_unwrap_agy_arg_string(gc_args.get('CommandLine'))
                  if isinstance(gc_cmd,str) and(not _TEST_PREFILTER.search(gc_cmd[:MAX_HEREDOC_INPUT_CHARS])):
                    (gc_cwd,gc_bad)=_resolve_agy_run_command_cwd(gc_args,agy_cwd,agy_cwd_bad)
                    sh_et=_extract_shell_written_test_tokens(gc_cmd,gc_cwd if not gc_bad else None)
                    if sh_et:
                      p_edit[str(g_i)]=('shell',sh_et)
        if p_ob or p_gov or p_edit:
          if c_step is not None:
            p_step=c_step
          elif isinstance(raw_c,list) and len(raw_c)==1:
            exp_stepless=True
          else:
            if _has_binding_ob(p_ob):
              foreign_tainted=True
              sl_target_batch_id=0
              pending_tasks.clear()
            p_ob={}
            p_gov={}
            p_edit={}
        continue
      if(p_ob or p_gov or p_edit or p_step is not None or exp_stepless) and s_type in('GENERIC','SYSTEM_MESSAGE'):
        if exp_stepless:
          exp_stepless=False
          if s_type!='GENERIC' or c_step is not None:
            if _has_binding_ob(p_ob):
              foreign_tainted=True
              sl_target_batch_id=0
              pending_tasks.clear()
            p_ob={}
            p_gov={}
            p_edit={}
        elif p_step is None or c_step!=p_step+1:
          if _has_binding_ob(p_ob):
            foreign_tainted=True
            sl_target_batch_id=0
            pending_tasks.clear()
          p_ob={}
          p_gov={}
          p_edit={}
          p_step=None
        else:
          p_step=c_step
      if s_type=='GENERIC':
        ob_m=p_ob.pop(str(g_idx),None)
        gov_m=p_gov.pop(str(g_idx),None)
        ed_m=p_edit.pop(str(g_idx),None)
        g_idx+=1
        if ed_m is not None and(not skip_watermark_only) and(s_start>=disabled_skip_until) and(not foreign_tainted) and(not awaiting_in_delta_bind) and(s_ent.get('status') not in('RUNNING','ERROR')) and(not s_ent.get('error')):
          (_sl_est,sl_eet)=_extract_agy_step_start_and_end_ts(s_ent,str(s_ent.get('content') or ''))
          eff_sl_ets=_sl_est if _sl_est is not None else sl_eet
          sl_ecut_ok=not any((c_ag is not None and eff_sl_ets is not None and eff_sl_ets<c_ag for c_ag in(bind_ts,last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts)))
          (ed_kind,ed_toks)=ed_m
          ed_ok=sl_ecut_ok
          if ed_ok and ed_kind=='shell':
            ed_parsed=_parse_agy_output_and_exit_code(s_ent,str(s_ent.get('content') or ''),transcript_path)
            ed_ok=bool(ed_parsed is not None and ed_parsed[1]=='0')
          if ed_ok:
            for et_k in ed_toks:
              _append_bounded_unique(agy_dirty_test_shas,et_k,64)
        obs_inj_sl=''
        if gov_m is not None and gov_m[1] and(not gov_m[0]) and agy_pretool_records:
          sf_sl=gov_m[3].casefold()
          sl_tmap=sl_rem_by_turn.get(sl_turn_fp,{})
          rk_sl=sl_tmap.get(sf_sl,1) if not gov_m[2] else 1
          obs_inj_sl=_match_agy_pretool_injected_csid(agy_pretool_records,call_id=gov_m[2],tool=gov_m[3],prev_logged_step=sl_batch_prev_step,planner_step=sl_batch_planner_step,generic_step=c_step,consumed_indices=sl_consumed_pretool,turn_fp=sl_turn_fp,remaining_idless_for_tool=rk_sl)
          if not gov_m[2] and sf_sl in sl_tmap:
            sl_tmap[sf_sl]=max(0,rk_sl-1)
        sl_resp_info:dict[str,Any]|None=None
        if ob_m is not None:
          if s_ent.get('status')=='RUNNING':
            if ob_m.get('uuid_only_lookup')!='1' and(not _is_agy_subagent_req(ob_m)):
              foreign_tainted=True
              sl_target_batch_id=0
              pending_tasks.clear()
          else:
            (sl_resp_info,sl_conf)=_apply_agy_onboard_entry(s_ent,ob_m,ent_start=s_start)
            if foreign_tainted:
              sl_target_batch_id=0
            elif sl_conf:
              sl_target_batch_id=sl_batch_id
        if gov_m is not None and _csid_sha(gov_m[0]) in subagent_agy_map:
          gov_m=None
        if gov_m is not None and sl_resp_info is None and(s_ent.get('status') not in('RUNNING','ERROR')) and(not s_ent.get('error')):
          if _check_agy_pre_cutoff_foreign_gov(s_ent,gov_m[0],obs_inj_sl):
            continue
        if gov_m is not None and sl_resp_info is None and target_client_session_id and(not(foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))) and(s_ent.get('status') not in('RUNNING','ERROR')) and(not s_ent.get('error')):
          (dead_sl_objs,_sl_spill_bad)=_extract_agy_generic_dead_binding_objs(s_ent,transcript_path)
          if not dead_sl_objs and(not _sl_spill_bad) and scan_incomplete and(not foreign_tainted) and(not awaiting_in_delta_bind) and(max_corrupt_offset is None or s_start>max_corrupt_offset):
            (exp_cs_ok,auto_cs_ok,_g_cid_ok,_g_suf_ok)=gov_m
            sl_raw_c=str(s_ent.get('content') or '')
            (_sl_sp,sl_full_txt)=_read_agy_full_spilled_text(sl_raw_c,transcript_path)
            sl_chk_txt=sl_full_txt if _sl_sp and sl_full_txt is not None else sl_raw_c
            same_sl_ok=bool(sl_target_batch_id>0 and sl_batch_id==sl_target_batch_id)
            in_sl_ok=exp_cs_ok==target_client_session_id if exp_cs_ok else bool(auto_cs_ok and obs_inj_sl and(obs_inj_sl==target_client_session_id) and(not same_sl_ok))
            if _is_positive_target_gov_response(sl_chk_txt,target_agent_uuid=target_agent_uuid,target_csid=target_client_session_id,input_matched_target_csid=in_sl_ok):
              scan_incomplete=False
          if dead_sl_objs:
            try:
              from stale_binding import classify_dead_binding_response as _sl_cls_dead
            except Exception:
              _sl_cls_dead=None
            if _sl_cls_dead is not None:
              (exp_cs,auto_cs,_g_cid_s,_g_suf_s)=gov_m
              if _agy_refusal_predates_target_bind(s_ent,exp_cs):
                continue
              same_sl_b=bool(sl_target_batch_id>0 and sl_batch_id==sl_target_batch_id)
              in_m_sl=exp_cs==target_client_session_id if exp_cs else bool(auto_cs and obs_inj_sl and(obs_inj_sl==target_client_session_id) and(not foreign_tainted) and(not same_sl_b))
              for d_o in dead_sl_objs:
                if _sl_cls_dead(d_o,cached_csid=target_client_session_id,input_matches_cached_csid=in_m_sl) is not None:
                  foreign_tainted=True
                  if not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG):
                    seen_bound_uuid=f'{seen_bound_uuid}{_EVICTION_TAINT_TAG}'
                  sl_target_batch_id=0
                  pending_tasks.clear()
                  agy_dirty_test_shas.clear()
                  break
        continue
      if s_type!='SYSTEM_MESSAGE':
        if _has_binding_ob(p_ob):
          foreign_tainted=True
          sl_target_batch_id=0
          pending_tasks.clear()
        p_ob={}
        p_gov={}
        g_idx=0
        p_step=None
        exp_stepless=False
    return(p_ob if _has_binding_ob(p_ob) else {},g_idx,p_step,exp_stepless)
  def _with_agy_disabled_meta(st_dict:dict[str,Any])->dict[str,Any]:
    cur_off=st_dict.get('offset',0)
    is_acgs=bool(st_dict.get('agy_cold_gap_scan') is True)
    if skip_watermark_only or prev_agy_dis_pending_eof:
      dis_inc=bool(is_acgs or not isinstance(cur_off,int) or cur_off<info.st_size)
    else:
      dis_inc=bool(prev_agy_dis_inc and(is_acgs or(disabled_skip_until>0 and(not isinstance(cur_off,int) or cur_off<disabled_skip_until))))
    keep_agy_dis_fp=bool(dis_inc or disabled_skip_until>0)
    st_dict['raw_session_id']=raw_session_id
    st_dict['disabled_scan_incomplete']=dis_inc
    st_dict['disabled_pending_eof']=False
    st_dict['disabled_file_size']=agy_dis_fsize if keep_agy_dis_fp else 0
    st_dict['disabled_tail_sha256']=agy_dis_sha if keep_agy_dis_fp else ''
    if 'last_folded_disabled_marker_id' in previous:
      st_dict['last_folded_disabled_marker_id']=previous['last_folded_disabled_marker_id']
    st_dict.setdefault('auto_origin_cmd_cutoff_ts',agy_auto_origin_cmd_cutoff_ts)
    st_dict.setdefault('post_in_tx_bind',bool(prior_in_tx_bind and(not st_dict.get('foreign_tainted'))))
    st_dict.setdefault('turn_noid_occ',dict(list(turn_noid_occ.items())[-64:]))
    st_dict.setdefault('turn_noid_fp',cur_noid_tfp)
    st_dict.setdefault('agy_user_turn_ord',agy_user_turn_ord)
    st_dict['dirty_test_shas']=[] if st_dict.get('foreign_tainted') else agy_dirty_test_shas[-64:]
    if reverify_agy_floor>0 and isinstance(cur_off,int) and(cur_off<reverify_agy_floor):
      st_dict['reverify_cmd_floor']=reverify_agy_floor
    else:
      st_dict.pop('reverify_cmd_floor',None)
    for pv_k in('prefix_verify_next_block','prefix_verify_head_sha','prefix_verify_dirty_before','prefix_verify_mtime_ns','prefix_verify_ctime_ns','prefix_verify_fsize'):
      st_dict.pop(pv_k,None)
    if 'cursor_prefix_sha256' not in st_dict:
      b_sz_agy=max(4096,int(_PREFIX_BLOCK_BYTES))
      if same and isinstance(cur_off,int) and(cur_off==prev_offset) and(len(prev_cursor_sha)==32) and(agy_prev_valid_blocks is not None):
        st_dict['cursor_prefix_sha256']=prev_cursor_sha
        st_dict['cursor_block_shas']=agy_prev_valid_blocks
      elif isinstance(cur_off,int) and cur_off>0:
        known_agy=agy_verified_full_blocks if same and cur_off>=len(agy_verified_full_blocks)*b_sz_agy else None
        (ag_sha_out,ag_blks_out)=_file_prefix_tail_blocks(transcript_path,cur_off,known_full_blocks=known_agy,deadline=deadline,allow_partial=True)
        st_dict['cursor_prefix_sha256']=ag_sha_out
        if ag_blks_out:
          st_dict['cursor_block_shas']=ag_blks_out
        else:
          st_dict.pop('cursor_block_shas',None)
      else:
        st_dict['cursor_prefix_sha256']=''
        st_dict.pop('cursor_block_shas',None)
    return st_dict
  if tail_has_unterminated_only:
    return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':prev_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':bool(same and previous.get('agy_cold_gap_scan') is True),'agy_cold_saw_boundary':agy_cold_saw_boundary,'agy_cold_spans':agy_cold_spans,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':agy_auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
  if prior_agy_cold_entries:
    gap_agy_entries=prior_agy_cold_entries+gap_agy_entries
  if gap_agy_corrupt:
    scan_incomplete=True
    pending_tasks.clear()
    agy_cold_spans=[]
  partial_agy_gap=bool(win_start>prev_offset and gap_agy_scanned_end<win_start)
  if partial_agy_gap and is_agy_cold:
    cold_entries=list(gap_agy_entries)
    cold_next_offset=gap_agy_scanned_end
    last_pl_idx:int|None=None
    for idx_c in range(len(cold_entries)-1,-1,-1):
      et_c=cold_entries[idx_c][2].get('type')
      if et_c=='PLANNER_RESPONSE':
        last_pl_idx=idx_c
        break
      if et_c not in('GENERIC','SYSTEM_MESSAGE'):
        break
    if last_pl_idx is not None and cold_entries[last_pl_idx][0]>prev_offset:
      pl_calls=cold_entries[last_pl_idx][2].get('tool_calls')
      need_gen=len(pl_calls) if isinstance(pl_calls,list) else 0
      got_gen=sum((1 for(_,_,e_sub) in cold_entries[last_pl_idx+1:] if e_sub.get('type')=='GENERIC'))
      if need_gen>got_gen:
        cold_next_offset=cold_entries[last_pl_idx][0]
        cold_entries=cold_entries[:last_pl_idx]
    part_b_idx:int|None=None
    for(p_i,(_ps,_pe,p_ent)) in enumerate(cold_entries):
      pt=p_ent.get('type')
      if pt=='USER_INPUT' or(pt=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(p_ent)):
        part_b_idx=p_i
    if part_b_idx is not None:
      if not ignore_pre_turn_binds:
        (pre_b_ob,_pb1,_pb2,_pb3)=_scan_agy_binding_slice(cold_entries[:part_b_idx+1])
        if pre_b_ob:
          foreign_tainted=True
          pending_tasks.clear()
      agy_cold_saw_boundary=True
      kept_post_b=cold_entries[part_b_idx+1:]
    else:
      kept_post_b=cold_entries
    last_oversized_idx:int|None=None
    for(ov_i,ov_item) in enumerate(kept_post_b):
      if not(0<=ov_item[0]<ov_item[1]<=cold_next_offset and ov_item[1]-ov_item[0]<=1024*1024):
        last_oversized_idx=ov_i
    if last_oversized_idx is not None:
      cut_ov=last_oversized_idx+1
      while cut_ov<len(kept_post_b) and kept_post_b[cut_ov][2].get('type') in('GENERIC','SYSTEM_MESSAGE'):
        cut_ov+=1
      if not ignore_pre_turn_binds:
        (ov_ob,_ov1,_ov2,_ov3)=_scan_agy_binding_slice(kept_post_b[:cut_ov])
        if ov_ob:
          foreign_tainted=True
          pending_tasks.clear()
      kept_post_b=kept_post_b[cut_ov:]
    valid_post_b=[item for item in kept_post_b if 0<=item[0]<item[1]<=cold_next_offset and item[1]-item[0]<=1024*1024]
    max_cold_agy_spans=256
    if len(valid_post_b)>max_cold_agy_spans:
      cut_idx=len(valid_post_b)-max_cold_agy_spans
      while cut_idx<len(valid_post_b) and valid_post_b[cut_idx][2].get('type') in('GENERIC','SYSTEM_MESSAGE'):
        cut_idx+=1
      evicted_post_b=valid_post_b[:cut_idx]
      valid_post_b=valid_post_b[cut_idx:]
      if evicted_post_b and(not ignore_pre_turn_binds):
        (ev_ob,_ev1,_ev2,_ev3)=_scan_agy_binding_slice(evicted_post_b)
        if ev_ob:
          foreign_tainted=True
          pending_tasks.clear()
    next_cold_spans=[[s_k,e_k] for(s_k,e_k,_) in valid_post_b]
    return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':cold_next_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':True,'agy_cold_saw_boundary':agy_cold_saw_boundary,'agy_cold_spans':next_cold_spans,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':agy_auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
  if partial_agy_gap and established_cursor:
    end=gap_agy_scanned_end
    decoded_with_spans:list[tuple[int,int,Mapping[str,Any]]]=[item for item in gap_agy_entries if item[1]>prev_offset and(not(item[2].get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(item[2])))]
  else:
    if data:
      last_nl=data.rfind(b'\n')
      if last_nl<0 and(not gap_agy_entries) and(not is_agy_cold):
        return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':prev_offset if same else win_start,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':False,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
      if last_nl<0:
        end=win_start
        complete_bytes=b''
      else:
        end=win_start+last_nl+1
        complete_bytes=data[:last_nl+1]
    else:
      end=win_start
      complete_bytes=b''
    if established_cursor and prev_offset>=end:
      return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':prev_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':False,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':False,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    raw_lines=complete_bytes.split(b'\n')[:-1] if complete_bytes else[]
    pos_cursor=win_start
    all_decoded_with_spans:list[tuple[int,int,dict[str,Any]]]=[]
    for rline in raw_lines:
      line_start=pos_cursor
      pos_cursor+=len(rline)+1
      if not rline.strip():
        continue
      try:
        ent=json.loads(rline)
      except(ValueError,RecursionError):
        if not established_cursor or pos_cursor>prev_offset:
          max_corrupt_offset=line_start if max_corrupt_offset is None else max(max_corrupt_offset,line_start)
        continue
      if isinstance(ent,dict):
        all_decoded_with_spans.append((line_start,pos_cursor,ent))
      elif not established_cursor or pos_cursor>prev_offset:
        max_corrupt_offset=line_start if max_corrupt_offset is None else max(max_corrupt_offset,line_start)
    if max_corrupt_offset is not None:
      scan_incomplete=True
      pending_tasks.clear()
    contiguous_gap_suffix:list[tuple[int,int,dict[str,Any]]]=[]
    if gap_agy_entries and all_decoded_with_spans and(max_corrupt_offset is None):
      next_tail_step=_step_int(all_decoded_with_spans[0][2])
      if next_tail_step is not None:
        rev_contig:list[tuple[int,int,dict[str,Any]]]=[]
        expected_prev=next_tail_step-1
        for g_item in reversed(gap_agy_entries):
          g_step=_step_int(g_item[2])
          if g_step is not None and g_step==expected_prev:
            rev_contig.append(g_item)
            expected_prev-=1
          else:
            break
        if rev_contig:
          rev_contig.reverse()
          contiguous_gap_suffix=rev_contig
    combined_tail=contiguous_gap_suffix+list(all_decoded_with_spans)
    slice_lines=[json.dumps(item[2],separators=(',',':')).encode('utf-8') for item in contiguous_gap_suffix]+raw_lines
    slice_trunc_start=contiguous_gap_suffix[0][0]>0 if contiguous_gap_suffix else win_start>0
    (turn_entries,found_start,_boundary_step,reached_bof,corrupt_or_gapped)=_agy_current_turn_slice_detailed(slice_lines,truncated_at_start=slice_trunc_start)
    if turn_entries:
      turn_start_pos=max(0,len(combined_tail)-len(turn_entries))
      decoded_with_spans=list(combined_tail[turn_start_pos:])
    else:
      turn_start_pos=len(combined_tail)
      decoded_with_spans=[]
    last_block_pos:int|None=None
    for(idx,(_as,_ae,ent)) in enumerate(decoded_with_spans):
      if ent.get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(ent):
        last_block_pos=idx
    last_gap_b_idx:int|None=None
    for(g_i,(_gs,_ge,g_ent)) in enumerate(gap_agy_entries):
      gt=g_ent.get('type')
      if gt=='USER_INPUT' or(gt=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(g_ent)):
        last_gap_b_idx=g_i
    reached_bof_via_gap=bool((prev_offset==0 or(is_agy_cold and(not agy_cold_saw_boundary))) and gap_agy_scanned_end>=win_start)
    can_recover_large_turn=bool(not corrupt_or_gapped and(not gap_agy_corrupt) and(gap_agy_scanned_end>=win_start) and(established_cursor or last_gap_b_idx is not None or agy_cold_saw_boundary or reached_bof_via_gap))
    if(corrupt_or_gapped or not(found_start or reached_bof)) and last_block_pos is None:
      if can_recover_large_turn:
        if established_cursor:
          decoded_with_spans=[item for item in gap_agy_entries if item[1]>prev_offset and(not(item[2].get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(item[2])))]+list(all_decoded_with_spans)
        elif last_gap_b_idx is not None:
          decoded_with_spans=list(gap_agy_entries[last_gap_b_idx+1:])+list(all_decoded_with_spans)
        else:
          decoded_with_spans=list(gap_agy_entries)+list(all_decoded_with_spans)
      else:
        if not ignore_pre_turn_binds:
          unrec_slice=[it for it in list(gap_agy_entries)+list(all_decoded_with_spans) if not established_cursor or it[1]>prev_offset]
          (unrec_ob,_ugi,_ups,_ues)=_scan_agy_binding_slice(unrec_slice)
          if unrec_ob:
            foreign_tainted=True
            pending_tasks.clear()
        if corrupt_or_gapped:
          pending_tasks.clear()
        if established_cursor:
          return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':end,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':False,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':False,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
        return None
    elif last_block_pos is not None:
      decoded_with_spans=decoded_with_spans[last_block_pos+1:]
    elif found_start and(not corrupt_or_gapped):
      wakeup_sys:list[tuple[int,int,Mapping[str,Any]]]=[]
      k=turn_start_pos-1
      while k>=0 and combined_tail[k][2].get('type')=='SYSTEM_MESSAGE':
        if _is_agy_stop_hook_block(combined_tail[k][2]):
          break
        wakeup_sys.append(combined_tail[k])
        k-=1
      if wakeup_sys:
        wakeup_sys.reverse()
        decoded_with_spans=wakeup_sys+decoded_with_spans
    if established_cursor and(not(not(found_start or reached_bof) and last_block_pos is None and can_recover_large_turn)):
      first_cur_start=decoded_with_spans[0][0] if decoded_with_spans else end
      combined_for_carry=list(gap_agy_entries)+list(all_decoded_with_spans) if win_start>prev_offset else list(all_decoded_with_spans)
      carryover=[item for item in combined_for_carry if item[1]>prev_offset and item[0]<first_cur_start and(not(item[2].get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(item[2])))]
      if carryover:
        decoded_with_spans=carryover+decoded_with_spans
    first_slice_start=decoded_with_spans[0][0] if decoded_with_spans else end
    combined_pre_candidates=list(gap_agy_entries)+list(all_decoded_with_spans) if win_start>prev_offset or bool(prior_agy_cold_entries) else list(all_decoded_with_spans)
    pre_slice_unread=[item for item in combined_pre_candidates if item[0]<first_slice_start and(not established_cursor or item[1]>prev_offset)]
    if pre_slice_unread and(not ignore_pre_turn_binds):
      (leftover_pre_ob,_lgi,_lps,_les)=_scan_agy_binding_slice(list(pre_slice_unread))
      if leftover_pre_ob:
        foreign_tainted=True
        pending_tasks.clear()
  seen=set(completed)
  invocations:list[dict[str,Any]]=[]
  pending_batch:dict[str,dict[str,Any]]={}
  pending_edit_batch:dict[str,Any]={}
  pending_onboard_batch:dict[str,dict[str,str]]={}
  pending_gov_batch:dict[str,tuple[str,bool]]={}
  effective_agy_floor=max(prev_offset,reverify_agy_floor) if established_cursor else 0
  init_cursor_floor=effective_agy_floor if established_cursor else decoded_with_spans[0][0] if decoded_with_spans else win_start
  batch_planner_start=init_cursor_floor
  batch_pre_state:dict[str,Any]={'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'turn_noid_occ':dict(turn_noid_occ),'turn_noid_fp':cur_noid_tfp,'agy_user_turn_ord':agy_user_turn_ord,'post_in_tx_bind':prior_in_tx_bind,'dirty_test_shas':list(agy_dirty_test_shas[-64:])}
  generic_idx=0
  planner_batch_id=0
  target_bind_batch_id=0
  unresolved_name_ob_offset:int|None=None
  batch_established_target_bind=False
  batch_planner_created_ts:float|None=None
  init_main_turn_fp=''
  all_known_spans=list(gap_agy_entries)+list(all_decoded_with_spans) if not(partial_agy_gap and established_cursor) else list(gap_agy_entries)
  first_main_off=decoded_with_spans[0][0] if decoded_with_spans else end
  prior_b_item:tuple[int,int,Mapping[str,Any]]|None=None
  prior_user_count=0
  for cand_sp in all_known_spans:
    if cand_sp[0]>=first_main_off:
      break
    if cand_sp[2].get('type')=='USER_INPUT':
      prior_b_item=cand_sp
      prior_user_count+=1
  if not established_cursor or reverify_agy_bof:
    agy_user_turn_ord=prior_user_count
    batch_pre_state['agy_user_turn_ord']=agy_user_turn_ord
  if prior_b_item is not None:
    init_main_turn_fp=_agy_span_turn_fp(prior_b_item[2],prior_b_item[0],_step_int(prior_b_item[2]))
  elif first_main_off==0 or(all_known_spans and all_known_spans[0][0]==0):
    init_main_turn_fp=_agy_span_turn_fp(None,0,None)
  main_rem_by_turn:dict[str,dict[str,int]]={}
  if agy_pretool_records:
    m_scan_tfp=init_main_turn_fp
    for(_ms,_me,m_pre) in decoded_with_spans:
      mtp_p=m_pre.get('type')
      if mtp_p=='USER_INPUT':
        m_scan_tfp=_agy_span_turn_fp(m_pre,_ms,_step_int(m_pre))
      if established_cursor and _me<=prev_offset:
        continue
      if mtp_p=='PLANNER_RESPONSE':
        mrc_pre=m_pre.get('tool_calls')
        if isinstance(mrc_pre,list):
          for mgc_pre in mrc_pre:
            if isinstance(mgc_pre,Mapping):
              mcid_p=str(mgc_pre.get('id') or mgc_pre.get('toolUseId') or '').strip()
              if mcid_p:
                continue
              (mig_p,msc_p,mac_p)=_agy_governance_call_sent_csid(mgc_pre)
              if mig_p and mac_p and(not msc_p):
                msf_p=_agy_extract_planner_gov_tool_suffix(mgc_pre).casefold()
                mtmap=main_rem_by_turn.setdefault(m_scan_tfp,{})
                mtmap[msf_p]=mtmap.get(msf_p,0)+1
  def _agy_user_prompt_hash(u_ent:Mapping[str,Any]|None)->str:
    if u_ent is None:
      return 'none'
    stripped_u={k:u_ent[k] for k in('type','user_input','content','query','text','items') if k in u_ent}
    return hashlib.sha256(json.dumps(stripped_u,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()[:12]
  init_main_prompt_hash=_agy_user_prompt_hash(prior_b_item[2]) if prior_b_item is not None else 'none'
  main_turn_fp=init_main_turn_fp
  if established_cursor and cur_noid_tfp and init_main_turn_fp and(cur_noid_tfp!=init_main_turn_fp):
    turn_noid_occ={}
    cur_noid_tfp=init_main_turn_fp
  elif not cur_noid_tfp:
    cur_noid_tfp=init_main_turn_fp
  main_turn_prompt_hash=init_main_prompt_hash
  main_consumed_pretool:set[int]=set()
  main_last_logged_step:int|None=None
  main_batch_prev_step:int|None=None
  main_batch_planner_step:int|None=None
  prev_batch_step:int|None=None
  expect_stepless_batch=False
  processed_end=init_cursor_floor
  broke_on_deadline=False
  rem_agy_cold_spans:list[list[int]]=[]
  for(dec_idx,(abs_start,abs_end,entry)) in enumerate(decoded_with_spans):
    if deadline is not None and time.monotonic()>=deadline:
      broke_on_deadline=True
      if is_agy_cold:
        rem_agy_cold_spans=[[s_r,e_r] for(s_r,e_r,_) in decoded_with_spans[dec_idx:] if e_r<=prev_offset]
      break
    step_type=entry.get('type')
    curr_step=_step_int(entry)
    if step_type=='USER_INPUT':
      if unresolved_name_ob_offset is not None:
        unresolved_name_ob_offset=None
        pending_tasks.clear()
      if not established_cursor or reverify_agy_bof or abs_end>effective_agy_floor:
        agy_user_turn_ord+=1
      main_turn_fp=_agy_span_turn_fp(entry,abs_start,curr_step)
      main_turn_prompt_hash=_agy_user_prompt_hash(entry)
      if not established_cursor or abs_end>effective_agy_floor or main_turn_fp!=cur_noid_tfp:
        turn_noid_occ={}
        cur_noid_tfp=main_turn_fp
    prev_main_logged=main_last_logged_step
    if curr_step is not None:
      main_last_logged_step=curr_step
    if step_type=='PLANNER_RESPONSE':
      planner_batch_id+=1
      main_batch_prev_step=prev_main_logged
      main_batch_planner_step=curr_step
      if _has_binding_ob(pending_onboard_batch) and(not established_cursor or abs_end>prev_offset):
        foreign_tainted=True
        target_bind_batch_id=0
        invocations.clear()
        pending_tasks.clear()
      pending_batch={}
      pending_edit_batch={}
      pending_onboard_batch={}
      pending_gov_batch={}
      batch_established_target_bind=False
      batch_planner_created_ts=_parse_entry_timestamp(entry.get('created_at') or entry.get('timestamp'))
      generic_idx=0
      prev_batch_step=None
      expect_stepless_batch=False
      if established_cursor and abs_end<=prev_offset:
        continue
      batch_planner_start=abs_start
      batch_pre_state={'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'turn_noid_occ':dict(turn_noid_occ),'turn_noid_fp':cur_noid_tfp,'agy_user_turn_ord':agy_user_turn_ord,'post_in_tx_bind':bool((target_bind_batch_id>0 or prior_in_tx_bind) and(not foreign_tainted)),'dirty_test_shas':list(agy_dirty_test_shas[-64:])}
      onboard_map=_agy_driver_onboard_call_meta(entry,include_subagents=True)
      for(ob_idx,ob_meta) in onboard_map.items():
        pending_onboard_batch[str(ob_idx)]=ob_meta
      raw_calls=entry.get('tool_calls')
      if isinstance(raw_calls,list) and(target_client_session_id or target_agent_uuid):
        for(g_i,g_call) in enumerate(raw_calls):
          if isinstance(g_call,Mapping):
            (is_g,sent_c,auto_c)=_agy_governance_call_sent_csid(g_call)
            if is_g:
              g_cid_m=str(g_call.get('id') or g_call.get('toolUseId') or '').strip()
              g_suf_m=_agy_extract_planner_gov_tool_suffix(g_call)
              pending_gov_batch[str(g_i)]=(sent_c,auto_c,g_cid_m,g_suf_m)
      has_tracked_call=bool(pending_onboard_batch or pending_gov_batch)
      if isinstance(raw_calls,list):
        for(idx,call) in enumerate(raw_calls):
          if not isinstance(call,dict):
            continue
          c_name_ag=str(call.get('name') or '').strip()
          if c_name_ag in _AGY_TEST_EDIT_TOOLS:
            e_args=call.get('args') if isinstance(call.get('args'),Mapping) else {}
            e_raw_p=_unwrap_agy_arg_string(e_args.get('Path') or e_args.get('TargetFile') or e_args.get('file_path') or e_args.get('path'))
            e_tok=_edited_test_token(e_raw_p,agy_cwd if not agy_cwd_bad else None)
            if e_tok:
              has_tracked_call=True
              pending_edit_batch[str(idx)]=('tool',[e_tok])
            continue
          if c_name_ag!='run_command':
            continue
          args=call.get('args') if isinstance(call.get('args'),Mapping) else {}
          cmd_val=_unwrap_agy_arg_string(args.get('CommandLine'))
          if isinstance(cmd_val,str) and cmd_val.strip():
            has_tracked_call=True
            (cmd_cwd,cmd_cwd_bad)=_resolve_agy_run_command_cwd(args,agy_cwd,agy_cwd_bad)
            if _TEST_PREFILTER.search(cmd_val[:MAX_HEREDOC_INPUT_CHARS]):
              extracted_meta=extract_command_metadata(cmd_val,cwd=cmd_cwd,cwd_unknown=cmd_cwd_bad,require_cwd_for_scope=True)
              if not extracted_meta['has_test_cmd']:
                sh_w_toks=_extract_shell_written_test_tokens(cmd_val,cmd_cwd if not cmd_cwd_bad else None)
                if sh_w_toks:
                  pending_edit_batch[str(idx)]=('shell',sh_w_toks)
              extracted_meta['_eff_cwd']=cmd_cwd or ''
              extracted_meta['_raw_cmd_sig']=hashlib.sha256(cmd_val.encode('utf-8')).hexdigest()[:16]
              cmd_call_id=str(call.get('id') or call.get('toolUseId') or '').strip()
              if cmd_call_id:
                extracted_meta['_call_id']=cmd_call_id
              pending_batch[str(idx)]=extracted_meta
            else:
              sh_w_toks2=_extract_shell_written_test_tokens(cmd_val,cmd_cwd if not cmd_cwd_bad else None)
              if sh_w_toks2:
                pending_edit_batch[str(idx)]=('shell',sh_w_toks2)
      if has_tracked_call:
        if curr_step is not None:
          prev_batch_step=curr_step
        elif isinstance(raw_calls,list) and len(raw_calls)==1:
          expect_stepless_batch=True
        else:
          if _has_binding_ob(pending_onboard_batch):
            foreign_tainted=True
            invocations.clear()
            pending_tasks.clear()
          pending_batch={}
          pending_edit_batch={}
          pending_onboard_batch={}
          pending_gov_batch={}
      if not pending_batch and(not pending_edit_batch) and(not _has_binding_ob(pending_onboard_batch)) and(not pending_gov_batch) and(abs_end>processed_end):
        processed_end=abs_end
      continue
    if(pending_batch or pending_edit_batch or pending_onboard_batch or pending_gov_batch or(prev_batch_step is not None) or expect_stepless_batch) and step_type in('GENERIC','SYSTEM_MESSAGE'):
      if expect_stepless_batch:
        expect_stepless_batch=False
        if step_type!='GENERIC' or curr_step is not None:
          if _has_binding_ob(pending_onboard_batch):
            foreign_tainted=True
            invocations.clear()
            pending_tasks.clear()
          pending_batch={}
          pending_edit_batch={}
          pending_onboard_batch={}
          pending_gov_batch={}
      elif prev_batch_step is None or curr_step!=prev_batch_step+1:
        if _has_binding_ob(pending_onboard_batch):
          foreign_tainted=True
          invocations.clear()
          pending_tasks.clear()
        pending_batch={}
        pending_edit_batch={}
        pending_onboard_batch={}
        pending_gov_batch={}
        prev_batch_step=None
      else:
        prev_batch_step=curr_step
    if step_type=='GENERIC':
      slot_key_str=str(generic_idx)
      onboard_meta=pending_onboard_batch.pop(slot_key_str,None)
      gov_meta=pending_gov_batch.pop(slot_key_str,None)
      edit_tok=pending_edit_batch.pop(slot_key_str,None)
      cmd_meta=pending_batch.pop(slot_key_str,None)
      generic_idx+=1
      if edit_tok and(not skip_watermark_only) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and(not awaiting_in_delta_bind) and(not batch_established_target_bind) and(entry.get('status') not in('RUNNING','ERROR')) and(not entry.get('error')) and(reverify_agy_bof or abs_end>effective_agy_floor):
        (_m_est,m_eet)=_extract_agy_step_start_and_end_ts(entry,str(entry.get('content') or ''))
        eff_m_ets=_m_est if _m_est is not None else(batch_planner_created_ts if batch_planner_created_ts is not None else m_eet)
        m_ecut_ok=not any((c_ag2 is not None and eff_m_ets is not None and eff_m_ets<c_ag2 for c_ag2 in(bind_ts,last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts)))
        (m_ekind,m_etoks)=edit_tok if isinstance(edit_tok,tuple) else('tool',[edit_tok])
        m_eok=m_ecut_ok
        if m_eok and m_ekind=='shell':
          m_ep=_parse_agy_output_and_exit_code(entry,str(entry.get('content') or ''),transcript_path)
          m_eok=bool(m_ep is not None and m_ep[1]=='0')
        if m_eok:
          for m_et in m_etoks:
            _append_bounded_unique(agy_dirty_test_shas,m_et,64)
      obs_inj_main=''
      if gov_meta is not None and gov_meta[1] and(not gov_meta[0]) and agy_pretool_records:
        sf_mn=gov_meta[3].casefold()
        mn_tmap=main_rem_by_turn.get(main_turn_fp,{})
        rk_mn=mn_tmap.get(sf_mn,1) if not gov_meta[2] else 1
        obs_inj_main=_match_agy_pretool_injected_csid(agy_pretool_records,call_id=gov_meta[2],tool=gov_meta[3],prev_logged_step=main_batch_prev_step,planner_step=main_batch_planner_step,generic_step=curr_step,consumed_indices=main_consumed_pretool,turn_fp=main_turn_fp,remaining_idless_for_tool=rk_mn)
        if not gov_meta[2] and sf_mn in mn_tmap:
          mn_tmap[sf_mn]=max(0,rk_mn-1)
      if abs_end<=effective_agy_floor and(not reverify_agy_bof):
        continue
      onboard_resp_info:dict[str,Any]|None=None
      if onboard_meta is not None:
        is_ro_main_ob=onboard_meta.get('readonly_lookup')=='1'
        is_uuid_ro_main_ob=onboard_meta.get('uuid_only_lookup')=='1'
        is_sub_main_ob=_is_agy_subagent_req(onboard_meta)
        if entry.get('status')=='RUNNING':
          if not is_ro_main_ob and(not is_sub_main_ob):
            foreign_tainted=True
            prior_in_tx_bind=False
            target_bind_batch_id=0
            invocations.clear()
            pending_tasks.clear()
            agy_dirty_test_shas.clear()
          elif not is_uuid_ro_main_ob and(not is_sub_main_ob):
            if unresolved_name_ob_offset is None:
              unresolved_name_ob_offset=batch_planner_start
            pending_tasks.clear()
        else:
          ob_main_sp=False
          ob_main_sp_txt:str|None=None
          if entry.get('status')!='ERROR' and(not entry.get('error')):
            (ob_main_sp,ob_main_sp_txt)=_read_agy_full_spilled_text(str(entry.get('content') or ''),transcript_path)
          if ob_main_sp and ob_main_sp_txt is None:
            if not is_uuid_ro_main_ob and(not is_sub_main_ob):
              foreign_tainted=True
              scan_incomplete=True
              target_bind_batch_id=0
              invocations.clear()
              pending_tasks.clear()
              agy_dirty_test_shas.clear()
          elif not _is_ignored_agy_subagent_bind(entry,onboard_meta):
            ob_tool=str(onboard_meta.get('tool') or '')
            is_agy_bs=ob_tool=='bind_session'
            req_agy_csid=str(onboard_meta.get('requested_csid') or '').strip() if ob_tool in {'bind_session','identity'} else ''
            fb_agy_csid=req_agy_csid if is_agy_bs else ''
            onboard_resp_info=_extract_valid_agy_binding_response(entry,transcript_path,fallback_csid=fb_agy_csid,allow_empty_csid=is_agy_bs,tool_hint=ob_tool)
            main_ob_contradictory=bool(not is_uuid_ro_main_ob and entry.get('status') not in('RUNNING','ERROR') and(not entry.get('error')) and(_agy_rebind_has_csid_mismatch(entry,tool_n=ob_tool,requested_csid=req_agy_csid,parsed_info=onboard_resp_info) or(onboard_resp_info is None and _extract_onboard_response_from_generic_detailed(entry,transcript_path,fallback_csid=fb_agy_csid,allow_bound_identity=is_agy_bs)[1])))
            if main_ob_contradictory:
              onboard_resp_info=None
              foreign_tainted=True
              scan_incomplete=True
              target_bind_batch_id=0
              invocations.clear()
              pending_tasks.clear()
              agy_dirty_test_shas.clear()
            (_ob_st,ob_end_ts)=_extract_agy_step_start_and_end_ts(entry,str(entry.get('content') or ''))
            raw_main_ob_iso=_extract_agy_step_timestamp_iso(entry)
            main_ob_has_subsec='.' in raw_main_ob_iso or ',' in raw_main_ob_iso
            skip_pre_auto_ob=bool(main_ob_contradictory or(is_ro_main_ob and(not _response_created_new_identity(onboard_resp_info))))
            if not skip_pre_auto_ob and _predates_auto_origin_cutoff(ob_end_ts,main_ob_has_subsec,is_auto_origin=is_auto_origin,refusal_cutoff_ts=refusal_cutoff_ts,last_target_bind_ts=last_target_bind_ts,initial_auto_scan=initial_agy_auto_scan):
              if onboard_resp_info is None:
                skip_pre_auto_ob=True
              else:
                cand_m_u=str((onboard_resp_info or {}).get('uuid') or(onboard_resp_info or {}).get('agent_uuid') or '').strip()
                cand_m_c=str((onboard_resp_info or {}).get('client_session_id') or '').strip()
                if not(target_agent_uuid and cand_m_u==target_agent_uuid and(not target_client_session_id or cand_m_c==target_client_session_id)):
                  invocations.clear()
                  pending_tasks.clear()
                  agy_dirty_test_shas.clear()
                  if refusal_cutoff_ts is not None:
                    eff_m_cut=refusal_cutoff_ts+1e-06 if initial_agy_auto_scan and refusal_cutoff_ts==math.floor(refusal_cutoff_ts) else refusal_cutoff_ts
                    agy_auto_origin_cmd_cutoff_ts=eff_m_cut if agy_auto_origin_cmd_cutoff_ts is None else max(agy_auto_origin_cmd_cutoff_ts,eff_m_cut)
                  skip_pre_auto_ob=True
            if not skip_pre_auto_ob:
              was_agy_tainted=foreign_tainted
              was_agy_awaiting=awaiting_in_delta_bind
              had_main_prior_seen=bool((seen_bound_uuid or ever_active_under_target) and(not foreign_tainted))
              (changed,foreign_tainted,seen_bound_uuid,confirmed)=_apply_slot_binding_event(onboard_resp_info,tool=onboard_meta['tool'],prior_seen_uuid=seen_bound_uuid,target_agent_uuid=target_agent_uuid,target_client_session_id=target_client_session_id,prior_tainted=foreign_tainted,legacy_identity_resume=onboard_meta.get('legacy_identity_resume')=='1')
              establishes_main_bind=bool(confirmed and(changed or was_agy_tainted or was_agy_awaiting or(not had_main_prior_seen and(bind_ts is None or(ob_end_ts is not None and bind_ts>=ob_end_ts)))))
              if foreign_tainted:
                target_bind_batch_id=0
              if changed or establishes_main_bind:
                pending_tasks.clear()
              if changed or foreign_tainted or(establishes_main_bind and(was_agy_tainted or was_agy_awaiting or not ever_active_under_target)):
                agy_dirty_test_shas.clear()
              if changed or(establishes_main_bind and(not was_agy_tainted or not ever_active_under_target)):
                invocations.clear()
              if establishes_main_bind and ob_end_ts is not None:
                last_target_bind_ts=ob_end_ts if last_target_bind_ts is None else max(last_target_bind_ts,ob_end_ts)
              if confirmed:
                unresolved_name_ob_offset=None
                ever_active_under_target=True
                if establishes_main_bind:
                  batch_established_target_bind=True
                  target_bind_batch_id=planner_batch_id
                awaiting_in_delta_bind=False
                if max_corrupt_offset is None or abs_start>max_corrupt_offset:
                  scan_incomplete=False
      if gov_meta is not None and _csid_sha(gov_meta[0]) in subagent_agy_map:
        gov_meta=None
      pre_cut_gov_handled=False
      if gov_meta is not None and onboard_resp_info is None and(entry.get('status') not in('RUNNING','ERROR')) and(not entry.get('error')):
        pre_cut_gov_handled=_check_agy_pre_cutoff_foreign_gov(entry,gov_meta[0],obs_inj_main,invocations)
      if not pre_cut_gov_handled and gov_meta is not None and(onboard_resp_info is None) and target_client_session_id and(not(foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))) and(entry.get('status') not in('RUNNING','ERROR')) and(not entry.get('error')):
        (dead_agy_objs,_agy_spill_bad)=_extract_agy_generic_dead_binding_objs(entry,transcript_path)
        if onboard_meta is None and(not dead_agy_objs) and(not _agy_spill_bad) and(not awaiting_in_delta_bind) and(scan_incomplete and(not foreign_tainted) or(foreign_tainted and(not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))) or unresolved_name_ob_offset is not None):
          (exp_c_ok,auto_c_ok,_g_cid_ok2,_g_suf_ok2)=gov_meta
          ag_raw_c=str(entry.get('content') or '')
          (_ag_sp,ag_full_txt)=_read_agy_full_spilled_text(ag_raw_c,transcript_path)
          ag_chk_txt=ag_full_txt if _ag_sp and ag_full_txt is not None else ag_raw_c
          same_b_ok=bool(target_bind_batch_id>0 and planner_batch_id==target_bind_batch_id)
          in_m_ok=exp_c_ok==target_client_session_id if exp_c_ok else bool(auto_c_ok and obs_inj_main and(obs_inj_main==target_client_session_id) and(not same_b_ok))
          if _is_positive_target_gov_response(ag_chk_txt,target_agent_uuid=target_agent_uuid,target_csid=target_client_session_id,input_matched_target_csid=in_m_ok):
            unresolved_name_ob_offset=None
            if foreign_tainted and(not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)):
              foreign_tainted=False
              seen_bound_uuid=f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}' if target_agent_uuid else seen_bound_uuid
              ever_active_under_target=True
              invocations.clear()
              pending_tasks.clear()
              agy_dirty_test_shas.clear()
              (_ag_st,ag_ok_ts)=_extract_agy_step_start_and_end_ts(entry,ag_raw_c)
              if ag_ok_ts is not None:
                last_target_bind_ts=ag_ok_ts if last_target_bind_ts is None else max(last_target_bind_ts,ag_ok_ts)
            if scan_incomplete and(not foreign_tainted) and(max_corrupt_offset is None or abs_start>max_corrupt_offset):
              scan_incomplete=False
        if dead_agy_objs:
          try:
            from stale_binding import classify_dead_binding_response as _agy_cls_dead
          except Exception:
            _agy_cls_dead=None
          if _agy_cls_dead is not None:
            (exp_c,auto_c,_g_cid_m,_g_suf_m)=gov_meta
            if not _agy_refusal_predates_target_bind(entry,exp_c):
              same_batch_as_target_bind=bool(target_bind_batch_id>0 and planner_batch_id==target_bind_batch_id)
              in_match=exp_c==target_client_session_id if exp_c else bool(auto_c and obs_inj_main and(obs_inj_main==target_client_session_id) and(not foreign_tainted) and(not same_batch_as_target_bind))
              for d_obj in dead_agy_objs:
                if _agy_cls_dead(d_obj,cached_csid=target_client_session_id,input_matches_cached_csid=in_match) is not None:
                  foreign_tainted=True
                  if not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG):
                    seen_bound_uuid=f'{seen_bound_uuid}{_EVICTION_TAINT_TAG}'
                  target_bind_batch_id=0
                  pending_tasks.clear()
                  agy_dirty_test_shas.clear()
                  break
      if abs_end<=effective_agy_floor or unresolved_name_ob_offset is not None:
        continue
      if not cmd_meta or entry.get('status')=='ERROR' or entry.get('error'):
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      content=str(entry.get('content') or '')
      (raw_step_start_ts,step_ts)=_extract_agy_step_start_and_end_ts(entry,content)
      step_start_ts=raw_step_start_ts if raw_step_start_ts is not None else batch_planner_created_ts
      effective_cutoff=bind_ts
      for extra_ag_cut in(last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts):
        if extra_ag_cut is not None:
          effective_cutoff=extra_ag_cut if effective_cutoff is None else max(effective_cutoff,extra_ag_cut)
      dispatched_after_in_tx_bind=bool((target_bind_batch_id>0 and planner_batch_id>target_bind_batch_id or(target_bind_batch_id==0 and prior_in_tx_bind and(not foreign_tainted))) and(not batch_established_target_bind))
      start_ts_ok=not batch_established_target_bind and(effective_cutoff is None or(step_start_ts is not None and step_start_ts>=effective_cutoff) or(dispatched_after_in_tx_bind and step_start_ts is None and(step_ts is None or step_ts>=effective_cutoff)))
      post_bind_proven=not batch_established_target_bind and(not awaiting_in_delta_bind or(bind_ts is not None and step_start_ts is not None and(step_start_ts>=bind_ts)))
      bg_match=_AGY_BG_TASK_RE.match(_strip_agy_step_timestamps(content))
      if bg_match:
        task_id=bg_match.group(1).rstrip('.,;:)')
        if(skip_watermark_only or batch_planner_start<disabled_skip_until or abs_start<disabled_skip_until) and task_id.startswith(f'{raw_session_id}/task-'):
          dis_bg_key=hashlib.sha256(f'bg:{task_id}'.encode('utf-8')).hexdigest()
          if dis_bg_key not in seen:
            seen.add(dis_bg_key)
            completed.append(dis_bg_key)
        elif not skip_watermark_only and batch_planner_start>=disabled_skip_until and(abs_start>=disabled_skip_until) and(not foreign_tainted) and(not scan_incomplete) and post_bind_proven and start_ts_ok and task_id.startswith(f'{raw_session_id}/task-'):
          bg_meta=dict(cmd_meta)
          if step_start_ts is not None:
            bg_meta['launch_ts']=step_start_ts
          elif dispatched_after_in_tx_bind and effective_cutoff is not None:
            bg_meta['launch_ts']=effective_cutoff
          pending_tasks[task_id]=bg_meta
          while len(pending_tasks)>MAX_PENDING_TASKS:
            pending_tasks.pop(next(iter(pending_tasks)))
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      if entry.get('status')=='RUNNING':
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      raw_call_id=cmd_meta.pop('_call_id',None)
      raw_cmd_sig=cmd_meta.pop('_raw_cmd_sig',None)
      cmd_eff_cwd=str(cmd_meta.pop('_eff_cwd','') or '') or None
      if isinstance(raw_cmd_sig,str) and raw_cmd_sig:
        meta_hash=raw_cmd_sig
      else:
        meta_sig=json.dumps(cmd_meta,sort_keys=True,separators=(',',':'))
        meta_hash=hashlib.sha256(meta_sig.encode('utf-8')).hexdigest()[:16]
      content_hash=hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]
      extra_key=''
      step_ts_sig=f"{entry.get('created_at') or ''}|{_extract_agy_step_timestamp_iso(entry)}"
      rot_anchor='ts' if step_ts_sig!='|' else(f's{curr_step}' if curr_step is not None else f'u{agy_user_turn_ord}')
      if isinstance(raw_call_id,str) and raw_call_id:
        id_occ_key=f'id:{raw_call_id}:{main_turn_prompt_hash}:{rot_anchor}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}'
        id_occ=turn_noid_occ.get(id_occ_key,0)+1
        turn_noid_occ[id_occ_key]=id_occ
        rot_sig=f'g:{id_occ_key}:{id_occ}'
        pos_sig=f'g:pos:{info.st_dev}:{info.st_ino}:{abs_start}:{generic_idx}:{raw_call_id}:{meta_hash}:{content_hash}:{step_ts_sig}'
        rot_k=hashlib.sha256(rot_sig.encode('utf-8')).hexdigest()
        pos_k=hashlib.sha256(pos_sig.encode('utf-8')).hexdigest()
        key=pos_k if established_cursor else rot_k
        extra_key=rot_k if established_cursor else pos_k
      else:
        noid_occ_key=f'{main_turn_prompt_hash}:{rot_anchor}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}'
        noid_occ=turn_noid_occ.get(noid_occ_key,0)+1
        turn_noid_occ[noid_occ_key]=noid_occ
        rot_sig=f'g:noid:{noid_occ_key}:{noid_occ}'
        if curr_step is not None:
          pos_sig=f'g:step:{info.st_dev}:{info.st_ino}:{curr_step}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}'
        else:
          pos_sig=f'g:span:{info.st_dev}:{info.st_ino}:{abs_start}:{abs_end}:{generic_idx}:{meta_hash}:{content_hash}:{step_ts_sig}'
        rot_k=hashlib.sha256(rot_sig.encode('utf-8')).hexdigest()
        pos_k=hashlib.sha256(pos_sig.encode('utf-8')).hexdigest()
        key=pos_k if established_cursor else rot_k
        extra_key=rot_k if established_cursor else pos_k
      if key in seen or(extra_key and extra_key in seen):
        if key not in seen:
          seen.add(key)
          completed.append(key)
        if extra_key and extra_key not in seen:
          seen.add(extra_key)
          completed.append(extra_key)
        if agy_dirty_test_shas and(not skip_watermark_only) and(batch_planner_start>=disabled_skip_until) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and(not scan_incomplete) and post_bind_proven and start_ts_ok:
          s_ag_p=_parse_agy_output_and_exit_code(entry,content,transcript_path)
          if s_ag_p is not None:
            s_ag_pr=classify_test_command(command=cmd_meta,output=s_ag_p[0],exit_code=s_ag_p[1],slot='',home=None,cache_hit=s_ag_p[2],cache_miss=s_ag_p[3],apply_ledger=False)
            if s_ag_pr.get('emit') in('test_passed','test_failed'):
              _consume_matching_dirty_tests(agy_dirty_test_shas,cmd_meta,cmd_eff_cwd or(agy_cwd if not agy_cwd_bad else None),outcome_emit=str(s_ag_pr.get('emit')),output=s_ag_p[0])
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      parsed=_parse_agy_output_and_exit_code(entry,content,transcript_path)
      if parsed is None:
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      seen.add(key)
      completed.append(key)
      if extra_key and extra_key not in seen:
        seen.add(extra_key)
        completed.append(extra_key)
      (output,exit_code,cache_hit,cache_miss)=parsed
      if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
        processed_end=abs_end
      if skip_watermark_only or batch_planner_start<disabled_skip_until or abs_start<disabled_skip_until or foreign_tainted or scan_incomplete or(not post_bind_proven) or(not start_ts_ok):
        if scan_incomplete and(not skip_watermark_only) and(batch_planner_start>=disabled_skip_until) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and post_bind_proven and start_ts_ok:
          probe_ag_v=classify_test_command(command=cmd_meta,output=output,exit_code=exit_code,slot='',home=None,apply_ledger=False)
          if probe_ag_v.get('emit') in('test_passed','test_failed') or probe_ag_v.get('kind') is not None:
            agy_scan_incomplete_dropped+=1
        continue
      if bind_ts is not None and step_start_ts is not None and(step_start_ts>=bind_ts):
        ever_active_under_target=True
      agy_pre_snap={**dict(batch_pre_state),'dirty_test_shas':list(agy_dirty_test_shas[-64:])}
      if agy_dirty_test_shas:
        agy_probe=classify_test_command(command=cmd_meta,output=output,exit_code=exit_code,slot='',home=None,cache_hit=cache_hit,cache_miss=cache_miss,apply_ledger=False)
        if agy_probe.get('emit') in('test_passed','test_failed') and _consume_matching_dirty_tests(agy_dirty_test_shas,cmd_meta,cmd_eff_cwd or(agy_cwd if not agy_cwd_bad else None),outcome_emit=str(agy_probe.get('emit')),output=output):
          cmd_meta={**cmd_meta,'prior_test_edit':True}
      invocations.append({'command':cmd_meta,'output':output,'exit_code':exit_code,'cache_hit':cache_hit,'cache_miss':cache_miss,'ts':step_ts,'start_ts':step_start_ts,'cursor_start':batch_planner_start,'cursor_end':abs_end,'call_key':key,'extra_call_key':extra_key,'pre_binding_state':agy_pre_snap})
      continue
    if step_type=='SYSTEM_MESSAGE':
      if abs_end<=effective_agy_floor or unresolved_name_ob_offset is not None:
        continue
      content=str(entry.get('content') or '')
      auth_done=_extract_authenticated_agy_task_completion(content,raw_session_id)
      if auth_done is None:
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      (task_id,body_text)=auth_done
      cmd_meta=pending_tasks.pop(task_id,None)
      if not cmd_meta:
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      key=hashlib.sha256(f'bg:{task_id}'.encode('utf-8')).hexdigest()
      if key in seen:
        if agy_dirty_test_shas and(not skip_watermark_only) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and(not scan_incomplete):
          s_bg_p=_parse_agy_output_and_exit_code(entry,body_text,transcript_path)
          if s_bg_p is not None:
            s_bg_pr=classify_test_command(command=cmd_meta,output=s_bg_p[0],exit_code=s_bg_p[1],slot='',home=None,cache_hit=s_bg_p[2],cache_miss=s_bg_p[3],apply_ledger=False)
            if s_bg_pr.get('emit') in('test_passed','test_failed'):
              _consume_matching_dirty_tests(agy_dirty_test_shas,cmd_meta,agy_cwd if not agy_cwd_bad else None,outcome_emit=str(s_bg_pr.get('emit')),output=s_bg_p[0])
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      parsed=_parse_agy_output_and_exit_code(entry,body_text,transcript_path)
      if parsed is None:
        if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
          processed_end=abs_end
        continue
      seen.add(key)
      completed.append(key)
      (output,exit_code,cache_hit,cache_miss)=parsed
      if not pending_batch and(not pending_edit_batch) and(not pending_onboard_batch) and(not pending_gov_batch) and(abs_end>processed_end):
        processed_end=abs_end
      msg_ts=_parse_entry_timestamp(entry.get('completed_at') or entry.get('created_at') or entry.get('timestamp')) or _extract_agy_sysmsg_timestamp(content)
      bg_cutoff=bind_ts
      for extra_bg_cut in(last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts):
        if extra_bg_cut is not None:
          bg_cutoff=extra_bg_cut if bg_cutoff is None else max(bg_cutoff,extra_bg_cut)
      bg_launch_ts=cmd_meta.get('launch_ts')
      bg_launch_ok=bg_cutoff is None or(isinstance(bg_launch_ts,(int,float)) and(not isinstance(bg_launch_ts,bool)) and(float(bg_launch_ts)>=bg_cutoff))
      msg_post_bind=not awaiting_in_delta_bind or(bind_ts is not None and msg_ts is not None and(msg_ts>=bind_ts))
      if skip_watermark_only or abs_start<disabled_skip_until or foreign_tainted or scan_incomplete or(not msg_post_bind) or(not bg_launch_ok):
        if scan_incomplete and(not skip_watermark_only) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and msg_post_bind and bg_launch_ok:
          probe_bg_v=classify_test_command(command=cmd_meta,output=output,exit_code=exit_code,slot='',home=None,apply_ledger=False)
          if probe_bg_v.get('emit') in('test_passed','test_failed') or probe_bg_v.get('kind') is not None:
            agy_scan_incomplete_dropped+=1
        continue
      if bind_ts is not None and isinstance(bg_launch_ts,(int,float)) and(not isinstance(bg_launch_ts,bool)) and(float(bg_launch_ts)>=bind_ts):
        ever_active_under_target=True
      has_open_planner_batch=bool(pending_batch or pending_edit_batch or pending_onboard_batch or pending_gov_batch)
      bg_cursor_start=min(abs_start,batch_planner_start) if has_open_planner_batch else abs_start
      bg_pre_state=dict(batch_pre_state) if has_open_planner_batch else {'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'turn_noid_occ':dict(turn_noid_occ),'turn_noid_fp':cur_noid_tfp,'agy_user_turn_ord':agy_user_turn_ord,'dirty_test_shas':list(agy_dirty_test_shas[-64:]),'post_in_tx_bind':bool((target_bind_batch_id>0 or prior_in_tx_bind) and(not foreign_tainted))}
      bg_raw_meta=cmd_meta
      if agy_dirty_test_shas:
        bg_probe=classify_test_command(command=cmd_meta,output=output,exit_code=exit_code,slot='',home=None,cache_hit=cache_hit,cache_miss=cache_miss,apply_ledger=False)
        if bg_probe.get('emit') in('test_passed','test_failed') and _consume_matching_dirty_tests(agy_dirty_test_shas,cmd_meta,agy_cwd if not agy_cwd_bad else None,outcome_emit=str(bg_probe.get('emit')),output=output):
          cmd_meta={**cmd_meta,'prior_test_edit':True}
      invocations.append({'command':cmd_meta,'output':output,'exit_code':exit_code,'cache_hit':cache_hit,'cache_miss':cache_miss,'ts':msg_ts,'start_ts':bg_launch_ts,'cursor_start':bg_cursor_start,'cursor_end':abs_end,'call_key':key,'bg_task_id':task_id,'bg_cmd_meta':bg_raw_meta,'pre_binding_state':bg_pre_state})
      continue
    if _has_binding_ob(pending_onboard_batch) and(not established_cursor or abs_end>prev_offset):
      foreign_tainted=True
      invocations.clear()
      pending_tasks.clear()
    pending_batch={}
    pending_edit_batch={}
    pending_onboard_batch={}
    pending_gov_batch={}
    generic_idx=0
    prev_batch_step=None
    expect_stepless_batch=False
    if abs_end>processed_end:
      processed_end=abs_end
  hold_incomplete_batch=bool(_has_binding_ob(pending_onboard_batch) or(bool(target_client_session_id) and(not foreign_tainted) and bool(pending_gov_batch)) or(not awaiting_in_delta_bind and bool(pending_batch or pending_edit_batch)))
  if rem_agy_cold_spans:
    final_offset=prev_offset
  elif unresolved_name_ob_offset is not None:
    final_offset=min(processed_end,unresolved_name_ob_offset)
  elif broke_on_deadline or hold_incomplete_batch:
    final_offset=processed_end
  else:
    final_offset=end
  ret_agy_state:dict[str,Any]={'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':final_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':bool(rem_agy_cold_spans),'completed':completed[-MAX_COMPLETED_TEST_IDS:],'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind if broke_on_deadline or hold_incomplete_batch or partial_agy_gap or(unresolved_name_ob_offset is not None) else False,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':agy_auto_origin_cmd_cutoff_ts,'post_in_tx_bind':bool((target_bind_batch_id>0 or prior_in_tx_bind) and(not foreign_tainted)),'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}
  if agy_scan_incomplete_dropped>0:
    ret_agy_state['_scan_incomplete_withheld']=agy_scan_incomplete_dropped
  if rem_agy_cold_spans:
    ret_agy_state['agy_cold_saw_boundary']=agy_cold_saw_boundary
    ret_agy_state['agy_cold_spans']=rem_agy_cold_spans[-256:]
  return(invocations,_with_agy_disabled_meta(ret_agy_state))

def _collect_and_classify_unlocked(payload:Mapping[str,Any],slot:str,*,state:Mapping[str,Any],host:str,home:Path,agent_uuid:str,client_session_id:str,deadline:float|None=None,apply_ledger_immediately:bool=False,skip_watermark_only:bool=False)->dict[str,Any]|None:
  raw_expected_sid=''
  if host=='agy':
    resolved_raw_agy=_resolve_agy_raw_session_id_for_slot(payload,slot)
    if resolved_raw_agy is None:
      return None
    raw_expected_sid=resolved_raw_agy
  elif host=='codex':
    if _has_conflicting_agy_slot_ids(payload):
      return None
    raw_cdx_sid=payload.get('session_id')
    cdx_sid_clean=raw_cdx_sid.strip() if isinstance(raw_cdx_sid,str) and raw_cdx_sid.strip() else ''
    if cdx_sid_clean:
      if cdx_sid_clean!=slot and _slot_filename(cdx_sid_clean)!=_slot_filename(slot):
        return None
      raw_expected_sid=cdx_sid_clean
    else:
      raw_expected_sid=slot
  (binding_ok,bind_ts,bind_tag,home_cache_gen)=_slot_home_binding_metadata(home=home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=raw_expected_sid,host=host)
  if not binding_ok:
    return {'stale_binding':True}
  eff_slot=raw_expected_sid if host=='agy' else slot
  slot_digest=_slot_hash(f'{host}:{eff_slot}')
  identity_digest=_slot_hash(f'{agent_uuid}:{client_session_id}:{bind_tag}')
  prev_agy_raw_sid=str(state.get('raw_session_id') or '').strip() if host=='agy' else ''
  agy_raw_sid_switched=bool(host=='agy' and prev_agy_raw_sid and(prev_agy_raw_sid!=raw_expected_sid))
  had_prior_cursor=bool(not agy_raw_sid_switched and state.get('slot_hash')==slot_digest and state.get('identity_hash'))
  identity_changed=False
  logged_post_failures=[str(x) for x in state.get('logged_post_failures',[]) if isinstance(x,str) and x][-MAX_LOGGED_POST_FAILURES:] if had_prior_cursor and isinstance(state.get('logged_post_failures'),list) else[]
  raw_prc=state.get('post_retry_counts') if had_prior_cursor and isinstance(state.get('post_retry_counts'),Mapping) else {}
  post_retry_counts={str(k):int(v) for(k,v) in list(raw_prc.items())[-256:] if isinstance(k,str) and k and isinstance(v,int) and(not isinstance(v,bool)) and v>0}
  if not had_prior_cursor:
    clean_state:dict[str,Any]={}
    if not agy_raw_sid_switched and(state.get('disabled_scan_incomplete') is True or state.get('disabled_pending_eof') is True or 'last_folded_disabled_marker_id' in state or(int(state.get('disabled_skip_until_offset',0) or 0)>0)):
      for dis_k in('inode','device','disabled_skip_until_offset','disabled_skip_until_ts','disabled_scan_incomplete','disabled_pending_eof','disabled_file_size','disabled_tail_sha256','last_folded_disabled_marker_id','disabled_turn_ids','excluded_turn_ids','tainted_call_ids'):
        if dis_k in state:
          clean_state[dis_k]=state[dis_k]
  elif state.get('identity_hash')!=identity_digest:
    identity_changed=True
    logged_post_failures=[]
    post_retry_counts={}
    id_exc=list(state.get('excluded_turn_ids',[])) if isinstance(state.get('excluded_turn_ids'),list) else[]
    if isinstance(state.get('known_turn_ids'),list):
      for k_tid in state['known_turn_ids']:
        if isinstance(k_tid,str) and k_tid:
          _append_bounded_unique(id_exc,k_tid,MAX_EXCLUDED_TURNS)
    id_taint=list(state.get('tainted_call_ids',[])) if isinstance(state.get('tainted_call_ids'),list) else[]
    if isinstance(state.get('active_in_flight_ids'),list):
      for a_cid in state['active_in_flight_ids']:
        if isinstance(a_cid,str) and a_cid:
          _append_bounded_unique(id_taint,a_cid,128)
    clean_state={'schema_version':state.get('schema_version',SCHEMA_VERSION),'inode':state.get('inode'),'device':state.get('device'),'offset':state.get('offset',0),'cursor_prefix_sha256':str(state.get('cursor_prefix_sha256') or ''),'raw_session_id':str(state.get('raw_session_id') or ''),'agy_user_turn_ord':int(state.get('agy_user_turn_ord',0) or 0),'completed':[str(x) for x in state.get('completed',[])][-MAX_COMPLETED_TEST_IDS:] if isinstance(state.get('completed'),list) else[],'known_turn_ids':[],'excluded_turn_ids':id_exc,'disabled_turn_ids':list(state.get('disabled_turn_ids',[])) if isinstance(state.get('disabled_turn_ids'),list) else[],'active_in_flight_ids':[],'tainted_call_ids':id_taint,'pending_codex_id_calls':dict(state.get('pending_codex_id_calls')) if isinstance(state.get('pending_codex_id_calls'),Mapping) else {},'pending_codex_gov_calls':dict(state.get('pending_codex_gov_calls')) if isinstance(state.get('pending_codex_gov_calls'),Mapping) else {},'disabled_skip_until_offset':state.get('disabled_skip_until_offset',0),'disabled_skip_until_ts':state.get('disabled_skip_until_ts'),'disabled_scan_incomplete':bool(state.get('disabled_scan_incomplete') is True),'disabled_pending_eof':bool(state.get('disabled_pending_eof') is True),'disabled_file_size':state.get('disabled_file_size',0),'disabled_tail_sha256':state.get('disabled_tail_sha256',''),'cold_gap_scan':bool(state.get('cold_gap_scan') is True),'cold_last_turn_id':state.get('cold_last_turn_id',''),'cold_last_turn_start':state.get('cold_last_turn_start',0),'cold_last_turn_ts':state.get('cold_last_turn_ts'),'agy_cold_gap_scan':bool(state.get('agy_cold_gap_scan') is True),'agy_cold_saw_boundary':bool(state.get('agy_cold_saw_boundary') is True),'awaiting_post_rebind_turn':True,'awaiting_in_delta_bind':True}
    if 'cursor_block_shas' in state and isinstance(state.get('cursor_block_shas'),list):
      clean_state['cursor_block_shas']=list(state['cursor_block_shas'])
    for pv_id_k in('prefix_verify_next_block','prefix_verify_head_sha','prefix_verify_dirty_before','prefix_verify_mtime_ns','prefix_verify_ctime_ns','prefix_verify_fsize'):
      if pv_id_k in state:
        clean_state[pv_id_k]=state[pv_id_k]
    if 'last_folded_disabled_marker_id' in state:
      clean_state['last_folded_disabled_marker_id']=state['last_folded_disabled_marker_id']
  else:
    clean_state=dict(state)
  prev_bind_ts=clean_state.get('bind_ts')
  if isinstance(prev_bind_ts,(int,float)) and(not isinstance(prev_bind_ts,bool)):
    if bind_ts is None or float(prev_bind_ts)>bind_ts:
      bind_ts=float(prev_bind_ts)
  (refusal_cutoff_ts,is_auto_origin)=_slot_home_refusal_cutoff(home,slot)
  if bind_ts is not None and(refusal_cutoff_ts is None or bind_ts>refusal_cutoff_ts):
    refusal_cutoff_ts=bind_ts
  prev_offset=int(clean_state.get('offset',0) or 0)
  ignore_pre_turn_binds=bool(not had_prior_cursor and refusal_cutoff_ts is None and _is_unrestored_backstop_binding(home,slot))
  try:
    if host=='codex':
      collected=collect_codex_commands(payload.get('transcript_path'),clean_state,slot=slot,home=home,target_agent_uuid=agent_uuid,target_client_session_id=client_session_id,bind_ts=bind_ts,refusal_cutoff_ts=refusal_cutoff_ts,is_auto_origin=is_auto_origin,identity_changed=identity_changed,ignore_pre_turn_binds=ignore_pre_turn_binds,skip_watermark_only=skip_watermark_only,deadline=deadline)
    elif host=='agy':
      collected=collect_agy_commands(payload,clean_state,slot=slot,home=home,target_agent_uuid=agent_uuid,target_client_session_id=client_session_id,bind_ts=bind_ts,refusal_cutoff_ts=refusal_cutoff_ts,is_auto_origin=is_auto_origin,identity_changed=identity_changed,ignore_pre_turn_binds=ignore_pre_turn_binds,skip_watermark_only=skip_watermark_only,deadline=deadline)
    else:
      return None
  except _PrefixVerifyDeferred as pvd:
    if skip_watermark_only:
      return None
    preserved=dict(clean_state)
    preserved['cursor_block_shas']=pvd.blocks
    preserved['prefix_verify_next_block']=pvd.next_block
    preserved['prefix_verify_dirty_before']=pvd.dirty_before
    preserved['prefix_verify_mtime_ns']=pvd.mtime_ns
    preserved['prefix_verify_ctime_ns']=pvd.ctime_ns
    preserved['prefix_verify_fsize']=pvd.file_size
    if pvd.head_sha:
      preserved['prefix_verify_head_sha']=pvd.head_sha
    preserved['slot_hash']=slot_digest
    preserved['identity_hash']=str(state.get('identity_hash') or '') if identity_changed and state.get('identity_hash') else identity_digest
    preserved['logged_post_failures']=logged_post_failures
    if post_retry_counts:
      preserved['post_retry_counts']=post_retry_counts
    preserved['updated_at']=time.time()
    _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'budget_deferred','suppress_reason':'prefix_hash_budget_deferred'})
    return {'bind_tag':bind_tag,'home_cache_gen':home_cache_gen,'raw_expected_sid':raw_expected_sid,'ledger_path':_resolution_ledger_path(_analysis_dir(home),f'{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}'),'initial_ledger':{},'next_state':preserved,'prev_offset':prev_offset,'rewind_prefix_shas':{0:''},'emittable':[],'withheld':1,'budget_hit':True}
  except _PrefixHashDeadlineExceeded:
    if skip_watermark_only:
      return None
    preserved=dict(clean_state)
    preserved['slot_hash']=slot_digest
    preserved['identity_hash']=str(state.get('identity_hash') or '') if identity_changed and state.get('identity_hash') else identity_digest
    preserved['logged_post_failures']=logged_post_failures
    if post_retry_counts:
      preserved['post_retry_counts']=post_retry_counts
    preserved['updated_at']=time.time()
    _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'budget_deferred','suppress_reason':'prefix_hash_budget_deferred'})
    return {'bind_tag':bind_tag,'home_cache_gen':home_cache_gen,'raw_expected_sid':raw_expected_sid,'ledger_path':_resolution_ledger_path(_analysis_dir(home),f'{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}'),'initial_ledger':{},'next_state':preserved,'prev_offset':prev_offset,'rewind_prefix_shas':{0:''},'emittable':[],'withheld':1,'budget_hit':True}
  if collected is None:
    return None
  (invocations,next_state)=collected
  scan_inc_withheld=int(next_state.pop('_scan_incomplete_withheld',0) or 0)
  ft_withheld=int(next_state.pop('_foreign_tainted_withheld',0) or 0)
  if bind_ts is not None:
    next_state['bind_ts']=bind_ts
  if skip_watermark_only:
    prior_pt=clean_state.get('pending_tasks') if isinstance(clean_state.get('pending_tasks'),Mapping) else {}
    if isinstance(next_state.get('pending_tasks'),dict):
      next_state['pending_tasks']={k:dict(prior_pt[k]) for k in next_state['pending_tasks'] if k in prior_pt and isinstance(prior_pt[k],Mapping)}
    next_state['slot_hash']=slot_digest
    next_state['identity_hash']=identity_digest
    next_state['logged_post_failures']=logged_post_failures
    next_state['updated_at']=time.time()
    return {'next_state':next_state}
  ledger_scope=f'{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}'
  analysis_root=_analysis_dir(home)
  ledger_path=_resolution_ledger_path(analysis_root,ledger_scope)
  initial_ledger=_load_resolution_ledger(ledger_path,now=None)
  emittable:list[tuple[dict[str,Any],dict[str,Any]]]=[]
  withheld=0
  budget_hit=False
  last_classified_end=prev_offset
  unclassified_keys:set[str]=set()
  unclassified_starts:list[int]=[]
  for(idx,inv) in enumerate(invocations):
    if deadline is not None and time.monotonic()>=deadline:
      budget_hit=True
      skipped_slice=invocations[idx:]
      earliest_skipped=min(skipped_slice,key=lambda s:int(s['cursor_start']) if isinstance(s.get('cursor_start'),int) else 0)
      if isinstance(earliest_skipped.get('pre_binding_state'),Mapping):
        next_state.update(dict(earliest_skipped['pre_binding_state']))
      for skipped in skipped_slice:
        for kf in('call_key','extra_call_key'):
          if skipped.get(kf):
            unclassified_keys.add(str(skipped[kf]))
        if isinstance(skipped.get('cursor_start'),int):
          unclassified_starts.append(int(skipped['cursor_start']))
        if skipped.get('bg_task_id') and isinstance(skipped.get('bg_cmd_meta'),dict):
          pt=next_state.get('pending_tasks')
          if isinstance(pt,dict):
            pt[str(skipped['bg_task_id'])]=skipped['bg_cmd_meta']
      break
    inv_ts=inv.get('ts')
    inv_start_ts=inv.get('start_ts')
    if bind_ts is not None and(not isinstance(inv_ts,(int,float)) or isinstance(inv_ts,bool) or float(inv_ts)<bind_ts or(isinstance(inv_start_ts,(int,float)) and(not isinstance(inv_start_ts,bool)) and(float(inv_start_ts)<bind_ts))):
      if isinstance(inv.get('cursor_end'),int):
        last_classified_end=max(last_classified_end,int(inv['cursor_end']))
      continue
    verdict=classify_test_command(command=inv['command'],output=inv['output'],exit_code=inv['exit_code'],slot=ledger_scope,home=home,now=inv_ts,cache_hit=bool(inv.get('cache_hit')),cache_miss=inv.get('cache_miss'),apply_ledger=apply_ledger_immediately)
    if isinstance(inv.get('cursor_end'),int):
      last_classified_end=max(last_classified_end,int(inv['cursor_end']))
    emit_type=verdict.get('emit')
    if emit_type in('test_passed','test_failed'):
      emittable.append((inv,verdict))
    elif verdict.get('kind') is not None:
      verdict.pop('_scope_keys',None)
      withheld+=1
      _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict=verdict,now=inv_ts)
  if scan_inc_withheld>0:
    withheld+=scan_inc_withheld
    _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'scan_incomplete','suppress_reason':'scan_incomplete','dropped_commands':scan_inc_withheld})
  if ft_withheld>0:
    _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'foreign_tainted','suppress_reason':'foreign_slot_binding_taint','dropped_commands':ft_withheld})
  rewind_targets:set[int]=set()
  rewound_budget_off:int|None=None
  if budget_hit:
    collector_offset=int(next_state.get('offset',0) or 0)
    if unclassified_starts:
      rewound_budget_off=min(collector_offset,min(unclassified_starts))
    else:
      rewound_budget_off=max(prev_offset,last_classified_end)
    next_state['offset']=rewound_budget_off
    if rewound_budget_off>0:
      rewind_targets.add(rewound_budget_off)
    if unclassified_keys and isinstance(next_state.get('completed'),list):
      next_state['completed']=[k for k in next_state['completed'] if k not in unclassified_keys]
  if emittable:
    if prev_offset>0:
      rewind_targets.add(prev_offset)
    has_prev_def=bool(isinstance(state,Mapping) and state.get('deferred_call_keys'))
    rw_candidates=(*emittable[:MAX_POSTS_PER_STOP+1],*emittable[-MAX_POSTS_PER_STOP:]) if has_prev_def else emittable[-MAX_POSTS_PER_STOP:]
    for(em_inv,_em_v) in rw_candidates:
      if isinstance(em_inv.get('cursor_start'),int) and int(em_inv['cursor_start'])>0:
        rewind_targets.add(int(em_inv['cursor_start']))
  base_ns_off=int(next_state.get('offset',0) or 0)
  base_ns_blocks=_valid_block_shas_for_offset(next_state.get('cursor_block_shas'),base_ns_off,str(next_state.get('cursor_prefix_sha256') or ''))
  b_sz_plan=max(4096,int(_PREFIX_BLOCK_BYTES))
  known_plan_full=base_ns_blocks[:base_ns_off//b_sz_plan] if base_ns_blocks else None
  rewind_prefix_shas=_recompute_prefix_shas_for_rewinds(payload,slot=slot,host=host,home=home,offsets=rewind_targets,deadline=deadline,known_full_blocks=known_plan_full)
  if prev_offset<=0:
    rewind_prefix_shas.setdefault(0,'')
  if rewound_budget_off is not None:
    rw_b_sha=rewind_prefix_shas.get(rewound_budget_off,'')
    next_state['cursor_prefix_sha256']=rw_b_sha
    rw_b_blks=_REWIND_BLOCKS_MEMO.get(rewound_budget_off)
    if rw_b_blks and _combine_block_shas(rw_b_blks)==rw_b_sha:
      next_state['cursor_block_shas']=list(rw_b_blks)
    elif 0<rewound_budget_off<=b_sz_plan and len(rw_b_sha)==32 and(not rw_b_sha.startswith('partial:')):
      next_state['cursor_block_shas']=[rw_b_sha]
    else:
      next_state.pop('cursor_block_shas',None)
  next_state['slot_hash']=slot_digest
  next_state['identity_hash']=identity_digest
  next_state['logged_post_failures']=logged_post_failures
  if post_retry_counts:
    next_state['post_retry_counts']=post_retry_counts
  else:
    next_state.pop('post_retry_counts',None)
  next_state['updated_at']=time.time()
  return {'bind_tag':bind_tag,'home_cache_gen':home_cache_gen,'raw_expected_sid':raw_expected_sid,'ledger_path':ledger_path,'initial_ledger':initial_ledger,'next_state':next_state,'prev_offset':prev_offset,'rewind_prefix_shas':rewind_prefix_shas,'emittable':emittable,'withheld':withheld,'budget_hit':budget_hit}

def advance_and_classify(payload:Mapping[str,Any],slot:str,*,host:str,home:Path,agent_uuid:str,client_session_id:str,deadline:float|None=None)->tuple[list[tuple[dict[str,Any],dict[str,Any]]],int,bool]|None:
  """Collect, classify, and commit cursor immediately under ``_state_lock``."""
  eff_adv_slot=_effective_cursor_slot(payload,slot,host)
  if not eff_adv_slot:
    return None
  path=cursor_path(home,eff_adv_slot,host)
  lock_wait=min(_lock_timeout_s(),MAX_LOCK_WAIT_S)
  if deadline is not None:
    lock_wait=max(0.05,min(lock_wait,deadline-time.monotonic()))
  with _state_lock(path,timeout_s=lock_wait):
    state=_read_state(path)
    plan=_collect_and_classify_unlocked(payload,slot,state=state,host=host,home=home,agent_uuid=agent_uuid,client_session_id=client_session_id,deadline=deadline,apply_ledger_immediately=True)
    if plan is None or plan.get('stale_binding'):
      return None
    _write_state(path,plan['next_state'])
  return(list(plan['emittable']),int(plan['withheld']),bool(plan['budget_hit']))

def _is_provable_pre_send_connect_error(exc:BaseException)->bool:
  if isinstance(exc,(ConnectionRefusedError,socket.gaierror)):
    return True
  if isinstance(exc,urllib.error.URLError):
    reason=getattr(exc,'reason',None)
    if isinstance(reason,BaseException):
      return _is_provable_pre_send_connect_error(reason)
    return False
  if isinstance(exc,OSError):
    return getattr(exc,'errno',None) in {errno.ECONNREFUSED,errno.EHOSTUNREACH,errno.ENETUNREACH,errno.EADDRNOTAVAIL}
  return False

def _resolve_verified_outcome_unix_socket()->tuple[str|None,str]:
  raw_sock=(os.environ.get('UNITARES_OUTCOME_UNIX_SOCKET') or '').strip()
  if not raw_sock:
    return(None,'unset')
  if raw_sock.startswith('unix://'):
    raw_sock=raw_sock[len('unix://'):]
  if not raw_sock.startswith('/') or '..' in Path(raw_sock).parts or(not _dir_is_safe_owned(Path(raw_sock).parent)):
    return(None,'untrusted')
  try:
    st_s=os.lstat(raw_sock)
  except FileNotFoundError:
    return(raw_sock,'missing')
  except OSError:
    return(None,'untrusted')
  if stat.S_ISLNK(st_s.st_mode) or(not stat.S_ISSOCK(st_s.st_mode)) or(st_s.st_uid!=os.geteuid()) or(st_s.st_mode&0o077!=0):
    return(None,'untrusted')
  return(raw_sock,'ok')

class _UnixSocketHTTPConnection(http.client.HTTPConnection):
  def __init__(self,unix_path:str,*,timeout:float=2.0)->None:
    super().__init__('localhost',timeout=timeout)
    self._unix_path=unix_path
  def connect(self)->None:
    af_unix=getattr(socket,'AF_UNIX',None)
    if af_unix is None:
      raise OSError(errno.EAFNOSUPPORT,'AF_UNIX unavailable')
    (verified_p,sock_st)=_resolve_verified_outcome_unix_socket()
    if sock_st=='missing':
      raise FileNotFoundError(errno.ENOENT,'outcome unix socket missing',self._unix_path)
    if sock_st!='ok' or verified_p!=self._unix_path:
      raise ValueError('untrusted outcome unix socket')
    s=socket.socket(af_unix,socket.SOCK_STREAM)
    try:
      s.settimeout(self.timeout)
      s.connect(self._unix_path)
      local_pc=getattr(socket,'LOCAL_PEERCRED',None)
      so_pc=getattr(socket,'SO_PEERCRED',None)
      if local_pc is not None:
        raw_cred=s.getsockopt(0,local_pc,16)
        if len(raw_cred)>=8 and int.from_bytes(raw_cred[4:8],sys.byteorder)!=os.geteuid():
          raise ValueError('outcome unix socket peer uid mismatch')
      elif so_pc is not None:
        raw_cred=s.getsockopt(socket.SOL_SOCKET,so_pc,12)
        if len(raw_cred)>=8 and int.from_bytes(raw_cred[4:8],sys.byteorder)!=os.geteuid():
          raise ValueError('outcome unix socket peer uid mismatch')
      self.sock=s
    except BaseException:
      try:
        s.close()
      except OSError:
        pass
      raise

def post_harness_outcome_detailed(server_url:str,operator_token:str,body:Mapping[str,Any],*,timeout:float=2.0)->str:
  """POST one outcome -> ``'ok' | 'permanent_failure' | 'uncertain_timeout' | 'retryable_failure'``."""
  (unix_sock,sock_st)=_resolve_verified_outcome_unix_socket()
  if sock_st=='untrusted':
    return 'permanent_failure'
  if sock_st=='missing':
    return 'retryable_failure'
  headers=governance_json_headers()
  headers['X-Unitares-Operator']=operator_token
  payload_bytes=json.dumps(dict(body)).encode('utf-8')
  if unix_sock is not None:
    conn=_UnixSocketHTTPConnection(unix_sock,timeout=timeout)
    connected=False
    try:
      conn.connect()
      connected=True
      conn.request('POST','/v1/harness/outcome',body=payload_bytes,headers=headers)
      resp_u=conn.getresponse()
      status_u=int(getattr(resp_u,'status',200))
      try:
        resp_u.read(65537)
      except Exception:
        if 200<=status_u<300:
          return 'ok'
        if status_u>=500 and status_u!=503:
          return 'uncertain_http_5xx'
        return 'uncertain_timeout'
      if 200<=status_u<300:
        return 'ok'
      if status_u in {401,403,404,429,503}:
        return 'retryable_failure'
      if 400<=status_u<500 and status_u!=408:
        return 'permanent_failure'
      if status_u>=500:
        return 'uncertain_http_5xx'
      return 'uncertain_timeout'
    except ValueError:
      return 'permanent_failure'
    except Exception as exc:
      if not connected and(_is_provable_pre_send_connect_error(exc) or isinstance(exc,FileNotFoundError)):
        return 'retryable_failure'
      return 'uncertain_timeout'
    finally:
      try:
        conn.close()
      except Exception:
        pass
  url=f"{server_url.rstrip('/')}/v1/harness/outcome"
  req=urllib.request.Request(url,data=payload_bytes,headers=headers,method='POST')
  try:
    with authorization_safe_urlopen(req,timeout=timeout) as resp:
      status=int(getattr(resp,'status',200))
      try:
        read_limited_response(resp,max_bytes=65536)
      except Exception:
        if 200<=status<300:
          return 'ok'
        if status>=500 and status!=503:
          return 'uncertain_http_5xx'
        return 'uncertain_timeout'
      if 200<=status<300:
        return 'ok'
      if status in {401,403,404,429,503}:
        return 'retryable_failure'
      if 400<=status<500 and status!=408:
        return 'permanent_failure'
      if status>=500:
        return 'uncertain_http_5xx'
      return 'uncertain_timeout'
  except urllib.error.HTTPError as exc:
    code=int(getattr(exc,'code',500) or 500)
    if code in {401,403,404,429,503}:
      return 'retryable_failure'
    if 400<=code<500 and code!=408:
      return 'permanent_failure'
    if code>=500:
      return 'uncertain_http_5xx'
    return 'uncertain_timeout'
  except(InsecureBearerTransportError,ValueError):
    return 'permanent_failure'
  except Exception as exc:
    if _is_provable_pre_send_connect_error(exc):
      return 'retryable_failure'
    return 'uncertain_timeout'

def post_harness_outcome(server_url:str,operator_token:str,body:Mapping[str,Any],*,timeout:float=2.0)->bool:
  """Boolean compatibility wrapper around ``post_harness_outcome_detailed``."""
  return post_harness_outcome_detailed(server_url,operator_token,body,timeout=timeout)=='ok'

def build_outcome_body(*,agent_uuid:str,client_session_id:str,host:str,verdict:Mapping[str,Any])->dict[str,Any]:
  return {'agent_uuid':agent_uuid,'outcome_type':verdict['emit'],'session_id':client_session_id,'verification_source':'external_signal','detail':{'runner':verdict.get('runner'),'passed':verdict.get('passed'),'failed':verdict.get('failed'),'errors':verdict.get('errors'),'failure_kind':verdict.get('kind'),'targets':list(verdict.get('targets') or[]),'tree_modified_in_command':bool(verdict.get('tree_modified_in_command')),'resolved_after_s':verdict.get('resolved_after_s'),'classifier':CLASSIFIER_VERSION,'host_family':host,'evidence_channel':'host_transcript'}}

def _sender_accepts_timeout(fn:Callable[...,Any])->bool:
  try:
    sig=inspect.signature(fn)
  except(TypeError,ValueError):
    return False
  return 'timeout' in sig.parameters or any((p.kind==inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()))

def _disabled_marker_path(c_path:Path)->Path:
  return c_path.parent/f'{c_path.name}.disabled'

def _recompute_prefix_shas_for_rewinds(payload:Mapping[str,Any],*,slot:str,host:str,home:Path,offsets:set[int],deadline:float|None=None,known_full_blocks:list[str]|None=None,strict_deadline:bool=False)->dict[int,str]:
  positive=sorted((o for o in offsets if isinstance(o,int) and o>0))
  out:dict[int,str]={0:''} if 0 in offsets else {}
  if not positive:
    return out
  eff_deadline=(deadline if strict_deadline else max(deadline,time.monotonic()+0.2)) if deadline is not None else None
  b_sz_rw=max(4096,int(_PREFIX_BLOCK_BYTES))
  fd:int|None=None
  try:
    if host=='codex':
      raw_p_sid=payload.get('session_id')
      p_sid=raw_p_sid.strip() if isinstance(raw_p_sid,str) else ''
      if p_sid and p_sid!=slot and(_slot_filename(p_sid)!=_slot_filename(slot)):
        return out
      t_path=payload.get('transcript_path')
      if not isinstance(t_path,str) or not t_path:
        return out
      fd=_open_trusted_codex_jsonl_fd(t_path,home=home)
    elif host=='agy':
      raw_sess_id=_resolve_agy_raw_session_id_for_slot(payload,slot)
      if raw_sess_id is None:
        return out
      for cand in _agy_transcript_candidates(payload,raw_sess_id,require_slot_bound=True):
        opened=_open_regular_transcript_fd(cand,check_write_bits=True)
        if opened is not None:
          fd=opened
          break
    if fd is None:
      return out
    st_f=os.fstat(fd)
    if positive[-1]>b_sz_rw:
      cur_full=list(known_full_blocks or[])
      for t_off in positive:
        (t_sha,t_blks)=_fd_compute_block_shas(fd,t_off,st_f.st_size,known_full_blocks=cur_full,deadline=eff_deadline,allow_partial=True)
        out[t_off]=t_sha
        if t_blks:
          _REWIND_BLOCKS_MEMO[t_off]=t_blks
          if len(t_blks[:t_off//b_sz_rw])>len(cur_full):
            cur_full=t_blks[:t_off//b_sz_rw]
      return out
    f_key_rw=(st_f.st_dev,st_f.st_ino,st_f.st_mtime_ns,st_f.st_size) if _PREFIX_MEMO_DEPTH>0 and stat.S_ISREG(st_f.st_mode) else None
    if f_key_rw is not None:
      remaining_pos:list[int]=[]
      for t_off in positive:
        m_hit=_PREFIX_SHA_MEMO.get((f_key_rw[0],f_key_rw[1],f_key_rw[2],f_key_rw[3],t_off))
        if m_hit is not None:
          out[t_off]=m_hit
          _REWIND_BLOCKS_MEMO[t_off]=[m_hit]
        else:
          remaining_pos.append(t_off)
      positive=remaining_pos
      if not positive:
        return out
    max_target=positive[-1]
    hasher=hashlib.sha256()
    pos=0
    idx=0
    saw=False
    if f_key_rw is not None:
      res_rw=_PREFIX_HASHER_CACHE.get(f_key_rw)
      if res_rw is not None and 0<res_rw[0]<=positive[0]:
        pos=res_rw[0]
        hasher=res_rw[1].copy()
        saw=True
        while idx<len(positive) and pos==positive[idx]:
          d0=hasher.copy().hexdigest()[:32]
          out[positive[idx]]=d0
          _REWIND_BLOCKS_MEMO[positive[idx]]=[d0]
          _PREFIX_SHA_MEMO[f_key_rw[0],f_key_rw[1],f_key_rw[2],f_key_rw[3],positive[idx]]=d0
          idx+=1
    while pos<max_target and idx<len(positive):
      if eff_deadline is not None and time.monotonic()>=eff_deadline:
        part_sha=hasher.copy().hexdigest()[:32] if saw and pos>0 else ''
        for rem_off in positive[idx:]:
          if 0<rem_off<=st_f.st_size:
            out[rem_off]=f'partial:{pos}:{part_sha}:{st_f.st_size}'
        return out
      next_target=positive[idx]
      step=min(262144,next_target-pos)
      chunk=_read_range(fd,pos,pos+step)
      if not chunk:
        break
      saw=True
      hasher.update(chunk)
      pos+=len(chunk)
      while idx<len(positive) and pos==positive[idx]:
        digest_t=hasher.copy().hexdigest()[:32] if saw else ''
        out[positive[idx]]=digest_t
        if digest_t:
          _REWIND_BLOCKS_MEMO[positive[idx]]=[digest_t]
        if f_key_rw is not None and digest_t:
          if len(_PREFIX_SHA_MEMO)>=32:
            _PREFIX_SHA_MEMO.pop(next(iter(_PREFIX_SHA_MEMO)))
          _PREFIX_SHA_MEMO[f_key_rw[0],f_key_rw[1],f_key_rw[2],f_key_rw[3],positive[idx]]=digest_t
        idx+=1
      if len(chunk)<step:
        break
    if f_key_rw is not None and saw and(pos>0):
      prev_rw=_PREFIX_HASHER_CACHE.get(f_key_rw)
      if prev_rw is None or pos>=prev_rw[0]:
        if len(_PREFIX_HASHER_CACHE)>=16 and f_key_rw not in _PREFIX_HASHER_CACHE:
          _PREFIX_HASHER_CACHE.pop(next(iter(_PREFIX_HASHER_CACHE)))
        _PREFIX_HASHER_CACHE[f_key_rw]=(pos,hasher.copy())
    return out
  except OSError:
    return out
  finally:
    if fd is not None:
      try:
        os.close(fd)
      except OSError:
        pass

def _recompute_prefix_sha_for_rewind(payload:Mapping[str,Any],*,slot:str,host:str,home:Path,offset:int,deadline:float|None=None)->str:
  if offset<=0:
    return ''
  return _recompute_prefix_shas_for_rewinds(payload,slot=slot,host=host,home=home,offsets={offset},deadline=deadline,strict_deadline=True).get(offset,'')

def _probe_disabled_transcript_fingerprint(payload:Mapping[str,Any],*,slot:str,host:str,home:Path,deadline:float|None=None)->tuple[int,int,int,str]|None:
  fd:int|None=None
  try:
    if host=='codex':
      if payload.get('session_id')!=slot:
        return None
      t_path=payload.get('transcript_path')
      if not isinstance(t_path,str) or not t_path:
        return None
      fd=_open_trusted_codex_jsonl_fd(t_path,home=home)
    elif host=='agy':
      raw_sess_id=_resolve_agy_raw_session_id_for_slot(payload,slot)
      if raw_sess_id is None:
        return None
      for cand in _agy_transcript_candidates(payload,raw_sess_id,require_slot_bound=True):
        opened=_open_regular_transcript_fd(cand,check_write_bits=True)
        if opened is not None:
          fd=opened
          break
    if fd is None:
      return None
    st=os.fstat(fd)
    tail_sha=_fd_prefix_sha256(fd,st.st_size,deadline=deadline,allow_immediate_abort=True) if st.st_size>0 else ''
    return(st.st_ino,st.st_dev,st.st_size,tail_sha)
  except(OSError,_PrefixHashDeadlineExceeded):
    return None
  finally:
    if fd is not None:
      try:
        os.close(fd)
      except OSError:
        pass

@contextmanager
def _flock_exclusive_file(lock_file:Path,*,timeout_s:float,err_msg:str):
  if fcntl is None:
    yield
    return
  lock_file.parent.mkdir(parents=True,exist_ok=True)
  flags=os.O_RDWR|os.O_CREAT|getattr(os,'O_NOFOLLOW',0)
  end_t=time.monotonic()+(0.0 if timeout_s<=0 else max(0.02,timeout_s))
  fd=os.open(str(lock_file),flags,0o600)
  locked=False
  try:
    while True:
      try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
          same_ino=os.fstat(fd).st_ino==os.lstat(str(lock_file)).st_ino
        except FileNotFoundError:
          same_ino=False
        if not same_ino:
          try:
            fcntl.flock(fd,fcntl.LOCK_UN)
          except OSError:
            pass
          os.close(fd)
          if time.monotonic()>=end_t:
            fd=-1
            raise TimeoutError(err_msg)
          fd=os.open(str(lock_file),flags,0o600)
          continue
        locked=True
        try:
          os.utime(fd,None)
        except Exception:
          try:
            os.utime(str(lock_file),None)
          except OSError:
            pass
        break
      except BlockingIOError:
        if time.monotonic()>=end_t:
          raise TimeoutError(err_msg)
        time.sleep(0.002)
    yield
  finally:
    if locked and fd>=0:
      try:
        fcntl.flock(fd,fcntl.LOCK_UN)
      except OSError:
        pass
    if fd>=0:
      try:
        os.close(fd)
      except OSError:
        pass

def _cursor_state_lock_path(c_path:Path)->Path:
  return c_path.parent/f'.{c_path.stem}.lck'

@contextmanager
def _state_lock(c_path:Path,*,timeout_s:float=0.25):
  with _flock_exclusive_file(_cursor_state_lock_path(c_path),timeout_s=timeout_s,err_msg='cursor state lock timeout'):
    yield

@contextmanager
def _disabled_sidecar_lock(m_path:Path,*,timeout_s:float=0.25):
  shard_d=hashlib.sha256(m_path.name.encode('utf-8')).hexdigest()[0]
  with _flock_exclusive_file(m_path.parent/f'.disabled-shard-{shard_d}.lock',timeout_s=timeout_s,err_msg='disabled sidecar lock timeout'):
    yield

def _write_disabled_sidecar(c_path:Path,fp:tuple[int,int,int,str]|None,*,upgrade_marker_id:str='')->str:
  m_path=_disabled_marker_path(c_path)
  marker_id=f'{os.getpid()}:{time.monotonic_ns()}'
  try:
    with _disabled_sidecar_lock(m_path):
      prev_m:dict[str,Any]={}
      try:
        if m_path.is_file():
          raw_prev=m_path.read_text(encoding='utf-8').strip()
          if raw_prev:
            last_line=raw_prev.splitlines()[-1]
            decoded_prev=json.loads(last_line)
            if isinstance(decoded_prev,dict):
              prev_m=decoded_prev
      except(OSError,ValueError):
        prev_m={}
      can_upgrade_unprobed=bool(upgrade_marker_id and str(prev_m.get('marker_id') or '')==upgrade_marker_id)
      record:dict[str,Any]={'active':True,'marker_id':marker_id}
      if fp is None or(prev_m.get('unprobed') is True and(not can_upgrade_unprobed)):
        record['unprobed']=True
      else:
        eff_size=fp[2]
        eff_sha=fp[3]
        if prev_m.get('inode')==fp[0] and prev_m.get('device')==fp[1] and isinstance(prev_m.get('size'),int) and(not isinstance(prev_m.get('size'),bool)) and(prev_m['size']>eff_size):
          eff_size=prev_m['size']
          eff_sha=str(prev_m.get('tail_sha256') or '')
        record.update({'inode':fp[0],'device':fp[1],'size':eff_size,'tail_sha256':eff_sha,'unprobed':False})
      tmp_name=f'.{m_path.name}.{os.getpid()}.{time.monotonic_ns()}.tmp'
      tmp_path=m_path.parent/tmp_name
      flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0)
      fd=os.open(str(tmp_path),flags,0o600)
      try:
        try:
          os.write(fd,json.dumps(record,separators=(',',':')).encode('utf-8'))
        finally:
          os.close(fd)
        os.replace(str(tmp_path),str(m_path))
      except BaseException:
        try:
          tmp_path.unlink(missing_ok=True)
        except OSError:
          pass
        raise
  except(OSError,TimeoutError):
    pass
  return marker_id

def _unlink_disabled_sidecar_if_complete(c_path:Path,next_state:Mapping[str,Any],*,expected_marker_id:str)->None:
  if not expected_marker_id:
    return
  if next_state.get('disabled_scan_incomplete') is True or next_state.get('disabled_pending_eof') is True:
    return
  m_path=_disabled_marker_path(c_path)
  try:
    with _disabled_sidecar_lock(m_path):
      if not m_path.is_file():
        return
      raw_cur=m_path.read_text(encoding='utf-8').strip()
      if not raw_cur:
        return
      cur_m=json.loads(raw_cur.splitlines()[-1])
      if not isinstance(cur_m,dict):
        return
      if str(cur_m.get('marker_id') or '')!=expected_marker_id:
        return
      m_path.unlink(missing_ok=True)
  except(OSError,ValueError,TimeoutError):
    pass

def _fold_disabled_sidecar_into_state(c_path:Path,state:Mapping[str,Any]|None,*,slot_hash:str='')->tuple[dict[str,Any],str,bool]:
  merged=dict(state or {})
  m_path=_disabled_marker_path(c_path)
  try:
    os.lstat(str(m_path))
  except(FileNotFoundError,NotADirectoryError):
    return(merged,'',False)
  except OSError:
    return(merged,'',True)
  raw_m:dict[str,Any]|None=None
  try:
    with _disabled_sidecar_lock(m_path):
      try:
        st_m=os.lstat(str(m_path))
      except(FileNotFoundError,NotADirectoryError):
        return(merged,'',False)
      if not stat.S_ISREG(st_m.st_mode):
        return(merged,'',True)
      raw_txt=m_path.read_text(encoding='utf-8').strip()
      if not raw_txt:
        return(merged,'',True)
      decoded_m=json.loads(raw_txt.splitlines()[-1])
      if not isinstance(decoded_m,dict):
        return(merged,'',True)
      raw_m=decoded_m
  except(OSError,ValueError,TimeoutError):
    return(merged,'',True)
  if raw_m is None:
    return(merged,'',True)
  marker_id=str(raw_m.get('marker_id') or 'legacy')
  if marker_id and str(merged.get('last_folded_disabled_marker_id') or '')==marker_id:
    return(merged,marker_id,False)
  merged['last_folded_disabled_marker_id']=marker_id
  if slot_hash and 'slot_hash' not in merged:
    merged['slot_hash']=slot_hash
    merged.setdefault('schema_version',SCHEMA_VERSION)
  m_ino=raw_m.get('inode')
  m_dev=raw_m.get('device')
  m_size=raw_m.get('size')
  m_sha=str(raw_m.get('tail_sha256') or '')
  has_fp=not bool(raw_m.get('unprobed') is True) and isinstance(m_ino,int) and(not isinstance(m_ino,bool)) and isinstance(m_dev,int) and(not isinstance(m_dev,bool)) and isinstance(m_size,int) and(not isinstance(m_size,bool)) and(m_size>=0)
  prev_known=merged.get('known_turn_ids')
  if isinstance(prev_known,list) and prev_known:
    dis_tids=[str(x) for x in merged.get('disabled_turn_ids',[]) if isinstance(x,str) and x] if isinstance(merged.get('disabled_turn_ids'),list) else[]
    exc_tids=[str(x) for x in merged.get('excluded_turn_ids',[]) if isinstance(x,str) and x] if isinstance(merged.get('excluded_turn_ids'),list) else[]
    for ktid in prev_known:
      if isinstance(ktid,str) and ktid:
        _append_bounded_unique(dis_tids,ktid,MAX_EXCLUDED_TURNS)
        _append_bounded_unique(exc_tids,ktid,MAX_EXCLUDED_TURNS)
    merged['disabled_turn_ids']=dis_tids
    merged['excluded_turn_ids']=exc_tids
    merged['known_turn_ids']=[]
  if has_fp:
    cur_ino=merged.get('inode')
    cur_dev=merged.get('device')
    if cur_ino is None or(cur_ino==m_ino and cur_dev==m_dev):
      merged['inode']=m_ino
      merged['device']=m_dev
      prev_skip=merged.get('disabled_skip_until_offset',0)
      prev_skip_int=prev_skip if isinstance(prev_skip,int) and(not isinstance(prev_skip,bool)) else 0
      merged['disabled_skip_until_offset']=max(prev_skip_int,m_size)
    merged['disabled_scan_incomplete']=True
    merged['disabled_file_size']=m_size
    merged['disabled_tail_sha256']=m_sha
  else:
    merged['disabled_pending_eof']=True
    merged['disabled_scan_incomplete']=True
  prev_inflight=merged.get('active_in_flight_ids')
  if isinstance(prev_inflight,list) and prev_inflight:
    tainted_list=[str(x) for x in merged.get('tainted_call_ids',[]) if isinstance(x,str) and x] if isinstance(merged.get('tainted_call_ids'),list) else[]
    for cid in prev_inflight:
      if isinstance(cid,str) and cid:
        _append_bounded_unique(tainted_list,cid,128)
    merged['tainted_call_ids']=tainted_list
    merged['active_in_flight_ids']=[]
  return(merged,marker_id,False)
CURSOR_RETENTION_S=30.0*86400.0

def _prune_stale_cursor_files(cursor_dir:Path,*,now:float|None=None,deadline:float|None=None)->None:
  if not _dir_is_safe_owned(cursor_dir):
    return
  if deadline is not None and time.monotonic()>=deadline:
    return
  cur_now=time.time() if now is None else float(now)
  uid=os.getuid()
  raw_dentries=0
  non_lock_dentries=0
  matched_count=0
  lck_pruned=0
  try:
    with os.scandir(str(cursor_dir)) as it:
      for dent in it:
        if deadline is not None and time.monotonic()>=deadline:
          break
        raw_dentries+=1
        if raw_dentries>65536 or non_lock_dentries>4096 or matched_count>=256:
          break
        name=dent.name
        is_lck=_CURSOR_LOCK_RE.match(name) is not None
        if not is_lck:
          non_lock_dentries+=1
        is_tmp=not is_lck and(_CURSOR_TMP_RE.match(name) is not None)
        is_cur=not is_lck and(not is_tmp) and(_CURSOR_FILE_RE.match(name) is not None)
        if not(is_cur or is_tmp or is_lck):
          continue
        if is_cur or is_tmp:
          matched_count+=1
        try:
          if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
            continue
          st=dent.stat(follow_symlinks=False)
          if st.st_uid!=uid:
            continue
          if is_lck:
            if fcntl is None or lck_pruned>=64 or cur_now-float(st.st_mtime)<CURSOR_RETENTION_S*2.0:
              continue
            base_cur=f'{name[1:-4]}.json'
            if os.path.lexists(cursor_dir/base_cur) or os.path.lexists(cursor_dir/f'{base_cur}.disabled'):
              continue
            lfd=-1
            try:
              lfd=os.open(dent.path,os.O_RDWR|getattr(os,'O_NOFOLLOW',0))
              fcntl.flock(lfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
              st_fd=os.fstat(lfd)
              st_p=os.lstat(dent.path)
              if st_fd.st_ino==st_p.st_ino and stat.S_ISREG(st_p.st_mode) and st_p.st_uid==uid and(cur_now-float(st_p.st_mtime)>=CURSOR_RETENTION_S*2.0) and(not os.path.lexists(cursor_dir/base_cur)) and(not os.path.lexists(cursor_dir/f'{base_cur}.disabled')):
                os.unlink(dent.path)
                lck_pruned+=1
            except(BlockingIOError,OSError):
              pass
            finally:
              if lfd>=0:
                try:
                  fcntl.flock(lfd,fcntl.LOCK_UN)
                except OSError:
                  pass
                try:
                  os.close(lfd)
                except OSError:
                  pass
            continue
          ttl_s=3600.0 if is_tmp else CURSOR_RETENTION_S
          if cur_now-float(st.st_mtime)>=ttl_s:
            if is_tmp:
              os.unlink(dent.path)
            else:
              p_cur=Path(dent.path)
              lk_cm=_disabled_sidecar_lock(p_cur,timeout_s=0.0) if name.endswith('.disabled') else _state_lock(p_cur,timeout_s=0.0)
              try:
                with lk_cm:
                  st2=os.lstat(p_cur)
                  if stat.S_ISREG(st2.st_mode) and st2.st_uid==uid and cur_now-float(st2.st_mtime)>=ttl_s:
                    os.unlink(p_cur)
              except(TimeoutError,OSError):
                continue
        except OSError:
          continue
  except OSError:
    return

def run(payload_text:str,*,agent_uuid:str,client_session_id:str,slot:str,server_url:str,host:str,home:Path|None=None,sender:Callable[...,Any]|None=None,deadline:float|None=None)->str:
  """Scan unread host transcript commands under ``_state_lock`` and emit verified outcomes."""
  global _PREFIX_MEMO_DEPTH
  _PREFIX_MEMO_DEPTH+=1
  try:
    return _run_inner(payload_text,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,sender=sender,deadline=deadline)
  finally:
    _PREFIX_MEMO_DEPTH=max(0,_PREFIX_MEMO_DEPTH-1)
    if _PREFIX_MEMO_DEPTH==0:
      _PREFIX_SHA_MEMO.clear()
      _PREFIX_HASHER_CACHE.clear()
      _REWIND_BLOCKS_MEMO.clear()

def _run_inner(payload_text:str,*,agent_uuid:str,client_session_id:str,slot:str,server_url:str,host:str,home:Path|None=None,sender:Callable[...,Any]|None=None,deadline:float|None=None)->str:
  if deadline is None:
    deadline=time.monotonic()+COOPERATIVE_DEADLINE_S
  if host not in {'codex','agy'}:
    return 'skip_unsupported_host'
  resolved_home=home or Path.home()
  def _record_skip_watermark_if_bound()->None:
    if not agent_uuid or not client_session_id or(not slot):
      return
    try:
      w_payload=json.loads(payload_text) if payload_text.strip() else {}
    except json.JSONDecodeError:
      return
    if not isinstance(w_payload,dict):
      return
    if host=='codex' and w_payload.get('session_id')!=slot:
      return
    eff_w_slot=_effective_cursor_slot(w_payload,slot,host)
    if not eff_w_slot:
      return
    w_raw_exp=str(w_payload.get('conversationId') or w_payload.get('session_id') or '').strip() if host=='agy' else str(w_payload.get('session_id') or '').strip()
    if not _slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=w_raw_exp,host=host)[0]:
      return
    w_path=cursor_path(resolved_home,eff_w_slot,host)
    pre_mid=_write_disabled_sidecar(w_path,None)
    if time.monotonic()>=deadline:
      return
    fp=_probe_disabled_transcript_fingerprint(w_payload,slot=slot,host=host,home=resolved_home,deadline=deadline)
    if fp is not None and _slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=w_raw_exp,host=host)[0]:
      _write_disabled_sidecar(w_path,fp,upgrade_marker_id=pre_mid)
    if time.monotonic()>=deadline:
      return
    w_wait=max(0.05,min(_lock_timeout_s(),MAX_LOCK_WAIT_S,deadline-time.monotonic()))
    slot_digest_for_sidecar=_slot_hash(f'{host}:{eff_w_slot}')
    try:
      with _state_lock(w_path,timeout_s=w_wait):
        if not _slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=w_raw_exp,host=host)[0]:
          return
        (w_state,w_marker_id,w_sc_err)=_fold_disabled_sidecar_into_state(w_path,_read_state(w_path),slot_hash=slot_digest_for_sidecar)
        if w_sc_err:
          return
        w_plan=_collect_and_classify_unlocked(w_payload,slot,state=w_state,host=host,home=resolved_home,agent_uuid=agent_uuid,client_session_id=client_session_id,deadline=deadline,skip_watermark_only=True)
        if w_plan is not None and 'next_state' in w_plan and _slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=w_raw_exp,host=host)[0]:
          with _pause_itimer():
            _write_state(w_path,w_plan['next_state'])
            _unlink_disabled_sidecar_if_complete(w_path,w_plan['next_state'],expected_marker_id=w_marker_id)
      if time.monotonic()<deadline:
        _prune_stale_cursor_files(w_path.parent,deadline=min(deadline,time.monotonic()+0.05))
    except(TimeoutError,OSError):
      pass
  if not enabled(host):
    _record_skip_watermark_if_bound()
    return 'skip_disabled'
  if not agent_uuid or not client_session_id or(not slot):
    return 'skip_unbound'
  (_verified_uds,uds_st)=_resolve_verified_outcome_unix_socket()
  if uds_st=='untrusted':
    _record_skip_watermark_if_bound()
    return 'skip_untrusted_outcome_socket'
  if uds_st=='unset' and(not _server_is_loopback(server_url)) and(not _explicit_opt_in(os.environ.get('UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN'))):
    _record_skip_watermark_if_bound()
    return 'skip_untrusted_remote_server'
  operator_token=resolve_operator_token(resolved_home)
  if not operator_token:
    _record_skip_watermark_if_bound()
    return 'skip_no_operator_token'
  try:
    payload=json.loads(payload_text) if payload_text.strip() else {}
  except json.JSONDecodeError:
    return 'skip_invalid_payload'
  if not isinstance(payload,dict):
    return 'skip_invalid_payload'
  if host=='codex' and payload.get('session_id')!=slot:
    return 'skip_session_mismatch'
  eff_main_slot=_effective_cursor_slot(payload,slot,host)
  if not eff_main_slot:
    return 'skip_no_transcript'
  path=cursor_path(resolved_home,eff_main_slot,host)
  def _maybe_prune_cursors()->None:
    if time.monotonic()<deadline:
      _prune_stale_cursor_files(path.parent,deadline=min(deadline,time.monotonic()+0.05))
  lock_wait=max(0.05,min(_lock_timeout_s(),MAX_LOCK_WAIT_S,deadline-time.monotonic()))
  slot_digest_main=_slot_hash(f'{host}:{eff_main_slot}')
  early_status:str|None=None
  try:
    with _state_lock(path,timeout_s=lock_wait):
      (state,consumed_marker_id,sidecar_err)=_fold_disabled_sidecar_into_state(path,_read_state(path),slot_hash=slot_digest_main)
      if sidecar_err:
        return 'ledger_error'
      plan=_collect_and_classify_unlocked(payload,slot,state=state,host=host,home=resolved_home,agent_uuid=agent_uuid,client_session_id=client_session_id,deadline=deadline,apply_ledger_immediately=False)
      if plan is None:
        return 'skip_no_transcript'
      if plan.get('stale_binding'):
        return 'skip_stale_binding'
      emittable:list[tuple[dict[str,Any],dict[str,Any]]]=plan['emittable']
      withheld=int(plan['withheld'])
      budget_hit=bool(plan['budget_hit'])
      base_next_state:dict[str,Any]=dict(plan['next_state'])
      committed_ledger:dict[str,float]=dict(plan['initial_ledger'])
      ledger_dirty=False
      def _binding_unchanged()->bool:
        (b_ok,_,b_tag,b_gen)=_slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=str(plan.get('raw_expected_sid') or ''),host=host)
        return bool(b_ok and b_tag==plan['bind_tag'] and b_gen==plan['home_cache_gen'])
      if not emittable and(not withheld) and(not budget_hit):
        if not _binding_unchanged():
          return 'skip_stale_binding'
        base_next_state.pop('deferred_call_keys',None)
        base_next_state.pop('post_retry_counts',None)
        with _pause_itimer():
          _write_state(path,base_next_state)
          _unlink_disabled_sidecar_if_complete(path,base_next_state,expected_marker_id=consumed_marker_id)
        early_status='skip_nothing_new'
      elif not emittable:
        if not _binding_unchanged():
          return 'skip_stale_binding'
        if not budget_hit:
          base_next_state.pop('deferred_call_keys',None)
          base_next_state.pop('post_retry_counts',None)
        with _pause_itimer():
          _write_state(path,base_next_state)
          _unlink_disabled_sidecar_if_complete(path,base_next_state,expected_marker_id=consumed_marker_id)
        early_status='budget_exhausted' if budget_hit else('withheld' if withheld>0 else 'skip_nothing_new')
      if early_status is None:
        raw_prev_def=state.get('deferred_call_keys') if isinstance(state,Mapping) else None
        prev_def_set={str(x) for x in raw_prev_def if isinstance(x,str) and x} if isinstance(raw_prev_def,list) else set()
        has_deferred_backlog=bool(prev_def_set and any((str(inv.get(kf_d) or '') in prev_def_set for(inv,_v) in emittable for kf_d in('call_key','extra_call_key'))))
        dropped=0
        overflow:list[tuple[dict[str,Any],dict[str,Any]]]=[]
        tail_deferred:list[tuple[dict[str,Any],dict[str,Any]]]=[]
        if len(emittable)>MAX_POSTS_PER_STOP:
          if has_deferred_backlog:
            to_post=emittable[:MAX_POSTS_PER_STOP]
            tail_deferred=emittable[MAX_POSTS_PER_STOP:]
          else:
            overflow=emittable[:-MAX_POSTS_PER_STOP]
            to_post=emittable[-MAX_POSTS_PER_STOP:]
        else:
          to_post=emittable
        deliver=sender if sender is not None else post_harness_outcome_detailed
        accepts_timeout=_sender_accepts_timeout(deliver)
        logged_failures:list[str]=list(base_next_state.get('logged_post_failures') or[])
        raw_init_rc=base_next_state.get('post_retry_counts')
        retry_counts:dict[str,int]={str(k):int(v) for(k,v) in raw_init_rc.items() if isinstance(k,str) and k and isinstance(v,int) and(not isinstance(v,bool)) and v>0} if isinstance(raw_init_rc,Mapping) else {}
        emitted=0
        failed_posts=0
        stale_mid_delivery=False
        rollback_from_idx:int|None=0
        def _build_cursor_state(r_idx:int|None,cur_logged:list[str],*,include_overflow:bool=False)->dict[str,Any]:
          st=dict(base_next_state)
          unposted=(overflow if include_overflow else[])+(to_post[r_idx:] if r_idx is not None else[])+tail_deferred
          if unposted:
            (earliest_unposted,_ev)=min(unposted,key=lambda pair:int(pair[0]['cursor_start']) if isinstance(pair[0].get('cursor_start'),int) else 0)
            if isinstance(earliest_unposted.get('pre_binding_state'),Mapping):
              st.update(dict(earliest_unposted['pre_binding_state']))
            unposted_keys={str(rem_inv[kf]) for(rem_inv,_rv) in unposted for kf in('call_key','extra_call_key') if rem_inv.get(kf)}
            if unposted_keys and isinstance(st.get('completed'),list):
              st['completed']=[k for k in st['completed'] if k not in unposted_keys]
            pt=st.get('pending_tasks')
            if isinstance(pt,dict):
              pt_copy=dict(pt)
              for(rem_inv,_rv) in unposted:
                if rem_inv.get('bg_task_id') and isinstance(rem_inv.get('bg_cmd_meta'),dict):
                  pt_copy[str(rem_inv['bg_task_id'])]=rem_inv['bg_cmd_meta']
              st['pending_tasks']=pt_copy
            starts=[int(rem_inv['cursor_start']) for(rem_inv,_rv) in unposted if isinstance(rem_inv.get('cursor_start'),int)]
            if starts:
              rewound_off=min(int(st.get('offset',0) or 0),min(starts))
            else:
              rewound_off=int(plan['prev_offset'])
            st['offset']=rewound_off
            r_shas=plan.get('rewind_prefix_shas')
            rw_sha_v=str(r_shas[rewound_off]) if isinstance(r_shas,Mapping) and rewound_off in r_shas else _recompute_prefix_sha_for_rewind(payload,slot=slot,host=host,home=resolved_home,offset=rewound_off,deadline=deadline)
            st['cursor_prefix_sha256']=rw_sha_v
            rw_blks_v=_REWIND_BLOCKS_MEMO.get(rewound_off)
            b_sz_cur=max(4096,int(_PREFIX_BLOCK_BYTES))
            if rw_blks_v and _combine_block_shas(rw_blks_v)==rw_sha_v:
              st['cursor_block_shas']=list(rw_blks_v)
            elif 0<rewound_off<=b_sz_cur and len(rw_sha_v)==32 and(not rw_sha_v.startswith('partial:')):
              st['cursor_block_shas']=[rw_sha_v]
            else:
              st.pop('cursor_block_shas',None)
            def_keys:list[str]=[]
            for(rem_inv,_rv) in unposted:
              for kf_d in('call_key','extra_call_key'):
                ck_d=str(rem_inv.get(kf_d) or '')
                if ck_d:
                  _append_bounded_unique(def_keys,ck_d,512)
            if def_keys:
              st['deferred_call_keys']=def_keys
            else:
              st.pop('deferred_call_keys',None)
            kept_rc={k:v for(k,v) in list(retry_counts.items())[-256:] if k in unposted_keys and v>0}
            if kept_rc:
              st['post_retry_counts']=kept_rc
            else:
              st.pop('post_retry_counts',None)
          else:
            st.pop('deferred_call_keys',None)
            st.pop('post_retry_counts',None)
          st['logged_post_failures']=cur_logged[-MAX_LOGGED_POST_FAILURES:]
          st['updated_at']=time.time()
          return st
        try:
          for(idx,(inv,verdict)) in enumerate(to_post):
            rollback_from_idx=idx
            scope_keys=list(verdict.pop('_scope_keys',None) or[])
            (cur_ok,_cur_bts,cur_btag,cur_gen)=_slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=str(plan.get('raw_expected_sid') or ''),host=host)
            if not cur_ok or cur_btag!=plan['bind_tag'] or cur_gen!=plan['home_cache_gen']:
              stale_mid_delivery=True
              if emitted>0:
                failed_posts+=len(to_post)-idx
              break
            remaining=deadline-time.monotonic()
            if remaining<MIN_POST_TIMEOUT_S:
              budget_hit=True
              for(rem_inv,rem_verdict) in((overflow if idx==0 else[])+to_post[idx:]+tail_deferred):
                rem_verdict.pop('_scope_keys',None)
                ck=str(rem_inv.get('call_key') or '')
                if not ck or ck not in logged_failures:
                  if ck:
                    _append_bounded_unique(logged_failures,ck,MAX_LOGGED_POST_FAILURES)
                  b_verdict=dict(rem_verdict)
                  b_verdict['kind']='budget_deferred'
                  b_verdict['suppress_reason']='helper_budget_deferred_for_retry'
                  _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=b_verdict,now=rem_inv.get('ts'))
              failed_posts+=len(to_post)-idx
              break
            (cand_ledger,resolved_s)=_apply_ledger_transition(committed_ledger,emit_type=verdict['emit'],scope_keys=scope_keys,now=inv.get('ts'))
            verdict['resolved_after_s']=resolved_s
            body=build_outcome_body(agent_uuid=agent_uuid,client_session_id=client_session_id,host=host,verdict=verdict)
            post_idx_rollback:int|None=idx+1 if idx+1<len(to_post) else None
            _write_state(path,_build_cursor_state(post_idx_rollback,logged_failures))
            rollback_from_idx=post_idx_rollback
            try:
              if accepts_timeout:
                raw_res=deliver(server_url,operator_token,body,timeout=min(TOTAL_HELPER_BUDGET_S,remaining))
              else:
                raw_res=deliver(server_url,operator_token,body)
              if isinstance(raw_res,str):
                outcome_status=raw_res
              else:
                outcome_status='ok' if bool(raw_res) else 'retryable_failure'
            except _HelperBudgetTimeout:
              budget_hit=True
              outcome_status='uncertain_timeout'
            except Exception as exc:
              if _is_provable_pre_send_connect_error(exc):
                outcome_status='retryable_failure'
              else:
                outcome_status='uncertain_timeout'
            ck=str(inv.get('call_key') or '')
            inv_keys=[str(inv.get(kf_i) or '') for kf_i in('call_key','extra_call_key') if inv.get(kf_i)]
            if outcome_status=='ok':
              emitted+=1
              committed_ledger=cand_ledger
              ledger_dirty=True
              for k_ok in inv_keys:
                retry_counts.pop(k_ok,None)
                if k_ok in logged_failures:
                  logged_failures.remove(k_ok)
            elif outcome_status in('uncertain_timeout','uncertain_http_5xx'):
              for k_ut in inv_keys:
                retry_counts.pop(k_ut,None)
              t_verdict=dict(verdict)
              if outcome_status=='uncertain_http_5xx':
                t_verdict['kind']='post_http_5xx_uncertain'
                t_verdict['suppress_reason']='harness_outcome_http_5xx_not_retried'
              else:
                t_verdict['kind']='post_timeout_uncertain'
                t_verdict['suppress_reason']='harness_outcome_timeout_not_retried'
              _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=t_verdict,now=inv.get('ts'))
              failed_posts+=len(to_post)-idx
              break
            elif outcome_status=='permanent_failure':
              for k_pf in inv_keys:
                retry_counts.pop(k_pf,None)
              p_verdict=dict(verdict)
              p_verdict['kind']='post_rejected'
              p_verdict['suppress_reason']='harness_outcome_permanent_rejection'
              _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=p_verdict,now=inv.get('ts'))
              failed_posts+=1
            else:
              attempts=max([int(retry_counts.get(k_rt,0)) for k_rt in inv_keys],default=0)+1
              if inv_keys and attempts>=MAX_POST_RETRY_ATTEMPTS:
                for k_ex in inv_keys:
                  retry_counts.pop(k_ex,None)
                  if k_ex in logged_failures:
                    logged_failures.remove(k_ex)
                e_verdict=dict(verdict)
                e_verdict['kind']='post_retry_exhausted'
                e_verdict['suppress_reason']='harness_outcome_retry_limit_exceeded'
                _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=e_verdict,now=inv.get('ts'))
                failed_posts+=len(to_post)-idx
                break
              for k_rt in inv_keys:
                retry_counts[k_rt]=attempts
              rollback_from_idx=idx
              if not inv_keys or not any((k_lg in logged_failures for k_lg in inv_keys)):
                for k_lg in inv_keys:
                  _append_bounded_unique(logged_failures,k_lg,MAX_LOGGED_POST_FAILURES)
                f_verdict=dict(verdict)
                f_verdict['kind']='post_failed'
                f_verdict['suppress_reason']='harness_outcome_post_failed'
                _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=f_verdict,now=inv.get('ts'))
              failed_posts+=len(to_post)-idx
              break
        finally:
          keep_overflow_for_retry=bool(overflow and rollback_from_idx==0)
          for(_oi,ov_v) in overflow:
            ov_v.pop('_scope_keys',None)
          for(_ti,td_v) in tail_deferred:
            td_v.pop('_scope_keys',None)
          if rollback_from_idx is not None:
            for(_ri,rem_v) in to_post[rollback_from_idx:]:
              rem_v.pop('_scope_keys',None)
          commit_ok=(not stale_mid_delivery and _binding_unchanged()) or(emitted>0 and path.exists())
          if commit_ok and overflow and(not keep_overflow_for_retry):
            dropped=len(overflow)
            for(ov_inv,ov_verdict) in overflow:
              dropped_verdict=dict(ov_verdict)
              dropped_verdict['kind']='cap_dropped'
              dropped_verdict['suppress_reason']='exceeded_max_posts_per_stop'
              _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=dropped_verdict,now=ov_inv.get('ts'))
          if commit_ok:
            next_state=_build_cursor_state(rollback_from_idx,logged_failures,include_overflow=keep_overflow_for_retry)
            with _pause_itimer():
              _write_state(path,next_state)
              if rollback_from_idx is None and(not tail_deferred):
                _unlink_disabled_sidecar_if_complete(path,next_state,expected_marker_id=consumed_marker_id)
              if ledger_dirty and committed_ledger!=plan['initial_ledger']:
                _save_resolution_ledger(plan['ledger_path'],committed_ledger)
  except _HelperBudgetTimeout:
    return 'budget_exhausted'
  except TimeoutError:
    _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'lock_timeout_deferred','suppress_reason':'cursor_state_lock_timeout'})
    return 'ledger_error'
  except Exception:
    return 'ledger_error'
  if early_status is not None:
    _maybe_prune_cursors()
    return early_status
  if stale_mid_delivery and emitted==0:
    _maybe_prune_cursors()
    return 'skip_stale_binding'
  _maybe_prune_cursors()
  if emitted>0:
    if failed_posts>0 or budget_hit or stale_mid_delivery:
      return 'partial_failed'
    return 'sent_capped' if dropped>0 else 'sent'
  if budget_hit:
    return 'budget_exhausted'
  if failed_posts>0:
    return 'post_failed'
  if withheld>0:
    return 'withheld'
  return 'skip_nothing_new'

def _cli()->int:
  started=time.monotonic()
  parser=argparse.ArgumentParser(description='Emit verified test_passed / test_failed outcomes at Stop')
  parser.add_argument('--host',choices=('codex','agy'),required=True)
  parser.add_argument('--uuid',default='')
  parser.add_argument('--client-session-id',default='')
  parser.add_argument('--slot',default='')
  parser.add_argument('--server-url',default='http://localhost:8767')
  args=parser.parse_args()
  has_itimer=hasattr(signal,'ITIMER_REAL') and hasattr(signal,'SIGALRM')
  prev_handler=None
  if has_itimer:
    def _on_alarm(_signum:int,_frame:Any)->None:
      raise _HelperBudgetTimeout('test_outcomes wall-clock budget exceeded')
    prev_handler=signal.signal(signal.SIGALRM,_on_alarm)
    signal.setitimer(signal.ITIMER_REAL,TOTAL_HELPER_BUDGET_S)
  try:
    payload_text='' if sys.stdin.isatty() else sys.stdin.read()
    status=run(payload_text,agent_uuid=args.uuid.strip(),client_session_id=args.client_session_id.strip(),slot=args.slot.strip(),server_url=args.server_url,host=args.host,deadline=started+COOPERATIVE_DEADLINE_S)
  except _HelperBudgetTimeout:
    status='budget_exhausted'
  finally:
    _disarm_itimer()
    if has_itimer and prev_handler is not None:
      signal.signal(signal.SIGALRM,prev_handler)
  print(status)
  return 0
if __name__=='__main__':
  raise SystemExit(_cli())
