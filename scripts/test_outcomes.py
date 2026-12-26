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
try:
    import fcntl
except ImportError:
    fcntl=None
import hashlib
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
from governance_call_inject import CODEX_REWRITE_SUFFIXES,PROOF_FIELDS
from governance_tool_name import CODEX_GOVERNANCE_SERVER_ALIASES
from stop_hook_event import _AGY_GOVERNANCE_SERVERS,_AGY_ONBOARD_TOOLS,_AGY_TRANSCRIPT_TAIL_BYTES,_UUID_RE,_agy_current_turn_slice_detailed,_agy_driver_onboard_call_meta,_agy_extract_planner_gov_tool_suffix,_agy_governance_call_sent_csid,_agy_transcript_candidates,_coerce_bool_arg,_compute_agy_turn_fp_from_lines,_dir_is_safe_owned,_extract_agy_generic_dead_binding_objs,_extract_dead_binding_transport_objs,_extract_onboard_response_from_generic,_extract_onboard_response_from_generic_detailed,_extract_top_level_json_dicts,_filter_dead_binding_candidate_objs,_has_conflicting_agy_slot_ids,_is_agy_stop_hook_block,_match_agy_pretool_injected_csid,_open_regular_transcript_fd,_parse_onboard_json_lines,_parse_onboard_json_lines_detailed,_read_agy_full_spilled_text,_extract_agy_step_timestamp_iso,_unwrap_agy_arg_string,_unwrap_agy_system_message_strict,_unwrap_json_text_blocks,load_agy_pretool_injections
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
    c=os.environ.get('UNITARES_ANALYSIS_DIR')
    if c:
        return Path(c).expanduser().resolve()
    return home/'.unitares'/'analysis'

def cursor_path(home:Path,slot:str,host:str)->Path:
    c=os.environ.get('UNITARES_TEST_OUTCOMES_DIR')
    root=Path(c).expanduser().resolve() if c else home/'.unitares'/CURSOR_DIRNAME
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
    rh=(home or Path.home()).expanduser()
    try:
        dot_codex=rh.resolve()/'.codex'
        if not os.path.islink(dot_codex) or os.lstat(dot_codex).st_uid==uid:
            _append_resolved_subroots(dot_codex.resolve())
    except OSError:
        pass
    rch=(os.environ.get('CODEX_HOME') or '').strip()
    if rch:
        try:
            rep=Path(rch).expanduser()
            if not os.path.islink(rep) or os.lstat(rep).st_uid==uid:
                _append_resolved_subroots(rep.resolve())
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
    mr:Path|None=None
    for cand_root in _trusted_codex_session_roots(home):
        if cand_root in real_tp.parents:
            mr=cand_root
            break
    if mr is None:
        return None
    cur_dir=real_tp.parent
    while True:
        if not _dir_is_safe_owned(cur_dir):
            return None
        if cur_dir==mr:
            break
        if cur_dir.parent==cur_dir:
            return None
        cur_dir=cur_dir.parent
    if not _dir_is_safe_owned(mr.parent):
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
    ho=content.partition('\n\nCommand output:\n')[0]
    pm=_AGY_STEP_META_PREFIX_RE.match(ho)
    if pm is None:
        return None
    match=pattern.search(pm.group(0))
    if match:
        return _parse_entry_timestamp(match.group(1).rstrip('.,;)'))
    return None

def _extract_agy_step_start_and_end_ts(entry:Mapping[str,Any],content:str)->tuple[float|None,float|None]:
    ct1=_parse_entry_timestamp(entry.get('created_at')) or _extract_agy_header_pattern_timestamp(content,_AGY_CREATED_AT_RE)
    ct=_parse_entry_timestamp(entry.get('completed_at') or entry.get('timestamp')) or _extract_agy_header_pattern_timestamp(content,_AGY_COMPLETED_AT_RE)
    end_ts=ct if ct is not None else ct1
    return(ct1,end_ts)

def _extract_agy_sysmsg_timestamp(content:str)->float|None:
    if not content:
        return None
    inner=_unwrap_agy_system_message_strict(content)
    if inner is None:
        return None
    stripped=inner.lstrip()
    if not stripped.startswith('[Message]'):
        return None
    fl=stripped.split('\n',1)[0][:256]
    match=_AGY_MSG_TS_RE.match(fl)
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
    ch=str(data.get('host_session_id') or '').strip()
    if ch:
        if expected_raw_session_id and ch!=expected_raw_session_id:
            return(False,None,'',cache_gen)
    elif expected_raw_session_id:
        if data_slot!=expected_raw_session_id:
            return(False,None,'',cache_gen)
        if host=='agy' and('_' in data_slot or len(data_slot)>=64):
            return(False,None,'',cache_gen)
    if str(data.get('uuid') or '')!=agent_uuid or str(data.get('client_session_id') or '')!=client_session_id:
        return(False,None,'',cache_gen)
    rba=data.get('bound_at')
    bind_tag=str(rba).strip() if isinstance(rba,(str,int,float)) and(not isinstance(rba,bool)) else ''
    if 'bound_at' in data and rba not in(None,''):
        pb=_parse_entry_timestamp(rba)
        if pb is None:
            return(False,None,'',cache_gen)
        return(True,pb,bind_tag,cache_gen)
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

def _parse_token_from_env_text_detailed(text:str,*,allow_bare:bool=False)->tuple[str,bool]:
    for line in text.splitlines():
        stripped=line.strip()
        if not stripped or stripped.startswith('#'):
            continue
        match=_TOKEN_LINE_RE.match(line)
        if match:
            val=match.group(1).strip()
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
    """Resolve UNITARES_OPERATOR_TOKEN fail-closed without cross-source fallback."""
    if 'UNITARES_OPERATOR_TOKEN' in os.environ:
        return(os.environ.get('UNITARES_OPERATOR_TOKEN') or '').strip()
    if 'UNITARES_OPERATOR_TOKEN_FILE' in os.environ:
        tf=(os.environ.get('UNITARES_OPERATOR_TOKEN_FILE') or '').strip()
        if not tf:
            return ''
        text=_read_private_file_text(Path(tf).expanduser())
        return _parse_token_from_env_text(text,allow_bare=True)
    if 'UNITARES_SECRETS_ENV' in os.environ:
        se=(os.environ.get('UNITARES_SECRETS_ENV') or '').strip()
        if not se:
            return ''
        text=_read_private_file_text(Path(se).expanduser())
        return _parse_token_from_env_text(text,allow_bare=False)
    if 'UNITARES_SECRETS_FILE' in os.environ:
        sf=(os.environ.get('UNITARES_SECRETS_FILE') or '').strip()
        if not sf:
            return ''
        text=_read_private_file_text(Path(sf).expanduser())
        return _parse_token_from_env_text(text,allow_bare=False)
    rh=home or Path.home()
    xrr=(os.environ.get('XDG_CONFIG_HOME') or '').strip()
    dc=rh/'.config'
    xdg_root=Path(xrr).expanduser() if xrr else dc
    cp:list[Path]=[]
    for p_cand in(xdg_root/'unitares'/'secrets.env',xdg_root/'cirwel'/'secrets.env',dc/'unitares'/'secrets.env',dc/'cirwel'/'secrets.env',rh/'.unitares'/'secrets.env'):
        if p_cand not in cp:
            cp.append(p_cand)
    for candidate in cp:
        text=_read_private_file_text(candidate)
        if not text:
            continue
        (parsed,mk)=_parse_token_from_env_text_detailed(text,allow_bare=False)
        if mk or parsed:
            return parsed
    return ''

def _extract_py_paths_linear(text:str)->list[str]:
    bounded=text[:MAX_COMMAND_SCAN_CHARS]
    found:list[str]=[]
    for raw_tok in _PY_TOKEN_SPLIT_RE.split(bounded):
        tok=raw_tok.strip('.')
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
            pb=line[:idx]
            if pb.count('((')>pb.count('))'):
                idx+=2
                continue
            match=_HEREDOC_DELIM_RE.match(line[idx:])
            if match:
                if found is None:
                    is_dash=bool(match.group(1))
                    q_delim=match.group(3) or match.group(4)
                    dq=q_delim is not None
                    delimiter=q_delim if q_delim is not None else match.group(5) or ''
                    found=(idx,delimiter,is_dash,dq)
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
        (found,in_single,in_double,mh)=_scan_line_for_unquoted_heredoc(line,in_single=in_single,in_double=in_double)
        if mh:
            oversized=True
        if found is not None:
            if in_single or in_double:
                oversized=True
            (h_start,delimiter,is_dash,dq)=found
            prefix=line[:h_start]
            body:list[str]=[]
            bc=0
            idx+=1
            closed=False
            while idx<len(lines):
                cand_line=lines[idx].rstrip('\r')
                ec=cand_line.lstrip('\t')==delimiter if is_dash else cand_line==delimiter
                if ec:
                    closed=True
                    break
                if cand_line.strip()==delimiter:
                    oversized=True
                if not dq and('$(' in cand_line or '`' in cand_line):
                    oversized=True
                if bc<MAX_COMMAND_SCAN_CHARS:
                    chunk=lines[idx][:MAX_COMMAND_SCAN_CHARS-bc]
                    body.append(chunk)
                    bc+=len(chunk)+1
                else:
                    oversized=True
                idx+=1
            if not closed:
                oversized=True
            bodies.append((prefix,'\n'.join(body)))
        idx+=1
    if in_single or in_double:
        oversized=True
    jk='\n'.join(kept)
    if len(jk)>MAX_COMMAND_SCAN_CHARS:
        oversized=True
    return(jk[:MAX_COMMAND_SCAN_CHARS],bodies,oversized)

def _split_shell_clauses_with_redirects(text:str)->tuple[list[list[str]],set[str],list[str],bool,bool]:
    clauses:list[list[str]]=[]
    operators:set[str]=set()
    pending_seq_ops:set[str]=set()
    or1:list[str]=[]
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
        nonlocal current_clause,clause_had_redirect
        flush_token()
        if current_clause or clause_had_redirect:
            if clauses and pending_seq_ops:
                operators.update(pending_seq_ops)
            pending_seq_ops.clear()
            clauses.append(current_clause if current_clause else['__redir_only__'])
            current_clause=[]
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
            ps=''.join(buf)
            hap=not token_had_quote and ps=='&' and(ch=='>')
            ifo=not token_had_quote and(not token_started or ps.isdigit() or hap)
            if ifo:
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
            (tw,idx)=read_redirect_word(idx)
            is_dup_fd=op_str=='>&' and(tw=='-' or tw.isdigit())
            if(op_str in {'>','>>','>|','<>'} or hap or(op_str=='>&' and(not is_dup_fd))) and tw:
                or1.append(tw)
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
    return(clauses,operators,or1,has_cmd_subst,has_var_expansion)

def _split_shell_clauses(text:str)->tuple[list[list[str]],set[str]]:
    (clauses,operators,_redirs,_cs,_ve)=_split_shell_clauses_with_redirects(text)
    return(clauses,operators)

def _looks_like_test_path(path:str)->bool:
    cleaned=path.strip().strip('\'"')
    if not cleaned.endswith('.py') or cleaned.startswith('/dev/'):
        return False
    base=cleaned.rsplit('/',1)[-1].lower()
    return base.startswith('test_') or base.endswith('_test.py') or base=='conftest.py' or('/tests/' in cleaned) or cleaned.startswith('tests/')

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
        (ini_k,hie,ini_v)=cleaned.partition('=')
        if not hie:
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

def _parse_runner_args_detailed(raw_args:list[str],*,effective_cwd:str|None=None,require_cwd_for_scope:bool=False,env_selectors:list[str]|None=None,scope_ambiguous:bool=False,runner_context:str='',is_test_cache:bool=False,_addopts_depth:int=0)->tuple[list[str],list[str],bool,bool,set[str]]:
    args=list(raw_args)
    targets:list[str]=[]
    target_scopes:list[tuple[str,str]]=[]
    dir_args:list[str]=[]
    epd:list[str]=[]
    nes:list[str]=sorted(env_selectors or[])
    bs:set[str]=set()
    ovs:list[str]=[]
    op:set[str]=set()
    hne=False
    huf=any((t.startswith('@') for t in args))
    cwd1=False
    add2=False
    idx=0
    n=len(args)
    while idx<n:
        tok=args[idx]
        if not add2 and tok=='--':
            if is_test_cache and(not cwd1):
                cwd1=True
            else:
                add2=True
            idx+=1
            continue
        if not add2 and tok.startswith('-'):
            (flag_name,has_eq,eq_val)=tok.partition('=')
            if flag_name in _NON_EXECUTING_PYTEST_FLAGS:
                hne=True
            if has_eq:
                if '$' in flag_name or('$' in eq_val and(flag_name in _PYTEST_OUTPUT_PATH_FLAGS or flag_name in {'-p','--import-mode','-o','--override-ini'})):
                    huf=True
                if flag_name in {'-c','--rootdir','--confcutdir','--cov-config'} and _arg_resolves_to_untrusted_tmp(eq_val,effective_cwd):
                    huf=True
                if flag_name in('-o','--override-ini'):
                    if '=' not in eq_val:
                        huf=True
                    else:
                        (ao_k,_,ao_v)=eq_val.strip().strip('\'"').partition('=')
                        ao_kl=ao_k.strip().lower()
                        if ao_kl=='addopts':
                            (ao_ne,ao_bad)=_inspect_pytest_addopts(ao_v,effective_cwd=effective_cwd,_depth=_addopts_depth+1)
                            hne=hne or ao_ne
                            huf=huf or ao_bad
                        elif ao_kl=='testpaths' and any((_arg_resolves_to_untrusted_tmp(tp,effective_cwd) for tp in re.split('[\\s,]+',ao_v) if tp)):
                            huf=True
                if flag_name in _PYTEST_OUTPUT_PATH_FLAGS:
                    dest=_extract_pytest_output_dest(flag_name,eq_val)
                    if dest:
                        op.add(dest)
                if flag_name in _SELECTION_VALUE_FLAGS:
                    norm_flag='-n' if flag_name=='--numprocesses' else flag_name
                    ovs.append(f'{norm_flag}={eq_val}')
                elif flag_name in _PYTEST_BOOL_FLAGS or flag_name in _NON_EXECUTING_PYTEST_FLAGS:
                    huf=True
                elif flag_name not in _KNOWN_VALUE_PYTEST_FLAGS:
                    huf=True
                idx+=1
                continue
            if '$' in tok:
                huf=True
                idx+=1
                continue
            if tok in _NON_EXECUTING_PYTEST_FLAGS:
                hne=True
                idx+=1
                continue
            if tok in _PYTEST_BOOL_FLAGS:
                if tok in _SELECTION_BOOL_FLAGS:
                    bs.add('-x' if tok=='--exitfirst' else tok)
                idx+=1
                continue
            if _SHORT_BOOL_CLUSTER_RE.match(tok):
                if 'x' in tok[1:]:
                    bs.add('-x')
                idx+=1
                continue
            if _SHORT_REPORT_CLUSTER_RE.match(tok):
                idx+=1
                continue
            if _SHORT_XDIST_CLUSTER_RE.match(tok):
                ovs.append(f'-n={tok[2:]}')
                idx+=1
                continue
            if tok.startswith('-W') and len(tok)>2:
                ovs.append(f'-W={tok[2:]}')
                idx+=1
                continue
            if tok.startswith('-p') and len(tok)>2:
                ovs.append(f'-p={tok[2:]}')
                idx+=1
                continue
            if tok in _KNOWN_VALUE_PYTEST_FLAGS:
                if idx+1<n and(not args[idx+1].startswith('-')):
                    val=args[idx+1]
                    if '$' in val and(tok in _PYTEST_OUTPUT_PATH_FLAGS or tok in {'-p','--import-mode','-o','--override-ini'}):
                        huf=True
                    if tok in {'-c','--rootdir','--confcutdir','--cov-config'} and _arg_resolves_to_untrusted_tmp(val,effective_cwd):
                        huf=True
                    if tok in('-o','--override-ini'):
                        if '=' not in val:
                            huf=True
                        else:
                            (ao_k2,_,ao_v2)=val.strip().strip('\'"').partition('=')
                            ao_kl2=ao_k2.strip().lower()
                            if ao_kl2=='addopts':
                                (ao_ne2,ao_bad2)=_inspect_pytest_addopts(ao_v2,effective_cwd=effective_cwd,_depth=_addopts_depth+1)
                                hne=hne or ao_ne2
                                huf=huf or ao_bad2
                            elif ao_kl2=='testpaths' and any((_arg_resolves_to_untrusted_tmp(tp,effective_cwd) for tp in re.split('[\\s,]+',ao_v2) if tp)):
                                huf=True
                    if tok in _PYTEST_OUTPUT_PATH_FLAGS:
                        dest=_extract_pytest_output_dest(tok,val)
                        if dest:
                            op.add(dest)
                    if tok in _SELECTION_VALUE_FLAGS:
                        norm_tok='-n' if tok=='--numprocesses' else tok
                        ovs.append(f'{norm_tok}={val}')
                    idx+=2
                    continue
                if tok!='--cov':
                    huf=True
                idx+=1
                continue
            huf=True
            idx+=1
            continue
        if tok.startswith('-') or '$' in tok or _arg_resolves_to_untrusted_tmp(tok,effective_cwd):
            huf=True
            idx+=1
            continue
        match=_CLEAN_TARGET_RE.match(tok)
        mt=False
        if match:
            target=match.group(1)
            ps=match.group(2) or ''
            file_part=target.split('::',1)[0]
            if len(target)<=200 and '..' not in Path(file_part).parts and _looks_like_test_path(file_part):
                dt3=_relativize_display_target(target,effective_cwd)
                if dt3 is not None:
                    targets.append(dt3)
                nst=os.path.normpath(file_part)+('::'+target.split('::',1)[1] if '::' in target else '') if target.startswith('/') else target
                target_scopes.append((nst,ps))
                mt=True
        if not mt:
            if _SAFE_DIR_ARG_RE.match(tok) and(not tok.endswith('.py')) and('..' not in Path(tok).parts):
                dir_args.append(os.path.normpath(tok))
            else:
                epd.append(hashlib.sha256(tok.encode('utf-8')).hexdigest()[:16])
        idx+=1
    if huf:
        return([],[],hne,True,op)
    dt=sorted(set(targets))[:32]
    if scope_ambiguous or(require_cwd_for_scope and(not effective_cwd)):
        return(dt,[],hne,False,op)
    cwd_tag=os.path.normpath(effective_cwd) if effective_cwd else '<default_cwd>'
    nt=[f'{t}{p}' for(t,p) in sorted(set(target_scopes))]
    norm_dirs=sorted(set(dir_args))
    cm=json.dumps({'bool_selectors':sorted(bs),'cli_selectors':ovs,'cwd':cwd_tag,'dirs':norm_dirs,'env_selectors':nes,'extra_pos':sorted(set(epd)),'runner_ctx':runner_context or 'pytest','targets':nt},sort_keys=True,separators=(',',':'))
    ck=f"scope:{hashlib.sha256(cm.encode('utf-8')).hexdigest()[:24]}"
    return(dt,[ck],hne,False,op)

def _parse_runner_args(raw_args:list[str],*,effective_cwd:str|None=None,require_cwd_for_scope:bool=False,env_selectors:list[str]|None=None,scope_ambiguous:bool=False)->tuple[list[str],list[str],bool]:
    (tgs,sks,non_exec,_unknown,_op)=_parse_runner_args_detailed(raw_args,effective_cwd=effective_cwd,require_cwd_for_scope=require_cwd_for_scope,env_selectors=env_selectors,scope_ambiguous=scope_ambiguous)
    return(tgs,sks,non_exec)

def _inspect_pytest_addopts(raw_addopts:str|None,*,effective_cwd:str|None=None,_depth:int=0)->tuple[bool,bool]:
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
    (_tgs,_sks,non_exec,uf,out_paths)=_parse_runner_args_detailed(clauses[0],effective_cwd=effective_cwd,_addopts_depth=_depth)
    return(non_exec,bool(uf or out_paths))

def _parse_python_interpreter_invocation(tokens:list[str],pos:int,*,py_trusted:bool,untrusted_env:bool,eff_cwd:str|None,eff_req_cwd:bool,env_selectors:list[str],scope_ambiguous:bool)->tuple[set[str],str|None,int,list[str],list[str],bool,bool,set[str]]:
    phn=_normalize_runner_context(tokens[pos],eff_cwd)
    pco:list[str]=[]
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
                pco.append(tok)
                idx+=1
                continue
            if tok=='--check-hash-based-pycs':
                if idx+1>=n:
                    return({'other'},None,0,[],[],False,untrusted_env,set())
                pco.append(f'{tok}={tokens[idx + 1]}')
                idx+=2
                continue
            return({'other'},None,0,[],[],False,untrusted_env,set())
        cluster=tok[1:]
        c_pos=0
        ai=1
        while c_pos<len(cluster):
            ch=cluster[c_pos]
            if ch in 'bBdEiIOqsSuv':
                pco.append(f'-{ch}')
                c_pos+=1
                continue
            if ch in 'Vh?':
                return({'other'},None,0,[],[],False,untrusted_env,set())
            if ch in 'WX':
                rit=cluster[c_pos+1:]
                if not rit:
                    if idx+1>=n:
                        return({'other'},None,0,[],[],False,untrusted_env,set())
                    pco.append(f'-{ch}={tokens[idx + 1]}')
                    ai=2
                else:
                    pco.append(f'-{ch}={rit}')
                break
            if ch=='c':
                rit=cluster[c_pos+1:]
                if rit:
                    code=rit
                elif idx+1<n:
                    code=tokens[idx+1]
                else:
                    code=''
                wp=set(_extract_py_paths_linear(code)) if _WRITE_CALL.search(code) else set()
                return({'other'},None,0,[],[],False,untrusted_env,wp)
            if ch=='m':
                rit=cluster[c_pos+1:]
                if rit:
                    mod_name=rit
                    pa=tokens[idx+1:]
                elif idx+1<n:
                    mod_name=tokens[idx+1]
                    pa=tokens[idx+2:]
                else:
                    return({'other'},None,0,[],[],False,untrusted_env,set())
                if mod_name not in {'pytest','py.test'}:
                    return({'other'},None,0,[],[],False,untrusted_env,set())
                if not py_trusted or not eff_cwd or _is_untrusted_tmp_dir(eff_cwd):
                    return({'test'},mod_name,1,[],[],False,True,set())
                prc=f"py:{phn}:{' '.join(pco)}:{mod_name}"
                (tgs,sks,non_exec,unk_flag,out_paths)=_parse_runner_args_detailed(pa,effective_cwd=eff_cwd,require_cwd_for_scope=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=scope_ambiguous,runner_context=prc)
                is_bad=bool(untrusted_env or unk_flag)
                return({'test'},mod_name,1,[] if unk_flag else tgs,[] if is_bad else sks,non_exec,is_bad,out_paths)
            return({'other'},None,0,[],[],False,untrusted_env,set())
        idx+=ai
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

