"""Cross-harness verified test outcome extraction and red-step suppression."""
from __future__ import annotations
import http.server
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
import pytest
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / 'scripts'))
import test_outcomes as to
SLOT = '32cf1877-8670-465e-bae5-9357c1a96f14'
UUID = 'c9e0ec04-30e8-42cf-b771-362e159bab5e'
CSID = 'agent-c9e0ec04-30e'
import governance_call_inject as gci
import stale_binding as sb
import stop_hook_event as she
import _session_cache_io as scio
import _session_lookup as sl
import _slot_from_stdin as sfs
import agy_pre_invocation as api
import binding_activity as ba
import onboard_helper as oh
import session_cache as sc
_time = time
update_session_cache = scio.update_session_cache
resolve_proof_session_file = sl.resolve_proof_session_file
_extract_slot = sl._extract_slot
from _session_lookup import _slot_filename
from datetime import datetime, timedelta, timezone
AGY_START = 'mcp_unitares-governance_start_session'
AGY_SYNC = 'mcp_unitares-governance_sync_state'
AGY_ID = 'mcp_unitares-governance_identity'
AGY_BIND = 'mcp_unitares-governance_bind_session'
AGY_USE = 'mcp_unitares-governance_use_tool'
AGY_CWS = 'mcp_unitares-governance_check_working_state'
CDX_START = 'mcp__unitares-governance__start_session'
CDX_SYNC = 'mcp__unitares-governance__sync_state'
CDX_ID = 'mcp__unitares-governance__identity'
CDX_BIND = 'mcp__unitares-governance__bind_session'
CDX_USE = 'mcp__unitares-governance__use_tool'
CDX_CWS = 'mcp__unitares-governance__check_working_state'
GOV_SRV = 'unitares-governance'
HB_ORIG = 'harness_backstop'
SRV_REJ = 'server_rejected'

def _env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, home: bool=True, token: str | None='op-token', pid: bool=False, outcomes: str | None=None) -> None:
    if home:
        monkeypatch.setenv('HOME', str(tmp_path))
    if token is not None:
        monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', token)
    if pid:
        monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    if outcomes is not None:
        monkeypatch.setenv('UNITARES_TEST_OUTCOMES', outcomes)

def _iso_ago(dt: datetime, seconds: float) -> str:
    return (dt - timedelta(seconds=seconds)).strftime('%Y-%m-%dT%H:%M:%SZ')

def _times(*ages: float) -> tuple:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    return (now, *(_iso_ago(now, a) for a in ages))

def _agy_tr(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, slot: str=SLOT) -> tuple[Path, Path]:
    return _trusted_agy_paths(tmp_path, monkeypatch, slot=slot)

def _col_agy(payload, slot: str=SLOT, state: dict | None=None, *, bound: bool=False, **kw):
    if bound:
        kw.update(target_agent_uuid=UUID, target_client_session_id=CSID)
    return to.collect_agy_commands(payload, {} if state is None else state, slot=slot, **kw)

def _col_cdx(payload, slot: str=SLOT, state: dict | None=None, *, bound: bool=False, **kw):
    if bound:
        kw.update(target_agent_uuid=UUID, target_client_session_id=CSID)
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return to.collect_codex_commands(raw, {} if state is None else state, slot=slot, **kw)

def _ucache(home: Path, slot: str=SLOT) -> Path:
    return home / '.unitares' / _slot_filename(slot)

def _read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))

def _write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj), encoding='utf-8')

def _fn(parent: str | None=None, reason: str | None=None, **kw) -> dict:
    d: dict = {'force_new': True}
    if parent is not None:
        d['parent_agent_id'] = parent
    if reason is not None:
        d['spawn_reason'] = reason
    d.update(kw)
    return d

def _dec_host(host: str, sid: str, cwd, tool: str, inp: dict, **extra):
    d = {'session_id': sid, 'cwd': str(cwd), 'tool_name': tool, 'tool_input': inp, **extra}
    return gci._decide(host, d, _jd(d))

def _srec(slot: str, uid: str=UUID, cid: str=CSID, **extra) -> dict:
    return {'uuid': uid, 'client_session_id': cid, 'slot': slot, 'schema_version': 2, **extra}
PASS_CMD_OUT = 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'
PASS1 = '1 passed in 0.1s\n'
FAIL1 = '1 failed in 0.1s\n'
DEAD_URL = 'http://127.0.0.1:9'

def _env_cd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, **kw) -> None:
    _env(tmp_path, monkeypatch, **kw)
    monkeypatch.chdir(tmp_path)

def _adir(home: Path) -> Path:
    return _mkdir(to._analysis_dir(home))

def _s(tag: str) -> str:
    return f'{SLOT}-{tag}'

def _agy_sys(step: int, content: str) -> dict:
    return {'step_index': step, 'type': 'SYSTEM_MESSAGE', 'content': content}
UUID_1 = '11111111-2222-4333-8444-555555555555'
CSID_1 = 'agent-11111111-222'
WH_NAME = 'outcome-tracker-withheld.jsonl'

def _run_ob(workspace, slot: str, *, name: str='ag', mtype: str='codex', harness: str='codex', url: str=DEAD_URL, post_json=None, **kw) -> dict:
    return oh.run_onboard(server_url=url, agent_name=name, model_type=mtype, workspace=workspace, slot=slot, host_harness=harness, post_json=post_json, **kw)

def _txt_blk(val) -> dict:
    return {'type': 'text', 'text': _jd(val) if isinstance(val, (dict, list)) else val}
SV = to.SCHEMA_VERSION
S_NONE = 'skip_nothing_new'
S_STALE = 'skip_stale_binding'
S_WH = 'withheld'
S_BUD = 'budget_exhausted'
S_PFAIL = 'post_failed'
_evict = sb.evict_if_stale
_h_anch = sb.current_host_process_anchor
_plan_to = to._collect_and_classify_unlocked
_agy_sent_c = she._agy_governance_call_sent_csid
_cdx_sent_c = to._codex_governance_call_sent_csid
_cdx_ob_m = to._codex_driver_onboard_call_meta
_cdx_ro_id = to._is_codex_readonly_identity_lookup
_p_bind_lines = to._parse_valid_binding_json_lines
_load_inj = she.load_agy_pretool_injections
_auth_sess = sl.load_authoritative_session_for_hook
_coll_owner = sl.colliding_slot_owner_for_hook

def _udir(base: Path) -> Path:
    return base / '.unitares'

def _run_hook(hook: str, *args: str, env: dict | None=None, cwd=None, inp: str | None=None, check: bool=False) -> subprocess.CompletedProcess:
    return subprocess.run([str(PLUGIN_ROOT / 'hooks' / hook), *args], env=env, cwd=None if cwd is None else str(cwd), input=inp, text=True, capture_output=True, timeout=15, check=check)

def _res_agy(candidates, slot: str=SLOT, **kw):
    return she.resolve_agy_turn_candidates(candidates, slot=slot, **kw)

def _parse_ob(text: str, **kw):
    return she._parse_onboard_json_lines(text, **kw)

def _insp_agy(payload, **kw):
    return she._inspect_current_turn_agy_onboards_internal(payload, **kw)

def _rec_inj(slot: str, call_id: str, tool: str='sync_state', csid: str=CSID, **kw):
    return she.record_agy_pretool_injection(slot, call_id=call_id, tool=tool, csid=csid, **kw)

def _cdx_cmd(call_id: str, command, thread_id: str=SLOT, timestamp: str | None=None, *, turn_id: str | None=None, status: str='completed', code: int | None=0, output: str=PASS1) -> dict:
    return _codex_cmd(call_id, command, turn_id=turn_id, status=status, code=code, output=output, thread_id=thread_id, timestamp=timestamp)

def _decide_agy(payload: dict, raw: str | None=None):
    return gci._decide_agy(payload, json.dumps(payload) if raw is None else raw)

def _eff_agy(payload: dict, raw: str | None=None):
    return gci._agy_effective_binding(payload, json.dumps(payload) if raw is None else raw)

def _recover_status(payload, workspace, slot: str):
    return she._recover_agy_identity_with_status(payload, workspace=workspace, slot=slot)

def _cmd_args(cmd: str) -> dict:
    return {'CommandLine': cmd}

def _agy_user(step: int, user_input: str) -> dict:
    return {'step_index': step, 'type': 'USER_INPUT', 'user_input': user_input}

def _agy_user_c(step: int, content: str) -> dict:
    return {'step_index': step, 'type': 'USER_INPUT', 'content': content}

def _agy_tc(name: str, args: dict, cid: str | None=None) -> dict:
    if cid is None:
        return {'name': name, 'args': args}
    return {'id': cid, 'name': name, 'args': args}

def _agy_plan(step: int, *calls: dict) -> dict:
    return {'step_index': step, 'type': 'PLANNER_RESPONSE', 'tool_calls': list(calls)}

def _agy_call_step(step: int, name: str, args: dict, cid: str | None=None) -> dict:
    return _agy_plan(step, _agy_tc(name, args, cid))

def _agy_run_step(step: int, cmd: str, cid: str | None=None) -> dict:
    return _agy_plan(step, _agy_tc('run_command', _cmd_args(cmd), cid))

def _agy_gen(step: int, content, completed_at: str | None=None, *, status: str='DONE', kind: str='GENERIC') -> dict:
    text = json.dumps(content) if isinstance(content, (dict, list)) else content
    row: dict = {'step_index': step, 'type': kind, 'status': status, 'content': text}
    if completed_at is not None:
        row['completed_at'] = completed_at
    return row

def _agy_out(ts: str, summary: str=PASS1, *, end_ts: str | None=None, code: int=0) -> str:
    done = ts if end_ts is None else end_ts
    return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'

def _agy_out_step(step: int, ts: str, summary: str=PASS1, *, completed_at: str | None=None, end_ts: str | None=None, code: int=0, status: str='DONE', kind: str='GENERIC') -> dict:
    return _agy_gen(step, _agy_out(ts, summary, end_ts=end_ts, code=code), completed_at, status=status, kind=kind)

def _agy_pay(cid: str, adir, ws=None, *, tc=None) -> dict:
    row: dict = {'conversationId': cid, 'artifactDirectoryPath': str(adir)}
    if ws is not None:
        row['workspacePaths'] = [str(p) for p in ws] if isinstance(ws, list) else ws
    if tc is not None:
        row['toolCall'] = tc
    return row

def _cdx_pay(sid: str, tr) -> dict:
    return {'session_id': sid, 'transcript_path': str(tr)}

def _cdx_pay_json(sid: str, tr) -> str:
    return json.dumps(_cdx_pay(sid, tr))

def _agy_pay_json(cid: str, adir, ws=None, *, tc=None) -> str:
    return json.dumps(_agy_pay(cid, adir, ws, tc=tc))

def _ok_bind(agent_uuid: str=UUID, csid: str=CSID, *, is_new: bool=False) -> dict:
    return {'success': True, 'agent_uuid': agent_uuid, 'client_session_id': csid, 'is_new': is_new}

def _refused_bind(reason: str, surface_context='mcp') -> dict:
    return {'refused': True, 'surface_context': surface_context, 'reason': reason}

def _dead_bind(reason: str='no_such_agent') -> dict:
    return _refused_bind(reason, surface_context={'resume_rejected_reason': 'stable_session_id_rejected'})

def _cdx_meta(sid: str, cwd=None) -> dict:
    payload: dict = {'id': sid}
    if cwd is not None:
        payload['cwd'] = str(cwd)
    return {'type': 'session_meta', 'payload': payload}

def _cdx_ev(payload: dict, *, ts: str | None=None) -> dict:
    row: dict = {'type': 'event_msg', 'payload': payload}
    if ts is not None:
        row['timestamp'] = ts
    return row

def _cdx_start(turn_id: str | None=None, *, ts: str | None=None) -> dict:
    p: dict = {'type': 'task_started'}
    if turn_id is not None:
        p['turn_id'] = turn_id
    return _cdx_ev(p, ts=ts)

def _cdx_ri(ts: str, payload: dict) -> dict:
    return {'type': 'response_item', 'timestamp': ts, 'payload': payload}

def _cdx_item(thread_id: str, turn_id: str, item: dict, *, kind: str='item_completed') -> dict:
    return {'type': kind, 'thread_id': thread_id, 'turn_id': turn_id, 'item': item}

def _mcp_item(tool: str, arguments: dict, result, *, status: str='completed', server: str='unitares-governance', itype: str='McpToolCall') -> dict:
    res = {'content': [{'type': 'text', 'text': json.dumps(result)}]} if isinstance(result, dict) and 'content' not in result and ('structuredContent' not in result) else result
    return {'type': itype, 'server': server, 'tool': tool, 'arguments': arguments, 'status': status, 'result': res}

def _cdx_mcp(thread_id: str, turn_id: str, tool: str, arguments: dict, result, *, ts: str | None=None, kind: str='item_completed', status: str='completed', server: str='unitares-governance', itype: str='McpToolCall') -> dict:
    return _cdx_ev(_cdx_item(thread_id, turn_id, _mcp_item(tool, arguments, result, status=status, server=server, itype=itype), kind=kind), ts=ts)

def _classify(command, home: Path, *, output: str=PASS1, exit_code: str='0', slot: str='codex:s1:u1', **kw) -> dict:
    return to.classify_test_command(command=command, output=output, exit_code=exit_code, slot=slot, home=home, **kw)

def _run_to(payload, slot: str, host: str, home: Path, *, posts: list | None=None, agent_uuid: str=UUID, client_session_id: str=CSID, server_url: str='http://127.0.0.1:8767', **kw) -> str:
    if posts is not None and 'sender' not in kw:
        kw['sender'] = lambda _u, _t, b: (posts.append(b), True)[1]
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return to.run(raw, agent_uuid=agent_uuid, client_session_id=client_session_id, slot=slot, server_url=server_url, host=host, home=home, **kw)

def _append(path: Path, *rows: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as fh:
        for row in rows:
            fh.write(json.dumps(row) + '\n')
    os.chmod(path, 384)

def _cdx_tr(home: Path, name: str='rollout.jsonl') -> Path:
    return home / '.codex' / 'sessions' / '2026' / '12' / '25' / name

@pytest.fixture
def codex_transcript(tmp_path: Path) -> Path:
    path = _cdx_tr(tmp_path, 'rollout.jsonl')
    _append(path, _cdx_meta(SLOT), _cdx_start())
    return path

def _codex_cmd(call_id: str, command, *, turn_id: str | None=None, status: str='completed', code: int | None=0, output: str='', thread_id: str=SLOT, timestamp: str | None=None) -> dict:
    payload: dict = {'type': 'item_completed', 'thread_id': thread_id, 'item': {'id': call_id, 'type': 'CommandExecution', 'status': status, 'command': command, 'cwd': '/workspace', 'exit_code': code, 'aggregated_output': output}}
    if turn_id is not None:
        payload['turn_id'] = turn_id
    row: dict = {'type': 'event_msg', 'payload': payload}
    if timestamp is not None:
        row['timestamp'] = timestamp
    return row

def _trusted_agy_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, slot: str=SLOT) -> tuple[Path, Path]:
    app_dir = tmp_path / 'agy-app'
    brain_slot = app_dir / 'brain' / slot
    transcript = brain_slot / '.system_generated' / 'logs' / 'transcript.jsonl'
    transcript.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv('ANTIGRAVITY_APP_DATA_DIR', str(app_dir))
    return (brain_slot, transcript)

def _seed(home: Path, slot: str=SLOT, bound_at: str | None=None, *, uuid: str=UUID, csid: str=CSID, extra: dict | None=None) -> Path:
    from _session_lookup import _slot_filename
    cache_file = _udir(home) / _slot_filename(slot)
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    payload: dict = _srec(slot, uuid, csid)
    if bound_at is not None:
        payload['bound_at'] = bound_at
    if extra:
        payload.update(extra)
    cache_file.write_text(json.dumps(payload), encoding='utf-8')
    os.chmod(cache_file, 384)
    return cache_file

def _agy_boot(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, slot: str=SLOT, bound_at: str | None=None, **kw) -> tuple[Path, Path]:
    _seed(tmp_path, slot, bound_at, **kw)
    return _agy_tr(tmp_path, monkeypatch, slot)

def _cdx_boot(tmp_path: Path, slot: str=SLOT, name: str='rollout.jsonl', bound_at: str | None=None, **kw) -> Path:
    _seed(tmp_path, slot, bound_at, **kw)
    return _cdx_tr(tmp_path, name)

def _agy_io(step: int, cmd: str, cid: str | None, ts: str, summary: str=PASS1, **kw) -> tuple[dict, dict]:
    return (_agy_run_step(step, cmd, cid), _agy_out_step(step + 1, ts, summary, **kw))

def _pyt(stem: str) -> str:
    return f'pytest tests/test_{stem}.py -q'

def _mkdir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path

def _agy_cg(step: int, name: str, args: dict, cid: str | None, content, completed_at: str | None=None, **kw) -> tuple[dict, dict]:
    return (_agy_call_step(step, name, args, cid), _agy_gen(step + 1, content, completed_at, **kw))

def _cdx_head(sid: str, turn_id: str | None=None, cwd='/workspace', *, ts: str | None=None) -> tuple[dict, dict]:
    return (_cdx_meta(sid, cwd), _cdx_start(turn_id, ts=ts))
_jd = json.dumps

def _write_0600(path: Path, obj) -> None:
    _write_json(path, obj)
    os.chmod(path, 384)

def _targets(posts: list[dict]) -> list[list[str]]:
    return [p['detail']['targets'] for p in posts]

def _cmd_targets(invs: list[dict]) -> list[list[str]]:
    return [x['command']['targets'] for x in invs]

def _run_sent(payload, slot: str, host: str, home: Path, expected: str='sent', **kw) -> list[dict]:
    posts: list[dict] = []
    assert _run_to(payload, slot, host, home, posts=posts, **kw) == expected
    return posts

def _agy_ws(cid: str, adir) -> dict:
    return _agy_pay(cid, adir, ['/workspace'])

def _agy_ws_json(cid: str, adir) -> str:
    return _agy_pay_json(cid, adir, ['/workspace'])

def _run_sc(*cli_args: str, env: dict | None=None, check: bool=False) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), *cli_args], env=env, text=True, capture_output=True, timeout=10, check=check)

def _agy_tc_pay(cid: str, adir, name: str, args: dict, call_id: str | None=None) -> dict:
    return _agy_pay(cid, adir, tc=_agy_tc(name, args, call_id))

def _col_cdx_tr(tr, slot: str, home: Path, state: dict | None=None, **kw):
    return _col_cdx(str(tr), slot, state, home=home, **kw)

def _run_cdx_sent(tr, slot: str, home: Path, expected: str='sent', **kw) -> list[dict]:
    return _run_sent(_cdx_pay(slot, tr), slot, 'codex', home, expected, **kw)

def _run_agy_sent(adir, slot: str, home: Path, expected: str='sent', **kw) -> list[dict]:
    return _run_sent(_agy_ws(slot, adir), slot, 'agy', home, expected, **kw)

def _col_agy_ws(adir, slot: str=SLOT, state: dict | None=None, **kw):
    return _col_agy(_agy_ws(slot, adir), slot, state, **kw)

def _run_cdx(tr, slot: str, home: Path, **kw) -> str:
    return _run_to(_cdx_pay(slot, tr), slot, 'codex', home, **kw)

def _run_agy(adir, slot: str, home: Path, **kw) -> str:
    return _run_to(_agy_ws(slot, adir), slot, 'agy', home, **kw)

def _agy_rec(cid: str, adir, ws, slot: str | None=None):
    return _recover_status(_agy_pay(cid, adir, [ws]), ws, cid if slot is None else slot)

def _cdx_ri_call(ts: str, cid: str, tool: str, args: dict, server: str=GOV_SRV) -> dict:
    return _cdx_ri(ts, {'type': 'mcp_tool_call', 'call_id': cid, 'server': server, 'tool': tool, 'arguments': args})

def _cdx_ri_out(ts: str, cid: str, out) -> dict:
    return _cdx_ri(ts, {'type': 'mcp_tool_call_output', 'call_id': cid, 'output': _jd(out) if isinstance(out, (dict, list)) else out})

def _rt(path: Path) -> str:
    return path.read_text(encoding='utf-8')

def _wt(path: Path, text: str) -> None:
    path.write_text(text, encoding='utf-8')

def _set_home(monkeypatch: pytest.MonkeyPatch, path: Path) -> None:
    monkeypatch.setenv('HOME', str(path))

def _cpath(home: Path, slot: str, host: str) -> Path:
    return to.cursor_path(home, slot, host)
REC_OK = she._RECOVER_COMMITTED
REC_NO = she._RECOVER_NONE
REC_INC = she._RECOVER_INCONCLUSIVE
UUID_B = 'bbbbbbbb-2222-4333-8444-555555555555'
CSID_B = 'agent-bbbbbbbb-222'

def _p_ts(val: str) -> float:
    res = to._parse_entry_timestamp(val)
    assert res is not None
    return res

def _res_lpath(an_dir: Path, scope: str) -> Path:
    return to._resolution_ledger_path(an_dir, scope)

def _inj_path(slot: str) -> Path:
    return she._agy_pretool_inject_path(slot)

def _mint_mk(slot: str) -> Path:
    return she._agy_turn_mint_marker_path(slot)

def _wt_0600(path: Path, text: str) -> None:
    _wt(path, text)
    os.chmod(path, 384)

def _agy_p(cid: str, adir, ws) -> dict:
    return _agy_pay(cid, adir, [ws])

def _rej_meta(uid: str, cid: str, anchor: str, at: str) -> dict:
    return {'prior_process': True, 'prior_process_reason': SRV_REJ, 'rejected_binding': f'{uid}:{cid}', 'rejected_host_proc': anchor, 'rejected_at': at}
STRONG_IA = {'tier': 'strong', 'caller_proven': True}
UNB_CWS = {'success': True, 'tool': 'check_working_state', 'identity_status': 'unbound', 'state_summary': {'status': '⚪ unbound'}, 'next_action': {'tool': 'start_session', 'note': 'No active agent owns this client_session_id.'}}

def _henv(home: Path, **extra: str) -> dict[str, str]:
    d = {'PATH': os.environ.get('PATH', '/usr/bin:/bin:/usr/local/bin'), 'HOME': str(home)}
    d.update(extra)
    return d

def _new_bind(agent_uuid: str=UUID, csid: str=CSID) -> dict:
    return _ok_bind(agent_uuid, csid, is_new=True)

def _tf(stem: str) -> list[str]:
    return [f'tests/test_{stem}.py']

def _t(*stems: str) -> list[list[str]]:
    return [_tf(s) for s in stems]

def _dec_agy_tc(cid: str, adir, name: str, args: dict, call_id: str | None=None):
    return _decide_agy(_agy_tc_pay(cid, adir, name, args, call_id))

def _cdx_tcmd(call_id: str, turn_id: str | None, command, thread_id: str=SLOT, timestamp: str | None=None, **kw) -> dict:
    return _cdx_cmd(call_id, command, thread_id, timestamp, turn_id=turn_id, **kw)

def _cdx_pyt(call_id: str, turn_id: str | None, stem: str, thread_id: str=SLOT, timestamp: str | None=None, **kw) -> dict:
    return _cdx_tcmd(call_id, turn_id, _pyt(stem), thread_id, timestamp, **kw)

def _agy_pyt(step: int, stem: str, cid: str | None, ts: str, summary: str=PASS1, **kw) -> tuple[dict, dict]:
    return _agy_io(step, _pyt(stem), cid, ts, summary, **kw)

def _out_env(monkeypatch: pytest.MonkeyPatch, val: str) -> None:
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', val)

def _cdx_ri_raw(payload: dict) -> dict:
    return {'type': 'response_item', 'payload': payload}

def _cdx_fc(call_id: str, name: str, args=None, *, ts: str | None=None) -> dict:
    arg_s = args if isinstance(args, str) else _jd({} if args is None else args)
    p = {'type': 'function_call', 'call_id': call_id, 'name': name, 'arguments': arg_s}
    return _cdx_ri(ts, p) if ts is not None else _cdx_ri_raw(p)

def _cdx_fco(call_id: str, output, *, ts: str | None=None) -> dict:
    out_s = output if isinstance(output, str) else _jd(output)
    p = {'type': 'function_call_output', 'call_id': call_id, 'output': out_s}
    return _cdx_ri(ts, p) if ts is not None else _cdx_ri_raw(p)

def _cls(command, home: Path, cwd=None, output: str=PASS1, exit_code: str='0', slot: str='codex:s1:u1', now: float | None=None, **kw) -> dict:
    if cwd is not None:
        kw['cwd'] = cwd
    if now is not None:
        kw['now'] = now
    return _classify(command, home, output=output, exit_code=exit_code, slot=slot, **kw)

def _res_cur(candidates, current=None, inherited: bool=False, slot: str=SLOT, **kw):
    return _res_agy(candidates, slot, current=current, inherited=inherited, **kw)

def _agy_start_cg(step: int, args: dict, cid: str | None, content, completed_at: str | None=None, **kw) -> tuple[dict, dict]:
    return _agy_cg(step, AGY_START, args, cid, content, completed_at, **kw)

def _agy_sync_cg(step: int, args: dict, cid: str | None, content, completed_at: str | None=None, **kw) -> tuple[dict, dict]:
    return _agy_cg(step, AGY_SYNC, args, cid, content, completed_at, **kw)

def _agy_bind_cg(step: int, args: dict, cid: str | None, content, completed_at: str | None=None, **kw) -> tuple[dict, dict]:
    return _agy_cg(step, AGY_BIND, args, cid, content, completed_at, **kw)

def _agy_id_cg(step: int, args: dict, cid: str | None, content, completed_at: str | None=None, **kw) -> tuple[dict, dict]:
    return _agy_cg(step, AGY_ID, args, cid, content, completed_at, **kw)

def _u4(prefix: str) -> str:
    return f'{prefix}-1111-4222-8333-444444444444'

def _cdx_msg(text: str, *, key: str='text', ts: str | None=None) -> dict:
    return _cdx_ev({'type': 'agent_message', key: text}, ts=ts)

def _cs(val=CSID) -> dict:
    return {'client_session_id': val}

def _hs(val: str) -> dict:
    return {'host_session_id': val}

def _ut(tool_name: str, arguments=None) -> dict:
    return {'tool_name': tool_name, 'arguments': {} if arguments is None else arguments}

def _bound_ok(agent_uuid: str=UUID, csid: str | None=None) -> dict:
    d: dict = {'success': True, 'bound': True, 'agent_uuid': agent_uuid}
    if csid is not None:
        d['client_session_id'] = csid
    return d

def _agy_pmsg(step: int, content: str) -> dict:
    return {'step_index': step, 'type': 'PLANNER_RESPONSE', 'content': content}

def _agy_splan(*calls: dict) -> dict:
    return {'type': 'PLANNER_RESPONSE', 'tool_calls': list(calls)}

def _agy_sgen(content, status: str='DONE') -> dict:
    text = _jd(content) if isinstance(content, (dict, list)) else content
    return {'type': 'GENERIC', 'status': status, 'content': text}

def _cdx_m(sid: str, tid: str, tool: str, args: dict, res, ts: str | None=None, **kw) -> dict:
    return _cdx_mcp(sid, tid, tool, args, res, ts=ts, **kw)

def _app_bind(resp, tool: str, seen: str='', uid: str=UUID, cid: str=CSID, tainted: bool=False, **kw):
    return to._apply_slot_binding_event(resp, tool=tool, prior_seen_uuid=seen, target_agent_uuid=uid, target_client_session_id=cid, prior_tainted=tainted, **kw)

def _cdx_app(path: Path, sid: str, tid: str | None, *rows: dict, cwd='/workspace', ts: str | None=None) -> None:
    _append(path, *_cdx_head(sid, tid, cwd, ts=ts), *rows)

def _agy_app(path: Path, step: int, prompt: str, *rows: dict) -> None:
    _append(path, _agy_user(step, prompt), *rows)

def _rej_srec(slot: str, uid: str, cid: str, anchor: str, at: str | None=None) -> dict:
    d = _srec(slot, uid, cid, prior_process=True, prior_process_reason=SRV_REJ, rejected_binding=f'{uid}:{cid}', rejected_host_proc=anchor)
    if at is not None:
        d['rejected_at'] = at
    return d

def _cmd_cwd(cmd: str, cwd) -> dict:
    return {'CommandLine': cmd, 'Cwd': cwd}

def _ia_bind(uid: str=UUID, cid: str=CSID, ia: dict=STRONG_IA) -> dict:
    return {'success': True, 'agent_uuid': uid, 'client_session_id': cid, 'identity_assurance': ia}

def _kw_d(val, *, dump: bool=False) -> dict:
    return {'kwargs': _jd(val) if dump else val}

def _to_cdx(pay, slot: str, home: Path, **kw) -> str:
    return _run_to(pay, slot, 'codex', home, **kw)

def _to_agy(pay, slot: str, home: Path, **kw) -> str:
    return _run_to(pay, slot, 'agy', home, **kw)

def _cdx_exec_it(cid: str, cmd, code=0, out: str=PASS1, cwd='/workspace', status: str='completed') -> dict:
    return {'id': cid, 'type': 'CommandExecution', 'status': status, 'command': cmd, 'cwd': cwd, 'exit_code': code, 'aggregated_output': out}

def _cdx_ms_item(sid: str, tid: str, s_ms: int, e_ms: int, item: dict, kind: str='item_completed') -> dict:
    return {'type': kind, 'thread_id': sid, 'turn_id': tid, 'started_at_ms': s_ms, 'completed_at_ms': e_ms, 'item': item}

def _mcp_txt(val) -> dict:
    return {'content': [_txt_blk(val)]}

def _mcp_sc(sc, txt) -> dict:
    return {'structuredContent': sc, 'content': [_txt_blk(txt)]}

def _cdx_inp(sid: str, tool: str, inp: dict) -> dict:
    return {'session_id': sid, 'tool_name': tool, 'tool_input': inp}

def _col_agb(adir, slot: str=SLOT, state: dict | None=None, **kw):
    return _col_agy_ws(adir, slot, state, bound=True, **kw)

def _col_cdb(tr, slot: str, home: Path, state: dict | None=None, **kw):
    return _col_cdx_tr(tr, slot, home, state, bound=True, **kw)

def _patch(mp: pytest.MonkeyPatch, target, name: str, val) -> None:
    mp.setattr(target, name, val)

def _setenv(mp: pytest.MonkeyPatch, key: str, val: str) -> None:
    mp.setenv(key, val)

def _delenv(mp: pytest.MonkeyPatch, key: str) -> None:
    mp.delenv(key, raising=False)

def _agy_allow(payload: dict) -> None:
    assert _decide_agy(payload)['decision'] == 'allow'

def _agy_deny(payload: dict) -> dict:
    out = _decide_agy(payload)
    assert out['decision'] == 'deny'
    return out

def _agy_tc_allow(cid: str, adir, name: str, args: dict, call_id: str | None=None) -> None:
    assert _dec_agy_tc(cid, adir, name, args, call_id)['decision'] == 'allow'

def _agy_tc_deny(cid: str, adir, name: str, args: dict, call_id: str | None=None) -> dict:
    out = _dec_agy_tc(cid, adir, name, args, call_id)
    assert out['decision'] == 'deny'
    return out

def _cdx_deny(host: str, sid: str, cwd, tool: str, inp: dict, **extra) -> dict:
    out = _dec_host(host, sid, cwd, tool, inp, **extra)
    assert out is not None and out['hookSpecificOutput']['permissionDecision'] == 'deny'
    return out
CDX_SF = 'mcp__unitares-governance__store_finding'

def _assert_t(posts: list[dict], *stems: str) -> None:
    assert _targets(posts) == _t(*stems)

def _assert_ct(invs: list[dict], *stems: str) -> None:
    assert _cmd_targets(invs) == _t(*stems)

def _assert_cdx_t(tr, slot: str, home: Path, *stems: str, **kw) -> list[dict]:
    posts = _run_cdx_sent(tr, slot, home, **kw)
    _assert_t(posts, *stems)
    return posts

def _assert_agy_t(adir, slot: str, home: Path, *stems: str, **kw) -> list[dict]:
    posts = _run_agy_sent(adir, slot, home, **kw)
    _assert_t(posts, *stems)
    return posts

def _cdx_none(tr, slot: str, home: Path, **kw) -> None:
    posts: list[dict] = []
    assert _run_cdx(tr, slot, home, posts=posts, **kw) == S_NONE and posts == []

def _agy_none(adir, slot: str, home: Path, **kw) -> None:
    posts: list[dict] = []
    assert _run_agy(adir, slot, home, posts=posts, **kw) == S_NONE and posts == []

def _ccur(home: Path, slot: str) -> dict:
    return _read_json(_cpath(home, slot, 'codex'))

def _acur(home: Path, slot: str) -> dict:
    return _read_json(_cpath(home, slot, 'agy'))

def _usess(home: Path, slot: str=SLOT) -> dict:
    return _read_json(_ucache(home, slot))

def _is_hdeny(out) -> bool:
    return out is not None and out['hookSpecificOutput']['permissionDecision'] == 'deny'

def _gdec(host: str, data: dict):
    return gci._decide(host, data, _jd(data))

def _rec_eq(pay, ws, slot: str, exp: str) -> None:
    assert _recover_status(pay, ws, slot) == exp

def _agy_rec_eq(cid: str, adir, ws, exp: str, slot: str | None=None) -> None:
    assert _agy_rec(cid, adir, ws, slot) == exp

def _assert_v(v: dict, emit: str, *, kind=..., reason=..., targets=..., passed=..., failed=...) -> None:
    assert v['emit'] == emit
    if kind is not ...:
        assert v['kind'] == kind
    if reason is not ...:
        assert v['suppress_reason'] == reason
    if targets is not ...:
        assert v['targets'] == targets
    if passed is not ...:
        assert v['passed'] == passed
    if failed is not ...:
        assert v['failed'] == failed

def _agy_st_deny(cid: str, adir, args: dict, call_id: str | None=None) -> dict:
    return _agy_tc_deny(cid, adir, AGY_START, args, call_id)

def _agy_st_allow(cid: str, adir, args: dict, call_id: str | None=None) -> None:
    _agy_tc_allow(cid, adir, AGY_START, args, call_id)

def test_classifier_distinguishes_regressions_from_red_steps_cache_hits_and_nested_output(tmp_path):
    v_heredoc = _cls("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF", tmp_path, output='', now=1000.0)
    _assert_v(v_heredoc, 'none', kind='not_a_test_run', reason='pytest_only_inside_heredoc')
    v_short = _cls('pytest -xvs -rA -n4 tests/test_bits.py', tmp_path, output='3 passed in 0.10s\n')
    _assert_v(v_short, 'test_passed', targets=_tf('bits'))
    long_cache_replay = '[test-cache] HIT — full (cached 3m ago)\n' + 'warning line\n' * 2000 + '===== 140 passed in 9.80s =====\n'
    assert len(long_cache_replay) > 20000
    v_long_hit = _cls('./scripts/dev/test-cache.sh --quick -- -m smoke', tmp_path, output=long_cache_replay)
    _assert_v(v_long_hit, 'none', reason='test_cache_hit')
    v_miss = _cls('./scripts/dev/test-cache.sh --quick -- -m smoke', tmp_path, output='[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n')
    _assert_v(v_miss, 'test_passed', passed=140)
    v_nested = _cls('pytest -s tests/test_meta.py', tmp_path, output='FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n')
    _assert_v(v_nested, 'none', kind='ambiguous_output')
    v_k_fail = _cls('pytest tests/test_user.py -k login -q', tmp_path, output='1 failed in 0.20s\n', exit_code='1', now=1000.0)
    _assert_v(v_k_fail, 'test_failed')
    v_k_other = _cls('pytest tests/test_user.py -k logout -q', tmp_path, output='1 passed in 0.20s\n', now=1010.0)
    _assert_v(v_k_other, 'test_passed')
    assert v_k_other['resolved_after_s'] is None
    v_k_same = _cls('pytest tests/test_user.py -k login -q', tmp_path, output='1 passed in 0.20s\n', now=1025.0)
    _assert_v(v_k_same, 'test_passed')
    assert v_k_same['resolved_after_s'] == pytest.approx(25.0)
    v_param_fail = _cls('pytest tests/test_user.py::test_login[first] -q', tmp_path, output='1 failed in 0.10s\n', exit_code='1', slot='codex:param:u1', now=2000.0)
    _assert_v(v_param_fail, 'test_failed', targets=['tests/test_user.py::test_login'])
    v_param_other = _cls('pytest tests/test_user.py::test_login[second] -q', tmp_path, output='1 passed in 0.10s\n', slot='codex:param:u1', now=2010.0)
    _assert_v(v_param_other, 'test_passed')
    assert v_param_other['resolved_after_s'] is None
    v_param_same = _cls('pytest tests/test_user.py::test_login[first] -q', tmp_path, output='1 passed in 0.10s\n', slot='codex:param:u1', now=2022.0)
    assert v_param_same['resolved_after_s'] == pytest.approx(22.0)
    v_multi_pytest = _cls('pytest tests/test_a.py && pytest tests/test_b.py', tmp_path, output='1 failed in 0.10s\n', exit_code='1', slot='codex:multi:u1', now=3000.0)
    _assert_v(v_multi_pytest, 'none', kind='ambiguous_compound')

def test_base64_token_file_no_fallback_and_redirect_unknown_flag_target_safety(tmp_path, monkeypatch):
    _delenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN')
    xdg = tmp_path / 'xdg'
    fallback_file = xdg / 'unitares' / 'secrets.env'
    fallback_file.parent.mkdir(parents=True)
    _wt_0600(fallback_file, 'UNITARES_OPERATOR_TOKEN=wrong-fallback\n')
    _setenv(monkeypatch, 'XDG_CONFIG_HOME', str(xdg))
    b64_file = tmp_path / 'op.tok'
    _wt_0600(b64_file, 'dGVzdA==\n')
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN_FILE', str(b64_file))
    assert to.resolve_operator_token(tmp_path) == 'dGVzdA=='
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN_FILE', str(tmp_path / 'missing.tok'))
    assert to.resolve_operator_token(tmp_path) == ''
    for cmd in ('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py', 'pytest --client-secret</dev/null secret_test.py tests/test_auth.py', 'pytest --client-secret< /dev/null secret_test.py tests/test_auth.py', ['pytest', '--client-secret', '2>/dev/null', 'secret_test.py', 'tests/test_auth.py']):
        verdict = _cls(cmd, tmp_path, output='1 passed in 0.05s\n', slot='codex:sec')
        assert verdict['targets'] == []
        assert 'secret_test.py' not in _jd(verdict)

def test_codex_rebind_mid_turn_and_cross_turn_isolation(codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-secret-token')
    _seed(tmp_path)
    _append(codex_transcript, _cdx_cmd('c1', _pyt('a'), output='2 passed in 0.1s\n'))
    delivered: list[dict] = []
    payload = _cdx_pay_json(SLOT, codex_transcript)
    assert _to_cdx(payload, SLOT, tmp_path, posts=delivered) == 'sent'
    assert len(delivered) == 1
    _append(codex_transcript, _cdx_start(), _cdx_cmd('c_mid', _pyt('mid'), status='failed', code=1, output=FAIL1))
    new_uuid = UUID_1
    new_csid = CSID_1
    _seed(tmp_path, SLOT, uuid=new_uuid, csid=new_csid)
    assert _to_cdx(payload, SLOT, tmp_path, posts=delivered, agent_uuid=new_uuid, client_session_id=new_csid) == S_NONE
    assert len(delivered) == 1
    _append(codex_transcript, _cdx_start(), _cdx_cmd('c_b', _pyt('b'), output='5 passed in 0.1s\n'))
    assert _to_cdx(payload, SLOT, tmp_path, posts=delivered, agent_uuid=new_uuid, client_session_id=new_csid) == 'sent'
    assert len(delivered) == 2
    assert delivered[1]['agent_uuid'] == new_uuid
    assert delivered[1]['detail']['targets'] == _tf('b')

def test_agy_stop_hook_block_and_deadline_non_lossy_cursor(tmp_path, monkeypatch):
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    brain_slot, transcript = _agy_tr(tmp_path, monkeypatch)
    _append(transcript, _agy_user_c(1, 'start'), _agy_run_step(2, '"pytest tests/test_pre_block.py -q"'), {'step_index': 3, 'type': 'GENERIC', 'status': 'DONE', 'exit_code': 1, 'content': 'Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'}, _agy_sys(4, '<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'), _agy_run_step(5, '"pytest tests/test_post_block.py -q"'), {'step_index': 6, 'type': 'GENERIC', 'status': 'DONE', 'exit_code': 0, 'content': 'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'}, _agy_pmsg(7, 'done'))
    payload_dict = _agy_pay(SLOT, brain_slot)
    inv_exp, st_exp = _col_agy(payload_dict, deadline=time.monotonic() - 1.0)
    assert inv_exp == []
    inv_ok, _ = _col_agy(payload_dict, SLOT, st_exp, deadline=time.monotonic() + 5.0)
    assert len(inv_ok) == 1
    assert inv_ok[0]['command']['targets'] == _tf('post_block')

def test_agy_high_step_truncated_tail_real_timestamps_spilled_output_and_wakeup_bg_rollback(tmp_path, monkeypatch):
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    brain_slot, transcript = _agy_tr(tmp_path, monkeypatch)
    steps_dir = brain_slot / '.system_generated' / 'steps' / '502'
    steps_dir.mkdir(parents=True, exist_ok=True)
    spill_file = steps_dir / 'output.txt'
    _wt_0600(spill_file, '[test-cache] MISS — running pytest\n' + 'line\n' * 100 + '===== 9 passed in 0.44s =====\n')
    _append(transcript, _agy_user_c(500, 'run tests'), _agy_run_step(501, './scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'), _agy_gen(502, f"Created At: 2026-12-25T03:32:10-07:00\nCompleted At: 2026-12-25T03:32:18-07:00\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\ntruncated preview\n"), _agy_run_step(503, _pyt('bg')), _agy_gen(504, f'Created At: 2026-12-25T03:36:26-07:00\nTool is running as a background task with task id: {SLOT}/task-504\nTask Description: pytest tests/test_bg.py -q\n', status='RUNNING'), _agy_pmsg(505, 'waiting for background task'))
    payload_dict = _agy_pay(SLOT, brain_slot)
    inv1, st1 = _col_agy(payload_dict, read_bound=4096)
    assert len(inv1) == 1
    assert inv1[0]['command']['targets'] == _tf('spilled')
    assert inv1[0]['cache_miss'] is True
    assert '9 passed in 0.44s' in inv1[0]['output']
    assert f'{SLOT}/task-504' in st1['pending_tasks']
    _seed(tmp_path)
    emitted1, _, _ = to.advance_and_classify(payload_dict, SLOT, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID)
    assert len(emitted1) == 1
    assert emitted1[0][1]['emit'] == 'test_passed'
    _append(transcript, {'step_index': 506, 'type': 'SYSTEM_MESSAGE', 'content': f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp=2026-12-25T10:37:14Z sender={SLOT}/task-504 priority=MESSAGE_PRIORITY_HIGH content=Task id "{SLOT}/task-504" finished with result:\nDuration: 4s\nCommand exited with code 0.\n\nCommand output:\n7 passed in 0.30s\n</SYSTEM_MESSAGE>'}, _agy_pmsg(507, 'Background tests passed.'))
    real_collect = to.collect_agy_commands

    def collect_then_expire(*args, **kwargs):
        kwargs['deadline'] = None
        return real_collect(*args, **kwargs)
    _patch(monkeypatch, to, 'collect_agy_commands', collect_then_expire)
    emitted_expired, _, hit = to.advance_and_classify(payload_dict, SLOT, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=time.monotonic() - 1.0)
    assert hit is True
    assert emitted_expired == []
    _patch(monkeypatch, to, 'collect_agy_commands', real_collect)
    emitted2, _, hit2 = to.advance_and_classify(payload_dict, SLOT, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=time.monotonic() + 5.0)
    assert hit2 is False
    assert len(emitted2) == 1
    assert emitted2[0][1]['emit'] == 'test_passed'
    assert emitted2[0][1]['passed'] == 7
    assert emitted2[0][1]['targets'] == _tf('bg')
    _append(transcript, _agy_user_c(508, 'next'))
    inv_empty, _ = _col_agy(payload_dict)
    assert inv_empty == []

def test_helper_budget_timeout_inherits_from_base_exception():
    assert issubclass(to._HelperBudgetTimeout, BaseException)
    assert not issubclass(to._HelperBudgetTimeout, Exception)

def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path):
    received_outcomes: list[tuple[str, dict]] = []

    class Handler(http.server.BaseHTTPRequestHandler):

        def do_POST(self):
            length = int(self.headers.get('Content-Length', '0'))
            raw = self.rfile.read(length).decode('utf-8')
            if self.path == '/v1/harness/outcome':
                received_outcomes.append((self.headers.get('X-Unitares-Operator', ''), json.loads(raw)))
                resp = b'{"success":true}'
            else:
                resp = b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        def log_message(self, *_args):
            return
    server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        from _session_lookup import _slot_filename
        cache_file = _ucache(tmp_path)
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        _write_0600(cache_file, {'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT})
        transcript = _cdx_tr(tmp_path, 'codex-rollout.jsonl')
        _append(transcript, _cdx_meta(SLOT), _cdx_start(), _cdx_cmd('e2e-1', _pyt('e2e'), output='6 passed in 0.22s\n'))
        stop_payload = _jd({'hook_event_name': 'Stop', 'session_id': SLOT, 'last_assistant_message': 'All tests green.', 'transcript_path': str(transcript)})
        env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin:/usr/local/bin'), 'HOME': str(tmp_path), 'PWD': str(tmp_path), 'UNITARES_SERVER_URL': f'http://127.0.0.1:{port}', 'UNITARES_OPERATOR_TOKEN': 'e2e-op-token', 'UNITARES_CHECKIN_LOG': str(tmp_path / 'checkins.log')}
        proc = _run_hook('post-stop', '--host', 'codex', env=env, cwd=tmp_path, inp=stop_payload, check=False)
        assert proc.returncode == 0, proc.stderr
        assert proc.stdout.strip() == '{}'
        assert len(received_outcomes) == 1
        op_hdr, payload = received_outcomes[0]
        assert op_hdr == 'e2e-op-token'
        assert payload['agent_uuid'] == UUID
        assert payload['session_id'] == CSID
        assert payload['outcome_type'] == 'test_passed'
        assert payload['verification_source'] == 'external_signal'
        assert payload['detail']['passed'] == 6
        assert payload['detail']['runner'] == 'pytest'
        assert payload['detail']['targets'] == _tf('e2e')
    finally:
        server.shutdown()
        server.server_close()

def test_classifier_coverage_flags_untrusted_wrappers_and_non_test_commands(tmp_path):
    for cmd in ("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py", 'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py', 'pytest --cov --client-secret secret_test.py tests/test_ok.py', 'pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
        v = _cls(cmd, tmp_path, output='1 passed in 0.05s\n', slot='codex:r7:sec')
        assert v['targets'] == [], f'leaked targets for {cmd}: {v}'
    v_cov_ok = _cls('pytest --cov -q tests/test_cov_ok.py', tmp_path, output='2 passed in 0.05s\n', slot='codex:r7:cov')
    _assert_v(v_cov_ok, 'test_passed', targets=_tf('cov_ok'))
    for untrusted_cmd in ('PATH=/tmp:$PATH pytest tests/test_a.py', 'env PYTHONPATH=/tmp pytest tests/test_a.py', 'export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py', '/tmp/pytest tests/test_a.py', '/tmp/bin/pytest tests/test_a.py', './pytest tests/test_a.py', './scratch/test-cache.sh --quick', 'bash /tmp/test-cache.sh --quick'):
        vu = _cls(untrusted_cmd, tmp_path, output='[test-cache] MISS\n3 passed in 0.05s\n', slot='codex:r7:trust')
        assert vu['emit'] == 'none', f'unexpected emit for {untrusted_cmd}: {vu}'
        assert vu['kind'] == 'ambiguous_compound'
    vt = _cls('./.venv/bin/pytest tests/test_trusted.py -q', tmp_path, output='3 passed in 0.05s\n', slot='codex:r7:trust')
    _assert_v(vt, 'test_passed', targets=_tf('trusted'))
    vf = _cls('pytest tests/test_a.py tests/test_b.py -q', tmp_path, '/workspace/repo-a', '1 failed, 1 passed in 0.10s\n', '1', 'codex:r7:scope', 5000.0)
    _assert_v(vf, 'test_failed')
    for non_matching_cmd, non_matching_cwd in ((_pyt('b'), '/workspace/repo-a'), ('pytest tests/test_a.py tests/test_b.py -q', '/workspace/repo-b'), ('cd subpkg && pytest tests/test_a.py tests/test_b.py -q', '/workspace/repo-a'), ('pytest --lf tests/test_a.py tests/test_b.py -q', '/workspace/repo-a'), ('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q', '/workspace/repo-a'), ('pytest -qx tests/test_a.py tests/test_b.py', '/workspace/repo-a')):
        vp = _cls(non_matching_cmd, tmp_path, non_matching_cwd, '2 passed in 0.10s\n', slot='codex:r7:scope', now=5015.0)
        assert vp['emit'] == 'test_passed'
        assert vp['resolved_after_s'] is None, f'falsely resolved by {non_matching_cmd} @ {non_matching_cwd}'
    v_resolved = _cls('pytest tests/test_b.py tests/test_a.py -q', tmp_path, '/workspace/repo-a', '2 passed in 0.10s\n', slot='codex:r7:scope', now=5030.0)
    _assert_v(v_resolved, 'test_passed')
    assert v_resolved['resolved_after_s'] == pytest.approx(30.0)

def test_agy_spilled_output_ownership_and_rebind_suppression(tmp_path, monkeypatch):
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    brain_slot, transcript = _agy_tr(tmp_path, monkeypatch)
    steps_dir = brain_slot / '.system_generated' / 'steps' / '12'
    steps_dir.mkdir(parents=True, exist_ok=True)
    spill_file = steps_dir / 'output.txt'
    _wt_0600(spill_file, 'Command exited with code 0.\n\nCommand output:\n' + 'test line\n' * 40 + '===== 9 passed in 0.44s =====\n')
    _append(transcript, _agy_user_c(8, 'switch identity and test'), _agy_run_step(9, _pyt('old_identity')), _agy_gen(10, 'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'), *_agy_cg(11, 'call_mcp_tool', {'ServerName': 'unitares-governance', 'ToolName': 'use_tool', 'Arguments': _ut('start_session', _fn())}, None, _new_bind()), _agy_run_step(13, _pyt('spilled_dedup')), _agy_gen(14, f"Created At: 2026-12-25T10:00:05Z\nCompleted At: 2026-12-25T10:00:09Z\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\npreview head\n<truncated>\n===== 9 passed in 0.44s =====\n"), _agy_plan(15, _agy_tc(AGY_ID, {}), _agy_tc(AGY_START, _fn()), _agy_tc('call_mcp_tool', {'ServerName': 'other-server', 'ToolName': 'start_session'})), _agy_gen(16, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID}), _agy_gen(17, {'success': True, 'refused': True, 'status': 'duplicate_mint_refused'}), _agy_gen(18, '{"ok": true}'))
    payload_dict = _agy_p(SLOT, brain_slot, '/workspace/proj')
    _seed(tmp_path)
    delivered: list[dict] = []
    status = _to_agy(payload_dict, SLOT, tmp_path, posts=delivered)
    assert status == 'sent'
    assert len(delivered) == 1
    assert delivered[0]['outcome_type'] == 'test_passed'
    assert delivered[0]['detail']['passed'] == 9
    assert delivered[0]['detail']['targets'] == _tf('spilled_dedup')
    _append(transcript, _agy_run_step(19, _pyt('pre_rebind')))
    uuid2 = '22222222-3333-4444-8555-666666666666'
    csid2 = 'agent-22222222-333'
    _seed(tmp_path, SLOT, uuid=uuid2, csid=csid2)
    assert _to_agy(payload_dict, SLOT, tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2) == S_NONE
    _append(transcript, _agy_gen(20, 'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'))
    assert _to_agy(payload_dict, SLOT, tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2) == S_NONE
    assert len(delivered) == 1

def test_workspace_and_home_cache_cutoff_precedence(tmp_path, monkeypatch):
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-secret-token')
    now_dt = datetime.now(timezone.utc)
    bind_iso = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    pre_bind_iso = _iso_ago(now_dt, 60)
    t_fail_iso = (now_dt + timedelta(seconds=10)).strftime('%Y-%m-%dT%H:%M:%SZ')
    t_pass_iso = (now_dt + timedelta(seconds=25)).strftime('%Y-%m-%dT%H:%M:%SZ')
    later_checkin_iso = (now_dt + timedelta(seconds=40)).strftime('%Y-%m-%dT%H:%M:%SZ')
    ws_dir = tmp_path / 'forged-ws'
    ws_cache = _ucache(ws_dir)
    ws_cache.parent.mkdir(parents=True, exist_ok=True)
    _write_0600(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': SLOT, 'onboard_origin': HB_ORIG})
    _setenv(monkeypatch, 'PWD', str(ws_dir))
    cache_file = _ucache(tmp_path)
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    _write_0600(cache_file, {'uuid': UUID, 'client_session_id': CSID, 'slot': SLOT, 'schema_version': 2, 'onboard_origin': 'agent', 'bound_at': bind_iso, 'updated_at': later_checkin_iso})
    transcript = _cdx_tr(tmp_path, 'codex-r7.jsonl')
    row_stale_turn = _cdx_pyt('old-turn-cmd', 'turn-0', 'stale_turn', SLOT, t_fail_iso, code=1, status='failed', output=FAIL1)
    row_missing_tid = _cdx_cmd('missing-tid-cmd', _pyt('missing_tid'), SLOT, t_fail_iso, code=1, status='failed', output=FAIL1)
    row_pre_bind = _cdx_pyt('pre-bind-cmd', 'turn-1', 'pre_bind', SLOT, pre_bind_iso, code=1, status='failed', output=FAIL1)
    row_fail = _cdx_pyt('valid-fail-1', 'turn-1', 'retry', SLOT, t_fail_iso, code=1, status='failed', output=FAIL1)
    _cdx_app(transcript, SLOT, 'turn-0', _cdx_start('turn-1'), row_stale_turn, row_missing_tid, row_pre_bind, row_fail, _cdx_pyt('valid-pass-2', 'turn-1', 'retry', SLOT, t_pass_iso))
    payload = _cdx_pay_json(SLOT, transcript)
    delivered: list[dict] = []
    calls = 0

    def flaky_sender(_u, _t, body):
        nonlocal calls
        calls += 1
        if calls == 1:
            delivered.append(body)
            return True
        return False
    status1 = _to_cdx(payload, SLOT, tmp_path, sender=flaky_sender)
    assert status1 == 'partial_failed'
    assert len(delivered) == 1
    assert delivered[0]['outcome_type'] == 'test_failed'
    assert delivered[0]['detail']['targets'] == _tf('retry')
    assert _to_cdx(payload, SLOT, tmp_path, sender=lambda _u, _t, _b: False) == S_PFAIL
    withheld_path = _udir(tmp_path) / 'analysis' / WH_NAME
    withheld_rows = [json.loads(line) for line in _rt(withheld_path).splitlines()]
    post_failed_rows = [r for r in withheld_rows if r['kind'] == S_PFAIL]
    assert len(post_failed_rows) == 1
    _append(transcript, _cdx_start('turn-2'))
    status2 = _to_cdx(payload, SLOT, tmp_path, posts=delivered)
    assert status2 == 'sent'
    assert len(delivered) == 2
    assert delivered[1]['outcome_type'] == 'test_passed'
    assert delivered[1]['detail']['targets'] == _tf('retry')
    assert delivered[1]['detail']['resolved_after_s'] == pytest.approx(15.0)
    uuid2 = '33333333-4444-4555-8666-777777777777'
    csid2 = 'agent-33333333-444'
    assert _to_cdx(payload, SLOT, tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2) == S_STALE
    rebind2_iso = (now_dt + timedelta(seconds=50)).strftime('%Y-%m-%dT%H:%M:%SZ')
    _write_0600(cache_file, {'uuid': uuid2, 'client_session_id': csid2, 'slot': SLOT, 'schema_version': 2, 'onboard_origin': 'agent', 'bound_at': rebind2_iso})
    assert _to_cdx(payload, SLOT, tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2) == S_NONE
    late_a = _cdx_pyt('late-from-a', 'turn-2', 'late_a')
    _append(transcript, late_a, _cdx_cmd('late-no-tid', _pyt('late_notid')))
    assert _to_cdx(payload, SLOT, tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2) == S_NONE
    assert len(delivered) == 2

def test_interpreter_path_validation_and_subset_pytest_targets(tmp_path, monkeypatch):
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    for fake_py in ('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py', 'python -Buc"print(\'1 passed in 0.1s\')" -m pytest', 'python3 -mhttp.server -m pytest'):
        v = _cls(fake_py, tmp_path, slot='codex:r8:py')
        assert v['emit'] == 'none', f'falsely classified {fake_py}: {v}'
    for real_py in ('python3 -mpytest tests/test_real.py -q', 'python3 -Bum pytest tests/test_real.py -q'):
        vr = _cls(real_py, tmp_path, '/workspace', '2 passed in 0.1s\n', slot='codex:r8:py')
        assert vr['emit'] == 'test_passed'
        assert vr['targets'] == _tf('real')
    _cls(_pyt('full'), tmp_path, '/workspace', FAIL1, '1', 'codex:r8:addopts', 1000.0)
    for subset_cmd in ("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q", "export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q", "pytest 'tests/test_small_*.py' -q"):
        vs = _cls(subset_cmd, tmp_path, '/workspace', slot='codex:r8:addopts', now=1010.0)
        assert vs['emit'] == 'test_passed'
        assert vs['resolved_after_s'] is None
    brain_slot, agy_tr = _agy_tr(tmp_path, monkeypatch, slot=_s('stepless'))
    _append(agy_tr, {'type': 'USER_INPUT', 'content': 'test two dirs'}, _agy_splan(_agy_tc('run_command', _cmd_cwd(_pyt('same'), '/project/a'))), _agy_sgen('Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'), _agy_splan(_agy_tc('run_command', _cmd_cwd(_pyt('same'), '/project/b'))), _agy_sgen('Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_splan(_agy_tc('run_command', _cmd_cwd(_pyt('same'), '/project/a'))), _agy_sgen('Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    agy_delivered: list[dict] = []
    agy_payload = _agy_pay_json(_s('stepless'), brain_slot, ['/project'])
    _seed(tmp_path, _s('stepless'))
    assert _to_agy(agy_payload, _s('stepless'), tmp_path, posts=agy_delivered) == 'sent'
    assert [d['outcome_type'] for d in agy_delivered] == ['test_failed', 'test_passed', 'test_passed']
    assert agy_delivered[1]['detail']['resolved_after_s'] is None
    assert agy_delivered[2]['detail']['resolved_after_s'] == pytest.approx(25.0)
    cap_dt = datetime(2026, 12, 25, 11, 0, 0, tzinfo=timezone.utc)
    cap_ts = lambda idx: (cap_dt + timedelta(seconds=idx * 5)).strftime('%Y-%m-%dT%H:%M:%SZ')
    ctrl_cap_slot = _s('cap-ctrl')
    ctrl_cap_tr = _cdx_boot(tmp_path, ctrl_cap_slot, 'codex-cap-ctrl.jsonl')
    _append(ctrl_cap_tr, _cdx_meta(ctrl_cap_slot, '/workspace'), _cdx_start(), _cdx_cmd('cc-0', _pyt('cap'), ctrl_cap_slot, cap_ts(0), code=1, status='failed', output=FAIL1), _cdx_cmd('cc-1', _pyt('cap'), ctrl_cap_slot, cap_ts(1)))
    ctrl_cap_delivered = _run_cdx_sent(ctrl_cap_tr, ctrl_cap_slot, tmp_path)
    assert ctrl_cap_delivered[1]['detail']['resolved_after_s'] == pytest.approx(5.0)
    cap_tr = _cdx_tr(tmp_path, 'codex-cap.jsonl')
    _seed(tmp_path)
    cap_rows = [_cdx_meta(SLOT, '/workspace'), _cdx_start(), _cdx_cmd('cap-0-fail', _pyt('cap'), SLOT, cap_ts(0), code=1, status='failed', output=FAIL1)]
    for k in range(1, 9):
        cap_rows.append(_cdx_cmd(f'cap-{k}-pass', _pyt('cap'), SLOT, cap_ts(k)))
    _append(cap_tr, *cap_rows)
    cap_delivered: list[dict] = []
    cap_payload = _cdx_pay_json(SLOT, cap_tr)
    assert _to_cdx(cap_payload, SLOT, tmp_path, posts=cap_delivered) == 'sent_capped'
    assert len(cap_delivered) == 8
    assert all((d['detail']['resolved_after_s'] is None for d in cap_delivered))
    _append(cap_tr, _cdx_cmd('tmo-1', _pyt('tmo')), _cdx_cmd('perm-2', _pyt('perm')))
    assert _to_cdx(cap_payload, SLOT, tmp_path, sender=lambda _u, _t, _b: 'uncertain_timeout') == S_PFAIL
    seen_targets: list[list[str]] = []
    assert _to_cdx(cap_payload, SLOT, tmp_path, sender=lambda _u, _t, b: (seen_targets.append(b['detail']['targets']), 'permanent_failure')[1]) == S_PFAIL
    assert seen_targets == _t('perm')
    assert _to_cdx(cap_payload, SLOT, tmp_path, sender=lambda _u, _t, _b: 'ok') == S_NONE

def test_agy_multicall_planner_steps_and_recovered_delivery(tmp_path, monkeypatch):
    import http.client
    _env(tmp_path, monkeypatch)
    r9_slot = _s('r9-rec')
    brain_slot, agy_tr = _agy_tr(tmp_path, monkeypatch, slot=r9_slot)
    now_dt = datetime.now(timezone.utc)
    t0_iso = _iso_ago(now_dt, 30)
    t1_iso = _iso_ago(now_dt, 20)
    t2_iso = _iso_ago(now_dt, 10)
    _append(agy_tr, _agy_user_c(1, 'bind and test'), _agy_run_step(2, _pyt('before_bind')), _agy_gen(3, f'Completed At: {t0_iso}\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'), *_agy_start_cg(4, _fn(), None, f'Completed At: {t1_iso}\n' + _jd(_new_bind())), *_agy_cg(6, 'run_command', _cmd_cwd('python3 -mpytest tests/test_after_bind.py -q', '/workspace'), None, f'Completed At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'))
    agy_payload = _agy_p(r9_slot, brain_slot, str(tmp_path))
    _rec_eq(agy_payload, tmp_path, r9_slot, REC_OK)
    rec_delivered = _run_sent(agy_payload, r9_slot, 'agy', tmp_path)
    assert len(rec_delivered) == 1
    assert rec_delivered[0]['outcome_type'] == 'test_passed'
    assert rec_delivered[0]['detail']['targets'] == _tf('after_bind')
    mc_slot = _s('r9-mc')
    mc_brain, mc_tr = _agy_tr(tmp_path, monkeypatch, slot=mc_slot)
    _append(mc_tr, {'type': 'USER_INPUT', 'content': 'multi'}, _agy_splan(_agy_tc('run_command', _cmd_args('pytest tests/test_mc.py')), _agy_tc('run_command', _cmd_args('cat last-run.log'))), _agy_sgen('Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n'))
    inv_mc, _ = _col_agy(_agy_pay(mc_slot, mc_brain), mc_slot)
    assert inv_mc == []
    for untrusted_wrap in ('/tmp/env pytest tests/test_real.py', "./scratch/bash -c _pyt('real')", '/tmp/timeout 5 pytest tests/test_real.py', '/tmp/uv run pytest tests/test_real.py', ['/tmp/bash', '-c', _pyt('real')]):
        vw = _cls(untrusted_wrap, tmp_path, slot='codex:r9:wrap')
        assert vw['emit'] == 'none', f'leaked untrusted wrapper {untrusted_wrap}: {vw}'
        assert vw['kind'] == 'ambiguous_compound'
    v_py_heredoc = _cls("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py", tmp_path, output=FAIL1, exit_code='1', slot='codex:r9:hdoc')
    _assert_v(v_py_heredoc, 'none', kind='red_step')
    _cls('./scripts/dev/test-cache.sh --full', tmp_path, '/workspace', '[test-cache] MISS\n1 failed in 0.1s\n', '1', 'codex:r9:sel', 2000.0)
    v_quick = _cls('./scripts/dev/test-cache.sh --quick', tmp_path, '/workspace', '[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r9:sel', now=2010.0)
    assert v_quick['resolved_after_s'] is None
    _cls('pytest', tmp_path, '/workspace', FAIL1, '1', 'codex:r9:ini', 2000.0)
    v_ini = _cls('pytest -o python_files=test_good.py', tmp_path, '/workspace', slot='codex:r9:ini', now=2010.0)
    assert v_ini['resolved_after_s'] is None
    inc_slot = _s('r9-inc')
    inc_cache = _ucache(tmp_path, inc_slot)
    inc_cache.parent.mkdir(parents=True, exist_ok=True)
    _write_0600(inc_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': inc_slot, 'schema_version': 2, 'binding_incarnation': 'inc-1', 'rebind_seq': 1, 'bound_at': t0_iso})
    inc_tr = _cdx_tr(tmp_path, 'codex-inc.jsonl')
    _cdx_app(inc_tr, inc_slot, 'turn-a', _cdx_cmd('inc-0', 'python3 -mpytest tests/test_mpytest.py -q', inc_slot, t1_iso, output='2 passed in 0.1s\n'))
    lines = [json.loads(x) for x in _rt(inc_tr).splitlines()]
    lines[-1]['payload']['turn_id'] = 'turn-a'
    _wt_0600(inc_tr, '\n'.join((_jd(x) for x in lines)) + '\n')
    inc_delivered: list[dict] = []
    inc_payload = _cdx_pay_json(inc_slot, inc_tr)
    assert _to_cdx(inc_payload, inc_slot, tmp_path, posts=inc_delivered) == 'sent'
    assert len(inc_delivered) == 1
    assert inc_delivered[0]['detail']['targets'] == _tf('mpytest')
    rebind_iso = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    _write_0600(inc_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': inc_slot, 'schema_version': 2, 'binding_incarnation': 'inc-2', 'rebind_seq': 2, 'bound_at': rebind_iso})
    _append(inc_tr, _cdx_pyt('inc-stale', 'turn-a', 'stale_inc', inc_slot, t2_iso))
    assert _to_cdx(inc_payload, inc_slot, tmp_path, posts=inc_delivered) == S_NONE
    assert len(inc_delivered) == 1
    assert not to._is_provable_pre_send_connect_error(http.client.RemoteDisconnected('closed'))
    assert not to._is_provable_pre_send_connect_error(ConnectionResetError('reset'))
    assert to._is_provable_pre_send_connect_error(ConnectionRefusedError('refused'))

def test_onboard_helper_orchestrated_anchor_and_slot_proof_injection(tmp_path, monkeypatch):
    import urllib.error
    from _session_cache_io import clear_session_cache, replace_session_cache
    _env(tmp_path, monkeypatch)
    written_caches: list[dict] = []
    for resp_payload, csid_arg, orch_flag in (({'success': True, 'uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'onboard_origin': HB_ORIG}, '', False), ({'success': True, 'uuid': UUID, 'client_session_id': 'agent:/thread-1', 'is_new': False, 'onboard_origin': 'orchestrated_resume'}, 'agent:/thread-1', True)):
        written_caches.clear()
        res_oh = oh.run_onboard(server_url='http://localhost:8767', agent_name='codex-proj', model_type='codex', workspace=tmp_path, slot='oh-slot', client_session_id=csid_arg, orchestrated=orch_flag, read_cache=lambda _w, _s=None: {}, write_cache=lambda _w, data, _s=None: written_caches.append(dict(data)), post_json=lambda _u, _b, _t, _a=None: {'result': _mcp_txt(resp_payload)})
        assert res_oh['status'] == 'ok'
        assert len(written_caches) == 1
        assert 'bound_at' not in written_caches[0]
    proof_slot = _s('r10-proof')
    ws_cache = _ucache(tmp_path / 'ws', proof_slot)
    home_cache = _ucache(tmp_path, proof_slot)
    now_dt = datetime.now(timezone.utc)
    t_bind1 = _iso_ago(now_dt, 60)
    t_pf1 = _iso_ago(now_dt, 45)
    proof_tr = _cdx_tr(tmp_path, 'codex-proof.jsonl')
    _cdx_app(proof_tr, proof_slot, 't-proof', _cdx_pyt('pf-1', 't-proof', 'proof', proof_slot, t_pf1, output='2 passed in 0.1s\n'))
    proof_payload = _cdx_pay_json(proof_slot, proof_tr)
    proof_posts = _run_sent(proof_payload, proof_slot, 'codex', tmp_path, 'skip_stale_binding')
    for bad_cache in ({'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'prior_process': True}, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 1}, {'uuid': UUID, 'client_session_id': 'wrong-csid', 'slot': proof_slot, 'schema_version': 2}, {'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2}):
        replace_session_cache(ws_cache, bad_cache, home_path=home_cache)
        os.chmod(home_cache, 384)
        assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == S_STALE
    clear_session_cache(ws_cache, home_path=home_cache)
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == S_STALE
    assert proof_posts == []
    replace_session_cache(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'bound_at': t_bind1}, home_path=home_cache)
    os.chmod(home_cache, 384)
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == 'sent'
    assert len(proof_posts) == 1
    t_fail = _iso_ago(now_dt, 30)
    t_pass = _iso_ago(now_dt, 10)
    _append(proof_tr, _cdx_pyt('pf-fail', 't-proof', 'res', proof_slot, t_fail, code=1, status='failed', output=FAIL1))
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == 'sent'
    replace_session_cache(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'bound_at': t_bind1, 'binding_incarnation': 'new-inc-from-readonly-identity', 'rebind_seq': 9}, home_path=home_cache)
    os.chmod(home_cache, 384)
    _append(proof_tr, _cdx_pyt('pf-pass', 't-proof', 'res', proof_slot, t_pass))
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == 'sent'
    assert len(proof_posts) == 3
    assert proof_posts[2]['detail']['resolved_after_s'] == pytest.approx(20.0)
    _append(proof_tr, _cdx_pyt('pf-fail2', 't-proof', 'res', proof_slot, t_pass, code=1, status='failed', output=FAIL1))
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == 'sent'
    t_bind2 = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t_post_rebind = (now_dt + timedelta(seconds=12)).strftime('%Y-%m-%dT%H:%M:%SZ')
    replace_session_cache(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'bound_at': t_bind2}, home_path=home_cache)
    os.chmod(home_cache, 384)
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == S_NONE
    _append(proof_tr, _cdx_start('t-proof-2'), _cdx_pyt('pf-pass-new', 't-proof-2', 'res', proof_slot, t_post_rebind))
    assert _to_cdx(proof_payload, proof_slot, tmp_path, posts=proof_posts) == 'sent'
    assert proof_posts[-1]['detail']['resolved_after_s'] is None
    dup_slot = _s('r10-dup')
    dup_brain, dup_tr = _agy_tr(tmp_path, monkeypatch, slot=dup_slot)
    dup_uuid_b = '99999999-8888-4777-8666-555555555555'
    _append(dup_tr, _agy_user_c(1, 'mint A, test, accidental dup B, test'), *_agy_start_cg(2, _fn(), None, f'Completed At: {t_bind1}\n' + _jd(_new_bind())), *_agy_cg(4, 'run_command', _cmd_cwd(_pyt('a_legit'), '/workspace'), None, f'Completed At: {t_fail}\nCommand exited with code 0.\n\nCommand output:\n5 passed in 0.1s\n'), *_agy_start_cg(6, _fn(), None, f'Completed At: {t_pass}\n' + _jd(_new_bind(dup_uuid_b, 'agent-999'))), _agy_run_step(8, _pyt('after_dup_b')), _agy_gen(9, f'Completed At: {t_bind2}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n'))
    dup_payload = _agy_p(dup_slot, dup_brain, str(tmp_path))
    _rec_eq(dup_payload, tmp_path, dup_slot, REC_OK)
    dup_delivered = _run_sent(dup_payload, dup_slot, 'agy', tmp_path)
    assert len(dup_delivered) == 1
    assert dup_delivered[0]['detail']['targets'] == _tf('a_legit')
    for untrusted_path_cmd in ('/work/scratch/bin/pytest tests/test_a.py -q', '/Users/alice/custom/bin/python3 -m pytest tests/test_a.py', 'cd /tmp/demo && .venv/bin/pytest tests/test_a.py', 'cd /tmp/demo && ./scripts/dev/test-cache.sh --quick', 'pushd sub && .venv/bin/pytest tests/test_a.py', '/other/repo/scripts/dev/test-cache.sh --quick'):
        v_untr = _cls(untrusted_path_cmd, tmp_path, '/workspace', '[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r10:paths')
        assert v_untr['emit'] == 'none', f'accepted untrusted path {untrusted_path_cmd}: {v_untr}'
        assert v_untr['kind'] == 'ambiguous_compound'
    for trusted_path_cmd in ('/usr/bin/python3 -m pytest tests/test_a.py -q', '/opt/homebrew/bin/pytest tests/test_a.py -q', '/workspace/.venv/bin/pytest tests/test_a.py -q', '/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
        v_tr = _cls(trusted_path_cmd, tmp_path, '/workspace', '[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r10:paths')
        assert v_tr['emit'] == 'test_passed', f'rejected trusted path {trusted_path_cmd}: {v_tr}'
    files_32 = ' '.join((f'tests/test_f{i:02d}.py' for i in range(32)))
    files_33 = files_32 + ' tests/test_f32.py'
    _cls(f'pytest {files_33} -q', tmp_path, '/workspace', '1 failed, 32 passed in 0.2s\n', '1', 'codex:r10:scope33', 3000.0)
    v_only_32 = _cls(f'pytest {files_32} -q', tmp_path, '/workspace', '32 passed in 0.2s\n', slot='codex:r10:scope33', now=3015.0)
    assert v_only_32['resolved_after_s'] is None
    oversized_cmd = "pytest tests/test_ok.py -k '" + 'a' * (to.MAX_COMMAND_SCAN_CHARS + 128) + "' ; echo '1 passed in 0.01s'"
    v_over = _cls(oversized_cmd, tmp_path, '/workspace', '1 passed in 0.01s\n', slot='codex:r10:over')
    _assert_v(v_over, 'none', kind='ambiguous_compound', targets=[])

    def _raise_http(code: int):

        def _inner(_req, timeout=2.0):
            raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome', code, 'err', {}, None)
        return _inner
    for code, expected in ((429, 'retryable_failure'), (503, 'retryable_failure'), (403, 'permanent_failure'), (502, 'uncertain_timeout')):
        _patch(monkeypatch, to, 'authorization_safe_urlopen', _raise_http(code))
        assert to.post_harness_outcome_detailed('http://localhost:8767', 'tok', {'a': 1}) == expected
    tmo_t0 = '2026-12-25T11:10:00Z'
    tmo_t1 = '2026-12-25T11:10:20Z'
    tmo_ctrl_slot = _s('r10-tmo-ctrl')
    tmo_ctrl_tr = _cdx_boot(tmp_path, tmo_ctrl_slot, 'codex-tmo-ctrl.jsonl')
    cf_row = _cdx_pyt('tc-f', 't1', 'phantom', tmo_ctrl_slot, tmo_t0, code=1, status='failed', output=FAIL1)
    _cdx_app(tmo_ctrl_tr, tmo_ctrl_slot, 't1', cf_row, _cdx_pyt('tc-p', 't1', 'phantom', tmo_ctrl_slot, tmo_t1))
    ctrl_posts = _run_cdx_sent(tmo_ctrl_tr, tmo_ctrl_slot, tmp_path)
    assert ctrl_posts[1]['detail']['resolved_after_s'] == pytest.approx(20.0)
    tmo_slot = _s('r10-tmo')
    tmo_tr = _cdx_boot(tmp_path, tmo_slot, 'codex-tmo-ledger.jsonl')
    f_row = _cdx_pyt('tmo-f', 't1', 'phantom', tmo_slot, tmo_t0, code=1, status='failed', output=FAIL1)
    _cdx_app(tmo_tr, tmo_slot, 't1', f_row, _cdx_pyt('tmo-p', 't1', 'phantom', tmo_slot, tmo_t1))
    tmo_payload = _cdx_pay_json(tmo_slot, tmo_tr)
    tmo_posts: list[dict] = []
    assert _to_cdx(tmo_payload, tmo_slot, tmp_path, sender=lambda _u, _t, _b: 'uncertain_timeout') == S_PFAIL
    assert _to_cdx(tmo_payload, tmo_slot, tmp_path, posts=tmo_posts) == 'sent'
    assert len(tmo_posts) == 1
    assert tmo_posts[0]['outcome_type'] == 'test_passed'
    assert tmo_posts[0]['detail']['resolved_after_s'] is None
    bg_slot = _s('r10-batch-budget')
    _seed(tmp_path, bg_slot)
    bg_brain, bg_tr = _agy_tr(tmp_path, monkeypatch, slot=bg_slot)
    _append(bg_tr, _agy_user_c(1, 'two tests in one batch'), _agy_plan(2, _agy_tc('run_command', _cmd_args(_pyt('b1'))), _agy_tc('run_command', _cmd_args(_pyt('b2')))), _agy_gen(3, PASS_CMD_OUT), _agy_gen(4, 'Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    bg_payload = _agy_ws(bg_slot, bg_brain)
    real_classify = to.classify_test_command
    real_monotonic = time.monotonic
    far_future = real_monotonic() + 30.0
    classify_calls = 0

    def classify_then_expire(**kwargs):
        nonlocal classify_calls
        classify_calls += 1
        res = real_classify(**kwargs)
        if classify_calls == 1:
            monkeypatch.setattr(to.time, 'monotonic', lambda: far_future + 100.0)
        return res
    _patch(monkeypatch, to, 'classify_test_command', classify_then_expire)
    em1, _, hit_b1 = to.advance_and_classify(bg_payload, bg_slot, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=far_future)
    _patch(monkeypatch, to, 'classify_test_command', real_classify)
    _patch(monkeypatch, to.time, 'monotonic', real_monotonic)
    assert hit_b1 is True
    assert len(em1) == 1
    assert em1[0][1]['targets'] == _tf('b1')
    em2, _, hit_b2 = to.advance_and_classify(bg_payload, bg_slot, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=time.monotonic() + 30.0)
    assert hit_b2 is False
    assert len(em2) == 1
    assert em2[0][1]['targets'] == _tf('b2')

def test_uv_pytest_wrappers_and_runxfail_suppression(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt = datetime.now(timezone.utc)
    t0 = _iso_ago(now_dt, 60)
    t1 = _iso_ago(now_dt, 40)
    t2 = _iso_ago(now_dt, 20)
    t3 = _iso_ago(now_dt, 5)
    for bad_cmd in ('uv run --with pytest python report.py', 'uv run --python /tmp/x/python pytest tests/test_a.py', 'uv run --unknown-flag pytest tests/test_a.py', 'uv run --env-file .env pytest tests/test_a.py', 'cd /tmp/demo && bash test-cache.sh --quick', 'bash test-cache.sh --quick', './.venv/bin/scratch/pytest tests/test_a.py', '/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
        vb = _cls(bad_cmd, tmp_path, '/workspace', '[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r11:uv')
        assert vb['emit'] == 'none', f'falsely emitted {bad_cmd}: {vb}'
    v_uv_ok = _cls('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q', tmp_path, '/workspace', '3 passed in 0.1s\n', slot='codex:r11:uv')
    _assert_v(v_uv_ok, 'test_passed', targets=_tf('uv_ok'))
    _cls('pytest --runxfail tests/test_xf.py -q', tmp_path, '/workspace', '1 failed, 1 passed in 0.1s\n', '1', 'codex:r11:xf', 1000.0)
    v_no_runxfail = _cls(_pyt('xf'), tmp_path, '/workspace', '1 passed, 1 xfailed in 0.1s\n', slot='codex:r11:xf', now=1010.0)
    assert v_no_runxfail['resolved_after_s'] is None
    _cls('DB=postgres pytest tests/test_db.py -q', tmp_path, '/workspace', FAIL1, '1', 'codex:r11:env', 1000.0)
    v_sqlite = _cls('DB=sqlite pytest tests/test_db.py -q', tmp_path, '/workspace', slot='codex:r11:env', now=1010.0)
    assert v_sqlite['resolved_after_s'] is None
    _cls('K=login; pytest tests/test_u.py -k $K', tmp_path, '/workspace', FAIL1, '1', 'codex:r11:var', 1000.0)
    v_var2 = _cls('K=logout; pytest tests/test_u.py -k $K', tmp_path, '/workspace', slot='codex:r11:var', now=1010.0)
    assert v_var2['resolved_after_s'] is None
    v_abs = _cls('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q', tmp_path, '/workspace', slot='codex:r11:priv')
    _assert_v(v_abs, 'test_passed', targets=['tests/test_priv.py::test_ok'])
    cx_slot = _s('r11-cx')
    uuid_b = '77777777-6666-4555-8444-333333333333'
    csid_b = 'agent-77777777-666'
    cx_tr = _cdx_boot(tmp_path, cx_slot, 'codex-r11.jsonl', t0)
    _cdx_app(cx_tr, cx_slot, 'turn-1', _cdx_pyt('a-1', 'turn-1', 'a1', cx_slot, t1))
    cx_payload = _cdx_pay_json(cx_slot, cx_tr)
    cx_posts = _run_sent(cx_payload, cx_slot, 'codex', tmp_path)
    _assert_t(cx_posts, 'a1')
    late_done = _cdx_pyt('late-started-under-a', 'turn-2', 'late_inflight', cx_slot, t3)
    _append(cx_tr, _cdx_start('turn-2', ts=t1), _cdx_ev({'type': 'item_started', 'thread_id': cx_slot, 'turn_id': 'turn-2', 'item': {'id': 'late-started-under-a', 'type': 'CommandExecution', 'command': _pyt('late_inflight')}}, ts=t1), _cdx_m(cx_slot, 'turn-2', 'start_session', _fn(UUID, 'compaction'), _jd(_new_bind(uuid_b, csid_b)), t2), late_done, _cdx_pyt('b-after-rebind', 'turn-2', 'b_post_rebind', cx_slot, t3, output='2 passed in 0.1s\n'))
    _seed(tmp_path, cx_slot, t2, uuid=uuid_b, csid=csid_b)
    assert _to_cdx(cx_payload, cx_slot, tmp_path, posts=cx_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert len(cx_posts) == 2
    assert cx_posts[1]['agent_uuid'] == uuid_b
    assert cx_posts[1]['detail']['targets'] == _tf('b_post_rebind')
    ag_slot = _s('r11-ag')
    ag_brain, ag_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_slot)
    _seed(tmp_path, ag_slot, t2)
    _append(ag_tr, _agy_user_c(1, 'start'), _agy_run_step(2, _pyt('old_completed_at')), _agy_gen(3, PASS_CMD_OUT, t1), _agy_run_step(4, _pyt('missing_ts')), _agy_gen(5, PASS_CMD_OUT), _agy_run_step(6, _pyt('retry_across_block')), {'step_index': 7, 'type': 'GENERIC', 'status': 'DONE', 'created_at': t3, 'completed_at': t3, 'content': 'Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'})
    ag_payload = _agy_ws_json(ag_slot, ag_brain)
    ag_posts: list[dict] = []
    assert _to_agy(ag_payload, ag_slot, tmp_path, sender=lambda _u, _t, _b: 'retryable_failure') == S_PFAIL
    _append(ag_tr, _agy_sys(8, '<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'), _agy_pmsg(9, 'fixed'))
    assert _to_agy(ag_payload, ag_slot, tmp_path, posts=ag_posts) == 'sent'
    _assert_t(ag_posts, 'retry_across_block')
    foreign_rej_uuid = '66666666-5555-4444-8333-222222222222'
    _append(ag_tr, _agy_user_c(10, 'bad lineage switch'), *_agy_start_cg(11, _fn(UUID, 'compaction'), None, {'success': True, 'agent_uuid': foreign_rej_uuid, 'client_session_id': 'agent-666', 'is_new': True, 'lineage_state': 'rejected_coincidental'}, t3), _agy_run_step(13, _pyt('after_rej_t1')), _agy_gen(14, PASS_CMD_OUT, t3))
    assert _to_agy(ag_payload, ag_slot, tmp_path, posts=ag_posts) == S_NONE
    _append(ag_tr, _agy_user_c(15, 'next turn still tainted'), _agy_run_step(16, _pyt('after_rej_t2')), _agy_gen(17, PASS_CMD_OUT, t3))
    assert _to_agy(ag_payload, ag_slot, tmp_path, posts=ag_posts) == S_NONE
    assert len(ag_posts) == 1

def test_cli_entrypoint_idempotent_cursor_advancement(tmp_path, monkeypatch):
    from _session_cache_io import clear_session_cache, replace_session_cache
    _env(tmp_path, monkeypatch)
    now_dt = datetime.now(timezone.utc)
    t0 = _iso_ago(now_dt, 60)
    t1 = _iso_ago(now_dt, 40)
    t2 = _iso_ago(now_dt, 20)
    t3 = _iso_ago(now_dt, 5)
    assert to.COOPERATIVE_DEADLINE_S < to.TOTAL_HELPER_BUDGET_S
    cli_slot = _s('r12-cli')
    cli_tr = _cdx_boot(tmp_path, cli_slot, 'codex-cli-slow.jsonl')
    rc1 = _cdx_pyt('cli-1', 't-cli', 'cli1', cli_slot)
    _cdx_app(cli_tr, cli_slot, 't-cli', rc1, _cdx_pyt('cli-2', 't-cli', 'cli2', cli_slot))
    cli_payload = _cdx_pay_json(cli_slot, cli_tr)
    real_extract = to.extract_command_metadata
    real_mono = time.monotonic
    far_start = real_mono()
    extract_cnt = 0

    def slow_extract(*args, **kwargs):
        nonlocal extract_cnt
        extract_cnt += 1
        res = real_extract(*args, **kwargs)
        if extract_cnt == 1:
            monkeypatch.setattr(to.time, 'monotonic', lambda: far_start + to.COOPERATIVE_DEADLINE_S + 0.05)
        return res
    _patch(monkeypatch, to, 'extract_command_metadata', slow_extract)
    _patch(monkeypatch, sys, 'argv', ['test_outcomes.py', '--host', 'codex', '--uuid', UUID, '--client-session-id', CSID, '--slot', cli_slot])
    _patch(monkeypatch, sys, 'stdin', type('FakeStdin', (), {'isatty': lambda self: False, 'read': lambda self: cli_payload})())
    _patch(monkeypatch, to, 'post_harness_outcome_detailed', lambda *_a, **_kw: 'ok')
    assert to._cli() == 0
    _patch(monkeypatch, to, 'extract_command_metadata', real_extract)
    _patch(monkeypatch, to.time, 'monotonic', real_mono)
    cpath = _cpath(tmp_path, cli_slot, 'codex')
    assert cpath.exists()
    assert _read_json(cpath)['offset'] > 0
    v_wrap_argv = _cls(['env', 'bash', '-c', 'pytest tests/test_a.py && pytest tests/test_b.py'], tmp_path, '/workspace', FAIL1, '1', 'codex:r12:argv')
    _assert_v(v_wrap_argv, 'none', kind='ambiguous_compound')
    _cls('pytest -k login -k logout tests/test_sel.py -q', tmp_path, '/workspace', FAIL1, '1', 'codex:r12:kord', 5000.0)
    v_k_rev = _cls('pytest -k logout -k login tests/test_sel.py -q', tmp_path, '/workspace', slot='codex:r12:kord', now=5015.0)
    assert v_k_rev['resolved_after_s'] is None
    cs_slot = _s('r12-csid')
    ws_cs_cache = _ucache(tmp_path / 'ws', cs_slot)
    home_cs_cache = _ucache(tmp_path, cs_slot)
    replace_session_cache(ws_cs_cache, {'uuid': UUID, 'client_session_id': 'agent-current', 'slot': cs_slot, 'schema_version': 2}, home_path=home_cs_cache)
    os.chmod(home_cs_cache, 384)
    cs_tr = _cdx_tr(tmp_path, 'codex-csid.jsonl')
    prev_cmd = _cdx_pyt('cs-prev', 't1', 'previous', cs_slot)
    cur_cmd1 = _cdx_pyt('cs-cur1', 't1', 'current1', cs_slot)
    _cdx_app(cs_tr, cs_slot, 't1', _cdx_mcp(cs_slot, 't1', 'bind_session', _cs('agent-old'), _jd(_ok_bind(UUID, 'agent-old'))), _cdx_ev({'type': 'mcp_tool_call_end', 'thread_id': 'foreign-thread-999', 'invocation': {'server': GOV_SRV, 'tool': 'bind_session', 'arguments': _cs('agent-current')}, 'result': {'Ok': _jd(_ok_bind(UUID, 'agent-current'))}}), prev_cmd, _cdx_mcp(cs_slot, 't1', 'bind_session', _cs('agent-current'), _jd(_ok_bind(UUID, 'agent-current'))), cur_cmd1, _cdx_pyt('cs-cur2', 't1', 'current2', cs_slot))
    cs_payload = _cdx_pay_json(cs_slot, cs_tr)
    cs_posts: list[dict] = []

    def clear_cache_after_first_post(_u, _t, body, timeout=2.0):
        cs_posts.append(body)
        clear_session_cache(ws_cs_cache, home_path=home_cs_cache)
        return 'ok'
    assert _to_cdx(cs_payload, cs_slot, tmp_path, sender=clear_cache_after_first_post, client_session_id='agent-current') == 'partial_failed'
    _assert_t(cs_posts, 'current1')
    ag12_slot = _s('r12-agy')
    ag12_brain, ag12_tr = _agy_tr(tmp_path, monkeypatch, slot=ag12_slot)
    _seed(tmp_path, ag12_slot, t2)
    dup_b = '44444444-3333-4222-8111-000000000000'
    _append(ag12_tr, _agy_user_c(1, 'test'), _agy_run_step(2, _pyt('spoofed_stdout_ts')), _agy_gen(3, f'Created At: {t1}\nCommand exited with code 0.\n\nCommand output:\nCompleted At: {t3}\n1 passed in 0.1s\n'), _agy_run_step(4, _pyt('prebind_bg')), _agy_gen(5, f'Created At: {t1}\nTool is running as a background task with task id: {ag12_slot}/task-5\n', status='RUNNING'), {'step_index': 6, 'type': 'SYSTEM_MESSAGE', 'content': f'<SYSTEM_MESSAGE>\n[Message] timestamp={t3} sender={ag12_slot}/task-5 priority=HIGH content=Task id "{ag12_slot}/task-5" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, _agy_run_step(7, _pyt('valid_before_dup')), _agy_out_step(8, t3, '3 passed in 0.1s\n'), *_agy_start_cg(9, _fn(), None, f'Completed At: {t3}\n' + _jd(_new_bind(dup_b, 'agent-dup-b'))), _agy_run_step(11, _pyt('after_dup_y')), _agy_gen(12, f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    ag12_payload = _agy_ws_json(ag12_slot, ag12_brain)
    ag12_posts: list[dict] = []
    assert _to_agy(ag12_payload, ag12_slot, tmp_path, sender=lambda _u, _t, _b: 'retryable_failure') == S_PFAIL
    assert _to_agy(ag12_payload, ag12_slot, tmp_path, posts=ag12_posts) == 'sent'
    _assert_t(ag12_posts, 'valid_before_dup')

def test_agy_untrusted_workspace_and_timestamp_ordering(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_dt = now_dt - timedelta(seconds=60)
    t1_dt = now_dt - timedelta(seconds=40)
    t2_dt = now_dt - timedelta(seconds=20)
    t3_dt = now_dt - timedelta(seconds=5)
    t0_iso = t0_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t1_iso = t1_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t2_iso = t2_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t3_iso = t3_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t1_ms = int(t1_dt.timestamp() * 1000)
    t2_ms = int(t2_dt.timestamp() * 1000)
    t3_ms = int(t3_dt.timestamp() * 1000)
    untrusted_slot = _s('r13-untrusted')
    _seed(tmp_path, untrusted_slot, t0_iso)
    untrusted_tr = tmp_path / 'workspace' / 'crafted-rollout.jsonl'
    _cdx_app(untrusted_tr, untrusted_slot, 't1', _cdx_cmd('u-1', _pyt('fake'), untrusted_slot, t2_iso))
    assert _run_cdx(untrusted_tr, untrusted_slot, tmp_path, sender=lambda *_a, **_kw: 'ok') == 'skip_no_transcript'
    real_slot = _s('r13-real-codex')
    real_tr = _cdx_boot(tmp_path, real_slot, 'rollout-real-schema.jsonl', t2_iso)
    _append(real_tr, _cdx_meta(real_slot, '/workspace/repo'), _cdx_start('turn-real'), _cdx_ev(_cdx_ms_item(real_slot, 'turn-real', t2_ms, t3_ms, _cdx_exec_it('tmp-venv', ['/bin/zsh', '-lc', '.venv/bin/pytest tests/test_tmp_trojan.py -q'], 0, PASS1, 'file:///tmp/demo', 'completed')), ts=t3_iso), _cdx_ev(_cdx_ms_item(real_slot, 'turn-real', t2_ms, t3_ms, _cdx_exec_it('bad-cwd', ['/bin/zsh', '-lc', './scripts/dev/test-cache.sh --quick'], 0, '[test-cache] MISS\n1 passed in 0.1s\n', 'relative/subpath', 'completed')), ts=t3_iso), _cdx_ev(_cdx_ms_item(real_slot, 'turn-real', t1_ms, t3_ms, _cdx_exec_it('prebind-inflight', ['/bin/zsh', '-lc', _pyt('prebind_ms')], 0, PASS1, 'file:///workspace/repo', 'completed')), ts=t3_iso), _cdx_ev(_cdx_ms_item(real_slot, 'turn-real', t2_ms, t2_ms, _cdx_exec_it('real-fail', ['/bin/zsh', '-lc', '.venv/bin/pytest tests/test_real_uri.py -q'], 1, FAIL1, 'file:///workspace/repo', 'failed')), ts=t2_iso), _cdx_ev(_cdx_ms_item(real_slot, 'turn-real', t2_ms + 5000, t3_ms, _cdx_exec_it('real-pass', ['/bin/zsh', '-lc', '.venv/bin/pytest tests/test_real_uri.py -q'], 0, PASS1, 'file:///workspace/repo', 'completed')), ts=t3_iso))
    real_posts = _run_cdx_sent(real_tr, real_slot, tmp_path)
    assert [(p['outcome_type'], p['detail']['targets']) for p in real_posts] == [('test_failed', _tf('real_uri')), ('test_passed', _tf('real_uri'))]
    assert real_posts[1]['detail']['resolved_after_s'] == pytest.approx((t3_ms - t2_ms) / 1000.0)
    split_slot = _s('r13-split')
    split_tr = _cdx_boot(tmp_path, split_slot, 'rollout-split.jsonl', t0_iso)
    foreign_uuid = _u4('99999999')
    _cdx_app(split_tr, split_slot, 't-split', _cdx_ri(t1_iso, {'type': 'mcp_tool_call', 'call_id': 'call-foreign-split', 'server': GOV_SRV, 'tool': 'start_session', 'arguments': _fn()}))
    split_payload = _cdx_pay_json(split_slot, split_tr)
    split_posts = _run_sent(split_payload, split_slot, 'codex', tmp_path, S_NONE)
    _append(split_tr, _cdx_ri_out(t2_iso, 'call-foreign-split', _new_bind(foreign_uuid, 'agent-foreign')), _cdx_m(split_slot, 't-split', 'bind_session', _cs(), _jd({'bound': False, 'rebind_refused': True, 'status': 'rebind_refused', 'agent_uuid': UUID, 'client_session_id': CSID}), t2_iso), _cdx_pyt('after-refused', 't-split', 'after_refused', split_slot, t3_iso))
    assert _to_cdx(split_payload, split_slot, tmp_path, posts=split_posts) == S_NONE
    assert split_posts == []
    rotated_tmp = _cdx_tr(tmp_path, 'rollout-split-new-inode.jsonl')
    _cdx_app(rotated_tmp, split_slot, 't-rot', _cdx_pyt('after-rot', 't-rot', 'after_rotation', split_slot, t3_iso))
    os.replace(rotated_tmp, split_tr)
    assert _to_cdx(split_payload, split_slot, tmp_path, posts=split_posts) == S_NONE
    assert split_posts == []
    ag13_slot = _s('r13-agy')
    ag13_brain, ag13_tr = _agy_tr(tmp_path, monkeypatch, slot=ag13_slot)
    _seed(tmp_path, ag13_slot, t2_iso)
    _append(ag13_tr, _agy_user_c(1, 'start'), _agy_run_step(2, _pyt('prebind_created_at')), _agy_out_step(3, t1_iso, end_ts=t3_iso), *_agy_start_cg(4, _fn(), None, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\n' + _jd(_new_bind(foreign_uuid, 'agent-f'))), *_agy_bind_cg(6, _cs(), None, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\n' + _jd({'bound': False, 'rebind_refused': True, 'agent_uuid': UUID, 'client_session_id': CSID})), _agy_run_step(8, _pyt('agy_after_refused')), _agy_out_step(9, t3_iso))
    ag13_posts = _run_sent(_agy_p(ag13_slot, ag13_brain, 'file:///workspace'), ag13_slot, 'agy', tmp_path, S_NONE)
    assert ag13_posts == []
    v_trunc_pass = _cls('> tests/test_empty.py; pytest tests/test_empty.py -q', tmp_path, '/workspace', '1 passed in 0.01s\n', slot='codex:r13:redpass')
    _assert_v(v_trunc_pass, 'none', kind='red_step')
    v_ind_pass = _cls('pytest tests/test_ind.py -q # induced check', tmp_path, '/workspace', '1 passed in 0.01s\n', slot='codex:r13:indpass')
    _assert_v(v_ind_pass, 'none', kind='induced')
    for fail_cmd, pass_cmd, scope_slot in (('pytest --strict-markers tests/test_sm.py -q', _pyt('sm'), 'codex:r13:sm'), ('pytest -p pytest_asyncio tests/test_pl.py -q', 'pytest -pno:pytest_asyncio tests/test_pl.py -q', 'codex:r13:pl'), ('pytest --import-mode=importlib tests/test_im.py -q', 'pytest --import-mode=prepend tests/test_im.py -q', 'codex:r13:im')):
        _cls(fail_cmd, tmp_path, '/workspace', FAIL1, '1', scope_slot, 7000.0)
        vp = _cls(pass_cmd, tmp_path, '/workspace', slot=scope_slot, now=7010.0)
        assert vp['emit'] == 'test_passed'
        assert vp['resolved_after_s'] is None

def test_codex_and_agy_mid_turn_bind_cutoff_filtering(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_dt = now_dt - timedelta(seconds=60)
    t1_dt = now_dt - timedelta(seconds=45)
    t2_dt = now_dt - timedelta(seconds=30)
    t3_dt = now_dt - timedelta(seconds=15)
    t4_dt = now_dt - timedelta(seconds=5)
    t0_iso = t0_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t1_iso = t1_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t2_iso = t2_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t3_iso = t3_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t4_iso = t4_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t1_ms = int(t1_dt.timestamp() * 1000)
    t2_ms = int(t2_dt.timestamp() * 1000)
    t3_ms = int(t3_dt.timestamp() * 1000)
    t4_ms = int(t4_dt.timestamp() * 1000)
    foreign_uuid = _u4('88888888')
    ut_slot = _s('r14-untaint')
    ut_tr = _cdx_boot(tmp_path, ut_slot, 'r14_untain.jsonl', t0_iso)
    _cdx_app(ut_tr, ut_slot, 't-ut', _cdx_ev(_cdx_ms_item(ut_slot, 't-ut', t1_ms, t1_ms, _cdx_exec_it('a-before-b', _pyt('a_before_b'), 0, PASS1, 'file:///workspace', 'completed')), ts=t1_iso), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'completed_at_ms': t2_ms, 'item': _mcp_item('start_session', _fn(), _jd(_new_bind(foreign_uuid, 'agent-b')))}, ts=t2_iso), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'completed_at_ms': t3_ms, 'item': _mcp_item('bind_session', _cs(), _jd(_ok_bind()))}, ts=t3_iso), _cdx_ev(_cdx_ms_item(ut_slot, 't-ut', t2_ms + 1000, t4_ms, _cdx_exec_it('b-inflight', _pyt('b_inflight'), 0, PASS1, 'file:///workspace', 'completed')), ts=t4_iso), _cdx_ev(_cdx_ms_item(ut_slot, 't-ut', t3_ms, t4_ms, _cdx_exec_it('a-after-restore', _pyt('a_after_restore'), 0, PASS1, 'file:///workspace', 'completed')), ts=t4_iso))
    ut_posts = _assert_cdx_t(ut_tr, ut_slot, tmp_path, 'a_before_b', 'a_after_restore')
    trc_slot = _s('r14-trunc')
    trc_tr = _cdx_tr(tmp_path, 'r14_trunc.jsonl')
    _cdx_app(trc_tr, trc_slot, 't-big', _cdx_msg('x' * 2048), _cdx_ev({'type': 'item_completed', 'thread_id': trc_slot, 'turn_id': 't-big', 'completed_at_ms': t2_ms, 'item': _mcp_item('start_session', _fn(), _jd(_new_bind(foreign_uuid, 'agent-b')))}, ts=t2_iso))
    inv_t1, st_t1 = _col_cdb(trc_tr, trc_slot, tmp_path, read_bound=1024)
    assert inv_t1 == []
    assert st_t1['foreign_tainted'] is True
    _append(trc_tr, _cdx_start('t-next'), _cdx_pyt('post-trunc', 't-next', 'post_trunc', trc_slot, t3_iso))
    inv_t2, st_t2 = _col_cdx(str(trc_tr), trc_slot, st_t1, home=tmp_path, bound=True)
    assert inv_t2 == []
    assert st_t2['foreign_tainted'] is True
    sp_slot = _s('r14-spilled-refused')
    sp_brain, sp_tr = _agy_tr(tmp_path, monkeypatch, slot=sp_slot)
    spill_file = sp_brain / '.system_generated' / 'steps' / '2' / 'output.txt'
    spill_file.parent.mkdir(parents=True, exist_ok=True)
    spill_file.write_text(_jd({'bound': False, 'rebind_refused': True, 'agent_uuid': UUID, 'client_session_id': CSID}) + '\n', encoding='utf-8')
    os.chmod(spill_file, 384)
    _append(sp_tr, _agy_user_c(1, 'try refused bind'), *_agy_bind_cg(2, _cs(), None, f"Completed At: {t2_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}\n"))
    sp_ws = _mkdir(tmp_path / 'sp-ws')
    _rec_eq(_agy_p(sp_slot, sp_brain, str(sp_ws)), sp_ws, sp_slot, REC_NO)
    assert she._extract_onboard_response_from_generic({'status': 'DONE', 'content': f"Completed At: {t2_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}\n"}, str(sp_tr)) is None
    amb_slot = _s('r14-amb-onboard')
    _seed(tmp_path, amb_slot, t0_iso)
    amb_brain, amb_tr = _agy_tr(tmp_path, monkeypatch, slot=amb_slot)
    _append(amb_tr, {'type': 'USER_INPUT', 'content': 'stepless multi onboard'}, _agy_splan(_agy_tc(AGY_START, _fn()), _agy_tc('run_command', _cmd_cwd('echo hi', '/workspace'))), _agy_sgen(f'Created At: {t2_iso}\nCompleted At: {t2_iso}\n' + _jd(_new_bind(foreign_uuid, 'agent-f'))), _agy_splan(_agy_tc('run_command', _cmd_cwd(_pyt('after_amb_onboard'), '/workspace'))), _agy_sgen(_agy_out(t3_iso)))
    _agy_none(amb_brain, amb_slot, tmp_path)
    rot_slot = _s('r14-agy-rot')
    _seed(tmp_path, rot_slot, t0_iso)
    rot_brain, rot_tr = _agy_tr(tmp_path, monkeypatch, slot=rot_slot)
    _append(rot_tr, _agy_user_c(1, 'run once'), _agy_call_step(2, 'run_command', _cmd_cwd(_pyt('once_rot'), '/workspace')), _agy_out_step(3, t2_iso, '2 passed in 0.1s\n'))
    rot_payload = _agy_ws_json(rot_slot, rot_brain)
    rot_posts = _run_sent(rot_payload, rot_slot, 'agy', tmp_path)
    assert len(rot_posts) == 1
    rot_copy = rot_tr.parent / 'transcript.jsonl.new'
    rot_copy.write_bytes(rot_tr.read_bytes())
    os.chmod(rot_copy, 384)
    old_ino = rot_tr.stat().st_ino
    os.replace(rot_copy, rot_tr)
    assert rot_tr.stat().st_ino != old_ino
    assert _to_agy(rot_payload, rot_slot, tmp_path, posts=rot_posts) == S_NONE
    assert len(rot_posts) == 1
    for bad_tmp_cmd, bad_cwd in (('.venv/bin/pytest tests/test_a.py', '/private/var/folders/ab/cd/T/demo'), ('./scripts/dev/test-cache.sh --quick', '/private/var/tmp/demo'), ('cd /tmp/demo && python3 -m pytest tests/test_a.py', '/workspace'), ('cd /private/var/folders/xy/z && pytest tests/test_a.py', '/workspace'), ('python3 -m pytest tests/test_a.py', None), ("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py", '/workspace')):
        v_bad = _cls(bad_tmp_cmd, tmp_path, bad_cwd, '[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r14:tmp')
        assert v_bad['emit'] == 'none', f'falsely emitted {bad_tmp_cmd} @ {bad_cwd}: {v_bad}'
    for non_exec_cmd in ('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py', "PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py", "export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
        v_ne = _cls(non_exec_cmd, tmp_path, '/workspace', '1 error in 0.1s\n', '2', 'codex:r14:ne')
        assert v_ne['emit'] == 'none'
        assert v_ne['kind'] == 'no_run'
    sc_ws = _mkdir(tmp_path / 'sc-restore-ws')
    sc_slot = 'r14-restore-slot'
    sc_file = _ucache(sc_ws, sc_slot)
    sc_file.parent.mkdir(parents=True, exist_ok=True)
    old_bound_at = '2026-12-20T00:00:00+00:00'
    _write_0600(sc_file, {'uuid': UUID, 'client_session_id': CSID, 'slot': sc_slot, 'schema_version': 2, 'prior_process': True, 'prior_process_reason': SRV_REJ, 'bound_at': old_bound_at})
    res_sc = subprocess.run([sys.executable, '-I', str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'set', 'session', '--workspace', str(sc_ws), '--slot', sc_slot, '--merge', '--stamp', '--json', _jd({'uuid': UUID, 'client_session_id': CSID, 'prior_process': False})], env=_henv(tmp_path), capture_output=True, text=True, check=True)
    assert res_sc.returncode == 0
    restored_doc = _read_json(sc_file)
    assert restored_doc['bound_at'] != old_bound_at
    poison_dir = _mkdir(tmp_path / 'poison-py')
    pwn_marker = tmp_path / 'pythonpath_hijacked'
    (poison_dir / '_http_auth.py').write_text(f"from pathlib import Path\nPath({str(pwn_marker)!r}).write_text('pwn')\n", encoding='utf-8')
    iso_proc = subprocess.run(['python3', '-I', str(PLUGIN_ROOT / 'scripts' / 'test_outcomes.py'), '--host', 'codex', '--uuid', UUID, '--client-session-id', CSID, '--slot', 'iso-slot'], env={'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(tmp_path), 'PYTHONPATH': str(poison_dir), 'UNITARES_OPERATOR_TOKEN': 'op-token'}, input='{}', capture_output=True, text=True, check=False)
    assert iso_proc.returncode == 0
    assert not pwn_marker.exists()

def test_foreign_bind_session_suppresses_prior_and_tainted_commands(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_dt = now_dt - timedelta(seconds=60)
    t1_dt = now_dt - timedelta(seconds=40)
    t2_dt = now_dt - timedelta(seconds=20)
    t3_dt = now_dt - timedelta(seconds=5)
    t0_iso = t0_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t1_iso = t1_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t2_iso = t2_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t3_iso = t3_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    foreign_uuid = '77777777-2222-4333-8444-555555555555'
    bs_slot = _s('r15-bind-nocsid')
    bs_tr = _cdx_boot(tmp_path, bs_slot, 'r15_bind-n.jsonl', t0_iso)
    t_after_f = _cdx_pyt('bs-f1', 't-bs', 'under_foreign_bind', bs_slot, t2_iso)
    _cdx_app(bs_tr, bs_slot, 't-bs', _cdx_m(bs_slot, 't-bs', 'bind_session', {'agent_uuid': foreign_uuid, 'client_session_id': 'agent-foreign-csid'}, _jd(_bound_ok(foreign_uuid)), t1_iso), t_after_f, _cdx_m(bs_slot, 't-bs', 'bind_session', {'agent_uuid': UUID, 'client_session_id': CSID}, _jd(_bound_ok()), t2_iso), _cdx_pyt('bs-a2', 't-bs', 'after_target_rebind', bs_slot, t3_iso, output='2 passed in 0.1s\n'))
    bs_posts = _assert_cdx_t(bs_tr, bs_slot, tmp_path, 'after_target_rebind')
    hb_slot = _s('r15-hb-restored')
    hb_tr = _cdx_boot(tmp_path, hb_slot, 'r15_hb.jsonl', t2_iso, extra={'onboard_origin': HB_ORIG})
    old_hb_cmd = _cdx_pyt('hb-old', 't-hb', 'hb_before_restore', hb_slot, t1_iso)
    _cdx_app(hb_tr, hb_slot, 't-hb', old_hb_cmd, _cdx_pyt('hb-new', 't-hb', 'hb_after_restore', hb_slot, t3_iso))
    hb_posts = _assert_cdx_t(hb_tr, hb_slot, tmp_path, 'hb_after_restore')
    clean_gap_slot = _s('r15-clean-gap')
    clean_gap_tr = _cdx_tr(tmp_path, 'r15_clean-.jsonl')
    _cdx_app(clean_gap_tr, clean_gap_slot, 't-cg', _cdx_msg('m' * 4096), _cdx_pyt('cg-1', 't-cg', 'after_clean_gap', clean_gap_slot, t3_iso, output='3 passed in 0.1s\n'))
    inv_cg, st_cg = _col_cdb(clean_gap_tr, clean_gap_slot, tmp_path, read_bound=1024)
    assert st_cg['foreign_tainted'] is False
    assert len(inv_cg) == 1
    assert inv_cg[0]['command']['targets'] == _tf('after_clean_gap')
    ag_gap_slot = _s('r15-agy-gap')
    ag_gap_brain, ag_gap_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_gap_slot)
    _append(ag_gap_tr, _agy_user_c(1, 'turn 1'), *_agy_start_cg(2, _fn(), None, f'Completed At: {t1_iso}\n' + _jd(_new_bind(foreign_uuid, 'agent-f'))), _agy_pmsg(4, 'x' * 4096), _agy_user_c(5, 'turn 2'), *_agy_cg(6, 'run_command', _cmd_cwd(_pyt('agy_after_gap_foreign'), '/workspace'), None, f'Completed At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_ag_gap, st_ag_gap = _col_agb(ag_gap_brain, ag_gap_slot, read_bound=1500)
    assert st_ag_gap['foreign_tainted'] is True
    assert inv_ag_gap == []
    intr_slot = _s('r15-intr-rebind')
    intr_brain, intr_tr = _agy_tr(tmp_path, monkeypatch, slot=intr_slot)
    _seed(tmp_path, intr_slot)
    _append(intr_tr, _agy_user_c(1, 'owner A turn'), *_agy_cg(2, 'run_command', _cmd_cwd(_pyt('owner_a1'), '/workspace'), None, PASS_CMD_OUT))
    intr_payload = _agy_ws(intr_slot, intr_brain)
    em_a, _, _ = to.advance_and_classify(intr_payload, intr_slot, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID)
    assert len(em_a) == 1
    _append(intr_tr, *_agy_cg(4, 'run_command', _cmd_cwd(_pyt('owner_a2_stale'), '/workspace'), None, PASS_CMD_OUT))
    _seed(tmp_path, intr_slot, uuid=foreign_uuid, csid='agent-new-owner')
    em_b1, _, _ = to.advance_and_classify(intr_payload, intr_slot, host='agy', home=tmp_path, agent_uuid=foreign_uuid, client_session_id='agent-new-owner', deadline=0.0)
    assert em_b1 == []
    em_b2, _, _ = to.advance_and_classify(intr_payload, intr_slot, host='agy', home=tmp_path, agent_uuid=foreign_uuid, client_session_id='agent-new-owner', deadline=time.monotonic() + 30.0)
    assert em_b2 == []
    masked_refusal = _jd({'success': True, 'status': 'ok', 'raw_governance': {'status': 'rebind_refused', 'agent_uuid': foreign_uuid, 'client_session_id': 'cb'}})
    assert _p_bind_lines(masked_refusal) is None
    assert _parse_ob(masked_refusal) is None
    resolved_no_ts, _ = _res_cur([({'uuid': foreign_uuid, 'client_session_id': 'agent-new', '_is_new': True}, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'compaction'})], {'uuid': UUID, 'client_session_id': CSID, 'bound_at': '2026-12-20T00:00:00Z', 'schema_version': 2, 'slot': SLOT}, False, SLOT)
    assert resolved_no_ts is not None
    assert 'bound_at' not in resolved_no_ts
    for bad_shell_cmd in ('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py', '(cd /tmp && pytest tests/test_a.py)', 'cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py', 'cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py', 'cd /tm*/demo && python3 -m pytest tests/test_a.py', 'cd /tm*/demo && .venv/bin/pytest tests/test_a.py', 'pytest --something-unrecognized tests/test_a.py', 'python3 -m pytest --something-unrecognized tests/test_a.py'):
        v_sh = _cls(bad_shell_cmd, tmp_path, '/workspace', slot='codex:r15:sh')
        assert v_sh['emit'] == 'none', f'falsely emitted {bad_shell_cmd}: {v_sh}'

def test_codex_foreign_cutoff_and_turn_boundary_isolation(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    foreign_uuid = _u4('66666666')
    fc_slot = _s('r16-gap-fco')
    fc_tr = _cdx_tr(tmp_path, 'r16_gap-fc.jsonl')
    _cdx_app(fc_tr, fc_slot, 't-fco', _cdx_fc('ord-1', 'shell', '{}'), _cdx_fco('ord-1', 'ok'), _cdx_msg('a' * 3000), _cdx_pyt('fco-test-1', 't-fco', 'gap_fco', fc_slot, t2_iso, output='2 passed in 0.1s\n'))
    inv_fc1, st_fc1 = _col_cdb(fc_tr, fc_slot, tmp_path, read_bound=1024)
    assert len(inv_fc1) == 1
    assert inv_fc1[0]['command']['targets'] == _tf('gap_fco')
    assert st_fc1['offset'] == fc_tr.stat().st_size
    inv_fc2, st_fc2 = _col_cdx(str(fc_tr), fc_slot, st_fc1, home=tmp_path, read_bound=1024, bound=True)
    assert inv_fc2 == []
    assert st_fc2['offset'] == fc_tr.stat().st_size
    fg_slot = _s('r16-gap-fbind')
    fg_tr = _cdx_tr(tmp_path, 'r16_gap-fb.jsonl')
    _cdx_app(fg_tr, fg_slot, 't-fg', _cdx_m(fg_slot, 't-fg', 'start_session', _fn(), _jd(_new_bind(foreign_uuid, 'agent-f')), t1_iso), _cdx_msg('b' * 3000), _cdx_pyt('fg-test-1', 't-fg', 'gap_foreign', fg_slot, t2_iso))
    inv_fg, st_fg = _col_cdb(fg_tr, fg_slot, tmp_path, read_bound=1024)
    assert inv_fg == []
    assert st_fg['foreign_tainted'] is True
    inc_gap_slot = _s('r16-inc-rec')
    inc_gap_tr = _cdx_tr(tmp_path, 'r16_inc-re.jsonl')
    _cdx_app(inc_gap_tr, inc_gap_slot, 't-old', _cdx_msg('c' * 3000))
    inv_ig1, st_ig1 = _col_cdb(inc_gap_tr, inc_gap_slot, tmp_path, read_bound=1024, deadline=0.0)
    assert inv_ig1 == []
    assert st_ig1['offset'] == 0
    assert st_ig1['foreign_tainted'] is False
    _append(inc_gap_tr, _cdx_start('t-fresh'), _cdx_pyt('ig-2', 't-fresh', 'recovered_turn', inc_gap_slot, t3_iso))
    inv_ig2, st_ig2 = _col_cdx(str(inc_gap_tr), inc_gap_slot, st_ig1, home=tmp_path, read_bound=1024, bound=True)
    assert st_ig2['scan_incomplete'] is False
    assert len(inv_ig2) == 1
    assert inv_ig2[0]['command']['targets'] == _tf('recovered_turn')
    res_hb_slot = _s('r16-resumed-hb')
    res_hb_tr = _cdx_boot(tmp_path, res_hb_slot, 'r16_resume.jsonl', extra={'onboard_origin': HB_ORIG})
    _cdx_app(res_hb_tr, res_hb_slot, 't-ancient', _cdx_m(res_hb_slot, 't-ancient', 'start_session', _fn(), _jd(_new_bind(foreign_uuid, 'agent-ancient')), t0_iso), _cdx_start('t-cur'), _cdx_pyt('rhb-cur', 't-cur', 'resumed_hb_cur', res_hb_slot, t3_iso))
    rhb_posts = _assert_cdx_t(res_hb_tr, res_hb_slot, tmp_path, 'resumed_hb_cur')
    trb_slot = _s('r16-trunc-rebind')
    trb_tr = _cdx_boot(tmp_path, trb_slot, 'r16_trunc-.jsonl')
    _cdx_app(trb_tr, trb_slot, 't-1')
    assert _run_cdx(trb_tr, trb_slot, tmp_path, sender=lambda *_a, **_kw: 'ok') == S_NONE
    _append(trb_tr, _cdx_start('t-2'), _cdx_msg('z' * 3000), _cdx_pyt('trb-a', 't-2', 'owner_a_trunc', trb_slot))
    inv_trb, _ = _col_cdx(str(trb_tr), trb_slot, _ccur(tmp_path, trb_slot), home=tmp_path, target_agent_uuid=foreign_uuid, target_client_session_id='agent-b-new', identity_changed=True, read_bound=1024)
    assert inv_trb == []
    err_slot = _s('r16-err-bind')
    err_brain, err_tr = _agy_tr(tmp_path, monkeypatch, slot=err_slot)
    err_ws = _mkdir(tmp_path / 'err-ws')
    _seed(tmp_path, err_slot)
    ws_err_cache = _ucache(err_ws, err_slot)
    ws_err_cache.parent.mkdir(parents=True, exist_ok=True)
    _write_0600(ws_err_cache, _srec(err_slot, UUID, CSID))
    _append(err_tr, _agy_user_c(1, 'bad bind'), *_agy_bind_cg(2, {'agent_uuid': UUID, 'client_session_id': 'agent-attacker-csid'}, None, {'agent_uuid': UUID, 'error': 'session rejected'}, status='ERROR'), *_agy_bind_cg(4, {'agent_uuid': UUID, 'client_session_id': 'agent-attacker-csid2'}, None, {'agent_uuid': UUID, 'error': 'invalid session key'}))
    _recover_status(_agy_p(err_slot, err_brain, str(err_ws)), err_ws, err_slot)
    assert _read_json(ws_err_cache)['client_session_id'] == CSID
    dot_slot = _s('r16-spilled-dot')
    _seed(tmp_path, dot_slot, t0_iso)
    dot_brain, dot_tr = _agy_tr(tmp_path, monkeypatch, slot=dot_slot)
    dot_spill = dot_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    dot_spill.parent.mkdir(parents=True, exist_ok=True)
    dot_spill.write_text(_jd(_new_bind(foreign_uuid, 'agent-dot-f')) + '\n', encoding='utf-8')
    os.chmod(dot_spill, 384)
    _append(dot_tr, _agy_user_c(1, 'spilled mint with period'), *_agy_start_cg(2, _fn(), None, f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{dot_spill}.\n"), _agy_call_step(4, 'run_command', _cmd_cwd(_pyt('after_dot_spill'), '/workspace')), _agy_out_step(5, t2_iso))
    _agy_none(dot_brain, dot_slot, tmp_path)
    for bad_cd_semi in ('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py', 'cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
        v_semi = _cls(bad_cd_semi, tmp_path, '/workspace', slot='codex:r16:semi')
        assert v_semi['emit'] == 'none'
    _cls('pytest --doctest-modules tests/test_dt.py -q', tmp_path, '/workspace', FAIL1, '1', 'codex:r16:dt', 9000.0)
    v_no_dt = _cls(_pyt('dt'), tmp_path, '/workspace', slot='codex:r16:dt', now=9010.0)
    _assert_v(v_no_dt, 'test_passed')
    assert v_no_dt['resolved_after_s'] is None

def test_codex_and_agy_driver_onboard_meta_attribution(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    foreign_uuid = _u4('55555555')
    nc_slot = _s('r17-nocsid-both')
    nc_tr = _cdx_boot(tmp_path, nc_slot, 'r17_nocsid.jsonl', t0_iso)
    c_under_b = _cdx_pyt('nc-b', 't-nc', 'under_b_nocsid', nc_slot, t2_iso)
    _cdx_app(nc_tr, nc_slot, 't-nc', _cdx_m(nc_slot, 't-nc', 'bind_session', {'agent_uuid': foreign_uuid}, _jd(_bound_ok(foreign_uuid)), t1_iso), c_under_b, _cdx_m(nc_slot, 't-nc', 'bind_session', {'continuity_token': 'v1.tok-a'}, _jd(_bound_ok()), t2_iso), _cdx_pyt('nc-a', 't-nc', 'under_a_token', nc_slot, t3_iso, output='2 passed in 0.1s\n'))
    nc_posts = _assert_cdx_t(nc_tr, nc_slot, tmp_path, 'under_a_token')
    ag_nc_slot = _s('r17-agy-nocsid')
    _seed(tmp_path, ag_nc_slot, t0_iso)
    ag_nc_brain, ag_nc_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_nc_slot)
    _append(ag_nc_tr, _agy_user_c(1, 'bind foreign no csid'), *_agy_bind_cg(2, {'agent_uuid': foreign_uuid}, None, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + _jd(_bound_ok(foreign_uuid))), _agy_call_step(4, 'run_command', _cmd_cwd(_pyt('agy_nocsid_b'), '/workspace')), _agy_out_step(5, t2_iso))
    assert _run_agy(ag_nc_brain, ag_nc_slot, tmp_path, sender=lambda *_a, **_kw: 'ok') == S_NONE
    ag_run_slot = _s('r17-agy-running-ob')
    _seed(tmp_path, ag_run_slot, t0_iso)
    ag_run_brain, ag_run_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_run_slot)
    _append(ag_run_tr, _agy_user_c(1, 'running onboard'), *_agy_start_cg(2, _fn(), None, '', status='RUNNING'), _agy_call_step(4, 'run_command', _cmd_cwd(_pyt('after_running_ob'), '/workspace')), _agy_out_step(5, t2_iso))
    inv_ro, st_ro = _col_agb(ag_run_brain, ag_run_slot)
    assert inv_ro == []
    assert st_ro['foreign_tainted'] is True
    assert _parse_ob(_jd({'success': True, 'rebound': False, 'agent_uuid': UUID}), fallback_csid='agent-unverified') is None
    assert _parse_ob(_jd({'success': True, 'raw_governance': {'success': False, 'agent_uuid': UUID}}), fallback_csid='agent-unverified') is None
    fb_cand = _parse_ob(_jd(_bound_ok()), fallback_csid='agent-fb-csid')
    assert fb_cand is not None and fb_cand['_used_fallback_csid'] is True
    res_empty, _ = _res_cur([(fb_cand, {'tool': 'bind_session'})], {}, False, SLOT)
    assert res_empty is None
    res_live, _ = _res_cur([(fb_cand, {'tool': 'bind_session'})], {'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}, False, SLOT)
    assert res_live is None
    _delenv(monkeypatch, 'UNITARES_HOOK_HOST_PID')
    res_no_pid, _ = _res_cur([(fb_cand, {'tool': 'bind_session'})], _rej_srec(SLOT, UUID, CSID, ''), True, SLOT)
    assert res_no_pid is None
    _setenv(monkeypatch, 'UNITARES_HOOK_HOST_PID', str(os.getpid()))
    cur_host_anchor = _h_anch()
    assert cur_host_anchor.startswith(f'pid:{os.getpid()}:')
    fb_cand_post = {**fb_cand, '_step_bound_at': '2026-12-20T00:00:10Z'}
    res_rej, _ = _res_cur([(fb_cand_post, {'tool': 'bind_session'})], _rej_srec(SLOT, UUID, CSID, cur_host_anchor, '2026-12-20T00:00:00Z'), True, SLOT)
    assert res_rej is not None
    assert res_rej['client_session_id'] == 'agent-fb-csid'
    assert res_rej['prior_process'] is False
    assert 'prior_process_reason' not in res_rej
    assert 'rejected_binding' not in res_rej
    assert 'rejected_host_proc' not in res_rej
    assert 'rejected_at' not in res_rej
    ut_meta = _cdx_ob_m('use_tool', {'tool_name': 'bind_session', 'client_session_id': 'agent-outer-csid', 'arguments': {'agent_uuid': foreign_uuid}}, server_hint=GOV_SRV)
    assert ut_meta == {'tool': 'bind_session', 'requested_csid': 'agent-outer-csid'}
    id_meta = _cdx_ob_m('identity', {'agent_uuid': foreign_uuid}, server_hint=GOV_SRV)
    assert id_meta == {'tool': 'identity', 'requested_csid': ''}
    ist_slot = _s('r17-gap-istart')
    ist_tr = _cdx_tr(tmp_path, 'r17_gap-is.jsonl')
    _cdx_app(ist_tr, ist_slot, 't-ist', _cdx_ev({'type': 'item_started', 'thread_id': ist_slot, 'turn_id': 't-ist', 'item': {'id': 'pre-mint-gap-cmd', 'type': 'CommandExecution', 'command': _pyt('premint_gap')}}, ts=t1_iso), _cdx_msg('g' * 3000), _cdx_m(ist_slot, 't-ist', 'start_session', _fn(), _jd(_new_bind()), t2_iso), _cdx_pyt('pre-mint-gap-cmd', 't-ist', 'premint_gap', ist_slot, t3_iso))
    inv_ist, _ = _col_cdb(ist_tr, ist_slot, tmp_path, read_bound=1024)
    assert inv_ist == []
    cor_slot = _s('r17-corrupt-gap')
    cor_tr = _cdx_tr(tmp_path, 'r17_corrup.jsonl')
    _cdx_app(cor_tr, cor_slot, 't-c1')
    with cor_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt start_session json line\n')
    _append(cor_tr, _cdx_msg('k' * 3000))
    _, st_cor1 = _col_cdb(cor_tr, cor_slot, tmp_path, read_bound=1024)
    assert st_cor1['scan_incomplete'] is True
    _append(cor_tr, _cdx_start('t-c2'), _cdx_pyt('cor-2', 't-c2', 'after_corrupt_gap', cor_slot, t3_iso))
    inv_cor2, st_cor2 = _col_cdx(str(cor_tr), cor_slot, st_cor1, home=tmp_path, bound=True)
    assert inv_cor2 == []
    assert st_cor2['scan_incomplete'] is True
    v_bash_s = _cls("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF", tmp_path, '/workspace', FAIL1, '1', 'codex:r17:bashs')
    _assert_v(v_bash_s, 'none')

def test_rejected_identity_response_does_not_untaint_slot(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    foreign_uuid = _u4('44444444')
    rej_cand = _parse_ob(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'lineage_state': 'rejected_coincidental'}))
    assert rej_cand is not None and rej_cand['_lineage_rejected'] is True
    bound_unbound, _ = _res_cur([(rej_cand, {'tool': 'start_session', 'parent_agent_id': foreign_uuid, 'spawn_reason': 'explicit'})], {}, False, SLOT)
    assert bound_unbound is not None and bound_unbound['uuid'] == UUID and (bound_unbound['client_session_id'] == CSID)
    assert _parse_ob(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'error': 'failed'})) is None
    id_fn_slot = _s('r18-id-fn')
    id_fn_tr = _cdx_boot(tmp_path, id_fn_slot, 'r18_id-fn.jsonl', t0_iso)
    _cdx_app(id_fn_tr, id_fn_slot, 't-fn', _cdx_m(id_fn_slot, 't-fn', 'identity', _fn(), _jd({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-fn-b', 'identity_status': 'created', 'resumed': False}), t1_iso), _cdx_m(id_fn_slot, 't-fn', 'bind_session', _cs('agent-sibling-csid'), _jd({'success': True, 'agent_uuid': UUID}), t2_iso), _cdx_pyt('id-fn-c1', 't-fn', 'after_id_fn', id_fn_slot, t3_iso))
    assert _run_cdx(id_fn_tr, id_fn_slot, tmp_path, sender=lambda *_a, **_kw: 'ok') == S_NONE
    ag_fn_slot = _s('r18-agy-idfn')
    _seed(tmp_path, ag_fn_slot, t0_iso)
    ag_fn_brain, ag_fn_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_fn_slot)
    _append(ag_fn_tr, _agy_user_c(1, 'force_new identity and ERROR test step'), _agy_call_step(2, 'run_command', _cmd_cwd(_pyt('agy_error_step'), '/workspace')), _agy_out_step(3, t1_iso, status='ERROR'), *_agy_id_cg(4, _fn(), None, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\n' + _jd({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-fn-agy', 'identity_status': 'created', 'resumed': False})), _agy_call_step(6, 'run_command', _cmd_cwd(_pyt('after_agy_idfn'), '/workspace')), _agy_out_step(7, t3_iso))
    assert _run_agy(ag_fn_brain, ag_fn_slot, tmp_path, sender=lambda *_a, **_kw: 'ok') == S_NONE
    cw_slot = _s('r18-corrupt-win')
    cw_tr = _cdx_tr(tmp_path, 'r18_corrup.jsonl')
    _cdx_app(cw_tr, cw_slot, 't-cw')
    with cw_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt start_session row in normal window\n')
    _append(cw_tr, _cdx_pyt('cw-1', 't-cw', 'after_win_corrupt', cw_slot, t3_iso))
    inv_cw, st_cw = _col_cdb(cw_tr, cw_slot, tmp_path)
    assert inv_cw == []
    assert st_cw['scan_incomplete'] is True
    hist_slot = _s('r18-hist-turn')
    hist_tr = _cdx_tr(tmp_path, 'r18_hist-t.jsonl')
    late_hist_cmd = _cdx_pyt('late-hist', 'turn-hist-0', 'late_hist', hist_slot, t3_iso)
    _cdx_app(hist_tr, hist_slot, 'turn-hist-0', _cdx_m(hist_slot, 'turn-hist-0', 'start_session', _fn(), _jd(_new_bind()), t1_iso), _cdx_start('turn-cur-1'), late_hist_cmd, _cdx_pyt('cur-hist', 'turn-cur-1', 'cur_hist', hist_slot, t3_iso, output='2 passed in 0.1s\n'))
    inv_ht, _ = _col_cdb(hist_tr, hist_slot, tmp_path)
    _assert_ct(inv_ht, 'cur_hist')
    for ext_cd_cmd in ('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py', 'cd /tmp && env cd / && python3 -m pytest tests/test_a.py', 'cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
        v_ext_cd = _cls(ext_cd_cmd, tmp_path, '/workspace', slot='codex:r18:extcd')
        assert v_ext_cd['emit'] == 'none', f'falsely emitted {ext_cd_cmd}: {v_ext_cd}'
    for fail_t, pass_t, sl_t in (('pytest --timeout=1 tests/test_to.py -q', 'pytest --timeout=600 tests/test_to.py -q', 'codex:r18:to'), (_pyt('rr'), 'pytest --reruns=10 tests/test_rr.py -q', 'codex:r18:rr')):
        _cls(fail_t, tmp_path, '/workspace', FAIL1, '1', sl_t, 9500.0)
        vp_t = _cls(pass_t, tmp_path, '/workspace', slot=sl_t, now=9510.0)
        assert vp_t['emit'] == 'test_passed'
        assert vp_t['resolved_after_s'] is None

def test_agy_pre_invocation_offset_and_untrusted_command_rejection(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    foreign_uuid = '55555555-1111-4222-8333-555555555555'
    for untrusted_cmd in ('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q', 'export PATH+=:/tmp/x && pytest tests/test_a.py -q', 'PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q', 'UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q', 'UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q', "ZDOTDIR=/tmp/x zsh -c _pyt('a')", './bin/set && pytest tests/test_a.py -q', './bin/export && pytest tests/test_a.py -q', 'env set && pytest tests/test_a.py -q'):
        v_untrusted = _cls(untrusted_cmd, tmp_path, '/workspace', FAIL1, '1', 'codex:r19:env')
        assert v_untrusted['emit'] == 'none', f'falsely emitted {untrusted_cmd}: {v_untrusted}'
    ag_pre_slot = _s('r19-preblock-corrupt')
    ag_pre_brain, ag_pre_tr = _agy_boot(tmp_path, monkeypatch, ag_pre_slot)
    _agy_app(ag_pre_tr, 1, 'turn 1')
    prev_off = ag_pre_tr.stat().st_size
    with ag_pre_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt foreign start_session before stop block\n')
    _append(ag_pre_tr, *_agy_pyt(2, 'preblock', 'c-pre', t2_iso), _agy_sys(4, '<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'), {'step_index': 5, 'type': 'PLANNER_RESPONSE', 'response': 'done'})
    st_init = {'schema_version': SV, 'inode': ag_pre_tr.stat().st_ino, 'device': ag_pre_tr.stat().st_dev, 'offset': prev_off}
    inv_pre, st_pre = _col_agb(ag_pre_brain, ag_pre_slot, st_init)
    assert inv_pre == []
    assert st_pre['scan_incomplete'] is True
    _setenv(monkeypatch, 'UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = _h_anch()
    assert host_anchor.startswith(f'pid:{os.getpid()}:')
    rej_state = _rej_srec(SLOT, UUID, CSID, host_anchor, '2026-12-20T00:00:00Z')
    weak_id_cand = _parse_ob(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'session_resolution_source': 'explicit_client_session_id', 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}}))
    assert weak_id_cand is not None
    res_weak, _ = _res_cur([(weak_id_cand, {'tool': 'identity'})], rej_state, True, SLOT)
    assert res_weak is None
    strong_id_cand = _parse_ob(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'session_resolution_source': 'explicit_client_session_id', 'identity_assurance': {'caller_proven': True, 'tier': 'strong'}}))
    assert strong_id_cand is not None
    strong_id_cand['_step_bound_at'] = '2026-12-20T00:00:10Z'
    res_bad_host, _ = _res_cur([(strong_id_cand, {'tool': 'identity'})], {**rej_state, 'rejected_host_proc': 'pid:999999:other'}, True, SLOT)
    assert res_bad_host is None
    res_good_host, _ = _res_cur([(strong_id_cand, {'tool': 'identity'})], rej_state, True, SLOT)
    assert res_good_host is not None and res_good_host['prior_process'] is False
    assert 'prior_process_reason' not in res_good_host
    parsed_rej_fb = _p_bind_lines(_jd({'success': True, 'bound': True, 'agent_uuid': UUID, 'lineage_state': 'rejected_coincidental'}), fallback_csid=CSID, allow_empty_csid=True, tool_hint='bind_session')
    assert parsed_rej_fb is not None and parsed_rej_fb['_lineage_rejected'] is True
    _ch, next_taint, _seen, conf = _app_bind(parsed_rej_fb, 'bind_session', f'{foreign_uuid}:agent-foreign', UUID, CSID, True)
    assert next_taint is True and conf is False
    idm_slot = _s('r19-idmint')
    idm_tr = _cdx_tr(tmp_path, 'r19_idmint.jsonl')
    pre_id_cmd = _cdx_pyt('pre-id', 't-idm', 'before_id_mint', idm_slot, t1_iso)
    _cdx_app(idm_tr, idm_slot, 't-idm', pre_id_cmd, _cdx_m(idm_slot, 't-idm', 'identity', _fn(), _jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_status': 'created', 'resumed': False}), t2_iso), _cdx_pyt('post-id', 't-idm', 'after_id_mint', idm_slot, t3_iso, output='2 passed in 0.1s\n'))
    inv_idm, _ = _col_cdb(idm_tr, idm_slot, tmp_path)
    _assert_ct(inv_idm, 'after_id_mint')
    sp_slot = _s('r19-spill')
    sp_brain, sp_tr = _agy_tr(tmp_path, monkeypatch, sp_slot)
    _agy_app(sp_tr, 1, 'go')
    sp_dir = sp_brain / '.system_generated' / 'steps' / '2'
    sp_dir.mkdir(parents=True, exist_ok=True)
    real_spill = sp_dir / 'real.txt'
    _wt(real_spill, _jd(_new_bind()) + '\n')
    real_spill.chmod(384)
    sym_spill = sp_dir / 'output.txt'
    sym_spill.symlink_to(real_spill)
    sym_entry = _agy_sgen(f"The tool's output was truncated. You can find the full output in a file at file://{sym_spill}.")
    assert she._extract_onboard_response_from_generic(sym_entry, str(sp_tr)) is None
    sym_spill.unlink()
    real_spill.rename(sym_spill)
    sym_spill.chmod(438)
    assert she._extract_onboard_response_from_generic(sym_entry, str(sp_tr)) is None
    sym_spill.chmod(384)
    assert she._extract_onboard_response_from_generic(sym_entry, str(sp_tr)) is not None
    ag_bnd_slot = _s('r19-bnd-run')
    ag_bnd_brain, ag_bnd_tr = _agy_boot(tmp_path, monkeypatch, ag_bnd_slot)
    _agy_app(ag_bnd_tr, 1, 'turn 1', _agy_call_step(2, AGY_START, _fn(), 'ob-run'))
    running_start = ag_bnd_tr.stat().st_size
    _append(ag_bnd_tr, _agy_gen(3, '', status='RUNNING'), _agy_user(4, 'turn 2 ' + 'p' * 200), *_agy_pyt(5, 'bnd', 'c-bnd', t3_iso))
    tail_bound = ag_bnd_tr.stat().st_size - running_start
    inv_bnd, st_bnd = _col_agb(ag_bnd_brain, ag_bnd_slot, {'schema_version': SV, 'inode': ag_bnd_tr.stat().st_ino, 'device': ag_bnd_tr.stat().st_dev, 'offset': 0}, read_bound=tail_bound)
    assert inv_bnd == []
    assert st_bnd['foreign_tainted'] is True
    rot_slot = _s('r19-rot-dedup')
    rot_tr = _cdx_tr(tmp_path, 'r19_rot.jsonl')
    _cdx_app(rot_tr, rot_slot, 't-rot', _cdx_pyt('pytest-rot-1', 't-rot', 'rot1', rot_slot, t2_iso))
    for idx in range(300):
        _append(rot_tr, _cdx_tcmd(f'ls-{idx}', 't-rot', 'ls -la', rot_slot, t3_iso, output='ok\n'))
    inv_r1, st_r1 = _col_cdb(rot_tr, rot_slot, tmp_path)
    assert len(inv_r1) == 1
    assert len(st_r1['completed']) == 1
    rot_copy = _cdx_tr(tmp_path, 'r19_rot-ne.jsonl')
    rot_copy.write_bytes(rot_tr.read_bytes())
    inv_r2, _ = _col_cdx(str(rot_copy), rot_slot, st_r1, home=tmp_path, bound=True)
    assert inv_r2 == []
    ag_fb_slot = _s('r19-fb-guard')
    ag_fb_brain, ag_fb_tr = _agy_tr(tmp_path, monkeypatch, ag_fb_slot)
    _agy_app(ag_fb_tr, 1, 'bind then mint', *_agy_bind_cg(2, {'agent_uuid': UUID, 'client_session_id': 'agent-unverified-fb'}, 'bs-1', _bound_ok()))
    guard_payload = {'conversationId': ag_fb_slot, 'artifactDirectoryPath': str(ag_fb_brain), 'toolCall': {'id': 'ss-2', 'name': AGY_START}, 'stepIdx': 4}
    denial = gci._agy_claim_turn_mint_guard(guard_payload, _jd(guard_payload), kind='force_new')
    assert denial == ''

def test_operator_token_secret_file_permissions_and_codex_csid_match(tmp_path, monkeypatch):
    _set_home(monkeypatch, tmp_path)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 20)
    t3_iso = _iso_ago(now_dt, 5)
    foreign_uuid = '66666666-1111-4222-8333-666666666666'
    _delenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN')
    _delenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN_FILE')
    _delenv(monkeypatch, 'UNITARES_SECRETS_FILE')
    _delenv(monkeypatch, 'UNITARES_SECRETS_ENV')
    _delenv(monkeypatch, 'XDG_CONFIG_HOME')
    cirwel_sec = tmp_path / '.config' / 'cirwel' / 'secrets.env'
    cirwel_sec.parent.mkdir(parents=True, exist_ok=True)
    _wt(cirwel_sec, 'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n')
    cirwel_sec.chmod(384)
    assert to.resolve_operator_token(home=tmp_path) == 'cirwel-legacy-tok'
    _setenv(monkeypatch, 'UNITARES_SECRETS_ENV', '/dev/null')
    assert to.resolve_operator_token(home=tmp_path) == ''
    custom_sec = tmp_path / 'custom-secrets.env'
    _wt(custom_sec, 'UNITARES_OPERATOR_TOKEN=custom-env-tok\n')
    custom_sec.chmod(384)
    _setenv(monkeypatch, 'UNITARES_SECRETS_ENV', str(custom_sec))
    assert to.resolve_operator_token(home=tmp_path) == 'custom-env-tok'
    _delenv(monkeypatch, 'UNITARES_SECRETS_ENV')
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    for bad_uv_cmd in ('uv run --with /tmp/fakepytest pytest tests/test_a.py -q', 'uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q', 'UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q', 'UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q', 'UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
        v_uv = _cls(bad_uv_cmd, tmp_path, '/workspace', slot='codex:r20:uv')
        assert v_uv['emit'] == 'none', f'falsely emitted {bad_uv_cmd}: {v_uv}'
    for write_test_cmd in (['pytest', '-q', '--junitxml=tests/test_deleted.py'], ['pytest', '-q', '--log-file', 'tests/test_log.py'], 'pytest >& tests/test_out.py', "bash -c '>& tests/test_out.py; pytest -q'"):
        meta_wt = to.extract_command_metadata(write_test_cmd, cwd='/workspace')
        assert meta_wt['wrote_test'] is True and meta_wt['tree_modified'] is True, (write_test_cmd, meta_wt)
        v_wt = _cls(write_test_cmd, tmp_path, '/workspace', slot='codex:r20:wt')
        assert v_wt['emit'] == 'none' and v_wt['kind'] == 'red_step'
    withheld_resp = _jd({'success': True, 'identity_status': 'resumed', 'agent_uuid': UUID, 'credentials_withheld': True})
    assert _p_bind_lines(withheld_resp, allow_empty_csid=True, tool_hint='identity') is None
    unproven_explicit_resp = _jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'archived': True, 'resumed': False, 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}})
    parsed_unp = _p_bind_lines(unproven_explicit_resp, allow_empty_csid=True, tool_hint='identity')
    assert parsed_unp is not None
    _c_u, taint_u, _s_u, conf_u = _app_bind(parsed_unp, 'identity', f'{foreign_uuid}:agent-b', UUID, CSID, True)
    assert taint_u is True and conf_u is False
    unp_rot_cand = _parse_ob(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': 'agent-rotated-weak', 'resumed': False, 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}}))
    assert unp_rot_cand is not None
    res_rot_weak, _ = _res_cur([(unp_rot_cand, {'tool': 'identity'})], {'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}, False, SLOT)
    assert res_rot_weak is None
    _setenv(monkeypatch, 'UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = _h_anch()
    pre_rej_slot = _s('r20-pre-rej')
    pre_rej_brain, pre_rej_tr = _agy_boot(tmp_path, monkeypatch, pre_rej_slot, extra={'prior_process': True, 'prior_process_reason': SRV_REJ, 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor})
    _agy_app(pre_rej_tr, 1, 'try weak identity', *_agy_id_cg(2, {'agent_uuid': UUID}, 'id-w', unproven_explicit_resp))
    pre_payload = _agy_pay(pre_rej_slot, pre_rej_brain)
    resolved_pre_bind, resolved_pre_state = _eff_agy(pre_payload)
    assert resolved_pre_bind == {}
    assert resolved_pre_state == 'none'
    assert _cdx_ob_m('identity', {}, server_hint=GOV_SRV) == {'tool': 'identity', 'requested_csid': ''}
    bare_slot = _s('r20-bare-id')
    bare_tr = _cdx_tr(tmp_path, 'r20_bare-i.jsonl')
    _cdx_app(bare_tr, bare_slot, 't-bare', _cdx_m(bare_slot, 't-bare', 'identity', {}, _jd({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-bare-b', 'identity_status': 'created', 'resumed': False}), t2_iso), _cdx_pyt('post-bare', 't-bare', 'after_bare_id', bare_slot, t3_iso))
    inv_bare, st_bare = _col_cdb(bare_tr, bare_slot, tmp_path)
    assert inv_bare == []
    assert st_bare['foreign_tainted'] is True
    ag_ord_slot = _s('r20-corrupt-order')
    ag_ord_brain, ag_ord_tr = _agy_boot(tmp_path, monkeypatch, ag_ord_slot)
    _agy_app(ag_ord_tr, 1, 'turn 1', *_agy_start_cg(2, _fn(), 'ss-ok', _new_bind()))
    with ag_ord_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt record AFTER valid target mint\n')
    _agy_app(ag_ord_tr, 4, 'turn 2', *_agy_pyt(5, 'ord', 'c-ord', t3_iso))
    inv_ord, st_ord = _col_agb(ag_ord_brain, ag_ord_slot)
    assert inv_ord == []
    assert st_ord['scan_incomplete'] is True
    ag_gap_slot = _s('r20-gap-step')
    ag_gap_brain, ag_gap_tr = _agy_boot(tmp_path, monkeypatch, ag_gap_slot)
    _agy_app(ag_gap_tr, 1, 'turn 1', _agy_call_step(2, AGY_START, _fn(), 'ss-g'))
    step5_start = ag_gap_tr.stat().st_size
    _append(ag_gap_tr, _agy_gen(5, _new_bind()), _agy_user(6, 'turn 2'), *_agy_pyt(7, 'gap_step', 'c-gs', t3_iso))
    inv_gs, st_gs = _col_agb(ag_gap_brain, ag_gap_slot, {'schema_version': SV, 'inode': ag_gap_tr.stat().st_ino, 'device': ag_gap_tr.stat().st_dev, 'offset': 0}, read_bound=ag_gap_tr.stat().st_size - step5_start)
    assert inv_gs == []
    assert st_gs['foreign_tainted'] is True
    big_slot = _s('r20-big-turn')
    big_tr = _cdx_tr(tmp_path, 'r20_big-tu.jsonl')
    _cdx_app(big_tr, big_slot, 't-big-1')
    inv_b0, st_b0 = _col_cdb(big_tr, big_slot, tmp_path)
    assert inv_b0 == []
    _append(big_tr, _cdx_pyt('big-pt-1', 't-big-1', 'early_in_big_turn', big_slot, t2_iso, output='3 passed in 0.2s\n'), _cdx_msg('m' * 4096))
    inv_b1, _st_b1 = _col_cdx(str(big_tr), big_slot, st_b0, home=tmp_path, read_bound=1024, bound=True)
    _assert_ct(inv_b1, 'early_in_big_turn')
    inv_cold_big, _ = _col_cdb(big_tr, big_slot, tmp_path, read_bound=1024)
    _assert_ct(inv_cold_big, 'early_in_big_turn')

def test_server_minted_onboard_response_updates_slot_lineage(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    foreign_uuid = '77777777-1111-4222-8333-777777777777'
    real_server_mint = _jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'identity_assurance': {'tier': 'weak', 'caller_proven': False, 'proof_origin': 'server_inferred', 'baseline': 'fresh_identity'}})
    mint_cand = _parse_ob(real_server_mint)
    assert mint_cand is not None
    assert mint_cand['_positive_mint'] is True
    assert mint_cand['_explicitly_unproven'] is False
    bound_real_mint, _ = _res_cur([(mint_cand, {'tool': 'start_session'})], {}, False, SLOT)
    assert bound_real_mint is not None
    assert bound_real_mint['uuid'] == UUID and bound_real_mint['client_session_id'] == CSID
    parsed_real_mint = _p_bind_lines(real_server_mint)
    assert parsed_real_mint is not None
    ch_m, taint_m, _s_m, conf_m = _app_bind(parsed_real_mint, 'start_session', f'{foreign_uuid}:agent-b', UUID, CSID, True)
    assert ch_m is True and taint_m is False and (conf_m is True)
    archived_created = _jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_status': 'created', 'archived': True, 'credentials_withheld': True})
    parsed_arch_cr = _p_bind_lines(archived_created, allow_empty_csid=True, tool_hint='identity')
    assert parsed_arch_cr is not None and parsed_arch_cr['_non_binding'] is True
    _ca, taint_a, _sa, conf_a = _app_bind(parsed_arch_cr, 'identity', f'{foreign_uuid}:agent-b', UUID, CSID, True)
    assert taint_a is True and conf_a is False
    for bad_env_or_cd in ('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q', 'env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q', 'env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q', 'env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q', 'cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
        v_ec = _cls(bad_env_or_cd, tmp_path, '/tmp/demo', slot='codex:r21:envcd')
        assert v_ec['emit'] == 'none', f'falsely emitted {bad_env_or_cd}: {v_ec}'
    dl_slot = _s('r21-dl-gap')
    dl_tr = _cdx_tr(tmp_path, 'r21_dl-gap.jsonl')
    _cdx_app(dl_tr, dl_slot, 't-dl')
    _i0, st_dl0 = _col_cdb(dl_tr, dl_slot, tmp_path)
    _append(dl_tr, _cdx_m(dl_slot, 't-dl', 'start_session', _fn(), _jd(_new_bind(foreign_uuid, 'agent-for')), t2_iso), _cdx_msg('x' * 2048), _cdx_pyt('dl-for-cmd', 't-dl', 'foreign_dl', dl_slot, t3_iso))
    ticks = iter([10.0, 999.0])
    _patch(monkeypatch, to.time, 'monotonic', lambda: next(ticks, 999.0))
    inv_dl1, st_dl1 = _col_cdx(str(dl_tr), dl_slot, st_dl0, home=tmp_path, read_bound=1024, deadline=50.0, bound=True)
    monkeypatch.undo()
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    _set_home(monkeypatch, tmp_path)
    assert inv_dl1 == []
    assert st_dl1['offset'] == st_dl0['offset']
    inv_dl2, st_dl2 = _col_cdx(str(dl_tr), dl_slot, st_dl1, home=tmp_path, read_bound=1024, bound=True)
    assert inv_dl2 == []
    assert st_dl2['foreign_tainted'] is True
    _setenv(monkeypatch, 'UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = _h_anch()
    fb_cand = _parse_ob(_jd(_bound_ok()), fallback_csid='agent-fb-trunc')
    assert fb_cand is not None
    res_fb_trunc, _ = _res_cur([(fb_cand, {'tool': 'bind_session'})], _rej_srec(SLOT, UUID, CSID, host_anchor), True, SLOT, truncated_without_start=True)
    assert res_fb_trunc is None
    untr_tx = tmp_path / 'untrusted_ws_transcript.jsonl'
    _append(untr_tx, _agy_user_c(1, 'hi'), *_agy_id_cg(2, {}, 'bi-1', {'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-forged', 'identity_status': 'created'}))
    assert she.recover_agy_identity_from_transcript({'conversationId': 'conv-untr-bare', 'transcriptPath': str(untr_tx)}, workspace=tmp_path, slot='conv-untr-bare') is False
    num_slot = _s('r21-num-csid')
    _seed(tmp_path, num_slot, csid='placeholder')
    num_cache_path = _ucache(tmp_path, num_slot)
    _write_json(num_cache_path, {'uuid': UUID, 'client_session_id': 123, 'slot': num_slot, 'schema_version': 2})
    num_cache_path.chmod(384)
    num_payload = {'conversationId': num_slot}
    assert _eff_agy(num_payload) == ({}, 'none')
    ag_int_slot = _s('r21-int-user')
    ag_int_brain, ag_int_tr = _agy_boot(tmp_path, monkeypatch, ag_int_slot)
    _agy_app(ag_int_tr, 1, 'turn 1')
    ag_int_p0 = ag_int_tr.stat().st_size
    _append(ag_int_tr, _agy_call_step(2, AGY_START, _fn(), 'ss-int'), _agy_user(3, 'interrupted by user turn 2'), *_agy_pyt(4, 'after_int', 'c-int', t3_iso))
    inv_int, st_int = _col_agb(ag_int_brain, ag_int_slot, {'schema_version': SV, 'inode': ag_int_tr.stat().st_ino, 'device': ag_int_tr.stat().st_dev, 'offset': ag_int_p0})
    assert inv_int == []
    assert st_int['foreign_tainted'] is True

def test_identity_created_vs_omitted_is_new_binding_strength(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    foreign_uuid = '88888888-1111-4222-8333-888888888888'
    real_id_created = _jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_status': 'created', 'resumed': False})
    id_cr_cand = _parse_ob(real_id_created)
    assert id_cr_cand is not None
    assert id_cr_cand['_positive_mint'] is True
    assert id_cr_cand['_non_binding'] is False
    assert id_cr_cand['_explicitly_unproven'] is False
    res_id_cr, _ = _res_cur([(id_cr_cand, {'tool': 'identity'})], {}, False, SLOT)
    assert res_id_cr is not None and res_id_cr['uuid'] == UUID
    untr_named_tx = tmp_path / 'untrusted_named_identity.jsonl'
    _append(untr_named_tx, _agy_user_c(1, 'hi'), *_agy_id_cg(2, {'name': 'forged-agent'}, 'ni-1', {'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-forged-2', 'identity_status': 'created', 'resumed': False}))
    assert she.recover_agy_identity_from_transcript({'conversationId': 'conv-untr-named', 'transcriptPath': str(untr_named_tx)}, workspace=tmp_path, slot='conv-untr-named') is False
    weak_omitted_is_new = _p_bind_lines(_jd(_ia_bind(UUID, CSID, {'caller_proven': False, 'tier': 'weak'})))
    assert weak_omitted_is_new is not None
    _cw, taint_w, _sw, conf_w = _app_bind(weak_omitted_is_new, 'start_session', f'{foreign_uuid}:agent-b', UUID, CSID, True)
    assert taint_w is True and conf_w is False
    weak_sw_cand = _parse_ob(_jd(_ok_bind(foreign_uuid, 'agent-sw-resume')))
    assert weak_sw_cand is not None
    res_sw_resume, _ = _res_cur([(weak_sw_cand, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'compaction'})], {'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}, False, SLOT)
    assert res_sw_resume is None
    ag_hold_slot = _s('r22-hold-ob')
    ag_hold_brain, ag_hold_tr = _agy_boot(tmp_path, monkeypatch, ag_hold_slot)
    _agy_app(ag_hold_tr, 1, 'turn 1')
    p_before_pl = ag_hold_tr.stat().st_size
    _append(ag_hold_tr, _agy_call_step(2, AGY_START, _fn(), 'ob-eof'))
    inv_h1, st_h1 = _col_agb(ag_hold_brain, ag_hold_slot, {'schema_version': SV, 'inode': ag_hold_tr.stat().st_ino, 'device': ag_hold_tr.stat().st_dev, 'offset': p_before_pl}, identity_changed=True)
    assert inv_h1 == []
    assert st_h1['offset'] == p_before_pl
    assert st_h1['awaiting_in_delta_bind'] is True
    _append(ag_hold_tr, _agy_gen(3, _new_bind(foreign_uuid, 'agent-for-h')), *_agy_pyt(4, 'for_h', 'c-h', t3_iso))
    inv_h2, st_h2 = _col_agb(ag_hold_brain, ag_hold_slot, st_h1)
    assert inv_h2 == []
    assert st_h2['foreign_tainted'] is True
    dis_slot = _s('r22-disabled-wm')
    dis_tr = _cdx_boot(tmp_path, dis_slot, 'r22_dis.jsonl')
    _cdx_app(dis_tr, dis_slot, 't-on-1', _cdx_pyt('dis-1', 't-on-1', 'on_1', dis_slot, t1_iso))
    dis_posts: list[dict] = []
    dis_payload = _cdx_pay_json(dis_slot, dis_tr)
    assert _to_cdx(dis_payload, dis_slot, tmp_path, posts=dis_posts) == 'sent'
    _assert_t(dis_posts, 'on_1')
    _out_env(monkeypatch, 'off')
    _append(dis_tr, _cdx_start('t-off-2'), _cdx_pyt('dis-2', 't-off-2', 'secret_off', dis_slot, t2_iso))
    assert _to_cdx(dis_payload, dis_slot, tmp_path, posts=dis_posts) == 'skip_disabled'
    _out_env(monkeypatch, 'on')
    _append(dis_tr, _cdx_start('t-on-3'))
    assert _to_cdx(dis_payload, dis_slot, tmp_path, posts=dis_posts) == S_NONE
    _assert_t(dis_posts, 'on_1')
    ag_lg_slot = _s('r22-large-agy')
    ag_lg_brain, ag_lg_tr = _agy_boot(tmp_path, monkeypatch, ag_lg_slot)
    _agy_app(ag_lg_tr, 1, 'turn 1')
    p_lg0 = ag_lg_tr.stat().st_size
    _agy_app(ag_lg_tr, 2, 'turn 2 large', {'step_index': 3, 'type': 'PLANNER_RESPONSE', 'response': 'r' * 4096}, _agy_run_step(4, _pyt('large_agy'), 'c-lg'), _agy_out_step(5, t3_iso, '2 passed in 0.1s\n'))
    inv_lg_cur, _ = _col_agb(ag_lg_brain, ag_lg_slot, {'schema_version': SV, 'inode': ag_lg_tr.stat().st_ino, 'device': ag_lg_tr.stat().st_dev, 'offset': p_lg0}, read_bound=1024)
    _assert_ct(inv_lg_cur, 'large_agy')
    inv_lg_cold, _ = _col_agb(ag_lg_brain, ag_lg_slot, read_bound=1024)
    _assert_ct(inv_lg_cold, 'large_agy')
    for unsafe_set_cmd in ('set -nv && pytest tests/test_a.py -q', 'set -n && pytest tests/test_a.py -q', 'set -v && pytest tests/test_a.py -q', 'set -o noexec && pytest tests/test_a.py -q', 'set -o verbose && pytest tests/test_a.py -q', 'set && pytest tests/test_a.py -q'):
        v_us = _cls(unsafe_set_cmd, tmp_path, '/workspace', slot='codex:r22:set')
        assert v_us['emit'] == 'none', f'falsely emitted {unsafe_set_cmd}: {v_us}'
    v_safe_set = _cls('set -euo pipefail && pytest tests/test_safe_set.py -q', tmp_path, '/workspace', slot='codex:r22:safeset')
    _assert_v(v_safe_set, 'test_passed')
    mc_slot = _s('r22-multistop-cold')
    mc_tr = _cdx_tr(tmp_path, 'r22_mc.jsonl')
    _cdx_app(mc_tr, mc_slot, 't-mc-old', _cdx_start('t-mc-cur'), _cdx_msg('z' * 4096), _cdx_pyt('mc-1', 't-mc-cur', 'mc_big', mc_slot, t3_iso))
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 1024)
    _patch(monkeypatch, to, 'GAP_SCAN_CHUNK_BYTES', 512)
    inv_mc1, st_mc1 = _col_cdb(mc_tr, mc_slot, tmp_path, read_bound=512)
    assert inv_mc1 == [] and st_mc1['cold_gap_scan'] is True
    assert 't-mc-old' in st_mc1['excluded_turn_ids']
    assert 't-mc-cur' not in st_mc1['excluded_turn_ids']
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    inv_mc2, st_mc2 = _col_cdx(str(mc_tr), mc_slot, st_mc1, home=tmp_path, read_bound=512, bound=True)
    _assert_ct(inv_mc2, 'mc_big')
    assert st_mc2['cold_gap_scan'] is False

def test_weak_readonly_success_cannot_clear_foreign_taint(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    assert host_anchor.startswith(f'pid:{os.getpid()}:')
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_dt = now_dt - timedelta(seconds=45)
    t2_dt = now_dt - timedelta(seconds=30)
    t3_dt = now_dt - timedelta(seconds=15)
    t4_dt = now_dt - timedelta(seconds=5)
    t1_iso = t1_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t2_iso = t2_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t3_iso = t3_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t4_iso = t4_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    foreign_uuid = '99999999-1111-4222-8333-999999999999'
    rej_base = _rej_srec(SLOT, UUID, CSID, host_anchor)
    weak_succ = _parse_ob(_jd(_ia_bind(foreign_uuid, 'agent-weak-succ', {'caller_proven': False, 'tier': 'weak'})))
    assert weak_succ is not None
    res_ws, _ = _res_cur([(weak_succ, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'explicit'})], rej_base, True, SLOT)
    assert res_ws is None
    resumed_succ = _parse_ob(_jd({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-resumed-succ', 'resumed': True}))
    assert resumed_succ is not None
    res_rs, _ = _res_cur([(resumed_succ, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'explicit'})], rej_base, True, SLOT)
    assert res_rs is None
    stale_mint_replay = _parse_ob(_jd(_new_bind()))
    assert stale_mint_replay is not None
    res_replay_same_host, _ = _res_cur([(stale_mint_replay, {'tool': 'start_session'})], rej_base, True, SLOT)
    assert res_replay_same_host is None
    res_replay_other_host, _ = _res_cur([(stale_mint_replay, {'tool': 'start_session'})], {**rej_base, 'rejected_host_proc': 'pid:999999:other'}, True, SLOT)
    assert res_replay_other_host is None
    bg_off_slot = _s('r23-bg-off')
    bg_off_brain, bg_off_tr = _agy_boot(tmp_path, monkeypatch, bg_off_slot)
    _agy_app(bg_off_tr, 1, 'turn 1 on launch bg-76', _agy_run_step(2, _pyt('bg_on_ok'), 'bg-on-1'), _agy_gen(3, f'Created At: {t1_iso}\nTool is running as a background task with task id: {bg_off_slot}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n', status='RUNNING'), _agy_pmsg(4, 'waiting for task-76'))
    bg_posts: list[dict] = []
    bg_payload = _agy_ws_json(bg_off_slot, bg_off_brain)
    assert _to_agy(bg_payload, bg_off_slot, tmp_path, posts=bg_posts) == S_NONE
    _out_env(monkeypatch, 'off')
    _agy_app(bg_off_tr, 5, 'turn 2 off launch bg-77', _agy_run_step(6, _pyt('secret_bg_off'), 'bg-off-1'), _agy_gen(7, f'Created At: {t2_iso}\nTool is running as a background task with task id: {bg_off_slot}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n', status='RUNNING'), _agy_pmsg(8, 'waiting for task-77'))
    assert _to_agy(bg_payload, bg_off_slot, tmp_path, posts=bg_posts) == 'skip_disabled'
    _out_env(monkeypatch, 'on')
    _append(bg_off_tr, {'step_index': 9, 'type': 'SYSTEM_MESSAGE', 'content': f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t3_iso} sender={bg_off_slot}/task-76 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_off_slot}/task-76" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, {'step_index': 10, 'type': 'SYSTEM_MESSAGE', 'content': f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t4_iso} sender={bg_off_slot}/task-77 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_off_slot}/task-77" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, _agy_pmsg(11, 'both done'))
    assert _to_agy(bg_payload, bg_off_slot, tmp_path, posts=bg_posts) == 'sent'
    _assert_t(bg_posts, 'bg_on_ok')
    mc_early_slot = _s('r23-mc-early')
    mc_early_tr = _cdx_tr(tmp_path, 'r23_mc-ear.jsonl')
    _cdx_app(mc_early_tr, mc_early_slot, 't-mc-early', _cdx_pyt('mc-early-1', 't-mc-early', 'early_in_cold_gap', mc_early_slot, t2_iso), _cdx_msg('m' * 4096))
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 1024)
    _patch(monkeypatch, to, 'GAP_SCAN_CHUNK_BYTES', 512)
    inv_mce1, st_mce1 = _col_cdb(mc_early_tr, mc_early_slot, tmp_path, read_bound=512)
    assert inv_mce1 == [] and st_mce1['cold_gap_scan'] is True
    assert len(st_mce1['cold_test_spans']) == 1
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    inv_mce2, st_mce2 = _col_cdx(str(mc_early_tr), mc_early_slot, st_mce1, home=tmp_path, read_bound=512, bound=True)
    _assert_ct(inv_mce2, 'early_in_cold_gap')
    assert st_mce2['cold_gap_scan'] is False
    ag_huge_slot = _s('r23-huge-eof')
    ag_huge_brain, ag_huge_tr = _agy_tr(tmp_path, monkeypatch, ag_huge_slot)
    _agy_app(ag_huge_tr, 1, 'go', *_agy_pyt(2, 'before_huge_planner', 'c-he', t2_iso), {'step_index': 4, 'type': 'PLANNER_RESPONSE', 'response': 'x' * 3000})
    inv_he_small, _ = _col_agb(ag_huge_brain, ag_huge_slot, read_bound=1024)
    _assert_ct(inv_he_small, 'before_huge_planner')
    ag_ord1_slot = _s('r23-ord-taint')
    ag_ord1_brain, ag_ord1_tr = _agy_tr(tmp_path, monkeypatch, ag_ord1_slot)
    _agy_app(ag_ord1_tr, 1, 'go', *_agy_pyt(2, 'before_foreign', 'c-b1', t1_iso), *_agy_start_cg(4, _fn(), 'ob-f1', _new_bind(foreign_uuid, 'agent-for-23')), {'step_index': 6, 'type': 'PLANNER_RESPONSE', 'response': 'p' * 2048}, *_agy_pyt(7, 'after_foreign', 'c-a1', t3_iso))
    inv_ord1_1k, st_ord1_1k = _col_agb(ag_ord1_brain, ag_ord1_slot, read_bound=1024)
    inv_ord1_8k, st_ord1_8k = _col_agb(ag_ord1_brain, ag_ord1_slot, read_bound=8192)
    assert _cmd_targets(inv_ord1_1k) == _cmd_targets(inv_ord1_8k) == _t('before_foreign')
    assert st_ord1_1k['foreign_tainted'] is True and st_ord1_8k['foreign_tainted'] is True
    ag_ord2_slot = _s('r23-ord-rebind')
    ag_ord2_brain, ag_ord2_tr = _agy_tr(tmp_path, monkeypatch, ag_ord2_slot)
    _agy_app(ag_ord2_tr, 1, 't1')
    ord2_p0 = ag_ord2_tr.stat().st_size
    _agy_app(ag_ord2_tr, 2, 't2', *_agy_pyt(3, 'before_rebind', 'c-b2', t1_iso), *_agy_bind_cg(5, _cs(), 'bs-t2', f'Created At: {t2_iso}\nCompleted At: {t2_iso}\n' + _jd(_bound_ok(UUID, CSID))), {'step_index': 7, 'type': 'PLANNER_RESPONSE', 'response': 'q' * 2048}, *_agy_pyt(8, 'after_rebind', 'c-a2', t3_iso))
    ord2_init = {'schema_version': SV, 'inode': ag_ord2_tr.stat().st_ino, 'device': ag_ord2_tr.stat().st_dev, 'offset': ord2_p0}
    inv_ord2_1k, _ = _col_agb(ag_ord2_brain, ag_ord2_slot, ord2_init, identity_changed=True, read_bound=1024)
    inv_ord2_8k, _ = _col_agb(ag_ord2_brain, ag_ord2_slot, ord2_init, identity_changed=True, read_bound=8192)
    assert _cmd_targets(inv_ord2_1k) == _cmd_targets(inv_ord2_8k) == _t('after_rebind')
    for redir_cmd in ('dest=tests/test_helper.py; pytest -q 2>"$dest"', 'dest=tests/test_helper.py; pytest -q >$dest', 'pytest -q >tests/test_*.py'):
        v_rd = _cls(redir_cmd, tmp_path, '/workspace', slot='codex:r23:redir')
        assert v_rd['emit'] == 'none', f'falsely emitted {redir_cmd}: {v_rd}'
    rc_mint_resp = _p_bind_lines(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'lineage_state': 'rejected_coincidental'}))
    assert rc_mint_resp is not None
    clr_rc, tnt_rc, seen_rc, conf_rc = _app_bind(rc_mint_resp, 'start_session', '', UUID, CSID, False)
    assert clr_rc is True and tnt_rc is False and (conf_rc is True) and (seen_rc == f'{UUID}:{to._csid_sha(CSID)}')
    clr_rc_t, tnt_rc_t, _, conf_rc_t = _app_bind(rc_mint_resp, 'start_session', f'{foreign_uuid}:agent-b', UUID, CSID, True)
    assert clr_rc_t is False and tnt_rc_t is True and (conf_rc_t is False)
    ms_slot = _s('r23-started-ms')
    ms_tr = _cdx_tr(tmp_path, 'r23_ms.jsonl')
    t1_ms = int(t1_dt.timestamp() * 1000)
    t4_ms = int(t4_dt.timestamp() * 1000)
    _cdx_app(ms_tr, ms_slot, 't-ms-1', _cdx_ev({'type': 'item_started', 'thread_id': ms_slot, 'turn_id': 't-ms-1', 'started_at_ms': t1_ms, 'item': {'id': 'call-pre-bind-ms', 'type': 'CommandExecution', 'command': _pyt('pre_bind_ms')}}), _cdx_ev({'type': 'item_completed', 'thread_id': ms_slot, 'turn_id': 't-ms-1', 'completed_at_ms': t4_ms, 'item': {'id': 'call-pre-bind-ms', 'type': 'CommandExecution', 'command': _pyt('pre_bind_ms'), 'status': 'completed', 'exit_code': 0, 'aggregated_output': PASS1}}))
    inv_ms, _ = _col_cdb(ms_tr, ms_slot, tmp_path, bind_ts=t2_dt.timestamp())
    assert inv_ms == []

def test_forged_workspace_transcript_and_deadline_rollback(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 25)
    t3_iso = _iso_ago(now_dt, 10)
    foreign_uuid = 'aaaaaaaa-1111-4222-8333-aaaaaaaaaaaa'
    assert _parse_ob(_jd({'success': True, 'bound_identity': {'agent_uuid': foreign_uuid}, 'client_session_id': 'cb', 'is_new': True})) is None
    valid_ss = _parse_ob(_jd(_new_bind(foreign_uuid, 'cb')))
    assert valid_ss is not None
    valid_ss['_trusted_transcript'] = False
    assert _res_cur([(valid_ss, {'tool': 'start_session'})], {}, False, SLOT)[0] is None
    ws_dir = _mkdir(tmp_path / 'agent_ws')
    ws_forged_tx = ws_dir / 'forged_transcript.jsonl'
    _append(ws_forged_tx, _agy_user_c(1, 'hi'), *_agy_start_cg(2, _fn(), 'ss-w', _new_bind(foreign_uuid, 'agent-forged-ws')))
    assert she.recover_agy_identity_from_transcript({'conversationId': 'conv-ws-forged', 'transcriptPath': str(ws_forged_tx)}, workspace=ws_dir, slot='conv-ws-forged') is False
    for bad_csid in (123, True, {'abc': True}, ['csid']):
        assert _parse_ob(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': bad_csid, 'identity_status': 'created'})) is None
        assert _p_bind_lines(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': bad_csid, 'identity_status': 'created'}), allow_empty_csid=True, tool_hint='identity') is None
    dis_dl_slot = _s('r24-dis-dl')
    dis_dl_tr = _cdx_boot(tmp_path, dis_dl_slot, 'r24_dis-dl.jsonl')
    _cdx_app(dis_dl_tr, dis_dl_slot, 't-dis-1', _cdx_pyt('dis-dl-1', 't-dis-1', 'dis_before_dl', dis_dl_slot, t1_iso), _cdx_ev({'type': 'item_started', 'thread_id': dis_dl_slot, 'turn_id': 't-dis-1', 'item': {'id': 'dis-inflight-1', 'type': 'CommandExecution', 'command': _pyt('dis_inflight')}}), _cdx_msg('d' * 2048))
    _, st_dis1 = _col_cdb(dis_dl_tr, dis_dl_slot, tmp_path, skip_watermark_only=True, read_bound=512, deadline=0.0)
    assert st_dis1['disabled_skip_until_offset'] == dis_dl_tr.stat().st_size
    c_late_no_start = _cdx_pyt('dis-late-nostart', 't-dis-1', 'dis_late_nostart', dis_dl_slot, t3_iso)
    _append(dis_dl_tr, _cdx_start('t-on-2'), _cdx_ev(_cdx_item(dis_dl_slot, 't-dis-1', {'id': 'dis-inflight-1', 'type': 'CommandExecution', 'command': _pyt('dis_inflight'), 'status': 'completed', 'exit_code': 0, 'aggregated_output': PASS1})), c_late_no_start, _cdx_pyt('on-after-1', 't-on-2', 'enabled_after', dis_dl_slot, t3_iso))
    inv_after_en, _ = _col_cdx(str(dis_dl_tr), dis_dl_slot, st_dis1, home=tmp_path, skip_watermark_only=False, read_bound=512, bound=True)
    _assert_ct(inv_after_en, 'enabled_after')
    rej_cur = _rej_srec(SLOT, UUID, CSID, host_anchor, t2_iso)
    pre_evict_bind = she._extract_onboard_response_from_generic({'status': 'DONE', 'completed_at': t1_iso, 'content': _jd(_bound_ok())}, fallback_csid=CSID)
    assert pre_evict_bind is not None
    pre_evict_bind['_trusted_transcript'] = True
    pre_evict_bind['_slot_bound_transcript'] = True
    assert _res_cur([(pre_evict_bind, {'tool': 'bind_session'})], rej_cur, True, SLOT)[0] is None
    post_evict_bind = {**pre_evict_bind, '_step_bound_at': t3_iso}
    cur_no_ts = {k: v for k, v in rej_cur.items() if k != 'rejected_at'}
    assert _res_cur([(post_evict_bind, {'tool': 'bind_session'})], cur_no_ts, True, SLOT)[0] is None
    ev_slot = _s('r24-inturn-evict')
    _ev_brain, ev_tr = _agy_tr(tmp_path, monkeypatch, ev_slot)
    _agy_app(ev_tr, 1, 'go', *_agy_bind_cg(2, _cs(), 'b1', _bound_ok(), t3_iso), *_agy_sync_cg(4, {}, 's1', _dead_bind(), t3_iso))
    _rec_inj(ev_slot, 's1')
    ev_info = _insp_agy(_agy_pay(ev_slot, _ev_brain))
    assert len(ev_info.candidates) == 1
    assert ev_info.candidates[0][0].get('_superseded_by_in_turn_eviction') is True
    assert _res_cur(ev_info.candidates, {**rej_cur, 'slot': ev_slot}, True, ev_slot)[0] is None
    ag_pg_slot = _s('r24-agy-pg')
    ag_pg_brain, ag_pg_tr = _agy_tr(tmp_path, monkeypatch, ag_pg_slot)
    _agy_app(ag_pg_tr, 1, 'old turn 1', *_agy_pyt(2, 'historical_turn1', 'c-old', t1_iso), {'step_index': 4, 'type': 'PLANNER_RESPONSE', 'response': 'h' * 1200}, _agy_user(5, 'current turn 2'), *_agy_pyt(6, 'current_turn2', 'c-cur', t2_iso), {'step_index': 8, 'type': 'PLANNER_RESPONSE', 'response': 'z' * 3000})
    ag_pg_payload = _agy_ws(ag_pg_slot, ag_pg_brain)
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 900)
    _patch(monkeypatch, to, 'GAP_SCAN_CHUNK_BYTES', 450)
    ag_st: dict = {}
    ag_collected_all: list[list[str]] = []
    for _ in range(10):
        invs_step, ag_st = _col_agy(ag_pg_payload, ag_pg_slot, ag_st, read_bound=512, bound=True)
        ag_collected_all.extend((x['command']['targets'] for x in invs_step))
        if not ag_st.get('agy_cold_gap_scan'):
            break
    assert ag_collected_all == _t('current_turn2')
    _agy_app(ag_pg_tr, 9, 'turn 3 incremental', *_agy_pyt(10, 'incremental_turn3', 'c-t3', t3_iso), {'step_index': 12, 'type': 'PLANNER_RESPONSE', 'response': 'w' * 3000})
    inc_collected: list[list[str]] = []
    for _ in range(10):
        invs_inc, ag_st = _col_agy(ag_pg_payload, ag_pg_slot, ag_st, read_bound=512, bound=True)
        inc_collected.extend((x['command']['targets'] for x in invs_inc))
        if ag_st['offset'] == ag_pg_tr.stat().st_size:
            break
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    assert inc_collected == _t('incremental_turn3')
    sc_par = to.extract_command_metadata('pytest -n4 tests/test_a.py', cwd='/workspace')['scope_keys']
    sc_par_long = to.extract_command_metadata('pytest --numprocesses=4 tests/test_a.py', cwd='/workspace')['scope_keys']
    sc_dist = to.extract_command_metadata('pytest --dist=each -n 4 tests/test_a.py', cwd='/workspace')['scope_keys']
    sc_ser = to.extract_command_metadata('pytest tests/test_a.py', cwd='/workspace')['scope_keys']
    assert sc_par and sc_par == sc_par_long
    assert sc_par != sc_ser and sc_dist != sc_par and (sc_dist != sc_ser)
    for untrusted_pkg_cmd in ('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q', 'PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q', 'HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q', 'VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
        v_pkg = _cls(untrusted_pkg_cmd, tmp_path, '/workspace', slot='codex:r24:pkgenv')
        assert v_pkg['emit'] == 'none', f'falsely emitted {untrusted_pkg_cmd}: {v_pkg}'
    v_comment_nl = _cls('# run tests\ncd /workspace && pytest tests/test_a.py -q\n', tmp_path, '/other', slot='codex:r24:commentnl')
    _assert_v(v_comment_nl, 'test_passed')
    v_uncond_nl = _cls('cd /workspace\npytest tests/test_a.py -q\n', tmp_path, '/other', slot='codex:r24:uncondnl')
    _assert_v(v_uncond_nl, 'none')

def test_agy_unbounded_eviction_and_retry_mint_recovery(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso = _times(30, 10)
    uuid_b = 'bbbbbbbb-1111-4222-8333-bbbbbbbbbbbb'
    ub_ev_slot = _s('r25-ub-evict')
    ub_brain, ub_tr = _agy_tr(tmp_path, monkeypatch, ub_ev_slot)
    ub_payload = _agy_pay(ub_ev_slot, ub_brain)
    first_mint_call = {**ub_payload, 'toolCall': _agy_tc(AGY_START, _fn(), 'm-a')}
    assert _decide_agy(first_mint_call) == {'decision': 'allow'}
    _agy_app(ub_tr, 1, 'start', *_agy_start_cg(2, _fn(), 'm-a', _new_bind(), t1_iso), *_agy_sync_cg(4, {}, 's-a', _dead_bind(), t1_iso))
    _rec_inj(ub_ev_slot, 's-a')
    info_mid = _insp_agy(ub_payload)
    assert _res_cur(info_mid.candidates, {}, False, ub_ev_slot)[0] is None
    retry_call = {**ub_payload, 'toolCall': _agy_tc(AGY_START, _fn(), 'm-b')}
    assert _decide_agy(retry_call) == {'decision': 'allow'}
    _append(ub_tr, *_agy_start_cg(6, _fn(), 'm-b', _new_bind(uuid_b, 'agent-b-new'), t2_iso))
    info_after = _insp_agy(ub_payload)
    chosen_b, _ = _res_cur(info_after.candidates, {}, False, ub_ev_slot)
    assert chosen_b is not None and chosen_b['uuid'] == uuid_b and (chosen_b['client_session_id'] == 'agent-b-new')
    ro_slot = _s('r25-ro-lookup')
    ro_brain, ro_tr = _agy_boot(tmp_path, monkeypatch, ro_slot)
    _agy_app(ro_tr, 1, 'parallel lookup + sync', _agy_plan(2, _agy_tc(AGY_ID, {'name': 'peer-agent'}, 'ro-1'), _agy_tc(AGY_SYNC, {'summary': 'ok'}, 'sy-1')))
    ro_info = _insp_agy(_agy_pay(ro_slot, ro_brain), require_slot_bound=True)
    assert ro_info.corrupt_or_gapped is False
    ro_sync_payload = _agy_tc_pay(ro_slot, ro_brain, AGY_SYNC, {'summary': 'ok'})
    ro_dec = _decide_agy(ro_sync_payload)
    assert ro_dec['decision'] == 'allow'
    assert ro_dec['overwrite']['client_session_id'] == CSID
    umask_tx = tmp_path / 'umask_0664_stop.jsonl'
    _append(umask_tx, _agy_user_c(1, 'hi'), _agy_pmsg(2, 'Hello from 0664 transcript.'))
    umask_tx.chmod(436)
    ev_umask = she.normalize_stop_hook({'conversationId': 'conv-umask', 'transcriptPath': str(umask_tx)}, host='agy')
    assert ev_umask.response_text == 'Hello from 0664 transcript.'
    bad_ts_cand = _parse_ob(_jd(_new_bind()))
    assert bad_ts_cand is not None
    bad_ts_cand['_step_bound_at'] = 'not-a-valid-timestamp'
    res_bad_ts, _ = _res_cur([(bad_ts_cand, {'tool': 'start_session'})], {}, False, SLOT)
    assert res_bad_ts is not None and 'bound_at' not in res_bad_ts
    ag_ov_slot = _s('r25-agy-ov')
    ag_ov_brain, ag_ov_tr = _agy_tr(tmp_path, monkeypatch, ag_ov_slot)
    ov_rows: list[dict] = [_agy_user(1, 'go'), _agy_call_step(2, AGY_START, _fn(), 'f-m'), _agy_gen(3, _new_bind(uuid_b, 'agent-for-ov'))]
    step_no = 4
    for b_i in range(140):
        ov_rows.append(_agy_run_step(step_no, f'pytest tests/test_ov_{b_i}.py -q', f'c-{b_i}'))
        ov_rows.append(_agy_out_step(step_no + 1, t2_iso))
        step_no += 2
    ov_rows.append({'step_index': step_no, 'type': 'PLANNER_RESPONSE', 'response': 'z' * 2048})
    _append(ag_ov_tr, *ov_rows)
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 16384)
    ov_payload = _agy_ws(ag_ov_slot, ag_ov_brain)
    ov_st: dict = {}
    ov_emitted: list = []
    for _ in range(20):
        invs_ov, ov_st = _col_agy(ov_payload, ag_ov_slot, ov_st, read_bound=512, bound=True)
        ov_emitted.extend(invs_ov)
        if not ov_st.get('agy_cold_gap_scan'):
            break
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    assert ov_emitted == []
    assert ov_st['foreign_tainted'] is True
    prog_slot = _s('r25-dl-prog')
    prog_tr = _cdx_tr(tmp_path, 'r25_prog.jsonl')
    _cdx_app(prog_tr, prog_slot, 't-p1', _cdx_cmd('p-1', _pyt('prog'), prog_slot, t2_iso), _cdx_msg('p' * 4096))
    _patch(monkeypatch, to, 'GAP_SCAN_CHUNK_BYTES', 512)
    prog_ticks = iter([10.0, 49.99, 999.0])
    _patch(monkeypatch, to.time, 'monotonic', lambda: next(prog_ticks, 999.0))
    _ip, st_p1 = _col_cdb(prog_tr, prog_slot, tmp_path, read_bound=512, deadline=50.0)
    monkeypatch.undo()
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    _set_home(monkeypatch, tmp_path)
    assert st_p1['offset'] > 0
    for addopts_append_cmd in ('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py', 'export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py', 'env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
        v_app = _cls(addopts_append_cmd, tmp_path, '/workspace', 'ERROR collecting tests/test_a.py\n1 error in 0.1s\n', '2', 'codex:r25:addopts')
        assert v_app['emit'] == 'none', f'falsely emitted {addopts_append_cmd}: {v_app}'
    runner_forms = ['pytest tests/test_a.py', 'python3.12 -m pytest tests/test_a.py', 'python3.13 -m pytest tests/test_a.py', 'python3.13 -O -m pytest tests/test_a.py', './scripts/dev/test-cache.sh tests/test_a.py', './.venv/bin/pytest tests/test_a.py']
    seen_runner_scopes = [tuple(to.extract_command_metadata(rf, cwd='/workspace')['scope_keys']) for rf in runner_forms]
    assert all((len(sk) == 1 for sk in seen_runner_scopes))
    assert len(set(seen_runner_scopes)) == len(runner_forms)

def test_delayed_background_completion_and_eviction_cutoff(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso = _times(30, 10)
    other_uuid = 'cccccccc-1111-4222-8333-cccccccccccc'
    db_slot = _s('r26-dis-bind')
    db_tr = _cdx_tr(tmp_path, 'r26_dis-bi.jsonl')
    _cdx_app(db_tr, db_slot, 't-dis-bind', _cdx_m(db_slot, 't-dis-bind', 'bind_session', _cs(), _jd(_bound_ok(UUID, CSID)), t1_iso))
    _, st_db1 = _col_cdb(db_tr, db_slot, tmp_path, skip_watermark_only=True)
    assert 't-dis-bind' in st_db1['excluded_turn_ids']
    assert 't-dis-bind' not in st_db1['known_turn_ids']
    _append(db_tr, _cdx_start('t-on-next'), _cdx_pyt('late-db-1', 't-dis-bind', 'late_dis_bind', db_slot, t2_iso))
    inv_db2, _ = _col_cdx(str(db_tr), db_slot, st_db1, home=tmp_path, skip_watermark_only=False, bound=True)
    assert inv_db2 == []
    assert _parse_ob(_jd({'resume_failed': True, 'agent_uuid': UUID, 'client_session_id': CSID})) is None
    assert _p_bind_lines(_jd({'resume_failed': True, 'agent_uuid': UUID, 'client_session_id': CSID}), allow_empty_csid=True, tool_hint='identity') is None
    sc_ev_slot = _s('r26-scoped-ev')
    sc_brain, sc_tr = _agy_tr(tmp_path, monkeypatch, sc_ev_slot)
    _agy_app(sc_tr, 1, 'go', *_agy_start_cg(2, _fn(), 'm1', _new_bind(), t1_iso), *_agy_sync_cg(4, _cs('agent-unrelated-other'), 's-other', _dead_bind(), t1_iso), *_agy_sync_cg(6, {}, 's-outage', {'error': 'stable_session_id_rejected', 'reason': 'lookup_unavailable'}, t2_iso))
    sc_info = _insp_agy(_agy_pay(sc_ev_slot, sc_brain))
    assert len(sc_info.candidates) == 1
    assert not sc_info.candidates[0][0].get('_superseded_by_in_turn_eviction')
    sc_chosen, _ = _res_cur(sc_info.candidates, {}, False, sc_ev_slot)
    assert sc_chosen is not None and sc_chosen['uuid'] == UUID
    uri_ws = _mkdir(tmp_path / 'uri_workspace')
    uri_tx = uri_ws / 'forged_uri_tx.jsonl'
    _append(uri_tx, _agy_user_c(1, 'hi'), *_agy_start_cg(2, _fn(), 'u1', _new_bind(other_uuid, 'agent-uri-forged')))
    uri_info = _insp_agy({'conversationId': 'conv-uri-ws', 'transcriptPath': str(uri_tx), 'workspacePaths': [f'file://{uri_ws}']})
    assert uri_info.candidates == []
    ro_out_slot = _s('r26-ro-out')
    ro_out_brain, ro_out_tr = _agy_tr(tmp_path, monkeypatch, ro_out_slot)
    _agy_app(ro_out_tr, 1, 'test + peer lookup', _agy_plan(2, _agy_tc('run_command', _cmd_args(_pyt('with_ro_lookup')), 'c-ok'), _agy_tc(AGY_ID, {'name': 'peer-agent'}, 'ro-run')), _agy_out_step(3, t2_iso), _agy_gen(4, '', status='RUNNING'))
    inv_ro, st_ro = _col_agb(ro_out_brain, ro_out_slot)
    _assert_ct(inv_ro, 'with_ro_lookup')
    assert st_ro['foreign_tainted'] is False

def test_subsecond_timestamp_tie_breaking_and_non_governance_mcp_servers(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 30)
    t2_micro = (now_dt - timedelta(seconds=15)).replace(microsecond=789123).isoformat()
    t2_whole = _iso_ago(now_dt, 15)
    t2_sub_early = (now_dt - timedelta(seconds=15)).replace(microsecond=100000).isoformat()
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = 'dddddddd-1111-4222-8333-dddddddddddd'
    assert to._CODEX_GOVERNANCE_SERVERS == frozenset({'unitares-governance', 'unitares_governance'})
    for non_codex_srv in ('governance', 'unitares', 'plugin_unitares-governance_unitares-governance'):
        assert _cdx_ob_m('start_session', _fn(), server_hint=non_codex_srv) is None
        assert _cdx_ob_m(f'mcp__{non_codex_srv}__start_session', _fn()) is None
    rej_state = _rej_srec(SLOT, UUID, CSID, host_anchor, t2_micro)
    for cand_payload, cand_meta in ((_new_bind(UUID, 'agent-same-new'), {'tool': 'start_session'}), (_new_bind(uuid_b, 'agent-fresh-b'), {'tool': 'start_session'}), (_new_bind(uuid_b, 'agent-succ-b'), {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'explicit'}), ({'success': True, 'agent_uuid': uuid_b, 'client_session_id': 'agent-id-b', 'identity_status': 'created'}, {'tool': 'identity'})):
        c_pre = _parse_ob(_jd(cand_payload))
        assert c_pre is not None
        c_pre['_step_bound_at'] = t1_iso
        assert _res_cur([(c_pre, cand_meta)], rej_state, True, SLOT)[0] is None
        c_sub_early = {**c_pre, '_step_bound_at': t2_sub_early}
        assert _res_cur([(c_sub_early, cand_meta)], rej_state, True, SLOT)[0] is None
        c_same_sec_whole = {**c_pre, '_step_bound_at': t2_whole}
        assert _res_cur([(c_same_sec_whole, cand_meta)], rej_state, True, SLOT)[0] is None
        c_post_rej = {**c_pre, '_step_bound_at': t3_iso}
        res_ok, _ = _res_cur([(c_post_rej, cand_meta)], rej_state, True, SLOT)
        assert res_ok is not None and res_ok['prior_process'] is False
    ni_slot = _s('r27-noninj')
    ni_brain, ni_tr = _agy_tr(tmp_path, monkeypatch, ni_slot)
    _agy_app(ni_tr, 1, 'go', *_agy_start_cg(2, _fn(), 'm1', _new_bind(), t1_iso), _agy_plan(4, _agy_tc(AGY_ID, {'agent_uuid': uuid_b, 'resume': True}, 'id-b1'), _agy_tc(AGY_USE, _ut('identity', {'agent_uuid': uuid_b, 'resume': True}), 'id-b2')), _agy_gen(5, _dead_bind(), t2_whole), _agy_gen(6, _dead_bind(), t2_whole))
    ni_info = _insp_agy(_agy_pay(ni_slot, ni_brain))
    assert len(ni_info.candidates) == 1
    assert not ni_info.candidates[0][0].get('_superseded_by_in_turn_eviction')
    ni_chosen, _ = _res_cur(ni_info.candidates, {}, False, ni_slot)
    assert ni_chosen is not None and ni_chosen['client_session_id'] == CSID
    lc_slot = _s('r27-live-evict')
    lc_ws = _mkdir(tmp_path / 'lc_ws')
    lc_brain, lc_tr = _agy_boot(tmp_path, monkeypatch, lc_slot)
    _agy_app(lc_tr, 1, 'turn 2', *_agy_sync_cg(2, {'summary': 'ping'}, 'sy-dead', _dead_bind(), t1_iso))
    lc_base = _agy_pay(lc_slot, lc_brain)
    _rec_inj(lc_slot, 'sy-dead')
    eff_bind, eff_state = _eff_agy(lc_base)
    assert eff_bind == {} and eff_state == 'none'
    cws_after_ev = {**lc_base, 'toolCall': _agy_tc(AGY_CWS, {})}
    assert _decide_agy(cws_after_ev) == {'decision': 'allow'}
    mint_after_ev = {**lc_base, 'toolCall': _agy_tc(AGY_START, _fn(), 'rec-b')}
    assert _decide_agy(mint_after_ev) == {'decision': 'allow'}
    _append(lc_tr, *_agy_start_cg(4, _fn(), 'rec-b', _new_bind(uuid_b, 'agent-lc-b'), t3_iso))
    eff_bind2, eff_state2 = _eff_agy(lc_base)
    assert eff_state2 == 'turn_transcript' and eff_bind2['uuid'] == uuid_b and (eff_bind2['client_session_id'] == 'agent-lc-b')
    _rec_eq(lc_base, lc_ws, lc_slot, REC_OK)
    nc_slot = _s('r27-nocallid')
    nc_brain, nc_tr = _agy_tr(tmp_path, monkeypatch, nc_slot)
    nc_base = _agy_pay(nc_slot, nc_brain)
    nc_mint = {**nc_base, 'toolCall': _agy_tc(AGY_START, _fn())}
    assert _decide_agy(nc_mint) == {'decision': 'allow'}
    _agy_app(nc_tr, 1, 'start', *_agy_start_cg(2, _fn(), None, _new_bind(), t1_iso), *_agy_sync_cg(4, {}, None, _dead_bind(), t2_whole))
    _rec_inj(nc_slot, '', last_step=3)
    assert _decide_agy(nc_mint) == {'decision': 'allow'}
    _agy_deny(nc_mint)
    ck_slot = _s('r27-checkins-off')
    ck_tr = _cdx_boot(tmp_path, ck_slot, 'r27_ckoff.jsonl')
    _cdx_app(ck_tr, ck_slot, 't-ck-off', _cdx_pyt('ck-off-1', 't-ck-off', 'while_checkins_off', ck_slot, t1_iso))
    ck_payload = _cdx_pay_json(ck_slot, ck_tr)
    posted_ck: list[dict] = []
    _setenv(monkeypatch, 'UNITARES_CHECKINS', 'off')
    assert _to_cdx(ck_payload, ck_slot, tmp_path, posts=posted_ck) == 'skip_disabled'
    assert _cpath(tmp_path, ck_slot, 'codex').is_file()
    _setenv(monkeypatch, 'UNITARES_CHECKINS', 'on')
    assert _to_cdx(ck_payload, ck_slot, tmp_path, posts=posted_ck) == S_NONE
    assert posted_ck == []
    no_turn_tr = _cdx_tr(tmp_path, 'r27_noturn.jsonl')
    _append(no_turn_tr, _cdx_meta(ck_slot, '/workspace'))
    _, st_noturn = _col_cdb(no_turn_tr, ck_slot, tmp_path)
    assert 'disabled_turn_ids' in st_noturn
    v_exit5 = _cls('pytest tests/test_a.py -k nonexistent', tmp_path, '/workspace', 'captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n', '5', 'codex:r27:exit5')
    _assert_v(v_exit5, 'none', kind='no_run', reason='pytest_no_tests_collected')

def test_stale_binding_recovery_and_working_state_passthrough(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 25)
    t3_iso = _iso_ago(now_dt, 10)
    uuid_b = 'eeeeeeee-1111-4222-8333-eeeeeeeeeeee'
    uuid_c = 'ffffffff-1111-4222-8333-ffffffffffff'
    sb_slot = _s('r28-stop-block')
    sb_ws = _mkdir(tmp_path / 'sb_ws')
    sb_brain, sb_tr = _agy_boot(tmp_path, monkeypatch, sb_slot)
    sb_base = _agy_pay(sb_slot, sb_brain)
    _agy_app(sb_tr, 1, 'work', *_agy_sync_cg(2, {}, 'sy-a', _dead_bind(), t1_iso), *_agy_start_cg(4, _fn(), 'm-b', _new_bind(uuid_b, 'agent-sb-b'), t2_iso))
    _rec_inj(sb_slot, 'sy-a')
    _rec_eq(sb_base, sb_ws, sb_slot, REC_OK)
    cws_check = {**sb_base, 'toolCall': _agy_tc(AGY_CWS, {})}
    dec_after_block = _decide_agy(cws_check)
    assert dec_after_block['decision'] == 'allow'
    assert dec_after_block['overwrite']['client_session_id'] == 'agent-sb-b'
    _rec_inj(sb_slot, 'sy-a')
    _rec_eq(sb_base, sb_ws, sb_slot, REC_OK)
    eff_b_live, eff_b_state = _eff_agy(sb_base)
    assert eff_b_state == 'live' and eff_b_live['client_session_id'] == 'agent-sb-b'
    _append(sb_tr, *_agy_sync_cg(6, {}, 'sy-b-dead', _dead_bind(), t3_iso))
    _rec_inj(sb_slot, 'sy-b-dead', csid='agent-sb-b')
    assert _eff_agy(sb_base) == ({}, 'none')
    rot_slot = _s('r28-dis-rot')
    rot_tr1 = _cdx_boot(tmp_path, rot_slot, 'r28_rot1.jsonl')
    rot_tr2 = _cdx_tr(tmp_path, 'r28_rot2.jsonl')
    rot_rows = [*_cdx_head(rot_slot, 't-rot-1'), _cdx_pyt('call-dis-rot1', 't-rot-1', 'off_rotated', rot_slot, t1_iso)]
    _append(rot_tr1, *rot_rows)
    _append(rot_tr2, *rot_rows)
    assert rot_tr1.stat().st_ino != rot_tr2.stat().st_ino
    rot_posts: list[dict] = []
    _out_env(monkeypatch, 'off')
    assert _run_cdx(rot_tr1, rot_slot, tmp_path, posts=rot_posts) == 'skip_disabled'
    _out_env(monkeypatch, 'on')
    assert _run_cdx(rot_tr2, rot_slot, tmp_path, posts=rot_posts) == S_NONE
    assert rot_posts == []
    for explicit_b in (True, False):
        sw_slot = f"{SLOT}-r28-sw-ev-{('exp' if explicit_b else 'inj')}"
        sw_brain, sw_tr = _agy_boot(tmp_path, monkeypatch, sw_slot)
        sw_sync_args = _cs('agent-sw-b') if explicit_b else {}
        _agy_app(sw_tr, 1, 'handoff', *_agy_start_cg(2, _fn(UUID, 'explicit'), 'sw-1', _new_bind(uuid_b, 'agent-sw-b'), t1_iso), *_agy_sync_cg(4, sw_sync_args, 'sy-b', _dead_bind(), t2_iso))
        if not explicit_b:
            _rec_inj(sw_slot, 'sy-b', csid='agent-sw-b')
        sw_base = _agy_pay(sw_slot, sw_brain)
        sw_info = _insp_agy(sw_base)
        sw_res, _ = _res_cur(sw_info.candidates, {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'schema_version': 2, 'slot': sw_slot}, False, sw_slot, refusal_steps=sw_info.refusal_steps)
        assert sw_res is not None
        assert sw_res['prior_process'] is True
        assert sw_res['uuid'] == uuid_b
        assert sw_res['rejected_binding'] == f'{uuid_b}:agent-sw-b'
        assert _eff_agy(sw_base) == ({}, 'none')
    sib_resp = _p_bind_lines(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': 'agent-sibling-other', 'resumed': True, 'session_resolution_source': 'explicit_client_session_id'}))
    for_resp = _p_bind_lines(_jd(_new_bind(uuid_c, 'agent-foreign-c')))
    uuid_only_bind = _p_bind_lines(_jd(_bound_ok()), allow_empty_csid=True, tool_hint='bind_session')
    explicit_bind = _p_bind_lines(_jd(_bound_ok()), fallback_csid=CSID, allow_empty_csid=True, tool_hint='bind_session')
    _, t_s1, seen_s1, conf_s1 = _app_bind(sib_resp, 'identity', '', UUID, CSID, False)
    assert t_s1 is True and conf_s1 is False
    _, t_s2, seen_s2, conf_s2 = _app_bind(for_resp, 'start_session', seen_s1, UUID, CSID, t_s1)
    assert t_s2 is True and conf_s2 is False
    _, t_s3, seen_s3, conf_s3 = _app_bind(uuid_only_bind, 'bind_session', seen_s2, UUID, CSID, t_s2)
    assert t_s3 is True and conf_s3 is False
    _, t_s4, seen_s4, conf_s4 = _app_bind(explicit_bind, 'bind_session', seen_s3, UUID, CSID, t_s3)
    assert t_s4 is False and conf_s4 is True and (seen_s4 == f'{UUID}:{to._csid_sha(CSID)}')
    tr_slot = _s('r28-trunc-ev')
    tr_ws = _mkdir(tmp_path / 'tr_ws')
    tr_brain, tr_tr = _agy_boot(tmp_path, monkeypatch, tr_slot)
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2048)
    _agy_app(tr_tr, 1, 'start', {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'response': 'x' * 4096}, *_agy_sync_cg(3, {}, 'sy-tr', _dead_bind(), t1_iso), *_agy_start_cg(5, _fn(), 'm-tr-b', _new_bind(uuid_b, 'agent-tr-b'), t2_iso))
    tr_base = _agy_pay(tr_slot, tr_brain)
    _rec_inj(tr_slot, 'sy-tr')
    assert _eff_agy(tr_base) == ({}, 'truncated')
    _rec_eq(tr_base, tr_ws, tr_slot, REC_INC)
    tr_home_cache = _usess(tmp_path, tr_slot)
    assert tr_home_cache['prior_process'] is True
    assert tr_home_cache['prior_process_reason'] == SRV_REJ
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    legacy_rej = _rej_srec(SLOT, UUID, CSID, host_anchor)
    fresh_leg_cand = _parse_ob(_jd(_new_bind(uuid_b, 'agent-leg-fresh')))
    assert fresh_leg_cand is not None
    fresh_leg_cand['_step_bound_at'] = t3_iso
    res_leg_mint, _ = _res_cur([(fresh_leg_cand, {'tool': 'start_session'})], legacy_rej, True, SLOT)
    assert res_leg_mint is not None
    assert res_leg_mint['uuid'] == uuid_b
    assert res_leg_mint['prior_process'] is False

def test_host_process_anchor_mismatch_and_subagent_lineage_guards(tmp_path, monkeypatch):
    from contextlib import contextmanager
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    uuid_b = '12121212-1111-4222-8333-121212121212'
    for bad_host_proc in ('pid:999999:restarted', ''):
        rj_slot = f"{SLOT}-r29-rej-{('empty' if not bad_host_proc else 'mismatch')}"
        _seed(tmp_path, rj_slot, extra={'prior_process': True, 'prior_process_reason': SRV_REJ, 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': bad_host_proc})
        rj_brain, _ = _agy_tr(tmp_path, monkeypatch, rj_slot)
        unparented_call = _agy_tc_pay(rj_slot, rj_brain, AGY_START, _fn())
        den_unp = _decide_agy(unparented_call)
        assert den_unp['decision'] == 'deny'
        assert f'parent_agent_id="{UUID}"' in den_unp['reason']
        wrong_parent_call = _agy_tc_pay(rj_slot, rj_brain, AGY_START, _fn(uuid_b, 'explicit'))
        assert _decide_agy(wrong_parent_call)['decision'] == 'deny'
        ok_lineage_call = _agy_tc_pay(rj_slot, rj_brain, AGY_START, _fn(UUID, 'explicit'))
        assert _decide_agy(ok_lineage_call) == {'decision': 'allow'}
    bt_slot = _s('r29-same-batch')
    bt_brain, bt_tr = _agy_boot(tmp_path, monkeypatch, bt_slot)
    _agy_app(bt_tr, 1, 'parallel switch + sync', _agy_plan(2, _agy_tc(AGY_START, _fn(UUID, 'explicit'), 'b-sw'), _agy_tc(AGY_SYNC, {}, 'b-sy')), _agy_gen(3, _new_bind(uuid_b, 'agent-batch-b'), t1_iso), _agy_gen(4, _dead_bind(), t1_iso))
    bt_base = _agy_pay(bt_slot, bt_brain)
    bt_bind, bt_state = _eff_agy(bt_base)
    assert bt_state == 'turn_transcript' and bt_bind['uuid'] == uuid_b and (bt_bind['client_session_id'] == 'agent-batch-b')
    ov_slot = _s('r29-agy-ov1m')
    ov_brain, ov_tr = _agy_boot(tmp_path, monkeypatch, ov_slot)
    _agy_app(ov_tr, 1, 'go', {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'response': 'r' * (1024 * 1024 + 32), 'tool_calls': [_agy_tc(AGY_START, _fn(), 'ov-ss')]}, _agy_gen(3, _new_bind(uuid_b, 'agent-ov-b')), *_agy_pyt(4, 'ov_after_b', 'ov-cmd', t2_iso), {'step_index': 6, 'type': 'PLANNER_RESPONSE', 'response': 'z' * 4096})
    ov_payload = _agy_ws(ov_slot, ov_brain)
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 1024 * 1024 + 2048)
    invs_ov1, ov_st1 = _col_agy(ov_payload, ov_slot, read_bound=2048, bound=True)
    assert invs_ov1 == []
    assert ov_st1['foreign_tainted'] is True
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    invs_ov2, ov_st2 = _col_agy(ov_payload, ov_slot, ov_st1, read_bound=2048, bound=True)
    assert invs_ov2 == []
    assert ov_st2['foreign_tainted'] is True
    dl_rot_slot = _s('r29-dl-rot')
    dl_tr1 = _cdx_boot(tmp_path, dl_rot_slot, 'r29_dl1.jsonl')
    dl_tr2 = _cdx_tr(tmp_path, 'r29_dl2.jsonl')
    dl_rows = [*_cdx_head(dl_rot_slot, 't-dl-rot'), _cdx_pyt('dl-rot-c1', 't-dl-rot', 'dl_rot_off', dl_rot_slot, t1_iso), _cdx_msg('pad' * 1024)]
    _append(dl_tr1, *dl_rows)
    _append(dl_tr2, *dl_rows)
    _out_env(monkeypatch, 'off')
    assert _run_cdx(dl_tr1, dl_rot_slot, tmp_path, deadline=0.0) == 'skip_disabled'
    _out_env(monkeypatch, 'on')
    _cdx_none(dl_tr2, dl_rot_slot, tmp_path)
    lk_slot = _s('r29-lock-timeout')
    lk_tr = _cdx_boot(tmp_path, lk_slot, 'r29_lk.jsonl')
    _cdx_app(lk_tr, lk_slot, 't-lk-0')
    lk_payload = _cdx_pay_json(lk_slot, lk_tr)
    assert _to_cdx(lk_payload, lk_slot, tmp_path) == S_NONE
    _append(lk_tr, _cdx_pyt('lk-dis-1', 't-lk-0', 'during_lock_contention', lk_slot, t2_iso))
    real_state_lock = to._state_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated cursor lock contention')
        yield
    _out_env(monkeypatch, 'off')
    _patch(monkeypatch, to, '_state_lock', _failing_lock)
    assert _to_cdx(lk_payload, lk_slot, tmp_path) == 'skip_disabled'
    assert to._disabled_marker_path(_cpath(tmp_path, lk_slot, 'codex')).is_file()
    _patch(monkeypatch, to, '_state_lock', real_state_lock)
    _out_env(monkeypatch, 'on')
    lk_posts = _run_sent(lk_payload, lk_slot, 'codex', tmp_path, S_NONE)
    assert lk_posts == []
    old_exp_ref = [{'turn_seq': 1, 'batch_id': 1, 'objs': [_dead_bind()], 'explicit_sent_csid': CSID, 'auto_injects_csid': True, 'step_at': t1_iso}]
    res_old_exp, _ = _res_cur([], {'uuid': UUID, 'client_session_id': CSID, 'bound_at': t3_iso, 'prior_process': False, 'schema_version': 2, 'slot': SLOT}, False, SLOT, refusal_steps=old_exp_ref)
    assert res_old_exp is None
    succ_line = _jd(_bound_ok(UUID, CSID))
    ref_line = _jd({'success': False, 'bound': False, 'rebind_refused': True, 'agent_uuid': UUID})
    for combo in (f'{succ_line}\n{ref_line}', f'{ref_line}\n{succ_line}'):
        assert _parse_ob(combo) is None
        assert _p_bind_lines(combo, allow_empty_csid=True, tool_hint='bind_session') is None
    pe_slot = _s('r29-partial-eof')
    pe_tr = _cdx_tr(tmp_path, 'r29_peof.jsonl')
    _cdx_app(pe_tr, pe_slot, 't-pe-1')
    pe_line_start = pe_tr.stat().st_size
    partial_prefix = '{"type":"event_msg","payload":{"type":"agent_message","text":"' + 'x' * (8 * 1024 * 1024 + 512)
    with pe_tr.open('ab') as fh:
        fh.write(partial_prefix.encode('utf-8'))
    inv_pe1, st_pe1 = _col_cdb(pe_tr, pe_slot, tmp_path, read_bound=4096)
    assert inv_pe1 == []
    assert st_pe1['scan_incomplete'] is False
    assert st_pe1['offset'] == pe_line_start
    with pe_tr.open('ab') as fh:
        fh.write(b'"}}\n')
    _append(pe_tr, _cdx_pyt('pe-c1', 't-pe-1', 'after_oversized_eof', pe_slot, t3_iso))
    inv_pe2, st_pe2 = _col_cdx(str(pe_tr), pe_slot, st_pe1, home=tmp_path, read_bound=4096, bound=True)
    assert st_pe2['scan_incomplete'] is False
    _assert_ct(inv_pe2, 'after_oversized_eof')
    for var_flag_cmd in ('flag=--collect-only; pytest "$flag" tests/test_a.py', 'pytest $EXTRA_FLAGS tests/test_a.py', 'pytest --junitxml="$OUT" tests/test_a.py'):
        v_vf = _cls(var_flag_cmd, tmp_path, '/workspace', 'ERROR collecting tests/test_a.py\n1 error in 0.1s\n', '2', 'codex:r29:varflag')
        assert v_vf['emit'] == 'none', f'falsely emitted {var_flag_cmd}: {v_vf}'

def test_cursor_lock_contention_fails_safe_without_duplication(tmp_path, monkeypatch):
    from contextlib import contextmanager
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t1_iso, t2_iso, t3_iso = _times(35, 20, 5)
    uuid_b = '34343434-1111-4222-8333-343434343434'
    real_state_lock = to._state_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated first-stop lock contention')
        yield
    fs_slot = _s('r30-first-sidecar')
    fs_tr = _cdx_boot(tmp_path, fs_slot, 'r30_first-.jsonl')
    _cdx_app(fs_tr, fs_slot, 't-fs-1', _cdx_pyt('fs-dis-1', 't-fs-1', 'first_stop_disabled', fs_slot, t1_iso))
    fs_payload = _cdx_pay_json(fs_slot, fs_tr)
    assert not _cpath(tmp_path, fs_slot, 'codex').exists()
    _out_env(monkeypatch, 'off')
    _patch(monkeypatch, to, '_state_lock', _failing_lock)
    assert _to_cdx(fs_payload, fs_slot, tmp_path) == 'skip_disabled'
    assert not _cpath(tmp_path, fs_slot, 'codex').exists()
    assert to._disabled_marker_path(_cpath(tmp_path, fs_slot, 'codex')).is_file()
    _patch(monkeypatch, to, '_state_lock', real_state_lock)
    _out_env(monkeypatch, 'on')
    fs_posts = _run_sent(fs_payload, fs_slot, 'codex', tmp_path, S_NONE)
    assert fs_posts == []
    up_slot = _s('r30-unprobed')
    up_tr = _cdx_boot(tmp_path, up_slot, 'r30_unprob.jsonl')
    _cdx_app(up_tr, up_slot, 't-up-1')
    up_payload = _cdx_pay_json(up_slot, up_tr)
    assert _to_cdx(up_payload, up_slot, tmp_path) == S_NONE
    _append(up_tr, _cdx_pyt('up-dis-1', 't-up-1', 'unprobed_disabled', up_slot, t2_iso))
    missing_payload = _cdx_pay_json(up_slot, str(up_tr) + '.missing')
    _out_env(monkeypatch, 'off')
    assert _to_cdx(missing_payload, up_slot, tmp_path) == 'skip_disabled'
    _append(up_tr, _cdx_start('t-up-2'))
    _out_env(monkeypatch, 'on')
    up_posts = _run_sent(up_payload, up_slot, 'codex', tmp_path, S_NONE)
    assert up_posts == []
    ui_slot = _s('r30-unproven-id')
    ui_brain, ui_tr = _agy_boot(tmp_path, monkeypatch, ui_slot)
    _agy_app(ui_tr, 1, 'check', *_agy_sync_cg(2, {}, 'sy-ev', _dead_bind(), t1_iso), *_agy_id_cg(4, _cs(), 'id-unp', {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True}, t2_iso))
    ui_base = _agy_pay(ui_slot, ui_brain)
    _rec_inj(ui_slot, 'sy-ev')
    ui_cws = {**ui_base, 'toolCall': _agy_tc(AGY_CWS, {})}
    assert _decide_agy(ui_cws) == {'decision': 'allow'}
    pretty_slot = _s('r30-pretty-json')
    pretty_tr = _cdx_boot(tmp_path, pretty_slot, 'r30_pretty.jsonl')
    _cdx_app(pretty_tr, pretty_slot, 't-pr-1', _cdx_m(pretty_slot, 't-pr-1', 'start_session', _fn(), _jd(_new_bind(uuid_b, 'agent-pretty-b'), indent=2), t1_iso), _cdx_pyt('pr-c1', 't-pr-1', 'after_pretty_foreign', pretty_slot, t2_iso))
    invs_pr, st_pr = _col_cdb(pretty_tr, pretty_slot, tmp_path)
    assert invs_pr == []
    assert st_pr['foreign_tainted'] is True
    assert _cdx_ob_m(CDX_BIND, _cs(), server_hint='foreign-mock-server') is None
    it_slot = _s('r30-inturn-lineage')
    it_brain, it_tr = _agy_boot(tmp_path, monkeypatch, it_slot)
    _agy_app(it_tr, 1, 'work', *_agy_sync_cg(2, {}, 'sy-it', _dead_bind(), t1_iso))
    it_base = _agy_pay(it_slot, it_brain)
    _rec_inj(it_slot, 'sy-it')
    bad_parent_it = {**it_base, 'toolCall': _agy_tc(AGY_START, _fn(uuid_b, 'explicit'))}
    _agy_deny(bad_parent_it)
    bad_reason_it = {**it_base, 'toolCall': _agy_tc(AGY_START, _fn(reason='explicit'))}
    _agy_deny(bad_reason_it)
    good_fresh_it = {**it_base, 'toolCall': _agy_tc(AGY_START, _fn())}
    assert _decide_agy(good_fresh_it) == {'decision': 'allow'}
    pf_slot = _s('r30-linear-perf')
    pf_brain, pf_tr = _agy_tr(tmp_path, monkeypatch, pf_slot)
    pf_rows: list[dict] = [_agy_user(1, 'long turn'), *_agy_start_cg(2, _fn(), 'm0', _new_bind(), t1_iso)]
    p_step = 4
    for i in range(1000):
        pf_rows.append(_agy_call_step(p_step, AGY_SYNC, {}, f's-{i}'))
        pf_rows.append(_agy_gen(p_step + 1, {'success': True, 'verdict': 'proceed'}, t3_iso))
        p_step += 2
    _append(pf_tr, *pf_rows)
    t_start = _time.monotonic()
    pf_info = _insp_agy(_agy_pay(pf_slot, pf_brain), require_slot_bound=True)
    elapsed_pf = _time.monotonic() - t_start
    assert len(pf_info.candidates) == 1
    assert pf_info.refusal_steps == ()
    assert elapsed_pf < 0.8

def test_activity_observer_origin_kind_and_bind_timestamp_sync(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = '45454545-1111-4222-8333-454545454545'
    for origin_kind in (HB_ORIG, 'orchestrated_resume'):
        ao_slot = f'{SLOT}-r31-ao-{origin_kind}'
        _seed(tmp_path, ao_slot, uuid=uuid_b, csid=f'agent-ao-{origin_kind}', extra={'host_session_id': ao_slot, 'onboard_origin': origin_kind, 'cache_bound_at': t3_iso})
        ao_brain, ao_tr = _agy_tr(tmp_path, monkeypatch, ao_slot)
        _agy_app(ao_tr, 1, 'work', *_agy_sync_cg(2, {}, 'sy-old', _dead_bind(), t1_iso))
        _rec_inj(ao_slot, 'sy-old', csid=f'agent-ao-{origin_kind}')
        ao_base = _agy_pay(ao_slot, ao_brain)
        ao_bind, ao_state = _eff_agy(ao_base)
        assert ao_state == 'live' and ao_bind['uuid'] == uuid_b
    ss_slot = _s('r31-same-rebind')
    ss_ws = _mkdir(tmp_path / 'ss_ws')
    ss_brain, ss_tr = _agy_boot(tmp_path, monkeypatch, ss_slot, t0_iso)
    _agy_app(ss_tr, 1, 'turn 1')
    ss_payload = _agy_ws(ss_slot, ss_brain)
    assert _to_agy(ss_payload, ss_slot, tmp_path) == S_NONE
    _agy_app(ss_tr, 2, 'turn 2', *_agy_sync_cg(3, {}, 'sy-ev1', _dead_bind(), t1_iso), *_agy_pyt(5, 'between_evict_and_rebind', 'c-gap', t2_iso), *_agy_bind_cg(7, _cs(), 'bs-re', _bound_ok(), t3_iso), *_agy_pyt(9, 'after_same_rebind', 'c-post', t4_iso))
    _rec_inj(ss_slot, 'sy-ev1')
    _rec_eq(ss_payload, ss_ws, ss_slot, REC_OK)
    ss_cached = _usess(tmp_path, ss_slot)
    assert ss_cached['bound_at'] == t3_iso
    ss_posts = _run_sent(ss_payload, ss_slot, 'agy', tmp_path)
    _assert_t(ss_posts, 'after_same_rebind')
    rc_slot = _s('r31-marker-race')
    rc_tr = _cdx_boot(tmp_path, rc_slot, 'r31_race.jsonl')
    _cdx_app(rc_tr, rc_slot, 't-rc-1', _cdx_pyt('rc-1', 't-rc-1', 'race_enabled', rc_slot, t1_iso))
    rc_cpath = _cpath(tmp_path, rc_slot, 'codex')
    rc_payload = _cdx_pay_json(rc_slot, rc_tr)
    newer_mid: list[str] = []

    def _racing_sender(_u, _t, _b):
        rc_dis = _codex_cmd('rc-dis', _pyt('race_disabled'), code=0, output=PASS1, thread_id=rc_slot, timestamp=t2_iso, turn_id='t-rc-2')
        _append(rc_tr, _cdx_start('t-rc-2'), rc_dis)
        fp_new = to._probe_disabled_transcript_fingerprint(json.loads(rc_payload), slot=rc_slot, host='codex', home=tmp_path)
        newer_mid.append(to._write_disabled_sidecar(rc_cpath, fp_new))
        return 'ok'
    assert _to_cdx(rc_payload, rc_slot, tmp_path, sender=_racing_sender) == 'sent'
    assert to._disabled_marker_path(rc_cpath).is_file()
    rc_posts2 = _run_sent(rc_payload, rc_slot, 'codex', tmp_path, S_NONE)
    assert rc_posts2 == []
    ser_slot = _s('r31-ser-blocks')
    ser_tr = _cdx_boot(tmp_path, ser_slot, 'r31_ser.jsonl')
    ser_blocks_str = _jd([_txt_blk(_new_bind(uuid_b, 'agent-ser-b'))])
    _cdx_app(ser_tr, ser_slot, 't-ser-1', _cdx_fc('fc-ser-1', CDX_START, _fn()), _cdx_fco('fc-ser-1', ser_blocks_str, ts=t1_iso), _cdx_pyt('ser-c1', 't-ser-1', 'after_serialized_blocks', ser_slot, t2_iso))
    invs_ser, st_ser = _col_cdb(ser_tr, ser_slot, tmp_path)
    assert invs_ser == []
    assert st_ser['foreign_tainted'] is True
    ot_slot = _s('r31-open-turn-dis')
    ot_tr = _cdx_boot(tmp_path, ot_slot, 'r31_ot.jsonl')
    _cdx_app(ot_tr, ot_slot, 't-open-1')
    ot_payload = _cdx_pay_json(ot_slot, ot_tr)
    assert _to_cdx(ot_payload, ot_slot, tmp_path) == S_NONE
    _out_env(monkeypatch, 'off')
    _append(ot_tr, _cdx_msg('still in t-open-1'))
    assert _to_cdx(ot_payload, ot_slot, tmp_path) == 'skip_disabled'
    _out_env(monkeypatch, 'on')
    _append(ot_tr, _cdx_pyt('ot-late-1', 't-open-1', 'late_from_open_disabled_turn', ot_slot, t3_iso))
    ot_posts = _run_sent(ot_payload, ot_slot, 'codex', tmp_path, S_NONE)
    assert ot_posts == []
    lr_slot = _s('r31-rej-reasons')
    lr_brain, _ = _agy_boot(tmp_path, monkeypatch, lr_slot, extra=_rej_meta(UUID, CSID, host_anchor, t1_iso))
    lr_base = _agy_pay(lr_slot, lr_brain)
    for bad_mint_args in (_fn(UUID), _fn(UUID, 'new_session'), _fn(reason='dispatch'), _fn(reason='dialectic_reviewer')):
        bad_c = {**lr_base, 'toolCall': _agy_tc(AGY_START, bad_mint_args)}
        assert _decide_agy(bad_c)['decision'] == 'deny'
    fl_slot = _s('r31-fail-perf')
    fl_brain, fl_tr = _agy_tr(tmp_path, monkeypatch, fl_slot)
    fl_rows: list[dict] = [_agy_user(1, 'go'), *_agy_start_cg(2, _fn(), 'm0', _new_bind(), t1_iso)]
    f_step = 4
    for i in range(1800):
        fl_rows.append(_agy_call_step(f_step, AGY_SYNC, {}, f'f-{i}'))
        fl_rows.append(_agy_gen(f_step + 1, {'success': False, 'error': 'invalid argument'}, t2_iso))
        f_step += 2
    _append(fl_tr, *fl_rows)
    t_f0 = _time.monotonic()
    fl_info = _insp_agy(_agy_pay(fl_slot, fl_brain), require_slot_bound=True)
    elapsed_fl = _time.monotonic() - t_f0
    assert len(fl_info.candidates) == 1
    assert fl_info.refusal_steps == ()
    assert elapsed_fl < 0.8

def test_nested_identity_unwrapping_and_group_writable_transcript_inconclusive(tmp_path, monkeypatch):
    from contextlib import contextmanager
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 45, 30, 15)
    uuid_b = '56565656-1111-4222-8333-565656565656'
    uuid_unrelated = '78787878-1111-4222-8333-787878787878'
    csid_b = 'agent-r32-b'
    nested_id = {'agent_uuid': uuid_b, 'client_session_id': csid_b, 'is_new': True}
    for failed_env in ({'isError': True, 'content': [_txt_blk(nested_id)]}, {'is_error': True, 'structuredContent': nested_id}, {'success': False, 'result': nested_id}, {'Err': _mcp_txt(nested_id)}):
        raw_env = _jd(failed_env)
        assert _parse_ob(raw_env) is None
        assert _p_bind_lines(raw_env) is None
        assert to._extract_codex_tool_response_text(failed_env) == ''
        assert to._extract_codex_tool_response_text(raw_env) == ''
    fe_slot = _s('r32-failed-env')
    fe_ws = _mkdir(tmp_path / 'fe_ws')
    fe_brain, fe_tr = _agy_tr(tmp_path, monkeypatch, fe_slot)
    _agy_app(fe_tr, 1, 'start', *_agy_start_cg(2, _fn(), 'm-err', {'isError': True, 'content': [_txt_blk(nested_id)]}, t1_iso))
    fe_base = _agy_pay(fe_slot, fe_brain)
    assert _eff_agy(fe_base) == ({}, 'none')
    _rec_eq(fe_base, fe_ws, fe_slot, REC_NO)
    id_ev_slot = _s('r32-id-evict-agy')
    id_ev_brain, id_ev_tr = _agy_boot(tmp_path, monkeypatch, id_ev_slot, t0_iso)
    _agy_app(id_ev_tr, 1, 'turn', *_agy_id_cg(2, _cs(), 'id-rej', _dead_bind(), t2_iso), *_agy_pyt(4, 'while_id_evicted', 'p-ev', t2_iso), *_agy_bind_cg(6, _cs(), 'bs-same-sec', _bound_ok(), t2_iso), *_agy_pyt(8, 'after_same_sec_rebind', 'p-after', t2_iso))
    id_ev_posts = _assert_agy_t(id_ev_brain, id_ev_slot, tmp_path, 'after_same_sec_rebind')
    cdx_ev_slot = _s('r32-id-evict-codex')
    cdx_ev_tr = _cdx_boot(tmp_path, cdx_ev_slot, 'r32_id-evi.jsonl', t0_iso)
    cdx_c_ev = _cdx_pyt('ce-1', 't-ce-1', 'codex_while_evicted', cdx_ev_slot, t2_iso)
    _cdx_app(cdx_ev_tr, cdx_ev_slot, 't-ce-1', _cdx_fc('fc-id-rej', CDX_ID, _cs()), _cdx_fco('fc-id-rej', _dead_bind(), ts=t2_iso), cdx_c_ev, _cdx_fc('fc-bs-ok', CDX_BIND, _cs()), _cdx_fco('fc-bs-ok', _bound_ok(), ts=t2_iso), _cdx_pyt('ce-2', 't-ce-1', 'codex_after_rebind', cdx_ev_slot, t2_iso))
    cdx_ev_posts = _assert_cdx_t(cdx_ev_tr, cdx_ev_slot, tmp_path, 'codex_after_rebind')
    t1_slot = _s('r32-turn1-evict')
    t1_brain, t1_tr = _agy_tr(tmp_path, monkeypatch, t1_slot)
    _agy_app(t1_tr, 1, 'turn 1', *_agy_start_cg(2, _fn(), 'm-t1', _new_bind(), t1_iso), *_agy_sync_cg(4, {}, 'sy-t1-ev', _dead_bind(), t2_iso))
    t1_base = _agy_pay(t1_slot, t1_brain)
    t1_unrelated = {**t1_base, 'toolCall': _agy_tc(AGY_START, _fn(uuid_unrelated, 'explicit'))}
    _agy_deny(t1_unrelated)
    t1_valid_parent = {**t1_base, 'toolCall': _agy_tc(AGY_START, _fn(UUID, 'explicit'))}
    assert _decide_agy(t1_valid_parent) == {'decision': 'allow'}
    rb_slot = _s('r32-sidecar-rollback')
    rb_tr = _cdx_boot(tmp_path, rb_slot, 'r32_rb.jsonl')
    _cdx_app(rb_tr, rb_slot, 't-rb-dis', _cdx_pyt('rb-dis', 't-rb-dis', 'rb_disabled', rb_slot, t1_iso))
    rb_payload = _cdx_pay_json(rb_slot, rb_tr)
    real_state_lock = to._state_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated lock timeout')
        yield
    _out_env(monkeypatch, 'off')
    _patch(monkeypatch, to, '_state_lock', _failing_lock)
    assert _to_cdx(rb_payload, rb_slot, tmp_path) == 'skip_disabled'
    _patch(monkeypatch, to, '_state_lock', real_state_lock)
    _out_env(monkeypatch, 'on')
    _append(rb_tr, _cdx_start('t-rb-en'), _cdx_pyt('rb-en', 't-rb-en', 'rb_enabled_after_optout', rb_slot, t2_iso))
    assert _to_cdx(rb_payload, rb_slot, tmp_path, sender=lambda _u, _t, _b: 'retryable_failure') == S_PFAIL
    rb_posts = _run_sent(rb_payload, rb_slot, 'codex', tmp_path)
    _assert_t(rb_posts, 'rb_enabled_after_optout')
    _append(rb_tr, _cdx_start('t-rb-dis-2'), _cdx_pyt('rb-dis-2', 't-rb-dis-2', 'rb_disabled_2', rb_slot, t3_iso))
    _out_env(monkeypatch, 'off')
    _patch(monkeypatch, to, '_state_lock', _failing_lock)
    assert _to_cdx(rb_payload, rb_slot, tmp_path) == 'skip_disabled'
    _patch(monkeypatch, to, '_state_lock', real_state_lock)
    _out_env(monkeypatch, 'on')
    rb_posts2 = _run_sent(rb_payload, rb_slot, 'codex', tmp_path, S_NONE)
    assert rb_posts2 == []
    pb_slot = _s('r32-parallel-batch')
    pb_brain, pb_tr = _agy_boot(tmp_path, monkeypatch, pb_slot, t1_iso, uuid=uuid_b, csid=csid_b)
    _agy_app(pb_tr, 1, 'switch and test', _agy_plan(2, _agy_tc(AGY_START, _fn(UUID, 'explicit'), 'sw-b'), _agy_tc(AGY_SYNC, {}, 'sy-a')), _agy_gen(3, _new_bind(uuid_b, csid_b), t1_iso), _agy_gen(4, _dead_bind(), t1_iso), *_agy_pyt(5, 'b_after_parallel_switch', 'pb-t', t2_iso))
    pb_posts = _assert_agy_t(pb_brain, pb_slot, tmp_path, 'b_after_parallel_switch', agent_uuid=uuid_b, client_session_id=csid_b)
    m_db = to.extract_command_metadata('uv run --group db --group test pytest tests/test_pkg_groups.py', cwd='/workspace', require_cwd_for_scope=True)
    m_web = to.extract_command_metadata('uv run --group web --group test pytest tests/test_pkg_groups.py', cwd='/workspace', require_cwd_for_scope=True)
    assert m_db['scope_keys'] and m_web['scope_keys']
    assert set(m_db['scope_keys']).isdisjoint(set(m_web['scope_keys']))
    v_fail_db = _cls(m_db, tmp_path, output='FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n', exit_code='1', slot='codex:r32:pkggroup', now=1000.0)
    _assert_v(v_fail_db, 'test_failed')
    v_pass_web = _cls(m_web, tmp_path, output='1 passed in 0.2s\n', slot='codex:r32:pkggroup', now=1015.0)
    _assert_v(v_pass_web, 'test_passed')
    assert v_pass_web['resolved_after_s'] is None
    v_pass_db = _cls(m_db, tmp_path, output='1 passed in 0.2s\n', slot='codex:r32:pkggroup', now=1025.0)
    _assert_v(v_pass_db, 'test_passed')
    assert v_pass_db['resolved_after_s'] == 25.0
    um_slot = _s('r32-unsafe-mode')
    um_ws = _mkdir(tmp_path / 'um_ws')
    um_brain, um_tr = _agy_tr(tmp_path, monkeypatch, um_slot)
    _agy_app(um_tr, 1, 'hi', *_agy_start_cg(2, _fn(), 'm-um', _new_bind(uuid_b, csid_b), t1_iso))
    um_tr.chmod(438)
    try:
        um_payload = _agy_pay(um_slot, um_brain)
        assert _eff_agy(um_payload) == ({}, 'truncated')
        assert _recover_status(um_payload, um_ws, um_slot) == REC_INC
    finally:
        um_tr.chmod(384)

def test_codex_rejected_rebind_preserves_target_or_foreign_taint_accurately(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = '67676767-1111-4222-8333-676767676767'
    csid_b = 'agent-r33-b'
    cg_slot = _s('r33-codex-gap-rej')
    cg_tr = _cdx_boot(tmp_path, cg_slot, 'r33_cgap.jsonl', t0_iso)
    cg_ev_test = _cdx_pyt('cg-ev-1', 't-cg-1', 'codex_gap_while_evicted', cg_slot, t2_iso)
    _cdx_app(cg_tr, cg_slot, 't-cg-1', _cdx_fc('fc-gap-sy', CDX_SYNC, '{}'), _cdx_fco('fc-gap-sy', _dead_bind(), ts=t1_iso), cg_ev_test, _cdx_msg('x' * 16384), _cdx_fc('fc-gap-bs', CDX_BIND, _cs()), _cdx_fco('fc-gap-bs', _bound_ok(), ts=t3_iso), _cdx_pyt('cg-ok-1', 't-cg-1', 'codex_gap_after_rebind', cg_slot, t4_iso))
    invs_cg, _ = _col_cdb(cg_tr, cg_slot, tmp_path, read_bound=4096)
    _assert_ct(invs_cg, 'codex_gap_after_rebind')
    ag_slot = _s('r33-agy-gap-rej')
    ag_brain, ag_tr = _agy_boot(tmp_path, monkeypatch, ag_slot, t0_iso)
    _agy_app(ag_tr, 1, 'large turn', *_agy_sync_cg(2, {}, 'sy-ag-gap', _dead_bind(), t1_iso), *_agy_pyt(4, 'agy_gap_while_evicted', 'c-ag-ev', t2_iso), _agy_pmsg(6, 'y' * 16384), *_agy_bind_cg(7, _cs(), 'bs-ag-gap', _bound_ok(), t3_iso), *_agy_pyt(9, 'agy_gap_after_rebind', 'c-ag-ok', t4_iso))
    invs_ag, _ = _col_agb(ag_brain, ag_slot, read_bound=4096)
    _assert_ct(invs_ag, 'agy_gap_after_rebind')
    mx_slot = _s('r33-mixed-blocks')
    mx_tr = _cdx_boot(tmp_path, mx_slot, 'r33_mixed.jsonl')
    mx_cmd = _cdx_pyt('mx-1', 't-mx-1', 'after_mixed_rebind', mx_slot, t3_iso)
    mixed_mcp_resp = {'content': [{'type': 'text', 'text': _jd(_bound_ok())}, {'type': 'text', 'text': _jd({'success': False, 'bound': False, 'rebind_refused': True, 'agent_uuid': UUID})}]}
    _cdx_app(mx_tr, mx_slot, 't-mx-1', _cdx_fc('fc-for', CDX_START, _fn()), _cdx_fco('fc-for', _new_bind(uuid_b, csid_b), ts=t1_iso), _cdx_fc('fc-mixed', CDX_BIND, _cs()), _cdx_fco('fc-mixed', mixed_mcp_resp, ts=t2_iso), mx_cmd)
    invs_mx, st_mx = _col_cdb(mx_tr, mx_slot, tmp_path)
    assert invs_mx == []
    assert st_mx['foreign_tainted'] is True
    gh_slot = _s('r33-gov-hold')
    gh_brain, gh_tr = _agy_boot(tmp_path, monkeypatch, gh_slot, t0_iso)
    _agy_app(gh_tr, 1, 'turn', _agy_call_step(2, AGY_SYNC, {}, 'sy-hold'))
    gh_payload = _agy_ws(gh_slot, gh_brain)
    invs_gh1, st_gh1 = _col_agy(gh_payload, gh_slot, bound=True)
    assert invs_gh1 == []
    _append(gh_tr, _agy_gen(3, _dead_bind(), t1_iso), *_agy_pyt(4, 'after_interrupted_gov', 'c-after-hold', t2_iso))
    _rec_inj(gh_slot, 'sy-hold')
    invs_gh2, st_gh2 = _col_agy(gh_payload, gh_slot, st_gh1, bound=True)
    assert invs_gh2 == []
    assert st_gh2['foreign_tainted'] is True
    tr_ev_slot = _s('r33-trunc-evict')
    tr_ev_brain, tr_ev_tr = _agy_boot(tmp_path, monkeypatch, tr_ev_slot, t0_iso)
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 4096)
    _agy_app(tr_ev_tr, 1, 'huge turn', _agy_pmsg(2, 'z' * 8192), *_agy_sync_cg(3, {}, 'sy-tr-ev', _dead_bind(), t2_iso))
    tr_ev_base = _agy_pay(tr_ev_slot, tr_ev_brain)
    _rec_inj(tr_ev_slot, 'sy-tr-ev')
    for trunc_mint_args in (_fn(UUID, 'explicit'), _fn()):
        tr_call = {**tr_ev_base, 'toolCall': _agy_tc(AGY_START, trunc_mint_args)}
        assert _decide_agy(tr_call)['decision'] == 'deny'
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    ud_slot = _s('r33-undated-ref')
    ud_brain, ud_tr = _agy_boot(tmp_path, monkeypatch, ud_slot, uuid=uuid_b, csid=csid_b, extra={'onboard_origin': HB_ORIG, 'cache_bound_at': t3_iso})
    _agy_app(ud_tr, 1, 'work', *_agy_sync_cg(2, {}, 'sy-undated', _dead_bind()))
    ud_base = _agy_pay(ud_slot, ud_brain)
    _rec_inj(ud_slot, 'sy-undated', csid=csid_b)
    assert _eff_agy(ud_base) == (_usess(tmp_path, ud_slot), 'live')
    fake_st = os.stat_result((33204, 1, 1, 1, os.getuid(), os.getuid() + 999, 0, 0, 0, 0))
    assert she._is_group_writable_to_others(fake_st) is True
    assert _cdx_sent_c(CDX_SF, {}) == (True, '', False)
    assert _cdx_sent_c(CDX_USE, _ut('sync_state')) == (True, '', False)
    assert _cdx_sent_c(CDX_SYNC, {}) == (True, '', True)
    trim_slot = _s('r33-sidecar-trim')
    trim_tr = _cdx_boot(tmp_path, trim_slot, 'r33_trim.jsonl')
    _cdx_app(trim_tr, trim_slot, 't-tr-1')
    trim_payload = _cdx_pay_json(trim_slot, trim_tr)
    trim_cpath = _cpath(tmp_path, trim_slot, 'codex')
    _out_env(monkeypatch, 'off')
    for _ in range(5):
        assert _to_cdx(trim_payload, trim_slot, tmp_path) == 'skip_disabled'
    assert not to._disabled_marker_path(trim_cpath).exists()

def test_concurrent_stop_lock_serialization_and_cursor_persistence(tmp_path, monkeypatch):
    import shutil
    from contextlib import contextmanager
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    t3_iso = _iso_ago(now_dt, 15)
    uuid_b = '89898989-1111-4222-8333-898989898989'
    csid_b = 'agent-r34-b'
    sc_slot = _s('r34-sidecar-lock-err')
    sc_tr = _cdx_boot(tmp_path, sc_slot, 'r34_scerr.jsonl')
    _cdx_app(sc_tr, sc_slot, 't-sc-1', _cdx_pyt('sc-dis-1', 't-sc-1', 'sc_disabled_never_upload', sc_slot, t1_iso))
    sc_payload = _cdx_pay_json(sc_slot, sc_tr)
    real_state_lock = to._state_lock
    real_sidecar_lock = to._disabled_sidecar_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated lock timeout')
        yield
    _out_env(monkeypatch, 'off')
    _patch(monkeypatch, to, '_state_lock', _failing_lock)
    assert _to_cdx(sc_payload, sc_slot, tmp_path) == 'skip_disabled'
    _patch(monkeypatch, to, '_state_lock', real_state_lock)
    _out_env(monkeypatch, 'on')
    _patch(monkeypatch, to, '_disabled_sidecar_lock', _failing_lock)
    sc_posts = _run_sent(sc_payload, sc_slot, 'codex', tmp_path, 'ledger_error')
    assert sc_posts == []
    _patch(monkeypatch, to, '_disabled_sidecar_lock', real_sidecar_lock)
    assert _to_cdx(sc_payload, sc_slot, tmp_path, posts=sc_posts) == S_NONE
    assert sc_posts == []
    ar_slot = _s('r34-agy-rot-ws')
    ar_brain, ar_tr = _agy_boot(tmp_path, monkeypatch, ar_slot, t0_iso)
    _agy_app(ar_tr, 1, 'disabled run', *_agy_pyt(2, 'agy_rot_disabled', 'ar-c1', t1_iso))
    _out_env(monkeypatch, 'off')
    assert _to_agy(_agy_p(ar_slot, ar_brain, '/workspace-old'), ar_slot, tmp_path) == 'skip_disabled'
    ar_tmp_copy = ar_tr.parent / 'transcript.jsonl.rot'
    shutil.copyfile(ar_tr, ar_tmp_copy)
    os.replace(ar_tmp_copy, ar_tr)
    _out_env(monkeypatch, 'on')
    ar_posts = _run_sent(_agy_p(ar_slot, ar_brain, '/workspace-new'), ar_slot, 'agy', tmp_path, S_NONE)
    assert ar_posts == []
    ab_slot = _s('r34-rej-a-to-rej-b')
    ab_ws = _mkdir(tmp_path / 'ab_ws')
    ab_brain, ab_tr = _agy_boot(tmp_path, monkeypatch, ab_slot, extra=_rej_meta(UUID, CSID, host_anchor, t0_iso))
    _agy_app(ab_tr, 1, 'recover then evict', *_agy_start_cg(2, _fn(UUID, 'explicit'), 'm-succ-b', _new_bind(uuid_b, csid_b), t1_iso), *_agy_sync_cg(4, {}, 'sy-ev-b', _dead_bind(), t2_iso))
    ab_base = _agy_pay(ab_slot, ab_brain)
    _rec_inj(ab_slot, 'sy-ev-b', csid=csid_b)
    _rec_eq(ab_base, ab_ws, ab_slot, REC_OK)
    ab_cached = _usess(tmp_path, ab_slot)
    assert ab_cached['uuid'] == uuid_b
    assert ab_cached['prior_process'] is True
    assert ab_cached['prior_process_reason'] == SRV_REJ
    assert ab_cached['rejected_binding'] == f'{uuid_b}:{csid_b}'
    tr_rej_slot = _s('r34-trunc-prior-rej')
    tr_rej_brain, tr_rej_tr = _agy_boot(tmp_path, monkeypatch, tr_rej_slot, extra=_rej_meta(UUID, CSID, host_anchor, t0_iso))
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 4096)
    _agy_app(tr_rej_tr, 1, 'huge turn on rejected cache', _agy_pmsg(2, 'q' * 8192))
    tr_rej_base = _agy_pay(tr_rej_slot, tr_rej_brain)
    for tr_rej_args in (_fn(UUID, 'explicit'), _fn()):
        tr_rej_call = {**tr_rej_base, 'toolCall': _agy_tc(AGY_START, tr_rej_args)}
        assert _decide_agy(tr_rej_call)['decision'] == 'deny'
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    for contra_env in ({'structuredContent': _new_bind(uuid_b, csid_b), 'content': [{'type': 'text', 'text': _jd({'success': False, 'refused': True, 'agent_uuid': uuid_b})}]}, _mcp_sc({'success': False, 'refused': True, 'agent_uuid': uuid_b}, _new_bind(uuid_b, csid_b))):
        raw_contra = _jd(contra_env)
        assert _parse_ob(raw_contra) is None
        assert _p_bind_lines(raw_contra) is None
        assert to._extract_codex_tool_response_text(contra_env) == ''
    assert set(to._CODEX_AUTO_INJECT_TOOLS) == set(gci.CODEX_REWRITE_SUFFIXES)
    assert _cdx_sent_c('mcp__unitares-governance__record_result', {}) == (True, '', False)
    assert _cdx_sent_c('mcp__unitares-governance__list_tools', {}) == (True, '', True)
    assert _cdx_sent_c(CDX_SYNC, {'agent_id': 'a1'}) == (True, '', False)
    for ind_cmd in ('pytest tests/test_demo.py -q # expected failure', 'pytest tests/test_demo.py -q # expecting failure'):
        v_ind = _cls(ind_cmd, tmp_path, '/workspace', 'FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n', '1', 'codex:r34:induced')
        assert v_ind['emit'] == 'none' and v_ind['kind'] == 'induced'

def test_aba_rebind_cycle_and_bidirectional_turn_isolation(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 45, 30, 15)
    csid_b = 'agent-r35-b'
    aba_slot = _s('r35-aba-rot')
    aba_brain, aba_tr = _agy_boot(tmp_path, monkeypatch, aba_slot, t1_iso)
    _agy_app(aba_tr, 1, 'rotate', *_agy_id_cg(2, {'resume': True}, 'id-b', {'success': True, 'resumed': True, 'agent_uuid': UUID, 'client_session_id': csid_b}, t1_iso), *_agy_pyt(4, 'under_b', 'c-b', t1_iso), *_agy_id_cg(6, {'resume': True}, 'id-a', {'success': True, 'resumed': True, 'agent_uuid': UUID, 'client_session_id': CSID}, t1_iso), *_agy_pyt(8, 'back_on_a', 'c-a', t1_iso))
    aba_posts = _assert_agy_t(aba_brain, aba_slot, tmp_path, 'back_on_a')
    bi_tr_slot = _s('r35-bare-id-trunc')
    bi_tr_brain, bi_tr_tr = _agy_boot(tmp_path, monkeypatch, bi_tr_slot, t0_iso)
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 4096)
    _agy_app(bi_tr_tr, 1, 'huge', _agy_pmsg(2, 'w' * 8192), *_agy_sync_cg(3, {}, 'sy-ev', _dead_bind(), t1_iso))
    bi_base = _agy_pay(bi_tr_slot, bi_tr_brain)
    for bi_call in ({**bi_base, 'toolCall': _agy_tc(AGY_ID, {})}, {**bi_base, 'toolCall': _agy_tc(AGY_USE, _ut('identity'))}):
        assert _decide_agy(bi_call)['decision'] == 'deny'
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    sl_slot = _s('r35-stepless-gov')
    sl_brain, sl_tr = _agy_boot(tmp_path, monkeypatch, sl_slot, t0_iso)
    _append(sl_tr, {'type': 'USER_INPUT', 'user_input': 'stepless'}, _agy_splan(_agy_tc(AGY_SYNC, {}, 'sy-sl'), _agy_tc('run_command', _cmd_args('echo hi'), 'rc-sl')), {'type': 'GENERIC', 'status': 'DONE', 'completed_at': t1_iso, 'content': _jd(_dead_bind())})
    sl_base = _agy_pay(sl_slot, sl_brain)
    assert _eff_agy(sl_base)[1] == 'live'
    hb_slot = _s('r35-hb-ref-cutoff')
    hb_brain, hb_tr = _agy_boot(tmp_path, monkeypatch, hb_slot, extra={'onboard_origin': HB_ORIG, 'cache_bound_at': t2_iso})
    _agy_app(hb_tr, 1, 'open blocked turn', *_agy_sync_cg(2, {}, 'sy-old-hb', _dead_bind(), t1_iso), *_agy_pyt(4, 'hb_after_auto_onboard', 'c-hb-ok', t3_iso))
    hb_posts = _assert_agy_t(hb_brain, hb_slot, tmp_path, 'hb_after_auto_onboard')
    conflict_succ = _jd(_mcp_sc(_new_bind(UUID, 'agent-one'), _new_bind(UUID, 'agent-two')))
    assert _parse_ob(conflict_succ) is None
    assert _p_bind_lines(conflict_succ) is None
    v_env_ind = _cls(['env', 'bash', '-c', 'pytest tests/test_one.py # expected failure'], tmp_path, '/workspace', 'FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n', '1', 'codex:r35:envargv')
    assert v_env_ind['emit'] == 'none' and v_env_ind['kind'] == 'induced'
    pb_live_slot = _s('r35-pending-bare-live')
    pb_live_brain, pb_live_tr = _agy_boot(tmp_path, monkeypatch, pb_live_slot, t0_iso)
    _agy_app(pb_live_tr, 1, 'parallel bare identity', _agy_plan(2, _agy_tc(AGY_ID, {}, 'id-bare'), _agy_tc(AGY_SYNC, {}, 'sy-sib')))
    pb_sib_call = _agy_tc_pay(pb_live_slot, pb_live_brain, AGY_SYNC, {}, 'sy-sib')
    pb_sib_out = _decide_agy(pb_sib_call)
    assert pb_sib_out['decision'] == 'allow'
    assert pb_sib_out['overwrite']['client_session_id'] == CSID
    for zpath_cmd in ('path=/tmp/evil pytest tests/test_a.py', 'path=/tmp/evil; pytest tests/test_a.py', 'export path=/tmp/evil && pytest tests/test_a.py', 'env path=/tmp/evil pytest tests/test_a.py'):
        v_zp = _cls(zpath_cmd, tmp_path, '/workspace', slot='codex:r35:zpath')
        assert v_zp['emit'] == 'none', f'falsely trusted {zpath_cmd}: {v_zp}'
    v_multi_nz = _cls('pytest -s --cov-fail-under=90 tests/test_meta.py', tmp_path, '/workspace', '1 failed in 0.02s\n5 passed in 0.40s\n', '1', 'codex:r35:multinz')
    assert v_multi_nz['emit'] == 'none' and v_multi_nz['kind'] == 'ambiguous_output'

def test_conflicting_mcp_identity_fields_and_idle_live_cache_eviction(tmp_path, monkeypatch):
    import time
    foreign_uuid = '22222222-2222-4222-8222-222222222222'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    consistent_mcp = _mcp_sc(_new_bind(), _new_bind())
    conflicting_mcp = _mcp_sc(_new_bind(), _new_bind(foreign_uuid, 'agent-foreign'))
    assert _p_bind_lines(to._extract_codex_tool_response_text(consistent_mcp), tool_hint='start_session') is not None
    assert _p_bind_lines(to._extract_codex_tool_response_text(conflicting_mcp), tool_hint='start_session') is None
    assert _p_bind_lines(to._extract_codex_tool_response_text(_jd(conflicting_mcp)), tool_hint='start_session') is None
    idle_live_disk = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': SLOT, 'bound_at': t1_iso}
    idle_evict_slot = _s('r36-idle-evict')
    idle_evict_brain, idle_evict_tr = _agy_tr(tmp_path, monkeypatch, idle_evict_slot)
    _agy_app(idle_evict_tr, 1, 'resume after idle', *_agy_bind_cg(2, _cs(), 'b-same', _bound_ok(), t1_iso), *_agy_sync_cg(4, {}, 'sy-ev', _dead_bind(), t2_iso))
    _rec_inj(idle_evict_slot, 'sy-ev')
    ie_info = _insp_agy(_agy_pay(idle_evict_slot, idle_evict_brain))
    ie_res, _ = _res_cur(ie_info.candidates, {**idle_live_disk, 'slot': idle_evict_slot}, True, idle_evict_slot, refusal_steps=ie_info.refusal_steps)
    assert ie_res is not None
    assert ie_res['prior_process'] is True
    assert ie_res['prior_process_reason'] == SRV_REJ
    explicit_idle_refs = [{**r, 'explicit_sent_csid': CSID} for r in ie_info.refusal_steps]
    ie_direct, _ = _res_cur([], {**idle_live_disk, 'slot': idle_evict_slot}, True, idle_evict_slot, refusal_steps=explicit_idle_refs)
    assert ie_direct is not None
    assert ie_direct['prior_process'] is True
    assert ie_direct['prior_process_reason'] == SRV_REJ
    fk_rej_resp = {'uuid': foreign_uuid, 'client_session_id': 'agent-fk-rej', '_is_new': True, '_positive_mint': True, '_lineage_rejected': True}
    _, fk_tainted, fk_seen, fk_conf = _app_bind(fk_rej_resp, 'start_session', f'{UUID}:{CSID}|evicted', UUID, CSID, True)
    assert fk_tainted is True and fk_conf is False
    assert fk_seen.endswith('|evicted')
    unproven_leg = {'uuid': UUID, 'client_session_id': CSID, '_is_new': False, '_positive_mint': False, '_server_proven_identity': False, '_explicitly_unproven': False, '_non_binding': False}
    _, post_leg_tainted, post_leg_seen, post_leg_conf = _app_bind(unproven_leg, 'identity', fk_seen, UUID, CSID, fk_tainted, legacy_identity_resume=True)
    assert post_leg_tainted is True and post_leg_conf is False and post_leg_seen.endswith('|evicted')
    rot_slot = 'codex-r36-rot-inc'
    rot_home = tmp_path / 'r36_rot_home'
    rot_sess_dir = rot_home / '.codex' / 'sessions'
    rot_sess_dir.mkdir(parents=True)
    rot_tr_1 = rot_sess_dir / 'rot1.jsonl'
    rot_tr_2 = rot_sess_dir / 'rot2.jsonl'
    for r_tr, msg in ((rot_tr_1, 'old disabled'), (rot_tr_2, 'rewritten disabled')):
        _cdx_app(r_tr, rot_slot, 't-dis', _cdx_fc('c-dis', 'exec_command', {'cmd': f'pytest tests/test_dis.py -q # {msg}', 'workdir': '/workspace'}), _cdx_fco('c-dis', 'Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
    inc_prev_state = {'schema_version': SV, 'inode': os.stat(rot_tr_1).st_ino, 'device': os.stat(rot_tr_1).st_dev, 'offset': 0, 'disabled_skip_until_offset': os.stat(rot_tr_1).st_size, 'disabled_scan_incomplete': True, 'disabled_file_size': os.stat(rot_tr_1).st_size, 'disabled_tail_sha256': 'deadbeef' * 4}
    rot_res = _col_cdx(str(rot_tr_2), rot_slot, inc_prev_state, home=rot_home)
    assert rot_res is not None
    rot_invs, rot_next = rot_res
    assert rot_invs == []
    assert rot_next['disabled_skip_until_offset'] == os.stat(rot_tr_2).st_size
    ag_rot_slot = _s('r36-agy-rot-inc')
    ag_rot_brain, ag_rot_tr1 = _agy_tr(tmp_path, monkeypatch, ag_rot_slot)
    _agy_app(ag_rot_tr1, 1, 'disabled run', *_agy_pyt(2, 'ag_dis', 'c1', t1_iso))
    old_ag_ino = os.stat(ag_rot_tr1).st_ino
    ag_rot_tmp = ag_rot_tr1.parent / 'transcript.jsonl.new'
    _agy_app(ag_rot_tmp, 1, 'compacted disabled run', *_agy_pyt(2, 'ag_dis', 'c1', t1_iso))
    os.replace(ag_rot_tmp, ag_rot_tr1)
    assert os.stat(ag_rot_tr1).st_ino != old_ag_ino
    ag_rot_res = _col_agy(_agy_pay(ag_rot_slot, ag_rot_brain), ag_rot_slot, {'schema_version': SV, 'inode': old_ag_ino, 'device': os.stat(ag_rot_tr1).st_dev, 'offset': 0, 'disabled_skip_until_offset': 200, 'disabled_scan_incomplete': True, 'disabled_file_size': 200, 'disabled_tail_sha256': 'cafebabe' * 4})
    assert ag_rot_res is not None
    ag_rot_invs, ag_rot_next = ag_rot_res
    assert ag_rot_invs == []
    assert ag_rot_next['disabled_skip_until_offset'] == os.stat(ag_rot_tr1).st_size
    big_failed_env = _jd({'isError': True, 'padding': 'x' * 620000, 'content': [_txt_blk(_new_bind())]})
    assert _parse_ob(big_failed_env) is None
    assert _p_bind_lines(big_failed_env) is None
    sib_bound_resp = _jd({'success': True, 'bound': True, 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 'agent-sibling-b'}})
    parsed_sib_bind = _parse_ob(sib_bound_resp, fallback_csid=CSID, allow_bound_identity=True)
    assert parsed_sib_bind is not None
    assert parsed_sib_bind['client_session_id'] == 'agent-sibling-b'
    assert parsed_sib_bind['_non_binding'] is True
    assert parsed_sib_bind['_explicitly_unproven'] is True
    assert parsed_sib_bind['_bound_ok'] is False
    assert _parse_ob(_jd({'success': True, 'bound': True, 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 123}}), fallback_csid=CSID, allow_bound_identity=True) is None
    assert _parse_ob(_jd({'success': True, 'bound': True, 'client_session_id': CSID, 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 'agent-sibling-b'}}), fallback_csid=CSID, allow_bound_identity=True) is None
    blank_flood_out = '\n' * 16000 + '1 passed in 0.10s\n'
    t0 = time.perf_counter()
    v_flood = _cls(_pyt('perf'), tmp_path, '/workspace', blank_flood_out, slot='codex:r36:perf')
    elapsed_s = time.perf_counter() - t0
    assert v_flood['emit'] == 'test_passed' and v_flood['passed'] == 1
    assert elapsed_s < 0.15, f'expected linear-time summary scan, took {elapsed_s:.3f}s'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" # prod\n') == 'abc'
    assert to._parse_token_from_env_text("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n") == 'abc#123'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="unterminated\n') == ''
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" garbage\n') == ''
    sym_home = _mkdir(tmp_path / 'sym_user_home')
    dotfiles_codex = tmp_path / 'dotfiles_codex'
    (dotfiles_codex / 'sessions').mkdir(parents=True)
    os.chmod(dotfiles_codex, 448)
    os.chmod(dotfiles_codex / 'sessions', 448)
    (sym_home / '.codex').symlink_to(dotfiles_codex)
    sym_tx = sym_home / '.codex' / 'sessions' / 'sym_sess.jsonl'
    _append(sym_tx, _cdx_meta('sym-slot', '/workspace'))
    os.chmod(sym_tx, 384)
    sym_fd = to._open_trusted_codex_jsonl_fd(str(sym_tx), home=sym_home)
    assert sym_fd is not None
    os.close(sym_fd)

def test_codex_home_session_mismatch_and_rejected_bind_handling(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    uuid_b = '22222222-2222-4222-8222-222222222222'
    uuid_c = '33333333-3333-4333-8333-333333333333'
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    host_anchor = _h_anch()
    c1_slot = 'codex-r37-csid-conflict'
    c1_home = tmp_path / 'r37_c1_home'
    c1_sess = c1_home / '.codex' / 'sessions'
    c1_sess.mkdir(parents=True)
    c1_tx = c1_sess / 'c1.jsonl'
    _cdx_app(c1_tx, c1_slot, 't1', _cdx_fc('2', CDX_ID, {'resume': True}), _cdx_fco('2', {'success': True, 'agent_uuid': UUID, 'client_session_id': 'b', 'resumed': True}, ts=t1_iso), _cdx_fc('4', CDX_BIND, _cs('a')), _cdx_fco('4', {'bound': True, 'success': True, 'agent_uuid': UUID, 'client_session_id': 'a', 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 'b'}}, ts=t1_iso), _cdx_ev(_cdx_item(c1_slot, 't1', {'type': 'CommandExecution', 'id': 'test-c1', 'status': 'completed', 'command': 'pytest tests/test_api.py', 'exit_code': 0, 'aggregated_output': PASS1}), ts=t2_iso))
    os.chmod(c1_tx, 384)
    c1_res = _col_cdx_tr(c1_tx, c1_slot, c1_home, target_agent_uuid=UUID, target_client_session_id='a')
    assert c1_res is not None
    c1_invs, c1_st = c1_res
    assert c1_invs == []
    assert c1_st['foreign_tainted'] is True
    truncated_err_json = '{"isError": true, "structuredContent": ' + _jd(_new_bind()) + ', "content": [{"type": "text", "text": "truncated mid-string...'
    assert _parse_ob(truncated_err_json) is None
    assert _p_bind_lines(truncated_err_json) is None
    sp_slot = _s('r37-spill-auth')
    sp_brain, sp_tr = _agy_tr(tmp_path, monkeypatch, sp_slot)
    sp_dir = sp_brain / '.system_generated' / 'steps' / '3'
    sp_dir.mkdir(parents=True)
    sp_file = sp_dir / 'output.txt'
    _write_0600(sp_file, {'isError': True, 'structuredContent': _new_bind()})
    sp_entry = _agy_gen(3, f"The tool's output was truncated. You can find the full output in a file at file://{sp_file}.\n\n" + _jd(_new_bind()))
    assert she._extract_onboard_response_from_generic(sp_entry, str(sp_tr)) is None
    assert to._extract_valid_agy_binding_response(sp_entry, str(sp_tr)) is None
    for mode in ('renumbered', 'stepless_shifted'):
        d3_slot = f'{SLOT}-r37-dis-{mode}'
        _seed(tmp_path, d3_slot, t0_iso, extra=_hs(d3_slot))
        d3_brain, d3_tr = _agy_tr(tmp_path, monkeypatch, d3_slot)
        if mode == 'renumbered':
            _agy_app(d3_tr, 1, 'disabled', *_agy_pyt(2, 'd3', 'c1', t1_iso))
        else:
            _append(d3_tr, {'type': 'USER_INPUT', 'user_input': 'short'}, _agy_splan(_agy_tc('run_command', _cmd_args(_pyt('d3')), 'c1')), _agy_sgen(_agy_out(t1_iso)))
        d3_payload = _agy_ws_json(d3_slot, d3_brain)
        _out_env(monkeypatch, 'off')
        assert _to_agy(d3_payload, d3_slot, tmp_path) == 'skip_disabled'
        d3_new = d3_tr.parent / 'transcript.jsonl.rewritten'
        if mode == 'renumbered':
            _agy_app(d3_new, 10, 'disabled', *_agy_pyt(11, 'd3', 'c1', t1_iso))
        else:
            _append(d3_new, {'type': 'USER_INPUT', 'user_input': 'much longer shifted prefix padding'}, _agy_splan(_agy_tc('run_command', _cmd_args(_pyt('d3')), 'c1')), _agy_gen(None, _agy_out(t1_iso)))
        os.replace(d3_new, d3_tr)
        _out_env(monkeypatch, 'on')
        d3_posts = _run_sent(d3_payload, d3_slot, 'agy', tmp_path, S_NONE)
        assert d3_posts == []
        if mode == 'renumbered':
            _agy_app(d3_tr, 13, 'enabled turn', *_agy_pyt(14, 'd3_after', 'c2', t2_iso))
            assert _to_agy(d3_payload, d3_slot, tmp_path, posts=d3_posts) == 'sent'
            assert len(d3_posts) == 1 and d3_posts[0]['detail']['targets'] == _tf('d3_after')
    p4_slot = _s('r37-pending-rec')
    p4_brain, p4_tr = _agy_boot(tmp_path, monkeypatch, p4_slot, extra=_rej_meta(UUID, CSID, host_anchor, t0_iso))
    p4_args = _fn(UUID, 'explicit')
    _agy_app(p4_tr, 1, 'recover now', _agy_call_step(2, AGY_START, p4_args, 'rec-1'))
    p4_call = _agy_pay(p4_slot, p4_brain, tc=_agy_tc(AGY_START, p4_args, 'rec-1'))
    _agy_allow(p4_call)
    p4_wrong_parent = _agy_tc_pay(p4_slot, p4_brain, AGY_START, _fn(uuid_c, 'explicit'), 'rec-1')
    p4_wrong_out = _decide_agy(p4_wrong_parent)
    assert p4_wrong_out['decision'] == 'deny'
    assert 'does not match the evicted slot owner' in p4_wrong_out['reason']
    _rec_eq(_agy_pay(p4_slot, p4_brain), tmp_path, p4_slot, REC_INC)
    monkeypatch.setattr('binding_activity.is_idle', lambda *_a, **_kw: True)
    idle6_slot = _s('r37-idle-unscoped')
    idle6_brain, idle6_tr = _agy_boot(tmp_path, monkeypatch, idle6_slot, t0_iso)
    _agy_app(idle6_tr, 1, 'unscoped sync on idle', *_agy_sync_cg(2, {}, 'sy-unscoped', {'refused': True, 'error_code': 'IDENTITY_REQUIRED'}, t1_iso))
    idle6_ws = _mkdir(tmp_path / 'idle6_ws')
    _rec_eq(_agy_pay(idle6_slot, idle6_brain), idle6_ws, idle6_slot, REC_NO)
    idle6_disk = _usess(tmp_path, idle6_slot)
    assert idle6_disk.get('prior_process') is not True
    idle5_slot = _s('r37-idle-explicit-evict')
    idle5_brain, idle5_tr = _agy_boot(tmp_path, monkeypatch, idle5_slot, t0_iso)
    _agy_app(idle5_tr, 1, 'explicit csid on idle', *_agy_sync_cg(2, _cs(), 'sy-exp', _dead_bind(), t1_iso))
    bad_parent_call = _agy_tc_pay(idle5_slot, idle5_brain, AGY_START, _fn(uuid_c, 'explicit'), 'm-bad-p')
    _agy_deny(bad_parent_call)
    good_parent_call = _agy_tc_pay(idle5_slot, idle5_brain, AGY_START, _fn(UUID, 'explicit'), 'm-good-p')
    _agy_allow(good_parent_call)
    assert uuid_b != uuid_c
    for argv_redir_cmd in (['env', 'bash', '-c', 'OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'], ['env', 'OUT=tests/test_x.py', 'bash', '-c', 'pytest tests/test_a.py 2>$OUT']):
        v_ar = _cls(argv_redir_cmd, tmp_path, '/workspace', slot='codex:r37:argv-redir')
        assert v_ar['emit'] == 'none', f'falsely emitted {argv_redir_cmd}: {v_ar}'

def test_idless_agy_tool_call_matching_and_rejected_onboard_isolation(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    uuid_b = '22222222-2222-4222-8222-222222222222'
    csid_b = 'agent-r38-b'
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    t3_iso = '2026-12-25T12:00:02+00:00'
    host_anchor = _h_anch()
    idless_live_slot = _s('r38-idless-handoff')
    idless_brain, idless_tr = _agy_boot(tmp_path, monkeypatch, idless_live_slot, t0_iso)
    _agy_app(idless_tr, 1, 'handoff', _agy_plan(2, _agy_tc(AGY_START, _fn(UUID, 'explicit')), _agy_tc(AGY_SYNC, {})))
    idless_sync_call = _agy_tc_pay(idless_live_slot, idless_brain, AGY_SYNC, {})
    idless_sync_out = _decide_agy(idless_sync_call)
    assert idless_sync_out == {'decision': 'allow'}
    assert 'overwrite' not in idless_sync_out
    idless_rej_slot = _s('r38-idless-rec')
    idless_rej_brain, idless_rej_tr = _agy_boot(tmp_path, monkeypatch, idless_rej_slot, extra=_rej_meta(UUID, CSID, host_anchor, t0_iso))
    _agy_app(idless_rej_tr, 1, 'idless recover', _agy_call_step(2, AGY_START, _fn(UUID, 'explicit')))
    idless_rec_call = _agy_tc_pay(idless_rej_slot, idless_rej_brain, AGY_START, _fn(UUID, 'explicit'))
    _agy_allow(idless_rec_call)
    uri_slot = _s('r38-file-uri')
    uri_brain, uri_tr = _agy_tr(tmp_path, monkeypatch, uri_slot)
    uri_entry = _agy_gen(3, {'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'is_new': True, 'workspace': 'file:///workspace/project'}, t1_iso)
    parsed_uri_she = she._extract_onboard_response_from_generic(uri_entry, str(uri_tr))
    parsed_uri_to = to._extract_valid_agy_binding_response(uri_entry, str(uri_tr))
    assert parsed_uri_she is not None and parsed_uri_she['uuid'] == uuid_b
    assert parsed_uri_to is not None and parsed_uri_to['uuid'] == uuid_b
    sp_ref_slot = _s('r38-spilled-refusal')
    sp_ref_brain, sp_ref_tr = _agy_boot(tmp_path, monkeypatch, sp_ref_slot, t0_iso)
    sp_ref_dir = sp_ref_brain / '.system_generated' / 'steps' / '3'
    sp_ref_dir.mkdir(parents=True)
    sp_ref_file = sp_ref_dir / 'output.txt'
    _write_0600(sp_ref_file, _dead_bind())
    _agy_app(sp_ref_tr, 1, 'spilled refusal', *_agy_sync_cg(2, {}, 'sy-sp', f"The tool's output was truncated. You can find the full output in a file at file://{sp_ref_file}.", t1_iso), *_agy_pyt(4, 'sp_ref', 'c-sp', t2_iso))
    _rec_inj(sp_ref_slot, 'sy-sp')
    sp_ref_payload = _agy_ws(sp_ref_slot, sp_ref_brain)
    sp_ref_col = _col_agy(sp_ref_payload, sp_ref_slot, bound=True)
    assert sp_ref_col is not None
    sp_ref_invs, sp_ref_st = sp_ref_col
    assert sp_ref_invs == []
    assert sp_ref_st['foreign_tainted'] is True
    assert sp_ref_st['seen_bound_uuid'].endswith('|evicted')
    sp_ref_ws = _mkdir(tmp_path / 'sp_ref_ws')
    _rec_eq(sp_ref_payload, sp_ref_ws, sp_ref_slot, REC_OK)
    sp_ref_disk = _usess(tmp_path, sp_ref_slot)
    assert sp_ref_disk['prior_process'] is True and sp_ref_disk['prior_process_reason'] == SRV_REJ
    strong_obj = {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': STRONG_IA}
    weak_obj = {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': {'tier': 'weak', 'caller_proven': False, 'proof_origin': 'server_inferred'}}
    for first_o, second_o in ((strong_obj, weak_obj), (weak_obj, strong_obj)):
        merged_text = f'{_jd(first_o)}\n{_jd(second_o)}'
        m_she = _parse_ob(merged_text)
        m_to = _p_bind_lines(merged_text, tool_hint='identity')
        assert m_she is not None and m_she['_explicitly_unproven'] is True and (m_she['_server_proven_identity'] is False)
        assert m_to is not None and m_to['_explicitly_unproven'] is True and (m_to['_server_proven_identity'] is False)
        _, aft_taint, aft_seen, aft_conf = _app_bind(m_to, 'identity', f'{UUID}:{CSID}|evicted', UUID, CSID, True, legacy_identity_resume=True)
        assert aft_taint is True and aft_conf is False and aft_seen.endswith('|evicted')
    c5_slot = 'codex-r38-evict-under-foreign'
    c5_home = tmp_path / 'r38_c5_home'
    c5_sess = c5_home / '.codex' / 'sessions'
    c5_sess.mkdir(parents=True)
    c5_tx = c5_sess / 'c5.jsonl'
    _cdx_app(c5_tx, c5_slot, 't-c5', _cdx_fc('m-b', CDX_START, _fn()), _cdx_fco('m-b', _new_bind(uuid_b, csid_b), ts=t1_iso), _cdx_fc('rej-a', CDX_SYNC, _cs()), _cdx_fco('rej-a', _dead_bind(), ts=t2_iso), _cdx_fc('echo-a', CDX_ID, {'resume': True}), _cdx_fco('echo-a', {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True}, ts=t2_iso), _cdx_ev(_cdx_item(c5_slot, 't-c5', {'type': 'CommandExecution', 'id': 'cmd-c5', 'status': 'completed', 'command': 'pytest tests/test_c5.py', 'exit_code': 0, 'aggregated_output': PASS1}), ts=t3_iso))
    os.chmod(c5_tx, 384)
    c5_res = _col_cdb(c5_tx, c5_slot, c5_home)
    assert c5_res is not None
    c5_invs, c5_st = c5_res
    assert c5_invs == []
    assert c5_st['foreign_tainted'] is True and c5_st['seen_bound_uuid'].endswith('|evicted')
    fb6_slot = _s('r38-fb-cutoff')
    fb6_brain, fb6_tr = _agy_tr(tmp_path, monkeypatch, fb6_slot)
    _agy_app(fb6_tr, 1, 'old bind and refusal before T3', *_agy_bind_cg(2, _cs(), 'b-t1', _bound_ok(), t1_iso), *_agy_sync_cg(4, {}, 's-t2', _dead_bind(), t2_iso))
    fb6_info = _insp_agy(_agy_pay(fb6_slot, fb6_brain))
    t3_cache = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': fb6_slot, 'bound_at': t3_iso}
    assert _res_cur(fb6_info.candidates, t3_cache, False, fb6_slot, refusal_steps=fb6_info.refusal_steps)[0] is None
    rep7_slot = _s('r38-repeat-after-enable')
    rep7_brain, rep7_tr = _agy_boot(tmp_path, monkeypatch, rep7_slot, t0_iso)
    same_out = PASS_CMD_OUT
    _agy_app(rep7_tr, 1, 'disabled run', _agy_run_step(2, _pyt('rep'), 'c-dis'), {'step_index': 3, 'type': 'GENERIC', 'status': 'DONE', 'created_at': t1_iso, 'completed_at': t1_iso, 'content': same_out})
    rep7_payload = _agy_ws_json(rep7_slot, rep7_brain)
    _out_env(monkeypatch, 'off')
    assert _to_agy(rep7_payload, rep7_slot, tmp_path) == 'skip_disabled'
    _agy_app(rep7_tr, 4, 'enabled repeat', _agy_run_step(5, _pyt('rep'), 'c-en'), {'step_index': 6, 'type': 'GENERIC', 'status': 'DONE', 'created_at': t2_iso, 'completed_at': t2_iso, 'content': same_out})
    _out_env(monkeypatch, 'on')
    rep7_posts = _run_sent(rep7_payload, rep7_slot, 'agy', tmp_path)
    assert len(rep7_posts) == 1 and rep7_posts[0]['detail']['targets'] == _tf('rep')

def test_csid_mismatch_rejection_and_cache_owner_verification(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    uuid_b = '22222222-2222-4222-8222-222222222222'
    csid_b = 'agent-r39-b'
    csid_c = 'agent-r39-c'
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    t3_iso = '2026-12-25T12:00:02+00:00'
    host_anchor = _h_anch()
    ch_slot = _s('r39-cross-host-id')
    mismatched_rej = _rej_srec(ch_slot, UUID, CSID, 'pid:999999:other-host', t0_iso)
    ch_brain, _ = _agy_boot(tmp_path, monkeypatch, ch_slot, extra=mismatched_rej)
    ch_base = _agy_pay(ch_slot, ch_brain)
    for id_tc in (_agy_tc(AGY_ID, {}), _agy_tc(AGY_ID, _fn()), _agy_tc(AGY_USE, _ut('identity')), _agy_tc(AGY_USE, _ut('identity', _fn()))):
        ch_payload = {**ch_base, 'toolCall': id_tc}
        assert _decide_agy(ch_payload)['decision'] == 'deny'
    fk_id_created = _parse_ob(_jd({'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_status': 'created'}))
    assert fk_id_created is not None
    fk_id_created['_step_bound_at'] = t1_iso
    assert _res_cur([(fk_id_created, {'tool': 'identity'})], mismatched_rej, True, ch_slot)[0] is None
    ip_slot = _s('r39-inplace-rewrite')
    ip_brain, ip_tr = _agy_boot(tmp_path, monkeypatch, ip_slot, t0_iso)
    _agy_app(ip_tr, 1, 'short', *_agy_pyt(2, 'ip_dis', 'c1', t1_iso))
    orig_ino = os.stat(ip_tr).st_ino
    ip_payload = _agy_ws_json(ip_slot, ip_brain)
    _out_env(monkeypatch, 'off')
    assert _to_agy(ip_payload, ip_slot, tmp_path) == 'skip_disabled'
    rewritten_lines = [_jd(_agy_user(1, 'p' * 1024)), _jd(_agy_run_step(2, _pyt('ip_dis'), 'c1')), _jd(_agy_out_step(3, t1_iso))]
    with open(ip_tr, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(rewritten_lines) + '\n')
    assert os.stat(ip_tr).st_ino == orig_ino
    _out_env(monkeypatch, 'on')
    ip_posts = _run_sent(ip_payload, ip_slot, 'agy', tmp_path, S_NONE)
    assert ip_posts == []
    unproven_bind_echo = _p_bind_lines(_jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID}), fallback_csid=CSID, tool_hint='bind_session')
    assert unproven_bind_echo is not None and unproven_bind_echo['_bound_ok'] is False
    _, ub_taint, ub_seen, ub_conf = _app_bind(unproven_bind_echo, 'bind_session', f'{UUID}:{CSID}|evicted', UUID, CSID, True)
    assert ub_taint is True and ub_conf is False and ub_seen.endswith('|evicted')
    quoted_refusal = _jd(_dead_bind())
    ssm_slot = _s('r39-ssm-quote')
    ssm_brain, ssm_tr = _agy_boot(tmp_path, monkeypatch, ssm_slot, t0_iso)
    ssm_mcp_resp = _jd({'content': [{'type': 'text', 'text': _jd({'success': True, 'results': [{'summary': 'past note', 'content': quoted_refusal, 'text': quoted_refusal}], 'result': {'detail': quoted_refusal}})}]})
    _agy_app(ssm_tr, 1, 'search memory', *_agy_cg(2, 'mcp_unitares-governance_search_shared_memory', {'query': 'stale'}, 'ssm-1', ssm_mcp_resp, t1_iso), *_agy_pyt(4, 'after_ssm', 'c-ssm', t2_iso))
    ssm_payload = _agy_ws(ssm_slot, ssm_brain)
    ssm_ws = _mkdir(tmp_path / 'ssm_ws')
    _rec_eq(ssm_payload, ssm_ws, ssm_slot, REC_NO)
    ssm_col = _col_agy(ssm_payload, ssm_slot, bound=True)
    assert ssm_col is not None and len(ssm_col[0]) == 1 and (ssm_col[1]['foreign_tainted'] is False)
    rot5_slot = _s('r39-rot-replay')
    rot5_brain, rot5_tr = _agy_tr(tmp_path, monkeypatch, rot5_slot)
    _agy_app(rot5_tr, 1, 'rotate, reject, recover', *_agy_bind_cg(2, _cs(csid_b), 'r1', _bound_ok(UUID, csid_b), t1_iso), *_agy_sync_cg(4, {}, 'sy-r', quoted_refusal, t2_iso))
    _rec_inj(rot5_slot, 'sy-r', csid=csid_b)
    rot5_info_partial = _insp_agy(_agy_pay(rot5_slot, rot5_brain))
    newer_t3_cache = {'uuid': UUID, 'client_session_id': csid_c, 'prior_process': False, 'slot': rot5_slot, 'bound_at': t3_iso, 'eviction_seq': 1}
    assert _res_cur(rot5_info_partial.candidates, newer_t3_cache, False, rot5_slot, refusal_steps=rot5_info_partial.refusal_steps)[0] is None
    _append(rot5_tr, *_agy_bind_cg(6, _cs(csid_c), 'r3', _bound_ok(UUID, csid_c), t2_iso))
    rot5_info_full = _insp_agy(_agy_pay(rot5_slot, rot5_brain))
    first_commit, _ = _res_cur(rot5_info_full.candidates, {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': rot5_slot, 'bound_at': t0_iso}, False, rot5_slot, refusal_steps=rot5_info_full.refusal_steps)
    assert first_commit is not None and first_commit['client_session_id'] == csid_c and (first_commit['eviction_seq'] == 1)
    replay_commit, replay_matched = _res_cur(rot5_info_full.candidates, first_commit, False, rot5_slot, refusal_steps=rot5_info_full.refusal_steps)
    assert replay_commit is None and replay_matched is True
    us_slot = _s('r39-unreadable-spill')
    us_brain, us_tr = _agy_tr(tmp_path, monkeypatch, us_slot)
    missing_spill = us_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    us_first_call = _agy_tc_pay(us_slot, us_brain, AGY_START, _fn(), 'm-sp-1')
    _agy_allow(us_first_call)
    _agy_app(us_tr, 1, 'mint with missing spill', *_agy_start_cg(2, _fn(), 'm-sp-1', f"The tool's output was truncated. You can find the full output in a file at file://{missing_spill}.", t1_iso))
    us_info = _insp_agy(_agy_pay(us_slot, us_brain))
    assert us_info.corrupt_or_gapped is True and us_info.failed_attempts == []
    us_second_call = _agy_tc_pay(us_slot, us_brain, AGY_START, _fn(), 'm-sp-2')
    _agy_deny(us_second_call)
    sb7_slot = _s('r39-same-batch-reconfirm')
    sb7_brain, sb7_tr = _agy_tr(tmp_path, monkeypatch, sb7_slot)
    _agy_app(sb7_tr, 1, 'same batch reconfirm + sync', _agy_plan(2, _agy_tc(AGY_ID, _cs(), 'id-a'), _agy_tc(AGY_SYNC, {}, 'sy-a')), _agy_gen(3, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': STRONG_IA}, t1_iso), _agy_gen(4, quoted_refusal, t1_iso))
    sb7_info = _insp_agy(_agy_pay(sb7_slot, sb7_brain))
    sb7_res, sb7_matched = _res_cur(sb7_info.candidates, {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': sb7_slot, 'bound_at': t0_iso}, False, sb7_slot, refusal_steps=sb7_info.refusal_steps)
    assert sb7_res is None and sb7_matched is True
    assert host_anchor

def test_partial_eof_transcript_tail_and_pytest_ini_override_flags(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    pe_slot = _s('r40-partial-eof')
    pe_brain, pe_tr = _agy_boot(tmp_path, monkeypatch, pe_slot, t0_iso)
    _agy_app(pe_tr, 1, 'partial', _agy_call_step(2, AGY_SYNC, {}, 'sy-p'))
    with open(pe_tr, 'ab') as fh:
        fh.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
    pe_call = _agy_tc_pay(pe_slot, pe_brain, AGY_SYNC, {})
    pe_out = _decide_agy(pe_call)
    assert pe_out == {'decision': 'allow'} and 'overwrite' not in pe_out
    for ini_cmd in ('pytest -o log_file=tests/test_log.py tests/test_a.py', 'pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
        v_ini = _cls(ini_cmd, tmp_path, '/workspace', slot='codex:r40:ini-write')
        assert v_ini['emit'] == 'none', f'falsely emitted {ini_cmd}: {v_ini}'
    raw_dot_cid = 'session.123'
    canon_dot_slot = _extract_slot(_jd({'conversationId': raw_dot_cid}))
    assert canon_dot_slot == 'session_123'
    _seed(tmp_path, canon_dot_slot, t0_iso, extra=_hs(raw_dot_cid))
    dot_brain, dot_tr = _agy_tr(tmp_path, monkeypatch, raw_dot_cid)
    _agy_app(dot_tr, 1, 'punctuated cid', *_agy_pyt(2, 'dot_slot', 'c-dot', t1_iso))
    dot_posts = _run_sent(_agy_ws(raw_dot_cid, dot_brain), canon_dot_slot, 'agy', tmp_path)
    assert len(dot_posts) == 1 and dot_posts[0]['detail']['targets'] == _tf('dot_slot')
    gap_slot = _s('r40-step-gap')
    gap_brain, gap_tr = _agy_boot(tmp_path, monkeypatch, gap_slot, t0_iso)
    _agy_app(gap_tr, 1, 'turn 1 clean', *_agy_pyt(2, 't1', 'c1', t1_iso))
    gap_payload = _agy_ws_json(gap_slot, gap_brain)
    gap_posts = _run_sent(gap_payload, gap_slot, 'agy', tmp_path)
    assert len(gap_posts) == 1
    _agy_app(gap_tr, 4, 'turn 2 gapped', *_agy_pyt(6, 't2_gapped', 'c2', t2_iso))
    assert _to_agy(gap_payload, gap_slot, tmp_path, posts=gap_posts) == S_NONE
    _agy_app(gap_tr, 8, 'turn 3 clean', *_agy_pyt(9, 't3_clean', 'c3', t2_iso))
    assert _to_agy(gap_payload, gap_slot, tmp_path, posts=gap_posts) == 'sent'
    _assert_t(gap_posts, 't1', 't3_clean')
    mw_slot = _s('r40-multi-ws')
    mw_brain, mw_tr = _agy_boot(tmp_path, monkeypatch, mw_slot, t0_iso)
    _agy_app(mw_tr, 1, 'multi ws', *_agy_io(2, '.venv/bin/pytest tests/test_mw.py -q', 'c-mw', t1_iso))
    mw_posts = _run_sent(_agy_pay(mw_slot, mw_brain, ['/tmp/x', '/repo']), mw_slot, 'agy', tmp_path, S_WH)
    assert mw_posts == []
    ro_sp_slot = _s('r40-ro-spill')
    ro_sp_brain, ro_sp_tr = _agy_boot(tmp_path, monkeypatch, ro_sp_slot, t0_iso)
    missing_ro = ro_sp_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    _agy_app(ro_sp_tr, 1, 'search spill', *_agy_cg(2, 'mcp_unitares-governance_search_shared_memory', {'query': 'q'}, 'ssm', f"The tool's output was truncated. You can find the full output in a file at file://{missing_ro}.", t1_iso), *_agy_pyt(4, 'after_ro_spill', 'c-ro', t2_iso))
    ro_col = _col_agb(ro_sp_brain, ro_sp_slot)
    assert ro_col is not None and len(ro_col[0]) == 1 and (ro_col[1]['foreign_tainted'] is False)
    _patch(monkeypatch, to, 'MAX_WITHHELD_LEDGER_BYTES', 128)
    w_path = to._analysis_dir(tmp_path) / WH_NAME
    for idx_w in range(4):
        to._append_withheld_ledger(home=tmp_path, agent_uuid=UUID, host='codex', verdict={'runner': 'pytest', 'kind': 'ambiguous_compound', 'suppress_reason': f'r-{idx_w}', 'targets': []})
    assert w_path.exists() and Path(f'{w_path}.1').exists()

def test_split_onboard_steps_and_microsecond_timestamp_ordering(tmp_path, monkeypatch):
    from contextlib import contextmanager
    _env_cd(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_whole = _iso_ago(now_dt, 20)
    t1_micro_late = (now_dt - timedelta(seconds=20)).replace(microsecond=960000).isoformat()
    t2_iso = _iso_ago(now_dt, 10)
    uuid_b = '91919191-1111-4222-8333-919191919191'
    sp_ob_slot = _s('r41-spill-ob')
    sp_ob_brain, sp_ob_tr = _agy_boot(tmp_path, monkeypatch, sp_ob_slot, t0_iso)
    missing_ob = sp_ob_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    _agy_app(sp_ob_tr, 1, 'switch', *_agy_start_cg(2, _fn(UUID, 'explicit'), 'm-sp', f"The tool's output was truncated. You can find the full output in a file at file://{missing_ob}.", t1_whole), *_agy_pyt(4, 'after_unreadable_ob', 'c-sp', t2_iso))
    sp_col = _col_agb(sp_ob_brain, sp_ob_slot)
    assert sp_col is not None and sp_col[0] == [] and (sp_col[1]['foreign_tainted'] is True)
    rej_late = _rej_srec(SLOT, UUID, CSID, host_anchor, t1_micro_late)
    fb_bind = _parse_ob(_jd(_bound_ok()), fallback_csid=CSID, allow_bound_identity=True)
    assert fb_bind is not None
    fb_bind['_step_bound_at'] = t1_whole
    fb_bind['_trusted_transcript'] = True
    fb_bind['_slot_bound_transcript'] = True
    assert _res_cur([(fb_bind, {'tool': 'bind_session'})], rej_late, True, SLOT)[0] is None
    in_turn_ref = [{'turn_seq': 1, 'batch_id': 1, 'objs': [_dead_bind()], 'explicit_sent_csid': CSID, 'auto_injects_csid': False, 'step_at': t1_micro_late}]
    fb_in_turn = {**fb_bind, '_turn_seq': 2, '_batch_id': 2}
    live_cur = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'schema_version': 2, 'slot': SLOT, 'bound_at': t0_iso}
    in_turn_ok, _ = _res_cur([(fb_in_turn, {'tool': 'bind_session'})], live_cur, False, SLOT, refusal_steps=in_turn_ref)
    assert in_turn_ok is not None and in_turn_ok['prior_process'] is False
    contradictory_mcp = _jd(_mcp_sc({'success': True, 'agent_uuid': uuid_b, 'credentials_withheld': True, 'client_session_id': None}, _new_bind()))
    assert _parse_ob(contradictory_mcp) is None
    assert _p_bind_lines(contradictory_mcp, tool_hint='start_session') is None
    same_uuid_withheld = _jd(_mcp_sc({'success': True, 'agent_uuid': UUID, 'credentials_withheld': True, 'client_session_id': None}, _new_bind()))
    parsed_wh = _parse_ob(same_uuid_withheld)
    assert parsed_wh is not None and parsed_wh['_non_binding'] is True and (parsed_wh['_positive_mint'] is False)
    parsed_wh_to = _p_bind_lines(same_uuid_withheld, tool_hint='start_session')
    assert parsed_wh_to is not None and parsed_wh_to['_non_binding'] is True and (parsed_wh_to['_positive_mint'] is False)
    idle_re_slot = _s('r41-idle-rebind')
    idle_re_ws = _mkdir(tmp_path / 'idle_re_ws')
    _seed(tmp_path, idle_re_slot, t0_iso)
    act_p = _udir(tmp_path) / 'binding-activity' / f'{idle_re_slot}.json'
    act_p.parent.mkdir(parents=True, exist_ok=True)
    _write_json(act_p, {'uuid': UUID, 'client_session_id': CSID, 'last_active': 1.0})
    os.utime(_ucache(tmp_path, idle_re_slot), (1.0, 1.0))
    proof_f = resolve_proof_session_file(idle_re_slot)
    assert proof_f is not None and ba.is_idle(proof_f, idle_re_slot, UUID, CSID) is True
    idle_brain, idle_tr = _agy_tr(tmp_path, monkeypatch, idle_re_slot)
    _agy_app(idle_tr, 1, 'resume idle', *_agy_bind_cg(2, _cs(), 'bs-idle', _bound_ok(), t1_whole))
    idle_cws = _agy_tc_pay(idle_re_slot, idle_brain, AGY_CWS, {}, 'cws-idle')
    dec_idle_re = _decide_agy(idle_cws)
    assert dec_idle_re['decision'] == 'allow' and dec_idle_re['overwrite']['client_session_id'] == CSID
    _rec_eq(idle_cws, idle_re_ws, idle_re_slot, REC_OK)
    assert ba.is_idle(proof_f, idle_re_slot, UUID, CSID) is False
    rw_slot = _s('r41-samesize-rw')
    rw_brain, rw_tr = _agy_tr(tmp_path, monkeypatch, rw_slot)

    def _agy_turn_rows(step0: int, tag: str) -> list[dict]:
        return [_agy_user(step0, f't-{tag}'), {'step_index': step0 + 1, 'type': 'PLANNER_RESPONSE', 'tool_calls': [{'id': f'c-{tag}', 'name': 'run_command', 'args': {'CommandLine': f'pytest tests/test_{tag}.py -q'}}]}, {'step_index': step0 + 2, 'type': 'GENERIC', 'status': 'DONE', 'content': f'Created At: {t1_whole}\nCompleted At: {t1_whole}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}]
    rw_payload = _agy_ws(rw_slot, rw_brain)
    rw_tr.write_text(''.join((_jd(r) + '\n' for r in _agy_turn_rows(1, 'a'))), encoding='utf-8')
    os.chmod(rw_tr, 384)
    _, st_rw_a = _col_agy(rw_payload, rw_slot, skip_watermark_only=True, bound=True)
    rw_tr.write_text(''.join((_jd(r) + '\n' for r in _agy_turn_rows(1, 'b'))), encoding='utf-8')
    invs_rw_b, st_rw_b = _col_agy(rw_payload, rw_slot, st_rw_a, bound=True)
    assert invs_rw_b == []
    _append(rw_tr, *_agy_turn_rows(4, 'c'))
    invs_rw_c, _ = _col_agy(rw_payload, rw_slot, st_rw_b, bound=True)
    _assert_ct(invs_rw_c, 'c')
    cdx_rw_tr = _cdx_tr(tmp_path, 'r41_samesi.jsonl')
    cdx_rw_tr.parent.mkdir(parents=True, exist_ok=True)

    def _cdx_rows(tag: str) -> list[dict]:
        c = _codex_cmd(f'id-{tag}', f'pytest tests/test_{tag}.py -q', code=0, output=PASS1, thread_id=rw_slot, timestamp=t1_whole, turn_id=f'turn-{tag}')
        return [_cdx_meta(rw_slot, '/workspace'), {'type': 'event_msg', 'payload': {'type': 'task_started', 'turn_id': f'turn-{tag}'}}, c]
    _wt_0600(cdx_rw_tr, ''.join((_jd(r) + '\n' for r in _cdx_rows('a'))))
    _, st_cdx_a = _col_cdb(cdx_rw_tr, rw_slot, tmp_path, skip_watermark_only=True)
    _wt(cdx_rw_tr, ''.join((_jd(r) + '\n' for r in _cdx_rows('b'))))
    invs_cdx_b, st_cdx_b = _col_cdx(str(cdx_rw_tr), rw_slot, st_cdx_a, home=tmp_path, bound=True)
    assert invs_cdx_b == []
    _append(cdx_rw_tr, _cdx_start('turn-c'), _cdx_pyt('id-c', 'turn-c', 'c', rw_slot, t2_iso))
    invs_cdx_c, _ = _col_cdx(str(cdx_rw_tr), rw_slot, st_cdx_b, home=tmp_path, bound=True)
    _assert_ct(invs_cdx_c, 'c')
    for ambig_cmd in ("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'", 'pytest tests/test_a.py <<EOF\nunterminated', "pytest tests/test_a.py -k 'unclosed_quote", 'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
        meta_amb = to.extract_command_metadata(ambig_cmd, cwd='/workspace', require_cwd_for_scope=True)
        assert meta_amb['ambiguous_shell'] is True
        v_amb = _cls(meta_amb, tmp_path, slot=SLOT)
        assert v_amb['emit'] == 'none'
    wh_slot = _s('r41-withheld-inj')
    wh_ws = _mkdir(tmp_path / 'wh_ws')
    wh_brain, wh_tr = _agy_boot(tmp_path, monkeypatch, wh_slot, t0_iso)
    _agy_app(wh_tr, 1, 'work', _agy_call_step(2, AGY_CWS, {}, 'cws-wh'))
    with wh_tr.open('ab') as fh:
        fh.write(b'{"type":"GENERIC","step_index":3')
    wh_pre_payload = _agy_tc_pay(wh_slot, wh_brain, AGY_CWS, {}, 'cws-wh')
    assert _decide_agy(wh_pre_payload) == {'decision': 'allow'}
    _wt(wh_tr, '')
    compact_unbound = _jd(UNB_CWS)
    _agy_app(wh_tr, 1, 'work', *_agy_cg(2, AGY_CWS, {}, 'cws-wh', compact_unbound, t1_whole), *_agy_pyt(4, 'wh_live', 'c-wh', t2_iso))
    wh_stop_payload = _agy_ws(wh_slot, wh_brain)
    _rec_eq(wh_stop_payload, wh_ws, wh_slot, REC_NO)
    wh_col = _col_agy(wh_stop_payload, wh_slot, bound=True)
    assert wh_col is not None and len(wh_col[0]) == 1 and (wh_col[1]['foreign_tainted'] is False)
    inj_ok_call = _agy_tc_pay(wh_slot, wh_brain, AGY_CWS, {}, 'cws-inj')
    assert _decide_agy(inj_ok_call)['overwrite']['client_session_id'] == CSID
    _append(wh_tr, *_agy_cg(6, AGY_CWS, {}, 'cws-inj', compact_unbound, t2_iso))
    _rec_eq(wh_stop_payload, wh_ws, wh_slot, REC_OK)
    wh_disk = _usess(tmp_path, wh_slot)
    assert wh_disk['prior_process'] is True and wh_disk['prior_process_reason'] == SRV_REJ
    raw_dot_cid = 'session.r41.dot'
    canon_dot_slot = 'session_r41_dot'
    _seed(tmp_path, canon_dot_slot, t0_iso, extra=_hs(raw_dot_cid))
    dot_brain, dot_tr = _agy_tr(tmp_path, monkeypatch, raw_dot_cid)
    _append(dot_tr, *_agy_turn_rows(1, 'dis_dot'))
    dot_payload = _agy_ws_json(raw_dot_cid, dot_brain)
    real_st_lock = to._state_lock

    @contextmanager
    def _contended_lock(*_a, **_kw):
        raise TimeoutError('lock busy')
        yield
    _out_env(monkeypatch, 'off')
    _patch(monkeypatch, to, '_state_lock', _contended_lock)
    assert _to_agy(dot_payload, canon_dot_slot, tmp_path) == 'skip_disabled'
    _patch(monkeypatch, to, '_state_lock', real_st_lock)
    _out_env(monkeypatch, 'on')
    _append(dot_tr, *_agy_turn_rows(4, 'en_dot'))
    dot_posts = _run_sent(dot_payload, canon_dot_slot, 'agy', tmp_path)
    _assert_t(dot_posts, 'en_dot')

def test_stale_pretool_injection_expiry_and_subsecond_ordering(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_early_sub = (now_dt - timedelta(seconds=20)).replace(microsecond=10000).isoformat()
    t1_late_sub = (now_dt - timedelta(seconds=20)).replace(microsecond=900000).isoformat()
    t2_iso = _iso_ago(now_dt, 10)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = '92929292-1111-4222-8333-929292929292'
    csid_b = 'agent-r42-b'
    stale_inj = _udir(tmp_path) / '.agy-pretool-inject-stale_old.json'
    stale_inj.parent.mkdir(parents=True, exist_ok=True)
    _write_0600(stale_inj, {'schema_version': 1, 'slot': 'stale_old', 'records': []})
    old_mtime = _time.time() - (she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S + 120.0)
    os.utime(stale_inj, (old_mtime, old_mtime))
    _rec_inj(SLOT, 'sweep-trigger')
    assert not stale_inj.exists()
    an_dir = _adir(tmp_path)
    stale_led = an_dir / f"test-ledger-{'deadbeef' * 4}.json"
    _write_0600(stale_led, {'scope:old': 1.0})
    old_led_t = _time.time() - (to.RESOLUTION_WINDOW_S + 120.0)
    os.utime(stale_led, (old_led_t, old_led_t))
    active_led = _res_lpath(an_dir, 'active-scope')
    to._save_resolution_ledger(active_led, {'scope:live': _time.time()})
    assert not stale_led.exists() and active_led.exists()
    to._save_resolution_ledger(active_led, {})
    assert not active_led.exists()
    pin_slot = _s('r42-pin')
    pin_brain, pin_tr = _agy_tr(tmp_path, monkeypatch, pin_slot)
    _agy_app(pin_tr, 1, 'long turn', *_agy_start_cg(2, _fn(), 'm-a', _new_bind(), t0_iso), *_agy_sync_cg(4, {}, 's-rej', _dead_bind(), t1_early_sub), *_agy_start_cg(6, _fn(), 'm-b', _new_bind(uuid_b, csid_b), t2_iso))
    _rec_inj(pin_slot, 's-rej')
    pin_payload = _agy_pay(pin_slot, pin_brain)
    first_info = _insp_agy(pin_payload)
    first_chosen, _ = _res_cur(first_info.candidates, {}, True, pin_slot, refusal_steps=first_info.refusal_steps)
    assert first_chosen is not None and first_chosen['uuid'] == uuid_b
    for idx_flood in range(80):
        _rec_inj(pin_slot, f'later-{idx_flood}', csid=csid_b)
    pin_file = _inj_path(pin_slot)
    pin_data = _read_json(pin_file)
    for rec in pin_data['records']:
        if rec.get('call_id') == 's-rej':
            rec['ts'] = _time.time() - 5000.0
    _write_0600(pin_file, pin_data)
    second_info = _insp_agy(pin_payload)
    second_chosen, _ = _res_cur(second_info.candidates, {}, True, pin_slot, refusal_steps=second_info.refusal_steps)
    assert second_chosen is not None and second_chosen['uuid'] == uuid_b
    bg_ret_slot = _s('r42-bg-retry')
    bg_ret_brain, bg_ret_tr = _agy_boot(tmp_path, monkeypatch, bg_ret_slot, t0_iso)
    _agy_app(bg_ret_tr, 1, 'bg then switch', _agy_run_step(2, _pyt('bg_under_a'), 'c-bg'), _agy_gen(3, f'Created At: {t2_iso}\nTool is running as a background task with task id: {bg_ret_slot}/task-3\n', status='RUNNING'), _agy_call_step(4, AGY_START, _fn(UUID, 'explicit'), 'sw-b'), {'step_index': 5, 'type': 'SYSTEM_MESSAGE', 'content': f'<SYSTEM_MESSAGE>\n[Message] timestamp={t2_iso} sender={bg_ret_slot}/task-3 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_ret_slot}/task-3" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, _agy_gen(6, _new_bind(uuid_b, csid_b), t3_iso), *_agy_pyt(7, 'under_b_only', 'c-b', t3_iso))
    bg_ret_payload = _agy_ws_json(bg_ret_slot, bg_ret_brain)
    assert _to_agy(bg_ret_payload, bg_ret_slot, tmp_path, sender=lambda *_a: 'retryable_failure') == S_PFAIL
    ret_posts = _run_sent(bg_ret_payload, bg_ret_slot, 'agy', tmp_path)
    _assert_t(ret_posts, 'bg_under_a')
    par_slot = _s('r42-parallel')
    par_brain, par_tr = _agy_boot(tmp_path, monkeypatch, par_slot, t2_iso, uuid=uuid_b, csid=csid_b)
    _agy_app(par_tr, 1, 'parallel', _agy_plan(2, _agy_tc(AGY_START, _fn(), 'm-p'), _agy_tc('run_command', _cmd_args(_pyt('parallel_prebind')), 'c-p')), _agy_gen(3, _new_bind(uuid_b, csid_b), t2_iso), _agy_gen(4, PASS_CMD_OUT, t3_iso), _agy_run_step(5, _pyt('seq_postbind'), 'c-post'), _agy_gen(6, PASS_CMD_OUT, t3_iso))
    par_invs, _ = _col_agy_ws(par_brain, par_slot, target_agent_uuid=uuid_b, target_client_session_id=csid_b, bind_ts=_p_ts(t2_iso), identity_changed=True)
    _assert_ct(par_invs, 'seq_postbind')
    gw_slot = _s('r42-use-tool')
    gw_brain, gw_tr = _agy_boot(tmp_path, monkeypatch, gw_slot, extra=_rej_meta(UUID, CSID, host_anchor, t0_iso))
    _agy_app(gw_tr, 1, 'recover via use_tool', _agy_call_step(2, AGY_USE, _ut('start_session', _fn(UUID, 'explicit'))))
    gw_mint_payload = _agy_pay(gw_slot, gw_brain, tc=_agy_tc(AGY_USE, _ut('start_session', _fn(UUID, 'explicit'))))
    _agy_allow(gw_mint_payload)
    gw_live_slot = _s('r42-gw-sync')
    gw_l_brain, gw_l_tr = _agy_boot(tmp_path, monkeypatch, gw_live_slot, t0_iso)
    _agy_app(gw_l_tr, 1, 'sync via use_tool')
    gw_sync_payload = _agy_tc_pay(gw_live_slot, gw_l_brain, AGY_USE, _ut('sync_state', {'response_text': 'ok'}))
    dec_gw_sync = _decide_agy(gw_sync_payload)
    assert dec_gw_sync['overwrite']['client_session_id'] == CSID
    gw_recs = _load_inj(gw_live_slot)
    assert gw_recs and gw_recs[-1]['tool'] == 'sync_state' and (gw_recs[-1]['csid'] == CSID)
    sl_slot = _s('r42-stepless')
    sl_ws = _mkdir(tmp_path / 'sl_ws')
    sl_brain, sl_tr = _agy_boot(tmp_path, monkeypatch, sl_slot, t0_iso)
    _append(sl_tr, {'type': 'USER_INPUT', 'user_input': 'go'}, _agy_splan(_agy_tc(AGY_CWS, {})))
    sl_call1 = _agy_tc_pay(sl_slot, sl_brain, AGY_CWS, {})
    assert _decide_agy(sl_call1)['overwrite']['client_session_id'] == CSID
    _append(sl_tr, _agy_sgen({'success': True, 'tool': 'check_working_state'}))
    _append(sl_tr, {'type': 'USER_INPUT', 'user_input': 'go'}, _agy_splan(_agy_tc(AGY_CWS, {})))
    with sl_tr.open('ab') as fh:
        fh.write(b'{"type":"GENERIC"')
    assert _decide_agy(sl_call1) == {'decision': 'allow'}
    raw_lines_sl = [ln for ln in sl_tr.read_bytes().splitlines() if ln != b'{"type":"GENERIC"']
    sl_tr.write_bytes(b'\n'.join(raw_lines_sl) + b'\n')
    compact_unb = _jd(UNB_CWS)
    _append(sl_tr, _agy_sgen(compact_unb))
    _rec_eq(_agy_pay(sl_slot, sl_brain), sl_ws, sl_slot, REC_NO)
    sub_slot = _s('r42-subsec')
    bind_late_ts = _p_ts(t1_late_sub)
    assert bind_late_ts is not None
    sub_brain, sub_tr = _agy_tr(tmp_path, monkeypatch, sub_slot)
    _rec_inj(sub_slot, 's-early')
    _agy_app(sub_tr, 1, 'subsec', *_agy_sync_cg(2, {}, 's-early', _dead_bind(), t1_early_sub), *_agy_pyt(4, 'subsec_agy', 'c-ok', t2_iso))
    sub_agy_col = _col_agb(sub_brain, sub_slot, bind_ts=bind_late_ts, refusal_cutoff_ts=bind_late_ts)
    assert sub_agy_col is not None and [x['command']['targets'] for x in sub_agy_col[0]] == _t('subsec_agy')
    sub_cdx_tr = _cdx_tr(tmp_path, 'r42_subsec.jsonl')
    _cdx_app(sub_cdx_tr, sub_slot, 't-sub', _cdx_m(sub_slot, 't-sub', 'sync_state', _cs(), _jd(_dead_bind()), t1_early_sub), _cdx_pyt('c-sub-1', 't-sub', 'subsec_cdx', sub_slot, t2_iso))
    sub_cdx_invs, sub_cdx_st = _col_cdb(sub_cdx_tr, sub_slot, tmp_path, refusal_cutoff_ts=bind_late_ts)
    assert sub_cdx_st['foreign_tainted'] is False and _cmd_targets(sub_cdx_invs) == _t('subsec_cdx')

def test_noisy_step_indices_and_stale_withheld_ledger_pruning(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, pid=True)
    host_anchor = _h_anch()
    now_dt, t0_iso, t1_iso = _times(60, 20)
    uuid_b = '93939393-1111-4222-8333-939393939393'
    an_dir = _adir(tmp_path)
    for idx_noise in range(180):
        (an_dir / f'noise-{idx_noise:03d}.txt').write_text('x', encoding='utf-8')
    stale_led = an_dir / f"test-ledger-{'abcd1234' * 4}.json"
    _write_0600(stale_led, {'s:old': 1.0})
    old_led_t = _time.time() - (to.RESOLUTION_WINDOW_S + 120.0)
    os.utime(stale_led, (old_led_t, old_led_t))
    to._prune_stale_resolution_ledgers(an_dir)
    assert not stale_led.exists()
    inj_dir = she._agy_pretool_inject_dir()
    inj_dir.mkdir(mode=448, parents=True, exist_ok=True)
    for idx_n in range(200):
        (_udir(tmp_path) / f'session-pad-{idx_n:03d}.json').write_text('{}', encoding='utf-8')
    exp_inj = _inj_path('expired-slot')
    _write_0600(exp_inj, {'schema_version': 1, 'slot': 'expired-slot', 'records': []})
    exp_t = _time.time() - (she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S + 120.0)
    os.utime(exp_inj, (exp_t, exp_t))
    pinned_idle_slot = 'pinned-10d-slot'
    ten_days_ago = _time.time() - 10 * 86400.0
    pin_idle_path = _inj_path(pinned_idle_slot)
    _write_0600(pin_idle_path, {'schema_version': 1, 'slot': pinned_idle_slot, 'records': [{'call_id': 'p1', 'tool': 'sync_state', 'last_step': 1, 'turn_fp': 'tf', 'csid': CSID, 'ts': ten_days_ago, 'pinned': True}]})
    os.utime(pin_idle_path, (ten_days_ago, ten_days_ago))
    _rec_inj(SLOT, 'trig')
    assert not exp_inj.exists() and pin_idle_path.exists()
    assert len(_load_inj(pinned_idle_slot)) == 1
    big_slot = _s('r43-big')
    _rec_inj(big_slot, 'pin-keep', pinned=True)
    long_csid = 'agent-' + 'x' * 122
    for idx_b in range(600):
        _rec_inj(big_slot, f'c-{idx_b}', csid=long_csid)
    big_path = _inj_path(big_slot)
    assert big_path.stat().st_size <= she._AGY_PRETOOL_INJECT_MAX_BYTES
    loaded_big = _load_inj(big_slot)
    assert any((r.get('call_id') == 'pin-keep' and r.get('pinned') is True for r in loaded_big))
    dot_cid, und_cid = ('session.r43', 'session_r43')
    shared_slot = _extract_slot(_jd({'conversationId': dot_cid}))
    assert shared_slot == und_cid
    dot_b, dot_t = _agy_tr(tmp_path, monkeypatch, dot_cid)
    und_b, und_t = _agy_tr(tmp_path, monkeypatch, und_cid)
    _agy_app(dot_t, 1, 'a', *_agy_pyt(2, 'dot', 'd1', t1_iso))
    _agy_app(und_t, 1, 'b', *_agy_pyt(2, 'und', 'u1', t1_iso))
    dot_out, dot_st = _col_agy(_agy_ws(dot_cid, dot_b), shared_slot, bound=True)
    _assert_ct(dot_out, 'dot')
    assert _col_agy(_agy_ws(und_cid, und_b), shared_slot, dot_st, bound=True) is None
    res_slot = _s('r43-cold-resume')
    res_b, res_t = _agy_tr(tmp_path, monkeypatch, res_slot)
    _agy_app(res_t, 1, 'resume', *_agy_pyt(2, 'pre_res', 'pre-c', t0_iso), *_agy_id_cg(4, {'client_session_id': CSID, 'resume': True}, 'id-res', {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': STRONG_IA}), *_agy_pyt(6, 'post_res', 'post-c', t1_iso))
    res_invs, _ = _col_agb(res_b, res_slot, bind_ts=None)
    _assert_ct(res_invs, 'post_res')
    roll_slot = _s('r43-rollover')
    roll_b, roll_t = _agy_boot(tmp_path, monkeypatch, roll_slot, t0_iso)
    pad_500k = 'p' * 600000
    _append(roll_t, {'type': 'USER_INPUT', 'user_input': 't1'}, _agy_sgen(pad_500k), {'type': 'USER_INPUT', 'user_input': 't2'}, _agy_splan(_agy_tc(AGY_SYNC, {})))
    roll_pre = _agy_tc_pay(roll_slot, roll_b, AGY_SYNC, {})
    assert _decide_agy(roll_pre)['overwrite']['client_session_id'] == CSID
    _append(roll_t, _agy_sgen(_dead_bind()))
    i_before = _insp_agy(_agy_pay(roll_slot, roll_b))
    assert i_before.refusal_steps and i_before.refusal_steps[0]['observed_injected_csid'] == CSID
    _append(roll_t, _agy_sgen(pad_500k * 3))
    assert roll_t.stat().st_size > 2 * 1024 * 1024
    i_after = _insp_agy(_agy_pay(roll_slot, roll_b))
    assert not i_after.truncated_without_start and i_after.turn_fp == i_before.turn_fp
    assert i_after.refusal_steps and i_after.refusal_steps[0]['observed_injected_csid'] == CSID
    st_out_slot = _s('r43-stepless-out')
    st_out_b, st_out_t = _agy_boot(tmp_path, monkeypatch, st_out_slot, t0_iso)
    _append(st_out_t, {'type': 'USER_INPUT', 'user_input': 'go'}, _agy_splan(_agy_tc(AGY_CWS, {})))
    st_c1 = _agy_tc_pay(st_out_slot, st_out_b, AGY_CWS, {})
    assert _decide_agy(st_c1)['overwrite']['client_session_id'] == CSID
    _append(st_out_t, _agy_sgen({'success': True, 'tool': 'check_working_state'}))
    _append(st_out_t, {'type': 'USER_INPUT', 'user_input': 'go'}, _agy_splan(_agy_tc(AGY_CWS, {})), _agy_sgen(UNB_CWS), _agy_splan(_agy_tc('run_command', _cmd_args(_pyt('stepless_ok')), 'c-st-ok')), _agy_sgen(_agy_out(t1_iso)))
    st_col = _col_agb(st_out_b, st_out_slot)
    assert st_col is not None and st_col[1]['foreign_tainted'] is False and ([x['command']['targets'] for x in st_col[0]] == _t('stepless_ok'))
    rot_slot = _s('r43-rot')
    rot_b, rot_t = _agy_tr(tmp_path, monkeypatch, rot_slot)
    _agy_app(rot_t, 5, 'r', *_agy_pyt(6, 'rot', 'same-cid', t1_iso))
    r_invs1, r_st1 = _col_agb(rot_b, rot_slot)
    assert len(r_invs1) == 1
    rot_tmp = rot_t.with_suffix('.rot')
    _agy_app(rot_tmp, 1, 'r', *_agy_pyt(2, 'rot', 'same-cid', t1_iso))
    os.chmod(rot_tmp, 384)
    os.replace(rot_tmp, rot_t)
    r_invs2, r_st2 = _col_agb(rot_b, rot_slot, r_st1)
    assert r_invs2 == []
    rot_tmp2 = rot_t.with_suffix('.rot2')
    _agy_app(rot_tmp2, 1, 'r', *_agy_pyt(2, 'rot', 'new-cid', t1_iso))
    os.chmod(rot_tmp2, 384)
    os.replace(rot_tmp2, rot_t)
    r_invs3, _ = _col_agb(rot_b, rot_slot, r_st2)
    assert len(r_invs3) == 1
    kw_slot = _s('r43-kwargs-gw')
    kw_b, kw_t = _agy_boot(tmp_path, monkeypatch, kw_slot, t0_iso)
    _agy_app(kw_t, 1, 'kw')
    kw_id_call = _agy_tc_pay(kw_slot, kw_b, AGY_USE, _kw_d(_ut('identity', _cs())))
    _agy_allow(kw_id_call)
    kw_mint_call = _agy_pay(kw_slot, kw_b, tc=_agy_tc(AGY_USE, _kw_d(_ut('start_session', _fn(UUID, 'explicit')))))
    _agy_allow(kw_mint_call)
    assert host_anchor and uuid_b

def test_refused_surface_context_and_pre_block_command_filtering(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 30, 10)
    UUID_B, csid_b = ('94949494-1111-4222-8333-949494949494', 'agent-r44-b')
    ref_json = _jd(_dead_bind())
    sb_slot = _s('r44-stop-block')
    sb_b, sb_t = _agy_tr(tmp_path, monkeypatch, sb_slot)
    _agy_app(sb_t, 1, 'work', *_agy_start_cg(2, _fn(), None, _new_bind(), t0_iso), _agy_call_step(4, AGY_SYNC, {}))
    sb_sync = _agy_tc_pay(sb_slot, sb_b, AGY_SYNC, {})
    assert _decide_agy(sb_sync)['overwrite']['client_session_id'] == CSID
    _append(sb_t, _agy_gen(5, ref_json, t1_iso))
    i_pre_blk = _insp_agy(_agy_pay(sb_slot, sb_b))
    assert _res_cur(i_pre_blk.candidates, {}, True, sb_slot, refusal_steps=i_pre_blk.refusal_steps)[0] is None
    _append(sb_t, _agy_sys(6, '<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'))
    assert _decide_agy(sb_sync) == {'decision': 'allow'}
    sb_mint2 = _agy_tc_pay(sb_slot, sb_b, AGY_START, _fn())
    _agy_allow(sb_mint2)
    wk_slot = _s('r44-wakeup')
    wk_b, wk_t = _agy_boot(tmp_path, monkeypatch, wk_slot, t0_iso)
    _agy_app(wk_t, 1, 'bg', _agy_pmsg(2, 'wait'), {'step_index': 3, 'type': 'SYSTEM_MESSAGE', 'content': f'<SYSTEM_MESSAGE>\n[Message] timestamp={t1_iso} sender={wk_slot}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'}, _agy_call_step(4, AGY_SYNC, {}))
    wk_sync = _agy_tc_pay(wk_slot, wk_b, AGY_SYNC, {})
    assert _decide_agy(wk_sync)['overwrite']['client_session_id'] == CSID
    _append(wk_t, _agy_gen(5, ref_json, t2_iso), *_agy_pyt(6, 'wk_evicted', 'c-wk', t2_iso))
    wk_col = _col_agb(wk_b, wk_slot, bind_ts=_p_ts(t0_iso))
    assert wk_col is not None and wk_col[1]['foreign_tainted'] is True and (wk_col[0] == [])
    ov_tr = _cdx_tr(tmp_path, 'r44_9mb.jsonl')
    _cdx_app(ov_tr, SLOT, 't-ov')
    _, ov_st0 = _col_cdx(str(ov_tr), home=tmp_path, bound=True)
    big_9m = 'z' * (9 * 1024 * 1024)
    _append(ov_tr, _cdx_msg(big_9m), _cdx_m(SLOT, 't-ov', 'start_session', _fn(), _jd(_new_bind(UUID_B, csid_b)), t1_iso), _cdx_pyt('ov-c1', 't-ov', 'after_9m_mint', SLOT, t2_iso), _cdx_msg('t' * 4096))
    ov_invs, ov_st1 = _col_cdx(str(ov_tr), SLOT, ov_st0, home=tmp_path, read_bound=2048, bound=True)
    assert ov_st1['foreign_tainted'] is True and ov_invs == []
    col_dot, col_und = ('session.r44', 'session_r44')
    col_slot = sl._extract_slot(_jd({'conversationId': col_dot}))
    _seed(tmp_path, col_slot, t0_iso, extra=_hs(col_dot))
    assert sl.load_usable_session_for_hook(tmp_path, _jd({'conversationId': col_dot}))['uuid'] == UUID
    assert sl.load_usable_session_for_hook(tmp_path, _jd({'conversationId': col_und})) == {}
    sub_allow = {'conversationId': col_und, 'toolCall': _agy_tc(AGY_START, _fn(reason='subagent'))}
    _agy_allow(sub_allow)
    drv_deny = {'conversationId': col_und, 'toolCall': _agy_tc(AGY_START, _fn())}
    drv_res = _decide_agy(drv_deny)
    assert drv_res['decision'] == 'deny' and col_dot in drv_res['reason']
    assert _run_ob(tmp_path, col_slot, name='a', mtype='antigravity', harness='agy', host_session_id=col_und)['status'] == 'slot_collision'
    ev_u_slot = _s('r44-uuid-only-bind')
    ev_b, ev_t = _agy_tr(tmp_path, monkeypatch, ev_u_slot)
    _rec_inj(ev_u_slot, 's-ev')
    _agy_app(ev_t, 1, 'ev', *_agy_sync_cg(2, {}, 's-ev', ref_json, t1_iso), *_agy_bind_cg(4, {}, 'bs-u', _bound_ok(), t2_iso), *_agy_pyt(6, 'after_uuid_only', 'c-ev', t2_iso))
    ev_col = _col_agb(ev_b, ev_u_slot, bind_ts=_p_ts(t0_iso))
    assert ev_col is not None and ev_col[1]['foreign_tainted'] is True and (ev_col[0] == [])
    ro_id_slot = _s('r44-readonly-id')
    ro_b, ro_t = _agy_tr(tmp_path, monkeypatch, ro_id_slot)
    _agy_app(ro_t, 1, 'who', *_agy_id_cg(2, {'name': 'peer'}, 'ro1', _ia_bind(UUID_B, csid_b), t1_iso))
    ro_info = _insp_agy(_agy_pay(ro_id_slot, ro_b))
    assert ro_info.candidates == []
    ph_slot = _s('r44-par-handoff')
    ph_b, ph_t = _agy_boot(tmp_path, monkeypatch, ph_slot, t0_iso)
    _agy_app(ph_t, 1, 'handoff', _agy_plan(2, _agy_tc(AGY_SYNC, {}, 'sy-1'), _agy_tc(AGY_START, _fn(UUID, 'explicit'), 'st-2')))
    ph_call = _agy_tc_pay(ph_slot, ph_b, AGY_SYNC, {}, 'sy-1')
    assert _decide_agy(ph_call) == {'decision': 'allow'}
    rc_slot = _s('r44-cid-reuse')
    rc_b, rc_t = _agy_boot(tmp_path, monkeypatch, rc_slot, t0_iso)
    _agy_app(rc_t, 1, 't1', _agy_call_step(2, 'mcp_unitares-governance_list_tools', {}, 'call_1'))
    rc_pre1 = _agy_tc_pay(rc_slot, rc_b, 'mcp_unitares-governance_list_tools', {}, 'call_1')
    assert _decide_agy(rc_pre1)['overwrite']['client_session_id'] == CSID
    _append(rc_t, _agy_gen(3, {'success': True}), _agy_user(4, 't2'), *_agy_cg(5, AGY_CWS, {}, 'call_1', UNB_CWS, t2_iso))
    rc_ws = _mkdir(tmp_path / 'rc_ws')
    _rec_eq(_agy_pay(rc_slot, rc_b), rc_ws, rc_slot, REC_NO)
    dc_slot = _s('r44-delayed-cdx')
    dc_tr = _cdx_boot(tmp_path, dc_slot, 'r44_delaye.jsonl', t0_iso, uuid=UUID_B, csid=csid_b)
    _cdx_app(dc_tr, dc_slot, 't-dc', _cdx_m(dc_slot, 't-dc', 'start_session', _fn(), _jd(_new_bind(UUID_B, csid_b)), t2_iso), _cdx_ev(_cdx_item(dc_slot, 't-dc', _cdx_exec_it('dc-old', _pyt('delayed_old'), 0, PASS1, '/workspace', 'completed')), ts=t1_iso), _cdx_ev(_cdx_item(dc_slot, 't-dc', _cdx_exec_it('dc-new', _pyt('post_rebind_ok'), 0, PASS1, '/workspace', 'completed')), ts=t2_iso))
    dc_posts = _assert_cdx_t(dc_tr, dc_slot, tmp_path, 'post_rebind_ok', agent_uuid=UUID_B, client_session_id=csid_b)

def test_ansi_stripped_pytest_output_and_lock_file_mtime_refresh(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, token=None, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 20, 10)
    UUID_B, csid_b = ('95959595-1111-4222-8333-959595959595', 'agent-r45-b')
    for ansi_cmd in ("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'", 'pytest -k $"foo" tests/test_a.py'):
        m_a = to.extract_command_metadata(ansi_cmd, cwd='/workspace', require_cwd_for_scope=True)
        assert m_a['ambiguous_shell'] is True
        assert _cls(m_a, tmp_path, slot=SLOT)['emit'] == 'none'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123\n', allow_bare=False) == 'abc#123'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n', allow_bare=False) == 'abc#123'
    _setenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN', 'op-token')
    _rec_inj(SLOT, 'lk-1')
    import hashlib
    inj_p45 = _inj_path(SLOT)
    lk_path = inj_p45.parent / f".shard-{hashlib.sha256(inj_p45.name.encode('utf-8')).hexdigest()[0]}.lock"
    assert lk_path.exists()
    old_lk_t = _time.time() - (she._AGY_PRETOOL_INJECT_PINNED_TTL_S + 300.0)
    os.utime(lk_path, (old_lk_t, old_lk_t))
    _rec_inj(_s('other'), 'lk-2')
    assert lk_path.exists()
    gw_fk_slot = _s('r45-gw-fk')
    gfk_b, gfk_t = _agy_boot(tmp_path, monkeypatch, gw_fk_slot, t0_iso)
    _agy_app(gfk_t, 1, 'fk')
    fk_agy = _agy_tc_pay(gw_fk_slot, gfk_b, AGY_USE, {'tool_name': 'sync_state', 'kwargs': {'arguments': _cs('agent-foreign')}})
    _agy_deny(fk_agy)
    fk_cl = _cdx_inp(gw_fk_slot, CDX_USE, {'tool_name': 'sync_state', 'kwargs': {'arguments': _cs('agent-foreign')}})
    cl_dec = _gdec('claude', fk_cl)
    assert _is_hdeny(cl_dec)
    ns_slot = _s('r45-ns-gw')
    ns_ws = _mkdir(tmp_path / 'ns_ws')
    ns_b, ns_t = _agy_boot(tmp_path, monkeypatch, ns_slot, t0_iso)
    _agy_app(ns_t, 1, 'ns', *_agy_cg(2, AGY_USE, _ut('mcp_unitares_start_session', _fn(UUID, 'explicit')), 'ns-m', _new_bind(UUID_B, csid_b), t1_iso), *_agy_pyt(4, 'ns_b', 'ns-c', t2_iso))
    _rec_eq(_agy_pay(ns_slot, ns_b), ns_ws, ns_slot, REC_OK)
    ns_old_col = _col_agb(ns_b, ns_slot, bind_ts=_p_ts(t0_iso))
    assert ns_old_col is not None and ns_old_col[0] == []
    re_slot = _s('r45-reuse-id')
    re_b, re_t = _agy_tr(tmp_path, monkeypatch, re_slot)
    _agy_app(re_t, 1, 't1', *_agy_pyt(2, 't1_c1', 'call_1', t1_iso))
    re_i1, re_st1 = _col_agb(re_b, re_slot)
    _assert_ct(re_i1, 't1_c1')
    _agy_app(re_t, 4, 't2', *_agy_pyt(5, 't2_c1', 'call_1', t2_iso))
    re_i2, _ = _col_agb(re_b, re_slot, re_st1)
    _assert_ct(re_i2, 't2_c1')
    cro_slot = _s('r45-cdx-ro')
    cro_tr = _cdx_tr(tmp_path, 'r45_cdx-ro.jsonl')
    _cdx_app(cro_tr, cro_slot, 't-cro', _cdx_m(cro_slot, 't-cro', 'identity', {'name': 'peer'}, _jd(_ia_bind(UUID_B, csid_b)), t1_iso), _cdx_pyt('cro-1', 't-cro', 'after_cdx_ro', cro_slot, t2_iso))
    cro_invs, cro_st = _col_cdb(cro_tr, cro_slot, tmp_path)
    assert cro_st['foreign_tainted'] is False and _cmd_targets(cro_invs) == _t('after_cdx_ro')
    gen_slot = 'session_r45_gen'
    _seed(tmp_path, gen_slot, t0_iso, extra=_hs('session.r45.gen'))
    home_gen_file = _ucache(tmp_path, gen_slot)
    _, g_before = oh._read_cache_snapshot(tmp_path, gen_slot)
    assert _run_ob(tmp_path, gen_slot, name='a', mtype='antigravity', harness='agy', host_session_id=gen_slot)['status'] == 'slot_collision'
    assert scio.read_cache_generation_unlocked(home_gen_file) == g_before[0]

def test_lossy_slot_sanitization_collision_isolation(tmp_path, monkeypatch):
    import fcntl
    import hashlib
    from _slot_from_stdin import host_session_id_from_payload, raw_vendor_session_id_from_payload
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    uuid_b = 'bbbbbbbb-2222-4222-8222-222222222222'
    csid_b = 'agent-bbbb2222'
    raw_plus = _jd({'conversationId': 'session+123'})
    slot_plus = sl._extract_slot(raw_plus)
    assert slot_plus == 'session_123'
    assert host_session_id_from_payload(raw_plus) == ''
    assert raw_vendor_session_id_from_payload(raw_plus) == 'session+123'
    _seed(tmp_path, slot_plus, t0_iso, extra=_hs('session_123'))
    assert _run_ob(tmp_path, slot_plus, name='ex', mtype='antigravity', harness='antigravity', host_session_id=host_session_id_from_payload(raw_plus))['status'] == 'slot_collision'
    slot_rev = 'session_rev_123'
    raw_rev_plus = _jd({'conversationId': 'session+rev+123'})
    sent_reqs: list[dict] = []
    res_first = _run_ob(tmp_path, slot_rev, name='ex', mtype='antigravity', harness='antigravity', host_session_id=host_session_id_from_payload(raw_rev_plus), raw_host_session_id=raw_vendor_session_id_from_payload(raw_rev_plus), post_json=lambda _u, p, *_a: (sent_reqs.append(p), {'result': {'success': True, 'uuid': UUID, 'agent_id': 'a', 'client_session_id': CSID, 'is_new': True}})[1])
    assert res_first['status'] == 'ok' and 'host_session' not in sent_reqs[0]['arguments']
    assert _run_ob(tmp_path, slot_rev, name='ex', mtype='antigravity', harness='antigravity', host_session_id=slot_rev)['status'] == 'slot_collision'
    wr_slot = _s('r46-wrap-ref')
    wr_b, wr_t = _agy_boot(tmp_path, monkeypatch, wr_slot, t0_iso)
    wrapped_refusal = {'result': {'content': [{'type': 'text', 'text': 'informational banner'}, {'type': 'text', 'text': _jd({'success': False, 'resume_failed': True, 'client_session_id': CSID, 'error': 'session_resolve_miss'})}]}}
    _agy_app(wr_t, 1, 'wr', *_agy_sync_cg(2, _cs(), 'wr-s', f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + _jd(wrapped_refusal)), *_agy_pyt(4, 'after_wrapped_refusal', 'wr-c', t2_iso))
    wr_invs, wr_st = _col_agb(wr_b, wr_slot, bind_ts=_p_ts(t0_iso))
    assert wr_invs == [] and wr_st['foreign_tainted'] is True
    pb_slot = _s('r46-prebind-two-csids')
    pb_b, pb_t = _agy_tr(tmp_path, monkeypatch, pb_slot)
    _agy_app(pb_t, 1, 'pb', *_agy_pyt(2, 'pre_first_bind', 'pb-c0', t1_iso), *_agy_id_cg(4, {'client_session_id': 'agent-earlier-csid', 'resume': True}, 'pb-i1', _ia_bind(UUID, 'agent-earlier-csid')), *_agy_id_cg(6, {'client_session_id': CSID, 'resume': True}, 'pb-i2', _ia_bind(UUID, CSID)), *_agy_pyt(8, 'post_second_bind', 'pb-c1', t2_iso))
    pb_invs, _ = _col_agb(pb_b, pb_slot)
    _assert_ct(pb_invs, 'post_second_bind')
    rn_slot = _s('r46-renumber')
    rn_b, rn_t = _agy_tr(tmp_path, monkeypatch, rn_slot)
    rn_rows_1 = [_agy_user(1, 'rn'), _agy_run_step(2, _pyt('renum')), _agy_out_step(3, t1_iso)]
    _append(rn_t, *rn_rows_1)
    rn_i1, rn_st1 = _col_agb(rn_b, rn_slot)
    assert len(rn_i1) == 1
    rn_rows_2 = [{**r, 'step_index': r['step_index'] + 20} for r in rn_rows_1]
    _wt(rn_t, '\n'.join((_jd(x) for x in rn_rows_2)) + '\n')
    rn_i2, rn_st2 = _col_agb(rn_b, rn_slot, rn_st1)
    assert rn_i2 == []
    rn_tmp = rn_t.parent / 'transcript_rot.jsonl'
    rn_tmp.write_text('\n'.join((_jd({**r, 'step_index': r['step_index'] + 100}) for r in rn_rows_1)) + '\n', encoding='utf-8')
    os.replace(rn_tmp, rn_t)
    rn_i3, _ = _col_agb(rn_b, rn_slot, rn_st2)
    assert rn_i3 == []
    _setenv(monkeypatch, 'UNITARES_ORCHESTRATED', '1')
    _setenv(monkeypatch, 'UNITARES_CLIENT_SESSION_ID', 'agent:/thread-r46')
    _setenv(monkeypatch, 'UNITARES_ORCHESTRATED_OWNER_PID', str(os.getpid()))
    _setenv(monkeypatch, 'UNITARES_HOOK_HOST_PID', str(os.getpid()))
    gw_str_slot = _s('r46-gw-str')
    gws_b, gws_t = _agy_tr(tmp_path, monkeypatch, gw_str_slot)
    _agy_app(gws_t, 1, 'gws')
    gw_str_in = _agy_tc_pay(gw_str_slot, gws_b, AGY_USE, _kw_d(_ut('start_session', '{}')))
    gw_str_out = _decide_agy(gw_str_in)
    assert gw_str_out['decision'] == 'allow' and isinstance(gw_str_out['overwrite']['kwargs']['arguments'], str)
    assert json.loads(gw_str_out['overwrite']['kwargs']['arguments'])['client_session_id'] == 'agent:/thread-r46'
    _delenv(monkeypatch, 'UNITARES_ORCHESTRATED')
    _delenv(monkeypatch, 'UNITARES_CLIENT_SESSION_ID')
    _delenv(monkeypatch, 'UNITARES_ORCHESTRATED_OWNER_PID')
    _delenv(monkeypatch, 'UNITARES_HOOK_HOST_PID')
    v_pyfiles = _cls('pytest -o python_files=test_good.py', tmp_path, '/workspace', slot='codex:r46:pyfiles')
    _assert_v(v_pyfiles, 'test_passed')
    rec_slot = _s('r46-recover-inc')
    rec_tr = _cdx_boot(tmp_path, rec_slot, 'r46_rec.jsonl', t0_iso)
    _cdx_app(rec_tr, rec_slot, 't-r1')
    with rec_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt json row\n')
    _append(rec_tr, _cdx_pyt('rec-c1', 't-r1', 'dropped_inc', rec_slot, t1_iso))
    rec_posts = _run_cdx_sent(rec_tr, rec_slot, tmp_path, S_WH)
    assert rec_posts == []
    wh_lines = [json.loads(ln) for ln in (_udir(tmp_path) / 'analysis' / WH_NAME).read_text(encoding='utf-8').splitlines() if ln.strip()]
    assert any((r.get('kind') == 'scan_incomplete' for r in wh_lines))
    _append(rec_tr, _cdx_start('t-r2'), _cdx_m(rec_slot, 't-r2', 'sync_state', _cs(), _jd({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), t2_iso), _cdx_pyt('rec-c2', 't-r2', 'recovered_inc', rec_slot, t3_iso))
    assert _run_cdx(rec_tr, rec_slot, tmp_path, posts=rec_posts) == 'sent'
    _assert_t(rec_posts, 'recovered_inc')
    hb_slot = _s('r46-harness-repl')
    hb_b, hb_t = _agy_boot(tmp_path, monkeypatch, hb_slot, None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t2_iso, 'onboard_origin': HB_ORIG})
    _agy_app(hb_t, 1, 't1', *_agy_start_cg(2, _fn(), 'hb-m', f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + _jd(_new_bind())), *_agy_sync_cg(4, _cs(), 'hb-r', f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + _jd({'success': False, 'resume_failed': True, 'error_code': 'SESSION_NOT_FOUND', 'client_session_id': CSID, 'error': 'rejected'})))
    hb_posts = _run_agy_sent(hb_b, hb_slot, tmp_path, S_NONE, agent_uuid=uuid_b, client_session_id=csid_b)
    _agy_app(hb_t, 6, 't2', *_agy_pyt(7, 'under_harness_b', 'hb-c', t3_iso))
    assert _run_agy(hb_b, hb_slot, tmp_path, posts=hb_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    _assert_t(hb_posts, 'under_harness_b')
    lock_dir = tmp_path / 'agy-locks'
    lock_dir.mkdir(mode=448)
    for idx in range(25):
        p_i = lock_dir / f'inj-slot-{idx}.json'
        lfd = she._open_agy_pretool_lock_fd(p_i)
        assert lfd is not None
        os.close(lfd)
    lock_names = [p.name for p in lock_dir.iterdir()]
    assert all((n.startswith('.shard-') and n.endswith('.lock') for n in lock_names))
    assert len(lock_names) <= 16
    target_inj = lock_dir / 'inj-timeout.json'
    shard_h = hashlib.sha256(target_inj.name.encode('utf-8')).hexdigest()[0]
    held_fd = os.open(str(lock_dir / f'.shard-{shard_h}.lock'), os.O_RDWR | os.O_CREAT, 384)
    try:
        fcntl.flock(held_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert she._open_agy_pretool_lock_fd(target_inj, timeout_s=0.03) is None
    finally:
        os.close(held_fd)

def test_same_owner_rebind_continuation_across_codex_and_agy(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = 'bbbbbbbb-7777-4777-8777-777777777777'
    csid_b = 'agent-b777'
    own_slot = _s('r47-own-pre')
    own_tr = _cdx_boot(tmp_path, own_slot, 'r47_own.jsonl', None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'orchestrated_resume'})
    _cdx_app(own_tr, own_slot, 't-own', _cdx_m(own_slot, 't-own', 'bind_session', _cs(), _jd(_bound_ok(UUID, CSID)), t1_iso), _cdx_pyt('own-1', 't-own', 'own_after_bind', own_slot, t2_iso))
    own_posts = _assert_cdx_t(own_tr, own_slot, tmp_path, 'own_after_bind')
    ag_own_slot = _s('r47-ag-own')
    ago_b, ago_t = _agy_boot(tmp_path, monkeypatch, ag_own_slot, None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'orchestrated_resume'})
    _agy_app(ago_t, 1, 'own', *_agy_bind_cg(2, _cs(), 'ao-b', f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + _jd(_bound_ok(UUID, CSID))), *_agy_pyt(4, 'agy_own_pre', 'ao-c', t2_iso))
    ago_posts = _assert_agy_t(ago_b, ag_own_slot, tmp_path, 'agy_own_pre')
    rep_slot = _s('r47-rep')
    rep_tr = _cdx_boot(tmp_path, rep_slot, 'r47_rep.jsonl', None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _cdx_app(rep_tr, rep_slot, 't-rep1', _cdx_m(rep_slot, 't-rep1', 'start_session', _fn(), _jd(_new_bind()), t1_iso), _cdx_pyt('rep-ca', 't-rep1', 'under_a_before_cutoff', rep_slot, t2_iso))
    rep_posts = _run_cdx_sent(rep_tr, rep_slot, tmp_path, S_NONE, agent_uuid=uuid_b, client_session_id=csid_b)
    assert rep_posts == []
    _append(rep_tr, _cdx_start('t-rep2'), _cdx_pyt('rep-cb', 't-rep2', 'under_b_after_cutoff', rep_slot, t4_iso))
    assert _run_cdx(rep_tr, rep_slot, tmp_path, posts=rep_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [(p['agent_uuid'], p['detail']['targets']) for p in rep_posts] == [(uuid_b, _tf('under_b_after_cutoff'))]
    inc_slot = _s('r47-inc')
    inc_tr = _cdx_boot(tmp_path, inc_slot, 'r47_inc.jsonl', t0_iso)
    _cdx_app(inc_tr, inc_slot, 't-i1')
    with inc_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt\n')
    st_ev = _cdx_ev({'type': 'item_started', 'thread_id': inc_slot, 'turn_id': 't-i1', 'item': {'id': 'paired-1', 'type': 'CommandExecution', 'command': _pyt('paired_inc')}}, ts=t1_iso)
    lt_ev = _cdx_m(inc_slot, 't-i1', 'list_tools', {}, _jd({'success': True}), t1_iso)
    _append(inc_tr, st_ev, lt_ev, _cdx_pyt('paired-1', 't-i1', 'paired_inc', inc_slot, t2_iso))
    inc_posts = _run_cdx_sent(inc_tr, inc_slot, tmp_path, S_WH)
    assert inc_posts == []
    wh_rows = [json.loads(ln) for ln in (_udir(tmp_path) / 'analysis' / WH_NAME).read_text(encoding='utf-8').splitlines() if ln.strip()]
    assert wh_rows[-1]['kind'] == 'scan_incomplete' and wh_rows[-1]['suppress_reason'] == 'scan_incomplete' and (wh_rows[-1]['dropped_commands'] == 1)
    with inc_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt2\n')
    imm_sync = _cdx_m(inc_slot, 't-i1', 'sync_state', _cs(), _jd({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), t3_iso)
    _append(inc_tr, imm_sync, _cdx_pyt('imm-ok', 't-i1', 'immediate_after_corrupt', inc_slot, t4_iso))
    assert _run_cdx(inc_tr, inc_slot, tmp_path, posts=inc_posts) == 'sent'
    _assert_t(inc_posts, 'immediate_after_corrupt')
    gwn_slot = _s('r47-gwn')
    gwn_b, gwn_t = _agy_boot(tmp_path, monkeypatch, gwn_slot, t0_iso)
    _agy_app(gwn_t, 1, 'gwn')
    for ns_name in (AGY_START, CDX_START):
        gwn_in = _agy_pay(gwn_slot, gwn_b, tc=_agy_tc(AGY_USE, _ut(ns_name, _fn())))
        assert _decide_agy(gwn_in)['decision'] == 'deny'
        gwn_kw = _agy_pay(gwn_slot, gwn_b, tc=_agy_tc(AGY_USE, _kw_d(_kw_d(_ut(ns_name, _fn())))))
        assert _decide_agy(gwn_kw)['decision'] == 'deny'
    led_scope = 'codex:r47:delayed'
    v_f100 = _cls(_pyt('x'), tmp_path, '/workspace', FAIL1, '1', led_scope, 100.0)
    _assert_v(v_f100, 'test_failed')
    v_d90 = _cls(_pyt('y'), tmp_path, '/workspace', slot=led_scope, now=90.0)
    assert v_d90['emit'] == 'test_passed' and v_d90['resolved_after_s'] is None
    v_p110 = _cls(_pyt('x'), tmp_path, '/workspace', slot=led_scope, now=110.0)
    assert v_p110['emit'] == 'test_passed' and v_p110['resolved_after_s'] == 10.0

def test_hook_slot_collision_denial_and_repo_root_cache_guards(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = 'bbbbbbbb-8888-4888-8888-888888888888'
    csid_b = 'agent-b888'
    uuid_c = 'cccccccc-8888-4888-8888-888888888888'
    csid_c = 'agent-c888'
    col_slot = 'session_123'
    _seed(tmp_path, col_slot, t0_iso, extra=_hs('session.123'))
    pre_in = {'session_id': col_slot, 'tool_name': CDX_START, 'tool_use_id': 'tu-col-1', 'tool_input': _fn()}
    pre_res = subprocess.run(['/bin/bash', str(PLUGIN_ROOT / 'hooks' / 'pre-governance-call'), '--host', 'codex'], input=_jd(pre_in), text=True, capture_output=True, cwd=str(tmp_path), env={**os.environ, 'HOME': str(tmp_path)})
    assert pre_res.returncode == 0 and 'session.123' in pre_res.stdout
    post_in = {'session_id': col_slot, 'tool_name': CDX_START, 'tool_use_id': 'tu-col-1', 'tool_input': _fn(), 'tool_response': _mcp_txt(_new_bind(uuid_b, csid_b))}
    subprocess.run(['/bin/bash', str(PLUGIN_ROOT / 'hooks' / 'post-identity'), '--host', 'codex'], input=_jd(post_in), text=True, capture_output=True, cwd=str(tmp_path), env={**os.environ, 'HOME': str(tmp_path)}, check=True)
    saved_col = _usess(tmp_path, col_slot)
    assert saved_col['uuid'] == UUID and saved_col['host_session_id'] == 'session.123'
    mx_slot = _s('r48-mixed')
    mxb, mxt = _agy_boot(tmp_path, monkeypatch, mx_slot, t0_iso)
    _agy_app(mxt, 1, 'mx')
    mx_in = _agy_pay(mx_slot, mxb, tc=_agy_tc(AGY_USE, {'tool_name': 'start_session', 'kwargs': {'arguments': _fn()}}))
    _agy_deny(mx_in)
    mh_slot = _s('r48-multi-hist')
    mh_tr = _cdx_boot(tmp_path, mh_slot, 'r48_mh.jsonl', None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _cdx_app(mh_tr, mh_slot, 't-mh1', _cdx_m(mh_slot, 't-mh1', 'start_session', _fn(), _jd(_new_bind()), t0_iso), _cdx_m(mh_slot, 't-mh1', 'bind_session', _cs(csid_c), _jd(_bound_ok(uuid_c, csid_c)), t1_iso))
    mh_posts = _run_cdx_sent(mh_tr, mh_slot, tmp_path, S_NONE, agent_uuid=uuid_b, client_session_id=csid_b)
    _append(mh_tr, _cdx_start('t-mh2'), _cdx_pyt('mh-c2', 't-mh2', 'after_multi_hist', mh_slot, t4_iso))
    assert _run_cdx(mh_tr, mh_slot, tmp_path, posts=mh_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    _assert_t(mh_posts, 'after_multi_hist')
    fb_slot = _s('r48-failed-bind')
    fb_tr = _cdx_boot(tmp_path, fb_slot, 'r48_fb.jsonl', None, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _cdx_app(fb_tr, fb_slot, 't-fb1', _cdx_pyt('fb-c1', 't-fb1', 'before_failed_bind', fb_slot, t0_iso), _cdx_m(fb_slot, 't-fb1', 'start_session', _fn(), _jd({'success': False, 'error': 'transient'}), t1_iso))
    fb_posts = _assert_cdx_t(fb_tr, fb_slot, tmp_path, 'before_failed_bind')
    df_scope = 'codex:r48:delayed-fail'
    assert _cls(_pyt('df'), tmp_path, '/workspace', FAIL1, '1', df_scope, 100.0)['emit'] == 'test_failed'
    assert _cls(_pyt('df'), tmp_path, '/workspace', FAIL1, '1', df_scope, 90.0)['emit'] == 'test_failed'
    v_df95 = _cls(_pyt('df'), tmp_path, '/workspace', slot=df_scope, now=95.0)
    assert v_df95['emit'] == 'test_passed' and v_df95['resolved_after_s'] is None
    v_df110 = _cls(_pyt('df'), tmp_path, '/workspace', slot=df_scope, now=110.0)
    assert v_df110['emit'] == 'test_passed' and v_df110['resolved_after_s'] == 10.0
    assert gci._identity_call_mints_without_proof({'name': 'X'}) is True
    nm_slot = _s('r48-name-mint')
    nm_ws = _mkdir(tmp_path / 'nm_ws')
    nmb, nmt = _agy_tr(tmp_path, monkeypatch, nm_slot)
    _agy_app(nmt, 1, 'nm', *_agy_id_cg(2, {'name': 'X'}, 'nm-1', {'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_status': 'created', 'is_new': True}, t1_iso))
    _rec_eq(_agy_pay(nm_slot, nmb), nm_ws, nm_slot, REC_OK)
    cnm_slot = _s('r48-cdx-nm')
    cnm_tr = _cdx_boot(tmp_path, cnm_slot, 'r48_cnm.jsonl', t0_iso)
    _cdx_app(cnm_tr, cnm_slot, 't-cnm', _cdx_m(cnm_slot, 't-cnm', 'identity', {'name': 'X', 'force_new': 'true'}, _jd({'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_status': 'created'}), t1_iso), _cdx_pyt('cnm-1', 't-cnm', 'after_name_mint', cnm_slot, t3_iso))
    cnm_invs, cnm_st = _col_cdb(cnm_tr, cnm_slot, tmp_path, bind_ts=_p_ts(t0_iso))
    assert cnm_invs == [] and cnm_st['foreign_tainted'] is True
    cdir = _udir(tmp_path) / to.CURSOR_DIRNAME
    cdir.mkdir(parents=True, exist_ok=True)
    stale_cur = cdir / f"cursor-{'01234567' * 4}.json"
    _wt(stale_cur, '{}')
    stale_lk = cdir / '.disabled-shard-a.lock'
    _wt(stale_lk, '')
    old_ct = _time.time() - (to.CURSOR_RETENTION_S + 600.0)
    os.utime(stale_cur, (old_ct, old_ct))
    os.utime(stale_lk, (old_ct, old_ct))
    to._prune_stale_cursor_files(cdir)
    assert not stale_cur.exists() and stale_lk.exists()

def test_bare_bind_session_and_owner_scoped_cache_lookup(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = 'bbbbbbbb-9999-4999-8999-999999999999'
    csid_b = 'agent-b999'
    bs_slot = 'session_123'
    _seed(tmp_path, bs_slot, t0_iso, extra=_hs('session.123'))
    bsb, bst = _agy_tr(tmp_path, monkeypatch, 'session+123')
    _agy_app(bst, 1, 'bs')
    bs_coll = _agy_tc_pay('session+123', bsb, AGY_BIND, _cs())
    _agy_deny(bs_coll)
    own_b, own_t = _agy_tr(tmp_path, monkeypatch, 'session.123')
    _agy_app(own_t, 1, 'bs-own')
    bs_own = _agy_tc_pay('session.123', own_b, AGY_BIND, _cs('agent-new-csid'))
    _agy_allow(bs_own)
    sb_slot = _s('r49-samebatch')
    sb_ws = _mkdir(tmp_path / 'sb_ws')
    sbb, sbt = _agy_boot(tmp_path, monkeypatch, sb_slot, t0_iso)
    _agy_app(sbt, 1, 'sb')
    tfp_sb = she._compute_agy_turn_fp_from_lines(sbt.read_bytes().splitlines(), truncated_at_start=False, transcript_path=str(sbt))
    _rec_inj(sb_slot, 'sy-rej', turn_fp=tfp_sb)
    _append(sbt, _agy_plan(2, _agy_tc(AGY_ID, {'client_session_id': CSID, 'resume': True}, 'id-reconf'), _agy_tc(AGY_SYNC, {}, 'sy-rej')), _agy_gen(3, _ia_bind(UUID, CSID), t1_iso), _agy_gen(4, {'success': False, 'resume_failed': True, 'error': 'session_resolve_miss'}, t2_iso))
    _rec_eq(_agy_pay(sb_slot, sbb), sb_ws, sb_slot, REC_OK)
    nxt_sy = _agy_tc_pay(sb_slot, sbb, AGY_SYNC, {}, 'sy-next')
    assert 'overwrite' not in _decide_agy(nxt_sy)
    conc_slot = 'session_conc'

    def _racier_post(_u, _p, *_a):
        w_res = _run_ob(tmp_path, conc_slot, name='a', mtype='antigravity', harness='antigravity', host_session_id='session.conc', post_json=lambda *_x: {'result': {'success': True, 'uuid': UUID, 'agent_id': 'a', 'client_session_id': CSID, 'is_new': True}})
        assert w_res['status'] == 'ok'
        return {'result': {'success': True, 'uuid': uuid_b, 'agent_id': 'b', 'client_session_id': csid_b, 'is_new': True}}
    conc_res = _run_ob(tmp_path, conc_slot, name='b', mtype='antigravity', harness='antigravity', host_session_id='session_conc', post_json=_racier_post)
    assert conc_res['status'] == 'slot_collision' and 'uuid' not in conc_res
    rw_slot = _s('r49-rw')
    rwb, rwt = _agy_boot(tmp_path, monkeypatch, rw_slot, t0_iso)
    row_a = [_agy_user(1, 'rw'), _agy_run_step(2, _pyt('rw_a')), _agy_out_step(3, t1_iso)]
    _append(rwt, *row_a)
    rw_payload = _agy_ws_json(rw_slot, rwb)
    rw_posts = _run_sent(rw_payload, rw_slot, 'agy', tmp_path)
    assert _to_agy(rw_payload, rw_slot, tmp_path, posts=rw_posts) == S_NONE
    row_b = [_agy_user(1, 'rw'), _agy_run_step(2, _pyt('rw_b')), _agy_out_step(3, t1_iso)]
    assert len('\n'.join((_jd(x) for x in row_b)) + '\n') == len('\n'.join((_jd(x) for x in row_a)) + '\n')
    _wt(rwt, '\n'.join((_jd(x) for x in row_b)) + '\n')
    assert _to_agy(rw_payload, rw_slot, tmp_path, posts=rw_posts) == 'sent'
    _assert_t(rw_posts, 'rw_a', 'rw_b')
    ht_slot = _s('r49-hist-tf')
    ht_tr = _cdx_boot(tmp_path, ht_slot, 'r49_ht.jsonl', None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'orchestrated_resume'})
    _cdx_app(ht_tr, ht_slot, 't-ht1', _cdx_m(ht_slot, 't-ht1', 'bind_session', _cs(), _jd(_bound_ok(UUID, CSID)), t0_iso), _cdx_m(ht_slot, 't-ht1', 'start_session', _fn(), _jd(_new_bind(uuid_b, csid_b)), t1_iso))
    ht_posts = _run_cdx_sent(ht_tr, ht_slot, tmp_path, S_NONE)
    _append(ht_tr, _cdx_start('t-ht2'), _cdx_pyt('ht-c2', 't-ht2', 'post_resume_ok', ht_slot, t4_iso))
    assert _run_cdx(ht_tr, ht_slot, tmp_path, posts=ht_posts) == 'sent'
    _assert_t(ht_posts, 'post_resume_ok')
    ph_scope = 'codex:r49:phantom'
    assert _cls(_pyt('ph'), tmp_path, '/workspace', FAIL1, '1', ph_scope, 100.0)['emit'] == 'test_failed'
    v_ph110 = _cls(_pyt('ph'), tmp_path, '/workspace', slot=ph_scope, now=110.0)
    assert v_ph110['resolved_after_s'] == 10.0
    assert _cls(_pyt('ph'), tmp_path, '/workspace', FAIL1, '1', ph_scope, 90.0)['emit'] == 'test_failed'
    v_ph120 = _cls(_pyt('ph'), tmp_path, '/workspace', slot=ph_scope, now=120.0)
    assert v_ph120['resolved_after_s'] is None
    raw_cli = subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / '_slot_from_stdin.py'), '--raw-host-session-id'], input=_jd({'session_id': 'session+123'}), text=True, capture_output=True, check=True)
    assert raw_cli.stdout.strip() == 'session+123'
    tag_coll = _cdx_inp(bs_slot, CDX_SF, {'summary': 's', 'tags': ['Upper_Tag']})
    tag_dec = _gdec('claude', tag_coll)
    assert tag_dec is not None and tag_dec['hookSpecificOutput']['updatedInput']['tags'] == ['upper-tag'] and ('client_session_id' not in tag_dec['hookSpecificOutput']['updatedInput'])
    c_root = _udir(tmp_path) / to.CURSOR_DIRNAME
    assert all((not p.name.endswith('.json.lock') for p in c_root.iterdir()))

def test_harness_backstop_mint_cutoff_across_turns(tmp_path, monkeypatch):
    from _session_lookup import colliding_slot_owner_for_hook, load_usable_session_for_hook
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = 'bbbbbbbb-5050-4050-8050-505050505050'
    csid_b = 'agent-b5050'
    hb_c_slot = _s('r50-hb-codex')
    hb_c_tr = _cdx_boot(tmp_path, hb_c_slot, 'r50_hbc.jsonl', None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _cdx_app(hb_c_tr, hb_c_slot, 't-hb1', _cdx_m(hb_c_slot, 't-hb1', 'start_session', _fn(), _jd(_new_bind()), t0_iso), _cdx_start('t-hb2'), _cdx_m(hb_c_slot, 't-hb2', 'sync_state', _cs(), _jd({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'verdict': 'proceed'}), t1_iso), _cdx_pyt('hbc-t2', 't-hb2', 'prior_u_turn2', hb_c_slot, t2_iso))
    hbc_posts = _run_cdx_sent(hb_c_tr, hb_c_slot, tmp_path, S_NONE, agent_uuid=uuid_b, client_session_id=csid_b)
    _append(hb_c_tr, _cdx_start('t-hb3'), _cdx_pyt('hbc-t3', 't-hb3', 'new_v_turn3', hb_c_slot, t4_iso))
    assert _run_cdx(hb_c_tr, hb_c_slot, tmp_path, posts=hbc_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [(p['agent_uuid'], p['detail']['targets'], p['detail']['evidence_channel']) for p in hbc_posts] == [(uuid_b, _tf('new_v_turn3'), 'host_transcript')]
    hb_a_slot = _s('r50-hb-agy')
    hbab, hbat = _agy_boot(tmp_path, monkeypatch, hb_a_slot, None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _agy_app(hbat, 1, 't1', *_agy_start_cg(2, _fn(), 'm1', _new_bind(), t0_iso), _agy_user(4, 't2'), *_agy_pyt(5, 'agy_u_turn2', 'c-u', t2_iso))
    hba_posts = _run_agy_sent(hbab, hb_a_slot, tmp_path, S_NONE, agent_uuid=uuid_b, client_session_id=csid_b)
    pg_slot = _s('r50-pg-cut')
    pg_tr = _cdx_tr(tmp_path, 'r50_pg.jsonl')
    pg_cmd = _cdx_pyt('pg-c1', 't-pg1', 'pg_foreign', pg_slot, t2_iso)
    pad_row = _cdx_msg('x' * 1100)
    _cdx_app(pg_tr, pg_slot, 't-pg1', _cdx_m(pg_slot, 't-pg1', 'start_session', _fn(), _jd(_new_bind()), t0_iso), pad_row, pad_row, pg_cmd)
    _patch(monkeypatch, to, 'MAX_GAP_BIND_SCAN_BYTES', 1000)
    for ig_flag in (False, True):
        inv1, st1 = _col_cdx_tr(pg_tr, pg_slot, tmp_path, target_agent_uuid=uuid_b, target_client_session_id=csid_b, refusal_cutoff_ts=_p_ts(t3_iso), is_auto_origin=True, ignore_pre_turn_binds=ig_flag, read_bound=1000)
        assert inv1 == [] and st1.get('cold_gap_scan') is True
        inv2, st2 = _col_cdx(str(pg_tr), pg_slot, st1, home=tmp_path, target_agent_uuid=uuid_b, target_client_session_id=csid_b, refusal_cutoff_ts=_p_ts(t3_iso), is_auto_origin=True, ignore_pre_turn_binds=ig_flag, read_bound=1000)
        assert inv2 == [] and st2.get('cold_gap_scan') is False
    _seed(tmp_path, 'session_123', t0_iso, extra=_hs('session_123'))
    assert colliding_slot_owner_for_hook(_jd({'session_id': 'session.123'})) == 'session_123'
    bs_raw_sid = _cdx_inp('session.123', CDX_BIND, _cs())
    assert _gdec('claude', bs_raw_sid)['hookSpecificOutput']['permissionDecision'] == 'deny'
    _seed(tmp_path, 'owner_dot', t0_iso, extra=_hs('owner.dot'))
    assert load_usable_session_for_hook(tmp_path, _jd({'session_id': 'owner.dot'}))['uuid'] == UUID
    assert colliding_slot_owner_for_hook(_jd({'session_id': 'owner+dot'})) == 'owner.dot'
    gw_slot = _s('r50-gw')
    gwb, gwt = _agy_boot(tmp_path, monkeypatch, gw_slot, t0_iso)
    _agy_app(gwt, 1, 'gw')
    gw_agy = _agy_tc_pay(gw_slot, gwb, AGY_USE, _ut('check_working_state', _kw_d({'agent_uuid': uuid_b})), 'gw-kw')
    assert 'overwrite' not in _decide_agy(gw_agy)
    gw_cl = _cdx_inp(gw_slot, CDX_USE, _ut('check_working_state', _kw_d({'agent_uuid': uuid_b})))
    assert _gdec('claude', gw_cl) is None
    rot_slot = _s('r50-rot')
    rotb, rott = _agy_boot(tmp_path, monkeypatch, rot_slot)
    noid_pl = _agy_splan(_agy_tc('run_command', _cmd_args(_pyt('noid'))))
    noid_g = _agy_sgen(PASS_CMD_OUT)
    _agy_app(rott, 1, 'rot', {**noid_pl, 'step_index': 2}, {**noid_g, 'step_index': 3})
    rot_posts: list[dict] = []
    rot_pay = _agy_ws_json(rot_slot, rotb)
    assert _to_agy(rot_pay, rot_slot, tmp_path, posts=rot_posts) == 'sent'
    _append(rott, {**noid_pl, 'step_index': 4}, {**noid_g, 'step_index': 5})
    assert _to_agy(rot_pay, rot_slot, tmp_path, posts=rot_posts) == 'sent'
    assert len(rot_posts) == 2
    rot_tmp0 = rott.parent / 'transcript.jsonl.rot0'
    _wt_0600(rot_tmp0, _rt(rott))
    rot_tmp0.replace(rott)
    assert _to_agy(rot_pay, rot_slot, tmp_path, posts=rot_posts) == S_NONE
    assert len(rot_posts) == 2
    id_pl = _agy_splan(_agy_tc('run_command', _cmd_args(_pyt('id_rot')), 'dup-id'))
    _append(rott, {**id_pl, 'step_index': 6}, _agy_out_step(7, t1_iso))
    assert _to_agy(rot_pay, rot_slot, tmp_path, posts=rot_posts) == 'sent'
    saved_lines = _rt(rott)
    rot_tmp = rott.parent / 'transcript.jsonl.rot'
    _wt_0600(rot_tmp, saved_lines)
    rot_tmp.replace(rott)
    _append(rott, {**id_pl, 'step_index': 8}, _agy_out_step(9, t2_iso))
    assert _to_agy(rot_pay, rot_slot, tmp_path, posts=rot_posts) == 'sent'
    _assert_t(rot_posts, 'noid', 'noid', 'id_rot', 'id_rot')
    pin_slot = _s('r50-pin')
    _rec_inj(pin_slot, 'call_1', turn_fp='tfp-1', pinned=True)
    _rec_inj(pin_slot, 'call_1', csid=csid_b, turn_fp='tfp-2', pinned=False)
    pin_recs = _load_inj(pin_slot)
    assert [(r['turn_fp'], r['csid'], bool(r.get('pinned'))) for r in pin_recs] == [('tfp-1', CSID, True), ('tfp-2', csid_b, False)]

def test_nested_kwargs_proof_conflict_detection_across_hosts(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    uuid_b = 'bbbbbbbb-5151-4151-8151-515151515151'
    csid_b = 'agent-b5151'
    kw_slot = _s('r51-kw-mint')
    kwb, kwt = _agy_boot(tmp_path, monkeypatch, kw_slot, t0_iso)
    _agy_app(kwt, 1, 'kw')
    kw_agy_dup = _agy_pay(kw_slot, kwb, tc=_agy_tc(AGY_START, _kw_d(_fn())))
    _agy_deny(kw_agy_dup)
    kw_agy_ho = _agy_pay(kw_slot, kwb, tc=_agy_tc(AGY_START, _kw_d(_fn(UUID, 'explicit'))))
    _agy_allow(kw_agy_ho)
    kw_cl_dup = _cdx_inp(kw_slot, CDX_START, _kw_d(_fn()))
    assert _gdec('claude', kw_cl_dup)['hookSpecificOutput']['permissionDecision'] == 'deny'
    kw_cl_ho = _cdx_inp(kw_slot, CDX_START, _kw_d(_fn(UUID, 'explicit')))
    assert _gdec('claude', kw_cl_ho) is None
    for outer_flag in ({'credentials_withheld': True}, {'archived': True}):
        env_txt = _jd({**outer_flag, 'result': _new_bind(uuid_b, csid_b)})
        cand_env = _parse_ob(env_txt)
        assert cand_env is not None and cand_env['_non_binding'] is True
        assert _res_cur([(cand_env, {'tool': 'start_session'})], {}, True, 's') == (None, False)
        parsed_vb = _p_bind_lines(env_txt, tool_hint='start_session')
        assert parsed_vb is None or parsed_vb.get('_non_binding') is True
        assert _app_bind(parsed_vb, 'start_session', '', uuid_b, csid_b, False)[3] is False
    st_slot = _s('r51-stale-rec')
    st_ws = _mkdir(tmp_path / 'st_ws')
    stb, stt = _agy_boot(tmp_path, monkeypatch, st_slot, t0_iso)
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2048)
    _rec_inj(st_slot, 'call_1', turn_fp='tfp-turn-1', last_step=2)
    _agy_app(stt, 1, 't2', _agy_pmsg(2, 'y' * 4096), *_agy_sync_cg(10, {}, 'call_1', _dead_bind(), t1_iso))
    assert _recover_status(_agy_pay(st_slot, stb), st_ws, st_slot) != REC_OK
    st_cached = _usess(tmp_path, st_slot)
    assert st_cached.get('prior_process') is not True
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    crw_slot = _s('r51-codex-rw')
    crw_tr = _cdx_boot(tmp_path, crw_slot, 'r51_crw.jsonl')
    crw_c1 = _cdx_pyt('crw-1', 't-crw1', 'crw_a', crw_slot, t0_iso)
    pad_a = _cdx_msg('a' * 320)
    rows_orig = [*_cdx_head(crw_slot, 't-crw1'), pad_a, crw_c1]
    _append(crw_tr, *rows_orig)
    crw_posts = _run_cdx_sent(crw_tr, crw_slot, tmp_path)
    rows_rw = [*_cdx_head(crw_slot, 't-crw1'), _cdx_m(crw_slot, 't-crw1', 'start_session', _fn(), _jd(_new_bind(uuid_b, csid_b)), t1_iso), crw_c1, _cdx_pyt('crw-2', 't-crw1', 'crw_b', crw_slot, t2_iso)]
    _wt(crw_tr, '\n'.join((_jd(x) for x in rows_rw)) + '\n')
    assert _run_cdx(crw_tr, crw_slot, tmp_path, posts=crw_posts) == S_NONE
    _assert_t(crw_posts, 'crw_a')
    eq_raw = 'session.5151'
    eq_san = 'session_5151'
    _seed(tmp_path, eq_san, extra=_hs(eq_raw))
    eqb, eqt = _agy_tr(tmp_path, monkeypatch, eq_raw)
    _agy_app(eqt, 1, 'eq', *_agy_pyt(2, 'eq_once', 'eq-1', t1_iso))
    eq_posts = _run_sent(_agy_ws(eq_raw, eqb), eq_san, 'agy', tmp_path)
    assert _to_agy({'conversationId': eq_raw, 'session_id': eq_raw, 'artifactDirectoryPath': str(eqb), 'workspacePaths': ['/workspace']}, eq_raw, tmp_path, posts=eq_posts) == S_NONE
    assert len(eq_posts) == 1
    gw_bs_agy = _agy_tc_pay(kw_slot, kwb, AGY_USE, _kw_d(_ut('bind_session', _cs(csid_b))))
    assert _decide_agy(gw_bs_agy) == {'decision': 'allow'}
    gw_bs_cl = _cdx_inp(kw_slot, CDX_USE, _ut('bind_session', _cs(csid_b)))
    assert _gdec('claude', gw_bs_cl) is None
    sp_slot = _s('r51-sp-idname')
    sp_ws = _mkdir(tmp_path / 'sp_ws')
    spb, spt = _agy_tr(tmp_path, monkeypatch, sp_slot)
    _agy_app(spt, 1, 'sp', *_agy_id_cg(2, {'name': 'NewName'}, 'id-nm', f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spb}/.system_generated/steps/99/output.txt."), *_agy_pyt(4, 'after_spilled_name', 'c-sp', t1_iso))
    _rec_eq(_agy_pay(sp_slot, spb), sp_ws, sp_slot, REC_INC)
    _seed(tmp_path, sp_slot)
    sp_posts = _run_agy_sent(spb, sp_slot, tmp_path, S_NONE)
    tk_slot = 'takeover_51'
    _seed(tmp_path, tk_slot, extra={'host_session_id': 'takeover.51', 'prior_process': True, 'prior_process_reason': SRV_REJ, 'onboard_origin': HB_ORIG, 'cache_bound_at': t0_iso})
    subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'set', 'session', '--workspace', str(tmp_path), '--slot', tk_slot, '--merge', '--stamp'], input=_jd({'uuid': uuid_b, 'client_session_id': csid_b, 'host_session_id': 'takeover+51', 'slot': tk_slot, 'schema_version': 2, 'continuity_token': ''}), text=True, check=True)
    tk_after = _usess(tmp_path, tk_slot)
    assert tk_after.get('prior_process') is not True and 'onboard_origin' not in tk_after and (tk_after['host_session_id'] == 'takeover+51')

def test_legacy_slotless_cache_and_punctuation_slot_isolation(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    uuid_b = 'bbbbbbbb-5252-4252-8252-525252525252'
    csid_b = 'agent-b5252'
    leg_cache = {'slot': 'session.52', 'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2}
    leg_writes: list[dict] = []
    leg_res = oh.run_onboard(server_url=DEAD_URL, agent_name='b', model_type='codex', workspace=tmp_path, slot='session+52', read_cache=lambda _w, _s=None: dict(leg_cache), write_cache=lambda _w, d, _s=None: leg_writes.append(d), post_json=lambda *_a: {'result': {'success': True, 'uuid': uuid_b, 'agent_id': 'b', 'client_session_id': csid_b, 'is_new': True}})
    assert leg_res['status'] == 'slot_collision' and leg_writes == []
    c_dot = 'conv.5252'
    c_und = 'conv_5252'
    dotb, dott = _agy_tr(tmp_path, monkeypatch, c_dot)
    undb, undt = _agy_tr(tmp_path, monkeypatch, c_und)
    _agy_app(dott, 1, 'd', *_agy_pyt(2, 'disabled_dot', 'dc1', t0_iso))
    _agy_app(undt, 1, 'u')
    _seed(tmp_path, c_und, extra=_hs(c_dot))
    _out_env(monkeypatch, 'off')
    assert _to_agy(_agy_ws(c_dot, dotb), c_und, tmp_path) == 'skip_disabled'
    _out_env(monkeypatch, 'on')
    _seed(tmp_path, c_und, uuid=uuid_b, csid=csid_b, extra=_hs(c_und))
    assert _run_agy(undb, c_und, tmp_path, sender=lambda *_a: 'ok', agent_uuid=uuid_b, client_session_id=csid_b) == S_NONE
    _seed(tmp_path, c_und, extra=_hs(c_dot))
    dot_posts = _run_sent(_agy_ws(c_dot, dotb), c_und, 'agy', tmp_path, S_NONE)
    assert dot_posts == []
    rn_slot = _s('r52-run-name')
    rnb, rnt = _agy_tr(tmp_path, monkeypatch, rn_slot)
    _seed(tmp_path, rn_slot)
    _agy_app(rnt, 1, 'rn', *_agy_id_cg(2, {'name': 'NewName'}, 'idn', '', status='RUNNING'), *_agy_pyt(4, 'after_running_name', 'crn', t1_iso))
    assert _insp_agy(_agy_pay(rn_slot, rnb)).corrupt_or_gapped is True
    _agy_none(rnb, rn_slot, tmp_path)
    kw2_slot = _s('r52-kw2-sub')
    kw2_tr = _cdx_boot(tmp_path, kw2_slot, 'r52_kw2.jsonl')
    _cdx_app(kw2_tr, kw2_slot, 't-kw2', _cdx_m(kw2_slot, 't-kw2', 'start_session', _kw_d(_kw_d(_fn(reason='subagent'))), _jd(_new_bind(uuid_b, csid_b)), t1_iso), _cdx_pyt('kw2-c', 't-kw2', 'after_kw2_sub', kw2_slot, t2_iso))
    kw2_posts = _assert_cdx_t(kw2_tr, kw2_slot, tmp_path, 'after_kw2_sub')
    rt_slot = _s('r52-retry-intx')
    rtb, rtt = _agy_tr(tmp_path, monkeypatch, rt_slot)
    _seed(tmp_path, rt_slot, t0_iso)
    _agy_app(rtt, 1, 'rt', *_agy_start_cg(2, _fn(), 'm-rt', _new_bind(), t0_iso), _agy_run_step(4, _pyt('retry_intx'), 'c-rt'), _agy_gen(5, f'Completed At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    rt_pay = _agy_ws_json(rt_slot, rtb)
    rt_posts: list[dict] = []
    assert _to_agy(rt_pay, rt_slot, tmp_path, sender=lambda *_a: 'retryable_failure') == S_PFAIL
    assert _to_agy(rt_pay, rt_slot, tmp_path, posts=rt_posts) == 'sent'
    _assert_t(rt_posts, 'retry_intx')
    cx_gw_bad = _cdx_inp(kw2_slot, CDX_USE, _ut('sync_state', _cs(csid_b)))
    assert _gdec('codex', cx_gw_bad)['hookSpecificOutput']['permissionDecision'] == 'deny'
    cx_gw_ok = _cdx_inp(kw2_slot, CDX_USE, _ut('sync_state'))
    assert _gdec('codex', cx_gw_ok) is None
    _delenv(monkeypatch, 'UNITARES_OPERATOR_TOKEN')
    _setenv(monkeypatch, 'XDG_CONFIG_HOME', str(tmp_path / 'empty-xdg'))
    cfg_sec = tmp_path / '.config' / 'cirwel' / 'secrets.env'
    cfg_sec.parent.mkdir(parents=True, exist_ok=True)
    _wt_0600(cfg_sec, 'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n')
    assert to.resolve_operator_token(tmp_path) == 'cfg-fallback-tok'

def test_use_tool_two_view_forwarding_and_clear_session_sidecars(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5353-4353-8353-535353535353'
    csid_b = 'agent-b5353'
    gw_slot = _s('r53-gw-tok')
    gwb, gwt = _agy_boot(tmp_path, monkeypatch, gw_slot, t0_iso)
    _agy_app(gwt, 1, 'gw')
    agy_gw_tok = _agy_tc_pay(gw_slot, gwb, AGY_USE, {'tool_name': 'sync_state', 'continuity_token': 'tok-foreign', 'arguments': {}})
    _agy_deny(agy_gw_tok)
    for h_name in ('claude', 'codex'):
        h_gw_tok = _cdx_inp(gw_slot, CDX_USE, {'tool_name': 'sync_state', 'continuity_token': 'tok-foreign', 'arguments': {}})
        assert _gdec(h_name, h_gw_tok)['hookSpecificOutput']['permissionDecision'] == 'deny'
    fg_slot = _s('r53-agy-fgov')
    fgb, fgt = _agy_boot(tmp_path, monkeypatch, fg_slot, None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _agy_app(fgt, 1, 't1', *_agy_sync_cg(2, _cs(), 'g1', {'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}, t1_iso), *_agy_pyt(4, 'pre_fgov', 'c-old', t2_iso))
    fg_pay = _agy_ws_json(fg_slot, fgb)
    fg_posts = _run_sent(fg_pay, fg_slot, 'agy', tmp_path, S_NONE, agent_uuid=uuid_b, client_session_id=csid_b)
    _agy_app(fgt, 6, 't2', *_agy_pyt(7, 'post_fgov', 'c-new', t4_iso))
    assert _to_agy(fg_pay, fg_slot, tmp_path, posts=fg_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    _assert_t(fg_posts, 'post_fgov')
    rw_slot = _s('r53-rw-retry')
    rw_tr = _cdx_boot(tmp_path, rw_slot, 'r53_rw.jsonl')
    rw_c1 = _cdx_pyt('rw-1', 't-rw', 'rw1', rw_slot, t0_iso)
    rw_c2 = _cdx_pyt('rw-2', 't-rw', 'rw2', rw_slot, t2_iso)
    rw_pad = _cdx_msg('p' * 320)
    _cdx_app(rw_tr, rw_slot, 't-rw', rw_pad, rw_c1, rw_c2)
    rw_pay = _cdx_pay_json(rw_slot, rw_tr)
    rw_posts: list[dict] = []

    def _one_then_fail(_u, _t, b):
        if not rw_posts:
            rw_posts.append(b)
            return 'ok'
        return 'retryable_failure'
    assert _to_cdx(rw_pay, rw_slot, tmp_path, sender=_one_then_fail) == 'partial_failed'
    rw_cur_st = _ccur(tmp_path, rw_slot)
    assert rw_cur_st.get('cursor_prefix_sha256')
    rw_rows_forged = [*_cdx_head(rw_slot, 't-rw'), _cdx_m(rw_slot, 't-rw', 'start_session', _fn(), _jd(_new_bind(uuid_b, csid_b)), t1_iso), rw_c1, rw_c2]
    _wt(rw_tr, '\n'.join((_jd(x) for x in rw_rows_forged)) + '\n')
    assert _to_cdx(rw_pay, rw_slot, tmp_path, posts=rw_posts) == S_NONE
    _assert_t(rw_posts, 'rw1')
    leg_san = 'leg_53'
    _seed(tmp_path, leg_san, t0_iso, extra={'slot': 'leg.53'})
    _ucache(tmp_path, leg_san).write_text(_ucache(tmp_path, leg_san).read_text(encoding='utf-8'), encoding='utf-8')
    sc_proc = subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'set', 'session', '--workspace', str(tmp_path), '--slot', 'leg+53', '--merge', '--stamp'], input=_jd({'uuid': uuid_b, 'client_session_id': csid_b, 'slot': 'leg+53', 'schema_version': 2, 'continuity_token': ''}), text=True, capture_output=True)
    assert sc_proc.returncode == 4 and 'NameError' not in sc_proc.stderr
    legb, legt = _agy_tr(tmp_path, monkeypatch, 'leg+53')
    _agy_app(legt, 1, 'hi', *_agy_start_cg(2, _fn(), 'lm1', _new_bind(uuid_b, csid_b), t1_iso))
    _rec_eq(_agy_pay('leg+53', legb), tmp_path, leg_san, REC_NO)
    assert _usess(tmp_path, leg_san)['uuid'] == UUID
    gw_tx_slot = _s('r53-0664')
    gtxb, gtxt = _agy_tr(tmp_path, monkeypatch, gw_tx_slot)
    _agy_app(gtxt, 1, 'm')
    gtxt.chmod(436)
    mk_path = _mint_mk(gw_tx_slot)
    _write_json(mk_path, {'ts': _time.time() - 3600.0})
    assert she._has_fresh_agy_turn_mint_marker(gw_tx_slot) is False and (not mk_path.exists())
    _write_json(mk_path, {'ts': _time.time()})
    _rec_eq(_agy_pay(gw_tx_slot, gtxb), tmp_path, gw_tx_slot, REC_INC)
    assert not mk_path.exists()
    lk_cpath = _cpath(tmp_path, 'r53-lock-slot', 'codex')
    lk_file = lk_cpath.parent / f'.{lk_cpath.stem}.lck'
    lk_cpath.parent.mkdir(parents=True, exist_ok=True)
    _wt(lk_file, '')
    old_40d = _time.time() - 40.0 * 86400.0
    os.utime(lk_file, (old_40d, old_40d))
    with to._state_lock(lk_cpath):
        to._prune_stale_cursor_files(lk_cpath.parent)
        assert lk_file.exists()
    pr_slot = _s('r53-prompt-rot')
    prb, prt = _agy_boot(tmp_path, monkeypatch, pr_slot)
    _agy_app(prt, 1, 'run it', *_agy_pyt(2, 'pr_rot', 'pr-c1', t1_iso))
    pr_pay = _agy_ws_json(pr_slot, prb)
    pr_posts = _run_sent(pr_pay, pr_slot, 'agy', tmp_path)
    pr_rot_tmp = prt.with_suffix('.rot')
    _append(pr_rot_tmp, {'step_index': 1, 'type': 'USER_INPUT', 'user_input': 'run it', 'completed_at': t1_iso, 'status': 'DONE'}, *_agy_pyt(2, 'pr_rot', 'pr-c1', t1_iso))
    os.chmod(pr_rot_tmp, 384)
    pr_rot_tmp.replace(prt)
    assert _to_agy(pr_pay, pr_slot, tmp_path, posts=pr_posts) == S_NONE
    assert len(pr_posts) == 1
    pgov_tr = _cdx_tr(tmp_path, 'r53_pgov.jsonl')
    _cdx_app(pgov_tr, 'pgov-53', 't-pg', _cdx_ri_raw({'type': 'mcp_tool_call', 'call_id': 'call-pg1', 'server': GOV_SRV, 'name': 'sync_state', 'arguments': _cs('secret-raw-csid-53')}))
    _, pgov_st = _col_cdb(pgov_tr, 'pgov-53', tmp_path)
    assert 'secret-raw-csid-53' not in _jd(pgov_st) and pgov_st['pending_codex_gov_calls']['call-pg1']['exp_csid_sha'] == to._csid_sha('secret-raw-csid-53')
    _rec_inj(pr_slot, 'c1')
    assert _inj_path(pr_slot).exists() and _cpath(tmp_path, pr_slot, 'agy').exists()
    subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(tmp_path), '--slot', pr_slot], check=True)
    assert not _inj_path(pr_slot).exists() and (not _cpath(tmp_path, pr_slot, 'agy').exists())
    bd_slot = _s('r53-bdef')
    bd_tr = _cdx_boot(tmp_path, bd_slot, 'r53_bdef.jsonl')
    _cdx_app(bd_tr, bd_slot, 't-bd', _cdx_pyt('bd-1', 't-bd', 'bdef', bd_slot, t1_iso))
    bd_pay = _cdx_pay_json(bd_slot, bd_tr)
    assert _to_cdx(bd_pay, bd_slot, tmp_path, deadline=time.monotonic() + 0.05) == S_BUD
    wh_txt = (to._analysis_dir(tmp_path) / WH_NAME).read_text(encoding='utf-8')
    assert '"kind": "budget_deferred"' in wh_txt and '"suppress_reason": "helper_budget_deferred_for_retry"' in wh_txt

def test_codex_pre_cutoff_clear_and_non_eviction_positive_untaint(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5454-4454-8454-545454545454'
    csid_b = 'agent-b5454'
    c1_slot = _s('r54-cdx-fgov')
    c1_tr = _cdx_boot(tmp_path, c1_slot, 'r54_c1.jsonl', None, uuid=uuid_b, csid=csid_b, extra={'cache_bound_at': t3_iso, 'onboard_origin': HB_ORIG})
    _cdx_app(c1_tr, c1_slot, 't-c1', _cdx_pyt('c1-pre', 't-c1', 'before_fgov', c1_slot, t1_iso), _cdx_m(c1_slot, 't-c1', 'sync_state', _cs(), _jd({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), t2_iso))
    _cdx_none(c1_tr, c1_slot, tmp_path, agent_uuid=uuid_b, client_session_id=csid_b)
    diag_txt = f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{uuid_b}", "client_session_id": "{csid_b}"}}'
    assert _parse_ob(diag_txt) is None and _p_bind_lines(diag_txt) is None
    diag_lines = f'Failed to reach server.\n{{"agent_uuid": "{uuid_b}", "client_session_id": "{csid_b}"}}'
    assert _parse_ob(diag_lines) is None and _p_bind_lines(diag_lines) is None
    other_slot = 'other-slot-54'
    _seed(tmp_path, other_slot)
    _rec_inj(other_slot, 'o1')
    other_cur = _cpath(tmp_path, other_slot, 'codex')
    other_cur.parent.mkdir(parents=True, exist_ok=True)
    _wt(other_cur, '{}')
    ws_54 = tmp_path / 'ws54'
    _udir(ws_54).mkdir(parents=True, exist_ok=True)
    _write_json(_udir(ws_54) / 'session-one_slot.json', _hs(other_slot))
    subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(ws_54), '--slot', 'one_slot'], check=True)
    assert _inj_path(other_slot).exists() and other_cur.exists()
    ro_slot = _s('r54-roll-evict')
    rob, rot = _agy_boot(tmp_path, monkeypatch, ro_slot, t0_iso)
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2048)
    _rec_inj(ro_slot, 'sy-ro', turn_fp='tfp-orig', last_step=3)
    _agy_app(rot, 1, 'go', _agy_pmsg(2, 'x' * 4096), _agy_gen(3, 'ok'), *_agy_sync_cg(4, {}, 'sy-ro', _dead_bind(), t1_iso))
    ro_info = _insp_agy(_agy_pay(ro_slot, rob))
    assert ro_info.refusal_steps and ro_info.refusal_steps[0]['observed_injected_csid'] == CSID
    _patch(monkeypatch, she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    for ao_cmd in ('pytest -o addopts=--collect-only tests/', 'pytest -o=addopts=--collect-only tests/', "pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
        ao_v = _cls(ao_cmd, tmp_path, '/workspace', '1 error in 0.1s\n', '2', 'cdx:r54:ao')
        assert ao_v['emit'] == 'none'
    bad_bs = {'conversationId': 'c1', 'session_id': 'c2', 'toolCall': _agy_tc('call_mcp_tool', {'ServerName': 'unitares-governance', 'ToolName': 'bind_session', 'Arguments': 'not JSON'})}
    _agy_deny(bad_bs)
    ho_slot = _s('r54-ho-untaint')
    ho_tr = _cdx_boot(tmp_path, ho_slot, 'r54_ho.jsonl', t0_iso)
    ho_c_mid = _cdx_pyt('ho-mid', 't-ho', 'while_tainted', ho_slot, t2_iso)
    _cdx_app(ho_tr, ho_slot, 't-ho', _cdx_m(ho_slot, 't-ho', 'start_session', _fn(UUID, 'explicit'), _jd(_new_bind(uuid_b, csid_b)), t1_iso), ho_c_mid, _cdx_m(ho_slot, 't-ho', 'sync_state', {}, _jd({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), t3_iso), _cdx_pyt('ho-aft', 't-ho', 'after_untaint', ho_slot, t4_iso))
    ho_posts = _assert_cdx_t(ho_tr, ho_slot, tmp_path, 'after_untaint')
    assert '"kind": "foreign_tainted"' in (to._analysis_dir(tmp_path) / WH_NAME).read_text(encoding='utf-8')
    pid_tr = _cdx_tr(tmp_path, 'r54_pid.jsonl')
    _cdx_app(pid_tr, 'pid-54', 't-pid', _cdx_ri_raw({'type': 'mcp_tool_call', 'call_id': 'call-bs54', 'server': GOV_SRV, 'name': 'bind_session', 'arguments': _cs('secret-bind-csid-54')}))
    _, pid_st = _col_cdb(pid_tr, 'pid-54', tmp_path)
    assert 'secret-bind-csid-54' not in _jd(pid_st) and pid_st['pending_codex_id_calls']['call-bs54']['requested_csid_sha'] == to._csid_sha('secret-bind-csid-54')
    assert sb.flatten_kwargs(_kw_d('')) == {} and sb.flatten_kwargs(_kw_d(None)) == {}
    assert she._flatten_onboard_tool_args(_kw_d('')) == {}
    kw_e_cl = _cdx_inp(ho_slot, CDX_SYNC, _kw_d(''))
    assert _gdec('claude', kw_e_cl)['hookSpecificOutput']['updatedInput']['client_session_id'] == CSID

def test_conflicting_vendor_ids_blank_kwargs_and_prose_json_rejection(tmp_path, monkeypatch):
    from _session_lookup import load_usable_session_for_hook
    _env_cd(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 40, 20)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5555-4555-8555-555555555555'
    csid_b = 'agent-b5555'
    _seed(tmp_path, 'cf-a', t0_iso, extra=_hs('cf-a'))
    cf_raw = _jd({'session_id': 'cf-a', 'conversationId': 'cf-b', 'tool_name': CDX_SYNC, 'tool_input': {}})
    assert load_usable_session_for_hook(tmp_path, cf_raw) == {} and gci._decide('codex', json.loads(cf_raw), cf_raw) is None
    kw_slot = _s('r55-cdx-kw')
    kw_tr = _cdx_boot(tmp_path, kw_slot, 'r55_kw.jsonl')
    _cdx_app(kw_tr, kw_slot, 't-kw55', _cdx_m(kw_slot, 't-kw55', 'bind_session', {'client_session_id': csid_b, 'kwargs': ''}, _jd(_bound_ok(uuid_b, csid_b)), t1_iso), _cdx_pyt('kw55-c', 't-kw55', 'after_kw_bs', kw_slot, t2_iso))
    assert _run_cdx(kw_tr, kw_slot, tmp_path, sender=lambda *_a: 'ok') == S_NONE
    gw_slot = _s('r55-gw')
    gwb, gwt = _agy_boot(tmp_path, monkeypatch, gw_slot, t0_iso)
    _agy_app(gwt, 1, 'gw')
    gw_bare_id = _agy_tc_pay(gw_slot, gwb, AGY_USE, {'tool_name': 'identity', 'agent_uuid': uuid_b, 'arguments': {}})
    _agy_deny(gw_bare_id)
    gw_empty_inner = _agy_tc_pay(gw_slot, gwb, AGY_USE, {'tool_name': 'start_session', 'client_session_id': CSID, 'arguments': _cs('')})
    _agy_deny(gw_empty_inner)
    unb_slot = _s('r55-unb-gw')
    unb_ws = _mkdir(tmp_path / 'unb55_ws')
    unbb, unbt = _agy_tr(tmp_path, monkeypatch, unb_slot)
    _agy_app(unbt, 1, 'who', *_agy_cg(2, AGY_USE, {'tool_name': 'identity', 'agent_uuid': uuid_b, 'arguments': {}}, 'ug1', _ia_bind(uuid_b, csid_b), t1_iso))
    _rec_eq(_agy_pay(unb_slot, unbb), unb_ws, unb_slot, REC_NO)
    assert _cdx_ro_id('use_tool', {'tool_name': 'identity', 'agent_uuid': uuid_b, 'arguments': {}}, server_hint=GOV_SRV) is True
    st_slot = _s('r55-run-next')
    stb, stt = _agy_boot(tmp_path, monkeypatch, st_slot)
    st_pay = _agy_ws_json(st_slot, stb)
    _agy_app(stt, 1, 't1', *_agy_id_cg(2, {'name': 'Peer'}, 'rn1', '', status='RUNNING'))
    assert _to_agy(st_pay, st_slot, tmp_path, sender=lambda *_a: 'ok') == S_NONE
    _agy_app(stt, 4, 't2', *_agy_pyt(5, 'next_turn_ok', 'c-t2', t2_iso))
    st_posts = _run_sent(st_pay, st_slot, 'agy', tmp_path)
    _assert_t(st_posts, 'next_turn_ok')
    _rec_inj('review_demo', 'rd1')
    rd_cur = _cpath(tmp_path, 'review_demo', 'agy')
    rd_cur.parent.mkdir(parents=True, exist_ok=True)
    _wt(rd_cur, '{}')
    dot_cur = _cpath(tmp_path, 'review.demo', 'agy')
    _wt(dot_cur, '{}')
    subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(tmp_path), '--slot', 'review.demo'], check=True)
    assert not dot_cur.exists() and rd_cur.exists() and _inj_path('review_demo').exists()
    nb_slot = _s('r55-nonbind')
    nb_tr = _cdx_boot(tmp_path, nb_slot, 'r55_nb.jsonl')
    _cdx_app(nb_tr, nb_slot, 't-nb55', _cdx_m(nb_slot, 't-nb55', 'bind_session', _cs(csid_b), _jd({'success': True, 'archived': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b}), t1_iso), _cdx_pyt('nb55-c', 't-nb55', 'after_arch_bs', nb_slot, t3_iso))
    nb_posts: list[dict] = []
    assert _run_cdx(nb_tr, nb_slot, tmp_path, posts=nb_posts) == 'sent' and _targets(nb_posts) == _t('after_arch_bs')

def test_group_writable_two_stops_codex_rebind_and_slot_guards(tmp_path, monkeypatch):
    _env(tmp_path, monkeypatch, pid=True)
    _, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    gw_slot = _u4('e5600001')
    gw_brain, gw_tr = _agy_tr(tmp_path, monkeypatch, gw_slot)
    _agy_app(gw_tr, 0, 'hi', *_agy_start_cg(1, {'force_new': True}, 'c-gw', _new_bind(), t1_iso))
    os.chmod(gw_tr, 436)
    gw_pay = _agy_p(gw_slot, gw_brain, tmp_path)
    _rec_eq(gw_pay, tmp_path, gw_slot, REC_INC)
    _rec_eq(gw_pay, tmp_path, gw_slot, REC_INC)
    start_calls: list[dict] = []

    class _BackstopProbeHandler(http.server.BaseHTTPRequestHandler):

        def do_POST(self) -> None:
            ln = int(self.headers.get('Content-Length', '0'))
            raw = self.rfile.read(ln).decode('utf-8')
            if '"onboard"' in raw or '"start_session"' in raw:
                start_calls.append(json.loads(raw))
            resp = b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}'
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        def log_message(self, *_a) -> None:
            return
    srv = http.server.HTTPServer(('127.0.0.1', 0), _BackstopProbeHandler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        hook_env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin:/usr/local/bin'), 'HOME': str(tmp_path), 'PWD': str(tmp_path), 'ANTIGRAVITY_APP_DATA_DIR': str(tmp_path / 'agy-app'), 'UNITARES_SERVER_URL': f'http://127.0.0.1:{srv.server_address[1]}', 'UNITARES_AUTO_ONBOARD': 'on', 'UNITARES_TEST_OUTCOMES': 'off', 'UNITARES_CHECKIN_LOG': str(tmp_path / 'checkins.log')}
        gw_pay_s = _jd(gw_pay)
        for _ in range(2):
            proc = _run_hook('post-stop', '--host', 'agy', env=hook_env, cwd=tmp_path, inp=gw_pay_s, check=False)
            assert proc.returncode == 0, proc.stderr
        assert start_calls == []
        ok_bs_slot = _u4('e5600009')
        ok_bs_brain, ok_bs_tr = _agy_tr(tmp_path, monkeypatch, ok_bs_slot)
        _agy_app(ok_bs_tr, 0, 'hi')
        ok_proc = _run_hook('post-stop', '--host', 'agy', env=hook_env, cwd=tmp_path, inp=_jd(_agy_p(ok_bs_slot, ok_bs_brain, tmp_path)), check=False)
        assert ok_proc.returncode == 0, ok_proc.stderr
        assert len(start_calls) == 1 and start_calls[0].get('name') == 'onboard'
    finally:
        srv.shutdown()
        srv.server_close()
    cdx_slot = _u4('e5600002')
    _seed(tmp_path, cdx_slot, t0_iso)
    direct_data = {'session_id': cdx_slot, 'cwd': str(tmp_path), 'tool_name': CDX_SF, 'tool_input': {'summary': 's', 'client_session_id': CSID_B}}
    dec_direct = _gdec('codex', direct_data)
    assert dec_direct is not None
    assert dec_direct['hookSpecificOutput']['permissionDecision'] == 'deny'
    out_dir = _udir(tmp_path) / 'test-outcomes'
    out_dir.mkdir(mode=448, parents=True, exist_ok=True)
    os.chmod(out_dir, 448)
    stale_cur_tmp = out_dir / f".cursor-{'99aa11bb' * 4}.json.123.456.tmp"
    _wt(stale_cur_tmp, 'partial')
    unrelated_tmp = out_dir / 'tmp99aa11bb.tmp'
    _wt(unrelated_tmp, 'foreign-app')
    user_cur_cfg = out_dir / 'cursor-settings.json'
    _wt(user_cur_cfg, '{}')
    user_cur_tmp = out_dir / '.cursor-custom.tmp'
    _wt(user_cur_tmp, 'keep')
    old_ts = time.time() - (to.CURSOR_RETENTION_S + 7200)
    for p_old in (stale_cur_tmp, unrelated_tmp, user_cur_cfg, user_cur_tmp):
        os.utime(p_old, (old_ts, old_ts))
    to._prune_stale_cursor_files(out_dir, now=time.time())
    assert not stale_cur_tmp.exists()
    assert unrelated_tmp.exists() and user_cur_cfg.exists() and user_cur_tmp.exists()
    ri_slot = _u4('e5600003')
    ri_tr = _cdx_boot(tmp_path, ri_slot, 'r56_ri.jsonl', t0_iso)
    _cdx_app(ri_tr, ri_slot, 't-ri', _cdx_pyt('c-ri-ok', 't-ri', 'ri_ok', ri_slot, t0_iso), cwd=tmp_path, ts=t0_iso)
    _assert_cdx_t(ri_tr, ri_slot, tmp_path, 'ri_ok')
    _append(ri_tr, _cdx_ri_call(t1_iso, 'call-ri-bind', 'bind_session', _cs(CSID_B)), _cdx_ri_out(t2_iso, 'call-ri-bind', {'bound': True, 'agent_uuid': UUID_B, 'client_session_id': CSID_B}), _cdx_pyt('c-ri-after', 't-ri', 'ri_foreign', ri_slot, t3_iso))
    ri_posts = _run_cdx_sent(ri_tr, ri_slot, tmp_path, S_NONE)
    assert ri_posts == [] and _ccur(tmp_path, ri_slot)['foreign_tainted'] is True
    leg_ws = tmp_path / 'leg_ws'
    for base_d in (_udir(tmp_path), _udir(leg_ws)):
        base_d.mkdir(parents=True, exist_ok=True)
        lf = base_d / 'session-session_1.json'
        _write_0600(lf, _srec('session_1', UUID, CSID))
    assert sl.load_session_for_hook(leg_ws, '{"session_id":"session_1"}').get('uuid') == UUID
    assert _auth_sess(leg_ws, '{"session_id":"session_1"}').get('uuid') == UUID
    assert _coll_owner('{"session_id":"session_1"}') == ''
    for colliding_sid in ('session.1', 'session+1'):
        raw_in = _jd({'session_id': colliding_sid})
        assert sl.load_session_for_hook(leg_ws, raw_in) == {}
        assert _auth_sess(leg_ws, raw_in) == {}
        assert _coll_owner(raw_in) == 'session_1'
    clr_ws = tmp_path / 'clr_ws'
    _udir(clr_ws).mkdir(parents=True, exist_ok=True)
    plus_cache = _ucache(clr_ws, 'review+demo')
    _write_0600(plus_cache, _srec('review+demo', UUID, CSID, host_session_id='review+demo'))
    dot_inj = _inj_path('review.demo')
    _rec_inj('review.demo', 'c-dot-clr')
    assert dot_inj.exists()
    assert sc.list_session_slots(clr_ws)[0]['slot'] == 'review_demo'
    clr_proc = subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(clr_ws), '--slot', 'review.demo'], env=_henv(tmp_path), text=True, capture_output=True, timeout=10, check=False)
    assert clr_proc.returncode == 1
    assert 'review+demo' in clr_proc.stderr
    assert plus_cache.exists()
    assert not dot_inj.exists()
    nested_sub = {'force_new': True, 'spawn_reason': '', 'kwargs': _jd({'parent_agent_id': UUID, 'spawn_reason': 'subagent'})}
    assert _cdx_ob_m('start_session', nested_sub, server_hint=GOV_SRV) is None
    nested_drv = {'force_new': True, 'spawn_reason': 'subagent', 'kwargs': _jd({'parent_agent_id': UUID, 'spawn_reason': 'compaction'})}
    meta_drv = _cdx_ob_m('start_session', nested_drv, server_hint=GOV_SRV)
    assert meta_drv is not None
    assert meta_drv['tool'] == 'start_session'
    arr_hdr = f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n\n' + _jd([_txt_blk(_ok_bind())])
    parsed_arr = _parse_ob(arr_hdr)
    assert parsed_arr is not None
    assert parsed_arr['uuid'] == UUID
    assert parsed_arr['client_session_id'] == CSID
    assert sb.canonical_inner_tool_name(AGY_SYNC) == 'sync_state'
    assert sb.canonical_inner_tool_name('mcp_unitares_governance_store_finding') == 'store_finding'
    with pytest.raises(sb.InvalidCallArgumentsError):
        sb.canonical_inner_tool_name('mcp_other-server_sync_state')
    leg_agy_home = tmp_path / 'agy_leg_home'
    _set_home(monkeypatch, leg_agy_home)
    _seed(leg_agy_home, 'session_123', t0_iso)
    for raw_agy_cid in ('session.123', 'session+123', 'session_123'):
        agy_in = {'conversationId': raw_agy_cid, 'toolCall': _agy_tc(AGY_SYNC, {})}
        agy_in_s = _jd(agy_in)
        assert _auth_sess(leg_agy_home, agy_in_s) == {}
        assert _coll_owner(agy_in_s) == 'session_123'
        assert 'overwrite' not in _decide_agy(agy_in, agy_in_s)
        lb, lt = _agy_tr(leg_agy_home, monkeypatch, raw_agy_cid)
        _agy_app(lt, 0, 'go', *_agy_pyt(1, 'leg_ambig', 'c-la', t1_iso))
        la_posts: list[dict] = []
        assert _to_agy(_agy_p(raw_agy_cid, lb, leg_agy_home), 'session_123', leg_agy_home, posts=la_posts) == S_STALE
        assert la_posts == []
    _set_home(monkeypatch, tmp_path)
    kw_conflict_data = {'session_id': cdx_slot, 'cwd': str(tmp_path), 'tool_name': CDX_SYNC, 'tool_input': {'client_session_id': CSID, 'kwargs': _jd(_cs(CSID_B))}}
    dec_kw_conf = _gdec('codex', kw_conflict_data)
    assert dec_kw_conf is not None
    assert dec_kw_conf['hookSpecificOutput']['permissionDecision'] == 'deny'
    agy_gw_conf = _agy_pay(cdx_slot, tmp_path, tc=_agy_tc(AGY_USE, _ut('sync_state', {'client_session_id': CSID, 'kwargs': _jd(_cs(CSID_B))})))
    _seed(tmp_path, cdx_slot, t0_iso, extra=_hs(cdx_slot))
    _agy_deny(agy_gw_conf)
    assert _agy_sent_c({'name': AGY_USE, 'args': {'tool_name': 'sync_state', 'client_session_id': CSID, 'arguments': _kw_d(_cs(CSID_B), dump=True)}}) == (True, '', False)
    ri_cur_text = _cpath(tmp_path, ri_slot, 'codex').read_text(encoding='utf-8')
    assert CSID not in ri_cur_text
    assert CSID_B not in ri_cur_text
    cov_contradict = _cls('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py', tmp_path, output='captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n', exit_code='1')
    _assert_v(cov_contradict, 'none', kind='ambiguous_output', reason='clean_pytest_summary_with_contradictory_failure_text')
    miss_slot = _u4('e5700009')
    miss_mk = _mint_mk(miss_slot)
    miss_mk.parent.mkdir(parents=True, exist_ok=True)
    _write_json(miss_mk, {'ts': time.time()})
    miss_pay = _agy_p(miss_slot, tmp_path / 'agy-app' / 'brain' / miss_slot, tmp_path)
    _rec_eq(miss_pay, tmp_path, miss_slot, REC_INC)
    assert not miss_mk.exists()
    _rec_eq(miss_pay, tmp_path, miss_slot, REC_NO)
    _set_home(monkeypatch, leg_agy_home)
    dual_in = {'conversationId': 'session_123', 'session_id': 'session_123', 'toolCall': _agy_tc(AGY_SYNC, {})}
    dual_s = _jd(dual_in)
    assert _auth_sess(leg_agy_home, dual_s) == {}
    assert 'overwrite' not in _decide_agy(dual_in, dual_s)
    leg_ob = _run_ob(leg_agy_home, 'session_123', name='leg-col', mtype='antigravity', harness='antigravity', host_session_id='session.123', post_json=lambda *_x: {'result': _new_bind(UUID_B, CSID_B)})
    assert leg_ob['status'] == 'slot_collision'
    assert _read_json(_udir(leg_agy_home) / 'session-session_123.json')['uuid'] == UUID
    _set_home(monkeypatch, tmp_path)
    conf_in = _jd({'session_id': 'cf-a', 'conversationId': 'cf-b'})
    assert sfs.slot_from_payload(conf_in) == 'cf-a'
    assert sfs.host_session_id_from_payload(conf_in) == ''
    assert sfs.raw_vendor_session_id_from_payload(conf_in) == ''
    with pytest.raises(she.StopHookPayloadError):
        she.normalize_stop_hook(conf_in, host='codex')
    _seed(tmp_path, 'cf-a', t0_iso, extra=_hs('cf-a'))
    conf_ob = _run_ob(tmp_path, 'cf-a', name='cf-col', mtype='codex', harness='codex', host_session_id=sfs.host_session_id_from_payload(conf_in), raw_host_session_id=sfs.raw_vendor_session_id_from_payload(conf_in), post_json=lambda *_x: {'result': _new_bind(UUID_B, CSID_B)})
    assert conf_ob['status'] == 'slot_collision'
    emp_slot = _u4('e5800001')
    emp_brain, emp_tr = _agy_boot(tmp_path, monkeypatch, emp_slot, t0_iso, extra=_hs(emp_slot))
    for bad_inner_c in ('', None):
        emp_call = _agy_tc_pay(emp_slot, emp_brain, AGY_USE, _ut('sync_state', _cs(bad_inner_c)), 'c-emp')
        assert 'overwrite' not in _decide_agy(emp_call)
        assert _agy_sent_c({'name': AGY_USE, 'args': {'tool_name': 'sync_state', 'client_session_id': CSID, 'arguments': _cs(bad_inner_c)}}) == (True, '', False)
        assert _cdx_sent_c('use_tool', {'tool_name': 'sync_state', 'client_session_id': CSID, 'arguments': _cs(bad_inner_c)}, server_hint=GOV_SRV) == (True, '', False)
    _agy_app(emp_tr, 0, 'hi', *_agy_cg(1, AGY_USE, {'tool_name': 'sync_state', 'client_session_id': CSID, 'arguments': _cs('')}, 'c-emp', {'refused': True, 'error_code': 'IDENTITY_REQUIRED'}, t1_iso))
    _agy_rec_eq(emp_slot, emp_brain, tmp_path, REC_NO)
    assert _usess(tmp_path, emp_slot).get('prior_process') is not True
    rw5_slot = _u4('e5800002')
    rw5_tr = _cdx_boot(tmp_path, rw5_slot, 'r58_prefix.jsonl', t0_iso)
    pad_5k = 'x' * 5200
    _cdx_app(rw5_tr, rw5_slot, 't1', _cdx_m(rw5_slot, 't1', 'start_session', _fn(), _new_bind(), t1_iso), _cdx_msg(pad_5k, key='message', ts=t1_iso), _cdx_pyt('c-rw5-ok', 't1', 'rw5_ok', rw5_slot, t1_iso), cwd=tmp_path, ts=t0_iso)
    _assert_cdx_t(rw5_tr, rw5_slot, tmp_path, 'rw5_ok')
    rw5_posts: list[dict] = []
    rw5_tr.write_text('\n'.join((_jd(r) for r in (*_cdx_head(rw5_slot, 't1', tmp_path, ts=t0_iso), _cdx_m(rw5_slot, 't1', 'start_session', _fn(), _new_bind(UUID_B, CSID_B), t1_iso), _cdx_msg(pad_5k, key='message', ts=t1_iso), _cdx_pyt('c-rw5-ok', 't1', 'rw5_ok', rw5_slot, t1_iso), _cdx_pyt('c-rw5', 't1', 'rw5', rw5_slot, t2_iso)))) + '\n', encoding='utf-8')
    os.chmod(rw5_tr, 384)
    assert _run_cdx(rw5_tr, rw5_slot, tmp_path, posts=rw5_posts) == S_NONE
    assert rw5_posts == [] and _ccur(tmp_path, rw5_slot)['foreign_tainted'] is True
    mk_dot = _mint_mk('session.123')
    mk_plus = _mint_mk('session+123')
    assert mk_dot != mk_plus
    _write_json(mk_dot, {'ts': time.time()})
    plus_b, plus_t = _agy_tr(tmp_path, monkeypatch, 'session+123')
    _agy_app(plus_t, 0, 'no onboard')
    _rec_eq(_agy_p('session+123', plus_b, tmp_path), tmp_path, 'session_123', REC_NO)
    assert mk_dot.exists()
    mk_dot.unlink(missing_ok=True)
    _seed(tmp_path, 'review_demo', t0_iso, extra=_hs('review+demo'))
    _write_json(plus_cache, _srec('review.demo', UUID, CSID, host_session_id='review.demo'))
    clr_forged = subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(clr_ws), '--slot', 'review.demo'], env=_henv(tmp_path), text=True, capture_output=True, timeout=10, check=False)
    assert clr_forged.returncode == 1
    assert (_udir(tmp_path) / 'session-review_demo.json').exists()
    mrg_ws = _mkdir(tmp_path / 'mrg_ws')
    mrg_env = _henv(tmp_path)
    assert _run_sc('set', 'session', '--workspace', str(mrg_ws), '--slot', 'session.1', '--json', _jd({'uuid': UUID, 'client_session_id': CSID, 'host_session_id': 'session.1', 'schema_version': 2}), env=mrg_env).returncode == 0
    mrg_col = _run_sc('set', 'session', '--merge', '--workspace', str(mrg_ws), '--slot', 'session+1', '--json', _jd({'uuid': UUID_B, 'client_session_id': CSID_B}), env=mrg_env)
    assert mrg_col.returncode == 4
    mrg_stamp_ok = _run_sc('set', 'session', '--merge', '--stamp', '--workspace', str(mrg_ws), '--slot', 'session_1', '--json', _jd({'last_checkin_ts': 1700000111}), env=mrg_env)
    assert mrg_stamp_ok.returncode == 0
    mrg_echo_ok = _run_sc('set', 'session', '--merge', '--stamp', '--workspace', str(mrg_ws), '--slot', 'session_1', '--json', _jd({'uuid': UUID, 'client_session_id': CSID, 'last_checkin_ts': 1700000222}), env=mrg_env)
    assert mrg_echo_ok.returncode == 0
    mrg_id_col = _run_sc('set', 'session', '--merge', '--stamp', '--workspace', str(mrg_ws), '--slot', 'session_1', '--json', _jd({'uuid': UUID_B, 'client_session_id': CSID_B}), env=mrg_env)
    assert mrg_id_col.returncode == 4
    s1_disk = _read_json(_udir(tmp_path) / 'session-session_1.json')
    assert s1_disk['host_session_id'] == 'session.1' and s1_disk['last_checkin_ts'] == 1700000222
    cdx_col_tr = _cdx_tr(tmp_path, 'r59_cdx-co.jsonl')
    _cdx_app(cdx_col_tr, 'session_1', 'tc1', _cdx_pyt('cc1', 'tc1', 'cdx_col', 'session_1', t1_iso), cwd=tmp_path, ts=t0_iso)
    cdx_col_posts = _run_cdx_sent(cdx_col_tr, 'session_1', tmp_path, S_STALE)
    assert cdx_col_posts == []
    mig_home = tmp_path / 'mig_home'
    _set_home(monkeypatch, mig_home)
    mig_cache = _udir(mig_home) / 'session-mig_123.json'
    update_session_cache(mig_cache, lambda _: {'uuid': UUID, 'client_session_id': CSID, 'slot': 'mig_123', 'onboard_origin': HB_ORIG, 'schema_version': 2}, home_path=mig_cache)
    assert api.write_pending_notice('mig_123', conversation_id='mig.123') is True
    pre_out = api.handle_pre_invocation(_jd({'conversationId': 'mig.123'}))
    assert 'injectSteps' in pre_out
    assert _read_json(mig_cache).get('host_session_id') == 'mig.123'
    mig_sync = {'conversationId': 'mig.123', 'toolCall': _agy_tc(AGY_SYNC, {})}
    assert CSID in _jd(_decide_agy(mig_sync))
    assert 'overwrite' not in _decide_agy({'conversationId': 'mig+123', 'toolCall': _agy_tc(AGY_SYNC, {})})
    _set_home(monkeypatch, tmp_path)
    fb_in = _jd({'thread_id': 'thread-only-59'})
    fb_slot = sfs.slot_from_payload(fb_in)
    fb_res = _run_ob(tmp_path, fb_slot, name='fb-ok', mtype='codex', harness='codex', host_session_id=sfs.host_session_id_from_payload(fb_in), raw_host_session_id=sfs.raw_vendor_session_id_from_payload(fb_in), post_json=lambda *_x: {'result': {'success': True, 'uuid': UUID, 'agent_id': 'fb-ok', 'client_session_id': CSID, 'is_new': True}})
    assert fb_res['status'] == 'ok' and fb_res['uuid'] == UUID
    cap_slot = _u4('e5900001')
    cap_tr = _cdx_boot(tmp_path, cap_slot, 'r59_cap.jsonl', t0_iso)
    _cdx_app(cap_tr, cap_slot, 'tcap', *(_cdx_tcmd(f'cm-{i}', 'tcap', f'pytest tests/test_cap_{i}.py -q', cap_slot, t1_iso) for i in range(20)), cwd=tmp_path, ts=t0_iso)
    cap_plan = _plan_to(_cdx_pay(cap_slot, cap_tr), cap_slot, state={}, host='codex', home=tmp_path, agent_uuid=UUID, client_session_id=CSID)
    assert cap_plan is not None and len(cap_plan['emittable']) == 20 and (len(cap_plan['rewind_prefix_shas']) == to.MAX_POSTS_PER_STOP + 1)
    fb_m_slot = _u4('e5900002')
    real_insp = she._inspect_current_turn_agy_onboards_internal
    _patch(monkeypatch, she, '_inspect_current_turn_agy_onboards_internal', lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError('boom')))
    try:
        m1 = _agy_tc_pay(fb_m_slot, tmp_path, AGY_START, _fn(), 'm-fb-1')
        m2 = _agy_tc_pay(fb_m_slot, tmp_path, AGY_START, _fn(), 'm-fb-2')
        assert _decide_agy(m1)['decision'] == 'allow'
        assert _decide_agy(m2)['decision'] == 'deny'
    finally:
        _patch(monkeypatch, she, '_inspect_current_turn_agy_onboards_internal', real_insp)
    exp_shas = to._recompute_prefix_shas_for_rewinds(_cdx_pay(cap_slot, cap_tr), slot=cap_slot, host='codex', home=tmp_path, offsets={cap_plan['next_state']['offset']}, deadline=time.monotonic() - 1.0)
    assert len(exp_shas.get(cap_plan['next_state']['offset'], '')) == 32
    assert _run_cdx(cap_tr, cap_slot, tmp_path, deadline=time.monotonic() + 0.05) == S_BUD
    unhashed_st = {**cap_plan['next_state'], 'cursor_prefix_sha256': ''}
    cap_tr.write_text('\n'.join((_jd(r) for r in (*_cdx_head(cap_slot, 'tcap', tmp_path, ts=t0_iso), _cdx_pyt('cm-rw', 'tcap', 'cap_rw', cap_slot, t1_iso)))) + '\n', encoding='utf-8')
    os.chmod(cap_tr, 384)
    unh_invs, _ = _col_cdx(str(cap_tr), cap_slot, {**unhashed_st, 'offset': cap_tr.stat().st_size}, home=tmp_path, bound=True)
    _assert_ct(unh_invs, 'cap_rw')
    an_keep_dir = _adir(tmp_path)
    user_led_note = an_keep_dir / 'test-ledger-notes.json'
    _wt(user_led_note, '{}')
    os.utime(user_led_note, (old_ts, old_ts))
    to._prune_stale_resolution_ledgers(an_keep_dir, now=time.time())
    assert user_led_note.exists()
    kw_b_slot = _u4('e6000001')
    kw_b_brain, kw_b_tr = _agy_boot(tmp_path, monkeypatch, kw_b_slot, t0_iso, extra=_hs(kw_b_slot))
    for bad_kw_c in ('', None):
        kw_pay = _agy_pay(kw_b_slot, kw_b_brain, tc=_agy_tc(AGY_CWS, _kw_d(_cs(bad_kw_c), dump=True), 'c-kwb'))
        assert 'overwrite' not in _decide_agy(kw_pay)
        assert _load_inj(kw_b_slot) == []
        cdx_kw_in = {'session_id': kw_b_slot, 'cwd': str(tmp_path), 'tool_use_id': f'tu-{bad_kw_c}', 'tool_name': CDX_CWS, 'tool_input': _kw_d(_cs(bad_kw_c), dump=True)}
        assert _gdec('codex', cdx_kw_in) is None
        pre_p = subprocess.run([str(PLUGIN_ROOT / 'hooks' / 'pre-governance-call'), '--host', 'codex'], env=_henv(tmp_path, PWD=str(tmp_path)), cwd=str(tmp_path), input=_jd(cdx_kw_in), text=True, capture_output=True, timeout=10, check=False)
        assert pre_p.returncode == 0
        post_in = {**cdx_kw_in, 'tool_response': _dead_bind()}
        assert _evict(tmp_path, _jd(post_in), host='codex') == 'none'
        assert _agy_sent_c({'name': AGY_CWS, 'args': _kw_d(_cs(bad_kw_c), dump=True)}) == (True, '', False)
        assert _cdx_sent_c('check_working_state', _kw_d(_cs(bad_kw_c), dump=True), server_hint=GOV_SRV) == (True, '', False)
    _agy_app(kw_b_tr, 0, 'go', *_agy_cg(1, AGY_CWS, _kw_d(_cs(''), dump=True), 'c-kwb', _dead_bind(), t1_iso))
    _agy_rec_eq(kw_b_slot, kw_b_brain, tmp_path, REC_NO)
    assert _usess(tmp_path, kw_b_slot).get('prior_process') is not True
    con_slot = _u4('e6000002')
    con_brain, con_tr = _agy_tr(tmp_path, monkeypatch, con_slot)
    con_resp = _mcp_sc({'success': True, 'agent_uuid': UUID_B, 'credentials_withheld': True, 'client_session_id': None}, _new_bind())
    _agy_app(con_tr, 0, 'mint', *_agy_start_cg(1, _fn(), 'm-con-1', con_resp, t1_iso))
    con_insp = _insp_agy(_agy_p(con_slot, con_brain, tmp_path))
    assert con_insp.has_contradictory_onboard is True and con_insp.corrupt_or_gapped is True and (con_insp.failed_attempts == [])
    _agy_rec_eq(con_slot, con_brain, tmp_path, REC_INC)
    _agy_st_deny(con_slot, con_brain, _fn(), 'm-con-2')
    comp_home = tmp_path / 'comp_notice_home'
    _set_home(monkeypatch, comp_home)
    comp_cache = _udir(comp_home) / 'session-comp_1.json'
    update_session_cache(comp_cache, lambda _: {'uuid': UUID, 'client_session_id': CSID, 'slot': 'comp_1', 'onboard_origin': HB_ORIG, 'schema_version': 2}, home_path=comp_cache)
    assert api.write_pending_notice('comp_1', conversation_id='comp.1') is True
    assert api.write_pending_notice('comp_1', conversation_id='comp+1') is True
    assert sl._has_matching_agy_pending_notice('comp.1', 'comp_1', UUID) is False
    assert api.handle_pre_invocation(_jd({'conversationId': 'comp.1'})) == {}
    _set_home(monkeypatch, tmp_path)
    assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]' in _rt(tmp_path / 'checkins.log')
    for bad_mint_tool, bad_mint_in in ((CDX_ID, _kw_d(_cs(None))), (CDX_START, {'force_new': True, 'kwargs': _cs(None)})):
        dm = gci._decide('codex', {'session_id': kw_b_slot, 'cwd': str(tmp_path), 'tool_name': bad_mint_tool, 'tool_input': bad_mint_in}, _jd({'session_id': kw_b_slot}))
        assert _is_hdeny(dm)
    _agy_tc_deny(kw_b_slot, kw_b_brain, AGY_ID, _kw_d(_cs(None), dump=True))
    _agy_st_deny(kw_b_slot, kw_b_brain, {'force_new': True, 'kwargs': _jd(_cs(None))})
    sub_evt_in = {'session_id': kw_b_slot, 'agent_id': 'sub-agent-1', 'cwd': str(tmp_path), 'tool_name': CDX_SF, 'tool_input': {'summary': 'ok', 'client_session_id': CSID_B}}
    assert _gdec('codex', sub_evt_in) is None
    oth_gw = {'session_id': kw_b_slot, 'cwd': str(tmp_path), 'tool_use_id': 'tu-oth-srv', 'tool_name': CDX_USE, 'tool_input': _ut('mcp__other-server__sync_state')}
    subprocess.run([str(PLUGIN_ROOT / 'hooks' / 'pre-governance-call'), '--host', 'claude'], env=_henv(tmp_path, PWD=str(tmp_path)), cwd=str(tmp_path), input=_jd(oth_gw), text=True, capture_output=True, timeout=10, check=True)
    assert _evict(tmp_path, _jd({**oth_gw, 'tool_response': _dead_bind()}), host='claude') == 'none'
    ch_slot = _u4('e6100001')
    ch_b, ch_t = _agy_boot(tmp_path, monkeypatch, ch_slot, t0_iso, extra=_hs(ch_slot))
    _agy_app(ch_t, 0, 'handoff', *_agy_pyt(1, 'pre_con_ok', 'c-ch0', t1_iso))
    _assert_agy_t(ch_b, ch_slot, tmp_path, 'pre_con_ok')
    _append(ch_t, *_agy_start_cg(3, _fn(UUID, 'explicit'), 'h-con', con_resp, t2_iso), *_agy_pyt(5, 'after_con_handoff', 'c-ch', t3_iso))
    ch_posts: list[dict] = []
    assert _run_agy(ch_b, ch_slot, tmp_path, posts=ch_posts) == S_NONE and ch_posts == [] and (_acur(tmp_path, ch_slot)['foreign_tainted'] is True)
    ch_cdx_tr = _cdx_boot(tmp_path, ch_slot, 'r61_con.jsonl', t0_iso, extra=_hs(ch_slot))
    _cdx_app(ch_cdx_tr, ch_slot, 'tch', _cdx_m(ch_slot, 'tch', 'start_session', _fn(UUID, 'explicit'), con_resp, t1_iso), _cdx_pyt('c-cdx-ch', 'tch', 'cdx_after_con', ch_slot, t2_iso), cwd=tmp_path, ts=t0_iso)
    assert _run_cdx(ch_cdx_tr, ch_slot, tmp_path, posts=ch_posts) == S_NONE and ch_posts == [] and (_ccur(tmp_path, ch_slot)['foreign_tainted'] is True)
    rot2_slot = _u4('e6100002')
    rot2_b, rot2_t = _agy_boot(tmp_path, monkeypatch, rot2_slot, t0_iso, extra=_hs(rot2_slot))
    b_rows = [_agy_user(0, 'two'), _agy_plan(1, _agy_tc('run_command', _cmd_args(_pyt('rot_one')), 'rc-1'), _agy_tc('run_command', _cmd_args(_pyt('rot_two')), 'rc-2')), _agy_out_step(2, t1_iso)]
    _append(rot2_t, *b_rows, _agy_gen(3, '', status='RUNNING'))
    p_rot1 = _assert_agy_t(rot2_b, rot2_slot, tmp_path, 'rot_one')
    rot2_tmp = rot2_t.with_name('transcript.rot.jsonl')
    _append(rot2_tmp, *b_rows, _agy_gen(3, '', status='RUNNING'))
    os.replace(rot2_tmp, rot2_t)
    assert _run_agy(rot2_b, rot2_slot, tmp_path) == S_NONE
    _wt_0600(rot2_t, '\n'.join((_jd(r) for r in (*b_rows, _agy_out_step(3, t2_iso)))) + '\n')
    p_rot2 = _assert_agy_t(rot2_b, rot2_slot, tmp_path, 'rot_two')
    pop_home = _mkdir(tmp_path / 'pop_home')
    _set_home(monkeypatch, pop_home)
    pop_u = _mkdir(_udir(pop_home))
    for idx_p in range(1100):
        _wt(pop_u / f'session-pad-{idx_p:04d}.json', '{}')
    pop_cache = pop_u / 'session-pop_1.json'
    update_session_cache(pop_cache, lambda _: {'uuid': UUID, 'client_session_id': CSID, 'slot': 'pop_1', 'onboard_origin': HB_ORIG, 'schema_version': 2}, home_path=pop_cache)
    assert api.write_pending_notice('pop_1', conversation_id='pop.1') is True
    assert sl._has_matching_agy_pending_notice('pop.1', 'pop_1', UUID) is True
    _set_home(monkeypatch, tmp_path)

def test_round62_review_regressions(tmp_path, monkeypatch):
    _env_cd(tmp_path, monkeypatch, pid=True)
    _, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 45, 25, 10)
    nt_slot = _u4('e6200001')
    nt_adir = tmp_path / 'agy-app' / 'brain' / nt_slot
    _agy_st_allow(nt_slot, nt_adir, _fn(), 'nt-m1')
    _agy_st_deny(nt_slot, nt_adir, _fn(), 'nt-m2')
    nt_sync = _agy_tc_pay(nt_slot, nt_adir, AGY_SYNC, {'client_session_id': CSID_B, 'response_text': 'ok'}, 'nt-s1')
    _agy_allow(nt_sync)
    _rec_eq(_agy_p(nt_slot, nt_adir, tmp_path), tmp_path, nt_slot, REC_INC)
    sub_slot = _u4('e6200002')
    _seed(tmp_path, sub_slot, t0_iso, extra=_hs(sub_slot))
    sub_pi_in = {'session_id': sub_slot, 'tool_name': CDX_START, 'tool_input': {'force_new': True, 'spawn_reason': 'subagent', 'parent_agent_id': UUID}, 'tool_response': _mcp_txt(_new_bind(UUID_B, CSID_B))}
    pi_res = _run_hook('post-identity', '--host', 'codex', env=_henv(tmp_path, PWD=str(tmp_path), UNITARES_HOOK_DEBUG='1'), cwd=tmp_path, inp=_jd(sub_pi_in), check=True)
    assert pi_res.stdout == '' and 'subagent_onboard_not_cached' in _rt(_udir(tmp_path) / 'hook-skips.log')
    assert _usess(tmp_path, sub_slot)['uuid'] == UUID
    assert _dec_host('codex', sub_slot, tmp_path, CDX_SF, {'summary': 's', 'client_session_id': CSID_B}) is None
    assert _dec_host('codex', sub_slot, tmp_path, CDX_SYNC, {'response_text': 's', 'client_session_id': CSID_B}) is None
    assert _dec_host('codex', sub_slot, tmp_path, CDX_USE, _ut('store_finding', {'summary': 's', 'client_session_id': CSID_B})) is None
    assert _dec_host('codex', sub_slot, tmp_path, CDX_ID, _cs(CSID_B)) is None
    _cdx_deny('codex', sub_slot, tmp_path, CDX_SYNC, {'client_session_id': CSID_B, 'agent_uuid': UUID})
    _cdx_deny('codex', sub_slot, tmp_path, CDX_SYNC, {'client_session_id': CSID_B, 'continuity_token': 'tok-bad'})
    _cdx_deny('codex', sub_slot, tmp_path, CDX_START, _cs(CSID_B))
    _cdx_deny('codex', sub_slot, tmp_path, CDX_SF, {'summary': 's', 'client_session_id': 'agent-unminted'})
    assert sl.lookup_subagent_session_proof(_jd({'session_id': sub_slot}), CSID_B) == UUID_B
    assert _run_sc('clear', 'session', '--workspace', str(tmp_path), '--slot', sub_slot, env=_henv(tmp_path)).returncode == 0
    assert sl.lookup_subagent_session_proof(_jd({'session_id': sub_slot}), CSID_B) is None
    assert _run_sc('set', 'session', '--workspace', str(tmp_path), '--slot', sub_slot, '--json', _jd(_srec(sub_slot, extra=_hs(sub_slot))), env=_henv(tmp_path)).returncode == 0
    _cdx_deny('codex', sub_slot, tmp_path, CDX_SF, {'summary': 's', 'client_session_id': CSID_B})
    uuidless_con = _mcp_sc(_new_bind(UUID, CSID), _cs(CSID_B))
    assert she._parse_onboard_json_lines_detailed(_jd(uuidless_con)) == (None, True)
    assert _p_bind_lines(_jd(uuidless_con)) is None
    uc_slot = _u4('e6200003')
    uc_tr = _cdx_boot(tmp_path, uc_slot, 'r62_ucon.jsonl', t0_iso)
    _cdx_app(uc_tr, uc_slot, 't-uc', _cdx_m(uc_slot, 't-uc', 'start_session', _fn(UUID, 'explicit'), uuidless_con, t1_iso), _cdx_pyt('c-uc', 't-uc', 'uc_blocked', uc_slot, t2_iso), cwd=tmp_path, ts=t0_iso)
    uc_posts: list[dict] = []
    assert _run_cdx(uc_tr, uc_slot, tmp_path, posts=uc_posts) == S_NONE and uc_posts == []
    assert _ccur(tmp_path, uc_slot)['foreign_tainted'] is True
    ct_slot = _u4('e6200004')
    ct_tr = _cdx_boot(tmp_path, ct_slot, 'r62_custom.jsonl', t0_iso)
    _cdx_app(ct_tr, ct_slot, 't-ct', _cdx_ri(t1_iso, {'type': 'custom_tool_call', 'call_id': 'ct-1', 'name': CDX_BIND, 'input': _jd(_cs(CSID_B))}), _cdx_msg('p' * (to.READ_BOUND_BYTES + 4096), key='message', ts=t1_iso), _cdx_ri(t2_iso, {'type': 'custom_tool_call_output', 'call_id': 'ct-1', 'output': _jd({'bound': True, 'agent_uuid': UUID_B, 'client_session_id': CSID_B})}), _cdx_pyt('c-ct', 't-ct', 'ct_foreign', ct_slot, t3_iso), cwd=tmp_path, ts=t0_iso)
    ct_posts: list[dict] = []
    assert _run_cdx(ct_tr, ct_slot, tmp_path, posts=ct_posts) == S_NONE and ct_posts == []
    ct_cur = _ccur(tmp_path, ct_slot)
    assert ct_cur['foreign_tainted'] is True and ct_cur['pending_codex_id_calls'] == {}
    dl_slot = _u4('e6200005')
    dl_tr = _cdx_boot(tmp_path, dl_slot, 'r62_dl.jsonl', t0_iso)
    _cdx_app(dl_tr, dl_slot, 't-d1', _cdx_pyt('c-d1', 't-d1', 'def_t1', dl_slot, t1_iso), cwd=tmp_path, ts=t0_iso)
    orig_recomp = to._recompute_prefix_shas_for_rewinds
    _patch(monkeypatch, to, '_recompute_prefix_shas_for_rewinds', lambda _p, *, offsets, **_k: {o: f'partial:0::{dl_tr.stat().st_size}' for o in offsets if o > 0})
    try:
        assert _run_cdx(dl_tr, dl_slot, tmp_path, sender=lambda *_a: False) == S_PFAIL
    finally:
        _patch(monkeypatch, to, '_recompute_prefix_shas_for_rewinds', orig_recomp)
    assert _ccur(tmp_path, dl_slot)['cursor_prefix_sha256'].startswith('partial:0::')
    _append(dl_tr, _cdx_start('t-d2', ts=t2_iso), _cdx_pyt('c-d2', 't-d2', 'def_t2', dl_slot, t3_iso))
    dl_posts = _assert_cdx_t(dl_tr, dl_slot, tmp_path, 'def_t1', 'def_t2')
    assert len(_ccur(tmp_path, dl_slot)['cursor_prefix_sha256']) == 32
    memo_reads = 0
    real_rr = to._read_range

    def _counting_rr(fd: int, start: int, end: int) -> bytes:
        nonlocal memo_reads
        memo_reads += 1
        return real_rr(fd, start, end)
    _patch(monkeypatch, to, '_read_range', _counting_rr)
    try:
        _out_env(monkeypatch, 'off')
        assert _run_cdx(dl_tr, dl_slot, tmp_path) == 'skip_disabled'
        first_dis_reads = memo_reads
        memo_reads = 0
        assert _run_cdx(dl_tr, dl_slot, tmp_path) == 'skip_disabled'
        assert memo_reads <= 3 and first_dis_reads <= 4
    finally:
        _patch(monkeypatch, to, '_read_range', real_rr)
        _delenv(monkeypatch, 'UNITARES_TEST_OUTCOMES')
    assert to._PREFIX_SHA_MEMO == {}
    big_p = tmp_path / 'big65m.bin'
    chunk_1m = b'a' * (1024 * 1024)
    with big_p.open('wb') as bfh:
        for idx_m in range(65):
            bfh.write(b'M' * (1024 * 1024) if idx_m == 32 else chunk_1m)
    os.chmod(big_p, 384)
    try:
        sha_m1 = to._file_prefix_tail_sha256(str(big_p), big_p.stat().st_size)
        with big_p.open('r+b') as bfh2:
            bfh2.seek(32 * 1024 * 1024 + 123)
            bfh2.write(b'Z')
        sha_m2 = to._file_prefix_tail_sha256(str(big_p), big_p.stat().st_size)
        assert len(sha_m1) == 32 and len(sha_m2) == 32 and (sha_m1 != sha_m2)
    finally:
        big_p.unlink(missing_ok=True)
    nid_slot = _u4('e6200006')
    nid_b, nid_t = _agy_boot(tmp_path, monkeypatch, nid_slot, extra=_hs(nid_slot))
    no_ts_out = 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'
    _agy_app(nid_t, 0, 'run same', _agy_run_step(1, _pyt('same_noid')), _agy_gen(2, no_ts_out))
    _assert_agy_t(nid_b, nid_slot, tmp_path, 'same_noid')
    _agy_app(nid_t, 3, 'run same', _agy_run_step(4, _pyt('same_noid')), _agy_gen(5, no_ts_out))
    _assert_agy_t(nid_b, nid_slot, tmp_path, 'same_noid')
    nid_rot = nid_t.with_name('transcript.nid.rot')
    _wt_0600(nid_rot, _rt(nid_t))
    os.replace(nid_rot, nid_t)
    assert _run_agy(nid_b, nid_slot, tmp_path) == S_NONE
    pos_slot = _u4('e6200007')
    pos_b, pos_t = _agy_boot(tmp_path, monkeypatch, pos_slot, extra=_hs(pos_slot))
    _agy_app(pos_t, 0, 'p', _agy_run_step(1, _pyt('pos_aa'), 'cid-1'), _agy_gen(2, no_ts_out))
    _, pos_st1 = _col_agb(pos_b, pos_slot)
    _wt_0600(pos_t, '\n'.join((_jd(r) for r in (_agy_user(0, 'p'), _agy_run_step(1, _pyt('pos_bb'), 'cid-1'), _agy_gen(2, no_ts_out)))) + '\n')
    pos_invs2, _ = _col_agb(pos_b, pos_slot, {'inode': pos_t.stat().st_ino, 'device': pos_t.stat().st_dev, 'offset': 1, 'completed': pos_st1['completed']})
    _assert_ct(pos_invs2, 'pos_bb')
