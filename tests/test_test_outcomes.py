'Cross-harness verified test outcome extraction and red-step suppression.'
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
import test_outcomes as to  # noqa: E402
SLOT = '32cf1877-8670-465e-bae5-9357c1a96f14'
UUID = 'c9e0ec04-30e8-42cf-b771-362e159bab5e'
CSID = 'agent-c9e0ec04-30e'
import governance_call_inject as gci  # noqa: E402
import stale_binding as sb  # noqa: E402
import stop_hook_event as she  # noqa: E402
from _session_lookup import _slot_filename  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
AGY_START = 'mcp_unitares-governance_start_session'
AGY_SYNC = 'mcp_unitares-governance_sync_state'
AGY_ID = 'mcp_unitares-governance_identity'
AGY_BIND = 'mcp_unitares-governance_bind_session'
AGY_USE = 'mcp_unitares-governance_use_tool'
AGY_CWS = 'mcp_unitares-governance_check_working_state'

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

def _col_agy(payload, slot: str=SLOT, state: dict | None=None, **kw):
    return to.collect_agy_commands(payload, {} if state is None else state, slot=slot, **kw)

def _col_cdx(payload, slot: str=SLOT, state: dict | None=None, **kw):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return to.collect_codex_commands(raw, {} if state is None else state, slot=slot, **kw)

def _read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))

def _fn(parent: str | None=None, reason: str | None=None, **kw) -> dict:
    d: dict = {'force_new': True}
    if parent is not None:
        d['parent_agent_id'] = parent
    if reason is not None:
        d['spawn_reason'] = reason
    d.update(kw)
    return d

def _res_agy(candidates, slot: str=SLOT, **kw):
    return she.resolve_agy_turn_candidates(candidates, slot=slot, **kw)

def _parse_ob(text: str, **kw):
    return she._parse_onboard_json_lines(text, **kw)

def _insp_agy(payload, slot: str=SLOT, **kw):
    return she._inspect_current_turn_agy_onboards_internal(payload, slot=slot, **kw)

def _rec_inj(slot: str, call_id: str, tool: str='sync_state', csid: str=CSID, **kw):
    return she.record_agy_pretool_injection(slot, call_id=call_id, tool=tool, csid=csid, **kw)

def _cdx_cmd(call_id: str, command, thread_id: str=SLOT, timestamp: str | None=None, *, status: str='completed', code: int | None=0, output: str='1 passed in 0.1s\n') -> dict:
    return _codex_cmd(call_id, command, status=status, code=code, output=output, thread_id=thread_id, timestamp=timestamp)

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

def _agy_out(ts: str, summary: str='1 passed in 0.1s\n', *, end_ts: str | None=None, code: int=0) -> str:
    done = ts if end_ts is None else end_ts
    return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'

def _agy_out_step(step: int, ts: str, summary: str='1 passed in 0.1s\n', *, completed_at: str | None=None, end_ts: str | None=None, code: int=0, status: str='DONE', kind: str='GENERIC') -> dict:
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

def _refused_bind(reason: str, surface_context: str='mcp') -> dict:
    return {'refused': True, 'surface_context': surface_context, 'reason': reason}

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

def _cdx_done(turn_id: str | None=None, *, ts: str | None=None) -> dict:
    p: dict = {'type': 'task_complete'}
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

def _classify(command, home: Path, *, output: str='1 passed in 0.1s\n', exit_code: str='0', slot: str='codex:s1:u1', **kw) -> dict:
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

def _codex_rollout_path(home: Path, name: str='rollout.jsonl') -> Path:
    return home / '.codex' / 'sessions' / '2026' / '12' / '25' / name

@pytest.fixture
def codex_transcript(tmp_path: Path) -> Path:
    path = _codex_rollout_path(tmp_path, 'rollout.jsonl')
    _append(path, {'type': 'session_meta', 'payload': {'id': SLOT}}, {'type': 'event_msg', 'payload': {'type': 'task_started'}})
    return path

def _codex_cmd(call_id: str, command, *, status: str='completed', code: int | None=0, output: str='', thread_id: str=SLOT, timestamp: str | None=None) -> dict:
    row: dict = {'type': 'event_msg', 'payload': {'type': 'item_completed', 'thread_id': thread_id, 'item': {'id': call_id, 'type': 'CommandExecution', 'status': status, 'command': command, 'cwd': '/workspace', 'exit_code': code, 'aggregated_output': output}}}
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

def _seed_home_slot_cache(home: Path, slot: str=SLOT, *, uuid: str=UUID, csid: str=CSID, bound_at: str | None=None, extra: dict | None=None) -> Path:
    from _session_lookup import _slot_filename
    cache_file = home / '.unitares' / _slot_filename(slot)
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    payload: dict = {'uuid': uuid, 'client_session_id': csid, 'slot': slot, 'schema_version': 2}
    if bound_at is not None:
        payload['bound_at'] = bound_at
    if extra:
        payload.update(extra)
    cache_file.write_text(json.dumps(payload), encoding='utf-8')
    os.chmod(cache_file, 384)
    return cache_file

def test_classifier_distinguishes_regressions_from_red_steps_cache_hits_and_nested_output(tmp_path: Path):
    v_heredoc = _classify("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF", tmp_path, output='', now=1000.0)
    assert v_heredoc['emit'] == 'none'
    assert v_heredoc['kind'] == 'not_a_test_run'
    assert v_heredoc['suppress_reason'] == 'pytest_only_inside_heredoc'
    v_short = _classify('pytest -xvs -rA -n4 tests/test_bits.py', tmp_path, output='3 passed in 0.10s\n')
    assert v_short['emit'] == 'test_passed'
    assert v_short['targets'] == ['tests/test_bits.py']
    long_cache_replay = '[test-cache] HIT — full (cached 3m ago)\n' + 'warning line\n' * 2000 + '===== 140 passed in 9.80s =====\n'
    assert len(long_cache_replay) > 20000
    v_long_hit = _classify('./scripts/dev/test-cache.sh --quick -- -m smoke', tmp_path, output=long_cache_replay)
    assert v_long_hit['emit'] == 'none'
    assert v_long_hit['suppress_reason'] == 'test_cache_hit'
    v_miss = _classify('./scripts/dev/test-cache.sh --quick -- -m smoke', tmp_path, output='[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n')
    assert v_miss['emit'] == 'test_passed'
    assert v_miss['passed'] == 140
    v_nested = _classify('pytest -s tests/test_meta.py', tmp_path, output='FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n')
    assert v_nested['emit'] == 'none'
    assert v_nested['kind'] == 'ambiguous_output'
    v_k_fail = _classify('pytest tests/test_user.py -k login -q', tmp_path, output='1 failed in 0.20s\n', exit_code='1', now=1000.0)
    assert v_k_fail['emit'] == 'test_failed'
    v_k_other = _classify('pytest tests/test_user.py -k logout -q', tmp_path, output='1 passed in 0.20s\n', now=1010.0)
    assert v_k_other['emit'] == 'test_passed'
    assert v_k_other['resolved_after_s'] is None
    v_k_same = _classify('pytest tests/test_user.py -k login -q', tmp_path, output='1 passed in 0.20s\n', now=1025.0)
    assert v_k_same['emit'] == 'test_passed'
    assert v_k_same['resolved_after_s'] == pytest.approx(25.0)
    v_param_fail = _classify('pytest tests/test_user.py::test_login[first] -q', tmp_path, output='1 failed in 0.10s\n', exit_code='1', slot='codex:param:u1', now=2000.0)
    assert v_param_fail['emit'] == 'test_failed'
    assert v_param_fail['targets'] == ['tests/test_user.py::test_login']
    v_param_other = _classify('pytest tests/test_user.py::test_login[second] -q', tmp_path, output='1 passed in 0.10s\n', slot='codex:param:u1', now=2010.0)
    assert v_param_other['emit'] == 'test_passed'
    assert v_param_other['resolved_after_s'] is None
    v_param_same = _classify('pytest tests/test_user.py::test_login[first] -q', tmp_path, output='1 passed in 0.10s\n', slot='codex:param:u1', now=2022.0)
    assert v_param_same['resolved_after_s'] == pytest.approx(22.0)
    v_multi_pytest = _classify('pytest tests/test_a.py && pytest tests/test_b.py', tmp_path, output='1 failed in 0.10s\n', exit_code='1', slot='codex:multi:u1', now=3000.0)
    assert v_multi_pytest['emit'] == 'none'
    assert v_multi_pytest['kind'] == 'ambiguous_compound'

def test_base64_token_file_no_fallback_and_redirect_unknown_flag_target_safety(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv('UNITARES_OPERATOR_TOKEN', raising=False)
    xdg = tmp_path / 'xdg'
    fallback_file = xdg / 'unitares' / 'secrets.env'
    fallback_file.parent.mkdir(parents=True)
    fallback_file.write_text('UNITARES_OPERATOR_TOKEN=wrong-fallback\n', encoding='utf-8')
    os.chmod(fallback_file, 384)
    monkeypatch.setenv('XDG_CONFIG_HOME', str(xdg))
    b64_file = tmp_path / 'op.tok'
    b64_file.write_text('dGVzdA==\n', encoding='utf-8')
    os.chmod(b64_file, 384)
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN_FILE', str(b64_file))
    assert to.resolve_operator_token(tmp_path) == 'dGVzdA=='
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN_FILE', str(tmp_path / 'missing.tok'))
    assert to.resolve_operator_token(tmp_path) == ''
    for cmd in ('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py', 'pytest --client-secret</dev/null secret_test.py tests/test_auth.py', 'pytest --client-secret< /dev/null secret_test.py tests/test_auth.py', ['pytest', '--client-secret', '2>/dev/null', 'secret_test.py', 'tests/test_auth.py']):
        verdict = _classify(cmd, tmp_path, output='1 passed in 0.05s\n', slot='codex:sec')
        assert verdict['targets'] == []
        assert 'secret_test.py' not in json.dumps(verdict)

def test_codex_rebind_mid_turn_and_cross_turn_isolation(codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-secret-token')
    _seed_home_slot_cache(tmp_path, SLOT)
    _append(codex_transcript, _cdx_cmd('c1', 'pytest tests/test_a.py -q', output='2 passed in 0.1s\n'))
    delivered: list[dict] = []
    payload = _cdx_pay_json(SLOT, codex_transcript)
    assert _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, server_url='http://localhost:8767') == 'sent'
    assert len(delivered) == 1
    _append(codex_transcript, _cdx_start(), _cdx_cmd('c_mid', 'pytest tests/test_mid.py -q', status='failed', code=1, output='1 failed in 0.1s\n'))
    new_uuid = '11111111-2222-4333-8444-555555555555'
    new_csid = 'agent-11111111-222'
    _seed_home_slot_cache(tmp_path, SLOT, uuid=new_uuid, csid=new_csid)
    assert _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, agent_uuid=new_uuid, client_session_id=new_csid, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert len(delivered) == 1
    _append(codex_transcript, _cdx_start(), _cdx_cmd('c_b', 'pytest tests/test_b.py -q', output='5 passed in 0.1s\n'))
    assert _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, agent_uuid=new_uuid, client_session_id=new_csid, server_url='http://localhost:8767') == 'sent'
    assert len(delivered) == 2
    assert delivered[1]['agent_uuid'] == new_uuid
    assert delivered[1]['detail']['targets'] == ['tests/test_b.py']

def test_agy_stop_hook_block_and_deadline_non_lossy_cursor(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    brain_slot, transcript = _agy_tr(tmp_path, monkeypatch)
    _append(transcript, _agy_user_c(1, 'start'), _agy_run_step(2, '"pytest tests/test_pre_block.py -q"'), {'step_index': 3, 'type': 'GENERIC', 'status': 'DONE', 'exit_code': 1, 'content': 'Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'}, {'step_index': 4, 'type': 'SYSTEM_MESSAGE', 'content': '<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'}, _agy_run_step(5, '"pytest tests/test_post_block.py -q"'), {'step_index': 6, 'type': 'GENERIC', 'status': 'DONE', 'exit_code': 0, 'content': 'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'}, {'step_index': 7, 'type': 'PLANNER_RESPONSE', 'content': 'done'})
    payload_dict = _agy_pay(SLOT, brain_slot)
    inv_exp, st_exp = _col_agy(payload_dict, deadline=time.monotonic() - 1.0)
    assert inv_exp == []
    inv_ok, _ = _col_agy(payload_dict, SLOT, st_exp, deadline=time.monotonic() + 5.0)
    assert len(inv_ok) == 1
    assert inv_ok[0]['command']['targets'] == ['tests/test_post_block.py']

def test_agy_high_step_truncated_tail_real_timestamps_spilled_output_and_wakeup_bg_rollback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    brain_slot, transcript = _agy_tr(tmp_path, monkeypatch)
    steps_dir = brain_slot / '.system_generated' / 'steps' / '502'
    steps_dir.mkdir(parents=True, exist_ok=True)
    spill_file = steps_dir / 'output.txt'
    spill_file.write_text('[test-cache] MISS — running pytest\n' + 'line\n' * 100 + '===== 9 passed in 0.44s =====\n', encoding='utf-8')
    os.chmod(spill_file, 384)
    _append(transcript, _agy_user_c(500, 'run tests'), _agy_run_step(501, './scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'), _agy_gen(502, f"Created At: 2026-12-25T03:32:10-07:00\nCompleted At: 2026-12-25T03:32:18-07:00\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\ntruncated preview\n"), _agy_run_step(503, 'pytest tests/test_bg.py -q'), _agy_gen(504, f'Created At: 2026-12-25T03:36:26-07:00\nTool is running as a background task with task id: {SLOT}/task-504\nTask Description: pytest tests/test_bg.py -q\n', status='RUNNING'), {'step_index': 505, 'type': 'PLANNER_RESPONSE', 'content': 'waiting for background task'})
    payload_dict = _agy_pay(SLOT, brain_slot)
    inv1, st1 = _col_agy(payload_dict, read_bound=4096)
    assert len(inv1) == 1
    assert inv1[0]['command']['targets'] == ['tests/test_spilled.py']
    assert inv1[0]['cache_miss'] is True
    assert '9 passed in 0.44s' in inv1[0]['output']
    assert f'{SLOT}/task-504' in st1['pending_tasks']
    _seed_home_slot_cache(tmp_path, SLOT)
    emitted1, _, _ = to.advance_and_classify(payload_dict, SLOT, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID)
    assert len(emitted1) == 1
    assert emitted1[0][1]['emit'] == 'test_passed'
    _append(transcript, {'step_index': 506, 'type': 'SYSTEM_MESSAGE', 'content': f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp=2026-12-25T10:37:14Z sender={SLOT}/task-504 priority=MESSAGE_PRIORITY_HIGH content=Task id "{SLOT}/task-504" finished with result:\nDuration: 4s\nCommand exited with code 0.\n\nCommand output:\n7 passed in 0.30s\n</SYSTEM_MESSAGE>'}, {'step_index': 507, 'type': 'PLANNER_RESPONSE', 'content': 'Background tests passed.'})
    real_collect = to.collect_agy_commands

    def collect_then_expire(*args, **kwargs):
        kwargs['deadline'] = None
        return real_collect(*args, **kwargs)
    monkeypatch.setattr(to, 'collect_agy_commands', collect_then_expire)
    emitted_expired, _, hit = to.advance_and_classify(payload_dict, SLOT, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=time.monotonic() - 1.0)
    assert hit is True
    assert emitted_expired == []
    monkeypatch.setattr(to, 'collect_agy_commands', real_collect)
    emitted2, _, hit2 = to.advance_and_classify(payload_dict, SLOT, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=time.monotonic() + 5.0)
    assert hit2 is False
    assert len(emitted2) == 1
    assert emitted2[0][1]['emit'] == 'test_passed'
    assert emitted2[0][1]['passed'] == 7
    assert emitted2[0][1]['targets'] == ['tests/test_bg.py']
    _append(transcript, _agy_user_c(508, 'next'))
    inv_empty, _ = _col_agy(payload_dict)
    assert inv_empty == []

def test_helper_budget_timeout_inherits_from_base_exception():
    assert issubclass(to._HelperBudgetTimeout, BaseException)
    assert not issubclass(to._HelperBudgetTimeout, Exception)

def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path: Path):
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
        cache_file = tmp_path / '.unitares' / _slot_filename(SLOT)
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}), encoding='utf-8')
        os.chmod(cache_file, 384)
        transcript = _codex_rollout_path(tmp_path, 'codex-rollout.jsonl')
        _append(transcript, _cdx_meta(SLOT), _cdx_start(), _cdx_cmd('e2e-1', 'pytest tests/test_e2e.py -q', output='6 passed in 0.22s\n'))
        stop_payload = json.dumps({'hook_event_name': 'Stop', 'session_id': SLOT, 'last_assistant_message': 'All tests green.', 'transcript_path': str(transcript)})
        env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin:/usr/local/bin'), 'HOME': str(tmp_path), 'PWD': str(tmp_path), 'UNITARES_SERVER_URL': f'http://127.0.0.1:{port}', 'UNITARES_OPERATOR_TOKEN': 'e2e-op-token', 'UNITARES_CHECKIN_LOG': str(tmp_path / 'checkins.log')}
        proc = subprocess.run([str(PLUGIN_ROOT / 'hooks' / 'post-stop'), '--host', 'codex'], env=env, cwd=str(tmp_path), input=stop_payload, text=True, capture_output=True, timeout=15, check=False)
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
        assert payload['detail']['targets'] == ['tests/test_e2e.py']
    finally:
        server.shutdown()
        server.server_close()

def test_classifier_coverage_flags_untrusted_wrappers_and_non_test_commands(tmp_path: Path):
    for cmd in ("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py", 'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py', 'pytest --cov --client-secret secret_test.py tests/test_ok.py', 'pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
        v = _classify(cmd, tmp_path, output='1 passed in 0.05s\n', slot='codex:r7:sec')
        assert v['targets'] == [], f'leaked targets for {cmd}: {v}'
    v_cov_ok = _classify('pytest --cov -q tests/test_cov_ok.py', tmp_path, output='2 passed in 0.05s\n', slot='codex:r7:cov')
    assert v_cov_ok['emit'] == 'test_passed'
    assert v_cov_ok['targets'] == ['tests/test_cov_ok.py']
    for untrusted_cmd in ('PATH=/tmp:$PATH pytest tests/test_a.py', 'env PYTHONPATH=/tmp pytest tests/test_a.py', 'export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py', '/tmp/pytest tests/test_a.py', '/tmp/bin/pytest tests/test_a.py', './pytest tests/test_a.py', './scratch/test-cache.sh --quick', 'bash /tmp/test-cache.sh --quick'):
        vu = _classify(untrusted_cmd, tmp_path, output='[test-cache] MISS\n3 passed in 0.05s\n', slot='codex:r7:trust')
        assert vu['emit'] == 'none', f'unexpected emit for {untrusted_cmd}: {vu}'
        assert vu['kind'] == 'ambiguous_compound'
    vt = _classify('./.venv/bin/pytest tests/test_trusted.py -q', tmp_path, output='3 passed in 0.05s\n', slot='codex:r7:trust')
    assert vt['emit'] == 'test_passed'
    assert vt['targets'] == ['tests/test_trusted.py']
    vf = _classify('pytest tests/test_a.py tests/test_b.py -q', tmp_path, output='1 failed, 1 passed in 0.10s\n', exit_code='1', slot='codex:r7:scope', cwd='/workspace/repo-a', now=5000.0)
    assert vf['emit'] == 'test_failed'
    for non_matching_cmd, non_matching_cwd in (('pytest tests/test_b.py -q', '/workspace/repo-a'), ('pytest tests/test_a.py tests/test_b.py -q', '/workspace/repo-b'), ('cd subpkg && pytest tests/test_a.py tests/test_b.py -q', '/workspace/repo-a'), ('pytest --lf tests/test_a.py tests/test_b.py -q', '/workspace/repo-a'), ('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q', '/workspace/repo-a'), ('pytest -qx tests/test_a.py tests/test_b.py', '/workspace/repo-a')):
        vp = _classify(non_matching_cmd, tmp_path, output='2 passed in 0.10s\n', slot='codex:r7:scope', cwd=non_matching_cwd, now=5015.0)
        assert vp['emit'] == 'test_passed'
        assert vp['resolved_after_s'] is None, f'falsely resolved by {non_matching_cmd} @ {non_matching_cwd}'
    v_resolved = _classify('pytest tests/test_b.py tests/test_a.py -q', tmp_path, output='2 passed in 0.10s\n', slot='codex:r7:scope', cwd='/workspace/repo-a', now=5030.0)
    assert v_resolved['emit'] == 'test_passed'
    assert v_resolved['resolved_after_s'] == pytest.approx(30.0)

def test_agy_spilled_output_ownership_and_rebind_suppression(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    brain_slot, transcript = _agy_tr(tmp_path, monkeypatch)
    steps_dir = brain_slot / '.system_generated' / 'steps' / '12'
    steps_dir.mkdir(parents=True, exist_ok=True)
    spill_file = steps_dir / 'output.txt'
    spill_file.write_text('Command exited with code 0.\n\nCommand output:\n' + 'test line\n' * 40 + '===== 9 passed in 0.44s =====\n', encoding='utf-8')
    os.chmod(spill_file, 384)
    _append(transcript, _agy_user_c(8, 'switch identity and test'), _agy_run_step(9, 'pytest tests/test_old_identity.py -q'), _agy_gen(10, 'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'), _agy_call_step(11, 'call_mcp_tool', {'ServerName': 'unitares-governance', 'ToolName': 'use_tool', 'Arguments': {'tool_name': 'start_session', 'arguments': _fn()}}), _agy_gen(12, _ok_bind(is_new=True)), _agy_run_step(13, 'pytest tests/test_spilled_dedup.py -q'), _agy_gen(14, f"Created At: 2026-12-25T10:00:05Z\nCompleted At: 2026-12-25T10:00:09Z\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\npreview head\n<truncated>\n===== 9 passed in 0.44s =====\n"), _agy_plan(15, _agy_tc(AGY_ID, {}), _agy_tc(AGY_START, _fn()), _agy_tc('call_mcp_tool', {'ServerName': 'other-server', 'ToolName': 'start_session'})), _agy_gen(16, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID}), _agy_gen(17, {'success': True, 'refused': True, 'status': 'duplicate_mint_refused'}), _agy_gen(18, '{"ok": true}'))
    payload_dict = _agy_pay(SLOT, brain_slot, ['/workspace/proj'])
    _seed_home_slot_cache(tmp_path, SLOT)
    delivered: list[dict] = []
    status = _run_to(payload_dict, SLOT, 'agy', tmp_path, posts=delivered, server_url='http://localhost:8767')
    assert status == 'sent'
    assert len(delivered) == 1
    assert delivered[0]['outcome_type'] == 'test_passed'
    assert delivered[0]['detail']['passed'] == 9
    assert delivered[0]['detail']['targets'] == ['tests/test_spilled_dedup.py']
    _append(transcript, _agy_run_step(19, 'pytest tests/test_pre_rebind.py -q'))
    uuid2 = '22222222-3333-4444-8555-666666666666'
    csid2 = 'agent-22222222-333'
    _seed_home_slot_cache(tmp_path, SLOT, uuid=uuid2, csid=csid2)
    assert _run_to(payload_dict, SLOT, 'agy', tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2, server_url='http://localhost:8767') == 'skip_nothing_new'
    _append(transcript, _agy_gen(20, 'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'))
    assert _run_to(payload_dict, SLOT, 'agy', tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert len(delivered) == 1

def test_workspace_and_home_cache_cutoff_precedence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-secret-token')
    now_dt = datetime.now(timezone.utc)
    bind_iso = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    pre_bind_iso = _iso_ago(now_dt, 60)
    t_fail_iso = (now_dt + timedelta(seconds=10)).strftime('%Y-%m-%dT%H:%M:%SZ')
    t_pass_iso = (now_dt + timedelta(seconds=25)).strftime('%Y-%m-%dT%H:%M:%SZ')
    later_checkin_iso = (now_dt + timedelta(seconds=40)).strftime('%Y-%m-%dT%H:%M:%SZ')
    ws_dir = tmp_path / 'forged-ws'
    ws_cache = ws_dir / '.unitares' / _slot_filename(SLOT)
    ws_cache.parent.mkdir(parents=True, exist_ok=True)
    ws_cache.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': SLOT, 'onboard_origin': 'harness_backstop'}), encoding='utf-8')
    os.chmod(ws_cache, 384)
    monkeypatch.setenv('PWD', str(ws_dir))
    cache_file = tmp_path / '.unitares' / _slot_filename(SLOT)
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': SLOT, 'schema_version': 2, 'onboard_origin': 'agent', 'bound_at': bind_iso, 'updated_at': later_checkin_iso}), encoding='utf-8')
    os.chmod(cache_file, 384)
    transcript = _codex_rollout_path(tmp_path, 'codex-r7.jsonl')
    row_stale_turn = _cdx_cmd('old-turn-cmd', 'pytest tests/test_stale_turn.py -q', SLOT, t_fail_iso, code=1, status='failed', output='1 failed in 0.1s\n')
    row_stale_turn['payload']['turn_id'] = 'turn-0'
    row_missing_tid = _cdx_cmd('missing-tid-cmd', 'pytest tests/test_missing_tid.py -q', SLOT, t_fail_iso, code=1, status='failed', output='1 failed in 0.1s\n')
    row_pre_bind = _cdx_cmd('pre-bind-cmd', 'pytest tests/test_pre_bind.py -q', SLOT, pre_bind_iso, code=1, status='failed', output='1 failed in 0.1s\n')
    row_pre_bind['payload']['turn_id'] = 'turn-1'
    row_fail = _cdx_cmd('valid-fail-1', 'pytest tests/test_retry.py -q', SLOT, t_fail_iso, code=1, status='failed', output='1 failed in 0.1s\n')
    row_fail['payload']['turn_id'] = 'turn-1'
    row_pass = _cdx_cmd('valid-pass-2', 'pytest tests/test_retry.py -q', SLOT, t_pass_iso)
    row_pass['payload']['turn_id'] = 'turn-1'
    _append(transcript, _cdx_meta(SLOT, '/workspace'), _cdx_start('turn-0'), _cdx_start('turn-1'), row_stale_turn, row_missing_tid, row_pre_bind, row_fail, row_pass)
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
    status1 = _run_to(payload, SLOT, 'codex', tmp_path, sender=flaky_sender, server_url='http://localhost:8767')
    assert status1 == 'partial_failed'
    assert len(delivered) == 1
    assert delivered[0]['outcome_type'] == 'test_failed'
    assert delivered[0]['detail']['targets'] == ['tests/test_retry.py']
    assert _run_to(payload, SLOT, 'codex', tmp_path, sender=lambda _u, _t, _b: False, server_url='http://localhost:8767') == 'post_failed'
    withheld_path = tmp_path / '.unitares' / 'analysis' / 'outcome-tracker-withheld.jsonl'
    withheld_rows = [json.loads(line) for line in withheld_path.read_text(encoding='utf-8').splitlines()]
    post_failed_rows = [r for r in withheld_rows if r['kind'] == 'post_failed']
    assert len(post_failed_rows) == 1
    _append(transcript, _cdx_start('turn-2'))
    status2 = _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, server_url='http://localhost:8767')
    assert status2 == 'sent'
    assert len(delivered) == 2
    assert delivered[1]['outcome_type'] == 'test_passed'
    assert delivered[1]['detail']['targets'] == ['tests/test_retry.py']
    assert delivered[1]['detail']['resolved_after_s'] == pytest.approx(15.0)
    uuid2 = '33333333-4444-4555-8666-777777777777'
    csid2 = 'agent-33333333-444'
    assert _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2, server_url='http://localhost:8767') == 'skip_stale_binding'
    rebind2_iso = (now_dt + timedelta(seconds=50)).strftime('%Y-%m-%dT%H:%M:%SZ')
    cache_file.write_text(json.dumps({'uuid': uuid2, 'client_session_id': csid2, 'slot': SLOT, 'schema_version': 2, 'onboard_origin': 'agent', 'bound_at': rebind2_iso}), encoding='utf-8')
    os.chmod(cache_file, 384)
    assert _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2, server_url='http://localhost:8767') == 'skip_nothing_new'
    late_a = _cdx_cmd('late-from-a', 'pytest tests/test_late_a.py -q')
    late_a['payload']['turn_id'] = 'turn-2'
    late_no_tid = _cdx_cmd('late-no-tid', 'pytest tests/test_late_notid.py -q')
    _append(transcript, late_a, late_no_tid)
    assert _run_to(payload, SLOT, 'codex', tmp_path, posts=delivered, agent_uuid=uuid2, client_session_id=csid2, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert len(delivered) == 2

def test_interpreter_path_validation_and_subset_pytest_targets(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    for fake_py in ('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py', 'python -Buc"print(\'1 passed in 0.1s\')" -m pytest', 'python3 -mhttp.server -m pytest'):
        v = _classify(fake_py, tmp_path, slot='codex:r8:py')
        assert v['emit'] == 'none', f'falsely classified {fake_py}: {v}'
    for real_py in ('python3 -mpytest tests/test_real.py -q', 'python3 -Bum pytest tests/test_real.py -q'):
        vr = _classify(real_py, tmp_path, output='2 passed in 0.1s\n', slot='codex:r8:py', cwd='/workspace')
        assert vr['emit'] == 'test_passed'
        assert vr['targets'] == ['tests/test_real.py']
    _classify('pytest tests/test_full.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r8:addopts', cwd='/workspace', now=1000.0)
    for subset_cmd in ("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q", "export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q", "pytest 'tests/test_small_*.py' -q"):
        vs = _classify(subset_cmd, tmp_path, slot='codex:r8:addopts', cwd='/workspace', now=1010.0)
        assert vs['emit'] == 'test_passed'
        assert vs['resolved_after_s'] is None
    brain_slot, agy_tr = _agy_tr(tmp_path, monkeypatch, slot=f'{SLOT}-stepless')
    _append(agy_tr, {'type': 'USER_INPUT', 'content': 'test two dirs'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', {'CommandLine': 'pytest tests/test_same.py -q', 'Cwd': '/project/a'})]}, {'type': 'GENERIC', 'status': 'DONE', 'content': 'Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', {'CommandLine': 'pytest tests/test_same.py -q', 'Cwd': '/project/b'})]}, {'type': 'GENERIC', 'status': 'DONE', 'content': 'Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', {'CommandLine': 'pytest tests/test_same.py -q', 'Cwd': '/project/a'})]}, {'type': 'GENERIC', 'status': 'DONE', 'content': 'Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'})
    agy_delivered: list[dict] = []
    agy_payload = _agy_pay_json(f'{SLOT}-stepless', brain_slot, ['/project'])
    _seed_home_slot_cache(tmp_path, f'{SLOT}-stepless')
    assert _run_to(agy_payload, f'{SLOT}-stepless', 'agy', tmp_path, posts=agy_delivered, server_url='http://localhost:8767') == 'sent'
    assert [d['outcome_type'] for d in agy_delivered] == ['test_failed', 'test_passed', 'test_passed']
    assert agy_delivered[1]['detail']['resolved_after_s'] is None
    assert agy_delivered[2]['detail']['resolved_after_s'] == pytest.approx(25.0)
    cap_dt = datetime(2026, 12, 25, 11, 0, 0, tzinfo=timezone.utc)
    cap_ts = lambda idx: (cap_dt + timedelta(seconds=idx * 5)).strftime('%Y-%m-%dT%H:%M:%SZ')
    ctrl_cap_slot = f'{SLOT}-cap-ctrl'
    _seed_home_slot_cache(tmp_path, ctrl_cap_slot)
    ctrl_cap_tr = _codex_rollout_path(tmp_path, 'codex-cap-ctrl.jsonl')
    _append(ctrl_cap_tr, _cdx_meta(ctrl_cap_slot, '/workspace'), _cdx_start(), _cdx_cmd('cc-0', 'pytest tests/test_cap.py -q', ctrl_cap_slot, cap_ts(0), code=1, status='failed', output='1 failed in 0.1s\n'), _cdx_cmd('cc-1', 'pytest tests/test_cap.py -q', ctrl_cap_slot, cap_ts(1)))
    ctrl_cap_delivered: list[dict] = []
    assert _run_to(_cdx_pay(ctrl_cap_slot, ctrl_cap_tr), ctrl_cap_slot, 'codex', tmp_path, posts=ctrl_cap_delivered, server_url='http://localhost:8767') == 'sent'
    assert ctrl_cap_delivered[1]['detail']['resolved_after_s'] == pytest.approx(5.0)
    cap_tr = _codex_rollout_path(tmp_path, 'codex-cap.jsonl')
    _seed_home_slot_cache(tmp_path, SLOT)
    cap_rows = [_cdx_meta(SLOT, '/workspace'), _cdx_start(), _cdx_cmd('cap-0-fail', 'pytest tests/test_cap.py -q', SLOT, cap_ts(0), code=1, status='failed', output='1 failed in 0.1s\n')]
    for k in range(1, 9):
        cap_rows.append(_cdx_cmd(f'cap-{k}-pass', 'pytest tests/test_cap.py -q', SLOT, cap_ts(k)))
    _append(cap_tr, *cap_rows)
    cap_delivered: list[dict] = []
    cap_payload = _cdx_pay_json(SLOT, cap_tr)
    assert _run_to(cap_payload, SLOT, 'codex', tmp_path, posts=cap_delivered, server_url='http://localhost:8767') == 'sent_capped'
    assert len(cap_delivered) == 8
    assert all((d['detail']['resolved_after_s'] is None for d in cap_delivered))
    _append(cap_tr, _cdx_cmd('tmo-1', 'pytest tests/test_tmo.py -q'), _cdx_cmd('perm-2', 'pytest tests/test_perm.py -q'))
    assert _run_to(cap_payload, SLOT, 'codex', tmp_path, sender=lambda _u, _t, _b: 'uncertain_timeout', server_url='http://localhost:8767') == 'post_failed'
    seen_targets: list[list[str]] = []
    assert _run_to(cap_payload, SLOT, 'codex', tmp_path, sender=lambda _u, _t, b: (seen_targets.append(b['detail']['targets']), 'permanent_failure')[1], server_url='http://localhost:8767') == 'post_failed'
    assert seen_targets == [['tests/test_perm.py']]
    assert _run_to(cap_payload, SLOT, 'codex', tmp_path, sender=lambda _u, _t, _b: 'ok', server_url='http://localhost:8767') == 'skip_nothing_new'

def test_agy_multicall_planner_steps_and_recovered_delivery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import http.client
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    r9_slot = f'{SLOT}-r9-rec'
    brain_slot, agy_tr = _agy_tr(tmp_path, monkeypatch, slot=r9_slot)
    now_dt = datetime.now(timezone.utc)
    t0_iso = _iso_ago(now_dt, 30)
    t1_iso = _iso_ago(now_dt, 20)
    t2_iso = _iso_ago(now_dt, 10)
    _append(agy_tr, _agy_user_c(1, 'bind and test'), _agy_run_step(2, 'pytest tests/test_before_bind.py -q'), _agy_gen(3, f'Completed At: {t0_iso}\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'), _agy_call_step(4, AGY_START, _fn()), _agy_gen(5, f'Completed At: {t1_iso}\n' + json.dumps(_ok_bind(is_new=True))), _agy_call_step(6, 'run_command', {'CommandLine': 'python3 -mpytest tests/test_after_bind.py -q', 'Cwd': '/workspace'}), _agy_gen(7, f'Completed At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'))
    agy_payload = _agy_pay(r9_slot, brain_slot, [str(tmp_path)])
    assert _recover_status(agy_payload, tmp_path, r9_slot) == she._RECOVER_COMMITTED
    rec_delivered: list[dict] = []
    assert _run_to(agy_payload, r9_slot, 'agy', tmp_path, posts=rec_delivered, server_url='http://localhost:8767') == 'sent'
    assert len(rec_delivered) == 1
    assert rec_delivered[0]['outcome_type'] == 'test_passed'
    assert rec_delivered[0]['detail']['targets'] == ['tests/test_after_bind.py']
    mc_slot = f'{SLOT}-r9-mc'
    mc_brain, mc_tr = _agy_tr(tmp_path, monkeypatch, slot=mc_slot)
    _append(mc_tr, {'type': 'USER_INPUT', 'content': 'multi'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', _cmd_args('pytest tests/test_mc.py')), _agy_tc('run_command', _cmd_args('cat last-run.log'))]}, {'type': 'GENERIC', 'status': 'DONE', 'content': 'Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n'})
    inv_mc, _ = _col_agy(_agy_pay(mc_slot, mc_brain), mc_slot)
    assert inv_mc == []
    for untrusted_wrap in ('/tmp/env pytest tests/test_real.py', "./scratch/bash -c 'pytest tests/test_real.py -q'", '/tmp/timeout 5 pytest tests/test_real.py', '/tmp/uv run pytest tests/test_real.py', ['/tmp/bash', '-c', 'pytest tests/test_real.py -q']):
        vw = _classify(untrusted_wrap, tmp_path, slot='codex:r9:wrap')
        assert vw['emit'] == 'none', f'leaked untrusted wrapper {untrusted_wrap}: {vw}'
        assert vw['kind'] == 'ambiguous_compound'
    v_py_heredoc = _classify("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py", tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r9:hdoc')
    assert v_py_heredoc['emit'] == 'none'
    assert v_py_heredoc['kind'] == 'red_step'
    _classify('./scripts/dev/test-cache.sh --full', tmp_path, output='[test-cache] MISS\n1 failed in 0.1s\n', exit_code='1', slot='codex:r9:sel', cwd='/workspace', now=2000.0)
    v_quick = _classify('./scripts/dev/test-cache.sh --quick', tmp_path, output='[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r9:sel', cwd='/workspace', now=2010.0)
    assert v_quick['resolved_after_s'] is None
    _classify('pytest', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r9:ini', cwd='/workspace', now=2000.0)
    v_ini = _classify('pytest -o python_files=test_good.py', tmp_path, slot='codex:r9:ini', cwd='/workspace', now=2010.0)
    assert v_ini['resolved_after_s'] is None
    inc_slot = f'{SLOT}-r9-inc'
    inc_cache = tmp_path / '.unitares' / _slot_filename(inc_slot)
    inc_cache.parent.mkdir(parents=True, exist_ok=True)
    inc_cache.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': inc_slot, 'schema_version': 2, 'binding_incarnation': 'inc-1', 'rebind_seq': 1, 'bound_at': t0_iso}), encoding='utf-8')
    os.chmod(inc_cache, 384)
    inc_tr = _codex_rollout_path(tmp_path, 'codex-inc.jsonl')
    _append(inc_tr, _cdx_meta(inc_slot, '/workspace'), _cdx_start('turn-a'), _cdx_cmd('inc-0', 'python3 -mpytest tests/test_mpytest.py -q', inc_slot, t1_iso, output='2 passed in 0.1s\n'))
    lines = [json.loads(x) for x in inc_tr.read_text(encoding='utf-8').splitlines()]
    lines[-1]['payload']['turn_id'] = 'turn-a'
    inc_tr.write_text('\n'.join((json.dumps(x) for x in lines)) + '\n', encoding='utf-8')
    os.chmod(inc_tr, 384)
    inc_delivered: list[dict] = []
    inc_payload = _cdx_pay_json(inc_slot, inc_tr)
    assert _run_to(inc_payload, inc_slot, 'codex', tmp_path, posts=inc_delivered, server_url='http://localhost:8767') == 'sent'
    assert len(inc_delivered) == 1
    assert inc_delivered[0]['detail']['targets'] == ['tests/test_mpytest.py']
    rebind_iso = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    inc_cache.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': inc_slot, 'schema_version': 2, 'binding_incarnation': 'inc-2', 'rebind_seq': 2, 'bound_at': rebind_iso}), encoding='utf-8')
    os.chmod(inc_cache, 384)
    stale_after_prior = _cdx_cmd('inc-stale', 'pytest tests/test_stale_inc.py -q', inc_slot, t2_iso)
    stale_after_prior['payload']['turn_id'] = 'turn-a'
    _append(inc_tr, stale_after_prior)
    assert _run_to(inc_payload, inc_slot, 'codex', tmp_path, posts=inc_delivered, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert len(inc_delivered) == 1
    assert not to._is_provable_pre_send_connect_error(http.client.RemoteDisconnected('closed'))
    assert not to._is_provable_pre_send_connect_error(ConnectionResetError('reset'))
    assert to._is_provable_pre_send_connect_error(ConnectionRefusedError('refused'))

def test_onboard_helper_orchestrated_anchor_and_slot_proof_injection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import urllib.error
    from _session_cache_io import clear_session_cache, replace_session_cache
    import onboard_helper as oh
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    written_caches: list[dict] = []
    for resp_payload, csid_arg, orch_flag in (({'success': True, 'uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'onboard_origin': 'harness_backstop'}, '', False), ({'success': True, 'uuid': UUID, 'client_session_id': 'agent:/thread-1', 'is_new': False, 'onboard_origin': 'orchestrated_resume'}, 'agent:/thread-1', True)):
        written_caches.clear()
        res_oh = oh.run_onboard(server_url='http://localhost:8767', agent_name='codex-proj', model_type='codex', workspace=tmp_path, slot='oh-slot', client_session_id=csid_arg, orchestrated=orch_flag, read_cache=lambda _w, _s=None: {}, write_cache=lambda _w, data, _s=None: written_caches.append(dict(data)), post_json=lambda _u, _b, _t, _a=None: {'result': {'content': [{'type': 'text', 'text': json.dumps(resp_payload)}]}})
        assert res_oh['status'] == 'ok'
        assert len(written_caches) == 1
        assert 'bound_at' not in written_caches[0]
    proof_slot = f'{SLOT}-r10-proof'
    ws_cache = tmp_path / 'ws' / '.unitares' / _slot_filename(proof_slot)
    home_cache = tmp_path / '.unitares' / _slot_filename(proof_slot)
    now_dt = datetime.now(timezone.utc)
    t_bind1 = _iso_ago(now_dt, 60)
    t_pf1 = _iso_ago(now_dt, 45)
    proof_tr = _codex_rollout_path(tmp_path, 'codex-proof.jsonl')
    row_p = _cdx_cmd('pf-1', 'pytest tests/test_proof.py -q', proof_slot, t_pf1, output='2 passed in 0.1s\n')
    row_p['payload']['turn_id'] = 't-proof'
    _append(proof_tr, _cdx_meta(proof_slot, '/workspace'), _cdx_start('t-proof'), row_p)
    proof_payload = _cdx_pay_json(proof_slot, proof_tr)
    proof_posts: list[dict] = []
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'skip_stale_binding'
    for bad_cache in ({'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'prior_process': True}, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 1}, {'uuid': UUID, 'client_session_id': 'wrong-csid', 'slot': proof_slot, 'schema_version': 2}, {'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2}):
        replace_session_cache(ws_cache, bad_cache, home_path=home_cache)
        os.chmod(home_cache, 384)
        assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'skip_stale_binding'
    clear_session_cache(ws_cache, home_path=home_cache)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'skip_stale_binding'
    assert proof_posts == []
    replace_session_cache(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'bound_at': t_bind1}, home_path=home_cache)
    os.chmod(home_cache, 384)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'sent'
    assert len(proof_posts) == 1
    t_fail = _iso_ago(now_dt, 30)
    t_pass = _iso_ago(now_dt, 10)
    row_fail = _cdx_cmd('pf-fail', 'pytest tests/test_res.py -q', proof_slot, t_fail, code=1, status='failed', output='1 failed in 0.1s\n')
    row_fail['payload']['turn_id'] = 't-proof'
    _append(proof_tr, row_fail)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'sent'
    replace_session_cache(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'bound_at': t_bind1, 'binding_incarnation': 'new-inc-from-readonly-identity', 'rebind_seq': 9}, home_path=home_cache)
    os.chmod(home_cache, 384)
    row_pass = _cdx_cmd('pf-pass', 'pytest tests/test_res.py -q', proof_slot, t_pass)
    row_pass['payload']['turn_id'] = 't-proof'
    _append(proof_tr, row_pass)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'sent'
    assert len(proof_posts) == 3
    assert proof_posts[2]['detail']['resolved_after_s'] == pytest.approx(20.0)
    row_fail2 = _cdx_cmd('pf-fail2', 'pytest tests/test_res.py -q', proof_slot, t_pass, code=1, status='failed', output='1 failed in 0.1s\n')
    row_fail2['payload']['turn_id'] = 't-proof'
    _append(proof_tr, row_fail2)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'sent'
    t_bind2 = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    t_post_rebind = (now_dt + timedelta(seconds=12)).strftime('%Y-%m-%dT%H:%M:%SZ')
    replace_session_cache(ws_cache, {'uuid': UUID, 'client_session_id': CSID, 'slot': proof_slot, 'schema_version': 2, 'bound_at': t_bind2}, home_path=home_cache)
    os.chmod(home_cache, 384)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    row_pass_new_inc = _cdx_cmd('pf-pass-new', 'pytest tests/test_res.py -q', proof_slot, t_post_rebind)
    row_pass_new_inc['payload']['turn_id'] = 't-proof-2'
    _append(proof_tr, _cdx_start('t-proof-2'), row_pass_new_inc)
    assert _run_to(proof_payload, proof_slot, 'codex', tmp_path, posts=proof_posts, server_url='http://localhost:8767') == 'sent'
    assert proof_posts[-1]['detail']['resolved_after_s'] is None
    dup_slot = f'{SLOT}-r10-dup'
    dup_brain, dup_tr = _agy_tr(tmp_path, monkeypatch, slot=dup_slot)
    dup_uuid_b = '99999999-8888-4777-8666-555555555555'
    _append(dup_tr, _agy_user_c(1, 'mint A, test, accidental dup B, test'), _agy_call_step(2, AGY_START, _fn()), _agy_gen(3, f'Completed At: {t_bind1}\n' + json.dumps(_ok_bind(is_new=True))), _agy_call_step(4, 'run_command', {'CommandLine': 'pytest tests/test_a_legit.py -q', 'Cwd': '/workspace'}), _agy_gen(5, f'Completed At: {t_fail}\nCommand exited with code 0.\n\nCommand output:\n5 passed in 0.1s\n'), _agy_call_step(6, AGY_START, _fn()), _agy_gen(7, f'Completed At: {t_pass}\n' + json.dumps(_ok_bind(dup_uuid_b, 'agent-999', is_new=True))), _agy_run_step(8, 'pytest tests/test_after_dup_b.py -q'), _agy_gen(9, f'Completed At: {t_bind2}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n'))
    dup_payload = _agy_pay(dup_slot, dup_brain, [str(tmp_path)])
    assert _recover_status(dup_payload, tmp_path, dup_slot) == she._RECOVER_COMMITTED
    dup_delivered: list[dict] = []
    assert _run_to(dup_payload, dup_slot, 'agy', tmp_path, posts=dup_delivered, server_url='http://localhost:8767') == 'sent'
    assert len(dup_delivered) == 1
    assert dup_delivered[0]['detail']['targets'] == ['tests/test_a_legit.py']
    for untrusted_path_cmd in ('/work/scratch/bin/pytest tests/test_a.py -q', '/Users/alice/custom/bin/python3 -m pytest tests/test_a.py', 'cd /tmp/demo && .venv/bin/pytest tests/test_a.py', 'cd /tmp/demo && ./scripts/dev/test-cache.sh --quick', 'pushd sub && .venv/bin/pytest tests/test_a.py', '/other/repo/scripts/dev/test-cache.sh --quick'):
        v_untr = _classify(untrusted_path_cmd, tmp_path, output='[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r10:paths', cwd='/workspace')
        assert v_untr['emit'] == 'none', f'accepted untrusted path {untrusted_path_cmd}: {v_untr}'
        assert v_untr['kind'] == 'ambiguous_compound'
    for trusted_path_cmd in ('/usr/bin/python3 -m pytest tests/test_a.py -q', '/opt/homebrew/bin/pytest tests/test_a.py -q', '/workspace/.venv/bin/pytest tests/test_a.py -q', '/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
        v_tr = _classify(trusted_path_cmd, tmp_path, output='[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r10:paths', cwd='/workspace')
        assert v_tr['emit'] == 'test_passed', f'rejected trusted path {trusted_path_cmd}: {v_tr}'
    files_32 = ' '.join((f'tests/test_f{i:02d}.py' for i in range(32)))
    files_33 = files_32 + ' tests/test_f32.py'
    _classify(f'pytest {files_33} -q', tmp_path, output='1 failed, 32 passed in 0.2s\n', exit_code='1', slot='codex:r10:scope33', cwd='/workspace', now=3000.0)
    v_only_32 = _classify(f'pytest {files_32} -q', tmp_path, output='32 passed in 0.2s\n', slot='codex:r10:scope33', cwd='/workspace', now=3015.0)
    assert v_only_32['resolved_after_s'] is None
    oversized_cmd = "pytest tests/test_ok.py -k '" + 'a' * (to.MAX_COMMAND_SCAN_CHARS + 128) + "' ; echo '1 passed in 0.01s'"
    v_over = _classify(oversized_cmd, tmp_path, output='1 passed in 0.01s\n', slot='codex:r10:over', cwd='/workspace')
    assert v_over['emit'] == 'none'
    assert v_over['kind'] == 'ambiguous_compound'
    assert v_over['targets'] == []

    def _raise_http(code: int):

        def _inner(_req, timeout=2.0):
            raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome', code, 'err', {}, None)
        return _inner
    for code, expected in ((429, 'retryable_failure'), (503, 'retryable_failure'), (403, 'permanent_failure'), (502, 'uncertain_timeout')):
        monkeypatch.setattr(to, 'authorization_safe_urlopen', _raise_http(code))
        assert to.post_harness_outcome_detailed('http://localhost:8767', 'tok', {'a': 1}) == expected
    tmo_t0 = '2026-12-25T11:10:00Z'
    tmo_t1 = '2026-12-25T11:10:20Z'
    tmo_ctrl_slot = f'{SLOT}-r10-tmo-ctrl'
    _seed_home_slot_cache(tmp_path, tmo_ctrl_slot)
    tmo_ctrl_tr = _codex_rollout_path(tmp_path, 'codex-tmo-ctrl.jsonl')
    cf_row = _cdx_cmd('tc-f', 'pytest tests/test_phantom.py -q', tmo_ctrl_slot, tmo_t0, code=1, status='failed', output='1 failed in 0.1s\n')
    cf_row['payload']['turn_id'] = 't1'
    cp_row = _cdx_cmd('tc-p', 'pytest tests/test_phantom.py -q', tmo_ctrl_slot, tmo_t1)
    cp_row['payload']['turn_id'] = 't1'
    _append(tmo_ctrl_tr, _cdx_meta(tmo_ctrl_slot, '/workspace'), _cdx_start('t1'), cf_row, cp_row)
    ctrl_posts: list[dict] = []
    assert _run_to(_cdx_pay(tmo_ctrl_slot, tmo_ctrl_tr), tmo_ctrl_slot, 'codex', tmp_path, posts=ctrl_posts, server_url='http://localhost:8767') == 'sent'
    assert ctrl_posts[1]['detail']['resolved_after_s'] == pytest.approx(20.0)
    tmo_slot = f'{SLOT}-r10-tmo'
    _seed_home_slot_cache(tmp_path, tmo_slot)
    tmo_tr = _codex_rollout_path(tmp_path, 'codex-tmo-ledger.jsonl')
    f_row = _cdx_cmd('tmo-f', 'pytest tests/test_phantom.py -q', tmo_slot, tmo_t0, code=1, status='failed', output='1 failed in 0.1s\n')
    f_row['payload']['turn_id'] = 't1'
    p_row = _cdx_cmd('tmo-p', 'pytest tests/test_phantom.py -q', tmo_slot, tmo_t1)
    p_row['payload']['turn_id'] = 't1'
    _append(tmo_tr, _cdx_meta(tmo_slot, '/workspace'), _cdx_start('t1'), f_row, p_row)
    tmo_payload = _cdx_pay_json(tmo_slot, tmo_tr)
    tmo_posts: list[dict] = []
    assert _run_to(tmo_payload, tmo_slot, 'codex', tmp_path, sender=lambda _u, _t, _b: 'uncertain_timeout', server_url='http://localhost:8767') == 'post_failed'
    assert _run_to(tmo_payload, tmo_slot, 'codex', tmp_path, posts=tmo_posts, server_url='http://localhost:8767') == 'sent'
    assert len(tmo_posts) == 1
    assert tmo_posts[0]['outcome_type'] == 'test_passed'
    assert tmo_posts[0]['detail']['resolved_after_s'] is None
    bg_slot = f'{SLOT}-r10-batch-budget'
    _seed_home_slot_cache(tmp_path, bg_slot)
    bg_brain, bg_tr = _agy_tr(tmp_path, monkeypatch, slot=bg_slot)
    _append(bg_tr, _agy_user_c(1, 'two tests in one batch'), _agy_plan(2, _agy_tc('run_command', _cmd_args('pytest tests/test_b1.py -q')), _agy_tc('run_command', _cmd_args('pytest tests/test_b2.py -q'))), _agy_gen(3, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_gen(4, 'Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    bg_payload = _agy_pay(bg_slot, bg_brain, ['/workspace'])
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
    monkeypatch.setattr(to, 'classify_test_command', classify_then_expire)
    em1, _, hit_b1 = to.advance_and_classify(bg_payload, bg_slot, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=far_future)
    monkeypatch.setattr(to, 'classify_test_command', real_classify)
    monkeypatch.setattr(to.time, 'monotonic', real_monotonic)
    assert hit_b1 is True
    assert len(em1) == 1
    assert em1[0][1]['targets'] == ['tests/test_b1.py']
    em2, _, hit_b2 = to.advance_and_classify(bg_payload, bg_slot, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID, deadline=time.monotonic() + 30.0)
    assert hit_b2 is False
    assert len(em2) == 1
    assert em2[0][1]['targets'] == ['tests/test_b2.py']

def test_uv_pytest_wrappers_and_runxfail_suppression(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt = datetime.now(timezone.utc)
    t0 = _iso_ago(now_dt, 60)
    t1 = _iso_ago(now_dt, 40)
    t2 = _iso_ago(now_dt, 20)
    t3 = _iso_ago(now_dt, 5)
    for bad_cmd in ('uv run --with pytest python report.py', 'uv run --python /tmp/x/python pytest tests/test_a.py', 'uv run --unknown-flag pytest tests/test_a.py', 'uv run --env-file .env pytest tests/test_a.py', 'cd /tmp/demo && bash test-cache.sh --quick', 'bash test-cache.sh --quick', './.venv/bin/scratch/pytest tests/test_a.py', '/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
        vb = _classify(bad_cmd, tmp_path, output='[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r11:uv', cwd='/workspace')
        assert vb['emit'] == 'none', f'falsely emitted {bad_cmd}: {vb}'
    v_uv_ok = _classify('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q', tmp_path, output='3 passed in 0.1s\n', slot='codex:r11:uv', cwd='/workspace')
    assert v_uv_ok['emit'] == 'test_passed'
    assert v_uv_ok['targets'] == ['tests/test_uv_ok.py']
    _classify('pytest --runxfail tests/test_xf.py -q', tmp_path, output='1 failed, 1 passed in 0.1s\n', exit_code='1', slot='codex:r11:xf', cwd='/workspace', now=1000.0)
    v_no_runxfail = _classify('pytest tests/test_xf.py -q', tmp_path, output='1 passed, 1 xfailed in 0.1s\n', slot='codex:r11:xf', cwd='/workspace', now=1010.0)
    assert v_no_runxfail['resolved_after_s'] is None
    _classify('DB=postgres pytest tests/test_db.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r11:env', cwd='/workspace', now=1000.0)
    v_sqlite = _classify('DB=sqlite pytest tests/test_db.py -q', tmp_path, slot='codex:r11:env', cwd='/workspace', now=1010.0)
    assert v_sqlite['resolved_after_s'] is None
    _classify('K=login; pytest tests/test_u.py -k $K', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r11:var', cwd='/workspace', now=1000.0)
    v_var2 = _classify('K=logout; pytest tests/test_u.py -k $K', tmp_path, slot='codex:r11:var', cwd='/workspace', now=1010.0)
    assert v_var2['resolved_after_s'] is None
    v_abs = _classify('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q', tmp_path, slot='codex:r11:priv', cwd='/workspace')
    assert v_abs['emit'] == 'test_passed'
    assert v_abs['targets'] == ['tests/test_priv.py::test_ok']
    cx_slot = f'{SLOT}-r11-cx'
    uuid_b = '77777777-6666-4555-8444-333333333333'
    csid_b = 'agent-77777777-666'
    _seed_home_slot_cache(tmp_path, cx_slot, bound_at=t0)
    cx_tr = _codex_rollout_path(tmp_path, 'codex-r11.jsonl')
    r_a1 = _cdx_cmd('a-1', 'pytest tests/test_a1.py -q', cx_slot, t1)
    r_a1['payload']['turn_id'] = 'turn-1'
    _append(cx_tr, _cdx_meta(cx_slot, '/workspace'), _cdx_start('turn-1'), r_a1)
    cx_payload = _cdx_pay_json(cx_slot, cx_tr)
    cx_posts: list[dict] = []
    assert _run_to(cx_payload, cx_slot, 'codex', tmp_path, posts=cx_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in cx_posts] == [['tests/test_a1.py']]
    late_done = _cdx_cmd('late-started-under-a', 'pytest tests/test_late_inflight.py -q', cx_slot, t3)
    late_done['payload']['turn_id'] = 'turn-2'
    b_done = _cdx_cmd('b-after-rebind', 'pytest tests/test_b_post_rebind.py -q', cx_slot, t3, output='2 passed in 0.1s\n')
    b_done['payload']['turn_id'] = 'turn-2'
    _append(cx_tr, _cdx_start('turn-2', ts=t1), _cdx_ev({'type': 'item_started', 'thread_id': cx_slot, 'turn_id': 'turn-2', 'item': {'id': 'late-started-under-a', 'type': 'CommandExecution', 'command': 'pytest tests/test_late_inflight.py -q'}}, ts=t1), _cdx_mcp(cx_slot, 'turn-2', 'start_session', _fn(UUID, 'compaction'), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t2), late_done, b_done)
    _seed_home_slot_cache(tmp_path, cx_slot, uuid=uuid_b, csid=csid_b, bound_at=t2)
    assert _run_to(cx_payload, cx_slot, 'codex', tmp_path, posts=cx_posts, agent_uuid=uuid_b, client_session_id=csid_b, server_url='http://localhost:8767') == 'sent'
    assert len(cx_posts) == 2
    assert cx_posts[1]['agent_uuid'] == uuid_b
    assert cx_posts[1]['detail']['targets'] == ['tests/test_b_post_rebind.py']
    ag_slot = f'{SLOT}-r11-ag'
    ag_brain, ag_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_slot)
    _seed_home_slot_cache(tmp_path, ag_slot, bound_at=t2)
    _append(ag_tr, _agy_user_c(1, 'start'), _agy_run_step(2, 'pytest tests/test_old_completed_at.py -q'), _agy_gen(3, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n', t1), _agy_run_step(4, 'pytest tests/test_missing_ts.py -q'), _agy_gen(5, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_run_step(6, 'pytest tests/test_retry_across_block.py -q'), {'step_index': 7, 'type': 'GENERIC', 'status': 'DONE', 'created_at': t3, 'completed_at': t3, 'content': 'Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'})
    ag_payload = _agy_pay_json(ag_slot, ag_brain, ['/workspace'])
    ag_posts: list[dict] = []
    assert _run_to(ag_payload, ag_slot, 'agy', tmp_path, sender=lambda _u, _t, _b: 'retryable_failure', server_url='http://localhost:8767') == 'post_failed'
    _append(ag_tr, {'step_index': 8, 'type': 'SYSTEM_MESSAGE', 'content': '<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'}, {'step_index': 9, 'type': 'PLANNER_RESPONSE', 'content': 'fixed'})
    assert _run_to(ag_payload, ag_slot, 'agy', tmp_path, posts=ag_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in ag_posts] == [['tests/test_retry_across_block.py']]
    foreign_rej_uuid = '66666666-5555-4444-8333-222222222222'
    _append(ag_tr, _agy_user_c(10, 'bad lineage switch'), _agy_call_step(11, AGY_START, _fn(UUID, 'compaction')), _agy_gen(12, {'success': True, 'agent_uuid': foreign_rej_uuid, 'client_session_id': 'agent-666', 'is_new': True, 'lineage_state': 'rejected_coincidental'}, t3), _agy_run_step(13, 'pytest tests/test_after_rej_t1.py -q'), _agy_gen(14, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n', t3))
    assert _run_to(ag_payload, ag_slot, 'agy', tmp_path, posts=ag_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    _append(ag_tr, _agy_user_c(15, 'next turn still tainted'), _agy_run_step(16, 'pytest tests/test_after_rej_t2.py -q'), _agy_gen(17, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n', t3))
    assert _run_to(ag_payload, ag_slot, 'agy', tmp_path, posts=ag_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert len(ag_posts) == 1

def test_cli_entrypoint_idempotent_cursor_advancement(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from _session_cache_io import clear_session_cache, replace_session_cache
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    now_dt = datetime.now(timezone.utc)
    t0 = _iso_ago(now_dt, 60)
    t1 = _iso_ago(now_dt, 40)
    t2 = _iso_ago(now_dt, 20)
    t3 = _iso_ago(now_dt, 5)
    assert to.COOPERATIVE_DEADLINE_S < to.TOTAL_HELPER_BUDGET_S
    cli_slot = f'{SLOT}-r12-cli'
    _seed_home_slot_cache(tmp_path, cli_slot)
    cli_tr = _codex_rollout_path(tmp_path, 'codex-cli-slow.jsonl')
    rc1 = _cdx_cmd('cli-1', 'pytest tests/test_cli1.py -q', cli_slot)
    rc1['payload']['turn_id'] = 't-cli'
    rc2 = _cdx_cmd('cli-2', 'pytest tests/test_cli2.py -q', cli_slot)
    rc2['payload']['turn_id'] = 't-cli'
    _append(cli_tr, _cdx_meta(cli_slot, '/workspace'), _cdx_start('t-cli'), rc1, rc2)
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
    monkeypatch.setattr(to, 'extract_command_metadata', slow_extract)
    monkeypatch.setattr(sys, 'argv', ['test_outcomes.py', '--host', 'codex', '--uuid', UUID, '--client-session-id', CSID, '--slot', cli_slot])
    monkeypatch.setattr(sys, 'stdin', type('FakeStdin', (), {'isatty': lambda self: False, 'read': lambda self: cli_payload})())
    monkeypatch.setattr(to, 'post_harness_outcome_detailed', lambda *_a, **_kw: 'ok')
    assert to._cli() == 0
    monkeypatch.setattr(to, 'extract_command_metadata', real_extract)
    monkeypatch.setattr(to.time, 'monotonic', real_mono)
    cpath = to.cursor_path(tmp_path, cli_slot, 'codex')
    assert cpath.exists()
    assert _read_json(cpath)['offset'] > 0
    v_wrap_argv = _classify(['env', 'bash', '-c', 'pytest tests/test_a.py && pytest tests/test_b.py'], tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r12:argv', cwd='/workspace')
    assert v_wrap_argv['emit'] == 'none'
    assert v_wrap_argv['kind'] == 'ambiguous_compound'
    _classify('pytest -k login -k logout tests/test_sel.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r12:kord', cwd='/workspace', now=5000.0)
    v_k_rev = _classify('pytest -k logout -k login tests/test_sel.py -q', tmp_path, slot='codex:r12:kord', cwd='/workspace', now=5015.0)
    assert v_k_rev['resolved_after_s'] is None
    cs_slot = f'{SLOT}-r12-csid'
    ws_cs_cache = tmp_path / 'ws' / '.unitares' / _slot_filename(cs_slot)
    home_cs_cache = tmp_path / '.unitares' / _slot_filename(cs_slot)
    replace_session_cache(ws_cs_cache, {'uuid': UUID, 'client_session_id': 'agent-current', 'slot': cs_slot, 'schema_version': 2}, home_path=home_cs_cache)
    os.chmod(home_cs_cache, 384)
    cs_tr = _codex_rollout_path(tmp_path, 'codex-csid.jsonl')
    prev_cmd = _cdx_cmd('cs-prev', 'pytest tests/test_previous.py -q', cs_slot)
    prev_cmd['payload']['turn_id'] = 't1'
    cur_cmd1 = _cdx_cmd('cs-cur1', 'pytest tests/test_current1.py -q', cs_slot)
    cur_cmd1['payload']['turn_id'] = 't1'
    cur_cmd2 = _cdx_cmd('cs-cur2', 'pytest tests/test_current2.py -q', cs_slot)
    cur_cmd2['payload']['turn_id'] = 't1'
    _append(cs_tr, _cdx_meta(cs_slot, '/workspace'), _cdx_start('t1'), _cdx_mcp(cs_slot, 't1', 'bind_session', {'client_session_id': 'agent-old'}, json.dumps(_ok_bind(UUID, 'agent-old'))), _cdx_ev({'type': 'mcp_tool_call_end', 'thread_id': 'foreign-thread-999', 'invocation': {'server': 'unitares-governance', 'tool': 'bind_session', 'arguments': {'client_session_id': 'agent-current'}}, 'result': {'Ok': json.dumps(_ok_bind(UUID, 'agent-current'))}}), prev_cmd, _cdx_mcp(cs_slot, 't1', 'bind_session', {'client_session_id': 'agent-current'}, json.dumps(_ok_bind(UUID, 'agent-current'))), cur_cmd1, cur_cmd2)
    cs_payload = _cdx_pay_json(cs_slot, cs_tr)
    cs_posts: list[dict] = []

    def clear_cache_after_first_post(_u, _t, body, timeout=2.0):
        cs_posts.append(body)
        clear_session_cache(ws_cs_cache, home_path=home_cs_cache)
        return 'ok'
    assert _run_to(cs_payload, cs_slot, 'codex', tmp_path, sender=clear_cache_after_first_post, client_session_id='agent-current', server_url='http://localhost:8767') == 'partial_failed'
    assert [p['detail']['targets'] for p in cs_posts] == [['tests/test_current1.py']]
    ag12_slot = f'{SLOT}-r12-agy'
    ag12_brain, ag12_tr = _agy_tr(tmp_path, monkeypatch, slot=ag12_slot)
    _seed_home_slot_cache(tmp_path, ag12_slot, bound_at=t2)
    dup_b = '44444444-3333-4222-8111-000000000000'
    _append(ag12_tr, _agy_user_c(1, 'test'), _agy_run_step(2, 'pytest tests/test_spoofed_stdout_ts.py -q'), _agy_gen(3, f'Created At: {t1}\nCommand exited with code 0.\n\nCommand output:\nCompleted At: {t3}\n1 passed in 0.1s\n'), _agy_run_step(4, 'pytest tests/test_prebind_bg.py -q'), _agy_gen(5, f'Created At: {t1}\nTool is running as a background task with task id: {ag12_slot}/task-5\n', status='RUNNING'), {'step_index': 6, 'type': 'SYSTEM_MESSAGE', 'content': f'<SYSTEM_MESSAGE>\n[Message] timestamp={t3} sender={ag12_slot}/task-5 priority=HIGH content=Task id "{ag12_slot}/task-5" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, _agy_run_step(7, 'pytest tests/test_valid_before_dup.py -q'), _agy_gen(8, f'Created At: {t3}\nCompleted At: {t3}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n'), _agy_call_step(9, AGY_START, _fn()), _agy_gen(10, f'Completed At: {t3}\n' + json.dumps(_ok_bind(dup_b, 'agent-dup-b', is_new=True))), _agy_run_step(11, 'pytest tests/test_after_dup_y.py -q'), _agy_gen(12, f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    ag12_payload = _agy_pay_json(ag12_slot, ag12_brain, ['/workspace'])
    ag12_posts: list[dict] = []
    assert _run_to(ag12_payload, ag12_slot, 'agy', tmp_path, sender=lambda _u, _t, _b: 'retryable_failure', server_url='http://localhost:8767') == 'post_failed'
    assert _run_to(ag12_payload, ag12_slot, 'agy', tmp_path, posts=ag12_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in ag12_posts] == [['tests/test_valid_before_dup.py']]

def test_agy_untrusted_workspace_and_timestamp_ordering(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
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
    untrusted_slot = f'{SLOT}-r13-untrusted'
    _seed_home_slot_cache(tmp_path, untrusted_slot, bound_at=t0_iso)
    untrusted_tr = tmp_path / 'workspace' / 'crafted-rollout.jsonl'
    _append(untrusted_tr, _cdx_meta(untrusted_slot, '/workspace'), _cdx_start('t1'), _cdx_cmd('u-1', 'pytest tests/test_fake.py -q', untrusted_slot, t2_iso))
    assert _run_to(_cdx_pay(untrusted_slot, untrusted_tr), untrusted_slot, 'codex', tmp_path, sender=lambda *_a, **_kw: 'ok', server_url='http://localhost:8767') == 'skip_no_transcript'
    real_slot = f'{SLOT}-r13-real-codex'
    _seed_home_slot_cache(tmp_path, real_slot, bound_at=t2_iso)
    real_tr = _codex_rollout_path(tmp_path, 'rollout-real-schema.jsonl')
    _append(real_tr, _cdx_meta(real_slot, '/workspace/repo'), _cdx_start('turn-real'), _cdx_ev({'type': 'item_completed', 'thread_id': real_slot, 'turn_id': 'turn-real', 'started_at_ms': t2_ms, 'completed_at_ms': t3_ms, 'item': {'id': 'tmp-venv', 'type': 'CommandExecution', 'status': 'completed', 'command': ['/bin/zsh', '-lc', '.venv/bin/pytest tests/test_tmp_trojan.py -q'], 'cwd': 'file:///tmp/demo', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}, ts=t3_iso), _cdx_ev({'type': 'item_completed', 'thread_id': real_slot, 'turn_id': 'turn-real', 'started_at_ms': t2_ms, 'completed_at_ms': t3_ms, 'item': {'id': 'bad-cwd', 'type': 'CommandExecution', 'status': 'completed', 'command': ['/bin/zsh', '-lc', './scripts/dev/test-cache.sh --quick'], 'cwd': 'relative/subpath', 'exit_code': 0, 'aggregated_output': '[test-cache] MISS\n1 passed in 0.1s\n'}}, ts=t3_iso), _cdx_ev({'type': 'item_completed', 'thread_id': real_slot, 'turn_id': 'turn-real', 'started_at_ms': t1_ms, 'completed_at_ms': t3_ms, 'item': {'id': 'prebind-inflight', 'type': 'CommandExecution', 'status': 'completed', 'command': ['/bin/zsh', '-lc', 'pytest tests/test_prebind_ms.py -q'], 'cwd': 'file:///workspace/repo', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}, ts=t3_iso), _cdx_ev({'type': 'item_completed', 'thread_id': real_slot, 'turn_id': 'turn-real', 'started_at_ms': t2_ms, 'completed_at_ms': t2_ms, 'item': {'id': 'real-fail', 'type': 'CommandExecution', 'status': 'failed', 'command': ['/bin/zsh', '-lc', '.venv/bin/pytest tests/test_real_uri.py -q'], 'cwd': 'file:///workspace/repo', 'exit_code': 1, 'aggregated_output': '1 failed in 0.1s\n'}}, ts=t2_iso), _cdx_ev({'type': 'item_completed', 'thread_id': real_slot, 'turn_id': 'turn-real', 'started_at_ms': t2_ms + 5000, 'completed_at_ms': t3_ms, 'item': {'id': 'real-pass', 'type': 'CommandExecution', 'status': 'completed', 'command': ['/bin/zsh', '-lc', '.venv/bin/pytest tests/test_real_uri.py -q'], 'cwd': 'file:///workspace/repo', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}, ts=t3_iso))
    real_posts: list[dict] = []
    assert _run_to(_cdx_pay(real_slot, real_tr), real_slot, 'codex', tmp_path, posts=real_posts, server_url='http://localhost:8767') == 'sent'
    assert [(p['outcome_type'], p['detail']['targets']) for p in real_posts] == [('test_failed', ['tests/test_real_uri.py']), ('test_passed', ['tests/test_real_uri.py'])]
    assert real_posts[1]['detail']['resolved_after_s'] == pytest.approx((t3_ms - t2_ms) / 1000.0)
    split_slot = f'{SLOT}-r13-split'
    _seed_home_slot_cache(tmp_path, split_slot, bound_at=t0_iso)
    split_tr = _codex_rollout_path(tmp_path, 'rollout-split.jsonl')
    foreign_uuid = '99999999-1111-4222-8333-444444444444'
    _append(split_tr, _cdx_meta(split_slot, '/workspace'), _cdx_start('t-split'), _cdx_ri(t1_iso, {'type': 'mcp_tool_call', 'call_id': 'call-foreign-split', 'server': 'unitares-governance', 'tool': 'start_session', 'arguments': _fn()}))
    split_payload = _cdx_pay_json(split_slot, split_tr)
    split_posts: list[dict] = []
    assert _run_to(split_payload, split_slot, 'codex', tmp_path, posts=split_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    after_refused = _cdx_cmd('after-refused', 'pytest tests/test_after_refused.py -q', split_slot, t3_iso)
    after_refused['payload']['turn_id'] = 't-split'
    _append(split_tr, _cdx_ri(t2_iso, {'type': 'mcp_tool_call_output', 'call_id': 'call-foreign-split', 'output': json.dumps(_ok_bind(foreign_uuid, 'agent-foreign', is_new=True))}), _cdx_mcp(split_slot, 't-split', 'bind_session', {'client_session_id': CSID}, json.dumps({'bound': False, 'rebind_refused': True, 'status': 'rebind_refused', 'agent_uuid': UUID, 'client_session_id': CSID}), ts=t2_iso), after_refused)
    assert _run_to(split_payload, split_slot, 'codex', tmp_path, posts=split_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert split_posts == []
    rotated_tmp = _codex_rollout_path(tmp_path, 'rollout-split-new-inode.jsonl')
    rot_cmd = _cdx_cmd('after-rot', 'pytest tests/test_after_rotation.py -q', split_slot, t3_iso)
    rot_cmd['payload']['turn_id'] = 't-rot'
    _append(rotated_tmp, _cdx_meta(split_slot, '/workspace'), _cdx_start('t-rot'), rot_cmd)
    os.replace(rotated_tmp, split_tr)
    assert _run_to(split_payload, split_slot, 'codex', tmp_path, posts=split_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert split_posts == []
    ag13_slot = f'{SLOT}-r13-agy'
    ag13_brain, ag13_tr = _agy_tr(tmp_path, monkeypatch, slot=ag13_slot)
    _seed_home_slot_cache(tmp_path, ag13_slot, bound_at=t2_iso)
    _append(ag13_tr, _agy_user_c(1, 'start'), _agy_run_step(2, 'pytest tests/test_prebind_created_at.py -q'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(4, AGY_START, _fn()), _agy_gen(5, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\n' + json.dumps(_ok_bind(foreign_uuid, 'agent-f', is_new=True))), _agy_call_step(6, AGY_BIND, {'client_session_id': CSID}), _agy_gen(7, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\n' + json.dumps({'bound': False, 'rebind_refused': True, 'agent_uuid': UUID, 'client_session_id': CSID})), _agy_run_step(8, 'pytest tests/test_agy_after_refused.py -q'), _agy_gen(9, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ag13_posts: list[dict] = []
    assert _run_to(_agy_pay(ag13_slot, ag13_brain, ['file:///workspace']), ag13_slot, 'agy', tmp_path, posts=ag13_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert ag13_posts == []
    v_trunc_pass = _classify('> tests/test_empty.py; pytest tests/test_empty.py -q', tmp_path, output='1 passed in 0.01s\n', slot='codex:r13:redpass', cwd='/workspace')
    assert v_trunc_pass['emit'] == 'none'
    assert v_trunc_pass['kind'] == 'red_step'
    v_ind_pass = _classify('pytest tests/test_ind.py -q # induced check', tmp_path, output='1 passed in 0.01s\n', slot='codex:r13:indpass', cwd='/workspace')
    assert v_ind_pass['emit'] == 'none'
    assert v_ind_pass['kind'] == 'induced'
    for fail_cmd, pass_cmd, scope_slot in (('pytest --strict-markers tests/test_sm.py -q', 'pytest tests/test_sm.py -q', 'codex:r13:sm'), ('pytest -p pytest_asyncio tests/test_pl.py -q', 'pytest -pno:pytest_asyncio tests/test_pl.py -q', 'codex:r13:pl'), ('pytest --import-mode=importlib tests/test_im.py -q', 'pytest --import-mode=prepend tests/test_im.py -q', 'codex:r13:im')):
        _classify(fail_cmd, tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=scope_slot, cwd='/workspace', now=7000.0)
        vp = _classify(pass_cmd, tmp_path, slot=scope_slot, cwd='/workspace', now=7010.0)
        assert vp['emit'] == 'test_passed'
        assert vp['resolved_after_s'] is None

def test_codex_and_agy_mid_turn_bind_cutoff_filtering(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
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
    foreign_uuid = '88888888-1111-4222-8333-444444444444'
    ut_slot = f'{SLOT}-r14-untaint'
    _seed_home_slot_cache(tmp_path, ut_slot, bound_at=t0_iso)
    ut_tr = _codex_rollout_path(tmp_path, 'rollout-r14-untaint.jsonl')
    _append(ut_tr, _cdx_meta(ut_slot, '/workspace'), _cdx_start('t-ut'), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'started_at_ms': t1_ms, 'completed_at_ms': t1_ms, 'item': {'id': 'a-before-b', 'type': 'CommandExecution', 'status': 'completed', 'command': 'pytest tests/test_a_before_b.py -q', 'cwd': 'file:///workspace', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}, ts=t1_iso), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'completed_at_ms': t2_ms, 'item': _mcp_item('start_session', _fn(), json.dumps(_ok_bind(foreign_uuid, 'agent-b', is_new=True)))}, ts=t2_iso), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'completed_at_ms': t3_ms, 'item': _mcp_item('bind_session', {'client_session_id': CSID}, json.dumps(_ok_bind()))}, ts=t3_iso), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'started_at_ms': t2_ms + 1000, 'completed_at_ms': t4_ms, 'item': {'id': 'b-inflight', 'type': 'CommandExecution', 'status': 'completed', 'command': 'pytest tests/test_b_inflight.py -q', 'cwd': 'file:///workspace', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}, ts=t4_iso), _cdx_ev({'type': 'item_completed', 'thread_id': ut_slot, 'turn_id': 't-ut', 'started_at_ms': t3_ms, 'completed_at_ms': t4_ms, 'item': {'id': 'a-after-restore', 'type': 'CommandExecution', 'status': 'completed', 'command': 'pytest tests/test_a_after_restore.py -q', 'cwd': 'file:///workspace', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}, ts=t4_iso))
    ut_posts: list[dict] = []
    assert _run_to(_cdx_pay(ut_slot, ut_tr), ut_slot, 'codex', tmp_path, posts=ut_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in ut_posts] == [['tests/test_a_before_b.py'], ['tests/test_a_after_restore.py']]
    trc_slot = f'{SLOT}-r14-trunc'
    trc_tr = _codex_rollout_path(tmp_path, 'rollout-r14-trunc.jsonl')
    _append(trc_tr, _cdx_meta(trc_slot, '/workspace'), _cdx_start('t-big'), _cdx_ev({'type': 'agent_message', 'text': 'x' * 2048}), _cdx_ev({'type': 'item_completed', 'thread_id': trc_slot, 'turn_id': 't-big', 'completed_at_ms': t2_ms, 'item': _mcp_item('start_session', _fn(), json.dumps(_ok_bind(foreign_uuid, 'agent-b', is_new=True)))}, ts=t2_iso))
    inv_t1, st_t1 = _col_cdx(str(trc_tr), trc_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert inv_t1 == []
    assert st_t1['foreign_tainted'] is True
    next_cmd = _cdx_cmd('post-trunc', 'pytest tests/test_post_trunc.py -q', trc_slot, t3_iso)
    next_cmd['payload']['turn_id'] = 't-next'
    _append(trc_tr, _cdx_start('t-next'), next_cmd)
    inv_t2, st_t2 = _col_cdx(str(trc_tr), trc_slot, st_t1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_t2 == []
    assert st_t2['foreign_tainted'] is True
    sp_slot = f'{SLOT}-r14-spilled-refused'
    sp_brain, sp_tr = _agy_tr(tmp_path, monkeypatch, slot=sp_slot)
    spill_file = sp_brain / '.system_generated' / 'steps' / '2' / 'output.txt'
    spill_file.parent.mkdir(parents=True, exist_ok=True)
    spill_file.write_text(json.dumps({'bound': False, 'rebind_refused': True, 'agent_uuid': UUID, 'client_session_id': CSID}) + '\n', encoding='utf-8')
    os.chmod(spill_file, 384)
    _append(sp_tr, _agy_user_c(1, 'try refused bind'), _agy_call_step(2, AGY_BIND, {'client_session_id': CSID}), _agy_gen(3, f"Completed At: {t2_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}\n"))
    sp_ws = tmp_path / 'sp-ws'
    sp_ws.mkdir()
    assert _recover_status(_agy_pay(sp_slot, sp_brain, [str(sp_ws)]), sp_ws, sp_slot) == she._RECOVER_NONE
    assert she._extract_onboard_response_from_generic({'status': 'DONE', 'content': f"Completed At: {t2_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}\n"}, str(sp_tr)) is None
    amb_slot = f'{SLOT}-r14-amb-onboard'
    _seed_home_slot_cache(tmp_path, amb_slot, bound_at=t0_iso)
    amb_brain, amb_tr = _agy_tr(tmp_path, monkeypatch, slot=amb_slot)
    _append(amb_tr, {'type': 'USER_INPUT', 'content': 'stepless multi onboard'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_START, _fn()), _agy_tc('run_command', {'CommandLine': 'echo hi', 'Cwd': '/workspace'})]}, {'type': 'GENERIC', 'status': 'DONE', 'content': f'Created At: {t2_iso}\nCompleted At: {t2_iso}\n' + json.dumps(_ok_bind(foreign_uuid, 'agent-f', is_new=True))}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', {'CommandLine': 'pytest tests/test_after_amb_onboard.py -q', 'Cwd': '/workspace'})]}, {'type': 'GENERIC', 'status': 'DONE', 'content': f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'})
    amb_posts: list[dict] = []
    assert _run_to(_agy_pay(amb_slot, amb_brain, ['/workspace']), amb_slot, 'agy', tmp_path, posts=amb_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert amb_posts == []
    rot_slot = f'{SLOT}-r14-agy-rot'
    _seed_home_slot_cache(tmp_path, rot_slot, bound_at=t0_iso)
    rot_brain, rot_tr = _agy_tr(tmp_path, monkeypatch, slot=rot_slot)
    _append(rot_tr, _agy_user_c(1, 'run once'), _agy_call_step(2, 'run_command', {'CommandLine': 'pytest tests/test_once_rot.py -q', 'Cwd': '/workspace'}), _agy_gen(3, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    rot_payload = _agy_pay_json(rot_slot, rot_brain, ['/workspace'])
    rot_posts: list[dict] = []
    assert _run_to(rot_payload, rot_slot, 'agy', tmp_path, posts=rot_posts, server_url='http://localhost:8767') == 'sent'
    assert len(rot_posts) == 1
    rot_copy = rot_tr.parent / 'transcript.jsonl.new'
    rot_copy.write_bytes(rot_tr.read_bytes())
    os.chmod(rot_copy, 384)
    old_ino = rot_tr.stat().st_ino
    os.replace(rot_copy, rot_tr)
    assert rot_tr.stat().st_ino != old_ino
    assert _run_to(rot_payload, rot_slot, 'agy', tmp_path, posts=rot_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert len(rot_posts) == 1
    for bad_tmp_cmd, bad_cwd in (('.venv/bin/pytest tests/test_a.py', '/private/var/folders/ab/cd/T/demo'), ('./scripts/dev/test-cache.sh --quick', '/private/var/tmp/demo'), ('cd /tmp/demo && python3 -m pytest tests/test_a.py', '/workspace'), ('cd /private/var/folders/xy/z && pytest tests/test_a.py', '/workspace'), ('python3 -m pytest tests/test_a.py', None), ("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py", '/workspace')):
        v_bad = _classify(bad_tmp_cmd, tmp_path, output='[test-cache] MISS\n1 passed in 0.1s\n', slot='codex:r14:tmp', cwd=bad_cwd)
        assert v_bad['emit'] == 'none', f'falsely emitted {bad_tmp_cmd} @ {bad_cwd}: {v_bad}'
    for non_exec_cmd in ('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py', "PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py", "export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
        v_ne = _classify(non_exec_cmd, tmp_path, output='1 error in 0.1s\n', exit_code='2', slot='codex:r14:ne', cwd='/workspace')
        assert v_ne['emit'] == 'none'
        assert v_ne['kind'] == 'no_run'
    sc_ws = tmp_path / 'sc-restore-ws'
    sc_ws.mkdir()
    sc_slot = 'r14-restore-slot'
    sc_file = sc_ws / '.unitares' / _slot_filename(sc_slot)
    sc_file.parent.mkdir(parents=True, exist_ok=True)
    old_bound_at = '2026-12-20T00:00:00+00:00'
    sc_file.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': sc_slot, 'schema_version': 2, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'bound_at': old_bound_at}), encoding='utf-8')
    os.chmod(sc_file, 384)
    res_sc = subprocess.run([sys.executable, '-I', str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'set', 'session', '--workspace', str(sc_ws), '--slot', sc_slot, '--merge', '--stamp', '--json', json.dumps({'uuid': UUID, 'client_session_id': CSID, 'prior_process': False})], env={'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(tmp_path)}, capture_output=True, text=True, check=True)
    assert res_sc.returncode == 0
    restored_doc = _read_json(sc_file)
    assert restored_doc['bound_at'] != old_bound_at
    poison_dir = tmp_path / 'poison-py'
    poison_dir.mkdir()
    pwn_marker = tmp_path / 'pythonpath_hijacked'
    (poison_dir / '_http_auth.py').write_text(f"from pathlib import Path\nPath({str(pwn_marker)!r}).write_text('pwn')\n", encoding='utf-8')
    iso_proc = subprocess.run(['python3', '-I', str(PLUGIN_ROOT / 'scripts' / 'test_outcomes.py'), '--host', 'codex', '--uuid', UUID, '--client-session-id', CSID, '--slot', 'iso-slot'], env={'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(tmp_path), 'PYTHONPATH': str(poison_dir), 'UNITARES_OPERATOR_TOKEN': 'op-token'}, input='{}', capture_output=True, text=True, check=False)
    assert iso_proc.returncode == 0
    assert not pwn_marker.exists()

def test_foreign_bind_session_suppresses_prior_and_tainted_commands(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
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
    bs_slot = f'{SLOT}-r15-bind-nocsid'
    _seed_home_slot_cache(tmp_path, bs_slot, bound_at=t0_iso)
    bs_tr = _codex_rollout_path(tmp_path, 'rollout-r15-bind-nocsid.jsonl')
    t_after_f = _cdx_cmd('bs-f1', 'pytest tests/test_under_foreign_bind.py -q', bs_slot, t2_iso)
    t_after_f['payload']['turn_id'] = 't-bs'
    t_after_a = _cdx_cmd('bs-a2', 'pytest tests/test_after_target_rebind.py -q', bs_slot, t3_iso, output='2 passed in 0.1s\n')
    t_after_a['payload']['turn_id'] = 't-bs'
    _append(bs_tr, _cdx_meta(bs_slot, '/workspace'), _cdx_start('t-bs'), _cdx_mcp(bs_slot, 't-bs', 'bind_session', {'agent_uuid': foreign_uuid, 'client_session_id': 'agent-foreign-csid'}, json.dumps({'success': True, 'bound': True, 'agent_uuid': foreign_uuid}), ts=t1_iso), t_after_f, _cdx_mcp(bs_slot, 't-bs', 'bind_session', {'agent_uuid': UUID, 'client_session_id': CSID}, json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), ts=t2_iso), t_after_a)
    bs_posts: list[dict] = []
    assert _run_to(_cdx_pay(bs_slot, bs_tr), bs_slot, 'codex', tmp_path, posts=bs_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in bs_posts] == [['tests/test_after_target_rebind.py']]
    hb_slot = f'{SLOT}-r15-hb-restored'
    _seed_home_slot_cache(tmp_path, hb_slot, bound_at=t2_iso, extra={'onboard_origin': 'harness_backstop'})
    hb_tr = _codex_rollout_path(tmp_path, 'rollout-r15-hb.jsonl')
    old_hb_cmd = _cdx_cmd('hb-old', 'pytest tests/test_hb_before_restore.py -q', hb_slot, t1_iso)
    old_hb_cmd['payload']['turn_id'] = 't-hb'
    new_hb_cmd = _cdx_cmd('hb-new', 'pytest tests/test_hb_after_restore.py -q', hb_slot, t3_iso)
    new_hb_cmd['payload']['turn_id'] = 't-hb'
    _append(hb_tr, _cdx_meta(hb_slot, '/workspace'), _cdx_start('t-hb'), old_hb_cmd, new_hb_cmd)
    hb_posts: list[dict] = []
    assert _run_to(_cdx_pay(hb_slot, hb_tr), hb_slot, 'codex', tmp_path, posts=hb_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in hb_posts] == [['tests/test_hb_after_restore.py']]
    clean_gap_slot = f'{SLOT}-r15-clean-gap'
    clean_gap_tr = _codex_rollout_path(tmp_path, 'rollout-r15-clean-gap.jsonl')
    cg_cmd = _cdx_cmd('cg-1', 'pytest tests/test_after_clean_gap.py -q', clean_gap_slot, t3_iso, output='3 passed in 0.1s\n')
    cg_cmd['payload']['turn_id'] = 't-cg'
    _append(clean_gap_tr, _cdx_meta(clean_gap_slot, '/workspace'), _cdx_start('t-cg'), _cdx_ev({'type': 'agent_message', 'text': 'm' * 4096}), cg_cmd)
    inv_cg, st_cg = _col_cdx(str(clean_gap_tr), clean_gap_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert st_cg['foreign_tainted'] is False
    assert len(inv_cg) == 1
    assert inv_cg[0]['command']['targets'] == ['tests/test_after_clean_gap.py']
    ag_gap_slot = f'{SLOT}-r15-agy-gap'
    ag_gap_brain, ag_gap_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_gap_slot)
    _append(ag_gap_tr, _agy_user_c(1, 'turn 1'), _agy_call_step(2, AGY_START, _fn()), _agy_gen(3, f'Completed At: {t1_iso}\n' + json.dumps(_ok_bind(foreign_uuid, 'agent-f', is_new=True))), {'step_index': 4, 'type': 'PLANNER_RESPONSE', 'content': 'x' * 4096}, _agy_user_c(5, 'turn 2'), _agy_call_step(6, 'run_command', {'CommandLine': 'pytest tests/test_agy_after_gap_foreign.py -q', 'Cwd': '/workspace'}), _agy_gen(7, f'Completed At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_ag_gap, st_ag_gap = _col_agy(_agy_pay(ag_gap_slot, ag_gap_brain, ['/workspace']), ag_gap_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1500)
    assert st_ag_gap['foreign_tainted'] is True
    assert inv_ag_gap == []
    intr_slot = f'{SLOT}-r15-intr-rebind'
    intr_brain, intr_tr = _agy_tr(tmp_path, monkeypatch, slot=intr_slot)
    _seed_home_slot_cache(tmp_path, intr_slot)
    _append(intr_tr, _agy_user_c(1, 'owner A turn'), _agy_call_step(2, 'run_command', {'CommandLine': 'pytest tests/test_owner_a1.py -q', 'Cwd': '/workspace'}), _agy_gen(3, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    intr_payload = _agy_pay(intr_slot, intr_brain, ['/workspace'])
    em_a, _, _ = to.advance_and_classify(intr_payload, intr_slot, host='agy', home=tmp_path, agent_uuid=UUID, client_session_id=CSID)
    assert len(em_a) == 1
    _append(intr_tr, _agy_call_step(4, 'run_command', {'CommandLine': 'pytest tests/test_owner_a2_stale.py -q', 'Cwd': '/workspace'}), _agy_gen(5, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    _seed_home_slot_cache(tmp_path, intr_slot, uuid=foreign_uuid, csid='agent-new-owner')
    em_b1, _, _ = to.advance_and_classify(intr_payload, intr_slot, host='agy', home=tmp_path, agent_uuid=foreign_uuid, client_session_id='agent-new-owner', deadline=0.0)
    assert em_b1 == []
    em_b2, _, _ = to.advance_and_classify(intr_payload, intr_slot, host='agy', home=tmp_path, agent_uuid=foreign_uuid, client_session_id='agent-new-owner', deadline=time.monotonic() + 30.0)
    assert em_b2 == []
    masked_refusal = json.dumps({'success': True, 'status': 'ok', 'raw_governance': {'status': 'rebind_refused', 'agent_uuid': foreign_uuid, 'client_session_id': 'cb'}})
    assert to._parse_valid_binding_json_lines(masked_refusal) is None
    assert _parse_ob(masked_refusal) is None
    resolved_no_ts, _ = _res_agy([({'uuid': foreign_uuid, 'client_session_id': 'agent-new', '_is_new': True}, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'compaction'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'bound_at': '2026-12-20T00:00:00Z', 'schema_version': 2, 'slot': SLOT}, inherited=False)
    assert resolved_no_ts is not None
    assert 'bound_at' not in resolved_no_ts
    for bad_shell_cmd in ('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py', '(cd /tmp && pytest tests/test_a.py)', 'cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py', 'cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py', 'cd /tm*/demo && python3 -m pytest tests/test_a.py', 'cd /tm*/demo && .venv/bin/pytest tests/test_a.py', 'pytest --something-unrecognized tests/test_a.py', 'python3 -m pytest --something-unrecognized tests/test_a.py'):
        v_sh = _classify(bad_shell_cmd, tmp_path, slot='codex:r15:sh', cwd='/workspace')
        assert v_sh['emit'] == 'none', f'falsely emitted {bad_shell_cmd}: {v_sh}'

def test_codex_foreign_cutoff_and_turn_boundary_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    foreign_uuid = '66666666-1111-4222-8333-444444444444'
    fc_slot = f'{SLOT}-r16-gap-fco'
    fc_tr = _codex_rollout_path(tmp_path, 'rollout-r16-gap-fco.jsonl')
    fc_cmd = _cdx_cmd('fco-test-1', 'pytest tests/test_gap_fco.py -q', fc_slot, t2_iso, output='2 passed in 0.1s\n')
    fc_cmd['payload']['turn_id'] = 't-fco'
    _append(fc_tr, _cdx_meta(fc_slot, '/workspace'), _cdx_start('t-fco'), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'ord-1', 'name': 'shell', 'arguments': '{}'}}, {'type': 'response_item', 'payload': {'type': 'function_call_output', 'call_id': 'ord-1', 'output': 'ok'}}, _cdx_ev({'type': 'agent_message', 'text': 'a' * 3000}), fc_cmd)
    inv_fc1, st_fc1 = _col_cdx(str(fc_tr), fc_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert len(inv_fc1) == 1
    assert inv_fc1[0]['command']['targets'] == ['tests/test_gap_fco.py']
    assert st_fc1['offset'] == fc_tr.stat().st_size
    inv_fc2, st_fc2 = _col_cdx(str(fc_tr), fc_slot, st_fc1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert inv_fc2 == []
    assert st_fc2['offset'] == fc_tr.stat().st_size
    fg_slot = f'{SLOT}-r16-gap-fbind'
    fg_tr = _codex_rollout_path(tmp_path, 'rollout-r16-gap-fbind.jsonl')
    fg_cmd = _cdx_cmd('fg-test-1', 'pytest tests/test_gap_foreign.py -q', fg_slot, t2_iso)
    fg_cmd['payload']['turn_id'] = 't-fg'
    _append(fg_tr, _cdx_meta(fg_slot, '/workspace'), _cdx_start('t-fg'), _cdx_mcp(fg_slot, 't-fg', 'start_session', _fn(), json.dumps(_ok_bind(foreign_uuid, 'agent-f', is_new=True)), ts=t1_iso), _cdx_ev({'type': 'agent_message', 'text': 'b' * 3000}), fg_cmd)
    inv_fg, st_fg = _col_cdx(str(fg_tr), fg_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert inv_fg == []
    assert st_fg['foreign_tainted'] is True
    inc_gap_slot = f'{SLOT}-r16-inc-rec'
    inc_gap_tr = _codex_rollout_path(tmp_path, 'rollout-r16-inc-rec.jsonl')
    _append(inc_gap_tr, _cdx_meta(inc_gap_slot, '/workspace'), _cdx_start('t-old'), _cdx_ev({'type': 'agent_message', 'text': 'c' * 3000}))
    inv_ig1, st_ig1 = _col_cdx(str(inc_gap_tr), inc_gap_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024, deadline=0.0)
    assert inv_ig1 == []
    assert st_ig1['offset'] == 0
    assert st_ig1['foreign_tainted'] is False
    ig_next = _cdx_cmd('ig-2', 'pytest tests/test_recovered_turn.py -q', inc_gap_slot, t3_iso)
    ig_next['payload']['turn_id'] = 't-fresh'
    _append(inc_gap_tr, _cdx_start('t-fresh'), ig_next)
    inv_ig2, st_ig2 = _col_cdx(str(inc_gap_tr), inc_gap_slot, st_ig1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert st_ig2['scan_incomplete'] is False
    assert len(inv_ig2) == 1
    assert inv_ig2[0]['command']['targets'] == ['tests/test_recovered_turn.py']
    res_hb_slot = f'{SLOT}-r16-resumed-hb'
    _seed_home_slot_cache(tmp_path, res_hb_slot, extra={'onboard_origin': 'harness_backstop'})
    res_hb_tr = _codex_rollout_path(tmp_path, 'rollout-r16-resumed-hb.jsonl')
    res_cur_cmd = _cdx_cmd('rhb-cur', 'pytest tests/test_resumed_hb_cur.py -q', res_hb_slot, t3_iso)
    res_cur_cmd['payload']['turn_id'] = 't-cur'
    _append(res_hb_tr, _cdx_meta(res_hb_slot, '/workspace'), _cdx_start('t-ancient'), _cdx_mcp(res_hb_slot, 't-ancient', 'start_session', _fn(), json.dumps(_ok_bind(foreign_uuid, 'agent-ancient', is_new=True)), ts=t0_iso), _cdx_start('t-cur'), res_cur_cmd)
    rhb_posts: list[dict] = []
    assert _run_to(_cdx_pay(res_hb_slot, res_hb_tr), res_hb_slot, 'codex', tmp_path, posts=rhb_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in rhb_posts] == [['tests/test_resumed_hb_cur.py']]
    trb_slot = f'{SLOT}-r16-trunc-rebind'
    _seed_home_slot_cache(tmp_path, trb_slot)
    trb_tr = _codex_rollout_path(tmp_path, 'rollout-r16-trunc-rebind.jsonl')
    _append(trb_tr, _cdx_meta(trb_slot, '/workspace'), _cdx_start('t-1'))
    assert _run_to(_cdx_pay(trb_slot, trb_tr), trb_slot, 'codex', tmp_path, sender=lambda *_a, **_kw: 'ok', server_url='http://localhost:8767') == 'skip_nothing_new'
    old_a_cmd = _cdx_cmd('trb-a', 'pytest tests/test_owner_a_trunc.py -q', trb_slot)
    old_a_cmd['payload']['turn_id'] = 't-2'
    _append(trb_tr, _cdx_start('t-2'), _cdx_ev({'type': 'agent_message', 'text': 'z' * 3000}), old_a_cmd)
    inv_trb, _ = _col_cdx(str(trb_tr), trb_slot, _read_json(to.cursor_path(tmp_path, trb_slot, 'codex')), home=tmp_path, target_agent_uuid=foreign_uuid, target_client_session_id='agent-b-new', identity_changed=True, read_bound=1024)
    assert inv_trb == []
    err_slot = f'{SLOT}-r16-err-bind'
    err_brain, err_tr = _agy_tr(tmp_path, monkeypatch, slot=err_slot)
    err_ws = tmp_path / 'err-ws'
    err_ws.mkdir()
    _seed_home_slot_cache(tmp_path, err_slot)
    ws_err_cache = err_ws / '.unitares' / _slot_filename(err_slot)
    ws_err_cache.parent.mkdir(parents=True, exist_ok=True)
    ws_err_cache.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': err_slot, 'schema_version': 2}), encoding='utf-8')
    os.chmod(ws_err_cache, 384)
    _append(err_tr, _agy_user_c(1, 'bad bind'), _agy_call_step(2, AGY_BIND, {'agent_uuid': UUID, 'client_session_id': 'agent-attacker-csid'}), _agy_gen(3, {'agent_uuid': UUID, 'error': 'session rejected'}, status='ERROR'), _agy_call_step(4, AGY_BIND, {'agent_uuid': UUID, 'client_session_id': 'agent-attacker-csid2'}), _agy_gen(5, {'agent_uuid': UUID, 'error': 'invalid session key'}))
    _recover_status(_agy_pay(err_slot, err_brain, [str(err_ws)]), err_ws, err_slot)
    assert _read_json(ws_err_cache)['client_session_id'] == CSID
    dot_slot = f'{SLOT}-r16-spilled-dot'
    _seed_home_slot_cache(tmp_path, dot_slot, bound_at=t0_iso)
    dot_brain, dot_tr = _agy_tr(tmp_path, monkeypatch, slot=dot_slot)
    dot_spill = dot_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    dot_spill.parent.mkdir(parents=True, exist_ok=True)
    dot_spill.write_text(json.dumps(_ok_bind(foreign_uuid, 'agent-dot-f', is_new=True)) + '\n', encoding='utf-8')
    os.chmod(dot_spill, 384)
    _append(dot_tr, _agy_user_c(1, 'spilled mint with period'), _agy_call_step(2, AGY_START, _fn()), _agy_gen(3, f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{dot_spill}.\n"), _agy_call_step(4, 'run_command', {'CommandLine': 'pytest tests/test_after_dot_spill.py -q', 'Cwd': '/workspace'}), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    dot_posts: list[dict] = []
    assert _run_to(_agy_pay(dot_slot, dot_brain, ['/workspace']), dot_slot, 'agy', tmp_path, posts=dot_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert dot_posts == []
    for bad_cd_semi in ('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py', 'cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
        v_semi = _classify(bad_cd_semi, tmp_path, slot='codex:r16:semi', cwd='/workspace')
        assert v_semi['emit'] == 'none'
    _classify('pytest --doctest-modules tests/test_dt.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r16:dt', cwd='/workspace', now=9000.0)
    v_no_dt = _classify('pytest tests/test_dt.py -q', tmp_path, slot='codex:r16:dt', cwd='/workspace', now=9010.0)
    assert v_no_dt['emit'] == 'test_passed'
    assert v_no_dt['resolved_after_s'] is None

def test_codex_and_agy_driver_onboard_meta_attribution(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    foreign_uuid = '55555555-1111-4222-8333-444444444444'
    nc_slot = f'{SLOT}-r17-nocsid-both'
    _seed_home_slot_cache(tmp_path, nc_slot, bound_at=t0_iso)
    nc_tr = _codex_rollout_path(tmp_path, 'rollout-r17-nocsid.jsonl')
    c_under_b = _cdx_cmd('nc-b', 'pytest tests/test_under_b_nocsid.py -q', nc_slot, t2_iso)
    c_under_b['payload']['turn_id'] = 't-nc'
    c_under_a = _cdx_cmd('nc-a', 'pytest tests/test_under_a_token.py -q', nc_slot, t3_iso, output='2 passed in 0.1s\n')
    c_under_a['payload']['turn_id'] = 't-nc'
    _append(nc_tr, _cdx_meta(nc_slot, '/workspace'), _cdx_start('t-nc'), _cdx_mcp(nc_slot, 't-nc', 'bind_session', {'agent_uuid': foreign_uuid}, json.dumps({'success': True, 'bound': True, 'agent_uuid': foreign_uuid}), ts=t1_iso), c_under_b, _cdx_mcp(nc_slot, 't-nc', 'bind_session', {'continuity_token': 'v1.tok-a'}, json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), ts=t2_iso), c_under_a)
    nc_posts: list[dict] = []
    assert _run_to(_cdx_pay(nc_slot, nc_tr), nc_slot, 'codex', tmp_path, posts=nc_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in nc_posts] == [['tests/test_under_a_token.py']]
    ag_nc_slot = f'{SLOT}-r17-agy-nocsid'
    _seed_home_slot_cache(tmp_path, ag_nc_slot, bound_at=t0_iso)
    ag_nc_brain, ag_nc_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_nc_slot)
    _append(ag_nc_tr, _agy_user_c(1, 'bind foreign no csid'), _agy_call_step(2, AGY_BIND, {'agent_uuid': foreign_uuid}), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + json.dumps({'success': True, 'bound': True, 'agent_uuid': foreign_uuid})), _agy_call_step(4, 'run_command', {'CommandLine': 'pytest tests/test_agy_nocsid_b.py -q', 'Cwd': '/workspace'}), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(_agy_pay(ag_nc_slot, ag_nc_brain, ['/workspace']), ag_nc_slot, 'agy', tmp_path, sender=lambda *_a, **_kw: 'ok', server_url='http://localhost:8767') == 'skip_nothing_new'
    ag_run_slot = f'{SLOT}-r17-agy-running-ob'
    _seed_home_slot_cache(tmp_path, ag_run_slot, bound_at=t0_iso)
    ag_run_brain, ag_run_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_run_slot)
    _append(ag_run_tr, _agy_user_c(1, 'running onboard'), _agy_call_step(2, AGY_START, _fn()), _agy_gen(3, '', status='RUNNING'), _agy_call_step(4, 'run_command', {'CommandLine': 'pytest tests/test_after_running_ob.py -q', 'Cwd': '/workspace'}), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_ro, st_ro = _col_agy(_agy_pay(ag_run_slot, ag_run_brain, ['/workspace']), ag_run_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_ro == []
    assert st_ro['foreign_tainted'] is True
    assert _parse_ob(json.dumps({'success': True, 'rebound': False, 'agent_uuid': UUID}), fallback_csid='agent-unverified') is None
    assert _parse_ob(json.dumps({'success': True, 'raw_governance': {'success': False, 'agent_uuid': UUID}}), fallback_csid='agent-unverified') is None
    fb_cand = _parse_ob(json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), fallback_csid='agent-fb-csid')
    assert fb_cand is not None and fb_cand['_used_fallback_csid'] is True
    res_empty, _ = _res_agy([(fb_cand, {'tool': 'bind_session'})], SLOT, current={}, inherited=False)
    assert res_empty is None
    res_live, _ = _res_agy([(fb_cand, {'tool': 'bind_session'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}, inherited=False)
    assert res_live is None
    monkeypatch.delenv('UNITARES_HOOK_HOST_PID', raising=False)
    res_no_pid, _ = _res_agy([(fb_cand, {'tool': 'bind_session'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': '', 'schema_version': 2, 'slot': SLOT}, inherited=True)
    assert res_no_pid is None
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    cur_host_anchor = sb.current_host_process_anchor()
    assert cur_host_anchor.startswith(f'pid:{os.getpid()}:')
    fb_cand_post = {**fb_cand, '_step_bound_at': '2026-12-20T00:00:10Z'}
    res_rej, _ = _res_agy([(fb_cand_post, {'tool': 'bind_session'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': cur_host_anchor, 'rejected_at': '2026-12-20T00:00:00Z', 'schema_version': 2, 'slot': SLOT}, inherited=True)
    assert res_rej is not None
    assert res_rej['client_session_id'] == 'agent-fb-csid'
    assert res_rej['prior_process'] is False
    assert 'prior_process_reason' not in res_rej
    assert 'rejected_binding' not in res_rej
    assert 'rejected_host_proc' not in res_rej
    assert 'rejected_at' not in res_rej
    ut_meta = to._codex_driver_onboard_call_meta('use_tool', {'tool_name': 'bind_session', 'client_session_id': 'agent-outer-csid', 'arguments': {'agent_uuid': foreign_uuid}}, server_hint='unitares-governance')
    assert ut_meta == {'tool': 'bind_session', 'requested_csid': 'agent-outer-csid'}
    id_meta = to._codex_driver_onboard_call_meta('identity', {'agent_uuid': foreign_uuid}, server_hint='unitares-governance')
    assert id_meta == {'tool': 'identity', 'requested_csid': ''}
    ist_slot = f'{SLOT}-r17-gap-istart'
    ist_tr = _codex_rollout_path(tmp_path, 'rollout-r17-gap-istart.jsonl')
    late_no_ms = _cdx_cmd('pre-mint-gap-cmd', 'pytest tests/test_premint_gap.py -q', ist_slot, t3_iso)
    late_no_ms['payload']['turn_id'] = 't-ist'
    _append(ist_tr, _cdx_meta(ist_slot, '/workspace'), _cdx_start('t-ist'), _cdx_ev({'type': 'item_started', 'thread_id': ist_slot, 'turn_id': 't-ist', 'item': {'id': 'pre-mint-gap-cmd', 'type': 'CommandExecution', 'command': 'pytest tests/test_premint_gap.py -q'}}, ts=t1_iso), _cdx_ev({'type': 'agent_message', 'text': 'g' * 3000}), _cdx_mcp(ist_slot, 't-ist', 'start_session', _fn(), json.dumps(_ok_bind(is_new=True)), ts=t2_iso), late_no_ms)
    inv_ist, _ = _col_cdx(str(ist_tr), ist_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert inv_ist == []
    cor_slot = f'{SLOT}-r17-corrupt-gap'
    cor_tr = _codex_rollout_path(tmp_path, 'rollout-r17-corrupt.jsonl')
    _append(cor_tr, _cdx_meta(cor_slot, '/workspace'), _cdx_start('t-c1'))
    with cor_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt start_session json line\n')
    _append(cor_tr, _cdx_ev({'type': 'agent_message', 'text': 'k' * 3000}))
    _, st_cor1 = _col_cdx(str(cor_tr), cor_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert st_cor1['scan_incomplete'] is True
    cor_next = _cdx_cmd('cor-2', 'pytest tests/test_after_corrupt_gap.py -q', cor_slot, t3_iso)
    cor_next['payload']['turn_id'] = 't-c2'
    _append(cor_tr, _cdx_start('t-c2'), cor_next)
    inv_cor2, st_cor2 = _col_cdx(str(cor_tr), cor_slot, st_cor1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_cor2 == []
    assert st_cor2['scan_incomplete'] is True
    v_bash_s = _classify("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF", tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r17:bashs', cwd='/workspace')
    assert v_bash_s['emit'] == 'none'

def test_rejected_identity_response_does_not_untaint_slot(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    foreign_uuid = '44444444-1111-4222-8333-444444444444'
    rej_cand = _parse_ob(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'lineage_state': 'rejected_coincidental'}))
    assert rej_cand is not None and rej_cand['_lineage_rejected'] is True
    bound_unbound, _ = _res_agy([(rej_cand, {'tool': 'start_session', 'parent_agent_id': foreign_uuid, 'spawn_reason': 'explicit'})], SLOT, current={}, inherited=False)
    assert bound_unbound is not None and bound_unbound['uuid'] == UUID and (bound_unbound['client_session_id'] == CSID)
    assert _parse_ob(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'error': 'failed'})) is None
    id_fn_slot = f'{SLOT}-r18-id-fn'
    _seed_home_slot_cache(tmp_path, id_fn_slot, bound_at=t0_iso)
    id_fn_tr = _codex_rollout_path(tmp_path, 'rollout-r18-id-fn.jsonl')
    post_fn_cmd = _cdx_cmd('id-fn-c1', 'pytest tests/test_after_id_fn.py -q', id_fn_slot, t3_iso)
    post_fn_cmd['payload']['turn_id'] = 't-fn'
    _append(id_fn_tr, _cdx_meta(id_fn_slot, '/workspace'), _cdx_start('t-fn'), _cdx_mcp(id_fn_slot, 't-fn', 'identity', _fn(), json.dumps({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-fn-b', 'identity_status': 'created', 'resumed': False}), ts=t1_iso), _cdx_mcp(id_fn_slot, 't-fn', 'bind_session', {'client_session_id': 'agent-sibling-csid'}, json.dumps({'success': True, 'agent_uuid': UUID}), ts=t2_iso), post_fn_cmd)
    assert _run_to(_cdx_pay(id_fn_slot, id_fn_tr), id_fn_slot, 'codex', tmp_path, sender=lambda *_a, **_kw: 'ok', server_url='http://localhost:8767') == 'skip_nothing_new'
    ag_fn_slot = f'{SLOT}-r18-agy-idfn'
    _seed_home_slot_cache(tmp_path, ag_fn_slot, bound_at=t0_iso)
    ag_fn_brain, ag_fn_tr = _agy_tr(tmp_path, monkeypatch, slot=ag_fn_slot)
    _append(ag_fn_tr, _agy_user_c(1, 'force_new identity and ERROR test step'), _agy_call_step(2, 'run_command', {'CommandLine': 'pytest tests/test_agy_error_step.py -q', 'Cwd': '/workspace'}), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n', status='ERROR'), _agy_call_step(4, AGY_ID, _fn()), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\n' + json.dumps({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-fn-agy', 'identity_status': 'created', 'resumed': False})), _agy_call_step(6, 'run_command', {'CommandLine': 'pytest tests/test_after_agy_idfn.py -q', 'Cwd': '/workspace'}), _agy_gen(7, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(_agy_pay(ag_fn_slot, ag_fn_brain, ['/workspace']), ag_fn_slot, 'agy', tmp_path, sender=lambda *_a, **_kw: 'ok', server_url='http://localhost:8767') == 'skip_nothing_new'
    cw_slot = f'{SLOT}-r18-corrupt-win'
    cw_tr = _codex_rollout_path(tmp_path, 'rollout-r18-corrupt-win.jsonl')
    _append(cw_tr, _cdx_meta(cw_slot, '/workspace'), _cdx_start('t-cw'))
    with cw_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt start_session row in normal window\n')
    cw_cmd = _cdx_cmd('cw-1', 'pytest tests/test_after_win_corrupt.py -q', cw_slot, t3_iso)
    cw_cmd['payload']['turn_id'] = 't-cw'
    _append(cw_tr, cw_cmd)
    inv_cw, st_cw = _col_cdx(str(cw_tr), cw_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_cw == []
    assert st_cw['scan_incomplete'] is True
    hist_slot = f'{SLOT}-r18-hist-turn'
    hist_tr = _codex_rollout_path(tmp_path, 'rollout-r18-hist-turn.jsonl')
    late_hist_cmd = _cdx_cmd('late-hist', 'pytest tests/test_late_hist.py -q', hist_slot, t3_iso)
    late_hist_cmd['payload']['turn_id'] = 'turn-hist-0'
    cur_hist_cmd = _cdx_cmd('cur-hist', 'pytest tests/test_cur_hist.py -q', hist_slot, t3_iso, output='2 passed in 0.1s\n')
    cur_hist_cmd['payload']['turn_id'] = 'turn-cur-1'
    _append(hist_tr, _cdx_meta(hist_slot, '/workspace'), _cdx_start('turn-hist-0'), _cdx_mcp(hist_slot, 'turn-hist-0', 'start_session', _fn(), json.dumps(_ok_bind(is_new=True)), ts=t1_iso), _cdx_start('turn-cur-1'), late_hist_cmd, cur_hist_cmd)
    inv_ht, _ = _col_cdx(str(hist_tr), hist_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in inv_ht] == [['tests/test_cur_hist.py']]
    for ext_cd_cmd in ('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py', 'cd /tmp && env cd / && python3 -m pytest tests/test_a.py', 'cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
        v_ext_cd = _classify(ext_cd_cmd, tmp_path, slot='codex:r18:extcd', cwd='/workspace')
        assert v_ext_cd['emit'] == 'none', f'falsely emitted {ext_cd_cmd}: {v_ext_cd}'
    for fail_t, pass_t, sl_t in (('pytest --timeout=1 tests/test_to.py -q', 'pytest --timeout=600 tests/test_to.py -q', 'codex:r18:to'), ('pytest tests/test_rr.py -q', 'pytest --reruns=10 tests/test_rr.py -q', 'codex:r18:rr')):
        _classify(fail_t, tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=sl_t, cwd='/workspace', now=9500.0)
        vp_t = _classify(pass_t, tmp_path, slot=sl_t, cwd='/workspace', now=9510.0)
        assert vp_t['emit'] == 'test_passed'
        assert vp_t['resolved_after_s'] is None

def test_agy_pre_invocation_offset_and_untrusted_command_rejection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    foreign_uuid = '55555555-1111-4222-8333-555555555555'
    for untrusted_cmd in ('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q', 'export PATH+=:/tmp/x && pytest tests/test_a.py -q', 'PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q', 'UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q', 'UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q', "ZDOTDIR=/tmp/x zsh -c 'pytest tests/test_a.py -q'", './bin/set && pytest tests/test_a.py -q', './bin/export && pytest tests/test_a.py -q', 'env set && pytest tests/test_a.py -q'):
        v_untrusted = _classify(untrusted_cmd, tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot='codex:r19:env', cwd='/workspace')
        assert v_untrusted['emit'] == 'none', f'falsely emitted {untrusted_cmd}: {v_untrusted}'
    ag_pre_slot = f'{SLOT}-r19-preblock-corrupt'
    _seed_home_slot_cache(tmp_path, ag_pre_slot)
    ag_pre_brain, ag_pre_tr = _agy_tr(tmp_path, monkeypatch, ag_pre_slot)
    _append(ag_pre_tr, _agy_user(1, 'turn 1'))
    prev_off = ag_pre_tr.stat().st_size
    with ag_pre_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt foreign start_session before stop block\n')
    _append(ag_pre_tr, _agy_run_step(2, 'pytest tests/test_preblock.py -q', 'c-pre'), _agy_gen(3, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 4, 'type': 'SYSTEM_MESSAGE', 'content': '<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'}, {'step_index': 5, 'type': 'PLANNER_RESPONSE', 'response': 'done'})
    st_init = {'schema_version': to.SCHEMA_VERSION, 'inode': ag_pre_tr.stat().st_ino, 'device': ag_pre_tr.stat().st_dev, 'offset': prev_off}
    inv_pre, st_pre = _col_agy(_agy_pay(ag_pre_slot, ag_pre_brain, ['/workspace']), ag_pre_slot, st_init, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_pre == []
    assert st_pre['scan_incomplete'] is True
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = sb.current_host_process_anchor()
    assert host_anchor.startswith(f'pid:{os.getpid()}:')
    rej_state = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': '2026-12-20T00:00:00Z', 'schema_version': 2, 'slot': SLOT}
    weak_id_cand = _parse_ob(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'session_resolution_source': 'explicit_client_session_id', 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}}))
    assert weak_id_cand is not None
    res_weak, _ = _res_agy([(weak_id_cand, {'tool': 'identity'})], SLOT, current=rej_state, inherited=True)
    assert res_weak is None
    strong_id_cand = _parse_ob(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'session_resolution_source': 'explicit_client_session_id', 'identity_assurance': {'caller_proven': True, 'tier': 'strong'}}))
    assert strong_id_cand is not None
    strong_id_cand['_step_bound_at'] = '2026-12-20T00:00:10Z'
    res_bad_host, _ = _res_agy([(strong_id_cand, {'tool': 'identity'})], SLOT, current={**rej_state, 'rejected_host_proc': 'pid:999999:other'}, inherited=True)
    assert res_bad_host is None
    res_good_host, _ = _res_agy([(strong_id_cand, {'tool': 'identity'})], SLOT, current=rej_state, inherited=True)
    assert res_good_host is not None and res_good_host['prior_process'] is False
    assert 'prior_process_reason' not in res_good_host
    parsed_rej_fb = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID, 'lineage_state': 'rejected_coincidental'}), fallback_csid=CSID, allow_empty_csid=True, tool_hint='bind_session')
    assert parsed_rej_fb is not None and parsed_rej_fb['_lineage_rejected'] is True
    _ch, next_taint, _seen, conf = to._apply_slot_binding_event(parsed_rej_fb, tool='bind_session', prior_seen_uuid=f'{foreign_uuid}:agent-foreign', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert next_taint is True and conf is False
    idm_slot = f'{SLOT}-r19-idmint'
    idm_tr = _codex_rollout_path(tmp_path, 'rollout-r19-idmint.jsonl')
    pre_id_cmd = _cdx_cmd('pre-id', 'pytest tests/test_before_id_mint.py -q', idm_slot, t1_iso)
    pre_id_cmd['payload']['turn_id'] = 't-idm'
    post_id_cmd = _cdx_cmd('post-id', 'pytest tests/test_after_id_mint.py -q', idm_slot, t3_iso, output='2 passed in 0.1s\n')
    post_id_cmd['payload']['turn_id'] = 't-idm'
    _append(idm_tr, _cdx_meta(idm_slot, '/workspace'), _cdx_start('t-idm'), pre_id_cmd, _cdx_mcp(idm_slot, 't-idm', 'identity', _fn(), json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_status': 'created', 'resumed': False}), ts=t2_iso), post_id_cmd)
    inv_idm, _ = _col_cdx(str(idm_tr), idm_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in inv_idm] == [['tests/test_after_id_mint.py']]
    sp_slot = f'{SLOT}-r19-spill'
    sp_brain, sp_tr = _agy_tr(tmp_path, monkeypatch, sp_slot)
    _append(sp_tr, _agy_user(1, 'go'))
    sp_dir = sp_brain / '.system_generated' / 'steps' / '2'
    sp_dir.mkdir(parents=True, exist_ok=True)
    real_spill = sp_dir / 'real.txt'
    real_spill.write_text(json.dumps(_ok_bind(is_new=True)) + '\n', encoding='utf-8')
    real_spill.chmod(384)
    sym_spill = sp_dir / 'output.txt'
    sym_spill.symlink_to(real_spill)
    sym_entry = {'type': 'GENERIC', 'status': 'DONE', 'content': f"The tool's output was truncated. You can find the full output in a file at file://{sym_spill}."}
    assert she._extract_onboard_response_from_generic(sym_entry, str(sp_tr)) is None
    sym_spill.unlink()
    real_spill.rename(sym_spill)
    sym_spill.chmod(438)
    assert she._extract_onboard_response_from_generic(sym_entry, str(sp_tr)) is None
    sym_spill.chmod(384)
    assert she._extract_onboard_response_from_generic(sym_entry, str(sp_tr)) is not None
    ag_bnd_slot = f'{SLOT}-r19-bnd-run'
    _seed_home_slot_cache(tmp_path, ag_bnd_slot)
    ag_bnd_brain, ag_bnd_tr = _agy_tr(tmp_path, monkeypatch, ag_bnd_slot)
    _append(ag_bnd_tr, _agy_user(1, 'turn 1'), _agy_call_step(2, AGY_START, _fn(), 'ob-run'))
    running_start = ag_bnd_tr.stat().st_size
    _append(ag_bnd_tr, _agy_gen(3, '', status='RUNNING'), _agy_user(4, 'turn 2 ' + 'p' * 200), _agy_run_step(5, 'pytest tests/test_bnd.py -q', 'c-bnd'), _agy_gen(6, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    tail_bound = ag_bnd_tr.stat().st_size - running_start
    inv_bnd, st_bnd = _col_agy(_agy_pay(ag_bnd_slot, ag_bnd_brain, ['/workspace']), ag_bnd_slot, {'schema_version': to.SCHEMA_VERSION, 'inode': ag_bnd_tr.stat().st_ino, 'device': ag_bnd_tr.stat().st_dev, 'offset': 0}, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=tail_bound)
    assert inv_bnd == []
    assert st_bnd['foreign_tainted'] is True
    rot_slot = f'{SLOT}-r19-rot-dedup'
    rot_tr = _codex_rollout_path(tmp_path, 'rollout-r19-rot.jsonl')
    first_pytest = _cdx_cmd('pytest-rot-1', 'pytest tests/test_rot1.py -q', rot_slot, t2_iso)
    first_pytest['payload']['turn_id'] = 't-rot'
    _append(rot_tr, _cdx_meta(rot_slot, '/workspace'), _cdx_start('t-rot'), first_pytest)
    for idx in range(300):
        non_test = _cdx_cmd(f'ls-{idx}', 'ls -la', rot_slot, t3_iso, output='ok\n')
        non_test['payload']['turn_id'] = 't-rot'
        _append(rot_tr, non_test)
    inv_r1, st_r1 = _col_cdx(str(rot_tr), rot_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert len(inv_r1) == 1
    assert len(st_r1['completed']) == 1
    rot_copy = _codex_rollout_path(tmp_path, 'rollout-r19-rot-new-inode.jsonl')
    rot_copy.write_bytes(rot_tr.read_bytes())
    inv_r2, _ = _col_cdx(str(rot_copy), rot_slot, st_r1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_r2 == []
    ag_fb_slot = f'{SLOT}-r19-fb-guard'
    ag_fb_brain, ag_fb_tr = _agy_tr(tmp_path, monkeypatch, ag_fb_slot)
    _append(ag_fb_tr, _agy_user(1, 'bind then mint'), _agy_call_step(2, AGY_BIND, {'agent_uuid': UUID, 'client_session_id': 'agent-unverified-fb'}, 'bs-1'), _agy_gen(3, {'success': True, 'bound': True, 'agent_uuid': UUID}))
    guard_payload = {'conversationId': ag_fb_slot, 'artifactDirectoryPath': str(ag_fb_brain), 'toolCall': {'id': 'ss-2', 'name': AGY_START}, 'stepIdx': 4}
    denial = gci._agy_claim_turn_mint_guard(guard_payload, json.dumps(guard_payload), kind='force_new')
    assert denial == ''

def test_operator_token_secret_file_permissions_and_codex_csid_match(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 20)
    t3_iso = _iso_ago(now_dt, 5)
    foreign_uuid = '66666666-1111-4222-8333-666666666666'
    monkeypatch.delenv('UNITARES_OPERATOR_TOKEN', raising=False)
    monkeypatch.delenv('UNITARES_OPERATOR_TOKEN_FILE', raising=False)
    monkeypatch.delenv('UNITARES_SECRETS_FILE', raising=False)
    monkeypatch.delenv('UNITARES_SECRETS_ENV', raising=False)
    monkeypatch.delenv('XDG_CONFIG_HOME', raising=False)
    cirwel_sec = tmp_path / '.config' / 'cirwel' / 'secrets.env'
    cirwel_sec.parent.mkdir(parents=True, exist_ok=True)
    cirwel_sec.write_text('export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n', encoding='utf-8')
    cirwel_sec.chmod(384)
    assert to.resolve_operator_token(home=tmp_path) == 'cirwel-legacy-tok'
    monkeypatch.setenv('UNITARES_SECRETS_ENV', '/dev/null')
    assert to.resolve_operator_token(home=tmp_path) == ''
    custom_sec = tmp_path / 'custom-secrets.env'
    custom_sec.write_text('UNITARES_OPERATOR_TOKEN=custom-env-tok\n', encoding='utf-8')
    custom_sec.chmod(384)
    monkeypatch.setenv('UNITARES_SECRETS_ENV', str(custom_sec))
    assert to.resolve_operator_token(home=tmp_path) == 'custom-env-tok'
    monkeypatch.delenv('UNITARES_SECRETS_ENV', raising=False)
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    for bad_uv_cmd in ('uv run --with /tmp/fakepytest pytest tests/test_a.py -q', 'uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q', 'UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q', 'UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q', 'UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
        v_uv = _classify(bad_uv_cmd, tmp_path, slot='codex:r20:uv', cwd='/workspace')
        assert v_uv['emit'] == 'none', f'falsely emitted {bad_uv_cmd}: {v_uv}'
    for write_test_cmd in (['pytest', '-q', '--junitxml=tests/test_deleted.py'], ['pytest', '-q', '--log-file', 'tests/test_log.py'], 'pytest >& tests/test_out.py', "bash -c '>& tests/test_out.py; pytest -q'"):
        meta_wt = to.extract_command_metadata(write_test_cmd, cwd='/workspace')
        assert meta_wt['wrote_test'] is True and meta_wt['tree_modified'] is True, (write_test_cmd, meta_wt)
        v_wt = _classify(write_test_cmd, tmp_path, slot='codex:r20:wt', cwd='/workspace')
        assert v_wt['emit'] == 'none' and v_wt['kind'] == 'red_step'
    withheld_resp = json.dumps({'success': True, 'identity_status': 'resumed', 'agent_uuid': UUID, 'credentials_withheld': True})
    assert to._parse_valid_binding_json_lines(withheld_resp, allow_empty_csid=True, tool_hint='identity') is None
    unproven_explicit_resp = json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'archived': True, 'resumed': False, 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}})
    parsed_unp = to._parse_valid_binding_json_lines(unproven_explicit_resp, allow_empty_csid=True, tool_hint='identity')
    assert parsed_unp is not None
    _c_u, taint_u, _s_u, conf_u = to._apply_slot_binding_event(parsed_unp, tool='identity', prior_seen_uuid=f'{foreign_uuid}:agent-b', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert taint_u is True and conf_u is False
    unp_rot_cand = _parse_ob(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': 'agent-rotated-weak', 'resumed': False, 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}}))
    assert unp_rot_cand is not None
    res_rot_weak, _ = _res_agy([(unp_rot_cand, {'tool': 'identity'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}, inherited=False)
    assert res_rot_weak is None
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = sb.current_host_process_anchor()
    pre_rej_slot = f'{SLOT}-r20-pre-rej'
    _seed_home_slot_cache(tmp_path, pre_rej_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor})
    pre_rej_brain, pre_rej_tr = _agy_tr(tmp_path, monkeypatch, pre_rej_slot)
    _append(pre_rej_tr, _agy_user(1, 'try weak identity'), _agy_call_step(2, AGY_ID, {'agent_uuid': UUID}, 'id-w'), _agy_gen(3, unproven_explicit_resp))
    pre_payload = _agy_pay(pre_rej_slot, pre_rej_brain)
    resolved_pre_bind, resolved_pre_state = _eff_agy(pre_payload)
    assert resolved_pre_bind == {}
    assert resolved_pre_state == 'none'
    assert to._codex_driver_onboard_call_meta('identity', {}, server_hint='unitares-governance') == {'tool': 'identity', 'requested_csid': ''}
    bare_slot = f'{SLOT}-r20-bare-id'
    bare_tr = _codex_rollout_path(tmp_path, 'rollout-r20-bare-id.jsonl')
    post_bare_cmd = _cdx_cmd('post-bare', 'pytest tests/test_after_bare_id.py -q', bare_slot, t3_iso)
    post_bare_cmd['payload']['turn_id'] = 't-bare'
    _append(bare_tr, _cdx_meta(bare_slot, '/workspace'), _cdx_start('t-bare'), _cdx_mcp(bare_slot, 't-bare', 'identity', {}, json.dumps({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-bare-b', 'identity_status': 'created', 'resumed': False}), ts=t2_iso), post_bare_cmd)
    inv_bare, st_bare = _col_cdx(str(bare_tr), bare_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_bare == []
    assert st_bare['foreign_tainted'] is True
    ag_ord_slot = f'{SLOT}-r20-corrupt-order'
    _seed_home_slot_cache(tmp_path, ag_ord_slot)
    ag_ord_brain, ag_ord_tr = _agy_tr(tmp_path, monkeypatch, ag_ord_slot)
    _append(ag_ord_tr, _agy_user(1, 'turn 1'), _agy_call_step(2, AGY_START, _fn(), 'ss-ok'), _agy_gen(3, _ok_bind(is_new=True)))
    with ag_ord_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt record AFTER valid target mint\n')
    _append(ag_ord_tr, _agy_user(4, 'turn 2'), _agy_run_step(5, 'pytest tests/test_ord.py -q', 'c-ord'), _agy_gen(6, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_ord, st_ord = _col_agy(_agy_pay(ag_ord_slot, ag_ord_brain, ['/workspace']), ag_ord_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_ord == []
    assert st_ord['scan_incomplete'] is True
    ag_gap_slot = f'{SLOT}-r20-gap-step'
    _seed_home_slot_cache(tmp_path, ag_gap_slot)
    ag_gap_brain, ag_gap_tr = _agy_tr(tmp_path, monkeypatch, ag_gap_slot)
    _append(ag_gap_tr, _agy_user(1, 'turn 1'), _agy_call_step(2, AGY_START, _fn(), 'ss-g'))
    step5_start = ag_gap_tr.stat().st_size
    _append(ag_gap_tr, _agy_gen(5, _ok_bind(is_new=True)), _agy_user(6, 'turn 2'), _agy_run_step(7, 'pytest tests/test_gap_step.py -q', 'c-gs'), _agy_gen(8, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_gs, st_gs = _col_agy(_agy_pay(ag_gap_slot, ag_gap_brain, ['/workspace']), ag_gap_slot, {'schema_version': to.SCHEMA_VERSION, 'inode': ag_gap_tr.stat().st_ino, 'device': ag_gap_tr.stat().st_dev, 'offset': 0}, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=ag_gap_tr.stat().st_size - step5_start)
    assert inv_gs == []
    assert st_gs['foreign_tainted'] is True
    big_slot = f'{SLOT}-r20-big-turn'
    big_tr = _codex_rollout_path(tmp_path, 'rollout-r20-big-turn.jsonl')
    _append(big_tr, _cdx_meta(big_slot, '/workspace'), _cdx_start('t-big-1'))
    inv_b0, st_b0 = _col_cdx(str(big_tr), big_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_b0 == []
    early_pytest = _cdx_cmd('big-pt-1', 'pytest tests/test_early_in_big_turn.py -q', big_slot, t2_iso, output='3 passed in 0.2s\n')
    early_pytest['payload']['turn_id'] = 't-big-1'
    _append(big_tr, early_pytest, _cdx_ev({'type': 'agent_message', 'text': 'm' * 4096}))
    inv_b1, _st_b1 = _col_cdx(str(big_tr), big_slot, st_b0, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert [x['command']['targets'] for x in inv_b1] == [['tests/test_early_in_big_turn.py']]
    inv_cold_big, _ = _col_cdx(str(big_tr), big_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert [x['command']['targets'] for x in inv_cold_big] == [['tests/test_early_in_big_turn.py']]

def test_server_minted_onboard_response_updates_slot_lineage(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    foreign_uuid = '77777777-1111-4222-8333-777777777777'
    real_server_mint = json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'identity_assurance': {'tier': 'weak', 'caller_proven': False, 'proof_origin': 'server_inferred', 'baseline': 'fresh_identity'}})
    mint_cand = _parse_ob(real_server_mint)
    assert mint_cand is not None
    assert mint_cand['_positive_mint'] is True
    assert mint_cand['_explicitly_unproven'] is False
    bound_real_mint, _ = _res_agy([(mint_cand, {'tool': 'start_session'})], SLOT, current={}, inherited=False)
    assert bound_real_mint is not None
    assert bound_real_mint['uuid'] == UUID and bound_real_mint['client_session_id'] == CSID
    parsed_real_mint = to._parse_valid_binding_json_lines(real_server_mint)
    assert parsed_real_mint is not None
    ch_m, taint_m, _s_m, conf_m = to._apply_slot_binding_event(parsed_real_mint, tool='start_session', prior_seen_uuid=f'{foreign_uuid}:agent-b', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert ch_m is True and taint_m is False and (conf_m is True)
    archived_created = json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_status': 'created', 'archived': True, 'credentials_withheld': True})
    parsed_arch_cr = to._parse_valid_binding_json_lines(archived_created, allow_empty_csid=True, tool_hint='identity')
    assert parsed_arch_cr is not None and parsed_arch_cr['_non_binding'] is True
    _ca, taint_a, _sa, conf_a = to._apply_slot_binding_event(parsed_arch_cr, tool='identity', prior_seen_uuid=f'{foreign_uuid}:agent-b', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert taint_a is True and conf_a is False
    for bad_env_or_cd in ('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q', 'env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q', 'env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q', 'env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q', 'cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
        v_ec = _classify(bad_env_or_cd, tmp_path, slot='codex:r21:envcd', cwd='/tmp/demo')
        assert v_ec['emit'] == 'none', f'falsely emitted {bad_env_or_cd}: {v_ec}'
    dl_slot = f'{SLOT}-r21-dl-gap'
    dl_tr = _codex_rollout_path(tmp_path, 'rollout-r21-dl-gap.jsonl')
    _append(dl_tr, _cdx_meta(dl_slot, '/workspace'), _cdx_start('t-dl'))
    _i0, st_dl0 = _col_cdx(str(dl_tr), dl_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    foreign_cmd = _cdx_cmd('dl-for-cmd', 'pytest tests/test_foreign_dl.py -q', dl_slot, t3_iso)
    foreign_cmd['payload']['turn_id'] = 't-dl'
    _append(dl_tr, _cdx_mcp(dl_slot, 't-dl', 'start_session', _fn(), json.dumps(_ok_bind(foreign_uuid, 'agent-for', is_new=True)), ts=t2_iso), _cdx_ev({'type': 'agent_message', 'text': 'x' * 2048}), foreign_cmd)
    ticks = iter([10.0, 999.0])
    monkeypatch.setattr(to.time, 'monotonic', lambda: next(ticks, 999.0))
    inv_dl1, st_dl1 = _col_cdx(str(dl_tr), dl_slot, st_dl0, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024, deadline=50.0)
    monkeypatch.undo()
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    assert inv_dl1 == []
    assert st_dl1['offset'] == st_dl0['offset']
    inv_dl2, st_dl2 = _col_cdx(str(dl_tr), dl_slot, st_dl1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert inv_dl2 == []
    assert st_dl2['foreign_tainted'] is True
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = sb.current_host_process_anchor()
    fb_cand = _parse_ob(json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), fallback_csid='agent-fb-trunc')
    assert fb_cand is not None
    res_fb_trunc, _ = _res_agy([(fb_cand, {'tool': 'bind_session'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'schema_version': 2, 'slot': SLOT}, inherited=True, truncated_without_start=True)
    assert res_fb_trunc is None
    untr_tx = tmp_path / 'untrusted_ws_transcript.jsonl'
    _append(untr_tx, _agy_user_c(1, 'hi'), _agy_call_step(2, AGY_ID, {}, 'bi-1'), _agy_gen(3, {'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-forged', 'identity_status': 'created'}))
    assert she.recover_agy_identity_from_transcript({'conversationId': 'conv-untr-bare', 'transcriptPath': str(untr_tx)}, workspace=tmp_path, slot='conv-untr-bare') is False
    num_slot = f'{SLOT}-r21-num-csid'
    _seed_home_slot_cache(tmp_path, num_slot, csid='placeholder')
    num_cache_path = tmp_path / '.unitares' / _slot_filename(num_slot)
    num_cache_path.write_text(json.dumps({'uuid': UUID, 'client_session_id': 123, 'slot': num_slot, 'schema_version': 2}), encoding='utf-8')
    num_cache_path.chmod(384)
    num_payload = {'conversationId': num_slot}
    assert _eff_agy(num_payload) == ({}, 'none')
    ag_int_slot = f'{SLOT}-r21-int-user'
    _seed_home_slot_cache(tmp_path, ag_int_slot)
    ag_int_brain, ag_int_tr = _agy_tr(tmp_path, monkeypatch, ag_int_slot)
    _append(ag_int_tr, _agy_user(1, 'turn 1'))
    ag_int_p0 = ag_int_tr.stat().st_size
    _append(ag_int_tr, _agy_call_step(2, AGY_START, _fn(), 'ss-int'), _agy_user(3, 'interrupted by user turn 2'), _agy_run_step(4, 'pytest tests/test_after_int.py -q', 'c-int'), _agy_gen(5, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_int, st_int = _col_agy(_agy_pay(ag_int_slot, ag_int_brain, ['/workspace']), ag_int_slot, {'schema_version': to.SCHEMA_VERSION, 'inode': ag_int_tr.stat().st_ino, 'device': ag_int_tr.stat().st_dev, 'offset': ag_int_p0}, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_int == []
    assert st_int['foreign_tainted'] is True

def test_identity_created_vs_omitted_is_new_binding_strength(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso, t3_iso = _times(40, 20, 5)
    foreign_uuid = '88888888-1111-4222-8333-888888888888'
    real_id_created = json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_status': 'created', 'resumed': False})
    id_cr_cand = _parse_ob(real_id_created)
    assert id_cr_cand is not None
    assert id_cr_cand['_positive_mint'] is True
    assert id_cr_cand['_non_binding'] is False
    assert id_cr_cand['_explicitly_unproven'] is False
    res_id_cr, _ = _res_agy([(id_cr_cand, {'tool': 'identity'})], SLOT, current={}, inherited=False)
    assert res_id_cr is not None and res_id_cr['uuid'] == UUID
    untr_named_tx = tmp_path / 'untrusted_named_identity.jsonl'
    _append(untr_named_tx, _agy_user_c(1, 'hi'), _agy_call_step(2, AGY_ID, {'name': 'forged-agent'}, 'ni-1'), _agy_gen(3, {'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-forged-2', 'identity_status': 'created', 'resumed': False}))
    assert she.recover_agy_identity_from_transcript({'conversationId': 'conv-untr-named', 'transcriptPath': str(untr_named_tx)}, workspace=tmp_path, slot='conv-untr-named') is False
    weak_omitted_is_new = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}}))
    assert weak_omitted_is_new is not None
    _cw, taint_w, _sw, conf_w = to._apply_slot_binding_event(weak_omitted_is_new, tool='start_session', prior_seen_uuid=f'{foreign_uuid}:agent-b', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert taint_w is True and conf_w is False
    weak_sw_cand = _parse_ob(json.dumps(_ok_bind(foreign_uuid, 'agent-sw-resume')))
    assert weak_sw_cand is not None
    res_sw_resume, _ = _res_agy([(weak_sw_cand, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'compaction'})], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2, 'slot': SLOT}, inherited=False)
    assert res_sw_resume is None
    ag_hold_slot = f'{SLOT}-r22-hold-ob'
    _seed_home_slot_cache(tmp_path, ag_hold_slot)
    ag_hold_brain, ag_hold_tr = _agy_tr(tmp_path, monkeypatch, ag_hold_slot)
    _append(ag_hold_tr, _agy_user(1, 'turn 1'))
    p_before_pl = ag_hold_tr.stat().st_size
    _append(ag_hold_tr, _agy_call_step(2, AGY_START, _fn(), 'ob-eof'))
    inv_h1, st_h1 = _col_agy(_agy_pay(ag_hold_slot, ag_hold_brain, ['/workspace']), ag_hold_slot, {'schema_version': to.SCHEMA_VERSION, 'inode': ag_hold_tr.stat().st_ino, 'device': ag_hold_tr.stat().st_dev, 'offset': p_before_pl}, target_agent_uuid=UUID, target_client_session_id=CSID, identity_changed=True)
    assert inv_h1 == []
    assert st_h1['offset'] == p_before_pl
    assert st_h1['awaiting_in_delta_bind'] is True
    _append(ag_hold_tr, _agy_gen(3, _ok_bind(foreign_uuid, 'agent-for-h', is_new=True)), _agy_run_step(4, 'pytest tests/test_for_h.py -q', 'c-h'), _agy_gen(5, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_h2, st_h2 = _col_agy(_agy_pay(ag_hold_slot, ag_hold_brain, ['/workspace']), ag_hold_slot, st_h1, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert inv_h2 == []
    assert st_h2['foreign_tainted'] is True
    dis_slot = f'{SLOT}-r22-disabled-wm'
    _seed_home_slot_cache(tmp_path, dis_slot)
    dis_tr = _codex_rollout_path(tmp_path, 'rollout-r22-dis.jsonl')
    c_t1 = _cdx_cmd('dis-1', 'pytest tests/test_on_1.py -q', dis_slot, t1_iso)
    c_t1['payload']['turn_id'] = 't-on-1'
    _append(dis_tr, _cdx_meta(dis_slot, '/workspace'), _cdx_start('t-on-1'), c_t1)
    dis_posts: list[dict] = []
    dis_payload = _cdx_pay_json(dis_slot, dis_tr)
    assert _run_to(dis_payload, dis_slot, 'codex', tmp_path, posts=dis_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in dis_posts] == [['tests/test_on_1.py']]
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    c_t2 = _cdx_cmd('dis-2', 'pytest tests/test_secret_off.py -q', dis_slot, t2_iso)
    c_t2['payload']['turn_id'] = 't-off-2'
    _append(dis_tr, _cdx_start('t-off-2'), c_t2)
    assert _run_to(dis_payload, dis_slot, 'codex', tmp_path, posts=dis_posts, server_url='http://localhost:8767') == 'skip_disabled'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    _append(dis_tr, _cdx_start('t-on-3'))
    assert _run_to(dis_payload, dis_slot, 'codex', tmp_path, posts=dis_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    assert [p['detail']['targets'] for p in dis_posts] == [['tests/test_on_1.py']]
    ag_lg_slot = f'{SLOT}-r22-large-agy'
    _seed_home_slot_cache(tmp_path, ag_lg_slot)
    ag_lg_brain, ag_lg_tr = _agy_tr(tmp_path, monkeypatch, ag_lg_slot)
    _append(ag_lg_tr, _agy_user(1, 'turn 1'))
    p_lg0 = ag_lg_tr.stat().st_size
    _append(ag_lg_tr, _agy_user(2, 'turn 2 large'), {'step_index': 3, 'type': 'PLANNER_RESPONSE', 'response': 'r' * 4096}, _agy_run_step(4, 'pytest tests/test_large_agy.py -q', 'c-lg'), _agy_gen(5, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    inv_lg_cur, _ = _col_agy(_agy_pay(ag_lg_slot, ag_lg_brain, ['/workspace']), ag_lg_slot, {'schema_version': to.SCHEMA_VERSION, 'inode': ag_lg_tr.stat().st_ino, 'device': ag_lg_tr.stat().st_dev, 'offset': p_lg0}, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert [x['command']['targets'] for x in inv_lg_cur] == [['tests/test_large_agy.py']]
    inv_lg_cold, _ = _col_agy(_agy_pay(ag_lg_slot, ag_lg_brain, ['/workspace']), ag_lg_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert [x['command']['targets'] for x in inv_lg_cold] == [['tests/test_large_agy.py']]
    for unsafe_set_cmd in ('set -nv && pytest tests/test_a.py -q', 'set -n && pytest tests/test_a.py -q', 'set -v && pytest tests/test_a.py -q', 'set -o noexec && pytest tests/test_a.py -q', 'set -o verbose && pytest tests/test_a.py -q', 'set && pytest tests/test_a.py -q'):
        v_us = _classify(unsafe_set_cmd, tmp_path, slot='codex:r22:set', cwd='/workspace')
        assert v_us['emit'] == 'none', f'falsely emitted {unsafe_set_cmd}: {v_us}'
    v_safe_set = _classify('set -euo pipefail && pytest tests/test_safe_set.py -q', tmp_path, slot='codex:r22:safeset', cwd='/workspace')
    assert v_safe_set['emit'] == 'test_passed'
    mc_slot = f'{SLOT}-r22-multistop-cold'
    mc_tr = _codex_rollout_path(tmp_path, 'rollout-r22-mc.jsonl')
    mc_cmd = _cdx_cmd('mc-1', 'pytest tests/test_mc_big.py -q', mc_slot, t3_iso)
    mc_cmd['payload']['turn_id'] = 't-mc-cur'
    _append(mc_tr, _cdx_meta(mc_slot, '/workspace'), _cdx_start('t-mc-old'), _cdx_start('t-mc-cur'), _cdx_ev({'type': 'agent_message', 'text': 'z' * 4096}), mc_cmd)
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 1024)
    monkeypatch.setattr(to, 'GAP_SCAN_CHUNK_BYTES', 512)
    inv_mc1, st_mc1 = _col_cdx(str(mc_tr), mc_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
    assert inv_mc1 == [] and st_mc1['cold_gap_scan'] is True
    assert 't-mc-old' in st_mc1['excluded_turn_ids']
    assert 't-mc-cur' not in st_mc1['excluded_turn_ids']
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    inv_mc2, st_mc2 = _col_cdx(str(mc_tr), mc_slot, st_mc1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
    assert [x['command']['targets'] for x in inv_mc2] == [['tests/test_mc_big.py']]
    assert st_mc2['cold_gap_scan'] is False

def test_weak_readonly_success_cannot_clear_foreign_taint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = sb.current_host_process_anchor()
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
    rej_base = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'schema_version': 2, 'slot': SLOT}
    weak_succ = _parse_ob(json.dumps({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-weak-succ', 'identity_assurance': {'caller_proven': False, 'tier': 'weak'}}))
    assert weak_succ is not None
    res_ws, _ = _res_agy([(weak_succ, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'explicit'})], SLOT, current=rej_base, inherited=True)
    assert res_ws is None
    resumed_succ = _parse_ob(json.dumps({'success': True, 'agent_uuid': foreign_uuid, 'client_session_id': 'agent-resumed-succ', 'resumed': True}))
    assert resumed_succ is not None
    res_rs, _ = _res_agy([(resumed_succ, {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'explicit'})], SLOT, current=rej_base, inherited=True)
    assert res_rs is None
    stale_mint_replay = _parse_ob(json.dumps(_ok_bind(is_new=True)))
    assert stale_mint_replay is not None
    res_replay_same_host, _ = _res_agy([(stale_mint_replay, {'tool': 'start_session'})], SLOT, current=rej_base, inherited=True)
    assert res_replay_same_host is None
    res_replay_other_host, _ = _res_agy([(stale_mint_replay, {'tool': 'start_session'})], SLOT, current={**rej_base, 'rejected_host_proc': 'pid:999999:other'}, inherited=True)
    assert res_replay_other_host is None
    bg_off_slot = f'{SLOT}-r23-bg-off'
    _seed_home_slot_cache(tmp_path, bg_off_slot)
    bg_off_brain, bg_off_tr = _agy_tr(tmp_path, monkeypatch, bg_off_slot)
    _append(bg_off_tr, _agy_user(1, 'turn 1 on launch bg-76'), _agy_run_step(2, 'pytest tests/test_bg_on_ok.py -q', 'bg-on-1'), _agy_gen(3, f'Created At: {t1_iso}\nTool is running as a background task with task id: {bg_off_slot}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n', status='RUNNING'), {'step_index': 4, 'type': 'PLANNER_RESPONSE', 'content': 'waiting for task-76'})
    bg_posts: list[dict] = []
    bg_payload = _agy_pay_json(bg_off_slot, bg_off_brain, ['/workspace'])
    assert _run_to(bg_payload, bg_off_slot, 'agy', tmp_path, posts=bg_posts, server_url='http://localhost:8767') == 'skip_nothing_new'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    _append(bg_off_tr, _agy_user(5, 'turn 2 off launch bg-77'), _agy_run_step(6, 'pytest tests/test_secret_bg_off.py -q', 'bg-off-1'), _agy_gen(7, f'Created At: {t2_iso}\nTool is running as a background task with task id: {bg_off_slot}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n', status='RUNNING'), {'step_index': 8, 'type': 'PLANNER_RESPONSE', 'content': 'waiting for task-77'})
    assert _run_to(bg_payload, bg_off_slot, 'agy', tmp_path, posts=bg_posts, server_url='http://localhost:8767') == 'skip_disabled'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    _append(bg_off_tr, {'step_index': 9, 'type': 'SYSTEM_MESSAGE', 'content': f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t3_iso} sender={bg_off_slot}/task-76 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_off_slot}/task-76" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, {'step_index': 10, 'type': 'SYSTEM_MESSAGE', 'content': f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t4_iso} sender={bg_off_slot}/task-77 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_off_slot}/task-77" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, {'step_index': 11, 'type': 'PLANNER_RESPONSE', 'content': 'both done'})
    assert _run_to(bg_payload, bg_off_slot, 'agy', tmp_path, posts=bg_posts, server_url='http://localhost:8767') == 'sent'
    assert [p['detail']['targets'] for p in bg_posts] == [['tests/test_bg_on_ok.py']]
    mc_early_slot = f'{SLOT}-r23-mc-early'
    mc_early_tr = _codex_rollout_path(tmp_path, 'rollout-r23-mc-early.jsonl')
    mc_early_cmd = _cdx_cmd('mc-early-1', 'pytest tests/test_early_in_cold_gap.py -q', mc_early_slot, t2_iso)
    mc_early_cmd['payload']['turn_id'] = 't-mc-early'
    _append(mc_early_tr, _cdx_meta(mc_early_slot, '/workspace'), _cdx_start('t-mc-early'), mc_early_cmd, _cdx_ev({'type': 'agent_message', 'text': 'm' * 4096}))
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 1024)
    monkeypatch.setattr(to, 'GAP_SCAN_CHUNK_BYTES', 512)
    inv_mce1, st_mce1 = _col_cdx(str(mc_early_tr), mc_early_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
    assert inv_mce1 == [] and st_mce1['cold_gap_scan'] is True
    assert len(st_mce1['cold_test_spans']) == 1
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    inv_mce2, st_mce2 = _col_cdx(str(mc_early_tr), mc_early_slot, st_mce1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
    assert [x['command']['targets'] for x in inv_mce2] == [['tests/test_early_in_cold_gap.py']]
    assert st_mce2['cold_gap_scan'] is False
    ag_huge_slot = f'{SLOT}-r23-huge-eof'
    ag_huge_brain, ag_huge_tr = _agy_tr(tmp_path, monkeypatch, ag_huge_slot)
    _append(ag_huge_tr, _agy_user(1, 'go'), _agy_run_step(2, 'pytest tests/test_before_huge_planner.py -q', 'c-he'), _agy_gen(3, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 4, 'type': 'PLANNER_RESPONSE', 'response': 'x' * 3000})
    inv_he_small, _ = _col_agy(_agy_pay(ag_huge_slot, ag_huge_brain, ['/workspace']), ag_huge_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    assert [x['command']['targets'] for x in inv_he_small] == [['tests/test_before_huge_planner.py']]
    ag_ord1_slot = f'{SLOT}-r23-ord-taint'
    ag_ord1_brain, ag_ord1_tr = _agy_tr(tmp_path, monkeypatch, ag_ord1_slot)
    _append(ag_ord1_tr, _agy_user(1, 'go'), _agy_run_step(2, 'pytest tests/test_before_foreign.py -q', 'c-b1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(4, AGY_START, _fn(), 'ob-f1'), _agy_gen(5, _ok_bind(foreign_uuid, 'agent-for-23', is_new=True)), {'step_index': 6, 'type': 'PLANNER_RESPONSE', 'response': 'p' * 2048}, _agy_run_step(7, 'pytest tests/test_after_foreign.py -q', 'c-a1'), _agy_gen(8, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    inv_ord1_1k, st_ord1_1k = _col_agy(_agy_pay(ag_ord1_slot, ag_ord1_brain, ['/workspace']), ag_ord1_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=1024)
    inv_ord1_8k, st_ord1_8k = _col_agy(_agy_pay(ag_ord1_slot, ag_ord1_brain, ['/workspace']), ag_ord1_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=8192)
    assert [x['command']['targets'] for x in inv_ord1_1k] == [x['command']['targets'] for x in inv_ord1_8k] == [['tests/test_before_foreign.py']]
    assert st_ord1_1k['foreign_tainted'] is True and st_ord1_8k['foreign_tainted'] is True
    ag_ord2_slot = f'{SLOT}-r23-ord-rebind'
    ag_ord2_brain, ag_ord2_tr = _agy_tr(tmp_path, monkeypatch, ag_ord2_slot)
    _append(ag_ord2_tr, _agy_user(1, 't1'))
    ord2_p0 = ag_ord2_tr.stat().st_size
    _append(ag_ord2_tr, _agy_user(2, 't2'), _agy_run_step(3, 'pytest tests/test_before_rebind.py -q', 'c-b2'), _agy_gen(4, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(5, AGY_BIND, {'client_session_id': CSID}, 'bs-t2'), _agy_gen(6, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\n' + json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID, 'client_session_id': CSID})), {'step_index': 7, 'type': 'PLANNER_RESPONSE', 'response': 'q' * 2048}, _agy_run_step(8, 'pytest tests/test_after_rebind.py -q', 'c-a2'), _agy_gen(9, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ord2_init = {'schema_version': to.SCHEMA_VERSION, 'inode': ag_ord2_tr.stat().st_ino, 'device': ag_ord2_tr.stat().st_dev, 'offset': ord2_p0}
    inv_ord2_1k, _ = _col_agy(_agy_pay(ag_ord2_slot, ag_ord2_brain, ['/workspace']), ag_ord2_slot, ord2_init, target_agent_uuid=UUID, target_client_session_id=CSID, identity_changed=True, read_bound=1024)
    inv_ord2_8k, _ = _col_agy(_agy_pay(ag_ord2_slot, ag_ord2_brain, ['/workspace']), ag_ord2_slot, ord2_init, target_agent_uuid=UUID, target_client_session_id=CSID, identity_changed=True, read_bound=8192)
    assert [x['command']['targets'] for x in inv_ord2_1k] == [x['command']['targets'] for x in inv_ord2_8k] == [['tests/test_after_rebind.py']]
    for redir_cmd in ('dest=tests/test_helper.py; pytest -q 2>"$dest"', 'dest=tests/test_helper.py; pytest -q >$dest', 'pytest -q >tests/test_*.py'):
        v_rd = _classify(redir_cmd, tmp_path, slot='codex:r23:redir', cwd='/workspace')
        assert v_rd['emit'] == 'none', f'falsely emitted {redir_cmd}: {v_rd}'
    rc_mint_resp = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'is_new': True, 'lineage_state': 'rejected_coincidental'}))
    assert rc_mint_resp is not None
    clr_rc, tnt_rc, seen_rc, conf_rc = to._apply_slot_binding_event(rc_mint_resp, tool='start_session', prior_seen_uuid='', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=False)
    assert clr_rc is True and tnt_rc is False and (conf_rc is True) and (seen_rc == f'{UUID}:{CSID}')
    clr_rc_t, tnt_rc_t, _, conf_rc_t = to._apply_slot_binding_event(rc_mint_resp, tool='start_session', prior_seen_uuid=f'{foreign_uuid}:agent-b', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert clr_rc_t is False and tnt_rc_t is True and (conf_rc_t is False)
    ms_slot = f'{SLOT}-r23-started-ms'
    ms_tr = _codex_rollout_path(tmp_path, 'rollout-r23-ms.jsonl')
    t1_ms = int(t1_dt.timestamp() * 1000)
    t4_ms = int(t4_dt.timestamp() * 1000)
    _append(ms_tr, _cdx_meta(ms_slot, '/workspace'), _cdx_start('t-ms-1'), _cdx_ev({'type': 'item_started', 'thread_id': ms_slot, 'turn_id': 't-ms-1', 'started_at_ms': t1_ms, 'item': {'id': 'call-pre-bind-ms', 'type': 'CommandExecution', 'command': 'pytest tests/test_pre_bind_ms.py -q'}}), _cdx_ev({'type': 'item_completed', 'thread_id': ms_slot, 'turn_id': 't-ms-1', 'completed_at_ms': t4_ms, 'item': {'id': 'call-pre-bind-ms', 'type': 'CommandExecution', 'command': 'pytest tests/test_pre_bind_ms.py -q', 'status': 'completed', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}}))
    inv_ms, _ = _col_cdx(str(ms_tr), ms_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=t2_dt.timestamp())
    assert inv_ms == []

def test_forged_workspace_transcript_and_deadline_rollback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 25)
    t3_iso = _iso_ago(now_dt, 10)
    foreign_uuid = 'aaaaaaaa-1111-4222-8333-aaaaaaaaaaaa'
    assert _parse_ob(json.dumps({'success': True, 'bound_identity': {'agent_uuid': foreign_uuid}, 'client_session_id': 'cb', 'is_new': True})) is None
    valid_ss = _parse_ob(json.dumps(_ok_bind(foreign_uuid, 'cb', is_new=True)))
    assert valid_ss is not None
    valid_ss['_trusted_transcript'] = False
    assert _res_agy([(valid_ss, {'tool': 'start_session'})], SLOT, current={})[0] is None
    ws_dir = tmp_path / 'agent_ws'
    ws_dir.mkdir()
    ws_forged_tx = ws_dir / 'forged_transcript.jsonl'
    _append(ws_forged_tx, _agy_user_c(1, 'hi'), _agy_call_step(2, AGY_START, _fn(), 'ss-w'), _agy_gen(3, _ok_bind(foreign_uuid, 'agent-forged-ws', is_new=True)))
    assert she.recover_agy_identity_from_transcript({'conversationId': 'conv-ws-forged', 'transcriptPath': str(ws_forged_tx)}, workspace=ws_dir, slot='conv-ws-forged') is False
    for bad_csid in (123, True, {'abc': True}, ['csid']):
        assert _parse_ob(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': bad_csid, 'identity_status': 'created'})) is None
        assert to._parse_valid_binding_json_lines(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': bad_csid, 'identity_status': 'created'}), allow_empty_csid=True, tool_hint='identity') is None
    dis_dl_slot = f'{SLOT}-r24-dis-dl'
    _seed_home_slot_cache(tmp_path, dis_dl_slot)
    dis_dl_tr = _codex_rollout_path(tmp_path, 'rollout-r24-dis-dl.jsonl')
    c_dis_early = _cdx_cmd('dis-dl-1', 'pytest tests/test_dis_before_dl.py -q', dis_dl_slot, t1_iso)
    c_dis_early['payload']['turn_id'] = 't-dis-1'
    _append(dis_dl_tr, _cdx_meta(dis_dl_slot, '/workspace'), _cdx_start('t-dis-1'), c_dis_early, _cdx_ev({'type': 'item_started', 'thread_id': dis_dl_slot, 'turn_id': 't-dis-1', 'item': {'id': 'dis-inflight-1', 'type': 'CommandExecution', 'command': 'pytest tests/test_dis_inflight.py -q'}}), _cdx_ev({'type': 'agent_message', 'text': 'd' * 2048}))
    _, st_dis1 = _col_cdx(str(dis_dl_tr), dis_dl_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, skip_watermark_only=True, read_bound=512, deadline=0.0)
    assert st_dis1['disabled_skip_until_offset'] == dis_dl_tr.stat().st_size
    c_late_no_start = _cdx_cmd('dis-late-nostart', 'pytest tests/test_dis_late_nostart.py -q', dis_dl_slot, t3_iso)
    c_late_no_start['payload']['turn_id'] = 't-dis-1'
    c_on_after = _cdx_cmd('on-after-1', 'pytest tests/test_enabled_after.py -q', dis_dl_slot, t3_iso)
    c_on_after['payload']['turn_id'] = 't-on-2'
    _append(dis_dl_tr, _cdx_start('t-on-2'), _cdx_ev(_cdx_item(dis_dl_slot, 't-dis-1', {'id': 'dis-inflight-1', 'type': 'CommandExecution', 'command': 'pytest tests/test_dis_inflight.py -q', 'status': 'completed', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'})), c_late_no_start, c_on_after)
    inv_after_en, _ = _col_cdx(str(dis_dl_tr), dis_dl_slot, st_dis1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, skip_watermark_only=False, read_bound=512)
    assert [x['command']['targets'] for x in inv_after_en] == [['tests/test_enabled_after.py']]
    rej_cur = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t2_iso, 'schema_version': 2, 'slot': SLOT}
    pre_evict_bind = she._extract_onboard_response_from_generic({'status': 'DONE', 'completed_at': t1_iso, 'content': json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID})}, fallback_csid=CSID)
    assert pre_evict_bind is not None
    pre_evict_bind['_trusted_transcript'] = True
    pre_evict_bind['_slot_bound_transcript'] = True
    assert _res_agy([(pre_evict_bind, {'tool': 'bind_session'})], SLOT, current=rej_cur, inherited=True)[0] is None
    post_evict_bind = {**pre_evict_bind, '_step_bound_at': t3_iso}
    cur_no_ts = {k: v for k, v in rej_cur.items() if k != 'rejected_at'}
    assert _res_agy([(post_evict_bind, {'tool': 'bind_session'})], SLOT, current=cur_no_ts, inherited=True)[0] is None
    ev_slot = f'{SLOT}-r24-inturn-evict'
    _ev_brain, ev_tr = _agy_tr(tmp_path, monkeypatch, ev_slot)
    _append(ev_tr, _agy_user(1, 'go'), _agy_call_step(2, AGY_BIND, {'client_session_id': CSID}, 'b1'), _agy_gen(3, {'success': True, 'bound': True, 'agent_uuid': UUID}, t3_iso), _agy_call_step(4, AGY_SYNC, {}, 's1'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t3_iso))
    _rec_inj(ev_slot, 's1')
    ev_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(ev_slot, _ev_brain))
    assert len(ev_info.candidates) == 1
    assert ev_info.candidates[0][0].get('_superseded_by_in_turn_eviction') is True
    assert _res_agy(ev_info.candidates, ev_slot, current={**rej_cur, 'slot': ev_slot}, inherited=True)[0] is None
    ag_pg_slot = f'{SLOT}-r24-agy-pg'
    ag_pg_brain, ag_pg_tr = _agy_tr(tmp_path, monkeypatch, ag_pg_slot)
    _append(ag_pg_tr, _agy_user(1, 'old turn 1'), _agy_run_step(2, 'pytest tests/test_historical_turn1.py -q', 'c-old'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 4, 'type': 'PLANNER_RESPONSE', 'response': 'h' * 1200}, _agy_user(5, 'current turn 2'), _agy_run_step(6, 'pytest tests/test_current_turn2.py -q', 'c-cur'), _agy_gen(7, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 8, 'type': 'PLANNER_RESPONSE', 'response': 'z' * 3000})
    ag_pg_payload = _agy_pay(ag_pg_slot, ag_pg_brain, ['/workspace'])
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 900)
    monkeypatch.setattr(to, 'GAP_SCAN_CHUNK_BYTES', 450)
    ag_st: dict = {}
    ag_collected_all: list[list[str]] = []
    for _ in range(10):
        invs_step, ag_st = _col_agy(ag_pg_payload, ag_pg_slot, ag_st, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
        ag_collected_all.extend((x['command']['targets'] for x in invs_step))
        if not ag_st.get('agy_cold_gap_scan'):
            break
    assert ag_collected_all == [['tests/test_current_turn2.py']]
    _append(ag_pg_tr, _agy_user(9, 'turn 3 incremental'), _agy_run_step(10, 'pytest tests/test_incremental_turn3.py -q', 'c-t3'), _agy_gen(11, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 12, 'type': 'PLANNER_RESPONSE', 'response': 'w' * 3000})
    inc_collected: list[list[str]] = []
    for _ in range(10):
        invs_inc, ag_st = _col_agy(ag_pg_payload, ag_pg_slot, ag_st, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
        inc_collected.extend((x['command']['targets'] for x in invs_inc))
        if ag_st['offset'] == ag_pg_tr.stat().st_size:
            break
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    assert inc_collected == [['tests/test_incremental_turn3.py']]
    sc_par = to.extract_command_metadata('pytest -n4 tests/test_a.py', cwd='/workspace')['scope_keys']
    sc_par_long = to.extract_command_metadata('pytest --numprocesses=4 tests/test_a.py', cwd='/workspace')['scope_keys']
    sc_dist = to.extract_command_metadata('pytest --dist=each -n 4 tests/test_a.py', cwd='/workspace')['scope_keys']
    sc_ser = to.extract_command_metadata('pytest tests/test_a.py', cwd='/workspace')['scope_keys']
    assert sc_par and sc_par == sc_par_long
    assert sc_par != sc_ser and sc_dist != sc_par and (sc_dist != sc_ser)
    for untrusted_pkg_cmd in ('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q', 'PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q', 'HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q', 'VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
        v_pkg = _classify(untrusted_pkg_cmd, tmp_path, slot='codex:r24:pkgenv', cwd='/workspace')
        assert v_pkg['emit'] == 'none', f'falsely emitted {untrusted_pkg_cmd}: {v_pkg}'
    v_comment_nl = _classify('# run tests\ncd /workspace && pytest tests/test_a.py -q\n', tmp_path, slot='codex:r24:commentnl', cwd='/other')
    assert v_comment_nl['emit'] == 'test_passed'
    v_uncond_nl = _classify('cd /workspace\npytest tests/test_a.py -q\n', tmp_path, slot='codex:r24:uncondnl', cwd='/other')
    assert v_uncond_nl['emit'] == 'none'

def test_agy_unbounded_eviction_and_retry_mint_recovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso = _times(30, 10)
    uuid_b = 'bbbbbbbb-1111-4222-8333-bbbbbbbbbbbb'
    ub_ev_slot = f'{SLOT}-r25-ub-evict'
    ub_brain, ub_tr = _agy_tr(tmp_path, monkeypatch, ub_ev_slot)
    ub_payload = _agy_pay(ub_ev_slot, ub_brain)
    first_mint_call = {**ub_payload, 'toolCall': _agy_tc(AGY_START, _fn(), 'm-a')}
    assert _decide_agy(first_mint_call) == {'decision': 'allow'}
    _append(ub_tr, _agy_user(1, 'start'), _agy_call_step(2, AGY_START, _fn(), 'm-a'), _agy_gen(3, _ok_bind(is_new=True), t1_iso), _agy_call_step(4, AGY_SYNC, {}, 's-a'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    _rec_inj(ub_ev_slot, 's-a')
    info_mid = she._inspect_current_turn_agy_onboards_internal(ub_payload)
    assert _res_agy(info_mid.candidates, ub_ev_slot, current={})[0] is None
    retry_call = {**ub_payload, 'toolCall': _agy_tc(AGY_START, _fn(), 'm-b')}
    assert _decide_agy(retry_call) == {'decision': 'allow'}
    _append(ub_tr, _agy_call_step(6, AGY_START, _fn(), 'm-b'), _agy_gen(7, _ok_bind(uuid_b, 'agent-b-new', is_new=True), t2_iso))
    info_after = she._inspect_current_turn_agy_onboards_internal(ub_payload)
    chosen_b, _ = _res_agy(info_after.candidates, ub_ev_slot, current={})
    assert chosen_b is not None and chosen_b['uuid'] == uuid_b and (chosen_b['client_session_id'] == 'agent-b-new')
    ro_slot = f'{SLOT}-r25-ro-lookup'
    _seed_home_slot_cache(tmp_path, ro_slot)
    ro_brain, ro_tr = _agy_tr(tmp_path, monkeypatch, ro_slot)
    _append(ro_tr, _agy_user(1, 'parallel lookup + sync'), _agy_plan(2, _agy_tc(AGY_ID, {'name': 'peer-agent'}, 'ro-1'), _agy_tc(AGY_SYNC, {'summary': 'ok'}, 'sy-1')))
    ro_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(ro_slot, ro_brain), require_slot_bound=True)
    assert ro_info.corrupt_or_gapped is False
    ro_sync_payload = _agy_pay(ro_slot, ro_brain, tc=_agy_tc(AGY_SYNC, {'summary': 'ok'}))
    ro_dec = _decide_agy(ro_sync_payload)
    assert ro_dec['decision'] == 'allow'
    assert ro_dec['overwrite']['client_session_id'] == CSID
    umask_tx = tmp_path / 'umask_0664_stop.jsonl'
    _append(umask_tx, _agy_user_c(1, 'hi'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'Hello from 0664 transcript.'})
    umask_tx.chmod(436)
    ev_umask = she.normalize_stop_hook({'conversationId': 'conv-umask', 'transcriptPath': str(umask_tx)}, host='agy')
    assert ev_umask.response_text == 'Hello from 0664 transcript.'
    bad_ts_cand = _parse_ob(json.dumps(_ok_bind(is_new=True)))
    assert bad_ts_cand is not None
    bad_ts_cand['_step_bound_at'] = 'not-a-valid-timestamp'
    res_bad_ts, _ = _res_agy([(bad_ts_cand, {'tool': 'start_session'})], SLOT, current={})
    assert res_bad_ts is not None and 'bound_at' not in res_bad_ts
    ag_ov_slot = f'{SLOT}-r25-agy-ov'
    ag_ov_brain, ag_ov_tr = _agy_tr(tmp_path, monkeypatch, ag_ov_slot)
    ov_rows: list[dict] = [_agy_user(1, 'go'), _agy_call_step(2, AGY_START, _fn(), 'f-m'), _agy_gen(3, _ok_bind(uuid_b, 'agent-for-ov', is_new=True))]
    step_no = 4
    for b_i in range(140):
        ov_rows.append(_agy_run_step(step_no, f'pytest tests/test_ov_{b_i}.py -q', f'c-{b_i}'))
        ov_rows.append(_agy_gen(step_no + 1, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
        step_no += 2
    ov_rows.append({'step_index': step_no, 'type': 'PLANNER_RESPONSE', 'response': 'z' * 2048})
    _append(ag_ov_tr, *ov_rows)
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 16384)
    ov_payload = _agy_pay(ag_ov_slot, ag_ov_brain, ['/workspace'])
    ov_st: dict = {}
    ov_emitted: list = []
    for _ in range(20):
        invs_ov, ov_st = _col_agy(ov_payload, ag_ov_slot, ov_st, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512)
        ov_emitted.extend(invs_ov)
        if not ov_st.get('agy_cold_gap_scan'):
            break
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    assert ov_emitted == []
    assert ov_st['foreign_tainted'] is True
    prog_slot = f'{SLOT}-r25-dl-prog'
    prog_tr = _codex_rollout_path(tmp_path, 'rollout-r25-prog.jsonl')
    _append(prog_tr, _cdx_meta(prog_slot, '/workspace'), _cdx_start('t-p1'), _cdx_cmd('p-1', 'pytest tests/test_prog.py -q', prog_slot, t2_iso), _cdx_ev({'type': 'agent_message', 'text': 'p' * 4096}))
    monkeypatch.setattr(to, 'GAP_SCAN_CHUNK_BYTES', 512)
    prog_ticks = iter([10.0, 49.99, 999.0])
    monkeypatch.setattr(to.time, 'monotonic', lambda: next(prog_ticks, 999.0))
    _ip, st_p1 = _col_cdx(str(prog_tr), prog_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=512, deadline=50.0)
    monkeypatch.undo()
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    assert st_p1['offset'] > 0
    for addopts_append_cmd in ('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py', 'export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py', 'env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
        v_app = _classify(addopts_append_cmd, tmp_path, output='ERROR collecting tests/test_a.py\n1 error in 0.1s\n', exit_code='2', slot='codex:r25:addopts', cwd='/workspace')
        assert v_app['emit'] == 'none', f'falsely emitted {addopts_append_cmd}: {v_app}'
    runner_forms = ['pytest tests/test_a.py', 'python3.12 -m pytest tests/test_a.py', 'python3.13 -m pytest tests/test_a.py', 'python3.13 -O -m pytest tests/test_a.py', './scripts/dev/test-cache.sh tests/test_a.py', './.venv/bin/pytest tests/test_a.py']
    seen_runner_scopes = [tuple(to.extract_command_metadata(rf, cwd='/workspace')['scope_keys']) for rf in runner_forms]
    assert all((len(sk) == 1 for sk in seen_runner_scopes))
    assert len(set(seen_runner_scopes)) == len(runner_forms)

def test_delayed_background_completion_and_eviction_cutoff(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t1_iso, t2_iso = _times(30, 10)
    other_uuid = 'cccccccc-1111-4222-8333-cccccccccccc'
    db_slot = f'{SLOT}-r26-dis-bind'
    db_tr = _codex_rollout_path(tmp_path, 'rollout-r26-dis-bind.jsonl')
    _append(db_tr, _cdx_meta(db_slot, '/workspace'), _cdx_start('t-dis-bind'), _cdx_mcp(db_slot, 't-dis-bind', 'bind_session', {'client_session_id': CSID}, json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID, 'client_session_id': CSID}), ts=t1_iso))
    _, st_db1 = _col_cdx(str(db_tr), db_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, skip_watermark_only=True)
    assert 't-dis-bind' in st_db1['excluded_turn_ids']
    assert 't-dis-bind' not in st_db1['known_turn_ids']
    late_dis_cmd = _cdx_cmd('late-db-1', 'pytest tests/test_late_dis_bind.py -q', db_slot, t2_iso)
    late_dis_cmd['payload']['turn_id'] = 't-dis-bind'
    _append(db_tr, _cdx_start('t-on-next'), late_dis_cmd)
    inv_db2, _ = _col_cdx(str(db_tr), db_slot, st_db1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, skip_watermark_only=False)
    assert inv_db2 == []
    assert _parse_ob(json.dumps({'resume_failed': True, 'agent_uuid': UUID, 'client_session_id': CSID})) is None
    assert to._parse_valid_binding_json_lines(json.dumps({'resume_failed': True, 'agent_uuid': UUID, 'client_session_id': CSID}), allow_empty_csid=True, tool_hint='identity') is None
    sc_ev_slot = f'{SLOT}-r26-scoped-ev'
    sc_brain, sc_tr = _agy_tr(tmp_path, monkeypatch, sc_ev_slot)
    _append(sc_tr, _agy_user(1, 'go'), _agy_call_step(2, AGY_START, _fn(), 'm1'), _agy_gen(3, _ok_bind(is_new=True), t1_iso), _agy_call_step(4, AGY_SYNC, {'client_session_id': 'agent-unrelated-other'}, 's-other'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_call_step(6, AGY_SYNC, {}, 's-outage'), _agy_gen(7, {'error': 'stable_session_id_rejected', 'reason': 'lookup_unavailable'}, t2_iso))
    sc_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(sc_ev_slot, sc_brain))
    assert len(sc_info.candidates) == 1
    assert not sc_info.candidates[0][0].get('_superseded_by_in_turn_eviction')
    sc_chosen, _ = _res_agy(sc_info.candidates, sc_ev_slot, current={})
    assert sc_chosen is not None and sc_chosen['uuid'] == UUID
    uri_ws = tmp_path / 'uri_workspace'
    uri_ws.mkdir()
    uri_tx = uri_ws / 'forged_uri_tx.jsonl'
    _append(uri_tx, _agy_user_c(1, 'hi'), _agy_call_step(2, AGY_START, _fn(), 'u1'), _agy_gen(3, _ok_bind(other_uuid, 'agent-uri-forged', is_new=True)))
    uri_info = she._inspect_current_turn_agy_onboards_internal({'conversationId': 'conv-uri-ws', 'transcriptPath': str(uri_tx), 'workspacePaths': [f'file://{uri_ws}']})
    assert uri_info.candidates == []
    ro_out_slot = f'{SLOT}-r26-ro-out'
    ro_out_brain, ro_out_tr = _agy_tr(tmp_path, monkeypatch, ro_out_slot)
    _append(ro_out_tr, _agy_user(1, 'test + peer lookup'), _agy_plan(2, _agy_tc('run_command', _cmd_args('pytest tests/test_with_ro_lookup.py -q'), 'c-ok'), _agy_tc(AGY_ID, {'name': 'peer-agent'}, 'ro-run')), _agy_gen(3, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_gen(4, '', status='RUNNING'))
    inv_ro, st_ro = _col_agy(_agy_pay(ro_out_slot, ro_out_brain, ['/workspace']), ro_out_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in inv_ro] == [['tests/test_with_ro_lookup.py']]
    assert st_ro['foreign_tainted'] is False

def test_subsecond_timestamp_tie_breaking_and_non_governance_mcp_servers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 30)
    t2_micro = (now_dt - timedelta(seconds=15)).replace(microsecond=789123).isoformat()
    t2_whole = _iso_ago(now_dt, 15)
    t2_sub_early = (now_dt - timedelta(seconds=15)).replace(microsecond=100000).isoformat()
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = 'dddddddd-1111-4222-8333-dddddddddddd'
    assert to._CODEX_GOVERNANCE_SERVERS == frozenset({'unitares-governance', 'unitares_governance'})
    for non_codex_srv in ('governance', 'unitares', 'plugin_unitares-governance_unitares-governance'):
        assert to._codex_driver_onboard_call_meta('start_session', _fn(), server_hint=non_codex_srv) is None
        assert to._codex_driver_onboard_call_meta(f'mcp__{non_codex_srv}__start_session', _fn()) is None
    rej_state = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t2_micro, 'schema_version': 2, 'slot': SLOT}
    for cand_payload, cand_meta in ((_ok_bind(UUID, 'agent-same-new', is_new=True), {'tool': 'start_session'}), (_ok_bind(uuid_b, 'agent-fresh-b', is_new=True), {'tool': 'start_session'}), (_ok_bind(uuid_b, 'agent-succ-b', is_new=True), {'tool': 'start_session', 'parent_agent_id': UUID, 'spawn_reason': 'explicit'}), ({'success': True, 'agent_uuid': uuid_b, 'client_session_id': 'agent-id-b', 'identity_status': 'created'}, {'tool': 'identity'})):
        c_pre = _parse_ob(json.dumps(cand_payload))
        assert c_pre is not None
        c_pre['_step_bound_at'] = t1_iso
        assert _res_agy([(c_pre, cand_meta)], SLOT, current=rej_state, inherited=True)[0] is None
        c_sub_early = {**c_pre, '_step_bound_at': t2_sub_early}
        assert _res_agy([(c_sub_early, cand_meta)], SLOT, current=rej_state, inherited=True)[0] is None
        c_same_sec_whole = {**c_pre, '_step_bound_at': t2_whole}
        assert _res_agy([(c_same_sec_whole, cand_meta)], SLOT, current=rej_state, inherited=True)[0] is None
        c_post_rej = {**c_pre, '_step_bound_at': t3_iso}
        res_ok, _ = _res_agy([(c_post_rej, cand_meta)], SLOT, current=rej_state, inherited=True)
        assert res_ok is not None and res_ok['prior_process'] is False
    ni_slot = f'{SLOT}-r27-noninj'
    ni_brain, ni_tr = _agy_tr(tmp_path, monkeypatch, ni_slot)
    _append(ni_tr, _agy_user(1, 'go'), _agy_call_step(2, AGY_START, _fn(), 'm1'), _agy_gen(3, _ok_bind(is_new=True), t1_iso), _agy_plan(4, _agy_tc(AGY_ID, {'agent_uuid': uuid_b, 'resume': True}, 'id-b1'), _agy_tc(AGY_USE, {'tool_name': 'identity', 'arguments': {'agent_uuid': uuid_b, 'resume': True}}, 'id-b2')), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_whole), _agy_gen(6, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_whole))
    ni_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(ni_slot, ni_brain))
    assert len(ni_info.candidates) == 1
    assert not ni_info.candidates[0][0].get('_superseded_by_in_turn_eviction')
    ni_chosen, _ = _res_agy(ni_info.candidates, ni_slot, current={})
    assert ni_chosen is not None and ni_chosen['client_session_id'] == CSID
    lc_slot = f'{SLOT}-r27-live-evict'
    lc_ws = tmp_path / 'lc_ws'
    lc_ws.mkdir()
    _seed_home_slot_cache(tmp_path, lc_slot)
    lc_brain, lc_tr = _agy_tr(tmp_path, monkeypatch, lc_slot)
    _append(lc_tr, _agy_user(1, 'turn 2'), _agy_call_step(2, AGY_SYNC, {'summary': 'ping'}, 'sy-dead'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    lc_base = _agy_pay(lc_slot, lc_brain)
    _rec_inj(lc_slot, 'sy-dead')
    eff_bind, eff_state = _eff_agy(lc_base)
    assert eff_bind == {} and eff_state == 'none'
    cws_after_ev = {**lc_base, 'toolCall': _agy_tc(AGY_CWS, {})}
    assert _decide_agy(cws_after_ev) == {'decision': 'allow'}
    mint_after_ev = {**lc_base, 'toolCall': _agy_tc(AGY_START, _fn(), 'rec-b')}
    assert _decide_agy(mint_after_ev) == {'decision': 'allow'}
    _append(lc_tr, _agy_call_step(4, AGY_START, _fn(), 'rec-b'), _agy_gen(5, _ok_bind(uuid_b, 'agent-lc-b', is_new=True), t3_iso))
    eff_bind2, eff_state2 = _eff_agy(lc_base)
    assert eff_state2 == 'turn_transcript' and eff_bind2['uuid'] == uuid_b and (eff_bind2['client_session_id'] == 'agent-lc-b')
    assert _recover_status(lc_base, lc_ws, lc_slot) == she._RECOVER_COMMITTED
    nc_slot = f'{SLOT}-r27-nocallid'
    nc_brain, nc_tr = _agy_tr(tmp_path, monkeypatch, nc_slot)
    nc_base = _agy_pay(nc_slot, nc_brain)
    nc_mint = {**nc_base, 'toolCall': _agy_tc(AGY_START, _fn())}
    assert _decide_agy(nc_mint) == {'decision': 'allow'}
    _append(nc_tr, _agy_user(1, 'start'), _agy_call_step(2, AGY_START, _fn()), _agy_gen(3, _ok_bind(is_new=True), t1_iso), _agy_call_step(4, AGY_SYNC, {}), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_whole))
    _rec_inj(nc_slot, '', last_step=3)
    assert _decide_agy(nc_mint) == {'decision': 'allow'}
    assert _decide_agy(nc_mint)['decision'] == 'deny'
    ck_slot = f'{SLOT}-r27-checkins-off'
    _seed_home_slot_cache(tmp_path, ck_slot)
    ck_tr = _codex_rollout_path(tmp_path, 'rollout-r27-ckoff.jsonl')
    ck_cmd = _cdx_cmd('ck-off-1', 'pytest tests/test_while_checkins_off.py -q', ck_slot, t1_iso)
    ck_cmd['payload']['turn_id'] = 't-ck-off'
    _append(ck_tr, _cdx_meta(ck_slot, '/workspace'), _cdx_start('t-ck-off'), ck_cmd)
    ck_payload = _cdx_pay_json(ck_slot, ck_tr)
    posted_ck: list[dict] = []
    monkeypatch.setenv('UNITARES_CHECKINS', 'off')
    assert _run_to(ck_payload, ck_slot, 'codex', tmp_path, posts=posted_ck) == 'skip_disabled'
    assert to.cursor_path(tmp_path, ck_slot, 'codex').is_file()
    monkeypatch.setenv('UNITARES_CHECKINS', 'on')
    assert _run_to(ck_payload, ck_slot, 'codex', tmp_path, posts=posted_ck) == 'skip_nothing_new'
    assert posted_ck == []
    no_turn_tr = _codex_rollout_path(tmp_path, 'rollout-r27-noturn.jsonl')
    _append(no_turn_tr, _cdx_meta(ck_slot, '/workspace'))
    _, st_noturn = _col_cdx(str(no_turn_tr), ck_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert 'disabled_turn_ids' in st_noturn
    v_exit5 = _classify('pytest tests/test_a.py -k nonexistent', tmp_path, output='captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n', exit_code='5', slot='codex:r27:exit5', cwd='/workspace')
    assert v_exit5['emit'] == 'none'
    assert v_exit5['kind'] == 'no_run'
    assert v_exit5['suppress_reason'] == 'pytest_no_tests_collected'

def test_stale_binding_recovery_and_working_state_passthrough(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 25)
    t3_iso = _iso_ago(now_dt, 10)
    uuid_b = 'eeeeeeee-1111-4222-8333-eeeeeeeeeeee'
    uuid_c = 'ffffffff-1111-4222-8333-ffffffffffff'
    sb_slot = f'{SLOT}-r28-stop-block'
    sb_ws = tmp_path / 'sb_ws'
    sb_ws.mkdir()
    _seed_home_slot_cache(tmp_path, sb_slot)
    sb_brain, sb_tr = _agy_tr(tmp_path, monkeypatch, sb_slot)
    sb_base = _agy_pay(sb_slot, sb_brain)
    _append(sb_tr, _agy_user(1, 'work'), _agy_call_step(2, AGY_SYNC, {}, 'sy-a'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_call_step(4, AGY_START, _fn(), 'm-b'), _agy_gen(5, _ok_bind(uuid_b, 'agent-sb-b', is_new=True), t2_iso))
    _rec_inj(sb_slot, 'sy-a')
    assert _recover_status(sb_base, sb_ws, sb_slot) == she._RECOVER_COMMITTED
    cws_check = {**sb_base, 'toolCall': _agy_tc(AGY_CWS, {})}
    dec_after_block = _decide_agy(cws_check)
    assert dec_after_block['decision'] == 'allow'
    assert dec_after_block['overwrite']['client_session_id'] == 'agent-sb-b'
    _rec_inj(sb_slot, 'sy-a')
    assert _recover_status(sb_base, sb_ws, sb_slot) == she._RECOVER_COMMITTED
    eff_b_live, eff_b_state = _eff_agy(sb_base)
    assert eff_b_state == 'live' and eff_b_live['client_session_id'] == 'agent-sb-b'
    _append(sb_tr, _agy_call_step(6, AGY_SYNC, {}, 'sy-b-dead'), _agy_gen(7, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t3_iso))
    _rec_inj(sb_slot, 'sy-b-dead', csid='agent-sb-b')
    assert _eff_agy(sb_base) == ({}, 'none')
    rot_slot = f'{SLOT}-r28-dis-rot'
    _seed_home_slot_cache(tmp_path, rot_slot)
    rot_tr1 = _codex_rollout_path(tmp_path, 'rollout-r28-rot-ino1.jsonl')
    rot_tr2 = _codex_rollout_path(tmp_path, 'rollout-r28-rot-ino2.jsonl')
    rot_dis_cmd = _cdx_cmd('call-dis-rot1', 'pytest tests/test_off_rotated.py -q', rot_slot, t1_iso)
    rot_dis_cmd['payload']['turn_id'] = 't-rot-1'
    rot_rows = [_cdx_meta(rot_slot, '/workspace'), _cdx_start('t-rot-1'), rot_dis_cmd]
    _append(rot_tr1, *rot_rows)
    _append(rot_tr2, *rot_rows)
    assert rot_tr1.stat().st_ino != rot_tr2.stat().st_ino
    rot_posts: list[dict] = []
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(_cdx_pay(rot_slot, rot_tr1), rot_slot, 'codex', tmp_path, posts=rot_posts) == 'skip_disabled'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    assert _run_to(_cdx_pay(rot_slot, rot_tr2), rot_slot, 'codex', tmp_path, posts=rot_posts) == 'skip_nothing_new'
    assert rot_posts == []
    for explicit_b in (True, False):
        sw_slot = f"{SLOT}-r28-sw-ev-{('exp' if explicit_b else 'inj')}"
        _seed_home_slot_cache(tmp_path, sw_slot)
        sw_brain, sw_tr = _agy_tr(tmp_path, monkeypatch, sw_slot)
        sw_sync_args = {'client_session_id': 'agent-sw-b'} if explicit_b else {}
        _append(sw_tr, _agy_user(1, 'handoff'), _agy_call_step(2, AGY_START, _fn(UUID, 'explicit'), 'sw-1'), _agy_gen(3, _ok_bind(uuid_b, 'agent-sw-b', is_new=True), t1_iso), _agy_call_step(4, AGY_SYNC, sw_sync_args, 'sy-b'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso))
        if not explicit_b:
            _rec_inj(sw_slot, 'sy-b', csid='agent-sw-b')
        sw_base = _agy_pay(sw_slot, sw_brain)
        sw_info = she._inspect_current_turn_agy_onboards_internal(sw_base)
        sw_res, _ = _res_agy(sw_info.candidates, sw_slot, current={'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'schema_version': 2, 'slot': sw_slot}, inherited=False, refusal_steps=sw_info.refusal_steps)
        assert sw_res is not None
        assert sw_res['prior_process'] is True
        assert sw_res['uuid'] == uuid_b
        assert sw_res['rejected_binding'] == f'{uuid_b}:agent-sw-b'
        assert _eff_agy(sw_base) == ({}, 'none')
    sib_resp = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': 'agent-sibling-other', 'resumed': True, 'session_resolution_source': 'explicit_client_session_id'}))
    for_resp = to._parse_valid_binding_json_lines(json.dumps(_ok_bind(uuid_c, 'agent-foreign-c', is_new=True)))
    uuid_only_bind = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), allow_empty_csid=True, tool_hint='bind_session')
    explicit_bind = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), fallback_csid=CSID, allow_empty_csid=True, tool_hint='bind_session')
    _, t_s1, seen_s1, conf_s1 = to._apply_slot_binding_event(sib_resp, tool='identity', prior_seen_uuid='', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=False)
    assert t_s1 is True and conf_s1 is False
    _, t_s2, seen_s2, conf_s2 = to._apply_slot_binding_event(for_resp, tool='start_session', prior_seen_uuid=seen_s1, target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=t_s1)
    assert t_s2 is True and conf_s2 is False
    _, t_s3, seen_s3, conf_s3 = to._apply_slot_binding_event(uuid_only_bind, tool='bind_session', prior_seen_uuid=seen_s2, target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=t_s2)
    assert t_s3 is True and conf_s3 is False
    _, t_s4, seen_s4, conf_s4 = to._apply_slot_binding_event(explicit_bind, tool='bind_session', prior_seen_uuid=seen_s3, target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=t_s3)
    assert t_s4 is False and conf_s4 is True and (seen_s4 == f'{UUID}:{CSID}')
    tr_slot = f'{SLOT}-r28-trunc-ev'
    tr_ws = tmp_path / 'tr_ws'
    tr_ws.mkdir()
    _seed_home_slot_cache(tmp_path, tr_slot)
    tr_brain, tr_tr = _agy_tr(tmp_path, monkeypatch, tr_slot)
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2048)
    _append(tr_tr, _agy_user(1, 'start'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'response': 'x' * 4096}, _agy_call_step(3, AGY_SYNC, {}, 'sy-tr'), _agy_gen(4, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_call_step(5, AGY_START, _fn(), 'm-tr-b'), _agy_gen(6, _ok_bind(uuid_b, 'agent-tr-b', is_new=True), t2_iso))
    tr_base = _agy_pay(tr_slot, tr_brain)
    _rec_inj(tr_slot, 'sy-tr')
    assert _eff_agy(tr_base) == ({}, 'truncated')
    assert _recover_status(tr_base, tr_ws, tr_slot) == she._RECOVER_INCONCLUSIVE
    tr_home_cache = _read_json(tmp_path / '.unitares' / _slot_filename(tr_slot))
    assert tr_home_cache['prior_process'] is True
    assert tr_home_cache['prior_process_reason'] == 'server_rejected'
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    legacy_rej = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'schema_version': 2, 'slot': SLOT}
    fresh_leg_cand = _parse_ob(json.dumps(_ok_bind(uuid_b, 'agent-leg-fresh', is_new=True)))
    assert fresh_leg_cand is not None
    fresh_leg_cand['_step_bound_at'] = t3_iso
    res_leg_mint, _ = _res_agy([(fresh_leg_cand, {'tool': 'start_session'})], SLOT, current=legacy_rej, inherited=True)
    assert res_leg_mint is not None
    assert res_leg_mint['uuid'] == uuid_b
    assert res_leg_mint['prior_process'] is False

def test_host_process_anchor_mismatch_and_subagent_lineage_guards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from contextlib import contextmanager
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 20)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = '12121212-1111-4222-8333-121212121212'
    for bad_host_proc in ('pid:999999:restarted', ''):
        rj_slot = f"{SLOT}-r29-rej-{('empty' if not bad_host_proc else 'mismatch')}"
        _seed_home_slot_cache(tmp_path, rj_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': bad_host_proc})
        rj_brain, _ = _agy_tr(tmp_path, monkeypatch, rj_slot)
        unparented_call = _agy_pay(rj_slot, rj_brain, tc=_agy_tc(AGY_START, _fn()))
        den_unp = _decide_agy(unparented_call)
        assert den_unp['decision'] == 'deny'
        assert f'parent_agent_id="{UUID}"' in den_unp['reason']
        wrong_parent_call = _agy_pay(rj_slot, rj_brain, tc=_agy_tc(AGY_START, _fn(uuid_b, 'explicit')))
        assert _decide_agy(wrong_parent_call)['decision'] == 'deny'
        ok_lineage_call = _agy_pay(rj_slot, rj_brain, tc=_agy_tc(AGY_START, _fn(UUID, 'explicit')))
        assert _decide_agy(ok_lineage_call) == {'decision': 'allow'}
    bt_slot = f'{SLOT}-r29-same-batch'
    _seed_home_slot_cache(tmp_path, bt_slot)
    bt_brain, bt_tr = _agy_tr(tmp_path, monkeypatch, bt_slot)
    _append(bt_tr, _agy_user(1, 'parallel switch + sync'), _agy_plan(2, _agy_tc(AGY_START, _fn(UUID, 'explicit'), 'b-sw'), _agy_tc(AGY_SYNC, {}, 'b-sy')), _agy_gen(3, _ok_bind(uuid_b, 'agent-batch-b', is_new=True), t1_iso), _agy_gen(4, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    bt_base = _agy_pay(bt_slot, bt_brain)
    bt_bind, bt_state = _eff_agy(bt_base)
    assert bt_state == 'turn_transcript' and bt_bind['uuid'] == uuid_b and (bt_bind['client_session_id'] == 'agent-batch-b')
    ov_slot = f'{SLOT}-r29-agy-ov1m'
    _seed_home_slot_cache(tmp_path, ov_slot)
    ov_brain, ov_tr = _agy_tr(tmp_path, monkeypatch, ov_slot)
    _append(ov_tr, _agy_user(1, 'go'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'response': 'r' * (1024 * 1024 + 32), 'tool_calls': [_agy_tc(AGY_START, _fn(), 'ov-ss')]}, _agy_gen(3, _ok_bind(uuid_b, 'agent-ov-b', is_new=True)), _agy_run_step(4, 'pytest tests/test_ov_after_b.py -q', 'ov-cmd'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 6, 'type': 'PLANNER_RESPONSE', 'response': 'z' * 4096})
    ov_payload = _agy_pay(ov_slot, ov_brain, ['/workspace'])
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 1024 * 1024 + 2048)
    invs_ov1, ov_st1 = _col_agy(ov_payload, ov_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=2048)
    assert invs_ov1 == []
    assert ov_st1['foreign_tainted'] is True
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 64 * 1024 * 1024)
    invs_ov2, ov_st2 = _col_agy(ov_payload, ov_slot, ov_st1, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=2048)
    assert invs_ov2 == []
    assert ov_st2['foreign_tainted'] is True
    dl_rot_slot = f'{SLOT}-r29-dl-rot'
    _seed_home_slot_cache(tmp_path, dl_rot_slot)
    dl_tr1 = _codex_rollout_path(tmp_path, 'rollout-r29-dl-ino1.jsonl')
    dl_tr2 = _codex_rollout_path(tmp_path, 'rollout-r29-dl-ino2.jsonl')
    dl_dis_cmd = _cdx_cmd('dl-rot-c1', 'pytest tests/test_dl_rot_off.py -q', dl_rot_slot, t1_iso)
    dl_dis_cmd['payload']['turn_id'] = 't-dl-rot'
    dl_rows = [_cdx_meta(dl_rot_slot, '/workspace'), _cdx_start('t-dl-rot'), dl_dis_cmd, _cdx_ev({'type': 'agent_message', 'text': 'pad' * 1024})]
    _append(dl_tr1, *dl_rows)
    _append(dl_tr2, *dl_rows)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(_cdx_pay(dl_rot_slot, dl_tr1), dl_rot_slot, 'codex', tmp_path, deadline=0.0) == 'skip_disabled'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    dl_rot_posts: list[dict] = []
    assert _run_to(_cdx_pay(dl_rot_slot, dl_tr2), dl_rot_slot, 'codex', tmp_path, posts=dl_rot_posts) == 'skip_nothing_new'
    assert dl_rot_posts == []
    lk_slot = f'{SLOT}-r29-lock-timeout'
    _seed_home_slot_cache(tmp_path, lk_slot)
    lk_tr = _codex_rollout_path(tmp_path, 'rollout-r29-lk.jsonl')
    _append(lk_tr, _cdx_meta(lk_slot, '/workspace'), _cdx_start('t-lk-0'))
    lk_payload = _cdx_pay_json(lk_slot, lk_tr)
    assert _run_to(lk_payload, lk_slot, 'codex', tmp_path) == 'skip_nothing_new'
    lk_dis_cmd = _cdx_cmd('lk-dis-1', 'pytest tests/test_during_lock_contention.py -q', lk_slot, t2_iso)
    lk_dis_cmd['payload']['turn_id'] = 't-lk-0'
    _append(lk_tr, lk_dis_cmd)
    real_state_lock = to._state_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated cursor lock contention')
        yield
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    monkeypatch.setattr(to, '_state_lock', _failing_lock)
    assert _run_to(lk_payload, lk_slot, 'codex', tmp_path) == 'skip_disabled'
    assert to._disabled_marker_path(to.cursor_path(tmp_path, lk_slot, 'codex')).is_file()
    monkeypatch.setattr(to, '_state_lock', real_state_lock)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    lk_posts: list[dict] = []
    assert _run_to(lk_payload, lk_slot, 'codex', tmp_path, posts=lk_posts) == 'skip_nothing_new'
    assert lk_posts == []
    old_exp_ref = [{'turn_seq': 1, 'batch_id': 1, 'objs': [_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'})], 'explicit_sent_csid': CSID, 'auto_injects_csid': True, 'step_at': t1_iso}]
    res_old_exp, _ = _res_agy([], SLOT, current={'uuid': UUID, 'client_session_id': CSID, 'bound_at': t3_iso, 'prior_process': False, 'schema_version': 2, 'slot': SLOT}, inherited=False, refusal_steps=old_exp_ref)
    assert res_old_exp is None
    succ_line = json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID, 'client_session_id': CSID})
    ref_line = json.dumps({'success': False, 'bound': False, 'rebind_refused': True, 'agent_uuid': UUID})
    for combo in (f'{succ_line}\n{ref_line}', f'{ref_line}\n{succ_line}'):
        assert _parse_ob(combo) is None
        assert to._parse_valid_binding_json_lines(combo, allow_empty_csid=True, tool_hint='bind_session') is None
    pe_slot = f'{SLOT}-r29-partial-eof'
    pe_tr = _codex_rollout_path(tmp_path, 'rollout-r29-peof.jsonl')
    _append(pe_tr, _cdx_meta(pe_slot, '/workspace'), _cdx_start('t-pe-1'))
    pe_line_start = pe_tr.stat().st_size
    partial_prefix = '{"type":"event_msg","payload":{"type":"agent_message","text":"' + 'x' * (8 * 1024 * 1024 + 512)
    with pe_tr.open('ab') as fh:
        fh.write(partial_prefix.encode('utf-8'))
    inv_pe1, st_pe1 = _col_cdx(str(pe_tr), pe_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=4096)
    assert inv_pe1 == []
    assert st_pe1['scan_incomplete'] is False
    assert st_pe1['offset'] == pe_line_start
    with pe_tr.open('ab') as fh:
        fh.write(b'"}}\n')
    pe_cmd = _cdx_cmd('pe-c1', 'pytest tests/test_after_oversized_eof.py -q', pe_slot, t3_iso)
    pe_cmd['payload']['turn_id'] = 't-pe-1'
    _append(pe_tr, pe_cmd)
    inv_pe2, st_pe2 = _col_cdx(str(pe_tr), pe_slot, st_pe1, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=4096)
    assert st_pe2['scan_incomplete'] is False
    assert [x['command']['targets'] for x in inv_pe2] == [['tests/test_after_oversized_eof.py']]
    for var_flag_cmd in ('flag=--collect-only; pytest "$flag" tests/test_a.py', 'pytest $EXTRA_FLAGS tests/test_a.py', 'pytest --junitxml="$OUT" tests/test_a.py'):
        v_vf = _classify(var_flag_cmd, tmp_path, output='ERROR collecting tests/test_a.py\n1 error in 0.1s\n', exit_code='2', slot='codex:r29:varflag', cwd='/workspace')
        assert v_vf['emit'] == 'none', f'falsely emitted {var_flag_cmd}: {v_vf}'

def test_cursor_lock_contention_fails_safe_without_duplication(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import time as _time
    from contextlib import contextmanager
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t1_iso = _iso_ago(now_dt, 35)
    t2_iso = _iso_ago(now_dt, 20)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = '34343434-1111-4222-8333-343434343434'
    real_state_lock = to._state_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated first-stop lock contention')
        yield
    fs_slot = f'{SLOT}-r30-first-sidecar'
    _seed_home_slot_cache(tmp_path, fs_slot)
    fs_tr = _codex_rollout_path(tmp_path, 'rollout-r30-first-sc.jsonl')
    fs_dis_cmd = _cdx_cmd('fs-dis-1', 'pytest tests/test_first_stop_disabled.py -q', fs_slot, t1_iso)
    fs_dis_cmd['payload']['turn_id'] = 't-fs-1'
    _append(fs_tr, _cdx_meta(fs_slot, '/workspace'), _cdx_start('t-fs-1'), fs_dis_cmd)
    fs_payload = _cdx_pay_json(fs_slot, fs_tr)
    assert not to.cursor_path(tmp_path, fs_slot, 'codex').exists()
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    monkeypatch.setattr(to, '_state_lock', _failing_lock)
    assert _run_to(fs_payload, fs_slot, 'codex', tmp_path) == 'skip_disabled'
    assert not to.cursor_path(tmp_path, fs_slot, 'codex').exists()
    assert to._disabled_marker_path(to.cursor_path(tmp_path, fs_slot, 'codex')).is_file()
    monkeypatch.setattr(to, '_state_lock', real_state_lock)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    fs_posts: list[dict] = []
    assert _run_to(fs_payload, fs_slot, 'codex', tmp_path, posts=fs_posts) == 'skip_nothing_new'
    assert fs_posts == []
    up_slot = f'{SLOT}-r30-unprobed'
    _seed_home_slot_cache(tmp_path, up_slot)
    up_tr = _codex_rollout_path(tmp_path, 'rollout-r30-unprobed.jsonl')
    _append(up_tr, _cdx_meta(up_slot, '/workspace'), _cdx_start('t-up-1'))
    up_payload = _cdx_pay_json(up_slot, up_tr)
    assert _run_to(up_payload, up_slot, 'codex', tmp_path) == 'skip_nothing_new'
    up_dis_cmd = _cdx_cmd('up-dis-1', 'pytest tests/test_unprobed_disabled.py -q', up_slot, t2_iso)
    up_dis_cmd['payload']['turn_id'] = 't-up-1'
    _append(up_tr, up_dis_cmd)
    missing_payload = _cdx_pay_json(up_slot, str(up_tr) + '.missing')
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(missing_payload, up_slot, 'codex', tmp_path) == 'skip_disabled'
    _append(up_tr, _cdx_start('t-up-2'))
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    up_posts: list[dict] = []
    assert _run_to(up_payload, up_slot, 'codex', tmp_path, posts=up_posts) == 'skip_nothing_new'
    assert up_posts == []
    ui_slot = f'{SLOT}-r30-unproven-id'
    _seed_home_slot_cache(tmp_path, ui_slot)
    ui_brain, ui_tr = _agy_tr(tmp_path, monkeypatch, ui_slot)
    _append(ui_tr, _agy_user(1, 'check'), _agy_call_step(2, AGY_SYNC, {}, 'sy-ev'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_call_step(4, AGY_ID, {'client_session_id': CSID}, 'id-unp'), _agy_gen(5, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True}, t2_iso))
    ui_base = _agy_pay(ui_slot, ui_brain)
    _rec_inj(ui_slot, 'sy-ev')
    ui_cws = {**ui_base, 'toolCall': _agy_tc(AGY_CWS, {})}
    assert _decide_agy(ui_cws) == {'decision': 'allow'}
    pretty_slot = f'{SLOT}-r30-pretty-json'
    _seed_home_slot_cache(tmp_path, pretty_slot)
    pretty_tr = _codex_rollout_path(tmp_path, 'rollout-r30-pretty.jsonl')
    pretty_cmd = _cdx_cmd('pr-c1', 'pytest tests/test_after_pretty_foreign.py -q', pretty_slot, t2_iso)
    pretty_cmd['payload']['turn_id'] = 't-pr-1'
    _append(pretty_tr, _cdx_meta(pretty_slot, '/workspace'), _cdx_start('t-pr-1'), _cdx_mcp(pretty_slot, 't-pr-1', 'start_session', _fn(), json.dumps(_ok_bind(uuid_b, 'agent-pretty-b', is_new=True), indent=2), ts=t1_iso), pretty_cmd)
    invs_pr, st_pr = _col_cdx(str(pretty_tr), pretty_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_pr == []
    assert st_pr['foreign_tainted'] is True
    assert to._codex_driver_onboard_call_meta('mcp__unitares-governance__bind_session', {'client_session_id': CSID}, server_hint='foreign-mock-server') is None
    it_slot = f'{SLOT}-r30-inturn-lineage'
    _seed_home_slot_cache(tmp_path, it_slot)
    it_brain, it_tr = _agy_tr(tmp_path, monkeypatch, it_slot)
    _append(it_tr, _agy_user(1, 'work'), _agy_call_step(2, AGY_SYNC, {}, 'sy-it'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    it_base = _agy_pay(it_slot, it_brain)
    _rec_inj(it_slot, 'sy-it')
    bad_parent_it = {**it_base, 'toolCall': _agy_tc(AGY_START, _fn(uuid_b, 'explicit'))}
    assert _decide_agy(bad_parent_it)['decision'] == 'deny'
    bad_reason_it = {**it_base, 'toolCall': _agy_tc(AGY_START, _fn(reason='explicit'))}
    assert _decide_agy(bad_reason_it)['decision'] == 'deny'
    good_fresh_it = {**it_base, 'toolCall': _agy_tc(AGY_START, _fn())}
    assert _decide_agy(good_fresh_it) == {'decision': 'allow'}
    pf_slot = f'{SLOT}-r30-linear-perf'
    pf_brain, pf_tr = _agy_tr(tmp_path, monkeypatch, pf_slot)
    pf_rows: list[dict] = [_agy_user(1, 'long turn'), _agy_call_step(2, AGY_START, _fn(), 'm0'), _agy_gen(3, _ok_bind(is_new=True), t1_iso)]
    p_step = 4
    for i in range(1000):
        pf_rows.append(_agy_call_step(p_step, AGY_SYNC, {}, f's-{i}'))
        pf_rows.append(_agy_gen(p_step + 1, {'success': True, 'verdict': 'proceed'}, t3_iso))
        p_step += 2
    _append(pf_tr, *pf_rows)
    t_start = _time.monotonic()
    pf_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(pf_slot, pf_brain), require_slot_bound=True)
    elapsed_pf = _time.monotonic() - t_start
    assert len(pf_info.candidates) == 1
    assert pf_info.refusal_steps == ()
    assert elapsed_pf < 0.8

def test_activity_observer_origin_kind_and_bind_timestamp_sync(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import time as _time
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = '45454545-1111-4222-8333-454545454545'
    for origin_kind in ('harness_backstop', 'orchestrated_resume'):
        ao_slot = f'{SLOT}-r31-ao-{origin_kind}'
        _seed_home_slot_cache(tmp_path, ao_slot, uuid=uuid_b, csid=f'agent-ao-{origin_kind}', extra={'onboard_origin': origin_kind, 'cache_bound_at': t3_iso})
        ao_brain, ao_tr = _agy_tr(tmp_path, monkeypatch, ao_slot)
        _append(ao_tr, _agy_user(1, 'work'), _agy_call_step(2, AGY_SYNC, {}, 'sy-old'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
        _rec_inj(ao_slot, 'sy-old', csid=f'agent-ao-{origin_kind}')
        ao_base = _agy_pay(ao_slot, ao_brain)
        ao_bind, ao_state = _eff_agy(ao_base)
        assert ao_state == 'live' and ao_bind['uuid'] == uuid_b
    ss_slot = f'{SLOT}-r31-same-rebind'
    ss_ws = tmp_path / 'ss_ws'
    ss_ws.mkdir()
    _seed_home_slot_cache(tmp_path, ss_slot, bound_at=t0_iso)
    ss_brain, ss_tr = _agy_tr(tmp_path, monkeypatch, ss_slot)
    _append(ss_tr, _agy_user(1, 'turn 1'))
    ss_payload = _agy_pay(ss_slot, ss_brain, ['/workspace'])
    assert _run_to(ss_payload, ss_slot, 'agy', tmp_path) == 'skip_nothing_new'
    _append(ss_tr, _agy_user(2, 'turn 2'), _agy_call_step(3, AGY_SYNC, {}, 'sy-ev1'), _agy_gen(4, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_run_step(5, 'pytest tests/test_between_evict_and_rebind.py -q', 'c-gap'), _agy_gen(6, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(7, AGY_BIND, {'client_session_id': CSID}, 'bs-re'), _agy_gen(8, {'success': True, 'bound': True, 'agent_uuid': UUID}, t3_iso), _agy_run_step(9, 'pytest tests/test_after_same_rebind.py -q', 'c-post'), _agy_gen(10, f'Created At: {t4_iso}\nCompleted At: {t4_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    _rec_inj(ss_slot, 'sy-ev1')
    assert _recover_status(ss_payload, ss_ws, ss_slot) == she._RECOVER_COMMITTED
    ss_cached = _read_json(tmp_path / '.unitares' / _slot_filename(ss_slot))
    assert ss_cached['bound_at'] == t3_iso
    ss_posts: list[dict] = []
    assert _run_to(ss_payload, ss_slot, 'agy', tmp_path, posts=ss_posts) == 'sent'
    assert [p['detail']['targets'] for p in ss_posts] == [['tests/test_after_same_rebind.py']]
    rc_slot = f'{SLOT}-r31-marker-race'
    _seed_home_slot_cache(tmp_path, rc_slot)
    rc_tr = _codex_rollout_path(tmp_path, 'rollout-r31-race.jsonl')
    rc_c1 = _cdx_cmd('rc-1', 'pytest tests/test_race_enabled.py -q', rc_slot, t1_iso)
    rc_c1['payload']['turn_id'] = 't-rc-1'
    _append(rc_tr, _cdx_meta(rc_slot, '/workspace'), _cdx_start('t-rc-1'), rc_c1)
    rc_cpath = to.cursor_path(tmp_path, rc_slot, 'codex')
    rc_payload = _cdx_pay_json(rc_slot, rc_tr)
    newer_mid: list[str] = []

    def _racing_sender(_u, _t, _b):
        rc_dis = _codex_cmd('rc-dis', 'pytest tests/test_race_disabled.py -q', code=0, output='1 passed in 0.1s\n', thread_id=rc_slot, timestamp=t2_iso)
        rc_dis['payload']['turn_id'] = 't-rc-2'
        _append(rc_tr, {'type': 'event_msg', 'payload': {'type': 'task_started', 'turn_id': 't-rc-2'}}, rc_dis)
        fp_new = to._probe_disabled_transcript_fingerprint(json.loads(rc_payload), slot=rc_slot, host='codex', home=tmp_path)
        newer_mid.append(to._write_disabled_sidecar(rc_cpath, fp_new))
        return 'ok'
    assert _run_to(rc_payload, rc_slot, 'codex', tmp_path, sender=_racing_sender) == 'sent'
    assert to._disabled_marker_path(rc_cpath).is_file()
    rc_posts2: list[dict] = []
    assert _run_to(rc_payload, rc_slot, 'codex', tmp_path, posts=rc_posts2) == 'skip_nothing_new'
    assert rc_posts2 == []
    ser_slot = f'{SLOT}-r31-ser-blocks'
    _seed_home_slot_cache(tmp_path, ser_slot)
    ser_tr = _codex_rollout_path(tmp_path, 'rollout-r31-ser.jsonl')
    ser_blocks_str = json.dumps([{'type': 'text', 'text': json.dumps(_ok_bind(uuid_b, 'agent-ser-b', is_new=True))}])
    ser_cmd = _cdx_cmd('ser-c1', 'pytest tests/test_after_serialized_blocks.py -q', ser_slot, t2_iso)
    ser_cmd['payload']['turn_id'] = 't-ser-1'
    _append(ser_tr, _cdx_meta(ser_slot, '/workspace'), _cdx_start('t-ser-1'), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-ser-1', 'name': 'mcp__unitares-governance__start_session', 'arguments': json.dumps(_fn())}}, _cdx_ri(t1_iso, {'type': 'function_call_output', 'call_id': 'fc-ser-1', 'output': ser_blocks_str}), ser_cmd)
    invs_ser, st_ser = _col_cdx(str(ser_tr), ser_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_ser == []
    assert st_ser['foreign_tainted'] is True
    ot_slot = f'{SLOT}-r31-open-turn-dis'
    _seed_home_slot_cache(tmp_path, ot_slot)
    ot_tr = _codex_rollout_path(tmp_path, 'rollout-r31-ot.jsonl')
    _append(ot_tr, _cdx_meta(ot_slot, '/workspace'), _cdx_start('t-open-1'))
    ot_payload = _cdx_pay_json(ot_slot, ot_tr)
    assert _run_to(ot_payload, ot_slot, 'codex', tmp_path) == 'skip_nothing_new'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    _append(ot_tr, _cdx_ev({'type': 'agent_message', 'text': 'still in t-open-1'}))
    assert _run_to(ot_payload, ot_slot, 'codex', tmp_path) == 'skip_disabled'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    ot_late = _cdx_cmd('ot-late-1', 'pytest tests/test_late_from_open_disabled_turn.py -q', ot_slot, t3_iso)
    ot_late['payload']['turn_id'] = 't-open-1'
    _append(ot_tr, ot_late)
    ot_posts: list[dict] = []
    assert _run_to(ot_payload, ot_slot, 'codex', tmp_path, posts=ot_posts) == 'skip_nothing_new'
    assert ot_posts == []
    lr_slot = f'{SLOT}-r31-rej-reasons'
    _seed_home_slot_cache(tmp_path, lr_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t1_iso})
    lr_brain, _ = _agy_tr(tmp_path, monkeypatch, lr_slot)
    lr_base = _agy_pay(lr_slot, lr_brain)
    for bad_mint_args in (_fn(UUID), _fn(UUID, 'new_session'), _fn(reason='dispatch'), _fn(reason='dialectic_reviewer')):
        bad_c = {**lr_base, 'toolCall': _agy_tc(AGY_START, bad_mint_args)}
        assert _decide_agy(bad_c)['decision'] == 'deny'
    fl_slot = f'{SLOT}-r31-fail-perf'
    fl_brain, fl_tr = _agy_tr(tmp_path, monkeypatch, fl_slot)
    fl_rows: list[dict] = [_agy_user(1, 'go'), _agy_call_step(2, AGY_START, _fn(), 'm0'), _agy_gen(3, _ok_bind(is_new=True), t1_iso)]
    f_step = 4
    for i in range(1800):
        fl_rows.append(_agy_call_step(f_step, AGY_SYNC, {}, f'f-{i}'))
        fl_rows.append(_agy_gen(f_step + 1, {'success': False, 'error': 'invalid argument'}, t2_iso))
        f_step += 2
    _append(fl_tr, *fl_rows)
    t_f0 = _time.monotonic()
    fl_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(fl_slot, fl_brain), require_slot_bound=True)
    elapsed_fl = _time.monotonic() - t_f0
    assert len(fl_info.candidates) == 1
    assert fl_info.refusal_steps == ()
    assert elapsed_fl < 0.8

def test_nested_identity_unwrapping_and_group_writable_transcript_inconclusive(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from contextlib import contextmanager
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    uuid_b = '56565656-1111-4222-8333-565656565656'
    uuid_unrelated = '78787878-1111-4222-8333-787878787878'
    csid_b = 'agent-r32-b'
    nested_id = {'agent_uuid': uuid_b, 'client_session_id': csid_b, 'is_new': True}
    for failed_env in ({'isError': True, 'content': [{'type': 'text', 'text': json.dumps(nested_id)}]}, {'is_error': True, 'structuredContent': nested_id}, {'success': False, 'result': nested_id}, {'Err': {'content': [{'type': 'text', 'text': json.dumps(nested_id)}]}}):
        raw_env = json.dumps(failed_env)
        assert _parse_ob(raw_env) is None
        assert to._parse_valid_binding_json_lines(raw_env) is None
        assert to._extract_codex_tool_response_text(failed_env) == ''
        assert to._extract_codex_tool_response_text(raw_env) == ''
    fe_slot = f'{SLOT}-r32-failed-env'
    fe_ws = tmp_path / 'fe_ws'
    fe_ws.mkdir()
    fe_brain, fe_tr = _agy_tr(tmp_path, monkeypatch, fe_slot)
    _append(fe_tr, _agy_user(1, 'start'), _agy_call_step(2, AGY_START, _fn(), 'm-err'), _agy_gen(3, {'isError': True, 'content': [{'type': 'text', 'text': json.dumps(nested_id)}]}, t1_iso))
    fe_base = _agy_pay(fe_slot, fe_brain)
    assert _eff_agy(fe_base) == ({}, 'none')
    assert _recover_status(fe_base, fe_ws, fe_slot) == she._RECOVER_NONE
    id_ev_slot = f'{SLOT}-r32-id-evict-agy'
    _seed_home_slot_cache(tmp_path, id_ev_slot, bound_at=t0_iso)
    id_ev_brain, id_ev_tr = _agy_tr(tmp_path, monkeypatch, id_ev_slot)
    _append(id_ev_tr, _agy_user(1, 'turn'), _agy_call_step(2, AGY_ID, {'client_session_id': CSID}, 'id-rej'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso), _agy_run_step(4, 'pytest tests/test_while_id_evicted.py -q', 'p-ev'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(6, AGY_BIND, {'client_session_id': CSID}, 'bs-same-sec'), _agy_gen(7, {'success': True, 'bound': True, 'agent_uuid': UUID}, t2_iso), _agy_run_step(8, 'pytest tests/test_after_same_sec_rebind.py -q', 'p-after'), _agy_gen(9, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    id_ev_posts: list[dict] = []
    assert _run_to(_agy_pay(id_ev_slot, id_ev_brain, ['/workspace']), id_ev_slot, 'agy', tmp_path, posts=id_ev_posts) == 'sent'
    assert [p['detail']['targets'] for p in id_ev_posts] == [['tests/test_after_same_sec_rebind.py']]
    cdx_ev_slot = f'{SLOT}-r32-id-evict-codex'
    _seed_home_slot_cache(tmp_path, cdx_ev_slot, bound_at=t0_iso)
    cdx_ev_tr = _codex_rollout_path(tmp_path, 'rollout-r32-id-evict.jsonl')
    cdx_c_ev = _cdx_cmd('ce-1', 'pytest tests/test_codex_while_evicted.py -q', cdx_ev_slot, t2_iso)
    cdx_c_ev['payload']['turn_id'] = 't-ce-1'
    cdx_c_ok = _cdx_cmd('ce-2', 'pytest tests/test_codex_after_rebind.py -q', cdx_ev_slot, t2_iso)
    cdx_c_ok['payload']['turn_id'] = 't-ce-1'
    _append(cdx_ev_tr, _cdx_meta(cdx_ev_slot, '/workspace'), _cdx_start('t-ce-1'), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-id-rej', 'name': 'mcp__unitares-governance__identity', 'arguments': json.dumps({'client_session_id': CSID})}}, _cdx_ri(t2_iso, {'type': 'function_call_output', 'call_id': 'fc-id-rej', 'output': json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))}), cdx_c_ev, {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-bs-ok', 'name': 'mcp__unitares-governance__bind_session', 'arguments': json.dumps({'client_session_id': CSID})}}, _cdx_ri(t2_iso, {'type': 'function_call_output', 'call_id': 'fc-bs-ok', 'output': json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID})}), cdx_c_ok)
    cdx_ev_posts: list[dict] = []
    assert _run_to(_cdx_pay(cdx_ev_slot, cdx_ev_tr), cdx_ev_slot, 'codex', tmp_path, posts=cdx_ev_posts) == 'sent'
    assert [p['detail']['targets'] for p in cdx_ev_posts] == [['tests/test_codex_after_rebind.py']]
    t1_slot = f'{SLOT}-r32-turn1-evict'
    t1_brain, t1_tr = _agy_tr(tmp_path, monkeypatch, t1_slot)
    _append(t1_tr, _agy_user(1, 'turn 1'), _agy_call_step(2, AGY_START, _fn(), 'm-t1'), _agy_gen(3, _ok_bind(is_new=True), t1_iso), _agy_call_step(4, AGY_SYNC, {}, 'sy-t1-ev'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso))
    t1_base = _agy_pay(t1_slot, t1_brain)
    t1_unrelated = {**t1_base, 'toolCall': _agy_tc(AGY_START, _fn(uuid_unrelated, 'explicit'))}
    assert _decide_agy(t1_unrelated)['decision'] == 'deny'
    t1_valid_parent = {**t1_base, 'toolCall': _agy_tc(AGY_START, _fn(UUID, 'explicit'))}
    assert _decide_agy(t1_valid_parent) == {'decision': 'allow'}
    rb_slot = f'{SLOT}-r32-sidecar-rollback'
    _seed_home_slot_cache(tmp_path, rb_slot)
    rb_tr = _codex_rollout_path(tmp_path, 'rollout-r32-rb.jsonl')
    rb_dis_cmd = _cdx_cmd('rb-dis', 'pytest tests/test_rb_disabled.py -q', rb_slot, t1_iso)
    rb_dis_cmd['payload']['turn_id'] = 't-rb-dis'
    _append(rb_tr, _cdx_meta(rb_slot, '/workspace'), _cdx_start('t-rb-dis'), rb_dis_cmd)
    rb_payload = _cdx_pay_json(rb_slot, rb_tr)
    real_state_lock = to._state_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated lock timeout')
        yield
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    monkeypatch.setattr(to, '_state_lock', _failing_lock)
    assert _run_to(rb_payload, rb_slot, 'codex', tmp_path) == 'skip_disabled'
    monkeypatch.setattr(to, '_state_lock', real_state_lock)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    rb_en_cmd = _cdx_cmd('rb-en', 'pytest tests/test_rb_enabled_after_optout.py -q', rb_slot, t2_iso)
    rb_en_cmd['payload']['turn_id'] = 't-rb-en'
    _append(rb_tr, _cdx_start('t-rb-en'), rb_en_cmd)
    assert _run_to(rb_payload, rb_slot, 'codex', tmp_path, sender=lambda _u, _t, _b: 'retryable_failure') == 'post_failed'
    rb_posts: list[dict] = []
    assert _run_to(rb_payload, rb_slot, 'codex', tmp_path, posts=rb_posts) == 'sent'
    assert [p['detail']['targets'] for p in rb_posts] == [['tests/test_rb_enabled_after_optout.py']]
    rb_dis2 = _cdx_cmd('rb-dis-2', 'pytest tests/test_rb_disabled_2.py -q', rb_slot, t3_iso)
    rb_dis2['payload']['turn_id'] = 't-rb-dis-2'
    _append(rb_tr, _cdx_start('t-rb-dis-2'), rb_dis2)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    monkeypatch.setattr(to, '_state_lock', _failing_lock)
    assert _run_to(rb_payload, rb_slot, 'codex', tmp_path) == 'skip_disabled'
    monkeypatch.setattr(to, '_state_lock', real_state_lock)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    rb_posts2: list[dict] = []
    assert _run_to(rb_payload, rb_slot, 'codex', tmp_path, posts=rb_posts2) == 'skip_nothing_new'
    assert rb_posts2 == []
    pb_slot = f'{SLOT}-r32-parallel-batch'
    _seed_home_slot_cache(tmp_path, pb_slot, uuid=uuid_b, csid=csid_b, bound_at=t1_iso)
    pb_brain, pb_tr = _agy_tr(tmp_path, monkeypatch, pb_slot)
    _append(pb_tr, _agy_user(1, 'switch and test'), _agy_plan(2, _agy_tc(AGY_START, _fn(UUID, 'explicit'), 'sw-b'), _agy_tc(AGY_SYNC, {}, 'sy-a')), _agy_gen(3, _ok_bind(uuid_b, csid_b, is_new=True), t1_iso), _agy_gen(4, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_run_step(5, 'pytest tests/test_b_after_parallel_switch.py -q', 'pb-t'), _agy_gen(6, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    pb_posts: list[dict] = []
    assert _run_to(_agy_pay(pb_slot, pb_brain, ['/workspace']), pb_slot, 'agy', tmp_path, posts=pb_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [p['detail']['targets'] for p in pb_posts] == [['tests/test_b_after_parallel_switch.py']]
    m_db = to.extract_command_metadata('uv run --group db --group test pytest tests/test_pkg_groups.py', cwd='/workspace', require_cwd_for_scope=True)
    m_web = to.extract_command_metadata('uv run --group web --group test pytest tests/test_pkg_groups.py', cwd='/workspace', require_cwd_for_scope=True)
    assert m_db['scope_keys'] and m_web['scope_keys']
    assert set(m_db['scope_keys']).isdisjoint(set(m_web['scope_keys']))
    v_fail_db = _classify(m_db, tmp_path, output='FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n', exit_code='1', slot='codex:r32:pkggroup', now=1000.0)
    assert v_fail_db['emit'] == 'test_failed'
    v_pass_web = _classify(m_web, tmp_path, output='1 passed in 0.2s\n', slot='codex:r32:pkggroup', now=1015.0)
    assert v_pass_web['emit'] == 'test_passed'
    assert v_pass_web['resolved_after_s'] is None
    v_pass_db = _classify(m_db, tmp_path, output='1 passed in 0.2s\n', slot='codex:r32:pkggroup', now=1025.0)
    assert v_pass_db['emit'] == 'test_passed'
    assert v_pass_db['resolved_after_s'] == 25.0
    um_slot = f'{SLOT}-r32-unsafe-mode'
    um_ws = tmp_path / 'um_ws'
    um_ws.mkdir()
    um_brain, um_tr = _agy_tr(tmp_path, monkeypatch, um_slot)
    _append(um_tr, _agy_user(1, 'hi'), _agy_call_step(2, AGY_START, _fn(), 'm-um'), _agy_gen(3, _ok_bind(uuid_b, csid_b, is_new=True), t1_iso))
    um_tr.chmod(438)
    try:
        um_payload = _agy_pay(um_slot, um_brain)
        assert _eff_agy(um_payload) == ({}, 'truncated')
        assert _recover_status(um_payload, um_ws, um_slot) == she._RECOVER_INCONCLUSIVE
    finally:
        um_tr.chmod(384)

def test_codex_rejected_rebind_preserves_target_or_foreign_taint_accurately(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = '67676767-1111-4222-8333-676767676767'
    csid_b = 'agent-r33-b'
    cg_slot = f'{SLOT}-r33-codex-gap-rej'
    _seed_home_slot_cache(tmp_path, cg_slot, bound_at=t0_iso)
    cg_tr = _codex_rollout_path(tmp_path, 'rollout-r33-cgap.jsonl')
    cg_ev_test = _cdx_cmd('cg-ev-1', 'pytest tests/test_codex_gap_while_evicted.py -q', cg_slot, t2_iso)
    cg_ev_test['payload']['turn_id'] = 't-cg-1'
    cg_ok_test = _cdx_cmd('cg-ok-1', 'pytest tests/test_codex_gap_after_rebind.py -q', cg_slot, t4_iso)
    cg_ok_test['payload']['turn_id'] = 't-cg-1'
    _append(cg_tr, _cdx_meta(cg_slot, '/workspace'), _cdx_start('t-cg-1'), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-gap-sy', 'name': 'mcp__unitares-governance__sync_state', 'arguments': '{}'}}, _cdx_ri(t1_iso, {'type': 'function_call_output', 'call_id': 'fc-gap-sy', 'output': json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))}), cg_ev_test, _cdx_ev({'type': 'agent_message', 'text': 'x' * 16384}), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-gap-bs', 'name': 'mcp__unitares-governance__bind_session', 'arguments': json.dumps({'client_session_id': CSID})}}, _cdx_ri(t3_iso, {'type': 'function_call_output', 'call_id': 'fc-gap-bs', 'output': json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID})}), cg_ok_test)
    invs_cg, _ = _col_cdx(str(cg_tr), cg_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=4096)
    assert [x['command']['targets'] for x in invs_cg] == [['tests/test_codex_gap_after_rebind.py']]
    ag_slot = f'{SLOT}-r33-agy-gap-rej'
    _seed_home_slot_cache(tmp_path, ag_slot, bound_at=t0_iso)
    ag_brain, ag_tr = _agy_tr(tmp_path, monkeypatch, ag_slot)
    _append(ag_tr, _agy_user(1, 'large turn'), _agy_call_step(2, AGY_SYNC, {}, 'sy-ag-gap'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_run_step(4, 'pytest tests/test_agy_gap_while_evicted.py -q', 'c-ag-ev'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), {'step_index': 6, 'type': 'PLANNER_RESPONSE', 'content': 'y' * 16384}, _agy_call_step(7, AGY_BIND, {'client_session_id': CSID}, 'bs-ag-gap'), _agy_gen(8, {'success': True, 'bound': True, 'agent_uuid': UUID}, t3_iso), _agy_run_step(9, 'pytest tests/test_agy_gap_after_rebind.py -q', 'c-ag-ok'), _agy_gen(10, f'Created At: {t4_iso}\nCompleted At: {t4_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    invs_ag, _ = _col_agy(_agy_pay(ag_slot, ag_brain, ['/workspace']), ag_slot, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=4096)
    assert [x['command']['targets'] for x in invs_ag] == [['tests/test_agy_gap_after_rebind.py']]
    mx_slot = f'{SLOT}-r33-mixed-blocks'
    _seed_home_slot_cache(tmp_path, mx_slot)
    mx_tr = _codex_rollout_path(tmp_path, 'rollout-r33-mixed.jsonl')
    mx_cmd = _cdx_cmd('mx-1', 'pytest tests/test_after_mixed_rebind.py -q', mx_slot, t3_iso)
    mx_cmd['payload']['turn_id'] = 't-mx-1'
    mixed_mcp_resp = {'content': [{'type': 'text', 'text': json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID})}, {'type': 'text', 'text': json.dumps({'success': False, 'bound': False, 'rebind_refused': True, 'agent_uuid': UUID})}]}
    _append(mx_tr, _cdx_meta(mx_slot, '/workspace'), _cdx_start('t-mx-1'), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-for', 'name': 'mcp__unitares-governance__start_session', 'arguments': json.dumps(_fn())}}, _cdx_ri(t1_iso, {'type': 'function_call_output', 'call_id': 'fc-for', 'output': json.dumps(_ok_bind(uuid_b, csid_b, is_new=True))}), {'type': 'response_item', 'payload': {'type': 'function_call', 'call_id': 'fc-mixed', 'name': 'mcp__unitares-governance__bind_session', 'arguments': json.dumps({'client_session_id': CSID})}}, _cdx_ri(t2_iso, {'type': 'function_call_output', 'call_id': 'fc-mixed', 'output': mixed_mcp_resp}), mx_cmd)
    invs_mx, st_mx = _col_cdx(str(mx_tr), mx_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_mx == []
    assert st_mx['foreign_tainted'] is True
    gh_slot = f'{SLOT}-r33-gov-hold'
    _seed_home_slot_cache(tmp_path, gh_slot, bound_at=t0_iso)
    gh_brain, gh_tr = _agy_tr(tmp_path, monkeypatch, gh_slot)
    _append(gh_tr, _agy_user(1, 'turn'), _agy_call_step(2, AGY_SYNC, {}, 'sy-hold'))
    gh_payload = _agy_pay(gh_slot, gh_brain, ['/workspace'])
    invs_gh1, st_gh1 = _col_agy(gh_payload, gh_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_gh1 == []
    _append(gh_tr, _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_run_step(4, 'pytest tests/test_after_interrupted_gov.py -q', 'c-after-hold'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    _rec_inj(gh_slot, 'sy-hold')
    invs_gh2, st_gh2 = _col_agy(gh_payload, gh_slot, st_gh1, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_gh2 == []
    assert st_gh2['foreign_tainted'] is True
    tr_ev_slot = f'{SLOT}-r33-trunc-evict'
    _seed_home_slot_cache(tmp_path, tr_ev_slot, bound_at=t0_iso)
    tr_ev_brain, tr_ev_tr = _agy_tr(tmp_path, monkeypatch, tr_ev_slot)
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 4096)
    _append(tr_ev_tr, _agy_user(1, 'huge turn'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'z' * 8192}, _agy_call_step(3, AGY_SYNC, {}, 'sy-tr-ev'), _agy_gen(4, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso))
    tr_ev_base = _agy_pay(tr_ev_slot, tr_ev_brain)
    _rec_inj(tr_ev_slot, 'sy-tr-ev')
    for trunc_mint_args in (_fn(UUID, 'explicit'), _fn()):
        tr_call = {**tr_ev_base, 'toolCall': _agy_tc(AGY_START, trunc_mint_args)}
        assert _decide_agy(tr_call)['decision'] == 'deny'
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    ud_slot = f'{SLOT}-r33-undated-ref'
    _seed_home_slot_cache(tmp_path, ud_slot, uuid=uuid_b, csid=csid_b, extra={'onboard_origin': 'harness_backstop', 'cache_bound_at': t3_iso})
    ud_brain, ud_tr = _agy_tr(tmp_path, monkeypatch, ud_slot)
    _append(ud_tr, _agy_user(1, 'work'), _agy_call_step(2, AGY_SYNC, {}, 'sy-undated'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'})))
    ud_base = _agy_pay(ud_slot, ud_brain)
    _rec_inj(ud_slot, 'sy-undated', csid=csid_b)
    assert _eff_agy(ud_base) == (_read_json(tmp_path / '.unitares' / to._slot_filename(ud_slot)), 'live')
    fake_st = os.stat_result((33204, 1, 1, 1, os.getuid(), os.getuid() + 999, 0, 0, 0, 0))
    assert she._is_group_writable_to_others(fake_st) is True
    assert to._codex_governance_call_sent_csid('mcp__unitares-governance__store_finding', {}) == (True, '', False)
    assert to._codex_governance_call_sent_csid('mcp__unitares-governance__use_tool', {'tool_name': 'sync_state', 'arguments': {}}) == (True, '', False)
    assert to._codex_governance_call_sent_csid('mcp__unitares-governance__sync_state', {}) == (True, '', True)
    trim_slot = f'{SLOT}-r33-sidecar-trim'
    _seed_home_slot_cache(tmp_path, trim_slot)
    trim_tr = _codex_rollout_path(tmp_path, 'rollout-r33-trim.jsonl')
    _append(trim_tr, _cdx_meta(trim_slot, '/workspace'), _cdx_start('t-tr-1'))
    trim_payload = _cdx_pay_json(trim_slot, trim_tr)
    trim_cpath = to.cursor_path(tmp_path, trim_slot, 'codex')
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    for _ in range(5):
        assert _run_to(trim_payload, trim_slot, 'codex', tmp_path) == 'skip_disabled'
    assert not to._disabled_marker_path(trim_cpath).exists()

def test_concurrent_stop_lock_serialization_and_cursor_persistence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import shutil
    from contextlib import contextmanager
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    uuid_b = '89898989-1111-4222-8333-898989898989'
    csid_b = 'agent-r34-b'
    sc_slot = f'{SLOT}-r34-sidecar-lock-err'
    _seed_home_slot_cache(tmp_path, sc_slot)
    sc_tr = _codex_rollout_path(tmp_path, 'rollout-r34-scerr.jsonl')
    sc_dis_cmd = _cdx_cmd('sc-dis-1', 'pytest tests/test_sc_disabled_never_upload.py -q', sc_slot, t1_iso)
    sc_dis_cmd['payload']['turn_id'] = 't-sc-1'
    _append(sc_tr, _cdx_meta(sc_slot, '/workspace'), _cdx_start('t-sc-1'), sc_dis_cmd)
    sc_payload = _cdx_pay_json(sc_slot, sc_tr)
    real_state_lock = to._state_lock
    real_sidecar_lock = to._disabled_sidecar_lock

    @contextmanager
    def _failing_lock(*_a, **_kw):
        raise TimeoutError('simulated lock timeout')
        yield
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    monkeypatch.setattr(to, '_state_lock', _failing_lock)
    assert _run_to(sc_payload, sc_slot, 'codex', tmp_path) == 'skip_disabled'
    monkeypatch.setattr(to, '_state_lock', real_state_lock)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    monkeypatch.setattr(to, '_disabled_sidecar_lock', _failing_lock)
    sc_posts: list[dict] = []
    assert _run_to(sc_payload, sc_slot, 'codex', tmp_path, posts=sc_posts) == 'ledger_error'
    assert sc_posts == []
    monkeypatch.setattr(to, '_disabled_sidecar_lock', real_sidecar_lock)
    assert _run_to(sc_payload, sc_slot, 'codex', tmp_path, posts=sc_posts) == 'skip_nothing_new'
    assert sc_posts == []
    ar_slot = f'{SLOT}-r34-agy-rot-ws'
    _seed_home_slot_cache(tmp_path, ar_slot, bound_at=t0_iso)
    ar_brain, ar_tr = _agy_tr(tmp_path, monkeypatch, ar_slot)
    _append(ar_tr, _agy_user(1, 'disabled run'), _agy_run_step(2, 'pytest tests/test_agy_rot_disabled.py -q', 'ar-c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(_agy_pay(ar_slot, ar_brain, ['/workspace-old']), ar_slot, 'agy', tmp_path) == 'skip_disabled'
    ar_tmp_copy = ar_tr.parent / 'transcript.jsonl.rot'
    shutil.copyfile(ar_tr, ar_tmp_copy)
    os.replace(ar_tmp_copy, ar_tr)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    ar_posts: list[dict] = []
    assert _run_to(_agy_pay(ar_slot, ar_brain, ['/workspace-new']), ar_slot, 'agy', tmp_path, posts=ar_posts) == 'skip_nothing_new'
    assert ar_posts == []
    ab_slot = f'{SLOT}-r34-rej-a-to-rej-b'
    ab_ws = tmp_path / 'ab_ws'
    ab_ws.mkdir()
    _seed_home_slot_cache(tmp_path, ab_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t0_iso})
    ab_brain, ab_tr = _agy_tr(tmp_path, monkeypatch, ab_slot)
    _append(ab_tr, _agy_user(1, 'recover then evict'), _agy_call_step(2, AGY_START, _fn(UUID, 'explicit'), 'm-succ-b'), _agy_gen(3, _ok_bind(uuid_b, csid_b, is_new=True), t1_iso), _agy_call_step(4, AGY_SYNC, {}, 'sy-ev-b'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso))
    ab_base = _agy_pay(ab_slot, ab_brain)
    _rec_inj(ab_slot, 'sy-ev-b', csid=csid_b)
    assert _recover_status(ab_base, ab_ws, ab_slot) == she._RECOVER_COMMITTED
    ab_cached = _read_json(tmp_path / '.unitares' / to._slot_filename(ab_slot))
    assert ab_cached['uuid'] == uuid_b
    assert ab_cached['prior_process'] is True
    assert ab_cached['prior_process_reason'] == 'server_rejected'
    assert ab_cached['rejected_binding'] == f'{uuid_b}:{csid_b}'
    tr_rej_slot = f'{SLOT}-r34-trunc-prior-rej'
    _seed_home_slot_cache(tmp_path, tr_rej_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t0_iso})
    tr_rej_brain, tr_rej_tr = _agy_tr(tmp_path, monkeypatch, tr_rej_slot)
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 4096)
    _append(tr_rej_tr, _agy_user(1, 'huge turn on rejected cache'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'q' * 8192})
    tr_rej_base = _agy_pay(tr_rej_slot, tr_rej_brain)
    for tr_rej_args in (_fn(UUID, 'explicit'), _fn()):
        tr_rej_call = {**tr_rej_base, 'toolCall': _agy_tc(AGY_START, tr_rej_args)}
        assert _decide_agy(tr_rej_call)['decision'] == 'deny'
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    for contra_env in ({'structuredContent': _ok_bind(uuid_b, csid_b, is_new=True), 'content': [{'type': 'text', 'text': json.dumps({'success': False, 'refused': True, 'agent_uuid': uuid_b})}]}, {'structuredContent': {'success': False, 'refused': True, 'agent_uuid': uuid_b}, 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(uuid_b, csid_b, is_new=True))}]}):
        raw_contra = json.dumps(contra_env)
        assert _parse_ob(raw_contra) is None
        assert to._parse_valid_binding_json_lines(raw_contra) is None
        assert to._extract_codex_tool_response_text(contra_env) == ''
    assert set(to._CODEX_AUTO_INJECT_TOOLS) == set(gci.CODEX_REWRITE_SUFFIXES)
    assert to._codex_governance_call_sent_csid('mcp__unitares-governance__record_result', {}) == (True, '', False)
    assert to._codex_governance_call_sent_csid('mcp__unitares-governance__list_tools', {}) == (True, '', True)
    assert to._codex_governance_call_sent_csid('mcp__unitares-governance__sync_state', {'agent_id': 'a1'}) == (True, '', False)
    for ind_cmd in ('pytest tests/test_demo.py -q # expected failure', 'pytest tests/test_demo.py -q # expecting failure'):
        v_ind = _classify(ind_cmd, tmp_path, output='FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n', exit_code='1', slot='codex:r34:induced', cwd='/workspace')
        assert v_ind['emit'] == 'none' and v_ind['kind'] == 'induced'

def test_aba_rebind_cycle_and_bidirectional_turn_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 45, 30, 15)
    csid_b = 'agent-r35-b'
    aba_slot = f'{SLOT}-r35-aba-rot'
    _seed_home_slot_cache(tmp_path, aba_slot, bound_at=t1_iso)
    aba_brain, aba_tr = _agy_tr(tmp_path, monkeypatch, aba_slot)
    _append(aba_tr, _agy_user(1, 'rotate'), _agy_call_step(2, AGY_ID, {'resume': True}, 'id-b'), _agy_gen(3, {'success': True, 'resumed': True, 'agent_uuid': UUID, 'client_session_id': csid_b}, t1_iso), _agy_run_step(4, 'pytest tests/test_under_b.py -q', 'c-b'), _agy_gen(5, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(6, AGY_ID, {'resume': True}, 'id-a'), _agy_gen(7, {'success': True, 'resumed': True, 'agent_uuid': UUID, 'client_session_id': CSID}, t1_iso), _agy_run_step(8, 'pytest tests/test_back_on_a.py -q', 'c-a'), _agy_gen(9, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    aba_posts: list[dict] = []
    assert _run_to(_agy_pay(aba_slot, aba_brain, ['/workspace']), aba_slot, 'agy', tmp_path, posts=aba_posts) == 'sent'
    assert [p['detail']['targets'] for p in aba_posts] == [['tests/test_back_on_a.py']]
    bi_tr_slot = f'{SLOT}-r35-bare-id-trunc'
    _seed_home_slot_cache(tmp_path, bi_tr_slot, bound_at=t0_iso)
    bi_tr_brain, bi_tr_tr = _agy_tr(tmp_path, monkeypatch, bi_tr_slot)
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 4096)
    _append(bi_tr_tr, _agy_user(1, 'huge'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'w' * 8192}, _agy_call_step(3, AGY_SYNC, {}, 'sy-ev'), _agy_gen(4, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    bi_base = _agy_pay(bi_tr_slot, bi_tr_brain)
    for bi_call in ({**bi_base, 'toolCall': _agy_tc(AGY_ID, {})}, {**bi_base, 'toolCall': _agy_tc(AGY_USE, {'tool_name': 'identity', 'arguments': {}})}):
        assert _decide_agy(bi_call)['decision'] == 'deny'
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    sl_slot = f'{SLOT}-r35-stepless-gov'
    _seed_home_slot_cache(tmp_path, sl_slot, bound_at=t0_iso)
    sl_brain, sl_tr = _agy_tr(tmp_path, monkeypatch, sl_slot)
    _append(sl_tr, {'type': 'USER_INPUT', 'user_input': 'stepless'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_SYNC, {}, 'sy-sl'), _agy_tc('run_command', _cmd_args('echo hi'), 'rc-sl')]}, {'type': 'GENERIC', 'status': 'DONE', 'completed_at': t1_iso, 'content': json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))})
    sl_base = _agy_pay(sl_slot, sl_brain)
    assert _eff_agy(sl_base)[1] == 'live'
    hb_slot = f'{SLOT}-r35-hb-ref-cutoff'
    _seed_home_slot_cache(tmp_path, hb_slot, extra={'onboard_origin': 'harness_backstop', 'cache_bound_at': t2_iso})
    hb_brain, hb_tr = _agy_tr(tmp_path, monkeypatch, hb_slot)
    _append(hb_tr, _agy_user(1, 'open blocked turn'), _agy_call_step(2, AGY_SYNC, {}, 'sy-old-hb'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso), _agy_run_step(4, 'pytest tests/test_hb_after_auto_onboard.py -q', 'c-hb-ok'), _agy_gen(5, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    hb_posts: list[dict] = []
    assert _run_to(_agy_pay(hb_slot, hb_brain, ['/workspace']), hb_slot, 'agy', tmp_path, posts=hb_posts) == 'sent'
    assert [p['detail']['targets'] for p in hb_posts] == [['tests/test_hb_after_auto_onboard.py']]
    conflict_succ = json.dumps({'structuredContent': _ok_bind(UUID, 'agent-one', is_new=True), 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(UUID, 'agent-two', is_new=True))}]})
    assert _parse_ob(conflict_succ) is None
    assert to._parse_valid_binding_json_lines(conflict_succ) is None
    v_env_ind = _classify(['env', 'bash', '-c', 'pytest tests/test_one.py # expected failure'], tmp_path, output='FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n', exit_code='1', slot='codex:r35:envargv', cwd='/workspace')
    assert v_env_ind['emit'] == 'none' and v_env_ind['kind'] == 'induced'
    pb_live_slot = f'{SLOT}-r35-pending-bare-live'
    _seed_home_slot_cache(tmp_path, pb_live_slot, bound_at=t0_iso)
    pb_live_brain, pb_live_tr = _agy_tr(tmp_path, monkeypatch, pb_live_slot)
    _append(pb_live_tr, _agy_user(1, 'parallel bare identity'), _agy_plan(2, _agy_tc(AGY_ID, {}, 'id-bare'), _agy_tc(AGY_SYNC, {}, 'sy-sib')))
    pb_sib_call = _agy_pay(pb_live_slot, pb_live_brain, tc=_agy_tc(AGY_SYNC, {}, 'sy-sib'))
    pb_sib_out = _decide_agy(pb_sib_call)
    assert pb_sib_out['decision'] == 'allow'
    assert pb_sib_out['overwrite']['client_session_id'] == CSID
    for zpath_cmd in ('path=/tmp/evil pytest tests/test_a.py', 'path=/tmp/evil; pytest tests/test_a.py', 'export path=/tmp/evil && pytest tests/test_a.py', 'env path=/tmp/evil pytest tests/test_a.py'):
        v_zp = _classify(zpath_cmd, tmp_path, slot='codex:r35:zpath', cwd='/workspace')
        assert v_zp['emit'] == 'none', f'falsely trusted {zpath_cmd}: {v_zp}'
    v_multi_nz = _classify('pytest -s --cov-fail-under=90 tests/test_meta.py', tmp_path, output='1 failed in 0.02s\n5 passed in 0.40s\n', exit_code='1', slot='codex:r35:multinz', cwd='/workspace')
    assert v_multi_nz['emit'] == 'none' and v_multi_nz['kind'] == 'ambiguous_output'

def test_conflicting_mcp_identity_fields_and_idle_live_cache_eviction(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    import time
    foreign_uuid = '22222222-2222-4222-8222-222222222222'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    consistent_mcp = {'structuredContent': _ok_bind(is_new=True), 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(is_new=True))}]}
    conflicting_mcp = {'structuredContent': _ok_bind(is_new=True), 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(foreign_uuid, 'agent-foreign', is_new=True))}]}
    assert to._parse_valid_binding_json_lines(to._extract_codex_tool_response_text(consistent_mcp), tool_hint='start_session') is not None
    assert to._parse_valid_binding_json_lines(to._extract_codex_tool_response_text(conflicting_mcp), tool_hint='start_session') is None
    assert to._parse_valid_binding_json_lines(to._extract_codex_tool_response_text(json.dumps(conflicting_mcp)), tool_hint='start_session') is None
    idle_live_disk = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': SLOT, 'bound_at': t1_iso}
    idle_evict_slot = f'{SLOT}-r36-idle-evict'
    idle_evict_brain, idle_evict_tr = _agy_tr(tmp_path, monkeypatch, idle_evict_slot)
    _append(idle_evict_tr, _agy_user(1, 'resume after idle'), _agy_call_step(2, AGY_BIND, {'client_session_id': CSID}, 'b-same'), _agy_gen(3, {'success': True, 'bound': True, 'agent_uuid': UUID}, t1_iso), _agy_call_step(4, AGY_SYNC, {}, 'sy-ev'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso))
    _rec_inj(idle_evict_slot, 'sy-ev')
    ie_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(idle_evict_slot, idle_evict_brain))
    ie_res, _ = _res_agy(ie_info.candidates, idle_evict_slot, current={**idle_live_disk, 'slot': idle_evict_slot}, inherited=True, refusal_steps=ie_info.refusal_steps)
    assert ie_res is not None
    assert ie_res['prior_process'] is True
    assert ie_res['prior_process_reason'] == 'server_rejected'
    explicit_idle_refs = [{**r, 'explicit_sent_csid': CSID} for r in ie_info.refusal_steps]
    ie_direct, _ = _res_agy([], idle_evict_slot, current={**idle_live_disk, 'slot': idle_evict_slot}, inherited=True, refusal_steps=explicit_idle_refs)
    assert ie_direct is not None
    assert ie_direct['prior_process'] is True
    assert ie_direct['prior_process_reason'] == 'server_rejected'
    fk_rej_resp = {'uuid': foreign_uuid, 'client_session_id': 'agent-fk-rej', '_is_new': True, '_positive_mint': True, '_lineage_rejected': True}
    _, fk_tainted, fk_seen, fk_conf = to._apply_slot_binding_event(fk_rej_resp, tool='start_session', prior_seen_uuid=f'{UUID}:{CSID}|evicted', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert fk_tainted is True and fk_conf is False
    assert fk_seen.endswith('|evicted')
    unproven_leg = {'uuid': UUID, 'client_session_id': CSID, '_is_new': False, '_positive_mint': False, '_server_proven_identity': False, '_explicitly_unproven': False, '_non_binding': False}
    _, post_leg_tainted, post_leg_seen, post_leg_conf = to._apply_slot_binding_event(unproven_leg, tool='identity', prior_seen_uuid=fk_seen, target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=fk_tainted, legacy_identity_resume=True)
    assert post_leg_tainted is True and post_leg_conf is False and post_leg_seen.endswith('|evicted')
    rot_slot = 'codex-r36-rot-inc'
    rot_home = tmp_path / 'r36_rot_home'
    rot_sess_dir = rot_home / '.codex' / 'sessions'
    rot_sess_dir.mkdir(parents=True)
    rot_tr_1 = rot_sess_dir / 'rot1.jsonl'
    rot_tr_2 = rot_sess_dir / 'rot2.jsonl'
    for r_tr, msg in ((rot_tr_1, 'old disabled'), (rot_tr_2, 'rewritten disabled')):
        _append(r_tr, _cdx_meta(rot_slot, '/workspace'), _cdx_start('t-dis'), {'type': 'response_item', 'payload': {'type': 'function_call', 'name': 'exec_command', 'call_id': 'c-dis', 'arguments': json.dumps({'cmd': f'pytest tests/test_dis.py -q # {msg}', 'workdir': '/workspace'})}}, {'type': 'response_item', 'payload': {'type': 'function_call_output', 'call_id': 'c-dis', 'output': 'Process exited with code 0\nOutput:\n1 passed in 0.1s\n'}})
    inc_prev_state = {'schema_version': to.SCHEMA_VERSION, 'inode': os.stat(rot_tr_1).st_ino, 'device': os.stat(rot_tr_1).st_dev, 'offset': 0, 'disabled_skip_until_offset': os.stat(rot_tr_1).st_size, 'disabled_scan_incomplete': True, 'disabled_file_size': os.stat(rot_tr_1).st_size, 'disabled_tail_sha256': 'deadbeef' * 4}
    rot_res = _col_cdx(str(rot_tr_2), rot_slot, inc_prev_state, home=rot_home)
    assert rot_res is not None
    rot_invs, rot_next = rot_res
    assert rot_invs == []
    assert rot_next['disabled_skip_until_offset'] == os.stat(rot_tr_2).st_size
    ag_rot_slot = f'{SLOT}-r36-agy-rot-inc'
    ag_rot_brain, ag_rot_tr1 = _agy_tr(tmp_path, monkeypatch, ag_rot_slot)
    _append(ag_rot_tr1, _agy_user(1, 'disabled run'), _agy_run_step(2, 'pytest tests/test_ag_dis.py -q', 'c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    old_ag_ino = os.stat(ag_rot_tr1).st_ino
    ag_rot_tmp = ag_rot_tr1.parent / 'transcript.jsonl.new'
    _append(ag_rot_tmp, _agy_user(1, 'compacted disabled run'), _agy_run_step(2, 'pytest tests/test_ag_dis.py -q', 'c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    os.replace(ag_rot_tmp, ag_rot_tr1)
    assert os.stat(ag_rot_tr1).st_ino != old_ag_ino
    ag_rot_res = _col_agy(_agy_pay(ag_rot_slot, ag_rot_brain), ag_rot_slot, {'schema_version': to.SCHEMA_VERSION, 'inode': old_ag_ino, 'device': os.stat(ag_rot_tr1).st_dev, 'offset': 0, 'disabled_skip_until_offset': 200, 'disabled_scan_incomplete': True, 'disabled_file_size': 200, 'disabled_tail_sha256': 'cafebabe' * 4})
    assert ag_rot_res is not None
    ag_rot_invs, ag_rot_next = ag_rot_res
    assert ag_rot_invs == []
    assert ag_rot_next['disabled_skip_until_offset'] == os.stat(ag_rot_tr1).st_size
    big_failed_env = json.dumps({'isError': True, 'padding': 'x' * 620000, 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(is_new=True))}]})
    assert _parse_ob(big_failed_env) is None
    assert to._parse_valid_binding_json_lines(big_failed_env) is None
    sib_bound_resp = json.dumps({'success': True, 'bound': True, 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 'agent-sibling-b'}})
    parsed_sib_bind = _parse_ob(sib_bound_resp, fallback_csid=CSID, allow_bound_identity=True)
    assert parsed_sib_bind is not None
    assert parsed_sib_bind['client_session_id'] == 'agent-sibling-b'
    assert parsed_sib_bind['_non_binding'] is True
    assert parsed_sib_bind['_explicitly_unproven'] is True
    assert parsed_sib_bind['_bound_ok'] is False
    assert _parse_ob(json.dumps({'success': True, 'bound': True, 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 123}}), fallback_csid=CSID, allow_bound_identity=True) is None
    assert _parse_ob(json.dumps({'success': True, 'bound': True, 'client_session_id': CSID, 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 'agent-sibling-b'}}), fallback_csid=CSID, allow_bound_identity=True) is None
    blank_flood_out = '\n' * 16000 + '1 passed in 0.10s\n'
    t0 = time.perf_counter()
    v_flood = _classify('pytest tests/test_perf.py -q', tmp_path, output=blank_flood_out, slot='codex:r36:perf', cwd='/workspace')
    elapsed_s = time.perf_counter() - t0
    assert v_flood['emit'] == 'test_passed' and v_flood['passed'] == 1
    assert elapsed_s < 0.15, f'expected linear-time summary scan, took {elapsed_s:.3f}s'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" # prod\n') == 'abc'
    assert to._parse_token_from_env_text("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n") == 'abc#123'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="unterminated\n') == ''
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" garbage\n') == ''
    sym_home = tmp_path / 'sym_user_home'
    sym_home.mkdir()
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

def test_codex_home_session_mismatch_and_rejected_bind_handling(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    uuid_b = '22222222-2222-4222-8222-222222222222'
    uuid_c = '33333333-3333-4333-8333-333333333333'
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    host_anchor = sb.current_host_process_anchor()
    c1_slot = 'codex-r37-csid-conflict'
    c1_home = tmp_path / 'r37_c1_home'
    c1_sess = c1_home / '.codex' / 'sessions'
    c1_sess.mkdir(parents=True)
    c1_tx = c1_sess / 'c1.jsonl'
    _append(c1_tx, _cdx_meta(c1_slot, '/workspace'), _cdx_start('t1'), {'type': 'response_item', 'payload': {'type': 'function_call', 'name': 'mcp__unitares-governance__identity', 'arguments': json.dumps({'resume': True}), 'call_id': '2'}}, _cdx_ri(t1_iso, {'type': 'function_call_output', 'call_id': '2', 'output': json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': 'b', 'resumed': True})}), {'type': 'response_item', 'payload': {'type': 'function_call', 'name': 'mcp__unitares-governance__bind_session', 'arguments': json.dumps({'client_session_id': 'a'}), 'call_id': '4'}}, _cdx_ri(t1_iso, {'type': 'function_call_output', 'call_id': '4', 'output': json.dumps({'bound': True, 'success': True, 'agent_uuid': UUID, 'client_session_id': 'a', 'bound_identity': {'agent_uuid': UUID, 'client_session_id': 'b'}})}), _cdx_ev(_cdx_item(c1_slot, 't1', {'type': 'CommandExecution', 'id': 'test-c1', 'status': 'completed', 'command': 'pytest tests/test_api.py', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}), ts=t2_iso))
    os.chmod(c1_tx, 384)
    c1_res = _col_cdx(str(c1_tx), c1_slot, home=c1_home, target_agent_uuid=UUID, target_client_session_id='a')
    assert c1_res is not None
    c1_invs, c1_st = c1_res
    assert c1_invs == []
    assert c1_st['foreign_tainted'] is True
    truncated_err_json = '{"isError": true, "structuredContent": ' + json.dumps(_ok_bind(is_new=True)) + ', "content": [{"type": "text", "text": "truncated mid-string...'
    assert _parse_ob(truncated_err_json) is None
    assert to._parse_valid_binding_json_lines(truncated_err_json) is None
    sp_slot = f'{SLOT}-r37-spill-auth'
    sp_brain, sp_tr = _agy_tr(tmp_path, monkeypatch, sp_slot)
    sp_dir = sp_brain / '.system_generated' / 'steps' / '3'
    sp_dir.mkdir(parents=True)
    sp_file = sp_dir / 'output.txt'
    sp_file.write_text(json.dumps({'isError': True, 'structuredContent': _ok_bind(is_new=True)}), encoding='utf-8')
    os.chmod(sp_file, 384)
    sp_entry = _agy_gen(3, f"The tool's output was truncated. You can find the full output in a file at file://{sp_file}.\n\n" + json.dumps(_ok_bind(is_new=True)))
    assert she._extract_onboard_response_from_generic(sp_entry, str(sp_tr)) is None
    assert to._extract_valid_agy_binding_response(sp_entry, str(sp_tr)) is None
    for mode in ('renumbered', 'stepless_shifted'):
        d3_slot = f'{SLOT}-r37-dis-{mode}'
        _seed_home_slot_cache(tmp_path, d3_slot, bound_at=t0_iso)
        d3_brain, d3_tr = _agy_tr(tmp_path, monkeypatch, d3_slot)
        if mode == 'renumbered':
            _append(d3_tr, _agy_user(1, 'disabled'), _agy_run_step(2, 'pytest tests/test_d3.py -q', 'c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
        else:
            _append(d3_tr, {'type': 'USER_INPUT', 'user_input': 'short'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', _cmd_args('pytest tests/test_d3.py -q'), 'c1')]}, {'type': 'GENERIC', 'status': 'DONE', 'content': f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'})
        d3_payload = _agy_pay_json(d3_slot, d3_brain, ['/workspace'])
        monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
        assert _run_to(d3_payload, d3_slot, 'agy', tmp_path) == 'skip_disabled'
        d3_new = d3_tr.parent / 'transcript.jsonl.rewritten'
        if mode == 'renumbered':
            _append(d3_new, _agy_user(10, 'disabled'), _agy_run_step(11, 'pytest tests/test_d3.py -q', 'c1'), _agy_gen(12, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
        else:
            _append(d3_new, {'type': 'USER_INPUT', 'user_input': 'much longer shifted prefix padding'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', _cmd_args('pytest tests/test_d3.py -q'), 'c1')]}, _agy_gen(None, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
        os.replace(d3_new, d3_tr)
        monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
        d3_posts: list[dict] = []
        assert _run_to(d3_payload, d3_slot, 'agy', tmp_path, posts=d3_posts) == 'skip_nothing_new'
        assert d3_posts == []
        if mode == 'renumbered':
            _append(d3_tr, _agy_user(13, 'enabled turn'), _agy_run_step(14, 'pytest tests/test_d3_after.py -q', 'c2'), _agy_gen(15, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
            assert _run_to(d3_payload, d3_slot, 'agy', tmp_path, posts=d3_posts) == 'sent'
            assert len(d3_posts) == 1 and d3_posts[0]['detail']['targets'] == ['tests/test_d3_after.py']
    p4_slot = f'{SLOT}-r37-pending-rec'
    _seed_home_slot_cache(tmp_path, p4_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t0_iso})
    p4_brain, p4_tr = _agy_tr(tmp_path, monkeypatch, p4_slot)
    p4_args = _fn(UUID, 'explicit')
    _append(p4_tr, _agy_user(1, 'recover now'), _agy_call_step(2, AGY_START, p4_args, 'rec-1'))
    p4_call = _agy_pay(p4_slot, p4_brain, tc=_agy_tc(AGY_START, p4_args, 'rec-1'))
    assert _decide_agy(p4_call)['decision'] == 'allow'
    p4_wrong_parent = _agy_pay(p4_slot, p4_brain, tc=_agy_tc(AGY_START, _fn(uuid_c, 'explicit'), 'rec-1'))
    p4_wrong_out = _decide_agy(p4_wrong_parent)
    assert p4_wrong_out['decision'] == 'deny'
    assert 'does not match the evicted slot owner' in p4_wrong_out['reason']
    assert _recover_status(_agy_pay(p4_slot, p4_brain), tmp_path, p4_slot) == she._RECOVER_INCONCLUSIVE
    monkeypatch.setattr('binding_activity.is_idle', lambda *_a, **_kw: True)
    idle6_slot = f'{SLOT}-r37-idle-unscoped'
    _seed_home_slot_cache(tmp_path, idle6_slot, bound_at=t0_iso)
    idle6_brain, idle6_tr = _agy_tr(tmp_path, monkeypatch, idle6_slot)
    _append(idle6_tr, _agy_user(1, 'unscoped sync on idle'), _agy_call_step(2, AGY_SYNC, {}, 'sy-unscoped'), _agy_gen(3, {'refused': True, 'error_code': 'IDENTITY_REQUIRED'}, t1_iso))
    idle6_ws = tmp_path / 'idle6_ws'
    idle6_ws.mkdir()
    assert _recover_status(_agy_pay(idle6_slot, idle6_brain), idle6_ws, idle6_slot) == she._RECOVER_NONE
    idle6_disk = _read_json(tmp_path / '.unitares' / to._slot_filename(idle6_slot))
    assert idle6_disk.get('prior_process') is not True
    idle5_slot = f'{SLOT}-r37-idle-explicit-evict'
    _seed_home_slot_cache(tmp_path, idle5_slot, bound_at=t0_iso)
    idle5_brain, idle5_tr = _agy_tr(tmp_path, monkeypatch, idle5_slot)
    _append(idle5_tr, _agy_user(1, 'explicit csid on idle'), _agy_call_step(2, AGY_SYNC, {'client_session_id': CSID}, 'sy-exp'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    bad_parent_call = _agy_pay(idle5_slot, idle5_brain, tc=_agy_tc(AGY_START, _fn(uuid_c, 'explicit'), 'm-bad-p'))
    assert _decide_agy(bad_parent_call)['decision'] == 'deny'
    good_parent_call = _agy_pay(idle5_slot, idle5_brain, tc=_agy_tc(AGY_START, _fn(UUID, 'explicit'), 'm-good-p'))
    assert _decide_agy(good_parent_call)['decision'] == 'allow'
    assert uuid_b != uuid_c
    for argv_redir_cmd in (['env', 'bash', '-c', 'OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'], ['env', 'OUT=tests/test_x.py', 'bash', '-c', 'pytest tests/test_a.py 2>$OUT']):
        v_ar = _classify(argv_redir_cmd, tmp_path, slot='codex:r37:argv-redir', cwd='/workspace')
        assert v_ar['emit'] == 'none', f'falsely emitted {argv_redir_cmd}: {v_ar}'

def test_idless_agy_tool_call_matching_and_rejected_onboard_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    uuid_b = '22222222-2222-4222-8222-222222222222'
    csid_b = 'agent-r38-b'
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    t3_iso = '2026-12-25T12:00:02+00:00'
    host_anchor = sb.current_host_process_anchor()
    idless_live_slot = f'{SLOT}-r38-idless-handoff'
    _seed_home_slot_cache(tmp_path, idless_live_slot, bound_at=t0_iso)
    idless_brain, idless_tr = _agy_tr(tmp_path, monkeypatch, idless_live_slot)
    _append(idless_tr, _agy_user(1, 'handoff'), _agy_plan(2, _agy_tc(AGY_START, _fn(UUID, 'explicit')), _agy_tc(AGY_SYNC, {})))
    idless_sync_call = _agy_pay(idless_live_slot, idless_brain, tc=_agy_tc(AGY_SYNC, {}))
    idless_sync_out = _decide_agy(idless_sync_call)
    assert idless_sync_out == {'decision': 'allow'}
    assert 'overwrite' not in idless_sync_out
    idless_rej_slot = f'{SLOT}-r38-idless-rec'
    _seed_home_slot_cache(tmp_path, idless_rej_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t0_iso})
    idless_rej_brain, idless_rej_tr = _agy_tr(tmp_path, monkeypatch, idless_rej_slot)
    _append(idless_rej_tr, _agy_user(1, 'idless recover'), _agy_call_step(2, AGY_START, _fn(UUID, 'explicit')))
    idless_rec_call = _agy_pay(idless_rej_slot, idless_rej_brain, tc=_agy_tc(AGY_START, _fn(UUID, 'explicit')))
    assert _decide_agy(idless_rec_call)['decision'] == 'allow'
    uri_slot = f'{SLOT}-r38-file-uri'
    uri_brain, uri_tr = _agy_tr(tmp_path, monkeypatch, uri_slot)
    uri_entry = _agy_gen(3, {'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'is_new': True, 'workspace': 'file:///workspace/project'}, t1_iso)
    parsed_uri_she = she._extract_onboard_response_from_generic(uri_entry, str(uri_tr))
    parsed_uri_to = to._extract_valid_agy_binding_response(uri_entry, str(uri_tr))
    assert parsed_uri_she is not None and parsed_uri_she['uuid'] == uuid_b
    assert parsed_uri_to is not None and parsed_uri_to['uuid'] == uuid_b
    sp_ref_slot = f'{SLOT}-r38-spilled-refusal'
    _seed_home_slot_cache(tmp_path, sp_ref_slot, bound_at=t0_iso)
    sp_ref_brain, sp_ref_tr = _agy_tr(tmp_path, monkeypatch, sp_ref_slot)
    sp_ref_dir = sp_ref_brain / '.system_generated' / 'steps' / '3'
    sp_ref_dir.mkdir(parents=True)
    sp_ref_file = sp_ref_dir / 'output.txt'
    sp_ref_file.write_text(json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'})), encoding='utf-8')
    os.chmod(sp_ref_file, 384)
    _append(sp_ref_tr, _agy_user(1, 'spilled refusal'), _agy_call_step(2, AGY_SYNC, {}, 'sy-sp'), _agy_gen(3, f"The tool's output was truncated. You can find the full output in a file at file://{sp_ref_file}.", t1_iso), _agy_run_step(4, 'pytest tests/test_sp_ref.py -q', 'c-sp'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    _rec_inj(sp_ref_slot, 'sy-sp')
    sp_ref_payload = _agy_pay(sp_ref_slot, sp_ref_brain, ['/workspace'])
    sp_ref_col = _col_agy(sp_ref_payload, sp_ref_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert sp_ref_col is not None
    sp_ref_invs, sp_ref_st = sp_ref_col
    assert sp_ref_invs == []
    assert sp_ref_st['foreign_tainted'] is True
    assert sp_ref_st['seen_bound_uuid'].endswith('|evicted')
    sp_ref_ws = tmp_path / 'sp_ref_ws'
    sp_ref_ws.mkdir()
    assert _recover_status(sp_ref_payload, sp_ref_ws, sp_ref_slot) == she._RECOVER_COMMITTED
    sp_ref_disk = _read_json(tmp_path / '.unitares' / to._slot_filename(sp_ref_slot))
    assert sp_ref_disk['prior_process'] is True and sp_ref_disk['prior_process_reason'] == 'server_rejected'
    strong_obj = {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}
    weak_obj = {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': {'tier': 'weak', 'caller_proven': False, 'proof_origin': 'server_inferred'}}
    for first_o, second_o in ((strong_obj, weak_obj), (weak_obj, strong_obj)):
        merged_text = f'{json.dumps(first_o)}\n{json.dumps(second_o)}'
        m_she = _parse_ob(merged_text)
        m_to = to._parse_valid_binding_json_lines(merged_text, tool_hint='identity')
        assert m_she is not None and m_she['_explicitly_unproven'] is True and (m_she['_server_proven_identity'] is False)
        assert m_to is not None and m_to['_explicitly_unproven'] is True and (m_to['_server_proven_identity'] is False)
        _, aft_taint, aft_seen, aft_conf = to._apply_slot_binding_event(m_to, tool='identity', prior_seen_uuid=f'{UUID}:{CSID}|evicted', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True, legacy_identity_resume=True)
        assert aft_taint is True and aft_conf is False and aft_seen.endswith('|evicted')
    c5_slot = 'codex-r38-evict-under-foreign'
    c5_home = tmp_path / 'r38_c5_home'
    c5_sess = c5_home / '.codex' / 'sessions'
    c5_sess.mkdir(parents=True)
    c5_tx = c5_sess / 'c5.jsonl'
    _append(c5_tx, _cdx_meta(c5_slot, '/workspace'), _cdx_start('t-c5'), {'type': 'response_item', 'payload': {'type': 'function_call', 'name': 'mcp__unitares-governance__start_session', 'arguments': json.dumps(_fn()), 'call_id': 'm-b'}}, _cdx_ri(t1_iso, {'type': 'function_call_output', 'call_id': 'm-b', 'output': json.dumps(_ok_bind(uuid_b, csid_b, is_new=True))}), {'type': 'response_item', 'payload': {'type': 'function_call', 'name': 'mcp__unitares-governance__sync_state', 'arguments': json.dumps({'client_session_id': CSID}), 'call_id': 'rej-a'}}, _cdx_ri(t2_iso, {'type': 'function_call_output', 'call_id': 'rej-a', 'output': json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))}), {'type': 'response_item', 'payload': {'type': 'function_call', 'name': 'mcp__unitares-governance__identity', 'arguments': json.dumps({'resume': True}), 'call_id': 'echo-a'}}, _cdx_ri(t2_iso, {'type': 'function_call_output', 'call_id': 'echo-a', 'output': json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True})}), _cdx_ev(_cdx_item(c5_slot, 't-c5', {'type': 'CommandExecution', 'id': 'cmd-c5', 'status': 'completed', 'command': 'pytest tests/test_c5.py', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}), ts=t3_iso))
    os.chmod(c5_tx, 384)
    c5_res = _col_cdx(str(c5_tx), c5_slot, home=c5_home, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert c5_res is not None
    c5_invs, c5_st = c5_res
    assert c5_invs == []
    assert c5_st['foreign_tainted'] is True and c5_st['seen_bound_uuid'].endswith('|evicted')
    fb6_slot = f'{SLOT}-r38-fb-cutoff'
    fb6_brain, fb6_tr = _agy_tr(tmp_path, monkeypatch, fb6_slot)
    _append(fb6_tr, _agy_user(1, 'old bind and refusal before T3'), _agy_call_step(2, AGY_BIND, {'client_session_id': CSID}, 'b-t1'), _agy_gen(3, {'success': True, 'bound': True, 'agent_uuid': UUID}, t1_iso), _agy_call_step(4, AGY_SYNC, {}, 's-t2'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t2_iso))
    fb6_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(fb6_slot, fb6_brain))
    t3_cache = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': fb6_slot, 'bound_at': t3_iso}
    assert _res_agy(fb6_info.candidates, fb6_slot, current=t3_cache, inherited=False, refusal_steps=fb6_info.refusal_steps)[0] is None
    rep7_slot = f'{SLOT}-r38-repeat-after-enable'
    _seed_home_slot_cache(tmp_path, rep7_slot, bound_at=t0_iso)
    rep7_brain, rep7_tr = _agy_tr(tmp_path, monkeypatch, rep7_slot)
    same_out = 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'
    _append(rep7_tr, _agy_user(1, 'disabled run'), _agy_run_step(2, 'pytest tests/test_rep.py -q', 'c-dis'), {'step_index': 3, 'type': 'GENERIC', 'status': 'DONE', 'created_at': t1_iso, 'completed_at': t1_iso, 'content': same_out})
    rep7_payload = _agy_pay_json(rep7_slot, rep7_brain, ['/workspace'])
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(rep7_payload, rep7_slot, 'agy', tmp_path) == 'skip_disabled'
    _append(rep7_tr, _agy_user(4, 'enabled repeat'), _agy_run_step(5, 'pytest tests/test_rep.py -q', 'c-en'), {'step_index': 6, 'type': 'GENERIC', 'status': 'DONE', 'created_at': t2_iso, 'completed_at': t2_iso, 'content': same_out})
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    rep7_posts: list[dict] = []
    assert _run_to(rep7_payload, rep7_slot, 'agy', tmp_path, posts=rep7_posts) == 'sent'
    assert len(rep7_posts) == 1 and rep7_posts[0]['detail']['targets'] == ['tests/test_rep.py']

def test_csid_mismatch_rejection_and_cache_owner_verification(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    uuid_b = '22222222-2222-4222-8222-222222222222'
    csid_b = 'agent-r39-b'
    csid_c = 'agent-r39-c'
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    t3_iso = '2026-12-25T12:00:02+00:00'
    host_anchor = sb.current_host_process_anchor()
    ch_slot = f'{SLOT}-r39-cross-host-id'
    mismatched_rej = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': 'pid:999999:other-host', 'rejected_at': t0_iso, 'schema_version': 2, 'slot': ch_slot}
    _seed_home_slot_cache(tmp_path, ch_slot, extra=mismatched_rej)
    ch_brain, _ = _agy_tr(tmp_path, monkeypatch, ch_slot)
    ch_base = _agy_pay(ch_slot, ch_brain)
    for id_tc in (_agy_tc(AGY_ID, {}), _agy_tc(AGY_ID, _fn()), _agy_tc(AGY_USE, {'tool_name': 'identity', 'arguments': {}}), _agy_tc(AGY_USE, {'tool_name': 'identity', 'arguments': _fn()})):
        ch_payload = {**ch_base, 'toolCall': id_tc}
        assert _decide_agy(ch_payload)['decision'] == 'deny'
    fk_id_created = _parse_ob(json.dumps({'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_status': 'created'}))
    assert fk_id_created is not None
    fk_id_created['_step_bound_at'] = t1_iso
    assert _res_agy([(fk_id_created, {'tool': 'identity'})], ch_slot, current=mismatched_rej, inherited=True)[0] is None
    ip_slot = f'{SLOT}-r39-inplace-rewrite'
    _seed_home_slot_cache(tmp_path, ip_slot, bound_at=t0_iso)
    ip_brain, ip_tr = _agy_tr(tmp_path, monkeypatch, ip_slot)
    _append(ip_tr, _agy_user(1, 'short'), _agy_run_step(2, 'pytest tests/test_ip_dis.py -q', 'c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    orig_ino = os.stat(ip_tr).st_ino
    ip_payload = _agy_pay_json(ip_slot, ip_brain, ['/workspace'])
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(ip_payload, ip_slot, 'agy', tmp_path) == 'skip_disabled'
    rewritten_lines = [json.dumps(_agy_user(1, 'p' * 1024)), json.dumps(_agy_run_step(2, 'pytest tests/test_ip_dis.py -q', 'c1')), json.dumps(_agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))]
    with open(ip_tr, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(rewritten_lines) + '\n')
    assert os.stat(ip_tr).st_ino == orig_ino
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    ip_posts: list[dict] = []
    assert _run_to(ip_payload, ip_slot, 'agy', tmp_path, posts=ip_posts) == 'skip_nothing_new'
    assert ip_posts == []
    unproven_bind_echo = to._parse_valid_binding_json_lines(json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID}), fallback_csid=CSID, tool_hint='bind_session')
    assert unproven_bind_echo is not None and unproven_bind_echo['_bound_ok'] is False
    _, ub_taint, ub_seen, ub_conf = to._apply_slot_binding_event(unproven_bind_echo, tool='bind_session', prior_seen_uuid=f'{UUID}:{CSID}|evicted', target_agent_uuid=UUID, target_client_session_id=CSID, prior_tainted=True)
    assert ub_taint is True and ub_conf is False and ub_seen.endswith('|evicted')
    quoted_refusal = json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))
    ssm_slot = f'{SLOT}-r39-ssm-quote'
    _seed_home_slot_cache(tmp_path, ssm_slot, bound_at=t0_iso)
    ssm_brain, ssm_tr = _agy_tr(tmp_path, monkeypatch, ssm_slot)
    ssm_mcp_resp = json.dumps({'content': [{'type': 'text', 'text': json.dumps({'success': True, 'results': [{'summary': 'past note', 'content': quoted_refusal, 'text': quoted_refusal}], 'result': {'detail': quoted_refusal}})}]})
    _append(ssm_tr, _agy_user(1, 'search memory'), _agy_call_step(2, 'mcp_unitares-governance_search_shared_memory', {'query': 'stale'}, 'ssm-1'), _agy_gen(3, ssm_mcp_resp, t1_iso), _agy_run_step(4, 'pytest tests/test_after_ssm.py -q', 'c-ssm'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ssm_payload = _agy_pay(ssm_slot, ssm_brain, ['/workspace'])
    ssm_ws = tmp_path / 'ssm_ws'
    ssm_ws.mkdir()
    assert _recover_status(ssm_payload, ssm_ws, ssm_slot) == she._RECOVER_NONE
    ssm_col = _col_agy(ssm_payload, ssm_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert ssm_col is not None and len(ssm_col[0]) == 1 and (ssm_col[1]['foreign_tainted'] is False)
    rot5_slot = f'{SLOT}-r39-rot-replay'
    rot5_brain, rot5_tr = _agy_tr(tmp_path, monkeypatch, rot5_slot)
    _append(rot5_tr, _agy_user(1, 'rotate, reject, recover'), _agy_call_step(2, AGY_BIND, {'client_session_id': csid_b}, 'r1'), _agy_gen(3, {'success': True, 'bound': True, 'agent_uuid': UUID, 'client_session_id': csid_b}, t1_iso), _agy_call_step(4, AGY_SYNC, {}, 'sy-r'), _agy_gen(5, quoted_refusal, t2_iso))
    _rec_inj(rot5_slot, 'sy-r', csid=csid_b)
    rot5_info_partial = she._inspect_current_turn_agy_onboards_internal(_agy_pay(rot5_slot, rot5_brain))
    newer_t3_cache = {'uuid': UUID, 'client_session_id': csid_c, 'prior_process': False, 'slot': rot5_slot, 'bound_at': t3_iso, 'eviction_seq': 1}
    assert _res_agy(rot5_info_partial.candidates, rot5_slot, current=newer_t3_cache, inherited=False, refusal_steps=rot5_info_partial.refusal_steps)[0] is None
    _append(rot5_tr, _agy_call_step(6, AGY_BIND, {'client_session_id': csid_c}, 'r3'), _agy_gen(7, {'success': True, 'bound': True, 'agent_uuid': UUID, 'client_session_id': csid_c}, t2_iso))
    rot5_info_full = she._inspect_current_turn_agy_onboards_internal(_agy_pay(rot5_slot, rot5_brain))
    first_commit, _ = _res_agy(rot5_info_full.candidates, rot5_slot, current={'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': rot5_slot, 'bound_at': t0_iso}, inherited=False, refusal_steps=rot5_info_full.refusal_steps)
    assert first_commit is not None and first_commit['client_session_id'] == csid_c and (first_commit['eviction_seq'] == 1)
    replay_commit, replay_matched = _res_agy(rot5_info_full.candidates, rot5_slot, current=first_commit, inherited=False, refusal_steps=rot5_info_full.refusal_steps)
    assert replay_commit is None and replay_matched is True
    us_slot = f'{SLOT}-r39-unreadable-spill'
    us_brain, us_tr = _agy_tr(tmp_path, monkeypatch, us_slot)
    missing_spill = us_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    us_first_call = _agy_pay(us_slot, us_brain, tc=_agy_tc(AGY_START, _fn(), 'm-sp-1'))
    assert _decide_agy(us_first_call)['decision'] == 'allow'
    _append(us_tr, _agy_user(1, 'mint with missing spill'), _agy_call_step(2, AGY_START, _fn(), 'm-sp-1'), _agy_gen(3, f"The tool's output was truncated. You can find the full output in a file at file://{missing_spill}.", t1_iso))
    us_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(us_slot, us_brain))
    assert us_info.corrupt_or_gapped is True and us_info.failed_attempts == []
    us_second_call = _agy_pay(us_slot, us_brain, tc=_agy_tc(AGY_START, _fn(), 'm-sp-2'))
    assert _decide_agy(us_second_call)['decision'] == 'deny'
    sb7_slot = f'{SLOT}-r39-same-batch-reconfirm'
    sb7_brain, sb7_tr = _agy_tr(tmp_path, monkeypatch, sb7_slot)
    _append(sb7_tr, _agy_user(1, 'same batch reconfirm + sync'), _agy_plan(2, _agy_tc(AGY_ID, {'client_session_id': CSID}, 'id-a'), _agy_tc(AGY_SYNC, {}, 'sy-a')), _agy_gen(3, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}, t1_iso), _agy_gen(4, quoted_refusal, t1_iso))
    sb7_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(sb7_slot, sb7_brain))
    sb7_res, sb7_matched = _res_agy(sb7_info.candidates, sb7_slot, current={'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'slot': sb7_slot, 'bound_at': t0_iso}, inherited=False, refusal_steps=sb7_info.refusal_steps)
    assert sb7_res is None and sb7_matched is True
    assert host_anchor

def test_partial_eof_transcript_tail_and_pytest_ini_override_flags(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    from _session_lookup import _extract_slot
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    t0_iso = '2026-12-25T11:59:00+00:00'
    t1_iso = '2026-12-25T12:00:00+00:00'
    t2_iso = '2026-12-25T12:00:01+00:00'
    pe_slot = f'{SLOT}-r40-partial-eof'
    _seed_home_slot_cache(tmp_path, pe_slot, bound_at=t0_iso)
    pe_brain, pe_tr = _agy_tr(tmp_path, monkeypatch, pe_slot)
    _append(pe_tr, _agy_user(1, 'partial'), _agy_call_step(2, AGY_SYNC, {}, 'sy-p'))
    with open(pe_tr, 'ab') as fh:
        fh.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
    pe_call = _agy_pay(pe_slot, pe_brain, tc=_agy_tc(AGY_SYNC, {}))
    pe_out = _decide_agy(pe_call)
    assert pe_out == {'decision': 'allow'} and 'overwrite' not in pe_out
    for ini_cmd in ('pytest -o log_file=tests/test_log.py tests/test_a.py', 'pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
        v_ini = _classify(ini_cmd, tmp_path, slot='codex:r40:ini-write', cwd='/workspace')
        assert v_ini['emit'] == 'none', f'falsely emitted {ini_cmd}: {v_ini}'
    raw_dot_cid = 'session.123'
    canon_dot_slot = _extract_slot(json.dumps({'conversationId': raw_dot_cid}))
    assert canon_dot_slot == 'session_123'
    _seed_home_slot_cache(tmp_path, canon_dot_slot, bound_at=t0_iso)
    dot_brain, dot_tr = _agy_tr(tmp_path, monkeypatch, raw_dot_cid)
    _append(dot_tr, _agy_user(1, 'punctuated cid'), _agy_run_step(2, 'pytest tests/test_dot_slot.py -q', 'c-dot'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    dot_posts: list[dict] = []
    assert _run_to(_agy_pay(raw_dot_cid, dot_brain, ['/workspace']), canon_dot_slot, 'agy', tmp_path, posts=dot_posts) == 'sent'
    assert len(dot_posts) == 1 and dot_posts[0]['detail']['targets'] == ['tests/test_dot_slot.py']
    gap_slot = f'{SLOT}-r40-step-gap'
    _seed_home_slot_cache(tmp_path, gap_slot, bound_at=t0_iso)
    gap_brain, gap_tr = _agy_tr(tmp_path, monkeypatch, gap_slot)
    _append(gap_tr, _agy_user(1, 'turn 1 clean'), _agy_run_step(2, 'pytest tests/test_t1.py -q', 'c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    gap_payload = _agy_pay_json(gap_slot, gap_brain, ['/workspace'])
    gap_posts: list[dict] = []
    assert _run_to(gap_payload, gap_slot, 'agy', tmp_path, posts=gap_posts) == 'sent'
    assert len(gap_posts) == 1
    _append(gap_tr, _agy_user(4, 'turn 2 gapped'), _agy_run_step(6, 'pytest tests/test_t2_gapped.py -q', 'c2'), _agy_gen(7, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(gap_payload, gap_slot, 'agy', tmp_path, posts=gap_posts) == 'skip_nothing_new'
    _append(gap_tr, _agy_user(8, 'turn 3 clean'), _agy_run_step(9, 'pytest tests/test_t3_clean.py -q', 'c3'), _agy_gen(10, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(gap_payload, gap_slot, 'agy', tmp_path, posts=gap_posts) == 'sent'
    assert [p['detail']['targets'] for p in gap_posts] == [['tests/test_t1.py'], ['tests/test_t3_clean.py']]
    mw_slot = f'{SLOT}-r40-multi-ws'
    _seed_home_slot_cache(tmp_path, mw_slot, bound_at=t0_iso)
    mw_brain, mw_tr = _agy_tr(tmp_path, monkeypatch, mw_slot)
    _append(mw_tr, _agy_user(1, 'multi ws'), _agy_run_step(2, '.venv/bin/pytest tests/test_mw.py -q', 'c-mw'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    mw_posts: list[dict] = []
    assert _run_to(_agy_pay(mw_slot, mw_brain, ['/tmp/x', '/repo']), mw_slot, 'agy', tmp_path, posts=mw_posts) == 'withheld'
    assert mw_posts == []
    ro_sp_slot = f'{SLOT}-r40-ro-spill'
    _seed_home_slot_cache(tmp_path, ro_sp_slot, bound_at=t0_iso)
    ro_sp_brain, ro_sp_tr = _agy_tr(tmp_path, monkeypatch, ro_sp_slot)
    missing_ro = ro_sp_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    _append(ro_sp_tr, _agy_user(1, 'search spill'), _agy_call_step(2, 'mcp_unitares-governance_search_shared_memory', {'query': 'q'}, 'ssm'), _agy_gen(3, f"The tool's output was truncated. You can find the full output in a file at file://{missing_ro}.", t1_iso), _agy_run_step(4, 'pytest tests/test_after_ro_spill.py -q', 'c-ro'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ro_col = _col_agy(_agy_pay(ro_sp_slot, ro_sp_brain, ['/workspace']), ro_sp_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert ro_col is not None and len(ro_col[0]) == 1 and (ro_col[1]['foreign_tainted'] is False)
    monkeypatch.setattr(to, 'MAX_WITHHELD_LEDGER_BYTES', 128)
    w_path = to._analysis_dir(tmp_path) / 'outcome-tracker-withheld.jsonl'
    for idx_w in range(4):
        to._append_withheld_ledger(home=tmp_path, agent_uuid=UUID, host='codex', verdict={'runner': 'pytest', 'kind': 'ambiguous_compound', 'suppress_reason': f'r-{idx_w}', 'targets': []})
    assert w_path.exists() and Path(f'{w_path}.1').exists()

def test_split_onboard_steps_and_microsecond_timestamp_ordering(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from contextlib import contextmanager
    import binding_activity as ba
    from _session_lookup import resolve_proof_session_file
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_whole = _iso_ago(now_dt, 20)
    t1_micro_late = (now_dt - timedelta(seconds=20)).replace(microsecond=960000).isoformat()
    t2_iso = _iso_ago(now_dt, 10)
    uuid_b = '91919191-1111-4222-8333-919191919191'
    sp_ob_slot = f'{SLOT}-r41-spill-ob'
    _seed_home_slot_cache(tmp_path, sp_ob_slot, bound_at=t0_iso)
    sp_ob_brain, sp_ob_tr = _agy_tr(tmp_path, monkeypatch, sp_ob_slot)
    missing_ob = sp_ob_brain / '.system_generated' / 'steps' / '3' / 'output.txt'
    _append(sp_ob_tr, _agy_user(1, 'switch'), _agy_call_step(2, AGY_START, _fn(UUID, 'explicit'), 'm-sp'), _agy_gen(3, f"The tool's output was truncated. You can find the full output in a file at file://{missing_ob}.", t1_whole), _agy_run_step(4, 'pytest tests/test_after_unreadable_ob.py -q', 'c-sp'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    sp_col = _col_agy(_agy_pay(sp_ob_slot, sp_ob_brain, ['/workspace']), sp_ob_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert sp_col is not None and sp_col[0] == [] and (sp_col[1]['foreign_tainted'] is True)
    rej_late = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t1_micro_late, 'schema_version': 2, 'slot': SLOT}
    fb_bind = _parse_ob(json.dumps({'success': True, 'bound': True, 'agent_uuid': UUID}), fallback_csid=CSID, allow_bound_identity=True)
    assert fb_bind is not None
    fb_bind['_step_bound_at'] = t1_whole
    fb_bind['_trusted_transcript'] = True
    fb_bind['_slot_bound_transcript'] = True
    assert _res_agy([(fb_bind, {'tool': 'bind_session'})], SLOT, current=rej_late, inherited=True)[0] is None
    in_turn_ref = [{'turn_seq': 1, 'batch_id': 1, 'objs': [_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'})], 'explicit_sent_csid': CSID, 'auto_injects_csid': False, 'step_at': t1_micro_late}]
    fb_in_turn = {**fb_bind, '_turn_seq': 2, '_batch_id': 2}
    live_cur = {'uuid': UUID, 'client_session_id': CSID, 'prior_process': False, 'schema_version': 2, 'slot': SLOT, 'bound_at': t0_iso}
    in_turn_ok, _ = _res_agy([(fb_in_turn, {'tool': 'bind_session'})], SLOT, current=live_cur, inherited=False, refusal_steps=in_turn_ref)
    assert in_turn_ok is not None and in_turn_ok['prior_process'] is False
    contradictory_mcp = json.dumps({'structuredContent': {'success': True, 'agent_uuid': uuid_b, 'credentials_withheld': True, 'client_session_id': None}, 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(is_new=True))}]})
    assert _parse_ob(contradictory_mcp) is None
    assert to._parse_valid_binding_json_lines(contradictory_mcp, tool_hint='start_session') is None
    same_uuid_withheld = json.dumps({'structuredContent': {'success': True, 'agent_uuid': UUID, 'credentials_withheld': True, 'client_session_id': None}, 'content': [{'type': 'text', 'text': json.dumps(_ok_bind(is_new=True))}]})
    parsed_wh = _parse_ob(same_uuid_withheld)
    assert parsed_wh is not None and parsed_wh['_non_binding'] is True and (parsed_wh['_positive_mint'] is False)
    parsed_wh_to = to._parse_valid_binding_json_lines(same_uuid_withheld, tool_hint='start_session')
    assert parsed_wh_to is not None and parsed_wh_to['_non_binding'] is True and (parsed_wh_to['_positive_mint'] is False)
    idle_re_slot = f'{SLOT}-r41-idle-rebind'
    idle_re_ws = tmp_path / 'idle_re_ws'
    idle_re_ws.mkdir()
    _seed_home_slot_cache(tmp_path, idle_re_slot, bound_at=t0_iso)
    act_p = tmp_path / '.unitares' / 'binding-activity' / f'{idle_re_slot}.json'
    act_p.parent.mkdir(parents=True, exist_ok=True)
    act_p.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'last_active': 1.0}), encoding='utf-8')
    os.utime(tmp_path / '.unitares' / to._slot_filename(idle_re_slot), (1.0, 1.0))
    proof_f = resolve_proof_session_file(idle_re_slot)
    assert proof_f is not None and ba.is_idle(proof_f, idle_re_slot, UUID, CSID) is True
    idle_brain, idle_tr = _agy_tr(tmp_path, monkeypatch, idle_re_slot)
    _append(idle_tr, _agy_user(1, 'resume idle'), _agy_call_step(2, AGY_BIND, {'client_session_id': CSID}, 'bs-idle'), _agy_gen(3, {'success': True, 'bound': True, 'agent_uuid': UUID}, t1_whole))
    idle_cws = _agy_pay(idle_re_slot, idle_brain, tc=_agy_tc(AGY_CWS, {}, 'cws-idle'))
    dec_idle_re = _decide_agy(idle_cws)
    assert dec_idle_re['decision'] == 'allow' and dec_idle_re['overwrite']['client_session_id'] == CSID
    assert _recover_status(idle_cws, idle_re_ws, idle_re_slot) == she._RECOVER_COMMITTED
    assert ba.is_idle(proof_f, idle_re_slot, UUID, CSID) is False
    rw_slot = f'{SLOT}-r41-samesize-rw'
    rw_brain, rw_tr = _agy_tr(tmp_path, monkeypatch, rw_slot)

    def _agy_turn_rows(step0: int, tag: str) -> list[dict]:
        return [{'step_index': step0, 'type': 'USER_INPUT', 'user_input': f't-{tag}'}, {'step_index': step0 + 1, 'type': 'PLANNER_RESPONSE', 'tool_calls': [{'id': f'c-{tag}', 'name': 'run_command', 'args': {'CommandLine': f'pytest tests/test_{tag}.py -q'}}]}, {'step_index': step0 + 2, 'type': 'GENERIC', 'status': 'DONE', 'content': f'Created At: {t1_whole}\nCompleted At: {t1_whole}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}]
    rw_payload = _agy_pay(rw_slot, rw_brain, ['/workspace'])
    rw_tr.write_text(''.join((json.dumps(r) + '\n' for r in _agy_turn_rows(1, 'a'))), encoding='utf-8')
    os.chmod(rw_tr, 384)
    _, st_rw_a = _col_agy(rw_payload, rw_slot, target_agent_uuid=UUID, target_client_session_id=CSID, skip_watermark_only=True)
    rw_tr.write_text(''.join((json.dumps(r) + '\n' for r in _agy_turn_rows(1, 'b'))), encoding='utf-8')
    invs_rw_b, st_rw_b = _col_agy(rw_payload, rw_slot, st_rw_a, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_rw_b == []
    _append(rw_tr, *_agy_turn_rows(4, 'c'))
    invs_rw_c, _ = _col_agy(rw_payload, rw_slot, st_rw_b, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in invs_rw_c] == [['tests/test_c.py']]
    cdx_rw_tr = _codex_rollout_path(tmp_path, 'rollout-r41-samesize.jsonl')
    cdx_rw_tr.parent.mkdir(parents=True, exist_ok=True)

    def _cdx_rows(tag: str) -> list[dict]:
        c = _codex_cmd(f'id-{tag}', f'pytest tests/test_{tag}.py -q', code=0, output='1 passed in 0.1s\n', thread_id=rw_slot, timestamp=t1_whole)
        c['payload']['turn_id'] = f'turn-{tag}'
        return [{'type': 'session_meta', 'payload': {'id': rw_slot, 'cwd': '/workspace'}}, {'type': 'event_msg', 'payload': {'type': 'task_started', 'turn_id': f'turn-{tag}'}}, c]
    cdx_rw_tr.write_text(''.join((json.dumps(r) + '\n' for r in _cdx_rows('a'))), encoding='utf-8')
    os.chmod(cdx_rw_tr, 384)
    _, st_cdx_a = _col_cdx(str(cdx_rw_tr), rw_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, skip_watermark_only=True)
    cdx_rw_tr.write_text(''.join((json.dumps(r) + '\n' for r in _cdx_rows('b'))), encoding='utf-8')
    invs_cdx_b, st_cdx_b = _col_cdx(str(cdx_rw_tr), rw_slot, st_cdx_a, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert invs_cdx_b == []
    c_end = _cdx_cmd('id-c', 'pytest tests/test_c.py -q', rw_slot, t2_iso)
    c_end['payload']['turn_id'] = 'turn-c'
    _append(cdx_rw_tr, _cdx_start('turn-c'), c_end)
    invs_cdx_c, _ = _col_cdx(str(cdx_rw_tr), rw_slot, st_cdx_b, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in invs_cdx_c] == [['tests/test_c.py']]
    for ambig_cmd in ("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'", 'pytest tests/test_a.py <<EOF\nunterminated', "pytest tests/test_a.py -k 'unclosed_quote", 'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
        meta_amb = to.extract_command_metadata(ambig_cmd, cwd='/workspace', require_cwd_for_scope=True)
        assert meta_amb['ambiguous_shell'] is True
        v_amb = _classify(meta_amb, tmp_path, slot=SLOT)
        assert v_amb['emit'] == 'none'
    wh_slot = f'{SLOT}-r41-withheld-inj'
    wh_ws = tmp_path / 'wh_ws'
    wh_ws.mkdir()
    _seed_home_slot_cache(tmp_path, wh_slot, bound_at=t0_iso)
    wh_brain, wh_tr = _agy_tr(tmp_path, monkeypatch, wh_slot)
    _append(wh_tr, _agy_user(1, 'work'), _agy_call_step(2, AGY_CWS, {}, 'cws-wh'))
    with wh_tr.open('ab') as fh:
        fh.write(b'{"type":"GENERIC","step_index":3')
    wh_pre_payload = _agy_pay(wh_slot, wh_brain, tc=_agy_tc(AGY_CWS, {}, 'cws-wh'))
    assert _decide_agy(wh_pre_payload) == {'decision': 'allow'}
    wh_tr.write_text('', encoding='utf-8')
    compact_unbound = json.dumps({'success': True, 'tool': 'check_working_state', 'identity_status': 'unbound', 'state_summary': {'status': '⚪ unbound'}, 'next_action': {'tool': 'start_session', 'note': 'No active agent owns this client_session_id.'}})
    _append(wh_tr, _agy_user(1, 'work'), _agy_call_step(2, AGY_CWS, {}, 'cws-wh'), _agy_gen(3, compact_unbound, t1_whole), _agy_run_step(4, 'pytest tests/test_wh_live.py -q', 'c-wh'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    wh_stop_payload = _agy_pay(wh_slot, wh_brain, ['/workspace'])
    assert _recover_status(wh_stop_payload, wh_ws, wh_slot) == she._RECOVER_NONE
    wh_col = _col_agy(wh_stop_payload, wh_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert wh_col is not None and len(wh_col[0]) == 1 and (wh_col[1]['foreign_tainted'] is False)
    inj_ok_call = _agy_pay(wh_slot, wh_brain, tc=_agy_tc(AGY_CWS, {}, 'cws-inj'))
    assert _decide_agy(inj_ok_call)['overwrite']['client_session_id'] == CSID
    _append(wh_tr, _agy_call_step(6, AGY_CWS, {}, 'cws-inj'), _agy_gen(7, compact_unbound, t2_iso))
    assert _recover_status(wh_stop_payload, wh_ws, wh_slot) == she._RECOVER_COMMITTED
    wh_disk = _read_json(tmp_path / '.unitares' / to._slot_filename(wh_slot))
    assert wh_disk['prior_process'] is True and wh_disk['prior_process_reason'] == 'server_rejected'
    raw_dot_cid = 'session.r41.dot'
    canon_dot_slot = 'session_r41_dot'
    _seed_home_slot_cache(tmp_path, canon_dot_slot, bound_at=t0_iso)
    dot_brain, dot_tr = _agy_tr(tmp_path, monkeypatch, raw_dot_cid)
    _append(dot_tr, *_agy_turn_rows(1, 'dis_dot'))
    dot_payload = _agy_pay_json(raw_dot_cid, dot_brain, ['/workspace'])
    real_st_lock = to._state_lock

    @contextmanager
    def _contended_lock(*_a, **_kw):
        raise TimeoutError('lock busy')
        yield
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    monkeypatch.setattr(to, '_state_lock', _contended_lock)
    assert _run_to(dot_payload, canon_dot_slot, 'agy', tmp_path) == 'skip_disabled'
    monkeypatch.setattr(to, '_state_lock', real_st_lock)
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    _append(dot_tr, *_agy_turn_rows(4, 'en_dot'))
    dot_posts: list[dict] = []
    assert _run_to(dot_payload, canon_dot_slot, 'agy', tmp_path, posts=dot_posts) == 'sent'
    assert [p['detail']['targets'] for p in dot_posts] == [['tests/test_en_dot.py']]

def test_stale_pretool_injection_expiry_and_subsecond_ordering(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import time as _time
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_early_sub = (now_dt - timedelta(seconds=20)).replace(microsecond=10000).isoformat()
    t1_late_sub = (now_dt - timedelta(seconds=20)).replace(microsecond=900000).isoformat()
    t2_iso = _iso_ago(now_dt, 10)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = '92929292-1111-4222-8333-929292929292'
    csid_b = 'agent-r42-b'
    stale_inj = tmp_path / '.unitares' / '.agy-pretool-inject-stale_old.json'
    stale_inj.parent.mkdir(parents=True, exist_ok=True)
    stale_inj.write_text(json.dumps({'schema_version': 1, 'slot': 'stale_old', 'records': []}), encoding='utf-8')
    os.chmod(stale_inj, 384)
    old_mtime = _time.time() - (she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S + 120.0)
    os.utime(stale_inj, (old_mtime, old_mtime))
    _rec_inj(SLOT, 'sweep-trigger')
    assert not stale_inj.exists()
    an_dir = to._analysis_dir(tmp_path)
    an_dir.mkdir(parents=True, exist_ok=True)
    stale_led = an_dir / 'test-ledger-deadbeef0000.json'
    stale_led.write_text(json.dumps({'scope:old': 1.0}), encoding='utf-8')
    os.chmod(stale_led, 384)
    old_led_t = _time.time() - (to.RESOLUTION_WINDOW_S + 120.0)
    os.utime(stale_led, (old_led_t, old_led_t))
    active_led = to._resolution_ledger_path(an_dir, 'active-scope')
    to._save_resolution_ledger(active_led, {'scope:live': _time.time()})
    assert not stale_led.exists() and active_led.exists()
    to._save_resolution_ledger(active_led, {})
    assert not active_led.exists()
    pin_slot = f'{SLOT}-r42-pin'
    pin_brain, pin_tr = _agy_tr(tmp_path, monkeypatch, pin_slot)
    _append(pin_tr, _agy_user(1, 'long turn'), _agy_call_step(2, AGY_START, _fn(), 'm-a'), _agy_gen(3, _ok_bind(is_new=True), t0_iso), _agy_call_step(4, AGY_SYNC, {}, 's-rej'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_early_sub), _agy_call_step(6, AGY_START, _fn(), 'm-b'), _agy_gen(7, _ok_bind(uuid_b, csid_b, is_new=True), t2_iso))
    _rec_inj(pin_slot, 's-rej')
    pin_payload = _agy_pay(pin_slot, pin_brain)
    first_info = she._inspect_current_turn_agy_onboards_internal(pin_payload)
    first_chosen, _ = _res_agy(first_info.candidates, pin_slot, current={}, inherited=True, refusal_steps=first_info.refusal_steps)
    assert first_chosen is not None and first_chosen['uuid'] == uuid_b
    for idx_flood in range(80):
        _rec_inj(pin_slot, f'later-{idx_flood}', csid=csid_b)
    pin_file = she._agy_pretool_inject_path(pin_slot)
    pin_data = _read_json(pin_file)
    for rec in pin_data['records']:
        if rec.get('call_id') == 's-rej':
            rec['ts'] = _time.time() - 5000.0
    pin_file.write_text(json.dumps(pin_data), encoding='utf-8')
    os.chmod(pin_file, 384)
    second_info = she._inspect_current_turn_agy_onboards_internal(pin_payload)
    second_chosen, _ = _res_agy(second_info.candidates, pin_slot, current={}, inherited=True, refusal_steps=second_info.refusal_steps)
    assert second_chosen is not None and second_chosen['uuid'] == uuid_b
    bg_ret_slot = f'{SLOT}-r42-bg-retry'
    _seed_home_slot_cache(tmp_path, bg_ret_slot, bound_at=t0_iso)
    bg_ret_brain, bg_ret_tr = _agy_tr(tmp_path, monkeypatch, bg_ret_slot)
    _append(bg_ret_tr, _agy_user(1, 'bg then switch'), _agy_run_step(2, 'pytest tests/test_bg_under_a.py -q', 'c-bg'), _agy_gen(3, f'Created At: {t2_iso}\nTool is running as a background task with task id: {bg_ret_slot}/task-3\n', status='RUNNING'), _agy_call_step(4, AGY_START, _fn(UUID, 'explicit'), 'sw-b'), {'step_index': 5, 'type': 'SYSTEM_MESSAGE', 'content': f'<SYSTEM_MESSAGE>\n[Message] timestamp={t2_iso} sender={bg_ret_slot}/task-3 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_ret_slot}/task-3" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'}, _agy_gen(6, _ok_bind(uuid_b, csid_b, is_new=True), t3_iso), _agy_run_step(7, 'pytest tests/test_under_b_only.py -q', 'c-b'), _agy_gen(8, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    bg_ret_payload = _agy_pay_json(bg_ret_slot, bg_ret_brain, ['/workspace'])
    assert _run_to(bg_ret_payload, bg_ret_slot, 'agy', tmp_path, sender=lambda *_a: 'retryable_failure') == 'post_failed'
    ret_posts: list[dict] = []
    assert _run_to(bg_ret_payload, bg_ret_slot, 'agy', tmp_path, posts=ret_posts) == 'sent'
    assert [p['detail']['targets'] for p in ret_posts] == [['tests/test_bg_under_a.py']]
    par_slot = f'{SLOT}-r42-parallel'
    _seed_home_slot_cache(tmp_path, par_slot, uuid=uuid_b, csid=csid_b, bound_at=t2_iso)
    par_brain, par_tr = _agy_tr(tmp_path, monkeypatch, par_slot)
    _append(par_tr, _agy_user(1, 'parallel'), _agy_plan(2, _agy_tc(AGY_START, _fn(), 'm-p'), _agy_tc('run_command', _cmd_args('pytest tests/test_parallel_prebind.py -q'), 'c-p')), _agy_gen(3, _ok_bind(uuid_b, csid_b, is_new=True), t2_iso), _agy_gen(4, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n', t3_iso), _agy_run_step(5, 'pytest tests/test_seq_postbind.py -q', 'c-post'), _agy_gen(6, 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n', t3_iso))
    par_invs, _ = _col_agy(_agy_pay(par_slot, par_brain, ['/workspace']), par_slot, target_agent_uuid=uuid_b, target_client_session_id=csid_b, bind_ts=to._parse_entry_timestamp(t2_iso), identity_changed=True)
    assert [x['command']['targets'] for x in par_invs] == [['tests/test_seq_postbind.py']]
    gw_slot = f'{SLOT}-r42-use-tool'
    _seed_home_slot_cache(tmp_path, gw_slot, extra={'prior_process': True, 'prior_process_reason': 'server_rejected', 'rejected_binding': f'{UUID}:{CSID}', 'rejected_host_proc': host_anchor, 'rejected_at': t0_iso})
    gw_brain, gw_tr = _agy_tr(tmp_path, monkeypatch, gw_slot)
    _append(gw_tr, _agy_user(1, 'recover via use_tool'), _agy_call_step(2, AGY_USE, {'tool_name': 'start_session', 'arguments': _fn(UUID, 'explicit')}))
    gw_mint_payload = _agy_pay(gw_slot, gw_brain, tc=_agy_tc(AGY_USE, {'tool_name': 'start_session', 'arguments': _fn(UUID, 'explicit')}))
    assert _decide_agy(gw_mint_payload)['decision'] == 'allow'
    gw_live_slot = f'{SLOT}-r42-gw-sync'
    _seed_home_slot_cache(tmp_path, gw_live_slot, bound_at=t0_iso)
    gw_l_brain, gw_l_tr = _agy_tr(tmp_path, monkeypatch, gw_live_slot)
    _append(gw_l_tr, _agy_user(1, 'sync via use_tool'))
    gw_sync_payload = _agy_pay(gw_live_slot, gw_l_brain, tc=_agy_tc(AGY_USE, {'tool_name': 'sync_state', 'arguments': {'response_text': 'ok'}}))
    dec_gw_sync = _decide_agy(gw_sync_payload)
    assert dec_gw_sync['overwrite']['client_session_id'] == CSID
    gw_recs = she.load_agy_pretool_injections(gw_live_slot)
    assert gw_recs and gw_recs[-1]['tool'] == 'sync_state' and (gw_recs[-1]['csid'] == CSID)
    sl_slot = f'{SLOT}-r42-stepless'
    sl_ws = tmp_path / 'sl_ws'
    sl_ws.mkdir()
    _seed_home_slot_cache(tmp_path, sl_slot, bound_at=t0_iso)
    sl_brain, sl_tr = _agy_tr(tmp_path, monkeypatch, sl_slot)
    _append(sl_tr, {'type': 'USER_INPUT', 'user_input': 'go'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_CWS, {})]})
    sl_call1 = _agy_pay(sl_slot, sl_brain, tc=_agy_tc(AGY_CWS, {}))
    assert _decide_agy(sl_call1)['overwrite']['client_session_id'] == CSID
    _append(sl_tr, {'type': 'GENERIC', 'status': 'DONE', 'content': json.dumps({'success': True, 'tool': 'check_working_state'})})
    _append(sl_tr, {'type': 'USER_INPUT', 'user_input': 'go'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_CWS, {})]})
    with sl_tr.open('ab') as fh:
        fh.write(b'{"type":"GENERIC"')
    assert _decide_agy(sl_call1) == {'decision': 'allow'}
    raw_lines_sl = [ln for ln in sl_tr.read_bytes().splitlines() if ln != b'{"type":"GENERIC"']
    sl_tr.write_bytes(b'\n'.join(raw_lines_sl) + b'\n')
    compact_unb = json.dumps({'success': True, 'tool': 'check_working_state', 'identity_status': 'unbound', 'state_summary': {'status': '⚪ unbound'}, 'next_action': {'tool': 'start_session', 'note': 'No active agent owns this client_session_id.'}})
    _append(sl_tr, {'type': 'GENERIC', 'status': 'DONE', 'content': compact_unb})
    assert _recover_status(_agy_pay(sl_slot, sl_brain), sl_ws, sl_slot) == she._RECOVER_NONE
    sub_slot = f'{SLOT}-r42-subsec'
    bind_late_ts = to._parse_entry_timestamp(t1_late_sub)
    assert bind_late_ts is not None
    sub_brain, sub_tr = _agy_tr(tmp_path, monkeypatch, sub_slot)
    _rec_inj(sub_slot, 's-early')
    _append(sub_tr, _agy_user(1, 'subsec'), _agy_call_step(2, AGY_SYNC, {}, 's-early'), _agy_gen(3, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_early_sub), _agy_run_step(4, 'pytest tests/test_subsec_agy.py -q', 'c-ok'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    sub_agy_col = _col_agy(_agy_pay(sub_slot, sub_brain, ['/workspace']), sub_slot, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=bind_late_ts, refusal_cutoff_ts=bind_late_ts)
    assert sub_agy_col is not None and [x['command']['targets'] for x in sub_agy_col[0]] == [['tests/test_subsec_agy.py']]
    sub_cdx_tr = _codex_rollout_path(tmp_path, 'rollout-r42-subsec.jsonl')
    c_sub_ok = _cdx_cmd('c-sub-1', 'pytest tests/test_subsec_cdx.py -q', sub_slot, t2_iso)
    c_sub_ok['payload']['turn_id'] = 't-sub'
    _append(sub_cdx_tr, _cdx_meta(sub_slot, '/workspace'), _cdx_start('t-sub'), _cdx_mcp(sub_slot, 't-sub', 'sync_state', {'client_session_id': CSID}, json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'})), ts=t1_early_sub), c_sub_ok)
    sub_cdx_invs, sub_cdx_st = _col_cdx(str(sub_cdx_tr), sub_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, refusal_cutoff_ts=bind_late_ts)
    assert sub_cdx_st['foreign_tainted'] is False and [x['command']['targets'] for x in sub_cdx_invs] == [['tests/test_subsec_cdx.py']]

def test_noisy_step_indices_and_stale_withheld_ledger_pruning(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import time as _time
    from _session_lookup import _extract_slot
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    host_anchor = sb.current_host_process_anchor()
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 20)
    uuid_b = '93939393-1111-4222-8333-939393939393'
    an_dir = to._analysis_dir(tmp_path)
    an_dir.mkdir(parents=True, exist_ok=True)
    for idx_noise in range(180):
        (an_dir / f'noise-{idx_noise:03d}.txt').write_text('x', encoding='utf-8')
    stale_led = an_dir / 'test-ledger-zzzz9999.json'
    stale_led.write_text(json.dumps({'s:old': 1.0}), encoding='utf-8')
    os.chmod(stale_led, 384)
    old_led_t = _time.time() - (to.RESOLUTION_WINDOW_S + 120.0)
    os.utime(stale_led, (old_led_t, old_led_t))
    to._prune_stale_resolution_ledgers(an_dir)
    assert not stale_led.exists()
    inj_dir = she._agy_pretool_inject_dir()
    inj_dir.mkdir(mode=448, parents=True, exist_ok=True)
    for idx_n in range(200):
        (tmp_path / '.unitares' / f'session-pad-{idx_n:03d}.json').write_text('{}', encoding='utf-8')
    exp_inj = she._agy_pretool_inject_path('expired-slot')
    exp_inj.write_text(json.dumps({'schema_version': 1, 'slot': 'expired-slot', 'records': []}), encoding='utf-8')
    os.chmod(exp_inj, 384)
    exp_t = _time.time() - (she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S + 120.0)
    os.utime(exp_inj, (exp_t, exp_t))
    pinned_idle_slot = 'pinned-10d-slot'
    ten_days_ago = _time.time() - 10 * 86400.0
    pin_idle_path = she._agy_pretool_inject_path(pinned_idle_slot)
    pin_idle_path.write_text(json.dumps({'schema_version': 1, 'slot': pinned_idle_slot, 'records': [{'call_id': 'p1', 'tool': 'sync_state', 'last_step': 1, 'turn_fp': 'tf', 'csid': CSID, 'ts': ten_days_ago, 'pinned': True}]}), encoding='utf-8')
    os.chmod(pin_idle_path, 384)
    os.utime(pin_idle_path, (ten_days_ago, ten_days_ago))
    _rec_inj(SLOT, 'trig')
    assert not exp_inj.exists() and pin_idle_path.exists()
    assert len(she.load_agy_pretool_injections(pinned_idle_slot)) == 1
    big_slot = f'{SLOT}-r43-big'
    _rec_inj(big_slot, 'pin-keep', pinned=True)
    long_csid = 'agent-' + 'x' * 122
    for idx_b in range(600):
        _rec_inj(big_slot, f'c-{idx_b}', csid=long_csid)
    big_path = she._agy_pretool_inject_path(big_slot)
    assert big_path.stat().st_size <= she._AGY_PRETOOL_INJECT_MAX_BYTES
    loaded_big = she.load_agy_pretool_injections(big_slot)
    assert any((r.get('call_id') == 'pin-keep' and r.get('pinned') is True for r in loaded_big))
    dot_cid, und_cid = ('session.r43', 'session_r43')
    shared_slot = _extract_slot(json.dumps({'conversationId': dot_cid}))
    assert shared_slot == und_cid
    dot_b, dot_t = _agy_tr(tmp_path, monkeypatch, dot_cid)
    und_b, und_t = _agy_tr(tmp_path, monkeypatch, und_cid)
    _append(dot_t, _agy_user(1, 'a'), _agy_run_step(2, 'pytest tests/test_dot.py -q', 'd1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    _append(und_t, _agy_user(1, 'b'), _agy_run_step(2, 'pytest tests/test_und.py -q', 'u1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    dot_out, dot_st = _col_agy(_agy_pay(dot_cid, dot_b, ['/workspace']), shared_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in dot_out] == [['tests/test_dot.py']]
    assert _col_agy(_agy_pay(und_cid, und_b, ['/workspace']), shared_slot, dot_st, target_agent_uuid=UUID, target_client_session_id=CSID) is None
    res_slot = f'{SLOT}-r43-cold-resume'
    res_b, res_t = _agy_tr(tmp_path, monkeypatch, res_slot)
    _append(res_t, _agy_user(1, 'resume'), _agy_run_step(2, 'pytest tests/test_pre_res.py -q', 'pre-c'), _agy_gen(3, f'Created At: {t0_iso}\nCompleted At: {t0_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(4, AGY_ID, {'client_session_id': CSID, 'resume': True}, 'id-res'), _agy_gen(5, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'resumed': True, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}), _agy_run_step(6, 'pytest tests/test_post_res.py -q', 'post-c'), _agy_gen(7, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    res_invs, _ = _col_agy(_agy_pay(res_slot, res_b, ['/workspace']), res_slot, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=None)
    assert [x['command']['targets'] for x in res_invs] == [['tests/test_post_res.py']]
    roll_slot = f'{SLOT}-r43-rollover'
    _seed_home_slot_cache(tmp_path, roll_slot, bound_at=t0_iso)
    roll_b, roll_t = _agy_tr(tmp_path, monkeypatch, roll_slot)
    pad_500k = 'p' * 600000
    _append(roll_t, {'type': 'USER_INPUT', 'user_input': 't1'}, {'type': 'GENERIC', 'status': 'DONE', 'content': pad_500k}, {'type': 'USER_INPUT', 'user_input': 't2'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_SYNC, {})]})
    roll_pre = _agy_pay(roll_slot, roll_b, tc=_agy_tc(AGY_SYNC, {}))
    assert _decide_agy(roll_pre)['overwrite']['client_session_id'] == CSID
    _append(roll_t, {'type': 'GENERIC', 'status': 'DONE', 'content': json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))})
    i_before = she._inspect_current_turn_agy_onboards_internal(_agy_pay(roll_slot, roll_b))
    assert i_before.refusal_steps and i_before.refusal_steps[0]['observed_injected_csid'] == CSID
    _append(roll_t, {'type': 'GENERIC', 'status': 'DONE', 'content': pad_500k * 3})
    assert roll_t.stat().st_size > 2 * 1024 * 1024
    i_after = she._inspect_current_turn_agy_onboards_internal(_agy_pay(roll_slot, roll_b))
    assert not i_after.truncated_without_start and i_after.turn_fp == i_before.turn_fp
    assert i_after.refusal_steps and i_after.refusal_steps[0]['observed_injected_csid'] == CSID
    st_out_slot = f'{SLOT}-r43-stepless-out'
    _seed_home_slot_cache(tmp_path, st_out_slot, bound_at=t0_iso)
    st_out_b, st_out_t = _agy_tr(tmp_path, monkeypatch, st_out_slot)
    _append(st_out_t, {'type': 'USER_INPUT', 'user_input': 'go'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_CWS, {})]})
    st_c1 = _agy_pay(st_out_slot, st_out_b, tc=_agy_tc(AGY_CWS, {}))
    assert _decide_agy(st_c1)['overwrite']['client_session_id'] == CSID
    _append(st_out_t, {'type': 'GENERIC', 'status': 'DONE', 'content': json.dumps({'success': True, 'tool': 'check_working_state'})})
    _append(st_out_t, {'type': 'USER_INPUT', 'user_input': 'go'}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc(AGY_CWS, {})]}, {'type': 'GENERIC', 'status': 'DONE', 'content': json.dumps({'success': True, 'tool': 'check_working_state', 'identity_status': 'unbound', 'state_summary': {'status': '⚪ unbound'}, 'next_action': {'tool': 'start_session', 'note': 'No active agent owns this client_session_id.'}})}, {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', _cmd_args('pytest tests/test_stepless_ok.py -q'), 'c-st-ok')]}, {'type': 'GENERIC', 'status': 'DONE', 'content': f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'})
    st_col = _col_agy(_agy_pay(st_out_slot, st_out_b, ['/workspace']), st_out_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert st_col is not None and st_col[1]['foreign_tainted'] is False and ([x['command']['targets'] for x in st_col[0]] == [['tests/test_stepless_ok.py']])
    rot_slot = f'{SLOT}-r43-rot'
    rot_b, rot_t = _agy_tr(tmp_path, monkeypatch, rot_slot)
    _append(rot_t, _agy_user(5, 'r'), _agy_run_step(6, 'pytest tests/test_rot.py -q', 'same-cid'), _agy_gen(7, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    r_invs1, r_st1 = _col_agy(_agy_pay(rot_slot, rot_b, ['/workspace']), rot_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert len(r_invs1) == 1
    rot_tmp = rot_t.with_suffix('.rot')
    _append(rot_tmp, _agy_user(1, 'r'), _agy_run_step(2, 'pytest tests/test_rot.py -q', 'same-cid'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    os.chmod(rot_tmp, 384)
    os.replace(rot_tmp, rot_t)
    r_invs2, r_st2 = _col_agy(_agy_pay(rot_slot, rot_b, ['/workspace']), rot_slot, r_st1, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert r_invs2 == []
    rot_tmp2 = rot_t.with_suffix('.rot2')
    _append(rot_tmp2, _agy_user(1, 'r'), _agy_run_step(2, 'pytest tests/test_rot.py -q', 'new-cid'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    os.chmod(rot_tmp2, 384)
    os.replace(rot_tmp2, rot_t)
    r_invs3, _ = _col_agy(_agy_pay(rot_slot, rot_b, ['/workspace']), rot_slot, r_st2, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert len(r_invs3) == 1
    kw_slot = f'{SLOT}-r43-kwargs-gw'
    _seed_home_slot_cache(tmp_path, kw_slot, bound_at=t0_iso)
    kw_b, kw_t = _agy_tr(tmp_path, monkeypatch, kw_slot)
    _append(kw_t, _agy_user(1, 'kw'))
    kw_id_call = _agy_pay(kw_slot, kw_b, tc=_agy_tc(AGY_USE, {'kwargs': {'tool_name': 'identity', 'arguments': {'client_session_id': CSID}}}))
    assert _decide_agy(kw_id_call)['decision'] == 'allow'
    kw_mint_call = _agy_pay(kw_slot, kw_b, tc=_agy_tc(AGY_USE, {'kwargs': {'tool_name': 'start_session', 'arguments': _fn(UUID, 'explicit')}}))
    assert _decide_agy(kw_mint_call)['decision'] == 'allow'
    assert host_anchor and uuid_b

def test_refused_surface_context_and_pre_block_command_filtering(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import _session_lookup as sl
    import onboard_helper as oh
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 30)
    t2_iso = _iso_ago(now_dt, 10)
    uuid_b, csid_b = ('94949494-1111-4222-8333-949494949494', 'agent-r44-b')
    ref_json = json.dumps(_refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}))
    sb_slot = f'{SLOT}-r44-stop-block'
    sb_b, sb_t = _agy_tr(tmp_path, monkeypatch, sb_slot)
    _append(sb_t, _agy_user(1, 'work'), _agy_call_step(2, AGY_START, _fn()), _agy_gen(3, _ok_bind(is_new=True), t0_iso), _agy_call_step(4, AGY_SYNC, {}))
    sb_sync = _agy_pay(sb_slot, sb_b, tc=_agy_tc(AGY_SYNC, {}))
    assert _decide_agy(sb_sync)['overwrite']['client_session_id'] == CSID
    _append(sb_t, _agy_gen(5, ref_json, t1_iso))
    i_pre_blk = she._inspect_current_turn_agy_onboards_internal(_agy_pay(sb_slot, sb_b))
    assert _res_agy(i_pre_blk.candidates, sb_slot, current={}, inherited=True, refusal_steps=i_pre_blk.refusal_steps)[0] is None
    _append(sb_t, {'step_index': 6, 'type': 'SYSTEM_MESSAGE', 'content': '<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'})
    assert _decide_agy(sb_sync) == {'decision': 'allow'}
    sb_mint2 = _agy_pay(sb_slot, sb_b, tc=_agy_tc(AGY_START, _fn()))
    assert _decide_agy(sb_mint2)['decision'] == 'allow'
    wk_slot = f'{SLOT}-r44-wakeup'
    _seed_home_slot_cache(tmp_path, wk_slot, bound_at=t0_iso)
    wk_b, wk_t = _agy_tr(tmp_path, monkeypatch, wk_slot)
    _append(wk_t, _agy_user(1, 'bg'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'wait'}, {'step_index': 3, 'type': 'SYSTEM_MESSAGE', 'content': f'<SYSTEM_MESSAGE>\n[Message] timestamp={t1_iso} sender={wk_slot}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'}, _agy_call_step(4, AGY_SYNC, {}))
    wk_sync = _agy_pay(wk_slot, wk_b, tc=_agy_tc(AGY_SYNC, {}))
    assert _decide_agy(wk_sync)['overwrite']['client_session_id'] == CSID
    _append(wk_t, _agy_gen(5, ref_json, t2_iso), _agy_run_step(6, 'pytest tests/test_wk_evicted.py -q', 'c-wk'), _agy_gen(7, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    wk_col = _col_agy(_agy_pay(wk_slot, wk_b, ['/workspace']), wk_slot, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=to._parse_entry_timestamp(t0_iso))
    assert wk_col is not None and wk_col[1]['foreign_tainted'] is True and (wk_col[0] == [])
    ov_tr = _codex_rollout_path(tmp_path, 'rollout-r44-9mb.jsonl')
    _append(ov_tr, _cdx_meta(SLOT, '/workspace'), _cdx_start('t-ov'))
    _, ov_st0 = _col_cdx(str(ov_tr), home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    big_9m = 'z' * (9 * 1024 * 1024)
    c_after_ov = _cdx_cmd('ov-c1', 'pytest tests/test_after_9m_mint.py -q', SLOT, t2_iso)
    c_after_ov['payload']['turn_id'] = 't-ov'
    _append(ov_tr, _cdx_ev({'type': 'agent_message', 'text': big_9m}), _cdx_mcp(SLOT, 't-ov', 'start_session', _fn(), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t1_iso), c_after_ov, _cdx_ev({'type': 'agent_message', 'text': 't' * 4096}))
    ov_invs, ov_st1 = _col_cdx(str(ov_tr), SLOT, ov_st0, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, read_bound=2048)
    assert ov_st1['foreign_tainted'] is True and ov_invs == []
    col_dot, col_und = ('session.r44', 'session_r44')
    col_slot = sl._extract_slot(json.dumps({'conversationId': col_dot}))
    _seed_home_slot_cache(tmp_path, col_slot, bound_at=t0_iso, extra={'host_session_id': col_dot})
    assert sl.load_usable_session_for_hook(tmp_path, json.dumps({'conversationId': col_dot}))['uuid'] == UUID
    assert sl.load_usable_session_for_hook(tmp_path, json.dumps({'conversationId': col_und})) == {}
    sub_allow = {'conversationId': col_und, 'toolCall': _agy_tc(AGY_START, _fn(reason='subagent'))}
    assert _decide_agy(sub_allow)['decision'] == 'allow'
    drv_deny = {'conversationId': col_und, 'toolCall': _agy_tc(AGY_START, _fn())}
    drv_res = _decide_agy(drv_deny)
    assert drv_res['decision'] == 'deny' and col_dot in drv_res['reason']
    assert oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='a', model_type='antigravity', workspace=tmp_path, slot=col_slot, host_harness='agy', host_session_id=col_und)['status'] == 'slot_collision'
    ev_u_slot = f'{SLOT}-r44-uuid-only-bind'
    ev_b, ev_t = _agy_tr(tmp_path, monkeypatch, ev_u_slot)
    _rec_inj(ev_u_slot, 's-ev')
    _append(ev_t, _agy_user(1, 'ev'), _agy_call_step(2, AGY_SYNC, {}, 's-ev'), _agy_gen(3, ref_json, t1_iso), _agy_call_step(4, AGY_BIND, {}, 'bs-u'), _agy_gen(5, {'success': True, 'bound': True, 'agent_uuid': UUID}, t2_iso), _agy_run_step(6, 'pytest tests/test_after_uuid_only.py -q', 'c-ev'), _agy_gen(7, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ev_col = _col_agy(_agy_pay(ev_u_slot, ev_b, ['/workspace']), ev_u_slot, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=to._parse_entry_timestamp(t0_iso))
    assert ev_col is not None and ev_col[1]['foreign_tainted'] is True and (ev_col[0] == [])
    ro_id_slot = f'{SLOT}-r44-readonly-id'
    ro_b, ro_t = _agy_tr(tmp_path, monkeypatch, ro_id_slot)
    _append(ro_t, _agy_user(1, 'who'), _agy_call_step(2, AGY_ID, {'name': 'peer'}, 'ro1'), _agy_gen(3, {'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}, t1_iso))
    ro_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(ro_id_slot, ro_b))
    assert ro_info.candidates == []
    ph_slot = f'{SLOT}-r44-par-handoff'
    _seed_home_slot_cache(tmp_path, ph_slot, bound_at=t0_iso)
    ph_b, ph_t = _agy_tr(tmp_path, monkeypatch, ph_slot)
    _append(ph_t, _agy_user(1, 'handoff'), _agy_plan(2, _agy_tc(AGY_SYNC, {}, 'sy-1'), _agy_tc(AGY_START, _fn(UUID, 'explicit'), 'st-2')))
    ph_call = _agy_pay(ph_slot, ph_b, tc=_agy_tc(AGY_SYNC, {}, 'sy-1'))
    assert _decide_agy(ph_call) == {'decision': 'allow'}
    rc_slot = f'{SLOT}-r44-cid-reuse'
    _seed_home_slot_cache(tmp_path, rc_slot, bound_at=t0_iso)
    rc_b, rc_t = _agy_tr(tmp_path, monkeypatch, rc_slot)
    _append(rc_t, _agy_user(1, 't1'), _agy_call_step(2, 'mcp_unitares-governance_list_tools', {}, 'call_1'))
    rc_pre1 = _agy_pay(rc_slot, rc_b, tc=_agy_tc('mcp_unitares-governance_list_tools', {}, 'call_1'))
    assert _decide_agy(rc_pre1)['overwrite']['client_session_id'] == CSID
    _append(rc_t, _agy_gen(3, {'success': True}), _agy_user(4, 't2'), _agy_call_step(5, AGY_CWS, {}, 'call_1'), _agy_gen(6, {'success': True, 'tool': 'check_working_state', 'identity_status': 'unbound', 'state_summary': {'status': '⚪ unbound'}, 'next_action': {'tool': 'start_session', 'note': 'No active agent owns this client_session_id.'}}, t2_iso))
    rc_ws = tmp_path / 'rc_ws'
    rc_ws.mkdir()
    assert _recover_status(_agy_pay(rc_slot, rc_b), rc_ws, rc_slot) == she._RECOVER_NONE
    dc_slot = f'{SLOT}-r44-delayed-cdx'
    _seed_home_slot_cache(tmp_path, dc_slot, uuid=uuid_b, csid=csid_b, bound_at=t0_iso)
    dc_tr = _codex_rollout_path(tmp_path, 'rollout-r44-delayed.jsonl')
    _append(dc_tr, _cdx_meta(dc_slot, '/workspace'), _cdx_start('t-dc'), _cdx_mcp(dc_slot, 't-dc', 'start_session', _fn(), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t2_iso), _cdx_ev(_cdx_item(dc_slot, 't-dc', {'id': 'dc-old', 'type': 'CommandExecution', 'status': 'completed', 'command': 'pytest tests/test_delayed_old.py -q', 'cwd': '/workspace', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}), ts=t1_iso), _cdx_ev(_cdx_item(dc_slot, 't-dc', {'id': 'dc-new', 'type': 'CommandExecution', 'status': 'completed', 'command': 'pytest tests/test_post_rebind_ok.py -q', 'cwd': '/workspace', 'exit_code': 0, 'aggregated_output': '1 passed in 0.1s\n'}), ts=t2_iso))
    dc_posts: list[dict] = []
    assert _run_to(_cdx_pay(dc_slot, dc_tr), dc_slot, 'codex', tmp_path, posts=dc_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [p['detail']['targets'] for p in dc_posts] == [['tests/test_post_rebind_ok.py']]

def test_ansi_stripped_pytest_output_and_lock_file_mtime_refresh(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import time as _time
    import _session_cache_io as scio
    import onboard_helper as oh
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 20)
    t2_iso = _iso_ago(now_dt, 10)
    uuid_b, csid_b = ('95959595-1111-4222-8333-959595959595', 'agent-r45-b')
    for ansi_cmd in ("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'", 'pytest -k $"foo" tests/test_a.py'):
        m_a = to.extract_command_metadata(ansi_cmd, cwd='/workspace', require_cwd_for_scope=True)
        assert m_a['ambiguous_shell'] is True
        assert _classify(m_a, tmp_path, slot=SLOT)['emit'] == 'none'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123\n', allow_bare=False) == 'abc#123'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n', allow_bare=False) == 'abc#123'
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    _rec_inj(SLOT, 'lk-1')
    import hashlib
    inj_p45 = she._agy_pretool_inject_path(SLOT)
    lk_path = inj_p45.parent / f".shard-{hashlib.sha256(inj_p45.name.encode('utf-8')).hexdigest()[0]}.lock"
    assert lk_path.exists()
    old_lk_t = _time.time() - (she._AGY_PRETOOL_INJECT_PINNED_TTL_S + 300.0)
    os.utime(lk_path, (old_lk_t, old_lk_t))
    _rec_inj(f'{SLOT}-other', 'lk-2')
    assert lk_path.exists()
    gw_fk_slot = f'{SLOT}-r45-gw-fk'
    _seed_home_slot_cache(tmp_path, gw_fk_slot, bound_at=t0_iso)
    gfk_b, gfk_t = _agy_tr(tmp_path, monkeypatch, gw_fk_slot)
    _append(gfk_t, _agy_user(1, 'fk'))
    fk_agy = _agy_pay(gw_fk_slot, gfk_b, tc=_agy_tc(AGY_USE, {'tool_name': 'sync_state', 'kwargs': {'arguments': {'client_session_id': 'agent-foreign'}}}))
    assert _decide_agy(fk_agy)['decision'] == 'deny'
    fk_cl = {'session_id': gw_fk_slot, 'tool_name': 'mcp__unitares-governance__use_tool', 'tool_input': {'tool_name': 'sync_state', 'kwargs': {'arguments': {'client_session_id': 'agent-foreign'}}}}
    cl_dec = gci._decide('claude', fk_cl, json.dumps(fk_cl))
    assert cl_dec is not None and cl_dec['hookSpecificOutput']['permissionDecision'] == 'deny'
    ns_slot = f'{SLOT}-r45-ns-gw'
    ns_ws = tmp_path / 'ns_ws'
    ns_ws.mkdir()
    _seed_home_slot_cache(tmp_path, ns_slot, bound_at=t0_iso)
    ns_b, ns_t = _agy_tr(tmp_path, monkeypatch, ns_slot)
    _append(ns_t, _agy_user(1, 'ns'), _agy_call_step(2, AGY_USE, {'tool_name': 'mcp_unitares_start_session', 'arguments': _fn(UUID, 'explicit')}, 'ns-m'), _agy_gen(3, _ok_bind(uuid_b, csid_b, is_new=True), t1_iso), _agy_run_step(4, 'pytest tests/test_ns_b.py -q', 'ns-c'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _recover_status(_agy_pay(ns_slot, ns_b), ns_ws, ns_slot) == she._RECOVER_COMMITTED
    ns_old_col = _col_agy(_agy_pay(ns_slot, ns_b, ['/workspace']), ns_slot, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=to._parse_entry_timestamp(t0_iso))
    assert ns_old_col is not None and ns_old_col[0] == []
    re_slot = f'{SLOT}-r45-reuse-id'
    re_b, re_t = _agy_tr(tmp_path, monkeypatch, re_slot)
    _append(re_t, _agy_user(1, 't1'), _agy_run_step(2, 'pytest tests/test_t1_c1.py -q', 'call_1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    re_i1, re_st1 = _col_agy(_agy_pay(re_slot, re_b, ['/workspace']), re_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in re_i1] == [['tests/test_t1_c1.py']]
    _append(re_t, _agy_user(4, 't2'), _agy_run_step(5, 'pytest tests/test_t2_c1.py -q', 'call_1'), _agy_gen(6, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    re_i2, _ = _col_agy(_agy_pay(re_slot, re_b, ['/workspace']), re_slot, re_st1, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in re_i2] == [['tests/test_t2_c1.py']]
    cro_slot = f'{SLOT}-r45-cdx-ro'
    cro_tr = _codex_rollout_path(tmp_path, 'rollout-r45-cdx-ro.jsonl')
    cro_cmd = _cdx_cmd('cro-1', 'pytest tests/test_after_cdx_ro.py -q', cro_slot, t2_iso)
    cro_cmd['payload']['turn_id'] = 't-cro'
    _append(cro_tr, _cdx_meta(cro_slot, '/workspace'), _cdx_start('t-cro'), _cdx_mcp(cro_slot, 't-cro', 'identity', {'name': 'peer'}, json.dumps({'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}), ts=t1_iso), cro_cmd)
    cro_invs, cro_st = _col_cdx(str(cro_tr), cro_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert cro_st['foreign_tainted'] is False and [x['command']['targets'] for x in cro_invs] == [['tests/test_after_cdx_ro.py']]
    gen_slot = 'session_r45_gen'
    _seed_home_slot_cache(tmp_path, gen_slot, bound_at=t0_iso, extra={'host_session_id': 'session.r45.gen'})
    home_gen_file = tmp_path / '.unitares' / to._slot_filename(gen_slot)
    _, g_before = oh._read_cache_snapshot(tmp_path, gen_slot)
    assert oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='a', model_type='antigravity', workspace=tmp_path, slot=gen_slot, host_harness='agy', host_session_id=gen_slot)['status'] == 'slot_collision'
    assert scio.read_cache_generation_unlocked(home_gen_file) == g_before[0]

def test_lossy_slot_sanitization_collision_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import fcntl
    import hashlib
    import _session_cache_io as scio
    import _session_lookup as sl
    from _slot_from_stdin import host_session_id_from_payload, raw_vendor_session_id_from_payload
    import onboard_helper as oh
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 20)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-2222-4222-8222-222222222222'
    csid_b = 'agent-bbbb2222'
    raw_plus = json.dumps({'conversationId': 'session+123'})
    slot_plus = sl._extract_slot(raw_plus)
    assert slot_plus == 'session_123'
    assert host_session_id_from_payload(raw_plus) == ''
    assert raw_vendor_session_id_from_payload(raw_plus) == 'session+123'
    _seed_home_slot_cache(tmp_path, slot_plus, bound_at=t0_iso, extra={'host_session_id': 'session_123'})
    assert oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='ex', model_type='antigravity', workspace=tmp_path, slot=slot_plus, host_harness='antigravity', host_session_id=host_session_id_from_payload(raw_plus))['status'] == 'slot_collision'
    slot_rev = 'session_rev_123'
    raw_rev_plus = json.dumps({'conversationId': 'session+rev+123'})
    sent_reqs: list[dict] = []
    res_first = oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='ex', model_type='antigravity', workspace=tmp_path, slot=slot_rev, host_harness='antigravity', host_session_id=host_session_id_from_payload(raw_rev_plus), raw_host_session_id=raw_vendor_session_id_from_payload(raw_rev_plus), post_json=lambda _u, p, *_a: (sent_reqs.append(p), {'result': {'success': True, 'uuid': UUID, 'agent_id': 'a', 'client_session_id': CSID, 'is_new': True}})[1])
    assert res_first['status'] == 'ok' and 'host_session' not in sent_reqs[0]['arguments']
    assert oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='ex', model_type='antigravity', workspace=tmp_path, slot=slot_rev, host_harness='antigravity', host_session_id=slot_rev)['status'] == 'slot_collision'
    wr_slot = f'{SLOT}-r46-wrap-ref'
    _seed_home_slot_cache(tmp_path, wr_slot, bound_at=t0_iso)
    wr_b, wr_t = _agy_tr(tmp_path, monkeypatch, wr_slot)
    wrapped_refusal = {'result': {'content': [{'type': 'text', 'text': 'informational banner'}, {'type': 'text', 'text': json.dumps({'success': False, 'resume_failed': True, 'client_session_id': CSID, 'error': 'session_resolve_miss'})}]}}
    _append(wr_t, _agy_user(1, 'wr'), _agy_call_step(2, AGY_SYNC, {'client_session_id': CSID}, 'wr-s'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + json.dumps(wrapped_refusal)), _agy_run_step(4, 'pytest tests/test_after_wrapped_refusal.py -q', 'wr-c'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    wr_invs, wr_st = _col_agy(_agy_pay(wr_slot, wr_b, ['/workspace']), wr_slot, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=to._parse_entry_timestamp(t0_iso))
    assert wr_invs == [] and wr_st['foreign_tainted'] is True
    pb_slot = f'{SLOT}-r46-prebind-two-csids'
    pb_b, pb_t = _agy_tr(tmp_path, monkeypatch, pb_slot)
    _append(pb_t, _agy_user(1, 'pb'), _agy_run_step(2, 'pytest tests/test_pre_first_bind.py -q', 'pb-c0'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'), _agy_call_step(4, AGY_ID, {'client_session_id': 'agent-earlier-csid', 'resume': True}, 'pb-i1'), _agy_gen(5, {'success': True, 'agent_uuid': UUID, 'client_session_id': 'agent-earlier-csid', 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}), _agy_call_step(6, AGY_ID, {'client_session_id': CSID, 'resume': True}, 'pb-i2'), _agy_gen(7, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}), _agy_run_step(8, 'pytest tests/test_post_second_bind.py -q', 'pb-c1'), _agy_gen(9, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    pb_invs, _ = _col_agy(_agy_pay(pb_slot, pb_b, ['/workspace']), pb_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert [x['command']['targets'] for x in pb_invs] == [['tests/test_post_second_bind.py']]
    rn_slot = f'{SLOT}-r46-renumber'
    rn_b, rn_t = _agy_tr(tmp_path, monkeypatch, rn_slot)
    rn_rows_1 = [_agy_user(1, 'rn'), _agy_run_step(2, 'pytest tests/test_renum.py -q'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n')]
    _append(rn_t, *rn_rows_1)
    rn_i1, rn_st1 = _col_agy(_agy_pay(rn_slot, rn_b, ['/workspace']), rn_slot, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert len(rn_i1) == 1
    rn_rows_2 = [{**r, 'step_index': r['step_index'] + 20} for r in rn_rows_1]
    rn_t.write_text('\n'.join((json.dumps(x) for x in rn_rows_2)) + '\n', encoding='utf-8')
    rn_i2, rn_st2 = _col_agy(_agy_pay(rn_slot, rn_b, ['/workspace']), rn_slot, rn_st1, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert rn_i2 == []
    rn_tmp = rn_t.parent / 'transcript_rot.jsonl'
    rn_tmp.write_text('\n'.join((json.dumps({**r, 'step_index': r['step_index'] + 100}) for r in rn_rows_1)) + '\n', encoding='utf-8')
    os.replace(rn_tmp, rn_t)
    rn_i3, _ = _col_agy(_agy_pay(rn_slot, rn_b, ['/workspace']), rn_slot, rn_st2, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert rn_i3 == []
    monkeypatch.setenv('UNITARES_ORCHESTRATED', '1')
    monkeypatch.setenv('UNITARES_CLIENT_SESSION_ID', 'agent:/thread-r46')
    monkeypatch.setenv('UNITARES_ORCHESTRATED_OWNER_PID', str(os.getpid()))
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    gw_str_slot = f'{SLOT}-r46-gw-str'
    gws_b, gws_t = _agy_tr(tmp_path, monkeypatch, gw_str_slot)
    _append(gws_t, _agy_user(1, 'gws'))
    gw_str_in = _agy_pay(gw_str_slot, gws_b, tc=_agy_tc(AGY_USE, {'kwargs': {'tool_name': 'start_session', 'arguments': '{}'}}))
    gw_str_out = _decide_agy(gw_str_in)
    assert gw_str_out['decision'] == 'allow' and isinstance(gw_str_out['overwrite']['kwargs']['arguments'], str)
    assert json.loads(gw_str_out['overwrite']['kwargs']['arguments'])['client_session_id'] == 'agent:/thread-r46'
    monkeypatch.delenv('UNITARES_ORCHESTRATED', raising=False)
    monkeypatch.delenv('UNITARES_CLIENT_SESSION_ID', raising=False)
    monkeypatch.delenv('UNITARES_ORCHESTRATED_OWNER_PID', raising=False)
    monkeypatch.delenv('UNITARES_HOOK_HOST_PID', raising=False)
    v_pyfiles = _classify('pytest -o python_files=test_good.py', tmp_path, slot='codex:r46:pyfiles', cwd='/workspace')
    assert v_pyfiles['emit'] == 'test_passed'
    rec_slot = f'{SLOT}-r46-recover-inc'
    _seed_home_slot_cache(tmp_path, rec_slot, bound_at=t0_iso)
    rec_tr = _codex_rollout_path(tmp_path, 'rollout-r46-rec.jsonl')
    _append(rec_tr, _cdx_meta(rec_slot, '/workspace'), _cdx_start('t-r1'))
    with rec_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt json row\n')
    c_drop = _cdx_cmd('rec-c1', 'pytest tests/test_dropped_inc.py -q', rec_slot, t1_iso)
    c_drop['payload']['turn_id'] = 't-r1'
    _append(rec_tr, c_drop)
    rec_posts: list[dict] = []
    assert _run_to(_cdx_pay(rec_slot, rec_tr), rec_slot, 'codex', tmp_path, posts=rec_posts) == 'withheld'
    assert rec_posts == []
    wh_lines = [json.loads(ln) for ln in (tmp_path / '.unitares' / 'analysis' / 'outcome-tracker-withheld.jsonl').read_text(encoding='utf-8').splitlines() if ln.strip()]
    assert any((r.get('kind') == 'scan_incomplete' for r in wh_lines))
    c_ok = _cdx_cmd('rec-c2', 'pytest tests/test_recovered_inc.py -q', rec_slot, t3_iso)
    c_ok['payload']['turn_id'] = 't-r2'
    _append(rec_tr, _cdx_start('t-r2'), _cdx_mcp(rec_slot, 't-r2', 'sync_state', {'client_session_id': CSID}, json.dumps({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), ts=t2_iso), c_ok)
    assert _run_to(_cdx_pay(rec_slot, rec_tr), rec_slot, 'codex', tmp_path, posts=rec_posts) == 'sent'
    assert [p['detail']['targets'] for p in rec_posts] == [['tests/test_recovered_inc.py']]
    hb_slot = f'{SLOT}-r46-harness-repl'
    _seed_home_slot_cache(tmp_path, hb_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t2_iso, 'onboard_origin': 'harness_backstop'})
    hb_b, hb_t = _agy_tr(tmp_path, monkeypatch, hb_slot)
    _append(hb_t, _agy_user(1, 't1'), _agy_call_step(2, AGY_START, _fn(), 'hb-m'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + json.dumps(_ok_bind(is_new=True))), _agy_call_step(4, AGY_SYNC, {'client_session_id': CSID}, 'hb-r'), _agy_gen(5, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + json.dumps({'success': False, 'resume_failed': True, 'error_code': 'SESSION_NOT_FOUND', 'client_session_id': CSID, 'error': 'rejected'})))
    hb_posts: list[dict] = []
    assert _run_to(_agy_pay(hb_slot, hb_b, ['/workspace']), hb_slot, 'agy', tmp_path, posts=hb_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    _append(hb_t, _agy_user(6, 't2'), _agy_run_step(7, 'pytest tests/test_under_harness_b.py -q', 'hb-c'), _agy_gen(8, f'Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(_agy_pay(hb_slot, hb_b, ['/workspace']), hb_slot, 'agy', tmp_path, posts=hb_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [p['detail']['targets'] for p in hb_posts] == [['tests/test_under_harness_b.py']]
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

def test_same_owner_rebind_continuation_across_codex_and_agy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch)
    now_dt, t0_iso, t1_iso, t2_iso, t3_iso, t4_iso = _times(60, 45, 30, 15, 5)
    uuid_b = 'bbbbbbbb-7777-4777-8777-777777777777'
    csid_b = 'agent-b777'
    own_slot = f'{SLOT}-r47-own-pre'
    _seed_home_slot_cache(tmp_path, own_slot, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'orchestrated_resume'})
    own_tr = _codex_rollout_path(tmp_path, 'rollout-r47-own.jsonl')
    own_c1 = _cdx_cmd('own-1', 'pytest tests/test_own_after_bind.py -q', own_slot, t2_iso)
    own_c1['payload']['turn_id'] = 't-own'
    _append(own_tr, _cdx_meta(own_slot, '/workspace'), _cdx_start('t-own'), _cdx_mcp(own_slot, 't-own', 'bind_session', {'client_session_id': CSID}, json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'bound': True}), ts=t1_iso), own_c1)
    own_posts: list[dict] = []
    assert _run_to(_cdx_pay(own_slot, own_tr), own_slot, 'codex', tmp_path, posts=own_posts) == 'sent'
    assert [p['detail']['targets'] for p in own_posts] == [['tests/test_own_after_bind.py']]
    ag_own_slot = f'{SLOT}-r47-ag-own'
    _seed_home_slot_cache(tmp_path, ag_own_slot, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'orchestrated_resume'})
    ago_b, ago_t = _agy_tr(tmp_path, monkeypatch, ag_own_slot)
    _append(ago_t, _agy_user(1, 'own'), _agy_call_step(2, AGY_BIND, {'client_session_id': CSID}, 'ao-b'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n' + json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'bound': True})), _agy_run_step(4, 'pytest tests/test_agy_own_pre.py -q', 'ao-c'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ago_posts: list[dict] = []
    assert _run_to(_agy_pay(ag_own_slot, ago_b, ['/workspace']), ag_own_slot, 'agy', tmp_path, posts=ago_posts) == 'sent'
    assert [p['detail']['targets'] for p in ago_posts] == [['tests/test_agy_own_pre.py']]
    rep_slot = f'{SLOT}-r47-rep'
    _seed_home_slot_cache(tmp_path, rep_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    rep_tr = _codex_rollout_path(tmp_path, 'rollout-r47-rep.jsonl')
    rep_ca = _cdx_cmd('rep-ca', 'pytest tests/test_under_a_before_cutoff.py -q', rep_slot, t2_iso)
    rep_ca['payload']['turn_id'] = 't-rep1'
    _append(rep_tr, _cdx_meta(rep_slot, '/workspace'), _cdx_start('t-rep1'), _cdx_mcp(rep_slot, 't-rep1', 'start_session', _fn(), json.dumps(_ok_bind(is_new=True)), ts=t1_iso), rep_ca)
    rep_posts: list[dict] = []
    assert _run_to(_cdx_pay(rep_slot, rep_tr), rep_slot, 'codex', tmp_path, posts=rep_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    assert rep_posts == []
    rep_cb = _cdx_cmd('rep-cb', 'pytest tests/test_under_b_after_cutoff.py -q', rep_slot, t4_iso)
    rep_cb['payload']['turn_id'] = 't-rep2'
    _append(rep_tr, _cdx_start('t-rep2'), rep_cb)
    assert _run_to(_cdx_pay(rep_slot, rep_tr), rep_slot, 'codex', tmp_path, posts=rep_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [(p['agent_uuid'], p['detail']['targets']) for p in rep_posts] == [(uuid_b, ['tests/test_under_b_after_cutoff.py'])]
    inc_slot = f'{SLOT}-r47-inc'
    _seed_home_slot_cache(tmp_path, inc_slot, bound_at=t0_iso)
    inc_tr = _codex_rollout_path(tmp_path, 'rollout-r47-inc.jsonl')
    _append(inc_tr, _cdx_meta(inc_slot, '/workspace'), _cdx_start('t-i1'))
    with inc_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt\n')
    st_ev = _cdx_ev({'type': 'item_started', 'thread_id': inc_slot, 'turn_id': 't-i1', 'item': {'id': 'paired-1', 'type': 'CommandExecution', 'command': 'pytest tests/test_paired_inc.py -q'}}, ts=t1_iso)
    lt_ev = _cdx_mcp(inc_slot, 't-i1', 'list_tools', {}, json.dumps({'success': True}), ts=t1_iso)
    cm_ev = _cdx_cmd('paired-1', 'pytest tests/test_paired_inc.py -q', inc_slot, t2_iso)
    cm_ev['payload']['turn_id'] = 't-i1'
    _append(inc_tr, st_ev, lt_ev, cm_ev)
    inc_posts: list[dict] = []
    assert _run_to(_cdx_pay(inc_slot, inc_tr), inc_slot, 'codex', tmp_path, posts=inc_posts) == 'withheld'
    assert inc_posts == []
    wh_rows = [json.loads(ln) for ln in (tmp_path / '.unitares' / 'analysis' / 'outcome-tracker-withheld.jsonl').read_text(encoding='utf-8').splitlines() if ln.strip()]
    assert wh_rows[-1]['kind'] == 'scan_incomplete' and wh_rows[-1]['suppress_reason'] == 'scan_incomplete' and (wh_rows[-1]['dropped_commands'] == 1)
    with inc_tr.open('a', encoding='utf-8') as fh:
        fh.write('{corrupt2\n')
    imm_sync = _cdx_mcp(inc_slot, 't-i1', 'sync_state', {'client_session_id': CSID}, json.dumps({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), ts=t3_iso)
    imm_cmd = _cdx_cmd('imm-ok', 'pytest tests/test_immediate_after_corrupt.py -q', inc_slot, t4_iso)
    imm_cmd['payload']['turn_id'] = 't-i1'
    _append(inc_tr, imm_sync, imm_cmd)
    assert _run_to(_cdx_pay(inc_slot, inc_tr), inc_slot, 'codex', tmp_path, posts=inc_posts) == 'sent'
    assert [p['detail']['targets'] for p in inc_posts] == [['tests/test_immediate_after_corrupt.py']]
    gwn_slot = f'{SLOT}-r47-gwn'
    _seed_home_slot_cache(tmp_path, gwn_slot, bound_at=t0_iso)
    gwn_b, gwn_t = _agy_tr(tmp_path, monkeypatch, gwn_slot)
    _append(gwn_t, _agy_user(1, 'gwn'))
    for ns_name in (AGY_START, 'mcp__unitares-governance__start_session'):
        gwn_in = _agy_pay(gwn_slot, gwn_b, tc=_agy_tc(AGY_USE, {'tool_name': ns_name, 'arguments': _fn()}))
        assert _decide_agy(gwn_in)['decision'] == 'deny'
        gwn_kw = _agy_pay(gwn_slot, gwn_b, tc=_agy_tc(AGY_USE, {'kwargs': {'kwargs': {'tool_name': ns_name, 'arguments': _fn()}}}))
        assert _decide_agy(gwn_kw)['decision'] == 'deny'
    led_scope = 'codex:r47:delayed'
    v_f100 = _classify('pytest tests/test_x.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=led_scope, cwd='/workspace', now=100.0)
    assert v_f100['emit'] == 'test_failed'
    v_d90 = _classify('pytest tests/test_y.py -q', tmp_path, slot=led_scope, cwd='/workspace', now=90.0)
    assert v_d90['emit'] == 'test_passed' and v_d90['resolved_after_s'] is None
    v_p110 = _classify('pytest tests/test_x.py -q', tmp_path, slot=led_scope, cwd='/workspace', now=110.0)
    assert v_p110['emit'] == 'test_passed' and v_p110['resolved_after_s'] == 10.0

def test_hook_slot_collision_denial_and_repo_root_cache_guards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import subprocess
    import time as _time
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-8888-4888-8888-888888888888'
    csid_b = 'agent-b888'
    uuid_c = 'cccccccc-8888-4888-8888-888888888888'
    csid_c = 'agent-c888'
    col_slot = 'session_123'
    _seed_home_slot_cache(tmp_path, col_slot, bound_at=t0_iso, extra={'host_session_id': 'session.123'})
    repo_root = Path(__file__).resolve().parents[1]
    pre_in = {'session_id': col_slot, 'tool_name': 'mcp__unitares-governance__start_session', 'tool_use_id': 'tu-col-1', 'tool_input': _fn()}
    pre_res = subprocess.run(['/bin/bash', str(repo_root / 'hooks' / 'pre-governance-call'), '--host', 'codex'], input=json.dumps(pre_in), text=True, capture_output=True, cwd=str(tmp_path), env={**os.environ, 'HOME': str(tmp_path)})
    assert pre_res.returncode == 0 and 'session.123' in pre_res.stdout
    post_in = {'session_id': col_slot, 'tool_name': 'mcp__unitares-governance__start_session', 'tool_use_id': 'tu-col-1', 'tool_input': _fn(), 'tool_response': {'content': [{'type': 'text', 'text': json.dumps(_ok_bind(uuid_b, csid_b, is_new=True))}]}}
    subprocess.run(['/bin/bash', str(repo_root / 'hooks' / 'post-identity'), '--host', 'codex'], input=json.dumps(post_in), text=True, capture_output=True, cwd=str(tmp_path), env={**os.environ, 'HOME': str(tmp_path)}, check=True)
    saved_col = _read_json(tmp_path / '.unitares' / to._slot_filename(col_slot))
    assert saved_col['uuid'] == UUID and saved_col['host_session_id'] == 'session.123'
    mx_slot = f'{SLOT}-r48-mixed'
    _seed_home_slot_cache(tmp_path, mx_slot, bound_at=t0_iso)
    mxb, mxt = _agy_tr(tmp_path, monkeypatch, mx_slot)
    _append(mxt, _agy_user(1, 'mx'))
    mx_in = _agy_pay(mx_slot, mxb, tc=_agy_tc(AGY_USE, {'tool_name': 'start_session', 'kwargs': {'arguments': _fn()}}))
    assert _decide_agy(mx_in)['decision'] == 'deny'
    mh_slot = f'{SLOT}-r48-multi-hist'
    _seed_home_slot_cache(tmp_path, mh_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    mh_tr = _codex_rollout_path(tmp_path, 'rollout-r48-mh.jsonl')
    _append(mh_tr, _cdx_meta(mh_slot, '/workspace'), _cdx_start('t-mh1'), _cdx_mcp(mh_slot, 't-mh1', 'start_session', _fn(), json.dumps(_ok_bind(is_new=True)), ts=t0_iso), _cdx_mcp(mh_slot, 't-mh1', 'bind_session', {'client_session_id': csid_c}, json.dumps({'success': True, 'agent_uuid': uuid_c, 'client_session_id': csid_c, 'bound': True}), ts=t1_iso))
    mh_posts: list[dict] = []
    assert _run_to(_cdx_pay(mh_slot, mh_tr), mh_slot, 'codex', tmp_path, posts=mh_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    mh_c2 = _cdx_cmd('mh-c2', 'pytest tests/test_after_multi_hist.py -q', mh_slot, t4_iso)
    mh_c2['payload']['turn_id'] = 't-mh2'
    _append(mh_tr, _cdx_start('t-mh2'), mh_c2)
    assert _run_to(_cdx_pay(mh_slot, mh_tr), mh_slot, 'codex', tmp_path, posts=mh_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [p['detail']['targets'] for p in mh_posts] == [['tests/test_after_multi_hist.py']]
    fb_slot = f'{SLOT}-r48-failed-bind'
    _seed_home_slot_cache(tmp_path, fb_slot, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    fb_tr = _codex_rollout_path(tmp_path, 'rollout-r48-fb.jsonl')
    fb_c1 = _cdx_cmd('fb-c1', 'pytest tests/test_before_failed_bind.py -q', fb_slot, t0_iso)
    fb_c1['payload']['turn_id'] = 't-fb1'
    _append(fb_tr, _cdx_meta(fb_slot, '/workspace'), _cdx_start('t-fb1'), fb_c1, _cdx_mcp(fb_slot, 't-fb1', 'start_session', _fn(), json.dumps({'success': False, 'error': 'transient'}), ts=t1_iso))
    fb_posts: list[dict] = []
    assert _run_to(_cdx_pay(fb_slot, fb_tr), fb_slot, 'codex', tmp_path, posts=fb_posts) == 'sent'
    assert [p['detail']['targets'] for p in fb_posts] == [['tests/test_before_failed_bind.py']]
    df_scope = 'codex:r48:delayed-fail'
    assert _classify('pytest tests/test_df.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=df_scope, cwd='/workspace', now=100.0)['emit'] == 'test_failed'
    assert _classify('pytest tests/test_df.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=df_scope, cwd='/workspace', now=90.0)['emit'] == 'test_failed'
    v_df95 = _classify('pytest tests/test_df.py -q', tmp_path, slot=df_scope, cwd='/workspace', now=95.0)
    assert v_df95['emit'] == 'test_passed' and v_df95['resolved_after_s'] is None
    v_df110 = _classify('pytest tests/test_df.py -q', tmp_path, slot=df_scope, cwd='/workspace', now=110.0)
    assert v_df110['emit'] == 'test_passed' and v_df110['resolved_after_s'] == 10.0
    assert gci._identity_call_mints_without_proof({'name': 'X'}) is True
    nm_slot = f'{SLOT}-r48-name-mint'
    nm_ws = tmp_path / 'nm_ws'
    nm_ws.mkdir()
    nmb, nmt = _agy_tr(tmp_path, monkeypatch, nm_slot)
    _append(nmt, _agy_user(1, 'nm'), _agy_call_step(2, AGY_ID, {'name': 'X'}, 'nm-1'), _agy_gen(3, {'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_status': 'created', 'is_new': True}, t1_iso))
    assert _recover_status(_agy_pay(nm_slot, nmb), nm_ws, nm_slot) == she._RECOVER_COMMITTED
    cnm_slot = f'{SLOT}-r48-cdx-nm'
    _seed_home_slot_cache(tmp_path, cnm_slot, bound_at=t0_iso)
    cnm_tr = _codex_rollout_path(tmp_path, 'rollout-r48-cnm.jsonl')
    cnm_c1 = _cdx_cmd('cnm-1', 'pytest tests/test_after_name_mint.py -q', cnm_slot, t3_iso)
    cnm_c1['payload']['turn_id'] = 't-cnm'
    _append(cnm_tr, _cdx_meta(cnm_slot, '/workspace'), _cdx_start('t-cnm'), _cdx_mcp(cnm_slot, 't-cnm', 'identity', {'name': 'X', 'force_new': 'true'}, json.dumps({'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_status': 'created'}), ts=t1_iso), cnm_c1)
    cnm_invs, cnm_st = _col_cdx(str(cnm_tr), cnm_slot, home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID, bind_ts=to._parse_entry_timestamp(t0_iso))
    assert cnm_invs == [] and cnm_st['foreign_tainted'] is True
    cdir = tmp_path / '.unitares' / to.CURSOR_DIRNAME
    cdir.mkdir(parents=True, exist_ok=True)
    stale_cur = cdir / 'cursor-stale123.json'
    stale_cur.write_text('{}', encoding='utf-8')
    stale_lk = cdir / '.disabled-shard-a.lock'
    stale_lk.write_text('', encoding='utf-8')
    old_ct = _time.time() - (to.CURSOR_RETENTION_S + 600.0)
    os.utime(stale_cur, (old_ct, old_ct))
    os.utime(stale_lk, (old_ct, old_ct))
    to._prune_stale_cursor_files(cdir)
    assert not stale_cur.exists() and stale_lk.exists()

def test_bare_bind_session_and_owner_scoped_cache_lookup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import subprocess
    import time as _time
    import onboard_helper as oh
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-9999-4999-8999-999999999999'
    csid_b = 'agent-b999'
    repo_root = Path(__file__).resolve().parents[1]
    bs_slot = 'session_123'
    _seed_home_slot_cache(tmp_path, bs_slot, bound_at=t0_iso, extra={'host_session_id': 'session.123'})
    bsb, bst = _agy_tr(tmp_path, monkeypatch, 'session+123')
    _append(bst, _agy_user(1, 'bs'))
    bs_coll = _agy_pay('session+123', bsb, tc=_agy_tc(AGY_BIND, {'client_session_id': CSID}))
    assert _decide_agy(bs_coll)['decision'] == 'deny'
    own_b, own_t = _agy_tr(tmp_path, monkeypatch, 'session.123')
    _append(own_t, _agy_user(1, 'bs-own'))
    bs_own = _agy_pay('session.123', own_b, tc=_agy_tc(AGY_BIND, {'client_session_id': 'agent-new-csid'}))
    assert _decide_agy(bs_own)['decision'] == 'allow'
    sb_slot = f'{SLOT}-r49-samebatch'
    sb_ws = tmp_path / 'sb_ws'
    sb_ws.mkdir()
    _seed_home_slot_cache(tmp_path, sb_slot, bound_at=t0_iso)
    sbb, sbt = _agy_tr(tmp_path, monkeypatch, sb_slot)
    _append(sbt, _agy_user(1, 'sb'))
    tfp_sb = she._compute_agy_turn_fp_from_lines(sbt.read_bytes().splitlines(), truncated_at_start=False, transcript_path=str(sbt))
    _rec_inj(sb_slot, 'sy-rej', turn_fp=tfp_sb)
    _append(sbt, _agy_plan(2, _agy_tc(AGY_ID, {'client_session_id': CSID, 'resume': True}, 'id-reconf'), _agy_tc(AGY_SYNC, {}, 'sy-rej')), _agy_gen(3, {'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}, t1_iso), _agy_gen(4, {'success': False, 'resume_failed': True, 'error': 'session_resolve_miss'}, t2_iso))
    assert _recover_status(_agy_pay(sb_slot, sbb), sb_ws, sb_slot) == she._RECOVER_COMMITTED
    nxt_sy = _agy_pay(sb_slot, sbb, tc=_agy_tc(AGY_SYNC, {}, 'sy-next'))
    assert 'overwrite' not in _decide_agy(nxt_sy)
    conc_slot = 'session_conc'

    def _racier_post(_u, _p, *_a):
        w_res = oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='a', model_type='antigravity', workspace=tmp_path, slot=conc_slot, host_harness='antigravity', host_session_id='session.conc', post_json=lambda *_x: {'result': {'success': True, 'uuid': UUID, 'agent_id': 'a', 'client_session_id': CSID, 'is_new': True}})
        assert w_res['status'] == 'ok'
        return {'result': {'success': True, 'uuid': uuid_b, 'agent_id': 'b', 'client_session_id': csid_b, 'is_new': True}}
    conc_res = oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='b', model_type='antigravity', workspace=tmp_path, slot=conc_slot, host_harness='antigravity', host_session_id='session_conc', post_json=_racier_post)
    assert conc_res['status'] == 'slot_collision' and 'uuid' not in conc_res
    rw_slot = f'{SLOT}-r49-rw'
    _seed_home_slot_cache(tmp_path, rw_slot, bound_at=t0_iso)
    rwb, rwt = _agy_tr(tmp_path, monkeypatch, rw_slot)
    row_a = [_agy_user(1, 'rw'), _agy_run_step(2, 'pytest tests/test_rw_a.py -q'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n')]
    _append(rwt, *row_a)
    rw_payload = _agy_pay_json(rw_slot, rwb, ['/workspace'])
    rw_posts: list[dict] = []
    assert _run_to(rw_payload, rw_slot, 'agy', tmp_path, posts=rw_posts) == 'sent'
    assert _run_to(rw_payload, rw_slot, 'agy', tmp_path, posts=rw_posts) == 'skip_nothing_new'
    row_b = [_agy_user(1, 'rw'), _agy_run_step(2, 'pytest tests/test_rw_b.py -q'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n')]
    assert len('\n'.join((json.dumps(x) for x in row_b)) + '\n') == len('\n'.join((json.dumps(x) for x in row_a)) + '\n')
    rwt.write_text('\n'.join((json.dumps(x) for x in row_b)) + '\n', encoding='utf-8')
    assert _run_to(rw_payload, rw_slot, 'agy', tmp_path, posts=rw_posts) == 'sent'
    assert [p['detail']['targets'] for p in rw_posts] == [['tests/test_rw_a.py'], ['tests/test_rw_b.py']]
    ht_slot = f'{SLOT}-r49-hist-tf'
    _seed_home_slot_cache(tmp_path, ht_slot, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'orchestrated_resume'})
    ht_tr = _codex_rollout_path(tmp_path, 'rollout-r49-ht.jsonl')
    _append(ht_tr, _cdx_meta(ht_slot, '/workspace'), _cdx_start('t-ht1'), _cdx_mcp(ht_slot, 't-ht1', 'bind_session', {'client_session_id': CSID}, json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'bound': True}), ts=t0_iso), _cdx_mcp(ht_slot, 't-ht1', 'start_session', _fn(), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t1_iso))
    ht_posts: list[dict] = []
    assert _run_to(_cdx_pay(ht_slot, ht_tr), ht_slot, 'codex', tmp_path, posts=ht_posts) == 'skip_nothing_new'
    ht_c2 = _cdx_cmd('ht-c2', 'pytest tests/test_post_resume_ok.py -q', ht_slot, t4_iso)
    ht_c2['payload']['turn_id'] = 't-ht2'
    _append(ht_tr, _cdx_start('t-ht2'), ht_c2)
    assert _run_to(_cdx_pay(ht_slot, ht_tr), ht_slot, 'codex', tmp_path, posts=ht_posts) == 'sent'
    assert [p['detail']['targets'] for p in ht_posts] == [['tests/test_post_resume_ok.py']]
    ph_scope = 'codex:r49:phantom'
    assert _classify('pytest tests/test_ph.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=ph_scope, cwd='/workspace', now=100.0)['emit'] == 'test_failed'
    v_ph110 = _classify('pytest tests/test_ph.py -q', tmp_path, slot=ph_scope, cwd='/workspace', now=110.0)
    assert v_ph110['resolved_after_s'] == 10.0
    assert _classify('pytest tests/test_ph.py -q', tmp_path, output='1 failed in 0.1s\n', exit_code='1', slot=ph_scope, cwd='/workspace', now=90.0)['emit'] == 'test_failed'
    v_ph120 = _classify('pytest tests/test_ph.py -q', tmp_path, slot=ph_scope, cwd='/workspace', now=120.0)
    assert v_ph120['resolved_after_s'] is None
    raw_cli = subprocess.run([sys.executable, str(repo_root / 'scripts' / '_slot_from_stdin.py'), '--raw-host-session-id'], input=json.dumps({'session_id': 'session+123'}), text=True, capture_output=True, check=True)
    assert raw_cli.stdout.strip() == 'session+123'
    tag_coll = {'session_id': bs_slot, 'tool_name': 'mcp__unitares-governance__store_finding', 'tool_input': {'summary': 's', 'tags': ['Upper_Tag']}}
    tag_dec = gci._decide('claude', tag_coll, json.dumps(tag_coll))
    assert tag_dec is not None and tag_dec['hookSpecificOutput']['updatedInput']['tags'] == ['upper-tag'] and ('client_session_id' not in tag_dec['hookSpecificOutput']['updatedInput'])
    c_root = tmp_path / '.unitares' / to.CURSOR_DIRNAME
    assert all((not p.name.endswith('.json.lock') for p in c_root.iterdir()))

def test_harness_backstop_mint_cutoff_across_turns(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from _session_lookup import colliding_slot_owner_for_hook, load_usable_session_for_hook
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5050-4050-8050-505050505050'
    csid_b = 'agent-b5050'
    hb_c_slot = f'{SLOT}-r50-hb-codex'
    _seed_home_slot_cache(tmp_path, hb_c_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    hb_c_tr = _codex_rollout_path(tmp_path, 'rollout-r50-hbc.jsonl')
    hb_t2_cmd = _cdx_cmd('hbc-t2', 'pytest tests/test_prior_u_turn2.py -q', hb_c_slot, t2_iso)
    hb_t2_cmd['payload']['turn_id'] = 't-hb2'
    _append(hb_c_tr, _cdx_meta(hb_c_slot, '/workspace'), _cdx_start('t-hb1'), _cdx_mcp(hb_c_slot, 't-hb1', 'start_session', _fn(), json.dumps(_ok_bind(is_new=True)), ts=t0_iso), _cdx_start('t-hb2'), _cdx_mcp(hb_c_slot, 't-hb2', 'sync_state', {'client_session_id': CSID}, json.dumps({'success': True, 'agent_uuid': UUID, 'client_session_id': CSID, 'verdict': 'proceed'}), ts=t1_iso), hb_t2_cmd)
    hbc_posts: list[dict] = []
    assert _run_to(_cdx_pay(hb_c_slot, hb_c_tr), hb_c_slot, 'codex', tmp_path, posts=hbc_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    hb_t3_cmd = _cdx_cmd('hbc-t3', 'pytest tests/test_new_v_turn3.py -q', hb_c_slot, t4_iso)
    hb_t3_cmd['payload']['turn_id'] = 't-hb3'
    _append(hb_c_tr, _cdx_start('t-hb3'), hb_t3_cmd)
    assert _run_to(_cdx_pay(hb_c_slot, hb_c_tr), hb_c_slot, 'codex', tmp_path, posts=hbc_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [(p['agent_uuid'], p['detail']['targets'], p['detail']['evidence_channel']) for p in hbc_posts] == [(uuid_b, ['tests/test_new_v_turn3.py'], 'host_transcript')]
    hb_a_slot = f'{SLOT}-r50-hb-agy'
    _seed_home_slot_cache(tmp_path, hb_a_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    hbab, hbat = _agy_tr(tmp_path, monkeypatch, hb_a_slot)
    _append(hbat, _agy_user(1, 't1'), _agy_call_step(2, AGY_START, _fn(), 'm1'), _agy_gen(3, _ok_bind(is_new=True), t0_iso), _agy_user(4, 't2'), _agy_run_step(5, 'pytest tests/test_agy_u_turn2.py -q', 'c-u'), _agy_gen(6, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    hba_posts: list[dict] = []
    assert _run_to(_agy_pay(hb_a_slot, hbab, ['/workspace']), hb_a_slot, 'agy', tmp_path, posts=hba_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    pg_slot = f'{SLOT}-r50-pg-cut'
    pg_tr = _codex_rollout_path(tmp_path, 'rollout-r50-pg.jsonl')
    pg_cmd = _cdx_cmd('pg-c1', 'pytest tests/test_pg_foreign.py -q', pg_slot, t2_iso)
    pg_cmd['payload']['turn_id'] = 't-pg1'
    pad_row = _cdx_ev({'type': 'agent_message', 'text': 'x' * 1100})
    _append(pg_tr, _cdx_meta(pg_slot, '/workspace'), _cdx_start('t-pg1'), _cdx_mcp(pg_slot, 't-pg1', 'start_session', _fn(), json.dumps(_ok_bind(is_new=True)), ts=t0_iso), pad_row, pad_row, pg_cmd)
    monkeypatch.setattr(to, 'MAX_GAP_BIND_SCAN_BYTES', 1000)
    for ig_flag in (False, True):
        inv1, st1 = _col_cdx(str(pg_tr), pg_slot, home=tmp_path, target_agent_uuid=uuid_b, target_client_session_id=csid_b, refusal_cutoff_ts=to._parse_entry_timestamp(t3_iso), is_auto_origin=True, ignore_pre_turn_binds=ig_flag, read_bound=1000)
        assert inv1 == [] and st1.get('cold_gap_scan') is True
        inv2, st2 = _col_cdx(str(pg_tr), pg_slot, st1, home=tmp_path, target_agent_uuid=uuid_b, target_client_session_id=csid_b, refusal_cutoff_ts=to._parse_entry_timestamp(t3_iso), is_auto_origin=True, ignore_pre_turn_binds=ig_flag, read_bound=1000)
        assert inv2 == [] and st2.get('cold_gap_scan') is False
    _seed_home_slot_cache(tmp_path, 'session_123', bound_at=t0_iso, extra={'host_session_id': 'session_123'})
    assert colliding_slot_owner_for_hook(json.dumps({'session_id': 'session.123'})) == 'session_123'
    bs_raw_sid = {'session_id': 'session.123', 'tool_name': 'mcp__unitares-governance__bind_session', 'tool_input': {'client_session_id': CSID}}
    assert gci._decide('claude', bs_raw_sid, json.dumps(bs_raw_sid))['hookSpecificOutput']['permissionDecision'] == 'deny'
    _seed_home_slot_cache(tmp_path, 'owner_dot', bound_at=t0_iso, extra={'host_session_id': 'owner.dot'})
    assert load_usable_session_for_hook(tmp_path, json.dumps({'session_id': 'owner.dot'}))['uuid'] == UUID
    assert colliding_slot_owner_for_hook(json.dumps({'session_id': 'owner+dot'})) == 'owner.dot'
    gw_slot = f'{SLOT}-r50-gw'
    _seed_home_slot_cache(tmp_path, gw_slot, bound_at=t0_iso)
    gwb, gwt = _agy_tr(tmp_path, monkeypatch, gw_slot)
    _append(gwt, _agy_user(1, 'gw'))
    gw_agy = _agy_pay(gw_slot, gwb, tc=_agy_tc(AGY_USE, {'tool_name': 'check_working_state', 'arguments': {'kwargs': {'agent_uuid': uuid_b}}}, 'gw-kw'))
    assert 'overwrite' not in _decide_agy(gw_agy)
    gw_cl = {'session_id': gw_slot, 'tool_name': 'mcp__unitares-governance__use_tool', 'tool_input': {'tool_name': 'check_working_state', 'arguments': {'kwargs': {'agent_uuid': uuid_b}}}}
    assert gci._decide('claude', gw_cl, json.dumps(gw_cl)) is None
    rot_slot = f'{SLOT}-r50-rot'
    _seed_home_slot_cache(tmp_path, rot_slot)
    rotb, rott = _agy_tr(tmp_path, monkeypatch, rot_slot)
    noid_pl = {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', _cmd_args('pytest tests/test_noid.py -q'))]}
    noid_g = {'type': 'GENERIC', 'status': 'DONE', 'content': 'Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}
    _append(rott, _agy_user(1, 'rot'), {**noid_pl, 'step_index': 2}, {**noid_g, 'step_index': 3})
    rot_posts: list[dict] = []
    rot_pay = _agy_pay_json(rot_slot, rotb, ['/workspace'])
    assert _run_to(rot_pay, rot_slot, 'agy', tmp_path, posts=rot_posts) == 'sent'
    _append(rott, {**noid_pl, 'step_index': 4}, {**noid_g, 'step_index': 5})
    assert _run_to(rot_pay, rot_slot, 'agy', tmp_path, posts=rot_posts) == 'sent'
    assert len(rot_posts) == 2
    rot_tmp0 = rott.parent / 'transcript.jsonl.rot0'
    rot_tmp0.write_text(rott.read_text(encoding='utf-8'), encoding='utf-8')
    os.chmod(rot_tmp0, 384)
    rot_tmp0.replace(rott)
    assert _run_to(rot_pay, rot_slot, 'agy', tmp_path, posts=rot_posts) == 'skip_nothing_new'
    assert len(rot_posts) == 2
    id_pl = {'type': 'PLANNER_RESPONSE', 'tool_calls': [_agy_tc('run_command', _cmd_args('pytest tests/test_id_rot.py -q'), 'dup-id')]}
    _append(rott, {**id_pl, 'step_index': 6}, _agy_gen(7, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(rot_pay, rot_slot, 'agy', tmp_path, posts=rot_posts) == 'sent'
    saved_lines = rott.read_text(encoding='utf-8')
    rot_tmp = rott.parent / 'transcript.jsonl.rot'
    rot_tmp.write_text(saved_lines, encoding='utf-8')
    os.chmod(rot_tmp, 384)
    rot_tmp.replace(rott)
    _append(rott, {**id_pl, 'step_index': 8}, _agy_gen(9, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(rot_pay, rot_slot, 'agy', tmp_path, posts=rot_posts) == 'sent'
    assert [p['detail']['targets'] for p in rot_posts] == [['tests/test_noid.py'], ['tests/test_noid.py'], ['tests/test_id_rot.py'], ['tests/test_id_rot.py']]
    pin_slot = f'{SLOT}-r50-pin'
    _rec_inj(pin_slot, 'call_1', turn_fp='tfp-1', pinned=True)
    _rec_inj(pin_slot, 'call_1', csid=csid_b, turn_fp='tfp-2', pinned=False)
    pin_recs = she.load_agy_pretool_injections(pin_slot)
    assert [(r['turn_fp'], r['csid'], bool(r.get('pinned'))) for r in pin_recs] == [('tfp-1', CSID, True), ('tfp-2', csid_b, False)]

def test_nested_kwargs_proof_conflict_detection_across_hosts(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    now_dt, t0_iso, t1_iso, t2_iso = _times(60, 45, 30)
    uuid_b = 'bbbbbbbb-5151-4151-8151-515151515151'
    csid_b = 'agent-b5151'
    repo_root = Path(__file__).resolve().parents[1]
    kw_slot = f'{SLOT}-r51-kw-mint'
    _seed_home_slot_cache(tmp_path, kw_slot, bound_at=t0_iso)
    kwb, kwt = _agy_tr(tmp_path, monkeypatch, kw_slot)
    _append(kwt, _agy_user(1, 'kw'))
    kw_agy_dup = _agy_pay(kw_slot, kwb, tc=_agy_tc(AGY_START, {'kwargs': _fn()}))
    assert _decide_agy(kw_agy_dup)['decision'] == 'deny'
    kw_agy_ho = _agy_pay(kw_slot, kwb, tc=_agy_tc(AGY_START, {'kwargs': _fn(UUID, 'explicit')}))
    assert _decide_agy(kw_agy_ho)['decision'] == 'allow'
    kw_cl_dup = {'session_id': kw_slot, 'tool_name': 'mcp__unitares-governance__start_session', 'tool_input': {'kwargs': _fn()}}
    assert gci._decide('claude', kw_cl_dup, json.dumps(kw_cl_dup))['hookSpecificOutput']['permissionDecision'] == 'deny'
    kw_cl_ho = {'session_id': kw_slot, 'tool_name': 'mcp__unitares-governance__start_session', 'tool_input': {'kwargs': _fn(UUID, 'explicit')}}
    assert gci._decide('claude', kw_cl_ho, json.dumps(kw_cl_ho)) is None
    for outer_flag in ({'credentials_withheld': True}, {'archived': True}):
        env_txt = json.dumps({**outer_flag, 'result': _ok_bind(uuid_b, csid_b, is_new=True)})
        cand_env = _parse_ob(env_txt)
        assert cand_env is not None and cand_env['_non_binding'] is True
        assert _res_agy([(cand_env, {'tool': 'start_session'})], 's', current={}, inherited=True) == (None, False)
        parsed_vb = to._parse_valid_binding_json_lines(env_txt, tool_hint='start_session')
        assert parsed_vb is None or parsed_vb.get('_non_binding') is True
        assert to._apply_slot_binding_event(parsed_vb, tool='start_session', prior_seen_uuid='', target_agent_uuid=uuid_b, target_client_session_id=csid_b, prior_tainted=False)[3] is False
    st_slot = f'{SLOT}-r51-stale-rec'
    st_ws = tmp_path / 'st_ws'
    st_ws.mkdir()
    _seed_home_slot_cache(tmp_path, st_slot, bound_at=t0_iso)
    stb, stt = _agy_tr(tmp_path, monkeypatch, st_slot)
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2048)
    _rec_inj(st_slot, 'call_1', turn_fp='tfp-turn-1', last_step=2)
    _append(stt, _agy_user(1, 't2'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'y' * 4096}, _agy_call_step(10, AGY_SYNC, {}, 'call_1'), _agy_gen(11, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    assert _recover_status(_agy_pay(st_slot, stb), st_ws, st_slot) != she._RECOVER_COMMITTED
    st_cached = _read_json(tmp_path / '.unitares' / to._slot_filename(st_slot))
    assert st_cached.get('prior_process') is not True
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    crw_slot = f'{SLOT}-r51-codex-rw'
    _seed_home_slot_cache(tmp_path, crw_slot)
    crw_tr = _codex_rollout_path(tmp_path, 'rollout-r51-crw.jsonl')
    crw_c1 = _cdx_cmd('crw-1', 'pytest tests/test_crw_a.py -q', crw_slot, t0_iso)
    crw_c1['payload']['turn_id'] = 't-crw1'
    pad_a = _cdx_ev({'type': 'agent_message', 'text': 'a' * 320})
    rows_orig = [_cdx_meta(crw_slot, '/workspace'), _cdx_start('t-crw1'), pad_a, crw_c1]
    _append(crw_tr, *rows_orig)
    crw_posts: list[dict] = []
    assert _run_to(_cdx_pay(crw_slot, crw_tr), crw_slot, 'codex', tmp_path, posts=crw_posts) == 'sent'
    crw_c2 = _cdx_cmd('crw-2', 'pytest tests/test_crw_b.py -q', crw_slot, t2_iso)
    crw_c2['payload']['turn_id'] = 't-crw1'
    rows_rw = [_cdx_meta(crw_slot, '/workspace'), _cdx_start('t-crw1'), _cdx_mcp(crw_slot, 't-crw1', 'start_session', _fn(), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t1_iso), crw_c1, crw_c2]
    crw_tr.write_text('\n'.join((json.dumps(x) for x in rows_rw)) + '\n', encoding='utf-8')
    assert _run_to(_cdx_pay(crw_slot, crw_tr), crw_slot, 'codex', tmp_path, posts=crw_posts) == 'skip_nothing_new'
    assert [p['detail']['targets'] for p in crw_posts] == [['tests/test_crw_a.py']]
    eq_raw = 'session.5151'
    eq_san = 'session_5151'
    _seed_home_slot_cache(tmp_path, eq_san, extra={'host_session_id': eq_raw})
    eqb, eqt = _agy_tr(tmp_path, monkeypatch, eq_raw)
    _append(eqt, _agy_user(1, 'eq'), _agy_run_step(2, 'pytest tests/test_eq_once.py -q', 'eq-1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    eq_posts: list[dict] = []
    assert _run_to(_agy_pay(eq_raw, eqb, ['/workspace']), eq_san, 'agy', tmp_path, posts=eq_posts) == 'sent'
    assert _run_to({'conversationId': eq_raw, 'session_id': eq_raw, 'artifactDirectoryPath': str(eqb), 'workspacePaths': ['/workspace']}, eq_raw, 'agy', tmp_path, posts=eq_posts) == 'skip_nothing_new'
    assert len(eq_posts) == 1
    gw_bs_agy = _agy_pay(kw_slot, kwb, tc=_agy_tc(AGY_USE, {'kwargs': {'tool_name': 'bind_session', 'arguments': {'client_session_id': csid_b}}}))
    assert _decide_agy(gw_bs_agy) == {'decision': 'allow'}
    gw_bs_cl = {'session_id': kw_slot, 'tool_name': 'mcp__unitares-governance__use_tool', 'tool_input': {'tool_name': 'bind_session', 'arguments': {'client_session_id': csid_b}}}
    assert gci._decide('claude', gw_bs_cl, json.dumps(gw_bs_cl)) is None
    sp_slot = f'{SLOT}-r51-sp-idname'
    sp_ws = tmp_path / 'sp_ws'
    sp_ws.mkdir()
    spb, spt = _agy_tr(tmp_path, monkeypatch, sp_slot)
    _append(spt, _agy_user(1, 'sp'), _agy_call_step(2, AGY_ID, {'name': 'NewName'}, 'id-nm'), _agy_gen(3, f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spb}/.system_generated/steps/99/output.txt."), _agy_run_step(4, 'pytest tests/test_after_spilled_name.py -q', 'c-sp'), _agy_gen(5, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _recover_status(_agy_pay(sp_slot, spb), sp_ws, sp_slot) == she._RECOVER_INCONCLUSIVE
    _seed_home_slot_cache(tmp_path, sp_slot)
    sp_posts: list[dict] = []
    assert _run_to(_agy_pay(sp_slot, spb, ['/workspace']), sp_slot, 'agy', tmp_path, posts=sp_posts) == 'skip_nothing_new'
    tk_slot = 'takeover_51'
    _seed_home_slot_cache(tmp_path, tk_slot, extra={'host_session_id': 'takeover.51', 'prior_process': True, 'prior_process_reason': 'server_rejected', 'onboard_origin': 'harness_backstop', 'cache_bound_at': t0_iso})
    subprocess.run([sys.executable, str(repo_root / 'scripts' / 'session_cache.py'), 'set', 'session', '--workspace', str(tmp_path), '--slot', tk_slot, '--merge', '--stamp'], input=json.dumps({'uuid': uuid_b, 'client_session_id': csid_b, 'host_session_id': 'takeover+51', 'slot': tk_slot, 'schema_version': 2, 'continuity_token': ''}), text=True, check=True)
    tk_after = _read_json(tmp_path / '.unitares' / to._slot_filename(tk_slot))
    assert tk_after.get('prior_process') is not True and 'onboard_origin' not in tk_after and (tk_after['host_session_id'] == 'takeover+51')

def test_legacy_slotless_cache_and_punctuation_slot_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import onboard_helper as oh
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    uuid_b = 'bbbbbbbb-5252-4252-8252-525252525252'
    csid_b = 'agent-b5252'
    leg_cache = {'slot': 'session.52', 'uuid': UUID, 'client_session_id': CSID, 'schema_version': 2}
    leg_writes: list[dict] = []
    leg_res = oh.run_onboard(server_url='http://127.0.0.1:9', agent_name='b', model_type='codex', workspace=tmp_path, slot='session+52', read_cache=lambda _w, _s=None: dict(leg_cache), write_cache=lambda _w, d, _s=None: leg_writes.append(d), post_json=lambda *_a: {'result': {'success': True, 'uuid': uuid_b, 'agent_id': 'b', 'client_session_id': csid_b, 'is_new': True}})
    assert leg_res['status'] == 'slot_collision' and leg_writes == []
    c_dot = 'conv.5252'
    c_und = 'conv_5252'
    dotb, dott = _agy_tr(tmp_path, monkeypatch, c_dot)
    undb, undt = _agy_tr(tmp_path, monkeypatch, c_und)
    _append(dott, _agy_user(1, 'd'), _agy_run_step(2, 'pytest tests/test_disabled_dot.py -q', 'dc1'), _agy_gen(3, f'Created At: {t0_iso}\nCompleted At: {t0_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    _append(undt, _agy_user(1, 'u'))
    _seed_home_slot_cache(tmp_path, c_und, extra={'host_session_id': c_dot})
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'off')
    assert _run_to(_agy_pay(c_dot, dotb, ['/workspace']), c_und, 'agy', tmp_path) == 'skip_disabled'
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES', 'on')
    _seed_home_slot_cache(tmp_path, c_und, uuid=uuid_b, csid=csid_b, extra={'host_session_id': c_und})
    assert _run_to(_agy_pay(c_und, undb, ['/workspace']), c_und, 'agy', tmp_path, sender=lambda *_a: 'ok', agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    _seed_home_slot_cache(tmp_path, c_und, extra={'host_session_id': c_dot})
    dot_posts: list[dict] = []
    assert _run_to(_agy_pay(c_dot, dotb, ['/workspace']), c_und, 'agy', tmp_path, posts=dot_posts) == 'skip_nothing_new'
    assert dot_posts == []
    rn_slot = f'{SLOT}-r52-run-name'
    rnb, rnt = _agy_tr(tmp_path, monkeypatch, rn_slot)
    _seed_home_slot_cache(tmp_path, rn_slot)
    _append(rnt, _agy_user(1, 'rn'), _agy_call_step(2, AGY_ID, {'name': 'NewName'}, 'idn'), _agy_gen(3, '', status='RUNNING'), _agy_run_step(4, 'pytest tests/test_after_running_name.py -q', 'crn'), _agy_gen(5, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert she._inspect_current_turn_agy_onboards_internal(_agy_pay(rn_slot, rnb)).corrupt_or_gapped is True
    rn_posts: list[dict] = []
    assert _run_to(_agy_pay(rn_slot, rnb, ['/workspace']), rn_slot, 'agy', tmp_path, posts=rn_posts) == 'skip_nothing_new'
    assert rn_posts == []
    kw2_slot = f'{SLOT}-r52-kw2-sub'
    _seed_home_slot_cache(tmp_path, kw2_slot)
    kw2_tr = _codex_rollout_path(tmp_path, 'rollout-r52-kw2.jsonl')
    kw2_cmd = _cdx_cmd('kw2-c', 'pytest tests/test_after_kw2_sub.py -q', kw2_slot, t2_iso)
    kw2_cmd['payload']['turn_id'] = 't-kw2'
    _append(kw2_tr, _cdx_meta(kw2_slot, '/workspace'), _cdx_start('t-kw2'), _cdx_mcp(kw2_slot, 't-kw2', 'start_session', {'kwargs': {'kwargs': _fn(reason='subagent')}}, json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t1_iso), kw2_cmd)
    kw2_posts: list[dict] = []
    assert _run_to(_cdx_pay(kw2_slot, kw2_tr), kw2_slot, 'codex', tmp_path, posts=kw2_posts) == 'sent'
    assert [p['detail']['targets'] for p in kw2_posts] == [['tests/test_after_kw2_sub.py']]
    rt_slot = f'{SLOT}-r52-retry-intx'
    rtb, rtt = _agy_tr(tmp_path, monkeypatch, rt_slot)
    _seed_home_slot_cache(tmp_path, rt_slot, bound_at=t0_iso)
    _append(rtt, _agy_user(1, 'rt'), _agy_call_step(2, AGY_START, _fn(), 'm-rt'), _agy_gen(3, _ok_bind(is_new=True), t0_iso), _agy_run_step(4, 'pytest tests/test_retry_intx.py -q', 'c-rt'), _agy_gen(5, f'Completed At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    rt_pay = _agy_pay_json(rt_slot, rtb, ['/workspace'])
    rt_posts: list[dict] = []
    assert _run_to(rt_pay, rt_slot, 'agy', tmp_path, sender=lambda *_a: 'retryable_failure') == 'post_failed'
    assert _run_to(rt_pay, rt_slot, 'agy', tmp_path, posts=rt_posts) == 'sent'
    assert [p['detail']['targets'] for p in rt_posts] == [['tests/test_retry_intx.py']]
    cx_gw_bad = {'session_id': kw2_slot, 'tool_name': 'mcp__unitares-governance__use_tool', 'tool_input': {'tool_name': 'sync_state', 'arguments': {'client_session_id': csid_b}}}
    assert gci._decide('codex', cx_gw_bad, json.dumps(cx_gw_bad))['hookSpecificOutput']['permissionDecision'] == 'deny'
    cx_gw_ok = {'session_id': kw2_slot, 'tool_name': 'mcp__unitares-governance__use_tool', 'tool_input': {'tool_name': 'sync_state', 'arguments': {}}}
    assert gci._decide('codex', cx_gw_ok, json.dumps(cx_gw_ok)) is None
    monkeypatch.delenv('UNITARES_OPERATOR_TOKEN', raising=False)
    monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path / 'empty-xdg'))
    cfg_sec = tmp_path / '.config' / 'cirwel' / 'secrets.env'
    cfg_sec.parent.mkdir(parents=True, exist_ok=True)
    cfg_sec.write_text('UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n', encoding='utf-8')
    os.chmod(cfg_sec, 384)
    assert to.resolve_operator_token(tmp_path) == 'cfg-fallback-tok'

def test_use_tool_two_view_forwarding_and_clear_session_sidecars(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import time as _time
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5353-4353-8353-535353535353'
    csid_b = 'agent-b5353'
    repo_root = Path(__file__).resolve().parents[1]
    gw_slot = f'{SLOT}-r53-gw-tok'
    _seed_home_slot_cache(tmp_path, gw_slot, bound_at=t0_iso)
    gwb, gwt = _agy_tr(tmp_path, monkeypatch, gw_slot)
    _append(gwt, _agy_user(1, 'gw'))
    agy_gw_tok = _agy_pay(gw_slot, gwb, tc=_agy_tc(AGY_USE, {'tool_name': 'sync_state', 'continuity_token': 'tok-foreign', 'arguments': {}}))
    assert _decide_agy(agy_gw_tok)['decision'] == 'deny'
    for h_name in ('claude', 'codex'):
        h_gw_tok = {'session_id': gw_slot, 'tool_name': 'mcp__unitares-governance__use_tool', 'tool_input': {'tool_name': 'sync_state', 'continuity_token': 'tok-foreign', 'arguments': {}}}
        assert gci._decide(h_name, h_gw_tok, json.dumps(h_gw_tok))['hookSpecificOutput']['permissionDecision'] == 'deny'
    fg_slot = f'{SLOT}-r53-agy-fgov'
    _seed_home_slot_cache(tmp_path, fg_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    fgb, fgt = _agy_tr(tmp_path, monkeypatch, fg_slot)
    _append(fgt, _agy_user(1, 't1'), _agy_call_step(2, AGY_SYNC, {'client_session_id': CSID}, 'g1'), _agy_gen(3, {'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}, t1_iso), _agy_run_step(4, 'pytest tests/test_pre_fgov.py -q', 'c-old'), _agy_gen(5, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    fg_pay = _agy_pay_json(fg_slot, fgb, ['/workspace'])
    fg_posts: list[dict] = []
    assert _run_to(fg_pay, fg_slot, 'agy', tmp_path, posts=fg_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    _append(fgt, _agy_user(6, 't2'), _agy_run_step(7, 'pytest tests/test_post_fgov.py -q', 'c-new'), _agy_gen(8, f'Created At: {t4_iso}\nCompleted At: {t4_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _run_to(fg_pay, fg_slot, 'agy', tmp_path, posts=fg_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'sent'
    assert [p['detail']['targets'] for p in fg_posts] == [['tests/test_post_fgov.py']]
    rw_slot = f'{SLOT}-r53-rw-retry'
    _seed_home_slot_cache(tmp_path, rw_slot)
    rw_tr = _codex_rollout_path(tmp_path, 'rollout-r53-rw.jsonl')
    rw_c1 = _cdx_cmd('rw-1', 'pytest tests/test_rw1.py -q', rw_slot, t0_iso)
    rw_c1['payload']['turn_id'] = 't-rw'
    rw_c2 = _cdx_cmd('rw-2', 'pytest tests/test_rw2.py -q', rw_slot, t2_iso)
    rw_c2['payload']['turn_id'] = 't-rw'
    rw_pad = _cdx_ev({'type': 'agent_message', 'text': 'p' * 320})
    _append(rw_tr, _cdx_meta(rw_slot, '/workspace'), _cdx_start('t-rw'), rw_pad, rw_c1, rw_c2)
    rw_pay = _cdx_pay_json(rw_slot, rw_tr)
    rw_posts: list[dict] = []

    def _one_then_fail(_u, _t, b):
        if not rw_posts:
            rw_posts.append(b)
            return 'ok'
        return 'retryable_failure'
    assert _run_to(rw_pay, rw_slot, 'codex', tmp_path, sender=_one_then_fail) == 'partial_failed'
    rw_cur_st = _read_json(to.cursor_path(tmp_path, rw_slot, 'codex'))
    assert rw_cur_st.get('cursor_prefix_sha256')
    rw_rows_forged = [_cdx_meta(rw_slot, '/workspace'), _cdx_start('t-rw'), _cdx_mcp(rw_slot, 't-rw', 'start_session', _fn(), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t1_iso), rw_c1, rw_c2]
    rw_tr.write_text('\n'.join((json.dumps(x) for x in rw_rows_forged)) + '\n', encoding='utf-8')
    assert _run_to(rw_pay, rw_slot, 'codex', tmp_path, posts=rw_posts) == 'skip_nothing_new'
    assert [p['detail']['targets'] for p in rw_posts] == [['tests/test_rw1.py']]
    leg_san = 'leg_53'
    _seed_home_slot_cache(tmp_path, leg_san, bound_at=t0_iso, extra={'slot': 'leg.53'})
    (tmp_path / '.unitares' / to._slot_filename(leg_san)).write_text((tmp_path / '.unitares' / to._slot_filename(leg_san)).read_text(encoding='utf-8'), encoding='utf-8')
    sc_proc = subprocess.run([sys.executable, str(repo_root / 'scripts' / 'session_cache.py'), 'set', 'session', '--workspace', str(tmp_path), '--slot', 'leg+53', '--merge', '--stamp'], input=json.dumps({'uuid': uuid_b, 'client_session_id': csid_b, 'slot': 'leg+53', 'schema_version': 2, 'continuity_token': ''}), text=True, capture_output=True)
    assert sc_proc.returncode == 4 and 'NameError' not in sc_proc.stderr
    legb, legt = _agy_tr(tmp_path, monkeypatch, 'leg+53')
    _append(legt, _agy_user(1, 'hi'), _agy_call_step(2, AGY_START, _fn(), 'lm1'), _agy_gen(3, _ok_bind(uuid_b, csid_b, is_new=True), t1_iso))
    assert _recover_status(_agy_pay('leg+53', legb), tmp_path, leg_san) == she._RECOVER_NONE
    assert _read_json(tmp_path / '.unitares' / to._slot_filename(leg_san))['uuid'] == UUID
    gw_tx_slot = f'{SLOT}-r53-0664'
    gtxb, gtxt = _agy_tr(tmp_path, monkeypatch, gw_tx_slot)
    _append(gtxt, _agy_user(1, 'm'))
    gtxt.chmod(436)
    mk_path = she._agy_turn_mint_marker_path(gw_tx_slot)
    mk_path.write_text(json.dumps({'ts': _time.time() - 3600.0}), encoding='utf-8')
    assert she._has_fresh_agy_turn_mint_marker(gw_tx_slot) is False and (not mk_path.exists())
    mk_path.write_text(json.dumps({'ts': _time.time()}), encoding='utf-8')
    assert _recover_status(_agy_pay(gw_tx_slot, gtxb), tmp_path, gw_tx_slot) == she._RECOVER_INCONCLUSIVE
    assert not mk_path.exists()
    lk_cpath = to.cursor_path(tmp_path, 'r53-lock-slot', 'codex')
    lk_file = lk_cpath.parent / f'.{lk_cpath.stem}.lck'
    lk_cpath.parent.mkdir(parents=True, exist_ok=True)
    lk_file.write_text('', encoding='utf-8')
    old_40d = _time.time() - 40.0 * 86400.0
    os.utime(lk_file, (old_40d, old_40d))
    with to._state_lock(lk_cpath):
        to._prune_stale_cursor_files(lk_cpath.parent)
        assert lk_file.exists()
    pr_slot = f'{SLOT}-r53-prompt-rot'
    _seed_home_slot_cache(tmp_path, pr_slot)
    prb, prt = _agy_tr(tmp_path, monkeypatch, pr_slot)
    _append(prt, _agy_user(1, 'run it'), _agy_run_step(2, 'pytest tests/test_pr_rot.py -q', 'pr-c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    pr_pay = _agy_pay_json(pr_slot, prb, ['/workspace'])
    pr_posts: list[dict] = []
    assert _run_to(pr_pay, pr_slot, 'agy', tmp_path, posts=pr_posts) == 'sent'
    pr_rot_tmp = prt.with_suffix('.rot')
    _append(pr_rot_tmp, {'step_index': 1, 'type': 'USER_INPUT', 'user_input': 'run it', 'completed_at': t1_iso, 'status': 'DONE'}, _agy_run_step(2, 'pytest tests/test_pr_rot.py -q', 'pr-c1'), _agy_gen(3, f'Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    os.chmod(pr_rot_tmp, 384)
    pr_rot_tmp.replace(prt)
    assert _run_to(pr_pay, pr_slot, 'agy', tmp_path, posts=pr_posts) == 'skip_nothing_new'
    assert len(pr_posts) == 1
    pgov_tr = _codex_rollout_path(tmp_path, 'rollout-r53-pgov.jsonl')
    _append(pgov_tr, _cdx_meta('pgov-53', '/workspace'), _cdx_start('t-pg'), {'type': 'response_item', 'payload': {'type': 'mcp_tool_call', 'call_id': 'call-pg1', 'server': 'unitares-governance', 'name': 'sync_state', 'arguments': {'client_session_id': 'secret-raw-csid-53'}}})
    _, pgov_st = _col_cdx(str(pgov_tr), 'pgov-53', home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert 'secret-raw-csid-53' not in json.dumps(pgov_st) and pgov_st['pending_codex_gov_calls']['call-pg1']['exp_csid_sha'] == to._csid_sha('secret-raw-csid-53')
    _rec_inj(pr_slot, 'c1')
    assert she._agy_pretool_inject_path(pr_slot).exists() and to.cursor_path(tmp_path, pr_slot, 'agy').exists()
    subprocess.run([sys.executable, str(repo_root / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(tmp_path), '--slot', pr_slot], check=True)
    assert not she._agy_pretool_inject_path(pr_slot).exists() and (not to.cursor_path(tmp_path, pr_slot, 'agy').exists())
    bd_slot = f'{SLOT}-r53-bdef'
    _seed_home_slot_cache(tmp_path, bd_slot)
    bd_tr = _codex_rollout_path(tmp_path, 'rollout-r53-bdef.jsonl')
    bd_c = _cdx_cmd('bd-1', 'pytest tests/test_bdef.py -q', bd_slot, t1_iso)
    bd_c['payload']['turn_id'] = 't-bd'
    _append(bd_tr, _cdx_meta(bd_slot, '/workspace'), _cdx_start('t-bd'), bd_c)
    bd_pay = _cdx_pay_json(bd_slot, bd_tr)
    assert _run_to(bd_pay, bd_slot, 'codex', tmp_path, deadline=time.monotonic() + 0.05) == 'budget_exhausted'
    wh_txt = (to._analysis_dir(tmp_path) / 'outcome-tracker-withheld.jsonl').read_text(encoding='utf-8')
    assert '"kind": "budget_deferred"' in wh_txt and '"suppress_reason": "helper_budget_deferred_for_retry"' in wh_txt

def test_codex_pre_cutoff_clear_and_non_eviction_positive_untaint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _env(tmp_path, monkeypatch, pid=True)
    monkeypatch.chdir(tmp_path)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 45)
    t2_iso = _iso_ago(now_dt, 30)
    t3_iso = _iso_ago(now_dt, 15)
    t4_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5454-4454-8454-545454545454'
    csid_b = 'agent-b5454'
    repo_root = Path(__file__).resolve().parents[1]
    c1_slot = f'{SLOT}-r54-cdx-fgov'
    _seed_home_slot_cache(tmp_path, c1_slot, uuid=uuid_b, csid=csid_b, bound_at=None, extra={'cache_bound_at': t3_iso, 'onboard_origin': 'harness_backstop'})
    c1_tr = _codex_rollout_path(tmp_path, 'rollout-r54-c1.jsonl')
    c1_pre = _cdx_cmd('c1-pre', 'pytest tests/test_before_fgov.py -q', c1_slot, t1_iso)
    c1_pre['payload']['turn_id'] = 't-c1'
    _append(c1_tr, _cdx_meta(c1_slot, '/workspace'), _cdx_start('t-c1'), c1_pre, _cdx_mcp(c1_slot, 't-c1', 'sync_state', {'client_session_id': CSID}, json.dumps({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), ts=t2_iso))
    c1_posts: list[dict] = []
    assert _run_to(_cdx_pay(c1_slot, c1_tr), c1_slot, 'codex', tmp_path, posts=c1_posts, agent_uuid=uuid_b, client_session_id=csid_b) == 'skip_nothing_new'
    assert c1_posts == []
    diag_txt = f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{uuid_b}", "client_session_id": "{csid_b}"}}'
    assert _parse_ob(diag_txt) is None and to._parse_valid_binding_json_lines(diag_txt) is None
    diag_lines = f'Failed to reach server.\n{{"agent_uuid": "{uuid_b}", "client_session_id": "{csid_b}"}}'
    assert _parse_ob(diag_lines) is None and to._parse_valid_binding_json_lines(diag_lines) is None
    other_slot = 'other-slot-54'
    _seed_home_slot_cache(tmp_path, other_slot)
    _rec_inj(other_slot, 'o1')
    other_cur = to.cursor_path(tmp_path, other_slot, 'codex')
    other_cur.parent.mkdir(parents=True, exist_ok=True)
    other_cur.write_text('{}', encoding='utf-8')
    ws_54 = tmp_path / 'ws54'
    (ws_54 / '.unitares').mkdir(parents=True, exist_ok=True)
    (ws_54 / '.unitares' / 'session-one_slot.json').write_text(json.dumps({'host_session_id': other_slot}), encoding='utf-8')
    subprocess.run([sys.executable, str(repo_root / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(ws_54), '--slot', 'one_slot'], check=True)
    assert she._agy_pretool_inject_path(other_slot).exists() and other_cur.exists()
    ro_slot = f'{SLOT}-r54-roll-evict'
    _seed_home_slot_cache(tmp_path, ro_slot, bound_at=t0_iso)
    rob, rot = _agy_tr(tmp_path, monkeypatch, ro_slot)
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2048)
    _rec_inj(ro_slot, 'sy-ro', turn_fp='tfp-orig', last_step=3)
    _append(rot, _agy_user(1, 'go'), {'step_index': 2, 'type': 'PLANNER_RESPONSE', 'content': 'x' * 4096}, _agy_gen(3, 'ok'), _agy_call_step(4, AGY_SYNC, {}, 'sy-ro'), _agy_gen(5, _refused_bind('no_such_agent', surface_context={'resume_rejected_reason': 'stable_session_id_rejected'}), t1_iso))
    ro_info = she._inspect_current_turn_agy_onboards_internal(_agy_pay(ro_slot, rob))
    assert ro_info.refusal_steps and ro_info.refusal_steps[0]['observed_injected_csid'] == CSID
    monkeypatch.setattr(she, '_AGY_TRANSCRIPT_TAIL_BYTES', 2 * 1024 * 1024)
    for ao_cmd in ('pytest -o addopts=--collect-only tests/', 'pytest -o=addopts=--collect-only tests/', "pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
        ao_v = _classify(ao_cmd, tmp_path, output='1 error in 0.1s\n', exit_code='2', slot='cdx:r54:ao', cwd='/workspace')
        assert ao_v['emit'] == 'none'
    bad_bs = {'conversationId': 'c1', 'session_id': 'c2', 'toolCall': _agy_tc('call_mcp_tool', {'ServerName': 'unitares-governance', 'ToolName': 'bind_session', 'Arguments': 'not JSON'})}
    assert _decide_agy(bad_bs)['decision'] == 'deny'
    ho_slot = f'{SLOT}-r54-ho-untaint'
    _seed_home_slot_cache(tmp_path, ho_slot, bound_at=t0_iso)
    ho_tr = _codex_rollout_path(tmp_path, 'rollout-r54-ho.jsonl')
    ho_c_mid = _cdx_cmd('ho-mid', 'pytest tests/test_while_tainted.py -q', ho_slot, t2_iso)
    ho_c_mid['payload']['turn_id'] = 't-ho'
    ho_c_aft = _cdx_cmd('ho-aft', 'pytest tests/test_after_untaint.py -q', ho_slot, t4_iso)
    ho_c_aft['payload']['turn_id'] = 't-ho'
    _append(ho_tr, _cdx_meta(ho_slot, '/workspace'), _cdx_start('t-ho'), _cdx_mcp(ho_slot, 't-ho', 'start_session', _fn(UUID, 'explicit'), json.dumps(_ok_bind(uuid_b, csid_b, is_new=True)), ts=t1_iso), ho_c_mid, _cdx_mcp(ho_slot, 't-ho', 'sync_state', {}, json.dumps({'success': True, 'agent_uuid': UUID, 'verdict': 'proceed'}), ts=t3_iso), ho_c_aft)
    ho_posts: list[dict] = []
    assert _run_to(_cdx_pay(ho_slot, ho_tr), ho_slot, 'codex', tmp_path, posts=ho_posts) == 'sent'
    assert [p['detail']['targets'] for p in ho_posts] == [['tests/test_after_untaint.py']]
    assert '"kind": "foreign_tainted"' in (to._analysis_dir(tmp_path) / 'outcome-tracker-withheld.jsonl').read_text(encoding='utf-8')
    pid_tr = _codex_rollout_path(tmp_path, 'rollout-r54-pid.jsonl')
    _append(pid_tr, _cdx_meta('pid-54', '/workspace'), _cdx_start('t-pid'), {'type': 'response_item', 'payload': {'type': 'mcp_tool_call', 'call_id': 'call-bs54', 'server': 'unitares-governance', 'name': 'bind_session', 'arguments': {'client_session_id': 'secret-bind-csid-54'}}})
    _, pid_st = _col_cdx(str(pid_tr), 'pid-54', home=tmp_path, target_agent_uuid=UUID, target_client_session_id=CSID)
    assert 'secret-bind-csid-54' not in json.dumps(pid_st) and pid_st['pending_codex_id_calls']['call-bs54']['requested_csid_sha'] == to._csid_sha('secret-bind-csid-54')
    assert sb.flatten_kwargs({'kwargs': ''}) == {} and sb.flatten_kwargs({'kwargs': None}) == {}
    assert she._flatten_onboard_tool_args({'kwargs': ''}) == {}
    kw_e_cl = {'session_id': ho_slot, 'tool_name': 'mcp__unitares-governance__sync_state', 'tool_input': {'kwargs': ''}}
    assert gci._decide('claude', kw_e_cl, json.dumps(kw_e_cl))['hookSpecificOutput']['updatedInput']['client_session_id'] == CSID

def test_conflicting_vendor_ids_blank_kwargs_and_prose_json_rejection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from _session_lookup import load_usable_session_for_hook
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('UNITARES_OPERATOR_TOKEN', 'op-token')
    monkeypatch.setenv('UNITARES_HOOK_HOST_PID', str(os.getpid()))
    monkeypatch.chdir(tmp_path)
    now_dt = datetime.now(timezone.utc).replace(microsecond=0)
    t0_iso = _iso_ago(now_dt, 60)
    t1_iso = _iso_ago(now_dt, 40)
    t2_iso = _iso_ago(now_dt, 20)
    t3_iso = _iso_ago(now_dt, 5)
    uuid_b = 'bbbbbbbb-5555-4555-8555-555555555555'
    csid_b = 'agent-b5555'
    repo_root = Path(__file__).resolve().parents[1]
    _seed_home_slot_cache(tmp_path, 'cf-a', bound_at=t0_iso, extra={'host_session_id': 'cf-a'})
    cf_raw = json.dumps({'session_id': 'cf-a', 'conversationId': 'cf-b', 'tool_name': 'mcp__unitares-governance__sync_state', 'tool_input': {}})
    assert load_usable_session_for_hook(tmp_path, cf_raw) == {} and gci._decide('codex', json.loads(cf_raw), cf_raw) is None
    kw_slot = f'{SLOT}-r55-cdx-kw'
    _seed_home_slot_cache(tmp_path, kw_slot)
    kw_tr = _codex_rollout_path(tmp_path, 'rollout-r55-kw.jsonl')
    kw_cmd = _cdx_cmd('kw55-c', 'pytest tests/test_after_kw_bs.py -q', kw_slot, t2_iso)
    kw_cmd['payload']['turn_id'] = 't-kw55'
    _append(kw_tr, _cdx_meta(kw_slot, '/workspace'), _cdx_start('t-kw55'), _cdx_mcp(kw_slot, 't-kw55', 'bind_session', {'client_session_id': csid_b, 'kwargs': ''}, json.dumps({'success': True, 'bound': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b}), ts=t1_iso), kw_cmd)
    assert _run_to(_cdx_pay(kw_slot, kw_tr), kw_slot, 'codex', tmp_path, sender=lambda *_a: 'ok') == 'skip_nothing_new'
    gw_slot = f'{SLOT}-r55-gw'
    _seed_home_slot_cache(tmp_path, gw_slot, bound_at=t0_iso)
    gwb, gwt = _agy_tr(tmp_path, monkeypatch, gw_slot)
    _append(gwt, _agy_user(1, 'gw'))
    gw_bare_id = _agy_pay(gw_slot, gwb, tc=_agy_tc(AGY_USE, {'tool_name': 'identity', 'agent_uuid': uuid_b, 'arguments': {}}))
    assert _decide_agy(gw_bare_id)['decision'] == 'deny'
    gw_empty_inner = _agy_pay(gw_slot, gwb, tc=_agy_tc(AGY_USE, {'tool_name': 'start_session', 'client_session_id': CSID, 'arguments': {'client_session_id': ''}}))
    assert _decide_agy(gw_empty_inner)['decision'] == 'deny'
    unb_slot = f'{SLOT}-r55-unb-gw'
    unb_ws = tmp_path / 'unb55_ws'
    unb_ws.mkdir()
    unbb, unbt = _agy_tr(tmp_path, monkeypatch, unb_slot)
    _append(unbt, _agy_user(1, 'who'), _agy_call_step(2, AGY_USE, {'tool_name': 'identity', 'agent_uuid': uuid_b, 'arguments': {}}, 'ug1'), _agy_gen(3, {'success': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b, 'identity_assurance': {'tier': 'strong', 'caller_proven': True}}, t1_iso))
    assert _recover_status(_agy_pay(unb_slot, unbb), unb_ws, unb_slot) == she._RECOVER_NONE
    assert to._is_codex_readonly_identity_lookup('use_tool', {'tool_name': 'identity', 'agent_uuid': uuid_b, 'arguments': {}}, server_hint='unitares-governance') is True
    st_slot = f'{SLOT}-r55-run-next'
    _seed_home_slot_cache(tmp_path, st_slot)
    stb, stt = _agy_tr(tmp_path, monkeypatch, st_slot)
    st_pay = _agy_pay_json(st_slot, stb, ['/workspace'])
    _append(stt, _agy_user(1, 't1'), _agy_call_step(2, AGY_ID, {'name': 'Peer'}, 'rn1'), _agy_gen(3, '', status='RUNNING'))
    assert _run_to(st_pay, st_slot, 'agy', tmp_path, sender=lambda *_a: 'ok') == 'skip_nothing_new'
    _append(stt, _agy_user(4, 't2'), _agy_run_step(5, 'pytest tests/test_next_turn_ok.py -q', 'c-t2'), _agy_gen(6, f'Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    st_posts: list[dict] = []
    assert _run_to(st_pay, st_slot, 'agy', tmp_path, posts=st_posts) == 'sent' and [p['detail']['targets'] for p in st_posts] == [['tests/test_next_turn_ok.py']]
    _rec_inj('review_demo', 'rd1')
    rd_cur = to.cursor_path(tmp_path, 'review_demo', 'agy')
    rd_cur.parent.mkdir(parents=True, exist_ok=True)
    rd_cur.write_text('{}', encoding='utf-8')
    dot_cur = to.cursor_path(tmp_path, 'review.demo', 'agy')
    dot_cur.write_text('{}', encoding='utf-8')
    subprocess.run([sys.executable, str(repo_root / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(tmp_path), '--slot', 'review.demo'], check=True)
    assert not dot_cur.exists() and rd_cur.exists() and she._agy_pretool_inject_path('review_demo').exists()
    nb_slot = f'{SLOT}-r55-nonbind'
    _seed_home_slot_cache(tmp_path, nb_slot)
    nb_tr = _codex_rollout_path(tmp_path, 'rollout-r55-nb.jsonl')
    nb_cmd = _cdx_cmd('nb55-c', 'pytest tests/test_after_arch_bs.py -q', nb_slot, t3_iso)
    nb_cmd['payload']['turn_id'] = 't-nb55'
    _append(nb_tr, _cdx_meta(nb_slot, '/workspace'), _cdx_start('t-nb55'), _cdx_mcp(nb_slot, 't-nb55', 'bind_session', {'client_session_id': csid_b}, json.dumps({'success': True, 'archived': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b}), ts=t1_iso), nb_cmd)
    nb_posts: list[dict] = []
    assert _run_to(_cdx_pay(nb_slot, nb_tr), nb_slot, 'codex', tmp_path, posts=nb_posts) == 'sent' and [p['detail']['targets'] for p in nb_posts] == [['tests/test_after_arch_bs.py']]

def test_group_writable_two_stops_codex_rebind_and_slot_guards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import _session_lookup as sl
    _env(tmp_path, monkeypatch, pid=True)
    _, t0_iso, t1_iso, t2_iso, t3_iso = _times(60, 40, 20, 5)
    uuid_b = 'bbbbbbbb-2222-4333-8444-555555555555'
    csid_b = 'agent-bbbbbbbb-222'
    gw_slot = 'e5600001-1111-4222-8333-444444444444'
    gw_brain, gw_tr = _agy_tr(tmp_path, monkeypatch, gw_slot)
    _append(gw_tr, _agy_user(0, 'hi'), _agy_call_step(1, AGY_START, {'force_new': True}, 'c-gw'), _agy_gen(2, _ok_bind(is_new=True), t1_iso))
    os.chmod(gw_tr, 436)
    gw_pay = _agy_pay(gw_slot, gw_brain, [tmp_path])
    assert _recover_status(gw_pay, tmp_path, gw_slot) == she._RECOVER_INCONCLUSIVE
    assert _recover_status(gw_pay, tmp_path, gw_slot) == she._RECOVER_INCONCLUSIVE
    start_calls: list[dict] = []

    class _BackstopProbeHandler(http.server.BaseHTTPRequestHandler):

        def do_POST(self) -> None:
            ln = int(self.headers.get('Content-Length', '0'))
            raw = self.rfile.read(ln).decode('utf-8')
            if '"start_session"' in raw:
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
        gw_pay_s = json.dumps(gw_pay)
        for _ in range(2):
            proc = subprocess.run([str(PLUGIN_ROOT / 'hooks' / 'post-stop'), '--host', 'agy'], env=hook_env, cwd=str(tmp_path), input=gw_pay_s, text=True, capture_output=True, timeout=15, check=False)
            assert proc.returncode == 0, proc.stderr
        assert start_calls == []
    finally:
        srv.shutdown()
        srv.server_close()
    cdx_slot = 'e5600002-1111-4222-8333-444444444444'
    _seed_home_slot_cache(tmp_path, cdx_slot, bound_at=t0_iso)
    direct_data = {'session_id': cdx_slot, 'cwd': str(tmp_path), 'tool_name': 'mcp__unitares-governance__store_finding', 'tool_input': {'summary': 's', 'client_session_id': csid_b}}
    dec_direct = gci._decide('codex', direct_data, json.dumps(direct_data))
    assert dec_direct is not None
    assert dec_direct['hookSpecificOutput']['permissionDecision'] == 'deny'
    out_dir = tmp_path / '.unitares' / 'test-outcomes'
    out_dir.mkdir(mode=448, parents=True, exist_ok=True)
    os.chmod(out_dir, 448)
    stale_mk = out_dir / 'tmp99aa11bb.tmp'
    stale_mk.write_text('partial', encoding='utf-8')
    old_ts = time.time() - 7200
    os.utime(stale_mk, (old_ts, old_ts))
    to._prune_stale_cursor_files(out_dir, now=time.time())
    assert not stale_mk.exists()
    ri_slot = 'e5600003-1111-4222-8333-444444444444'
    _seed_home_slot_cache(tmp_path, ri_slot, bound_at=t0_iso)
    ri_tr = _codex_rollout_path(tmp_path, 'rollout-r56-ri.jsonl')
    _append(ri_tr, _cdx_meta(ri_slot, tmp_path), _cdx_start('t-ri', ts=t0_iso), _cdx_ri(t1_iso, {'type': 'mcp_tool_call', 'call_id': 'call-ri-bind', 'server': 'unitares-governance', 'tool': 'bind_session', 'arguments': {'client_session_id': csid_b}}), _cdx_ri(t2_iso, {'type': 'mcp_tool_call_output', 'call_id': 'call-ri-bind', 'output': json.dumps({'bound': True, 'agent_uuid': uuid_b, 'client_session_id': csid_b})}), _cdx_cmd('c-ri-after', 'pytest tests/test_ri_foreign.py -q', ri_slot, t3_iso))
    ri_posts: list[dict] = []
    assert _run_to(_cdx_pay(ri_slot, ri_tr), ri_slot, 'codex', tmp_path, posts=ri_posts) == 'skip_nothing_new'
    assert ri_posts == []
    leg_ws = tmp_path / 'leg_ws'
    for base_d in (tmp_path / '.unitares', leg_ws / '.unitares'):
        base_d.mkdir(parents=True, exist_ok=True)
        lf = base_d / 'session-session_1.json'
        lf.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': 'session_1', 'schema_version': 2}), encoding='utf-8')
        os.chmod(lf, 384)
    assert sl.load_session_for_hook(leg_ws, '{"session_id":"session_1"}').get('uuid') == UUID
    assert sl.load_authoritative_session_for_hook(leg_ws, '{"session_id":"session_1"}').get('uuid') == UUID
    assert sl.colliding_slot_owner_for_hook('{"session_id":"session_1"}') == ''
    for colliding_sid in ('session.1', 'session+1'):
        raw_in = json.dumps({'session_id': colliding_sid})
        assert sl.load_session_for_hook(leg_ws, raw_in) == {}
        assert sl.load_authoritative_session_for_hook(leg_ws, raw_in) == {}
        assert sl.colliding_slot_owner_for_hook(raw_in) == 'session_1'
    clr_ws = tmp_path / 'clr_ws'
    (clr_ws / '.unitares').mkdir(parents=True, exist_ok=True)
    plus_cache = clr_ws / '.unitares' / sl._slot_filename('review+demo')
    plus_cache.write_text(json.dumps({'uuid': UUID, 'client_session_id': CSID, 'slot': 'review+demo', 'host_session_id': 'review+demo', 'schema_version': 2}), encoding='utf-8')
    os.chmod(plus_cache, 384)
    dot_inj = she._agy_pretool_inject_path('review.demo')
    _rec_inj('review.demo', 'c-dot-clr')
    assert dot_inj.exists()
    clr_proc = subprocess.run([sys.executable, str(PLUGIN_ROOT / 'scripts' / 'session_cache.py'), 'clear', 'session', '--workspace', str(clr_ws), '--slot', 'review.demo'], env={'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(tmp_path)}, text=True, capture_output=True, timeout=10, check=False)
    assert clr_proc.returncode == 0
    assert plus_cache.exists()
    assert not dot_inj.exists()
    nested_sub = {'force_new': True, 'spawn_reason': '', 'kwargs': json.dumps({'parent_agent_id': UUID, 'spawn_reason': 'subagent'})}
    assert to._codex_driver_onboard_call_meta('start_session', nested_sub, server_hint='unitares-governance') is None
    nested_drv = {'force_new': True, 'spawn_reason': 'subagent', 'kwargs': json.dumps({'parent_agent_id': UUID, 'spawn_reason': 'compaction'})}
    meta_drv = to._codex_driver_onboard_call_meta('start_session', nested_drv, server_hint='unitares-governance')
    assert meta_drv is not None
    assert meta_drv['tool'] == 'start_session'
    arr_hdr = f'Created At: {t1_iso}\nCompleted At: {t1_iso}\n\n' + json.dumps([{'type': 'text', 'text': json.dumps(_ok_bind())}])
    parsed_arr = _parse_ob(arr_hdr)
    assert parsed_arr is not None
    assert parsed_arr['uuid'] == UUID
    assert parsed_arr['client_session_id'] == CSID
    assert sb.canonical_inner_tool_name(AGY_SYNC) == 'sync_state'
    assert sb.canonical_inner_tool_name('mcp_unitares_governance_store_finding') == 'store_finding'
    with pytest.raises(sb.InvalidCallArgumentsError):
        sb.canonical_inner_tool_name('mcp_other-server_sync_state')