def _inspect_clause(tokens:list[str],*,depth:int=0,is_argv:bool=False,working_cwd:str|None=None,cwd_unknown:bool=False,require_cwd_for_scope:bool=False,persisted_env:Mapping[str,str]|None=None,env_ambiguous:bool=False,unconditional_seq:bool=False)->tuple[set[str],str|None,int,list[str],list[str],bool,bool,set[str],str|None,bool,dict[str,str],bool]:
    pos=0
    n=len(tokens)
    untrusted_env=False
    base_env=dict(persisted_env or {})
    ce=dict(base_env)
    cea=env_ambiguous
    while not is_argv and pos<n:
        env_match=_ENV_ASSIGN_TOKEN_RE.match(tokens[pos])
        if not env_match:
            break
        (k_name,k_plus,k_val)=(env_match.group(1),env_match.group(2),env_match.group(3))
        if _is_untrusted_env_key(k_name):
            untrusted_env=True
        elif k_plus=='+':
            if k_name in ce:
                ce[k_name]=ce[k_name]+k_val
            else:
                ce[k_name]=k_val
                cea=True
                if k_name=='PYTEST_ADDOPTS':
                    untrusted_env=True
        else:
            ce[k_name]=k_val
        pos+=1
    if pos>=n:
        return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,ce,cea)
    sew=False
    while pos<n:
        w_head=tokens[pos]
        base=w_head.rsplit('/',1)[-1]
        if base in {'command','builtin'}:
            if '/' in w_head or base=='command':
                sew=True
            if '/' in w_head:
                untrusted_env=True
            pos+=1
            continue
        if base in {'time','nohup'}:
            sew=True
            if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
                untrusted_env=True
            pos+=1
            continue
        if base=='env':
            sew=True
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
                        ce.pop(u_var,None)
                    pos+=2
                else:
                    env_match=_ENV_ASSIGN_TOKEN_RE.match(tok)
                    if env_match:
                        (k_name,k_plus,k_val)=(env_match.group(1),env_match.group(2),env_match.group(3))
                        if _is_untrusted_env_key(k_name):
                            untrusted_env=True
                        elif k_plus=='+':
                            if k_name in ce:
                                ce[k_name]=ce[k_name]+k_val
                            else:
                                ce[k_name]=k_val
                                cea=True
                                if k_name=='PYTEST_ADDOPTS':
                                    untrusted_env=True
                        else:
                            ce[k_name]=k_val
                        pos+=1
                    else:
                        break
            continue
        if base=='nice':
            sew=True
            if not _runner_path_is_trusted(w_head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
                untrusted_env=True
            pos+=1
            if pos+1<n and tokens[pos]=='-n':
                pos+=2
            continue
        if base=='timeout':
            sew=True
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
            sew=True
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
    isb='/' not in head and(not sew)
    if base=='cd':
        if not isb:
            return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        anf=[a for a in rest if not a.startswith('-')]
        if not unconditional_seq and len(rest)==1 and(len(anf)==1) and(rest[0]!='-') and(not rest[0].startswith('~')) and(not any((ch in rest[0] for ch in '$`*?[\n\r'))):
            dest=rest[0]
            if dest.startswith('/'):
                next_cwd:str|None=os.path.normpath(dest)
                nu=False
            elif working_cwd and(not cwd_unknown):
                next_cwd=os.path.normpath(os.path.join(working_cwd,dest))
                nu=False
            else:
                next_cwd=None
                nu=True
        else:
            next_cwd=None
            nu=True
        return({'setup'},None,0,[],[],False,untrusted_env,set(),next_cwd,nu,base_env,env_ambiguous)
    if base in {'pushd','popd'}:
        if not isb:
            return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        return({'setup'},None,0,[],[],False,untrusted_env,set(),None,True,base_env,env_ambiguous)
    if base in {'export','unset'}:
        if not isb:
            return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        next_env=dict(base_env)
        nea=env_ambiguous
        for arg in rest:
            if arg.startswith('-'):
                continue
            (var_raw,has_eq,var_val)=arg.partition('=')
            is_append=has_eq and var_raw.endswith('+')
            var_name=var_raw[:-1] if is_append else var_raw
            if not re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',var_name):
                untrusted_env=True
                nea=True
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
                        nea=True
                        if var_name=='PYTEST_ADDOPTS':
                            untrusted_env=True
                else:
                    next_env[var_name]=var_val
            else:
                nea=True
        return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,next_env,nea)
    if base in {'set','source','.','ulimit','umask'}:
        if not isb:
            return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        if base in {'source','.'}:
            untrusted_env=True
        elif base=='set' and(not _is_safe_shell_set_args(rest)):
            untrusted_env=True
        return({'setup'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    eff_cwd=None if cwd_unknown else working_cwd
    eff_req_cwd=require_cwd_for_scope or cwd_unknown
    env_selectors=_build_env_selectors(ce)
    (ane,aa)=_inspect_pytest_addopts(ce.get('PYTEST_ADDOPTS'),effective_cwd=eff_cwd)
    if aa:
        untrusted_env=True
    if base in {'pytest','py.test','test-cache.sh'}:
        if not _runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown):
            return({'test'},base,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        (tgs,sks,non_exec,unk_flag,out_paths)=_parse_runner_args_detailed(rest,effective_cwd=eff_cwd,require_cwd_for_scope=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=cea,runner_context=_normalize_runner_context(head,eff_cwd),is_test_cache=base=='test-cache.sh')
        is_bad=bool(untrusted_env or unk_flag)
        return({'test'},base,1,[] if unk_flag else tgs,[] if is_bad else sks,bool(non_exec or ane),is_bad,out_paths,working_cwd,cwd_unknown,base_env,env_ambiguous)
    if base in {'sh','bash','zsh','dash','ksh'}:
        st1=_runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown)
        if len(rest)>=2 and rest[0] in {'-c','-lc'} and(depth<2):
            if not st1 or len(rest[1])>MAX_COMMAND_SCAN_CHARS:
                return({'test'},None,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
            (ss,sh,so)=_strip_heredocs(rest[1])
            (sc,sub_ops,sr3,scs,sve)=_split_shell_clauses_with_redirects(ss)
            kinds:set[str]=set()
            runner:str|None=None
            t_count=0
            targets:list[str]=[]
            scopes:list[str]=[]
            non_exec=False
            ia=so or untrusted_env or scs or bool(sub_ops&{'|','||','&','('})
            written:set[str]=set(sr3)
            for(sub_p,sub_b) in sh:
                (_,_,spr,_spcs,_spve)=_split_shell_clauses_with_redirects(sub_p)
                written.update(spr)
                if _WRITE_CALL.search(sub_b):
                    written.update(_extract_py_paths_linear(sub_b))
            sub_cwd=working_cwd
            su=cwd_unknown
            sub_env=dict(ce)
            sea=cea or sve
            su2=bool(sub_ops&{';','\n'})
            sst=False
            sca=False
            for sub in sc:
                (sk,sr,stc,st,ssc,sne,sia,sw,sub_cwd,su,sub_env,sea)=_inspect_clause(sub,depth=depth+1,working_cwd=sub_cwd,cwd_unknown=su,require_cwd_for_scope=require_cwd_for_scope,persisted_env=sub_env,env_ambiguous=sea,unconditional_seq=su2)
                if sst and sk:
                    sca=True
                if 'test' in sk:
                    sst=True
                kinds.update(sk)
                t_count+=stc
                if runner is None and sr is not None:
                    runner=sr
                targets.extend(st)
                scopes.extend(ssc)
                non_exec=non_exec or sne
                ia=ia or sia
                written.update(sw)
            hus=any((any((ch in p for ch in('$','`','*','?','['))) for p in written))
            ia=bool(ia or hus or t_count>1 or sca)
            return(kinds or {'setup'},runner,t_count,targets,[] if ia else scopes,non_exec,ia,written,working_cwd,cwd_unknown,base_env,env_ambiguous)
        ssf={'--','-e','-u','-x','-eu','-eux'}
        bsf=False
        for(idx,arg) in enumerate(rest):
            if arg=='--':
                idx+=1
                if idx<len(rest):
                    arg=rest[idx]
                else:
                    break
            elif arg.startswith('-'):
                if arg not in ssf:
                    bsf=True
                    break
                continue
            if arg.rsplit('/',1)[-1]=='test-cache.sh':
                if bsf or not st1 or(not _runner_path_is_trusted(arg,'test-cache.sh',effective_cwd=working_cwd,cwd_unknown=cwd_unknown)):
                    return({'test'},'test-cache.sh',1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
                sh_ctx=f'sh:{_normalize_runner_context(head, eff_cwd)}:{_normalize_runner_context(arg, eff_cwd)}'
                (tgs,sks,non_exec,unk_flag,out_paths)=_parse_runner_args_detailed(rest[idx+1:],effective_cwd=eff_cwd,require_cwd_for_scope=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=cea,runner_context=sh_ctx,is_test_cache=True)
                is_bad=bool(untrusted_env or unk_flag)
                return({'test'},'test-cache.sh',1,[] if unk_flag else tgs,[] if is_bad else sks,bool(non_exec or ane),is_bad,out_paths,working_cwd,cwd_unknown,base_env,env_ambiguous)
            break
        if bsf and any((tok.rsplit('/',1)[-1]=='test-cache.sh' for tok in rest)):
            return({'test'},'test-cache.sh',1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
        return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    if _PYTHON_BIN_RE.match(base):
        py_trusted=_runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown)
        (pk,pr,ptc,ptg,psk,pne,pia,pwr)=_parse_python_interpreter_invocation(tokens,pos,py_trusted=py_trusted,untrusted_env=untrusted_env,eff_cwd=eff_cwd,eff_req_cwd=eff_req_cwd,env_selectors=env_selectors,scope_ambiguous=cea)
        return(pk,pr,ptc,ptg,[] if pia else psk,bool(pne or(ane and 'test' in pk)),pia,pwr,working_cwd,cwd_unknown,base_env,env_ambiguous)
    if base in {'uv','poetry','pipenv','pdm','hatch'}:
        pt=_runner_path_is_trusted(head,base,effective_cwd=working_cwd,cwd_unknown=cwd_unknown)
        if rest and rest[0]=='run' and(depth<2):
            if not pt:
                return({'test'},None,1,[],[],False,True,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
            pkg_env=dict(ce)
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
                (sk,sr,stc,st,ssc,sne,sia,sw,ncwd,nunk,_nadd,_namb)=_inspect_clause(rest[idx:],depth=depth+1,is_argv=is_argv,working_cwd=working_cwd,cwd_unknown=cwd_unknown,require_cwd_for_scope=require_cwd_for_scope,persisted_env=pkg_env,env_ambiguous=cea)
                return(sk,sr,stc,st,ssc,sne,untrusted_env or sia,sw,ncwd,nunk,base_env,env_ambiguous)
        return({'other'},None,0,[],[],False,untrusted_env,set(),working_cwd,cwd_unknown,base_env,env_ambiguous)
    iw:set[str]=set()
    if base=='tee':
        for arg in rest:
            if not arg.startswith('-'):
                iw.update(_extract_py_paths_linear(arg))
    elif base in {'cp','mv','install'}:
        non_opts=[arg for arg in rest if not arg.startswith('-')]
        if len(non_opts)>=2:
            iw.update(_extract_py_paths_linear(non_opts[-1]))
    elif base=='sed' and any((arg=='-i' or arg.startswith('-i') for arg in rest)):
        for arg in rest:
            if not arg.startswith('-'):
                iw.update(_extract_py_paths_linear(arg))
    return({'other'},None,0,[],[],False,untrusted_env,iw,working_cwd,cwd_unknown,base_env,env_ambiguous)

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
    qp:list[str]=[]
    idx=0
    n=len(argv)
    while idx<n:
        part=str(argv[idx])
        base=part.rsplit('/',1)[-1]
        if base in {'sh','bash','zsh','dash','ksh'} and idx+2<n and(str(argv[idx+1]) in {'-c','-lc'}):
            (ss,_,_)=_strip_heredocs(str(argv[idx+2]))
            if _command_has_induced_marker(ss):
                return True
            idx+=3
            continue
        qp.append(shlex.quote(part))
        idx+=1
    return bool(qp) and _command_has_induced_marker(' '.join(qp))

def extract_command_metadata(raw_command:str|list[str],*,cwd:str|None=None,cwd_unknown:bool=False,require_cwd_for_scope:bool=False)->dict[str,Any]:
    """Reduce a shell string or argv list in memory to secret-free metadata."""
    (pc,pcb)=_normalize_host_cwd(cwd)
    norm_cwd=None if cwd_unknown or pcb else pc
    icu=bool(cwd_unknown or pcb)
    if isinstance(raw_command,list):
        ao=sum((len(str(part)) for part in raw_command))>MAX_COMMAND_SCAN_CHARS
        if len(raw_command)>=3 and raw_command[1] in {'-c','-lc'} and(raw_command[0].rsplit('/',1)[-1] in {'sh','bash','zsh','dash','ksh'}):
            sh_base=raw_command[0].rsplit('/',1)[-1]
            if not _runner_path_is_trusted(raw_command[0],sh_base,effective_cwd=norm_cwd,cwd_unknown=icu):
                return {'has_test_cmd':True,'test_clause_count':1,'has_other_cmd':False,'ambiguous_shell':True,'non_executing_flag':False,'pytest_only_in_heredoc':False,'runner':None,'targets':[],'scope_keys':[],'wrote_test':False,'tree_modified':False,'induced':False}
            return extract_command_metadata(raw_command[2],cwd=norm_cwd,cwd_unknown=icu,require_cwd_for_scope=require_cwd_for_scope)
        (ck,cr,ctc,ct,csc,cne,cia,cw,_wc,_cu,_ad,_aa)=_inspect_clause(raw_command,is_argv=True,working_cwd=norm_cwd,cwd_unknown=icu,require_cwd_for_scope=require_cwd_for_scope)
        hua=any((any((ch in p for ch in('$','`','*','?','['))) for p in cw))
        written={p for p in cw if _is_real_tree_write_target(p)}
        is_ambig=bool('other' in ck or cia or hua or(ctc>1) or ao)
        return {'has_test_cmd':'test' in ck,'test_clause_count':ctc,'has_other_cmd':'other' in ck,'ambiguous_shell':is_ambig,'non_executing_flag':cne,'pytest_only_in_heredoc':False,'runner':cr,'targets':sorted(set(ct))[:32] if not ao else[],'scope_keys':list(dict.fromkeys(csc))[:16] if not is_ambig else[],'wrote_test':any((_looks_like_test_path(p) for p in written)),'tree_modified':bool(written),'induced':_argv_has_induced_marker(raw_command) if 'test' in ck else False}
    (stripped,heredocs,oversized)=_strip_heredocs(raw_command)
    (clauses,operators,lr,hcs,hve)=_split_shell_clauses_with_redirects(stripped)
    kinds:set[str]=set()
    runner:str|None=None
    tcc=0
    ta:list[str]=[]
    sa:list[str]=[]
    non_exec=False
    ia=hcs
    iw:set[str]=set()
    stc=False
    cat=False
    working_cwd=norm_cwd
    ccu=icu
    persisted_env:dict[str,str]={}
    env_ambiguous=hve
    tu=bool(operators&{';','\n'})
    for clause in clauses:
        (ck,cr,ctc,ct,csc,cne,cia,cw,working_cwd,ccu,persisted_env,env_ambiguous)=_inspect_clause(clause,working_cwd=working_cwd,cwd_unknown=ccu,require_cwd_for_scope=require_cwd_for_scope,persisted_env=persisted_env,env_ambiguous=env_ambiguous,unconditional_seq=tu)
        if stc and ck:
            cat=True
        if 'test' in ck:
            stc=True
        kinds.update(ck)
        tcc+=ctc
        if runner is None and cr is not None:
            runner=cr
        ta.extend(ct)
        sa.extend(csc)
        non_exec=non_exec or cne
        ia=ia or cia
        iw.update(cw)
    raw_redirects=list(lr)
    for(prefix,body) in heredocs:
        (_,_,pr,_pcs,_pve)=_split_shell_clauses_with_redirects(prefix)
        raw_redirects.extend(pr)
        if _WRITE_CALL.search(body):
            raw_redirects.extend(_extract_py_paths_linear(body))
    raw_redirects.extend(iw)
    hur=any((any((ch in path for ch in('$','`','*','?','['))) for path in raw_redirects))
    htc='test' in kinds
    hoc='other' in kinds
    as1=bool(oversized or hoc or ia or hur or(tcc>1) or cat or(operators&{'|','||','&','('}))
    poi=not htc and(not bool(_TEST_PREFILTER.search(stripped))) and any((_TEST_PREFILTER.search(body) for(_,body) in heredocs))
    written={path for path in raw_redirects if _is_real_tree_write_target(path)}
    wt=any((_looks_like_test_path(path) for path in written))
    return {'has_test_cmd':htc,'test_clause_count':tcc,'has_other_cmd':hoc,'ambiguous_shell':as1,'non_executing_flag':non_exec,'pytest_only_in_heredoc':poi,'runner':runner,'targets':sorted(set(ta))[:32] if not oversized else[],'scope_keys':list(dict.fromkeys(sa))[:16] if not as1 else[],'wrote_test':wt,'tree_modified':bool(written),'induced':_command_has_induced_marker(stripped) if htc else False}

def _coerce_command_metadata(raw:Mapping[str,Any]|str|list[str],*,cwd:str|None=None)->dict[str,Any]:
    if isinstance(raw,(str,list)):
        return extract_command_metadata(raw,cwd=cwd)
    targets=[str(t) for t in raw.get('targets') or[] if isinstance(t,str) and _CLEAN_TARGET_RE.match(t) and _looks_like_test_path(t.split('::',1)[0])]
    scopes=[str(s) for s in raw.get('scope_keys') or[] if isinstance(s,str) and len(s)<=220]
    runner=raw.get('runner')
    if runner not in {'pytest','py.test','test-cache.sh'}:
        runner=None
    try:
        tcc=max(0,int(raw.get('test_clause_count',1 if raw.get('has_test_cmd') else 0)))
    except(TypeError,ValueError):
        tcc=1 if raw.get('has_test_cmd') else 0
    out_meta:dict[str,Any]={'has_test_cmd':bool(raw.get('has_test_cmd')),'test_clause_count':tcc,'has_other_cmd':bool(raw.get('has_other_cmd')),'ambiguous_shell':bool(raw.get('ambiguous_shell') or raw.get('has_other_cmd')),'non_executing_flag':bool(raw.get('non_executing_flag')),'pytest_only_in_heredoc':bool(raw.get('pytest_only_in_heredoc')),'runner':runner,'targets':sorted(set(targets))[:32],'scope_keys':scopes[:16],'wrote_test':bool(raw.get('wrote_test')),'tree_modified':bool(raw.get('tree_modified')),'induced':bool(raw.get('induced'))}
    rlt=raw.get('launch_ts')
    if isinstance(rlt,(int,float)) and(not isinstance(rlt,bool)):
        out_meta['launch_ts']=float(rlt)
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

def _resolution_ledger_path(analysis_dir:Path,ledger_scope:str)->Path:
    return analysis_dir/f'test-ledger-{_slot_hash(ledger_scope)}.json'

def _prune_stale_resolution_ledgers(analysis_dir:Path,*,now:float|None=None)->None:
    cur_now=float(now) if now is not None else time.time()
    uid=os.getuid()
    td=0
    mc=0
    try:
        with os.scandir(str(analysis_dir)) as it:
            for dent in it:
                td+=1
                if td>4096 or mc>=256:
                    break
                name=dent.name
                ilt=_LEDGER_TMP_RE.match(name) is not None
                is_ledger=_LEDGER_FILE_RE.match(name) is not None
                if not(is_ledger or ilt):
                    continue
                mc+=1
                try:
                    if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
                        continue
                    st=dent.stat(follow_symlinks=False)
                    if st.st_uid!=uid:
                        continue
                    ttl_s=3600.0 if ilt else float(RESOLUTION_WINDOW_S)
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
    ro=output or ''
    fch=_ANSI_ESCAPE_RE.sub('',ro[:4096])
    co=_ANSI_ESCAPE_RE.sub('',_compact_test_output_preserving_evidence(ro))
    sch=cache_hit or bool(_TEST_CACHE_HIT_RE.search(fch) or _TEST_CACHE_HIT_RE.search(co))
    if sch:
        result['suppress_reason']='test_cache_hit'
        result['kind']='no_run'
        result.pop('_scope_keys',None)
        return result
    if meta['runner']=='test-cache.sh' and code_int==0:
        saw_miss=cache_miss if cache_miss is not None else bool(_TEST_CACHE_MISS_RE.search(fch) or _TEST_CACHE_MISS_RE.search(co))
        if not saw_miss:
            (cp,sum_probe)=_parse_counts(co)
            if sum_probe==0:
                result['suppress_reason']='no_pytest_summary'
            else:
                result['suppress_reason']='test_cache_without_miss_banner'
            result['kind']='no_run'
            result.pop('_scope_keys',None)
            return result
    (counts,sc)=_parse_counts(co)
    result.update(counts)
    hs=sc>0
    hcf=bool((counts['failed'] or 0)>0 or(counts['errors'] or 0)>0)
    hef=bool(_PYTEST_FAILURE_EVIDENCE.search(co))
    hcp=bool(hs and(not hcf) and((counts['passed'] or 0)>0))
    if meta['test_clause_count']==1 and(not meta['ambiguous_shell']) and(code_int!=5 and sc>1 or(code_int==0 and(hcf or hef)) or(hcp and hef)):
        if code_int==0:
            result['suppress_reason']='exit_zero_with_nested_failure_text'
        elif sc>1:
            result['suppress_reason']='multiple_pytest_summaries_in_output'
        else:
            result['suppress_reason']='clean_pytest_summary_with_contradictory_failure_text'
        result['kind']='ambiguous_output'
        result.pop('_scope_keys',None)
        return result
    is_failed=hcf or hef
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
    if not is_failed:
        if code_int==5 or _NO_TESTS_RAN_RE.search(co):
            result['suppress_reason']='pytest_no_tests_collected'
            result['kind']='no_run'
            result.pop('_scope_keys',None)
            return result
        if code_int!=0:
            if hs:
                result['suppress_reason']='nonzero_exit_with_clean_pytest_summary'
                result['kind']='ambiguous_compound'
            else:
                result['suppress_reason']='nonzero_exit_without_failure_evidence'
                result['kind']='no_run'
            result.pop('_scope_keys',None)
            return result
        if not hs:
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
    result['kind']='regression' if is_failed else 'pass'
    result['emit']='test_failed' if is_failed else 'test_passed'
    if apply_ledger:
        result.pop('_scope_keys',None)
        if slot and now is not None and scope_keys:
            ar=_analysis_dir(home or Path.home())
            lpath=_resolution_ledger_path(ar,slot)
            cl=_load_resolution_ledger(lpath,now=float(now))
            (nl,rs)=_apply_ledger_transition(cl,emit_type=result['emit'],scope_keys=scope_keys,now=now)
            result['resolved_after_s']=rs
            _save_resolution_ledger(lpath,nl)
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
    mt=''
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
        for pk in('client_session_id','agent_uuid','continuity_token','agent_id'):
            ov=outer_flat.get(pk)
            iv=inner_flat.get(pk)
            if ov is not None and(not isinstance(ov,str)) or(iv is not None and(not isinstance(iv,str))):
                return None
            has_ov=bool(ov and ov.strip())
            has_iv=bool(iv and iv.strip())
            if has_ov and has_iv and(ov.strip()!=iv.strip()):
                return None
        for fwd_pk in('client_session_id','continuity_token','agent_id'):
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
            mt=clean
        elif clean=='use_tool':
            unwrapped=_unwrap_codex_use_tool(args_obj)
            if unwrapped is None:
                return None
            (mt,args_obj)=unwrapped
        elif clean.startswith('mcp__'):
            tag=f'{srv}__'
            rest=clean[len('mcp__'):]
            if rest.startswith(tag):
                suffix=rest[len(tag):]
                if suffix in _AGY_ONBOARD_TOOLS:
                    mt=suffix
                elif suffix=='use_tool':
                    unwrapped=_unwrap_codex_use_tool(args_obj)
                    if unwrapped is None:
                        return None
                    (mt,args_obj)=unwrapped
        if not mt:
            return None
    if not mt and clean.startswith('mcp__'):
        rest=clean[len('mcp__'):]
        for srv in sorted(_CODEX_GOVERNANCE_SERVERS,key=len,reverse=True):
            tag=f'{srv}__'
            if not rest.startswith(tag):
                continue
            suffix=rest[len(tag):]
            if suffix in _AGY_ONBOARD_TOOLS:
                mt=suffix
                break
            if suffix=='use_tool':
                unwrapped=_unwrap_codex_use_tool(args_obj)
                if unwrapped is None:
                    return None
                (mt,args_obj)=unwrapped
                break
    if not mt:
        return None
    sr=str(args_obj.get('spawn_reason') or '').strip().casefold()
    if sr=='subagent':
        return None
    rrc=args_obj.get('client_session_id')
    if rrc is not None and(not isinstance(rrc,str)):
        return None
    req_csid=rrc.strip() if isinstance(rrc,str) else ''
    hlr=bool(mt=='identity' and(_coerce_bool_arg(args_obj.get('resume')) or bool(str(args_obj.get('continuity_token') or '').strip()) or bool(req_csid)))
    out_cmeta={'tool':mt,'requested_csid':req_csid}
    if hlr:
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
    orl=False
    if 'tool_name' in flat or('name' in flat and('arguments' in flat or 'args' in flat)):
        orl=bool(str(flat.get('agent_uuid') or '').strip() or str(flat.get('uuid') or '').strip())
        nested=flat.get('arguments') if 'arguments' in flat else flat.get('args')
        if nested is None or(isinstance(nested,str) and(not nested.strip())):
            nested={}
        elif isinstance(nested,str) and nested.strip():
            try:
                nested=json.loads(nested)
            except ValueError:
                nested=None
        if isinstance(nested,Mapping):
            np=_flatten_codex_args(nested,check_proof_conflicts=False)
            if np is not None:
                flat=np
    if _coerce_bool_arg(flat.get('force_new')):
        return False
    return bool(orl or str(flat.get('name') or '').strip() or str(flat.get('agent_uuid') or '').strip() or str(flat.get('uuid') or '').strip())

def _response_created_new_identity(resp:Mapping[str,Any]|None)->bool:
    return bool(resp is not None and resp.get('_positive_mint') is True)
_CODEX_AUTO_INJECT_TOOLS=tuple(sorted(CODEX_REWRITE_SUFFIXES))

def _codex_governance_call_sent_csid(tool_name:Any,raw_args:Any,*,server_hint:Any=None)->tuple[bool,str,bool]:
    if not isinstance(tool_name,str) or not tool_name.strip():
        return(False,'',False)
    clean=tool_name.strip().casefold()
    mt=''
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
            mt=rest[len(tag):]
        else:
            mt=clean
    elif clean.startswith('mcp__'):
        rest=clean[len('mcp__'):]
        for srv in sorted(_CODEX_GOVERNANCE_SERVERS,key=len,reverse=True):
            tag=f'{srv}__'
            if rest.startswith(tag):
                mt=rest[len(tag):]
                break
    if not mt:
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
    oc=flat['client_session_id'].strip() if isinstance(flat.get('client_session_id'),str) else ''
    if mt=='use_tool':
        inner_raw=flat.get('arguments') if 'arguments' in flat else flat.get('args')
        if isinstance(inner_raw,str) and inner_raw.strip():
            try:
                inner_raw=json.loads(inner_raw)
            except ValueError:
                return(True,'',False)
        elif isinstance(inner_raw,str):
            inner_raw={}
        if1=_flatten_codex_args(inner_raw) if isinstance(inner_raw,Mapping) else {} if inner_raw is None else None
        if if1 is None:
            return(True,'',False)
        ic=if1['client_session_id'].strip() if isinstance(if1.get('client_session_id'),str) else ''
        if oc and ic and(oc!=ic):
            return(True,'',False)
        ihc=isinstance(inner_raw,Mapping) and 'client_session_id' in inner_raw or 'client_session_id' in if1
        return(True,ic if ihc else oc,False)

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
    auto_inj=bool(mt in _CODEX_AUTO_INJECT_TOOLS and(not _has_proof(args_obj)) and(not _has_proof(flat)) and(not _nested_kw_has_proof(args_obj)))
    return(True,oc,auto_inj)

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
                ul=_extract_codex_tool_response_text(decoded,_depth+1)
                return ul if ul else obj
            if isinstance(decoded,Mapping):
                if decoded.get('isError') is True or decoded.get('is_error') is True or 'Err' in decoded or _binding_json_is_refused(decoded):
                    return ''
                sid=any((k in decoded for k in('agent_uuid','uuid','client_session_id','is_new','bound_identity','raw_governance','credentials_withheld','archived','lineage_rejected','lineage_state','lineage_disposition','rebind_refused','identity_status','identity_assurance','resumed')))
                str_wrapper_keys=('content','structuredContent','output','result') if sid else('content','structuredContent','output','result','text')
                if any((k in decoded for k in str_wrapper_keys)):
                    ud=_extract_codex_tool_response_text(decoded,_depth+1)
                    return ud if ud else obj
        return obj
    if isinstance(obj,Mapping):
        if obj.get('isError') is True or obj.get('is_error') is True or 'Err' in obj or _binding_json_is_refused(obj):
            return ''
        ida=any((k in obj for k in('agent_uuid','uuid','client_session_id','is_new','bound_identity','raw_governance','refused','resume_failed','unbound_reason','surface_context','credentials_withheld','archived','lineage_rejected','lineage_state','lineage_disposition','rebind_refused','identity_status','identity_assurance','resumed')))
        cp:list[str]=[]
        if ida:
            try:
                cp.append(json.dumps({k:v for(k,v) in obj.items() if k not in('structuredContent','content','output','result')}))
            except(TypeError,ValueError):
                pass
        if isinstance(obj.get('structuredContent'),(Mapping,list,str)):
            us=_extract_codex_tool_response_text(obj['structuredContent'],_depth+1)
            if us:
                cp.append(us)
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
                    cp.append(p)
        elif isinstance(content,(Mapping,str)):
            uc=_extract_codex_tool_response_text(content,_depth+1)
            if uc:
                cp.append(uc)
        wk=('output','result') if ida else('output','result','text')
        for key in wk:
            val=obj.get(key)
            if isinstance(val,(str,Mapping,list)):
                uv=_extract_codex_tool_response_text(val,_depth+1)
                if uv:
                    cp.append(uv)
        if cp:
            return '\n'.join(cp)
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
    cs=canon.get('surface_context') if isinstance(canon.get('surface_context'),Mapping) else {}
    if raw_obj.get('_outer_envelope_failed') is True or canon.get('_outer_envelope_failed') is True or raw_obj.get('refused') is True or(canon.get('refused') is True) or(raw_obj.get('resume_failed') is True) or(canon.get('resume_failed') is True) or(raw_obj.get('bound') is False) or(canon.get('bound') is False) or(raw_obj.get('rebound') is False) or(canon.get('rebound') is False) or(raw_obj.get('success') is False) or(canon.get('success') is False) or bool(raw_obj.get('rebind_refused') or canon.get('rebind_refused')) or(raw_obj.get('isError') is True) or(raw_obj.get('is_error') is True) or(canon.get('isError') is True) or(canon.get('is_error') is True) or isinstance(raw_obj.get('unbound_reason'),Mapping) or isinstance(canon.get('unbound_reason'),Mapping) or(str(raw_obj.get('identity_status') or '').strip().lower()=='unbound') or(str(canon.get('identity_status') or '').strip().lower()=='unbound') or bool(str(raw_surf.get('resume_rejected_reason') or '').strip()) or bool(str(cs.get('resume_rejected_reason') or '').strip()) or bool(str(raw_obj.get('error_code') or '').strip()) or bool(str(canon.get('error_code') or '').strip()):
        return True
    rs={'rebind_refused','duplicate_mint_refused','refused','error'}
    for raw_st in(raw_obj.get('status'),canon.get('status')):
        if str(raw_st or '').strip().lower() in rs:
            return True
    return False

def _parse_valid_binding_json_lines(text:str,*,fallback_csid:str='',allow_empty_csid:bool=False,tool_hint:str='')->dict[str,Any]|None:
    if not text:
        return None
    do=_extract_top_level_json_dicts(text)
    if not do:
        return None
    for raw_obj in do:
        if _binding_json_is_refused(raw_obj):
            return None
        chk_canon=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),dict) else {}
        if raw_obj.get('_has_surrounding_prose') is True or chk_canon.get('_has_surrounding_prose') is True:
            return None
        chk_bound_id=raw_obj.get('bound_identity') if tool_hint=='bind_session' and isinstance(raw_obj.get('bound_identity'),dict) else {}
        chk_canon_bound_id=chk_canon.get('bound_identity') if tool_hint=='bind_session' and isinstance(chk_canon.get('bound_identity'),dict) else {}
        chk_uuids=[v.strip() for v in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),chk_canon.get('agent_uuid'),chk_canon.get('uuid'),chk_bound_id.get('agent_uuid'),chk_bound_id.get('uuid'),chk_canon_bound_id.get('agent_uuid'),chk_canon_bound_id.get('uuid')) if isinstance(v,str) and v.strip()]
        if len(set(chk_uuids))>1:
            return None
        chk_csids=[v.strip() for v in(raw_obj.get('client_session_id'),chk_canon.get('client_session_id'),chk_bound_id.get('client_session_id'),chk_canon_bound_id.get('client_session_id')) if isinstance(v,str) and v.strip()]
        if len(set(chk_csids))>1:
            return None
    pr:list[dict[str,Any]]=[]
    extra_uuids:set[str]=set()
    extra_csids:set[str]=set()
    sbi=False
    cnb=False
    cpm=False
    cnn=False
    cw=False
    clr=False
    ca=False
    crf=False
    for raw_obj in do:
        canon_pre=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),dict) else {}
        bound_id_pre=raw_obj.get('bound_identity') if tool_hint=='bind_session' and isinstance(raw_obj.get('bound_identity'),dict) else {}
        canon_bound_pre=canon_pre.get('bound_identity') if tool_hint=='bind_session' and isinstance(canon_pre.get('bound_identity'),dict) else {}
        pre_succ=raw_obj.get('success')
        if pre_succ is None:
            pre_succ=canon_pre.get('success',True)
        if pre_succ is True:
            for(src_pre,k_pre) in((raw_obj,'agent_uuid'),(raw_obj,'uuid'),(canon_pre,'agent_uuid'),(canon_pre,'uuid'),(bound_id_pre,'agent_uuid'),(bound_id_pre,'uuid'),(canon_bound_pre,'agent_uuid'),(canon_bound_pre,'uuid'),(raw_obj,'client_session_id'),(canon_pre,'client_session_id'),(bound_id_pre,'client_session_id'),(canon_bound_pre,'client_session_id')):
                if k_pre in src_pre and src_pre[k_pre] is not None and(not isinstance(src_pre[k_pre],str)):
                    sbi=True
            for ruc in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),canon_pre.get('agent_uuid'),canon_pre.get('uuid'),bound_id_pre.get('agent_uuid'),bound_id_pre.get('uuid'),canon_bound_pre.get('agent_uuid'),canon_bound_pre.get('uuid')):
                if isinstance(ruc,str) and _UUID_RE.fullmatch(ruc.strip()):
                    extra_uuids.add(ruc.strip())
            for rcc in(raw_obj.get('client_session_id'),canon_pre.get('client_session_id'),bound_id_pre.get('client_session_id'),canon_bound_pre.get('client_session_id')):
                if isinstance(rcc,str) and rcc.strip():
                    extra_csids.add(rcc.strip())
            pis=str(raw_obj.get('identity_status') or canon_pre.get('identity_status') or '').strip().lower()
            pre_st_o=str(raw_obj.get('identity_status') or '').strip().lower()
            pre_st_c=str(canon_pre.get('identity_status') or '').strip().lower()
            if pre_st_o and pre_st_c and(pre_st_o!=pre_st_c):
                return None
            pis=pre_st_o or pre_st_c
            if(isinstance(raw_obj.get('is_new'),bool) and isinstance(canon_pre.get('is_new'),bool) and(raw_obj.get('is_new')!=canon_pre.get('is_new'))) or(isinstance(raw_obj.get('resumed'),bool) and isinstance(canon_pre.get('resumed'),bool) and(raw_obj.get('resumed')!=canon_pre.get('resumed'))):
                return None
            pc=bool(raw_obj.get('_outer_claims_created') is True or raw_obj.get('is_new') is True or canon_pre.get('is_new') is True or pis=='created')
            if pc and bool(raw_obj.get('_outer_claims_not_new') is True or raw_obj.get('is_new') is False or canon_pre.get('is_new') is False or raw_obj.get('resumed') is True or canon_pre.get('resumed') is True or pis=='resumed'):
                return None
            pre_id_ctx=raw_obj.get('identity_context') if isinstance(raw_obj.get('identity_context'),dict) else {}
            pre_canon_ctx=canon_pre.get('identity_context') if isinstance(canon_pre.get('identity_context'),dict) else {}
            pre_assur=[d for d in(raw_obj.get('identity_assurance'),canon_pre.get('identity_assurance'),pre_id_ctx.get('identity_assurance'),pre_canon_ctx.get('identity_assurance')) if isinstance(d,dict)]
            pre_weak=bool(raw_obj.get('_outer_weak_assurance') is True or any((d.get('caller_proven') is False or str(d.get('proof_origin') or '').strip().lower()=='server_inferred' or str(d.get('tier') or '').strip().lower()=='weak' for d in pre_assur)))
            pw=bool(raw_obj.get('credentials_withheld') or canon_pre.get('credentials_withheld'))
            pre_arch=bool(raw_obj.get('archived') or canon_pre.get('archived') or pis=='archived')
            prf=bool(raw_obj.get('_outer_resumed_false') is True or((raw_obj.get('resumed') is False or canon_pre.get('resumed') is False) and(not pc)))
            ps=raw_obj.get('state_summary') if isinstance(raw_obj.get('state_summary'),dict) else {}
            pcs=canon_pre.get('state_summary') if isinstance(canon_pre.get('state_summary'),dict) else {}
            pls=str(raw_obj.get('lineage_state') or canon_pre.get('lineage_state') or ps.get('lineage_state') or pcs.get('lineage_state') or raw_obj.get('lineage_disposition') or canon_pre.get('lineage_disposition') or '').strip().lower()
            plr=pls.startswith('rejected') or pls in {'denied','invalid','failed','error'} or bool(raw_obj.get('lineage_rejected') or canon_pre.get('lineage_rejected'))
            hps=bool(any((isinstance(v,str) and _UUID_RE.fullmatch(v.strip()) for v in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),canon_pre.get('agent_uuid'),canon_pre.get('uuid'),bound_id_pre.get('agent_uuid'),bound_id_pre.get('uuid'),canon_bound_pre.get('agent_uuid'),canon_bound_pre.get('uuid')))) or pw or pre_arch or prf or pis or pre_assur or plr)
            if hps:
                cnb=cnb or bool(pw or pre_arch or prf)
                cpm=cpm or bool(pc and not(pw or pre_arch or prf))
                cnn=cnn or bool(raw_obj.get('is_new') is False or canon_pre.get('is_new') is False or raw_obj.get('resumed') is True or canon_pre.get('resumed') is True or pis=='resumed')
                cw=cw or pre_weak
                clr=clr or plr
                ca=ca or pre_arch
                crf=crf or bool(prf or raw_obj.get('is_new') is False or canon_pre.get('is_new') is False)
        parsed=_parse_onboard_json_lines(json.dumps(raw_obj),fallback_csid=fallback_csid,allow_bound_identity=tool_hint=='bind_session')
        if parsed is not None:
            pr.append(parsed)
            continue
        if allow_empty_csid:
            canon=raw_obj.get('raw_governance') if isinstance(raw_obj.get('raw_governance'),dict) else {}
            bound_id=raw_obj.get('bound_identity') if tool_hint=='bind_session' and isinstance(raw_obj.get('bound_identity'),dict) else {}
            canon_bound_id=canon.get('bound_identity') if tool_hint=='bind_session' and isinstance(canon.get('bound_identity'),dict) else {}
            bif=False
            for(src_m,k_id) in((raw_obj,'agent_uuid'),(raw_obj,'uuid'),(canon,'agent_uuid'),(canon,'uuid'),(bound_id,'agent_uuid'),(bound_id,'uuid'),(canon_bound_id,'agent_uuid'),(canon_bound_id,'uuid'),(raw_obj,'client_session_id'),(canon,'client_session_id'),(bound_id,'client_session_id'),(canon_bound_id,'client_session_id')):
                if k_id in src_m and src_m[k_id] is not None and(not isinstance(src_m[k_id],str)):
                    bif=True
                    break
            if bif:
                continue
            ecv=[v.strip() for v in(raw_obj.get('client_session_id'),canon.get('client_session_id'),bound_id.get('client_session_id'),canon_bound_id.get('client_session_id')) if isinstance(v,str) and v.strip()]
            if ecv:
                continue
            has_err=bool(str(raw_obj.get('error') or canon.get('error') or raw_obj.get('lineage_error') or canon.get('lineage_error') or '').strip())
            if has_err:
                continue
            id_status=str(raw_obj.get('identity_status') or canon.get('identity_status') or '').strip().lower()
            id_ctx_d=raw_obj.get('identity_context') if isinstance(raw_obj.get('identity_context'),dict) else {}
            canon_id_ctx_d=canon.get('identity_context') if isinstance(canon.get('identity_context'),dict) else {}
            assur_list=[d for d in(raw_obj.get('identity_assurance'),canon.get('identity_assurance'),id_ctx_d.get('identity_assurance'),canon_id_ctx_d.get('identity_assurance')) if isinstance(d,dict)]
            pa=assur_list[0] if assur_list else {}
            aw=bool(raw_obj.get('_outer_weak_assurance') is True or any((d.get('caller_proven') is False or str(d.get('proof_origin') or '').strip().lower()=='server_inferred' or str(d.get('tier') or '').strip().lower()=='weak' for d in assur_list)))
            cw1=bool(raw_obj.get('credentials_withheld') or canon.get('credentials_withheld'))
            ar=bool(raw_obj.get('archived') or canon.get('archived') or id_status=='archived')
            rcr=bool(raw_obj.get('is_new') is True or canon.get('is_new') is True or id_status=='created')
            rfr=bool(raw_obj.get('_outer_resumed_false') is True or((raw_obj.get('resumed') is False or canon.get('resumed') is False) and(not rcr)))
            nbr=bool(cw1 or ar or rfr)
            pmr=bool(not nbr and rcr)
            eur=bool(nbr or(aw and(not pmr)))
            res_src_r=str(raw_obj.get('session_resolution_source') or canon.get('session_resolution_source') or pa.get('session_source') or '').strip().lower()
            spr=bool(not nbr and(not aw) and(any((d.get('caller_proven') is True or str(d.get('tier') or '').strip().lower()=='strong' for d in assur_list)) or raw_obj.get('rebound') is True or canon.get('rebound') is True or(res_src_r in {'continuity_token','explicit_client_session_id','explicit_client_session_id_scoped'})))
            bor=bool(not nbr and(not aw) and(raw_obj.get('bound') is True or canon.get('bound') is True) and(not bool(raw_obj.get('rebind_refused') or canon.get('rebind_refused'))))
            if tool_hint=='bind_session':
                pos_ok=not nbr and(not aw) and(bor or raw_obj.get('rebound') is True or canon.get('rebound') is True)
            elif tool_hint=='identity':
                pos_ok=not nbr and(pmr or spr)
            else:
                pos_ok=not nbr and(pmr or spr or bor or(not aw and bool(bound_id)))
            if not pos_ok:
                continue
            euv=[str(v).strip() for v in(raw_obj.get('agent_uuid'),raw_obj.get('uuid'),canon.get('agent_uuid'),canon.get('uuid'),bound_id.get('agent_uuid'),bound_id.get('uuid'),canon_bound_id.get('agent_uuid'),canon_bound_id.get('uuid')) if isinstance(v,str) and v.strip()]
            if len(set(euv))>1:
                return None
            u_val=euv[0] if euv else ''
            if _UUID_RE.fullmatch(u_val):
                summary_d=raw_obj.get('state_summary') if isinstance(raw_obj.get('state_summary'),dict) else {}
                csd=canon.get('state_summary') if isinstance(canon.get('state_summary'),dict) else {}
                ls=str(raw_obj.get('lineage_state') or canon.get('lineage_state') or summary_d.get('lineage_state') or csd.get('lineage_state') or raw_obj.get('lineage_disposition') or canon.get('lineage_disposition') or '').strip().lower()
                lr=ls.startswith('rejected') or ls in {'denied','invalid','failed','error'} or bool(raw_obj.get('lineage_rejected') or canon.get('lineage_rejected'))
                is_new_v=raw_obj.get('is_new') if 'is_new' in raw_obj else canon.get('is_new')
                if is_new_v is None and(not nbr):
                    if id_status=='created':
                        is_new_v=True
                    elif raw_obj.get('resumed') is True or canon.get('resumed') is True or id_status=='resumed':
                        is_new_v=False
                pr.append({'uuid':u_val,'client_session_id':fallback_csid.strip(),'_is_new':is_new_v,'_identity_status':id_status,'_positive_mint':pmr,'_server_proven_identity':spr,'_explicitly_unproven':eur,'_non_binding':nbr,'_bound_ok':bor,'_lineage_rejected':lr})
    if not pr:
        return None
    chosen_res=dict(pr[0])
    if sbi or any((u!=chosen_res['uuid'] for u in extra_uuids)):
        return None
    chosen_csid=str(chosen_res.get('client_session_id') or '').strip()
    if len(extra_csids)>1 or(chosen_csid and any((c!=chosen_csid for c in extra_csids))) or(not chosen_csid and bool(extra_csids)):
        return None
    for alt in pr[1:]:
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
    if clr:
        chosen_res['_lineage_rejected']=True
        if chosen_res.get('_used_fallback_csid'):
            return None
    if cnb:
        chosen_res['_non_binding']=True
        chosen_res['_explicitly_unproven']=True
        chosen_res['_positive_mint']=False
        chosen_res['_server_proven_identity']=False
        chosen_res['_bound_ok']=False
        if ca:
            chosen_res['_identity_status']='archived'
        elif chosen_res.get('_identity_status')=='created':
            chosen_res['_identity_status']=''
    if(cnn and bool(chosen_res.get('_positive_mint') or chosen_res.get('_is_new') is True or chosen_res.get('_identity_status')=='created')) or(cpm and bool(chosen_res.get('_is_new') is False or chosen_res.get('_identity_status')=='resumed')):
        return None
    if crf and chosen_res.get('_is_new') is not False:
        chosen_res['_is_new']=False
        chosen_res['_positive_mint']=False
    if cw:
        if not chosen_res.get('_positive_mint'):
            chosen_res['_explicitly_unproven']=True
        chosen_res['_server_proven_identity']=False
        chosen_res['_bound_ok']=False
    return chosen_res

