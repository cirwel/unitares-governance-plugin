"""Cross-harness verified test outcome extraction and red-step suppression.""";from __future__ import annotations;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;AN=Path(__file__).resolve().parents[1];sys.path.insert(0,str(AN / 'scripts'));import test_outcomes as to;AI='32cf1877-8670-465e-bae5-9357c1a96f14';AA='c9e0ec04-30e8-42cf-b771-362e159bab5e';AC='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;_dq=time;update_session_cache=scio.update_session_cache;resolve_proof_session_file=sl.resolve_proof_session_file;_eg=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;AB='client_session_id';AF='/workspace';AK='agent_uuid';A8='schema_version';A3='start_session';BE='foreign_tainted';BH='resolved_after_s';B3='%Y-%m-%dT%H:%M:%SZ';AS='session_id';A4='step_index';BI='prior_process';A9='--workspace';BA='test_passed';CW='UNITARES_OPERATOR_TOKEN';BP='bind_session';B4='conversationId';B9='onboard_origin';BM='run_command'
B5='pre-governance-call';CT='post-identity';DB='prior_process_reason';BF='tool_input';BY='tool_response';BZ='tool_use_id';AT='tool_name';FA='ambiguous_output';CM='skip_disabled';EZ='lineage_state';C5='identity_assurance';EI='bound_identity';EB='structuredContent';AG='mcp_unitares-governance_start_session';AM='mcp_unitares-governance_sync_state';B6='mcp_unitares-governance_identity';DC='mcp_unitares-governance_bind_session';AQ='mcp_unitares-governance_use_tool';AZ='mcp_unitares-governance_check_working_state';AR='mcp__unitares-governance__start_session';AV='mcp__unitares-governance__sync_state';CP='mcp__unitares-governance__identity';A2='mcp__unitares-governance__bind_session';BS='mcp__unitares-governance__use_tool';FK='mcp__unitares-governance__check_working_state';A0='unitares-governance';A1='harness_backstop';BL='server_rejected';AJ='success';AH='codex';B0='_AGY_TRANSCRIPT_TAIL_BYTES';CZ='[test-cache] MISS\n1 passed in 0.1s\n';AO='content';A6='decision';CX='PLANNER_RESPONSE';CY='identity_status';BG='explicit';CK='MAX_GAP_BIND_SCAN_BYTES';DD='hookSpecificOutput';BU='arguments';C0='retryable_failure';AL='--host';BN='identity';CF='sync_state';CD='cache_bound_at';CV='response_text';CB='2 passed in 0.1s\n';BJ='targets';DN='.system_generated';A7='--slot';BX='toolCall';BB='status'
DV='permissionDecision';CU='host_session_id';BO='resumed';CL='overwrite';BQ='completed';DW='CommandExecution';C1='UNITARES_HOOK_HOST_PID';CG='bound_at';B1='session';C6='prefix_verify_next_block';DX='scan_incomplete';AY='detail';CC='agent_id';C7='session_123';EJ='_explicitly_unproven';DO='caller_proven';A5='utf-8';BV='is_new';C2='_step_bound_at';DE='antigravity';C4='parent_agent_id';C8='USER_INPUT';DF='session_cache.py';D6='continuity_token';DP='spawn_reason';DJ='test_failed';EC='22222222-2222-4222-8222-222222222222';BR='command';DQ='session.123';DR='_state_lock';ED='slot_collision';ET='ambiguous_compound';DY='disabled_skip_until_offset';DK='_recompute_prefix_shas_for_rewinds';CH='offset';DZ='2026-12-25T12:00:01+00:00';D0='2026-12-25T12:00:00+00:00';DG='thread_id';D1='/workspace/repo-a';E0='credentials_withheld';D8='check_working_state';EK='rebind_refused';EL='item_completed';D7='session+123';D2='user_input';D3='output.txt';DL='outcome_type';D9='rejected_host_proc';EM='UNITARES_TEST_OUTCOMES';EE='UNITARES_OPERATOR_TOKEN_FILE';BW='result';E1='aggregated_output';B7='allow';EN='SYSTEM_MESSAGE';EO='cursor_prefix_sha256';EP='UNITARES_SECRETS_ENV';C9='turn_id';DA='created';EQ='_non_binding';E2='rejected_binding';EX='session_resolution_source'
EF='2026-12-25T11:59:00+00:00';FB='orchestrated_resume';DS='response';EG='scope_keys';ER='review.demo';CE='resume';CN='summary';D4='op-token';EU='post-checkin';EV='completed_at';AW='uuid';AX='type';B8='none';CA='emit';CO='tool';CR='slot';CS='sent';D5='bound';DM='deny';EH='failed';DT='name';EW='--json';E3='subagent';S0D='./scripts/dev/test-cache.sh --quick';E5='call_id';E6='RUNNING';F2='_positive_mint';FL='force_new';FM='exit_code';E4='kwargs';FC='scripts';FD='GENERIC';F3='resume_failed';F4='cold_gap_scan';F5='agent-current';GZ='rejected_coincidental';S0Q='_superseded_by_in_turn_eviction';EA='text';G0='GAP_SCAN_CHUNK_BYTES';FP='session_1';GG='last_checkin_ts';GH='completed_at_ms';E7='claude';FR='edit_count';G1='_PREFIX_BLOCK_BYTES';GI='UNITARES_OUTCOME_UNIX_SOCKET';S10='/usr/bin:/bin:/usr/local/bin';GJ='transcriptPath';GK='requested_csid';S13='{"session_id":"session_1"}';S14='explicit_client_session_id';FS='milestone';G2='file:///workspace';S17='ANTIGRAVITY_APP_DATA_DIR';ES='kind';FG='turn 1';FH='device';F6='tool_calls';F7='compaction';GL='item_started';S1E='_server_proven_identity';FQ='refused';FT='sessions';G3='XDG_CONFIG_HOME';S1I='observed_injected_csid';S1J='file:///workspace/repo';S1K='UNITARES_OUTCOME_TOKEN';FE='steps';E8='clear'
FN='call_1';F8='turn-real';F9='monotonic';GM='secrets.env';GN='review_demo';GO='review+demo';GP='--file-path';S1U='artifactDirectoryPath';EY='DONE';G4='Content-Length';S1X='2026-12-20T00:00:00Z';FI='inode';FJ='error';FU='verdict';FV='proceed';FW='payload';FX='--merge';GQ='t-dis-bind';G5='mcp_tool_call';G6='agent-foreign';S27='secret-bind-csid-54';S28='binding_incarnation';S29='_trusted_transcript';S2A='1 passed in 0.10s\n';S2B='1 passed in 0.01s\n';GA='|evicted';S2D='secret-raw-csid-53';S2E='explicit_sent_csid';S2F='codex:r32:pkggroup';S2G='3 passed in 0.1s\n';E9='item';GR='bump-edit';S2J='uncertain_timeout';S2K='permanent_failure';S2L='excluded_turn_ids';S2M='early_in_big_turn';S2N='cursor_block_shas';S2O='_lineage_rejected';FY='turn-2';GB='--stamp';G7='sidecar_r68';G8='rejected_at';G9='r70-cdx-amb';GS='use_tool';GT='stepless';GU='/bin/zsh';S2X='suppress_reason';S2Y='agent-sibling-b';S2Z='agent-new-owner';HA='renumbered';HB='agent-sb-b';S32='workspacePaths';S33='raw_governance';S34='partial_failed';S35='codex:r7:scope';S36='codex:param:u1';GC='turn-1';GD='server';GE='pytest';GF='.codex';FO='tier';FZ='start';GV='t-proof';GW='t-dis-1';GX='records';GY='isError';HC='session.1';HD='same_noid';S3J='rollout.jsonl';S3K='call_mcp_tool'
def _d0(tmp_path,monkeypatch,*,home=True,token=D4,pid=False,outcomes=None):
 for k in(EE,EP,'UNITARES_SECRETS_FILE',S1K,'UNITARES_OUTCOME_TOKEN_FILE',GI):
  monkeypatch.delenv(k,raising=False)
 if home:
  monkeypatch.setenv('HOME',str(tmp_path))
 if token is not None:
  monkeypatch.setenv(CW,token)
 if pid:
  monkeypatch.setenv(C1,str(os.getpid()))
 if outcomes is not None:
  monkeypatch.setenv(EM,outcomes)
def _a3(dt,seconds):
 return(dt - timedelta(seconds=seconds)).strftime(B3)
def _b5(*ages):
 now=datetime.now(timezone.utc).replace(microsecond=0);return(now,*(_a3(now,a)for a in ages))
def _am(tmp_path,monkeypatch,slot=AI):
 return _ei(tmp_path,monkeypatch,slot=slot)
def _b0(payload,slot=AI,state=None,*,bound=False,**kw):
 if bound:
  kw.update(target_agent_uuid=AA,target_client_session_id=AC)
 return to.collect_agy_commands(payload,{}if state is None else state,slot=slot,**kw)
def _b1(payload,slot=AI,state=None,*,bound=False,**kw):
 if bound:
  kw.update(target_agent_uuid=AA,target_client_session_id=AC)
 raw=payload if isinstance(payload,str)else json.dumps(payload);return to.collect_codex_commands(raw,{}if state is None else state,slot=slot,**kw)
def _b9(home,slot=AI):
 return home / '.unitares' / _slot_filename(slot)
def _cr(path):
 return json.loads(path.read_text(encoding=A5))
def _cx(path,obj):
 path.write_text(json.dumps(obj),encoding=A5)
def _fn(parent=None,reason=None,**kw):
 d:dict={FL:True}
 if parent is not None:
  d[C4]=parent
 if reason is not None:
  d[DP]=reason
 d.update(kw);return d
def _c5(host,sid,cwd,tool,inp,**extra):
 d={AS:sid,'cwd':str(cwd),AT:tool,BF:inp,**extra};return gci._decide(host,d,_jd(d))
def _du(slot,uid=AA,cid=AC,**extra):
 return{AW:uid,AB:cid,CR:slot,A8:2,**extra}
AP='Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n';BK='1 passed in 0.1s\n';AU='1 failed in 0.1s\n';DH='http://127.0.0.1:9'
def _ex(tmp_path,monkeypatch,**kw):
 _d0(tmp_path,monkeypatch,**kw);monkeypatch.chdir(tmp_path)
def _e4(home):
 return _b6(to._analysis_dir(home))
def _s(tag):
 return f'{AI}-{tag}'
def _ej(step,content):
 return{A4:step,AX:EN,AO:content}
F0='11111111-2222-4333-8444-555555555555';F1='agent-11111111-222';CI='outcome-tracker-withheld.jsonl'
def _dm(workspace,slot,*,name='ag',mtype=AH,harness=AH,url=DH,post_json=None,**kw):
 return oh.run_onboard(server_url=url,agent_name=name,model_type=mtype,workspace=workspace,slot=slot,host_harness=harness,post_json=post_json,**kw)
def _b2(val):
 return{AX:EA,EA:_jd(val)if isinstance(val,(dict,list))else val}
SV=to.SCHEMA_VERSION;AE='skip_nothing_new';C3='skip_stale_binding';FF='withheld';DI='budget_exhausted';BC='post_failed';_e7=sb.evict_if_stale;_c4=sb.current_host_process_anchor;_e8=to._collect_and_classify_unlocked;_d8=she._agy_governance_call_sent_csid;_c7=to._codex_governance_call_sent_csid;_df=to._codex_driver_onboard_call_meta;_e1=to._is_codex_readonly_identity_lookup;_aq=to._parse_valid_binding_json_lines;_dz=she.load_agy_pretool_injections;_d4=sl.load_authoritative_session_for_hook;_d9=sl.colliding_slot_owner_for_hook
def _dg(base):
 return base / '.unitares'
def _as(hook,*args,env=None,cwd=None,inp=None,check=False):
 return subprocess.run([str(AN / 'hooks' / hook),*args],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check)
def _e5(candidates,slot=AI,**kw):
 return she.resolve_agy_turn_candidates(candidates,slot=slot,**kw)
def _ay(text,**kw):
 return she._parse_onboard_json_lines(text,**kw)
def _bi(payload,**kw):
 return she._inspect_current_turn_agy_onboards_internal(payload,**kw)
def _a8(slot,call_id,tool=CF,csid=AC,**kw):
 if 'turn_fp' not in kw and 'last_step' not in kw and call_id:
  app_d=os.environ.get(S17,'');tp=Path(app_d)/ 'brain' / slot / DN / 'logs' / 'transcript.jsonl' if app_d else None
  if tp is not None and tp.is_file():
   aa=tp.read_bytes().splitlines();tfp=she._compute_agy_turn_fp_from_lines(aa,truncated_at_start=False,transcript_path=str(tp))
   if tfp:
    kw['turn_fp']=tfp
   for r_ln in reversed(aa):
    try:
     ent=json.loads(r_ln)
    except Exception:
     continue
    if isinstance(ent,dict)and ent.get(AX)==CX and isinstance(ent.get(A4),int):
     tcs=ent.get(F6)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in tcs)):
      kw['last_step']=ent[A4];break
 return she.record_agy_pretool_injection(slot,call_id=call_id,tool=tool,csid=csid,**kw)
def _bj(call_id,command,thread_id=AI,timestamp=None,*,turn_id=None,status=BQ,code=0,output=BK):
 return _eh(call_id,command,turn_id=turn_id,status=status,code=code,output=output,thread_id=thread_id,timestamp=timestamp)
def _ah(payload,raw=None):
 return gci._decide_agy(payload,json.dumps(payload)if raw is None else raw)
def _cy(payload,raw=None):
 return gci._agy_effective_binding(payload,json.dumps(payload)if raw is None else raw)
def _bv(payload,workspace,slot):
 return she._recover_agy_identity_with_status(payload,workspace=workspace,slot=slot)
def _cb(cmd):
 return{'CommandLine':cmd}
def _bz(step,user_input):
 return{A4:step,AX:C8,D2:user_input}
def _a6(step,content):
 return{A4:step,AX:C8,AO:content}
def _al(name,args,cid=None):
 if cid is None:
  return{DT:name,'args':args}
 return{'id':cid,DT:name,'args':args}
def _bx(step,*calls):
 return{A4:step,AX:CX,F6:list(calls)}
def _aw(step,name,args,cid=None):
 return _bx(step,_al(name,args,cid))
def _ak(step,cmd,cid=None):
 return _bx(step,_al(BM,_cb(cmd),cid))
def _an(step,content,completed_at=None,*,status=EY,kind=FD):
 text=json.dumps(content)if isinstance(content,(dict,list))else content;row:dict={A4:step,AX:kind,BB:status,AO:text}
 if completed_at is not None:
  row[EV]=completed_at
 return row
def _d6(ts,summary=BK,*,end_ts=None,code=0):
 done=ts if end_ts is None else end_ts;return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'
def _a5(step,ts,summary=BK,*,completed_at=None,end_ts=None,code=0,status=EY,kind=FD):
 return _an(step,_d6(ts,summary,end_ts=end_ts,code=code),completed_at,status=status,kind=kind)
def _ao(cid,adir,ws=None,*,tc=None):
 row:dict={B4:cid,S1U:str(adir)}
 if ws is not None:
  row[S32]=[str(p)for p in ws]if isinstance(ws,list)else ws
 if tc is not None:
  row[BX]=tc
 return row
def _dx(sid,tr):
 return{AS:sid,'transcript_path':str(tr)}
def _au(sid,tr):
 return json.dumps(_dx(sid,tr))
def _ee(cid,adir,ws=None,*,tc=None):
 return json.dumps(_ao(cid,adir,ws,tc=tc))
def _db(agent_uuid=AA,csid=AC,*,is_new=False):
 return{AJ:True,AK:agent_uuid,AB:csid,BV:is_new}
def _eu(reason,surface_context='mcp'):
 return{FQ:True,'surface_context':surface_context,'reason':reason}
def _ap(reason='no_such_agent'):
 return _eu(reason,surface_context={'resume_rejected_reason':'stable_session_id_rejected'})
def _b7(sid,cwd=None):
 aa:dict={'id':sid}
 if cwd is not None:
  aa['cwd']=str(cwd)
 return{AX:'session_meta',FW:aa}
def _b3(payload,*,ts=None):
 row:dict={AX:'event_msg',FW:payload}
 if ts is not None:
  row['timestamp']=ts
 return row
def _ar(turn_id=None,*,ts=None):
 p:dict={AX:'task_started'}
 if turn_id is not None:
  p[C9]=turn_id
 return _b3(p,ts=ts)
def _d1(ts,payload):
 return{AX:'response_item','timestamp':ts,FW:payload}
def _ds(thread_id,turn_id,item,*,kind=EL):
 return{AX:kind,DG:thread_id,C9:turn_id,E9:item}
def _e(tool,arguments,result,*,status=BQ,server=A0,itype='McpToolCall'):
 res={AO:[{AX:EA,EA:json.dumps(result)}]}if isinstance(result,dict)and AO not in result and(EB not in result)else result;return{AX:itype,GD:server,CO:tool,BU:arguments,BB:status,BW:res}
def _es(thread_id,turn_id,tool,arguments,result,*,ts=None,kind=EL,status=BQ,server=A0,itype='McpToolCall'):
 return _b3(_ds(thread_id,turn_id,_e(tool,arguments,result,status=status,server=server,itype=itype),kind=kind),ts=ts)
def _e3(command,home,*,output=BK,exit_code='0',slot='codex:s1:u1',**kw):
 return to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**kw)
def _ea(payload,slot,host,home,*,posts=None,agent_uuid=AA,client_session_id=AC,server_url='http://127.0.0.1:8767',**kw):
 if posts is not None and 'sender' not in kw:
  kw['sender']=lambda _u,_t,b:(posts.append(b),True)[1]
 raw=payload if isinstance(payload,str)else json.dumps(payload);return to.run(raw,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**kw)
def _ac(path,*rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('a',encoding=A5)as fh:
  for row in rows:
   fh.write(json.dumps(row)+ '\n')
 os.chmod(path,384)
def _bd(home,name=S3J):
 return home / GF / FT / '2026' / '12' / '25' / name
@pytest.fixture
def codex_transcript(tmp_path:Path)-> Path:
 path=_bd(tmp_path,S3J);_ac(path,_b7(AI),_ar());return path
def _eh(call_id,command,*,turn_id=None,status=BQ,code=0,output='',thread_id=AI,timestamp=None):
 aa:dict={AX:EL,DG:thread_id,E9:{'id':call_id,AX:DW,BB:status,BR:command,'cwd':AF,FM:code,E1:output}}
 if turn_id is not None:
  aa[C9]=turn_id
 row:dict={AX:'event_msg',FW:aa}
 if timestamp is not None:
  row['timestamp']=timestamp
 return row
def _ei(tmp_path,monkeypatch,slot=AI):
 aa=tmp_path / 'agy-app';ab=aa / 'brain' / slot;ac=ab / DN / 'logs' / 'transcript.jsonl';ac.parent.mkdir(parents=True,exist_ok=True);monkeypatch.setenv(S17,str(aa));return(ab,ac)
def _bm(home,slot=AI,bound_at=None,*,uuid=AA,csid=AC,extra=None):
 from _session_lookup import _slot_filename;aa=_dg(home)/ _slot_filename(slot);aa.parent.mkdir(parents=True,exist_ok=True);ab:dict=_du(slot,uuid,csid)
 if bound_at is not None:
  ab[CG]=bound_at
 if extra:
  ab.update(extra)
 aa.write_text(json.dumps(ab),encoding=A5);os.chmod(aa,384);return aa
def _ae(tmp_path,monkeypatch,slot=AI,bound_at=None,**kw):
 _bm(tmp_path,slot,bound_at,**kw);return _am(tmp_path,monkeypatch,slot)
def _ag(tmp_path,slot=AI,name=S3J,bound_at=None,**kw):
 _bm(tmp_path,slot,bound_at,**kw);return _bd(tmp_path,name)
def _e2(step,cmd,cid,ts,summary=BK,**kw):
 return(_ak(step,cmd,cid),_a5(step + 1,ts,summary,**kw))
def _a7(stem):
 return f'pytest tests/test_{stem}.py -q'
def _b6(path):
 path.mkdir(parents=True,exist_ok=True);return path
def _ce(step,name,args,cid,content,completed_at=None,**kw):
 return(_aw(step,name,args,cid),_an(step + 1,content,completed_at,**kw))
def _c6(sid,turn_id=None,cwd=AF,*,ts=None):
 return(_b7(sid,cwd),_ar(turn_id,ts=ts))
_jd=json.dumps
def _bo(path,obj):
 _cx(path,obj);os.chmod(path,384)
def _dc(posts):
 return[p[AY][BJ]for p in posts]
def _c8(invs):
 return[x[BR][BJ]for x in invs]
def _a1(payload,slot,host,home,expected=CS,**kw):
 posts:list[dict]=[];assert _ea(payload,slot,host,home,posts=posts,**kw)==expected;return posts
def _cl(cid,adir):
 return _ao(cid,adir,[AF])
def _bp(cid,adir):
 return _ee(cid,adir,[AF])
def _cv(*cli_args,env=None,check=False):
 return subprocess.run([sys.executable,str(AN / FC / DF),*cli_args],env=env,text=True,capture_output=True,timeout=10,check=check)
def _a4(cid,adir,name,args,call_id=None):
 return _ao(cid,adir,tc=_al(name,args,call_id))
def _d7(tr,slot,home,state=None,**kw):
 return _b1(str(tr),slot,state,home=home,**kw)
def _ax(tr,slot,home,expected=CS,**kw):
 return _a1(_dx(slot,tr),slot,AH,home,expected,**kw)
def _cg(adir,slot,home,expected=CS,**kw):
 return _a1(_cl(slot,adir),slot,'agy',home,expected,**kw)
def _ep(adir,slot=AI,state=None,**kw):
 return _b0(_cl(slot,adir),slot,state,**kw)
def _bk(tr,slot,home,**kw):
 return _ea(_dx(slot,tr),slot,AH,home,**kw)
def _cz(adir,slot,home,**kw):
 return _ea(_cl(slot,adir),slot,'agy',home,**kw)
def _e6(cid,adir,ws,slot=None):
 return _bv(_ao(cid,adir,[ws]),ws,cid if slot is None else slot)
def _ey(ts,cid,tool,args,server=A0):
 return _d1(ts,{AX:G5,E5:cid,GD:server,CO:tool,BU:args})
def _eq(ts,cid,out):
 return _d1(ts,{AX:'mcp_tool_call_output',E5:cid,'output':_jd(out)if isinstance(out,(dict,list))else out})
def _rt(path):
 return path.read_text(encoding=A5)
def _wt(path,text):
 path.write_text(text,encoding=A5)
def _cq(monkeypatch,path):
 monkeypatch.setenv('HOME',str(path))
def _cj(home,slot,host):
 return to.cursor_path(home,slot,host)
BD=she._RECOVER_COMMITTED;B2=she._RECOVER_NONE;BT=she._RECOVER_INCONCLUSIVE;UUID_B='bbbbbbbb-2222-4333-8444-555555555555';AD='agent-bbbbbbbb-222'
def _ek(val):
 res=to._parse_entry_timestamp(val);assert res is not None;return res
def _e0(an_dir,scope):
 return to._resolution_ledger_path(an_dir,scope)
def _d(slot):
 return she._agy_pretool_inject_path(slot)
def _el(slot):
 return she._agy_turn_mint_marker_path(slot)
def _bw(path,text):
 _wt(path,text);os.chmod(path,384)
def _cm(cid,adir,ws):
 return _ao(cid,adir,[ws])
def _dt(uid,cid,anchor,at):
 return{BI:True,DB:BL,E2:f'{uid}:{cid}',D9:anchor,G8:at}
CJ={'tier':'strong',DO:True};DU={AJ:True,'tool':D8,CY:'unbound','state_summary':{BB:'⚪ unbound'},'next_action':{'tool':A3,'note':'No active agent owns this client_session_id.'}}
def _d5(home,**extra):
 d={'PATH':os.environ.get('PATH',S10),'HOME':str(home)};d.update(extra);return d
def _ad(agent_uuid=AA,csid=AC):
 return _db(agent_uuid,csid,is_new=True)
def _tf(stem):
 return[f'tests/test_{stem}.py']
def _t(*stems):
 return[_tf(s)for s in stems]
def _er(cid,adir,name,args,call_id=None):
 return _ah(_a4(cid,adir,name,args,call_id))
def _en(call_id,turn_id,command,thread_id=AI,timestamp=None,**kw):
 return _bj(call_id,command,thread_id,timestamp,turn_id=turn_id,**kw)
def _ab(call_id,turn_id,stem,thread_id=AI,timestamp=None,**kw):
 return _en(call_id,turn_id,_a7(stem),thread_id,timestamp,**kw)
def _aj(step,stem,cid,ts,summary=BK,**kw):
 return _e2(step,_a7(stem),cid,ts,summary,**kw)
def _ba(monkeypatch,val):
 monkeypatch.setenv(EM,val)
def _dw(payload):
 return{AX:'response_item',FW:payload}
def _c0(call_id,name,args=None,*,ts=None):
 arg_s=args if isinstance(args,str)else _jd({}if args is None else args);p={AX:'function_call',E5:call_id,DT:name,BU:arg_s};return _d1(ts,p)if ts is not None else _dw(p)
def _ck(call_id,output,*,ts=None):
 out_s=output if isinstance(output,str)else _jd(output);p={AX:'function_call_output',E5:call_id,'output':out_s};return _d1(ts,p)if ts is not None else _dw(p)
def _bb(command,home,cwd=None,output=BK,exit_code='0',slot='codex:s1:u1',now=None,**kw):
 if cwd is not None:
  kw['cwd']=cwd
 if now is not None:
  kw['now']=now
 return _e3(command,home,output=output,exit_code=exit_code,slot=slot,**kw)
def _az(candidates,current=None,inherited=False,slot=AI,**kw):
 return _e5(candidates,slot,current=current,inherited=inherited,**kw)
def _ai(step,args,cid,content,completed_at=None,**kw):
 return _ce(step,AG,args,cid,content,completed_at,**kw)
def _at(step,args,cid,content,completed_at=None,**kw):
 return _ce(step,AM,args,cid,content,completed_at,**kw)
def _bc(step,args,cid,content,completed_at=None,**kw):
 return _ce(step,DC,args,cid,content,completed_at,**kw)
def _bu(step,args,cid,content,completed_at=None,**kw):
 return _ce(step,B6,args,cid,content,completed_at,**kw)
def _u4(prefix):
 return f'{prefix}-1111-4222-8333-444444444444'
def _bl(text,*,key=EA,ts=None):
 return _b3({AX:'agent_message',key:text},ts=ts)
def _cs(val=AC):
 return{AB:val}
def _hs(val):
 return{CU:val}
def _ut(tool_name,arguments=None):
 return{AT:tool_name,BU:{}if arguments is None else arguments}
def _a2(agent_uuid=AA,csid=None):
 d:dict={AJ:True,D5:True,AK:agent_uuid}
 if csid is not None:
  d[AB]=csid
 return d
def _cc(step,content):
 return{A4:step,AX:CX,AO:content}
def _by(*calls):
 return{AX:CX,F6:list(calls)}
def _b8(content,status=EY):
 text=_jd(content)if isinstance(content,(dict,list))else content;return{AX:FD,BB:status,AO:text}
def _et(sid,tid,tool,args,res,ts=None,**kw):
 return _es(sid,tid,tool,args,res,ts=ts,**kw)
def _cd(resp,tool,seen='',uid=AA,cid=AC,tainted=False,**kw):
 return to._apply_slot_binding_event(resp,tool=tool,prior_seen_uuid=seen,target_agent_uuid=uid,target_client_session_id=cid,prior_tainted=tainted,**kw)
def _af(path,sid,tid,*rows,cwd=AF,ts=None):
 _ac(path,*_c6(sid,tid,cwd,ts=ts),*rows)
def _aa(path,step,prompt,*rows):
 _ac(path,_bz(step,prompt),*rows)
def _da(slot,uid,cid,anchor,at=None):
 d=_du(slot,uid,cid,prior_process=True,prior_process_reason=BL,rejected_binding=f'{uid}:{cid}',rejected_host_proc=anchor)
 if at is not None:
  d[G8]=at
 return d
def _co(cmd,cwd):
 return{'CommandLine':cmd,'Cwd':cwd}
def _do(uid=AA,cid=AC,ia=CJ):
 return{AJ:True,AK:uid,AB:cid,C5:ia}
def _c3(val,*,dump=False):
 return{E4:_jd(val)if dump else val}
def _av(pay,slot,home,**kw):
 return _ea(pay,slot,AH,home,**kw)
def _be(pay,slot,home,**kw):
 return _ea(pay,slot,'agy',home,**kw)
def _ci(cid,cmd,code=0,out=BK,cwd=AF,status=BQ):
 return{'id':cid,AX:DW,BB:status,BR:cmd,'cwd':cwd,FM:code,E1:out}
def _c1(sid,tid,s_ms,e_ms,item,kind=EL):
 return{AX:kind,DG:sid,C9:tid,'started_at_ms':s_ms,GH:e_ms,E9:item}
def _ct(val):
 return{AO:[_b2(val)]}
def _dn(sc,txt):
 return{EB:sc,AO:[_b2(txt)]}
def _dd(sid,tool,inp):
 return{AS:sid,AT:tool,BF:inp}
def _bg(adir,slot=AI,state=None,**kw):
 return _ep(adir,slot,state,bound=True,**kw)
def _bn(tr,slot,home,state=None,**kw):
 return _d7(tr,slot,home,state,bound=True,**kw)
def _a0(mp,target,name,val):
 mp.setattr(target,name,val)
def _br(mp,key,val):
 mp.setenv(key,val)
def _cp(mp,key):
 mp.delenv(key,raising=False)
def _cn(payload):
 assert _ah(payload)[A6]==B7
def _cf(payload):
 out=_ah(payload);assert out[A6]==DM;return out
def _ev(cid,adir,name,args,call_id=None):
 assert _er(cid,adir,name,args,call_id)[A6]==B7
def _em(cid,adir,name,args,call_id=None):
 out=_er(cid,adir,name,args,call_id);assert out[A6]==DM;return out
def _dy(host,sid,cwd,tool,inp,**extra):
 out=_c5(host,sid,cwd,tool,inp,**extra);assert out is not None and out[DD][DV]==DM;return out
CQ='mcp__unitares-governance__store_finding'
def _bf(posts,*stems):
 assert _dc(posts)==_t(*stems)
def _bh(invs,*stems):
 assert _c8(invs)==_t(*stems)
def _bs(tr,slot,home,*stems,**kw):
 posts=_ax(tr,slot,home,**kw);_bf(posts,*stems);return posts
def _c(adir,slot,home,*stems,**kw):
 posts=_cg(adir,slot,home,**kw);_bf(posts,*stems);return posts
def _dj(tr,slot,home,**kw):
 posts:list[dict]=[];assert _bk(tr,slot,home,posts=posts,**kw)==AE and posts==[]
def _eo(adir,slot,home,**kw):
 posts:list[dict]=[];assert _cz(adir,slot,home,posts=posts,**kw)==AE and posts==[]
def _de(home,slot):
 return _cr(_cj(home,slot,AH))
def _acur(home,slot):
 return _cr(_cj(home,slot,'agy'))
def _bq(home,slot=AI):
 return _cr(_b9(home,slot))
def _ew(out):
 return out is not None and out[DD][DV]==DM
def _dv(host,data):
 return gci._decide(host,data,_jd(data))
def _bt(pay,ws,slot,exp):
 assert _bv(pay,ws,slot)==exp
def _dk(cid,adir,ws,exp,slot=None):
 assert _e6(cid,adir,ws,slot)==exp
def _a9(v,emit,*,kind=...,reason=...,targets=...,passed=...,failed=...):
 assert v[CA]==emit
 if kind is not ...:
  assert v[ES]==kind
 if reason is not ...:
  assert v[S2X]==reason
 if targets is not ...:
  assert v[BJ]==targets
 if passed is not ...:
  assert v['passed']==passed
 if failed is not ...:
  assert v[EH]==failed
def _dr(cid,adir,args,call_id=None):
 return _em(cid,adir,AG,args,call_id)
def _ef(cid,adir,args,call_id=None):
 _ev(cid,adir,AG,args,call_id)
def _d2(tr,slot,home,state=None,**kw):
 invs,st=_bn(tr,slot,home,state,**kw);assert invs==[]and st[BE]is True;return st
def _eb(adir,slot=AI,state=None,**kw):
 invs,st=_bg(adir,slot,state,**kw);assert invs==[]and st[BE]is True;return st
def _d3(home,slot=AI,bound_at=None,**kw):
 return _bm(home,slot,bound_at,extra=_hs(slot),**kw)
def _dh(*cli_args,env=None):
 p=_cv(*cli_args,env=env);assert p.returncode==0,p.stderr;return p
def _c2(tmp_path,monkeypatch):
 _d0(tmp_path,monkeypatch,pid=True)
def _dp(tmp_path,monkeypatch):
 _ex(tmp_path,monkeypatch,pid=True)
def _dl():
 return _ad(UUID_B,AD)
def _b4(sid,tid,args,res,ts=None,**kw):
 return _et(sid,tid,A3,args,res,ts,**kw)
def _ec(sid,tid,args,res,ts=None,**kw):
 return _et(sid,tid,CF,args,res,ts,**kw)
def _ed(sid,tid,args,res,ts=None,**kw):
 return _et(sid,tid,BN,args,res,ts,**kw)
def _c9(sid,tid,args,res,ts=None,**kw):
 return _et(sid,tid,BP,args,res,ts,**kw)
def _cu(cid,adir,args,call_id=None):
 return _a4(cid,adir,AG,args,call_id)
def _di(cid,adir,args,call_id=None):
 return _a4(cid,adir,AM,args,call_id)
def _e9(cid,adir,args,call_id=None):
 return _a4(cid,adir,B6,args,call_id)
def _ez(cid,adir,args,call_id=None):
 return _a4(cid,adir,DC,args,call_id)
def test_classifier_distinguishes_regressions_from_red_steps_cache_hits_and_nested_output(tmp_path):
 tp=tmp_path;vh=_bb("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",tp,output='',now=1000.0);_a9(vh,B8,kind='not_a_test_run',reason='pytest_only_inside_heredoc');vs=_bb('pytest -xvs -rA -n4 tests/test_bits.py',tp,output='3 passed in 0.10s\n');_a9(vs,BA,targets=_tf('bits'));lc='[test-cache] HIT — full (cached 3m ago)\n' + 'warning line\n' * 2000 + '===== 140 passed in 9.80s =====\n';assert len(lc)> 20000;vl=_bb('./scripts/dev/test-cache.sh --quick -- -m smoke',tp,output=lc);_a9(vl,B8,reason='test_cache_hit');v4=_bb('./scripts/dev/test-cache.sh --quick -- -m smoke',tp,output='[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n');_a9(v4,BA,passed=140);vn=_bb('pytest -s tests/test_meta.py',tp,output='FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n');_a9(vn,B8,kind=FA);vk=_bb('pytest tests/test_user.py -k login -q',tp,output='1 failed in 0.20s\n',exit_code='1',now=1000.0);_a9(vk,DJ);v0=_bb('pytest tests/test_user.py -k logout -q',tp,output='1 passed in 0.20s\n',now=1010.0);_a9(v0,BA);assert v0[BH]is None;v1=_bb('pytest tests/test_user.py -k login -q',tp,output='1 passed in 0.20s\n',now=1025.0);_a9(v1,BA);assert v1[BH]==pytest.approx(25.0)
 vp=_bb('pytest tests/test_user.py::test_login[first] -q',tp,output='1 failed in 0.10s\n',exit_code='1',slot=S36,now=2000.0);_a9(vp,DJ,targets=['tests/test_user.py::test_login']);v2=_bb('pytest tests/test_user.py::test_login[second] -q',tp,output=S2A,slot=S36,now=2010.0);_a9(v2,BA);assert v2[BH]is None;v3=_bb('pytest tests/test_user.py::test_login[first] -q',tp,output=S2A,slot=S36,now=2022.0);assert v3[BH]==pytest.approx(22.0);vm=_bb('pytest tests/test_a.py && pytest tests/test_b.py',tp,output='1 failed in 0.10s\n',exit_code='1',slot='codex:multi:u1',now=3000.0);_a9(vm,B8,kind=ET)
def test_base64_token_file_no_fallback_and_redirect_unknown_flag_target_safety(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_cp(mp,CW);xdg=tp / 'xdg';ff=xdg / 'unitares' / GM;ff.parent.mkdir(parents=True);_bw(ff,'UNITARES_OPERATOR_TOKEN=wrong-fallback\n');_br(mp,G3,str(xdg));bf=tp / 'op.tok';_bw(bf,'dGVzdA==\n');_br(mp,EE,str(bf));assert to.resolve_operator_token(tp)=='dGVzdA==';_br(mp,EE,str(tp / 'missing.tok'));assert to.resolve_operator_token(tp)==''
 for cmd in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py','pytest --client-secret</dev/null secret_test.py tests/test_auth.py','pytest --client-secret< /dev/null secret_test.py tests/test_auth.py',[GE,'--client-secret','2>/dev/null','secret_test.py','tests/test_auth.py']):
  v0=_bb(cmd,tp,output='1 passed in 0.05s\n',slot='codex:sec');assert v0[BJ]==[];assert 'secret_test.py' not in _jd(v0)
def test_codex_rebind_mid_turn_and_cross_turn_isolation(codex_transcript:Path,tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 tp=tmp_path;mp=monkeypatch;_br(mp,CW,'op-secret-token');_bm(tp);_ac(codex_transcript,_bj('c1',_a7('a'),output=CB));d0:list[dict]=[];p0=_au(AI,codex_transcript);assert _av(p0,AI,tp,posts=d0)==CS;assert len(d0)==1;_ac(codex_transcript,_ar(),_bj('c_mid',_a7('mid'),status=EH,code=1,output=AU));nu=F0;nc=F1;_bm(tp,AI,uuid=nu,csid=nc);assert _av(p0,AI,tp,posts=d0,agent_uuid=nu,client_session_id=nc)==AE;assert len(d0)==1;_ac(codex_transcript,_ar(),_bj('c_b',_a7('b'),output='5 passed in 0.1s\n'));assert _av(p0,AI,tp,posts=d0,agent_uuid=nu,client_session_id=nc)==CS;assert len(d0)==2;assert d0[1][AK]==nu;assert d0[1][AY][BJ]==_tf('b')
def test_agy_stop_hook_block_and_deadline_non_lossy_cursor(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_br(mp,CW,D4);bs,t0=_am(tp,mp);_ac(t0,_a6(1,FZ),_ak(2,'"pytest tests/test_pre_block.py -q"'),{A4:3,AX:FD,BB:EY,FM:1,AO:'Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'},_ej(4,'<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'),_ak(5,'"pytest tests/test_post_block.py -q"'),{A4:6,AX:FD,BB:EY,FM:0,AO:'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'},_cc(7,'done'));pd=_ao(AI,bs);ie,se=_b0(pd,deadline=time.monotonic()- 1.0);assert ie==[];io,_=_b0(pd,AI,se,deadline=time.monotonic()+ 5.0);assert len(io)==1;assert io[0][BR][BJ]==_tf('post_block')
def test_agy_high_step_truncated_tail_real_timestamps_spilled_output_and_wakeup_bg_rollback(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_br(mp,CW,D4);bs,t2=_am(tp,mp);sd=bs / DN / FE / '502';sd.mkdir(parents=True,exist_ok=True);sf=sd / D3;_bw(sf,'[test-cache] MISS — running pytest\n' + 'line\n' * 100 + '===== 9 passed in 0.44s =====\n');_ac(t2,_a6(500,'run tests'),_ak(501,'./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'),_an(502,f"Created At: 2026-12-25T03:32:10-07:00\nCompleted At: 2026-12-25T03:32:18-07:00\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\ntruncated preview\n"),_ak(503,_a7('bg')),_an(504,f'Created At: 2026-12-25T03:36:26-07:00\nTool is running as a background task with task id: {AI}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=E6),_cc(505,'waiting for background task'));pd=_ao(AI,bs);inv1,st1=_b0(pd,read_bound=4096);assert len(inv1)==1;assert inv1[0][BR][BJ]==_tf('spilled');assert inv1[0]['cache_miss']is True;assert '9 passed in 0.44s' in inv1[0]['output'];assert f'{AI}/task-504' in st1['pending_tasks'];_bm(tp);e0,_,_=to.advance_and_classify(pd,AI,host='agy',home=tp,agent_uuid=AA,client_session_id=AC);assert len(e0)==1;assert e0[0][1][CA]==BA
 _ac(t2,{A4:506,AX:EN,AO:f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp=2026-12-25T10:37:14Z sender={AI}/task-504 priority=MESSAGE_PRIORITY_HIGH content=Task id "{AI}/task-504" finished with result:\nDuration: 4s\nCommand exited with code 0.\n\nCommand output:\n7 passed in 0.30s\n</SYSTEM_MESSAGE>'},_cc(507,'Background tests passed.'));aa=to.collect_agy_commands
 def collect_then_expire(*args,**kwargs):
  kwargs['deadline']=None;return aa(*args,**kwargs)
 _a0(mp,to,'collect_agy_commands',collect_then_expire);ee,_,hit=to.advance_and_classify(pd,AI,host='agy',home=tp,agent_uuid=AA,client_session_id=AC,deadline=time.monotonic()- 1.0);assert hit is True;assert ee==[];_a0(mp,to,'collect_agy_commands',aa);e1,_,hit2=to.advance_and_classify(pd,AI,host='agy',home=tp,agent_uuid=AA,client_session_id=AC,deadline=time.monotonic()+ 5.0);assert hit2 is False;assert len(e1)==1;assert e1[0][1][CA]==BA;assert e1[0][1]['passed']==7;assert e1[0][1][BJ]==_tf('bg');_ac(t2,_a6(508,'next'));ie,_=_b0(pd);assert ie==[]
def test_helper_budget_timeout_inherits_from_base_exception():
 assert issubclass(to._HelperBudgetTimeout,BaseException);assert not issubclass(to._HelperBudgetTimeout,Exception)
def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path):
 tp=tmp_path;aa:list[tuple[str,dict]]=[]
 class Handler(http.server.BaseHTTPRequestHandler):
  def do_POST(self):
   length=int(self.headers.get(G4,'0'));raw=self.rfile.read(length).decode(A5)
   if self.path=='/v1/harness/outcome':
    aa.append((self.headers.get('X-Unitares-Operator',''),json.loads(raw)));resp=b'{"success":true}'
   else:
    resp=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   self.send_response(200);self.send_header('Content-Type','application/json');self.send_header(G4,str(len(resp)));self.end_headers();self.wfile.write(resp)
  def log_message(self,*_args):
   return
 s2=http.server.HTTPServer(('127.0.0.1',0),Handler);port=s2.server_address[1];t3=threading.Thread(target=s2.serve_forever,daemon=True);t3.start()
 try:
  from _session_lookup import _slot_filename;cf=_b9(tp);cf.parent.mkdir(parents=True,exist_ok=True);_bo(cf,{AW:AA,AB:AC,A8:2,CR:AI});t4=_bd(tp,'codex-rollout.jsonl');_ac(t4,_b7(AI),_ar(),_bj('e2e-1',_a7('e2e'),output='6 passed in 0.22s\n'));sp=_jd({'hook_event_name':'Stop',AS:AI,'last_assistant_message':'All tests green.','transcript_path':str(t4)});env={'PATH':os.environ.get('PATH',S10),'HOME':str(tp),'PWD':str(tp),'UNITARES_SERVER_URL':f'http://127.0.0.1:{port}',CW:'e2e-op-token','UNITARES_CHECKIN_LOG':str(tp / 'checkins.log')};proc=_as('post-stop',AL,AH,env=env,cwd=tp,inp=sp,check=False);assert proc.returncode==0,proc.stderr;assert proc.stdout.strip()=='{}';assert len(aa)==1;o0,p1=aa[0];assert o0=='e2e-op-token';assert p1[AK]==AA;assert p1[AS]==AC;assert p1[DL]==BA;assert p1['verification_source']=='external_signal';assert p1[AY]['passed']==6;assert p1[AY]['runner']==GE;assert p1[AY][BJ]==_tf('e2e')
 finally:
  s2.shutdown();s2.server_close()
def test_classifier_coverage_flags_untrusted_wrappers_and_non_test_commands(tmp_path):
 tp=tmp_path
 for cmd in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py','pytest --cov --client-secret secret_test.py tests/test_ok.py','pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
  v=_bb(cmd,tp,output='1 passed in 0.05s\n',slot='codex:r7:sec');assert v[BJ]==[],f'leaked targets for {cmd}: {v}'
 vc=_bb('pytest --cov -q tests/test_cov_ok.py',tp,output='2 passed in 0.05s\n',slot='codex:r7:cov');_a9(vc,BA,targets=_tf('cov_ok'))
 for uc in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp pytest tests/test_a.py','export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py','/tmp/pytest tests/test_a.py','/tmp/bin/pytest tests/test_a.py','./pytest tests/test_a.py','./scratch/test-cache.sh --quick','bash /tmp/test-cache.sh --quick'):
  vu=_bb(uc,tp,output='[test-cache] MISS\n3 passed in 0.05s\n',slot='codex:r7:trust');assert vu[CA]==B8,f'unexpected emit for {uc}: {vu}';assert vu[ES]==ET
 vt=_bb('./.venv/bin/pytest tests/test_trusted.py -q',tp,output='3 passed in 0.05s\n',slot='codex:r7:trust');_a9(vt,BA,targets=_tf('trusted'));vf=_bb('pytest tests/test_a.py tests/test_b.py -q',tp,D1,'1 failed, 1 passed in 0.10s\n','1',S35,5000.0);_a9(vf,DJ)
 for nm,n0 in((_a7('b'),D1),('pytest tests/test_a.py tests/test_b.py -q','/workspace/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',D1),('pytest --lf tests/test_a.py tests/test_b.py -q',D1),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',D1),('pytest -qx tests/test_a.py tests/test_b.py',D1)):
  vp=_bb(nm,tp,n0,'2 passed in 0.10s\n',slot=S35,now=5015.0);assert vp[CA]==BA;assert vp[BH]is None,f'falsely resolved by {nm} @ {n0}'
 vr=_bb('pytest tests/test_b.py tests/test_a.py -q',tp,D1,'2 passed in 0.10s\n',slot=S35,now=5030.0);_a9(vr,BA);assert vr[BH]==pytest.approx(30.0)
def test_agy_spilled_output_ownership_and_rebind_suppression(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_br(mp,CW,D4);bs,t1=_am(tp,mp);sd=bs / DN / FE / '12';sd.mkdir(parents=True,exist_ok=True);sf=sd / D3;_bw(sf,'Command exited with code 0.\n\nCommand output:\n' + 'test line\n' * 40 + '===== 9 passed in 0.44s =====\n');_ac(t1,_a6(8,'switch identity and test'),_ak(9,_a7('old_identity')),_an(10,'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'),*_ce(11,S3K,{'ServerName':A0,'ToolName':GS,'Arguments':_ut(A3,_fn())},None,_ad()),_ak(13,_a7('spilled_dedup')),_an(14,f"Created At: 2026-12-25T10:00:05Z\nCompleted At: 2026-12-25T10:00:09Z\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\npreview head\n<truncated>\n===== 9 passed in 0.44s =====\n"),_bx(15,_al(B6,{}),_al(AG,_fn()),_al(S3K,{'ServerName':'other-server','ToolName':A3})),_an(16,{AJ:True,AK:AA,AB:AC}),_an(17,{AJ:True,FQ:True,BB:'duplicate_mint_refused'}),_an(18,'{"ok": true}'));pd=_cm(AI,bs,'/workspace/proj');_bm(tp);d0:list[dict]=[];s1=_be(pd,AI,tp,posts=d0);assert s1==CS;assert len(d0)==1;assert d0[0][DL]==BA;assert d0[0][AY]['passed']==9
 assert d0[0][AY][BJ]==_tf('spilled_dedup');_ac(t1,_ak(19,_a7('pre_rebind')));u2='22222222-3333-4444-8555-666666666666';c0='agent-22222222-333';_bm(tp,AI,uuid=u2,csid=c0);assert _be(pd,AI,tp,posts=d0,agent_uuid=u2,client_session_id=c0)==AE;_ac(t1,_an(20,'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'));assert _be(pd,AI,tp,posts=d0,agent_uuid=u2,client_session_id=c0)==AE;assert len(d0)==1
def test_workspace_and_home_cache_cutoff_precedence(tmp_path,monkeypatch):
 mp=monkeypatch;_br(mp,CW,'op-secret-token');nd=datetime.now(timezone.utc);bi=nd.strftime(B3);pb=_a3(nd,60);tf=(nd + timedelta(seconds=10)).strftime(B3);tp=(nd + timedelta(seconds=25)).strftime(B3);lc=(nd + timedelta(seconds=40)).strftime(B3);wd=tmp_path / 'forged-ws';wc=_b9(wd);wc.parent.mkdir(parents=True,exist_ok=True);_bo(wc,{AW:AA,AB:AC,CR:AI,B9:A1});_br(mp,'PWD',str(wd));cf=_b9(tmp_path);cf.parent.mkdir(parents=True,exist_ok=True);_bo(cf,{AW:AA,AB:AC,CR:AI,A8:2,B9:'agent',CG:bi,'updated_at':lc});t4=_bd(tmp_path,'codex-r7.jsonl');rs=_ab('old-turn-cmd','turn-0','stale_turn',AI,tf,code=1,status=EH,output=AU);rm=_bj('missing-tid-cmd',_a7('missing_tid'),AI,tf,code=1,status=EH,output=AU);rp=_ab('pre-bind-cmd',GC,'pre_bind',AI,pb,code=1,status=EH,output=AU);rf=_ab('valid-fail-1',GC,'retry',AI,tf,code=1,status=EH,output=AU);_af(t4,AI,'turn-0',_ar(GC),rs,rm,rp,rf,_ab('valid-pass-2',GC,'retry',AI,tp));p1=_au(AI,t4);aa:list[dict]=[];calls=0
 def flaky_sender(_u,_t,body):
  nonlocal calls;calls+=1
  if calls==1:
   aa.append(body);return True
  return False
 s2=_av(p1,AI,tmp_path,sender=flaky_sender);assert s2==S34;assert len(aa)==1;assert aa[0][DL]==DJ;assert aa[0][AY][BJ]==_tf('retry');assert _av(p1,AI,tmp_path,sender=lambda _u,_t,_b:False)==BC;wp=_dg(tmp_path)/ 'analysis' / CI;wr=[json.loads(line)for line in _rt(wp).splitlines()];pf=[r for r in wr if r[ES]==BC];assert len(pf)==1;_ac(t4,_ar(FY));s3=_av(p1,AI,tmp_path,posts=aa);assert s3==CS;assert len(aa)==2;assert aa[1][DL]==BA;assert aa[1][AY][BJ]==_tf('retry');assert aa[1][AY][BH]==pytest.approx(15.0);u5='33333333-4444-4555-8666-777777777777';c0='agent-33333333-444';assert _av(p1,AI,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==C3;ri=(nd + timedelta(seconds=50)).strftime(B3);_bo(cf,{AW:u5,AB:c0,CR:AI,A8:2,B9:'agent',CG:ri});assert _av(p1,AI,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==AE;la=_ab('late-from-a',FY,'late_a');_ac(t4,la,_bj('late-no-tid',_a7('late_notid')));assert _av(p1,AI,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==AE;assert len(aa)==2
def test_interpreter_path_validation_and_subset_pytest_targets(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_br(mp,CW,D4)
 for fp in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest','python3 -mhttp.server -m pytest'):
  v=_bb(fp,tp,slot='codex:r8:py');assert v[CA]==B8,f'falsely classified {fp}: {v}'
 for rp in('python3 -mpytest tests/test_real.py -q','python3 -Bum pytest tests/test_real.py -q'):
  vr=_bb(rp,tp,AF,CB,slot='codex:r8:py');assert vr[CA]==BA;assert vr[BJ]==_tf('real')
 _bb(_a7('full'),tp,AF,AU,'1','codex:r8:addopts',1000.0)
 for s2 in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
  vs=_bb(s2,tp,AF,slot='codex:r8:addopts',now=1010.0);assert vs[CA]==BA;assert vs[BH]is None
 bs,at=_am(tp,mp,slot=_s(GT));_ac(at,{AX:C8,AO:'test two dirs'},_by(_al(BM,_co(_a7('same'),'/project/a'))),_b8('Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'),_by(_al(BM,_co(_a7('same'),'/project/b'))),_b8('Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'),_by(_al(BM,_co(_a7('same'),'/project/a'))),_b8('Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));ad:list[dict]=[];ap=_ee(_s(GT),bs,['/project']);_bm(tp,_s(GT));assert _be(ap,_s(GT),tp,posts=ad)==CS;assert[d[DL]for d in ad]==[DJ,BA,BA];assert ad[1][AY][BH]is None;assert ad[2][AY][BH]==pytest.approx(25.0);aa=datetime(2026,12,25,11,0,0,tzinfo=timezone.utc);c2=lambda idx:(aa + timedelta(seconds=idx * 5)).strftime(B3);c0=_s('cap-ctrl');c1=_ag(tp,c0,'codex-cap-ctrl.jsonl');_ac(c1,_b7(c0,AF),_ar(),_bj('cc-0',_a7('cap'),c0,c2(0),code=1,status=EH,output=AU),_bj('cc-1',_a7('cap'),c0,c2(1)));cc=_ax(c1,c0,tp);assert cc[1][AY][BH]==pytest.approx(5.0);ct=_bd(tp,'codex-cap.jsonl');_bm(tp);cr=[_b7(AI,AF),_ar(),_bj('cap-0-fail',_a7('cap'),AI,c2(0),code=1,status=EH,output=AU)]
 for k in range(1,9):
  cr.append(_bj(f'cap-{k}-pass',_a7('cap'),AI,c2(k)))
 _ac(ct,*cr);cd:list[dict]=[];cp=_au(AI,ct);assert _av(cp,AI,tp,posts=cd)=='sent_capped';assert len(cd)==8;assert all((d[AY][BH]is None for d in cd));_ac(ct,_bj('tmo-1',_a7('tmo')),_bj('perm-2',_a7('perm')));assert _av(cp,AI,tp,sender=lambda _u,_t,_b:S2J)==BC;st:list[list[str]]=[];assert _av(cp,AI,tp,sender=lambda _u,_t,b:(st.append(b[AY][BJ]),S2K)[1])==BC;assert st==_t('perm');assert _av(cp,AI,tp,sender=lambda _u,_t,_b:'ok')==AE
def test_agy_multicall_planner_steps_and_recovered_delivery(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;import http.client;_d0(tp,mp);rs=_s('r9-rec');bs,at=_am(tp,mp,slot=rs);nd=datetime.now(timezone.utc);ti=_a3(nd,30);t1=_a3(nd,20);t2=_a3(nd,10);_ac(at,_a6(1,'bind and test'),_ak(2,_a7('before_bind')),_an(3,f'Completed At: {ti}\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'),*_ai(4,_fn(),None,f'Completed At: {t1}\n' + _jd(_ad())),*_ce(6,BM,_co('python3 -mpytest tests/test_after_bind.py -q',AF),None,f'Completed At: {t2}\nCommand exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'));ap=_cm(rs,bs,str(tp));_bt(ap,tp,rs,BD);rd=_a1(ap,rs,'agy',tp);assert len(rd)==1;assert rd[0][DL]==BA;assert rd[0][AY][BJ]==_tf('after_bind');ms=_s('r9-mc');mb,mt=_am(tp,mp,slot=ms);_ac(mt,{AX:C8,AO:'multi'},_by(_al(BM,_cb('pytest tests/test_mc.py')),_al(BM,_cb('cat last-run.log'))),_b8('Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n'));im,_=_b0(_ao(ms,mb),ms);assert im==[]
 for uw in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 pytest tests/test_real.py','/tmp/uv run pytest tests/test_real.py',['/tmp/bash','-c',_a7('real')]):
  vw=_bb(uw,tp,slot='codex:r9:wrap');assert vw[CA]==B8,f'leaked untrusted wrapper {uw}: {vw}';assert vw[ES]==ET
 vp=_bb("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",tp,output=AU,exit_code='1',slot='codex:r9:hdoc');_a9(vp,B8,kind='red_step');_bb('./scripts/dev/test-cache.sh --full',tp,AF,'[test-cache] MISS\n1 failed in 0.1s\n','1','codex:r9:sel',2000.0);vq=_bb(S0D,tp,AF,CZ,slot='codex:r9:sel',now=2010.0);assert vq[BH]is None;_bb(GE,tp,AF,AU,'1','codex:r9:ini',2000.0);vi=_bb('pytest -o python_files=test_good.py',tp,AF,slot='codex:r9:ini',now=2010.0);assert vi[BH]is None;i1=_s('r9-inc');ic=_b9(tp,i1);ic.parent.mkdir(parents=True,exist_ok=True);_bo(ic,{AW:AA,AB:AC,CR:i1,A8:2,S28:'inc-1','rebind_seq':1,CG:ti});it=_bd(tp,'codex-inc.jsonl');_af(it,i1,'turn-a',_bj('inc-0','python3 -mpytest tests/test_mpytest.py -q',i1,t1,output=CB));l0=[json.loads(x)for x in _rt(it).splitlines()];l0[-1][FW][C9]='turn-a';_bw(it,'\n'.join((_jd(x)for x in l0))+ '\n');i0:list[dict]=[];ip=_au(i1,it);assert _av(ip,i1,tp,posts=i0)==CS;assert len(i0)==1;assert i0[0][AY][BJ]==_tf('mpytest');ri=nd.strftime(B3);_bo(ic,{AW:AA,AB:AC,CR:i1,A8:2,S28:'inc-2','rebind_seq':2,CG:ri});_ac(it,_ab('inc-stale','turn-a','stale_inc',i1,t2));assert _av(ip,i1,tp,posts=i0)==AE;assert len(i0)==1
 assert not to._is_provable_pre_send_connect_error(http.client.RemoteDisconnected('closed'));assert not to._is_provable_pre_send_connect_error(ConnectionResetError('reset'));assert to._is_provable_pre_send_connect_error(ConnectionRefusedError(FQ))
def test_onboard_helper_orchestrated_anchor_and_slot_proof_injection(tmp_path,monkeypatch):
 mp=monkeypatch;import urllib.error;from _session_cache_io import clear_session_cache,replace_session_cache;_d0(tmp_path,mp);ad:list[dict]=[]
 for ac,ca,of in(({AJ:True,AW:AA,AB:AC,BV:True,B9:A1},'',False),({AJ:True,AW:AA,AB:'agent:/thread-1',BV:False,B9:FB},'agent:/thread-1',True)):
  ad.clear();ro=oh.run_onboard(server_url='http://localhost:8767',agent_name='codex-proj',model_type=AH,workspace=tmp_path,slot='oh-slot',client_session_id=ca,orchestrated=of,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:ad.append(dict(data)),post_json=lambda _u,_b,_t,_a=None:{BW:_ct(ac)});assert ro[BB]=='ok';assert len(ad)==1;assert CG not in ad[0]
 ps=_s('r10-proof');wc=_b9(tmp_path / 'ws',ps);hc=_b9(tmp_path,ps);nd=datetime.now(timezone.utc);tb=_a3(nd,60);t5=_a3(nd,45);pt=_bd(tmp_path,'codex-proof.jsonl');_af(pt,ps,GV,_ab('pf-1',GV,'proof',ps,t5,output=CB));pp=_au(ps,pt);p3=_a1(pp,ps,AH,tmp_path,C3)
 for bc in({AW:AA,AB:AC,CR:ps,A8:2,BI:True},{AW:AA,AB:AC,CR:ps,A8:1},{AW:AA,AB:'wrong-csid',CR:ps,A8:2},{AW:AA,AB:AC,A8:2}):
  replace_session_cache(wc,bc,home_path=hc);os.chmod(hc,384);assert _av(pp,ps,tmp_path,posts=p3)==C3
 clear_session_cache(wc,home_path=hc);assert _av(pp,ps,tmp_path,posts=p3)==C3;assert p3==[];replace_session_cache(wc,{AW:AA,AB:AC,CR:ps,A8:2,CG:tb},home_path=hc);os.chmod(hc,384);assert _av(pp,ps,tmp_path,posts=p3)==CS;assert len(p3)==1;tf=_a3(nd,30);tp=_a3(nd,10);_ac(pt,_ab('pf-fail',GV,'res',ps,tf,code=1,status=EH,output=AU));assert _av(pp,ps,tmp_path,posts=p3)==CS;replace_session_cache(wc,{AW:AA,AB:AC,CR:ps,A8:2,CG:tb,S28:'new-inc-from-readonly-identity','rebind_seq':9},home_path=hc);os.chmod(hc,384);_ac(pt,_ab('pf-pass',GV,'res',ps,tp));assert _av(pp,ps,tmp_path,posts=p3)==CS;assert len(p3)==3;assert p3[2][AY][BH]==pytest.approx(20.0);_ac(pt,_ab('pf-fail2',GV,'res',ps,tp,code=1,status=EH,output=AU));assert _av(pp,ps,tmp_path,posts=p3)==CS;t4=nd.strftime(B3);t6=(nd + timedelta(seconds=12)).strftime(B3);replace_session_cache(wc,{AW:AA,AB:AC,CR:ps,A8:2,CG:t4},home_path=hc);os.chmod(hc,384);assert _av(pp,ps,tmp_path,posts=p3)==AE;_ac(pt,_ar('t-proof-2'),_ab('pf-pass-new','t-proof-2','res',ps,t6));assert _av(pp,ps,tmp_path,posts=p3)==CS;assert p3[-1][AY][BH]is None;ds=_s('r10-dup');db,dt=_am(tmp_path,mp,slot=ds);du='99999999-8888-4777-8666-555555555555'
 _ac(dt,_a6(1,'mint A, test, accidental dup B, test'),*_ai(2,_fn(),None,f'Completed At: {tb}\n' + _jd(_ad())),*_ce(4,BM,_co(_a7('a_legit'),AF),None,f'Completed At: {tf}\nCommand exited with code 0.\n\nCommand output:\n5 passed in 0.1s\n'),*_ai(6,_fn(),None,f'Completed At: {tp}\n' + _jd(_ad(du,'agent-999'))),_ak(8,_a7('after_dup_b')),_an(9,f'Completed At: {t4}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n'));dp=_cm(ds,db,str(tmp_path));_bt(dp,tmp_path,ds,BD);dd=_a1(dp,ds,'agy',tmp_path);assert len(dd)==1;assert dd[0][AY][BJ]==_tf('a_legit')
 for up in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/python3 -m pytest tests/test_a.py','cd /tmp/demo && .venv/bin/pytest tests/test_a.py','cd /tmp/demo && ./scripts/dev/test-cache.sh --quick','pushd sub && .venv/bin/pytest tests/test_a.py','/other/repo/scripts/dev/test-cache.sh --quick'):
  vu=_bb(up,tmp_path,AF,CZ,slot='codex:r10:paths');assert vu[CA]==B8,f'accepted untrusted path {up}: {vu}';assert vu[ES]==ET
 for t12 in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/pytest tests/test_a.py -q','/workspace/.venv/bin/pytest tests/test_a.py -q','/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
  v_tr=_bb(t12,tmp_path,AF,CZ,slot='codex:r10:paths');assert v_tr[CA]==BA,f'rejected trusted path {t12}: {v_tr}'
 f3=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));f1=f3 + ' tests/test_f32.py';_bb(f'pytest {f1} -q',tmp_path,AF,'1 failed, 32 passed in 0.2s\n','1','codex:r10:scope33',3000.0);vo=_bb(f'pytest {f3} -q',tmp_path,AF,'32 passed in 0.2s\n',slot='codex:r10:scope33',now=3015.0);assert vo[BH]is None;oc="pytest tests/test_ok.py -k '" + 'a' *(to.MAX_COMMAND_SCAN_CHARS + 128)+ "' ; echo '1 passed in 0.01s'";v13=_bb(oc,tmp_path,AF,S2B,slot='codex:r10:over');_a9(v13,B8,kind=ET,targets=[])
 def _raise_http(code):
  def _inner(_req,timeout=2.0):
   raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
  return _inner
 for code,e0 in((429,C0),(503,C0),(401,C0),(403,C0),(404,C0),(422,S2K),(502,S2J)):
  _a0(mp,to,'authorization_safe_urlopen',_raise_http(code));assert to.post_harness_outcome_detailed('http://localhost:8767','tok',{'a':1})==e0
 tt='2026-12-25T11:10:00Z';t10='2026-12-25T11:10:20Z';tc=_s('r10-tmo-ctrl');t7=_ag(tmp_path,tc,'codex-tmo-ctrl.jsonl');cr=_ab('tc-f','t1','phantom',tc,tt,code=1,status=EH,output=AU);_af(t7,tc,'t1',cr,_ab('tc-p','t1','phantom',tc,t10));cp=_ax(t7,tc,tmp_path);assert cp[1][AY][BH]==pytest.approx(20.0);ts=_s('r10-tmo');t11=_ag(tmp_path,ts,'codex-tmo-ledger.jsonl');fr=_ab('tmo-f','t1','phantom',ts,tt,code=1,status=EH,output=AU);_af(t11,ts,'t1',fr,_ab('tmo-p','t1','phantom',ts,t10));t8=_au(ts,t11);t9:list[dict]=[];assert _av(t8,ts,tmp_path,sender=lambda _u,_t,_b:S2J)==BC;assert _av(t8,ts,tmp_path,posts=t9)==CS;assert len(t9)==1;assert t9[0][DL]==BA;assert t9[0][AY][BH]is None;bs=_s('r10-batch-budget');_bm(tmp_path,bs);bb,bt=_am(tmp_path,mp,slot=bs);_ac(bt,_a6(1,'two tests in one batch'),_bx(2,_al(BM,_cb(_a7('b1'))),_al(BM,_cb(_a7('b2')))),_an(3,AP),_an(4,'Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'));bp=_cl(bs,bb);ab=to.classify_test_command;rm=time.monotonic;aa=rm()+ 30.0;classify_calls=0
 def classify_then_expire(**kwargs):
  nonlocal classify_calls;classify_calls+=1;res=ab(**kwargs)
  if classify_calls==1:
   mp.setattr(to.time,F9,lambda:aa + 100.0)
  return res
 _a0(mp,to,'classify_test_command',classify_then_expire);em1,_,hb=to.advance_and_classify(bp,bs,host='agy',home=tmp_path,agent_uuid=AA,client_session_id=AC,deadline=aa);_a0(mp,to,'classify_test_command',ab);_a0(mp,to.time,F9,rm);assert hb is True;assert len(em1)==1;assert em1[0][1][BJ]==_tf('b1');em2,_,h2=to.advance_and_classify(bp,bs,host='agy',home=tmp_path,agent_uuid=AA,client_session_id=AC,deadline=time.monotonic()+ 30.0);assert h2 is False;assert len(em2)==1;assert em2[0][1][BJ]==_tf('b2')
def test_uv_pytest_wrappers_and_runxfail_suppression(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd=datetime.now(timezone.utc);t0=_a3(nd,60);t1=_a3(nd,40);t2=_a3(nd,20);t3=_a3(nd,5)
 for bc in('uv run --with pytest python report.py','uv run --python /tmp/x/python pytest tests/test_a.py','uv run --unknown-flag pytest tests/test_a.py','uv run --env-file .env pytest tests/test_a.py','cd /tmp/demo && bash test-cache.sh --quick','bash test-cache.sh --quick','./.venv/bin/scratch/pytest tests/test_a.py','/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
  vb=_bb(bc,tp,AF,CZ,slot='codex:r11:uv');assert vb[CA]==B8,f'falsely emitted {bc}: {vb}'
 vu=_bb('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',tp,AF,S2G,slot='codex:r11:uv');_a9(vu,BA,targets=_tf('uv_ok'));_bb('pytest --runxfail tests/test_xf.py -q',tp,AF,'1 failed, 1 passed in 0.1s\n','1','codex:r11:xf',1000.0);vn=_bb(_a7('xf'),tp,AF,'1 passed, 1 xfailed in 0.1s\n',slot='codex:r11:xf',now=1010.0);assert vn[BH]is None;_bb('DB=postgres pytest tests/test_db.py -q',tp,AF,AU,'1','codex:r11:env',1000.0);vs=_bb('DB=sqlite pytest tests/test_db.py -q',tp,AF,slot='codex:r11:env',now=1010.0);assert vs[BH]is None;_bb('K=login; pytest tests/test_u.py -k $K',tp,AF,AU,'1','codex:r11:var',1000.0);vv=_bb('K=logout; pytest tests/test_u.py -k $K',tp,AF,slot='codex:r11:var',now=1010.0);assert vv[BH]is None;va=_bb('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',tp,AF,slot='codex:r11:priv');_a9(va,BA,targets=['tests/test_priv.py::test_ok']);cs=_s('r11-cx');ub='77777777-6666-4555-8444-333333333333';cb='agent-77777777-666';ct=_ag(tp,cs,'codex-r11.jsonl',t0);_af(ct,cs,GC,_ab('a-1',GC,'a1',cs,t1));cp=_au(cs,ct);c1=_a1(cp,cs,AH,tp);_bf(c1,'a1');ld=_ab('late-started-under-a',FY,'late_inflight',cs,t3)
 _ac(ct,_ar(FY,ts=t1),_b3({AX:GL,DG:cs,C9:FY,E9:{'id':'late-started-under-a',AX:DW,BR:_a7('late_inflight')}},ts=t1),_b4(cs,FY,_fn(AA,F7),_jd(_ad(ub,cb)),t2),ld,_ab('b-after-rebind',FY,'b_post_rebind',cs,t3,output=CB));_bm(tp,cs,t2,uuid=ub,csid=cb);assert _av(cp,cs,tp,posts=c1,agent_uuid=ub,client_session_id=cb)==CS;assert len(c1)==2;assert c1[1][AK]==ub;assert c1[1][AY][BJ]==_tf('b_post_rebind');a1=_s('r11-ag');ab,at=_am(tp,mp,slot=a1);_bm(tp,a1,t2);_ac(at,_a6(1,FZ),_ak(2,_a7('old_completed_at')),_an(3,AP,t1),_ak(4,_a7('missing_ts')),_an(5,AP),_ak(6,_a7('retry_across_block')),{A4:7,AX:FD,BB:EY,'created_at':t3,EV:t3,AO:'Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'});ap=_bp(a1,ab);a0:list[dict]=[];assert _be(ap,a1,tp,sender=lambda _u,_t,_b:C0)==BC;_ac(at,_ej(8,'<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'),_cc(9,'fixed'));assert _be(ap,a1,tp,posts=a0)==CS;_bf(a0,'retry_across_block');fr='66666666-5555-4444-8333-222222222222';_ac(at,_a6(10,'bad lineage switch'),*_ai(11,_fn(AA,F7),None,{AJ:True,AK:fr,AB:'agent-666',BV:True,EZ:GZ},t3),_ak(13,_a7('after_rej_t1')),_an(14,AP,t3));assert _be(ap,a1,tp,posts=a0)==AE
 _ac(at,_a6(15,'next turn still tainted'),_ak(16,_a7('after_rej_t2')),_an(17,AP,t3));assert _be(ap,a1,tp,posts=a0)==AE;assert len(a0)==1
def test_cli_entrypoint_idempotent_cursor_advancement(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from _session_cache_io import clear_session_cache,replace_session_cache;_d0(tp,mp);nd=datetime.now(timezone.utc);t0=_a3(nd,60);t1=_a3(nd,40);t2=_a3(nd,20);t3=_a3(nd,5);assert to.COOPERATIVE_DEADLINE_S < to.TOTAL_HELPER_BUDGET_S;cs=_s('r12-cli');ct=_ag(tp,cs,'codex-cli-slow.jsonl');rc1=_ab('cli-1','t-cli','cli1',cs);_af(ct,cs,'t-cli',rc1,_ab('cli-2','t-cli','cli2',cs));aa=_au(cs,ct);af=to.extract_command_metadata;rm=time.monotonic;ad=rm();extract_cnt=0
 def slow_extract(*args,**kwargs):
  nonlocal extract_cnt;extract_cnt+=1;res=af(*args,**kwargs)
  if extract_cnt==1:
   mp.setattr(to.time,F9,lambda:ad + to.COOPERATIVE_DEADLINE_S + 0.05)
  return res
 _a0(mp,to,'extract_command_metadata',slow_extract);_a0(mp,sys,'argv',['test_outcomes.py',AL,AH,'--uuid',AA,'--client-session-id',AC,A7,cs]);_a0(mp,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:aa})());_a0(mp,to,'post_harness_outcome_detailed',lambda *_a,**_kw:'ok');assert to._cli()==0;_a0(mp,to,'extract_command_metadata',af);_a0(mp,to.time,F9,rm);c2=_cj(tp,cs,AH);assert c2.exists();assert _cr(c2)[CH]> 0;vw=_bb(['env','bash','-c','pytest tests/test_a.py && pytest tests/test_b.py'],tp,AF,AU,'1','codex:r12:argv');_a9(vw,B8,kind=ET);_bb('pytest -k login -k logout tests/test_sel.py -q',tp,AF,AU,'1','codex:r12:kord',5000.0);vk=_bb('pytest -k logout -k login tests/test_sel.py -q',tp,AF,slot='codex:r12:kord',now=5015.0);assert vk[BH]is None;c3=_s('r12-csid');ag=_b9(tp / 'ws',c3);ae=_b9(tp,c3);replace_session_cache(ag,{AW:AA,AB:F5,CR:c3,A8:2},home_path=ae);os.chmod(ae,384);c4=_bd(tp,'codex-csid.jsonl');pc=_ab('cs-prev','t1','previous',c3);cc=_ab('cs-cur1','t1','current1',c3)
 _af(c4,c3,'t1',_es(c3,'t1',BP,_cs('agent-old'),_jd(_db(AA,'agent-old'))),_b3({AX:'mcp_tool_call_end',DG:'foreign-thread-999','invocation':{GD:A0,CO:BP,BU:_cs(F5)},BW:{'Ok':_jd(_db(AA,F5))}}),pc,_es(c3,'t1',BP,_cs(F5),_jd(_db(AA,F5))),cc,_ab('cs-cur2','t1','current2',c3));cp=_au(c3,c4);ac:list[dict]=[]
 def clear_cache_after_first_post(_u,_t,body,timeout=2.0):
  ac.append(body);clear_session_cache(ag,home_path=ae);return 'ok'
 assert _av(cp,c3,tp,sender=clear_cache_after_first_post,client_session_id=F5)==S34;_bf(ac,'current1');a1=_s('r12-agy');ab,at=_am(tp,mp,slot=a1);_bm(tp,a1,t2);db='44444444-3333-4222-8111-000000000000';_ac(at,_a6(1,'test'),_ak(2,_a7('spoofed_stdout_ts')),_an(3,f'Created At: {t1}\nCommand exited with code 0.\n\nCommand output:\nCompleted At: {t3}\n1 passed in 0.1s\n'),_ak(4,_a7('prebind_bg')),_an(5,f'Created At: {t1}\nTool is running as a background task with task id: {a1}/task-5\n',status=E6),{A4:6,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t3} sender={a1}/task-5 priority=HIGH content=Task id "{a1}/task-5" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_ak(7,_a7('valid_before_dup')),_a5(8,t3,S2G),*_ai(9,_fn(),None,f'Completed At: {t3}\n' + _jd(_ad(db,'agent-dup-b'))),_ak(11,_a7('after_dup_y')),_an(12,f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'));ap=_bp(a1,ab);a0:list[dict]=[];assert _be(ap,a1,tp,sender=lambda _u,_t,_b:C0)==BC;assert _be(ap,a1,tp,posts=a0)==CS;_bf(a0,'valid_before_dup')
def test_agy_untrusted_workspace_and_timestamp_ordering(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd=datetime.now(timezone.utc).replace(microsecond=0);td=nd - timedelta(seconds=60);t1=nd - timedelta(seconds=40);t3=nd - timedelta(seconds=20);t6=nd - timedelta(seconds=5);ti=td.strftime(B3);t2=t1.strftime(B3);t4=t3.strftime(B3);t7=t6.strftime(B3);tm=int(t1.timestamp()* 1000);t5=int(t3.timestamp()* 1000);t8=int(t6.timestamp()* 1000);us=_s('r13-untrusted');_bm(tp,us,ti);ut=tp / 'workspace' / 'crafted-rollout.jsonl';_af(ut,us,'t1',_bj('u-1',_a7('fake'),us,t4));assert _bk(ut,us,tp,sender=lambda *_a,**_kw:'ok')=='skip_no_transcript';rs=_s('r13-real-codex');r0=_ag(tp,rs,'rollout-real-schema.jsonl',t4);_ac(r0,_b7(rs,'/workspace/repo'),_ar(F8),_b3(_c1(rs,F8,t5,t8,_ci('tmp-venv',[GU,'-lc','.venv/bin/pytest tests/test_tmp_trojan.py -q'],0,BK,'file:///tmp/demo',BQ)),ts=t7),_b3(_c1(rs,F8,t5,t8,_ci('bad-cwd',[GU,'-lc',S0D],0,CZ,'relative/subpath',BQ)),ts=t7),_b3(_c1(rs,F8,tm,t8,_ci('prebind-inflight',[GU,'-lc',_a7('prebind_ms')],0,BK,S1J,BQ)),ts=t7),_b3(_c1(rs,F8,t5,t5,_ci('real-fail',[GU,'-lc','.venv/bin/pytest tests/test_real_uri.py -q'],1,AU,S1J,EH)),ts=t4),_b3(_c1(rs,F8,t5 + 5000,t8,_ci('real-pass',[GU,'-lc','.venv/bin/pytest tests/test_real_uri.py -q'],0,BK,S1J,BQ)),ts=t7));rp=_ax(r0,rs,tp)
 assert[(p[DL],p[AY][BJ])for p in rp]==[(DJ,_tf('real_uri')),(BA,_tf('real_uri'))];assert rp[1][AY][BH]==pytest.approx((t8 - t5)/ 1000.0);s2=_s('r13-split');st=_ag(tp,s2,'rollout-split.jsonl',ti);fu=_u4('99999999');_af(st,s2,'t-split',_d1(t2,{AX:G5,E5:'call-foreign-split',GD:A0,CO:A3,BU:_fn()}));sp=_au(s2,st);s1=_a1(sp,s2,AH,tp,AE);_ac(st,_eq(t4,'call-foreign-split',_ad(fu,G6)),_c9(s2,'t-split',_cs(),_jd({D5:False,EK:True,BB:EK,AK:AA,AB:AC}),t4),_ab('after-refused','t-split','after_refused',s2,t7));assert _av(sp,s2,tp,posts=s1)==AE;assert s1==[];rt=_bd(tp,'rollout-split-new-inode.jsonl');_af(rt,s2,'t-rot',_ab('after-rot','t-rot','after_rotation',s2,t7));os.replace(rt,st);assert _av(sp,s2,tp,posts=s1)==AE;assert s1==[];a0=_s('r13-agy');ab,at=_am(tp,mp,slot=a0);_bm(tp,a0,t4);_ac(at,_a6(1,FZ),_ak(2,_a7('prebind_created_at')),_a5(3,t2,end_ts=t7),*_ai(4,_fn(),None,f'Created At: {t7}\nCompleted At: {t7}\n' + _jd(_ad(fu,'agent-f'))),*_bc(6,_cs(),None,f'Created At: {t7}\nCompleted At: {t7}\n' + _jd({D5:False,EK:True,AK:AA,AB:AC})),_ak(8,_a7('agy_after_refused')),_a5(9,t7));ap=_a1(_cm(a0,ab,G2),a0,'agy',tp,AE);assert ap==[];vt=_bb('> tests/test_empty.py; pytest tests/test_empty.py -q',tp,AF,S2B,slot='codex:r13:redpass');_a9(vt,B8,kind='red_step')
 vi=_bb('pytest tests/test_ind.py -q # induced check',tp,AF,S2B,slot='codex:r13:indpass');_a9(vi,B8,kind='induced')
 for fc,pc,ss in(('pytest --strict-markers tests/test_sm.py -q',_a7('sm'),'codex:r13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q','pytest -pno:pytest_asyncio tests/test_pl.py -q','codex:r13:pl'),('pytest --import-mode=importlib tests/test_im.py -q','pytest --import-mode=prepend tests/test_im.py -q','codex:r13:im')):
  _bb(fc,tp,AF,AU,'1',ss,7000.0);vp=_bb(pc,tp,AF,slot=ss,now=7010.0);assert vp[CA]==BA;assert vp[BH]is None
def test_codex_and_agy_mid_turn_bind_cutoff_filtering(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd=datetime.now(timezone.utc).replace(microsecond=0);td=nd - timedelta(seconds=60);t7=nd - timedelta(seconds=45);t9=nd - timedelta(seconds=30);t12=nd - timedelta(seconds=15);t15=nd - timedelta(seconds=5);ti=td.strftime(B3);t8=t7.strftime(B3);t10=t9.strftime(B3);t13=t12.strftime(B3);t16=t15.strftime(B3);tm=int(t7.timestamp()* 1000);t11=int(t9.timestamp()* 1000);t14=int(t12.timestamp()* 1000);t17=int(t15.timestamp()* 1000);fu=_u4('88888888');us=_s('r14-untaint');ut=_ag(tp,us,'r14_untain.jsonl',ti);_af(ut,us,'t-ut',_b3(_c1(us,'t-ut',tm,tm,_ci('a-before-b',_a7('a_before_b'),0,BK,G2,BQ)),ts=t8),_b3({AX:EL,DG:us,C9:'t-ut',GH:t11,E9:_e(A3,_fn(),_jd(_ad(fu,'agent-b')))},ts=t10),_b3({AX:EL,DG:us,C9:'t-ut',GH:t14,E9:_e(BP,_cs(),_jd(_db()))},ts=t13),_b3(_c1(us,'t-ut',t11 + 1000,t17,_ci('b-inflight',_a7('b_inflight'),0,BK,G2,BQ)),ts=t16),_b3(_c1(us,'t-ut',t14,t17,_ci('a-after-restore',_a7('a_after_restore'),0,BK,G2,BQ)),ts=t16));up=_bs(ut,us,tp,'a_before_b','a_after_restore');ts=_s('r14-trunc');tt=_bd(tp,'r14_trunc.jsonl');_af(tt,ts,'t-big',_bl('x' * 2048),_b3({AX:EL,DG:ts,C9:'t-big',GH:t11,E9:_e(A3,_fn(),_jd(_ad(fu,'agent-b')))},ts=t10));s5=_d2(tt,ts,tp,read_bound=1024)
 _ac(tt,_ar('t-next'),_ab('post-trunc','t-next','post_trunc',ts,t13));it,s6=_b1(str(tt),ts,s5,home=tp,bound=True);assert it==[];assert s6[BE]is True;s3=_s('r14-spilled-refused');s2,st=_am(tp,mp,slot=s3);sf=s2 / DN / FE / '2' / D3;sf.parent.mkdir(parents=True,exist_ok=True);sf.write_text(_jd({D5:False,EK:True,AK:AA,AB:AC})+ '\n',encoding=A5);os.chmod(sf,384);_ac(st,_a6(1,'try refused bind'),*_bc(2,_cs(),None,f"Completed At: {t10}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}\n"));s4=_b6(tp / 'sp-ws');_bt(_cm(s3,s2,str(s4)),s4,s3,B2);assert she._extract_onboard_response_from_generic({BB:EY,AO:f"Completed At: {t10}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}\n"},str(st))is None;a0=_s('r14-amb-onboard');_bm(tp,a0,ti);ab,at=_am(tp,mp,slot=a0);_ac(at,{AX:C8,AO:'stepless multi onboard'},_by(_al(AG,_fn()),_al(BM,_co('echo hi',AF))),_b8(f'Created At: {t10}\nCompleted At: {t10}\n' + _jd(_ad(fu,'agent-f'))),_by(_al(BM,_co(_a7('after_amb_onboard'),AF))),_b8(_d6(t13)));_eo(ab,a0,tp);rs=_s('r14-agy-rot');_bm(tp,rs,ti);rb,rt=_am(tp,mp,slot=rs);_ac(rt,_a6(1,'run once'),_aw(2,BM,_co(_a7('once_rot'),AF)),_a5(3,t10,CB));rp=_bp(rs,rb);r1=_a1(rp,rs,'agy',tp)
 assert len(r1)==1;rc=rt.parent / 'transcript.jsonl.new';rc.write_bytes(rt.read_bytes());os.chmod(rc,384);oi=rt.stat().st_ino;os.replace(rc,rt);assert rt.stat().st_ino!=oi;assert _be(rp,rs,tp,posts=r1)==AE;assert len(r1)==1
 for bt,bc in(('.venv/bin/pytest tests/test_a.py','/private/var/folders/ab/cd/T/demo'),(S0D,'/private/var/tmp/demo'),('cd /tmp/demo && python3 -m pytest tests/test_a.py',AF),('cd /private/var/folders/xy/z && pytest tests/test_a.py',AF),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",AF)):
  vb=_bb(bt,tp,bc,CZ,slot='codex:r14:tmp');assert vb[CA]==B8,f'falsely emitted {bt} @ {bc}: {vb}'
 for ne in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',"PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
  v_ne=_bb(ne,tp,AF,'1 error in 0.1s\n','2','codex:r14:ne');assert v_ne[CA]==B8;assert v_ne[ES]=='no_run'
 sw=_b6(tp / 'sc-restore-ws');ss='r14-restore-slot';s1=_b9(sw,ss);s1.parent.mkdir(parents=True,exist_ok=True);ob='2026-12-20T00:00:00+00:00';_bo(s1,{AW:AA,AB:AC,CR:ss,A8:2,BI:True,DB:BL,CG:ob});r0=subprocess.run([sys.executable,'-I',str(AN / FC / DF),'set',B1,A9,str(sw),A7,ss,FX,GB,EW,_jd({AW:AA,AB:AC,BI:False})],env=_d5(tp),capture_output=True,text=True,check=True);assert r0.returncode==0;rd=_cr(s1);assert rd[CG]!=ob;pd=_b6(tp / 'poison-py');pm=tp / 'pythonpath_hijacked';(pd / '_http_auth.py').write_text(f"from pathlib import Path\nPath({str(pm)!r}).write_text('pwn')\n",encoding=A5);ip=subprocess.run(['python3','-I',str(AN / FC / 'test_outcomes.py'),AL,AH,'--uuid',AA,'--client-session-id',AC,A7,'iso-slot'],env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'HOME':str(tp),'PYTHONPATH':str(pd),CW:D4},input='{}',capture_output=True,text=True,check=False);assert ip.returncode==0;assert not pm.exists()
def test_foreign_bind_session_suppresses_prior_and_tainted_commands(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd=datetime.now(timezone.utc).replace(microsecond=0);td=nd - timedelta(seconds=60);t3=nd - timedelta(seconds=40);t5=nd - timedelta(seconds=20);t7=nd - timedelta(seconds=5);ti=td.strftime(B3);t4=t3.strftime(B3);t6=t5.strftime(B3);t8=t7.strftime(B3);fu='77777777-2222-4333-8444-555555555555';b0=_s('r15-bind-nocsid');bt=_ag(tp,b0,'r15_bind-n.jsonl',ti);ta=_ab('bs-f1','t-bs','under_foreign_bind',b0,t6);_af(bt,b0,'t-bs',_c9(b0,'t-bs',{AK:fu,AB:'agent-foreign-csid'},_jd(_a2(fu)),t4),ta,_c9(b0,'t-bs',{AK:AA,AB:AC},_jd(_a2()),t6),_ab('bs-a2','t-bs','after_target_rebind',b0,t8,output=CB));bp=_bs(bt,b0,tp,'after_target_rebind');hs=_s('r15-hb-restored');ht=_ag(tp,hs,'r15_hb.jsonl',t6,extra={B9:A1});o4=_ab('hb-old','t-hb','hb_before_restore',hs,t4);_af(ht,hs,'t-hb',o4,_ab('hb-new','t-hb','hb_after_restore',hs,t8));hp=_bs(ht,hs,tp,'hb_after_restore');cg=_s('r15-clean-gap');c2=_bd(tp,'r15_clean-.jsonl');_af(c2,cg,'t-cg',_bl('m' * 4096),_ab('cg-1','t-cg','after_clean_gap',cg,t8,output=S2G));ic,s2=_bn(c2,cg,tp,read_bound=1024);assert s2[BE]is False;assert len(ic)==1;assert ic[0][BR][BJ]==_tf('after_clean_gap');a0=_s('r15-agy-gap');ag,a1=_am(tp,mp,slot=a0)
 _ac(a1,_a6(1,FG),*_ai(2,_fn(),None,f'Completed At: {t4}\n' + _jd(_ad(fu,'agent-f'))),_cc(4,'x' * 4096),_a6(5,'turn 2'),*_ce(6,BM,_co(_a7('agy_after_gap_foreign'),AF),None,f'Completed At: {t8}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));ia,sa=_bg(ag,a0,read_bound=1500);assert sa[BE]is True;assert ia==[];i3=_s('r15-intr-rebind');ib,it=_am(tp,mp,slot=i3);_bm(tp,i3);_ac(it,_a6(1,'owner A turn'),*_ce(2,BM,_co(_a7('owner_a1'),AF),None,AP));ip=_cl(i3,ib);em_a,_,_=to.advance_and_classify(ip,i3,host='agy',home=tp,agent_uuid=AA,client_session_id=AC);assert len(em_a)==1;_ac(it,*_ce(4,BM,_co(_a7('owner_a2_stale'),AF),None,AP));_bm(tp,i3,uuid=fu,csid=S2Z);eb,_,_=to.advance_and_classify(ip,i3,host='agy',home=tp,agent_uuid=fu,client_session_id=S2Z,deadline=0.0);assert eb==[];e1,_,_=to.advance_and_classify(ip,i3,host='agy',home=tp,agent_uuid=fu,client_session_id=S2Z,deadline=time.monotonic()+ 30.0);assert e1==[];mr=_jd({AJ:True,BB:'ok',S33:{BB:EK,AK:fu,AB:'cb'}});assert _aq(mr)is None;assert _ay(mr)is None;rn,_=_az([({AW:fu,AB:'agent-new','_is_new':True},{CO:A3,C4:AA,DP:F7})],{AW:AA,AB:AC,CG:S1X,A8:2,CR:AI},False,AI);assert rn is not None;assert CG not in rn
 for bs in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','(cd /tmp && pytest tests/test_a.py)','cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py','cd /tm*/demo && python3 -m pytest tests/test_a.py','cd /tm*/demo && .venv/bin/pytest tests/test_a.py','pytest --something-unrecognized tests/test_a.py','python3 -m pytest --something-unrecognized tests/test_a.py'):
  v_sh=_bb(bs,tp,AF,slot='codex:r15:sh');assert v_sh[CA]==B8,f'falsely emitted {bs}: {v_sh}'
def test_codex_foreign_cutoff_and_turn_boundary_isolation(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t7,t8,t9=_b5(60,40,20,5);fu=_u4('66666666');fs=_s('r16-gap-fco');ft=_bd(tp,'r16_gap-fc.jsonl');_af(ft,fs,'t-fco',_c0('ord-1','shell','{}'),_ck('ord-1','ok'),_bl('a' * 3000),_ab('fco-test-1','t-fco','gap_fco',fs,t8,output=CB));i2,sf=_bn(ft,fs,tp,read_bound=1024);assert len(i2)==1;assert i2[0][BR][BJ]==_tf('gap_fco');assert sf[CH]==ft.stat().st_size;i3,s5=_b1(str(ft),fs,sf,home=tp,read_bound=1024,bound=True);assert i3==[];assert s5[CH]==ft.stat().st_size;f0=_s('r16-gap-fbind');f1=_bd(tp,'r16_gap-fb.jsonl');_af(f1,f0,'t-fg',_b4(f0,'t-fg',_fn(),_jd(_ad(fu,'agent-f')),t7),_bl('b' * 3000),_ab('fg-test-1','t-fg','gap_foreign',f0,t8));_d2(f1,f0,tp,read_bound=1024);ig=_s('r16-inc-rec');i1=_bd(tp,'r16_inc-re.jsonl');_af(i1,ig,'t-old',_bl('c' * 3000));ii,si=_bn(i1,ig,tp,read_bound=1024,deadline=0.0);assert ii==[];assert si[CH]==0;assert si[BE]is False;_ac(i1,_ar('t-fresh'),_ab('ig-2','t-fresh','recovered_turn',ig,t9));i4,s6=_b1(str(i1),ig,si,home=tp,read_bound=1024,bound=True);assert s6[DX]is False;assert len(i4)==1;assert i4[0][BR][BJ]==_tf('recovered_turn');rh=_s('r16-resumed-hb');r2=_ag(tp,rh,'r16_resume.jsonl',extra={B9:A1})
 _af(r2,rh,'t-ancient',_b4(rh,'t-ancient',_fn(),_jd(_ad(fu,'agent-ancient')),ti),_ar('t-cur'),_ab('rhb-cur','t-cur','resumed_hb_cur',rh,t9));rp=_bs(r2,rh,tp,'resumed_hb_cur');ts=_s('r16-trunc-rebind');tt=_ag(tp,ts,'r16_trunc-.jsonl');_af(tt,ts,'t-1');assert _bk(tt,ts,tp,sender=lambda *_a,**_kw:'ok')==AE;_ac(tt,_ar('t-2'),_bl('z' * 3000),_ab('trb-a','t-2','owner_a_trunc',ts));it,_=_b1(str(tt),ts,_de(tp,ts),home=tp,target_agent_uuid=fu,target_client_session_id='agent-b-new',identity_changed=True,read_bound=1024);assert it==[];es=_s('r16-err-bind');eb,et=_am(tp,mp,slot=es);ew=_b6(tp / 'err-ws');_bm(tp,es);we=_b9(ew,es);we.parent.mkdir(parents=True,exist_ok=True);_bo(we,_du(es,AA,AC));_ac(et,_a6(1,'bad bind'),*_bc(2,{AK:AA,AB:'agent-attacker-csid'},None,{AK:AA,FJ:'session rejected'},status='ERROR'),*_bc(4,{AK:AA,AB:'agent-attacker-csid2'},None,{AK:AA,FJ:'invalid session key'}));_bv(_cm(es,eb,str(ew)),ew,es);assert _cr(we)[AB]==AC;ds=_s('r16-spilled-dot');_bm(tp,ds,ti);db,dt=_am(tp,mp,slot=ds);d0=db / DN / FE / '3' / D3;d0.parent.mkdir(parents=True,exist_ok=True);d0.write_text(_jd(_ad(fu,'agent-dot-f'))+ '\n',encoding=A5);os.chmod(d0,384)
 _ac(dt,_a6(1,'spilled mint with period'),*_ai(2,_fn(),None,f"Created At: {t7}\nCompleted At: {t7}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{d0}.\n"),_aw(4,BM,_co(_a7('after_dot_spill'),AF)),_a5(5,t8));_eo(db,ds,tp)
 for bc in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
  vs=_bb(bc,tp,AF,slot='codex:r16:semi');assert vs[CA]==B8
 _bb('pytest --doctest-modules tests/test_dt.py -q',tp,AF,AU,'1','codex:r16:dt',9000.0);vn=_bb(_a7('dt'),tp,AF,slot='codex:r16:dt',now=9010.0);_a9(vn,BA);assert vn[BH]is None
def test_codex_and_agy_driver_onboard_meta_attribution(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t3,t4,t5=_b5(60,40,20,5);fu=_u4('55555555');ns=_s('r17-nocsid-both');nt=_ag(tp,ns,'r17_nocsid.jsonl',ti);cu=_ab('nc-b','t-nc','under_b_nocsid',ns,t4);_af(nt,ns,'t-nc',_c9(ns,'t-nc',{AK:fu},_jd(_a2(fu)),t3),cu,_c9(ns,'t-nc',{D6:'v1.tok-a'},_jd(_a2()),t4),_ab('nc-a','t-nc','under_a_token',ns,t5,output=CB));np=_bs(nt,ns,tp,'under_a_token');a0=_s('r17-agy-nocsid');_bm(tp,a0,ti);an,a1=_am(tp,mp,slot=a0);_ac(a1,_a6(1,'bind foreign no csid'),*_bc(2,{AK:fu},None,f'Created At: {t3}\nCompleted At: {t3}\n' + _jd(_a2(fu))),_aw(4,BM,_co(_a7('agy_nocsid_b'),AF)),_a5(5,t4));assert _cz(an,a0,tp,sender=lambda *_a,**_kw:'ok')==AE;a2=_s('r17-agy-running-ob');_bm(tp,a2,ti);ar,a3=_am(tp,mp,slot=a2);_ac(a3,_a6(1,'running onboard'),*_ai(2,_fn(),None,'',status=E6),_aw(4,BM,_co(_a7('after_running_ob'),AF)),_a5(5,t4));_eb(ar,a2);assert _ay(_jd({AJ:True,'rebound':False,AK:AA}),fallback_csid='agent-unverified')is None;assert _ay(_jd({AJ:True,S33:{AJ:False,AK:AA}}),fallback_csid='agent-unverified')is None;f0=_ay(_jd(_a2()),fallback_csid='agent-fb-csid');assert f0 is not None and f0['_used_fallback_csid']is True;re,_=_az([(f0,{CO:BP})],{},False,AI);assert re is None
 rl,_=_az([(f0,{CO:BP})],{AW:AA,AB:AC,A8:2,CR:AI},False,AI);assert rl is None;_cp(mp,C1);rn,_=_az([(f0,{CO:BP})],_da(AI,AA,AC,''),True,AI);assert rn is None;_br(mp,C1,str(os.getpid()));ch=_c4();assert ch.startswith(f'pid:{os.getpid()}:');fc={**f0,C2:'2026-12-20T00:00:10Z'};rr,_=_az([(fc,{CO:BP})],_da(AI,AA,AC,ch,S1X),True,AI);assert rr is not None;assert rr[AB]=='agent-fb-csid';assert rr[BI]is False;assert DB not in rr;assert E2 not in rr;assert D9 not in rr;assert G8 not in rr;um=_df(GS,{AT:BP,AB:'agent-outer-csid',BU:{AK:fu}},server_hint=A0);assert um=={CO:BP,GK:'agent-outer-csid'};im=_df(BN,{AK:fu},server_hint=A0);assert im=={CO:BN,GK:''};i4=_s('r17-gap-istart');it=_bd(tp,'r17_gap-is.jsonl');_af(it,i4,'t-ist',_b3({AX:GL,DG:i4,C9:'t-ist',E9:{'id':'pre-mint-gap-cmd',AX:DW,BR:_a7('premint_gap')}},ts=t3),_bl('g' * 3000),_b4(i4,'t-ist',_fn(),_jd(_ad()),t4),_ab('pre-mint-gap-cmd','t-ist','premint_gap',i4,t5));ii,_=_bn(it,i4,tp,read_bound=1024);assert ii==[];cs=_s('r17-corrupt-gap');ct=_bd(tp,'r17_corrup.jsonl');_af(ct,cs,'t-c1')
 with ct.open('a',encoding=A5)as fh:
  fh.write('{corrupt start_session json line\n')
 _ac(ct,_bl('k' * 3000));_,s1=_bn(ct,cs,tp,read_bound=1024);assert s1[DX]is True;_ac(ct,_ar('t-c2'),_ab('cor-2','t-c2','after_corrupt_gap',cs,t5));ic,s2=_b1(str(ct),cs,s1,home=tp,bound=True);assert ic==[];assert s2[DX]is True;vb=_bb("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",tp,AF,AU,'1','codex:r17:bashs');_a9(vb,B8)
def test_rejected_identity_response_does_not_untaint_slot(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t1,t2,t3=_b5(60,40,20,5);fu=_u4('44444444');rc=_ay(_jd({AJ:True,AK:AA,AB:AC,BV:True,EZ:GZ}));assert rc is not None and rc[S2O]is True;bu,_=_az([(rc,{CO:A3,C4:fu,DP:BG})],{},False,AI);assert bu is not None and bu[AW]==AA and(bu[AB]==AC);assert _ay(_jd({AJ:True,AK:AA,AB:AC,FJ:EH}))is None;i2=_s('r18-id-fn');i3=_ag(tp,i2,'r18_id-fn.jsonl',ti);_af(i3,i2,'t-fn',_ed(i2,'t-fn',_fn(),_jd({AJ:True,AK:fu,AB:'agent-fn-b',CY:DA,BO:False}),t1),_c9(i2,'t-fn',_cs('agent-sibling-csid'),_jd({AJ:True,AK:AA}),t2),_ab('id-fn-c1','t-fn','after_id_fn',i2,t3));assert _bk(i3,i2,tp,sender=lambda *_a,**_kw:'ok')==AE;a0=_s('r18-agy-idfn');_bm(tp,a0,ti);af,a1=_am(tp,mp,slot=a0);_ac(a1,_a6(1,'force_new identity and ERROR test step'),_aw(2,BM,_co(_a7('agy_error_step'),AF)),_a5(3,t1,status='ERROR'),*_bu(4,_fn(),None,f'Created At: {t2}\nCompleted At: {t2}\n' + _jd({AJ:True,AK:fu,AB:'agent-fn-agy',CY:DA,BO:False})),_aw(6,BM,_co(_a7('after_agy_idfn'),AF)),_a5(7,t3));assert _cz(af,a0,tp,sender=lambda *_a,**_kw:'ok')==AE;cs=_s('r18-corrupt-win');ct=_bd(tp,'r18_corrup.jsonl');_af(ct,cs,'t-cw')
 with ct.open('a',encoding=A5)as fh:
  fh.write('{corrupt start_session row in normal window\n')
 _ac(ct,_ab('cw-1','t-cw','after_win_corrupt',cs,t3));ic,s0=_bn(ct,cs,tp);assert ic==[];assert s0[DX]is True;hs=_s('r18-hist-turn');ht=_bd(tp,'r18_hist-t.jsonl');lh=_ab('late-hist','turn-hist-0','late_hist',hs,t3);_af(ht,hs,'turn-hist-0',_b4(hs,'turn-hist-0',_fn(),_jd(_ad()),t1),_ar('turn-cur-1'),lh,_ab('cur-hist','turn-cur-1','cur_hist',hs,t3,output=CB));ih,_=_bn(ht,hs,tp);_bh(ih,'cur_hist')
 for ec in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py','cd /tmp && env cd / && python3 -m pytest tests/test_a.py','cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
  ve=_bb(ec,tp,AF,slot='codex:r18:extcd');assert ve[CA]==B8,f'falsely emitted {ec}: {ve}'
 for ft,pt,sl_t in(('pytest --timeout=1 tests/test_to.py -q','pytest --timeout=600 tests/test_to.py -q','codex:r18:to'),(_a7('rr'),'pytest --reruns=10 tests/test_rr.py -q','codex:r18:rr')):
  _bb(ft,tp,AF,AU,'1',sl_t,9500.0);vp_t=_bb(pt,tp,AF,slot=sl_t,now=9510.0);assert vp_t[CA]==BA;assert vp_t[BH]is None
def test_agy_pre_invocation_offset_and_untrusted_command_rejection(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t5,t6=_b5(40,20,5);fu='55555555-1111-4222-8333-555555555555'
 for uc in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q','export PATH+=:/tmp/x && pytest tests/test_a.py -q','PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q','UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q','UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q',"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && pytest tests/test_a.py -q','./bin/export && pytest tests/test_a.py -q','env set && pytest tests/test_a.py -q'):
  vu=_bb(uc,tp,AF,AU,'1','codex:r19:env');assert vu[CA]==B8,f'falsely emitted {uc}: {vu}'
 a4=_s('r19-preblock-corrupt');ap,a5=_ae(tp,mp,a4);_aa(a5,1,FG);po=a5.stat().st_size
 with a5.open('a',encoding=A5)as fh:
  fh.write('{corrupt foreign start_session before stop block\n')
 _ac(a5,*_aj(2,'preblock','c-pre',t5),_ej(4,'<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'),{A4:5,AX:CX,DS:'done'});s4={A8:SV,FI:a5.stat().st_ino,FH:a5.stat().st_dev,CH:po};ip,sp=_bg(ap,a4,s4);assert ip==[];assert sp[DX]is True;_br(mp,C1,str(os.getpid()));ha=_c4();assert ha.startswith(f'pid:{os.getpid()}:');r7=_da(AI,AA,AC,ha,S1X);wi=_ay(_jd({AJ:True,AK:AA,AB:AC,BO:True,EX:S14,C5:{DO:False,FO:'weak'}}));assert wi is not None;rw,_=_az([(wi,{CO:BN})],r7,True,AI);assert rw is None;si=_ay(_jd({AJ:True,AK:AA,AB:AC,BO:True,EX:S14,C5:{DO:True,FO:'strong'}}));assert si is not None;si[C2]='2026-12-20T00:00:10Z';rb,_=_az([(si,{CO:BN})],{**r7,D9:'pid:999999:other'},True,AI);assert rb is None;rg,_=_az([(si,{CO:BN})],r7,True,AI);assert rg is not None and rg[BI]is False;assert DB not in rg;pr=_aq(_jd({AJ:True,D5:True,AK:AA,EZ:GZ}),fallback_csid=AC,allow_empty_csid=True,tool_hint=BP);assert pr is not None and pr[S2O]is True;_ch,nt,s0,conf=_cd(pr,BP,f'{fu}:agent-foreign',AA,AC,True);assert nt is True and conf is False;i6=_s('r19-idmint');it=_bd(tp,'r19_idmint.jsonl');pi=_ab('pre-id','t-idm','before_id_mint',i6,ti)
 _af(it,i6,'t-idm',pi,_ed(i6,'t-idm',_fn(),_jd({AJ:True,AK:AA,AB:AC,CY:DA,BO:False}),t5),_ab('post-id','t-idm','after_id_mint',i6,t6,output=CB));ii,_=_bn(it,i6,tp);_bh(ii,'after_id_mint');s3=_s('r19-spill');s10,st=_am(tp,mp,s3);_aa(st,1,'go');sd=s10 / DN / FE / '2';sd.mkdir(parents=True,exist_ok=True);rs=sd / 'real.txt';_wt(rs,_jd(_ad())+ '\n');rs.chmod(384);ss=sd / D3;ss.symlink_to(rs);se=_b8(f"The tool's output was truncated. You can find the full output in a file at file://{ss}.");assert she._extract_onboard_response_from_generic(se,str(st))is None;ss.unlink();rs.rename(ss);ss.chmod(438);assert she._extract_onboard_response_from_generic(se,str(st))is None;ss.chmod(384);assert she._extract_onboard_response_from_generic(se,str(st))is not None;a0=_s('r19-bnd-run');ab,a1=_ae(tp,mp,a0);_aa(a1,1,FG,_aw(2,AG,_fn(),'ob-run'));r9=a1.stat().st_size;_ac(a1,_an(3,'',status=E6),_bz(4,'turn 2 ' + 'p' * 200),*_aj(5,'bnd','c-bnd',t6));tb=a1.stat().st_size - r9;_eb(ab,a0,{A8:SV,FI:a1.stat().st_ino,FH:a1.stat().st_dev,CH:0},read_bound=tb);r8=_s('r19-rot-dedup');rt=_bd(tp,'r19_rot.jsonl');_af(rt,r8,'t-rot',_ab('pytest-rot-1','t-rot','rot1',r8,t5))
 for idx in range(300):
  _ac(rt,_en(f'ls-{idx}','t-rot','ls -la',r8,t6,output='ok\n'))
 ir,sr=_bn(rt,r8,tp);assert len(ir)==1;assert len(sr[BQ])==1;rc=_bd(tp,'r19_rot-ne.jsonl');rc.write_bytes(rt.read_bytes());i2,_=_b1(str(rc),r8,sr,home=tp,bound=True);assert i2==[];a2=_s('r19-fb-guard');af,a3=_am(tp,mp,a2);_aa(a3,1,'bind then mint',*_bc(2,{AK:AA,AB:'agent-unverified-fb'},'bs-1',_a2()));gp={B4:a2,S1U:str(af),BX:{'id':'ss-2',DT:AG},'stepIdx':4};d1=gci._agy_claim_turn_mint_guard(gp,_jd(gp),kind=FL);assert d1==''
def test_operator_token_secret_file_permissions_and_codex_csid_match(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_cq(mp,tp);nd=datetime.now(timezone.utc).replace(microsecond=0);ti=_a3(nd,40);t4=_a3(nd,20);t5=_a3(nd,5);fu='66666666-1111-4222-8333-666666666666';_cp(mp,CW);_cp(mp,EE);_cp(mp,'UNITARES_SECRETS_FILE');_cp(mp,EP);_cp(mp,G3);cs=tp / '.config' / 'cirwel' / GM;cs.parent.mkdir(parents=True,exist_ok=True);_wt(cs,'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n');cs.chmod(384);assert to.resolve_operator_token(home=tp)=='cirwel-legacy-tok';_br(mp,EP,'/dev/null');assert to.resolve_operator_token(home=tp)=='';c5=tp / 'custom-secrets.env';_wt(c5,'UNITARES_OPERATOR_TOKEN=custom-env-tok\n');c5.chmod(384);_br(mp,EP,str(c5));assert to.resolve_operator_token(home=tp)=='custom-env-tok';_cp(mp,EP);_br(mp,CW,D4)
 for bu in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q','uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q','UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
  v_uv=_bb(bu,tp,AF,slot='codex:r20:uv');assert v_uv[CA]==B8,f'falsely emitted {bu}: {v_uv}'
 for wt in([GE,'-q','--junitxml=tests/test_deleted.py'],[GE,'-q','--log-file','tests/test_log.py'],'pytest >& tests/test_out.py',"bash -c '>& tests/test_out.py; pytest -q'"):
  mw=to.extract_command_metadata(wt,cwd=AF);assert mw['wrote_test']is True and mw['tree_modified']is True,(wt,mw);v_wt=_bb(wt,tp,AF,slot='codex:r20:wt');assert v_wt[CA]==B8 and v_wt[ES]=='red_step'
 wr=_jd({AJ:True,CY:BO,AK:AA,E0:True});assert _aq(wr,allow_empty_csid=True,tool_hint=BN)is None;ue=_jd({AJ:True,AK:AA,AB:AC,'archived':True,BO:False,C5:{DO:False,FO:'weak'}});pu=_aq(ue,allow_empty_csid=True,tool_hint=BN);assert pu is not None;_c_u,tu,_s_u,cu=_cd(pu,BN,f'{fu}:agent-b',AA,AC,True);assert tu is True and cu is False;ur=_ay(_jd({AJ:True,AK:AA,AB:'agent-rotated-weak',BO:False,C5:{DO:False,FO:'weak'}}));assert ur is not None;rr,_=_az([(ur,{CO:BN})],{AW:AA,AB:AC,A8:2,CR:AI},False,AI);assert rr is None;_br(mp,C1,str(os.getpid()));ha=_c4();p6=_s('r20-pre-rej');pr,p7=_ae(tp,mp,p6,extra={BI:True,DB:BL,E2:f'{AA}:{AC}',D9:ha});_aa(p7,1,'try weak identity',*_bu(2,{AK:AA},'id-w',ue));pp=_ao(p6,pr);rp,r8=_cy(pp);assert rp=={};assert r8==B8;assert _df(BN,{},server_hint=A0)=={CO:BN,GK:''};bs=_s('r20-bare-id');bt=_bd(tp,'r20_bare-i.jsonl');_af(bt,bs,'t-bare',_ed(bs,'t-bare',{},_jd({AJ:True,AK:fu,AB:'agent-bare-b',CY:DA,BO:False}),t4),_ab('post-bare','t-bare','after_bare_id',bs,t5));_d2(bt,bs,tp);a2=_s('r20-corrupt-order');ao,a3=_ae(tp,mp,a2);_aa(a3,1,FG,*_ai(2,_fn(),'ss-ok',_ad()))
 with a3.open('a',encoding=A5)as fh:
  fh.write('{corrupt record AFTER valid target mint\n')
 _aa(a3,4,'turn 2',*_aj(5,'ord','c-ord',t5));io,so=_bg(ao,a2);assert io==[];assert so[DX]is True;a0=_s('r20-gap-step');ag,a1=_ae(tp,mp,a0);_aa(a1,1,FG,_aw(2,AG,_fn(),'ss-g'));ss=a1.stat().st_size;_ac(a1,_an(5,_ad()),_bz(6,'turn 2'),*_aj(7,'gap_step','c-gs',t5));_eb(ag,a0,{A8:SV,FI:a1.stat().st_ino,FH:a1.stat().st_dev,CH:0},read_bound=a1.stat().st_size - ss);b4=_s('r20-big-turn');b1=_bd(tp,'r20_big-tu.jsonl');_af(b1,b4,'t-big-1');ib,s3=_bn(b1,b4,tp);assert ib==[];_ac(b1,_ab('big-pt-1','t-big-1',S2M,b4,t4,output='3 passed in 0.2s\n'),_bl('m' * 4096));i2,s0=_b1(str(b1),b4,s3,home=tp,read_bound=1024,bound=True);_bh(i2,S2M);ic,_=_bn(b1,b4,tp,read_bound=1024);_bh(ic,S2M)
def test_server_minted_onboard_response_updates_slot_lineage(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t4,t5=_b5(40,20,5);fu='77777777-1111-4222-8333-777777777777';rs=_jd({AJ:True,AK:AA,AB:AC,BV:True,C5:{FO:'weak',DO:False,'proof_origin':'server_inferred','baseline':'fresh_identity'}});mc=_ay(rs);assert mc is not None;assert mc[F2]is True;assert mc[EJ]is False;br,_=_az([(mc,{CO:A3})],{},False,AI);assert br is not None;assert br[AW]==AA and br[AB]==AC;pr=_aq(rs);assert pr is not None;ch_m,tm,_s_m,cm=_cd(pr,A3,f'{fu}:agent-b',AA,AC,True);assert ch_m is True and tm is False and(cm is True);ac=_jd({AJ:True,AK:AA,AB:AC,CY:DA,'archived':True,E0:True});pa=_aq(ac,allow_empty_csid=True,tool_hint=BN);assert pa is not None and pa[EQ]is True;_ca,ta,_sa,ca=_cd(pa,BN,f'{fu}:agent-b',AA,AC,True);assert ta is True and ca is False
 for be in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q','env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q','cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
  v_ec=_bb(be,tp,'/tmp/demo',slot='codex:r21:envcd');assert v_ec[CA]==B8,f'falsely emitted {be}: {v_ec}'
 ds=_s('r21-dl-gap');dt=_bd(tp,'r21_dl-gap.jsonl');_af(dt,ds,'t-dl');_i0,sd=_bn(dt,ds,tp);_ac(dt,_b4(ds,'t-dl',_fn(),_jd(_ad(fu,'agent-for')),t4),_bl('x' * 2048),_ab('dl-for-cmd','t-dl','foreign_dl',ds,t5));ticks=iter([10.0,999.0]);_a0(mp,to.time,F9,lambda:next(ticks,999.0));i0,s2=_b1(str(dt),ds,sd,home=tp,read_bound=1024,deadline=50.0,bound=True);mp.undo();_br(mp,CW,D4);_cq(mp,tp);assert i0==[];assert s2[CH]==sd[CH];i1,s3=_b1(str(dt),ds,s2,home=tp,read_bound=1024,bound=True);assert i1==[];assert s3[BE]is True;_br(mp,C1,str(os.getpid()));ha=_c4();fc=_ay(_jd(_a2()),fallback_csid='agent-fb-trunc');assert fc is not None;rf,_=_az([(fc,{CO:BP})],_da(AI,AA,AC,ha),True,AI,truncated_without_start=True);assert rf is None;ut=tp / 'untrusted_ws_transcript.jsonl';_ac(ut,_a6(1,'hi'),*_bu(2,{},'bi-1',{AJ:True,AK:fu,AB:'agent-forged',CY:DA}));assert she.recover_agy_identity_from_transcript({B4:'conv-untr-bare',GJ:str(ut)},workspace=tp,slot='conv-untr-bare')is False;ns=_s('r21-num-csid');_bm(tp,ns,csid='placeholder');nc=_b9(tp,ns);_cx(nc,{AW:AA,AB:123,CR:ns,A8:2});nc.chmod(384);np={B4:ns};assert _cy(np)==({},B8);a1=_s('r21-int-user');ai,a2=_ae(tp,mp,a1);_aa(a2,1,FG);a0=a2.stat().st_size
 _ac(a2,_aw(2,AG,_fn(),'ss-int'),_bz(3,'interrupted by user turn 2'),*_aj(4,'after_int','c-int',t5));_eb(ai,a1,{A8:SV,FI:a2.stat().st_ino,FH:a2.stat().st_dev,CH:a0})
def test_identity_created_vs_omitted_is_new_binding_strength(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t2,t3=_b5(40,20,5);fu='88888888-1111-4222-8333-888888888888';ri=_jd({AJ:True,AK:AA,AB:AC,CY:DA,BO:False});ic=_ay(ri);assert ic is not None;assert ic[F2]is True;assert ic[EQ]is False;assert ic[EJ]is False;r6,_=_az([(ic,{CO:BN})],{},False,AI);assert r6 is not None and r6[AW]==AA;un=tp / 'untrusted_named_identity.jsonl';_ac(un,_a6(1,'hi'),*_bu(2,{DT:'forged-agent'},'ni-1',{AJ:True,AK:fu,AB:'agent-forged-2',CY:DA,BO:False}));assert she.recover_agy_identity_from_transcript({B4:'conv-untr-named',GJ:str(un)},workspace=tp,slot='conv-untr-named')is False;wo=_aq(_jd(_do(AA,AC,{DO:False,FO:'weak'})));assert wo is not None;_cw,tw,_sw,cw=_cd(wo,A3,f'{fu}:agent-b',AA,AC,True);assert tw is True and cw is False;ws=_ay(_jd(_db(fu,'agent-sw-resume')));assert ws is not None;rs,_=_az([(ws,{CO:A3,C4:AA,DP:F7})],{AW:AA,AB:AC,A8:2,CR:AI},False,AI);assert rs is None;a0=_s('r22-hold-ob');ah,a1=_ae(tp,mp,a0);_aa(a1,1,FG);pb=a1.stat().st_size;_ac(a1,_aw(2,AG,_fn(),'ob-eof'));ih,sh=_bg(ah,a0,{A8:SV,FI:a1.stat().st_ino,FH:a1.stat().st_dev,CH:pb},identity_changed=True);assert ih==[];assert sh[CH]==pb;assert sh['awaiting_in_delta_bind']is True;_ac(a1,_an(3,_ad(fu,'agent-for-h')),*_aj(4,'for_h','c-h',t3));_eb(ah,a0,sh)
 ds=_s('r22-disabled-wm');dt=_ag(tp,ds,'r22_dis.jsonl');_af(dt,ds,'t-on-1',_ab('dis-1','t-on-1','on_1',ds,ti));d4:list[dict]=[];dp=_au(ds,dt);assert _av(dp,ds,tp,posts=d4)==CS;_bf(d4,'on_1');_ba(mp,'off');_ac(dt,_ar('t-off-2'),_ab('dis-2','t-off-2','secret_off',ds,t2));assert _av(dp,ds,tp,posts=d4)==CM;_ba(mp,'on');_ac(dt,_ar('t-on-3'));assert _av(dp,ds,tp,posts=d4)==AE;_bf(d4,'on_1');a2=_s('r22-large-agy');al,a3=_ae(tp,mp,a2);_aa(a3,1,FG);pl=a3.stat().st_size;_aa(a3,2,'turn 2 large',{A4:3,AX:CX,DS:'r' * 4096},_ak(4,_a7('large_agy'),'c-lg'),_a5(5,t3,CB));i5,_=_bg(al,a2,{A8:SV,FI:a3.stat().st_ino,FH:a3.stat().st_dev,CH:pl},read_bound=1024);_bh(i5,'large_agy');il,_=_bg(al,a2,read_bound=1024);_bh(il,'large_agy')
 for us in('set -nv && pytest tests/test_a.py -q','set -n && pytest tests/test_a.py -q','set -v && pytest tests/test_a.py -q','set -o noexec && pytest tests/test_a.py -q','set -o verbose && pytest tests/test_a.py -q','set && pytest tests/test_a.py -q'):
  v_us=_bb(us,tp,AF,slot='codex:r22:set');assert v_us[CA]==B8,f'falsely emitted {us}: {v_us}'
 vs=_bb('set -euo pipefail && pytest tests/test_safe_set.py -q',tp,AF,slot='codex:r22:safeset');_a9(vs,BA);ms=_s('r22-multistop-cold');mt=_bd(tp,'r22_mc.jsonl');_af(mt,ms,'t-mc-old',_ar('t-mc-cur'),_bl('z' * 4096),_ab('mc-1','t-mc-cur','mc_big',ms,t3));_a0(mp,to,CK,1024);_a0(mp,to,G0,512);im,sm=_bn(mt,ms,tp,read_bound=512);assert im==[]and sm[F4]is True;assert 't-mc-old' in sm[S2L];assert 't-mc-cur' not in sm[S2L];_a0(mp,to,CK,64 * 1024 * 1024);i0,s1=_b1(str(mt),ms,sm,home=tp,read_bound=512,bound=True);_bh(i0,'mc_big');assert s1[F4]is False
def test_weak_readonly_success_cannot_clear_foreign_taint(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);ha=_c4();assert ha.startswith(f'pid:{os.getpid()}:');nd=datetime.now(timezone.utc).replace(microsecond=0);td=nd - timedelta(seconds=45);t6=nd - timedelta(seconds=30);t8=nd - timedelta(seconds=15);t10=nd - timedelta(seconds=5);ti=td.strftime(B3);t7=t6.strftime(B3);t9=t8.strftime(B3);t11=t10.strftime(B3);fu='99999999-1111-4222-8333-999999999999';rb=_da(AI,AA,AC,ha);ws=_ay(_jd(_do(fu,'agent-weak-succ',{DO:False,FO:'weak'})));assert ws is not None;rw,_=_az([(ws,{CO:A3,C4:AA,DP:BG})],rb,True,AI);assert rw is None;rs=_ay(_jd({AJ:True,AK:fu,AB:'agent-resumed-succ',BO:True}));assert rs is not None;r3,_=_az([(rs,{CO:A3,C4:AA,DP:BG})],rb,True,AI);assert r3 is None;sm=_ay(_jd(_ad()));assert sm is not None;r16,_=_az([(sm,{CO:A3})],rb,True,AI);assert r16 is None;rr,_=_az([(sm,{CO:A3})],{**rb,D9:'pid:999999:other'},True,AI);assert rr is None;b7=_s('r23-bg-off');bo,b8=_ae(tp,mp,b7);_aa(b8,1,'turn 1 on launch bg-76',_ak(2,_a7('bg_on_ok'),'bg-on-1'),_an(3,f'Created At: {ti}\nTool is running as a background task with task id: {b7}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status=E6),_cc(4,'waiting for task-76'));b9:list[dict]=[];bp=_bp(b7,bo);assert _be(bp,b7,tp,posts=b9)==AE;_ba(mp,'off')
 _aa(b8,5,'turn 2 off launch bg-77',_ak(6,_a7('secret_bg_off'),'bg-off-1'),_an(7,f'Created At: {t7}\nTool is running as a background task with task id: {b7}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status=E6),_cc(8,'waiting for task-77'));assert _be(bp,b7,tp,posts=b9)==CM;_ba(mp,'on');_ac(b8,{A4:9,AX:EN,AO:f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t9} sender={b7}/task-76 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b7}/task-76" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{A4:10,AX:EN,AO:f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t11} sender={b7}/task-77 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b7}/task-77" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_cc(11,'both done'));assert _be(bp,b7,tp,posts=b9)==CS;_bf(b9,'bg_on_ok');me=_s('r23-mc-early');m15=_bd(tp,'r23_mc-ear.jsonl');_af(m15,me,'t-mc-early',_ab('mc-early-1','t-mc-early','early_in_cold_gap',me,t7),_bl('m' * 4096));_a0(mp,to,CK,1024);_a0(mp,to,G0,512);im,s4=_bn(m15,me,tp,read_bound=512);assert im==[]and s4[F4]is True
 assert len(s4['cold_test_spans'])==1;_a0(mp,to,CK,64 * 1024 * 1024);i11,s5=_b1(str(m15),me,s4,home=tp,read_bound=512,bound=True);_bh(i11,'early_in_cold_gap');assert s5[F4]is False;a0=_s('r23-huge-eof');ah,a1=_am(tp,mp,a0);_aa(a1,1,'go',*_aj(2,'before_huge_planner','c-he',t7),{A4:4,AX:CX,DS:'x' * 3000});ih,_=_bg(ah,a0,read_bound=1024);_bh(ih,'before_huge_planner');a2=_s('r23-ord-taint');ao,a3=_am(tp,mp,a2);_aa(a3,1,'go',*_aj(2,'before_foreign','c-b1',ti),*_ai(4,_fn(),'ob-f1',_ad(fu,'agent-for-23')),{A4:6,AX:CX,DS:'p' * 2048},*_aj(7,'after_foreign','c-a1',t9));io,so=_bg(ao,a2,read_bound=1024);i12,s17=_bg(ao,a2,read_bound=8192);assert _c8(io)==_c8(i12)==_t('before_foreign');assert so[BE]is True and s17[BE]is True;a5=_s('r23-ord-rebind');a4,a6=_am(tp,mp,a5);_aa(a6,1,'t1');op=a6.stat().st_size;_aa(a6,2,'t2',*_aj(3,'before_rebind','c-b2',ti),*_bc(5,_cs(),'bs-t2',f'Created At: {t7}\nCompleted At: {t7}\n' + _jd(_a2(AA,AC))),{A4:7,AX:CX,DS:'q' * 2048},*_aj(8,'after_rebind','c-a2',t9));oi={A8:SV,FI:a6.stat().st_ino,FH:a6.stat().st_dev,CH:op};i13,_=_bg(a4,a5,oi,identity_changed=True,read_bound=1024);i14,_=_bg(a4,a5,oi,identity_changed=True,read_bound=8192);assert _c8(i13)==_c8(i14)==_t('after_rebind')
 for rc in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest=tests/test_helper.py; pytest -q >$dest','pytest -q >tests/test_*.py'):
  v_rd=_bb(rc,tp,AF,slot='codex:r23:redir');assert v_rd[CA]==B8,f'falsely emitted {rc}: {v_rd}'
 rm=_aq(_jd({AJ:True,AK:AA,AB:AC,BV:True,EZ:GZ}));assert rm is not None;c0,t13,sr,c1=_cd(rm,A3,'',AA,AC,False);assert c0 is True and t13 is False and(c1 is True)and(sr==f'{AA}:{to._csid_sha(AC)}');cr,tr,_,c10=_cd(rm,A3,f'{fu}:agent-b',AA,AC,True);assert cr is False and tr is True and(c10 is False);ms=_s('r23-started-ms');mt=_bd(tp,'r23_ms.jsonl');tm=int(td.timestamp()* 1000);t12=int(t10.timestamp()* 1000);_af(mt,ms,'t-ms-1',_b3({AX:GL,DG:ms,C9:'t-ms-1','started_at_ms':tm,E9:{'id':'call-pre-bind-ms',AX:DW,BR:_a7('pre_bind_ms')}}),_b3({AX:EL,DG:ms,C9:'t-ms-1',GH:t12,E9:{'id':'call-pre-bind-ms',AX:DW,BR:_a7('pre_bind_ms'),BB:BQ,FM:0,E1:BK}}));i2,_=_bn(mt,ms,tp,bind_ts=t6.timestamp());assert i2==[]
def test_forged_workspace_transcript_and_deadline_rollback(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);ha=_c4();nd=datetime.now(timezone.utc).replace(microsecond=0);ti=_a3(nd,40);t6=_a3(nd,25);t7=_a3(nd,10);fu='aaaaaaaa-1111-4222-8333-aaaaaaaaaaaa';assert _ay(_jd({AJ:True,EI:{AK:fu},AB:'cb',BV:True}))is None;vs=_ay(_jd(_ad(fu,'cb')));assert vs is not None;vs[S29]=False;assert _az([(vs,{CO:A3})],{},False,AI)[0]is None;wd=_b6(tp / 'agent_ws');wf=wd / 'forged_transcript.jsonl';_ac(wf,_a6(1,'hi'),*_ai(2,_fn(),'ss-w',_ad(fu,'agent-forged-ws')));assert she.recover_agy_identity_from_transcript({B4:'conv-ws-forged',GJ:str(wf)},workspace=wd,slot='conv-ws-forged')is False
 for bc in(123,True,{'abc':True},['csid']):
  assert _ay(_jd({AJ:True,AK:AA,AB:bc,CY:DA}))is None;assert _aq(_jd({AJ:True,AK:AA,AB:bc,CY:DA}),allow_empty_csid=True,tool_hint=BN)is None
 dd=_s('r24-dis-dl');d3=_ag(tp,dd,'r24_dis-dl.jsonl');_af(d3,dd,GW,_ab('dis-dl-1',GW,'dis_before_dl',dd,ti),_b3({AX:GL,DG:dd,C9:GW,E9:{'id':'dis-inflight-1',AX:DW,BR:_a7('dis_inflight')}}),_bl('d' * 2048));_,s5=_bn(d3,dd,tp,skip_watermark_only=True,read_bound=512,deadline=0.0);assert s5[DY]==d3.stat().st_size;cl=_ab('dis-late-nostart',GW,'dis_late_nostart',dd,t7);_ac(d3,_ar('t-on-2'),_b3(_ds(dd,GW,{'id':'dis-inflight-1',AX:DW,BR:_a7('dis_inflight'),BB:BQ,FM:0,E1:BK})),cl,_ab('on-after-1','t-on-2','enabled_after',dd,t7));ia,_=_b1(str(d3),dd,s5,home=tp,skip_watermark_only=False,read_bound=512,bound=True);_bh(ia,'enabled_after');rc=_da(AI,AA,AC,ha,t6);p5=she._extract_onboard_response_from_generic({BB:EY,EV:ti,AO:_jd(_a2())},fallback_csid=AC);assert p5 is not None;p5[S29]=True;p5['_slot_bound_transcript']=True;assert _az([(p5,{CO:BP})],rc,True,AI)[0]is None;pe={**p5,C2:t7};cn={k:v for k,v in rc.items()if k!=G8};assert _az([(pe,{CO:BP})],cn,True,AI)[0]is None;es=_s('r24-inturn-evict');eb,et=_am(tp,mp,es);_aa(et,1,'go',*_bc(2,_cs(),'b1',_a2(),t7),*_at(4,{},'s1',_ap(),t7));_a8(es,'s1');ei=_bi(_ao(es,eb));assert len(ei.candidates)==1;assert ei.candidates[0][0].get(S0Q)is True;assert _az(ei.candidates,{**rc,CR:es},True,es)[0]is None
 a1=_s('r24-agy-pg');ap,a2=_am(tp,mp,a1);_aa(a2,1,'old turn 1',*_aj(2,'historical_turn1','c-old',ti),{A4:4,AX:CX,DS:'h' * 1200},_bz(5,'current turn 2'),*_aj(6,'current_turn2','c-cur',t6),{A4:8,AX:CX,DS:'z' * 3000});a0=_cl(a1,ap);_a0(mp,to,CK,900);_a0(mp,to,G0,450);a3:dict={};ac:list[list[str]]=[]
 for _ in range(10):
  i4,a3=_b0(a0,a1,a3,read_bound=512,bound=True);ac.extend((x[BR][BJ]for x in i4))
  if not a3.get('agy_cold_gap_scan'):
   break
 assert ac==_t('current_turn2');_aa(a2,9,'turn 3 incremental',*_aj(10,'incremental_turn3','c-t3',t7),{A4:12,AX:CX,DS:'w' * 3000});ic:list[list[str]]=[]
 for _ in range(10):
  ii,a3=_b0(a0,a1,a3,read_bound=512,bound=True);ic.extend((x[BR][BJ]for x in ii))
  if a3[CH]==a2.stat().st_size:
   break
 _a0(mp,to,CK,64 * 1024 * 1024);assert ic==_t('incremental_turn3');s4=to.extract_command_metadata('pytest -n4 tests/test_a.py',cwd=AF)[EG];sp=to.extract_command_metadata('pytest --numprocesses=4 tests/test_a.py',cwd=AF)[EG];sd=to.extract_command_metadata('pytest --dist=each -n 4 tests/test_a.py',cwd=AF)[EG];ss=to.extract_command_metadata('pytest tests/test_a.py',cwd=AF)[EG];assert s4 and s4==sp;assert s4!=ss and sd!=s4 and(sd!=ss)
 for up in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q','HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q','VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
  vp=_bb(up,tp,AF,slot='codex:r24:pkgenv');assert vp[CA]==B8,f'falsely emitted {up}: {vp}'
 vc=_bb('# run tests\ncd /workspace && pytest tests/test_a.py -q\n',tp,'/other',slot='codex:r24:commentnl');_a9(vc,BA);vu=_bb('cd /workspace\npytest tests/test_a.py -q\n',tp,'/other',slot='codex:r24:uncondnl');_a9(vu,B8)
def test_agy_unbounded_eviction_and_retry_mint_recovery(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t5=_b5(30,10);u7='bbbbbbbb-1111-4222-8333-bbbbbbbbbbbb';ue=_s('r25-ub-evict');ub,u6=_am(tp,mp,ue);up=_ao(ue,ub);fm={**up,BX:_al(AG,_fn(),'m-a')};assert _ah(fm)=={A6:B7};_aa(u6,1,FZ,*_ai(2,_fn(),'m-a',_ad(),ti),*_at(4,{},'s-a',_ap(),ti));_a8(ue,'s-a');im=_bi(up);assert _az(im.candidates,{},False,ue)[0]is None;rc={**up,BX:_al(AG,_fn(),'m-b')};assert _ah(rc)=={A6:B7};_ac(u6,*_ai(6,_fn(),'m-b',_ad(u7,'agent-b-new'),t5));ia=_bi(up);cb,_=_az(ia.candidates,{},False,ue);assert cb is not None and cb[AW]==u7 and(cb[AB]=='agent-b-new');r4=_s('r25-ro-lookup');r2,rt=_ae(tp,mp,r4);_aa(rt,1,'parallel lookup + sync',_bx(2,_al(B6,{DT:'peer-agent'},'ro-1'),_al(AM,{CN:'ok'},'sy-1')));ri=_bi(_ao(r4,r2),require_slot_bound=True);assert ri.corrupt_or_gapped is False;rs=_di(r4,r2,{CN:'ok'});rd=_ah(rs);assert rd[A6]==B7;assert rd[CL][AB]==AC;ut=tp / 'umask_0664_stop.jsonl';_ac(ut,_a6(1,'hi'),_cc(2,'Hello from 0664 transcript.'));ut.chmod(436);eu=she.normalize_stop_hook({B4:'conv-umask',GJ:str(ut)},host='agy');assert eu.response_text=='Hello from 0664 transcript.';bt=_ay(_jd(_ad()));assert bt is not None;bt[C2]='not-a-valid-timestamp';rb,_=_az([(bt,{CO:A3})],{},False,AI);assert rb is not None and CG not in rb
 a0=_s('r25-agy-ov');ao,a1=_am(tp,mp,a0);o0:list[dict]=[_bz(1,'go'),_aw(2,AG,_fn(),'f-m'),_an(3,_ad(u7,'agent-for-ov'))];sn=4
 for b_i in range(140):
  o0.append(_ak(sn,f'pytest tests/test_ov_{b_i}.py -q',f'c-{b_i}'));o0.append(_a5(sn + 1,t5));sn+=2
 o0.append({A4:sn,AX:CX,DS:'z' * 2048});_ac(a1,*o0);_a0(mp,to,CK,16384);op=_cl(a0,ao);o1:dict={};oe:list=[]
 for _ in range(20):
  io,o1=_b0(op,a0,o1,read_bound=512,bound=True);oe.extend(io)
  if not o1.get('agy_cold_gap_scan'):
   break
 _a0(mp,to,CK,64 * 1024 * 1024);assert oe==[];assert o1[BE]is True;ps=_s('r25-dl-prog');p2=_bd(tp,'r25_prog.jsonl');_af(p2,ps,'t-p1',_bj('p-1',_a7('prog'),ps,t5),_bl('p' * 4096));_a0(mp,to,G0,512);pt=iter([10.0,49.99,999.0]);_a0(mp,to.time,F9,lambda:next(pt,999.0));_ip,sp=_bn(p2,ps,tp,read_bound=512,deadline=50.0);mp.undo();_br(mp,CW,D4);_cq(mp,tp);assert sp[CH]> 0
 for aa in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py','env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
  va=_bb(aa,tp,AF,'ERROR collecting tests/test_a.py\n1 error in 0.1s\n','2','codex:r25:addopts');assert va[CA]==B8,f'falsely emitted {aa}: {va}'
 r3=['pytest tests/test_a.py','python3.12 -m pytest tests/test_a.py','python3.13 -m pytest tests/test_a.py','python3.13 -O -m pytest tests/test_a.py','./scripts/dev/test-cache.sh tests/test_a.py','./.venv/bin/pytest tests/test_a.py'];sr=[tuple(to.extract_command_metadata(rf,cwd=AF)[EG])for rf in r3];assert all((len(sk)==1 for sk in sr));assert len(set(sr))==len(r3)
def test_delayed_background_completion_and_eviction_cutoff(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t1=_b5(30,10);ou='cccccccc-1111-4222-8333-cccccccccccc';ds=_s('r26-dis-bind');dt=_bd(tp,'r26_dis-bi.jsonl');_af(dt,ds,GQ,_c9(ds,GQ,_cs(),_jd(_a2(AA,AC)),ti));_,sd=_bn(dt,ds,tp,skip_watermark_only=True);assert GQ in sd[S2L];assert GQ not in sd['known_turn_ids'];_ac(dt,_ar('t-on-next'),_ab('late-db-1',GQ,'late_dis_bind',ds,t1));i0,_=_b1(str(dt),ds,sd,home=tp,skip_watermark_only=False,bound=True);assert i0==[];assert _ay(_jd({F3:True,AK:AA,AB:AC}))is None;assert _aq(_jd({F3:True,AK:AA,AB:AC}),allow_empty_csid=True,tool_hint=BN)is None;se=_s('r26-scoped-ev');s2,st=_am(tp,mp,se);_aa(st,1,'go',*_ai(2,_fn(),'m1',_ad(),ti),*_at(4,_cs('agent-unrelated-other'),'s-other',_ap(),ti),*_at(6,{},'s-outage',{FJ:'stable_session_id_rejected','reason':'lookup_unavailable'},t1));si=_bi(_ao(se,s2));assert len(si.candidates)==1;assert not si.candidates[0][0].get(S0Q);s3,_=_az(si.candidates,{},False,se);assert s3 is not None and s3[AW]==AA;uw=_b6(tp / 'uri_workspace');ut=uw / 'forged_uri_tx.jsonl';_ac(ut,_a6(1,'hi'),*_ai(2,_fn(),'u1',_ad(ou,'agent-uri-forged')));ui=_bi({B4:'conv-uri-ws',GJ:str(ut),S32:[f'file://{uw}']});assert ui.candidates==[];r0=_s('r26-ro-out');ro,r1=_am(tp,mp,r0)
 _aa(r1,1,'test + peer lookup',_bx(2,_al(BM,_cb(_a7('with_ro_lookup')),'c-ok'),_al(B6,{DT:'peer-agent'},'ro-run')),_a5(3,t1),_an(4,'',status=E6));ir,sr=_bg(ro,r0);_bh(ir,'with_ro_lookup');assert sr[BE]is False
def test_subsecond_timestamp_tie_breaking_and_non_governance_mcp_servers(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);ha=_c4();nd=datetime.now(timezone.utc).replace(microsecond=0);ti=_a3(nd,30);tm=(nd - timedelta(seconds=15)).replace(microsecond=789123).isoformat();tw=_a3(nd,15);ts=(nd - timedelta(seconds=15)).replace(microsecond=100000).isoformat();t11=_a3(nd,5);ub='dddddddd-1111-4222-8333-dddddddddddd';assert to._CODEX_GOVERNANCE_SERVERS==frozenset({A0,'unitares_governance'})
 for n6 in('governance','unitares','plugin_unitares-governance_unitares-governance'):
  assert _df(A3,_fn(),server_hint=n6)is None;assert _df(f'mcp__{n6}__start_session',_fn())is None
 rs=_da(AI,AA,AC,ha,tm)
 for c1,cm in((_ad(AA,'agent-same-new'),{CO:A3}),(_ad(ub,'agent-fresh-b'),{CO:A3}),(_ad(ub,'agent-succ-b'),{CO:A3,C4:AA,DP:BG}),({AJ:True,AK:ub,AB:'agent-id-b',CY:DA},{CO:BN})):
  c3=_ay(_jd(c1));assert c3 is not None;c3[C2]=ti;assert _az([(c3,cm)],rs,True,AI)[0]is None;c0={**c3,C2:ts};assert _az([(c0,cm)],rs,True,AI)[0]is None;cs={**c3,C2:tw};assert _az([(cs,cm)],rs,True,AI)[0]is None;cp={**c3,C2:t11};ro,_=_az([(cp,cm)],rs,True,AI);assert ro is not None and ro[BI]is False
 n9=_s('r27-noninj');n5,n10=_am(tp,mp,n9);_aa(n10,1,'go',*_ai(2,_fn(),'m1',_ad(),ti),_bx(4,_al(B6,{AK:ub,CE:True},'id-b1'),_al(AQ,_ut(BN,{AK:ub,CE:True}),'id-b2')),_an(5,_ap(),tw),_an(6,_ap(),tw));ni=_bi(_ao(n9,n5));assert len(ni.candidates)==1;assert not ni.candidates[0][0].get(S0Q);nc,_=_az(ni.candidates,{},False,n9);assert nc is not None and nc[AB]==AC;ls=_s('r27-live-evict');lw=_b6(tp / 'lc_ws');lb,lt=_ae(tp,mp,ls);_aa(lt,1,'turn 2',*_at(2,{CN:'ping'},'sy-dead',_ap(),ti));l5=_ao(ls,lb);_a8(ls,'sy-dead');eb,es=_cy(l5);assert eb=={}and es==B8;ca={**l5,BX:_al(AZ,{})};assert _ah(ca)=={A6:B7};ma={**l5,BX:_al(AG,_fn(),'rec-b')};assert _ah(ma)=={A6:B7};_ac(lt,*_ai(4,_fn(),'rec-b',_ad(ub,'agent-lc-b'),t11));e3,e4=_cy(l5);assert e4=='turn_transcript' and e3[AW]==ub and(e3[AB]=='agent-lc-b');_bt(l5,lw,ls,BD);ns=_s('r27-nocallid');nb,n8=_am(tp,mp,ns);n7=_ao(ns,nb);nm={**n7,BX:_al(AG,_fn())};assert _ah(nm)=={A6:B7};_aa(n8,1,FZ,*_ai(2,_fn(),None,_ad(),ti),*_at(4,{},None,_ap(),tw));_a8(ns,'',last_step=3);assert _ah(nm)=={A6:B7};_cf(nm);c4=_s('r27-checkins-off');ct=_ag(tp,c4,'r27_ckoff.jsonl');_af(ct,c4,'t-ck-off',_ab('ck-off-1','t-ck-off','while_checkins_off',c4,ti));c2=_au(c4,ct);pc:list[dict]=[]
 _br(mp,'UNITARES_CHECKINS','off');assert _av(c2,c4,tp,posts=pc)==CM;assert _cj(tp,c4,AH).is_file();_br(mp,'UNITARES_CHECKINS','on');assert _av(c2,c4,tp,posts=pc)==AE;assert pc==[];nt=_bd(tp,'r27_noturn.jsonl');_ac(nt,_b7(c4,AF));_,sn=_bn(nt,c4,tp);assert 'disabled_turn_ids' in sn;ve=_bb('pytest tests/test_a.py -k nonexistent',tp,AF,'captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','codex:r27:exit5');_a9(ve,B8,kind='no_run',reason='pytest_no_tests_collected')
def test_stale_binding_recovery_and_working_state_passthrough(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);ha=_c4();nd=datetime.now(timezone.utc).replace(microsecond=0);ti=_a3(nd,40);t15=_a3(nd,25);t16=_a3(nd,10);ub='eeeeeeee-1111-4222-8333-eeeeeeeeeeee';uc='ffffffff-1111-4222-8333-ffffffffffff';s6=_s('r28-stop-block');sw=_b6(tp / 'sb_ws');s3,st=_ae(tp,mp,s6);s5=_ao(s6,s3);_aa(st,1,'work',*_at(2,{},'sy-a',_ap(),ti),*_ai(4,_fn(),'m-b',_ad(ub,HB),t15));_a8(s6,'sy-a');_bt(s5,sw,s6,BD);cc={**s5,BX:_al(AZ,{})};da=_ah(cc);assert da[A6]==B7;assert da[CL][AB]==HB;_a8(s6,'sy-a');_bt(s5,sw,s6,BD);eb,e0=_cy(s5);assert e0=='live' and eb[AB]==HB;_ac(st,*_at(6,{},'sy-b-dead',_ap(),t16));_a8(s6,'sy-b-dead',csid=HB);assert _cy(s5)==({},B8);rs=_s('r28-dis-rot');rt=_ag(tp,rs,'r28_rot1.jsonl');r3=_bd(tp,'r28_rot2.jsonl');rr=[*_c6(rs,'t-rot-1'),_ab('call-dis-rot1','t-rot-1','off_rotated',rs,ti)];_ac(rt,*rr);_ac(r3,*rr);assert rt.stat().st_ino!=r3.stat().st_ino;rp:list[dict]=[];_ba(mp,'off');assert _bk(rt,rs,tp,posts=rp)==CM;_ba(mp,'on');assert _bk(r3,rs,tp,posts=rp)==AE;assert rp==[]
 for e1 in(True,False):
  s13=f"{AI}-r28-sw-ev-{('exp' if e1 else 'inj')}";s4,s14=_ae(tp,mp,s13);ss=_cs('agent-sw-b')if e1 else{};_aa(s14,1,'handoff',*_ai(2,_fn(AA,BG),'sw-1',_ad(ub,'agent-sw-b'),ti),*_at(4,ss,'sy-b',_ap(),t15))
  if not e1:
   _a8(s13,'sy-b',csid='agent-sw-b')
  s11=_ao(s13,s4);si=_bi(s11);s12,_=_az(si.candidates,{AW:AA,AB:AC,BI:False,A8:2,CR:s13},False,s13,refusal_steps=si.refusal_steps);assert s12 is not None;assert s12[BI]is True;assert s12[AW]==ub;assert s12[E2]==f'{ub}:agent-sw-b';assert _cy(s11)==({},B8)
 sr=_aq(_jd({AJ:True,AK:AA,AB:'agent-sibling-other',BO:True,EX:S14}));fr=_aq(_jd(_ad(uc,'agent-foreign-c')));uo=_aq(_jd(_a2()),allow_empty_csid=True,tool_hint=BP);e2=_aq(_jd(_a2()),fallback_csid=AC,allow_empty_csid=True,tool_hint=BP);_,t_s1,s7,cs=_cd(sr,BN,'',AA,AC,False);assert t_s1 is True and cs is False;_,t_s2,s8,c0=_cd(fr,A3,s7,AA,AC,t_s1);assert t_s2 is True and c0 is False;_,t_s3,s9,c1=_cd(uo,BP,s8,AA,AC,t_s2);assert t_s3 is True and c1 is False;_,t_s4,s10,c2=_cd(e2,BP,s9,AA,AC,t_s3);assert t_s4 is False and c2 is True and(s10==f'{AA}:{to._csid_sha(AC)}');ts=_s('r28-trunc-ev');tw=_b6(tp / 'tr_ws');tb,tt=_ae(tp,mp,ts);_a0(mp,she,B0,2048);_aa(tt,1,FZ,{A4:2,AX:CX,DS:'x' * 4096},*_at(3,{},'sy-tr',_ap(),ti),*_ai(5,_fn(),'m-tr-b',_ad(ub,'agent-tr-b'),t15));t17=_ao(ts,tb);_a8(ts,'sy-tr');assert _cy(t17)==({},'truncated');_bt(t17,tw,ts,BT);th=_bq(tp,ts);assert th[BI]is True;assert th[DB]==BL;_a0(mp,she,B0,2 * 1024 * 1024);lr=_da(AI,AA,AC,ha);fl=_ay(_jd(_ad(ub,'agent-leg-fresh')));assert fl is not None;fl[C2]=t16;rl,_=_az([(fl,{CO:A3})],lr,True,AI);assert rl is not None;assert rl[AW]==ub;assert rl[BI]is False
def test_host_process_anchor_mismatch_and_subagent_lineage_guards(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from contextlib import contextmanager;_c2(tp,mp);nd,ti,t15,t16=_b5(40,20,5);ub='12121212-1111-4222-8333-121212121212'
 for bh in('pid:999999:restarted',''):
  r12=f"{AI}-r29-rej-{('empty' if not bh else 'mismatch')}";_bm(tp,r12,extra={BI:True,DB:BL,E2:f'{AA}:{AC}',D9:bh});rb,_=_am(tp,mp,r12);uc=_cu(r12,rb,_fn());du=_ah(uc);assert du[A6]==DM;assert f'parent_agent_id="{AA}"' in du['reason'];wp=_cu(r12,rb,_fn(ub,BG));assert _ah(wp)[A6]==DM;ol=_cu(r12,rb,_fn(AA,BG));assert _ah(ol)=={A6:B7}
 bs=_s('r29-same-batch');b1,bt=_ae(tp,mp,bs);_aa(bt,1,'parallel switch + sync',_bx(2,_al(AG,_fn(AA,BG),'b-sw'),_al(AM,{},'b-sy')),_an(3,_ad(ub,'agent-batch-b'),ti),_an(4,_ap(),ti));bb=_ao(bs,b1);b0,b2=_cy(bb);assert b2=='turn_transcript' and b0[AW]==ub and(b0[AB]=='agent-batch-b');o9=_s('r29-agy-ov1m');ob,ot=_ae(tp,mp,o9);_aa(ot,1,'go',{A4:2,AX:CX,DS:'r' *(1024 * 1024 + 32),F6:[_al(AG,_fn(),'ov-ss')]},_an(3,_ad(ub,'agent-ov-b')),*_aj(4,'ov_after_b','ov-cmd',t15),{A4:6,AX:CX,DS:'z' * 4096});op=_cl(o9,ob);_a0(mp,to,CK,1024 * 1024 + 2048);io,o10=_b0(op,o9,read_bound=2048,bound=True);assert io==[];assert o10[BE]is True;_a0(mp,to,CK,64 * 1024 * 1024);i7,o11=_b0(op,o9,o10,read_bound=2048,bound=True);assert i7==[];assert o11[BE]is True;dr=_s('r29-dl-rot');dt=_ag(tp,dr,'r29_dl1.jsonl');d5=_bd(tp,'r29_dl2.jsonl');d4=[*_c6(dr,'t-dl-rot'),_ab('dl-rot-c1','t-dl-rot','dl_rot_off',dr,ti),_bl('pad' * 1024)];_ac(dt,*d4);_ac(d5,*d4);_ba(mp,'off');assert _bk(dt,dr,tp,deadline=0.0)==CM;_ba(mp,'on');_dj(d5,dr,tp);ls=_s('r29-lock-timeout');lt=_ag(tp,ls,'r29_lk.jsonl');_af(lt,ls,'t-lk-0');lp=_au(ls,lt);assert _av(lp,ls,tp)==AE;_ac(lt,_ab('lk-dis-1','t-lk-0','during_lock_contention',ls,t15));rs=to._state_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention');yield
 _ba(mp,'off');_a0(mp,to,DR,_failing_lock);assert _av(lp,ls,tp)==CM;assert to._disabled_marker_path(_cj(tp,ls,AH)).is_file();_a0(mp,to,DR,rs);_ba(mp,'on');l8=_a1(lp,ls,AH,tp,AE);assert l8==[];oe=[{'turn_seq':1,'batch_id':1,'objs':[_ap()],S2E:AC,'auto_injects_csid':True,'step_at':ti}];ro,_=_az([],{AW:AA,AB:AC,CG:t16,BI:False,A8:2,CR:AI},False,AI,refusal_steps=oe);assert ro is None;s14=_jd(_a2(AA,AC));rl=_jd({AJ:False,D5:False,EK:True,AK:AA})
 for c3 in(f'{s14}\n{rl}',f'{rl}\n{s14}'):
  assert _ay(c3)is None;assert _aq(c3,allow_empty_csid=True,tool_hint=BP)is None
 ps=_s('r29-partial-eof');pt=_bd(tp,'r29_peof.jsonl');_af(pt,ps,'t-pe-1');pl=pt.stat().st_size;pp='{"type":"event_msg","payload":{"type":"agent_message","text":"' + 'x' *(8 * 1024 * 1024 + 512)
 with pt.open('ab')as fh:
  fh.write(pp.encode(A5))
 ip,sp=_bn(pt,ps,tp,read_bound=4096);assert ip==[];assert sp[DX]is False;assert sp[CH]==pl
 with pt.open('ab')as fh:
  fh.write(b'"}}\n')
 _ac(pt,_ab('pe-c1','t-pe-1','after_oversized_eof',ps,t16));i6,s13=_b1(str(pt),ps,sp,home=tp,read_bound=4096,bound=True);assert s13[DX]is False;_bh(i6,'after_oversized_eof')
 for vf in('flag=--collect-only; pytest "$flag" tests/test_a.py','pytest $EXTRA_FLAGS tests/test_a.py','pytest --junitxml="$OUT" tests/test_a.py'):
  v_vf=_bb(vf,tp,AF,'ERROR collecting tests/test_a.py\n1 error in 0.1s\n','2','codex:r29:varflag');assert v_vf[CA]==B8,f'falsely emitted {vf}: {v_vf}'
def test_cursor_lock_contention_fails_safe_without_duplication(tmp_path,monkeypatch):
 tp=tmp_path;from contextlib import contextmanager;_c2(tp,monkeypatch);nd,ti,t6,t7=_b5(35,20,5);u12='34343434-1111-4222-8333-343434343434';rs=to._state_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention');yield
 fs=_s('r30-first-sidecar');ft=_ag(tp,fs,'r30_first-.jsonl');_af(ft,fs,'t-fs-1',_ab('fs-dis-1','t-fs-1','first_stop_disabled',fs,ti));fp=_au(fs,ft);assert not _cj(tp,fs,AH).exists();_ba(monkeypatch,'off');_a0(monkeypatch,to,DR,_failing_lock);assert _av(fp,fs,tp)==CM;assert not _cj(tp,fs,AH).exists();assert to._disabled_marker_path(_cj(tp,fs,AH)).is_file();_a0(monkeypatch,to,DR,rs);_ba(monkeypatch,'on');f0=_a1(fp,fs,AH,tp,AE);assert f0==[];u10=_s('r30-unprobed');u11=_ag(tp,u10,'r30_unprob.jsonl');_af(u11,u10,'t-up-1');up=_au(u10,u11);assert _av(up,u10,tp)==AE;_ac(u11,_ab('up-dis-1','t-up-1','unprobed_disabled',u10,t6));mp=_au(u10,str(u11)+ '.missing');_ba(monkeypatch,'off');assert _av(mp,u10,tp)==CM;_ac(u11,_ar('t-up-2'));_ba(monkeypatch,'on');u9=_a1(up,u10,AH,tp,AE);assert u9==[];us=_s('r30-unproven-id');u8,ut=_ae(tp,monkeypatch,us);_aa(ut,1,'check',*_at(2,{},'sy-ev',_ap(),ti),*_bu(4,_cs(),'id-unp',{AJ:True,AK:AA,AB:AC,BO:True},t6));ub=_ao(us,u8);_a8(us,'sy-ev');uc={**ub,BX:_al(AZ,{})};assert _ah(uc)=={A6:B7};p4=_s('r30-pretty-json');p5=_ag(tp,p4,'r30_pretty.jsonl');_af(p5,p4,'t-pr-1',_b4(p4,'t-pr-1',_fn(),_jd(_ad(u12,'agent-pretty-b'),indent=2),ti),_ab('pr-c1','t-pr-1','after_pretty_foreign',p4,t6));_d2(p5,p4,tp)
 assert _df(A2,_cs(),server_hint='foreign-mock-server')is None;i2=_s('r30-inturn-lineage');i1,it=_ae(tp,monkeypatch,i2);_aa(it,1,'work',*_at(2,{},'sy-it',_ap(),ti));ib=_ao(i2,i1);_a8(i2,'sy-it');bp={**ib,BX:_al(AG,_fn(u12,BG))};_cf(bp);br={**ib,BX:_al(AG,_fn(reason=BG))};_cf(br);gf={**ib,BX:_al(AG,_fn())};assert _ah(gf)=={A6:B7};p3=_s('r30-linear-perf');pb,pt=_am(tp,monkeypatch,p3);pr:list[dict]=[_bz(1,'long turn'),*_ai(2,_fn(),'m0',_ad(),ti)];ps=4
 for i in range(1000):
  pr.append(_aw(ps,AM,{},f's-{i}'));pr.append(_an(ps + 1,{AJ:True,FU:FV},t7));ps+=2
 _ac(pt,*pr);ts=_dq.monotonic();pi=_bi(_ao(p3,pb),require_slot_bound=True);ep=_dq.monotonic()- ts;assert len(pi.candidates)==1;assert pi.refusal_steps==();assert ep < 0.8
def test_activity_observer_origin_kind_and_bind_timestamp_sync(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);ha=_c4();nd,ti,t14,af=_b5(60,45,30);t15=_a3(nd,15);t16=_a3(nd,5);ub='45454545-1111-4222-8333-454545454545'
 for ok in(A1,FB):
  a2=f'{AI}-r31-ao-{ok}';_bm(tp,a2,uuid=ub,csid=f'agent-ao-{ok}',extra={CU:a2,B9:ok,CD:t15});a1,at=_am(tp,mp,a2);_aa(at,1,'work',*_at(2,{},'sy-old',_ap(),t14));_a8(a2,'sy-old',csid=f'agent-ao-{ok}');ab=_ao(a2,a1);a0,a3=_cy(ab);assert a3=='live' and a0[AW]==ub
 s12=_s('r31-same-rebind');sw=_b6(tp / 'ss_ws');s9,s13=_ae(tp,mp,s12,ti);_aa(s13,1,FG);sp=_cl(s12,s9);assert _be(sp,s12,tp)==AE;_aa(s13,2,'turn 2',*_at(3,{},'sy-ev1',_ap(),t14),*_aj(5,'between_evict_and_rebind','c-gap',af),*_bc(7,_cs(),'bs-re',_a2(),t15),*_aj(9,'after_same_rebind','c-post',t16));_a8(s12,'sy-ev1');_bt(sp,sw,s12,BD);s10=_bq(tp,s12);assert s10[CG]==t15;s11=_a1(sp,s12,'agy',tp);_bf(s11,'after_same_rebind');ae=_s('r31-marker-race');rc_tr=_ag(tp,ae,'r31_race.jsonl');_af(rc_tr,ae,'t-rc-1',_ab('rc-1','t-rc-1','race_enabled',ae,t14));ac=_cj(tp,ae,AH);ad=_au(ae,rc_tr);aa:list[str]=[]
 def _racing_sender(_u,_t,_b):
  rc_dis=_eh('rc-dis',_a7('race_disabled'),code=0,output=BK,thread_id=ae,timestamp=af,turn_id='t-rc-2');_ac(rc_tr,_ar('t-rc-2'),rc_dis);fp_new=to._probe_disabled_transcript_fingerprint(json.loads(ad),slot=ae,host=AH,home=tp);aa.append(to._write_disabled_sidecar(ac,fp_new));return 'ok'
 assert _av(ad,ae,tp,sender=_racing_sender)==CS;assert to._disabled_marker_path(ac).is_file();rp=_a1(ad,ae,AH,tp,AE);assert rp==[];ss=_s('r31-ser-blocks');st=_ag(tp,ss,'r31_ser.jsonl');s8=_jd([_b2(_ad(ub,'agent-ser-b'))]);_af(st,ss,'t-ser-1',_c0('fc-ser-1',AR,_fn()),_ck('fc-ser-1',s8,ts=t14),_ab('ser-c1','t-ser-1','after_serialized_blocks',ss,af));_d2(st,ss,tp);o7=_s('r31-open-turn-dis');ot=_ag(tp,o7,'r31_ot.jsonl');_af(ot,o7,'t-open-1');op=_au(o7,ot);assert _av(op,o7,tp)==AE;_ba(mp,'off');_ac(ot,_bl('still in t-open-1'));assert _av(op,o7,tp)==CM;_ba(mp,'on');_ac(ot,_ab('ot-late-1','t-open-1','late_from_open_disabled_turn',o7,t15));o6=_a1(op,o7,AH,tp,AE);assert o6==[];ls=_s('r31-rej-reasons');l5,_=_ae(tp,mp,ls,extra=_dt(AA,AC,ha,t14));lb=_ao(ls,l5)
 for bm in(_fn(AA),_fn(AA,'new_session'),_fn(reason='dispatch'),_fn(reason='dialectic_reviewer')):
  bc={**lb,BX:_al(AG,bm)};assert _ah(bc)[A6]==DM
 f4=_s('r31-fail-perf');fb,ft=_am(tp,mp,f4);fr:list[dict]=[_bz(1,'go'),*_ai(2,_fn(),'m0',_ad(),t14)];fs=4
 for i in range(1800):
  fr.append(_aw(fs,AM,{},f'f-{i}'));fr.append(_an(fs + 1,{AJ:False,FJ:'invalid argument'},af));fs+=2
 _ac(ft,*fr);t_f0=_dq.monotonic();fi=_bi(_ao(f4,fb),require_slot_bound=True);ef=_dq.monotonic()- t_f0;assert len(fi.candidates)==1;assert fi.refusal_steps==();assert ef < 0.8
def test_nested_identity_unwrapping_and_group_writable_transcript_inconclusive(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from contextlib import contextmanager;_c2(tp,mp);nd,ti,t10,t11,t12=_b5(60,45,30,15);u13='56565656-1111-4222-8333-565656565656';uu='78787878-1111-4222-8333-787878787878';cb='agent-r32-b';ni={AK:u13,AB:cb,BV:True}
 for fe in({GY:True,AO:[_b2(ni)]},{'is_error':True,EB:ni},{AJ:False,BW:ni},{'Err':_ct(ni)}):
  re=_jd(fe);assert _ay(re)is None;assert _aq(re)is None;assert to._extract_codex_tool_response_text(fe)=='';assert to._extract_codex_tool_response_text(re)==''
 fs=_s('r32-failed-env');fw=_b6(tp / 'fe_ws');f2,ft=_am(tp,mp,fs);_aa(ft,1,FZ,*_ai(2,_fn(),'m-err',{GY:True,AO:[_b2(ni)]},t10));fb=_ao(fs,f2);assert _cy(fb)==({},B8);_bt(fb,fw,fs,B2);i4=_s('r32-id-evict-agy');ie,i5=_ae(tp,mp,i4,ti);_aa(i5,1,'turn',*_bu(2,_cs(),'id-rej',_ap(),t11),*_aj(4,'while_id_evicted','p-ev',t11),*_bc(6,_cs(),'bs-same-sec',_a2(),t11),*_aj(8,'after_same_sec_rebind','p-after',t11));i3=_c(ie,i4,tp,'after_same_sec_rebind');c0=_s('r32-id-evict-codex');c1=_ag(tp,c0,'r32_id-evi.jsonl',ti);cc=_ab('ce-1','t-ce-1','codex_while_evicted',c0,t11);_af(c1,c0,'t-ce-1',_c0('fc-id-rej',CP,_cs()),_ck('fc-id-rej',_ap(),ts=t11),cc,_c0('fc-bs-ok',A2,_cs()),_ck('fc-bs-ok',_a2(),ts=t11),_ab('ce-2','t-ce-1','codex_after_rebind',c0,t11));ce=_bs(c1,c0,tp,'codex_after_rebind');ts=_s('r32-turn1-evict');t9,tt=_am(tp,mp,ts);_aa(tt,1,FG,*_ai(2,_fn(),'m-t1',_ad(),t10),*_at(4,{},'sy-t1-ev',_ap(),t11));tb=_ao(ts,t9);tu={**tb,BX:_al(AG,_fn(uu,BG))};_cf(tu);tv={**tb,BX:_al(AG,_fn(AA,BG))};assert _ah(tv)=={A6:B7};rs=_s('r32-sidecar-rollback');rt=_ag(tp,rs,'r32_rb.jsonl');_af(rt,rs,'t-rb-dis',_ab('rb-dis','t-rb-dis','rb_disabled',rs,t10));rp=_au(rs,rt);r8=to._state_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated lock timeout');yield
 _ba(mp,'off');_a0(mp,to,DR,_failing_lock);assert _av(rp,rs,tp)==CM;_a0(mp,to,DR,r8);_ba(mp,'on');_ac(rt,_ar('t-rb-en'),_ab('rb-en','t-rb-en','rb_enabled_after_optout',rs,t11));assert _av(rp,rs,tp,sender=lambda _u,_t,_b:C0)==BC;r6=_a1(rp,rs,AH,tp);_bf(r6,'rb_enabled_after_optout');_ac(rt,_ar('t-rb-dis-2'),_ab('rb-dis-2','t-rb-dis-2','rb_disabled_2',rs,t12));_ba(mp,'off');_a0(mp,to,DR,_failing_lock);assert _av(rp,rs,tp)==CM;_a0(mp,to,DR,r8);_ba(mp,'on');r7=_a1(rp,rs,AH,tp,AE);assert r7==[];ps=_s('r32-parallel-batch');pb,pt=_ae(tp,mp,ps,t10,uuid=u13,csid=cb);_aa(pt,1,'switch and test',_bx(2,_al(AG,_fn(AA,BG),'sw-b'),_al(AM,{},'sy-a')),_an(3,_ad(u13,cb),t10),_an(4,_ap(),t10),*_aj(5,'b_after_parallel_switch','pb-t',t11));pp=_c(pb,ps,tp,'b_after_parallel_switch',agent_uuid=u13,client_session_id=cb);m_db=to.extract_command_metadata('uv run --group db --group test pytest tests/test_pkg_groups.py',cwd=AF,require_cwd_for_scope=True);mw=to.extract_command_metadata('uv run --group web --group test pytest tests/test_pkg_groups.py',cwd=AF,require_cwd_for_scope=True);assert m_db[EG]and mw[EG];assert set(m_db[EG]).isdisjoint(set(mw[EG]));vf=_bb(m_db,tp,output='FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n',exit_code='1',slot=S2F,now=1000.0);_a9(vf,DJ)
 v14=_bb(mw,tp,output='1 passed in 0.2s\n',slot=S2F,now=1015.0);_a9(v14,BA);assert v14[BH]is None;vp=_bb(m_db,tp,output='1 passed in 0.2s\n',slot=S2F,now=1025.0);_a9(vp,BA);assert vp[BH]==25.0;us=_s('r32-unsafe-mode');uw=_b6(tp / 'um_ws');ub,ut=_am(tp,mp,us);_aa(ut,1,'hi',*_ai(2,_fn(),'m-um',_ad(u13,cb),t10));ut.chmod(438)
 try:
  up=_ao(us,ub);assert _cy(up)==({},'truncated');assert _bv(up,uw,us)==BT
 finally:
  ut.chmod(384)
def test_codex_rejected_rebind_preserves_target_or_foreign_taint_accurately(tmp_path,monkeypatch):
 mp=monkeypatch;_c2(tmp_path,mp);nd,ti,t4,t5,t6,t7=_b5(60,45,30,15,5);u10='67676767-1111-4222-8333-676767676767';cb='agent-r33-b';cs=_s('r33-codex-gap-rej');ct=_ag(tmp_path,cs,'r33_cgap.jsonl',ti);ce=_ab('cg-ev-1','t-cg-1','codex_gap_while_evicted',cs,t5);_af(ct,cs,'t-cg-1',_c0('fc-gap-sy',AV,'{}'),_ck('fc-gap-sy',_ap(),ts=t4),ce,_bl('x' * 16384),_c0('fc-gap-bs',A2,_cs()),_ck('fc-gap-bs',_a2(),ts=t6),_ab('cg-ok-1','t-cg-1','codex_gap_after_rebind',cs,t7));ic,_=_bn(ct,cs,tmp_path,read_bound=4096);_bh(ic,'codex_gap_after_rebind');a0=_s('r33-agy-gap-rej');ab,at=_ae(tmp_path,mp,a0,ti);_aa(at,1,'large turn',*_at(2,{},'sy-ag-gap',_ap(),t4),*_aj(4,'agy_gap_while_evicted','c-ag-ev',t5),_cc(6,'y' * 16384),*_bc(7,_cs(),'bs-ag-gap',_a2(),t6),*_aj(9,'agy_gap_after_rebind','c-ag-ok',t7));ia,_=_bg(ab,a0,read_bound=4096);_bh(ia,'agy_gap_after_rebind');ms=_s('r33-mixed-blocks');mt=_ag(tmp_path,ms,'r33_mixed.jsonl');mc=_ab('mx-1','t-mx-1','after_mixed_rebind',ms,t6);mm={AO:[{AX:EA,EA:_jd(_a2())},{AX:EA,EA:_jd({AJ:False,D5:False,EK:True,AK:AA})}]};_af(mt,ms,'t-mx-1',_c0('fc-for',AR,_fn()),_ck('fc-for',_ad(u10,cb),ts=t4),_c0('fc-mixed',A2,_cs()),_ck('fc-mixed',mm,ts=t5),mc);_d2(mt,ms,tmp_path);gs=_s('r33-gov-hold');gb,gt=_ae(tmp_path,mp,gs,ti)
 _aa(gt,1,'turn',_aw(2,AM,{},'sy-hold'));gp=_cl(gs,gb);ig,sg=_b0(gp,gs,bound=True);assert ig==[];_ac(gt,_an(3,_ap(),t4),*_aj(4,'after_interrupted_gov','c-after-hold',t5));_a8(gs,'sy-hold');i0,s1=_b0(gp,gs,sg,bound=True);assert i0==[];assert s1[BE]is True;t2=_s('r33-trunc-evict');t1,t3=_ae(tmp_path,mp,t2,ti);_a0(mp,she,B0,4096);_aa(t3,1,'huge turn',_cc(2,'z' * 8192),*_at(3,{},'sy-tr-ev',_ap(),t5));te=_ao(t2,t1);_a8(t2,'sy-tr-ev')
 for tm in(_fn(AA,BG),_fn()):
  t8={**te,BX:_al(AG,tm)};assert _ah(t8)[A6]==DM
 _a0(mp,she,B0,2 * 1024 * 1024);us=_s('r33-undated-ref');ub,ut=_ae(tmp_path,mp,us,uuid=u10,csid=cb,extra={B9:A1,CD:t6});_aa(ut,1,'work',*_at(2,{},'sy-undated',_ap()));u9=_ao(us,ub);_a8(us,'sy-undated',csid=cb);assert _cy(u9)==(_bq(tmp_path,us),'live');fs=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+ 999,0,0,0,0));assert she._is_group_writable_to_others(fs)is True;assert _c7(CQ,{})==(True,'',False);assert _c7(BS,_ut(CF))==(True,'',False);assert _c7(AV,{})==(True,'',True);ts=_s('r33-sidecar-trim');tt=_ag(tmp_path,ts,'r33_trim.jsonl');_af(tt,ts,'t-tr-1');tp=_au(ts,tt);tc=_cj(tmp_path,ts,AH);_ba(mp,'off')
 for _ in range(5):
  assert _av(tp,ts,tmp_path)==CM
 assert not to._disabled_marker_path(tc).exists()
def test_concurrent_stop_lock_serialization_and_cursor_persistence(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;import shutil;from contextlib import contextmanager;_c2(tp,mp);ha=_c4();nd,ti,t8,t9=_b5(60,45,30);t10=_a3(nd,15);ub='89898989-1111-4222-8333-898989898989';cb='agent-r34-b';ss=_s('r34-sidecar-lock-err');st=_ag(tp,ss,'r34_scerr.jsonl');_af(st,ss,'t-sc-1',_ab('sc-dis-1','t-sc-1','sc_disabled_never_upload',ss,t8));sp=_au(ss,st);r6=to._state_lock;rs=to._disabled_sidecar_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated lock timeout');yield
 _ba(mp,'off');_a0(mp,to,DR,_failing_lock);assert _av(sp,ss,tp)==CM;_a0(mp,to,DR,r6);_ba(mp,'on');_a0(mp,to,'_disabled_sidecar_lock',_failing_lock);s7=_a1(sp,ss,AH,tp,'ledger_error');assert s7==[];_a0(mp,to,'_disabled_sidecar_lock',rs);assert _av(sp,ss,tp,posts=s7)==AE;assert s7==[];a3=_s('r34-agy-rot-ws');a2,a5=_ae(tp,mp,a3,ti);_aa(a5,1,'disabled run',*_aj(2,'agy_rot_disabled','ar-c1',t8));_ba(mp,'off');assert _be(_cm(a3,a2,'/workspace-old'),a3,tp)==CM;a4=a5.parent / 'transcript.jsonl.rot';shutil.copyfile(a5,a4);os.replace(a4,a5);_ba(mp,'on');ap=_a1(_cm(a3,a2,'/workspace-new'),a3,'agy',tp,AE);assert ap==[];a1=_s('r34-rej-a-to-rej-b');aw=_b6(tp / 'ab_ws');a0,at=_ae(tp,mp,a1,extra=_dt(AA,AC,ha,ti));_aa(at,1,'recover then evict',*_ai(2,_fn(AA,BG),'m-succ-b',_ad(ub,cb),t8),*_at(4,{},'sy-ev-b',_ap(),t9));ab=_ao(a1,a0);_a8(a1,'sy-ev-b',csid=cb);_bt(ab,aw,a1,BD);ac=_bq(tp,a1);assert ac[AW]==ub;assert ac[BI]is True;assert ac[DB]==BL;assert ac[E2]==f'{ub}:{cb}';t14=_s('r34-trunc-prior-rej');t12,t15=_ae(tp,mp,t14,extra=_dt(AA,AC,ha,ti));_a0(mp,she,B0,4096);_aa(t15,1,'huge turn on rejected cache',_cc(2,'q' * 8192));t11=_ao(t14,t12)
 for tr in(_fn(AA,BG),_fn()):
  t13={**t11,BX:_al(AG,tr)};assert _ah(t13)[A6]==DM
 _a0(mp,she,B0,2 * 1024 * 1024)
 for ce in({EB:_ad(ub,cb),AO:[{AX:EA,EA:_jd({AJ:False,FQ:True,AK:ub})}]},_dn({AJ:False,FQ:True,AK:ub},_ad(ub,cb))):
  rc=_jd(ce);assert _ay(rc)is None;assert _aq(rc)is None;assert to._extract_codex_tool_response_text(ce)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES);assert _c7('mcp__unitares-governance__record_result',{})==(True,'',False);assert _c7('mcp__unitares-governance__list_tools',{})==(True,'',True);assert _c7(AV,{CC:'a1'})==(True,'',False)
 for ic in('pytest tests/test_demo.py -q # expected failure','pytest tests/test_demo.py -q # expecting failure'):
  vi=_bb(ic,tp,AF,'FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n','1','codex:r34:induced');assert vi[CA]==B8 and vi[ES]=='induced'
def test_aba_rebind_cycle_and_bidirectional_turn_isolation(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);nd,ti,t1,t2,t3=_b5(60,45,30,15);cb='agent-r35-b';a0=_s('r35-aba-rot');ab,at=_ae(tp,mp,a0,t1);_aa(at,1,'rotate',*_bu(2,{CE:True},'id-b',{AJ:True,BO:True,AK:AA,AB:cb},t1),*_aj(4,'under_b','c-b',t1),*_bu(6,{CE:True},'id-a',{AJ:True,BO:True,AK:AA,AB:AC},t1),*_aj(8,'back_on_a','c-a',t1));ap=_c(ab,a0,tp,'back_on_a');b1=_s('r35-bare-id-trunc');bt,b2=_ae(tp,mp,b1,ti);_a0(mp,she,B0,4096);_aa(b2,1,'huge',_cc(2,'w' * 8192),*_at(3,{},'sy-ev',_ap(),t1));bb=_ao(b1,bt)
 for bc in({**bb,BX:_al(B6,{})},{**bb,BX:_al(AQ,_ut(BN))}):
  assert _ah(bc)[A6]==DM
 _a0(mp,she,B0,2 * 1024 * 1024);ss=_s('r35-stepless-gov');s6,st=_ae(tp,mp,ss,ti);_ac(st,{AX:C8,D2:GT},_by(_al(AM,{},'sy-sl'),_al(BM,_cb('echo hi'),'rc-sl')),{AX:FD,BB:EY,EV:t1,AO:_jd(_ap())});s0=_ao(ss,s6);assert _cy(s0)[1]=='live';hs=_s('r35-hb-ref-cutoff');hb,ht=_ae(tp,mp,hs,extra={B9:A1,CD:t2});_aa(ht,1,'open blocked turn',*_at(2,{},'sy-old-hb',_ap(),t1),*_aj(4,'hb_after_auto_onboard','c-hb-ok',t3));hp=_c(hb,hs,tp,'hb_after_auto_onboard');cs=_jd(_dn(_ad(AA,'agent-one'),_ad(AA,'agent-two')));assert _ay(cs)is None;assert _aq(cs)is None;ve=_bb(['env','bash','-c','pytest tests/test_one.py # expected failure'],tp,AF,'FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n','1','codex:r35:envargv');assert ve[CA]==B8 and ve[ES]=='induced';p3=_s('r35-pending-bare-live');pl,p4=_ae(tp,mp,p3,ti);_aa(p4,1,'parallel bare identity',_bx(2,_al(B6,{},'id-bare'),_al(AM,{},'sy-sib')));ps=_di(p3,pl,{},'sy-sib');p5=_ah(ps);assert p5[A6]==B7;assert p5[CL][AB]==AC
 for zc in('path=/tmp/evil pytest tests/test_a.py','path=/tmp/evil; pytest tests/test_a.py','export path=/tmp/evil && pytest tests/test_a.py','env path=/tmp/evil pytest tests/test_a.py'):
  v_zp=_bb(zc,tp,AF,slot='codex:r35:zpath');assert v_zp[CA]==B8,f'falsely trusted {zc}: {v_zp}'
 vm=_bb('pytest -s --cov-fail-under=90 tests/test_meta.py',tp,AF,'1 failed in 0.02s\n5 passed in 0.40s\n','1','codex:r35:multinz');assert vm[CA]==B8 and vm[ES]==FA
def test_conflicting_mcp_identity_fields_and_idle_live_cache_eviction(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;import time;fu=EC;ti=D0;t1=DZ;c7=_dn(_ad(),_ad());cm=_dn(_ad(),_ad(fu,G6));assert _aq(to._extract_codex_tool_response_text(c7),tool_hint=A3)is not None;assert _aq(to._extract_codex_tool_response_text(cm),tool_hint=A3)is None;assert _aq(to._extract_codex_tool_response_text(_jd(cm)),tool_hint=A3)is None;il={AW:AA,AB:AC,BI:False,CR:AI,CG:ti};i8=_s('r36-idle-evict');ie,i9=_am(tp,mp,i8);_aa(i9,1,'resume after idle',*_bc(2,_cs(),'b-same',_a2(),ti),*_at(4,{},'sy-ev',_ap(),t1));_a8(i8,'sy-ev');ii=_bi(_ao(i8,ie));ir,_=_az(ii.candidates,{**il,CR:i8},True,i8,refusal_steps=ii.refusal_steps);assert ir is not None;assert ir[BI]is True;assert ir[DB]==BL;ei=[{**r,S2E:AC}for r in ii.refusal_steps];i10,_=_az([],{**il,CR:i8},True,i8,refusal_steps=ei);assert i10 is not None;assert i10[BI]is True;assert i10[DB]==BL;fr={AW:fu,AB:'agent-fk-rej','_is_new':True,F2:True,S2O:True};_,ft,fs,fc=_cd(fr,A3,f'{AA}:{AC}|evicted',AA,AC,True);assert ft is True and fc is False;assert fs.endswith(GA);ul={AW:AA,AB:AC,'_is_new':False,F2:False,S1E:False,EJ:False,EQ:False};_,p12,p11,pl=_cd(ul,BN,fs,AA,AC,ft,legacy_identity_resume=True);assert p12 is True and pl is False and p11.endswith(GA);r13='codex-r36-rot-inc';rh=tp / 'r36_rot_home';rs=rh / GF / FT
 rs.mkdir(parents=True);rt=rs / 'rot1.jsonl';r14=rs / 'rot2.jsonl'
 for r_tr,msg in((rt,'old disabled'),(r14,'rewritten disabled')):
  _af(r_tr,r13,'t-dis',_c0('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {msg}','workdir':AF}),_ck('c-dis','Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
 ip={A8:SV,FI:os.stat(rt).st_ino,FH:os.stat(rt).st_dev,CH:0,DY:os.stat(rt).st_size,'disabled_scan_incomplete':True,'disabled_file_size':os.stat(rt).st_size,'disabled_tail_sha256':'deadbeef' * 4};rr=_b1(str(r14),r13,ip,home=rh);assert rr is not None;ri,rn=rr;assert ri==[];assert rn[DY]==os.stat(r14).st_size;a3=_s('r36-agy-rot-inc');ar,a5=_am(tp,mp,a3);_aa(a5,1,'disabled run',*_aj(2,'ag_dis','c1',ti));oa=os.stat(a5).st_ino;a4=a5.parent / 'transcript.jsonl.new';_aa(a4,1,'compacted disabled run',*_aj(2,'ag_dis','c1',ti));os.replace(a4,a5);assert os.stat(a5).st_ino!=oa;a2=_b0(_ao(a3,ar),a3,{A8:SV,FI:oa,FH:os.stat(a5).st_dev,CH:0,DY:200,'disabled_scan_incomplete':True,'disabled_file_size':200,'disabled_tail_sha256':'cafebabe' * 4});assert a2 is not None;a0,a1=a2;assert a0==[];assert a1[DY]==os.stat(a5).st_size;bf=_jd({GY:True,'padding':'x' * 620000,AO:[_b2(_ad())]});assert _ay(bf)is None;assert _aq(bf)is None;s15=_jd({AJ:True,D5:True,EI:{AK:AA,AB:S2Y}});ps=_ay(s15,fallback_csid=AC,allow_bound_identity=True);assert ps is not None;assert ps[AB]==S2Y;assert ps[EQ]is True;assert ps[EJ]is True;assert ps['_bound_ok']is False;assert _ay(_jd({AJ:True,D5:True,EI:{AK:AA,AB:123}}),fallback_csid=AC,allow_bound_identity=True)is None
 assert _ay(_jd({AJ:True,D5:True,AB:AC,EI:{AK:AA,AB:S2Y}}),fallback_csid=AC,allow_bound_identity=True)is None;b6='\n' * 16000 + S2A;t0=time.perf_counter();vf=_bb(_a7('perf'),tp,AF,b6,slot='codex:r36:perf');es=time.perf_counter()- t0;assert vf[CA]==BA and vf['passed']==1;assert es < 0.15,f'expected linear-time summary scan, took {es:.3f}s';assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc';assert to._parse_token_from_env_text("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=='abc#123';assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="unterminated\n')=='';assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" garbage\n')=='';sh=_b6(tp / 'sym_user_home');dc=tp / 'dotfiles_codex';(dc / FT).mkdir(parents=True);os.chmod(dc,448);os.chmod(dc / FT,448);(sh / GF).symlink_to(dc);st=sh / GF / FT / 'sym_sess.jsonl';_ac(st,_b7('sym-slot',AF));os.chmod(st,384);sf=to._open_trusted_codex_jsonl_fd(str(st),home=sh);assert sf is not None;os.close(sf)
def test_codex_home_session_mismatch_and_rejected_bind_handling(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);ub=EC;uc='33333333-3333-4333-8333-333333333333';ti=EF;t2=D0;t3=DZ;ha=_c4();c0='codex-r37-csid-conflict';ch=tp / 'r37_c1_home';cs=ch / GF / FT;cs.mkdir(parents=True);ct=cs / 'c1.jsonl';_af(ct,c0,'t1',_c0('2',CP,{CE:True}),_ck('2',{AJ:True,AK:AA,AB:'b',BO:True},ts=t2),_c0('4',A2,_cs('a')),_ck('4',{D5:True,AJ:True,AK:AA,AB:'a',EI:{AK:AA,AB:'b'}},ts=t2),_b3(_ds(c0,'t1',{AX:DW,'id':'test-c1',BB:BQ,BR:'pytest tests/test_api.py',FM:0,E1:BK}),ts=t3));os.chmod(ct,384);cr=_d7(ct,c0,ch,target_agent_uuid=AA,target_client_session_id='a');assert cr is not None;ci,c1=cr;assert ci==[];assert c1[BE]is True;te='{"isError": true, "structuredContent": ' + _jd(_ad())+ ', "content": [{"type": "text", "text": "truncated mid-string...';assert _ay(te)is None;assert _aq(te)is None;ss=_s('r37-spill-auth');s7,st=_am(tp,mp,ss);sd=s7 / DN / FE / '3';sd.mkdir(parents=True);sf=sd / D3;_bo(sf,{GY:True,EB:_ad()});se=_an(3,f"The tool's output was truncated. You can find the full output in a file at file://{sf}.\n\n" + _jd(_ad()));assert she._extract_onboard_response_from_generic(se,str(st))is None;assert to._extract_valid_agy_binding_response(se,str(st))is None
 for mode in(HA,'stepless_shifted'):
  ds=f'{AI}-r37-dis-{mode}';_d3(tp,ds,ti);db,dt=_am(tp,mp,ds)
  if mode==HA:
   _aa(dt,1,'disabled',*_aj(2,'d3','c1',t2))
  else:
   _ac(dt,{AX:C8,D2:'short'},_by(_al(BM,_cb(_a7('d3')),'c1')),_b8(_d6(t2)))
  dp=_bp(ds,db);_ba(mp,'off');assert _be(dp,ds,tp)==CM;dn=dt.parent / 'transcript.jsonl.rewritten'
  if mode==HA:
   _aa(dn,10,'disabled',*_aj(11,'d3','c1',t2))
  else:
   _ac(dn,{AX:C8,D2:'much longer shifted prefix padding'},_by(_al(BM,_cb(_a7('d3')),'c1')),_an(None,_d6(t2)))
  os.replace(dn,dt);_ba(mp,'on');d0=_a1(dp,ds,'agy',tp,AE);assert d0==[]
  if mode==HA:
   _aa(dt,13,'enabled turn',*_aj(14,'d3_after','c2',t3));assert _be(dp,ds,tp,posts=d0)==CS;assert len(d0)==1 and d0[0][AY][BJ]==_tf('d3_after')
 ps=_s('r37-pending-rec');pb,pt=_ae(tp,mp,ps,extra=_dt(AA,AC,ha,ti));pa=_fn(AA,BG);_aa(pt,1,'recover now',_aw(2,AG,pa,'rec-1'));pc=_cu(ps,pb,pa,'rec-1');_cn(pc);p6=_cu(ps,pb,_fn(uc,BG),'rec-1');pw=_ah(p6);assert pw[A6]==DM;assert 'does not match the evicted slot owner' in pw['reason'];_bt(_ao(ps,pb),tp,ps,BT);mp.setattr('binding_activity.is_idle',lambda *_a,**_kw:True);i4=_s('r37-idle-unscoped');i2,i5=_ae(tp,mp,i4,ti);_aa(i5,1,'unscoped sync on idle',*_at(2,{},'sy-unscoped',{FQ:True,'error_code':'IDENTITY_REQUIRED'},t2));iw=_b6(tp / 'idle6_ws');_bt(_ao(i4,i2),iw,i4,B2);i3=_bq(tp,i4);assert i3.get(BI)is not True;i1=_s('r37-idle-explicit-evict');ib,it=_ae(tp,mp,i1,ti);_aa(it,1,'explicit csid on idle',*_at(2,_cs(),'sy-exp',_ap(),t2));bp=_cu(i1,ib,_fn(uc,BG),'m-bad-p');_cf(bp);gp=_cu(i1,ib,_fn(AA,BG),'m-good-p');_cn(gp);assert ub!=uc
 for ar in(['env','bash','-c','OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'],['env','OUT=tests/test_x.py','bash','-c','pytest tests/test_a.py 2>$OUT']):
  v_ar=_bb(ar,tp,AF,slot='codex:r37:argv-redir');assert v_ar[CA]==B8,f'falsely emitted {ar}: {v_ar}'
def test_idless_agy_tool_call_matching_and_rejected_onboard_isolation(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);u5=EC;cb='agent-r38-b';ti=EF;t2=D0;t3=DZ;t4='2026-12-25T12:00:02+00:00';ha=_c4();il=_s('r38-idless-handoff');ib,it=_ae(tp,mp,il,ti);_aa(it,1,'handoff',_bx(2,_al(AG,_fn(AA,BG)),_al(AM,{})));i4=_di(il,ib,{});i5=_ah(i4);assert i5=={A6:B7};assert CL not in i5;i2=_s('r38-idless-rec');i1,i3=_ae(tp,mp,i2,extra=_dt(AA,AC,ha,ti));_aa(i3,1,'idless recover',_aw(2,AG,_fn(AA,BG)));ir=_cu(i2,i1,_fn(AA,BG));_cn(ir);us=_s('r38-file-uri');ub,ut=_am(tp,mp,us);ue=_an(3,{AJ:True,AK:u5,AB:cb,BV:True,'workspace':'file:///workspace/project'},t2);pu=she._extract_onboard_response_from_generic(ue,str(ut));p6=to._extract_valid_agy_binding_response(ue,str(ut));assert pu is not None and pu[AW]==u5;assert p6 is not None and p6[AW]==u5;s15=_s('r38-spilled-refusal');sr,s17=_ae(tp,mp,s15,ti);s10=sr / DN / FE / '3';s10.mkdir(parents=True);s12=s10 / D3;_bo(s12,_ap());_aa(s17,1,'spilled refusal',*_at(2,{},'sy-sp',f"The tool's output was truncated. You can find the full output in a file at file://{s12}.",t2),*_aj(4,'sp_ref','c-sp',t3));_a8(s15,'sy-sp');s14=_cl(s15,sr);s9=_b0(s14,s15,bound=True);assert s9 is not None;s13,s16=s9;assert s13==[];assert s16[BE]is True;assert s16['seen_bound_uuid'].endswith(GA);s18=_b6(tp / 'sp_ref_ws')
 _bt(s14,s18,s15,BD);s11=_bq(tp,s15);assert s11[BI]is True and s11[DB]==BL;s19={AJ:True,AK:AA,AB:AC,BO:True,C5:CJ};wo={AJ:True,AK:AA,AB:AC,BO:True,C5:{FO:'weak',DO:False,'proof_origin':'server_inferred'}}
 for fo,s8 in((s19,wo),(wo,s19)):
  mt=f'{_jd(fo)}\n{_jd(s8)}';ms=_ay(mt);m_to=_aq(mt,tool_hint=BN);assert ms is not None and ms[EJ]is True and(ms[S1E]is False);assert m_to is not None and m_to[EJ]is True and(m_to[S1E]is False);_,at,a0,ac=_cd(m_to,BN,f'{AA}:{AC}|evicted',AA,AC,True,legacy_identity_resume=True);assert at is True and ac is False and a0.endswith(GA)
 c0='codex-r38-evict-under-foreign';ch=tp / 'r38_c5_home';cs=ch / GF / FT;cs.mkdir(parents=True);ct=cs / 'c5.jsonl';_af(ct,c0,'t-c5',_c0('m-b',AR,_fn()),_ck('m-b',_ad(u5,cb),ts=t2),_c0('rej-a',AV,_cs()),_ck('rej-a',_ap(),ts=t3),_c0('echo-a',CP,{CE:True}),_ck('echo-a',{AJ:True,AK:AA,AB:AC,BO:True},ts=t3),_b3(_ds(c0,'t-c5',{AX:DW,'id':'cmd-c5',BB:BQ,BR:'pytest tests/test_c5.py',FM:0,E1:BK}),ts=t4));os.chmod(ct,384);cr=_bn(ct,c0,ch);assert cr is not None;ci,c1=cr;assert ci==[];assert c1[BE]is True and c1['seen_bound_uuid'].endswith(GA);fs=_s('r38-fb-cutoff');fb,ft=_am(tp,mp,fs);_aa(ft,1,'old bind and refusal before T3',*_bc(2,_cs(),'b-t1',_a2(),t2),*_at(4,{},'s-t2',_ap(),t3));fi=_bi(_ao(fs,fb));tc={AW:AA,AB:AC,BI:False,CR:fs,CG:t4};assert _az(fi.candidates,tc,False,fs,refusal_steps=fi.refusal_steps)[0]is None;rs=_s('r38-repeat-after-enable');rb,rt=_ae(tp,mp,rs,ti);so=AP;_aa(rt,1,'disabled run',_ak(2,_a7('rep'),'c-dis'),{A4:3,AX:FD,BB:EY,'created_at':t2,EV:t2,AO:so});rp=_bp(rs,rb);_ba(mp,'off');assert _be(rp,rs,tp)==CM;_aa(rt,4,'enabled repeat',_ak(5,_a7('rep'),'c-en'),{A4:6,AX:FD,BB:EY,'created_at':t3,EV:t3,AO:so});_ba(mp,'on');r7=_a1(rp,rs,'agy',tp);assert len(r7)==1 and r7[0][AY][BJ]==_tf('rep')
def test_csid_mismatch_rejection_and_cache_owner_verification(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);u14=EC;c1='agent-r39-b';cc='agent-r39-c';ti=EF;t8=D0;t9=DZ;t10='2026-12-25T12:00:02+00:00';ha=_c4();cs=_s('r39-cross-host-id');mr=_da(cs,AA,AC,'pid:999999:other-host',ti);cb,_=_ae(tp,mp,cs,extra=mr);c0=_ao(cs,cb)
 for it in(_al(B6,{}),_al(B6,_fn()),_al(AQ,_ut(BN)),_al(AQ,_ut(BN,_fn()))):
  cp={**c0,BX:it};assert _ah(cp)[A6]==DM
 fi=_ay(_jd({AJ:True,AK:u14,AB:c1,CY:DA}));assert fi is not None;fi[C2]=t8;assert _az([(fi,{CO:BN})],mr,True,cs)[0]is None;i2=_s('r39-inplace-rewrite');ib,i3=_ae(tp,mp,i2,ti);_aa(i3,1,'short',*_aj(2,'ip_dis','c1',t8));oi=os.stat(i3).st_ino;ip=_bp(i2,ib);_ba(mp,'off');assert _be(ip,i2,tp)==CM;rl=[_jd(_bz(1,'p' * 1024)),_jd(_ak(2,_a7('ip_dis'),'c1')),_jd(_a5(3,t8))]
 with open(i3,'w',encoding=A5)as fh:
  fh.write('\n'.join(rl)+ '\n')
 assert os.stat(i3).st_ino==oi;_ba(mp,'on');i0=_a1(ip,i2,'agy',tp,AE);assert i0==[];ub=_aq(_jd({AJ:True,AK:AA,AB:AC}),fallback_csid=AC,tool_hint=BP);assert ub is not None and ub['_bound_ok']is False;_,ut,u11,uc=_cd(ub,BP,f'{AA}:{AC}|evicted',AA,AC,True);assert ut is True and uc is False and u11.endswith(GA);qr=_jd(_ap());s5=_s('r39-ssm-quote');s3,s7=_ae(tp,mp,s5,ti);s4=_jd({AO:[{AX:EA,EA:_jd({AJ:True,'results':[{CN:'past note',AO:qr,EA:qr}],BW:{AY:qr}})}]});_aa(s7,1,'search memory',*_ce(2,'mcp_unitares-governance_search_shared_memory',{'query':'stale'},'ssm-1',s4,t8),*_aj(4,'after_ssm','c-ssm',t9));sp=_cl(s5,s3);sw=_b6(tp / 'ssm_ws');_bt(sp,sw,s5,B2);s6=_b0(sp,s5,bound=True);assert s6 is not None and len(s6[0])==1 and(s6[1][BE]is False);rs=_s('r39-rot-replay');rb,rt=_am(tp,mp,rs);_aa(rt,1,'rotate, reject, recover',*_bc(2,_cs(c1),'r1',_a2(AA,c1),t8),*_at(4,{},'sy-r',qr,t9));_a8(rs,'sy-r',csid=c1);r1=_bi(_ao(rs,rb));nt={AW:AA,AB:cc,BI:False,CR:rs,CG:t10,'eviction_seq':1};assert _az(r1.candidates,nt,False,rs,refusal_steps=r1.refusal_steps)[0]is None;_ac(rt,*_bc(6,_cs(cc),'r3',_a2(AA,cc),t9));ri=_bi(_ao(rs,rb));fc,_=_az(ri.candidates,{AW:AA,AB:AC,BI:False,CR:rs,CG:ti},False,rs,refusal_steps=ri.refusal_steps)
 assert fc is not None and fc[AB]==cc and(fc['eviction_seq']==1);rc,rm=_az(ri.candidates,fc,False,rs,refusal_steps=ri.refusal_steps);assert rc is None and rm is True;u12=_s('r39-unreadable-spill');u6,u13=_am(tp,mp,u12);ms=u6 / DN / FE / '3' / D3;uf=_cu(u12,u6,_fn(),'m-sp-1');_cn(uf);_aa(u13,1,'mint with missing spill',*_ai(2,_fn(),'m-sp-1',f"The tool's output was truncated. You can find the full output in a file at file://{ms}.",t8));ui=_bi(_ao(u12,u6));assert ui.corrupt_or_gapped is True and ui.failed_attempts==[];us=_cu(u12,u6,_fn(),'m-sp-2');_cf(us);ss=_s('r39-same-batch-reconfirm');s2,st=_am(tp,mp,ss);_aa(st,1,'same batch reconfirm + sync',_bx(2,_al(B6,_cs(),'id-a'),_al(AM,{},'sy-a')),_an(3,{AJ:True,AK:AA,AB:AC,BO:True,C5:CJ},t8),_an(4,qr,t8));si=_bi(_ao(ss,s2));sr,sm=_az(si.candidates,{AW:AA,AB:AC,BI:False,CR:ss,CG:ti},False,ss,refusal_steps=si.refusal_steps);assert sr is None and sm is True;assert ha
def test_partial_eof_transcript_tail_and_pytest_ini_override_flags(tmp_path,monkeypatch):
 tp=tmp_path;_c2(tp,monkeypatch);ti=EF;t0=D0;t1=DZ;ps=_s('r40-partial-eof');pb,pt=_ae(tp,monkeypatch,ps,ti);_aa(pt,1,'partial',_aw(2,AM,{},'sy-p'))
 with open(pt,'ab')as fh:
  fh.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 pc=_di(ps,pb,{});po=_ah(pc);assert po=={A6:B7}and CL not in po
 for ic in('pytest -o log_file=tests/test_log.py tests/test_a.py','pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
  vi=_bb(ic,tp,AF,slot='codex:r40:ini-write');assert vi[CA]==B8,f'falsely emitted {ic}: {vi}'
 rd=DQ;cd=_eg(_jd({B4:rd}));assert cd==C7;_bm(tp,cd,ti,extra=_hs(rd));db,dt=_am(tp,monkeypatch,rd);_aa(dt,1,'punctuated cid',*_aj(2,'dot_slot','c-dot',t0));dp=_a1(_cl(rd,db),cd,'agy',tp);assert len(dp)==1 and dp[0][AY][BJ]==_tf('dot_slot');gs=_s('r40-step-gap');gb,gt=_ae(tp,monkeypatch,gs,ti);_aa(gt,1,'turn 1 clean',*_aj(2,'t1','c1',t0));gp=_bp(gs,gb);g0=_a1(gp,gs,'agy',tp);assert len(g0)==1;_aa(gt,4,'turn 2 gapped',*_aj(6,'t2_gapped','c2',t1));assert _be(gp,gs,tp,posts=g0)==AE;_aa(gt,8,'turn 3 clean',*_aj(9,'t3_clean','c3',t1));assert _be(gp,gs,tp,posts=g0)==CS;_bf(g0,'t1','t3_clean');ms=_s('r40-multi-ws');mb,mt=_ae(tp,monkeypatch,ms,ti);_aa(mt,1,'multi ws',*_e2(2,'.venv/bin/pytest tests/test_mw.py -q','c-mw',t0));mp=_a1(_ao(ms,mb,['/tmp/x','/repo']),ms,'agy',tp,FF);assert mp==[];r1=_s('r40-ro-spill');rs,r2=_ae(tp,monkeypatch,r1,ti);mr=rs / DN / FE / '3' / D3;_aa(r2,1,'search spill',*_ce(2,'mcp_unitares-governance_search_shared_memory',{'query':'q'},'ssm',f"The tool's output was truncated. You can find the full output in a file at file://{mr}.",t0),*_aj(4,'after_ro_spill','c-ro',t1));rc=_bg(rs,r1);assert rc is not None and len(rc[0])==1 and(rc[1][BE]is False);_a0(monkeypatch,to,'MAX_WITHHELD_LEDGER_BYTES',128);wp=to._analysis_dir(tp)/ CI
 for iw in range(4):
  to._append_withheld_ledger(home=tp,agent_uuid=AA,host=AH,verdict={'runner':GE,ES:ET,S2X:f'r-{iw}',BJ:[]})
 assert wp.exists()and Path(f'{wp}.1').exists()
def test_split_onboard_steps_and_microsecond_timestamp_ordering(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from contextlib import contextmanager;_dp(tp,mp);ha=_c4();nd=datetime.now(timezone.utc).replace(microsecond=0);ti=_a3(nd,60);ab=_a3(nd,20);tm=(nd - timedelta(seconds=20)).replace(microsecond=960000).isoformat();t15=_a3(nd,10);ub='91919191-1111-4222-8333-919191919191';s10=_s('r41-spill-ob');so,s11=_ae(tp,mp,s10,ti);mo=so / DN / FE / '3' / D3;_aa(s11,1,'switch',*_ai(2,_fn(AA,BG),'m-sp',f"The tool's output was truncated. You can find the full output in a file at file://{mo}.",ab),*_aj(4,'after_unreadable_ob','c-sp',t15));s9=_bg(so,s10);assert s9 is not None and s9[0]==[]and(s9[1][BE]is True);rl=_da(AI,AA,AC,ha,tm);fb=_ay(_jd(_a2()),fallback_csid=AC,allow_bound_identity=True);assert fb is not None;fb[C2]=ab;fb[S29]=True;fb['_slot_bound_transcript']=True;assert _az([(fb,{CO:BP})],rl,True,AI)[0]is None;i3=[{'turn_seq':1,'batch_id':1,'objs':[_ap()],S2E:AC,'auto_injects_csid':False,'step_at':tm}];fi={**fb,'_turn_seq':2,'_batch_id':2};lc={AW:AA,AB:AC,BI:False,A8:2,CR:AI,CG:ti};i2,_=_az([(fi,{CO:BP})],lc,False,AI,refusal_steps=i3);assert i2 is not None and i2[BI]is False;cm=_jd(_dn({AJ:True,AK:ub,E0:True,AB:None},_ad()));assert _ay(cm)is None;assert _aq(cm,tool_hint=A3)is None
 su=_jd(_dn({AJ:True,AK:AA,E0:True,AB:None},_ad()));pw=_ay(su);assert pw is not None and pw[EQ]is True and(pw[F2]is False);p8=_aq(su,tool_hint=A3);assert p8 is not None and p8[EQ]is True and(p8[F2]is False);ir=_s('r41-idle-rebind');i1=_b6(tp / 'idle_re_ws');_bm(tp,ir,ti);ap=_dg(tp)/ 'binding-activity' / f'{ir}.json';ap.parent.mkdir(parents=True,exist_ok=True);_cx(ap,{AW:AA,AB:AC,'last_active':1.0});os.utime(_b9(tp,ir),(1.0,1.0));pf=resolve_proof_session_file(ir);assert pf is not None and ba.is_idle(pf,ir,AA,AC)is True;ib,it=_am(tp,mp,ir);_aa(it,1,'resume idle',*_bc(2,_cs(),'bs-idle',_a2(),ab));ic=_a4(ir,ib,AZ,{},'cws-idle');di=_ah(ic);assert di[A6]==B7 and di[CL][AB]==AC;_bt(ic,i1,ir,BD);assert ba.is_idle(pf,ir,AA,AC)is False;aa=_s('r41-samesize-rw');rb,rt=_am(tp,mp,aa)
 def _agy_turn_rows(step0,tag):
  return[_bz(step0,f't-{tag}'),{A4:step0 + 1,AX:CX,F6:[{'id':f'c-{tag}',DT:BM,'args':{'CommandLine':f'pytest tests/test_{tag}.py -q'}}]},{A4:step0 + 2,AX:FD,BB:EY,AO:f'Created At: {ab}\nCompleted At: {ab}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}]
 rp=_cl(aa,rb);rt.write_text(''.join((_jd(r)+ '\n' for r in _agy_turn_rows(1,'a'))),encoding=A5);os.chmod(rt,384);_,sr=_b0(rp,aa,skip_watermark_only=True,bound=True);rt.write_text(''.join((_jd(r)+ '\n' for r in _agy_turn_rows(1,'b'))),encoding=A5);i6,s14=_b0(rp,aa,sr,bound=True);assert i6==[];_ac(rt,*_agy_turn_rows(4,'c'));i7,_=_b0(rp,aa,s14,bound=True);_bh(i7,'c');cr=_bd(tp,'r41_samesi.jsonl');cr.parent.mkdir(parents=True,exist_ok=True)
 def _cdx_rows(tag):
  c=_eh(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=BK,thread_id=aa,timestamp=ab,turn_id=f'turn-{tag}');return[_b7(aa,AF),{AX:'event_msg',FW:{AX:'task_started',C9:f'turn-{tag}'}},c]
 _bw(cr,''.join((_jd(r)+ '\n' for r in _cdx_rows('a'))));_,s12=_bn(cr,aa,tp,skip_watermark_only=True);_wt(cr,''.join((_jd(r)+ '\n' for r in _cdx_rows('b'))));i4,s13=_b1(str(cr),aa,s12,home=tp,bound=True);assert i4==[];_ac(cr,_ar('turn-c'),_ab('id-c','turn-c','c',aa,t15));i5,_=_b1(str(cr),aa,s13,home=tp,bound=True);_bh(i5,'c')
 for ac in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",'pytest tests/test_a.py <<EOF\nunterminated',"pytest tests/test_a.py -k 'unclosed_quote",'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
  ma=to.extract_command_metadata(ac,cwd=AF,require_cwd_for_scope=True);assert ma['ambiguous_shell']is True;va=_bb(ma,tp,slot=AI);assert va[CA]==B8
 ws=_s('r41-withheld-inj');ww=_b6(tp / 'wh_ws');wb,wt=_ae(tp,mp,ws,ti);_aa(wt,1,'work',_aw(2,AZ,{},'cws-wh'))
 with wt.open('ab')as fh:
  fh.write(b'{"type":"GENERIC","step_index":3')
 wp=_a4(ws,wb,AZ,{},'cws-wh');assert _ah(wp)=={A6:B7};_wt(wt,'');cu=_jd(DU);_aa(wt,1,'work',*_ce(2,AZ,{},'cws-wh',cu,ab),*_aj(4,'wh_live','c-wh',t15));w16=_cl(ws,wb);_bt(w16,ww,ws,B2);wc=_b0(w16,ws,bound=True);assert wc is not None and len(wc[0])==1 and(wc[1][BE]is False);io=_a4(ws,wb,AZ,{},'cws-inj');assert _ah(io)[CL][AB]==AC;_ac(wt,*_ce(6,AZ,{},'cws-inj',cu,t15));_bt(w16,ww,ws,BD);wd=_bq(tp,ws);assert wd[BI]is True and wd[DB]==BL;rd='session.r41.dot';cd='session_r41_dot';_bm(tp,cd,ti,extra=_hs(rd));db,dt=_am(tp,mp,rd);_ac(dt,*_agy_turn_rows(1,'dis_dot'));dp=_bp(rd,db);rs=to._state_lock
 @contextmanager
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy');yield
 _ba(mp,'off');_a0(mp,to,DR,_contended_lock);assert _be(dp,cd,tp)==CM;_a0(mp,to,DR,rs);_ba(mp,'on');_ac(dt,*_agy_turn_rows(4,'en_dot'));d0=_a1(dp,cd,'agy',tp);_bf(d0,'en_dot')
def test_stale_pretool_injection_expiry_and_subsecond_ordering(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_dp(tp,mp);ha=_c4();nd=datetime.now(timezone.utc).replace(microsecond=0);ti=_a3(nd,60);te=(nd - timedelta(seconds=20)).replace(microsecond=10000).isoformat();tl=(nd - timedelta(seconds=20)).replace(microsecond=900000).isoformat();t5=_a3(nd,10);t6=_a3(nd,5);ub='92929292-1111-4222-8333-929292929292';cb='agent-r42-b';s10=_dg(tp)/ '.agy-pretool-inject-stale_old.json';s10.parent.mkdir(parents=True,exist_ok=True);_bo(s10,{A8:1,CR:'stale_old',GX:[]});om=_dq.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S + 120.0);os.utime(s10,(om,om));_a8(AI,'sweep-trigger');assert not s10.exists();ad=_e4(tp);s11=ad / f"test-ledger-{'deadbeef' * 4}.json";_bo(s11,{'scope:old':1.0});ol=_dq.time()-(to.RESOLUTION_WINDOW_S + 120.0);os.utime(s11,(ol,ol));al=_e0(ad,'active-scope');to._save_resolution_ledger(al,{'scope:live':_dq.time()});assert not s11.exists()and al.exists();to._save_resolution_ledger(al,{});assert not al.exists();p6=_s('r42-pin');p5,p2=_am(tp,mp,p6);_aa(p2,1,'long turn',*_ai(2,_fn(),'m-a',_ad(),ti),*_at(4,{},'s-rej',_ap(),te),*_ai(6,_fn(),'m-b',_ad(ub,cb),t5));_a8(p6,'s-rej');pp=_ao(p6,p5);fi=_bi(pp);fc,_=_az(fi.candidates,{},True,p6,refusal_steps=fi.refusal_steps);assert fc is not None and fc[AW]==ub
 for i4 in range(80):
  _a8(p6,f'later-{i4}',csid=cb)
 pf=_d(p6);pd=_cr(pf)
 for rec in pd[GX]:
  if rec.get(E5)=='s-rej':
   rec['ts']=_dq.time()- 5000.0
 _bo(pf,pd);si=_bi(pp);s7,_=_az(si.candidates,{},True,p6,refusal_steps=si.refusal_steps);assert s7 is not None and s7[AW]==ub;b1=_s('r42-bg-retry');br,b2=_ae(tp,mp,b1,ti);_aa(b2,1,'bg then switch',_ak(2,_a7('bg_under_a'),'c-bg'),_an(3,f'Created At: {t5}\nTool is running as a background task with task id: {b1}/task-3\n',status=E6),_aw(4,AG,_fn(AA,BG),'sw-b'),{A4:5,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t5} sender={b1}/task-3 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b1}/task-3" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_an(6,_ad(ub,cb),t6),*_aj(7,'under_b_only','c-b',t6));b0=_bp(b1,br);assert _be(b0,b1,tp,sender=lambda *_a:C0)==BC;rp=_a1(b0,b1,'agy',tp);_bf(rp,'bg_under_a');ps=_s('r42-parallel');pb,pt=_ae(tp,mp,ps,t5,uuid=ub,csid=cb);_aa(pt,1,'parallel',_bx(2,_al(AG,_fn(),'m-p'),_al(BM,_cb(_a7('parallel_prebind')),'c-p')),_an(3,_ad(ub,cb),t5),_an(4,AP,t6),_ak(5,_a7('seq_postbind'),'c-post'),_an(6,AP,t6));pi,_=_ep(pb,ps,target_agent_uuid=ub,target_client_session_id=cb,bind_ts=_ek(t5),identity_changed=True);_bh(pi,'seq_postbind');g1=_s('r42-use-tool');gb,gt=_ae(tp,mp,g1,extra=_dt(AA,AC,ha,ti));_aa(gt,1,'recover via use_tool',_aw(2,AQ,_ut(A3,_fn(AA,BG))))
 gm=_a4(g1,gb,AQ,_ut(A3,_fn(AA,BG)));_cn(gm);g3=_s('r42-gw-sync');gl,g0=_ae(tp,mp,g3,ti);_aa(g0,1,'sync via use_tool');gs=_a4(g3,gl,AQ,_ut(CF,{CV:'ok'}));dg=_ah(gs);assert dg[CL][AB]==AC;gr=_dz(g3);assert gr and gr[-1][CO]==CF and(gr[-1]['csid']==AC);s3=_s('r42-stepless');sw=_b6(tp / 'sl_ws');s8,st=_ae(tp,mp,s3,ti);_ac(st,{AX:C8,D2:'go'},_by(_al(AZ,{})));s9=_a4(s3,s8,AZ,{});assert _ah(s9)[CL][AB]==AC;_ac(st,_b8({AJ:True,CO:D8}));_ac(st,{AX:C8,D2:'go'},_by(_al(AZ,{})))
 with st.open('ab')as fh:
  fh.write(b'{"type":"GENERIC"')
 assert _ah(s9)=={A6:B7};rl=[ln for ln in st.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"'];st.write_bytes(b'\n'.join(rl)+ b'\n');cu=_jd(DU);_ac(st,_b8(cu));_bt(_ao(s3,s8),sw,s3,B2);ss=_s('r42-subsec');bl=_ek(tl);assert bl is not None;s12,s4=_am(tp,mp,ss);_a8(ss,'s-early',last_step=2);_aa(s4,1,'subsec',*_at(2,{},'s-early',_ap(),te),*_aj(4,'subsec_agy','c-ok',t5));sa=_bg(s12,ss,bind_ts=bl,refusal_cutoff_ts=bl);assert sa is not None and[x[BR][BJ]for x in sa[0]]==_t('subsec_agy');s15=_bd(tp,'r42_subsec.jsonl');_af(s15,ss,'t-sub',_ec(ss,'t-sub',_cs(),_jd(_ap()),te),_ab('c-sub-1','t-sub','subsec_cdx',ss,t5));s13,s14=_bn(s15,ss,tp,refusal_cutoff_ts=bl);assert s14[BE]is False and _c8(s13)==_t('subsec_cdx')
def test_noisy_step_indices_and_stale_withheld_ledger_pruning(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_dp(tp,mp);ha=_c4();nd,ti,t17=_b5(60,20);u18='93939393-1111-4222-8333-939393939393';ad=_e4(tp)
 for i0 in range(180):
  (ad / f'noise-{i0:03d}.txt').write_text('x',encoding=A5)
 s6=ad / f"test-ledger-{'abcd1234' * 4}.json";_bo(s6,{'s:old':1.0});ol=_dq.time()-(to.RESOLUTION_WINDOW_S + 120.0);os.utime(s6,(ol,ol));to._prune_stale_resolution_ledgers(ad);assert not s6.exists();i3=she._agy_pretool_inject_dir();i3.mkdir(mode=448,parents=True,exist_ok=True)
 for i2 in range(200):
  (_dg(tp)/ f'session-pad-{i2:03d}.json').write_text('{}',encoding=A5)
 ei=_d('expired-slot');_bo(ei,{A8:1,CR:'expired-slot',GX:[]});et=_dq.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S + 120.0);os.utime(ei,(et,et));p1='pinned-10d-slot';td=_dq.time()- 10 * 86400.0;pi=_d(p1);_bo(pi,{A8:1,CR:p1,GX:[{E5:'p1',CO:CF,'last_step':1,'turn_fp':'tf','csid':AC,'ts':td,'pinned':True}]});os.utime(pi,(td,td));_a8(AI,'trig');assert not ei.exists()and pi.exists();assert len(_dz(p1))==1;bs=_s('r43-big');_a8(bs,'pin-keep',pinned=True);lc='agent-' + 'x' * 122
 for i1 in range(600):
  _a8(bs,f'c-{i1}',csid=lc)
 bp=_d(bs);assert bp.stat().st_size<=she._AGY_PRETOOL_INJECT_MAX_BYTES;lb=_dz(bs);assert any((r.get(E5)=='pin-keep' and r.get('pinned')is True for r in lb));dc,uc=('session.r43','session_r43');ss=_eg(_jd({B4:dc}));assert ss==uc;db,dt=_am(tp,mp,dc);ub,ut=_am(tp,mp,uc);_aa(dt,1,'a',*_aj(2,'dot','d1',t17));_aa(ut,1,'b',*_aj(2,'und','u1',t17));do,ds=_b0(_cl(dc,db),ss,bound=True);_bh(do,'dot');assert _b0(_cl(uc,ub),ss,ds,bound=True)is None;rs=_s('r43-cold-resume');rb,r9=_am(tp,mp,rs);_aa(r9,1,CE,*_aj(2,'pre_res','pre-c',ti),*_bu(4,{AB:AC,CE:True},'id-res',{AJ:True,AK:AA,AB:AC,BO:True,C5:CJ}),*_aj(6,'post_res','post-c',t17));ri,_=_bg(rb,rs,bind_ts=None);_bh(ri,'post_res');r2=_s('r43-rollover');r10,r11=_ae(tp,mp,r2,ti);p5='p' * 600000;_ac(r11,{AX:C8,D2:'t1'},_b8(p5),{AX:C8,D2:'t2'},_by(_al(AM,{})));rp=_di(r2,r10,{});assert _ah(rp)[CL][AB]==AC;_ac(r11,_b8(_ap()));ib=_bi(_ao(r2,r10));assert ib.refusal_steps and ib.refusal_steps[0][S1I]==AC;_ac(r11,_b8(p5 * 3));assert r11.stat().st_size > 2 * 1024 * 1024;ia=_bi(_ao(r2,r10));assert not ia.truncated_without_start and ia.turn_fp==ib.turn_fp;assert ia.refusal_steps and ia.refusal_steps[0][S1I]==AC;s4=_s('r43-stepless-out');so,s5=_ae(tp,mp,s4,ti);_ac(s5,{AX:C8,D2:'go'},_by(_al(AZ,{})))
 s15=_a4(s4,so,AZ,{});assert _ah(s15)[CL][AB]==AC;_ac(s5,_b8({AJ:True,CO:D8}));_ac(s5,{AX:C8,D2:'go'},_by(_al(AZ,{})),_b8(DU),_by(_al(BM,_cb(_a7('stepless_ok')),'c-st-ok')),_b8(_d6(t17)));s16=_bg(so,s4);assert s16 is not None and s16[1][BE]is False and([x[BR][BJ]for x in s16[0]]==_t('stepless_ok'));r3=_s('r43-rot');r12,r13=_am(tp,mp,r3);_aa(r13,5,'r',*_aj(6,'rot','same-cid',t17));r4,r7=_bg(r12,r3);assert len(r4)==1;r14=r13.with_suffix('.rot');_aa(r14,1,'r',*_aj(2,'rot','same-cid',t17));os.chmod(r14,384);os.replace(r14,r13);r5,r8=_bg(r12,r3,r7);assert r5==[];rt=r13.with_suffix('.rot2');_aa(rt,1,'r',*_aj(2,'rot','new-cid',t17));os.chmod(rt,384);os.replace(rt,r13);r6,_=_bg(r12,r3,r8);assert len(r6)==1;ks=_s('r43-kwargs-gw');kw_b,kw_t=_ae(tp,mp,ks,ti);_aa(kw_t,1,'kw');ki=_a4(ks,kw_b,AQ,_c3(_ut(BN,_cs())));_cn(ki);km=_a4(ks,kw_b,AQ,_c3(_ut(A3,_fn(AA,BG))));_cn(km);assert ha and u18
def test_refused_surface_context_and_pre_block_command_filtering(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_dp(tp,mp);nd,ti,t4,t5=_b5(60,30,10);UUID_B,cb=('94949494-1111-4222-8333-949494949494','agent-r44-b');rj=_jd(_ap());ss=_s('r44-stop-block');sb_b,sb_t=_am(tp,mp,ss);_aa(sb_t,1,'work',*_ai(2,_fn(),None,_ad(),ti),_aw(4,AM,{}));s3=_di(ss,sb_b,{});assert _ah(s3)[CL][AB]==AC;_ac(sb_t,_an(5,rj,t4));ip=_bi(_ao(ss,sb_b));assert _az(ip.candidates,{},True,ss,refusal_steps=ip.refusal_steps)[0]is None;_ac(sb_t,_ej(6,'<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'));assert _ah(s3)=={A6:B7};sm=_cu(ss,sb_b,_fn());_cn(sm);ws=_s('r44-wakeup');wk_b,wk_t=_ae(tp,mp,ws,ti);_aa(wk_t,1,'bg',_cc(2,'wait'),{A4:3,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t4} sender={ws}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},_aw(4,AM,{}));w6=_di(ws,wk_b,{});assert _ah(w6)[CL][AB]==AC;_ac(wk_t,_an(5,rj,t5),*_aj(6,'wk_evicted','c-wk',t5));wc=_bg(wk_b,ws,bind_ts=_ek(ti));assert wc is not None and wc[1][BE]is True and(wc[0]==[]);ot=_bd(tp,'r44_9mb.jsonl');_af(ot,AI,'t-ov');_,o0=_b1(str(ot),home=tp,bound=True);b9='z' *(9 * 1024 * 1024);_ac(ot,_bl(b9),_b4(AI,'t-ov',_fn(),_jd(_ad(UUID_B,cb)),t4),_ab('ov-c1','t-ov','after_9m_mint',AI,t5),_bl('t' * 4096));oi,o1=_b1(str(ot),AI,o0,home=tp,read_bound=2048,bound=True)
 assert o1[BE]is True and oi==[];cd,cu=('session.r44','session_r44');cs=sl._extract_slot(_jd({B4:cd}));_bm(tp,cs,ti,extra=_hs(cd));assert sl.load_usable_session_for_hook(tp,_jd({B4:cd}))[AW]==AA;assert sl.load_usable_session_for_hook(tp,_jd({B4:cu}))=={};sa={B4:cu,BX:_al(AG,_fn(reason=E3))};_cn(sa);dd={B4:cu,BX:_al(AG,_fn())};dr=_ah(dd);assert dr[A6]==DM and cd in dr['reason'];assert _dm(tp,cs,name='a',mtype=DE,harness='agy',host_session_id=cu)[BB]==ED;eu=_s('r44-uuid-only-bind');ev_b,ev_t=_am(tp,mp,eu);_a8(eu,'s-ev',last_step=2);_aa(ev_t,1,'ev',*_at(2,{},'s-ev',rj,t4),*_bc(4,{},'bs-u',_a2(),t5),*_aj(6,'after_uuid_only','c-ev',t5));ec=_bg(ev_b,eu,bind_ts=_ek(ti));assert ec is not None and ec[1][BE]is True and(ec[0]==[]);ri=_s('r44-readonly-id');ro_b,ro_t=_am(tp,mp,ri);_aa(ro_t,1,'who',*_bu(2,{DT:'peer'},'ro1',_do(UUID_B,cb),t4));r2=_bi(_ao(ri,ro_b));assert r2.candidates==[];ps=_s('r44-par-handoff');ph_b,ph_t=_ae(tp,mp,ps,ti);_aa(ph_t,1,'handoff',_bx(2,_al(AM,{},'sy-1'),_al(AG,_fn(AA,BG),'st-2')));pc=_di(ps,ph_b,{},'sy-1');assert _ah(pc)=={A6:B7};rs=_s('r44-cid-reuse');rc_b,rc_t=_ae(tp,mp,rs,ti);_aa(rc_t,1,'t1',_aw(2,'mcp_unitares-governance_list_tools',{},FN));rp=_a4(rs,rc_b,'mcp_unitares-governance_list_tools',{},FN)
 assert _ah(rp)[CL][AB]==AC;_ac(rc_t,_an(3,{AJ:True}),_bz(4,'t2'),*_ce(5,AZ,{},FN,DU,t5));rw=_b6(tp / 'rc_ws');_bt(_ao(rs,rc_b),rw,rs,B2);ds=_s('r44-delayed-cdx');dt=_ag(tp,ds,'r44_delaye.jsonl',ti,uuid=UUID_B,csid=cb);_af(dt,ds,'t-dc',_b4(ds,'t-dc',_fn(),_jd(_ad(UUID_B,cb)),t5),_b3(_ds(ds,'t-dc',_ci('dc-old',_a7('delayed_old'),0,BK,AF,BQ)),ts=t4),_b3(_ds(ds,'t-dc',_ci('dc-new',_a7('post_rebind_ok'),0,BK,AF,BQ)),ts=t5));dp=_bs(dt,ds,tp,'post_rebind_ok',agent_uuid=UUID_B,client_session_id=cb)
def test_ansi_stripped_pytest_output_and_lock_file_mtime_refresh(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_ex(tp,mp,token=None,pid=True);nd,ti,t4,t5=_b5(60,20,10);UUID_B,cb=('95959595-1111-4222-8333-959595959595','agent-r45-b')
 for ac in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",'pytest -k $"foo" tests/test_a.py'):
  m_a=to.extract_command_metadata(ac,cwd=AF,require_cwd_for_scope=True);assert m_a['ambiguous_shell']is True;assert _bb(m_a,tp,slot=AI)[CA]==B8
 assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)=='abc#123';assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)=='abc#123';_br(mp,CW,D4);_a8(AI,'lk-1');import hashlib;ip=_d(AI);lp=ip.parent / f'.shard-{hashlib.sha256(ip.name.encode(A5)).hexdigest()[0]}.lock';assert lp.exists();ol=_dq.time()-(she._AGY_PRETOOL_INJECT_PINNED_TTL_S + 300.0);os.utime(lp,(ol,ol));_a8(_s('other'),'lk-2');assert lp.exists();gf=_s('r45-gw-fk');g1,gt=_ae(tp,mp,gf,ti);_aa(gt,1,'fk');fa=_a4(gf,g1,AQ,{AT:CF,E4:{BU:_cs(G6)}});_cf(fa);fc=_dd(gf,BS,{AT:CF,E4:{BU:_cs(G6)}});cd=_dv(E7,fc);assert _ew(cd);ns=_s('r45-ns-gw');nw=_b6(tp / 'ns_ws');ns_b,ns_t=_ae(tp,mp,ns,ti);_aa(ns_t,1,'ns',*_ce(2,AQ,_ut('mcp_unitares_start_session',_fn(AA,BG)),'ns-m',_ad(UUID_B,cb),t4),*_aj(4,'ns_b','ns-c',t5));_bt(_ao(ns,ns_b),nw,ns,BD);no=_bg(ns_b,ns,bind_ts=_ek(ti));assert no is not None and no[0]==[];rs=_s('r45-reuse-id');re_b,re_t=_am(tp,mp,rs);_aa(re_t,1,'t1',*_aj(2,'t1_c1',FN,t4));ri,r3=_bg(re_b,rs);_bh(ri,'t1_c1');_aa(re_t,4,'t2',*_aj(5,'t2_c1',FN,t5));r2,_=_bg(re_b,rs,r3);_bh(r2,'t2_c1');cs=_s('r45-cdx-ro');ct=_bd(tp,'r45_cdx-ro.jsonl')
 _af(ct,cs,'t-cro',_ed(cs,'t-cro',{DT:'peer'},_jd(_do(UUID_B,cb)),t4),_ab('cro-1','t-cro','after_cdx_ro',cs,t5));ci,c0=_bn(ct,cs,tp);assert c0[BE]is False and _c8(ci)==_t('after_cdx_ro');gs='session_r45_gen';_bm(tp,gs,ti,extra=_hs('session.r45.gen'));hg=_b9(tp,gs);_,gb=oh._read_cache_snapshot(tp,gs);assert _dm(tp,gs,name='a',mtype=DE,harness='agy',host_session_id=gs)[BB]==ED;assert scio.read_cache_generation_unlocked(hg)==gb[0]
def test_lossy_slot_sanitization_collision_isolation(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;import fcntl;import hashlib;from _slot_from_stdin import host_session_id_from_payload,raw_vendor_session_id_from_payload;_d0(tp,mp);nd,t9,t10,t11,t12=_b5(60,40,20,5);ub='bbbbbbbb-2222-4222-8222-222222222222';cb='agent-bbbb2222';rp=_jd({B4:D7});sp=sl._extract_slot(rp);assert sp==C7;assert host_session_id_from_payload(rp)=='';assert raw_vendor_session_id_from_payload(rp)==D7;_bm(tp,sp,t9,extra=_hs(C7));assert _dm(tp,sp,name='ex',mtype=DE,harness=DE,host_session_id=host_session_id_from_payload(rp))[BB]==ED;s6='session_rev_123';rr=_jd({B4:'session+rev+123'});sr:list[dict]=[];rf=_dm(tp,s6,name='ex',mtype=DE,harness=DE,host_session_id=host_session_id_from_payload(rr),raw_host_session_id=raw_vendor_session_id_from_payload(rr),post_json=lambda _u,p,*_a:(sr.append(p),{BW:{AJ:True,AW:AA,CC:'a',AB:AC,BV:True}})[1]);assert rf[BB]=='ok' and 'host_session' not in sr[0][BU];assert _dm(tp,s6,name='ex',mtype=DE,harness=DE,host_session_id=s6)[BB]==ED;ws=_s('r46-wrap-ref');wr_b,wr_t=_ae(tp,mp,ws,t9);wr={BW:{AO:[{AX:EA,EA:'informational banner'},{AX:EA,EA:_jd({AJ:False,F3:True,AB:AC,FJ:'session_resolve_miss'})}]}};_aa(wr_t,1,'wr',*_at(2,_cs(),'wr-s',f'Created At: {t10}\nCompleted At: {t10}\n' + _jd(wr)),*_aj(4,'after_wrapped_refusal','wr-c',t11))
 _eb(wr_b,ws,bind_ts=_ek(t9));ps=_s('r46-prebind-two-csids');pb_b,pb_t=_am(tp,mp,ps);_aa(pb_t,1,'pb',*_aj(2,'pre_first_bind','pb-c0',t10),*_bu(4,{AB:'agent-earlier-csid',CE:True},'pb-i1',_do(AA,'agent-earlier-csid')),*_bu(6,{AB:AC,CE:True},'pb-i2',_do(AA,AC)),*_aj(8,'post_second_bind','pb-c1',t11));pi,_=_bg(pb_b,ps);_bh(pi,'post_second_bind');r2=_s('r46-renumber');rn_b,rn_t=_am(tp,mp,r2);r4=[_bz(1,'rn'),_ak(2,_a7('renum')),_a5(3,t10)];_ac(rn_t,*r4);ri,r6=_bg(rn_b,r2);assert len(ri)==1;r5=[{**r,A4:r[A4]+ 20}for r in r4];_wt(rn_t,'\n'.join((_jd(x)for x in r5))+ '\n');r0,r7=_bg(rn_b,r2,r6);assert r0==[];r8=rn_t.parent / 'transcript_rot.jsonl';r8.write_text('\n'.join((_jd({**r,A4:r[A4]+ 100})for r in r4))+ '\n',encoding=A5);os.replace(r8,rn_t);r1,_=_bg(rn_b,r2,r7);assert r1==[];_br(mp,'UNITARES_ORCHESTRATED','1');_br(mp,'UNITARES_CLIENT_SESSION_ID','agent:/thread-r46');_br(mp,'UNITARES_ORCHESTRATED_OWNER_PID',str(os.getpid()));_br(mp,C1,str(os.getpid()));g1=_s('r46-gw-str');gb,gt=_am(tp,mp,g1);_aa(gt,1,'gws');gs=_a4(g1,gb,AQ,_c3(_ut(A3,'{}')));g0=_ah(gs);assert g0[A6]==B7 and isinstance(g0[CL][E4][BU],str);assert json.loads(g0[CL][E4][BU])[AB]=='agent:/thread-r46';_cp(mp,'UNITARES_ORCHESTRATED');_cp(mp,'UNITARES_CLIENT_SESSION_ID')
 _cp(mp,'UNITARES_ORCHESTRATED_OWNER_PID');_cp(mp,C1);vp=_bb('pytest -o python_files=test_good.py',tp,AF,slot='codex:r46:pyfiles');_a9(vp,BA);rs=_s('r46-recover-inc');rt=_ag(tp,rs,'r46_rec.jsonl',t9);_af(rt,rs,'t-r1')
 with rt.open('a',encoding=A5)as fh:
  fh.write('{corrupt json row\n')
 _ac(rt,_ab('rec-c1','t-r1','dropped_inc',rs,t10));r3=_ax(rt,rs,tp,FF);assert r3==[];wl=[json.loads(ln)for ln in(_dg(tp)/ 'analysis' / CI).read_text(encoding=A5).splitlines()if ln.strip()];assert any((r.get(ES)==DX for r in wl));_ac(rt,_ar('t-r2'),_ec(rs,'t-r2',_cs(),_jd({AJ:True,AK:AA,FU:FV}),t11),_ab('rec-c2','t-r2','recovered_inc',rs,t12));assert _bk(rt,rs,tp,posts=r3)==CS;_bf(r3,'recovered_inc');hs=_s('r46-harness-repl');hb_b,hb_t=_ae(tp,mp,hs,None,uuid=ub,csid=cb,extra={CD:t11,B9:A1});_aa(hb_t,1,'t1',*_ai(2,_fn(),'hb-m',f'Created At: {t10}\nCompleted At: {t10}\n' + _jd(_ad())),*_at(4,_cs(),'hb-r',f'Created At: {t10}\nCompleted At: {t10}\n' + _jd({AJ:False,F3:True,'error_code':'SESSION_NOT_FOUND',AB:AC,FJ:'rejected'})));hp=_cg(hb_b,hs,tp,AE,agent_uuid=ub,client_session_id=cb);_aa(hb_t,6,'t2',*_aj(7,'under_harness_b','hb-c',t12));assert _cz(hb_b,hs,tp,posts=hp,agent_uuid=ub,client_session_id=cb)==CS;_bf(hp,'under_harness_b');ld=tp / 'agy-locks';ld.mkdir(mode=448)
 for idx in range(25):
  p_i=ld / f'inj-slot-{idx}.json';lfd=she._open_agy_pretool_lock_fd(p_i);assert lfd is not None;os.close(lfd)
 l2=[p.name for p in ld.iterdir()];assert all((n.startswith('.shard-')and n.endswith('.lock')for n in l2));assert len(l2)<=16;ti=ld / 'inj-timeout.json';sh=hashlib.sha256(ti.name.encode(A5)).hexdigest()[0];hf=os.open(str(ld / f'.shard-{sh}.lock'),os.O_RDWR | os.O_CREAT,384)
 try:
  fcntl.flock(hf,fcntl.LOCK_EX | fcntl.LOCK_NB);assert she._open_agy_pretool_lock_fd(ti,timeout_s=0.03)is None
 finally:
  os.close(hf)
def test_same_owner_rebind_continuation_across_codex_and_agy(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_d0(tp,mp);nd,ti,t0,t1,t2,t3=_b5(60,45,30,15,5);ub='bbbbbbbb-7777-4777-8777-777777777777';cb='agent-b777';o2=_s('r47-own-pre');ot=_ag(tp,o2,'r47_own.jsonl',None,extra={CD:t2,B9:FB});_af(ot,o2,'t-own',_c9(o2,'t-own',_cs(),_jd(_a2(AA,AC)),t0),_ab('own-1','t-own','own_after_bind',o2,t1));op=_bs(ot,o2,tp,'own_after_bind');ao=_s('r47-ag-own');ab,at=_ae(tp,mp,ao,None,extra={CD:t2,B9:FB});_aa(at,1,'own',*_bc(2,_cs(),'ao-b',f'Created At: {t0}\nCompleted At: {t0}\n' + _jd(_a2(AA,AC))),*_aj(4,'agy_own_pre','ao-c',t1));ap=_c(ab,ao,tp,'agy_own_pre');rs=_s('r47-rep');rt=_ag(tp,rs,'r47_rep.jsonl',None,uuid=ub,csid=cb,extra={CD:t2,B9:A1});_af(rt,rs,'t-rep1',_b4(rs,'t-rep1',_fn(),_jd(_ad()),t0),_ab('rep-ca','t-rep1','under_a_before_cutoff',rs,t1));rp=_ax(rt,rs,tp,AE,agent_uuid=ub,client_session_id=cb);assert rp==[];_ac(rt,_ar('t-rep2'),_ab('rep-cb','t-rep2','under_b_after_cutoff',rs,t3));assert _bk(rt,rs,tp,posts=rp,agent_uuid=ub,client_session_id=cb)==CS;assert[(p[AK],p[AY][BJ])for p in rp]==[(ub,_tf('under_b_after_cutoff'))];i1=_s('r47-inc');it=_ag(tp,i1,'r47_inc.jsonl',ti);_af(it,i1,'t-i1')
 with it.open('a',encoding=A5)as fh:
  fh.write('{corrupt\n')
 se=_b3({AX:GL,DG:i1,C9:'t-i1',E9:{'id':'paired-1',AX:DW,BR:_a7('paired_inc')}},ts=t0);le=_et(i1,'t-i1','list_tools',{},_jd({AJ:True}),t0);_ac(it,se,le,_ab('paired-1','t-i1','paired_inc',i1,t1));ip=_ax(it,i1,tp,FF);assert ip==[];wr=[json.loads(ln)for ln in(_dg(tp)/ 'analysis' / CI).read_text(encoding=A5).splitlines()if ln.strip()];assert wr[-1][ES]==DX and wr[-1][S2X]==DX and(wr[-1]['dropped_commands']==1)
 with it.open('a',encoding=A5)as fh:
  fh.write('{corrupt2\n')
 i0=_ec(i1,'t-i1',_cs(),_jd({AJ:True,AK:AA,FU:FV}),t2);_ac(it,i0,_ab('imm-ok','t-i1','immediate_after_corrupt',i1,t3));assert _bk(it,i1,tp,posts=ip)==CS;_bf(ip,'immediate_after_corrupt');gs=_s('r47-gwn');gb,gt=_ae(tp,mp,gs,ti);_aa(gt,1,'gwn')
 for nn in(AG,AR):
  gi=_a4(gs,gb,AQ,_ut(nn,_fn()));assert _ah(gi)[A6]==DM;gk=_a4(gs,gb,AQ,_c3(_c3(_ut(nn,_fn()))));assert _ah(gk)[A6]==DM
 ls='codex:r47:delayed';vf=_bb(_a7('x'),tp,AF,AU,'1',ls,100.0);_a9(vf,DJ);vd=_bb(_a7('y'),tp,AF,slot=ls,now=90.0);assert vd[CA]==BA and vd[BH]is None;vp=_bb(_a7('x'),tp,AF,slot=ls,now=110.0);assert vp[CA]==BA and vp[BH]==10.0
def test_hook_slot_collision_denial_and_repo_root_cache_guards(tmp_path,monkeypatch):
 tp=tmp_path;_c2(tp,monkeypatch);nd,ti,t2,t3,t4,t5=_b5(60,45,30,15,5);ub='bbbbbbbb-8888-4888-8888-888888888888';cb='agent-b888';uc='cccccccc-8888-4888-8888-888888888888';cc='agent-c888';c0=C7;_bm(tp,c0,ti,extra=_hs(DQ));p1={AS:c0,AT:AR,BZ:'tu-col-1',BF:_fn()};pr=subprocess.run(['/bin/bash',str(AN / 'hooks' / B5),AL,AH],input=_jd(p1),text=True,capture_output=True,cwd=str(tp),env={**os.environ,'HOME':str(tp)});assert pr.returncode==0 and DQ in pr.stdout;pi={AS:c0,AT:AR,BZ:'tu-col-1',BF:_fn(),BY:_ct(_ad(ub,cb))};subprocess.run(['/bin/bash',str(AN / 'hooks' / CT),AL,AH],input=_jd(pi),text=True,capture_output=True,cwd=str(tp),env={**os.environ,'HOME':str(tp)},check=True);s1=_bq(tp,c0);assert s1[AW]==AA and s1[CU]==DQ;m0=_s('r48-mixed');mxb,mxt=_ae(tp,monkeypatch,m0,ti);_aa(mxt,1,'mx');mi=_a4(m0,mxb,AQ,{AT:A3,E4:{BU:_fn()}});_cf(mi);ms=_s('r48-multi-hist');mt=_ag(tp,ms,'r48_mh.jsonl',None,uuid=ub,csid=cb,extra={CD:t4,B9:A1});_af(mt,ms,'t-mh1',_b4(ms,'t-mh1',_fn(),_jd(_ad()),ti),_c9(ms,'t-mh1',_cs(cc),_jd(_a2(uc,cc)),t2));mp=_ax(mt,ms,tp,AE,agent_uuid=ub,client_session_id=cb);_ac(mt,_ar('t-mh2'),_ab('mh-c2','t-mh2','after_multi_hist',ms,t5));assert _bk(mt,ms,tp,posts=mp,agent_uuid=ub,client_session_id=cb)==CS;_bf(mp,'after_multi_hist')
 fs=_s('r48-failed-bind');ft=_ag(tp,fs,'r48_fb.jsonl',None,extra={CD:t4,B9:A1});_af(ft,fs,'t-fb1',_ab('fb-c1','t-fb1','before_failed_bind',fs,ti),_b4(fs,'t-fb1',_fn(),_jd({AJ:False,FJ:'transient'}),t2));fp=_bs(ft,fs,tp,'before_failed_bind');ds='codex:r48:delayed-fail';assert _bb(_a7('df'),tp,AF,AU,'1',ds,100.0)[CA]==DJ;assert _bb(_a7('df'),tp,AF,AU,'1',ds,90.0)[CA]==DJ;v6=_bb(_a7('df'),tp,AF,slot=ds,now=95.0);assert v6[CA]==BA and v6[BH]is None;vd=_bb(_a7('df'),tp,AF,slot=ds,now=110.0);assert vd[CA]==BA and vd[BH]==10.0;assert gci._identity_call_mints_without_proof({DT:'X'})is True;ns=_s('r48-name-mint');nw=_b6(tp / 'nm_ws');nmb,nmt=_am(tp,monkeypatch,ns);_aa(nmt,1,'nm',*_bu(2,{DT:'X'},'nm-1',{AJ:True,AK:ub,AB:cb,CY:DA,BV:True},t2));_bt(_ao(ns,nmb),nw,ns,BD);cs=_s('r48-cdx-nm');ct=_ag(tp,cs,'r48_cnm.jsonl',ti);_af(ct,cs,'t-cnm',_ed(cs,'t-cnm',{DT:'X',FL:'true'},_jd({AJ:True,AK:ub,AB:cb,CY:DA}),t2),_ab('cnm-1','t-cnm','after_name_mint',cs,t4));_d2(ct,cs,tp,bind_ts=_ek(ti));cdir=_dg(tp)/ to.CURSOR_DIRNAME;cdir.mkdir(parents=True,exist_ok=True);s2=cdir / f"cursor-{'01234567' * 4}.json";_wt(s2,'{}');s3=cdir / '.disabled-shard-a.lock';_wt(s3,'');oc=_dq.time()-(to.CURSOR_RETENTION_S + 600.0);os.utime(s2,(oc,oc));os.utime(s3,(oc,oc))
 to._prune_stale_cursor_files(cdir);assert not s2.exists()and s3.exists()
def test_bare_bind_session_and_owner_scoped_cache_lookup(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);nd,ti,t2,t3,t4,t5=_b5(60,45,30,15,5);ac='bbbbbbbb-9999-4999-8999-999999999999';ab='agent-b999';bs=C7;_bm(tp,bs,ti,extra=_hs(DQ));bsb,bst=_am(tp,mp,D7);_aa(bst,1,'bs');bc=_ez(D7,bsb,_cs());_cf(bc);ob,ot=_am(tp,mp,DQ);_aa(ot,1,'bs-own');bo=_ez(DQ,ob,_cs('agent-new-csid'));_cn(bo);ss=_s('r49-samebatch');sw=_b6(tp / 'sb_ws');sbb,sbt=_ae(tp,mp,ss,ti);_aa(sbt,1,'sb');ts=she._compute_agy_turn_fp_from_lines(sbt.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(sbt));_a8(ss,'sy-rej',turn_fp=ts);_ac(sbt,_bx(2,_al(B6,{AB:AC,CE:True},'id-reconf'),_al(AM,{},'sy-rej')),_an(3,_do(AA,AC),t2),_an(4,{AJ:False,F3:True,FJ:'session_resolve_miss'},t3));_bt(_ao(ss,sbb),sw,ss,BD);ns=_di(ss,sbb,{},'sy-next');assert CL not in _ah(ns);aa='session_conc'
 def _racier_post(_u,_p,*_a):
  w_res=_dm(tp,aa,name='a',mtype=DE,harness=DE,host_session_id='session.conc',post_json=lambda *_x:{BW:{AJ:True,AW:AA,CC:'a',AB:AC,BV:True}});assert w_res[BB]=='ok';return{BW:{AJ:True,AW:ac,CC:'b',AB:ab,BV:True}}
 c0=_dm(tp,aa,name='b',mtype=DE,harness=DE,host_session_id='session_conc',post_json=_racier_post);assert c0[BB]==ED and AW not in c0;rs=_s('r49-rw');rwb,rwt=_ae(tp,mp,rs,ti);ra=[_bz(1,'rw'),_ak(2,_a7('rw_a')),_a5(3,t2)];_ac(rwt,*ra);rp=_bp(rs,rwb);r1=_a1(rp,rs,'agy',tp);assert _be(rp,rs,tp,posts=r1)==AE;rb=[_bz(1,'rw'),_ak(2,_a7('rw_b')),_a5(3,t2)];assert len('\n'.join((_jd(x)for x in rb))+ '\n')==len('\n'.join((_jd(x)for x in ra))+ '\n');_wt(rwt,'\n'.join((_jd(x)for x in rb))+ '\n');assert _be(rp,rs,tp,posts=r1)==CS;_bf(r1,'rw_a','rw_b');hs=_s('r49-hist-tf');ht=_ag(tp,hs,'r49_ht.jsonl',None,extra={CD:t4,B9:FB});_af(ht,hs,'t-ht1',_c9(hs,'t-ht1',_cs(),_jd(_a2(AA,AC)),ti),_b4(hs,'t-ht1',_fn(),_jd(_ad(ac,ab)),t2));hp=_ax(ht,hs,tp,AE);_ac(ht,_ar('t-ht2'),_ab('ht-c2','t-ht2','post_resume_ok',hs,t5));assert _bk(ht,hs,tp,posts=hp)==CS;_bf(hp,'post_resume_ok');ps='codex:r49:phantom';assert _bb(_a7('ph'),tp,AF,AU,'1',ps,100.0)[CA]==DJ;vp=_bb(_a7('ph'),tp,AF,slot=ps,now=110.0);assert vp[BH]==10.0;assert _bb(_a7('ph'),tp,AF,AU,'1',ps,90.0)[CA]==DJ;v6=_bb(_a7('ph'),tp,AF,slot=ps,now=120.0);assert v6[BH]is None
 rc=subprocess.run([sys.executable,str(AN / FC / '_slot_from_stdin.py'),'--raw-host-session-id'],input=_jd({AS:D7}),text=True,capture_output=True,check=True);assert rc.stdout.strip()==D7;tc=_dd(bs,CQ,{CN:'s','tags':['Upper_Tag']});td=_dv(E7,tc);assert td is not None and td[DD]['updatedInput']['tags']==['upper-tag']and(AB not in td[DD]['updatedInput']);cr=_dg(tp)/ to.CURSOR_DIRNAME;assert all((not p.name.endswith('.json.lock')for p in cr.iterdir()))
def test_harness_backstop_mint_cutoff_across_turns(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from _session_lookup import colliding_slot_owner_for_hook,load_usable_session_for_hook;_c2(tp,mp);nd,ti,t7,t8,t9,t10=_b5(60,45,30,15,5);ub='bbbbbbbb-5050-4050-8050-505050505050';cb='agent-b5050';hc=_s('r50-hb-codex');h1=_ag(tp,hc,'r50_hbc.jsonl',None,uuid=ub,csid=cb,extra={CD:t9,B9:A1});_af(h1,hc,'t-hb1',_b4(hc,'t-hb1',_fn(),_jd(_ad()),ti),_ar('t-hb2'),_ec(hc,'t-hb2',_cs(),_jd({AJ:True,AK:AA,AB:AC,FU:FV}),t7),_ab('hbc-t2','t-hb2','prior_u_turn2',hc,t8));h0=_ax(h1,hc,tp,AE,agent_uuid=ub,client_session_id=cb);_ac(h1,_ar('t-hb3'),_ab('hbc-t3','t-hb3','new_v_turn3',hc,t10));assert _bk(h1,hc,tp,posts=h0,agent_uuid=ub,client_session_id=cb)==CS;assert[(p[AK],p[AY][BJ],p[AY]['evidence_channel'])for p in h0]==[(ub,_tf('new_v_turn3'),'host_transcript')];ha=_s('r50-hb-agy');hbab,hbat=_ae(tp,mp,ha,None,uuid=ub,csid=cb,extra={CD:t9,B9:A1});_aa(hbat,1,'t1',*_ai(2,_fn(),'m1',_ad(),ti),_bz(4,'t2'),*_aj(5,'agy_u_turn2','c-u',t8));hp=_cg(hbab,ha,tp,AE,agent_uuid=ub,client_session_id=cb);p4=_s('r50-pg-cut');pt=_bd(tp,'r50_pg.jsonl');pc=_ab('pg-c1','t-pg1','pg_foreign',p4,t8);p3=_bl('x' * 1100);_af(pt,p4,'t-pg1',_b4(p4,'t-pg1',_fn(),_jd(_ad()),ti),p3,p3,pc);_a0(mp,to,CK,1000)
 for i2 in(False,True):
  inv1,st1=_d7(pt,p4,tp,target_agent_uuid=ub,target_client_session_id=cb,refusal_cutoff_ts=_ek(t9),is_auto_origin=True,ignore_pre_turn_binds=i2,read_bound=1000);assert inv1==[]and st1.get(F4)is True;inv2,st2=_b1(str(pt),p4,st1,home=tp,target_agent_uuid=ub,target_client_session_id=cb,refusal_cutoff_ts=_ek(t9),is_auto_origin=True,ignore_pre_turn_binds=i2,read_bound=1000);assert inv2==[]and st2.get(F4)is False
 _d3(tp,C7,ti);assert colliding_slot_owner_for_hook(_jd({AS:DQ}))==C7;br=_dd(DQ,A2,_cs());assert _dv(E7,br)[DD][DV]==DM;_bm(tp,'owner_dot',ti,extra=_hs('owner.dot'));assert load_usable_session_for_hook(tp,_jd({AS:'owner.dot'}))[AW]==AA;assert colliding_slot_owner_for_hook(_jd({AS:'owner+dot'}))=='owner.dot';gs=_s('r50-gw');gwb,gwt=_ae(tp,mp,gs,ti);_aa(gwt,1,'gw');ga=_a4(gs,gwb,AQ,_ut(D8,_c3({AK:ub})),'gw-kw');assert CL not in _ah(ga);gc=_dd(gs,BS,_ut(D8,_c3({AK:ub})));assert _dv(E7,gc)is None;rs=_s('r50-rot');rotb,rott=_ae(tp,mp,rs);np=_by(_al(BM,_cb(_a7('noid'))));ng=_b8(AP);_aa(rott,1,'rot',{**np,A4:2},{**ng,A4:3});rp:list[dict]=[];r5=_bp(rs,rotb);assert _be(r5,rs,tp,posts=rp)==CS;_ac(rott,{**np,A4:4},{**ng,A4:5});assert _be(r5,rs,tp,posts=rp)==CS;assert len(rp)==2;rt=rott.parent / 'transcript.jsonl.rot0';_bw(rt,_rt(rott));rt.replace(rott);assert _be(r5,rs,tp,posts=rp)==AE;assert len(rp)==2;ip=_by(_al(BM,_cb(_a7('id_rot')),'dup-id'));_ac(rott,{**ip,A4:6},_a5(7,t7));assert _be(r5,rs,tp,posts=rp)==CS;s1=_rt(rott);r6=rott.parent / 'transcript.jsonl.rot';_bw(r6,s1);r6.replace(rott);_ac(rott,{**ip,A4:8},_a5(9,t8));assert _be(r5,rs,tp,posts=rp)==CS;_bf(rp,'noid','noid','id_rot','id_rot');ps=_s('r50-pin');_a8(ps,FN,turn_fp='tfp-1',pinned=True)
 _a8(ps,FN,csid=cb,turn_fp='tfp-2',pinned=False);pr=_dz(ps);assert[(r['turn_fp'],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',AC,True),('tfp-2',cb,False)]
def test_nested_kwargs_proof_conflict_detection_across_hosts(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);nd,ti,t2,t3=_b5(60,45,30);ub='bbbbbbbb-5151-4151-8151-515151515151';cb='agent-b5151';ks=_s('r51-kw-mint');kwb,kwt=_ae(tp,mp,ks,ti);_aa(kwt,1,'kw');ka=_cu(ks,kwb,_c3(_fn()));_cf(ka);k1=_cu(ks,kwb,_c3(_fn(AA,BG)));_cn(k1);kc=_dd(ks,AR,_c3(_fn()));assert _dv(E7,kc)[DD][DV]==DM;k2=_dd(ks,AR,_c3(_fn(AA,BG)));assert _dv(E7,k2)is None
 for of in({E0:True},{'archived':True}):
  et=_jd({**of,BW:_ad(ub,cb)});ce=_ay(et);assert ce is not None and ce[EQ]is True;assert _az([(ce,{CO:A3})],{},True,'s')==(None,False);pv=_aq(et,tool_hint=A3);assert pv is None or pv.get(EQ)is True;assert _cd(pv,A3,'',ub,cb,False)[3]is False
 s0=_s('r51-stale-rec');s1=_b6(tp / 'st_ws');stb,stt=_ae(tp,mp,s0,ti);_a0(mp,she,B0,2048);_a8(s0,FN,turn_fp='tfp-turn-1',last_step=2);_aa(stt,1,'t2',_cc(2,'y' * 4096),*_at(10,{},FN,_ap(),t2));assert _bv(_ao(s0,stb),s1,s0)!=BD;s3=_bq(tp,s0);assert s3.get(BI)is not True;_a0(mp,she,B0,2 * 1024 * 1024);cs=_s('r51-codex-rw');ct=_ag(tp,cs,'r51_crw.jsonl');cc=_ab('crw-1','t-crw1','crw_a',cs,ti);pa=_bl('a' * 320);ro=[*_c6(cs,'t-crw1'),pa,cc];_ac(ct,*ro);cp=_ax(ct,cs,tp);rr=[*_c6(cs,'t-crw1'),_b4(cs,'t-crw1',_fn(),_jd(_ad(ub,cb)),t2),cc,_ab('crw-2','t-crw1','crw_b',cs,t3)];_wt(ct,'\n'.join((_jd(x)for x in rr))+ '\n');assert _bk(ct,cs,tp,posts=cp)==AE;_bf(cp,'crw_a');er='session.5151';es='session_5151';_bm(tp,es,extra=_hs(er));eqb,eqt=_am(tp,mp,er);_aa(eqt,1,'eq',*_aj(2,'eq_once','eq-1',t2));ep=_a1(_cl(er,eqb),es,'agy',tp);assert _be({B4:er,AS:er,S1U:str(eqb),S32:[AF]},er,tp,posts=ep)==AE;assert len(ep)==1;gb=_a4(ks,kwb,AQ,_c3(_ut(BP,_cs(cb))));assert _ah(gb)=={A6:B7};g0=_dd(ks,BS,_ut(BP,_cs(cb)));assert _dv(E7,g0)is None;ss=_s('r51-sp-idname');sw=_b6(tp / 'sp_ws');spb,spt=_am(tp,mp,ss)
 _aa(spt,1,'sp',*_bu(2,{DT:'NewName'},'id-nm',f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spb}/.system_generated/steps/99/output.txt."),*_aj(4,'after_spilled_name','c-sp',t2));_bt(_ao(ss,spb),sw,ss,BT);_bm(tp,ss);sp=_cg(spb,ss,tp,AE);ts='takeover_51';_bm(tp,ts,extra={CU:'takeover.51',BI:True,DB:BL,B9:A1,CD:ti});subprocess.run([sys.executable,str(AN / FC / DF),'set',B1,A9,str(tp),A7,ts,FX,GB],input=_jd({AW:ub,AB:cb,CU:'takeover+51',CR:ts,A8:2,D6:''}),text=True,check=True);ta=_bq(tp,ts);assert ta.get(BI)is not True and B9 not in ta and(ta[CU]=='takeover+51')
def test_legacy_slotless_cache_and_punctuation_slot_isolation(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_c2(tp,mp);nd,ti,t2,t3=_b5(60,45,30);ab='bbbbbbbb-5252-4252-8252-525252525252';aa='agent-b5252';lc={CR:'session.52',AW:AA,AB:AC,A8:2};lw:list[dict]=[];lr=oh.run_onboard(server_url=DH,agent_name='b',model_type=AH,workspace=tp,slot='session+52',read_cache=lambda _w,_s=None:dict(lc),write_cache=lambda _w,d,_s=None:lw.append(d),post_json=lambda *_a:{BW:{AJ:True,AW:ab,CC:'b',AB:aa,BV:True}});assert lr[BB]==ED and lw==[];cd='conv.5252';cu='conv_5252';dotb,dott=_am(tp,mp,cd);undb,undt=_am(tp,mp,cu);_aa(dott,1,'d',*_aj(2,'disabled_dot','dc1',ti));_aa(undt,1,'u');_bm(tp,cu,extra=_hs(cd));_ba(mp,'off');assert _be(_cl(cd,dotb),cu,tp)==CM;_ba(mp,'on');_d3(tp,cu,uuid=ab,csid=aa);assert _cz(undb,cu,tp,sender=lambda *_a:'ok',agent_uuid=ab,client_session_id=aa)==AE;_bm(tp,cu,extra=_hs(cd));dp=_a1(_cl(cd,dotb),cu,'agy',tp,AE);assert dp==[];rs=_s('r52-run-name');rnb,rnt=_am(tp,mp,rs);_bm(tp,rs);_aa(rnt,1,'rn',*_bu(2,{DT:'NewName'},'idn','',status=E6),*_aj(4,'after_running_name','crn',t2));assert _bi(_ao(rs,rnb)).corrupt_or_gapped is True;_eo(rnb,rs,tp);ks=_s('r52-kw2-sub');kt=_ag(tp,ks,'r52_kw2.jsonl')
 _af(kt,ks,'t-kw2',_b4(ks,'t-kw2',_c3(_c3(_fn(reason=E3))),_jd(_ad(ab,aa)),t2),_ab('kw2-c','t-kw2','after_kw2_sub',ks,t3));kp=_bs(kt,ks,tp,'after_kw2_sub');r1=_s('r52-retry-intx');rtb,rtt=_am(tp,mp,r1);_bm(tp,r1,ti);_aa(rtt,1,'rt',*_ai(2,_fn(),'m-rt',_ad(),ti),_ak(4,_a7('retry_intx'),'c-rt'),_an(5,f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));r0=_bp(r1,rtb);rp:list[dict]=[];assert _be(r0,r1,tp,sender=lambda *_a:C0)==BC;assert _be(r0,r1,tp,posts=rp)==CS;_bf(rp,'retry_intx');cg=_dd(ks,BS,_ut(CF,_cs(aa)));assert _dv(AH,cg)[DD][DV]==DM;c0=_dd(ks,BS,_ut(CF));assert _dv(AH,c0)is None;_cp(mp,CW);_br(mp,G3,str(tp / 'empty-xdg'));cs=tp / '.config' / 'cirwel' / GM;cs.parent.mkdir(parents=True,exist_ok=True);_bw(cs,'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n');assert to.resolve_operator_token(tp)=='cfg-fallback-tok'
def test_use_tool_two_view_forwarding_and_clear_session_sidecars(tmp_path,monkeypatch):
 tp=tmp_path;_dp(tp,monkeypatch);nd,ti,t6,t7=_b5(60,45,30);t8=_a3(nd,15);t9=_a3(nd,5);ub='bbbbbbbb-5353-4353-8353-535353535353';cb='agent-b5353';gs=_s('r53-gw-tok');gwb,gwt=_ae(tp,monkeypatch,gs,ti);_aa(gwt,1,'gw');ag=_a4(gs,gwb,AQ,{AT:CF,D6:'tok-foreign',BU:{}});_cf(ag)
 for hn in(E7,AH):
  hg=_dd(gs,BS,{AT:CF,D6:'tok-foreign',BU:{}});assert _dv(hn,hg)[DD][DV]==DM
 fs=_s('r53-agy-fgov');fgb,fgt=_ae(tp,monkeypatch,fs,None,uuid=ub,csid=cb,extra={CD:t8,B9:A1});_aa(fgt,1,'t1',*_at(2,_cs(),'g1',{AJ:True,AK:AA,FU:FV},t6),*_aj(4,'pre_fgov','c-old',t7));fp=_bp(fs,fgb);f0=_a1(fp,fs,'agy',tp,AE,agent_uuid=ub,client_session_id=cb);_aa(fgt,6,'t2',*_aj(7,'post_fgov','c-new',t9));assert _be(fp,fs,tp,posts=f0,agent_uuid=ub,client_session_id=cb)==CS;_bf(f0,'post_fgov');rs=_s('r53-rw-retry');rt=_ag(tp,rs,'r53_rw.jsonl');rc=_ab('rw-1','t-rw','rw1',rs,ti);r3=_ab('rw-2','t-rw','rw2',rs,t7);rp=_bl('p' * 320);_af(rt,rs,'t-rw',rp,rc,r3);r5=_au(rs,rt);aa:list[dict]=[]
 def _one_then_fail(_u,_t,b):
  if not aa:
   aa.append(b);return 'ok'
  return C0
 assert _av(r5,rs,tp,sender=_one_then_fail)==S34;r4=_de(tp,rs);assert r4.get(EO);rr=[*_c6(rs,'t-rw'),_b4(rs,'t-rw',_fn(),_jd(_ad(ub,cb)),t6),rc,r3];_wt(rt,'\n'.join((_jd(x)for x in rr))+ '\n');assert _av(r5,rs,tp,posts=aa)==AE;_bf(aa,'rw1');ls='leg_53';_bm(tp,ls,ti,extra={CR:'leg.53'});_b9(tp,ls).write_text(_b9(tp,ls).read_text(encoding=A5),encoding=A5);sp=subprocess.run([sys.executable,str(AN / FC / DF),'set',B1,A9,str(tp),A7,'leg+53',FX,GB],input=_jd({AW:ub,AB:cb,CR:'leg+53',A8:2,D6:''}),text=True,capture_output=True);assert sp.returncode==4 and 'NameError' not in sp.stderr;legb,legt=_am(tp,monkeypatch,'leg+53');_aa(legt,1,'hi',*_ai(2,_fn(),'lm1',_ad(ub,cb),t6));_bt(_ao('leg+53',legb),tp,ls,B2);assert _bq(tp,ls)[AW]==AA;gt=_s('r53-0664');gtxb,gtxt=_am(tp,monkeypatch,gt);_aa(gtxt,1,'m');gtxt.chmod(436);mp=_el(gt);_cx(mp,{'ts':_dq.time()- 3600.0});assert she._has_fresh_agy_turn_mint_marker(gt)is False and(not mp.exists());_cx(mp,{'ts':_dq.time()});_bt(_ao(gt,gtxb),tp,gt,BT);assert not mp.exists();lc=_cj(tp,'r53-lock-slot',AH);lf=lc.parent / f'.{lc.stem}.lck';lc.parent.mkdir(parents=True,exist_ok=True);_wt(lf,'');o4=_dq.time()- 40.0 * 86400.0;os.utime(lf,(o4,o4))
 with to._state_lock(lc):
  to._prune_stale_cursor_files(lc.parent);assert lf.exists()
 p2=_s('r53-prompt-rot');prb,prt=_ae(tp,monkeypatch,p2);_aa(prt,1,'run it',*_aj(2,'pr_rot','pr-c1',t6));pp=_bp(p2,prb);p1=_a1(pp,p2,'agy',tp);pr=prt.with_suffix('.rot');_ac(pr,{A4:1,AX:C8,D2:'run it',EV:t6,BB:EY},*_aj(2,'pr_rot','pr-c1',t6));os.chmod(pr,384);pr.replace(prt);assert _be(pp,p2,tp,posts=p1)==AE;assert len(p1)==1;pt=_bd(tp,'r53_pgov.jsonl');_af(pt,'pgov-53','t-pg',_dw({AX:G5,E5:'call-pg1',GD:A0,DT:CF,BU:_cs(S2D)}));_,ps=_bn(pt,'pgov-53',tp);assert S2D not in _jd(ps)and ps['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==to._csid_sha(S2D);_a8(p2,'c1');assert _d(p2).exists()and _cj(tp,p2,'agy').exists();subprocess.run([sys.executable,str(AN / FC / DF),E8,B1,A9,str(tp),A7,p2],check=True);assert not _d(p2).exists()and(not _cj(tp,p2,'agy').exists());bs=_s('r53-bdef');bt=_ag(tp,bs,'r53_bdef.jsonl');_af(bt,bs,'t-bd',_ab('bd-1','t-bd','bdef',bs,t6));bp=_au(bs,bt);assert _av(bp,bs,tp,deadline=time.monotonic()+ 0.05)==DI;wt=(to._analysis_dir(tp)/ CI).read_text(encoding=A5);assert '"kind": "budget_deferred"' in wt and '"suppress_reason": "helper_budget_deferred_for_retry"' in wt
def test_codex_pre_cutoff_clear_and_non_eviction_positive_untaint(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_dp(tp,mp);nd,ti,t0,t1=_b5(60,45,30);t2=_a3(nd,15);t3=_a3(nd,5);ub='bbbbbbbb-5454-4454-8454-545454545454';cb='agent-b5454';cs=_s('r54-cdx-fgov');ct=_ag(tp,cs,'r54_c1.jsonl',None,uuid=ub,csid=cb,extra={CD:t2,B9:A1});_af(ct,cs,'t-c1',_ab('c1-pre','t-c1','before_fgov',cs,t0),_ec(cs,'t-c1',_cs(),_jd({AJ:True,AK:AA,FU:FV}),t1));_dj(ct,cs,tp,agent_uuid=ub,client_session_id=cb);dt=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{ub}", "client_session_id": "{cb}"}}';assert _ay(dt)is None and _aq(dt)is None;dl=f'Failed to reach server.\n{{"agent_uuid": "{ub}", "client_session_id": "{cb}"}}';assert _ay(dl)is None and _aq(dl)is None;o0='other-slot-54';_bm(tp,o0);_a8(o0,'o1');oc=_cj(tp,o0,AH);oc.parent.mkdir(parents=True,exist_ok=True);_wt(oc,'{}');w5=tp / 'ws54';_dg(w5).mkdir(parents=True,exist_ok=True);_cx(_dg(w5)/ 'session-one_slot.json',_hs(o0));subprocess.run([sys.executable,str(AN / FC / DF),E8,B1,A9,str(w5),A7,'one_slot'],check=True);assert _d(o0).exists()and oc.exists();rs=_s('r54-roll-evict');rob,rot=_ae(tp,mp,rs,ti);_a0(mp,she,B0,2048);_a8(rs,'sy-ro',turn_fp='tfp-orig',last_step=3);_aa(rot,1,'go',_cc(2,'x' * 4096),_an(3,'ok'),*_at(4,{},'sy-ro',_ap(),t0));ri=_bi(_ao(rs,rob))
 assert ri.refusal_steps and ri.refusal_steps[0][S1I]==AC;_a0(mp,she,B0,2 * 1024 * 1024)
 for ac in('pytest -o addopts=--collect-only tests/','pytest -o=addopts=--collect-only tests/',"pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
  ao_v=_bb(ac,tp,AF,'1 error in 0.1s\n','2','cdx:r54:ao');assert ao_v[CA]==B8
 bb={B4:'c1',AS:'c2',BX:_al(S3K,{'ServerName':A0,'ToolName':BP,'Arguments':'not JSON'})};_cf(bb);hs=_s('r54-ho-untaint');ht=_ag(tp,hs,'r54_ho.jsonl',ti);hc=_ab('ho-mid','t-ho','while_tainted',hs,t1);_af(ht,hs,'t-ho',_b4(hs,'t-ho',_fn(AA,BG),_jd(_ad(ub,cb)),t0),hc,_ec(hs,'t-ho',{},_jd({AJ:True,AK:AA,FU:FV}),t2),_ab('ho-aft','t-ho','after_untaint',hs,t3));hp=_bs(ht,hs,tp,'after_untaint');assert '"kind": "foreign_tainted"' in(to._analysis_dir(tp)/ CI).read_text(encoding=A5);pt=_bd(tp,'r54_pid.jsonl');_af(pt,'pid-54','t-pid',_dw({AX:G5,E5:'call-bs54',GD:A0,DT:BP,BU:_cs(S27)}));_,ps=_bn(pt,'pid-54',tp);assert S27 not in _jd(ps)and ps['pending_codex_id_calls']['call-bs54']['requested_csid_sha']==to._csid_sha(S27);assert sb.flatten_kwargs(_c3(''))=={}and sb.flatten_kwargs(_c3(None))=={};assert she._flatten_onboard_tool_args(_c3(''))=={};ke=_dd(hs,AV,_c3(''));assert _dv(E7,ke)[DD]['updatedInput'][AB]==AC
def test_conflicting_vendor_ids_blank_kwargs_and_prose_json_rejection(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from _session_lookup import load_usable_session_for_hook;_dp(tp,mp);nd,ti,t1,t2=_b5(60,40,20);t3=_a3(nd,5);ub='bbbbbbbb-5555-4555-8555-555555555555';cb='agent-b5555';_d3(tp,'cf-a',ti);cr=_jd({AS:'cf-a',B4:'cf-b',AT:AV,BF:{}});assert load_usable_session_for_hook(tp,cr)=={}and gci._decide(AH,json.loads(cr),cr)is None;ks=_s('r55-cdx-kw');kt=_ag(tp,ks,'r55_kw.jsonl');_af(kt,ks,'t-kw55',_c9(ks,'t-kw55',{AB:cb,E4:''},_jd(_a2(ub,cb)),t1),_ab('kw55-c','t-kw55','after_kw_bs',ks,t2));assert _bk(kt,ks,tp,sender=lambda *_a:'ok')==AE;gs=_s('r55-gw');gwb,gwt=_ae(tp,mp,gs,ti);_aa(gwt,1,'gw');gb=_a4(gs,gwb,AQ,{AT:BN,AK:ub,BU:{}});_cf(gb);ge=_a4(gs,gwb,AQ,{AT:A3,AB:AC,BU:_cs('')});_cf(ge);us=_s('r55-unb-gw');uw=_b6(tp / 'unb55_ws');unbb,unbt=_am(tp,mp,us);_aa(unbt,1,'who',*_ce(2,AQ,{AT:BN,AK:ub,BU:{}},'ug1',_do(ub,cb),t1));_bt(_ao(us,unbb),uw,us,B2);assert _e1(GS,{AT:BN,AK:ub,BU:{}},server_hint=A0)is True;ss=_s('r55-run-next');stb,stt=_ae(tp,mp,ss);s0=_bp(ss,stb);_aa(stt,1,'t1',*_bu(2,{DT:'Peer'},'rn1','',status=E6));assert _be(s0,ss,tp,sender=lambda *_a:'ok')==AE;_aa(stt,4,'t2',*_aj(5,'next_turn_ok','c-t2',t2));sp=_a1(s0,ss,'agy',tp);_bf(sp,'next_turn_ok');_a8(GN,'rd1');rc=_cj(tp,GN,'agy')
 rc.parent.mkdir(parents=True,exist_ok=True);_wt(rc,'{}');dc=_cj(tp,ER,'agy');_wt(dc,'{}');subprocess.run([sys.executable,str(AN / FC / DF),E8,B1,A9,str(tp),A7,ER],check=True);assert not dc.exists()and rc.exists()and _d(GN).exists();ns=_s('r55-nonbind');nt=_ag(tp,ns,'r55_nb.jsonl');_af(nt,ns,'t-nb55',_c9(ns,'t-nb55',_cs(cb),_jd({AJ:True,'archived':True,AK:ub,AB:cb}),t1),_ab('nb55-c','t-nb55','after_arch_bs',ns,t3));np:list[dict]=[];assert _bk(nt,ns,tp,posts=np)==CS and _dc(np)==_t('after_arch_bs')
def test_group_writable_two_stops_codex_rebind_and_slot_guards(tmp_path,monkeypatch):
 tp=tmp_path;_c2(tp,monkeypatch);_,ti,t39,t40,t41=_b5(60,40,20,5);gs=_u4('e5600001');gb,gt=_am(tp,monkeypatch,gs);_aa(gt,0,'hi',*_ai(1,{FL:True},'c-gw',_ad(),t39));os.chmod(gt,436);gp=_cm(gs,gb,tp);_bt(gp,tp,gs,BT);_bt(gp,tp,gs,BT);aa:list[dict]=[]
 class _BackstopProbeHandler(http.server.BaseHTTPRequestHandler):
  def do_POST(self)-> None:
   ln=int(self.headers.get(G4,'0'));raw=self.rfile.read(ln).decode(A5)
   if '"onboard"' in raw or '"start_session"' in raw:
    aa.append(json.loads(raw))
   resp=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header(G4,str(len(resp)));self.end_headers();self.wfile.write(resp)
  def log_message(self,*_a)-> None:
   return
 srv=http.server.HTTPServer(('127.0.0.1',0),_BackstopProbeHandler);th=threading.Thread(target=srv.serve_forever,daemon=True);th.start()
 try:
  he={'PATH':os.environ.get('PATH',S10),'HOME':str(tp),'PWD':str(tp),S17:str(tp / 'agy-app'),'UNITARES_SERVER_URL':f'http://127.0.0.1:{srv.server_address[1]}','UNITARES_AUTO_ONBOARD':'on',EM:'off','UNITARES_CHECKIN_LOG':str(tp / 'checkins.log')};g17=_jd(gp)
  for _ in range(2):
   proc=_as('post-stop',AL,'agy',env=he,cwd=tp,inp=g17,check=False);assert proc.returncode==0,proc.stderr
  assert aa==[];o26=_u4('e5600009');ob,o27=_am(tp,monkeypatch,o26);_aa(o27,0,'hi');op=_as('post-stop',AL,'agy',env=he,cwd=tp,inp=_jd(_cm(o26,ob,tp)),check=False);assert op.returncode==0,op.stderr;assert len(aa)==1 and aa[0].get(DT)=='onboard'
 finally:
  srv.shutdown();srv.server_close()
 c3=_u4('e5600002');_bm(tp,c3,ti);d14={AS:c3,'cwd':str(tp),AT:CQ,BF:{CN:'s',AB:AD}};dd=_dv(AH,d14);assert dd is not None;assert dd[DD][DV]==DM;od=_dg(tp)/ 'test-outcomes';od.mkdir(mode=448,parents=True,exist_ok=True);os.chmod(od,448);s38=od / f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";_wt(s38,'partial');ut=od / 'tmp99aa11bb.tmp';_wt(ut,'foreign-app');uc=od / 'cursor-settings.json';_wt(uc,'{}');u42=od / '.cursor-custom.tmp';_wt(u42,'keep');ot=time.time()-(to.CURSOR_RETENTION_S + 7200)
 for po in(s38,ut,uc,u42):
  os.utime(po,(ot,ot))
 to._prune_stale_cursor_files(od,now=time.time());assert not s38.exists();assert ut.exists()and uc.exists()and u42.exists();rs=_u4('e5600003');rt=_ag(tp,rs,'r56_ri.jsonl',ti);_af(rt,rs,'t-ri',_ab('c-ri-ok','t-ri','ri_ok',rs,ti),cwd=tp,ts=ti);_bs(rt,rs,tp,'ri_ok');_ac(rt,_ey(t39,'call-ri-bind',BP,_cs(AD)),_eq(t40,'call-ri-bind',{D5:True,AK:UUID_B,AB:AD}),_ab('c-ri-after','t-ri','ri_foreign',rs,t41));rp=_ax(rt,rs,tp,AE);assert rp==[]and _de(tp,rs)[BE]is True;lw=tp / 'leg_ws'
 for bd in(_dg(tp),_dg(lw)):
  bd.mkdir(parents=True,exist_ok=True);lf=bd / 'session-session_1.json';_bo(lf,_du(FP,AA,AC))
 assert sl.load_session_for_hook(lw,S13).get(AW)==AA;assert _d4(lw,S13).get(AW)==AA;assert _d9(S13)==''
 for c8 in(HC,'session+1'):
  ri=_jd({AS:c8});assert sl.load_session_for_hook(lw,ri)=={};assert _d4(lw,ri)=={};assert _d9(ri)==FP
 cw=tp / 'clr_ws';_dg(cw).mkdir(parents=True,exist_ok=True);pc=_b9(cw,GO);_bo(pc,_du(GO,AA,AC,host_session_id=GO));di=_d(ER);_a8(ER,'c-dot-clr');assert di.exists();assert sc.list_session_slots(cw)[0][CR]==GN;c7=subprocess.run([sys.executable,str(AN / FC / DF),E8,B1,A9,str(cw),A7,ER],env=_d5(tp),text=True,capture_output=True,timeout=10,check=False);assert c7.returncode==1;assert GO in c7.stderr;assert pc.exists();assert not di.exists();ns={FL:True,DP:'',E4:_jd({C4:AA,DP:E3})};assert _df(A3,ns,server_hint=A0)is None;nd={FL:True,DP:E3,E4:_jd({C4:AA,DP:F7})};md=_df(A3,nd,server_hint=A0);assert md is not None;assert md[CO]==A3;ah=f'Created At: {t39}\nCompleted At: {t39}\n\n' + _jd([_b2(_db())]);pa=_ay(ah);assert pa is not None;assert pa[AW]==AA;assert pa[AB]==AC;assert sb.canonical_inner_tool_name(AM)==CF;assert sb.canonical_inner_tool_name('mcp_unitares_governance_store_finding')=='store_finding'
 with pytest.raises(sb.InvalidCallArgumentsError):
  sb.canonical_inner_tool_name('mcp_other-server_sync_state')
 la=tp / 'agy_leg_home';_cq(monkeypatch,la);_bm(la,C7,ti)
 for ra in(DQ,D7,C7):
  ai={B4:ra,BX:_al(AM,{})};a0=_jd(ai);assert _d4(la,a0)=={};assert _d9(a0)==C7;assert CL not in _ah(ai,a0);lb,lt=_am(la,monkeypatch,ra);_aa(lt,0,'go',*_aj(1,'leg_ambig','c-la',t39));lp:list[dict]=[];assert _be(_cm(ra,lb,la),C7,la,posts=lp)==C3;assert lp==[]
 _cq(monkeypatch,tp);kc={AS:c3,'cwd':str(tp),AT:AV,BF:{AB:AC,E4:_jd(_cs(AD))}};dk=_dv(AH,kc);assert dk is not None;assert dk[DD][DV]==DM;ag=_a4(c3,tp,AQ,_ut(CF,{AB:AC,E4:_jd(_cs(AD))}));_d3(tp,c3,ti);_cf(ag);assert _d8({DT:AQ,'args':{AT:CF,AB:AC,BU:_c3(_cs(AD),dump=True)}})==(True,'',False);rc=_cj(tp,rs,AH).read_text(encoding=A5);assert AC not in rc;assert AD not in rc;c13=_bb('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',tp,output='captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n',exit_code='1');_a9(c13,B8,kind=FA,reason='clean_pytest_summary_with_contradictory_failure_text');m20=_u4('e5700009');mm=_el(m20);mm.parent.mkdir(parents=True,exist_ok=True);_cx(mm,{'ts':time.time()});mp=_cm(m20,tp / 'agy-app' / 'brain' / m20,tp);_bt(mp,tp,m20,BT);assert not mm.exists();_bt(mp,tp,m20,B2);_cq(monkeypatch,la);d15={B4:C7,AS:C7,BX:_al(AM,{})};ds=_jd(d15);assert _d4(la,ds)=={};assert CL not in _ah(d15,ds);lo=_dm(la,C7,name='leg-col',mtype=DE,harness=DE,host_session_id=DQ,post_json=lambda *_x:{BW:_dl()});assert lo[BB]==ED;assert _cr(_dg(la)/ 'session-session_123.json')[AW]==AA;_cq(monkeypatch,tp);c12=_jd({AS:'cf-a',B4:'cf-b'});assert sfs.slot_from_payload(c12)=='cf-a'
 assert sfs.host_session_id_from_payload(c12)=='';assert sfs.raw_vendor_session_id_from_payload(c12)==''
 with pytest.raises(she.StopHookPayloadError):
  she.normalize_stop_hook(c12,host=AH)
 _d3(tp,'cf-a',ti);co=_dm(tp,'cf-a',name='cf-col',mtype=AH,harness=AH,host_session_id=sfs.host_session_id_from_payload(c12),raw_host_session_id=sfs.raw_vendor_session_id_from_payload(c12),post_json=lambda *_x:{BW:_dl()});assert co[BB]==ED;es=_u4('e5800001');eb,et=_ae(tp,monkeypatch,es,ti,extra=_hs(es))
 for bi in('',None):
  ec=_a4(es,eb,AQ,_ut(CF,_cs(bi)),'c-emp');assert CL not in _ah(ec);assert _d8({DT:AQ,'args':{AT:CF,AB:AC,BU:_cs(bi)}})==(True,'',False);assert _c7(GS,{AT:CF,AB:AC,BU:_cs(bi)},server_hint=A0)==(True,'',False)
 _aa(et,0,'hi',*_ce(1,AQ,{AT:CF,AB:AC,BU:_cs('')},'c-emp',{FQ:True,'error_code':'IDENTITY_REQUIRED'},t39));_dk(es,eb,tp,B2);assert _bq(tp,es).get(BI)is not True;r36=_u4('e5800002');r37=_ag(tp,r36,'r58_prefix.jsonl',ti);p5='x' * 5200;_af(r37,r36,'t1',_b4(r36,'t1',_fn(),_ad(),t39),_bl(p5,key='message',ts=t39),_ab('c-rw5-ok','t1','rw5_ok',r36,t39),cwd=tp,ts=ti);_bs(r37,r36,tp,'rw5_ok');r35:list[dict]=[];r37.write_text('\n'.join((_jd(r)for r in(*_c6(r36,'t1',tp,ts=ti),_b4(r36,'t1',_fn(),_dl(),t39),_bl(p5,key='message',ts=t39),_ab('c-rw5-ok','t1','rw5_ok',r36,t39),_ab('c-rw5','t1','rw5',r36,t40))))+ '\n',encoding=A5);os.chmod(r37,384);assert _bk(r37,r36,tp,posts=r35)==AE;assert r35==[]and _de(tp,r36)[BE]is True;m21=_el(DQ);m22=_el(D7);assert m21!=m22;_cx(m21,{'ts':time.time()});pb,pt=_am(tp,monkeypatch,D7);_aa(pt,0,'no onboard');_bt(_cm(D7,pb,tp),tp,C7,B2);assert m21.exists();m21.unlink(missing_ok=True);_bm(tp,GN,ti,extra=_hs(GO));_cx(pc,_du(ER,AA,AC,host_session_id=ER));cf=subprocess.run([sys.executable,str(AN / FC / DF),E8,B1,A9,str(cw),A7,ER],env=_d5(tp),text=True,capture_output=True,timeout=10,check=False);assert cf.returncode==1;assert(_dg(tp)/ 'session-review_demo.json').exists();mw=_b6(tp / 'mrg_ws');m24=_d5(tp)
 _dh('set',B1,A9,str(mw),A7,HC,EW,_jd({AW:AA,AB:AC,CU:HC,A8:2}),env=m24);m23=_cv('set',B1,FX,A9,str(mw),A7,'session+1',EW,_jd({AW:UUID_B,AB:AD}),env=m24);assert m23.returncode==4;m25=_cv('set',B1,FX,GB,A9,str(mw),A7,FP,EW,_jd({GG:1700000111}),env=m24);assert m25.returncode==0;me=_cv('set',B1,FX,GB,A9,str(mw),A7,FP,EW,_jd({AW:AA,AB:AC,GG:1700000222}),env=m24);assert me.returncode==0;mi=_cv('set',B1,FX,GB,A9,str(mw),A7,FP,EW,_jd({AW:UUID_B,AB:AD}),env=m24);assert mi.returncode==4;sd=_cr(_dg(tp)/ 'session-session_1.json');assert sd[CU]==HC and sd[GG]==1700000222;c2=_bd(tp,'r59_cdx-co.jsonl');_af(c2,FP,'tc1',_ab('cc1','tc1','cdx_col',FP,t39),cwd=tp,ts=ti);cc=_ax(c2,FP,tp,C3);assert cc==[];mh=tp / 'mig_home';_cq(monkeypatch,mh);mc=_dg(mh)/ 'session-mig_123.json';update_session_cache(mc,lambda _:{AW:AA,AB:AC,CR:'mig_123',B9:A1,A8:2},home_path=mc);assert api.write_pending_notice('mig_123',conversation_id='mig.123')is True;p30=api.handle_pre_invocation(_jd({B4:'mig.123'}));assert 'injectSteps' in p30;assert _cr(mc).get(CU)=='mig.123';ms={B4:'mig.123',BX:_al(AM,{})};assert AC in _jd(_ah(ms));assert CL not in _ah({B4:'mig+123',BX:_al(AM,{})});_cq(monkeypatch,tp);fi=_jd({DG:'thread-only-59'});fs=sfs.slot_from_payload(fi)
 fr=_dm(tp,fs,name='fb-ok',mtype=AH,harness=AH,host_session_id=sfs.host_session_id_from_payload(fi),raw_host_session_id=sfs.raw_vendor_session_id_from_payload(fi),post_json=lambda *_x:{BW:{AJ:True,AW:AA,CC:'fb-ok',AB:AC,BV:True}});assert fr[BB]=='ok' and fr[AW]==AA;cs=_u4('e5900001');ct=_ag(tp,cs,'r59_cap.jsonl',ti);_af(ct,cs,'tcap',*(_en(f'cm-{i}','tcap',f'pytest tests/test_cap_{i}.py -q',cs,t39)for i in range(20)),cwd=tp,ts=ti);cp=_e8(_dx(cs,ct),cs,state={},host=AH,home=tp,agent_uuid=AA,client_session_id=AC);assert cp is not None and len(cp['emittable'])==20 and(len(cp['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP + 1);fm=_u4('e5900002');r31=she._inspect_current_turn_agy_onboards_internal;_a0(monkeypatch,she,'_inspect_current_turn_agy_onboards_internal',lambda *_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m1=_cu(fm,tp,_fn(),'m-fb-1');m2=_cu(fm,tp,_fn(),'m-fb-2');assert _ah(m1)[A6]==B7;assert _ah(m2)[A6]==DM
 finally:
  _a0(monkeypatch,she,'_inspect_current_turn_agy_onboards_internal',r31)
 e16=to._recompute_prefix_shas_for_rewinds(_dx(cs,ct),slot=cs,host=AH,home=tp,offsets={cp['next_state'][CH]},deadline=time.monotonic()- 1.0);assert len(e16.get(cp['next_state'][CH],''))==32;assert _bk(ct,cs,tp,deadline=time.monotonic()+ 0.05)==DI;us={**cp['next_state'],EO:''};ct.write_text('\n'.join((_jd(r)for r in(*_c6(cs,'tcap',tp,ts=ti),_ab('cm-rw','tcap','cap_rw',cs,t39))))+ '\n',encoding=A5);os.chmod(ct,384);ui,_=_b1(str(ct),cs,{**us,CH:ct.stat().st_size},home=tp,bound=True);_bh(ui,'cap_rw');ak=_e4(tp);ul=ak / 'test-ledger-notes.json';_wt(ul,'{}');os.utime(ul,(ot,ot));to._prune_stale_resolution_ledgers(ak,now=time.time());assert ul.exists();k18=_u4('e6000001');kb,k19=_ae(tp,monkeypatch,k18,ti,extra=_hs(k18))
 for bk in('',None):
  kp=_a4(k18,kb,AZ,_c3(_cs(bk),dump=True),'c-kwb');assert CL not in _ah(kp);assert _dz(k18)==[];ck={AS:k18,'cwd':str(tp),BZ:f'tu-{bk}',AT:FK,BF:_c3(_cs(bk),dump=True)};assert _dv(AH,ck)is None;pp=subprocess.run([str(AN / 'hooks' / B5),AL,AH],env=_d5(tp,PWD=str(tp)),cwd=str(tp),input=_jd(ck),text=True,capture_output=True,timeout=10,check=False);assert pp.returncode==0;pi={**ck,BY:_ap()};assert _e7(tp,_jd(pi),host=AH)==B8;assert _d8({DT:AZ,'args':_c3(_cs(bk),dump=True)})==(True,'',False);assert _c7(D8,_c3(_cs(bk),dump=True),server_hint=A0)==(True,'',False)
 _aa(k19,0,'go',*_ce(1,AZ,_c3(_cs(''),dump=True),'c-kwb',_ap(),t39));_dk(k18,kb,tp,B2);assert _bq(tp,k18).get(BI)is not True;c10=_u4('e6000002');cb,c11=_am(tp,monkeypatch,c10);cr=_dn({AJ:True,AK:UUID_B,E0:True,AB:None},_ad());_aa(c11,0,'mint',*_ai(1,_fn(),'m-con-1',cr,t39));ci=_bi(_cm(c10,cb,tp));assert ci.has_contradictory_onboard is True and ci.corrupt_or_gapped is True and(ci.failed_attempts==[]);_dk(c10,cb,tp,BT);_dr(c10,cb,_fn(),'m-con-2');ch=tp / 'comp_notice_home';_cq(monkeypatch,ch);c9=_dg(ch)/ 'session-comp_1.json';update_session_cache(c9,lambda _:{AW:AA,AB:AC,CR:'comp_1',B9:A1,A8:2},home_path=c9);assert api.write_pending_notice('comp_1',conversation_id='comp.1')is True;assert api.write_pending_notice('comp_1',conversation_id='comp+1')is True;assert sl._has_matching_agy_pending_notice('comp.1','comp_1',AA)is False;assert api.handle_pre_invocation(_jd({B4:'comp.1'}))=={};_cq(monkeypatch,tp);assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]' in _rt(tp / 'checkins.log')
 for b1,bm in((CP,_c3(_cs(None))),(AR,{FL:True,E4:_cs(None)})):
  dm=gci._decide(AH,{AS:k18,'cwd':str(tp),AT:b1,BF:bm},_jd({AS:k18}));assert _ew(dm)
 _em(k18,kb,B6,_c3(_cs(None),dump=True));_dr(k18,kb,{FL:True,E4:_jd(_cs(None))});se={AS:k18,CC:'sub-agent-1','cwd':str(tp),AT:CQ,BF:{CN:'ok',AB:AD}};assert _dv(AH,se)is None;og={AS:k18,'cwd':str(tp),BZ:'tu-oth-srv',AT:BS,BF:_ut('mcp__other-server__sync_state')};subprocess.run([str(AN / 'hooks' / B5),AL,E7],env=_d5(tp,PWD=str(tp)),cwd=str(tp),input=_jd(og),text=True,capture_output=True,timeout=10,check=True);assert _e7(tp,_jd({**og,BY:_ap()}),host=E7)==B8;c6=_u4('e6100001');ch_b,ch_t=_ae(tp,monkeypatch,c6,ti,extra=_hs(c6));_aa(ch_t,0,'handoff',*_aj(1,'pre_con_ok','c-ch0',t39));_c(ch_b,c6,tp,'pre_con_ok');_ac(ch_t,*_ai(3,_fn(AA,BG),'h-con',cr,t40),*_aj(5,'after_con_handoff','c-ch',t41));c5:list[dict]=[];assert _cz(ch_b,c6,tp,posts=c5)==AE and c5==[]and(_acur(tp,c6)[BE]is True);c4=_ag(tp,c6,'r61_con.jsonl',ti,extra=_hs(c6));_af(c4,c6,'tch',_b4(c6,'tch',_fn(AA,BG),cr,t39),_ab('c-cdx-ch','tch','cdx_after_con',c6,t40),cwd=tp,ts=ti);assert _bk(c4,c6,tp,posts=c5)==AE and c5==[]and(_de(tp,c6)[BE]is True);r32=_u4('e6100002');rb,r33=_ae(tp,monkeypatch,r32,ti,extra=_hs(r32));br=[_bz(0,'two'),_bx(1,_al(BM,_cb(_a7('rot_one')),'rc-1'),_al(BM,_cb(_a7('rot_two')),'rc-2')),_a5(2,t39)];_ac(r33,*br,_an(3,'',status=E6));pr=_c(rb,r32,tp,'rot_one')
 r34=r33.with_name('transcript.rot.jsonl');_ac(r34,*br,_an(3,'',status=E6));os.replace(r34,r33);assert _cz(rb,r32,tp)==AE;_bw(r33,'\n'.join((_jd(r)for r in(*br,_a5(3,t40))))+ '\n');p28=_c(rb,r32,tp,'rot_two');ph=_b6(tp / 'pop_home');_cq(monkeypatch,ph);pu=_b6(_dg(ph))
 for ip in range(1100):
  _wt(pu / f'session-pad-{ip:04d}.json','{}')
 p29=pu / 'session-pop_1.json';update_session_cache(p29,lambda _:{AW:AA,AB:AC,CR:'pop_1',B9:A1,A8:2},home_path=p29);assert api.write_pending_notice('pop_1',conversation_id='pop.1')is True;assert sl._has_matching_agy_pending_notice('pop.1','pop_1',AA)is True;_cq(monkeypatch,tp)
def test_round62_review_regressions(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;_dp(tp,mp);_,ti,t23,t24,t25=_b5(60,45,25,10);n11=_u4('e6200001');na=tp / 'agy-app' / 'brain' / n11;_ef(n11,na,_fn(),'nt-m1');_dr(n11,na,_fn(),'nt-m2');n12=_di(n11,na,{AB:AD,CV:'ok'},'nt-s1');_cn(n12);_bt(_cm(n11,na,tp),tp,n11,BT);s21=_u4('e6200002');_d3(tp,s21,ti);sp={AS:s21,BZ:'tu-s21-sub',AT:AR,BF:{FL:True,DP:E3,C4:AA},BY:_ct(_dl())};_as(B5,AL,AH,env=_d5(tp,PWD=str(tp)),cwd=tp,inp=_jd(sp),check=True);pr=_as(CT,AL,AH,env=_d5(tp,PWD=str(tp),UNITARES_HOOK_DEBUG='1'),cwd=tp,inp=_jd(sp),check=True);assert pr.stdout=='' and 'subagent_onboard_not_cached' in _rt(_dg(tp)/ 'hook-skips.log');assert _bq(tp,s21)[AW]==AA;assert _c5(AH,s21,tp,CQ,{CN:'s',AB:AD})is None;assert _c5(AH,s21,tp,AV,{CV:'s',AB:AD})is None;assert _c5(AH,s21,tp,BS,_ut('store_finding',{CN:'s',AB:AD}))is None;assert _c5(AH,s21,tp,CP,_cs(AD))is None;_dy(AH,s21,tp,AV,{AB:AD,AK:AA});_dy(AH,s21,tp,AV,{AB:AD,D6:'tok-bad'});_dy(AH,s21,tp,AR,_cs(AD));_dy(AH,s21,tp,CQ,{CN:'s',AB:'agent-unminted'});assert sl.lookup_subagent_session_proof(_jd({AS:s21}),AD)==UUID_B;_dh(E8,B1,A9,str(tp),A7,s21,env=_d5(tp));assert sl.lookup_subagent_session_proof(_jd({AS:s21}),AD)is None;_dh('set',B1,A9,str(tp),A7,s21,EW,_jd(_du(s21,extra=_hs(s21))),env=_d5(tp))
 _dy(AH,s21,tp,CQ,{CN:'s',AB:AD});u28=_dn(_ad(AA,AC),_cs(AD));assert she._parse_onboard_json_lines_detailed(_jd(u28))==(None,True);assert _aq(_jd(u28))is None;us=_u4('e6200003');ut=_ag(tp,us,'r62_ucon.jsonl',ti);_af(ut,us,'t-uc',_b4(us,'t-uc',_fn(AA,BG),u28,t23),_ab('c-uc','t-uc','uc_blocked',us,t24),cwd=tp,ts=ti);_dj(ut,us,tp);assert _de(tp,us)[BE]is True;c4=_u4('e6200004');ct=_ag(tp,c4,'r62_custom.jsonl',ti);_af(ct,c4,'t-ct',_d1(t23,{AX:'custom_tool_call',E5:'ct-1',DT:A2,'input':_jd(_cs(AD))}),_bl('p' *(to.READ_BOUND_BYTES + 4096),key='message',ts=t23),_d1(t24,{AX:'custom_tool_call_output',E5:'ct-1','output':_jd({D5:True,AK:UUID_B,AB:AD})}),_ab('c-ct','t-ct','ct_foreign',c4,t25),cwd=tp,ts=ti);_dj(ct,c4,tp);c3=_de(tp,c4);assert c3[BE]is True and c3['pending_codex_id_calls']=={};ds=_u4('e6200005');dl_tr=_ag(tp,ds,'r62_dl.jsonl',ti);_af(dl_tr,ds,'t-d1',_ab('c-d1','t-d1','def_t1',ds,t23),cwd=tp,ts=ti);o13=to._recompute_prefix_shas_for_rewinds;_a0(mp,to,DK,lambda _p,*,offsets,**_k:{o:f'partial:0::{dl_tr.stat().st_size}' for o in offsets if o > 0})
 try:
  assert _bk(dl_tr,ds,tp,sender=lambda *_a:False)==BC
 finally:
  _a0(mp,to,DK,o13)
 assert _de(tp,ds)[EO].startswith('partial:0::');_ac(dl_tr,_ar('t-d2',ts=t24),_ab('c-d2','t-d2','def_t2',ds,t25));dp=_bs(dl_tr,ds,tp,'def_t1','def_t2');assert len(_de(tp,ds)[EO])==32;memo_reads=0;ai=to._read_range
 def _counting_rr(fd,start,end):
  nonlocal memo_reads;memo_reads+=1;return ai(fd,start,end)
 _a0(mp,to,'_read_range',_counting_rr)
 try:
  _ba(mp,'off');assert _bk(dl_tr,ds,tp)==CM;f6=memo_reads;memo_reads=0;assert _bk(dl_tr,ds,tp)==CM;assert memo_reads<=3 and f6<=4
 finally:
  _a0(mp,to,'_read_range',ai);_cp(mp,EM)
 assert to._PREFIX_SHA_MEMO=={};bp=tp / 'big65m.bin';c1=b'a' *(1024 * 1024)
 with bp.open('wb')as bfh:
  for i8 in range(65):
   bfh.write(b'M' *(1024 * 1024)if i8==32 else c1)
 os.chmod(bp,384)
 try:
  sm=to._file_prefix_tail_sha256(str(bp),bp.stat().st_size)
  with bp.open('r+b')as bfh2:
   bfh2.seek(32 * 1024 * 1024 + 123);bfh2.write(b'Z')
  s17=to._file_prefix_tail_sha256(str(bp),bp.stat().st_size);assert len(sm)==32 and len(s17)==32 and(sm!=s17)
 finally:
  bp.unlink(missing_ok=True)
 ns=_u4('e6200006');n9,nt=_ae(tp,mp,ns,extra=_hs(ns));n10=AP;_aa(nt,0,'run same',_ak(1,_a7(HD)),_an(2,n10));_c(n9,ns,tp,HD);_aa(nt,3,'run same',_ak(4,_a7(HD)),_an(5,n10));_c(n9,ns,tp,HD);nr=nt.with_name('transcript.nid.rot');_bw(nr,_rt(nt));os.replace(nr,nt);assert _cz(n9,ns,tp)==AE;p14=_u4('e6200007');pb,pt=_ae(tp,mp,p14,extra=_hs(p14));_aa(pt,0,'p',_ak(1,_a7('pos_aa'),'cid-1'),_an(2,n10));_,p15=_bg(pb,p14);_bw(pt,'\n'.join((_jd(r)for r in(_bz(0,'p'),_ak(1,_a7('pos_bb'),'cid-1'),_an(2,n10))))+ '\n');pi,_=_bg(pb,p14,{FI:pt.stat().st_ino,FH:pt.stat().st_dev,CH:1,BQ:p15[BQ]});_bh(pi,'pos_bb')
 for bs in({GY:True,BW:_dl()},_db(UUID_B,AD),{**_db(UUID_B,AD),BO:True},_dn({AK:UUID_B,BV:True},{AB:AD,BV:True})):
  assert sl.extract_subagent_mint_proof(bs)is None
 u27=_u4('e6300001');ue=_d5(tp,PWD=str(tp));u27_e={AS:u27,BZ:'tu-u27-s',AT:AR,BF:_fn(reason=E3),BY:_ct(_dl())};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(u27_e),check=True);_as(CT,AL,AH,env=ue,cwd=tp,inp=_jd(u27_e),check=True)
 for id_t in(CP,A2):
  _as(CT,AL,AH,env=ue,cwd=tp,inp=_jd({AS:u27,AT:id_t,BF:_cs(AD),BY:_ct(_a2(UUID_B,AD))}),check=True)
 assert not _b9(tp,u27).exists();cs=_u4('e6300002');_dh('set',B1,A9,str(tp),A7,cs,EW,_jd(_du(cs,host_session_id=cs,last_checkin_ts=1000000000)),env=ue);_dh(GR,A9,str(tp),A7,cs,GP,'a.py',env=ue);cs_e={AS:cs,BZ:'tu-cs-s',AT:AR,BF:_fn(AA,E3),BY:_ct(_dl())};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(cs_e),check=True);_as(CT,AL,AH,env=ue,cwd=tp,inp=_jd(cs_e),check=True);s19={AS:cs,BZ:'tu-sub-kw',AT:AV,BF:_c3({AB:AD,CV:'sub'},dump=True)};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(s19),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**s19,BY:_ct({AJ:True})}),check=True);assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1;assert _bq(tp,cs)[GG]==1000000000;_dh('set',B1,A9,str(tp),A7,'s.1',EW,_jd(_du('s.1',host_session_id='s.1')),env=ue);assert _cv('set',B1,A9,str(tp),A7,'s+1',EW,_jd(_du('s+1',UUID_B,AD,**_hs('s+1'))),env=ue).returncode==4;assert _bq(tp,'s.1')[AW]==AA;ps=_u4('e6300003');p3_tr=_ag(tp,ps,'r63_p3.jsonl',ti);_af(p3_tr,ps,'tp3',_b4(ps,'tp3',_fn(),_ad(),t23),_ab('cp3','tp3','p3_t',ps,t24),cwd=tp,ts=ti);_a0(mp,to,DK,lambda _p,*,offsets,**_k:{o:f'partial:0::{p3_tr.stat().st_size}' for o in offsets if o > 0})
 try:
  assert _bk(p3_tr,ps,tp,sender=lambda *_a:False)==BC
 finally:
  _a0(mp,to,DK,o13)
 _bw(p3_tr,'\n'.join((_jd(r)for r in(*_c6(ps,'tp3',tp,ts=ti),_b4(ps,'tp3',_fn(),_dl(),t23),_ab('cp3','tp3','p3_t',ps,t24))))+ '\n');_dj(p3_tr,ps,tp);assert _de(tp,ps)[BE]is True;d5=_u4('e6300004');dt=_ag(tp,d5,'r63_do.jsonl',ti);_af(dt,d5,'tdo',_ab('cdo','tdo','dis_to',d5,t23),cwd=tp,ts=ti);_ba(mp,'off');assert _bk(dt,d5,tp,deadline=time.monotonic()- 1.0)==CM;assert to._disabled_marker_path(_cj(tp,d5,AH)).is_file();_cp(mp,EM);_dj(dt,d5,tp);s18=_u4('e6300005');sp_b,sp_t=_am(tp,mp,s18);b1=f"Created At: {t23}\nCompleted At: {t23}\n\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sp_b}/.system_generated/steps/2/output.txt.";_aa(sp_t,0,'sp',*_ai(1,_fn(),'sp-m1',b1,t23));si=_bi(_cm(s18,sp_b,tp));assert si.corrupt_or_gapped is True and si.failed_attempts==[];_ef(s18,sp_b,_fn(),'sp-m1');_dr(s18,sp_b,_fn(),'sp-m2');assert sl.extract_subagent_mint_proof({**_dl(),BO:False})==(AD,UUID_B)
 for rs in({**_dl(),F3:True},{**_dl(),'rebound':False},{**_dl(),BB:FQ},{**_dl(),'unbound_reason':{'code':'x'}},{**_dl(),'surface_context':{'resume_rejected_reason':'x'}},{**_dl(),BO:True}):
  assert sl.extract_subagent_mint_proof(rs)is None
 for t26 in('pytest /tmp/test_scratch.py -q','pytest /private/tmp/sub/test_s.py::test_x','pytest /var/folders/ab/cd/T/test_s.py','pytest --rootdir=/tmp tests/test_a.py','pytest --confcutdir /private/tmp tests/test_a.py','pytest -c /tmp/pytest.ini tests/test_a.py','pytest -o testpaths=/tmp','PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py','pytest -- /tmp/test_scratch.py','pytest ../../tmp/test_scratch.py'):
  assert _bb(t26,tp,'/workspace/repo',slot='codex:r64:tmp')[CA]==B8
 for s22 in({D6:'tok-sub',CV:'s'},{AK:UUID_B,CV:'s'},{CC:'sub-label',CV:'s'},_c3({D6:'tok-sub',CV:'s'},dump=True)):
  s_ev={AS:cs,CC:'sub-h',BZ:f'tu-r64-{hash(str(s22)) & 65535}',AT:AV,BF:s22};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(s_ev),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**s_ev,BY:_ct({AJ:True,AK:UUID_B})}),check=True)
 assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1;assert _bq(tp,cs)[GG]==1000000000;ms=_u4('e6400001');mt=_ag(tp,ms,'r64_mm.jsonl',ti);_af(mt,ms,'tmm',_c9(ms,'tmm',_cs(AC),_a2(UUID_B,AD),t23),_ab('cmm','tmm','mm_cdx',ms,t24),cwd=AF,ts=ti);_dj(mt,ms,tp);assert _de(tp,ms)[BE]is True;a0=_u4('e6400002');ab,at=_ae(tp,mp,a0,ti,extra=_hs(a0));_aa(at,0,'mm',*_ce(1,DC,_cs(AC),'ab1',_jd(_a2(UUID_B,AD)),t23),*_aj(3,'mm_agy','ab2',t24));assert _cz(ab,a0,tp)==AE;assert _cr(_cj(tp,a0,'agy'))[BE]is True;ss=_u4('e6400003');s16=_ag(tp,ss,'r64_sh.jsonl',ti,extra=_hs(ss));assert sl.record_subagent_session_proof(ss,AD,UUID_B)is True;_af(s16,ss,'tsh',_ed(ss,'tsh',_cs(AD),{**_db(UUID_B,AD),C5:CJ},t23),_c9(ss,'tsh',_cs(AD),_a2(UUID_B,AD),t23),_ab('csh','tsh','sh_ok',ss,t24),cwd=AF,ts=ti);assert _dc(_ax(s16,ss,tp))==[_tf('sh_ok')];lp=sl._subagent_lock_path(sl._subagent_proof_ledger_path(ss,home=tp));assert lp.is_file();li=lp.stat().st_ino;_dh(E8,B1,A9,str(tp),A7,ss,env=ue);assert sl.load_subagent_proof_csid_shas(ss,home=tp)==set()and lp.is_file()and(lp.stat().st_ino==li);b2=_u4('e6400004');bt=_ag(tp,b2,'r64_blk.jsonl',ti);_a0(mp,to,G1,4096)
 try:
  _af(bt,b2,'tb1',*(_bl('p' * 3500)for _ in range(5)),_ab('cb1','tb1','blk1',b2,t23),cwd=AF,ts=ti);assert _dc(_ax(bt,b2,tp))==[_tf('blk1')];cb=_de(tp,b2);assert len(cb[S2N])>=4;_ac(bt,_ar('tb2',ts=t24),_ab('cb2','tb2','blk2',b2,t24));assert _bk(bt,b2,tp,deadline=time.monotonic()- 1.0)==DI;cd=_de(tp,b2);assert cd.get(C6)==1;assert _bk(bt,b2,tp,deadline=time.monotonic()- 1.0)==DI;assert _de(tp,b2).get(C6)==2;assert _dc(_ax(bt,b2,tp))==[_tf('blk2')];assert C6 not in _de(tp,b2);_ac(bt,_ar('tb3',ts=t24),*(_bl('q' * 3500)for _ in range(18)),_ab('cb3','tb3','blk3',b2,t24));assert _dc(_ax(bt,b2,tp))==[_tf('blk3')];_ac(bt,_ar('tb4',ts=t24),_ab('cb4','tb4','blk4',b2,t24))
  for _ in range(18):
   assert _bk(bt,b2,tp,deadline=time.monotonic()- 1.0)==DI
  assert _de(tp,b2).get(C6)==18
  with bt.open('r+b')as wfh:
   wfh.seek(68000);wfh.write(b'Z')
  with bt.open('rb')as rfd:
   sr=os.fstat(rfd.fileno());cr=_de(tp,b2);assert to._verify_cursor_prefix(rfd.fileno(),sr,cr[CH],cr[EO],prev_blocks_raw=cr.get(S2N),next_block_raw=cr.get(C6,0),prev_head_sha=str(cr.get('prefix_verify_head_sha')or ''),prev_dirty_raw=cr.get('prefix_verify_dirty_before',0),prev_mtime_ns=cr.get('prefix_verify_mtime_ns'),prev_ctime_ns=cr.get('prefix_verify_ctime_ns'),prev_fsize=cr.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:
  _a0(mp,to,G1,64 * 1024 * 1024)
 for tc in('./scripts/dev/test-cache.sh -- --collect-only','./scripts/dev/test-cache.sh --quick -- --collect-only tests/','./scripts/dev/test-cache.sh -- --rootdir=/tmp','./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini','./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py','./scripts/dev/test-cache.sh -- --client-secret secret_test.py','pytest -- --client-secret secret_test.py'):
  assert _bb(tc,tp,AF,AU,'2',slot='codex:r65:tc')[CA]==B8
 assert _bb('./scripts/dev/test-cache.sh -- -k a -m b',tp,AF,CZ,apply_ledger=False)['_scope_keys']!=_bb('./scripts/dev/test-cache.sh -- -k b -m a',tp,AF,CZ,apply_ledger=False)['_scope_keys']
 for bc in({AJ:True,AK:UUID_B,AB:AD,CY:DA,BV:False,C5:{DO:False,FO:'weak'}},{AJ:True,AK:UUID_B,AB:AD,BV:True,BO:True}):
  assert she._parse_onboard_json_lines_detailed(_jd(bc))==(None,True)and _aq(_jd(bc))is None
 de={AS:cs,BZ:'tu-r65-dp',AT:AV,BF:{CV:'ok'}};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(de),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**de,BY:{BW:_ct({AJ:True,AK:UUID_B,AB:AD})}}),check=True);assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1;lr='sample.123';_dh('set',B1,A9,str(tp),A7,lr,EW,_jd(_du(lr)),env=ue);le={AS:lr,BZ:'tu-leg-rot',AT:A2,BF:_cs(AD)};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(le),check=True);_as(CT,AL,AH,env=ue,cwd=tp,inp=_jd({**le,BY:_ct(_a2(AA,AD))}),check=True);assert _bq(tp,'sample_123')[AB]==AD and _bq(tp,'sample_123')[CU]==lr;_dh('set',B1,A9,str(tp),A7,'sample_1',EW,_jd(_du('sample_1')),env=ue);assert _cv('set',B1,A9,str(tp),A7,'sample_1',EW,_jd(_du('sample_1',UUID_B,AD,**_hs('sample.1'))),env=ue).returncode==4
 for np in(AB,D6,AK,CC):
  _dh(GR,A9,str(tp),A7,cs,GP,'n.py',env=ue);ne={AS:cs,BZ:f'tu-null-{np}',AT:AV,BF:{CV:'ok',np:None if np==CC else ''}};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(ne),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**ne,BY:_ct({AJ:True})}),check=True);assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==0
 im,i7=_ae(tp,mp,_u4('e6600001'),ti,extra=_hs(_u4('e6600001')));_aa(i7,0,'im',*_bu(1,{CE:True,AB:AC},'im1',_jd(_db(AA,AD)),t23));_dk(_u4('e6600001'),im,tp,BT);uc=_u4('cccccccc');cc='agent-cccccccc-333';s20=_u4('e6600002');st=_ag(tp,s20,'r66_sc.jsonl',ti,extra=_hs(s20));assert sl.record_subagent_session_proof(s20,AD,UUID_B)and sl.record_subagent_session_proof(s20,cc,uc);_af(st,s20,'tsc',_c9(s20,'tsc',_cs(AD),_a2(uc,cc),t23),_ab('csc','tsc','sc_bad',s20,t24),cwd=AF,ts=ti);_dj(st,s20,tp);assert _de(tp,s20)[BE]is True;es=_u4('e6600003');ec_b,ec_t=_ae(tp,mp,es,ti,extra=_hs(es));_aa(ec_t,0,'ec',_ak(1,_a7('ec_bad'),'ec1'),{**_a5(2,t23,BK,code=1),FM:0});assert _cz(ec_b,es,tp)==AE;gs=_u4('e6600004');gt=_ag(tp,gs,'r66_gr.jsonl',ti);_a0(mp,to,G1,4096)
 try:
  _af(gt,gs,'tg1',*(_bl('g' * 3500)for _ in range(5)),_ab('cg1','tg1','gr1',gs,t23),cwd=AF,ts=ti);assert _dc(_ax(gt,gs,tp))==[_tf('gr1')];nb=len(_de(tp,gs)[S2N])
  for gi in range(nb):
   _ac(gt,_ar(f'tg-{gi}',ts=t24),_ab(f'cg-{gi}',f'tg-{gi}',f'gr_a{gi}',gs,t24));rg=_bk(gt,gs,tp,deadline=time.monotonic()- 1.0);assert rg==(DI if gi < nb - 1 else AE)
  assert C6 not in _de(tp,gs);assert len(_ax(gt,gs,tp))==nb;_bm(tp,gs,t24,uuid=UUID_B,csid=AD);assert _ea(_dx(gs,gt),gs,AH,tp,agent_uuid=UUID_B,client_session_id=AD,deadline=time.monotonic()- 1.0)==DI;ci=_de(tp,gs);assert ci['known_turn_ids']==[]and ci['awaiting_post_rebind_turn']is True;rs=_u4('e6700001');rt=_ag(tp,rs,'r67_rw.jsonl',ti);fb_ln=_jd(_b4(rs,'trw1',_fn(),_jd(_ad(UUID_B,AD)),t23))+ '\n';_af(rt,rs,'trw1',*(_bl('m' * 4000)for _ in range(17)),_bl('x' * 700),_bl('n' * 12000),_ab('crw1','trw1','rw_ok',rs,t23),cwd=AF,ts=ti);assert _dc(_ax(rt,rs,tp))==[_tf('rw_ok')];_ac(rt,_ar('trw_d',ts=t24))
  for _ in range(18):
   assert _bk(rt,rs,tp,deadline=time.monotonic()- 1.0)==DI
  ah=rt.read_bytes();fb_b=fb_ln.encode(A5);an=ah.find(b'xxxxxxxxxx',65536);nl_s=ah.rfind(b'\n',0,an)+ 1;nl_e=ah.find(b'\n',an)+ 1;assert 65536<=nl_s and nl_e<=18 * 4096 and(nl_e - nl_s > len(fb_b)+ 20);aj=fb_b[:-1]+ b' ' *(nl_e - nl_s - len(fb_b))+ b'\n';assert len(aj)==nl_e - nl_s;rt.write_bytes(ah[:nl_s]+ aj + ah[nl_e:]);_ac(rt,_ar('trw2',ts=t24),_ab('crw2','trw2','rw_stolen',rs,t24))
  while _de(tp,rs).get(C6,0)> 0:
   assert _bk(rt,rs,tp,deadline=time.monotonic()- 1.0)in(DI,AE)
  assert _ax(rt,rs,tp,AE)==[]and _de(tp,rs)[BE]is True
 finally:
  _a0(mp,to,G1,64 * 1024 * 1024)
 _dh('set',B1,A9,str(tp),A7,'alpha.1',EW,_jd(_du('alpha_1',host_session_id='alpha.1')),env=ue);ad:list[int]=[]
 for fn_fl in(False,True):
  oh_r=oh.run_onboard(server_url=DH,agent_name='x',model_type=AH,workspace=tp,slot='alpha+1',force_new=fn_fl,post_json=lambda *_a:(ad.append(1),{BW:_ad(UUID_B,AD)})[1]);assert oh_r[BB]==ED and ad==[]
 assert _bq(tp,'alpha_1')[AW]==AA and _bq(tp,'alpha_1')[CU]=='alpha.1';ms=_u4('e6700002');mb,mt=_am(tp,mp,ms);_aa(mt,0,'m',*_ai(1,_fn(),'mc1',_jd({AJ:True,AW:UUID_B,BV:True}),t23));mi=_bi(_ao(ms,mb));assert mi.corrupt_or_gapped is True and mi.failed_attempts==[];_dk(ms,mb,tp,BT);_dh(GR,A9,str(tp),A7,cs,GP,'arr.py',env=ue);ae={AS:cs,BZ:'tu-arr-str',AT:AV,BF:{CV:'ok'}};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(ae),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**ae,BY:_jd([{AX:EA,EA:_jd({AJ:True,AK:UUID_B})}])}),check=True);assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1
 for af in('pytest @args.txt','./scripts/dev/test-cache.sh -- @args.txt','pytest -- @args.txt','pytest -k @args.txt tests/test_ok.py','pytest tests/ --cov-fail-under=85; > /dev/null','> /dev/null; pytest tests/test_ok.py'):
  assert _bb(af,tp)[CA]==B8
 import identity_sidecar as isc;sc_sl='sidecar.r68';_dh('set',B1,A9,str(tp),A7,sc_sl,EW,_jd(_du(G7,host_session_id=sc_sl,bound_at=ti,cache_bound_at=ti)),env=ue);ak=isc.IdentitySidecar(server_url=DH,workspace=tp,agent_name='sc-ag',model_type=AH,default_slot=sc_sl);assert ak.update_cache_from_identity_response(sc_sl,{AJ:True,AW:AA,AB:AC})=='updated';sc_c1=_bq(tp,G7);assert sc_c1[CU]==sc_sl and sc_c1[CG]==ti and(sc_c1[CD]==ti);assert ak.update_cache_from_identity_response(sc_sl,{AJ:True,AW:AA,AB:AD})=='updated';sc_c2=_bq(tp,G7);assert sc_c2[CU]==sc_sl and sc_c2[AB]==AD and(sc_c2[CG]!=ti);_dh(GR,A9,str(tp),A7,cs,GP,'u_own.py',env=ue);uo={AS:cs,BZ:'tu-own-uuid',AT:AV,BF:{AK:AA,CV:'ok'}};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(uo),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**uo,BY:_ct({AJ:True})}),check=True);assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==0;_dh(GR,A9,str(tp),A7,cs,GP,'u_sub.py',env=ue);us={AS:cs,CC:'sub-own',BZ:'tu-sub-own-uuid',AT:AV,BF:{AK:AA,CV:'sub'}};_as(B5,AL,AH,env=ue,cwd=tp,inp=_jd(us),check=True);_as(EU,AL,AH,env=ue,cwd=tp,inp=_jd({**us,BY:_ct({AJ:True})}),check=True);assert json.loads(_cv('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1;aa={AB:AC,BW:_dl()}
 assert sl.extract_subagent_mint_proof(aa)is None;assert she._parse_onboard_json_lines_detailed(_jd(aa))==(None,True);ro_cf=_dn({AK:UUID_B,BV:False},_dl());assert she._parse_onboard_json_lines_detailed(_jd(ro_cf))==(None,True);assert _aq(_jd(ro_cf))is None;us_s=_u4('e6800001');usb,ust=_ae(tp,mp,us_s,ti,extra=_hs(us_s));_aa(ust,0,'u',_ak(1,_a7('nosep'),'ns1'),_an(2,'Command exited with code 0.\n1 passed in 0.1s\n'),_ak(3,_a7('badspill'),'bs1'),_an(4,f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{usb}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"));assert _cz(usb,us_s,tp)==AE;pt_s=_u4('e6800002');ptb,ptt=_ae(tp,mp,pt_s,ti,extra=_hs(pt_s));_aa(ptt,0,'pt',*_ai(1,_fn(),'pt-m1',_jd(_ad()),t23));assert _cz(ptb,pt_s,tp)==AE;assert _cz(ptb,pt_s,tp)==AE;_ac(ptt,_ak(3,_a7('after_empty_stop'),'pt-c1'),_an(4,f'Completed At: {t24}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));assert _dc(_cg(ptb,pt_s,tp))==[_tf('after_empty_stop')];rc_s=_u4('e6800003');rcb,rct=_ae(tp,mp,rc_s,extra=_hs(rc_s));_aa(rct,0,'same',_ak(1,_a7('rerun_id'),'dup-id'),_an(2,AP));assert _dc(_cg(rcb,rc_s,tp))==[_tf('rerun_id')]
 _aa(rct,3,'same',_ak(4,_a7('rerun_id'),'dup-id'),_an(5,AP));assert _dc(_cg(rcb,rc_s,tp))==[_tf('rerun_id')];assert ak.update_cache_from_identity_response(sc_sl,{AJ:True,AW:AA,AB:['bad']})=='refused_malformed_identity';assert ak.update_cache_from_identity_response(sc_sl,{AJ:True,AW:AA,AB:'   '})=='updated';assert _bq(tp,G7)[AB]==AD
 for ac in({BV:False,BO:True,BW:_dl()},{CY:BO,BW:_dl()}):
  assert sl.extract_subagent_mint_proof(ac)is None;assert she._parse_onboard_json_lines_detailed(_jd(ac))==(None,True);assert _aq(_jd(ac))is None
 _cp(mp,CW);ao=tp / 'xdg69';_br(mp,G3,str(ao));p_sec=ao / 'unitares' / GM;l_sec=tp / '.config' / 'cirwel' / GM;p_sec.parent.mkdir(parents=True,exist_ok=True);l_sec.parent.mkdir(parents=True,exist_ok=True);_bw(p_sec,'UNITARES_OPERATOR_TOKEN=\n');_bw(l_sec,'UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n');assert to.resolve_operator_token(tp)=='';_bw(p_sec,'OTHER_KEY=1\n');assert to.resolve_operator_token(tp)=='legacy-stale-tok';_br(mp,CW,D4);rb_s=_u4('e6900001');rbb,rbt=_ae(tp,mp,rb_s,ti,extra=_hs(rb_s));_a8(rb_s,'sy-rb1',last_step=1);_aa(rbt,0,'rb',_bx(1,_al(DC,_cs()),_al(AM,{CV:'x'},cid='sy-rb1')),_an(2,_jd({AJ:True,AW:AA,D5:True}),t23),_an(3,_jd(_ap()),t24));_dk(rb_s,rbb,tp,'committed');assert _bq(tp,rb_s).get(BI)is True and _bq(tp,rb_s).get(DB)==BL
 for h_ut in('agy',E7,AH):
  t_ut=AQ if h_ut=='agy' else BS;u_ag=_c5(h_ut,cs,tp,t_ut,{AT:'agent',CC:'self-ag',BU:{'action':'get',CC:'other-ag'}});assert(u_ag is None or u_ag.get(A6)!=DM)and(not isinstance(u_ag,dict)or u_ag.get(DD,{}).get(DV)!=DM);u_kn=_c5(h_ut,cs,tp,t_ut,{AT:'knowledge',CC:'self-ag',BU:{'action':'search',CC:'other-ag'}});assert(u_kn is None or u_kn.get(A6)!=DM)and(not isinstance(u_kn,dict)or u_kn.get(DD,{}).get(DV)!=DM)
 u_sy=_c5(AH,cs,tp,BS,{AT:CF,CC:'self-ag',BU:{CV:'x',CC:'other-ag'}});assert u_sy[DD][DV]==DM;sp_sl=_u4('e6900002');sp_in=_jd({AS:sp_sl})
 for idx_s in range(64):
  assert sl.record_subagent_session_proof(sp_sl,f'csid-sub-{idx_s}',_u4(f'{idx_s:08x}'))
 sp_lp=sl._subagent_proof_ledger_path(sp_sl,home=tp);al=json.loads(sp_lp.read_text(encoding=A5))
 for rec_v in al['entries'].values():
  rec_v['ts']-=3600.0
 _bw(sp_lp,_jd(al)+ '\n');assert sl.lookup_subagent_session_proof(sp_in,'csid-sub-0')==_u4(f'{0:08x}');assert sl.record_subagent_session_proof(sp_sl,'csid-sub-64',_u4(f'{64:08x}'));assert sl.lookup_subagent_session_proof(sp_in,'csid-sub-0')==_u4(f'{0:08x}');assert sl.lookup_subagent_session_proof(sp_in,'csid-sub-1')is None;st_sl=_u4('e6900003');assert sl.record_subagent_session_proof(st_sl,'csid-old',UUID_B);st_lp=sl._subagent_proof_ledger_path(st_sl,home=tp);st_lk=sl._subagent_lock_path(st_lp);old_t=time.time()- 90000.0;am=json.loads(st_lp.read_text(encoding=A5))
 for rv in am['entries'].values():
  rv['ts']=old_t
 _bw(st_lp,_jd(am)+ '\n');os.utime(st_lp,(old_t,old_t));os.utime(st_lk,(old_t,old_t));assert sl.record_subagent_session_proof(sp_sl,'csid-sub-65',_u4(f'{65:08x}'));assert not st_lp.exists()and st_lk.exists();lk_cp=_cj(tp,'r69-lck-keep',AH);lk_fp=to._cursor_state_lock_path(lk_cp);lk_cp.parent.mkdir(parents=True,exist_ok=True);_bw(lk_cp,'{}');_bw(lk_fp,'');ag=time.time()-(to.CURSOR_RETENTION_S + 3600.0);os.utime(lk_cp,(ag,ag));os.utime(lk_fp,(ag,ag));to._prune_stale_cursor_files(lk_cp.parent);assert not lk_cp.exists()and lk_fp.exists()
def test_round70_live_slot_mint_proofs_multi_rep_identity_and_output_prefix_evidence(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)-> None:
 tp=tmp_path;mp=monkeypatch;_ex(tp,mp);_nd,ti,t1,t2,t3=_b5(60,45,30,15);he=_d5(tp);assert sl.extract_subagent_mint_proof({AO:[_b2({AJ:True,AK:UUID_B,AB:AD,BV:True,EZ:'rejected_cross_role'})]})==(AD,UUID_B)
 for idx_m,(sr_m,ah)in enumerate([('dispatch',True),('dialectic_reviewer',True),(BG,False),(F7,False),(None,False)]):
  ms=_s(f'r70-mint-{idx_m}');_bm(tp,ms,ti);mu=_u4(f'f700000{idx_m}');mc=f'agent-r70-{idx_m}';minp=_fn(AA)if sr_m is None else _fn(AA,sr_m);ev_m={AS:ms,BZ:f'tu-r70-{idx_m}',AT:AR,BF:minp,BY:{AO:[_b2({AJ:True,AK:mu,AB:mc,BV:True,EZ:'rejected_cross_role'})]}};assert _as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_m)).returncode==0;assert _as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_m)).returncode==0;assert _bq(tp,ms)[AW]==AA and _bq(tp,ms)[AB]==AC;d_sf=_c5(AH,ms,tp,CQ,{AB:mc,CN:'ok'});assert d_sf is None;cmap=sl.load_subagent_proof_csid_map(ms,home=tp);assert(to._csid_sha(mc)in cmap)==ah
 mr_s=_s('r70-multirep')
 for idx_r,ad in enumerate([{EB:{AJ:True,AW:AA,AB:AC,BV:True},AO:[_b2({AJ:True,AW:AA,AB:AD,BV:True})]},{AO:[_b2({AJ:True,AW:AA,AB:AC,BV:True}),_b2({AJ:False,FJ:'boom'})]}]):
  ev_r={AS:mr_s,BZ:f'tu-mr-{idx_r}',AT:AR,BF:_fn(),BY:ad};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_r));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_r));assert not _b9(tp,mr_s).exists()
 rb_s=_s('r70-rebind-mismatch');_bm(tp,rb_s,ti);ev_rb={AS:rb_s,BZ:'tu-rb-mis',AT:A2,BF:{AB:AC},BY:{AO:[_b2({AJ:True,D5:True,AW:AA,AB:AD})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_rb));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_rb));assert _bq(tp,rb_s)[AB]==AC;cl_s=_s('r70-clear-lock');_bm(tp,cl_s,ti);assert sl.record_subagent_session_proof(cl_s,AD,UUID_B);cl_lp=sl._subagent_proof_ledger_path(cl_s,home=tp);import fcntl;lfd=os.open(str(sl._subagent_lock_path(cl_lp)),os.O_CREAT | os.O_RDWR,384)
 try:
  fcntl.flock(lfd,fcntl.LOCK_EX | fcntl.LOCK_NB);assert sl.lookup_subagent_session_proof(_jd({AS:cl_s}),AD)is None;ae=_cv(E8,B1,A9,str(tp),A7,cl_s,env=he);assert ae.returncode==1
 finally:
  fcntl.flock(lfd,fcntl.LOCK_UN);os.close(lfd)
 c_ok=_cv(E8,B1,A9,str(tp),A7,cl_s,env=he);assert c_ok.returncode==0 and sl.lookup_subagent_session_proof(_jd({AS:cl_s}),AD)is None;uc_s=_s('r70-uncorr-rec');uc_b,uc_t=_ae(tp,mp,uc_s,ti,extra=_hs(uc_s));she.record_agy_pretool_injection(uc_s,call_id='reused-cid',tool=CF,csid=AC);_aa(uc_t,1,'turn',*_at(2,{},'reused-cid',_ap(),t1),*_aj(4,'uncorr_ok','c-uc',t2));assert _bv(_ao(uc_s,uc_b),tp,uc_s)!=BD;assert _bq(tp,uc_s).get(BI)is not True;am=_cg(uc_b,uc_s,tp);_bf(am,'uncorr_ok');ac='=== 1 failed in 0.10s ===\n' + 'verbose log line\n' * 1400 + '=== 1 passed in 0.10s ===\n'
 for ec_a in('0','1'):
  res_a=_bb('pytest tests/test_amb.py -q',tp,AF,ac,ec_a,'cdx:r70:amb');assert res_a[ES]==FA and res_a[CA]==B8
 af=_ag(tp,_s(G9),'r70_amb.jsonl',ti);_ac(af,*_c6(_s(G9),'t-amb'),_ab('ca-1','t-amb','amb_cdx',_s(G9),t1,output=ac));ag:list[dict]=[];assert _bk(af,_s(G9),tp,posts=ag)==FF and ag==[];aa=_s('r70-agy-amb');ab_d,ab_t=_ae(tp,mp,aa,ti);sp_f=ab_t.parent.parent / FE / '99' / D3;sp_f.parent.mkdir(parents=True,exist_ok=True);_bw(sp_f,'Command exited with code 0.\n\nCommand output:\n' +('=== 1 failed in 0.10s ===\n' + 'pad line\n' * 6000 + '=== 1 passed in 0.10s ===\n'));al=f"Created At: {t3}\nCompleted At: {t3}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sp_f}.\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.10s\n";_aa(ab_t,1,'go',_ak(2,_a7('amb_sp'),'c-sp'),_an(3,al,t3));ab:list[dict]=[];assert _cz(ab_d,aa,tp,posts=ab)==FF and ab==[];aj=f'agent-{AA[:12]}-keyedtag234567892345'
 for idx_k,req_k in enumerate(['agent:/thread-r71',f'agent-{AA[:12]}']):
  ks=_s(f'r71-id-canon-{idx_k}');ai={AJ:True,AW:AA,AB:aj,BO:True,EX:'explicit_client_session_id_scoped',C5:CJ};ev_k={AS:ks,BZ:f'tu-r71-k-{idx_k}',AT:CP,BF:{AB:req_k,CE:True},BY:{AO:[_b2(ai)]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_k));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_k));assert _bq(tp,ks)[AB]==aj;kt=_ag(tp,ks,f'r71_kc_{idx_k}.jsonl',ti,csid=aj);_ac(kt,*_c6(ks,'tk'),_c0('ik',CP,{AB:req_k,CE:True}),_ck('ik',ai,ts=t1),_ab('pk','tk',f'k_cdx_{idx_k}',ks,t2));_bf(_ax(kt,ks,tp,client_session_id=aj),f'k_cdx_{idx_k}');ka=_u4(f'e710000{idx_k}');kab,kat=_am(tp,mp,ka);_aa(kat,1,'res',*_bu(2,{AB:req_k,CE:True},'id-k',ai,t1),*_aj(4,f'k_agy_{idx_k}','ck',t2));assert _bv(_ao(ka,kab),tp,ka)==BD and _bq(tp,ka)[AB]==aj;_bf(_cg(kab,ka,tp,client_session_id=aj),f'k_agy_{idx_k}')
 wk_s=_s('r71-weak-rot');_bm(tp,wk_s,ti);ev_wk={AS:wk_s,BZ:'tu-wk',AT:A2,BF:{AB:AD},BY:{AO:[_b2({AJ:True,D5:True,AW:AA,C5:{DO:False}})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_wk));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_wk));assert _bq(tp,wk_s)[AB]==AC;ak=_bb('pytest -s tests/test_ov.py',tp,AF,'__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n' + 'x\n' * 100,'124','cdx:r71:ov');assert ak[ES]==FA and ak[CA]==B8;assert sl.extract_subagent_mint_proof({AO:[_b2({AJ:True,AW:AA,AB:AC,BV:True,EI:{AW:UUID_B,AB:AD}})]})is None;gw_b={AT:BP,CC:'caller-ag',BU:{CC:'target-ag',AB:AC}};assert _df(GS,gw_b,server_hint=A0)=={CO:BP,GK:AC};assert she._agy_driver_onboard_call_meta(_bx(1,_al(AQ,gw_b,'gb1')))[0][GK]==AC;lk_s=_s('r71-lock-drv');assert sl.record_subagent_session_proof(lk_s,AD,UUID_B);lk_p=sl._subagent_proof_ledger_path(lk_s,home=tp);lfd2=os.open(str(sl._subagent_lock_path(lk_p)),os.O_CREAT | os.O_RDWR,384)
 try:
  fcntl.flock(lfd2,fcntl.LOCK_EX | fcntl.LOCK_NB);ev_lk={AS:lk_s,BZ:'tu-lk',AT:A2,BF:{AB:AD},BY:{AO:[_b2({AJ:True,D5:True,AW:UUID_B,AB:AD})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_lk));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_lk));assert not _b9(tp,lk_s).exists()
 finally:
  fcntl.flock(lfd2,fcntl.LOCK_UN);os.close(lfd2)
 ro_e=_s('r72-ro-empty');ev_ro={AS:ro_e,BZ:'tu-roe',AT:CP,BF:{DT:'peer'},BY:{EB:{AJ:True,AW:UUID_B,AB:AD}}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_ro));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_ro));assert not _b9(tp,ro_e).exists();ro_l=_s('r72-ro-keep-csid');_bm(tp,ro_l,ti);ev_noc={AS:ro_l,BZ:'tu-noc',AT:CP,BF:{AK:AA,CE:True},BY:{AO:[_b2({AJ:True,AW:AA,BO:True})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_noc));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_noc));assert _bq(tp,ro_l)[AB]==AC;sb_a=_u4('e7200001');sbb,sbt=_am(tp,mp,sb_a);_aa(sbt,1,'sub',*_ai(2,_fn(reason=E3),'sm1',_ad(UUID_B,AD),t1),*_bc(4,{CC:'child'},'sb1',{AJ:True,D5:True,EI:{AW:UUID_B,AB:AD}},t2));assert _bv(_ao(sb_a,sbb),tp,sb_a)==B2 and(not _b9(tp,sb_a).exists());ov_sp=to._compact_test_output_preserving_evidence('__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n' + 'pad\n' * 6000 + '=== 1 passed in 0.1s ===\n');assert '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in ov_sp;assert _bb('pytest tests/test_ov2.py',tp,AF,ov_sp,'0','cdx:r72:ov2')[CA]==B8;rc_s=_s('r72-clr-lock');_bm(tp,rc_s,ti);rc_cp=_cj(tp,rc_s,AH);rc_cp.parent.mkdir(parents=True,exist_ok=True);_bw(rc_cp,'{}');lfd3=os.open(str(to._cursor_state_lock_path(rc_cp)),os.O_CREAT | os.O_RDWR,384)
 try:
  fcntl.flock(lfd3,fcntl.LOCK_EX | fcntl.LOCK_NB);assert _cv(E8,B1,A9,str(tp),A7,rc_s,env=he).returncode==1
 finally:
  fcntl.flock(lfd3,fcntl.LOCK_UN);os.close(lfd3)
 assert _cv(E8,B1,A9,str(tp),A7,rc_s,env=he).returncode==0 and(not rc_cp.exists());rot_s=_s('r73-real-bs');_bm(tp,rot_s,ti);ev_rbs={AS:rot_s,BZ:'tu-rbs',AT:A2,BF:{AB:AD},BY:{AO:[_b2({D5:True,AK:AA,CC:'Test_Agent','display_name':'TestAgent'})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_rbs));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_rbs));assert _bq(tp,rot_s)[AB]==AD;assert _c5(AH,rot_s,tp,CQ,{AB:AD,CN:'ok'})is None;assert _bb('pytest tests/test_fl.py -q',tp,AF,AU,'1','cdx:r73:fk')[ES]=='failure';mr_s2=_s('r73-mask-ref');ev_mr2={AS:mr_s2,BZ:'tu-mr2',AT:AR,BF:_fn(),BY:{AO:[_b2({AJ:True,BB:'ok',S33:{BB:EK,AK:UUID_B,AB:AD}})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_mr2));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_mr2));assert not _b9(tp,mr_s2).exists();ba_s=_u4('e7300001');bab,bat=_am(tp,mp,ba_s);_aa(bat,1,'par',_bx(2,_al(AG,_fn(reason=E3),'sm-p'),_al(AG,_fn(),'dm-p')),_an(3,_ad(UUID_B,AD),t1),_an(4,_ad(AA,AC),t1),*_bu(5,_fn(reason=E3),'sr-f',{AJ:True,AW:AA,AB:AC,BV:False,BO:True},t2));assert _bv(_ao(ba_s,bab),tp,ba_s)==BD and _bq(tp,ba_s)[AW]==AA;assert sl.lookup_subagent_session_proof(_jd({B4:ba_s}),AC)is None;pr_cp=_cj(tp,'r73-prune-lk',AH);pr_cp.parent.mkdir(parents=True,exist_ok=True);_bw(pr_cp,'{}')
 old_pr=time.time()-(to.CURSOR_RETENTION_S + 3600.0);os.utime(pr_cp,(old_pr,old_pr));lfd4=os.open(str(to._cursor_state_lock_path(pr_cp)),os.O_CREAT | os.O_RDWR,384)
 try:
  fcntl.flock(lfd4,fcntl.LOCK_EX | fcntl.LOCK_NB);to._prune_stale_cursor_files(pr_cp.parent);assert pr_cp.exists()
 finally:
  fcntl.flock(lfd4,fcntl.LOCK_UN);os.close(lfd4)
 to._prune_stale_cursor_files(pr_cp.parent);assert not pr_cp.exists();old_60=time.time()-(to.CURSOR_RETENTION_S * 2.0 + 3600.0);pr_lk=to._cursor_state_lock_path(pr_cp);os.utime(pr_lk,(old_60,old_60));to._prune_stale_cursor_files(pr_cp.parent);assert not pr_lk.exists();assert to._cursor_state_lock_path(_cj(tp,'s-a',AH))!=to._cursor_state_lock_path(_cj(tp,'s-b',AH));df_s=_s('r74-def-fifo');df_t=_ag(tp,df_s,'r74_def.jsonl',ti);df_base=_nd - timedelta(seconds=55);df_ts=lambda i:(df_base + timedelta(seconds=i * 5)).strftime(B3);_ac(df_t,_b7(df_s,AF),_ar(),_bj('df-0',_a7('df_fix'),df_s,df_ts(0),code=1,status=EH,output=AU),*(_bj(f'df-{k}',_a7(f'df_o{k}'),df_s,df_ts(k))for k in range(1,5)));df_p=_au(df_s,df_t);assert _av(df_p,df_s,tp,sender=lambda *_a,**_kw:C0)==BC;_ac(df_t,*(_bj(f'df-{k}',_a7('df_fix' if k==9 else f'df_o{k}'),df_s,df_ts(k))for k in range(5,10)));assert _av(df_p,df_s,tp,sender=lambda *_a,**_kw:C0)==BC;df_out1:list[dict]=[];df_out2:list[dict]=[];assert _av(df_p,df_s,tp,posts=df_out1)==CS and len(df_out1)==8 and(df_out1[0][DL]==DJ);assert _av(df_p,df_s,tp,posts=df_out2)==CS and len(df_out2)==2 and(df_out2[-1][AY][BH]==pytest.approx(45.0));assert _av(df_p,df_s,tp,sender=lambda *_a,**_kw:'ok')==AE;sb10_s=_s('r74-10-burst');sb10_t=_ag(tp,sb10_s,'r74_b10.jsonl',ti)
 _ac(sb10_t,_b7(sb10_s,AF),_ar(),*(_bj(f'b10-{k}',_a7(f'b10_{k}'),sb10_s,df_ts(k))for k in range(10)));sb10_p=_au(sb10_s,sb10_t);assert _av(sb10_p,sb10_s,tp,sender=lambda *_a,**_kw:C0)==BC;b10_1:list[dict]=[];b10_2:list[dict]=[];assert _av(sb10_p,sb10_s,tp,posts=b10_1)==CS and len(b10_1)==8;assert _av(sb10_p,sb10_s,tp,posts=b10_2)==CS and len(b10_2)==2;lt_s=_s('r74-lk-tmo');lt_t=_ag(tp,lt_s,'r74_lkt.jsonl',ti);_ac(lt_t,_b7(lt_s,AF),_ar(),_bj('lt-1',_a7('lt_ok'),lt_s,df_ts(1)));lt_cp=_cj(tp,lt_s,AH);lt_cp.parent.mkdir(parents=True,exist_ok=True);lfd5=os.open(str(to._cursor_state_lock_path(lt_cp)),os.O_CREAT | os.O_RDWR,384)
 try:
  fcntl.flock(lfd5,fcntl.LOCK_EX | fcntl.LOCK_NB);assert _av(_au(lt_s,lt_t),lt_s,tp,deadline=time.monotonic()+ 0.06)=='ledger_error'
 finally:
  fcntl.flock(lfd5,fcntl.LOCK_UN);os.close(lfd5)
 assert '"lock_timeout_deferred"' in(to._analysis_dir(tp)/ CI).read_text(encoding=A5);assert len(_ax(lt_t,lt_s,tp))==1;cb_bad=_jd({AJ:True,AW:AA,AB:AC,BV:True,EI:{AW:UUID_B}});assert she._parse_onboard_json_lines_detailed(cb_bad)==(None,True);assert _aq(cb_bad,tool_hint=A3)is None;wk_ic=_jd({'identity_context':{C5:{DO:False}},AO:[_b2({AJ:True,AW:AA,AB:AD,BO:True})]});wk_p=she._parse_onboard_json_lines(wk_ic);assert wk_p is not None and wk_p[EJ]is True;wk_v=_aq(to._extract_codex_tool_response_text(json.loads(wk_ic)),tool_hint=BN);assert wk_v is not None and wk_v[EJ]is True;tr_s=_u4('e7400001');trb,trt=_ae(tp,mp,tr_s,ti);she.record_agy_pretool_injection(tr_s,call_id='',tool=CF,turn_fp='old-tfp',last_step=2,csid=AC);_a0(mp,she,B0,1024)
 try:
  _wt(trt,_jd({AX:CX,'thinking':'x' * 1500,F6:[_al(AM,{CV:'hi'})]})+ '\n' + _jd({AX:FD,BB:EY,AO:f'Completed At: {t2}\n' + _jd(_ap())})+ '\n');assert _bv(_ao(tr_s,trb),tp,tr_s)!=BD and _bq(tp,tr_s).get(BI)is not True
 finally:
  _a0(mp,she,B0,2 * 1024 * 1024)
 ar_s=_u4('e7400002');arb,art=_ae(tp,mp,ar_s,ti);_aa(art,1,'rot',*_bc(2,{AB:AD},'bs-rot',{D5:True,AK:AA},t1),*_aj(4,'agy_after_bs_rot','c-bsr',t2));ar_pay=_ao(ar_s,arb);assert AD in _jd(_ah({**ar_pay,BX:_al(AM,{CV:'ok'},cid='sy-rot')}));assert _bv(ar_pay,tp,ar_s)==BD and _bq(tp,ar_s)[AB]==AD;ar_posts=_a1(_cm(ar_s,arb,AF),ar_s,'agy',tp,client_session_id=AD);assert len(ar_posts)==1 and ar_posts[0][AS]==AD;rc_inj_s='r74-inj-race';she.record_agy_pretool_injection(rc_inj_s,call_id='c-old',tool=CF,csid=AC);inj_p=she._agy_pretool_inject_path(rc_inj_s);old_inj=time.time()-(she._AGY_PRETOOL_INJECT_PINNED_TTL_S + 3600.0);raw_inj=json.loads(inj_p.read_text(encoding=A5));raw_inj[GX][0]['ts']=old_inj;_bw(inj_p,_jd(raw_inj)+ '\n');os.utime(inj_p,(old_inj,old_inj));inj_lfd=she._open_agy_pretool_lock_fd(inj_p);assert inj_lfd is not None
 try:
  assert she.load_agy_pretool_injections(rc_inj_s)==[]and inj_p.exists();she._sweep_stale_agy_pretool_inject_files(inj_p.parent,now=time.time());assert inj_p.exists()
 finally:
  she._close_agy_pretool_lock_fd(inj_lfd)
 assert she.load_agy_pretool_injections(rc_inj_s)==[]and(not inj_p.exists());ut_ct_s=_s('r75-ut-ct');ev_ut_ct={AS:ut_ct_s,BZ:'tu-utct',AT:BS,BF:{AT:BN,D6:'tok-r75',BU:{DT:'RenamedAgent'}},BY:{EB:{AJ:True,AW:UUID_B,AB:AD,BO:True}}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_ut_ct));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_ut_ct));assert _bq(tp,ut_ct_s)[AW]==UUID_B and _bq(tp,ut_ct_s)[AB]==AD;assert sb.unwrap_use_tool_arguments({AT:'agent',CC:'caller-ag',BU:{'action':'get',CC:'target-ag'}})==('agent',{'action':'get',CC:'target-ag'});rc_ch_s=_s('r76-rot-child');assert sl.record_subagent_session_proof(rc_ch_s,'csid-child-orig',UUID_B);ev_rc_ch={AS:rc_ch_s,BZ:'tu-rch',AT:A2,BF:{AB:'csid-child-rot'},BY:{EB:{AJ:True,D5:True,AW:UUID_B,AB:'csid-child-rot'}}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_rc_ch));_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_rc_ch));assert not _b9(tp,rc_ch_s).exists();it_ch_s=_u4('e7600001');itb,itt=_ae(tp,mp,it_ch_s,ti);_aa(itt,1,'sub',*_ai(2,_fn(reason=E3),'sm-it',_ad(UUID_B,AD),t1));it_dec=_ah({**_ao(it_ch_s,itb),BX:_al(AM,{AB:AD,CV:'child ok'},cid='sy-child')});assert it_dec=={A6:B7};pr_rot_s=_u4('e7600002');prb,prt=_ae(tp,mp,pr_rot_s,ti);t_r1=_bz(1,'t1');t_r2,t_r3=_aj(2,'rot_t1','c-rt1',t1);_ac(prt,t_r1,t_r2,t_r3)
 assert len(_a1(_cm(pr_rot_s,prb,AF),pr_rot_s,'agy',tp))==1;t_r4=_bz(4,'t2');t_r5,t_r6=_aj(5,'rot_t2','c-rt2',t2);_ac(prt,t_r4,t_r5,t_r6);assert len(_a1(_cm(pr_rot_s,prb,AF),pr_rot_s,'agy',tp))==1;prt_new=prt.parent / 'transcript.jsonl.trim';_bw(prt_new,'\n'.join((_jd(x)for x in(t_r4,t_r5,t_r6)))+ '\n');os.replace(prt_new,prt);assert _be(_cm(pr_rot_s,prb,AF),pr_rot_s,tp,sender=lambda *_a,**_kw:'ok')==AE;tdd_c_s=_s('r76-tdd-cdx');tdd_c_t=_ag(tp,tdd_c_s,'r76_tdd.jsonl',ti);_ac(tdd_c_t,_b7(tdd_c_s,AF),_ar(),_c0('ap-1','apply_patch','*** Begin Patch\n*** Add File: tests/test_tdd_new.py\n+def test_x(): assert False\n*** End Patch'),_ck('ap-1','Success.'),_bj('tc-red',_a7('tdd_new'),tdd_c_s,df_ts(1),code=1,status=EH,output=AU),_bj('tc-grn',_a7('tdd_new'),tdd_c_s,df_ts(2)));tdd_c_out=_ax(tdd_c_t,tdd_c_s,tp);assert[d[DL]for d in tdd_c_out]==[BA];assert '"edited_test_first_failure_red_step"' in(to._analysis_dir(tp)/ CI).read_text(encoding=A5);tdd_a_s=_u4('e7600003');tab,tat=_ae(tp,mp,tdd_a_s,ti);_aa(tat,1,'tdd',*_ce(2,'edit_file',{'Path':f'{AF}/tests/test_agy_tdd.py'},'ef-1','Edited file.',t1),*_aj(4,'agy_tdd','ca-red',t2,AU,code=1),*_aj(6,'agy_tdd','ca-grn',t3));tdd_a_out=_a1(_cm(tdd_a_s,tab,AF),tdd_a_s,'agy',tp);assert[d[DL]for d in tdd_a_out]==[BA]
 _br(mp,S1K,'narrow-out-tok');assert to.resolve_operator_token(tp)=='narrow-out-tok';_cp(mp,S1K);import socket as _sock_m,tempfile as _tf_m,signal as _sig_m
 with _tf_m.TemporaryDirectory(dir='/tmp')as sdir:
  os.chmod(sdir,448);sp_u=Path(sdir)/ 'out.sock';srv_u=_sock_m.socket(_sock_m.AF_UNIX,_sock_m.SOCK_STREAM);srv_u.bind(str(sp_u));os.chmod(sp_u,438);srv_u.listen(1);_br(mp,GI,str(sp_u));assert to.post_harness_outcome_detailed('http://127.0.0.1:9','tok',{'x':1})==S2K;os.chmod(sp_u,384);got_hdr:list[str]=[]
  def _uds_srv():
   conn_u,_=srv_u.accept()
   with conn_u:
    ub=b''
    while b'}' not in ub:
     ck_u=conn_u.recv(4096)
     if not ck_u:
      break
     ub+=ck_u
    got_hdr.append(ub.decode(A5,'replace'));conn_u.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  th_u=threading.Thread(target=_uds_srv,daemon=True);th_u.start()
  try:
   assert to.post_harness_outcome_detailed('https://remote.example','narrow-tok',{'ok':1})=='ok';th_u.join(2.0)
  finally:
   srv_u.close();_cp(mp,GI)
  assert any(('X-Unitares-Operator: narrow-tok' in h for h in got_hdr))
 rw_obs:list[tuple]=[];orig_rw=to._recompute_prefix_shas_for_rewinds
 def _spy_rw(*a,**kw):
  rw_obs.append((kw.get('deadline'),kw.get('strict_deadline'),_sig_m.getitimer(_sig_m.ITIMER_REAL)[0]if hasattr(_sig_m,'ITIMER_REAL')else 1.0));return orig_rw(*a,**kw)
 rw_s=_s('r76-rw-timer');rw_t=_ag(tp,rw_s,'r76_rw.jsonl',ti);_ac(rw_t,_b7(rw_s,AF),_ar(),*(_bj(f'rw-{k}',_a7(f'rw_{k}'),rw_s,df_ts(k))for k in range(10)));_a0(mp,to,DK,_spy_rw)
 if hasattr(_sig_m,'ITIMER_REAL'):
  _sig_m.setitimer(_sig_m.ITIMER_REAL,2.0)
 try:
  assert _av(_au(rw_s,rw_t),rw_s,tp,sender=lambda *_a,**_kw:C0)=='post_failed'
 finally:
  if hasattr(_sig_m,'ITIMER_REAL'):
   _sig_m.setitimer(_sig_m.ITIMER_REAL,0.0)
  _a0(mp,to,DK,orig_rw)
 assert len(rw_obs)>=2 and rw_obs[-1][0]is not None and(rw_obs[-1][1]is True)and(rw_obs[-1][2]> 0.0);clr_s=_s('r77-clr-sub');_bm(tp,clr_s,ti);ev_cls={AS:clr_s,BZ:'tu-r77-cs',AT:AR,BF:_fn(AA,E3),BY:_ct(_dl())};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_cls),check=True);_dh(E8,B1,A9,str(tp),A7,clr_s,env=he);_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_cls),check=True);assert sl.lookup_subagent_session_proof(_jd({AS:clr_s}),AD)is None;drv_rc=_s('r77-drv-crot');_bm(tp,drv_rc,ti);assert sl.record_subagent_session_proof(drv_rc,'csid-ch1',UUID_B);ev_drc={AS:drv_rc,BZ:'tu-r77-drc',AT:A2,BF:{AB:'csid-ch2'},BY:{AO:[_b2({D5:True,AK:UUID_B})]}};_as(B5,AL,AH,env=he,cwd=tp,inp=_jd(ev_drc),check=True);_as(CT,AL,AH,env=he,cwd=tp,inp=_jd(ev_drc),check=True);assert _bq(tp,drv_rc)[AW]==AA and sl.lookup_subagent_session_proof(_jd({AS:drv_rc}),'csid-ch2')==UUID_B and(_c5(AH,drv_rc,tp,CQ,{AB:'csid-ch2',CN:'ok'})is None);ag_rc=_u4('e7700001');ag_rcb,ag_rct=_ae(tp,mp,ag_rc,ti);_aa(ag_rct,1,'crot',*_ai(2,_fn(reason=E3),'sm-77',_ad(UUID_B,'csid-ag-c1'),t1),*_bc(4,{AB:'csid-ag-c2'},'bs-77',{D5:True,AK:UUID_B},t2));assert _ah({**_ao(ag_rc,ag_rcb),BX:_al(AM,{AB:'csid-ag-c2',CV:'ok'},cid='sy-77')})=={A6:B7};df_a=_u4('e7700002');df_ab,df_at=_ae(tp,mp,df_a,ti)
 _aa(df_at,1,'ten',*(st_x for k in range(10)for st_x in _aj(2 + 2 * k,f'ag_df_{k}',f'cadf-{k}',df_ts(k))));assert _be(_cm(df_a,df_ab,AF),df_a,tp,sender=lambda *_a,**_kw:C0)=='post_failed';df_ap1=_a1(_cm(df_a,df_ab,AF),df_a,'agy',tp);df_ap2=_a1(_cm(df_a,df_ab,AF),df_a,'agy',tp);assert len(df_ap1)==8 and len(df_ap2)==2;bg_tdd=_u4('e7700003');bgb,bgt=_ae(tp,mp,bg_tdd,ti);_aa(bgt,1,'bgtdd',*_ce(2,'write_to_file',{'TargetFile':f'{AF}/tests/test_bg_wtf.py'},'wtf-1','Wrote.',t1),_bx(4,_al(BM,_cb(_a7('bg_wtf')),'bg-c1')),_an(5,f'Created At: {t2}\nCompleted At: {t2}\n\nTool is running as a background task with task id: {bg_tdd}/task-91.'),{A4:6,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t2} sender={bg_tdd}/task-91 priority=HIGH content=Task id "{bg_tdd}/task-91" finished with result:\nCommand exited with code 1.\n\nCommand output:\n{AU}\n</SYSTEM_MESSAGE>'},*_aj(7,'bg_wtf','bg-c2',t3));assert[d[DL]for d in _a1(_cm(bg_tdd,bgb,AF),bg_tdd,'agy',tp)]==[BA];cd_s=_s('r77-cd-dir');cd_t=_ag(tp,cd_s,'r77_cddir.jsonl',ti)
 _ac(cd_t,_b7(cd_s,AF),_ar(),_c0('ap-cd','apply_patch','*** Begin Patch\n*** Add File: sub/tests/test_cd.py\n*** Add File: tests/integration/test_ig.py\n*** End Patch'),_ck('ap-cd','Success.'),_bj('c-hit','pytest tests/integration',cd_s,df_ts(1),code=0,output='[test-cache] HIT\n'),_bj('c-nr','pytest -k nope tests/integration',cd_s,df_ts(2),code=5,output='no tests ran in 0.01s\n'),_bj('c-unit','pytest tests/unit',cd_s,df_ts(3),code=0,output='1 passed in 0.02s\n'),_bj('c-cd','cd sub && pytest tests/test_cd.py',cd_s,df_ts(4),code=1,status=EH,output=AU),_bj('c-ig','pytest tests/integration/test_ig.py',cd_s,df_ts(5),code=1,status=EH,output=AU));assert[d[DL]for d in _ax(cd_t,cd_s,tp)]==[BA]
 with _tf_m.TemporaryDirectory(dir='/tmp')as mdir:
  os.chmod(mdir,448);msock=Path(mdir)/ 'missing.sock';_br(mp,GI,str(msock));ms_s=_s('r77-msock');ms_t=_ag(tp,ms_s,'r77_ms.jsonl',ti);_ac(ms_t,_b7(ms_s,AF),_ar(),_bj('cm-1',_a7('ms_ok'),ms_s,df_ts(1)))
  try:
   assert _av(_au(ms_s,ms_t),ms_s,tp)=='post_failed' and(not to._disabled_marker_path(_cj(tp,ms_s,AH)).exists())
  finally:
   _cp(mp,GI)
  assert len(_ax(ms_t,ms_s,tp))==1
 ex_s=_s('r77-exhaust');ex_t=_ag(tp,ex_s,'r77_ex.jsonl',ti);_ac(ex_t,_b7(ex_s,AF),_ar(),_bj('cx-1',_a7('ex_one'),ex_s,df_ts(1)))
 for _ in range(5):
  assert _av(_au(ex_s,ex_t),ex_s,tp,sender=lambda *_a,**_kw:C0)=='post_failed'
 assert _av(_au(ex_s,ex_t),ex_s,tp,sender=lambda *_a,**_kw:'ok')==AE and '"harness_outcome_retry_limit_exceeded"' in(to._analysis_dir(tp)/ CI).read_text(encoding=A5)