def _extract_valid_agy_binding_response(entry:Mapping[str,Any],transcript_path:str,*,fallback_csid:str='',allow_empty_csid:bool=False,tool_hint:str='')->dict[str,Any]|None:
    if entry.get('status') in {'RUNNING','ERROR'} or entry.get('error'):
        return None
    content=str(entry.get('content') or '')
    if not content.strip():
        return None
    (is1,st)=_read_agy_full_spilled_text(content,transcript_path)
    if is1:
        if st is None:
            return None
        ec=st
    else:
        ec=content
    for raw_obj in _extract_top_level_json_dicts(ec):
        if _binding_json_is_refused(raw_obj):
            return None
    step_ts=_extract_agy_step_timestamp_iso(entry)
    resp=_parse_onboard_json_lines(ec,fallback_csid=fallback_csid,allow_bound_identity=tool_hint=='bind_session')
    if resp is not None:
        if step_ts:
            resp['_step_bound_at']=step_ts
        return resp
    if allow_empty_csid:
        er=_parse_valid_binding_json_lines(ec,fallback_csid=fallback_csid,allow_empty_csid=True,tool_hint=tool_hint)
        if er is not None and step_ts:
            er['_step_bound_at']=step_ts
        return er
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
    sp=False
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
        pm=bool(d.get('success') is True or d.get('status') in {'ok','proceed','guide','pause','recorded'} or isinstance(d.get('verdict'),str) or isinstance(d.get('metrics'),Mapping) or isinstance(d.get('coherence'),(int,float)))
        if pm and bool(target_agent_uuid and resp_u==target_agent_uuid) and(resp_c==target_csid or input_matched_target_csid):
            sp=True
    return sp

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
    map1=0 if allow_immediate_abort else 4*1024*1024
    while pos<end_offset:
        if eff_dl is not None and pos>=map1 and(time.monotonic()>=eff_dl):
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
    fn=end_offset//b_sz
    known=list(known_full_blocks or[])
    reused=min(len(known),fn)
    ob:list[str]=known[:reused]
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
        ob.append(seg_sha)
    return(_combine_block_shas(ob),ob)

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
    pd=prev_dirty_raw if isinstance(prev_dirty_raw,int) and(not isinstance(prev_dirty_raw,bool)) and(0<prev_dirty_raw<=num_segs) else 0
    cur_mtime=int(getattr(info,'st_mtime_ns',0))
    cur_ctime=int(getattr(info,'st_ctime_ns',0))
    cur_fsize=int(info.st_size)
    hpm=bool(isinstance(prev_mtime_ns,int) and(not isinstance(prev_mtime_ns,bool)) and isinstance(prev_ctime_ns,int) and(not isinstance(prev_ctime_ns,bool)) and isinstance(prev_fsize,int) and(not isinstance(prev_fsize,bool)))
    iu=bool(hpm and prev_mtime_ns==cur_mtime and(prev_ctime_ns==cur_ctime) and(prev_fsize==cur_fsize))
    dirty_before=(pd if iu else max(pd,start_blk)) if start_blk>0 else 0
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
            hp=int(parts[1])
            min_sz=int(parts[3])
        except ValueError:
            return 'mismatch'
        part_sha=parts[2]
        if not 0<=hp<offset<=min_sz<=info.st_size:
            return 'mismatch'
        if hp==0:
            return 'reverify' if part_sha=='' else 'mismatch'
        if len(part_sha)==32 and _fd_prefix_sha256(fd,hp,deadline=deadline)==part_sha:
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
    tct=_pair_csid_token(target_client_session_id)
    cct=_pair_csid_token(cand_csid)
    tp=f'{target_agent_uuid}:{tct}' if target_agent_uuid and target_client_session_id else target_agent_uuid
    had_eviction_tag=prior_seen_uuid.endswith(_EVICTION_TAINT_TAG)
    se=prior_seen_uuid[:-len(_EVICTION_TAINT_TAG)] if had_eviction_tag else prior_seen_uuid
    hst=se.endswith(_SIBLING_AMBIGUOUS_TAG)
    bps=se[:-len(_SIBLING_AMBIGUOUS_TAG)] if hst else se
    same_uuid_sibling_taint=bool(prior_tainted and bool(target_client_session_id) and(hst or(bps.startswith(f'{target_agent_uuid}:') and bps!=tp)))
    is_current_sibling=bool(target_agent_uuid and target_client_session_id and(cand_uuid==target_agent_uuid) and bool(cct) and(cct!=tct))
    mt=bool(target_agent_uuid and cand_uuid==target_agent_uuid and(not target_client_session_id or(bool(cct) and cct==tct) or(not cand_csid and(not same_uuid_sibling_taint) and(not(prior_tainted and had_eviction_tag)))))
    ect=cct if cct else tct if mt else ''
    cand_pair=f'{cand_uuid}:{ect}' if target_client_session_id else cand_uuid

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
    nb=bool(resp_info.get('_non_binding'))
    eu=bool(resp_info.get('_explicitly_unproven'))
    pm=bool(not nb and(is_new is True or resp_info.get('_positive_mint') is True or resp_info.get('_identity_status')=='created'))
    if nb:
        return(False,prior_tainted,prior_seen_uuid,False)
    if resp_info.get('_lineage_rejected'):
        if target_agent_uuid and(not mt):
            return(False,True,_tainted_pair(cand_pair,preserve_eviction=True),False)
        if not prior_tainted and pm and(tool in {'onboard','start_session','identity'}) and(not target_agent_uuid or mt):
            return(True,False,cand_pair,True)
        return(False,prior_tainted,_tainted_pair(prior_seen_uuid,preserve_eviction=True) if prior_tainted else bps,False)
    ifm=bool(not nb and(not eu) and(tool in {'onboard','start_session'} and is_new is not False or(tool=='identity' and pm)))
    lro=bool(tool=='identity' and legacy_identity_resume and(not nb) and(not eu) and bool(cand_csid))
    if tool=='identity':
        pb=bool(not nb and(pm or(not eu and resp_info.get('_server_proven_identity') is True) or(lro and(not(prior_tainted and had_eviction_tag)))))
    elif tool=='bind_session':
        pb=bool(not nb and(not eu) and(not(prior_tainted and had_eviction_tag) or not target_client_session_id or bool(cand_csid)) and(resp_info.get('_bound_ok') is True or(not(prior_tainted and had_eviction_tag) and bool(cand_csid) and(not resp_info.get('_used_fallback_csid')))))
    elif prior_tainted:
        pb=bool(not nb and(pm or(not eu and resp_info.get('_server_proven_identity') is True)))
    else:
        pb=bool(not nb and(not eu) and(ifm or resp_info.get('_server_proven_identity') is True))
    if target_agent_uuid:
        if not mt:
            if not(pb or lro) and tool=='identity':
                return(False,prior_tainted,_tainted_pair(prior_seen_uuid,preserve_eviction=True) if prior_tainted else bps,False)
            return(False,True,_tainted_pair(cand_pair,preserve_eviction=True),False)
        if not pb:
            return(False,prior_tainted,_tainted_pair(prior_seen_uuid,preserve_eviction=True) if prior_tainted else bps,False)
        if ifm or(tool=='bind_session' and bps!=tp and(not prior_tainted)) or(bps and bps!=tp and(not prior_tainted)):
            return(True,False,cand_pair,True)
        return(False,False,cand_pair,True)
    if not pb:
        return(False,prior_tainted,prior_seen_uuid,False)
    if ifm:
        return(True,False,cand_pair,True)
    if bps and cand_pair!=bps:
        return(True,False,cand_pair,True)
    return(False,False,cand_pair or bps,True)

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
    pos=0
    lim=min(len(pre),8*1024*1024)
    while pos<lim and len(ev)<6:
        end=min(lim,pos+262144)
        if end<lim:
            cnl=pre.rfind('\n',pos,end)
            if cnl>=pos:
                end=cnl+1
        chk=_ANSI_ESCAPE_RE.sub('',pre[pos:end])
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
    if len(pre)>lim and len(ev)<6:
        ev.append('FAILED overflow::unscanned_output_prefix')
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
    hc=_ANSI_ESCAPE_RE.sub('',full[:8192])
    hit=bool(_TEST_CACHE_HIT_RE.search(hc))
    miss=bool(_TEST_CACHE_MISS_RE.search(hc))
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
    sl=min(gap_end,gap_start+MAX_GAP_BIND_SCAN_BYTES)
    rows:list[tuple[int,int,dict[str,Any]]]=[]
    sc=False
    cur=gap_start
    se=gap_start
    rem=b''
    ro=False
    rem_head=b''
    rhb=False
    msl=8*1024*1024
    while cur<sl or(se==gap_start and cur<gap_end):
        if deadline is not None:
            io_cut=deadline if cur==gap_start else deadline-0.02
            if time.monotonic()>=io_cut:
                return(rows,se,sc)
        ub=sl if cur<sl else gap_end
        chunk_end=min(ub,cur+GAP_SCAN_CHUNK_BYTES)
        chunk=_read_range(fd,cur,chunk_end)
        if not chunk:
            se=cur
            break
        cur=chunk_end
        if ro:
            nl_pos=chunk.find(b'\n')
            window_check=rem[-64:]+(chunk[:nl_pos] if nl_pos>=0 else chunk)
            if not rhb and any((m in window_check for m in _CODEX_BIND_GAP_MARKERS)):
                rhb=True
            if nl_pos<0:
                rem=window_check[-64:]
                if cur==gap_end:
                    break
                continue
            ov_end=cur-len(chunk)+nl_pos+1
            tail_s=window_check.rstrip()
            if not rem_head.lstrip().startswith(b'{') or not tail_s.endswith(b'}') or rhb:
                sc=True
                rows.append((se,ov_end,{'__corrupt_jsonl__':True}))
            se=ov_end
            rem=b''
            ro=False
            rem_head=b''
            rhb=False
            after_nl=chunk[nl_pos+1:]
            if not after_nl:
                if se>gap_start and cur>=sl:
                    break
                continue
            buf=after_nl
        else:
            buf=rem+chunk
        parts=buf.split(b'\n')
        hp=not buf.endswith(b'\n')
        rem=parts.pop() if hp else b''
        if len(rem)>msl:
            ro=True
            rem_head=rem[:64]
            rhb=any((m in rem for m in _CODEX_BIND_GAP_MARKERS))
            rem=rem[-64:]
        if not hp and parts and(parts[-1]==b''):
            parts.pop()
        for raw_line in parts:
            l_start=se
            l_end=l_start+len(raw_line)+1
            se=l_end
            stripped=raw_line.strip()
            if not stripped:
                continue
            if not(stripped.startswith(b'{') and stripped.endswith(b'}')):
                sc=True
                rows.append((l_start,l_end,{'__corrupt_jsonl__':True}))
                continue
            ibo=any((m in raw_line for m in _CODEX_BIND_GAP_MARKERS))
            itc=b'CommandExecution' in raw_line and any((tm in raw_line for tm in _CODEX_TEST_GAP_MARKERS))
            if not ibo and(not itc):
                continue
            try:
                parsed=json.loads(stripped)
            except(ValueError,RecursionError):
                sc=True
                rows.append((l_start,l_end,{'__corrupt_jsonl__':True}))
                continue
            if isinstance(parsed,dict):
                rows.append((l_start,l_end,parsed))
            else:
                sc=True
                rows.append((l_start,l_end,{'__corrupt_jsonl__':True}))
    return(rows,min(se,gap_end),sc)

def _scan_agy_gap_onboard_entries(fd:int,gap_start:int,gap_end:int,*,deadline:float|None=None)->tuple[list[tuple[int,int,dict[str,Any]]],int,bool]:
    if gap_end<=gap_start:
        return([],gap_end,False)
    sl=min(gap_end,gap_start+MAX_GAP_BIND_SCAN_BYTES)
    entries:list[tuple[int,int,dict[str,Any]]]=[]
    cur=gap_start
    lo=gap_start
    rem=b''
    ro=False
    rem_head=b''
    rhm=False
    msl=8*1024*1024
    cb=False
    while cur<sl or(lo==gap_start and cur<gap_end):
        if deadline is not None:
            io_cut=deadline if cur==gap_start else deadline-0.02
            if time.monotonic()>=io_cut:
                return(entries,lo,False)
        ub=sl if cur<sl else gap_end
        chunk_end=min(ub,cur+GAP_SCAN_CHUNK_BYTES)
        chunk=_read_range(fd,cur,chunk_end)
        if not chunk:
            break
        cur=chunk_end
        if ro:
            nl_pos=chunk.find(b'\n')
            window_check=rem[-64:]+(chunk[:nl_pos] if nl_pos>=0 else chunk)
            if not rhm and(cb or b'USER_INPUT' in window_check or b'SYSTEM_MESSAGE' in window_check or any((m in window_check for m in _AGY_ONBOARD_GAP_MARKERS)) or any((tm in window_check for tm in _CODEX_TEST_GAP_MARKERS))):
                rhm=True
            if nl_pos<0:
                rem=window_check[-64:]
                if cur==gap_end:
                    return(entries,gap_end,True)
                continue
            ov_end=cur-len(chunk)+nl_pos+1
            tail_s=window_check.rstrip()
            if not rem_head.lstrip().startswith(b'{') or not tail_s.endswith(b'}') or rhm:
                return(entries,gap_end,True)
            lo=ov_end
            rem=b''
            ro=False
            rem_head=b''
            rhm=False
            after_nl=chunk[nl_pos+1:]
            if not after_nl:
                if lo>gap_start and cur>=sl:
                    break
                continue
            buf=after_nl
        else:
            buf=rem+chunk
        parts=buf.split(b'\n')
        htp=cur<gap_end and(not buf.endswith(b'\n'))
        rem=parts.pop() if htp else b''
        if len(rem)>msl:
            ro=True
            rem_head=rem[:64]
            rhm=cb or b'USER_INPUT' in rem or b'SYSTEM_MESSAGE' in rem or any((m in rem for m in _AGY_ONBOARD_GAP_MARKERS)) or any((tm in rem for tm in _CODEX_TEST_GAP_MARKERS))
            rem=rem[-64:]
        if not htp and parts and(parts[-1]==b''):
            parts.pop()
        for raw_line in parts:
            l_start=lo
            l_end=l_start+len(raw_line)+1
            lo=l_end
            stripped=raw_line.strip()
            if not stripped:
                continue
            if not(stripped.startswith(b'{') and stripped.endswith(b'}')):
                return(entries,gap_end,True)
            ito=b'USER_INPUT' in raw_line or b'SYSTEM_MESSAGE' in raw_line
            ipc=b'PLANNER_RESPONSE' in raw_line and(any((m in raw_line for m in _AGY_ONBOARD_GAP_MARKERS)) or(b'run_command' in raw_line and any((tm in raw_line for tm in _CODEX_TEST_GAP_MARKERS))))
            if not cb and(not ipc) and(not ito):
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
                htr=False
                rc_list=ent.get('tool_calls')
                if not has_ob and isinstance(rc_list,list):
                    for rc in rc_list:
                        if isinstance(rc,Mapping) and _agy_governance_call_sent_csid(rc)[0]:
                            has_gov=True
                            break
                        if isinstance(rc,dict) and str(rc.get('name') or '').strip()=='run_command':
                            rargs=rc.get('args') if isinstance(rc.get('args'),Mapping) else {}
                            rcmd=_unwrap_agy_arg_string(rargs.get('CommandLine'))
                            if isinstance(rcmd,str) and _TEST_PREFILTER.search(rcmd[:MAX_HEREDOC_INPUT_CHARS]):
                                htr=True
                                break
                if has_ob or has_gov or htr:
                    cb=True
                    entries.append((l_start,l_end,ent))
                else:
                    if cb:
                        entries.append((l_start,l_end,ent))
                    cb=False
            elif cb:
                entries.append((l_start,l_end,ent))
                if stype not in('GENERIC','SYSTEM_MESSAGE'):
                    cb=False
            elif stype in('USER_INPUT','SYSTEM_MESSAGE'):
                entries.append((l_start,l_end,ent))
    return(entries,min(lo,gap_end),False)

def collect_codex_commands(transcript_path:Any,state:Mapping[str,Any]|None,*,slot:str,home:Path|None=None,target_agent_uuid:str='',target_client_session_id:str='',bind_ts:float|None=None,refusal_cutoff_ts:float|None=None,is_auto_origin:bool=False,identity_changed:bool=False,ignore_pre_turn_binds:bool=False,skip_watermark_only:bool=False,read_bound:int=READ_BOUND_BYTES,deadline:float|None=None)->tuple[list[dict[str,Any]],dict[str,Any]]|None:
    """Extract unread Codex CommandExecution items for ``slot``."""
    fd=_open_trusted_codex_jsonl_fd(transcript_path,home=home)
    if fd is None:
        return None
    gap_rows:list[tuple[int,int,dict[str,Any]]]=[]
    gse=0
    gc=False
    cold_test_spans:list[list[int]]=[]
    pcr:list[tuple[int,int,dict[str,Any]]]=[]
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
        rmc=meta_payload.get('cwd')
        previous=dict(state or {})
        same=previous.get('inode')==info.st_ino and previous.get('device')==info.st_dev
        offset=previous.get('offset',0) if same else 0
        if not isinstance(offset,int) or offset<0 or offset>info.st_size:
            (offset,same)=(0,False)
        rpr=previous.get('reverify_cmd_floor',0) if same else 0
        reverify_cmd_floor=rpr if isinstance(rpr,int) and(not isinstance(rpr,bool)) and(0<rpr<=info.st_size) else 0
        prev_codex_cursor_sha=str(previous.get('cursor_prefix_sha256') or '') if isinstance(previous.get('cursor_prefix_sha256'),str) else ''
        hpc='cursor_prefix_sha256' in previous
        if same and offset>0 and(hpc or prev_codex_cursor_sha):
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
        rpd=previous.get('disabled_file_size',0)
        pdf=rpd if isinstance(rpd,int) and(not isinstance(rpd,bool)) and(rpd>0) else 0
        pdt=str(previous.get('disabled_tail_sha256') or '') if isinstance(previous.get('disabled_tail_sha256'),str) else ''
        rap=previous.get('disabled_skip_until_offset',0)
        hpd=bool(pdf>0 or prev_dis_incomplete or prev_dis_pending_eof or(isinstance(rap,int) and(not isinstance(rap,bool)) and(rap>0)))
        if same and pdf>0 and pdt:
            if info.st_size<pdf:
                (offset,same,reverify_cmd_floor)=(0,False,0)
            elif _fd_prefix_sha256(fd,pdf,deadline=deadline)!=pdt:
                (offset,same,reverify_cmd_floor)=(0,False,0)
        rpd5=rap if same else 0
        pds=rpd5 if isinstance(rpd5,int) and(not isinstance(rpd5,bool)) and(0<=rpd5<=info.st_size) else 0
        if prev_dis_pending_eof:
            pds=max(pds,info.st_size)
        if not same:
            rpm=False
            if pdf>0 and pdt and(info.st_size>=pdf):
                if _fd_prefix_sha256(fd,pdf,deadline=deadline)==pdt:
                    pds=max(pds,pdf)
                    rpm=True
            if not rpm and hpd:
                pds=max(pds,info.st_size)
        disabled_skip_until=max(pds,info.st_size) if skip_watermark_only else pds
        if skip_watermark_only or prev_dis_pending_eof:
            disabled_file_size=disabled_skip_until
            disabled_tail_sha256=_fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline) if disabled_skip_until>0 else ''
        elif disabled_skip_until>0:
            disabled_file_size=disabled_skip_until
            disabled_tail_sha256=pdt if same and pdf==disabled_skip_until and pdt else _fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline)
        else:
            disabled_file_size=pdf if prev_dis_incomplete else 0
            disabled_tail_sha256=pdt if prev_dis_incomplete else ''
        rcs6=previous.get('cold_last_turn_start',0) if same and previous.get('cold_gap_scan') is True else 0
        clt1=rcs6 if isinstance(rcs6,int) and(not isinstance(rcs6,bool)) and(rcs6>=0) else 0
        rpd4=previous.get('disabled_skip_until_ts')
        dsu:float|None=float(rpd4) if isinstance(rpd4,(int,float)) and(not isinstance(rpd4,bool)) else None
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
            (gap_rows,gse,gc)=_scan_codex_gap_candidate_rows(fd,offset,start,deadline=deadline)
        else:
            gse=start
        if cold_test_spans and(not(start>offset and gse<start)):
            for(sp_s,sp_e) in cold_test_spans:
                sp_bytes=_read_range(fd,sp_s,sp_e).strip()
                if sp_bytes.startswith(b'{') and sp_bytes.endswith(b'}'):
                    try:
                        sp_row=json.loads(sp_bytes)
                    except(ValueError,RecursionError):
                        sp_row=None
                    if isinstance(sp_row,dict):
                        pcr.append((sp_s,sp_e,sp_row))
    except(OSError,ValueError,TypeError,AttributeError,RecursionError):
        return None
    finally:
        os.close(fd)
    completed=[str(x) for x in previous.get('completed',[])][-MAX_COMPLETED_TEST_IDS:] if isinstance(previous.get('completed'),list) else[]
    known_turn_ids=[str(x) for x in previous.get('known_turn_ids',[]) if isinstance(x,str) and x][-MAX_TRACKED_TURNS:] if same and isinstance(previous.get('known_turn_ids'),list) else[]
    dti=[str(x) for x in previous.get('disabled_turn_ids',[]) if isinstance(x,str) and x][-MAX_EXCLUDED_TURNS:] if isinstance(previous.get('disabled_turn_ids'),list) else[]
    excluded_turn_ids=[str(x) for x in previous.get('excluded_turn_ids',[]) if isinstance(x,str) and x][-MAX_EXCLUDED_TURNS:] if same and isinstance(previous.get('excluded_turn_ids'),list) else[]
    for dtid in dti:
        _append_bounded_unique(excluded_turn_ids,dtid,MAX_EXCLUDED_TURNS)
    if skip_watermark_only or prev_dis_pending_eof:
        for open_tid in known_turn_ids:
            _append_bounded_unique(dti,open_tid,MAX_EXCLUDED_TURNS)
            _append_bounded_unique(excluded_turn_ids,open_tid,MAX_EXCLUDED_TURNS)
        known_turn_ids=[]
    rfb=bool(same and offset==0 and(reverify_cmd_floor>0))
    awaiting_post_rebind_turn=bool(same and(previous.get('awaiting_post_rebind_turn') is True))
    active_in_flight_ids=[str(x) for x in previous.get('active_in_flight_ids',[]) if isinstance(x,str) and x][-64:] if same and(not rfb) and isinstance(previous.get('active_in_flight_ids'),list) else[]
    tainted_call_ids=[str(x) for x in previous.get('tainted_call_ids',[]) if isinstance(x,str) and x][-128:] if isinstance(previous.get('tainted_call_ids'),list) else[]
    incomplete_call_ids=[str(x) for x in previous.get('incomplete_call_ids',[]) if isinstance(x,str) and x][-128:] if same and(not rfb) and(not identity_changed) and isinstance(previous.get('incomplete_call_ids'),list) else[]
    seen_bound_uuid=str(previous.get('seen_bound_uuid') or '') if not identity_changed and(not rfb) else ''
    foreign_tainted=bool(previous.get('foreign_tainted')) if not identity_changed and(not rfb) else False
    scan_incomplete=bool(same and(not rfb) and(not identity_changed) and(previous.get('scan_incomplete') is True))
    rpb=previous.get('last_target_bind_ts') if not identity_changed and(not rfb) else None
    last_target_bind_ts:float|None=float(rpb) if isinstance(rpb,(int,float)) and(not isinstance(rpb,bool)) else None
    rpa=previous.get('auto_origin_cmd_cutoff_ts') if not identity_changed and(not rfb) else None
    auto_origin_cmd_cutoff_ts:float|None=float(rpa) if isinstance(rpa,(int,float)) and(not isinstance(rpa,bool)) else None
    pending_codex_id_calls:dict[str,dict[str,str]]={}
    if same and(not rfb) and isinstance(previous.get('pending_codex_id_calls'),Mapping):
        for(pk,pv) in list(previous['pending_codex_id_calls'].items())[-32:]:
            if isinstance(pk,str) and pk and isinstance(pv,Mapping) and isinstance(pv.get('tool'),str):
                req_sha=str(pv.get('requested_csid_sha') or '').strip()
                if not req_sha and pv.get('requested_csid'):
                    req_sha=_csid_sha(str(pv.get('requested_csid') or ''))
                pending_codex_id_calls[pk]={'tool':str(pv['tool']),'requested_csid_sha':req_sha,'legacy_identity_resume':str(pv.get('legacy_identity_resume') or ''),'readonly_lookup':str(pv.get('readonly_lookup') or '')}
    pending_codex_gov_calls:dict[str,dict[str,Any]]={}
    if same and(not rfb) and isinstance(previous.get('pending_codex_gov_calls'),Mapping):
        for(gk,gv) in list(previous['pending_codex_gov_calls'].items())[-32:]:
            if isinstance(gk,str) and gk and isinstance(gv,Mapping):
                prev_csha=str(gv.get('exp_csid_sha') or '').strip()
                if not prev_csha and gv.get('exp_csid'):
                    prev_csha=_csid_sha(str(gv.get('exp_csid') or ''))
                pending_codex_gov_calls[gk]={'exp_csid_sha':prev_csha,'auto_match':bool(gv.get('auto_match')),'auto_inj':bool(gv.get('auto_inj',gv.get('auto_match')))}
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
        st_dict.setdefault('auto_origin_cmd_cutoff_ts',auto_origin_cmd_cutoff_ts)
        st_dict.setdefault('incomplete_call_ids',incomplete_call_ids)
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
    if last_nl<0 and(not gap_rows) and(not pcr) and(not(same and previous.get('cold_gap_scan') is True)) and(not gc) and(gse>=start):
        return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':start,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':dsu,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':dti,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'incomplete_call_ids':incomplete_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    excluded_set=set(excluded_turn_ids)
    disabled_turn_set=set(dti)
    invocations:list[dict[str,Any]]=[]
    cur_turn_id=known_turn_ids[-1] if known_turn_ids else ''
    ics=not same or(offset==0 and reverify_cmd_floor==0) or bool(previous.get('cold_gap_scan') is True)
    cc7=not ics
    initial_codex_auto_scan=bool(offset==0 and reverify_cmd_floor==0 or not same or identity_changed or bool(previous.get('cold_gap_scan') is True))
    ever_active_under_target=bool(not awaiting_in_delta_bind and(not foreign_tainted) and((offset>0 or reverify_cmd_floor>0) and same and(not identity_changed) or(bool(target_agent_uuid and target_client_session_id) and seen_bound_uuid==f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}')))
    sid=0
    cft=0
    max_codex_corrupt_offset:int|None=start-1 if gc else None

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
        raw_fb=str(cmeta.get('requested_csid') or '').strip() if is_rebind else ''
        req_sha=str(cmeta.get('requested_csid_sha') or '').strip() or _csid_sha(raw_fb) if is_rebind else ''
        fb_csid=''
        if is_rebind:
            if raw_fb:
                fb_csid=raw_fb
            elif req_sha and target_client_session_id and(req_sha==_csid_sha(target_client_session_id)):
                fb_csid=target_client_session_id
        parsed=_parse_valid_binding_json_lines(resp_text,fallback_csid=fb_csid,allow_empty_csid=is_rebind,tool_hint=tool_n)
        if parsed is None:
            return None
        if is_rebind and req_sha:
            explicit_c=str(parsed.get('client_session_id') or '').strip()
            if explicit_c:
                if _csid_sha(explicit_c)!=req_sha:
                    return None
            else:
                parsed={**parsed,'client_session_id':target_client_session_id if target_client_session_id and req_sha==_csid_sha(target_client_session_id) else f'sha256:{req_sha}','_used_fallback_csid':True}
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
        raw_fb_c=str(cmeta.get('requested_csid') or '').strip() if is_rebind_c else ''
        req_sha_c=str(cmeta.get('requested_csid_sha') or '').strip() or _csid_sha(raw_fb_c) if is_rebind_c else ''
        fb_csid_c=''
        if is_rebind_c:
            if raw_fb_c:
                fb_csid_c=raw_fb_c
            elif req_sha_c and target_client_session_id and(req_sha_c==_csid_sha(target_client_session_id)):
                fb_csid_c=target_client_session_id
        has_contradiction=bool(resp_text and _parse_onboard_json_lines_detailed(resp_text,fallback_csid=fb_csid_c,allow_bound_identity=tool_n_c=='bind_session')[1])
        if not has_contradiction and resp_text and is_rebind_c and req_sha_c:
            unc_c=_parse_valid_binding_json_lines(resp_text,fallback_csid='',allow_empty_csid=False,tool_hint=tool_n_c)
            if unc_c is not None and(not unc_c.get('_non_binding')):
                exp_rc=str(unc_c.get('client_session_id') or '').strip()
                has_contradiction=bool(exp_rc and _csid_sha(exp_rc)!=req_sha_c)
        if not has_contradiction:
            return False
        foreign_tainted=True
        scan_incomplete=True
        for inflight_cid in active_in_flight_ids:
            _append_bounded_unique(tainted_call_ids,inflight_cid,128)
        active_in_flight_ids.clear()
        cold_test_spans.clear()
        invocations.clear()
        return True

    def _process_codex_binding_record(entry_obj:Mapping[str,Any],p_obj:Mapping[str,Any],*,allow_activate_turn:bool=True,entry_start_offset:int=0)->tuple[bool,bool]:
        etype_val=entry_obj.get('type')
        if etype_val=='response_item':
            r_tid=p_obj.get('thread_id') or entry_obj.get('thread_id')
            if isinstance(r_tid,str) and r_tid.strip() and(r_tid.strip()!=slot):
                return(True,False)
            ptype_val=p_obj.get('type')
            if ptype_val in {'function_call','mcp_tool_call','custom_tool_call'}:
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
            if ptype_val in {'function_call_output','mcp_tool_call_output','custom_tool_call_output'}:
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
            if isinstance(it_obj,dict) and it_obj.get('type') in {'McpToolCall','mcp_tool_call'}:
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
    we:list[tuple[int,int,dict[str,Any]]]=[(start+rs,start+re,row) for(rs,re,row) in entries]
    pg=bool(start>offset and gse<start)
    clt=str(previous.get('cold_last_turn_id') or '').strip() if same and previous.get('cold_gap_scan') is True else ''
    raw_cl_ts=previous.get('cold_last_turn_ts') if same and previous.get('cold_gap_scan') is True else None
    clt2:float|None=float(raw_cl_ts) if isinstance(raw_cl_ts,(int,float)) and(not isinstance(raw_cl_ts,bool)) else None

    def _is_codex_binding_row(entry_obj:Mapping[str,Any],p_obj:Mapping[str,Any])->bool:
        et_b=entry_obj.get('type')
        if et_b=='response_item':
            return p_obj.get('type') in {'function_call','mcp_tool_call','custom_tool_call','function_call_output','mcp_tool_call_output','custom_tool_call_output'}
        if et_b=='event_msg':
            pt_b=p_obj.get('type')
            if pt_b=='mcp_tool_call_end':
                return True
            if pt_b=='item_completed' and p_obj.get('thread_id')==slot:
                it_b=p_obj.get('item')
                return isinstance(it_b,dict) and it_b.get('type') in {'McpToolCall','mcp_tool_call'}
        return False
    if not cc7:
        if pg:
            cpe=offset
            hcd=False
            for(c_idx,(_gs,_ge,row)) in enumerate(gap_rows):
                if c_idx>0 and deadline is not None and(time.monotonic()>=deadline):
                    hcd=True
                    break
                if row.get('__corrupt_jsonl__') is True:
                    if not ignore_pre_turn_binds:
                        for inflight_cid in active_in_flight_ids:
                            _append_bounded_unique(tainted_call_ids,inflight_cid,128)
                        active_in_flight_ids.clear()
                        cold_test_spans.clear()
                        scan_incomplete=True
                    cpe=_ge
                    continue
                p=row.get('payload')
                if not isinstance(p,dict):
                    cpe=_ge
                    continue
                if _gs<disabled_skip_until:
                    obs_ts=_parse_entry_timestamp(row.get('timestamp') or p.get('completed_at_ms') or p.get('started_at_ms') or p.get('timestamp'))
                    if obs_ts is not None:
                        dsu=obs_ts if dsu is None else max(dsu,obs_ts)
                if row.get('type')=='event_msg' and p.get('type')=='task_started':
                    tid=p.get('turn_id')
                    if isinstance(tid,str) and tid.strip():
                        cot=tid.strip()
                        if clt and clt!=cot:
                            excluded_set.add(clt)
                            _append_bounded_unique(excluded_turn_ids,clt,MAX_EXCLUDED_TURNS)
                        for inflight_cid in active_in_flight_ids:
                            _append_bounded_unique(tainted_call_ids,inflight_cid,128)
                        active_in_flight_ids.clear()
                        cold_test_spans.clear()
                        clt=cot
                        clt1=_gs
                        clt2=_parse_entry_timestamp(row.get('timestamp') or p.get('timestamp'))
                        cur_turn_id=cot
                        if skip_watermark_only or _gs<disabled_skip_until:
                            disabled_turn_set.add(cot)
                            _append_bounded_unique(dti,cot,MAX_EXCLUDED_TURNS)
                            excluded_set.add(cot)
                            _append_bounded_unique(excluded_turn_ids,cot,MAX_EXCLUDED_TURNS)
                elif not ignore_pre_turn_binds and _process_codex_binding_record(row,p,allow_activate_turn=False,entry_start_offset=_gs)[0]:
                    cpe=_ge
                    continue
                elif ignore_pre_turn_binds and _is_codex_binding_row(row,p):
                    if not skip_watermark_only and _gs>=disabled_skip_until and clt and(_gs<_ge) and(_ge-_gs<=1024*1024):
                        cold_test_spans=(cold_test_spans+[[_gs,_ge]])[-32:]
                    cpe=_ge
                    continue
                elif row.get('type')=='event_msg' and p.get('type')=='item_started' and(p.get('thread_id')==slot):
                    it_pre=p.get('item')
                    if isinstance(it_pre,dict) and it_pre.get('type')=='CommandExecution':
                        cid_pre=it_pre.get('id')
                        if isinstance(cid_pre,str) and cid_pre:
                            s_ts_pre=_parse_entry_timestamp(p.get('started_at_ms') or it_pre.get('started_at_ms') or it_pre.get('started_at') or it_pre.get('created_at') or row.get('timestamp'))
                            s_tid_pre=str(p.get('turn_id') or '').strip()
                            if skip_watermark_only or _gs<disabled_skip_until or(not clt) or(s_tid_pre and s_tid_pre!=clt) or foreign_tainted or scan_incomplete or awaiting_in_delta_bind or(bind_ts is not None and s_ts_pre is not None and(s_ts_pre<bind_ts)) or(last_target_bind_ts is not None and s_ts_pre is not None and(s_ts_pre<last_target_bind_ts)) or(auto_origin_cmd_cutoff_ts is not None and s_ts_pre is not None and(s_ts_pre<auto_origin_cmd_cutoff_ts)):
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
                    if not skip_watermark_only and _gs>=disabled_skip_until and isinstance(it_done,dict) and(it_done.get('type')=='CommandExecution') and clt and(not it_tid or it_tid==clt) and(not foreign_tainted) and(not scan_incomplete) and(not awaiting_in_delta_bind) and(_gs<_ge) and(_ge-_gs<=1024*1024):
                        cold_test_spans=(cold_test_spans+[[_gs,_ge]])[-32:]
                cpe=_ge
            if skip_watermark_only:
                for inflight_cid in active_in_flight_ids:
                    _append_bounded_unique(tainted_call_ids,inflight_cid,128)
                active_in_flight_ids.clear()
            return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':cpe if hcd else gse,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':dsu,'cold_gap_scan':True,'cold_last_turn_id':clt,'cold_last_turn_start':clt1,'cold_last_turn_ts':clt2,'cold_test_spans':cold_test_spans,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':dti,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':awaiting_in_delta_bind,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
        cc=gap_rows+we
        if last_nl<0 and(not cc) and(not clt):
            return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':start,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':dsu,'cold_gap_scan':False,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':dti,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
        lti:int|None=None
        for index in range(len(cc)-1,-1,-1):
            row=cc[index][2]
            p=row.get('payload',{})
            if row.get('type')=='event_msg' and isinstance(p,dict) and(p.get('type')=='task_started'):
                lti=index
                break
        if lti is not None:
            if clt:
                excluded_set.add(clt)
                _append_bounded_unique(excluded_turn_ids,clt,MAX_EXCLUDED_TURNS)
            for inflight_cid in active_in_flight_ids:
                _append_bounded_unique(tainted_call_ids,inflight_cid,128)
            active_in_flight_ids.clear()
            for(_as,_ae,row) in cc[:lti]:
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
                        cot=tid.strip()
                        cur_turn_id=cot
                        excluded_set.add(cot)
                        _append_bounded_unique(excluded_turn_ids,cot,MAX_EXCLUDED_TURNS)
                elif not ignore_pre_turn_binds and _process_codex_binding_record(row,p,allow_activate_turn=False,entry_start_offset=_as)[0]:
                    continue
                elif row.get('type')=='event_msg' and p.get('type')=='item_started' and(p.get('thread_id')==slot):
                    it_pre=p.get('item')
                    if isinstance(it_pre,dict) and it_pre.get('type')=='CommandExecution':
                        cid_pre=it_pre.get('id')
                        if isinstance(cid_pre,str) and cid_pre:
                            _append_bounded_unique(tainted_call_ids,cid_pre,128)
            (srs,_sre,start_row)=cc[lti]
            srp=start_row.get('payload',{})
            if isinstance(srp,dict):
                cur_tid=srp.get('turn_id')
                if isinstance(cur_tid,str) and cur_tid.strip():
                    clean_tid=cur_tid.strip()
                    cur_turn_id=clean_tid
                    stt=_parse_entry_timestamp(start_row.get('timestamp') or srp.get('timestamp'))
                    if skip_watermark_only or srs<disabled_skip_until or(awaiting_in_delta_bind and(not(bind_ts is not None and stt is not None and(stt>=bind_ts)))):
                        if skip_watermark_only or srs<disabled_skip_until:
                            disabled_turn_set.add(clean_tid)
                            _append_bounded_unique(dti,clean_tid,MAX_EXCLUDED_TURNS)
                        excluded_set.add(clean_tid)
                        _append_bounded_unique(excluded_turn_ids,clean_tid,MAX_EXCLUDED_TURNS)
                        if stt is not None and srs<disabled_skip_until:
                            dsu=stt if dsu is None else max(dsu,stt)
                    elif clean_tid not in excluded_set:
                        _append_bounded_unique(known_turn_ids,clean_tid,MAX_TRACKED_TURNS)
                        awaiting_post_rebind_turn=False
                        awaiting_in_delta_bind=False
                elif not awaiting_in_delta_bind:
                    awaiting_post_rebind_turn=False
            ipe=cc[lti][1]
            active_entries=cc[lti+1:]
        elif clt:
            cur_turn_id=clt
            if skip_watermark_only or clt1<disabled_skip_until or(awaiting_in_delta_bind and(not(bind_ts is not None and clt2 is not None and(clt2>=bind_ts)))):
                if skip_watermark_only or clt1<disabled_skip_until:
                    disabled_turn_set.add(clt)
                    _append_bounded_unique(dti,clt,MAX_EXCLUDED_TURNS)
                excluded_set.add(clt)
                _append_bounded_unique(excluded_turn_ids,clt,MAX_EXCLUDED_TURNS)
            elif clt not in excluded_set:
                _append_bounded_unique(known_turn_ids,clt,MAX_TRACKED_TURNS)
                awaiting_post_rebind_turn=False
                awaiting_in_delta_bind=False
            ipe=offset
            active_entries=pcr+cc
        else:
            for(_as,_ae,row) in cc:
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
            return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':end,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':dsu,'cold_gap_scan':False,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':dti,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    else:
        ipe=offset
        if pg:
            active_entries=gap_rows
        else:
            active_entries=gap_rows+we
            if last_nl<0 and(not active_entries):
                return([],_with_codex_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':start,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':dsu,'cold_gap_scan':False,'completed':completed,'known_turn_ids':known_turn_ids,'excluded_turn_ids':excluded_turn_ids,'disabled_turn_ids':dti,'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':False,'active_in_flight_ids':active_in_flight_ids,'tainted_call_ids':tainted_call_ids,'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    seen=set(completed)
    pe=ipe
    lhd=False
    rcs3:list[list[int]]=[]
    for(entry_idx,(es,entry_end,entry)) in enumerate(active_entries):
        if(not pg or entry_idx>0) and deadline is not None and(time.monotonic()>=deadline):
            lhd=True
            rcs3=[[s_rem,e_rem] for(s_rem,e_rem,_) in active_entries[entry_idx:] if e_rem<=offset]
            break
        if entry.get('__corrupt_jsonl__') is True:
            for inflight_cid in active_in_flight_ids:
                _append_bounded_unique(incomplete_call_ids,inflight_cid,128)
            active_in_flight_ids.clear()
            scan_incomplete=True
            max_codex_corrupt_offset=es if max_codex_corrupt_offset is None else max(max_codex_corrupt_offset,es)
            pe=max(pe,entry_end)
            continue
        etype=entry.get('type')
        p=entry.get('payload')
        if not isinstance(p,dict):
            pe=max(pe,entry_end)
            continue
        if es<disabled_skip_until:
            obs_e_ts=_parse_entry_timestamp(entry.get('timestamp') or p.get('completed_at_ms') or p.get('started_at_ms') or p.get('timestamp'))
            if obs_e_ts is not None:
                dsu=obs_e_ts if dsu is None else max(dsu,obs_e_ts)
        if _process_codex_binding_record(entry,p,entry_start_offset=es)[0]:
            pe=max(pe,entry_end)
            continue
        if etype!='event_msg':
            pe=max(pe,entry_end)
            continue
        ptype=p.get('type')
        if skip_watermark_only or es<disabled_skip_until:
            rdt=p.get('turn_id')
            if isinstance(rdt,str) and rdt.strip():
                cdt=rdt.strip()
                disabled_turn_set.add(cdt)
                _append_bounded_unique(dti,cdt,MAX_EXCLUDED_TURNS)
                excluded_set.add(cdt)
                _append_bounded_unique(excluded_turn_ids,cdt,MAX_EXCLUDED_TURNS)
                if cdt in known_turn_ids:
                    known_turn_ids.remove(cdt)
        if ptype=='task_started':
            tid=p.get('turn_id')
            clean_tid=tid.strip() if isinstance(tid,str) and tid.strip() else ''
            if clean_tid:
                cur_turn_id=clean_tid
            turn_ts=_parse_entry_timestamp(entry.get('timestamp') or p.get('timestamp'))
            if skip_watermark_only or es<disabled_skip_until or(awaiting_in_delta_bind and(not(bind_ts is not None and turn_ts is not None and(turn_ts>=bind_ts)))):
                if clean_tid:
                    if skip_watermark_only or es<disabled_skip_until:
                        disabled_turn_set.add(clean_tid)
                        _append_bounded_unique(dti,clean_tid,MAX_EXCLUDED_TURNS)
                    excluded_set.add(clean_tid)
                    _append_bounded_unique(excluded_turn_ids,clean_tid,MAX_EXCLUDED_TURNS)
            else:
                awaiting_post_rebind_turn=False
                awaiting_in_delta_bind=False
                if clean_tid and clean_tid not in excluded_set:
                    _append_bounded_unique(known_turn_ids,clean_tid,MAX_TRACKED_TURNS)
            pe=max(pe,entry_end)
            continue
        if ptype=='item_started' and p.get('thread_id')==slot:
            s_item=p.get('item')
            if isinstance(s_item,dict) and s_item.get('type')=='CommandExecution':
                s_cid=s_item.get('id')
                if isinstance(s_cid,str) and s_cid:
                    s_ts=_parse_entry_timestamp(p.get('started_at_ms') or s_item.get('started_at_ms') or s_item.get('started_at') or s_item.get('created_at') or entry.get('timestamp'))
                    s_tid_raw=p.get('turn_id')
                    s_tid=s_tid_raw.strip() if isinstance(s_tid_raw,str) else ''
                    tb=bool(awaiting_post_rebind_turn or awaiting_in_delta_bind or(s_tid and s_tid in excluded_set) or((known_turn_ids or excluded_set) and(not s_tid)))
                    if skip_watermark_only or es<disabled_skip_until or foreign_tainted or tb or(bind_ts is not None and s_ts is not None and(s_ts<bind_ts)) or(last_target_bind_ts is not None and s_ts is not None and(s_ts<last_target_bind_ts)) or(auto_origin_cmd_cutoff_ts is not None and s_ts is not None and(s_ts<auto_origin_cmd_cutoff_ts)):
                        _append_bounded_unique(tainted_call_ids,s_cid,128)
                    elif scan_incomplete:
                        _append_bounded_unique(incomplete_call_ids,s_cid,128)
                    else:
                        _append_bounded_unique(active_in_flight_ids,s_cid,64)
            pe=max(pe,entry_end)
            continue
        if ptype!='item_completed' or p.get('thread_id')!=slot:
            pe=max(pe,entry_end)
            continue
        item=p.get('item')
        if awaiting_post_rebind_turn or awaiting_in_delta_bind:
            pe=max(pe,entry_end)
            continue
        itr=p.get('turn_id')
        item_tid=itr.strip() if isinstance(itr,str) and itr.strip() else ''
        idt=bool(item_tid and item_tid in disabled_turn_set)
        if known_turn_ids or excluded_set:
            if not item_tid or(item_tid in excluded_set and(not idt)):
                pe=max(pe,entry_end)
                continue
            if known_turn_ids and item_tid not in known_turn_ids and(not idt):
                pe=max(pe,entry_end)
                continue
        elif item_tid and item_tid in excluded_set and(not idt):
            pe=max(pe,entry_end)
            continue
        if not isinstance(item,dict) or item.get('type')!='CommandExecution':
            pe=max(pe,entry_end)
            continue
        status=item.get('status')
        if status not in {'completed','failed'}:
            pe=max(pe,entry_end)
            continue
        call_id=item.get('id')
        if not isinstance(call_id,str) or not call_id:
            pe=max(pe,entry_end)
            continue
        raw_code=item.get('exit_code')
        if not(isinstance(raw_code,int) and(not isinstance(raw_code,bool))):
            pe=max(pe,entry_end)
            continue
        if status=='failed' and raw_code==0:
            pe=max(pe,entry_end)
            continue
        pbs={'known_turn_ids':list(known_turn_ids[-MAX_TRACKED_TURNS:]),'excluded_turn_ids':list(excluded_turn_ids[-MAX_EXCLUDED_TURNS:]),'disabled_turn_ids':list(dti[-MAX_EXCLUDED_TURNS:]),'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':awaiting_in_delta_bind,'active_in_flight_ids':list(active_in_flight_ids[-64:]),'tainted_call_ids':list(tainted_call_ids[-128:]),'incomplete_call_ids':list(incomplete_call_ids[-128:]),'pending_codex_id_calls':dict(pending_codex_id_calls),'pending_codex_gov_calls':dict(pending_codex_gov_calls),'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}
        if call_id in active_in_flight_ids:
            active_in_flight_ids.remove(call_id)
        wts=call_id in tainted_call_ids
        if wts:
            tainted_call_ids.remove(call_id)
        wis=call_id in incomplete_call_ids
        if wis:
            incomplete_call_ids.remove(call_id)
        ist=_parse_entry_timestamp(p.get('started_at_ms') or item.get('started_at_ms') or item.get('started_at') or item.get('created_at'))
        ict=_parse_entry_timestamp(p.get('completed_at_ms') or item.get('completed_at_ms') or item.get('completed_at') or entry.get('timestamp'))
        ect=ist if ist is not None else ict
        if bind_ts is not None and ist is not None and(ist<bind_ts):
            wts=True
        if last_target_bind_ts is not None and(ect is None or ect<last_target_bind_ts):
            wts=True
        if auto_origin_cmd_cutoff_ts is not None and(ect is None or ect<auto_origin_cmd_cutoff_ts):
            wts=True
        if dsu is not None and ect is not None and(ect<=dsu):
            wts=True
        if es<reverify_cmd_floor:
            pe=max(pe,entry_end)
            continue
        exit_code=str(raw_code)
        key=hashlib.sha256(call_id.encode('utf-8')).hexdigest()
        if key in seen:
            pe=max(pe,entry_end)
            continue
        raw_cmd=_codex_raw_command_passes_prefilter(item.get('command'))
        if raw_cmd is None:
            pe=max(pe,entry_end)
            continue
        crc:Any=None
        for cand_cwd in(item.get('cwd'),p.get('cwd'),rmc):
            if cand_cwd is not None and(not(isinstance(cand_cwd,str) and(not cand_cwd.strip()))):
                crc=cand_cwd
                break
        (item_cwd,icb)=_normalize_host_cwd(crc)
        (output,cache_hit,cache_miss)=_codex_command_output_and_cache_flags(item)
        seen.add(key)
        completed.append(key)
        pe=max(pe,entry_end)
        if skip_watermark_only or es<disabled_skip_until or idt or foreign_tainted or scan_incomplete or wis or wts:
            if not skip_watermark_only and es>=disabled_skip_until and(not idt):
                if(scan_incomplete or wis) and(not foreign_tainted) and(not wts):
                    probe_v=classify_test_command(command=extract_command_metadata(raw_cmd,cwd=item_cwd,cwd_unknown=icb,require_cwd_for_scope=True),output=output,exit_code=exit_code,slot='',home=home,apply_ledger=False)
                    if probe_v.get('emit') in('test_passed','test_failed') or probe_v.get('kind') is not None:
                        sid+=1
                elif foreign_tainted:
                    probe_ft=classify_test_command(command=extract_command_metadata(raw_cmd,cwd=item_cwd,cwd_unknown=icb,require_cwd_for_scope=True),output=output,exit_code=exit_code,slot='',home=home,apply_ledger=False)
                    if probe_ft.get('emit') in('test_passed','test_failed') or probe_ft.get('kind') is not None:
                        cft+=1
            continue
        if bind_ts is not None and ect is not None and(ect>=bind_ts):
            ever_active_under_target=True
        invocations.append({'command':extract_command_metadata(raw_cmd,cwd=item_cwd,cwd_unknown=icb,require_cwd_for_scope=True),'output':output,'exit_code':exit_code,'cache_hit':cache_hit,'cache_miss':cache_miss,'ts':ict,'start_ts':ist,'cursor_start':es,'cursor_end':entry_end,'call_key':key,'pre_binding_state':pbs})
    bod=bool(lhd or pg)
    if lhd:
        fco=offset if rcs3 else pe
    elif pg:
        fco=max(pe,gse)
    else:
        fco=end
    if skip_watermark_only:
        for inflight_cid in active_in_flight_ids:
            _append_bounded_unique(tainted_call_ids,inflight_cid,128)
        active_in_flight_ids.clear()
    rcs:dict[str,Any]={'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':fco,'disabled_skip_until_offset':disabled_skip_until,'disabled_skip_until_ts':dsu,'cold_gap_scan':bool(rcs3),'completed':completed[-MAX_COMPLETED_TEST_IDS:],'known_turn_ids':known_turn_ids[-MAX_TRACKED_TURNS:],'excluded_turn_ids':excluded_turn_ids[-MAX_EXCLUDED_TURNS:],'disabled_turn_ids':dti[-MAX_EXCLUDED_TURNS:],'awaiting_post_rebind_turn':awaiting_post_rebind_turn,'awaiting_in_delta_bind':awaiting_in_delta_bind if bod else False,'active_in_flight_ids':active_in_flight_ids[-64:],'tainted_call_ids':tainted_call_ids[-128:],'incomplete_call_ids':incomplete_call_ids[-128:],'pending_codex_id_calls':pending_codex_id_calls,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}
    if sid>0:
        rcs['_scan_incomplete_withheld']=sid
    if cft>0:
        rcs['_foreign_tainted_withheld']=cft
    if rcs3:
        rcs['cold_last_turn_id']=cur_turn_id
        rcs['cold_last_turn_start']=clt1
        rcs['cold_last_turn_ts']=clt2
        rcs['cold_test_spans']=rcs3[-32:]
    return(invocations,_with_codex_disabled_meta(rcs))

def _read_agy_spilled_head_and_tail(header_text:str,transcript_path:str)->tuple[str,str]:
    if not transcript_path or 'file://' not in header_text:
        return('','')
    match=_AGY_TRUNCATION_SPILL_RE.match(_strip_agy_step_timestamps(header_text))
    if not match:
        return('','')
    sp=match.group(1).rstrip('.,;:)')
    if not sp or '..' in Path(sp).parts:
        return('','')
    try:
        sr1=Path(os.path.realpath(transcript_path)).parent.parent/'steps'
        sr=Path(os.path.realpath(sp))
        if sr1 not in sr.parents or sr.name!='output.txt':
            return('','')
        if not _dir_is_safe_owned(sr1) or not _dir_is_safe_owned(sr.parent):
            return('','')
        fd=_open_regular_transcript_fd(sp,check_write_bits=True)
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
        return(head_raw.decode('utf-8',errors='replace'),'FAILED overflow::unscanned_output_prefix\n'+tail_raw.decode('utf-8',errors='replace'))
    except OSError:
        return('','')

def _parse_agy_output_and_exit_code(entry:Mapping[str,Any],content:str,transcript_path:str)->tuple[str,str,bool,bool]|None:
    (hp,sep,sp)=content.partition('\n\nCommand output:\n')
    if not sep:
        return None
    hdr_match=_AGY_HEADER_EXIT_CODE_RE.search(hp)
    raw_ec=entry.get('exit_code')
    if isinstance(raw_ec,int) and(not isinstance(raw_ec,bool)):
        exit_code=str(raw_ec)
        if hdr_match and hdr_match.group(1)!=exit_code:
            return None
    elif raw_ec is not None or not hdr_match:
        return None
    else:
        exit_code=hdr_match.group(1)
    sh2=_strip_agy_step_timestamps(hp)
    is3=bool(_AGY_TRUNCATION_SPILL_RE.match(sh2) or sh2.lstrip().startswith("The tool's output was truncated"))
    (sh,st)=_read_agy_spilled_head_and_tail(hp,transcript_path) if is3 else('','')
    if is3 and(not st):
        return None
    if st:
        if '\n\nCommand output:\n' in sh:
            sp_hdr_m=_AGY_HEADER_EXIT_CODE_RE.search(sh.partition('\n\nCommand output:\n')[0])
            if sp_hdr_m and sp_hdr_m.group(1)!=exit_code:
                return None
        sb=st.partition('\n\nCommand output:\n')[2] if '\n\nCommand output:\n' in st else st
        shb=sh.partition('\n\nCommand output:\n')[2] if '\n\nCommand output:\n' in sh else sh
        hp1=_ANSI_ESCAPE_RE.sub('',shb)
        combined=sb
    else:
        hp1=_ANSI_ESCAPE_RE.sub('',sp[:4096])
        combined=sp
    cache_hit=bool(_TEST_CACHE_HIT_RE.search(hp1))
    cache_miss=bool(_TEST_CACHE_MISS_RE.search(hp1))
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
    rsi=str(raw_cid or raw_sid or '').strip()
    if isinstance(raw_sid,str) and raw_sid.strip():
        cs=raw_sid.strip()
    elif isinstance(raw_cid,str) and raw_cid.strip():
        cs=''.join((c if c.isalnum() or c in('-','_') else '_' for c in raw_cid.strip()))[:64]
    else:
        cs=''
    if not rsi or '/' in rsi or rsi in('.','..') or(rsi!=slot and cs!=slot):
        return None
    return rsi

def collect_agy_commands(payload:Mapping[str,Any],state:Mapping[str,Any]|None,*,slot:str,home:Path|None=None,target_agent_uuid:str='',target_client_session_id:str='',bind_ts:float|None=None,refusal_cutoff_ts:float|None=None,is_auto_origin:bool=False,identity_changed:bool=False,ignore_pre_turn_binds:bool=False,skip_watermark_only:bool=False,read_bound:int=_AGY_TRANSCRIPT_TAIL_BYTES,deadline:float|None=None)->tuple[list[dict[str,Any]],dict[str,Any]]|None:
    """Extract unread Antigravity run_command executions for ``slot``."""
    raw_session_id=_resolve_agy_raw_session_id_for_slot(payload,slot)
    if raw_session_id is None:
        return None
    subagent_agy_map={k:u for(k,u) in load_subagent_proof_csid_map(raw_session_id,home=home).items() if(not target_agent_uuid or u!=target_agent_uuid)}
    if target_client_session_id:
        subagent_agy_map.pop(_csid_sha(target_client_session_id),None)
    (agy_cwd,acb)=_resolve_agy_payload_cwd(payload)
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
    gas=0
    gac=False
    thu=False
    acs5:list[list[int]]=[]
    pac:list[tuple[int,int,dict[str,Any]]]=[]
    disabled_skip_until=0
    agy_verified_full_blocks:list[str]=[]
    agy_prev_valid_blocks:list[str]|None=None
    try:
        info=os.fstat(fd)
        previous=dict(state or {})
        prs=str(previous.get('raw_session_id') or '').strip()
        if prs and prs!=raw_session_id:
            if not identity_changed:
                return None
            previous={}
        same=previous.get('inode')==info.st_ino and previous.get('device')==info.st_dev
        prev_offset=previous.get('offset',0) if same else 0
        if not isinstance(prev_offset,int) or prev_offset<0 or prev_offset>info.st_size:
            (prev_offset,same)=(0,False)
        rpr=previous.get('reverify_cmd_floor',0) if same else 0
        reverify_agy_floor=rpr if isinstance(rpr,int) and(not isinstance(rpr,bool)) and(0<rpr<=info.st_size) else 0
        prev_cursor_sha=str(previous.get('cursor_prefix_sha256') or '') if isinstance(previous.get('cursor_prefix_sha256'),str) else ''
        hps='cursor_prefix_sha256' in previous
        if same and prev_offset>0 and(hps or prev_cursor_sha):
            (ass,agy_verified_full_blocks)=_verify_cursor_prefix(fd,info,prev_offset,prev_cursor_sha,prev_blocks_raw=previous.get('cursor_block_shas'),next_block_raw=previous.get('prefix_verify_next_block',0),prev_head_sha=str(previous.get('prefix_verify_head_sha') or ''),prev_dirty_raw=previous.get('prefix_verify_dirty_before',0),prev_mtime_ns=previous.get('prefix_verify_mtime_ns'),prev_ctime_ns=previous.get('prefix_verify_ctime_ns'),prev_fsize=previous.get('prefix_verify_fsize'),deadline=deadline)
            if ass=='mismatch':
                (prev_offset,same,reverify_agy_floor,agy_verified_full_blocks)=(0,False,0,[])
            elif ass=='reverify':
                reverify_agy_floor=max(reverify_agy_floor,prev_offset)
                (prev_offset,agy_verified_full_blocks)=(0,[])
            else:
                agy_prev_valid_blocks=_valid_block_shas_for_offset(previous.get('cursor_block_shas'),prev_offset,prev_cursor_sha)
        prev_agy_dis_inc=bool(previous.get('disabled_scan_incomplete') is True)
        prev_agy_dis_pending_eof=bool(previous.get('disabled_pending_eof') is True)
        rpa=previous.get('disabled_file_size',0)
        pad1=rpa if isinstance(rpa,int) and(not isinstance(rpa,bool)) and(rpa>0) else 0
        pad2=str(previous.get('disabled_tail_sha256') or '') if isinstance(previous.get('disabled_tail_sha256'),str) else ''
        rap=previous.get('disabled_skip_until_offset',0)
        hpa=bool(pad1>0 or prev_agy_dis_inc or prev_agy_dis_pending_eof or(isinstance(rap,int) and(not isinstance(rap,bool)) and(rap>0)))
        if same and pad1>0 and pad2:
            if info.st_size<pad1:
                (prev_offset,same,reverify_agy_floor)=(0,False,0)
            elif _fd_prefix_sha256(fd,pad1,deadline=deadline)!=pad2:
                (prev_offset,same,reverify_agy_floor)=(0,False,0)
        rpa6=rap if same else 0
        pad=rpa6 if isinstance(rpa6,int) and(not isinstance(rpa6,bool)) and(0<=rpa6<=info.st_size) else 0
        if prev_agy_dis_pending_eof:
            pad=max(pad,info.st_size)
        if not same:
            rap8=False
            if pad1>0 and pad2 and(info.st_size>=pad1):
                if _fd_prefix_sha256(fd,pad1,deadline=deadline)==pad2:
                    pad=max(pad,pad1)
                    rap8=True
            if not rap8 and hpa:
                pad=max(pad,info.st_size)
        disabled_skip_until=max(pad,info.st_size) if skip_watermark_only else pad
        if skip_watermark_only or prev_agy_dis_pending_eof:
            agy_dis_fsize=disabled_skip_until
            agy_dis_sha=_fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline) if disabled_skip_until>0 else ''
        elif disabled_skip_until>0:
            agy_dis_fsize=disabled_skip_until
            agy_dis_sha=pad2 if same and pad1==disabled_skip_until and pad2 else _fd_prefix_sha256(fd,disabled_skip_until,deadline=deadline)
        else:
            agy_dis_fsize=pad1 if prev_agy_dis_inc else 0
            agy_dis_sha=pad2 if prev_agy_dis_inc else ''
        if same and previous.get('agy_cold_gap_scan') is True and isinstance(previous.get('agy_cold_spans'),list):
            for raw_asp in previous['agy_cold_spans'][-256:]:
                if isinstance(raw_asp,list) and len(raw_asp)==2 and isinstance(raw_asp[0],int) and(not isinstance(raw_asp[0],bool)) and isinstance(raw_asp[1],int) and(not isinstance(raw_asp[1],bool)) and(0<=raw_asp[0]<raw_asp[1]<=prev_offset) and(raw_asp[1]-raw_asp[0]<=1024*1024):
                    acs5.append([raw_asp[0],raw_asp[1]])
        win_start=max(0,info.st_size-read_bound)
        data=_read_range(fd,win_start,info.st_size)
        if win_start>0:
            cut=data.find(b'\n')
            if cut<0:
                thu=True
                data=b''
            else:
                (data,win_start)=(data[cut+1:],win_start+cut+1)
        if not thu and win_start>prev_offset:
            (gap_agy_entries,gas,gac)=_scan_agy_gap_onboard_entries(fd,prev_offset,win_start,deadline=deadline)
        elif not thu:
            gas=win_start
        if acs5 and(not thu):
            for(sp_s,sp_e) in acs5:
                sp_bytes=_read_range(fd,sp_s,sp_e).strip()
                if sp_bytes.startswith(b'{') and sp_bytes.endswith(b'}'):
                    try:
                        sp_ent=json.loads(sp_bytes)
                    except(ValueError,RecursionError):
                        sp_ent=None
                    if isinstance(sp_ent,dict):
                        pac.append((sp_s,sp_e,sp_ent))
    except OSError:
        return None
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    rab=bool(same and prev_offset==0 and(reverify_agy_floor>0))
    completed=[str(x) for x in previous.get('completed',[])][-MAX_COMPLETED_TEST_IDS:] if isinstance(previous.get('completed'),list) else[]
    pending_tasks={str(k):_coerce_command_metadata(v) for(k,v) in previous.get('pending_tasks',{}).items() if isinstance(v,Mapping)} if same and(not rab) and(not identity_changed) and isinstance(previous.get('pending_tasks'),Mapping) else {}
    seen_bound_uuid=str(previous.get('seen_bound_uuid') or '') if not identity_changed and(not rab) else ''
    foreign_tainted=bool(previous.get('foreign_tainted')) if not identity_changed and(not rab) else False
    scan_incomplete=bool(same and(not rab) and(not identity_changed) and(previous.get('scan_incomplete') is True))
    rpa9=previous.get('last_target_bind_ts') if not identity_changed and(not rab) else None
    last_target_bind_ts:float|None=float(rpa9) if isinstance(rpa9,(int,float)) and(not isinstance(rpa9,bool)) else None
    rpa3=previous.get('auto_origin_cmd_cutoff_ts') if not identity_changed and(not rab) else None
    agy_auto_origin_cmd_cutoff_ts:float|None=float(rpa3) if isinstance(rpa3,(int,float)) and(not isinstance(rpa3,bool)) else None
    awaiting_in_delta_bind=bool(identity_changed or(not rab and previous.get('awaiting_in_delta_bind') is True))
    iac=bool(not same or(prev_offset==0 and reverify_agy_floor==0) or previous.get('agy_cold_gap_scan') is True)
    established_cursor=bool(same and(prev_offset>0 or reverify_agy_floor>0) and(not iac))
    initial_agy_auto_scan=bool(prev_offset==0 and reverify_agy_floor==0 or not same or identity_changed or bool(previous.get('agy_cold_gap_scan') is True))
    ever_active_under_target=bool(not awaiting_in_delta_bind and(not foreign_tainted) and((prev_offset>0 or reverify_agy_floor>0) and same and(not identity_changed) or(bool(target_agent_uuid and target_client_session_id) and seen_bound_uuid==f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}')))
    asi=0
    turn_noid_occ:dict[str,int]={}
    cur_noid_tfp=''
    agy_user_turn_ord=0
    if established_cursor and(not rab) and(not identity_changed):
        rsu11=previous.get('agy_user_turn_ord',0)
        if isinstance(rsu11,int) and(not isinstance(rsu11,bool)) and(rsu11>=0):
            agy_user_turn_ord=rsu11
        rsn13=previous.get('turn_noid_fp')
        if isinstance(rsn13,str):
            cur_noid_tfp=rsn13
        rsn=previous.get('turn_noid_occ')
        if isinstance(rsn,Mapping):
            for(nk,nv) in list(rsn.items())[-64:]:
                if isinstance(nk,str) and nk and isinstance(nv,int) and(not isinstance(nv,bool)) and(nv>0):
                    turn_noid_occ[nk]=nv
    elif established_cursor and(not rab):
        rsu=previous.get('agy_user_turn_ord',0)
        if isinstance(rsu,int) and(not isinstance(rsu,bool)) and(rsu>=0):
            agy_user_turn_ord=rsu
    acs=bool(same and previous.get('agy_cold_gap_scan') is True and(previous.get('agy_cold_saw_boundary') is True))
    prior_in_tx_bind=bool(established_cursor and(not rab) and(not identity_changed) and(not foreign_tainted) and(previous.get('post_in_tx_bind') is True))
    max_corrupt_offset:int|None=win_start-1 if gac else None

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
        if not subagent_agy_map:
            return False
        req_c=str(ob_meta.get('requested_csid') or '').strip()
        return bool(req_c and _csid_sha(req_c) in subagent_agy_map)

    def _is_ignored_agy_subagent_bind(ent:Mapping[str,Any],ob_meta:Mapping[str,str])->bool:
        if not subagent_agy_map:
            return False
        tool_s=str(ob_meta.get('tool') or '')
        req_c=str(ob_meta.get('requested_csid') or '').strip()
        req_sha_a=_csid_sha(req_c)
        if ent.get('status') not in {'RUNNING','ERROR'} and(not ent.get('error')) and _extract_onboard_response_from_generic_detailed(ent,transcript_path,fallback_csid='',allow_bound_identity=tool_s=='bind_session')[1]:
            return False
        unc_a=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=False,tool_hint=tool_s)
        resp_sha_a=_csid_sha(str(unc_a.get('client_session_id') or '')) if unc_a is not None else ''
        resp_u_a=str(unc_a.get('uuid') or '').strip() if unc_a is not None else ''
        if req_sha_a:
            exp_sub_ua=subagent_agy_map.get(req_sha_a)
            if not exp_sub_ua:
                return False
            if unc_a is not None:
                return bool(resp_sha_a==req_sha_a and resp_u_a==exp_sub_ua)
            emp_a=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=True,tool_hint=tool_s)
            return bool(emp_a is None or str(emp_a.get('uuid') or '').strip()==exp_sub_ua)
        return bool(unc_a is not None and resp_sha_a in subagent_agy_map and(resp_u_a==subagent_agy_map[resp_sha_a]))

    def _agy_rebind_has_csid_mismatch(ent:Mapping[str,Any],*,tool_n:str,requested_csid:str,parsed_info:Mapping[str,Any]|None)->bool:
        if tool_n not in {'bind_session','identity'} or not requested_csid or ent.get('status') in {'RUNNING','ERROR'} or ent.get('error'):
            return False
        unc_r=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid='',allow_empty_csid=False,tool_hint=tool_n)
        if unc_r is not None and(not unc_r.get('_non_binding')):
            exp_c_r=str(unc_r.get('client_session_id') or '').strip()
            if exp_c_r and exp_c_r!=requested_csid:
                return True
        if parsed_info is not None and(not parsed_info.get('_non_binding')):
            p_c_r=str(parsed_info.get('client_session_id') or '').strip()
            if p_c_r and p_c_r!=requested_csid:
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
                return(None,False)
        if _is_ignored_agy_subagent_bind(ent,ob_meta):
            return(None,False)
        tool_n=str(ob_meta.get('tool') or '')
        is_rebind=tool_n in {'bind_session','identity'}
        fb_csid=str(ob_meta.get('requested_csid') or '').strip() if is_rebind else ''
        resp_info=_extract_valid_agy_binding_response(ent,transcript_path,fallback_csid=fb_csid,allow_empty_csid=is_rebind,tool_hint=tool_n)
        if not is_uuid_ro_ob and ent.get('status') not in {'RUNNING','ERROR'} and(not ent.get('error')) and(_agy_rebind_has_csid_mismatch(ent,tool_n=tool_n,requested_csid=fb_csid,parsed_info=resp_info) or(resp_info is None and _extract_onboard_response_from_generic_detailed(ent,transcript_path,fallback_csid=fb_csid,allow_bound_identity=tool_n=='bind_session')[1])):
            foreign_tainted=True
            scan_incomplete=True
            pending_tasks.clear()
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
            if stop_when_empty and(not p_ob) and(not p_gov):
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
                g_idx=0
                p_step=None
                exp_stepless=False
                if stop_when_empty:
                    break
                ob_map=_agy_driver_onboard_call_meta(s_ent)
                for(ob_i,ob_m) in ob_map.items():
                    p_ob[str(ob_i)]=ob_m
                raw_c=s_ent.get('tool_calls')
                if isinstance(raw_c,list) and(target_client_session_id or target_agent_uuid):
                    for(g_i,g_c) in enumerate(raw_c):
                        if isinstance(g_c,Mapping):
                            (is_g_s,sent_c_s,auto_c_s)=_agy_governance_call_sent_csid(g_c)
                            if is_g_s:
                                g_cid_s=str(g_c.get('id') or g_c.get('toolUseId') or '').strip()
                                g_suf_s=_agy_extract_planner_gov_tool_suffix(g_c)
                                p_gov[str(g_i)]=(sent_c_s,auto_c_s,g_cid_s,g_suf_s)
                if p_ob or p_gov:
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
                continue
            if(p_ob or p_gov or p_step is not None or exp_stepless) and s_type in('GENERIC','SYSTEM_MESSAGE'):
                if exp_stepless:
                    exp_stepless=False
                    if s_type!='GENERIC' or c_step is not None:
                        if _has_binding_ob(p_ob):
                            foreign_tainted=True
                            sl_target_batch_id=0
                            pending_tasks.clear()
                        p_ob={}
                        p_gov={}
                elif p_step is None or c_step!=p_step+1:
                    if _has_binding_ob(p_ob):
                        foreign_tainted=True
                        sl_target_batch_id=0
                        pending_tasks.clear()
                    p_ob={}
                    p_gov={}
                    p_step=None
                else:
                    p_step=c_step
            if s_type=='GENERIC':
                ob_m=p_ob.pop(str(g_idx),None)
                gov_m=p_gov.pop(str(g_idx),None)
                g_idx+=1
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
                if gov_m is not None and sl_resp_info is None and(s_ent.get('status') not in {'RUNNING','ERROR'}) and(not s_ent.get('error')):
                    if _check_agy_pre_cutoff_foreign_gov(s_ent,gov_m[0],obs_inj_sl):
                        continue
                if gov_m is not None and sl_resp_info is None and target_client_session_id and(not(foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))) and(s_ent.get('status') not in {'RUNNING','ERROR'}) and(not s_ent.get('error')):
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
    if thu:
        return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':prev_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':bool(same and previous.get('agy_cold_gap_scan') is True),'agy_cold_saw_boundary':acs,'agy_cold_spans':acs5,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':agy_auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    if pac:
        gap_agy_entries=pac+gap_agy_entries
    if gac:
        scan_incomplete=True
        pending_tasks.clear()
        acs5=[]
    pag=bool(win_start>prev_offset and gas<win_start)
    if pag and iac:
        cold_entries=list(gap_agy_entries)
        cold_next_offset=gas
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
        pbi12:int|None=None
        for(p_i,(_ps,_pe,p_ent)) in enumerate(cold_entries):
            pt=p_ent.get('type')
            if pt=='USER_INPUT' or(pt=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(p_ent)):
                pbi12=p_i
        if pbi12 is not None:
            if not ignore_pre_turn_binds:
                (pre_b_ob,_pb1,_pb2,_pb3)=_scan_agy_binding_slice(cold_entries[:pbi12+1])
                if pre_b_ob:
                    foreign_tainted=True
                    pending_tasks.clear()
            acs=True
            kept_post_b=cold_entries[pbi12+1:]
        else:
            kept_post_b=cold_entries
        loi:int|None=None
        for(ov_i,ov_item) in enumerate(kept_post_b):
            if not(0<=ov_item[0]<ov_item[1]<=cold_next_offset and ov_item[1]-ov_item[0]<=1024*1024):
                loi=ov_i
        if loi is not None:
            cut_ov=loi+1
            while cut_ov<len(kept_post_b) and kept_post_b[cut_ov][2].get('type') in('GENERIC','SYSTEM_MESSAGE'):
                cut_ov+=1
            if not ignore_pre_turn_binds:
                (ov_ob,_ov1,_ov2,_ov3)=_scan_agy_binding_slice(kept_post_b[:cut_ov])
                if ov_ob:
                    foreign_tainted=True
                    pending_tasks.clear()
            kept_post_b=kept_post_b[cut_ov:]
        valid_post_b=[item for item in kept_post_b if 0<=item[0]<item[1]<=cold_next_offset and item[1]-item[0]<=1024*1024]
        mca=256
        if len(valid_post_b)>mca:
            cut_idx=len(valid_post_b)-mca
            while cut_idx<len(valid_post_b) and valid_post_b[cut_idx][2].get('type') in('GENERIC','SYSTEM_MESSAGE'):
                cut_idx+=1
            epb=valid_post_b[:cut_idx]
            valid_post_b=valid_post_b[cut_idx:]
            if epb and(not ignore_pre_turn_binds):
                (ev_ob,_ev1,_ev2,_ev3)=_scan_agy_binding_slice(epb)
                if ev_ob:
                    foreign_tainted=True
                    pending_tasks.clear()
        ncs=[[s_k,e_k] for(s_k,e_k,_) in valid_post_b]
        return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':cold_next_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':True,'agy_cold_saw_boundary':acs,'agy_cold_spans':ncs,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':agy_auto_origin_cmd_cutoff_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
    if pag and established_cursor:
        end=gas
        decoded_with_spans:list[tuple[int,int,Mapping[str,Any]]]=[item for item in gap_agy_entries if item[1]>prev_offset and(not(item[2].get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(item[2])))]
    else:
        if data:
            last_nl=data.rfind(b'\n')
            if last_nl<0 and(not gap_agy_entries) and(not iac):
                return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':prev_offset if same else win_start,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':False,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
            if last_nl<0:
                end=win_start
                cb=b''
            else:
                end=win_start+last_nl+1
                cb=data[:last_nl+1]
        else:
            end=win_start
            cb=b''
        if established_cursor and prev_offset>=end:
            return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':prev_offset,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':False,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':False,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
        raw_lines=cb.split(b'\n')[:-1] if cb else[]
        pc=win_start
        all_decoded_with_spans:list[tuple[int,int,dict[str,Any]]]=[]
        for rline in raw_lines:
            ls=pc
            pc+=len(rline)+1
            if not rline.strip():
                continue
            try:
                ent=json.loads(rline)
            except(ValueError,RecursionError):
                if not established_cursor or pc>prev_offset:
                    max_corrupt_offset=ls if max_corrupt_offset is None else max(max_corrupt_offset,ls)
                continue
            if isinstance(ent,dict):
                all_decoded_with_spans.append((ls,pc,ent))
            elif not established_cursor or pc>prev_offset:
                max_corrupt_offset=ls if max_corrupt_offset is None else max(max_corrupt_offset,ls)
        if max_corrupt_offset is not None:
            scan_incomplete=True
            pending_tasks.clear()
        contiguous_gap_suffix:list[tuple[int,int,dict[str,Any]]]=[]
        if gap_agy_entries and all_decoded_with_spans and(max_corrupt_offset is None):
            nts=_step_int(all_decoded_with_spans[0][2])
            if nts is not None:
                rc:list[tuple[int,int,dict[str,Any]]]=[]
                ep=nts-1
                for g_item in reversed(gap_agy_entries):
                    g_step=_step_int(g_item[2])
                    if g_step is not None and g_step==ep:
                        rc.append(g_item)
                        ep-=1
                    else:
                        break
                if rc:
                    rc.reverse()
                    contiguous_gap_suffix=rc
        ct=contiguous_gap_suffix+list(all_decoded_with_spans)
        sl=[json.dumps(item[2],separators=(',',':')).encode('utf-8') for item in contiguous_gap_suffix]+raw_lines
        sts14=contiguous_gap_suffix[0][0]>0 if contiguous_gap_suffix else win_start>0
        (te,fs,_bs,rb,cog)=_agy_current_turn_slice_detailed(sl,truncated_at_start=sts14)
        if te:
            tsp=max(0,len(ct)-len(te))
            decoded_with_spans=list(ct[tsp:])
        else:
            tsp=len(ct)
            decoded_with_spans=[]
        lbp:int|None=None
        for(idx,(_as,_ae,ent)) in enumerate(decoded_with_spans):
            if ent.get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(ent):
                lbp=idx
        lgb:int|None=None
        for(g_i,(_gs,_ge,g_ent)) in enumerate(gap_agy_entries):
            gt=g_ent.get('type')
            if gt=='USER_INPUT' or(gt=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(g_ent)):
                lgb=g_i
        rbv=bool((prev_offset==0 or(iac and(not acs))) and gas>=win_start)
        crl=bool(not cog and(not gac) and(gas>=win_start) and(established_cursor or lgb is not None or acs or rbv))
        if(cog or not(fs or rb)) and lbp is None:
            if crl:
                if established_cursor:
                    decoded_with_spans=[item for item in gap_agy_entries if item[1]>prev_offset and(not(item[2].get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(item[2])))]+list(all_decoded_with_spans)
                elif lgb is not None:
                    decoded_with_spans=list(gap_agy_entries[lgb+1:])+list(all_decoded_with_spans)
                else:
                    decoded_with_spans=list(gap_agy_entries)+list(all_decoded_with_spans)
            else:
                if not ignore_pre_turn_binds:
                    us=[it for it in list(gap_agy_entries)+list(all_decoded_with_spans) if not established_cursor or it[1]>prev_offset]
                    (unrec_ob,_ugi,_ups,_ues)=_scan_agy_binding_slice(us)
                    if unrec_ob:
                        foreign_tainted=True
                        pending_tasks.clear()
                if cog:
                    pending_tasks.clear()
                if established_cursor:
                    return([],_with_agy_disabled_meta({'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':end,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':False,'completed':completed,'pending_tasks':pending_tasks,'awaiting_in_delta_bind':False,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}))
                return None
        elif lbp is not None:
            decoded_with_spans=decoded_with_spans[lbp+1:]
        elif fs and(not cog):
            ws:list[tuple[int,int,Mapping[str,Any]]]=[]
            k=tsp-1
            while k>=0 and ct[k][2].get('type')=='SYSTEM_MESSAGE':
                if _is_agy_stop_hook_block(ct[k][2]):
                    break
                ws.append(ct[k])
                k-=1
            if ws:
                ws.reverse()
                decoded_with_spans=ws+decoded_with_spans
        if established_cursor and(not(not(fs or rb) and lbp is None and crl)):
            first_cur_start=decoded_with_spans[0][0] if decoded_with_spans else end
            combined_for_carry=list(gap_agy_entries)+list(all_decoded_with_spans) if win_start>prev_offset else list(all_decoded_with_spans)
            carryover=[item for item in combined_for_carry if item[1]>prev_offset and item[0]<first_cur_start and(not(item[2].get('type')=='SYSTEM_MESSAGE' and _is_agy_stop_hook_block(item[2])))]
            if carryover:
                decoded_with_spans=carryover+decoded_with_spans
        first_slice_start=decoded_with_spans[0][0] if decoded_with_spans else end
        combined_pre_candidates=list(gap_agy_entries)+list(all_decoded_with_spans) if win_start>prev_offset or bool(pac) else list(all_decoded_with_spans)
        psu=[item for item in combined_pre_candidates if item[0]<first_slice_start and(not established_cursor or item[1]>prev_offset)]
        if psu and(not ignore_pre_turn_binds):
            (lpo,_lgi,_lps,_les)=_scan_agy_binding_slice(list(psu))
            if lpo:
                foreign_tainted=True
                pending_tasks.clear()
    seen=set(completed)
    i:list[dict[str,Any]]=[]
    pb:dict[str,dict[str,Any]]={}
    pob:dict[str,dict[str,str]]={}
    pgb:dict[str,tuple[str,bool]]={}
    eaf=max(prev_offset,reverify_agy_floor) if established_cursor else 0
    icf=eaf if established_cursor else decoded_with_spans[0][0] if decoded_with_spans else win_start
    bps=icf
    bps7:dict[str,Any]={'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'turn_noid_occ':dict(turn_noid_occ),'turn_noid_fp':cur_noid_tfp,'agy_user_turn_ord':agy_user_turn_ord,'post_in_tx_bind':prior_in_tx_bind}
    gi=0
    pbi=0
    tbb=0
    uno:int|None=None
    bet=False
    bpc:float|None=None
    imt=''
    aks=list(gap_agy_entries)+list(all_decoded_with_spans) if not(pag and established_cursor) else list(gap_agy_entries)
    fmo=decoded_with_spans[0][0] if decoded_with_spans else end
    pbi4:tuple[int,int,Mapping[str,Any]]|None=None
    puc=0
    for cand_sp in aks:
        if cand_sp[0]>=fmo:
            break
        if cand_sp[2].get('type')=='USER_INPUT':
            pbi4=cand_sp
            puc+=1
    if not established_cursor or rab:
        agy_user_turn_ord=puc
        bps7['agy_user_turn_ord']=agy_user_turn_ord
    if pbi4 is not None:
        imt=_agy_span_turn_fp(pbi4[2],pbi4[0],_step_int(pbi4[2]))
    elif fmo==0 or(aks and aks[0][0]==0):
        imt=_agy_span_turn_fp(None,0,None)
    mrb:dict[str,dict[str,int]]={}
    if agy_pretool_records:
        mst=imt
        for(_ms,_me,m_pre) in decoded_with_spans:
            mtp_p=m_pre.get('type')
            if mtp_p=='USER_INPUT':
                mst=_agy_span_turn_fp(m_pre,_ms,_step_int(m_pre))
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
                                mtmap=mrb.setdefault(mst,{})
                                mtmap[msf_p]=mtmap.get(msf_p,0)+1

    def _agy_user_prompt_hash(u_ent:Mapping[str,Any]|None)->str:
        if u_ent is None:
            return 'none'
        stripped_u={k:u_ent[k] for k in('type','user_input','content','query','text','items') if k in u_ent}
        return hashlib.sha256(json.dumps(stripped_u,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()[:12]
    imp=_agy_user_prompt_hash(pbi4[2]) if pbi4 is not None else 'none'
    mtf=imt
    if established_cursor and cur_noid_tfp and imt and(cur_noid_tfp!=imt):
        turn_noid_occ={}
        cur_noid_tfp=imt
    elif not cur_noid_tfp:
        cur_noid_tfp=imt
    mtp=imp
    mcp:set[int]=set()
    mll:int|None=None
    mbp10:int|None=None
    mbp:int|None=None
    pbs:int|None=None
    esb=False
    pe=icf
    bod=False
    rac:list[list[int]]=[]
    for(dec_idx,(abs_start,abs_end,entry)) in enumerate(decoded_with_spans):
        if deadline is not None and time.monotonic()>=deadline:
            bod=True
            if iac:
                rac=[[s_r,e_r] for(s_r,e_r,_) in decoded_with_spans[dec_idx:] if e_r<=prev_offset]
            break
        step_type=entry.get('type')
        curr_step=_step_int(entry)
        if step_type=='USER_INPUT':
            if uno is not None:
                uno=None
                pending_tasks.clear()
            if not established_cursor or rab or abs_end>eaf:
                agy_user_turn_ord+=1
            mtf=_agy_span_turn_fp(entry,abs_start,curr_step)
            mtp=_agy_user_prompt_hash(entry)
            if not established_cursor or abs_end>eaf or mtf!=cur_noid_tfp:
                turn_noid_occ={}
                cur_noid_tfp=mtf
        pml=mll
        if curr_step is not None:
            mll=curr_step
        if step_type=='PLANNER_RESPONSE':
            pbi+=1
            mbp10=pml
            mbp=curr_step
            if _has_binding_ob(pob) and(not established_cursor or abs_end>prev_offset):
                foreign_tainted=True
                tbb=0
                i.clear()
                pending_tasks.clear()
            pb={}
            pob={}
            pgb={}
            bet=False
            bpc=_parse_entry_timestamp(entry.get('created_at') or entry.get('timestamp'))
            gi=0
            pbs=None
            esb=False
            if established_cursor and abs_end<=prev_offset:
                continue
            bps=abs_start
            bps7={'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'turn_noid_occ':dict(turn_noid_occ),'turn_noid_fp':cur_noid_tfp,'agy_user_turn_ord':agy_user_turn_ord,'post_in_tx_bind':bool((tbb>0 or prior_in_tx_bind) and(not foreign_tainted))}
            om17=_agy_driver_onboard_call_meta(entry)
            for(ob_idx,ob_meta) in om17.items():
                pob[str(ob_idx)]=ob_meta
            raw_calls=entry.get('tool_calls')
            if isinstance(raw_calls,list) and(target_client_session_id or target_agent_uuid):
                for(g_i,g_call) in enumerate(raw_calls):
                    if isinstance(g_call,Mapping):
                        (is_g,sent_c,auto_c)=_agy_governance_call_sent_csid(g_call)
                        if is_g:
                            g_cid_m=str(g_call.get('id') or g_call.get('toolUseId') or '').strip()
                            g_suf_m=_agy_extract_planner_gov_tool_suffix(g_call)
                            pgb[str(g_i)]=(sent_c,auto_c,g_cid_m,g_suf_m)
            htc=bool(pob or pgb)
            if isinstance(raw_calls,list):
                for(idx,call) in enumerate(raw_calls):
                    if not isinstance(call,dict) or str(call.get('name') or '').strip()!='run_command':
                        continue
                    args=call.get('args') if isinstance(call.get('args'),Mapping) else {}
                    cmd_val=_unwrap_agy_arg_string(args.get('CommandLine'))
                    if isinstance(cmd_val,str) and cmd_val.strip():
                        htc=True
                        if _TEST_PREFILTER.search(cmd_val[:MAX_HEREDOC_INPUT_CHARS]):
                            (cmd_cwd,ccb)=_resolve_agy_run_command_cwd(args,agy_cwd,acb)
                            em=extract_command_metadata(cmd_val,cwd=cmd_cwd,cwd_unknown=ccb,require_cwd_for_scope=True)
                            em['_raw_cmd_sig']=hashlib.sha256(cmd_val.encode('utf-8')).hexdigest()[:16]
                            cci=str(call.get('id') or call.get('toolUseId') or '').strip()
                            if cci:
                                em['_call_id']=cci
                            pb[str(idx)]=em
            if htc:
                if curr_step is not None:
                    pbs=curr_step
                elif isinstance(raw_calls,list) and len(raw_calls)==1:
                    esb=True
                else:
                    if _has_binding_ob(pob):
                        foreign_tainted=True
                        i.clear()
                        pending_tasks.clear()
                    pb={}
                    pob={}
                    pgb={}
            if not pb and(not _has_binding_ob(pob)) and(not pgb) and(abs_end>pe):
                pe=abs_end
            continue
        if(pb or pob or pgb or(pbs is not None) or esb) and step_type in('GENERIC','SYSTEM_MESSAGE'):
            if esb:
                esb=False
                if step_type!='GENERIC' or curr_step is not None:
                    if _has_binding_ob(pob):
                        foreign_tainted=True
                        i.clear()
                        pending_tasks.clear()
                    pb={}
                    pob={}
                    pgb={}
            elif pbs is None or curr_step!=pbs+1:
                if _has_binding_ob(pob):
                    foreign_tainted=True
                    i.clear()
                    pending_tasks.clear()
                pb={}
                pob={}
                pgb={}
                pbs=None
            else:
                pbs=curr_step
        if step_type=='GENERIC':
            sks=str(gi)
            om=pob.pop(sks,None)
            gov_meta=pgb.pop(sks,None)
            cmd_meta=pb.pop(sks,None)
            gi+=1
            oim=''
            if gov_meta is not None and gov_meta[1] and(not gov_meta[0]) and agy_pretool_records:
                sf_mn=gov_meta[3].casefold()
                mn_tmap=mrb.get(mtf,{})
                rk_mn=mn_tmap.get(sf_mn,1) if not gov_meta[2] else 1
                oim=_match_agy_pretool_injected_csid(agy_pretool_records,call_id=gov_meta[2],tool=gov_meta[3],prev_logged_step=mbp10,planner_step=mbp,generic_step=curr_step,consumed_indices=mcp,turn_fp=mtf,remaining_idless_for_tool=rk_mn)
                if not gov_meta[2] and sf_mn in mn_tmap:
                    mn_tmap[sf_mn]=max(0,rk_mn-1)
            if abs_end<=eaf and(not rab):
                continue
            ori:dict[str,Any]|None=None
            if om is not None:
                irm=om.get('readonly_lookup')=='1'
                iur=om.get('uuid_only_lookup')=='1'
                ism=_is_agy_subagent_req(om)
                if entry.get('status')=='RUNNING':
                    if not irm and(not ism):
                        foreign_tainted=True
                        prior_in_tx_bind=False
                        tbb=0
                        i.clear()
                        pending_tasks.clear()
                    elif not iur and(not ism):
                        if uno is None:
                            uno=bps
                        pending_tasks.clear()
                else:
                    oms15=False
                    oms:str|None=None
                    if entry.get('status')!='ERROR' and(not entry.get('error')):
                        (oms15,oms)=_read_agy_full_spilled_text(str(entry.get('content') or ''),transcript_path)
                    if oms15 and oms is None:
                        if not iur and(not ism):
                            foreign_tainted=True
                            scan_incomplete=True
                            tbb=0
                            i.clear()
                            pending_tasks.clear()
                    elif not _is_ignored_agy_subagent_bind(entry,om):
                        ob_tool=str(om.get('tool') or '')
                        iar=ob_tool in {'bind_session','identity'}
                        fac=str(om.get('requested_csid') or '').strip() if iar else ''
                        ori=_extract_valid_agy_binding_response(entry,transcript_path,fallback_csid=fac,allow_empty_csid=iar,tool_hint=ob_tool)
                        moc=bool(not iur and entry.get('status') not in {'RUNNING','ERROR'} and(not entry.get('error')) and(_agy_rebind_has_csid_mismatch(entry,tool_n=ob_tool,requested_csid=fac,parsed_info=ori) or(ori is None and _extract_onboard_response_from_generic_detailed(entry,transcript_path,fallback_csid=fac,allow_bound_identity=ob_tool=='bind_session')[1])))
                        if moc:
                            ori=None
                            foreign_tainted=True
                            scan_incomplete=True
                            tbb=0
                            i.clear()
                            pending_tasks.clear()
                        (_ob_st,ob_end_ts)=_extract_agy_step_start_and_end_ts(entry,str(entry.get('content') or ''))
                        rmo=_extract_agy_step_timestamp_iso(entry)
                        moh='.' in rmo or ',' in rmo
                        spa=bool(moc or(irm and(not _response_created_new_identity(ori))))
                        if not spa and _predates_auto_origin_cutoff(ob_end_ts,moh,is_auto_origin=is_auto_origin,refusal_cutoff_ts=refusal_cutoff_ts,last_target_bind_ts=last_target_bind_ts,initial_auto_scan=initial_agy_auto_scan):
                            if ori is None:
                                spa=True
                            else:
                                cand_m_u=str((ori or {}).get('uuid') or(ori or {}).get('agent_uuid') or '').strip()
                                cand_m_c=str((ori or {}).get('client_session_id') or '').strip()
                                if not(target_agent_uuid and cand_m_u==target_agent_uuid and(not target_client_session_id or cand_m_c==target_client_session_id)):
                                    i.clear()
                                    pending_tasks.clear()
                                    if refusal_cutoff_ts is not None:
                                        eff_m_cut=refusal_cutoff_ts+1e-06 if initial_agy_auto_scan and refusal_cutoff_ts==math.floor(refusal_cutoff_ts) else refusal_cutoff_ts
                                        agy_auto_origin_cmd_cutoff_ts=eff_m_cut if agy_auto_origin_cmd_cutoff_ts is None else max(agy_auto_origin_cmd_cutoff_ts,eff_m_cut)
                                    spa=True
                        if not spa:
                            was_agy_tainted=foreign_tainted
                            waa=awaiting_in_delta_bind
                            hmp=bool((seen_bound_uuid or ever_active_under_target) and(not foreign_tainted))
                            (changed,foreign_tainted,seen_bound_uuid,confirmed)=_apply_slot_binding_event(ori,tool=om['tool'],prior_seen_uuid=seen_bound_uuid,target_agent_uuid=target_agent_uuid,target_client_session_id=target_client_session_id,prior_tainted=foreign_tainted,legacy_identity_resume=om.get('legacy_identity_resume')=='1')
                            emb=bool(confirmed and(changed or was_agy_tainted or waa or(not hmp and(bind_ts is None or(ob_end_ts is not None and bind_ts>=ob_end_ts)))))
                            if foreign_tainted:
                                tbb=0
                            if changed or emb:
                                pending_tasks.clear()
                            if changed or(emb and(not was_agy_tainted or not ever_active_under_target)):
                                i.clear()
                            if emb and ob_end_ts is not None:
                                last_target_bind_ts=ob_end_ts if last_target_bind_ts is None else max(last_target_bind_ts,ob_end_ts)
                            if confirmed:
                                uno=None
                                ever_active_under_target=True
                                if emb:
                                    bet=True
                                    tbb=pbi
                                awaiting_in_delta_bind=False
                                if max_corrupt_offset is None or abs_start>max_corrupt_offset:
                                    scan_incomplete=False
            if gov_meta is not None and _csid_sha(gov_meta[0]) in subagent_agy_map:
                gov_meta=None
            pcg=False
            if gov_meta is not None and ori is None and(entry.get('status') not in {'RUNNING','ERROR'}) and(not entry.get('error')):
                pcg=_check_agy_pre_cutoff_foreign_gov(entry,gov_meta[0],oim,i)
            if not pcg and gov_meta is not None and(ori is None) and target_client_session_id and(not(foreign_tainted and seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))) and(entry.get('status') not in {'RUNNING','ERROR'}) and(not entry.get('error')):
                (dao,_asb)=_extract_agy_generic_dead_binding_objs(entry,transcript_path)
                if om is None and(not dao) and(not _asb) and(not awaiting_in_delta_bind) and(scan_incomplete and(not foreign_tainted) or(foreign_tainted and(not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG))) or uno is not None):
                    (exp_c_ok,auto_c_ok,_gco,_gso)=gov_meta
                    ag_raw_c=str(entry.get('content') or '')
                    (_ag_sp,aft)=_read_agy_full_spilled_text(ag_raw_c,transcript_path)
                    act=aft if _ag_sp and aft is not None else ag_raw_c
                    same_b_ok=bool(tbb>0 and pbi==tbb)
                    in_m_ok=exp_c_ok==target_client_session_id if exp_c_ok else bool(auto_c_ok and oim and(oim==target_client_session_id) and(not same_b_ok))
                    if _is_positive_target_gov_response(act,target_agent_uuid=target_agent_uuid,target_csid=target_client_session_id,input_matched_target_csid=in_m_ok):
                        uno=None
                        if foreign_tainted and(not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG)):
                            foreign_tainted=False
                            seen_bound_uuid=f'{target_agent_uuid}:{_pair_csid_token(target_client_session_id)}' if target_agent_uuid else seen_bound_uuid
                            ever_active_under_target=True
                            i.clear()
                            pending_tasks.clear()
                            (_ag_st,ag_ok_ts)=_extract_agy_step_start_and_end_ts(entry,ag_raw_c)
                            if ag_ok_ts is not None:
                                last_target_bind_ts=ag_ok_ts if last_target_bind_ts is None else max(last_target_bind_ts,ag_ok_ts)
                        if scan_incomplete and(not foreign_tainted) and(max_corrupt_offset is None or abs_start>max_corrupt_offset):
                            scan_incomplete=False
                if dao:
                    try:
                        from stale_binding import classify_dead_binding_response as _agy_cls_dead
                    except Exception:
                        _agy_cls_dead=None
                    if _agy_cls_dead is not None:
                        (exp_c,auto_c,_g_cid_m,_g_suf_m)=gov_meta
                        if not _agy_refusal_predates_target_bind(entry,exp_c):
                            sba=bool(tbb>0 and pbi==tbb)
                            in_match=exp_c==target_client_session_id if exp_c else bool(auto_c and oim and(oim==target_client_session_id) and(not foreign_tainted) and(not sba))
                            for d_obj in dao:
                                if _agy_cls_dead(d_obj,cached_csid=target_client_session_id,input_matches_cached_csid=in_match) is not None:
                                    foreign_tainted=True
                                    if not seen_bound_uuid.endswith(_EVICTION_TAINT_TAG):
                                        seen_bound_uuid=f'{seen_bound_uuid}{_EVICTION_TAINT_TAG}'
                                    tbb=0
                                    pending_tasks.clear()
                                    break
            if abs_end<=eaf or uno is not None:
                continue
            if not cmd_meta or entry.get('status')=='ERROR' or entry.get('error'):
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            content=str(entry.get('content') or '')
            (rss,step_ts)=_extract_agy_step_start_and_end_ts(entry,content)
            sst=rss if rss is not None else bpc
            ec=bind_ts
            for eac in(last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts):
                if eac is not None:
                    ec=eac if ec is None else max(ec,eac)
            dai=bool((tbb>0 and pbi>tbb or(tbb==0 and prior_in_tx_bind and(not foreign_tainted))) and(not bet))
            sto=not bet and(ec is None or(sst is not None and sst>=ec) or(dai and sst is None and(step_ts is None or step_ts>=ec)))
            pbp=not bet and(not awaiting_in_delta_bind or(bind_ts is not None and sst is not None and(sst>=bind_ts)))
            bg_match=_AGY_BG_TASK_RE.match(_strip_agy_step_timestamps(content))
            if bg_match:
                task_id=bg_match.group(1).rstrip('.,;:)')
                if(skip_watermark_only or bps<disabled_skip_until or abs_start<disabled_skip_until) and task_id.startswith(f'{raw_session_id}/task-'):
                    dbk=hashlib.sha256(f'bg:{task_id}'.encode('utf-8')).hexdigest()
                    if dbk not in seen:
                        seen.add(dbk)
                        completed.append(dbk)
                elif not skip_watermark_only and bps>=disabled_skip_until and(abs_start>=disabled_skip_until) and(not foreign_tainted) and(not scan_incomplete) and pbp and sto and task_id.startswith(f'{raw_session_id}/task-'):
                    bg_meta=dict(cmd_meta)
                    if sst is not None:
                        bg_meta['launch_ts']=sst
                    elif dai and ec is not None:
                        bg_meta['launch_ts']=ec
                    pending_tasks[task_id]=bg_meta
                    while len(pending_tasks)>MAX_PENDING_TASKS:
                        pending_tasks.pop(next(iter(pending_tasks)))
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            if entry.get('status')=='RUNNING':
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            rci=cmd_meta.pop('_call_id',None)
            rcs=cmd_meta.pop('_raw_cmd_sig',None)
            if isinstance(rcs,str) and rcs:
                meta_hash=rcs
            else:
                meta_sig=json.dumps(cmd_meta,sort_keys=True,separators=(',',':'))
                meta_hash=hashlib.sha256(meta_sig.encode('utf-8')).hexdigest()[:16]
            ch=hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]
            extra_key=''
            sts=f"{entry.get('created_at') or ''}|{_extract_agy_step_timestamp_iso(entry)}"
            if isinstance(rci,str) and rci:
                iok=f'id:{rci}:{mtp}:u{agy_user_turn_ord}:{gi}:{meta_hash}:{ch}:{sts}'
                id_occ=turn_noid_occ.get(iok,0)+1
                turn_noid_occ[iok]=id_occ
                rot_sig=f'g:{iok}:{id_occ}'
                pos_sig=f'g:pos:{info.st_dev}:{info.st_ino}:{abs_start}:{gi}:{rci}:{meta_hash}:{ch}:{sts}'
                rot_k=hashlib.sha256(rot_sig.encode('utf-8')).hexdigest()
                pos_k=hashlib.sha256(pos_sig.encode('utf-8')).hexdigest()
                key=pos_k if established_cursor else rot_k
                extra_key=rot_k if established_cursor else pos_k
            else:
                nok=f'{mtp}:u{agy_user_turn_ord}:{gi}:{meta_hash}:{ch}:{sts}'
                noid_occ=turn_noid_occ.get(nok,0)+1
                turn_noid_occ[nok]=noid_occ
                rot_sig=f'g:noid:{nok}:{noid_occ}'
                if curr_step is not None:
                    pos_sig=f'g:step:{info.st_dev}:{info.st_ino}:{curr_step}:{gi}:{meta_hash}:{ch}:{sts}'
                else:
                    pos_sig=f'g:span:{info.st_dev}:{info.st_ino}:{abs_start}:{abs_end}:{gi}:{meta_hash}:{ch}:{sts}'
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
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            parsed=_parse_agy_output_and_exit_code(entry,content,transcript_path)
            if parsed is None:
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            seen.add(key)
            completed.append(key)
            if extra_key and extra_key not in seen:
                seen.add(extra_key)
                completed.append(extra_key)
            (output,exit_code,cache_hit,cache_miss)=parsed
            if not pb and(not pob) and(not pgb) and(abs_end>pe):
                pe=abs_end
            if skip_watermark_only or bps<disabled_skip_until or abs_start<disabled_skip_until or foreign_tainted or scan_incomplete or(not pbp) or(not sto):
                if scan_incomplete and(not skip_watermark_only) and(bps>=disabled_skip_until) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and pbp and sto:
                    pav=classify_test_command(command=cmd_meta,output=output,exit_code=exit_code,slot='',home=None,apply_ledger=False)
                    if pav.get('emit') in('test_passed','test_failed') or pav.get('kind') is not None:
                        asi+=1
                continue
            if bind_ts is not None and sst is not None and(sst>=bind_ts):
                ever_active_under_target=True
            i.append({'command':cmd_meta,'output':output,'exit_code':exit_code,'cache_hit':cache_hit,'cache_miss':cache_miss,'ts':step_ts,'start_ts':sst,'cursor_start':bps,'cursor_end':abs_end,'call_key':key,'extra_call_key':extra_key,'pre_binding_state':dict(bps7)})
            continue
        if step_type=='SYSTEM_MESSAGE':
            if abs_end<=eaf or uno is not None:
                continue
            content=str(entry.get('content') or '')
            auth_done=_extract_authenticated_agy_task_completion(content,raw_session_id)
            if auth_done is None:
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            (task_id,body_text)=auth_done
            cmd_meta=pending_tasks.pop(task_id,None)
            if not cmd_meta:
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            key=hashlib.sha256(f'bg:{task_id}'.encode('utf-8')).hexdigest()
            if key in seen:
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            parsed=_parse_agy_output_and_exit_code(entry,body_text,transcript_path)
            if parsed is None:
                if not pb and(not pob) and(not pgb) and(abs_end>pe):
                    pe=abs_end
                continue
            seen.add(key)
            completed.append(key)
            (output,exit_code,cache_hit,cache_miss)=parsed
            if not pb and(not pob) and(not pgb) and(abs_end>pe):
                pe=abs_end
            msg_ts=_parse_entry_timestamp(entry.get('completed_at') or entry.get('created_at') or entry.get('timestamp')) or _extract_agy_sysmsg_timestamp(content)
            bg_cutoff=bind_ts
            for ebc in(last_target_bind_ts,agy_auto_origin_cmd_cutoff_ts):
                if ebc is not None:
                    bg_cutoff=ebc if bg_cutoff is None else max(bg_cutoff,ebc)
            blt=cmd_meta.get('launch_ts')
            blo=bg_cutoff is None or(isinstance(blt,(int,float)) and(not isinstance(blt,bool)) and(float(blt)>=bg_cutoff))
            mpb=not awaiting_in_delta_bind or(bind_ts is not None and msg_ts is not None and(msg_ts>=bind_ts))
            if skip_watermark_only or abs_start<disabled_skip_until or foreign_tainted or scan_incomplete or(not mpb) or(not blo):
                if scan_incomplete and(not skip_watermark_only) and(abs_start>=disabled_skip_until) and(not foreign_tainted) and mpb and blo:
                    pbv=classify_test_command(command=cmd_meta,output=output,exit_code=exit_code,slot='',home=None,apply_ledger=False)
                    if pbv.get('emit') in('test_passed','test_failed') or pbv.get('kind') is not None:
                        asi+=1
                continue
            if bind_ts is not None and isinstance(blt,(int,float)) and(not isinstance(blt,bool)) and(float(blt)>=bind_ts):
                ever_active_under_target=True
            hop=bool(pb or pob or pgb)
            bcs=min(abs_start,bps) if hop else abs_start
            bps16=dict(bps7) if hop else {'awaiting_in_delta_bind':awaiting_in_delta_bind,'last_target_bind_ts':last_target_bind_ts,'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete,'turn_noid_occ':dict(turn_noid_occ),'turn_noid_fp':cur_noid_tfp,'agy_user_turn_ord':agy_user_turn_ord,'post_in_tx_bind':bool((tbb>0 or prior_in_tx_bind) and(not foreign_tainted))}
            i.append({'command':cmd_meta,'output':output,'exit_code':exit_code,'cache_hit':cache_hit,'cache_miss':cache_miss,'ts':msg_ts,'start_ts':blt,'cursor_start':bcs,'cursor_end':abs_end,'call_key':key,'bg_task_id':task_id,'bg_cmd_meta':cmd_meta,'pre_binding_state':bps16})
            continue
        if _has_binding_ob(pob) and(not established_cursor or abs_end>prev_offset):
            foreign_tainted=True
            i.clear()
            pending_tasks.clear()
        pb={}
        pob={}
        pgb={}
        gi=0
        pbs=None
        esb=False
        if abs_end>pe:
            pe=abs_end
    hib=bool(_has_binding_ob(pob) or(bool(target_client_session_id) and(not foreign_tainted) and bool(pgb)) or(not awaiting_in_delta_bind and pb))
    if rac:
        fo=prev_offset
    elif uno is not None:
        fo=min(pe,uno)
    elif bod or hib:
        fo=pe
    else:
        fo=end
    ras:dict[str,Any]={'schema_version':SCHEMA_VERSION,'inode':info.st_ino,'device':info.st_dev,'offset':fo,'disabled_skip_until_offset':disabled_skip_until,'agy_cold_gap_scan':bool(rac),'completed':completed[-MAX_COMPLETED_TEST_IDS:],'pending_tasks':pending_tasks,'awaiting_in_delta_bind':awaiting_in_delta_bind if bod or hib or pag or(uno is not None) else False,'last_target_bind_ts':last_target_bind_ts,'auto_origin_cmd_cutoff_ts':agy_auto_origin_cmd_cutoff_ts,'post_in_tx_bind':bool((tbb>0 or prior_in_tx_bind) and(not foreign_tainted)),'seen_bound_uuid':seen_bound_uuid,'foreign_tainted':foreign_tainted,'scan_incomplete':scan_incomplete}
    if asi>0:
        ras['_scan_incomplete_withheld']=asi
    if rac:
        ras['agy_cold_saw_boundary']=acs
        ras['agy_cold_spans']=rac[-256:]
    return(i,_with_agy_disabled_meta(ras))

def _collect_and_classify_unlocked(payload:Mapping[str,Any],slot:str,*,state:Mapping[str,Any],host:str,home:Path,agent_uuid:str,client_session_id:str,deadline:float|None=None,apply_ledger_immediately:bool=False,skip_watermark_only:bool=False)->dict[str,Any]|None:
    res=''
    if host=='agy':
        rra=_resolve_agy_raw_session_id_for_slot(payload,slot)
        if rra is None:
            return None
        res=rra
    elif host=='codex':
        if _has_conflicting_agy_slot_ids(payload):
            return None
        rcs=payload.get('session_id')
        csc=rcs.strip() if isinstance(rcs,str) and rcs.strip() else ''
        if csc:
            if csc!=slot and _slot_filename(csc)!=_slot_filename(slot):
                return None
            res=csc
        else:
            res=slot
    (bo,bind_ts,bind_tag,hcg)=_slot_home_binding_metadata(home=home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=res,host=host)
    if not bo:
        return {'stale_binding':True}
    eff_slot=res if host=='agy' else slot
    sd=_slot_hash(f'{host}:{eff_slot}')
    id1=_slot_hash(f'{agent_uuid}:{client_session_id}:{bind_tag}')
    par=str(state.get('raw_session_id') or '').strip() if host=='agy' else ''
    ars=bool(host=='agy' and par and(par!=res))
    hpc=bool(not ars and state.get('slot_hash')==sd and state.get('identity_hash'))
    identity_changed=False
    lpf=[str(x) for x in state.get('logged_post_failures',[]) if isinstance(x,str) and x][-MAX_LOGGED_POST_FAILURES:] if hpc and isinstance(state.get('logged_post_failures'),list) else[]
    if not hpc:
        cs:dict[str,Any]={}
        if not ars and(state.get('disabled_scan_incomplete') is True or state.get('disabled_pending_eof') is True or 'last_folded_disabled_marker_id' in state or(int(state.get('disabled_skip_until_offset',0) or 0)>0)):
            for dis_k in('inode','device','disabled_skip_until_offset','disabled_skip_until_ts','disabled_scan_incomplete','disabled_pending_eof','disabled_file_size','disabled_tail_sha256','last_folded_disabled_marker_id','disabled_turn_ids','excluded_turn_ids','tainted_call_ids'):
                if dis_k in state:
                    cs[dis_k]=state[dis_k]
    elif state.get('identity_hash')!=id1:
        identity_changed=True
        lpf=[]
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
        cs={'schema_version':state.get('schema_version',SCHEMA_VERSION),'inode':state.get('inode'),'device':state.get('device'),'offset':state.get('offset',0),'cursor_prefix_sha256':str(state.get('cursor_prefix_sha256') or ''),'raw_session_id':str(state.get('raw_session_id') or ''),'agy_user_turn_ord':int(state.get('agy_user_turn_ord',0) or 0),'completed':[str(x) for x in state.get('completed',[])][-MAX_COMPLETED_TEST_IDS:] if isinstance(state.get('completed'),list) else[],'known_turn_ids':[],'excluded_turn_ids':id_exc,'disabled_turn_ids':list(state.get('disabled_turn_ids',[])) if isinstance(state.get('disabled_turn_ids'),list) else[],'active_in_flight_ids':[],'tainted_call_ids':id_taint,'pending_codex_id_calls':dict(state.get('pending_codex_id_calls')) if isinstance(state.get('pending_codex_id_calls'),Mapping) else {},'pending_codex_gov_calls':dict(state.get('pending_codex_gov_calls')) if isinstance(state.get('pending_codex_gov_calls'),Mapping) else {},'disabled_skip_until_offset':state.get('disabled_skip_until_offset',0),'disabled_skip_until_ts':state.get('disabled_skip_until_ts'),'disabled_scan_incomplete':bool(state.get('disabled_scan_incomplete') is True),'disabled_pending_eof':bool(state.get('disabled_pending_eof') is True),'disabled_file_size':state.get('disabled_file_size',0),'disabled_tail_sha256':state.get('disabled_tail_sha256',''),'cold_gap_scan':bool(state.get('cold_gap_scan') is True),'cold_last_turn_id':state.get('cold_last_turn_id',''),'cold_last_turn_start':state.get('cold_last_turn_start',0),'cold_last_turn_ts':state.get('cold_last_turn_ts'),'agy_cold_gap_scan':bool(state.get('agy_cold_gap_scan') is True),'agy_cold_saw_boundary':bool(state.get('agy_cold_saw_boundary') is True),'awaiting_post_rebind_turn':True,'awaiting_in_delta_bind':True}
        if 'cursor_block_shas' in state and isinstance(state.get('cursor_block_shas'),list):
            cs['cursor_block_shas']=list(state['cursor_block_shas'])
        for pv_id_k in('prefix_verify_next_block','prefix_verify_head_sha','prefix_verify_dirty_before','prefix_verify_mtime_ns','prefix_verify_ctime_ns','prefix_verify_fsize'):
            if pv_id_k in state:
                cs[pv_id_k]=state[pv_id_k]
        if 'last_folded_disabled_marker_id' in state:
            cs['last_folded_disabled_marker_id']=state['last_folded_disabled_marker_id']
    else:
        cs=dict(state)
    pbt=cs.get('bind_ts')
    if isinstance(pbt,(int,float)) and(not isinstance(pbt,bool)):
        if bind_ts is None or float(pbt)>bind_ts:
            bind_ts=float(pbt)
    (refusal_cutoff_ts,is_auto_origin)=_slot_home_refusal_cutoff(home,slot)
    if bind_ts is not None and(refusal_cutoff_ts is None or bind_ts>refusal_cutoff_ts):
        refusal_cutoff_ts=bind_ts
    po=int(cs.get('offset',0) or 0)
    ignore_pre_turn_binds=bool(not hpc and refusal_cutoff_ts is None and _is_unrestored_backstop_binding(home,slot))
    try:
        if host=='codex':
            collected=collect_codex_commands(payload.get('transcript_path'),cs,slot=slot,home=home,target_agent_uuid=agent_uuid,target_client_session_id=client_session_id,bind_ts=bind_ts,refusal_cutoff_ts=refusal_cutoff_ts,is_auto_origin=is_auto_origin,identity_changed=identity_changed,ignore_pre_turn_binds=ignore_pre_turn_binds,skip_watermark_only=skip_watermark_only,deadline=deadline)
        elif host=='agy':
            collected=collect_agy_commands(payload,cs,slot=slot,home=home,target_agent_uuid=agent_uuid,target_client_session_id=client_session_id,bind_ts=bind_ts,refusal_cutoff_ts=refusal_cutoff_ts,is_auto_origin=is_auto_origin,identity_changed=identity_changed,ignore_pre_turn_binds=ignore_pre_turn_binds,skip_watermark_only=skip_watermark_only,deadline=deadline)
        else:
            return None
    except _PrefixVerifyDeferred as pvd:
        if skip_watermark_only:
            return None
        preserved=dict(cs)
        preserved['cursor_block_shas']=pvd.blocks
        preserved['prefix_verify_next_block']=pvd.next_block
        preserved['prefix_verify_dirty_before']=pvd.dirty_before
        preserved['prefix_verify_mtime_ns']=pvd.mtime_ns
        preserved['prefix_verify_ctime_ns']=pvd.ctime_ns
        preserved['prefix_verify_fsize']=pvd.file_size
        if pvd.head_sha:
            preserved['prefix_verify_head_sha']=pvd.head_sha
        preserved['slot_hash']=sd
        preserved['identity_hash']=str(state.get('identity_hash') or '') if identity_changed and state.get('identity_hash') else id1
        preserved['logged_post_failures']=lpf
        preserved['updated_at']=time.time()
        _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'budget_deferred','suppress_reason':'prefix_hash_budget_deferred'})
        return {'bind_tag':bind_tag,'home_cache_gen':hcg,'raw_expected_sid':res,'ledger_path':_resolution_ledger_path(_analysis_dir(home),f'{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}'),'initial_ledger':{},'next_state':preserved,'prev_offset':po,'rewind_prefix_shas':{0:''},'emittable':[],'withheld':1,'budget_hit':True}
    except _PrefixHashDeadlineExceeded:
        if skip_watermark_only:
            return None
        preserved=dict(cs)
        preserved['slot_hash']=sd
        preserved['identity_hash']=str(state.get('identity_hash') or '') if identity_changed and state.get('identity_hash') else id1
        preserved['logged_post_failures']=lpf
        preserved['updated_at']=time.time()
        _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'budget_deferred','suppress_reason':'prefix_hash_budget_deferred'})
        return {'bind_tag':bind_tag,'home_cache_gen':hcg,'raw_expected_sid':res,'ledger_path':_resolution_ledger_path(_analysis_dir(home),f'{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}'),'initial_ledger':{},'next_state':preserved,'prev_offset':po,'rewind_prefix_shas':{0:''},'emittable':[],'withheld':1,'budget_hit':True}
    if collected is None:
        return None
    (i,next_state)=collected
    siw=int(next_state.pop('_scan_incomplete_withheld',0) or 0)
    fw=int(next_state.pop('_foreign_tainted_withheld',0) or 0)
    if bind_ts is not None:
        next_state['bind_ts']=bind_ts
    if skip_watermark_only:
        prior_pt=cs.get('pending_tasks') if isinstance(cs.get('pending_tasks'),Mapping) else {}
        if isinstance(next_state.get('pending_tasks'),dict):
            next_state['pending_tasks']={k:dict(prior_pt[k]) for k in next_state['pending_tasks'] if k in prior_pt and isinstance(prior_pt[k],Mapping)}
        next_state['slot_hash']=sd
        next_state['identity_hash']=id1
        next_state['logged_post_failures']=lpf
        next_state['updated_at']=time.time()
        return {'next_state':next_state}
    ls=f'{host}:{eff_slot}:{agent_uuid}:{client_session_id}:{bind_tag}'
    ar=_analysis_dir(home)
    lp=_resolution_ledger_path(ar,ls)
    il=_load_resolution_ledger(lp,now=None)
    emittable:list[tuple[dict[str,Any],dict[str,Any]]]=[]
    withheld=0
    bh=False
    lce=po
    unclassified_keys:set[str]=set()
    us:list[int]=[]
    for(idx,inv) in enumerate(i):
        if deadline is not None and time.monotonic()>=deadline:
            bh=True
            ss=i[idx:]
            es=min(ss,key=lambda s:int(s['cursor_start']) if isinstance(s.get('cursor_start'),int) else 0)
            if isinstance(es.get('pre_binding_state'),Mapping):
                next_state.update(dict(es['pre_binding_state']))
            for skipped in ss:
                for kf in('call_key','extra_call_key'):
                    if skipped.get(kf):
                        unclassified_keys.add(str(skipped[kf]))
                if isinstance(skipped.get('cursor_start'),int):
                    us.append(int(skipped['cursor_start']))
                if skipped.get('bg_task_id') and isinstance(skipped.get('bg_cmd_meta'),dict):
                    pt=next_state.get('pending_tasks')
                    if isinstance(pt,dict):
                        pt[str(skipped['bg_task_id'])]=skipped['bg_cmd_meta']
            break
        inv_ts=inv.get('ts')
        ist=inv.get('start_ts')
        if bind_ts is not None and(not isinstance(inv_ts,(int,float)) or isinstance(inv_ts,bool) or float(inv_ts)<bind_ts or(isinstance(ist,(int,float)) and(not isinstance(ist,bool)) and(float(ist)<bind_ts))):
            if isinstance(inv.get('cursor_end'),int):
                lce=max(lce,int(inv['cursor_end']))
            continue
        verdict=classify_test_command(command=inv['command'],output=inv['output'],exit_code=inv['exit_code'],slot=ls,home=home,now=inv_ts,cache_hit=bool(inv.get('cache_hit')),cache_miss=inv.get('cache_miss'),apply_ledger=apply_ledger_immediately)
        if isinstance(inv.get('cursor_end'),int):
            lce=max(lce,int(inv['cursor_end']))
        emit_type=verdict.get('emit')
        if emit_type in('test_passed','test_failed'):
            emittable.append((inv,verdict))
        elif verdict.get('kind') is not None:
            verdict.pop('_scope_keys',None)
            withheld+=1
            _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict=verdict,now=inv_ts)
    if siw>0:
        withheld+=siw
        _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'scan_incomplete','suppress_reason':'scan_incomplete','dropped_commands':siw})
    if fw>0:
        _append_withheld_ledger(home=home,agent_uuid=agent_uuid,host=host,verdict={'emit':'none','kind':'foreign_tainted','suppress_reason':'foreign_slot_binding_taint','dropped_commands':fw})
    rt:set[int]=set()
    rbo:int|None=None
    if bh:
        co=int(next_state.get('offset',0) or 0)
        if us:
            rbo=min(co,min(us))
        else:
            rbo=max(po,lce)
        next_state['offset']=rbo
        if rbo>0:
            rt.add(rbo)
        if unclassified_keys and isinstance(next_state.get('completed'),list):
            next_state['completed']=[k for k in next_state['completed'] if k not in unclassified_keys]
    if emittable:
        if po>0:
            rt.add(po)
        for(em_inv,_em_v) in emittable[-MAX_POSTS_PER_STOP:]:
            if isinstance(em_inv.get('cursor_start'),int) and int(em_inv['cursor_start'])>0:
                rt.add(int(em_inv['cursor_start']))
    bno=int(next_state.get('offset',0) or 0)
    bnb=_valid_block_shas_for_offset(next_state.get('cursor_block_shas'),bno,str(next_state.get('cursor_prefix_sha256') or ''))
    b_sz_plan=max(4096,int(_PREFIX_BLOCK_BYTES))
    kpf=bnb[:bno//b_sz_plan] if bnb else None
    rps=_recompute_prefix_shas_for_rewinds(payload,slot=slot,host=host,home=home,offsets=rt,deadline=deadline,known_full_blocks=kpf)
    if po<=0:
        rps.setdefault(0,'')
    if rbo is not None:
        rw_b_sha=rps.get(rbo,'')
        next_state['cursor_prefix_sha256']=rw_b_sha
        rw_b_blks=_REWIND_BLOCKS_MEMO.get(rbo)
        if rw_b_blks and _combine_block_shas(rw_b_blks)==rw_b_sha:
            next_state['cursor_block_shas']=list(rw_b_blks)
        elif 0<rbo<=b_sz_plan and len(rw_b_sha)==32 and(not rw_b_sha.startswith('partial:')):
            next_state['cursor_block_shas']=[rw_b_sha]
        else:
            next_state.pop('cursor_block_shas',None)
    next_state['slot_hash']=sd
    next_state['identity_hash']=id1
    next_state['logged_post_failures']=lpf
    next_state['updated_at']=time.time()
    return {'bind_tag':bind_tag,'home_cache_gen':hcg,'raw_expected_sid':res,'ledger_path':lp,'initial_ledger':il,'next_state':next_state,'prev_offset':po,'rewind_prefix_shas':rps,'emittable':emittable,'withheld':withheld,'budget_hit':bh}

def advance_and_classify(payload:Mapping[str,Any],slot:str,*,host:str,home:Path,agent_uuid:str,client_session_id:str,deadline:float|None=None)->tuple[list[tuple[dict[str,Any],dict[str,Any]]],int,bool]|None:
    """Collect, classify, and commit cursor immediately under ``_state_lock``."""
    eas=_effective_cursor_slot(payload,slot,host)
    if not eas:
        return None
    path=cursor_path(home,eas,host)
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

def post_harness_outcome_detailed(server_url:str,operator_token:str,body:Mapping[str,Any],*,timeout:float=2.0)->str:
    """POST one outcome -> ``'ok' | 'permanent_failure' | 'uncertain_timeout' | 'retryable_failure'``."""
    url=f"{server_url.rstrip('/')}/v1/harness/outcome"
    headers=governance_json_headers()
    headers['X-Unitares-Operator']=operator_token
    req=urllib.request.Request(url,data=json.dumps(dict(body)).encode('utf-8'),headers=headers,method='POST')
    try:
        with authorization_safe_urlopen(req,timeout=timeout) as resp:
            status=int(getattr(resp,'status',200))
            try:
                read_limited_response(resp,max_bytes=65536)
            except Exception:
                if 200<=status<300:
                    return 'ok'
                return 'uncertain_timeout'
            if 200<=status<300:
                return 'ok'
            if status in {429,503}:
                return 'retryable_failure'
            if 400<=status<500 and status!=408:
                return 'permanent_failure'
            return 'uncertain_timeout'
    except urllib.error.HTTPError as exc:
        code=int(getattr(exc,'code',500) or 500)
        if code in {429,503}:
            return 'retryable_failure'
        if 400<=code<500 and code!=408:
            return 'permanent_failure'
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

def _recompute_prefix_shas_for_rewinds(payload:Mapping[str,Any],*,slot:str,host:str,home:Path,offsets:set[int],deadline:float|None=None,known_full_blocks:list[str]|None=None)->dict[int,str]:
    positive=sorted((o for o in offsets if isinstance(o,int) and o>0))
    out:dict[int,str]={0:''} if 0 in offsets else {}
    if not positive:
        return out
    ed=max(deadline,time.monotonic()+0.2) if deadline is not None else None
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
            rsi=_resolve_agy_raw_session_id_for_slot(payload,slot)
            if rsi is None:
                return out
            for cand in _agy_transcript_candidates(payload,rsi,require_slot_bound=True):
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
                (t_sha,t_blks)=_fd_compute_block_shas(fd,t_off,st_f.st_size,known_full_blocks=cur_full,deadline=ed,allow_partial=True)
                out[t_off]=t_sha
                if t_blks:
                    _REWIND_BLOCKS_MEMO[t_off]=t_blks
                    if len(t_blks[:t_off//b_sz_rw])>len(cur_full):
                        cur_full=t_blks[:t_off//b_sz_rw]
            return out
        f_key_rw=(st_f.st_dev,st_f.st_ino,st_f.st_mtime_ns,st_f.st_size) if _PREFIX_MEMO_DEPTH>0 and stat.S_ISREG(st_f.st_mode) else None
        if f_key_rw is not None:
            rp:list[int]=[]
            for t_off in positive:
                m_hit=_PREFIX_SHA_MEMO.get((f_key_rw[0],f_key_rw[1],f_key_rw[2],f_key_rw[3],t_off))
                if m_hit is not None:
                    out[t_off]=m_hit
                    _REWIND_BLOCKS_MEMO[t_off]=[m_hit]
                else:
                    rp.append(t_off)
            positive=rp
            if not positive:
                return out
        mt=positive[-1]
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
        while pos<mt and idx<len(positive):
            if ed is not None and time.monotonic()>=ed:
                part_sha=hasher.copy().hexdigest()[:32] if saw and pos>0 else ''
                for rem_off in positive[idx:]:
                    if 0<rem_off<=st_f.st_size:
                        out[rem_off]=f'partial:{pos}:{part_sha}:{st_f.st_size}'
                return out
            nt=positive[idx]
            step=min(262144,nt-pos)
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

def _recompute_prefix_sha_for_rewind(payload:Mapping[str,Any],*,slot:str,host:str,home:Path,offset:int)->str:
    if offset<=0:
        return ''
    return _recompute_prefix_shas_for_rewinds(payload,slot=slot,host=host,home=home,offsets={offset}).get(offset,'')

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
            rsi=_resolve_agy_raw_session_id_for_slot(payload,slot)
            if rsi is None:
                return None
            for cand in _agy_transcript_candidates(payload,rsi,require_slot_bound=True):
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
    end_t=time.monotonic()+max(0.02,timeout_s)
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

@contextmanager
def _state_lock(c_path:Path,*,timeout_s:float=0.25):
    with _flock_exclusive_file(c_path.parent/f'.{c_path.stem}.lck',timeout_s=timeout_s,err_msg='cursor state lock timeout'):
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
                        dp=json.loads(last_line)
                        if isinstance(dp,dict):
                            prev_m=dp
            except(OSError,ValueError):
                prev_m={}
            cuu=bool(upgrade_marker_id and str(prev_m.get('marker_id') or '')==upgrade_marker_id)
            record:dict[str,Any]={'active':True,'marker_id':marker_id}
            if fp is None or(prev_m.get('unprobed') is True and(not cuu)):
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
    pk=merged.get('known_turn_ids')
    if isinstance(pk,list) and pk:
        dis_tids=[str(x) for x in merged.get('disabled_turn_ids',[]) if isinstance(x,str) and x] if isinstance(merged.get('disabled_turn_ids'),list) else[]
        exc_tids=[str(x) for x in merged.get('excluded_turn_ids',[]) if isinstance(x,str) and x] if isinstance(merged.get('excluded_turn_ids'),list) else[]
        for ktid in pk:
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
            psi=prev_skip if isinstance(prev_skip,int) and(not isinstance(prev_skip,bool)) else 0
            merged['disabled_skip_until_offset']=max(psi,m_size)
        merged['disabled_scan_incomplete']=True
        merged['disabled_file_size']=m_size
        merged['disabled_tail_sha256']=m_sha
    else:
        merged['disabled_pending_eof']=True
        merged['disabled_scan_incomplete']=True
    pi=merged.get('active_in_flight_ids')
    if isinstance(pi,list) and pi:
        tl=[str(x) for x in merged.get('tainted_call_ids',[]) if isinstance(x,str) and x] if isinstance(merged.get('tainted_call_ids'),list) else[]
        for cid in pi:
            if isinstance(cid,str) and cid:
                _append_bounded_unique(tl,cid,128)
        merged['tainted_call_ids']=tl
        merged['active_in_flight_ids']=[]
    return(merged,marker_id,False)
CURSOR_RETENTION_S=30.0*86400.0

def _prune_stale_cursor_files(cursor_dir:Path,*,now:float|None=None)->None:
    if not _dir_is_safe_owned(cursor_dir):
        return
    cur_now=time.time() if now is None else float(now)
    uid=os.getuid()
    td=0
    mc=0
    try:
        with os.scandir(str(cursor_dir)) as it:
            for dent in it:
                td+=1
                if td>4096 or mc>=256:
                    break
                name=dent.name
                is_tmp=_CURSOR_TMP_RE.match(name) is not None
                is_cur=_CURSOR_FILE_RE.match(name) is not None
                if not(is_cur or is_tmp):
                    continue
                mc+=1
                try:
                    if dent.is_symlink() or not dent.is_file(follow_symlinks=False):
                        continue
                    st=dent.stat(follow_symlinks=False)
                    if st.st_uid!=uid:
                        continue
                    ttl_s=3600.0 if is_tmp else CURSOR_RETENTION_S
                    if cur_now-float(st.st_mtime)>=ttl_s:
                        os.unlink(dent.path)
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
        w_path=cursor_path(resolved_home,eff_w_slot,host)
        pre_mid=_write_disabled_sidecar(w_path,None)
        if time.monotonic()>=deadline:
            return
        fp=_probe_disabled_transcript_fingerprint(w_payload,slot=slot,host=host,home=resolved_home,deadline=deadline)
        if fp is not None:
            _write_disabled_sidecar(w_path,fp,upgrade_marker_id=pre_mid)
        if time.monotonic()>=deadline:
            return
        w_wait=max(0.05,min(_lock_timeout_s(),MAX_LOCK_WAIT_S,deadline-time.monotonic()))
        slot_digest_for_sidecar=_slot_hash(f'{host}:{eff_w_slot}')
        try:
            with _state_lock(w_path,timeout_s=w_wait):
                (w_state,w_marker_id,w_sc_err)=_fold_disabled_sidecar_into_state(w_path,_read_state(w_path),slot_hash=slot_digest_for_sidecar)
                if w_sc_err:
                    return
                w_plan=_collect_and_classify_unlocked(w_payload,slot,state=w_state,host=host,home=resolved_home,agent_uuid=agent_uuid,client_session_id=client_session_id,deadline=deadline,skip_watermark_only=True)
                if w_plan is not None and 'next_state' in w_plan:
                    _disarm_itimer()
                    _write_state(w_path,w_plan['next_state'])
                    _unlink_disabled_sidecar_if_complete(w_path,w_plan['next_state'],expected_marker_id=w_marker_id)
            _prune_stale_cursor_files(w_path.parent)
        except(TimeoutError,OSError):
            pass
    if not enabled(host):
        _record_skip_watermark_if_bound()
        return 'skip_disabled'
    if not agent_uuid or not client_session_id or(not slot):
        return 'skip_unbound'
    if not _server_is_loopback(server_url) and(not _explicit_opt_in(os.environ.get('UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN'))):
        _record_skip_watermark_if_bound()
        return 'skip_untrusted_remote_server'
    ot=resolve_operator_token(resolved_home)
    if not ot:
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
    ems=_effective_cursor_slot(payload,slot,host)
    if not ems:
        return 'skip_no_transcript'
    path=cursor_path(resolved_home,ems,host)
    lock_wait=max(0.05,min(_lock_timeout_s(),MAX_LOCK_WAIT_S,deadline-time.monotonic()))
    sdm=_slot_hash(f'{host}:{ems}')
    try:
        with _state_lock(path,timeout_s=lock_wait):
            (state,cmi,se)=_fold_disabled_sidecar_into_state(path,_read_state(path),slot_hash=sdm)
            if se:
                return 'ledger_error'
            plan=_collect_and_classify_unlocked(payload,slot,state=state,host=host,home=resolved_home,agent_uuid=agent_uuid,client_session_id=client_session_id,deadline=deadline,apply_ledger_immediately=False)
            if plan is None:
                return 'skip_no_transcript'
            if plan.get('stale_binding'):
                return 'skip_stale_binding'
            emittable:list[tuple[dict[str,Any],dict[str,Any]]]=plan['emittable']
            withheld=int(plan['withheld'])
            bh=bool(plan['budget_hit'])
            base_next_state:dict[str,Any]=dict(plan['next_state'])
            cl:dict[str,float]=dict(plan['initial_ledger'])
            ld=False
            if not emittable and(not withheld) and(not bh):
                _disarm_itimer()
                _write_state(path,base_next_state)
                _unlink_disabled_sidecar_if_complete(path,base_next_state,expected_marker_id=cmi)
                _prune_stale_cursor_files(path.parent)
                return 'skip_nothing_new'
            if not emittable:
                _disarm_itimer()
                _write_state(path,base_next_state)
                _unlink_disabled_sidecar_if_complete(path,base_next_state,expected_marker_id=cmi)
                _prune_stale_cursor_files(path.parent)
                if bh:
                    return 'budget_exhausted'
                return 'withheld' if withheld>0 else 'skip_nothing_new'
            dropped=0
            if len(emittable)>MAX_POSTS_PER_STOP:
                overflow=emittable[:-MAX_POSTS_PER_STOP]
                dropped=len(overflow)
                for(inv,verdict) in overflow:
                    verdict.pop('_scope_keys',None)
                    dv=dict(verdict)
                    dv['kind']='cap_dropped'
                    dv['suppress_reason']='exceeded_max_posts_per_stop'
                    _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=dv,now=inv.get('ts'))
            to_post=emittable[-MAX_POSTS_PER_STOP:]
            deliver=sender if sender is not None else post_harness_outcome_detailed
            at=_sender_accepts_timeout(deliver)
            lf:list[str]=list(base_next_state.get('logged_post_failures') or[])
            emitted=0
            fp2=0
            smd=False
            rfi:int|None=0

            def _build_cursor_state(r_idx:int|None,cur_logged:list[str])->dict[str,Any]:
                st=dict(base_next_state)
                if r_idx is not None:
                    unposted=to_post[r_idx:]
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
                    rw_sha_v=str(r_shas.get(rewound_off) or '') if isinstance(r_shas,Mapping) else _recompute_prefix_sha_for_rewind(payload,slot=slot,host=host,home=resolved_home,offset=rewound_off)
                    st['cursor_prefix_sha256']=rw_sha_v
                    rw_blks_v=_REWIND_BLOCKS_MEMO.get(rewound_off)
                    b_sz_cur=max(4096,int(_PREFIX_BLOCK_BYTES))
                    if rw_blks_v and _combine_block_shas(rw_blks_v)==rw_sha_v:
                        st['cursor_block_shas']=list(rw_blks_v)
                    elif 0<rewound_off<=b_sz_cur and len(rw_sha_v)==32 and(not rw_sha_v.startswith('partial:')):
                        st['cursor_block_shas']=[rw_sha_v]
                    else:
                        st.pop('cursor_block_shas',None)
                st['logged_post_failures']=cur_logged[-MAX_LOGGED_POST_FAILURES:]
                st['updated_at']=time.time()
                return st
            try:
                for(idx,(inv,verdict)) in enumerate(to_post):
                    rfi=idx
                    scope_keys=list(verdict.pop('_scope_keys',None) or[])
                    (cur_ok,_cur_bts,cur_btag,cur_gen)=_slot_home_binding_metadata(home=resolved_home,slot=slot,agent_uuid=agent_uuid,client_session_id=client_session_id,expected_raw_session_id=str(plan.get('raw_expected_sid') or ''),host=host)
                    if not cur_ok or cur_btag!=plan['bind_tag'] or cur_gen!=plan['home_cache_gen']:
                        smd=True
                        if emitted>0:
                            fp2+=len(to_post)-idx
                        break
                    remaining=deadline-time.monotonic()
                    if remaining<MIN_POST_TIMEOUT_S:
                        bh=True
                        for(rem_inv,rv) in to_post[idx:]:
                            rv.pop('_scope_keys',None)
                            ck=str(rem_inv.get('call_key') or '')
                            if not ck or ck not in lf:
                                if ck:
                                    _append_bounded_unique(lf,ck,MAX_LOGGED_POST_FAILURES)
                                b_verdict=dict(rv)
                                b_verdict['kind']='budget_deferred'
                                b_verdict['suppress_reason']='helper_budget_deferred_for_retry'
                                _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=b_verdict,now=rem_inv.get('ts'))
                        fp2+=len(to_post)-idx
                        break
                    (cl3,rs)=_apply_ledger_transition(cl,emit_type=verdict['emit'],scope_keys=scope_keys,now=inv.get('ts'))
                    verdict['resolved_after_s']=rs
                    body=build_outcome_body(agent_uuid=agent_uuid,client_session_id=client_session_id,host=host,verdict=verdict)
                    pir:int|None=idx+1 if idx+1<len(to_post) else None
                    _write_state(path,_build_cursor_state(pir,lf))
                    rfi=pir
                    try:
                        if at:
                            raw_res=deliver(server_url,ot,body,timeout=min(TOTAL_HELPER_BUDGET_S,remaining))
                        else:
                            raw_res=deliver(server_url,ot,body)
                        if isinstance(raw_res,str):
                            os1=raw_res
                        else:
                            os1='ok' if bool(raw_res) else 'retryable_failure'
                    except _HelperBudgetTimeout:
                        bh=True
                        os1='uncertain_timeout'
                    except Exception as exc:
                        if _is_provable_pre_send_connect_error(exc):
                            os1='retryable_failure'
                        else:
                            os1='uncertain_timeout'
                    ck=str(inv.get('call_key') or '')
                    if os1=='ok':
                        emitted+=1
                        cl=cl3
                        ld=True
                        if ck and ck in lf:
                            lf.remove(ck)
                    elif os1=='uncertain_timeout':
                        t_verdict=dict(verdict)
                        t_verdict['kind']='post_timeout_uncertain'
                        t_verdict['suppress_reason']='harness_outcome_timeout_not_retried'
                        _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=t_verdict,now=inv.get('ts'))
                        fp2+=len(to_post)-idx
                        break
                    elif os1=='permanent_failure':
                        p_verdict=dict(verdict)
                        p_verdict['kind']='post_rejected'
                        p_verdict['suppress_reason']='harness_outcome_permanent_rejection'
                        _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=p_verdict,now=inv.get('ts'))
                        fp2+=1
                    else:
                        rfi=idx
                        if not ck or ck not in lf:
                            if ck:
                                _append_bounded_unique(lf,ck,MAX_LOGGED_POST_FAILURES)
                            f_verdict=dict(verdict)
                            f_verdict['kind']='post_failed'
                            f_verdict['suppress_reason']='harness_outcome_post_failed'
                            _append_withheld_ledger(home=resolved_home,agent_uuid=agent_uuid,host=host,verdict=f_verdict,now=inv.get('ts'))
                        fp2+=len(to_post)-idx
                        break
            finally:
                _disarm_itimer()
                if rfi is not None:
                    for(_ri,rem_v) in to_post[rfi:]:
                        rem_v.pop('_scope_keys',None)
                ns=_build_cursor_state(rfi,lf)
                _write_state(path,ns)
                _unlink_disabled_sidecar_if_complete(path,ns,expected_marker_id=cmi)
                if ld and cl!=plan['initial_ledger']:
                    _save_resolution_ledger(plan['ledger_path'],cl)
    except _HelperBudgetTimeout:
        return 'budget_exhausted'
    except Exception:
        return 'ledger_error'
    if smd and emitted==0:
        _prune_stale_cursor_files(path.parent)
        return 'skip_stale_binding'
    _prune_stale_cursor_files(path.parent)
    if emitted>0:
        if fp2>0 or bh or smd:
            return 'partial_failed'
        return 'sent_capped' if dropped>0 else 'sent'
    if bh:
        return 'budget_exhausted'
    if fp2>0:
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
    hi=hasattr(signal,'ITIMER_REAL') and hasattr(signal,'SIGALRM')
    ph=None
    if hi:

        def _on_alarm(_signum:int,_frame:Any)->None:
            raise _HelperBudgetTimeout('test_outcomes wall-clock budget exceeded')
        ph=signal.signal(signal.SIGALRM,_on_alarm)
        signal.setitimer(signal.ITIMER_REAL,TOTAL_HELPER_BUDGET_S)
    try:
        pt='' if sys.stdin.isatty() else sys.stdin.read()
        status=run(pt,agent_uuid=args.uuid.strip(),client_session_id=args.client_session_id.strip(),slot=args.slot.strip(),server_url=args.server_url,host=args.host,deadline=started+COOPERATIVE_DEADLINE_S)
    except _HelperBudgetTimeout:
        status='budget_exhausted'
    finally:
        _disarm_itimer()
        if hi and ph is not None:
            signal.signal(signal.SIGALRM,ph)
    print(status)
    return 0
if __name__=='__main__':
    raise SystemExit(_cli())
