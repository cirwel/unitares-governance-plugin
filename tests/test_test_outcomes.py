"""Cross-harness verified test outcome extraction and red-step suppression.""";from __future__ import annotations;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;AN=Path(__file__).resolve().parents[1];sys.path.insert(0,str(AN/'scripts'));import test_outcomes as to;AI='32cf1877-8670-465e-bae5-9357c1a96f14';AA='c9e0ec04-30e8-42cf-b771-362e159bab5e';AC='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;HJ=time;HE=scio.update_session_cache;resolve_proof_session_file=sl.resolve_proof_session_file;I2=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;G='client_session_id';AF='/workspace';Z='agent_uuid';A8='schema_version';A3='start_session';BE='foreign_tainted';BH='resolved_after_s';B3='%Y-%m-%dT%H:%M:%SZ';AS='session_id';A4='step_index';BI='prior_process';A9='--workspace';BA='test_passed';CW='UNITARES_OPERATOR_TOKEN';BP='bind_session';B4='conversationId';B9='onboard_origin';BM='run_command';B5='pre-governance-call';CT='post-identity';DB='prior_process_reason';BF='tool_input';BY='tool_response';BZ='tool_use_id';AT='tool_name';FA='ambiguous_output';CM='skip_disabled';EZ='lineage_state';C5='identity_assurance';EI='bound_identity';EB='structuredContent';AG='mcp_unitares-governance_start_session';AM='mcp_unitares-governance_sync_state';B6='mcp_unitares-governance_identity';DC='mcp_unitares-governance_bind_session';AQ='mcp_unitares-governance_use_tool';AZ='mcp_unitares-governance_check_working_state';AR='mcp__unitares-governance__start_session';AV='mcp__unitares-governance__sync_state';CP='mcp__unitares-governance__identity';A2='mcp__unitares-governance__bind_session';BS='mcp__unitares-governance__use_tool';FK='mcp__unitares-governance__check_working_state';A0='unitares-governance';A1='harness_backstop';BL='server_rejected';W='success';S='codex';B0='_AGY_TRANSCRIPT_TAIL_BYTES';CZ='[test-cache] MISS\n1 passed in 0.1s\n';AO='content';A6='decision';CX='PLANNER_RESPONSE';CY='identity_status';BG='explicit';CK='MAX_GAP_BIND_SCAN_BYTES';DD='hookSpecificOutput';BU='arguments';C0='retryable_failure';AL='--host';BN='identity';CF='sync_state';CD='cache_bound_at';CV='response_text';CB='2 passed in 0.1s\n';BJ='targets';DN='.system_generated';A7='--slot';BX='toolCall';BB='status';DV='permissionDecision';CU='host_session_id';BO='resumed';CL='overwrite';BQ='completed';DW='CommandExecution';C1='UNITARES_HOOK_HOST_PID';CG='bound_at';B1='session';C6='prefix_verify_next_block';DX='scan_incomplete';AY='detail';CC='agent_id';C7='session_123';EJ='_explicitly_unproven';DO='caller_proven';A5='utf-8';BV='is_new';C2='_step_bound_at';DE='antigravity';C4='parent_agent_id';C8='USER_INPUT';DF='session_cache.py';D6='continuity_token';DP='spawn_reason';DJ='test_failed';EC='22222222-2222-4222-8222-222222222222';BR='command';DQ='session.123';DR='_state_lock';ED='slot_collision';ET='ambiguous_compound';DY='disabled_skip_until_offset';DK='_recompute_prefix_shas_for_rewinds';CH='offset';DZ='2026-12-25T12:00:01+00:00';D0='2026-12-25T12:00:00+00:00';DG='thread_id';D1='/workspace/repo-a';E0='credentials_withheld';D8='check_working_state';EK='rebind_refused';EL='item_completed';D7='session+123';D2='user_input';D3='output.txt';DL='outcome_type';D9='rejected_host_proc';EM='UNITARES_TEST_OUTCOMES';EE='UNITARES_OPERATOR_TOKEN_FILE';BW='result';E1='aggregated_output';B7='allow';EN='SYSTEM_MESSAGE';EO='cursor_prefix_sha256';EP='UNITARES_SECRETS_ENV';C9='turn_id';DA='created';EQ='_non_binding';E2='rejected_binding';EX='session_resolution_source';EF='2026-12-25T11:59:00+00:00';FB='orchestrated_resume';DS='response';EG='scope_keys';ER='review.demo';CE='resume';CN='summary';D4='op-token';EU='post-checkin';EV='completed_at';AW='uuid';AX='type';B8='none';CA='emit';CO='tool';CR='slot';CS='sent';D5='bound';DM='deny';EH='failed';DT='name';EW='--json';E3='subagent';HZ='./scripts/dev/test-cache.sh --quick';E5='call_id';E6='RUNNING';F2='_positive_mint';FL='force_new';FM='exit_code';E4='kwargs';FC='scripts';FD='GENERIC';F3='resume_failed';F4='cold_gap_scan';F5='agent-current';GZ='rejected_coincidental';H0='_superseded_by_in_turn_eviction';EA='text';G0='GAP_SCAN_CHUNK_BYTES';FP='session_1';GG='last_checkin_ts';GH='completed_at_ms';E7='claude';FR='edit_count';G1='_PREFIX_BLOCK_BYTES';GI='UNITARES_OUTCOME_UNIX_SOCKET';H1='/usr/bin:/bin:/usr/local/bin';GJ='transcriptPath';GK='requested_csid';H2='{"session_id":"session_1"}';H3='explicit_client_session_id';FS='milestone';G2='file:///workspace';H4='ANTIGRAVITY_APP_DATA_DIR';ES='kind';FG='turn 1';FH='device';F6='tool_calls';F7='compaction';GL='item_started';H5='_server_proven_identity';FQ='refused';FT='sessions';G3='XDG_CONFIG_HOME';H6='observed_injected_csid';H7='file:///workspace/repo';H8='UNITARES_OUTCOME_TOKEN';FE='steps';E8='clear';FN='call_1';F8='turn-real';F9='monotonic';GM='secrets.env';GN='review_demo';GO='review+demo';GP='--file-path';H9='artifactDirectoryPath';EY='DONE';G4='Content-Length';IA='2026-12-20T00:00:00Z';FI='inode';FJ='error';FU='verdict';FV='proceed';FW='payload';FX='--merge';GQ='t-dis-bind';G5='mcp_tool_call';G6='agent-foreign';IB='secret-bind-csid-54';IC='binding_incarnation';ID='_trusted_transcript';IE='1 passed in 0.10s\n';IF='1 passed in 0.01s\n';GA='|evicted';IG='secret-raw-csid-53';IH='explicit_sent_csid';II='codex:r32:pkggroup';IJ='3 passed in 0.1s\n';E9='item';GR='bump-edit';IK='uncertain_timeout';IL='permanent_failure';IM='excluded_turn_ids';IN='early_in_big_turn';IO='cursor_block_shas';IP='_lineage_rejected';FY='turn-2';GB='--stamp';G7='sidecar_r68';G8='rejected_at';G9='r70-cdx-amb';GS='use_tool';GT='stepless';GU='/bin/zsh';IQ='suppress_reason';IR='agent-sibling-b';IS='agent-new-owner';HA='renumbered';HB='agent-sb-b';IT='workspacePaths';IU='raw_governance';IV='partial_failed';IW='codex:r7:scope';IX='codex:param:u1';GC='turn-1';GD='server';GE='pytest';GF='.codex';FO='tier';FZ='start';GV='t-proof';GW='t-dis-1';GX='records';GY='isError';HC='session.1';HD='same_noid';IY='rollout.jsonl';IZ='call_mcp_tool';HP=to.resolve_operator_token;HH=time.monotonic;HS=to.advance_and_classify;HI=json.loads;HG=os.chmod;HN=to.extract_command_metadata;HQ=she._extract_onboard_response_from_generic;HL=subprocess.run;HU=to._extract_codex_tool_response_text;HM=sl.lookup_subagent_session_proof;HO=sl.record_subagent_session_proof;HX='post_failed';HV='apply_patch'
def cJ(e,f,*,home=True,token=D4,pid=False,g=None):
 for k in(EE,EP,'UNITARES_SECRETS_FILE',H8,'UNITARES_OUTCOME_TOKEN_FILE',GI):
  f.delenv(k,raising=False)
 if home:
  f.setenv('HOME',str(e))
 if token is not None:
  f.setenv(CW,token)
 if pid:
  f.setenv(C1,str(os.getpid()))
 if g is not None:
  f.setenv(EM,g)
def aI(a,seconds):
 return(a-timedelta(seconds=seconds)).strftime(B3)
def aX(*ages):
 e=datetime.now(timezone.utc).replace(microsecond=0);return(e,*(aI(e,a)for a in ages))
def M(e,f,slot=AI):
 return fv(e,f,slot=slot)
def bW(e,slot=AI,state=None,*,bound=False,**kw):
 if bound:
  kw.update(target_agent_uuid=AA,target_client_session_id=AC)
 return to.collect_agy_commands(e,{}if state is None else state,slot=slot,**kw)
def bX(e,slot=AI,state=None,*,bound=False,**kw):
 if bound:
  kw.update(target_agent_uuid=AA,target_client_session_id=AC)
 f=e if isinstance(e,str)else json.dumps(e);return to.collect_codex_commands(f,{}if state is None else state,slot=slot,**kw)
def bP(home,slot=AI):
 return home/'.unitares'/_slot_filename(slot)
def dI(e):
 return json.loads(e.read_text(encoding=A5))
def dU(e,f):
 e.write_text(json.dumps(f),encoding=A5)
def C(e=None,reason=None,**kw):
 d:dict={FL:True}
 if e is not None:
  d[C4]=e
 if reason is not None:
  d[DP]=reason
 d.update(kw);return d
def dJ(host,e,cwd,tool,inp,**extra):
 d={AS:e,'cwd':str(cwd),AT:tool,BF:inp,**extra};return gci._decide(host,d,z(d))
def cS(slot,uid=AA,cid=AC,**extra):
 return{AW:uid,G:cid,CR:slot,A8:2,**extra}
AP='Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n';BK='1 passed in 0.1s\n';AU='1 failed in 0.1s\n';DH='http://127.0.0.1:9'
def eQ(e,f,**kw):
 cJ(e,f,**kw);f.chdir(e)
def eR(home):
 return aZ(to._analysis_dir(home))
def _s(tag):
 return f'{AI}-{tag}'
def eM(e,f):
 return{A4:e,AX:EN,AO:f}
F0='11111111-2222-4333-8444-555555555555';F1='agent-11111111-222';CI='outcome-tracker-withheld.jsonl'
def dP(workspace,slot,*,name='ag',mtype=S,harness=S,e=DH,post_json=None,**kw):
 return oh.run_onboard(server_url=e,agent_name=name,model_type=mtype,workspace=workspace,slot=slot,host_harness=harness,post_json=post_json,**kw)
def bQ(e):
 return{AX:EA,EA:z(e)if isinstance(e,(dict,list))else e}
SV=to.SCHEMA_VERSION;AE='skip_nothing_new';C3='skip_stale_binding';FF='withheld';DI='budget_exhausted';BC='post_failed';I3=sb.evict_if_stale;HK=sb.current_host_process_anchor;_e8=to._collect_and_classify_unlocked;I0=she._agy_governance_call_sent_csid;HT=to._codex_governance_call_sent_csid;HR=to._codex_driver_onboard_call_meta;_e1=to._is_codex_readonly_identity_lookup;HF=to._parse_valid_binding_json_lines;HW=she.load_agy_pretool_injections;HY=sl.load_authoritative_session_for_hook;I1=sl.colliding_slot_owner_for_hook
def bY(e):
 return e/'.unitares'
def V(e,*args,env=None,cwd=None,inp=None,check=False):
 return subprocess.run([str(AN/'hooks'/e),*args],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check)
def fk(e,slot=AI,**kw):
 return she.resolve_agy_turn_candidates(e,slot=slot,**kw)
def aK(text,**kw):
 return she._parse_onboard_json_lines(text,**kw)
def bG(e,**kw):
 return she._inspect_current_turn_agy_onboards_internal(e,**kw)
def aN(slot,call_id,tool=CF,csid=AC,**kw):
 if 'turn_fp' not in kw and 'last_step' not in kw and call_id:
  e=os.environ.get(H4,'');a=Path(e)/'brain'/slot/DN/'logs'/'transcript.jsonl' if e else None
  if a is not None and a.is_file():
   b=a.read_bytes().splitlines();j=she._compute_agy_turn_fp_from_lines(b,truncated_at_start=False,transcript_path=str(a))
   if j:
    kw['turn_fp']=j
   for g in reversed(b):
    try:
     f=json.loads(g)
    except Exception:
     continue
    if isinstance(f,dict)and f.get(AX)==CX and isinstance(f.get(A4),int):
     l=f.get(F6)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in l)):
      kw['last_step']=f[A4];break
 return she.record_agy_pretool_injection(slot,call_id=call_id,tool=tool,csid=csid,**kw)
def aF(call_id,command,thread_id=AI,timestamp=None,*,turn_id=None,status=BQ,code=0,output=BK):
 return eT(call_id,command,turn_id=turn_id,status=status,code=code,output=output,thread_id=thread_id,timestamp=timestamp)
def aA(e,f=None):
 return gci._decide_agy(e,json.dumps(e)if f is None else f)
def dC(e,f=None):
 return gci._agy_effective_binding(e,json.dumps(e)if f is None else f)
def dK(e,workspace,slot):
 return she._recover_agy_identity_with_status(e,workspace=workspace,slot=slot)
def cT(cmd):
 return{'CommandLine':cmd}
def cK(e,f):
 return{A4:e,AX:C8,D2:f}
def bH(e,f):
 return{A4:e,AX:C8,AO:f}
def L(name,e,cid=None):
 if cid is None:
  return{DT:name,'args':e}
 return{'id':cid,DT:name,'args':e}
def cH(e,*calls):
 return{A4:e,AX:CX,F6:list(calls)}
def bR(e,name,f,cid=None):
 return cH(e,L(name,f,cid))
def aG(e,cmd,cid=None):
 return cH(e,L(BM,cT(cmd),cid))
def T(e,f,g=None,*,status=EY,kind=FD):
 j=json.dumps(f)if isinstance(f,(dict,list))else f;l:dict={A4:e,AX:kind,BB:status,AO:j}
 if g is not None:
  l[EV]=g
 return l
def eJ(ts,summary=BK,*,end_ts=None,code=0):
 done=ts if end_ts is None else end_ts;return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'
def bZ(e,ts,summary=BK,*,f=None,end_ts=None,code=0,status=EY,kind=FD):
 return T(e,eJ(ts,summary,end_ts=end_ts,code=code),f,status=status,kind=kind)
def P(cid,e,ws=None,*,tc=None):
 f:dict={B4:cid,H9:str(e)}
 if ws is not None:
  f[IT]=[str(p)for p in ws]if isinstance(ws,list)else ws
 if tc is not None:
  f[BX]=tc
 return f
def eB(e,a):
 return{AS:e,'transcript_path':str(a)}
def aY(e,a):
 return json.dumps(eB(e,a))
def eY(cid,e,ws=None,*,tc=None):
 return json.dumps(P(cid,e,ws,tc=tc))
def dL(agent_uuid=AA,csid=AC,*,is_new=False):
 return{W:True,Z:agent_uuid,G:csid,BV:is_new}
def fn(reason,surface_context='mcp'):
 return{FQ:True,'surface_context':surface_context,'reason':reason}
def aC(reason='no_such_agent'):
 return fn(reason,surface_context={'resume_rejected_reason':'stable_session_id_rejected'})
def cA(e,cwd=None):
 a:dict={'id':e}
 if cwd is not None:
  a['cwd']=str(cwd)
 return{AX:'session_meta',FW:a}
def bK(e,*,ts=None):
 f:dict={AX:'event_msg',FW:e}
 if ts is not None:
  f['timestamp']=ts
 return f
def aB(turn_id=None,*,ts=None):
 p:dict={AX:'task_started'}
 if turn_id is not None:
  p[C9]=turn_id
 return bK(p,ts=ts)
def ev(ts,e):
 return{AX:'response_item','timestamp':ts,FW:e}
def eC(thread_id,turn_id,e,*,kind=EL):
 return{AX:kind,DG:thread_id,C9:turn_id,E9:e}
def _e(tool,e,f,*,status=BQ,server=A0,itype='McpToolCall'):
 g={AO:[{AX:EA,EA:json.dumps(f)}]}if isinstance(f,dict)and AO not in f and(EB not in f)else f;return{AX:itype,GD:server,CO:tool,BU:e,BB:status,BW:g}
def eS(thread_id,turn_id,tool,e,f,*,ts=None,kind=EL,status=BQ,server=A0,itype='McpToolCall'):
 return bK(eC(thread_id,turn_id,_e(tool,e,f,status=status,server=server,itype=itype),kind=kind),ts=ts)
def fq(command,home,*,output=BK,exit_code='0',slot='codex:s1:u1',**kw):
 return to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**kw)
def eD(e,slot,host,home,*,posts=None,agent_uuid=AA,client_session_id=AC,server_url='http://127.0.0.1:8767',**kw):
 if posts is not None and 'sender' not in kw:
  kw['sender']=lambda _u,_t,b:(posts.append(b),True)[1]
 f=e if isinstance(e,str)else json.dumps(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**kw)
def D(e,*rows):
 e.parent.mkdir(parents=True,exist_ok=True)
 with e.open('a',encoding=A5)as a:
  for f in rows:
   a.write(json.dumps(f)+'\n')
 os.chmod(e,384)
def aL(home,name=IY):
 return home/GF/FT/'2026'/'12'/'25'/name
@pytest.fixture
def codex_transcript(tmp_path:Path)->Path:
 f=aL(tmp_path,IY);D(f,cA(AI),aB());return f
def eT(call_id,command,*,turn_id=None,status=BQ,code=0,output='',thread_id=AI,timestamp=None):
 a:dict={AX:EL,DG:thread_id,E9:{'id':call_id,AX:DW,BB:status,BR:command,'cwd':AF,FM:code,E1:output}}
 if turn_id is not None:
  a[C9]=turn_id
 e:dict={AX:'event_msg',FW:a}
 if timestamp is not None:
  e['timestamp']=timestamp
 return e
def fv(e,f,slot=AI):
 b=e/'agy-app';c=b/'brain'/slot;a=c/DN/'logs'/'transcript.jsonl';a.parent.mkdir(parents=True,exist_ok=True);f.setenv(H4,str(b));return(c,a)
def Y(home,slot=AI,bound_at=None,*,uuid=AA,csid=AC,extra=None):
 from _session_lookup import _slot_filename;a=bY(home)/_slot_filename(slot);a.parent.mkdir(parents=True,exist_ok=True);b:dict=cS(slot,uuid,csid)
 if bound_at is not None:
  b[CG]=bound_at
 if extra:
  b.update(extra)
 a.write_text(json.dumps(b),encoding=A5);os.chmod(a,384);return a
def I(e,f,slot=AI,bound_at=None,**kw):
 Y(e,slot,bound_at,**kw);return M(e,f,slot)
def Q(e,slot=AI,name=IY,bound_at=None,**kw):
 Y(e,slot,bound_at,**kw);return aL(e,name)
def eZ(e,cmd,cid,ts,summary=BK,**kw):
 return(aG(e,cmd,cid),bZ(e+1,ts,summary,**kw))
def E(stem):
 return f'pytest tests/test_{stem}.py -q'
def aZ(e):
 e.mkdir(parents=True,exist_ok=True);return e
def bT(e,name,f,cid,g,j=None,**kw):
 return(bR(e,name,f,cid),T(e+1,g,j,**kw))
def dM(e,turn_id=None,cwd=AF,*,ts=None):
 return(cA(e,cwd),aB(turn_id,ts=ts))
z=json.dumps
def cO(e,f):
 dU(e,f);os.chmod(e,384)
def dN(posts):
 return[p[AY][BJ]for p in posts]
def ex(e):
 return[x[BR][BJ]for x in e]
def aM(e,slot,host,home,f=CS,**kw):
 g:list[dict]=[];assert eD(e,slot,host,home,posts=g,**kw)==f;return g
def cI(cid,e):
 return P(cid,e,[AF])
def cU(cid,e):
 return eY(cid,e,[AF])
def cL(*cli_args,env=None,check=False):
 return subprocess.run([sys.executable,str(AN/FC/DF),*cli_args],env=env,text=True,capture_output=True,timeout=10,check=check)
def bI(cid,e,name,f,call_id=None):
 return P(cid,e,tc=L(name,f,call_id))
def eU(a,slot,home,state=None,**kw):
 return bX(str(a),slot,state,home=home,**kw)
def bC(a,slot,home,e=CS,**kw):
 return aM(eB(slot,a),slot,S,home,e,**kw)
def dV(e,slot,home,f=CS,**kw):
 return aM(cI(slot,e),slot,'agy',home,f,**kw)
def e5(e,slot=AI,state=None,**kw):
 return bW(cI(slot,e),slot,state,**kw)
def bA(a,slot,home,**kw):
 return eD(eB(slot,a),slot,S,home,**kw)
def dD(e,slot,home,**kw):
 return eD(cI(slot,e),slot,'agy',home,**kw)
def fx(cid,e,ws,slot=None):
 return dK(P(cid,e,[ws]),ws,cid if slot is None else slot)
def fy(ts,cid,tool,e,server=A0):
 return ev(ts,{AX:G5,E5:cid,GD:server,CO:tool,BU:e})
def e6(ts,cid,e):
 return ev(ts,{AX:'mcp_tool_call_output',E5:cid,'output':z(e)if isinstance(e,(dict,list))else e})
def ey(e):
 return e.read_text(encoding=A5)
def bU(e,text):
 e.write_text(text,encoding=A5)
def dF(e,f):
 e.setenv('HOME',str(f))
def bL(home,slot,host):
 return to.cursor_path(home,slot,host)
BD=she._RECOVER_COMMITTED;B2=she._RECOVER_NONE;BT=she._RECOVER_INCONCLUSIVE;A='bbbbbbbb-2222-4333-8444-555555555555';AD='agent-bbbbbbbb-222'
def dW(e):
 f=to._parse_entry_timestamp(e);assert f is not None;return f
def fz(e,f):
 return to._resolution_ledger_path(e,f)
def _d(slot):
 return she._agy_pretool_inject_path(slot)
def eN(slot):
 return she._agy_turn_mint_marker_path(slot)
def bN(e,text):
 bU(e,text);os.chmod(e,384)
def bJ(cid,e,ws):
 return P(cid,e,[ws])
def eE(uid,cid,e,a):
 return{BI:True,DB:BL,E2:f'{uid}:{cid}',D9:e,G8:a}
CJ={'tier':'strong',DO:True};DU={W:True,'tool':D8,CY:'unbound','state_summary':{BB:'⚪ unbound'},'next_action':{'tool':A3,'note':'No active agent owns this client_session_id.'}}
def dG(home,**extra):
 d={'PATH':os.environ.get('PATH',H1),'HOME':str(home)};d.update(extra);return d
def H(agent_uuid=AA,csid=AC):
 return dL(agent_uuid,csid,is_new=True)
def aO(stem):
 return[f'tests/test_{stem}.py']
def _t(*stems):
 return[aO(s)for s in stems]
def e7(cid,e,name,f,call_id=None):
 return aA(bI(cid,e,name,f,call_id))
def eV(call_id,turn_id,command,thread_id=AI,timestamp=None,**kw):
 return aF(call_id,command,thread_id,timestamp,turn_id=turn_id,**kw)
def F(call_id,turn_id,stem,thread_id=AI,timestamp=None,**kw):
 return eV(call_id,turn_id,E(stem),thread_id,timestamp,**kw)
def N(e,stem,cid,ts,summary=BK,**kw):
 return eZ(e,E(stem),cid,ts,summary,**kw)
def aQ(e,f):
 e.setenv(EM,f)
def eO(e):
 return{AX:'response_item',FW:e}
def cC(call_id,name,e=None,*,ts=None):
 f=e if isinstance(e,str)else z({}if e is None else e);p={AX:'function_call',E5:call_id,DT:name,BU:f};return ev(ts,p)if ts is not None else eO(p)
def cD(call_id,output,*,ts=None):
 e=output if isinstance(output,str)else z(output);p={AX:'function_call_output',E5:call_id,'output':e};return ev(ts,p)if ts is not None else eO(p)
def J(command,home,cwd=None,output=BK,exit_code='0',slot='codex:s1:u1',now=None,**kw):
 if cwd is not None:
  kw['cwd']=cwd
 if now is not None:
  kw['now']=now
 return fq(command,home,output=output,exit_code=exit_code,slot=slot,**kw)
def aE(e,current=None,inherited=False,slot=AI,**kw):
 return fk(e,slot,current=current,inherited=inherited,**kw)
def aD(e,f,cid,g,j=None,**kw):
 return bT(e,AG,f,cid,g,j,**kw)
def aR(e,f,cid,g,j=None,**kw):
 return bT(e,AM,f,cid,g,j,**kw)
def cE(e,f,cid,g,j=None,**kw):
 return bT(e,DC,f,cid,g,j,**kw)
def cB(e,f,cid,g,j=None,**kw):
 return bT(e,B6,f,cid,g,j,**kw)
def U(prefix):
 return f'{prefix}-1111-4222-8333-444444444444'
def bB(text,*,key=EA,ts=None):
 return bK({AX:'agent_message',key:text},ts=ts)
def O(e=AC):
 return{G:e}
def aS(e):
 return{CU:e}
def bO(e,f=None):
 return{AT:e,BU:{}if f is None else f}
def aP(agent_uuid=AA,csid=None):
 d:dict={W:True,D5:True,Z:agent_uuid}
 if csid is not None:
  d[G]=csid
 return d
def cV(e,f):
 return{A4:e,AX:CX,AO:f}
def cQ(*calls):
 return{AX:CX,F6:list(calls)}
def cR(e,status=EY):
 f=z(e)if isinstance(e,(dict,list))else e;return{AX:FD,BB:status,AO:f}
def eK(e,f,tool,g,j,ts=None,**kw):
 return eS(e,f,tool,g,j,ts=ts,**kw)
def cW(e,tool,f='',uid=AA,cid=AC,g=False,**kw):
 return to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=uid,target_client_session_id=cid,prior_tainted=g,**kw)
def K(e,f,g,*rows,cwd=AF,ts=None):
 D(e,*dM(f,g,cwd,ts=ts),*rows)
def B(e,f,g,*rows):
 D(e,cK(f,g),*rows)
def dQ(slot,uid,cid,e,a=None):
 d=cS(slot,uid,cid,prior_process=True,prior_process_reason=BL,rejected_binding=f'{uid}:{cid}',rejected_host_proc=e)
 if a is not None:
  d[G8]=a
 return d
def cX(cmd,cwd):
 return{'CommandLine':cmd,'Cwd':cwd}
def dX(uid=AA,cid=AC,a=CJ):
 return{W:True,Z:uid,G:cid,C5:a}
def bF(e,*,dump=False):
 return{E4:z(e)if dump else e}
def X(e,slot,home,**kw):
 return eD(e,slot,S,home,**kw)
def aJ(e,slot,home,**kw):
 return eD(e,slot,'agy',home,**kw)
def dR(cid,cmd,code=0,e=BK,cwd=AF,status=BQ):
 return{'id':cid,AX:DW,BB:status,BR:cmd,'cwd':cwd,FM:code,E1:e}
def dY(e,f,g,j,l,kind=EL):
 return{AX:kind,DG:e,C9:f,'started_at_ms':g,GH:j,E9:l}
def cP(e):
 return{AO:[bQ(e)]}
def dS(a,e):
 return{EB:a,AO:[bQ(e)]}
def dO(e,tool,inp):
 return{AS:e,AT:tool,BF:inp}
def aU(e,slot=AI,state=None,**kw):
 return e5(e,slot,state,bound=True,**kw)
def bD(a,slot,home,state=None,**kw):
 return eU(a,slot,home,state,bound=True,**kw)
def R(a,target,name,e):
 a.setattr(target,name,e)
def aV(a,key,e):
 a.setenv(key,e)
def cM(a,key):
 a.delenv(key,raising=False)
def dH(e):
 assert aA(e)[A6]==B7
def cY(e):
 f=aA(e);assert f[A6]==DM;return f
def fA(cid,e,name,f,call_id=None):
 assert e7(cid,e,name,f,call_id)[A6]==B7
def e8(cid,e,name,f,call_id=None):
 g=e7(cid,e,name,f,call_id);assert g[A6]==DM;return g
def eL(host,e,cwd,tool,inp,**extra):
 f=dJ(host,e,cwd,tool,inp,**extra);assert f is not None and f[DD][DV]==DM;return f
CQ='mcp__unitares-governance__store_finding'
def bE(posts,*stems):
 assert dN(posts)==_t(*stems)
def bS(e,*stems):
 assert ex(e)==_t(*stems)
def dE(a,slot,home,*stems,**kw):
 e=bC(a,slot,home,**kw);bE(e,*stems);return e
def _c(e,slot,home,*stems,**kw):
 f=dV(e,slot,home,**kw);bE(f,*stems);return f
def dZ(a,slot,home,**kw):
 e:list[dict]=[];assert bA(a,slot,home,posts=e,**kw)==AE and e==[]
def eW(e,slot,home,**kw):
 f:list[dict]=[];assert dD(e,slot,home,posts=f,**kw)==AE and f==[]
def bV(home,slot):
 return dI(bL(home,slot,S))
def eX(home,slot):
 return dI(bL(home,slot,'agy'))
def aH(home,slot=AI):
 return dI(bP(home,slot))
def e9(e):
 return e is not None and e[DD][DV]==DM
def cZ(host,e):
 return gci._decide(host,e,z(e))
def aW(e,ws,slot,f):
 assert dK(e,ws,slot)==f
def eF(cid,e,ws,f,slot=None):
 assert fx(cid,e,ws,slot)==f
def aT(v,e,*,kind=...,reason=...,targets=...,passed=...,f=...):
 assert v[CA]==e
 if kind is not...:
  assert v[ES]==kind
 if reason is not...:
  assert v[IQ]==reason
 if targets is not...:
  assert v[BJ]==targets
 if passed is not...:
  assert v['passed']==passed
 if f is not...:
  assert v[EH]==f
def eP(cid,e,f,call_id=None):
 return e8(cid,e,AG,f,call_id)
def fg(cid,e,f,call_id=None):
 fA(cid,e,AG,f,call_id)
def ez(a,slot,home,state=None,**kw):
 e,b=bD(a,slot,home,state,**kw);assert e==[]and b[BE]is True;return b
def eG(e,slot=AI,state=None,**kw):
 f,a=aU(e,slot,state,**kw);assert f==[]and a[BE]is True;return a
def eA(home,slot=AI,bound_at=None,**kw):
 return Y(home,slot,bound_at,extra=aS(slot),**kw)
def cN(*cli_args,env=None):
 p=cL(*cli_args,env=env);assert p.returncode==0,p.stderr;return p
def cF(e,f):
 cJ(e,f,pid=True)
def eq(e,f):
 eQ(e,f,pid=True)
def cG():
 return H(A,AD)
def bM(e,f,g,j,ts=None,**kw):
 return eK(e,f,A3,g,j,ts,**kw)
def eH(e,f,g,j,ts=None,**kw):
 return eK(e,f,CF,g,j,ts,**kw)
def eI(e,f,g,j,ts=None,**kw):
 return eK(e,f,BN,g,j,ts,**kw)
def dA(e,f,g,j,ts=None,**kw):
 return eK(e,f,BP,g,j,ts,**kw)
def dB(cid,e,f,call_id=None):
 return bI(cid,e,AG,f,call_id)
def dT(cid,e,f,call_id=None):
 return bI(cid,e,AM,f,call_id)
def fj(cid,e,f,call_id=None):
 return bI(cid,e,DC,f,call_id)
def test_c01(tmp_path):
 a=tmp_path;f=J("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",a,output='',now=1000.0);aT(f,B8,kind='not_a_test_run',reason='pytest_only_inside_heredoc');h=J('pytest -xvs -rA -n4 tests/test_bits.py',a,output='3 passed in 0.10s\n');aT(h,BA,targets=aO('bits'));c='[test-cache] HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===== 140 passed in 9.80s =====\n';assert len(c)>20000;j=J('./scripts/dev/test-cache.sh --quick -- -m smoke',a,output=c);aT(j,B8,reason='test_cache_hit');g=J('./scripts/dev/test-cache.sh --quick -- -m smoke',a,output='[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n');aT(g,BA,passed=140);m=J('pytest -s tests/test_meta.py',a,output='FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n');aT(m,B8,kind=FA);n=J('pytest tests/test_user.py -k login -q',a,output='1 failed in 0.20s\n',exit_code='1',now=1000.0);aT(n,DJ);b=J('pytest tests/test_user.py -k logout -q',a,output='1 passed in 0.20s\n',now=1010.0);aT(b,BA);assert b[BH]is None;d=J('pytest tests/test_user.py -k login -q',a,output='1 passed in 0.20s\n',now=1025.0);aT(d,BA);assert d[BH]==pytest.approx(25.0);i=J('pytest tests/test_user.py::test_login[first] -q',a,output='1 failed in 0.10s\n',exit_code='1',slot=IX,now=2000.0);aT(i,DJ,targets=['tests/test_user.py::test_login']);e=J('pytest tests/test_user.py::test_login[second] -q',a,output=IE,slot=IX,now=2010.0);aT(e,BA);assert e[BH]is None;k=J('pytest tests/test_user.py::test_login[first] -q',a,output=IE,slot=IX,now=2022.0);assert k[BH]==pytest.approx(22.0);l=J('pytest tests/test_a.py && pytest tests/test_b.py',a,output='1 failed in 0.10s\n',exit_code='1',slot='codex:multi:u1',now=3000.0);aT(l,B8,kind=ET)
def test_c02(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cM(b,CW);e=a/'xdg';g=e/'unitares'/GM;g.parent.mkdir(parents=True);bN(g,'UNITARES_OPERATOR_TOKEN=wrong-fallback\n');aV(b,G3,str(e));d=a/'op.tok';bN(d,'dGVzdA==\n');aV(b,EE,str(d));assert HP(a)=='dGVzdA==';aV(b,EE,str(a/'missing.tok'));assert HP(a)==''
 for f in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py','pytest --client-secret</dev/null secret_test.py tests/test_auth.py','pytest --client-secret< /dev/null secret_test.py tests/test_auth.py',[GE,'--client-secret','2>/dev/null','secret_test.py','tests/test_auth.py']):
  c=J(f,a,output='1 passed in 0.05s\n',slot='codex:sec');assert c[BJ]==[]and 'secret_test.py' not in z(c)
def test_c03(codex_transcript:Path,tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 b=tmp_path;f=monkeypatch;aV(f,CW,'op-secret-token');Y(b);D(codex_transcript,aF('c1',E('a'),output=CB));a:list[dict]=[];e=aY(AI,codex_transcript);assert X(e,AI,b,posts=a)==CS and len(a)==1;D(codex_transcript,aB(),aF('c_mid',E('mid'),status=EH,code=1,output=AU));c=F0;d=F1;Y(b,AI,uuid=c,csid=d);assert X(e,AI,b,posts=a,agent_uuid=c,client_session_id=d)==AE and len(a)==1;D(codex_transcript,aB(),aF('c_b',E('b'),output='5 passed in 0.1s\n'));assert X(e,AI,b,posts=a,agent_uuid=c,client_session_id=d)==CS and len(a)==2 and a[1][Z]==c and a[1][AY][BJ]==aO('b')
def test_c04(tmp_path,monkeypatch):
 e=tmp_path;b=monkeypatch;aV(b,CW,D4);g,h=M(e,b);D(h,bH(1,FZ),aG(2,'"pytest tests/test_pre_block.py -q"'),{A4:3,AX:FD,BB:EY,FM:1,AO:'Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'},eM(4,'<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'),aG(5,'"pytest tests/test_post_block.py -q"'),{A4:6,AX:FD,BB:EY,FM:0,AO:'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'},cV(7,'done'));a=P(AI,g);d,f=bW(a,deadline=HH()-1.0);assert d==[];c,_=bW(a,AI,f,deadline=HH()+5.0);assert len(c)==1 and c[0][BR][BJ]==aO('post_block')
def test_c05(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;aV(mp,CW,D4);bs,t2=M(tp,mp);sd=bs/DN/FE/'502';sd.mkdir(parents=True,exist_ok=True);sf=sd/D3;bN(sf,'[test-cache] MISS — running pytest\n'+'line\n'*100+'===== 9 passed in 0.44s =====\n');D(t2,bH(500,'run tests'),aG(501,'./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'),T(502,f"Created At: 2026-12-25T03:32:10-07:00\nCompleted At: 2026-12-25T03:32:18-07:00\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\ntruncated preview\n"),aG(503,E('bg')),T(504,f'Created At: 2026-12-25T03:36:26-07:00\nTool is running as a background task with task id: {AI}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=E6),cV(505,'waiting for background task'));pd=P(AI,bs);ab,st1=bW(pd,read_bound=4096);assert len(ab)==1;assert ab[0][BR][BJ]==aO('spilled');assert ab[0]['cache_miss']is True;assert '9 passed in 0.44s' in ab[0]['output'];assert f'{AI}/task-504' in st1['pending_tasks'];Y(tp);e0,_,_=HS(pd,AI,host='agy',home=tp,agent_uuid=AA,client_session_id=AC);assert len(e0)==1 and e0[0][1][CA]==BA;D(t2,{A4:506,AX:EN,AO:f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp=2026-12-25T10:37:14Z sender={AI}/task-504 priority=MESSAGE_PRIORITY_HIGH content=Task id "{AI}/task-504" finished with result:\nDuration: 4s\nCommand exited with code 0.\n\nCommand output:\n7 passed in 0.30s\n</SYSTEM_MESSAGE>'},cV(507,'Background tests passed.'));aa=to.collect_agy_commands
 def collect_then_expire(*args,**kwargs):
  kwargs['deadline']=None;return aa(*args,**kwargs)
 R(mp,to,'collect_agy_commands',collect_then_expire);ee,_,hit=HS(pd,AI,host='agy',home=tp,agent_uuid=AA,client_session_id=AC,deadline=HH()-1.0);assert hit is True and ee==[];R(mp,to,'collect_agy_commands',aa);e1,_,ac=HS(pd,AI,host='agy',home=tp,agent_uuid=AA,client_session_id=AC,deadline=HH()+5.0);assert ac is False and len(e1)==1 and e1[0][1][CA]==BA and e1[0][1]['passed']==7 and e1[0][1][BJ]==aO('bg');D(t2,bH(508,'next'));ie,_=bW(pd);assert ie==[]
def test_c06():
 assert issubclass(to._HelperBudgetTimeout,BaseException)and not issubclass(to._HelperBudgetTimeout,Exception)
def test_c07(tmp_path):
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
 s2=http.server.HTTPServer(('127.0.0.1',0),Handler);ac=s2.server_address[1];t3=threading.Thread(target=s2.serve_forever,daemon=True);t3.start()
 try:
  from _session_lookup import _slot_filename;cf=bP(tp);cf.parent.mkdir(parents=True,exist_ok=True);cO(cf,{AW:AA,G:AC,A8:2,CR:AI});t4=aL(tp,'a0.jsonl');D(t4,cA(AI),aB(),aF('e2e-1',E('e2e'),output='6 passed in 0.22s\n'));sp=z({'hook_event_name':'Stop',AS:AI,'last_assistant_message':'All tests green.','transcript_path':str(t4)});env={'PATH':os.environ.get('PATH',H1),'HOME':str(tp),'PWD':str(tp),'UNITARES_SERVER_URL':f'http://127.0.0.1:{ac}',CW:'e2e-op-token','UNITARES_CHECKIN_LOG':str(tp/'checkins.log')};ab=V('post-stop',AL,S,env=env,cwd=tp,inp=sp,check=False);assert ab.returncode==0,ab.stderr;assert ab.stdout.strip()=='{}' and len(aa)==1;o0,p1=aa[0];assert o0=='e2e-op-token' and p1[Z]==AA and p1[AS]==AC and p1[DL]==BA and p1['verification_source']=='external_signal' and p1[AY]['passed']==6 and p1[AY]['runner']==GE and p1[AY][BJ]==aO('e2e')
 finally:
  s2.shutdown();s2.server_close()
def test_c08(tmp_path):
 a=tmp_path
 for cmd in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py','pytest --cov --client-secret secret_test.py tests/test_ok.py','pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
  v=J(cmd,a,output='1 passed in 0.05s\n',slot='codex:r7:sec');assert v[BJ]==[],f'leaked targets for {cmd}: {v}'
 f=J('pytest --cov -q tests/test_cov_ok.py',a,output='2 passed in 0.05s\n',slot='codex:r7:cov');aT(f,BA,targets=aO('cov_ok'))
 for uc in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp pytest tests/test_a.py','export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py','/tmp/pytest tests/test_a.py','/tmp/bin/pytest tests/test_a.py','./pytest tests/test_a.py','./scratch/test-cache.sh --quick','bash /tmp/test-cache.sh --quick'):
  vu=J(uc,a,output='[test-cache] MISS\n3 passed in 0.05s\n',slot='codex:r7:trust');assert vu[CA]==B8,f'unexpected emit for {uc}: {vu}';assert vu[ES]==ET
 e=J('./.venv/bin/pytest tests/test_trusted.py -q',a,output='3 passed in 0.05s\n',slot='codex:r7:trust');aT(e,BA,targets=aO('trusted'));d=J('pytest tests/test_a.py tests/test_b.py -q',a,D1,'1 failed, 1 passed in 0.10s\n','1',IW,5000.0);aT(d,DJ)
 for nm,n0 in((E('b'),D1),('pytest tests/test_a.py tests/test_b.py -q','/workspace/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',D1),('pytest --lf tests/test_a.py tests/test_b.py -q',D1),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',D1),('pytest -qx tests/test_a.py tests/test_b.py',D1)):
  c=J(nm,a,n0,'2 passed in 0.10s\n',slot=IW,now=5015.0);assert c[CA]==BA;assert c[BH]is None,f'falsely resolved by {nm} @ {n0}'
 b=J('pytest tests/test_b.py tests/test_a.py -q',a,D1,'2 passed in 0.10s\n',slot=IW,now=5030.0);aT(b,BA);assert b[BH]==pytest.approx(30.0)
def test_c09(tmp_path,monkeypatch):
 b=tmp_path;g=monkeypatch;aV(g,CW,D4);i,f=M(b,g);h=i/DN/FE/'12';h.mkdir(parents=True,exist_ok=True);sf=h/D3;bN(sf,'Command exited with code 0.\n\nCommand output:\n'+'test line\n'*40+'===== 9 passed in 0.44s =====\n');D(f,bH(8,'switch identity and test'),aG(9,E('old_identity')),T(10,'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'),*bT(11,IZ,{'ServerName':A0,'ToolName':GS,'Arguments':bO(A3,C())},None,H()),aG(13,E('spilled_dedup')),T(14,f"Created At: 2026-12-25T10:00:05Z\nCompleted At: 2026-12-25T10:00:09Z\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\npreview head\n<truncated>\n===== 9 passed in 0.44s =====\n"),cH(15,L(B6,{}),L(AG,C()),L(IZ,{'ServerName':'other-server','ToolName':A3})),T(16,{W:True,Z:AA,G:AC}),T(17,{W:True,FQ:True,BB:'duplicate_mint_refused'}),T(18,'{"ok": true}'));c=bJ(AI,i,'/workspace/proj');Y(b);a:list[dict]=[];j=aJ(c,AI,b,posts=a);assert j==CS and len(a)==1 and a[0][DL]==BA and a[0][AY]['passed']==9 and a[0][AY][BJ]==aO('spilled_dedup');D(f,aG(19,E('pre_rebind')));e='22222222-3333-4444-8555-666666666666';d='agent-22222222-333';Y(b,AI,uuid=e,csid=d);assert aJ(c,AI,b,posts=a,agent_uuid=e,client_session_id=d)==AE;D(f,T(20,'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'));assert aJ(c,AI,b,posts=a,agent_uuid=e,client_session_id=d)==AE and len(a)==1
def test_c10(tmp_path,monkeypatch):
 mp=monkeypatch;aV(mp,CW,'op-secret-token');nd=datetime.now(timezone.utc);bi=nd.strftime(B3);pb=aI(nd,60);tf=(nd+timedelta(seconds=10)).strftime(B3);tp=(nd+timedelta(seconds=25)).strftime(B3);lc=(nd+timedelta(seconds=40)).strftime(B3);wd=tmp_path/'forged-ws';wc=bP(wd);wc.parent.mkdir(parents=True,exist_ok=True);cO(wc,{AW:AA,G:AC,CR:AI,B9:A1});aV(mp,'PWD',str(wd));cf=bP(tmp_path);cf.parent.mkdir(parents=True,exist_ok=True);cO(cf,{AW:AA,G:AC,CR:AI,A8:2,B9:'agent',CG:bi,'updated_at':lc});t4=aL(tmp_path,'a0.jsonl');rs=F('old-turn-cmd','turn-0','stale_turn',AI,tf,code=1,status=EH,output=AU);rm=aF('missing-tid-cmd',E('missing_tid'),AI,tf,code=1,status=EH,output=AU);rp=F('pre-bind-cmd',GC,'pre_bind',AI,pb,code=1,status=EH,output=AU);rf=F('valid-fail-1',GC,'retry',AI,tf,code=1,status=EH,output=AU);K(t4,AI,'turn-0',aB(GC),rs,rm,rp,rf,F('valid-pass-2',GC,'retry',AI,tp));p1=aY(AI,t4);aa:list[dict]=[];calls=0
 def flaky_sender(_u,_t,body):
  nonlocal calls;calls+=1
  if calls==1:
   aa.append(body);return True
  return False
 s2=X(p1,AI,tmp_path,sender=flaky_sender);assert s2==IV and len(aa)==1 and aa[0][DL]==DJ and aa[0][AY][BJ]==aO('retry')and X(p1,AI,tmp_path,sender=lambda _u,_t,_b:False)==BC;wp=bY(tmp_path)/'analysis'/CI;wr=[HI(ab)for ab in ey(wp).splitlines()];pf=[r for r in wr if r[ES]==BC];assert len(pf)==1;D(t4,aB(FY));s3=X(p1,AI,tmp_path,posts=aa);assert s3==CS and len(aa)==2 and aa[1][DL]==BA and aa[1][AY][BJ]==aO('retry')and aa[1][AY][BH]==pytest.approx(15.0);u5='33333333-4444-4555-8666-777777777777';c0='agent-33333333-444';assert X(p1,AI,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==C3;ri=(nd+timedelta(seconds=50)).strftime(B3);cO(cf,{AW:u5,G:c0,CR:AI,A8:2,B9:'agent',CG:ri});assert X(p1,AI,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==AE;la=F('late-from-a',FY,'late_a');D(t4,la,aF('late-no-tid',E('late_notid')));assert X(p1,AI,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==AE and len(aa)==2
def test_c11(tmp_path,monkeypatch):
 a=tmp_path;j=monkeypatch;aV(j,CW,D4)
 for fp in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest','python3 -mhttp.server -m pytest'):
  v=J(fp,a,slot='codex:r8:py');assert v[CA]==B8,f'falsely classified {fp}: {v}'
 for u in('python3 -mpytest tests/test_real.py -q','python3 -Bum pytest tests/test_real.py -q'):
  l=J(u,a,AF,CB,slot='codex:r8:py');assert l[CA]==BA and l[BJ]==aO('real')
 J(E('full'),a,AF,AU,'1','codex:r8:addopts',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
  m=J(r,a,AF,slot='codex:r8:addopts',now=1010.0);assert m[CA]==BA and m[BH]is None
 x,s=M(a,j,slot=_s(GT));D(s,{AX:C8,AO:'test two dirs'},cQ(L(BM,cX(E('same'),'/project/a'))),cR('Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'),cQ(L(BM,cX(E('same'),'/project/b'))),cR('Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'),cQ(L(BM,cX(E('same'),'/project/a'))),cR('Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));e:list[dict]=[];t=eY(_s(GT),x,['/project']);Y(a,_s(GT));assert aJ(t,_s(GT),a,posts=e)==CS and[d[DL]for d in e]==[DJ,BA,BA]and e[1][AY][BH]is None and e[2][AY][BH]==pytest.approx(25.0);q=datetime(2026,12,25,11,0,0,tzinfo=timezone.utc);g=lambda idx:(q+timedelta(seconds=idx*5)).strftime(B3);c=_s('a0');p=Q(a,c,'a0.jsonl');D(p,cA(c,AF),aB(),aF('cc-0',E('cap'),c,g(0),code=1,status=EH,output=AU),aF('cc-1',E('cap'),c,g(1)));w=bC(p,c,a);assert w[1][AY][BH]==pytest.approx(5.0);i=aL(a,'a1.jsonl');Y(a);n=[cA(AI,AF),aB(),aF('cap-0-fail',E('cap'),AI,g(0),code=1,status=EH,output=AU)]
 for k in range(1,9):
  n.append(aF(f'cap-{k}-pass',E('cap'),AI,g(k)))
 D(i,*n);h:list[dict]=[];f=aY(AI,i);assert X(f,AI,a,posts=h)=='sent_capped' and len(h)==8 and all((d[AY][BH]is None for d in h));D(i,aF('tmo-1',E('tmo')),aF('perm-2',E('perm')));assert X(f,AI,a,sender=lambda _u,_t,_b:IK)==BC;o:list[list[str]]=[];assert X(f,AI,a,sender=lambda _u,_t,b:(o.append(b[AY][BJ]),IL)[1])==BC and o==_t('perm')and X(f,AI,a,sender=lambda _u,_t,_b:'ok')==AE
def test_c12(tmp_path,monkeypatch):
 a=tmp_path;g=monkeypatch;import http.client;cJ(a,g);e=_s('a0');v,t=M(a,g,slot=e);f=datetime.now(timezone.utc);ti=aI(f,30);t1=aI(f,20);t2=aI(f,10);D(t,bH(1,'bind and test'),aG(2,E('before_bind')),T(3,f'Completed At: {ti}\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'),*aD(4,C(),None,f'Completed At: {t1}\n'+z(H())),*bT(6,BM,cX('python3 -mpytest tests/test_after_bind.py -q',AF),None,f'Completed At: {t2}\nCommand exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'));m=bJ(e,v,str(a));aW(m,a,e,BD);i=aM(m,e,'agy',a);assert len(i)==1 and i[0][DL]==BA and i[0][AY][BJ]==aO('after_bind');j=_s('a1');u,o=M(a,g,slot=j);D(o,{AX:C8,AO:'multi'},cQ(L(BM,cT('pytest tests/test_mc.py')),L(BM,cT('cat last-run.log'))),cR('Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n'));s,_=bW(P(j,u),j);assert s==[]
 for uw in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 pytest tests/test_real.py','/tmp/uv run pytest tests/test_real.py',['/tmp/bash','-c',E('real')]):
  vw=J(uw,a,slot='codex:r9:wrap');assert vw[CA]==B8,f'leaked untrusted wrapper {uw}: {vw}';assert vw[ES]==ET
 r=J("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",a,output=AU,exit_code='1',slot='codex:r9:hdoc');aT(r,B8,kind='red_step');J('./scripts/dev/test-cache.sh --full',a,AF,'[test-cache] MISS\n1 failed in 0.1s\n','1','codex:r9:sel',2000.0);p=J(HZ,a,AF,CZ,slot='codex:r9:sel',now=2010.0);assert p[BH]is None;J(GE,a,AF,AU,'1','codex:r9:ini',2000.0);n=J('pytest -o python_files=test_good.py',a,AF,slot='codex:r9:ini',now=2010.0);assert n[BH]is None;b=_s('a2');h=bP(a,b);h.parent.mkdir(parents=True,exist_ok=True);cO(h,{AW:AA,G:AC,CR:b,A8:2,IC:'inc-1','rebind_seq':1,CG:ti});c=aL(a,'a0.jsonl');K(c,b,'turn-a',aF('inc-0','python3 -mpytest tests/test_mpytest.py -q',b,t1,output=CB));l=[HI(x)for x in ey(c).splitlines()];l[-1][FW][C9]='turn-a';bN(c,'\n'.join((z(x)for x in l))+'\n');d:list[dict]=[];k=aY(b,c);assert X(k,b,a,posts=d)==CS and len(d)==1 and d[0][AY][BJ]==aO('mpytest');q=f.strftime(B3);cO(h,{AW:AA,G:AC,CR:b,A8:2,IC:'inc-2','rebind_seq':2,CG:q});D(c,F('inc-stale','turn-a','stale_inc',b,t2));assert X(k,b,a,posts=d)==AE and len(d)==1 and not to._is_provable_pre_send_connect_error(http.client.RemoteDisconnected('closed'))and not to._is_provable_pre_send_connect_error(ConnectionResetError('reset'))and to._is_provable_pre_send_connect_error(ConnectionRefusedError(FQ))
def test_c13(tmp_path,monkeypatch):
 mp=monkeypatch;import urllib.error;from _session_cache_io import clear_session_cache,replace_session_cache;cJ(tmp_path,mp);ad:list[dict]=[]
 for ac,ca,of in(({W:True,AW:AA,G:AC,BV:True,B9:A1},'',False),({W:True,AW:AA,G:'agent:/thread-1',BV:False,B9:FB},'agent:/thread-1',True)):
  ad.clear();ro=oh.run_onboard(server_url='http://localhost:8767',agent_name='codex-proj',model_type=S,workspace=tmp_path,slot='oh-slot',client_session_id=ca,orchestrated=of,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:ad.append(dict(data)),post_json=lambda _u,_b,_t,_a=None:{BW:cP(ac)});assert ro[BB]=='ok' and len(ad)==1 and CG not in ad[0]
 ps=_s('a0');wc=bP(tmp_path/'ws',ps);hc=bP(tmp_path,ps);nd=datetime.now(timezone.utc);tb=aI(nd,60);t5=aI(nd,45);pt=aL(tmp_path,'a0.jsonl');K(pt,ps,GV,F('pf-1',GV,'proof',ps,t5,output=CB));pp=aY(ps,pt);p3=aM(pp,ps,S,tmp_path,C3)
 for bc in({AW:AA,G:AC,CR:ps,A8:2,BI:True},{AW:AA,G:AC,CR:ps,A8:1},{AW:AA,G:'wrong-csid',CR:ps,A8:2},{AW:AA,G:AC,A8:2}):
  replace_session_cache(wc,bc,home_path=hc);HG(hc,384);assert X(pp,ps,tmp_path,posts=p3)==C3
 clear_session_cache(wc,home_path=hc);assert X(pp,ps,tmp_path,posts=p3)==C3 and p3==[];replace_session_cache(wc,{AW:AA,G:AC,CR:ps,A8:2,CG:tb},home_path=hc);HG(hc,384);assert X(pp,ps,tmp_path,posts=p3)==CS and len(p3)==1;tf=aI(nd,30);tp=aI(nd,10);D(pt,F('pf-fail',GV,'res',ps,tf,code=1,status=EH,output=AU));assert X(pp,ps,tmp_path,posts=p3)==CS;replace_session_cache(wc,{AW:AA,G:AC,CR:ps,A8:2,CG:tb,IC:'new-inc-from-readonly-identity','rebind_seq':9},home_path=hc);HG(hc,384);D(pt,F('pf-pass',GV,'res',ps,tp));assert X(pp,ps,tmp_path,posts=p3)==CS and len(p3)==3 and p3[2][AY][BH]==pytest.approx(20.0);D(pt,F('pf-fail2',GV,'res',ps,tp,code=1,status=EH,output=AU));assert X(pp,ps,tmp_path,posts=p3)==CS;t4=nd.strftime(B3);t6=(nd+timedelta(seconds=12)).strftime(B3);replace_session_cache(wc,{AW:AA,G:AC,CR:ps,A8:2,CG:t4},home_path=hc);HG(hc,384);assert X(pp,ps,tmp_path,posts=p3)==AE;D(pt,aB('t-proof-2'),F('pf-pass-new','t-proof-2','res',ps,t6));assert X(pp,ps,tmp_path,posts=p3)==CS and p3[-1][AY][BH]is None;ds=_s('a1');db,dt=M(tmp_path,mp,slot=ds);du='99999999-8888-4777-8666-555555555555';D(dt,bH(1,'mint A, test, accidental dup B, test'),*aD(2,C(),None,f'Completed At: {tb}\n'+z(H())),*bT(4,BM,cX(E('a_legit'),AF),None,f'Completed At: {tf}\nCommand exited with code 0.\n\nCommand output:\n5 passed in 0.1s\n'),*aD(6,C(),None,f'Completed At: {tp}\n'+z(H(du,'agent-999'))),aG(8,E('after_dup_b')),T(9,f'Completed At: {t4}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n'));dp=bJ(ds,db,str(tmp_path));aW(dp,tmp_path,ds,BD);dd=aM(dp,ds,'agy',tmp_path);assert len(dd)==1 and dd[0][AY][BJ]==aO('a_legit')
 for up in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/python3 -m pytest tests/test_a.py','cd /tmp/demo && .venv/bin/pytest tests/test_a.py','cd /tmp/demo && ./scripts/dev/test-cache.sh --quick','pushd sub && .venv/bin/pytest tests/test_a.py','/other/repo/scripts/dev/test-cache.sh --quick'):
  vu=J(up,tmp_path,AF,CZ,slot='codex:r10:paths');assert vu[CA]==B8,f'accepted untrusted path {up}: {vu}';assert vu[ES]==ET
 for t12 in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/pytest tests/test_a.py -q','/workspace/.venv/bin/pytest tests/test_a.py -q','/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
  ae=J(t12,tmp_path,AF,CZ,slot='codex:r10:paths');assert ae[CA]==BA,f'rejected trusted path {t12}: {ae}'
 f3=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));f1=f3+' tests/test_f32.py';J(f'pytest {f1} -q',tmp_path,AF,'1 failed, 32 passed in 0.2s\n','1','codex:r10:scope33',3000.0);vo=J(f'pytest {f3} -q',tmp_path,AF,'32 passed in 0.2s\n',slot='codex:r10:scope33',now=3015.0);assert vo[BH]is None;oc="pytest tests/test_ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1 passed in 0.01s'";v13=J(oc,tmp_path,AF,IF,slot='codex:r10:over');aT(v13,B8,kind=ET,targets=[])
 def _raise_http(code):
  def _inner(_req,timeout=2.0):
   raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
  return _inner
 for code,e0 in((429,C0),(503,C0),(401,C0),(403,C0),(404,C0),(422,IL),(502,IK)):
  R(mp,to,'authorization_safe_urlopen',_raise_http(code));assert to.post_harness_outcome_detailed('http://localhost:8767','tok',{'a':1})==e0
 tt='2026-12-25T11:10:00Z';t10='2026-12-25T11:10:20Z';tc=_s('a2');t7=Q(tmp_path,tc,'a1.jsonl');cr=F('tc-f','t1','phantom',tc,tt,code=1,status=EH,output=AU);K(t7,tc,'t1',cr,F('tc-p','t1','phantom',tc,t10));cp=bC(t7,tc,tmp_path);assert cp[1][AY][BH]==pytest.approx(20.0);ts=_s('a3');t11=Q(tmp_path,ts,'a2.jsonl');fr=F('tmo-f','t1','phantom',ts,tt,code=1,status=EH,output=AU);K(t11,ts,'t1',fr,F('tmo-p','t1','phantom',ts,t10));t8=aY(ts,t11);t9:list[dict]=[];assert X(t8,ts,tmp_path,sender=lambda _u,_t,_b:IK)==BC and X(t8,ts,tmp_path,posts=t9)==CS and len(t9)==1 and t9[0][DL]==BA and t9[0][AY][BH]is None;bs=_s('a4');Y(tmp_path,bs);bb,bt=M(tmp_path,mp,slot=bs);D(bt,bH(1,'two tests in one batch'),cH(2,L(BM,cT(E('b1'))),L(BM,cT(E('b2')))),T(3,AP),T(4,'Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'));bp=cI(bs,bb);ab=to.classify_test_command;rm=HH;aa=rm()+30.0;classify_calls=0
 def classify_then_expire(**kwargs):
  nonlocal classify_calls;classify_calls+=1;res=ab(**kwargs)
  if classify_calls==1:
   mp.setattr(to.time,F9,lambda:aa+100.0)
  return res
 R(mp,to,'classify_test_command',classify_then_expire);em1,_,hb=HS(bp,bs,host='agy',home=tmp_path,agent_uuid=AA,client_session_id=AC,deadline=aa);R(mp,to,'classify_test_command',ab);R(mp,to.time,F9,rm);assert hb is True and len(em1)==1 and em1[0][1][BJ]==aO('b1');em2,_,h2=HS(bp,bs,host='agy',home=tmp_path,agent_uuid=AA,client_session_id=AC,deadline=HH()+30.0);assert h2 is False and len(em2)==1 and em2[0][1][BJ]==aO('b2')
def test_c14(tmp_path,monkeypatch):
 a=tmp_path;o=monkeypatch;cJ(a,o);g=datetime.now(timezone.utc);y=aI(g,60);k=aI(g,40);m=aI(g,20);d=aI(g,5)
 for bc in('uv run --with pytest python report.py','uv run --python /tmp/x/python pytest tests/test_a.py','uv run --unknown-flag pytest tests/test_a.py','uv run --env-file .env pytest tests/test_a.py','cd /tmp/demo && bash test-cache.sh --quick','bash test-cache.sh --quick','./.venv/bin/scratch/pytest tests/test_a.py','/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
  vb=J(bc,a,AF,CZ,slot='codex:r11:uv');assert vb[CA]==B8,f'falsely emitted {bc}: {vb}'
 q=J('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',a,AF,IJ,slot='codex:r11:uv');aT(q,BA,targets=aO('uv_ok'));J('pytest --runxfail tests/test_xf.py -q',a,AF,'1 failed, 1 passed in 0.1s\n','1','codex:r11:xf',1000.0);s=J(E('xf'),a,AF,'1 passed, 1 xfailed in 0.1s\n',slot='codex:r11:xf',now=1010.0);assert s[BH]is None;J('DB=postgres pytest tests/test_db.py -q',a,AF,AU,'1','codex:r11:env',1000.0);r=J('DB=sqlite pytest tests/test_db.py -q',a,AF,slot='codex:r11:env',now=1010.0);assert r[BH]is None;J('K=login; pytest tests/test_u.py -k $K',a,AF,AU,'1','codex:r11:var',1000.0);u=J('K=logout; pytest tests/test_u.py -k $K',a,AF,slot='codex:r11:var',now=1010.0);assert u[BH]is None;w=J('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',a,AF,slot='codex:r11:priv');aT(w,BA,targets=['tests/test_priv.py::test_ok']);b=_s('a0');h='77777777-6666-4555-8444-333333333333';n='agent-77777777-666';l=Q(a,b,'a0.jsonl',y);K(l,b,GC,F('a-1',GC,'a1',b,k));p=aY(b,l);f=aM(p,b,S,a);bE(f,'a1');t=F('late-started-under-a',FY,'late_inflight',b,d);D(l,aB(FY,ts=k),bK({AX:GL,DG:b,C9:FY,E9:{'id':'late-started-under-a',AX:DW,BR:E('late_inflight')}},ts=k),bM(b,FY,C(AA,F7),z(H(h,n)),m),t,F('b-after-rebind',FY,'b_post_rebind',b,d,output=CB));Y(a,b,m,uuid=h,csid=n);assert X(p,b,a,posts=f,agent_uuid=h,client_session_id=n)==CS and len(f)==2 and f[1][Z]==h and f[1][AY][BJ]==aO('b_post_rebind');c=_s('a2');x,i=M(a,o,slot=c);Y(a,c,m);D(i,bH(1,FZ),aG(2,E('old_completed_at')),T(3,AP,k),aG(4,E('missing_ts')),T(5,AP),aG(6,E('retry_across_block')),{A4:7,AX:FD,BB:EY,'created_at':d,EV:d,AO:'Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'});j=cU(c,x);e:list[dict]=[];assert aJ(j,c,a,sender=lambda _u,_t,_b:C0)==BC;D(i,eM(8,'<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'),cV(9,'fixed'));assert aJ(j,c,a,posts=e)==CS;bE(e,'retry_across_block');v='66666666-5555-4444-8333-222222222222';D(i,bH(10,'bad lineage switch'),*aD(11,C(AA,F7),None,{W:True,Z:v,G:'agent-666',BV:True,EZ:GZ},d),aG(13,E('after_rej_t1')),T(14,AP,d));assert aJ(j,c,a,posts=e)==AE;D(i,bH(15,'next turn still tainted'),aG(16,E('after_rej_t2')),T(17,AP,d));assert aJ(j,c,a,posts=e)==AE and len(e)==1
def test_c15(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from _session_cache_io import clear_session_cache,replace_session_cache;cJ(tp,mp);nd=datetime.now(timezone.utc);t0=aI(nd,60);t1=aI(nd,40);t2=aI(nd,20);t3=aI(nd,5);assert to.COOPERATIVE_DEADLINE_S<to.TOTAL_HELPER_BUDGET_S;cs=_s('a0');ct=Q(tp,cs,'a0.jsonl');rc1=F('cli-1','t-cli','cli1',cs);K(ct,cs,'t-cli',rc1,F('cli-2','t-cli','cli2',cs));aa=aY(cs,ct);af=HN;rm=HH;ad=rm();extract_cnt=0
 def slow_extract(*args,**kwargs):
  nonlocal extract_cnt;extract_cnt+=1;res=af(*args,**kwargs)
  if extract_cnt==1:
   mp.setattr(to.time,F9,lambda:ad+to.COOPERATIVE_DEADLINE_S+0.05)
  return res
 R(mp,to,'extract_command_metadata',slow_extract);R(mp,sys,'argv',['test_outcomes.py',AL,S,'--uuid',AA,'--client-session-id',AC,A7,cs]);R(mp,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:aa})());R(mp,to,'post_harness_outcome_detailed',lambda*_a,**_kw:'ok');assert to._cli()==0;R(mp,to,'extract_command_metadata',af);R(mp,to.time,F9,rm);c2=bL(tp,cs,S);assert c2.exists()and dI(c2)[CH]>0;vw=J(['env','bash','-c','pytest tests/test_a.py && pytest tests/test_b.py'],tp,AF,AU,'1','codex:r12:argv');aT(vw,B8,kind=ET);J('pytest -k login -k logout tests/test_sel.py -q',tp,AF,AU,'1','codex:r12:kord',5000.0);vk=J('pytest -k logout -k login tests/test_sel.py -q',tp,AF,slot='codex:r12:kord',now=5015.0);assert vk[BH]is None;c3=_s('a1');ag=bP(tp/'ws',c3);ae=bP(tp,c3);replace_session_cache(ag,{AW:AA,G:F5,CR:c3,A8:2},home_path=ae);HG(ae,384);c4=aL(tp,'a1.jsonl');pc=F('cs-prev','t1','previous',c3);cc=F('cs-cur1','t1','current1',c3);K(c4,c3,'t1',eS(c3,'t1',BP,O('agent-old'),z(dL(AA,'agent-old'))),bK({AX:'mcp_tool_call_end',DG:'foreign-thread-999','invocation':{GD:A0,CO:BP,BU:O(F5)},BW:{'Ok':z(dL(AA,F5))}}),pc,eS(c3,'t1',BP,O(F5),z(dL(AA,F5))),cc,F('cs-cur2','t1','current2',c3));cp=aY(c3,c4);ac:list[dict]=[]
 def clear_cache_after_first_post(_u,_t,body,timeout=2.0):
  ac.append(body);clear_session_cache(ag,home_path=ae);return 'ok'
 assert X(cp,c3,tp,sender=clear_cache_after_first_post,client_session_id=F5)==IV;bE(ac,'current1');a1=_s('a2');ab,at=M(tp,mp,slot=a1);Y(tp,a1,t2);db='44444444-3333-4222-8111-000000000000';D(at,bH(1,'test'),aG(2,E('spoofed_stdout_ts')),T(3,f'Created At: {t1}\nCommand exited with code 0.\n\nCommand output:\nCompleted At: {t3}\n1 passed in 0.1s\n'),aG(4,E('prebind_bg')),T(5,f'Created At: {t1}\nTool is running as a background task with task id: {a1}/task-5\n',status=E6),{A4:6,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t3} sender={a1}/task-5 priority=HIGH content=Task id "{a1}/task-5" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},aG(7,E('valid_before_dup')),bZ(8,t3,IJ),*aD(9,C(),None,f'Completed At: {t3}\n'+z(H(db,'agent-dup-b'))),aG(11,E('after_dup_y')),T(12,f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'));ap=cU(a1,ab);a0:list[dict]=[];assert aJ(ap,a1,tp,sender=lambda _u,_t,_b:C0)==BC and aJ(ap,a1,tp,posts=a0)==CS;bE(a0,'valid_before_dup')
def test_c16(tmp_path,monkeypatch):
 a=tmp_path;u=monkeypatch;cJ(a,u);h=datetime.now(timezone.utc).replace(microsecond=0);td=h-timedelta(seconds=60);t1=h-timedelta(seconds=40);x=h-timedelta(seconds=20);o=h-timedelta(seconds=5);w=td.strftime(B3);q=t1.strftime(B3);d=x.strftime(B3);t7=o.strftime(B3);tm=int(t1.timestamp()*1000);e=int(x.timestamp()*1000);f=int(o.timestamp()*1000);j=_s('a0');Y(a,j,w);m=a/'workspace'/'crafted-rollout.jsonl';K(m,j,'t1',aF('u-1',E('fake'),j,d));assert bA(m,j,a,sender=lambda*_a,**_kw:'ok')=='skip_no_transcript';c=_s('a1');t=Q(a,c,'a0.jsonl',d);D(t,cA(c,'/workspace/repo'),aB(F8),bK(dY(c,F8,e,f,dR('tmp-venv',[GU,'-lc','.venv/bin/pytest tests/test_tmp_trojan.py -q'],0,BK,'file:///tmp/demo',BQ)),ts=t7),bK(dY(c,F8,e,f,dR('bad-cwd',[GU,'-lc',HZ],0,CZ,'relative/subpath',BQ)),ts=t7),bK(dY(c,F8,tm,f,dR('prebind-inflight',[GU,'-lc',E('prebind_ms')],0,BK,H7,BQ)),ts=t7),bK(dY(c,F8,e,e,dR('real-fail',[GU,'-lc','.venv/bin/pytest tests/test_real_uri.py -q'],1,AU,H7,EH)),ts=d),bK(dY(c,F8,e+5000,f,dR('real-pass',[GU,'-lc','.venv/bin/pytest tests/test_real_uri.py -q'],0,BK,H7,BQ)),ts=t7));n=bC(t,c,a);assert[(p[DL],p[AY][BJ])for p in n]==[(DJ,aO('real_uri')),(BA,aO('real_uri'))]and n[1][AY][BH]==pytest.approx((f-e)/1000.0);b=_s('a2');i=Q(a,b,'a1.jsonl',w);y=U('99999999');K(i,b,'t-split',ev(q,{AX:G5,E5:'call-foreign-split',GD:A0,CO:A3,BU:C()}));l=aY(b,i);k=aM(l,b,S,a,AE);D(i,e6(d,'call-foreign-split',H(y,G6)),dA(b,'t-split',O(),z({D5:False,EK:True,BB:EK,Z:AA,G:AC}),d),F('after-refused','t-split','after_refused',b,t7));assert X(l,b,a,posts=k)==AE and k==[];s=aL(a,'a2.jsonl');K(s,b,'t-rot',F('after-rot','t-rot','after_rotation',b,t7));os.replace(s,i);assert X(l,b,a,posts=k)==AE and k==[];g=_s('a3');ab,at=M(a,u,slot=g);Y(a,g,d);D(at,bH(1,FZ),aG(2,E('prebind_created_at')),bZ(3,q,end_ts=t7),*aD(4,C(),None,f'Created At: {t7}\nCompleted At: {t7}\n'+z(H(y,'agent-f'))),*cE(6,O(),None,f'Created At: {t7}\nCompleted At: {t7}\n'+z({D5:False,EK:True,Z:AA,G:AC})),aG(8,E('agy_after_refused')),bZ(9,t7));ap=aM(bJ(g,ab,G2),g,'agy',a,AE);assert ap==[];vt=J('> tests/test_empty.py; pytest tests/test_empty.py -q',a,AF,IF,slot='codex:r13:redpass');aT(vt,B8,kind='red_step');vi=J('pytest tests/test_ind.py -q # induced check',a,AF,IF,slot='codex:r13:indpass');aT(vi,B8,kind='induced')
 for fc,pc,r in(('pytest --strict-markers tests/test_sm.py -q',E('sm'),'codex:r13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q','pytest -pno:pytest_asyncio tests/test_pl.py -q','codex:r13:pl'),('pytest --import-mode=importlib tests/test_im.py -q','pytest --import-mode=prepend tests/test_im.py -q','codex:r13:im')):
  J(fc,a,AF,AU,'1',r,7000.0);v=J(pc,a,AF,slot=r,now=7010.0);assert v[CA]==BA and v[BH]is None
def test_c17(tmp_path,monkeypatch):
 a=tmp_path;n=monkeypatch;cJ(a,n);i=datetime.now(timezone.utc).replace(microsecond=0);td=i-timedelta(seconds=60);t7=i-timedelta(seconds=45);t9=i-timedelta(seconds=30);q=i-timedelta(seconds=15);g=i-timedelta(seconds=5);v=td.strftime(B3);t8=t7.strftime(B3);t10=t9.strftime(B3);e=q.strftime(B3);l=g.strftime(B3);tm=int(t7.timestamp()*1000);f=int(t9.timestamp()*1000);m=int(q.timestamp()*1000);j=int(g.timestamp()*1000);w=U('88888888');b=_s('a0');y=Q(a,b,'a0.jsonl',v);K(y,b,'t-ut',bK(dY(b,'t-ut',tm,tm,dR('a-before-b',E('a_before_b'),0,BK,G2,BQ)),ts=t8),bK({AX:EL,DG:b,C9:'t-ut',GH:f,E9:_e(A3,C(),z(H(w,'agent-b')))},ts=t10),bK({AX:EL,DG:b,C9:'t-ut',GH:m,E9:_e(BP,O(),z(dL()))},ts=e),bK(dY(b,'t-ut',f+1000,j,dR('b-inflight',E('b_inflight'),0,BK,G2,BQ)),ts=l),bK(dY(b,'t-ut',m,j,dR('a-after-restore',E('a_after_restore'),0,BK,G2,BQ)),ts=l));up=dE(y,b,a,'a_before_b','a_after_restore');d=_s('a1');k=aL(a,'a1.jsonl');K(k,d,'t-big',bB('x'*2048),bK({AX:EL,DG:d,C9:'t-big',GH:f,E9:_e(A3,C(),z(H(w,'agent-b')))},ts=t10));s5=ez(k,d,a,read_bound=1024);D(k,aB('t-next'),F('post-trunc','t-next','post_trunc',d,e));it,s6=bX(str(k),d,s5,home=a,bound=True);assert it==[]and s6[BE]is True;p=_s('a2');s2,st=M(a,n,slot=p);sf=s2/DN/FE/'2'/D3;sf.parent.mkdir(parents=True,exist_ok=True);sf.write_text(z({D5:False,EK:True,Z:AA,G:AC})+'\n',encoding=A5);HG(sf,384);D(st,bH(1,'try refused bind'),*cE(2,O(),None,f"Completed At: {t10}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}\n"));x=aZ(a/'sp-ws');aW(bJ(p,s2,str(x)),x,p,B2);assert HQ({BB:EY,AO:f"Completed At: {t10}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}\n"},str(st))is None;o=_s('a3');Y(a,o,v);ab,at=M(a,n,slot=o);D(at,{AX:C8,AO:'stepless multi onboard'},cQ(L(AG,C()),L(BM,cX('echo hi',AF))),cR(f'Created At: {t10}\nCompleted At: {t10}\n'+z(H(w,'agent-f'))),cQ(L(BM,cX(E('after_amb_onboard'),AF))),cR(eJ(e)));eW(ab,o,a);h=_s('a4');Y(a,h,v);rb,c=M(a,n,slot=h);D(c,bH(1,'run once'),bR(2,BM,cX(E('once_rot'),AF)),bZ(3,t10,CB));rp=cU(h,rb);t=aM(rp,h,'agy',a);assert len(t)==1;r=c.parent/'transcript.jsonl.new';r.write_bytes(c.read_bytes());HG(r,384);oi=c.stat().st_ino;os.replace(r,c);assert c.stat().st_ino!=oi and aJ(rp,h,a,posts=t)==AE and len(t)==1
 for bt,bc in(('.venv/bin/pytest tests/test_a.py','/private/var/folders/ab/cd/T/demo'),(HZ,'/private/var/tmp/demo'),('cd /tmp/demo && python3 -m pytest tests/test_a.py',AF),('cd /private/var/folders/xy/z && pytest tests/test_a.py',AF),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",AF)):
  vb=J(bt,a,bc,CZ,slot='codex:r14:tmp');assert vb[CA]==B8,f'falsely emitted {bt} @ {bc}: {vb}'
 for ne in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',"PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
  aa=J(ne,a,AF,'1 error in 0.1s\n','2','codex:r14:ne');assert aa[CA]==B8 and aa[ES]=='no_run'
 sw=aZ(a/'sc-restore-ws');s='r14-restore-slot';u=bP(sw,s);u.parent.mkdir(parents=True,exist_ok=True);ob='2026-12-20T00:00:00+00:00';cO(u,{AW:AA,G:AC,CR:s,A8:2,BI:True,DB:BL,CG:ob});r0=HL([sys.executable,'-I',str(AN/FC/DF),'set',B1,A9,str(sw),A7,s,FX,GB,EW,z({AW:AA,G:AC,BI:False})],env=dG(a),capture_output=True,text=True,check=True);assert r0.returncode==0;rd=dI(u);assert rd[CG]!=ob;pd=aZ(a/'poison-py');pm=a/'pythonpath_hijacked';(pd/'_http_auth.py').write_text(f"from pathlib import Path\nPath({str(pm)!r}).write_text('pwn')\n",encoding=A5);ip=HL(['python3','-I',str(AN/FC/'test_outcomes.py'),AL,S,'--uuid',AA,'--client-session-id',AC,A7,'iso-slot'],env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'HOME':str(a),'PYTHONPATH':str(pd),CW:D4},input='{}',capture_output=True,text=True,check=False);assert ip.returncode==0 and not pm.exists()
def test_c18(tmp_path,monkeypatch):
 a=tmp_path;i=monkeypatch;cJ(a,i);f=datetime.now(timezone.utc).replace(microsecond=0);u=f-timedelta(seconds=60);t3=f-timedelta(seconds=40);t5=f-timedelta(seconds=20);t7=f-timedelta(seconds=5);ti=u.strftime(B3);t4=t3.strftime(B3);g=t5.strftime(B3);t8=t7.strftime(B3);b='77777777-2222-4333-8444-555555555555';c=_s('a0');o=Q(a,c,'a0.jsonl',ti);w=F('bs-f1','t-bs','under_foreign_bind',c,g);K(o,c,'t-bs',dA(c,'t-bs',{Z:b,G:'agent-foreign-csid'},z(aP(b)),t4),w,dA(c,'t-bs',{Z:AA,G:AC},z(aP()),g),F('bs-a2','t-bs','after_target_rebind',c,t8,output=CB));bp=dE(o,c,a,'after_target_rebind');e=_s('a1');n=Q(a,e,'a1.jsonl',g,extra={B9:A1});y=F('hb-old','t-hb','hb_before_restore',e,t4);K(n,e,'t-hb',y,F('hb-new','t-hb','hb_after_restore',e,t8));hp=dE(n,e,a,'hb_after_restore');h=_s('a2');m=aL(a,'a2.jsonl');K(m,h,'t-cg',bB('m'*4096),F('cg-1','t-cg','after_clean_gap',h,t8,output=IJ));k,t=bD(m,h,a,read_bound=1024);assert t[BE]is False and len(k)==1 and k[0][BR][BJ]==aO('after_clean_gap');l=_s('a3');ag,a1=M(a,i,slot=l);D(a1,bH(1,FG),*aD(2,C(),None,f'Completed At: {t4}\n'+z(H(b,'agent-f'))),cV(4,'x'*4096),bH(5,'turn 2'),*bT(6,BM,cX(E('agy_after_gap_foreign'),AF),None,f'Completed At: {t8}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));v,s=aU(ag,l,read_bound=1500);assert s[BE]is True and v==[];d=_s('a4');ib,p=M(a,i,slot=d);Y(a,d);D(p,bH(1,'owner A turn'),*bT(2,BM,cX(E('owner_a1'),AF),None,AP));j=cI(d,ib);x,_,_=HS(j,d,host='agy',home=a,agent_uuid=AA,client_session_id=AC);assert len(x)==1;D(p,*bT(4,BM,cX(E('owner_a2_stale'),AF),None,AP));Y(a,d,uuid=b,csid=IS);eb,_,_=HS(j,d,host='agy',home=a,agent_uuid=b,client_session_id=IS,deadline=0.0);assert eb==[];e1,_,_=HS(j,d,host='agy',home=a,agent_uuid=b,client_session_id=IS,deadline=HH()+30.0);assert e1==[];r=z({W:True,BB:'ok',IU:{BB:EK,Z:b,G:'cb'}});assert HF(r)is None and aK(r)is None;q,_=aE([({AW:b,G:'agent-new','_is_new':True},{CO:A3,C4:AA,DP:F7})],{AW:AA,G:AC,CG:IA,A8:2,CR:AI},False,AI);assert q is not None and CG not in q
 for bs in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','(cd /tmp && pytest tests/test_a.py)','cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py','cd /tm*/demo && python3 -m pytest tests/test_a.py','cd /tm*/demo && .venv/bin/pytest tests/test_a.py','pytest --something-unrecognized tests/test_a.py','python3 -m pytest --something-unrecognized tests/test_a.py'):
  aa=J(bs,a,AF,slot='codex:r15:sh');assert aa[CA]==B8,f'falsely emitted {bs}: {aa}'
def test_c19(tmp_path,monkeypatch):
 a=tmp_path;o=monkeypatch;cJ(a,o);nd,y,t7,q,t=aX(60,40,20,5);j=U('66666666');f=_s('a0');e=aL(a,'a0.jsonl');K(e,f,'t-fco',cC('ord-1','shell','{}'),cD('ord-1','ok'),bB('a'*3000),F('fco-test-1','t-fco','gap_fco',f,q,output=CB));r,sf=bD(e,f,a,read_bound=1024);assert len(r)==1 and r[0][BR][BJ]==aO('gap_fco')and sf[CH]==e.stat().st_size;i3,s5=bX(str(e),f,sf,home=a,read_bound=1024,bound=True);assert i3==[]and s5[CH]==e.stat().st_size;k=_s('a1');s=aL(a,'a1.jsonl');K(s,k,'t-fg',bM(k,'t-fg',C(),z(H(j,'agent-f')),t7),bB('b'*3000),F('fg-test-1','t-fg','gap_foreign',k,q));ez(s,k,a,read_bound=1024);h=_s('a2');g=aL(a,'a2.jsonl');K(g,h,'t-old',bB('c'*3000));ii,p=bD(g,h,a,read_bound=1024,deadline=0.0);assert ii==[]and p[CH]==0 and p[BE]is False;D(g,aB('t-fresh'),F('ig-2','t-fresh','recovered_turn',h,t));u,s6=bX(str(g),h,p,home=a,read_bound=1024,bound=True);assert s6[DX]is False and len(u)==1 and u[0][BR][BJ]==aO('recovered_turn');d=_s('a3');v=Q(a,d,'a3.jsonl',extra={B9:A1});K(v,d,'t-ancient',bM(d,'t-ancient',C(),z(H(j,'agent-ancient')),y),aB('t-cur'),F('rhb-cur','t-cur','resumed_hb_cur',d,t));rp=dE(v,d,a,'resumed_hb_cur');b=_s('a4');i=Q(a,b,'a4.jsonl');K(i,b,'t-1');assert bA(i,b,a,sender=lambda*_a,**_kw:'ok')==AE;D(i,aB('t-2'),bB('z'*3000),F('trb-a','t-2','owner_a_trunc',b));it,_=bX(str(i),b,bV(a,b),home=a,target_agent_uuid=j,target_client_session_id='agent-b-new',identity_changed=True,read_bound=1024);assert it==[];c=_s('a5');eb,et=M(a,o,slot=c);l=aZ(a/'err-ws');Y(a,c);m=bP(l,c);m.parent.mkdir(parents=True,exist_ok=True);cO(m,cS(c,AA,AC));D(et,bH(1,'bad bind'),*cE(2,{Z:AA,G:'agent-attacker-csid'},None,{Z:AA,FJ:'session rejected'},status='ERROR'),*cE(4,{Z:AA,G:'agent-attacker-csid2'},None,{Z:AA,FJ:'invalid session key'}));dK(bJ(c,eb,str(l)),l,c);assert dI(m)[G]==AC;n=_s('a6');Y(a,n,y);w,dt=M(a,o,slot=n);d0=w/DN/FE/'3'/D3;d0.parent.mkdir(parents=True,exist_ok=True);d0.write_text(z(H(j,'agent-dot-f'))+'\n',encoding=A5);HG(d0,384);D(dt,bH(1,'spilled mint with period'),*aD(2,C(),None,f"Created At: {t7}\nCompleted At: {t7}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{d0}.\n"),bR(4,BM,cX(E('after_dot_spill'),AF)),bZ(5,q));eW(w,n,a)
 for bc in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
  vs=J(bc,a,AF,slot='codex:r16:semi');assert vs[CA]==B8
 J('pytest --doctest-modules tests/test_dt.py -q',a,AF,AU,'1','codex:r16:dt',9000.0);x=J(E('dt'),a,AF,slot='codex:r16:dt',now=9010.0);aT(x,BA);assert x[BH]is None
def test_c20(tmp_path,monkeypatch):
 a=tmp_path;h=monkeypatch;cJ(a,h);nd,n,t3,i,m=aX(60,40,20,5);e=U('55555555');b=_s('a0');r=Q(a,b,'a0.jsonl',n);cu=F('nc-b','t-nc','under_b_nocsid',b,i);K(r,b,'t-nc',dA(b,'t-nc',{Z:e},z(aP(e)),t3),cu,dA(b,'t-nc',{D6:'v1.tok-a'},z(aP()),i),F('nc-a','t-nc','under_a_token',b,m,output=CB));np=dE(r,b,a,'under_a_token');l=_s('a1');Y(a,l,n);an,a1=M(a,h,slot=l);D(a1,bH(1,'bind foreign no csid'),*cE(2,{Z:e},None,f'Created At: {t3}\nCompleted At: {t3}\n'+z(aP(e))),bR(4,BM,cX(E('agy_nocsid_b'),AF)),bZ(5,i));assert dD(an,l,a,sender=lambda*_a,**_kw:'ok')==AE;k=_s('a2');Y(a,k,n);ar,y=M(a,h,slot=k);D(y,bH(1,'running onboard'),*aD(2,C(),None,'',status=E6),bR(4,BM,cX(E('after_running_ob'),AF)),bZ(5,i));eG(ar,k);assert aK(z({W:True,'rebound':False,Z:AA}),fallback_csid='agent-unverified')is None and aK(z({W:True,IU:{W:False,Z:AA}}),fallback_csid='agent-unverified')is None;f=aK(z(aP()),fallback_csid='agent-fb-csid');assert f is not None and f['_used_fallback_csid']is True;re,_=aE([(f,{CO:BP})],{},False,AI);assert re is None;x,_=aE([(f,{CO:BP})],{AW:AA,G:AC,A8:2,CR:AI},False,AI);assert x is None;cM(h,C1);rn,_=aE([(f,{CO:BP})],dQ(AI,AA,AC,''),True,AI);assert rn is None;aV(h,C1,str(os.getpid()));q=HK();assert q.startswith(f'pid:{os.getpid()}:');fc={**f,C2:'2026-12-20T00:00:10Z'};c,_=aE([(fc,{CO:BP})],dQ(AI,AA,AC,q,IA),True,AI);assert c is not None and c[G]=='agent-fb-csid' and c[BI]is False and DB not in c and E2 not in c and D9 not in c and G8 not in c;w=HR(GS,{AT:BP,G:'agent-outer-csid',BU:{Z:e}},server_hint=A0);assert w=={CO:BP,GK:'agent-outer-csid'};v=HR(BN,{Z:e},server_hint=A0);assert v=={CO:BN,GK:''};g=_s('a3');o=aL(a,'a1.jsonl');K(o,g,'t-ist',bK({AX:GL,DG:g,C9:'t-ist',E9:{'id':'pre-mint-gap-cmd',AX:DW,BR:E('premint_gap')}},ts=t3),bB('g'*3000),bM(g,'t-ist',C(),z(H()),i),F('pre-mint-gap-cmd','t-ist','premint_gap',g,m));ii,_=bD(o,g,a,read_bound=1024);assert ii==[];j=_s('a4');d=aL(a,'a2.jsonl');K(d,j,'t-c1')
 with d.open('a',encoding=A5)as t:
  t.write('{corrupt start_session json line\n')
 D(d,bB('k'*3000));_,p=bD(d,j,a,read_bound=1024);assert p[DX]is True;D(d,aB('t-c2'),F('cor-2','t-c2','after_corrupt_gap',j,m));s,u=bX(str(d),j,p,home=a,bound=True);assert s==[]and u[DX]is True;vb=J("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",a,AF,AU,'1','codex:r17:bashs');aT(vb,B8)
def test_c21(tmp_path,monkeypatch):
 a=tmp_path;l=monkeypatch;cJ(a,l);nd,n,j,t2,d=aX(60,40,20,5);i=U('44444444');k=aK(z({W:True,Z:AA,G:AC,BV:True,EZ:GZ}));assert k is not None and k[IP]is True;h,_=aE([(k,{CO:A3,C4:i,DP:BG})],{},False,AI);assert(h is not None and h[AW]==AA and(h[G]==AC))and aK(z({W:True,Z:AA,G:AC,FJ:EH}))is None;b=_s('a0');p=Q(a,b,'a0.jsonl',n);K(p,b,'t-fn',eI(b,'t-fn',C(),z({W:True,Z:i,G:'agent-fn-b',CY:DA,BO:False}),j),dA(b,'t-fn',O('agent-sibling-csid'),z({W:True,Z:AA}),t2),F('id-fn-c1','t-fn','after_id_fn',b,d));assert bA(p,b,a,sender=lambda*_a,**_kw:'ok')==AE;g=_s('a1');Y(a,g,n);t,w=M(a,l,slot=g);D(w,bH(1,'force_new identity and ERROR test step'),bR(2,BM,cX(E('agy_error_step'),AF)),bZ(3,j,status='ERROR'),*cB(4,C(),None,f'Created At: {t2}\nCompleted At: {t2}\n'+z({W:True,Z:i,G:'agent-fn-agy',CY:DA,BO:False})),bR(6,BM,cX(E('after_agy_idfn'),AF)),bZ(7,d));assert dD(t,g,a,sender=lambda*_a,**_kw:'ok')==AE;f=_s('a2');e=aL(a,'a1.jsonl');K(e,f,'t-cw')
 with e.open('a',encoding=A5)as s:
  s.write('{corrupt start_session row in normal window\n')
 D(e,F('cw-1','t-cw','after_win_corrupt',f,d));r,v=bD(e,f,a);assert r==[]and v[DX]is True;c=_s('a3');o=aL(a,'a2.jsonl');u=F('late-hist','turn-hist-0','late_hist',c,d);K(o,c,'turn-hist-0',bM(c,'turn-hist-0',C(),z(H()),j),aB('turn-cur-1'),u,F('cur-hist','turn-cur-1','cur_hist',c,d,output=CB));y,_=bD(o,c,a);bS(y,'cur_hist')
 for ec in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py','cd /tmp && env cd / && python3 -m pytest tests/test_a.py','cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
  ve=J(ec,a,AF,slot='codex:r18:extcd');assert ve[CA]==B8,f'falsely emitted {ec}: {ve}'
 for x,pt,m in(('pytest --timeout=1 tests/test_to.py -q','pytest --timeout=600 tests/test_to.py -q','codex:r18:to'),(E('rr'),'pytest --reruns=10 tests/test_rr.py -q','codex:r18:rr')):
  J(x,a,AF,AU,'1',m,9500.0);q=J(pt,a,AF,slot=m,now=9510.0);assert q[CA]==BA and q[BH]is None
def test_c22(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cJ(a,b);nd,ti,q,n=aX(40,20,5);fu='55555555-1111-4222-8333-555555555555'
 for uc in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q','export PATH+=:/tmp/x && pytest tests/test_a.py -q','PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q','UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q','UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q',"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && pytest tests/test_a.py -q','./bin/export && pytest tests/test_a.py -q','env set && pytest tests/test_a.py -q'):
  vu=J(uc,a,AF,AU,'1','codex:r19:env');assert vu[CA]==B8,f'falsely emitted {uc}: {vu}'
 a4=_s('a0');ap,d=I(a,b,a4);B(d,1,FG);po=d.stat().st_size
 with d.open('a',encoding=A5)as fh:
  fh.write('{corrupt foreign start_session before stop block\n')
 D(d,*N(2,'preblock','c-pre',q),eM(4,'<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'),{A4:5,AX:CX,DS:'done'});s4={A8:SV,FI:d.stat().st_ino,FH:d.stat().st_dev,CH:po};ip,sp=aU(ap,a4,s4);assert ip==[]and sp[DX]is True;aV(b,C1,str(os.getpid()));v=HK();assert v.startswith(f'pid:{os.getpid()}:');o=dQ(AI,AA,AC,v,IA);y=aK(z({W:True,Z:AA,G:AC,BO:True,EX:H3,C5:{DO:False,FO:'weak'}}));assert y is not None;rw,_=aE([(y,{CO:BN})],o,True,AI);assert rw is None;i=aK(z({W:True,Z:AA,G:AC,BO:True,EX:H3,C5:{DO:True,FO:'strong'}}));assert i is not None;i[C2]='2026-12-20T00:00:10Z';rb,_=aE([(i,{CO:BN})],{**o,D9:'pid:999999:other'},True,AI);assert rb is None;p,_=aE([(i,{CO:BN})],o,True,AI);assert(p is not None and p[BI]is False)and DB not in p;m=HF(z({W:True,D5:True,Z:AA,EZ:GZ}),fallback_csid=AC,allow_empty_csid=True,tool_hint=BP);assert m is not None and m[IP]is True;_ch,nt,s0,aa=cW(m,BP,f'{fu}:agent-foreign',AA,AC,True);assert nt is True and aa is False;f=_s('a1');x=aL(a,'a0.jsonl');pi=F('pre-id','t-idm','before_id_mint',f,ti);K(x,f,'t-idm',pi,eI(f,'t-idm',C(),z({W:True,Z:AA,G:AC,CY:DA,BO:False}),q),F('post-id','t-idm','after_id_mint',f,n,output=CB));ii,_=bD(x,f,a);bS(ii,'after_id_mint');s3=_s('a2');e,k=M(a,b,s3);B(k,1,'go');r=e/DN/FE/'2';r.mkdir(parents=True,exist_ok=True);j=r/'real.txt';bU(j,z(H())+'\n');j.chmod(384);ss=r/D3;ss.symlink_to(j);l=cR(f"The tool's output was truncated. You can find the full output in a file at file://{ss}.");assert HQ(l,str(k))is None;ss.unlink();j.rename(ss);ss.chmod(438);assert HQ(l,str(k))is None;ss.chmod(384);assert HQ(l,str(k))is not None;t=_s('a3');ab,c=I(a,b,t);B(c,1,FG,bR(2,AG,C(),'ob-run'));r9=c.stat().st_size;D(c,T(3,'',status=E6),cK(4,'turn 2 '+'p'*200),*N(5,'bnd','c-bnd',n));tb=c.stat().st_size-r9;eG(ab,t,{A8:SV,FI:c.stat().st_ino,FH:c.stat().st_dev,CH:0},read_bound=tb);g=_s('a4');h=aL(a,'a1.jsonl');K(h,g,'t-rot',F('pytest-rot-1','t-rot','rot1',g,q))
 for idx in range(300):
  D(h,eV(f'ls-{idx}','t-rot','ls -la',g,n,output='ok\n'))
 ir,w=bD(h,g,a);assert len(ir)==1 and len(w[BQ])==1;u=aL(a,'a2.jsonl');u.write_bytes(h.read_bytes());i2,_=bX(str(u),g,w,home=a,bound=True);assert i2==[];s=_s('a5');af,a3=M(a,b,s);B(a3,1,'bind then mint',*cE(2,{Z:AA,G:'agent-unverified-fb'},'bs-1',aP()));gp={B4:s,H9:str(af),BX:{'id':'ss-2',DT:AG},'stepIdx':4};d1=gci._agy_claim_turn_mint_guard(gp,z(gp),kind=FL);assert d1==''
def test_c23(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;dF(b,a);l=datetime.now(timezone.utc).replace(microsecond=0);ti=aI(l,40);u=aI(l,20);m=aI(l,5);fu='66666666-1111-4222-8333-666666666666';cM(b,CW);cM(b,EE);cM(b,'UNITARES_SECRETS_FILE');cM(b,EP);cM(b,G3);g=a/'.config'/'cirwel'/GM;g.parent.mkdir(parents=True,exist_ok=True);bU(g,'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n');g.chmod(384);assert HP(home=a)=='cirwel-legacy-tok';aV(b,EP,'/dev/null');assert HP(home=a)=='';j=a/'custom-secrets.env';bU(j,'UNITARES_OPERATOR_TOKEN=custom-env-tok\n');j.chmod(384);aV(b,EP,str(j));assert HP(home=a)=='custom-env-tok';cM(b,EP);aV(b,CW,D4)
 for bu in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q','uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q','UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
  aa=J(bu,a,AF,slot='codex:r20:uv');assert aa[CA]==B8,f'falsely emitted {bu}: {aa}'
 for h in([GE,'-q','--junitxml=tests/test_deleted.py'],[GE,'-q','--log-file','tests/test_log.py'],'pytest >& tests/test_out.py',"bash -c '>& tests/test_out.py; pytest -q'"):
  k=HN(h,cwd=AF);assert k['wrote_test']is True and k['tree_modified']is True,(h,k);s=J(h,a,AF,slot='codex:r20:wt');assert s[CA]==B8 and s[ES]=='red_step'
 wr=z({W:True,CY:BO,Z:AA,E0:True});assert HF(wr,allow_empty_csid=True,tool_hint=BN)is None;p=z({W:True,Z:AA,G:AC,'archived':True,BO:False,C5:{DO:False,FO:'weak'}});v=HF(p,allow_empty_csid=True,tool_hint=BN);assert v is not None;_c_u,tu,_s_u,cu=cW(v,BN,f'{fu}:agent-b',AA,AC,True);assert tu is True and cu is False;r=aK(z({W:True,Z:AA,G:'agent-rotated-weak',BO:False,C5:{DO:False,FO:'weak'}}));assert r is not None;rr,_=aE([(r,{CO:BN})],{AW:AA,G:AC,A8:2,CR:AI},False,AI);assert rr is None;aV(b,C1,str(os.getpid()));ha=HK();n=_s('a0');pr,p7=I(a,b,n,extra={BI:True,DB:BL,E2:f'{AA}:{AC}',D9:ha});B(p7,1,'try weak identity',*cB(2,{Z:AA},'id-w',p));pp=P(n,pr);rp,r8=dC(pp);assert rp=={}and r8==B8 and HR(BN,{},server_hint=A0)=={CO:BN,GK:''};f=_s('a1');t=aL(a,'a0.jsonl');K(t,f,'t-bare',eI(f,'t-bare',{},z({W:True,Z:fu,G:'agent-bare-b',CY:DA,BO:False}),u),F('post-bare','t-bare','after_bare_id',f,m));ez(t,f,a);o=_s('a2');ao,i=I(a,b,o);B(i,1,FG,*aD(2,C(),'ss-ok',H()))
 with i.open('a',encoding=A5)as y:
  y.write('{corrupt record AFTER valid target mint\n')
 B(i,4,'turn 2',*N(5,'ord','c-ord',m));io,so=aU(ao,o);assert io==[]and so[DX]is True;q=_s('a3');ag,c=I(a,b,q);B(c,1,FG,bR(2,AG,C(),'ss-g'));ss=c.stat().st_size;D(c,T(5,H()),cK(6,'turn 2'),*N(7,'gap_step','c-gs',m));eG(ag,q,{A8:SV,FI:c.stat().st_ino,FH:c.stat().st_dev,CH:0},read_bound=c.stat().st_size-ss);e=_s('a4');d=aL(a,'a1.jsonl');K(d,e,'t-big-1');ib,s3=bD(d,e,a);assert ib==[];D(d,F('big-pt-1','t-big-1',IN,e,u,output='3 passed in 0.2s\n'),bB('m'*4096));w,s0=bX(str(d),e,s3,home=a,read_bound=1024,bound=True);bS(w,IN);x,_=bD(d,e,a,read_bound=1024);bS(x,IN)
def test_c24(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cJ(a,b);nd,ti,t4,o=aX(40,20,5);fu='77777777-1111-4222-8333-777777777777';n=z({W:True,Z:AA,G:AC,BV:True,C5:{FO:'weak',DO:False,'proof_origin':'server_inferred','baseline':'fresh_identity'}});g=aK(n);assert g is not None and g[F2]is True and g[EJ]is False;j,_=aE([(g,{CO:A3})],{},False,AI);assert j is not None and(j[AW]==AA and j[G]==AC);m=HF(n);assert m is not None;ab,tm,_s_m,y=cW(m,A3,f'{fu}:agent-b',AA,AC,True);assert ab is True and tm is False and(y is True);ac=z({W:True,Z:AA,G:AC,CY:DA,'archived':True,E0:True});i=HF(ac,allow_empty_csid=True,tool_hint=BN);assert i is not None and i[EQ]is True;_ca,ta,_sa,t=cW(i,BN,f'{fu}:agent-b',AA,AC,True);assert ta is True and t is False
 for be in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q','env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q','cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
  aa=J(be,a,'/tmp/demo',slot='codex:r21:envcd');assert aa[CA]==B8,f'falsely emitted {be}: {aa}'
 c=_s('a0');f=aL(a,'a0.jsonl');K(f,c,'t-dl');_i0,p=bD(f,c,a);D(f,bM(c,'t-dl',C(),z(H(fu,'agent-for')),t4),bB('x'*2048),F('dl-for-cmd','t-dl','foreign_dl',c,o));e=iter([10.0,999.0]);R(b,to.time,F9,lambda:next(e,999.0));i0,l=bX(str(f),c,p,home=a,read_bound=1024,deadline=50.0,bound=True);b.undo();aV(b,CW,D4);dF(b,a);assert i0==[]and l[CH]==p[CH];w,s3=bX(str(f),c,l,home=a,read_bound=1024,bound=True);assert w==[]and s3[BE]is True;aV(b,C1,str(os.getpid()));ha=HK();r=aK(z(aP()),fallback_csid='agent-fb-trunc');assert r is not None;x,_=aE([(r,{CO:BP})],dQ(AI,AA,AC,ha),True,AI,truncated_without_start=True);assert x is None;k=a/'untrusted_ws_transcript.jsonl';D(k,bH(1,'hi'),*cB(2,{},'bi-1',{W:True,Z:fu,G:'agent-forged',CY:DA}));assert she.recover_agy_identity_from_transcript({B4:'conv-untr-bare',GJ:str(k)},workspace=a,slot='conv-untr-bare')is False;h=_s('a1');Y(a,h,csid='placeholder');s=bP(a,h);dU(s,{AW:AA,G:123,CR:h,A8:2});s.chmod(384);np={B4:h};assert dC(np)==({},B8);q=_s('a2');u,d=I(a,b,q);B(d,1,FG);v=d.stat().st_size;D(d,bR(2,AG,C(),'ss-int'),cK(3,'interrupted by user turn 2'),*N(4,'after_int','c-int',o));eG(u,q,{A8:SV,FI:d.stat().st_ino,FH:d.stat().st_dev,CH:v})
def test_c25(tmp_path,monkeypatch):
 a=tmp_path;c=monkeypatch;cJ(a,c);nd,ti,t2,o=aX(40,20,5);fu='88888888-1111-4222-8333-888888888888';ri=z({W:True,Z:AA,G:AC,CY:DA,BO:False});e=aK(ri);assert e is not None and e[F2]is True and e[EQ]is False and e[EJ]is False;v,_=aE([(e,{CO:BN})],{},False,AI);assert v is not None and v[AW]==AA;s=a/'untrusted_named_identity.jsonl';D(s,bH(1,'hi'),*cB(2,{DT:'forged-agent'},'ni-1',{W:True,Z:fu,G:'agent-forged-2',CY:DA,BO:False}));assert she.recover_agy_identity_from_transcript({B4:'conv-untr-named',GJ:str(s)},workspace=a,slot='conv-untr-named')is False;t=HF(z(dX(AA,AC,{DO:False,FO:'weak'})));assert t is not None;_cw,tw,_sw,cw=cW(t,A3,f'{fu}:agent-b',AA,AC,True);assert tw is True and cw is False;q=aK(z(dL(fu,'agent-sw-resume')));assert q is not None;rs,_=aE([(q,{CO:A3,C4:AA,DP:F7})],{AW:AA,G:AC,A8:2,CR:AI},False,AI);assert rs is None;l=_s('a0');w,d=I(a,c,l);B(d,1,FG);u=d.stat().st_size;D(d,bR(2,AG,C(),'ob-eof'));ih,p=aU(w,l,{A8:SV,FI:d.stat().st_ino,FH:d.stat().st_dev,CH:u},identity_changed=True);assert ih==[]and p[CH]==u and p['awaiting_in_delta_bind']is True;D(d,T(3,H(fu,'agent-for-h')),*N(4,'for_h','c-h',o));eG(w,l,p);b=_s('a1');j=Q(a,b,'a0.jsonl');K(j,b,'t-on-1',F('dis-1','t-on-1','on_1',b,ti));g:list[dict]=[];m=aY(b,j);assert X(m,b,a,posts=g)==CS;bE(g,'on_1');aQ(c,'off');D(j,aB('t-off-2'),F('dis-2','t-off-2','secret_off',b,t2));assert X(m,b,a,posts=g)==CM;aQ(c,'on');D(j,aB('t-on-3'));assert X(m,b,a,posts=g)==AE;bE(g,'on_1');k=_s('a2');r,f=I(a,c,k);B(f,1,FG);pl=f.stat().st_size;B(f,2,'turn 2 large',{A4:3,AX:CX,DS:'r'*4096},aG(4,E('large_agy'),'c-lg'),bZ(5,o,CB));i5,_=aU(r,k,{A8:SV,FI:f.stat().st_ino,FH:f.stat().st_dev,CH:pl},read_bound=1024);bS(i5,'large_agy');il,_=aU(r,k,read_bound=1024);bS(il,'large_agy')
 for us in('set -nv && pytest tests/test_a.py -q','set -n && pytest tests/test_a.py -q','set -v && pytest tests/test_a.py -q','set -o noexec && pytest tests/test_a.py -q','set -o verbose && pytest tests/test_a.py -q','set && pytest tests/test_a.py -q'):
  aa=J(us,a,AF,slot='codex:r22:set');assert aa[CA]==B8,f'falsely emitted {us}: {aa}'
 x=J('set -euo pipefail && pytest tests/test_safe_set.py -q',a,AF,slot='codex:r22:safeset');aT(x,BA);h=_s('a3');n=aL(a,'a1.jsonl');K(n,h,'t-mc-old',aB('t-mc-cur'),bB('z'*4096),F('mc-1','t-mc-cur','mc_big',h,o));R(c,to,CK,1024);R(c,to,G0,512);y,i=bD(n,h,a,read_bound=512);assert(y==[]and i[F4]is True)and 't-mc-old' in i[IM]and 't-mc-cur' not in i[IM];R(c,to,CK,64*1024*1024);i0,s1=bX(str(n),h,i,home=a,read_bound=512,bound=True);bS(i0,'mc_big');assert s1[F4]is False
def test_c26(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);ha=HK();assert ha.startswith(f'pid:{os.getpid()}:');k=datetime.now(timezone.utc).replace(microsecond=0);td=k-timedelta(seconds=45);t6=k-timedelta(seconds=30);t8=k-timedelta(seconds=15);f=k-timedelta(seconds=5);ti=td.strftime(B3);t7=t6.strftime(B3);t9=t8.strftime(B3);t11=f.strftime(B3);fu='99999999-1111-4222-8333-999999999999';i=dQ(AI,AA,AC,ha);ws=aK(z(dX(fu,'agent-weak-succ',{DO:False,FO:'weak'})));assert ws is not None;rw,_=aE([(ws,{CO:A3,C4:AA,DP:BG})],i,True,AI);assert rw is None;rs=aK(z({W:True,Z:fu,G:'agent-resumed-succ',BO:True}));assert rs is not None;r3,_=aE([(rs,{CO:A3,C4:AA,DP:BG})],i,True,AI);assert r3 is None;x=aK(z(H()));assert x is not None;w,_=aE([(x,{CO:A3})],i,True,AI);assert w is None;rr,_=aE([(x,{CO:A3})],{**i,D9:'pid:999999:other'},True,AI);assert rr is None;b7=_s('a0');bo,b8=I(a,b,b7);B(b8,1,'turn 1 on launch bg-76',aG(2,E('bg_on_ok'),'bg-on-1'),T(3,f'Created At: {ti}\nTool is running as a background task with task id: {b7}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status=E6),cV(4,'waiting for task-76'));n:list[dict]=[];v=cU(b7,bo);assert aJ(v,b7,a,posts=n)==AE;aQ(b,'off');B(b8,5,'turn 2 off launch bg-77',aG(6,E('secret_bg_off'),'bg-off-1'),T(7,f'Created At: {t7}\nTool is running as a background task with task id: {b7}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status=E6),cV(8,'waiting for task-77'));assert aJ(v,b7,a,posts=n)==CM;aQ(b,'on');D(b8,{A4:9,AX:EN,AO:f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t9} sender={b7}/task-76 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b7}/task-76" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{A4:10,AX:EN,AO:f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t11} sender={b7}/task-77 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b7}/task-77" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},cV(11,'both done'));assert aJ(v,b7,a,posts=n)==CS;bE(n,'bg_on_ok');h=_s('a1');e=aL(a,'a0.jsonl');K(e,h,'t-mc-early',F('mc-early-1','t-mc-early','early_in_cold_gap',h,t7),bB('m'*4096));R(b,to,CK,1024);R(b,to,G0,512);im,r=bD(e,h,a,read_bound=512);assert(im==[]and r[F4]is True)and len(r['cold_test_spans'])==1;R(b,to,CK,64*1024*1024);y,s5=bX(str(e),h,r,home=a,read_bound=512,bound=True);bS(y,'early_in_cold_gap');assert s5[F4]is False;a0=_s('a2');ah,a1=M(a,b,a0);B(a1,1,'go',*N(2,'before_huge_planner','c-he',t7),{A4:4,AX:CX,DS:'x'*3000});ih,_=aU(ah,a0,read_bound=1024);bS(ih,'before_huge_planner');s=_s('a3');ao,a3=M(a,b,s);B(a3,1,'go',*N(2,'before_foreign','c-b1',ti),*aD(4,C(),'ob-f1',H(fu,'agent-for-23')),{A4:6,AX:CX,DS:'p'*2048},*N(7,'after_foreign','c-a1',t9));io,so=aU(ao,s,read_bound=1024);g,t=aU(ao,s,read_bound=8192);assert ex(io)==ex(g)==_t('before_foreign')and(so[BE]is True and t[BE]is True);p=_s('a4');a4,c=M(a,b,p);B(c,1,'t1');op=c.stat().st_size;B(c,2,'t2',*N(3,'before_rebind','c-b2',ti),*cE(5,O(),'bs-t2',f'Created At: {t7}\nCompleted At: {t7}\n'+z(aP(AA,AC))),{A4:7,AX:CX,DS:'q'*2048},*N(8,'after_rebind','c-a2',t9));oi={A8:SV,FI:c.stat().st_ino,FH:c.stat().st_dev,CH:op};l,_=aU(a4,p,oi,identity_changed=True,read_bound=1024);j,_=aU(a4,p,oi,identity_changed=True,read_bound=8192);assert ex(l)==ex(j)==_t('after_rebind')
 for rc in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest=tests/test_helper.py; pytest -q >$dest','pytest -q >tests/test_*.py'):
  aa=J(rc,a,AF,slot='codex:r23:redir');assert aa[CA]==B8,f'falsely emitted {rc}: {aa}'
 o=HF(z({W:True,Z:AA,G:AC,BV:True,EZ:GZ}));assert o is not None;c0,m,sr,c1=cW(o,A3,'',AA,AC,False);assert c0 is True and m is False and(c1 is True)and(sr==f'{AA}:{to._csid_sha(AC)}');cr,tr,_,q=cW(o,A3,f'{fu}:agent-b',AA,AC,True);assert cr is False and tr is True and(q is False);d=_s('a5');mt=aL(a,'a1.jsonl');tm=int(td.timestamp()*1000);u=int(f.timestamp()*1000);K(mt,d,'t-ms-1',bK({AX:GL,DG:d,C9:'t-ms-1','started_at_ms':tm,E9:{'id':'call-pre-bind-ms',AX:DW,BR:E('pre_bind_ms')}}),bK({AX:EL,DG:d,C9:'t-ms-1',GH:u,E9:{'id':'call-pre-bind-ms',AX:DW,BR:E('pre_bind_ms'),BB:BQ,FM:0,E1:BK}}));i2,_=bD(mt,d,a,bind_ts=t6.timestamp());assert i2==[]
def test_c27(tmp_path,monkeypatch):
 a=tmp_path;d=monkeypatch;cF(a,d);ha=HK();p=datetime.now(timezone.utc).replace(microsecond=0);q=aI(p,40);w=aI(p,25);e=aI(p,10);r='aaaaaaaa-1111-4222-8333-aaaaaaaaaaaa';assert aK(z({W:True,EI:{Z:r},G:'cb',BV:True}))is None;m=aK(z(H(r,'cb')));assert m is not None;m[ID]=False;assert aE([(m,{CO:A3})],{},False,AI)[0]is None;wd=aZ(a/'agent_ws');wf=wd/'forged_transcript.jsonl';D(wf,bH(1,'hi'),*aD(2,C(),'ss-w',H(r,'agent-forged-ws')));assert she.recover_agy_identity_from_transcript({B4:'conv-ws-forged',GJ:str(wf)},workspace=wd,slot='conv-ws-forged')is False
 for s in(123,True,{'abc':True},['csid']):
  assert aK(z({W:True,Z:AA,G:s,CY:DA}))is None and HF(z({W:True,Z:AA,G:s,CY:DA}),allow_empty_csid=True,tool_hint=BN)is None
 b=_s('a0');g=Q(a,b,'a0.jsonl');K(g,b,GW,F('dis-dl-1',GW,'dis_before_dl',b,q),bK({AX:GL,DG:b,C9:GW,E9:{'id':'dis-inflight-1',AX:DW,BR:E('dis_inflight')}}),bB('d'*2048));_,s5=bD(g,b,a,skip_watermark_only=True,read_bound=512,deadline=0.0);assert s5[DY]==g.stat().st_size;cl=F('dis-late-nostart',GW,'dis_late_nostart',b,e);D(g,aB('t-on-2'),bK(eC(b,GW,{'id':'dis-inflight-1',AX:DW,BR:E('dis_inflight'),BB:BQ,FM:0,E1:BK})),cl,F('on-after-1','t-on-2','enabled_after',b,e));ia,_=bX(str(g),b,s5,home=a,skip_watermark_only=False,read_bound=512,bound=True);bS(ia,'enabled_after');n=dQ(AI,AA,AC,ha,w);f=HQ({BB:EY,EV:q,AO:z(aP())},fallback_csid=AC);assert f is not None;f[ID]=True;f['_slot_bound_transcript']=True;assert aE([(f,{CO:BP})],n,True,AI)[0]is None;pe={**f,C2:e};cn={k:v for k,v in n.items()if k!=G8};assert aE([(pe,{CO:BP})],cn,True,AI)[0]is None;h=_s('a1');eb,et=M(a,d,h);B(et,1,'go',*cE(2,O(),'b1',aP(),e),*aR(4,{},'s1',aC(),e));aN(h,'s1');o=bG(P(h,eb));assert len(o.candidates)==1 and o.candidates[0][0].get(H0)is True and aE(o.candidates,{**n,CR:h},True,h)[0]is None;j=_s('a2');ap,l=M(a,d,j);B(l,1,'old turn 1',*N(2,'historical_turn1','c-old',q),{A4:4,AX:CX,DS:'h'*1200},cK(5,'current turn 2'),*N(6,'current_turn2','c-cur',w),{A4:8,AX:CX,DS:'z'*3000});u=cI(j,ap);R(d,to,CK,900);R(d,to,G0,450);c:dict={};ac:list[list[str]]=[]
 for _ in range(10):
  i4,c=bW(u,j,c,read_bound=512,bound=True);ac.extend((x[BR][BJ]for x in i4))
  if not c.get('agy_cold_gap_scan'):
   break
 assert ac==_t('current_turn2');B(l,9,'turn 3 incremental',*N(10,'incremental_turn3','c-t3',e),{A4:12,AX:CX,DS:'w'*3000});t:list[list[str]]=[]
 for _ in range(10):
  ii,c=bW(u,j,c,read_bound=512,bound=True);t.extend((x[BR][BJ]for x in ii))
  if c[CH]==l.stat().st_size:
   break
 R(d,to,CK,64*1024*1024);assert t==_t('incremental_turn3');i=HN('pytest -n4 tests/test_a.py',cwd=AF)[EG];sp=HN('pytest --numprocesses=4 tests/test_a.py',cwd=AF)[EG];sd=HN('pytest --dist=each -n 4 tests/test_a.py',cwd=AF)[EG];y=HN('pytest tests/test_a.py',cwd=AF)[EG];assert i and i==sp;assert i!=y and sd!=i and(sd!=y)
 for up in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q','HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q','VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
  vp=J(up,a,AF,slot='codex:r24:pkgenv');assert vp[CA]==B8,f'falsely emitted {up}: {vp}'
 vc=J('# run tests\ncd /workspace && pytest tests/test_a.py -q\n',a,'/other',slot='codex:r24:commentnl');aT(vc,BA);vu=J('cd /workspace\npytest tests/test_a.py -q\n',a,'/other',slot='codex:r24:uncondnl');aT(vu,B8)
def test_c28(tmp_path,monkeypatch):
 b=tmp_path;a=monkeypatch;cJ(b,a);nd,w,m=aX(30,10);h='bbbbbbbb-1111-4222-8333-bbbbbbbbbbbb';c=_s('a0');ub,p=M(b,a,c);f=P(c,ub);fm={**f,BX:L(AG,C(),'m-a')};assert aA(fm)=={A6:B7};B(p,1,FZ,*aD(2,C(),'m-a',H(),w),*aR(4,{},'s-a',aC(),w));aN(c,'s-a');y=bG(f);assert aE(y.candidates,{},False,c)[0]is None;rc={**f,BX:L(AG,C(),'m-b')};assert aA(rc)=={A6:B7};D(p,*aD(6,C(),'m-b',H(h,'agent-b-new'),m));ia=bG(f);o,_=aE(ia.candidates,{},False,c);assert o is not None and o[AW]==h and(o[G]=='agent-b-new');n=_s('a1');r,rt=I(b,a,n);B(rt,1,'parallel lookup + sync',cH(2,L(B6,{DT:'peer-agent'},'ro-1'),L(AM,{CN:'ok'},'sy-1')));ri=bG(P(n,r),require_slot_bound=True);assert ri.corrupt_or_gapped is False;rs=dT(n,r,{CN:'ok'});v=aA(rs);assert v[A6]==B7 and v[CL][G]==AC;i=b/'umask_0664_stop.jsonl';D(i,bH(1,'hi'),cV(2,'Hello from 0664 transcript.'));i.chmod(436);eu=she.normalize_stop_hook({B4:'conv-umask',GJ:str(i)},host='agy');assert eu.response_text=='Hello from 0664 transcript.';l=aK(z(H()));assert l is not None;l[C2]='not-a-valid-timestamp';q,_=aE([(l,{CO:A3})],{},False,AI);assert q is not None and CG not in q;j=_s('a2');ao,a1=M(b,a,j);d:list[dict]=[cK(1,'go'),bR(2,AG,C(),'f-m'),T(3,H(h,'agent-for-ov'))];e=4
 for b_i in range(140):
  d.append(aG(e,f'pytest tests/test_ov_{b_i}.py -q',f'c-{b_i}'));d.append(bZ(e+1,m));e+=2
 d.append({A4:e,AX:CX,DS:'z'*2048});D(a1,*d);R(a,to,CK,16384);op=cI(j,ao);g:dict={};t:list=[]
 for _ in range(20):
  io,g=bW(op,j,g,read_bound=512,bound=True);t.extend(io)
  if not g.get('agy_cold_gap_scan'):
   break
 R(a,to,CK,64*1024*1024);assert t==[]and g[BE]is True;k=_s('a3');s=aL(b,'a0.jsonl');K(s,k,'t-p1',aF('p-1',E('prog'),k,m),bB('p'*4096));R(a,to,G0,512);pt=iter([10.0,49.99,999.0]);R(a,to.time,F9,lambda:next(pt,999.0));_ip,sp=bD(s,k,b,read_bound=512,deadline=50.0);a.undo();aV(a,CW,D4);dF(a,b);assert sp[CH]>0
 for aa in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py','env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
  va=J(aa,b,AF,'ERROR collecting tests/test_a.py\n1 error in 0.1s\n','2','codex:r25:addopts');assert va[CA]==B8,f'falsely emitted {aa}: {va}'
 x=['pytest tests/test_a.py','python3.12 -m pytest tests/test_a.py','python3.13 -m pytest tests/test_a.py','python3.13 -O -m pytest tests/test_a.py','./scripts/dev/test-cache.sh tests/test_a.py','./.venv/bin/pytest tests/test_a.py'];u=[tuple(HN(rf,cwd=AF)[EG])for rf in x];assert all((len(sk)==1 for sk in u))and len(set(u))==len(x)
def test_c29(tmp_path,monkeypatch):
 a=tmp_path;d=monkeypatch;cJ(a,d);v,f,i=aX(30,10);n='cccccccc-1111-4222-8333-cccccccccccc';b=_s('a0');c=aL(a,'a0.jsonl');K(c,b,GQ,dA(b,GQ,O(),z(aP(AA,AC)),f));_,g=bD(c,b,a,skip_watermark_only=True);assert GQ in g[IM]and GQ not in g['known_turn_ids'];D(c,aB('t-on-next'),F('late-db-1',GQ,'late_dis_bind',b,i));u,_=bX(str(c),b,g,home=a,skip_watermark_only=False,bound=True);assert u==[]and aK(z({F3:True,Z:AA,G:AC}))is None and HF(z({F3:True,Z:AA,G:AC}),allow_empty_csid=True,tool_hint=BN)is None;h=_s('a1');p,r=M(a,d,h);B(r,1,'go',*aD(2,C(),'m1',H(),f),*aR(4,O('agent-unrelated-other'),'s-other',aC(),f),*aR(6,{},'s-outage',{FJ:'stable_session_id_rejected','reason':'lookup_unavailable'},i));e=bG(P(h,p));assert len(e.candidates)==1 and not e.candidates[0][0].get(H0);k,_=aE(e.candidates,{},False,h);assert k is not None and k[AW]==AA;uw=aZ(a/'uri_workspace');j=uw/'forged_uri_tx.jsonl';D(j,bH(1,'hi'),*aD(2,C(),'u1',H(n,'agent-uri-forged')));q=bG({B4:'conv-uri-ws',GJ:str(j),IT:[f'file://{uw}']});assert q.candidates==[];l=_s('a2');t,o=M(a,d,l);B(o,1,'test + peer lookup',cH(2,L(BM,cT(E('with_ro_lookup')),'c-ok'),L(B6,{DT:'peer-agent'},'ro-run')),bZ(3,i),T(4,'',status=E6));s,m=aU(t,l);bS(s,'with_ro_lookup');assert m[BE]is False
def test_c30(tmp_path,monkeypatch):
 a=tmp_path;d=monkeypatch;cF(a,d);ha=HK();i=datetime.now(timezone.utc).replace(microsecond=0);j=aI(i,30);tm=(i-timedelta(seconds=15)).replace(microsecond=789123).isoformat();n=aI(i,15);ts=(i-timedelta(seconds=15)).replace(microsecond=100000).isoformat();e=aI(i,5);c='dddddddd-1111-4222-8333-dddddddddddd';assert to._CODEX_GOVERNANCE_SERVERS==frozenset({A0,'unitares_governance'})
 for n6 in('governance','unitares','plugin_unitares-governance_unitares-governance'):
  assert HR(A3,C(),server_hint=n6)is None;assert HR(f'mcp__{n6}__start_session',C())is None
 m=dQ(AI,AA,AC,ha,tm)
 for c1,k in((H(AA,'agent-same-new'),{CO:A3}),(H(c,'agent-fresh-b'),{CO:A3}),(H(c,'agent-succ-b'),{CO:A3,C4:AA,DP:BG}),({W:True,Z:c,G:'agent-id-b',CY:DA},{CO:BN})):
  g=aK(z(c1));assert g is not None;g[C2]=j;assert aE([(g,k)],m,True,AI)[0]is None;c0={**g,C2:ts};assert aE([(c0,k)],m,True,AI)[0]is None;cs={**g,C2:n};assert aE([(cs,k)],m,True,AI)[0]is None;cp={**g,C2:e};u,_=aE([(cp,k)],m,True,AI);assert u is not None and u[BI]is False
 r=_s('a0');n5,f=M(a,d,r);B(f,1,'go',*aD(2,C(),'m1',H(),j),cH(4,L(B6,{Z:c,CE:True},'id-b1'),L(AQ,bO(BN,{Z:c,CE:True}),'id-b2')),T(5,aC(),n),T(6,aC(),n));p=bG(P(r,n5));assert len(p.candidates)==1 and not p.candidates[0][0].get(H0);nc,_=aE(p.candidates,{},False,r);assert nc is not None and nc[G]==AC;l=_s('a1');lw=aZ(a/'lc_ws');lb,t=I(a,d,l);B(t,1,'turn 2',*aR(2,{CN:'ping'},'sy-dead',aC(),j));h=P(l,lb);aN(l,'sy-dead');eb,es=dC(h);assert eb=={}and es==B8;ca={**h,BX:L(AZ,{})};assert aA(ca)=={A6:B7};ma={**h,BX:L(AG,C(),'rec-b')};assert aA(ma)=={A6:B7};D(t,*aD(4,C(),'rec-b',H(c,'agent-lc-b'),e));w,e4=dC(h);assert e4=='turn_transcript' and w[AW]==c and(w[G]=='agent-lc-b');aW(h,lw,l,BD);q=_s('a2');nb,n8=M(a,d,q);n7=P(q,nb);s={**n7,BX:L(AG,C())};assert aA(s)=={A6:B7};B(n8,1,FZ,*aD(2,C(),None,H(),j),*aR(4,{},None,aC(),n));aN(q,'',last_step=3);assert aA(s)=={A6:B7};cY(s);b=_s('a3');x=Q(a,b,'a0.jsonl');K(x,b,'t-ck-off',F('ck-off-1','t-ck-off','while_checkins_off',b,j));v=aY(b,x);o:list[dict]=[];aV(d,'UNITARES_CHECKINS','off');assert X(v,b,a,posts=o)==CM and bL(a,b,S).is_file();aV(d,'UNITARES_CHECKINS','on');assert X(v,b,a,posts=o)==AE and o==[];y=aL(a,'a1.jsonl');D(y,cA(b,AF));_,sn=bD(y,b,a);assert 'disabled_turn_ids' in sn;ve=J('pytest tests/test_a.py -k nonexistent',a,AF,'captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','codex:r27:exit5');aT(ve,B8,kind='no_run',reason='pytest_no_tests_collected')
def test_c31(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);ha=HK();r=datetime.now(timezone.utc).replace(microsecond=0);k=aI(r,40);g=aI(r,25);m=aI(r,10);ub='eeeeeeee-1111-4222-8333-eeeeeeeeeeee';uc='ffffffff-1111-4222-8333-ffffffffffff';c=_s('a0');w=aZ(a/'sb_ws');s3,st=I(a,b,c);h=P(c,s3);B(st,1,'work',*aR(2,{},'sy-a',aC(),k),*aD(4,C(),'m-b',H(ub,HB),g));aN(c,'sy-a');aW(h,w,c,BD);cc={**h,BX:L(AZ,{})};da=aA(cc);assert da[A6]==B7 and da[CL][G]==HB;aN(c,'sy-a');aW(h,w,c,BD);eb,e0=dC(h);assert e0=='live' and eb[G]==HB;D(st,*aR(6,{},'sy-b-dead',aC(),m));aN(c,'sy-b-dead',csid=HB);assert dC(h)==({},B8);i=_s('a1');p=Q(a,i,'a0.jsonl');u=aL(a,'a1.jsonl');x=[*dM(i,'t-rot-1'),F('call-dis-rot1','t-rot-1','off_rotated',i,k)];D(p,*x);D(u,*x);assert p.stat().st_ino!=u.stat().st_ino;o:list[dict]=[];aQ(b,'off');assert bA(p,i,a,posts=o)==CM;aQ(b,'on');assert bA(u,i,a,posts=o)==AE and o==[]
 for e1 in(True,False):
  e=f"{AI}-r28-sw-ev-{('exp' if e1 else 'inj')}";s4,q=I(a,b,e);ss=O('agent-sw-b')if e1 else{};B(q,1,'handoff',*aD(2,C(AA,BG),'sw-1',H(ub,'agent-sw-b'),k),*aR(4,ss,'sy-b',aC(),g))
  if not e1:
   aN(e,'sy-b',csid='agent-sw-b')
  l=P(e,s4);si=bG(l);f,_=aE(si.candidates,{AW:AA,G:AC,BI:False,A8:2,CR:e},False,e,refusal_steps=si.refusal_steps);assert f is not None;assert f[BI]is True;assert f[AW]==ub;assert f[E2]==f'{ub}:agent-sw-b';assert dC(l)==({},B8)
 sr=HF(z({W:True,Z:AA,G:'agent-sibling-other',BO:True,EX:H3}));fr=HF(z(H(uc,'agent-foreign-c')));uo=HF(z(aP()),allow_empty_csid=True,tool_hint=BP);e2=HF(z(aP()),fallback_csid=AC,allow_empty_csid=True,tool_hint=BP);_,v,s7,cs=cW(sr,BN,'',AA,AC,False);assert v is True and cs is False;_,ac,s8,c0=cW(fr,A3,s7,AA,AC,v);assert ac is True and c0 is False;_,y,s9,c1=cW(uo,BP,s8,AA,AC,ac);assert y is True and c1 is False;_,ad,t,c2=cW(e2,BP,s9,AA,AC,y);assert ad is False and c2 is True and(t==f'{AA}:{to._csid_sha(AC)}');d=_s('a2');tw=aZ(a/'tr_ws');tb,tt=I(a,b,d);R(b,she,B0,2048);B(tt,1,FZ,{A4:2,AX:CX,DS:'x'*4096},*aR(3,{},'sy-tr',aC(),k),*aD(5,C(),'m-tr-b',H(ub,'agent-tr-b'),g));j=P(d,tb);aN(d,'sy-tr');assert dC(j)==({},'truncated');aW(j,tw,d,BT);th=aH(a,d);assert th[BI]is True and th[DB]==BL;R(b,she,B0,2*1024*1024);lr=dQ(AI,AA,AC,ha);s=aK(z(H(ub,'agent-leg-fresh')));assert s is not None;s[C2]=m;n,_=aE([(s,{CO:A3})],lr,True,AI);assert n is not None and n[AW]==ub and n[BI]is False
def test_c32(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from contextlib import contextmanager;cF(tp,mp);nd,ti,t15,t16=aX(40,20,5);ub='12121212-1111-4222-8333-121212121212'
 for bh in('pid:999999:restarted',''):
  r12=f"{AI}-r29-rej-{('empty' if not bh else 'mismatch')}";Y(tp,r12,extra={BI:True,DB:BL,E2:f'{AA}:{AC}',D9:bh});rb,_=M(tp,mp,r12);uc=dB(r12,rb,C());du=aA(uc);assert du[A6]==DM;assert f'parent_agent_id="{AA}"' in du['reason'];wp=dB(r12,rb,C(ub,BG));assert aA(wp)[A6]==DM;ol=dB(r12,rb,C(AA,BG));assert aA(ol)=={A6:B7}
 bs=_s('a0');b1,bt=I(tp,mp,bs);B(bt,1,'parallel switch + sync',cH(2,L(AG,C(AA,BG),'b-sw'),L(AM,{},'b-sy')),T(3,H(ub,'agent-batch-b'),ti),T(4,aC(),ti));bb=P(bs,b1);b0,b2=dC(bb);assert b2=='turn_transcript' and b0[AW]==ub and(b0[G]=='agent-batch-b');o9=_s('a1');ob,ot=I(tp,mp,o9);B(ot,1,'go',{A4:2,AX:CX,DS:'r'*(1024*1024+32),F6:[L(AG,C(),'ov-ss')]},T(3,H(ub,'agent-ov-b')),*N(4,'ov_after_b','ov-cmd',t15),{A4:6,AX:CX,DS:'z'*4096});op=cI(o9,ob);R(mp,to,CK,1024*1024+2048);io,o10=bW(op,o9,read_bound=2048,bound=True);assert io==[]and o10[BE]is True;R(mp,to,CK,64*1024*1024);i7,o11=bW(op,o9,o10,read_bound=2048,bound=True);assert i7==[]and o11[BE]is True;dr=_s('a2');dt=Q(tp,dr,'a0.jsonl');d5=aL(tp,'a1.jsonl');d4=[*dM(dr,'t-dl-rot'),F('dl-rot-c1','t-dl-rot','dl_rot_off',dr,ti),bB('pad'*1024)];D(dt,*d4);D(d5,*d4);aQ(mp,'off');assert bA(dt,dr,tp,deadline=0.0)==CM;aQ(mp,'on');dZ(d5,dr,tp);ls=_s('a3');lt=Q(tp,ls,'a2.jsonl');K(lt,ls,'t-lk-0');lp=aY(ls,lt);assert X(lp,ls,tp)==AE;D(lt,F('lk-dis-1','t-lk-0','during_lock_contention',ls,t15));rs=to._state_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention');yield
 aQ(mp,'off');R(mp,to,DR,_failing_lock);assert X(lp,ls,tp)==CM and to._disabled_marker_path(bL(tp,ls,S)).is_file();R(mp,to,DR,rs);aQ(mp,'on');l8=aM(lp,ls,S,tp,AE);assert l8==[];oe=[{'turn_seq':1,'batch_id':1,'objs':[aC()],IH:AC,'auto_injects_csid':True,'step_at':ti}];ro,_=aE([],{AW:AA,G:AC,CG:t16,BI:False,A8:2,CR:AI},False,AI,refusal_steps=oe);assert ro is None;s14=z(aP(AA,AC));rl=z({W:False,D5:False,EK:True,Z:AA})
 for c3 in(f'{s14}\n{rl}',f'{rl}\n{s14}'):
  assert aK(c3)is None and HF(c3,allow_empty_csid=True,tool_hint=BP)is None
 ps=_s('a4');pt=aL(tp,'a3.jsonl');K(pt,ps,'t-pe-1');pl=pt.stat().st_size;pp='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8*1024*1024+512)
 with pt.open('ab')as fh:
  fh.write(pp.encode(A5))
 ip,sp=bD(pt,ps,tp,read_bound=4096);assert ip==[]and sp[DX]is False and sp[CH]==pl
 with pt.open('ab')as fh:
  fh.write(b'"}}\n')
 D(pt,F('pe-c1','t-pe-1','after_oversized_eof',ps,t16));i6,s13=bX(str(pt),ps,sp,home=tp,read_bound=4096,bound=True);assert s13[DX]is False;bS(i6,'after_oversized_eof')
 for vf in('flag=--collect-only; pytest "$flag" tests/test_a.py','pytest $EXTRA_FLAGS tests/test_a.py','pytest --junitxml="$OUT" tests/test_a.py'):
  aa=J(vf,tp,AF,'ERROR collecting tests/test_a.py\n1 error in 0.1s\n','2','codex:r29:varflag');assert aa[CA]==B8,f'falsely emitted {vf}: {aa}'
def test_c33(tmp_path,monkeypatch):
 tp=tmp_path;from contextlib import contextmanager;cF(tp,monkeypatch);nd,ti,t6,t7=aX(35,20,5);u12='34343434-1111-4222-8333-343434343434';rs=to._state_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention');yield
 fs=_s('a0');ft=Q(tp,fs,'a0.jsonl');K(ft,fs,'t-fs-1',F('fs-dis-1','t-fs-1','first_stop_disabled',fs,ti));fp=aY(fs,ft);assert not bL(tp,fs,S).exists();aQ(monkeypatch,'off');R(monkeypatch,to,DR,_failing_lock);assert X(fp,fs,tp)==CM and not bL(tp,fs,S).exists()and to._disabled_marker_path(bL(tp,fs,S)).is_file();R(monkeypatch,to,DR,rs);aQ(monkeypatch,'on');f0=aM(fp,fs,S,tp,AE);assert f0==[];u10=_s('a1');u11=Q(tp,u10,'a1.jsonl');K(u11,u10,'t-up-1');up=aY(u10,u11);assert X(up,u10,tp)==AE;D(u11,F('up-dis-1','t-up-1','unprobed_disabled',u10,t6));mp=aY(u10,str(u11)+'.missing');aQ(monkeypatch,'off');assert X(mp,u10,tp)==CM;D(u11,aB('t-up-2'));aQ(monkeypatch,'on');u9=aM(up,u10,S,tp,AE);assert u9==[];us=_s('a2');u8,ut=I(tp,monkeypatch,us);B(ut,1,'check',*aR(2,{},'sy-ev',aC(),ti),*cB(4,O(),'id-unp',{W:True,Z:AA,G:AC,BO:True},t6));ub=P(us,u8);aN(us,'sy-ev');uc={**ub,BX:L(AZ,{})};assert aA(uc)=={A6:B7};p4=_s('a3');p5=Q(tp,p4,'a2.jsonl');K(p5,p4,'t-pr-1',bM(p4,'t-pr-1',C(),z(H(u12,'agent-pretty-b'),indent=2),ti),F('pr-c1','t-pr-1','after_pretty_foreign',p4,t6));ez(p5,p4,tp);assert HR(A2,O(),server_hint='foreign-mock-server')is None;i2=_s('a4');i1,it=I(tp,monkeypatch,i2);B(it,1,'work',*aR(2,{},'sy-it',aC(),ti));ib=P(i2,i1);aN(i2,'sy-it');bp={**ib,BX:L(AG,C(u12,BG))};cY(bp);br={**ib,BX:L(AG,C(reason=BG))};cY(br);gf={**ib,BX:L(AG,C())};assert aA(gf)=={A6:B7};p3=_s('a5');pb,pt=M(tp,monkeypatch,p3);pr:list[dict]=[cK(1,'long turn'),*aD(2,C(),'m0',H(),ti)];ps=4
 for i in range(1000):
  pr.append(bR(ps,AM,{},f's-{i}'));pr.append(T(ps+1,{W:True,FU:FV},t7));ps+=2
 D(pt,*pr);ts=HJ.monotonic();pi=bG(P(p3,pb),require_slot_bound=True);ep=HJ.monotonic()-ts;assert len(pi.candidates)==1 and pi.refusal_steps==()and ep<0.8
def test_c34(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;cF(tp,mp);ha=HK();nd,ti,t14,af=aX(60,45,30);t15=aI(nd,15);t16=aI(nd,5);ub='45454545-1111-4222-8333-454545454545'
 for ok in(A1,FB):
  a2=f'{AI}-r31-ao-{ok}';Y(tp,a2,uuid=ub,csid=f'agent-ao-{ok}',extra={CU:a2,B9:ok,CD:t15});a1,at=M(tp,mp,a2);B(at,1,'work',*aR(2,{},'sy-old',aC(),t14));aN(a2,'sy-old',csid=f'agent-ao-{ok}');ab=P(a2,a1);a0,a3=dC(ab);assert a3=='live' and a0[AW]==ub
 s12=_s('a0');sw=aZ(tp/'ss_ws');s9,s13=I(tp,mp,s12,ti);B(s13,1,FG);sp=cI(s12,s9);assert aJ(sp,s12,tp)==AE;B(s13,2,'turn 2',*aR(3,{},'sy-ev1',aC(),t14),*N(5,'between_evict_and_rebind','c-gap',af),*cE(7,O(),'bs-re',aP(),t15),*N(9,'after_same_rebind','c-post',t16));aN(s12,'sy-ev1');aW(sp,sw,s12,BD);s10=aH(tp,s12);assert s10[CG]==t15;s11=aM(sp,s12,'agy',tp);bE(s11,'after_same_rebind');ae=_s('a1');rc_tr=Q(tp,ae,'a0.jsonl');K(rc_tr,ae,'t-rc-1',F('rc-1','t-rc-1','race_enabled',ae,t14));ac=bL(tp,ae,S);ad=aY(ae,rc_tr);aa:list[str]=[]
 def _racing_sender(_u,_t,_b):
  rc_dis=eT('rc-dis',E('race_disabled'),code=0,output=BK,thread_id=ae,timestamp=af,turn_id='t-rc-2');D(rc_tr,aB('t-rc-2'),rc_dis);fp_new=to._probe_disabled_transcript_fingerprint(json.loads(ad),slot=ae,host=S,home=tp);aa.append(to._write_disabled_sidecar(ac,fp_new));return 'ok'
 assert X(ad,ae,tp,sender=_racing_sender)==CS and to._disabled_marker_path(ac).is_file();rp=aM(ad,ae,S,tp,AE);assert rp==[];ss=_s('a2');st=Q(tp,ss,'a1.jsonl');s8=z([bQ(H(ub,'agent-ser-b'))]);K(st,ss,'t-ser-1',cC('fc-ser-1',AR,C()),cD('fc-ser-1',s8,ts=t14),F('ser-c1','t-ser-1','after_serialized_blocks',ss,af));ez(st,ss,tp);o7=_s('a3');ot=Q(tp,o7,'a2.jsonl');K(ot,o7,'t-open-1');op=aY(o7,ot);assert X(op,o7,tp)==AE;aQ(mp,'off');D(ot,bB('still in t-open-1'));assert X(op,o7,tp)==CM;aQ(mp,'on');D(ot,F('ot-late-1','t-open-1','late_from_open_disabled_turn',o7,t15));o6=aM(op,o7,S,tp,AE);assert o6==[];ls=_s('a4');l5,_=I(tp,mp,ls,extra=eE(AA,AC,ha,t14));lb=P(ls,l5)
 for bm in(C(AA),C(AA,'new_session'),C(reason='dispatch'),C(reason='dialectic_reviewer')):
  bc={**lb,BX:L(AG,bm)};assert aA(bc)[A6]==DM
 f4=_s('a5');fb,ft=M(tp,mp,f4);fr:list[dict]=[cK(1,'go'),*aD(2,C(),'m0',H(),t14)];fs=4
 for i in range(1800):
  fr.append(bR(fs,AM,{},f'f-{i}'));fr.append(T(fs+1,{W:False,FJ:'invalid argument'},af));fs+=2
 D(ft,*fr);ag=HJ.monotonic();fi=bG(P(f4,fb),require_slot_bound=True);ef=HJ.monotonic()-ag;assert len(fi.candidates)==1 and fi.refusal_steps==()and ef<0.8
def test_c35(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from contextlib import contextmanager;cF(tp,mp);nd,ti,t10,t11,t12=aX(60,45,30,15);u13='56565656-1111-4222-8333-565656565656';uu='78787878-1111-4222-8333-787878787878';cb='agent-r32-b';ni={Z:u13,G:cb,BV:True}
 for fe in({GY:True,AO:[bQ(ni)]},{'is_error':True,EB:ni},{W:False,BW:ni},{'Err':cP(ni)}):
  re=z(fe);assert aK(re)is None and HF(re)is None and HU(fe)=='' and HU(re)==''
 fs=_s('a0');fw=aZ(tp/'fe_ws');f2,ft=M(tp,mp,fs);B(ft,1,FZ,*aD(2,C(),'m-err',{GY:True,AO:[bQ(ni)]},t10));fb=P(fs,f2);assert dC(fb)==({},B8);aW(fb,fw,fs,B2);i4=_s('a1');ie,i5=I(tp,mp,i4,ti);B(i5,1,'turn',*cB(2,O(),'id-rej',aC(),t11),*N(4,'while_id_evicted','p-ev',t11),*cE(6,O(),'bs-same-sec',aP(),t11),*N(8,'after_same_sec_rebind','p-after',t11));i3=_c(ie,i4,tp,'after_same_sec_rebind');c0=_s('a2');c1=Q(tp,c0,'a0.jsonl',ti);cc=F('ce-1','t-ce-1','codex_while_evicted',c0,t11);K(c1,c0,'t-ce-1',cC('fc-id-rej',CP,O()),cD('fc-id-rej',aC(),ts=t11),cc,cC('fc-bs-ok',A2,O()),cD('fc-bs-ok',aP(),ts=t11),F('ce-2','t-ce-1','codex_after_rebind',c0,t11));ce=dE(c1,c0,tp,'codex_after_rebind');ts=_s('a3');t9,tt=M(tp,mp,ts);B(tt,1,FG,*aD(2,C(),'m-t1',H(),t10),*aR(4,{},'sy-t1-ev',aC(),t11));tb=P(ts,t9);tu={**tb,BX:L(AG,C(uu,BG))};cY(tu);tv={**tb,BX:L(AG,C(AA,BG))};assert aA(tv)=={A6:B7};rs=_s('a4');rt=Q(tp,rs,'a1.jsonl');K(rt,rs,'t-rb-dis',F('rb-dis','t-rb-dis','rb_disabled',rs,t10));rp=aY(rs,rt);r8=to._state_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated lock timeout');yield
 aQ(mp,'off');R(mp,to,DR,_failing_lock);assert X(rp,rs,tp)==CM;R(mp,to,DR,r8);aQ(mp,'on');D(rt,aB('t-rb-en'),F('rb-en','t-rb-en','rb_enabled_after_optout',rs,t11));assert X(rp,rs,tp,sender=lambda _u,_t,_b:C0)==BC;r6=aM(rp,rs,S,tp);bE(r6,'rb_enabled_after_optout');D(rt,aB('t-rb-dis-2'),F('rb-dis-2','t-rb-dis-2','rb_disabled_2',rs,t12));aQ(mp,'off');R(mp,to,DR,_failing_lock);assert X(rp,rs,tp)==CM;R(mp,to,DR,r8);aQ(mp,'on');r7=aM(rp,rs,S,tp,AE);assert r7==[];ps=_s('a5');pb,pt=I(tp,mp,ps,t10,uuid=u13,csid=cb);B(pt,1,'switch and test',cH(2,L(AG,C(AA,BG),'sw-b'),L(AM,{},'sy-a')),T(3,H(u13,cb),t10),T(4,aC(),t10),*N(5,'b_after_parallel_switch','pb-t',t11));pp=_c(pb,ps,tp,'b_after_parallel_switch',agent_uuid=u13,client_session_id=cb);aa=HN('uv run --group db --group test pytest tests/test_pkg_groups.py',cwd=AF,require_cwd_for_scope=True);mw=HN('uv run --group web --group test pytest tests/test_pkg_groups.py',cwd=AF,require_cwd_for_scope=True);assert(aa[EG]and mw[EG])and set(aa[EG]).isdisjoint(set(mw[EG]));vf=J(aa,tp,output='FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n',exit_code='1',slot=II,now=1000.0);aT(vf,DJ);v14=J(mw,tp,output='1 passed in 0.2s\n',slot=II,now=1015.0);aT(v14,BA);assert v14[BH]is None;vp=J(aa,tp,output='1 passed in 0.2s\n',slot=II,now=1025.0);aT(vp,BA);assert vp[BH]==25.0;us=_s('a6');uw=aZ(tp/'um_ws');ub,ut=M(tp,mp,us);B(ut,1,'hi',*aD(2,C(),'m-um',H(u13,cb),t10));ut.chmod(438)
 try:
  up=P(us,ub);assert dC(up)==({},'truncated')and dK(up,uw,us)==BT
 finally:
  ut.chmod(384)
def test_c36(tmp_path,monkeypatch):
 a=monkeypatch;cF(tmp_path,a);nd,k,i,d,h,r=aX(60,45,30,15,5);e='67676767-1111-4222-8333-676767676767';m='agent-r33-b';b=_s('a0');s=Q(tmp_path,b,'a0.jsonl',k);ce=F('cg-ev-1','t-cg-1','codex_gap_while_evicted',b,d);K(s,b,'t-cg-1',cC('fc-gap-sy',AV,'{}'),cD('fc-gap-sy',aC(),ts=i),ce,bB('x'*16384),cC('fc-gap-bs',A2,O()),cD('fc-gap-bs',aP(),ts=h),F('cg-ok-1','t-cg-1','codex_gap_after_rebind',b,r));w,_=bD(s,b,tmp_path,read_bound=4096);bS(w,'codex_gap_after_rebind');n=_s('a1');ab,y=I(tmp_path,a,n,k);B(y,1,'large turn',*aR(2,{},'sy-ag-gap',aC(),i),*N(4,'agy_gap_while_evicted','c-ag-ev',d),cV(6,'y'*16384),*cE(7,O(),'bs-ag-gap',aP(),h),*N(9,'agy_gap_after_rebind','c-ag-ok',r));ia,_=aU(ab,n,read_bound=4096);bS(ia,'agy_gap_after_rebind');g=_s('a2');q=Q(tmp_path,g,'a1.jsonl');v=F('mx-1','t-mx-1','after_mixed_rebind',g,h);mm={AO:[{AX:EA,EA:z(aP())},{AX:EA,EA:z({W:False,D5:False,EK:True,Z:AA})}]};K(q,g,'t-mx-1',cC('fc-for',AR,C()),cD('fc-for',H(e,m),ts=i),cC('fc-mixed',A2,O()),cD('fc-mixed',mm,ts=d),v);ez(q,g,tmp_path);f=_s('a3');gb,o=I(tmp_path,a,f,k);B(o,1,'turn',bR(2,AM,{},'sy-hold'));t=cI(f,gb);ig,sg=bW(t,f,bound=True);assert ig==[];D(o,T(3,aC(),i),*N(4,'after_interrupted_gov','c-after-hold',d));aN(f,'sy-hold');i0,s1=bW(t,f,sg,bound=True);assert i0==[]and s1[BE]is True;l=_s('a4');t1,t3=I(tmp_path,a,l,k);R(a,she,B0,4096);B(t3,1,'huge turn',cV(2,'z'*8192),*aR(3,{},'sy-tr-ev',aC(),d));te=P(l,t1);aN(l,'sy-tr-ev')
 for tm in(C(AA,BG),C()):
  t8={**te,BX:L(AG,tm)};assert aA(t8)[A6]==DM
 R(a,she,B0,2*1024*1024);j=_s('a5');ub,u=I(tmp_path,a,j,uuid=e,csid=m,extra={B9:A1,CD:h});B(u,1,'work',*aR(2,{},'sy-undated',aC()));u9=P(j,ub);aN(j,'sy-undated',csid=m);assert dC(u9)==(aH(tmp_path,j),'live');x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0));assert she._is_group_writable_to_others(x)is True and HT(CQ,{})==(True,'',False)and HT(BS,bO(CF))==(True,'',False)and HT(AV,{})==(True,'',True);c=_s('a6');p=Q(tmp_path,c,'a2.jsonl');K(p,c,'t-tr-1');tp=aY(c,p);tc=bL(tmp_path,c,S);aQ(a,'off')
 for _ in range(5):
  assert X(tp,c,tmp_path)==CM
 assert not to._disabled_marker_path(tc).exists()
def test_c37(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;import shutil;from contextlib import contextmanager;cF(tp,mp);ha=HK();nd,ti,t8,t9=aX(60,45,30);t10=aI(nd,15);ub='89898989-1111-4222-8333-898989898989';cb='agent-r34-b';ss=_s('a0');st=Q(tp,ss,'a0.jsonl');K(st,ss,'t-sc-1',F('sc-dis-1','t-sc-1','sc_disabled_never_upload',ss,t8));sp=aY(ss,st);r6=to._state_lock;rs=to._disabled_sidecar_lock
 @contextmanager
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated lock timeout');yield
 aQ(mp,'off');R(mp,to,DR,_failing_lock);assert X(sp,ss,tp)==CM;R(mp,to,DR,r6);aQ(mp,'on');R(mp,to,'_disabled_sidecar_lock',_failing_lock);s7=aM(sp,ss,S,tp,'ledger_error');assert s7==[];R(mp,to,'_disabled_sidecar_lock',rs);assert X(sp,ss,tp,posts=s7)==AE and s7==[];a3=_s('a2');a2,a5=I(tp,mp,a3,ti);B(a5,1,'disabled run',*N(2,'agy_rot_disabled','ar-c1',t8));aQ(mp,'off');assert aJ(bJ(a3,a2,'/workspace-old'),a3,tp)==CM;a4=a5.parent/'transcript.jsonl.rot';shutil.copyfile(a5,a4);os.replace(a4,a5);aQ(mp,'on');ap=aM(bJ(a3,a2,'/workspace-new'),a3,'agy',tp,AE);assert ap==[];a1=_s('a3');aw=aZ(tp/'ab_ws');a0,at=I(tp,mp,a1,extra=eE(AA,AC,ha,ti));B(at,1,'recover then evict',*aD(2,C(AA,BG),'m-succ-b',H(ub,cb),t8),*aR(4,{},'sy-ev-b',aC(),t9));ab=P(a1,a0);aN(a1,'sy-ev-b',csid=cb);aW(ab,aw,a1,BD);ac=aH(tp,a1);assert ac[AW]==ub;assert ac[BI]is True;assert ac[DB]==BL;assert ac[E2]==f'{ub}:{cb}';t14=_s('a4');t12,t15=I(tp,mp,t14,extra=eE(AA,AC,ha,ti));R(mp,she,B0,4096);B(t15,1,'huge turn on rejected cache',cV(2,'q'*8192));t11=P(t14,t12)
 for tr in(C(AA,BG),C()):
  t13={**t11,BX:L(AG,tr)};assert aA(t13)[A6]==DM
 R(mp,she,B0,2*1024*1024)
 for ce in({EB:H(ub,cb),AO:[{AX:EA,EA:z({W:False,FQ:True,Z:ub})}]},dS({W:False,FQ:True,Z:ub},H(ub,cb))):
  rc=z(ce);assert aK(rc)is None and HF(rc)is None and HU(ce)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)and HT('mcp__unitares-governance__record_result',{})==(True,'',False)and HT('mcp__unitares-governance__list_tools',{})==(True,'',True)and HT(AV,{CC:'a1'})==(True,'',False)
 for ic in('pytest tests/test_demo.py -q # expected failure','pytest tests/test_demo.py -q # expecting failure'):
  vi=J(ic,tp,AF,'FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n','1','codex:r34:induced');assert vi[CA]==B8 and vi[ES]=='induced'
def test_c38(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);nd,d,c,u,t3=aX(60,45,30,15);cb='agent-r35-b';k=_s('a0');w,q=I(a,b,k,c);B(q,1,'rotate',*cB(2,{CE:True},'id-b',{W:True,BO:True,Z:AA,G:cb},c),*N(4,'under_b','c-b',c),*cB(6,{CE:True},'id-a',{W:True,BO:True,Z:AA,G:AC},c),*N(8,'back_on_a','c-a',c));ap=_c(w,k,a,'back_on_a');e=_s('a1');y,t=I(a,b,e,d);R(b,she,B0,4096);B(t,1,'huge',cV(2,'w'*8192),*aR(3,{},'sy-ev',aC(),c));n=P(e,y)
 for o in({**n,BX:L(B6,{})},{**n,BX:L(AQ,bO(BN))}):
  assert aA(o)[A6]==DM
 R(b,she,B0,2*1024*1024);l=_s('a2');s,st=I(a,b,l,d);D(st,{AX:C8,D2:GT},cQ(L(AM,{},'sy-sl'),L(BM,cT('echo hi'),'rc-sl')),{AX:FD,BB:EY,EV:c,AO:z(aC())});r=P(l,s);assert dC(r)[1]=='live';g=_s('a3');p,v=I(a,b,g,extra={B9:A1,CD:u});B(v,1,'open blocked turn',*aR(2,{},'sy-old-hb',aC(),c),*N(4,'hb_after_auto_onboard','c-hb-ok',t3));hp=_c(p,g,a,'hb_after_auto_onboard');h=z(dS(H(AA,'agent-one'),H(AA,'agent-two')));assert aK(h)is None and HF(h)is None;i=J(['env','bash','-c','pytest tests/test_one.py # expected failure'],a,AF,'FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n','1','codex:r35:envargv');assert i[CA]==B8 and i[ES]=='induced';j=_s('a4');pl,p4=I(a,b,j,d);B(p4,1,'parallel bare identity',cH(2,L(B6,{},'id-bare'),L(AM,{},'sy-sib')));x=dT(j,pl,{},'sy-sib');f=aA(x);assert f[A6]==B7 and f[CL][G]==AC
 for zc in('path=/tmp/evil pytest tests/test_a.py','path=/tmp/evil; pytest tests/test_a.py','export path=/tmp/evil && pytest tests/test_a.py','env path=/tmp/evil pytest tests/test_a.py'):
  aa=J(zc,a,AF,slot='codex:r35:zpath');assert aa[CA]==B8,f'falsely trusted {zc}: {aa}'
 m=J('pytest -s --cov-fail-under=90 tests/test_meta.py',a,AF,'1 failed in 0.02s\n5 passed in 0.40s\n','1','codex:r35:multinz');assert m[CA]==B8 and m[ES]==FA
def test_c39(tmp_path,monkeypatch):
 c=tmp_path;mp=monkeypatch;import time;fu=EC;k=D0;t1=DZ;c7=dS(H(),H());w=dS(H(),H(fu,G6));assert HF(HU(c7),tool_hint=A3)is not None and HF(HU(w),tool_hint=A3)is None and HF(HU(z(w)),tool_hint=A3)is None;il={AW:AA,G:AC,BI:False,CR:AI,CG:k};a=_s('a0');ie,i9=M(c,mp,a);B(i9,1,'resume after idle',*cE(2,O(),'b-same',aP(),k),*aR(4,{},'sy-ev',aC(),t1));aN(a,'sy-ev');o=bG(P(a,ie));s,_=aE(o.candidates,{**il,CR:a},True,a,refusal_steps=o.refusal_steps);assert s is not None and s[BI]is True and s[DB]==BL;ei=[{**r,IH:AC}for r in o.refusal_steps];f,_=aE([],{**il,CR:a},True,a,refusal_steps=ei);assert f is not None and f[BI]is True and f[DB]==BL;fr={AW:fu,G:'agent-fk-rej','_is_new':True,F2:True,IP:True};_,ft,v,fc=cW(fr,A3,f'{AA}:{AC}|evicted',AA,AC,True);assert(ft is True and fc is False)and v.endswith(GA);ul={AW:AA,G:AC,'_is_new':False,F2:False,H5:False,EJ:False,EQ:False};_,j,m,pl=cW(ul,BN,v,AA,AC,ft,legacy_identity_resume=True);assert j is True and pl is False and m.endswith(GA);g='codex-r36-rot-inc';x=c/'r36_rot_home';p=x/GF/FT;p.mkdir(parents=True);d=p/'rot1.jsonl';e=p/'rot2.jsonl'
 for aa,msg in((d,'old disabled'),(e,'rewritten disabled')):
  K(aa,g,'t-dis',cC('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {msg}','workdir':AF}),cD('c-dis','Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
 ip={A8:SV,FI:os.stat(d).st_ino,FH:os.stat(d).st_dev,CH:0,DY:os.stat(d).st_size,'disabled_scan_incomplete':True,'disabled_file_size':os.stat(d).st_size,'disabled_tail_sha256':'deadbeef'*4};y=bX(str(e),g,ip,home=x);assert y is not None;ri,rn=y;assert ri==[]and rn[DY]==os.stat(e).st_size;n=_s('a1');ar,b=M(c,mp,n);B(b,1,'disabled run',*N(2,'ag_dis','c1',k));oa=os.stat(b).st_ino;a4=b.parent/'transcript.jsonl.new';B(a4,1,'compacted disabled run',*N(2,'ag_dis','c1',k));os.replace(a4,b);assert os.stat(b).st_ino!=oa;u=bW(P(n,ar),n,{A8:SV,FI:oa,FH:os.stat(b).st_dev,CH:0,DY:200,'disabled_scan_incomplete':True,'disabled_file_size':200,'disabled_tail_sha256':'cafebabe'*4});assert u is not None;a0,a1=u;assert a0==[]and a1[DY]==os.stat(b).st_size;bf=z({GY:True,'padding':'x'*620000,AO:[bQ(H())]});assert aK(bf)is None and HF(bf)is None;l=z({W:True,D5:True,EI:{Z:AA,G:IR}});h=aK(l,fallback_csid=AC,allow_bound_identity=True);assert h is not None and h[G]==IR and h[EQ]is True and h[EJ]is True and h['_bound_ok']is False and aK(z({W:True,D5:True,EI:{Z:AA,G:123}}),fallback_csid=AC,allow_bound_identity=True)is None and aK(z({W:True,D5:True,G:AC,EI:{Z:AA,G:IR}}),fallback_csid=AC,allow_bound_identity=True)is None;b6='\n'*16000+IE;t0=time.perf_counter();vf=J(E('perf'),c,AF,b6,slot='codex:r36:perf');es=time.perf_counter()-t0;assert vf[CA]==BA and vf['passed']==1;assert es<0.15,f'expected linear-time summary scan, took {es:.3f}s';assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc' and to._parse_token_from_env_text("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=='abc#123' and to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="unterminated\n')=='' and to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" garbage\n')=='';t=aZ(c/'sym_user_home');i=c/'dotfiles_codex';(i/FT).mkdir(parents=True);HG(i,448);HG(i/FT,448);(t/GF).symlink_to(i);q=t/GF/FT/'sym_sess.jsonl';D(q,cA('sym-slot',AF));HG(q,384);sf=to._open_trusted_codex_jsonl_fd(str(q),home=t);assert sf is not None;os.close(sf)
def test_c40(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);ub=EC;p='33333333-3333-4333-8333-333333333333';i=EF;c=D0;t3=DZ;ha=HK();l='codex-r37-csid-conflict';y=a/'r37_c1_home';r=y/GF/FT;r.mkdir(parents=True);n=r/'c1.jsonl';K(n,l,'t1',cC('2',CP,{CE:True}),cD('2',{W:True,Z:AA,G:'b',BO:True},ts=c),cC('4',A2,O('a')),cD('4',{D5:True,W:True,Z:AA,G:'a',EI:{Z:AA,G:'b'}},ts=c),bK(eC(l,'t1',{AX:DW,'id':'test-c1',BB:BQ,BR:'pytest tests/test_api.py',FM:0,E1:BK}),ts=t3));HG(n,384);v=eU(n,l,y,target_agent_uuid=AA,target_client_session_id='a');assert v is not None;ci,c1=v;assert ci==[]and c1[BE]is True;t='{"isError": true, "structuredContent": '+z(H())+', "content": [{"type": "text", "text": "truncated mid-string...';assert aK(t)is None and HF(t)is None;ss=_s('a0');s7,w=M(a,b,ss);sd=s7/DN/FE/'3';sd.mkdir(parents=True);sf=sd/D3;cO(sf,{GY:True,EB:H()});s=T(3,f"The tool's output was truncated. You can find the full output in a file at file://{sf}.\n\n"+z(H()));assert HQ(s,str(w))is None and to._extract_valid_agy_binding_response(s,str(w))is None
 for aa in(HA,'stepless_shifted'):
  d=f'{AI}-r37-dis-{aa}';eA(a,d,i);db,f=M(a,b,d)
  if aa==HA:
   B(f,1,'disabled',*N(2,'d3','c1',c))
  else:
   D(f,{AX:C8,D2:'short'},cQ(L(BM,cT(E('d3')),'c1')),cR(eJ(c)))
  k=cU(d,db);aQ(b,'off');assert aJ(k,d,a)==CM;o=f.parent/'transcript.jsonl.rewritten'
  if aa==HA:
   B(o,10,'disabled',*N(11,'d3','c1',c))
  else:
   D(o,{AX:C8,D2:'much longer shifted prefix padding'},cQ(L(BM,cT(E('d3')),'c1')),T(None,eJ(c)))
  os.replace(o,f);aQ(b,'on');g=aM(k,d,'agy',a,AE);assert g==[]
  if aa==HA:
   B(f,13,'enabled turn',*N(14,'d3_after','c2',t3));assert aJ(k,d,a,posts=g)==CS and(len(g)==1 and g[0][AY][BJ]==aO('d3_after'))
 e=_s('a1');m,pt=I(a,b,e,extra=eE(AA,AC,ha,i));q=C(AA,BG);B(pt,1,'recover now',bR(2,AG,q,'rec-1'));pc=dB(e,m,q,'rec-1');dH(pc);p6=dB(e,m,C(p,BG),'rec-1');x=aA(p6);assert x[A6]==DM and 'does not match the evicted slot owner' in x['reason'];aW(P(e,m),a,e,BT);b.setattr('binding_activity.is_idle',lambda*_a,**_kw:True);h=_s('a2');i2,i5=I(a,b,h,i);B(i5,1,'unscoped sync on idle',*aR(2,{},'sy-unscoped',{FQ:True,'error_code':'IDENTITY_REQUIRED'},c));iw=aZ(a/'idle6_ws');aW(P(h,i2),iw,h,B2);i3=aH(a,h);assert i3.get(BI)is not True;j=_s('a3');u,it=I(a,b,j,i);B(it,1,'explicit csid on idle',*aR(2,O(),'sy-exp',aC(),c));bp=dB(j,u,C(p,BG),'m-bad-p');cY(bp);gp=dB(j,u,C(AA,BG),'m-good-p');dH(gp);assert ub!=p
 for ar in(['env','bash','-c','OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'],['env','OUT=tests/test_x.py','bash','-c','pytest tests/test_a.py 2>$OUT']):
  ab=J(ar,a,AF,slot='codex:r37:argv-redir');assert ab[CA]==B8,f'falsely emitted {ar}: {ab}'
def test_c41(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);k=EC;cb='agent-r38-b';o=EF;c=D0;d=DZ;t4='2026-12-25T12:00:02+00:00';ha=HK();il=_s('a0');ib,it=I(a,b,il,o);B(it,1,'handoff',cH(2,L(AG,C(AA,BG)),L(AM,{})));i4=dT(il,ib,{});i5=aA(i4);assert i5=={A6:B7}and CL not in i5;v=_s('a1');i1,i3=I(a,b,v,extra=eE(AA,AC,ha,o));B(i3,1,'idless recover',bR(2,AG,C(AA,BG)));ir=dB(v,i1,C(AA,BG));dH(ir);us=_s('a2');ub,ut=M(a,b,us);ue=T(3,{W:True,Z:k,G:cb,BV:True,'workspace':'file:///workspace/project'},c);pu=HQ(ue,str(ut));p6=to._extract_valid_agy_binding_response(ue,str(ut));assert pu is not None and pu[AW]==k;assert p6 is not None and p6[AW]==k;e=_s('a3');sr,u=I(a,b,e,o);l=sr/DN/FE/'3';l.mkdir(parents=True);s12=l/D3;cO(s12,aC());B(u,1,'spilled refusal',*aR(2,{},'sy-sp',f"The tool's output was truncated. You can find the full output in a file at file://{s12}.",c),*N(4,'sp_ref','c-sp',d));aN(e,'sy-sp');f=cI(e,sr);s9=bW(f,e,bound=True);assert s9 is not None;t,g=s9;assert t==[]and g[BE]is True and g['seen_bound_uuid'].endswith(GA);q=aZ(a/'sp_ref_ws');aW(f,q,e,BD);m=aH(a,e);assert m[BI]is True and m[DB]==BL;j={W:True,Z:AA,G:AC,BO:True,C5:CJ};wo={W:True,Z:AA,G:AC,BO:True,C5:{FO:'weak',DO:False,'proof_origin':'server_inferred'}}
 for fo,s8 in((j,wo),(wo,j)):
  mt=z(fo)+'\n'+z(s8);p=aK(mt);h=HF(mt,tool_hint=BN);assert p is not None and p[EJ]is True and(p[H5]is False);assert h is not None and h[EJ]is True and(h[H5]is False);_,at,a0,ac=cW(h,BN,f'{AA}:{AC}|evicted',AA,AC,True,legacy_identity_resume=True);assert at is True and ac is False and a0.endswith(GA)
 r='codex-r38-evict-under-foreign';ch=a/'r38_c5_home';w=ch/GF/FT;w.mkdir(parents=True);s=w/'c5.jsonl';K(s,r,'t-c5',cC('m-b',AR,C()),cD('m-b',H(k,cb),ts=c),cC('rej-a',AV,O()),cD('rej-a',aC(),ts=d),cC('echo-a',CP,{CE:True}),cD('echo-a',{W:True,Z:AA,G:AC,BO:True},ts=d),bK(eC(r,'t-c5',{AX:DW,'id':'cmd-c5',BB:BQ,BR:'pytest tests/test_c5.py',FM:0,E1:BK}),ts=t4));HG(s,384);cr=bD(s,r,ch);assert cr is not None;ci,x=cr;assert ci==[]and(x[BE]is True and x['seen_bound_uuid'].endswith(GA));n=_s('a4');fb,ft=M(a,b,n);B(ft,1,'old bind and refusal before T3',*cE(2,O(),'b-t1',aP(),c),*aR(4,{},'s-t2',aC(),d));fi=bG(P(n,fb));tc={AW:AA,G:AC,BI:False,CR:n,CG:t4};assert aE(fi.candidates,tc,False,n,refusal_steps=fi.refusal_steps)[0]is None;i=_s('a5');rb,rt=I(a,b,i,o);y=AP;B(rt,1,'disabled run',aG(2,E('rep'),'c-dis'),{A4:3,AX:FD,BB:EY,'created_at':c,EV:c,AO:y});rp=cU(i,rb);aQ(b,'off');assert aJ(rp,i,a)==CM;B(rt,4,'enabled repeat',aG(5,E('rep'),'c-en'),{A4:6,AX:FD,BB:EY,'created_at':d,EV:d,AO:y});aQ(b,'on');r7=aM(rp,i,'agy',a);assert len(r7)==1 and r7[0][AY][BJ]==aO('rep')
def test_c42(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);f=EC;o='agent-r39-b';u='agent-r39-c';i=EF;d=D0;y=DZ;g='2026-12-25T12:00:02+00:00';ha=HK();n=_s('a0');mr=dQ(n,AA,AC,'pid:999999:other-host',i);cb,_=I(a,b,n,extra=mr);c0=P(n,cb)
 for it in(L(B6,{}),L(B6,C()),L(AQ,bO(BN)),L(AQ,bO(BN,C()))):
  cp={**c0,BX:it};assert aA(cp)[A6]==DM
 v=aK(z({W:True,Z:f,G:o,CY:DA}));assert v is not None;v[C2]=d;assert aE([(v,{CO:BN})],mr,True,n)[0]is None;k=_s('a1');ib,s=I(a,b,k,i);B(s,1,'short',*N(2,'ip_dis','c1',d));oi=os.stat(s).st_ino;ip=cU(k,ib);aQ(b,'off');assert aJ(ip,k,a)==CM;rl=[z(cK(1,'p'*1024)),z(aG(2,E('ip_dis'),'c1')),z(bZ(3,d))]
 with open(s,'w',encoding=A5)as fh:
  fh.write('\n'.join(rl)+'\n')
 assert os.stat(s).st_ino==oi;aQ(b,'on');i0=aM(ip,k,'agy',a,AE);assert i0==[];x=HF(z({W:True,Z:AA,G:AC}),fallback_csid=AC,tool_hint=BP);assert x is not None and x['_bound_ok']is False;_,ut,l,uc=cW(x,BP,f'{AA}:{AC}|evicted',AA,AC,True);assert ut is True and uc is False and l.endswith(GA);h=z(aC());q=_s('a2');s3,s7=I(a,b,q,i);s4=z({AO:[{AX:EA,EA:z({W:True,'results':[{CN:'past note',AO:h,EA:h}],BW:{AY:h}})}]});B(s7,1,'search memory',*bT(2,'mcp_unitares-governance_search_shared_memory',{'query':'stale'},'ssm-1',s4,d),*N(4,'after_ssm','c-ssm',y));sp=cI(q,s3);sw=aZ(a/'ssm_ws');aW(sp,sw,q,B2);w=bW(sp,q,bound=True);assert w is not None and len(w[0])==1 and(w[1][BE]is False);c=_s('a3');rb,rt=M(a,b,c);B(rt,1,'rotate, reject, recover',*cE(2,O(o),'r1',aP(AA,o),d),*aR(4,{},'sy-r',h,y));aN(c,'sy-r',csid=o);r1=bG(P(c,rb));nt={AW:AA,G:u,BI:False,CR:c,CG:g,'eviction_seq':1};assert aE(r1.candidates,nt,False,c,refusal_steps=r1.refusal_steps)[0]is None;D(rt,*cE(6,O(u),'r3',aP(AA,u),y));r=bG(P(c,rb));t,_=aE(r.candidates,{AW:AA,G:AC,BI:False,CR:c,CG:i},False,c,refusal_steps=r.refusal_steps);assert t is not None and t[G]==u and(t['eviction_seq']==1);rc,rm=aE(r.candidates,t,False,c,refusal_steps=r.refusal_steps);assert rc is None and rm is True;e=_s('a4');m,j=M(a,b,e);ms=m/DN/FE/'3'/D3;uf=dB(e,m,C(),'m-sp-1');dH(uf);B(j,1,'mint with missing spill',*aD(2,C(),'m-sp-1',f"The tool's output was truncated. You can find the full output in a file at file://{ms}.",d));ui=bG(P(e,m));assert ui.corrupt_or_gapped is True and ui.failed_attempts==[];us=dB(e,m,C(),'m-sp-2');cY(us);p=_s('a5');s2,st=M(a,b,p);B(st,1,'same batch reconfirm + sync',cH(2,L(B6,O(),'id-a'),L(AM,{},'sy-a')),T(3,{W:True,Z:AA,G:AC,BO:True,C5:CJ},d),T(4,h,d));si=bG(P(p,s2));sr,sm=aE(si.candidates,{AW:AA,G:AC,BI:False,CR:p,CG:i},False,p,refusal_steps=si.refusal_steps);assert(sr is None and sm is True)and ha
def test_c43(tmp_path,monkeypatch):
 a=tmp_path;cF(a,monkeypatch);b=EF;d=D0;k=DZ;n=_s('a0');w,r=I(a,monkeypatch,n,b);B(r,1,'partial',bR(2,AM,{},'sy-p'))
 with open(r,'ab')as s:
  s.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 t=dT(n,w,{});q=aA(t);assert q=={A6:B7}and CL not in q
 for ic in('pytest -o log_file=tests/test_log.py tests/test_a.py','pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
  vi=J(ic,a,AF,slot='codex:r40:ini-write');assert vi[CA]==B8,f'falsely emitted {ic}: {vi}'
 e=DQ;j=I2(z({B4:e}));assert j==C7;Y(a,j,b,extra=aS(e));x,dt=M(a,monkeypatch,e);B(dt,1,'punctuated cid',*N(2,'dot_slot','c-dot',d));m=aM(cI(e,x),j,'agy',a);assert len(m)==1 and m[0][AY][BJ]==aO('dot_slot');c=_s('a1');y,i=I(a,monkeypatch,c,b);B(i,1,'turn 1 clean',*N(2,'t1','c1',d));l=cU(c,y);f=aM(l,c,'agy',a);assert len(f)==1;B(i,4,'turn 2 gapped',*N(6,'t2_gapped','c2',k));assert aJ(l,c,a,posts=f)==AE;B(i,8,'turn 3 clean',*N(9,'t3_clean','c3',k));assert aJ(l,c,a,posts=f)==CS;bE(f,'t1','t3_clean');g=_s('a2');u,mt=I(a,monkeypatch,g,b);B(mt,1,'multi ws',*eZ(2,'.venv/bin/pytest tests/test_mw.py -q','c-mw',d));mp=aM(P(g,u,['/tmp/x','/repo']),g,'agy',a,FF);assert mp==[];o=_s('a3');p,v=I(a,monkeypatch,o,b);mr=p/DN/FE/'3'/D3;B(v,1,'search spill',*bT(2,'mcp_unitares-governance_search_shared_memory',{'query':'q'},'ssm',f"The tool's output was truncated. You can find the full output in a file at file://{mr}.",d),*N(4,'after_ro_spill','c-ro',k));h=aU(p,o);assert h is not None and len(h[0])==1 and(h[1][BE]is False);R(monkeypatch,to,'MAX_WITHHELD_LEDGER_BYTES',128);wp=to._analysis_dir(a)/CI
 for iw in range(4):
  to._append_withheld_ledger(home=a,agent_uuid=AA,host=S,verdict={'runner':GE,ES:ET,IQ:f'r-{iw}',BJ:[]})
 assert wp.exists()and Path(f'{wp}.1').exists()
def test_c44(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;from contextlib import contextmanager;eq(tp,mp);ha=HK();nd=datetime.now(timezone.utc).replace(microsecond=0);ti=aI(nd,60);ab=aI(nd,20);tm=(nd-timedelta(seconds=20)).replace(microsecond=960000).isoformat();t15=aI(nd,10);ub='91919191-1111-4222-8333-919191919191';s10=_s('a0');so,s11=I(tp,mp,s10,ti);mo=so/DN/FE/'3'/D3;B(s11,1,'switch',*aD(2,C(AA,BG),'m-sp',f"The tool's output was truncated. You can find the full output in a file at file://{mo}.",ab),*N(4,'after_unreadable_ob','c-sp',t15));s9=aU(so,s10);assert s9 is not None and s9[0]==[]and(s9[1][BE]is True);rl=dQ(AI,AA,AC,ha,tm);fb=aK(z(aP()),fallback_csid=AC,allow_bound_identity=True);assert fb is not None;fb[C2]=ab;fb[ID]=True;fb['_slot_bound_transcript']=True;assert aE([(fb,{CO:BP})],rl,True,AI)[0]is None;i3=[{'turn_seq':1,'batch_id':1,'objs':[aC()],IH:AC,'auto_injects_csid':False,'step_at':tm}];fi={**fb,'_turn_seq':2,'_batch_id':2};lc={AW:AA,G:AC,BI:False,A8:2,CR:AI,CG:ti};i2,_=aE([(fi,{CO:BP})],lc,False,AI,refusal_steps=i3);assert i2 is not None and i2[BI]is False;cm=z(dS({W:True,Z:ub,E0:True,G:None},H()));assert aK(cm)is None and HF(cm,tool_hint=A3)is None;su=z(dS({W:True,Z:AA,E0:True,G:None},H()));pw=aK(su);assert pw is not None and pw[EQ]is True and(pw[F2]is False);p8=HF(su,tool_hint=A3);assert p8 is not None and p8[EQ]is True and(p8[F2]is False);ir=_s('a1');i1=aZ(tp/'idle_re_ws');Y(tp,ir,ti);ap=bY(tp)/'binding-activity'/ f'{ir}.json';ap.parent.mkdir(parents=True,exist_ok=True);dU(ap,{AW:AA,G:AC,'last_active':1.0});os.utime(bP(tp,ir),(1.0,1.0));pf=resolve_proof_session_file(ir);assert pf is not None and ba.is_idle(pf,ir,AA,AC)is True;ib,it=M(tp,mp,ir);B(it,1,'resume idle',*cE(2,O(),'bs-idle',aP(),ab));ic=bI(ir,ib,AZ,{},'cws-idle');di=aA(ic);assert di[A6]==B7 and di[CL][G]==AC;aW(ic,i1,ir,BD);assert ba.is_idle(pf,ir,AA,AC)is False;aa=_s('a2');rb,rt=M(tp,mp,aa)
 def _agy_turn_rows(step0,tag):
  return[cK(step0,f't-{tag}'),{A4:step0+1,AX:CX,F6:[{'id':f'c-{tag}',DT:BM,'args':{'CommandLine':f'pytest tests/test_{tag}.py -q'}}]},{A4:step0+2,AX:FD,BB:EY,AO:f'Created At: {ab}\nCompleted At: {ab}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}]
 rp=cI(aa,rb);rt.write_text(''.join((z(r)+'\n' for r in _agy_turn_rows(1,'a'))),encoding=A5);HG(rt,384);_,sr=bW(rp,aa,skip_watermark_only=True,bound=True);rt.write_text(''.join((z(r)+'\n' for r in _agy_turn_rows(1,'b'))),encoding=A5);i6,s14=bW(rp,aa,sr,bound=True);assert i6==[];D(rt,*_agy_turn_rows(4,'c'));i7,_=bW(rp,aa,s14,bound=True);bS(i7,'c');cr=aL(tp,'a0.jsonl');cr.parent.mkdir(parents=True,exist_ok=True)
 def _cdx_rows(tag):
  c=eT(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=BK,thread_id=aa,timestamp=ab,turn_id=f'turn-{tag}');return[cA(aa,AF),{AX:'event_msg',FW:{AX:'task_started',C9:f'turn-{tag}'}},c]
 bN(cr,''.join((z(r)+'\n' for r in _cdx_rows('a'))));_,s12=bD(cr,aa,tp,skip_watermark_only=True);bU(cr,''.join((z(r)+'\n' for r in _cdx_rows('b'))));i4,s13=bX(str(cr),aa,s12,home=tp,bound=True);assert i4==[];D(cr,aB('turn-c'),F('id-c','turn-c','c',aa,t15));i5,_=bX(str(cr),aa,s13,home=tp,bound=True);bS(i5,'c')
 for ac in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",'pytest tests/test_a.py <<EOF\nunterminated',"pytest tests/test_a.py -k 'unclosed_quote",'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
  ma=HN(ac,cwd=AF,require_cwd_for_scope=True);assert ma['ambiguous_shell']is True;va=J(ma,tp,slot=AI);assert va[CA]==B8
 ws=_s('a3');ww=aZ(tp/'wh_ws');wb,wt=I(tp,mp,ws,ti);B(wt,1,'work',bR(2,AZ,{},'cws-wh'))
 with wt.open('ab')as fh:
  fh.write(b'{"type":"GENERIC","step_index":3')
 wp=bI(ws,wb,AZ,{},'cws-wh');assert aA(wp)=={A6:B7};bU(wt,'');cu=z(DU);B(wt,1,'work',*bT(2,AZ,{},'cws-wh',cu,ab),*N(4,'wh_live','c-wh',t15));w16=cI(ws,wb);aW(w16,ww,ws,B2);wc=bW(w16,ws,bound=True);assert wc is not None and len(wc[0])==1 and(wc[1][BE]is False);io=bI(ws,wb,AZ,{},'cws-inj');assert aA(io)[CL][G]==AC;D(wt,*bT(6,AZ,{},'cws-inj',cu,t15));aW(w16,ww,ws,BD);wd=aH(tp,ws);assert wd[BI]is True and wd[DB]==BL;rd='session.r41.dot';cd='session_r41_dot';Y(tp,cd,ti,extra=aS(rd));db,dt=M(tp,mp,rd);D(dt,*_agy_turn_rows(1,'dis_dot'));dp=cU(rd,db);rs=to._state_lock
 @contextmanager
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy');yield
 aQ(mp,'off');R(mp,to,DR,_contended_lock);assert aJ(dp,cd,tp)==CM;R(mp,to,DR,rs);aQ(mp,'on');D(dt,*_agy_turn_rows(4,'en_dot'));d0=aM(dp,cd,'agy',tp);bE(d0,'en_dot')
def test_c45(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;eq(a,b);ha=HK();n=datetime.now(timezone.utc).replace(microsecond=0);o=aI(n,60);v=(n-timedelta(seconds=20)).replace(microsecond=10000).isoformat();tl=(n-timedelta(seconds=20)).replace(microsecond=900000).isoformat();t5=aI(n,10);p=aI(n,5);d='92929292-1111-4222-8333-929292929292';k='agent-r42-b';e=bY(a)/'.agy-pretool-inject-stale_old.json';e.parent.mkdir(parents=True,exist_ok=True);cO(e,{A8:1,CR:'stale_old',GX:[]});om=HJ.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S+120.0);os.utime(e,(om,om));aN(AI,'sweep-trigger');assert not e.exists();ad=eR(a);f=ad/ f"test-ledger-{'deadbeef' * 4}.json";cO(f,{'scope:old':1.0});ol=HJ.time()-(to.RESOLUTION_WINDOW_S+120.0);os.utime(f,(ol,ol));s=fz(ad,'active-scope');to._save_resolution_ledger(s,{'scope:live':HJ.time()});assert not f.exists()and s.exists();to._save_resolution_ledger(s,{});assert not s.exists();h=_s('a0');p5,p2=M(a,b,h);B(p2,1,'long turn',*aD(2,C(),'m-a',H(),o),*aR(4,{},'s-rej',aC(),v),*aD(6,C(),'m-b',H(d,k),t5));aN(h,'s-rej');pp=P(h,p5);fi=bG(pp);fc,_=aE(fi.candidates,{},True,h,refusal_steps=fi.refusal_steps);assert fc is not None and fc[AW]==d
 for i4 in range(80):
  aN(h,f'later-{i4}',csid=k)
 pf=_d(h);pd=dI(pf)
 for j in pd[GX]:
  if j.get(E5)=='s-rej':
   j['ts']=HJ.time()-5000.0
 cO(pf,pd);si=bG(pp);s7,_=aE(si.candidates,{},True,h,refusal_steps=si.refusal_steps);assert s7 is not None and s7[AW]==d;b1=_s('a1');br,b2=I(a,b,b1,o);B(b2,1,'bg then switch',aG(2,E('bg_under_a'),'c-bg'),T(3,f'Created At: {t5}\nTool is running as a background task with task id: {b1}/task-3\n',status=E6),bR(4,AG,C(AA,BG),'sw-b'),{A4:5,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t5} sender={b1}/task-3 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b1}/task-3" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},T(6,H(d,k),p),*N(7,'under_b_only','c-b',p));y=cU(b1,br);assert aJ(y,b1,a,sender=lambda*_a:C0)==BC;rp=aM(y,b1,'agy',a);bE(rp,'bg_under_a');ps=_s('a2');pb,pt=I(a,b,ps,t5,uuid=d,csid=k);B(pt,1,'parallel',cH(2,L(AG,C(),'m-p'),L(BM,cT(E('parallel_prebind')),'c-p')),T(3,H(d,k),t5),T(4,AP,p),aG(5,E('seq_postbind'),'c-post'),T(6,AP,p));pi,_=e5(pb,ps,target_agent_uuid=d,target_client_session_id=k,bind_ts=dW(t5),identity_changed=True);bS(pi,'seq_postbind');g1=_s('a3');gb,gt=I(a,b,g1,extra=eE(AA,AC,ha,o));B(gt,1,'recover via use_tool',bR(2,AQ,bO(A3,C(AA,BG))));gm=bI(g1,gb,AQ,bO(A3,C(AA,BG)));dH(gm);w=_s('a4');gl,g0=I(a,b,w,o);B(g0,1,'sync via use_tool');gs=bI(w,gl,AQ,bO(CF,{CV:'ok'}));dg=aA(gs);assert dg[CL][G]==AC;u=HW(w);assert u and u[-1][CO]==CF and(u[-1]['csid']==AC);t=_s('a5');sw=aZ(a/'sl_ws');s8,i=I(a,b,t,o);D(i,{AX:C8,D2:'go'},cQ(L(AZ,{})));s9=bI(t,s8,AZ,{});assert aA(s9)[CL][G]==AC;D(i,cR({W:True,CO:D8}));D(i,{AX:C8,D2:'go'},cQ(L(AZ,{})))
 with i.open('ab')as fh:
  fh.write(b'{"type":"GENERIC"')
 assert aA(s9)=={A6:B7};rl=[ln for ln in i.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(rl)+b'\n');cu=z(DU);D(i,cR(cu));aW(P(t,s8),sw,t,B2);c=_s('a6');r=dW(tl);assert r is not None;m,s4=M(a,b,c);aN(c,'s-early',last_step=2);B(s4,1,'subsec',*aR(2,{},'s-early',aC(),v),*N(4,'subsec_agy','c-ok',t5));sa=aU(m,c,bind_ts=r,refusal_cutoff_ts=r);assert sa is not None and[x[BR][BJ]for x in sa[0]]==_t('subsec_agy');g=aL(a,'a0.jsonl');K(g,c,'t-sub',eH(c,'t-sub',O(),z(aC()),v),F('c-sub-1','t-sub','subsec_cdx',c,t5));q,l=bD(g,c,a,refusal_cutoff_ts=r);assert l[BE]is False and ex(q)==_t('subsec_cdx')
def test_c46(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;eq(a,b);ha=HK();nd,h,e=aX(60,20);u='93939393-1111-4222-8333-939393939393';ad=eR(a)
 for i0 in range(180):
  (ad/ f'noise-{i0:03d}.txt').write_text('x',encoding=A5)
 s6=ad/ f"test-ledger-{'abcd1234' * 4}.json";cO(s6,{'s:old':1.0});ol=HJ.time()-(to.RESOLUTION_WINDOW_S+120.0);os.utime(s6,(ol,ol));to._prune_stale_resolution_ledgers(ad);assert not s6.exists();i3=she._agy_pretool_inject_dir();i3.mkdir(mode=448,parents=True,exist_ok=True)
 for i2 in range(200):
  (bY(a)/ f'session-pad-{i2:03d}.json').write_text('{}',encoding=A5)
 p=_d('expired-slot');cO(p,{A8:1,CR:'expired-slot',GX:[]});et=HJ.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S+120.0);os.utime(p,(et,et));p1='pinned-10d-slot';n=HJ.time()-10*86400.0;s=_d(p1);cO(s,{A8:1,CR:p1,GX:[{E5:'p1',CO:CF,'last_step':1,'turn_fp':'tf','csid':AC,'ts':n,'pinned':True}]});os.utime(s,(n,n));aN(AI,'trig');assert(not p.exists()and s.exists())and len(HW(p1))==1;i=_s('a0');aN(i,'pin-keep',pinned=True);lc='agent-'+'x'*122
 for i1 in range(600):
  aN(i,f'c-{i1}',csid=lc)
 bp=_d(i);assert bp.stat().st_size<=she._AGY_PRETOOL_INJECT_MAX_BYTES;lb=HW(i);assert any((r.get(E5)=='pin-keep' and r.get('pinned')is True for r in lb));dc,w=('session.r43','session_r43');o=I2(z({B4:dc}));assert o==w;db,dt=M(a,b,dc);ub,ut=M(a,b,w);B(dt,1,'a',*N(2,'dot','d1',e));B(ut,1,'b',*N(2,'und','u1',e));do,ds=bW(cI(dc,db),o,bound=True);bS(do,'dot');assert bW(cI(w,ub),o,ds,bound=True)is None;rs=_s('a1');rb,r9=M(a,b,rs);B(r9,1,CE,*N(2,'pre_res','pre-c',h),*cB(4,{G:AC,CE:True},'id-res',{W:True,Z:AA,G:AC,BO:True,C5:CJ}),*N(6,'post_res','post-c',e));ri,_=aU(rb,rs,bind_ts=None);bS(ri,'post_res');d=_s('a2');l,g=I(a,b,d,h);p5='p'*600000;D(g,{AX:C8,D2:'t1'},cR(p5),{AX:C8,D2:'t2'},cQ(L(AM,{})));rp=dT(d,l,{});assert aA(rp)[CL][G]==AC;D(g,cR(aC()));ib=bG(P(d,l));assert ib.refusal_steps and ib.refusal_steps[0][H6]==AC;D(g,cR(p5*3));assert g.stat().st_size>2*1024*1024;c=bG(P(d,l));assert not c.truncated_without_start and c.turn_fp==ib.turn_fp;assert c.refusal_steps and c.refusal_steps[0][H6]==AC;y=_s('a3');so,s5=I(a,b,y,h);D(s5,{AX:C8,D2:'go'},cQ(L(AZ,{})));t=bI(y,so,AZ,{});assert aA(t)[CL][G]==AC;D(s5,cR({W:True,CO:D8}));D(s5,{AX:C8,D2:'go'},cQ(L(AZ,{})),cR(DU),cQ(L(BM,cT(E('stepless_ok')),'c-st-ok')),cR(eJ(e)));j=aU(so,y);assert j is not None and j[1][BE]is False and([x[BR][BJ]for x in j[0]]==_t('stepless_ok'));k=_s('a4');q,f=M(a,b,k);B(f,5,'r',*N(6,'rot','same-cid',e));r4,r7=aU(q,k);assert len(r4)==1;m=f.with_suffix('.rot');B(m,1,'r',*N(2,'rot','same-cid',e));HG(m,384);os.replace(m,f);r5,r8=aU(q,k,r7);assert r5==[];rt=f.with_suffix('.rot2');B(rt,1,'r',*N(2,'rot','new-cid',e));HG(rt,384);os.replace(rt,f);r6,_=aU(q,k,r8);assert len(r6)==1;v=_s('a5');aa,ab=I(a,b,v,h);B(ab,1,'kw');ki=bI(v,aa,AQ,bF(bO(BN,O())));dH(ki);km=bI(v,aa,AQ,bF(bO(A3,C(AA,BG))));dH(km);assert ha and u
def test_c47(tmp_path,monkeypatch):
 a=tmp_path;d=monkeypatch;eq(a,d);nd,c,t4,b=aX(60,30,10);e,h=('94949494-1111-4222-8333-949494949494','agent-r44-b');r=z(aC());g=_s('a0');n,p=M(a,d,g);B(p,1,'work',*aD(2,C(),None,H(),c),bR(4,AM,{}));s3=dT(g,n,{});assert aA(s3)[CL][G]==AC;D(p,T(5,r,t4));y=bG(P(g,n));assert aE(y.candidates,{},True,g,refusal_steps=y.refusal_steps)[0]is None;D(p,eM(6,'<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'));assert aA(s3)=={A6:B7};sm=dB(g,n,C());dH(sm);ws=_s('a1');v,ac=I(a,d,ws,c);B(ac,1,'bg',cV(2,'wait'),{A4:3,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t4} sender={ws}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},bR(4,AM,{}));w6=dT(ws,v,{});assert aA(w6)[CL][G]==AC;D(ac,T(5,r,b),*N(6,'wk_evicted','c-wk',b));m=aU(v,ws,bind_ts=dW(c));assert m is not None and m[1][BE]is True and(m[0]==[]);i=aL(a,'a0.jsonl');K(i,AI,'t-ov');_,o0=bX(str(i),home=a,bound=True);b9='z'*(9*1024*1024);D(i,bB(b9),bM(AI,'t-ov',C(),z(H(e,h)),t4),F('ov-c1','t-ov','after_9m_mint',AI,b),bB('t'*4096));oi,o1=bX(str(i),AI,o0,home=a,read_bound=2048,bound=True);assert o1[BE]is True and oi==[];k,j=('session.r44','session_r44');u=sl._extract_slot(z({B4:k}));Y(a,u,c,extra=aS(k));assert sl.load_usable_session_for_hook(a,z({B4:k}))[AW]==AA and sl.load_usable_session_for_hook(a,z({B4:j}))=={};sa={B4:j,BX:L(AG,C(reason=E3))};dH(sa);dd={B4:j,BX:L(AG,C())};dr=aA(dd);assert(dr[A6]==DM and k in dr['reason'])and dP(a,u,name='a',mtype=DE,harness='agy',host_session_id=j)[BB]==ED;q=_s('a2');ah,ai=M(a,d,q);aN(q,'s-ev',last_step=2);B(ai,1,'ev',*aR(2,{},'s-ev',r,t4),*cE(4,{},'bs-u',aP(),b),*N(6,'after_uuid_only','c-ev',b));o=aU(ah,q,bind_ts=dW(c));assert o is not None and o[1][BE]is True and(o[0]==[]);x=_s('a3');ag,al=M(a,d,x);B(al,1,'who',*cB(2,{DT:'peer'},'ro1',dX(e,h),t4));r2=bG(P(x,ag));assert r2.candidates==[];w=_s('a4');ak,aj=I(a,d,w,c);B(aj,1,'handoff',cH(2,L(AM,{},'sy-1'),L(AG,C(AA,BG),'st-2')));pc=dT(w,ak,{},'sy-1');assert aA(pc)=={A6:B7};l=_s('a5');t,s=I(a,d,l,c);B(s,1,'t1',bR(2,'mcp_unitares-governance_list_tools',{},FN));rp=bI(l,t,'mcp_unitares-governance_list_tools',{},FN);assert aA(rp)[CL][G]==AC;D(s,T(3,{W:True}),cK(4,'t2'),*bT(5,AZ,{},FN,DU,b));rw=aZ(a/'rc_ws');aW(P(l,t),rw,l,B2);f=_s('a6');dt=Q(a,f,'a1.jsonl',c,uuid=e,csid=h);K(dt,f,'t-dc',bM(f,'t-dc',C(),z(H(e,h)),b),bK(eC(f,'t-dc',dR('dc-old',E('delayed_old'),0,BK,AF,BQ)),ts=t4),bK(eC(f,'t-dc',dR('dc-new',E('post_rebind_ok'),0,BK,AF,BQ)),ts=b));dp=dE(dt,f,a,'post_rebind_ok',agent_uuid=e,client_session_id=h)
def test_c48(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;eQ(a,b,token=None,pid=True);nd,h,l,m=aX(60,20,10);e,t=('95959595-1111-4222-8333-959595959595','agent-r45-b')
 for ac in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",'pytest -k $"foo" tests/test_a.py'):
  f=HN(ac,cwd=AF,require_cwd_for_scope=True);assert f['ambiguous_shell']is True and J(f,a,slot=AI)[CA]==B8
 assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)=='abc#123' and to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)=='abc#123';aV(b,CW,D4);aN(AI,'lk-1');import hashlib;ip=_d(AI);j=ip.parent/ f'.shard-{hashlib.sha256(ip.name.encode(A5)).hexdigest()[0]}.lock';assert j.exists();q=HJ.time()-(she._AGY_PRETOOL_INJECT_PINNED_TTL_S+300.0);os.utime(j,(q,q));aN(_s('a4'),'lk-2');assert j.exists();i=_s('a0');g1,y=I(a,b,i,h);B(y,1,'fk');fa=bI(i,g1,AQ,{AT:CF,E4:{BU:O(G6)}});cY(fa);fc=dO(i,BS,{AT:CF,E4:{BU:O(G6)}});cd=cZ(E7,fc);assert e9(cd);g=_s('a1');nw=aZ(a/'ns_ws');p,w=I(a,b,g,h);B(w,1,'ns',*bT(2,AQ,bO('mcp_unitares_start_session',C(AA,BG)),'ns-m',H(e,t),l),*N(4,'ns_b','ns-c',m));aW(P(g,p),nw,g,BD);n=aU(p,g,bind_ts=dW(h));assert n is not None and n[0]==[];k=_s('a2');r,o=M(a,b,k);B(o,1,'t1',*N(2,'t1_c1',FN,l));ri,r3=aU(r,k);bS(ri,'t1_c1');B(o,4,'t2',*N(5,'t2_c1',FN,m));x,_=aU(r,k,r3);bS(x,'t2_c1');d=_s('a3');s=aL(a,'a0.jsonl');K(s,d,'t-cro',eI(d,'t-cro',{DT:'peer'},z(dX(e,t)),l),F('cro-1','t-cro','after_cdx_ro',d,m));u,v=bD(s,d,a);assert v[BE]is False and ex(u)==_t('after_cdx_ro');c='session_r45_gen';Y(a,c,h,extra=aS('session.r45.gen'));hg=bP(a,c);_,gb=oh._read_cache_snapshot(a,c);assert dP(a,c,name='a',mtype=DE,harness='agy',host_session_id=c)[BB]==ED and scio.read_cache_generation_unlocked(hg)==gb[0]
def test_c49(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;import fcntl;import hashlib;from _slot_from_stdin import host_session_id_from_payload,raw_vendor_session_id_from_payload;cJ(a,b);nd,m,t10,e,g=aX(60,40,20,5);v='bbbbbbbb-2222-4222-8222-222222222222';cb='agent-bbbb2222';k=z({B4:D7});s=sl._extract_slot(k);assert s==C7 and host_session_id_from_payload(k)=='' and raw_vendor_session_id_from_payload(k)==D7;Y(a,s,m,extra=aS(C7));assert dP(a,s,name='ex',mtype=DE,harness=DE,host_session_id=host_session_id_from_payload(k))[BB]==ED;q='session_rev_123';rr=z({B4:'session+rev+123'});sr:list[dict]=[];rf=dP(a,q,name='ex',mtype=DE,harness=DE,host_session_id=host_session_id_from_payload(rr),raw_host_session_id=raw_vendor_session_id_from_payload(rr),post_json=lambda _u,p,*_a:(sr.append(p),{BW:{W:True,AW:AA,CC:'a',G:AC,BV:True}})[1]);assert(rf[BB]=='ok' and 'host_session' not in sr[0][BU])and dP(a,q,name='ex',mtype=DE,harness=DE,host_session_id=q)[BB]==ED;ws=_s('a0');ag,af=I(a,b,ws,m);wr={BW:{AO:[{AX:EA,EA:'informational banner'},{AX:EA,EA:z({W:False,F3:True,G:AC,FJ:'session_resolve_miss'})}]}};B(af,1,'wr',*aR(2,O(),'wr-s',f'Created At: {t10}\nCompleted At: {t10}\n'+z(wr)),*N(4,'after_wrapped_refusal','wr-c',e));eG(ag,ws,bind_ts=dW(m));ps=_s('a1');ae,ah=M(a,b,ps);B(ah,1,'pb',*N(2,'pre_first_bind','pb-c0',t10),*cB(4,{G:'agent-earlier-csid',CE:True},'pb-i1',dX(AA,'agent-earlier-csid')),*cB(6,{G:AC,CE:True},'pb-i2',dX(AA,AC)),*N(8,'post_second_bind','pb-c1',e));pi,_=aU(ae,ps);bS(pi,'post_second_bind');l=_s('a2');t,i=M(a,b,l);w=[cK(1,'rn'),aG(2,E('renum')),bZ(3,t10)];D(i,*w);ri,r6=aU(t,l);assert len(ri)==1;r5=[{**r,A4:r[A4]+20}for r in w];bU(i,'\n'.join((z(x)for x in r5))+'\n');r0,r7=aU(t,l,r6);assert r0==[];r8=i.parent/'transcript_rot.jsonl';r8.write_text('\n'.join((z({**r,A4:r[A4]+100})for r in w))+'\n',encoding=A5);os.replace(r8,i);r1,_=aU(t,l,r7);assert r1==[];aV(b,'UNITARES_ORCHESTRATED','1');aV(b,'UNITARES_CLIENT_SESSION_ID','agent:/thread-r46');aV(b,'UNITARES_ORCHESTRATED_OWNER_PID',str(os.getpid()));aV(b,C1,str(os.getpid()));g1=_s('a3');gb,gt=M(a,b,g1);B(gt,1,'gws');gs=bI(g1,gb,AQ,bF(bO(A3,'{}')));u=aA(gs);assert(u[A6]==B7 and isinstance(u[CL][E4][BU],str))and HI(u[CL][E4][BU])[G]=='agent:/thread-r46';cM(b,'UNITARES_ORCHESTRATED');cM(b,'UNITARES_CLIENT_SESSION_ID');cM(b,'UNITARES_ORCHESTRATED_OWNER_PID');cM(b,C1);vp=J('pytest -o python_files=test_good.py',a,AF,slot='codex:r46:pyfiles');aT(vp,BA);c=_s('a4');d=Q(a,c,'a0.jsonl',m);K(d,c,'t-r1')
 with d.open('a',encoding=A5)as fh:
  fh.write('{corrupt json row\n')
 D(d,F('rec-c1','t-r1','dropped_inc',c,t10));y=bC(d,c,a,FF);assert y==[];wl=[HI(ln)for ln in(bY(a)/'analysis'/CI).read_text(encoding=A5).splitlines()if ln.strip()];assert any((r.get(ES)==DX for r in wl));D(d,aB('t-r2'),eH(c,'t-r2',O(),z({W:True,Z:AA,FU:FV}),e),F('rec-c2','t-r2','recovered_inc',c,g));assert bA(d,c,a,posts=y)==CS;bE(y,'recovered_inc');o=_s('a5');ac,ad=I(a,b,o,None,uuid=v,csid=cb,extra={CD:e,B9:A1});B(ad,1,'t1',*aD(2,C(),'hb-m',f'Created At: {t10}\nCompleted At: {t10}\n'+z(H())),*aR(4,O(),'hb-r',f'Created At: {t10}\nCompleted At: {t10}\n'+z({W:False,F3:True,'error_code':'SESSION_NOT_FOUND',G:AC,FJ:'rejected'})));hp=dV(ac,o,a,AE,agent_uuid=v,client_session_id=cb);B(ad,6,'t2',*N(7,'under_harness_b','hb-c',g));assert dD(ac,o,a,posts=hp,agent_uuid=v,client_session_id=cb)==CS;bE(hp,'under_harness_b');h=a/'agy-locks';h.mkdir(mode=448)
 for idx in range(25):
  j=h/ f'inj-slot-{idx}.json';f=she._open_agy_pretool_lock_fd(j);assert f is not None;os.close(f)
 l2=[p.name for p in h.iterdir()];assert all((n.startswith('.shard-')and n.endswith('.lock')for n in l2))and len(l2)<=16;ti=h/'inj-timeout.json';sh=hashlib.sha256(ti.name.encode(A5)).hexdigest()[0];hf=os.open(str(h/ f'.shard-{sh}.lock'),os.O_RDWR|os.O_CREAT,384)
 try:
  fcntl.flock(hf,fcntl.LOCK_EX|fcntl.LOCK_NB);assert she._open_agy_pretool_lock_fd(ti,timeout_s=0.03)is None
 finally:
  os.close(hf)
def test_c50(tmp_path,monkeypatch):
 a=tmp_path;m=monkeypatch;cJ(a,m);nd,x,t0,i,f,y=aX(60,45,30,15,5);h='bbbbbbbb-7777-4777-8777-777777777777';r='agent-b777';e=_s('a0');s=Q(a,e,'a0.jsonl',None,extra={CD:f,B9:FB});K(s,e,'t-own',dA(e,'t-own',O(),z(aP(AA,AC)),t0),F('own-1','t-own','own_after_bind',e,i));op=dE(s,e,a,'own_after_bind');w=_s('a1');ab,at=I(a,m,w,None,extra={CD:f,B9:FB});B(at,1,'own',*cE(2,O(),'ao-b',f'Created At: {t0}\nCompleted At: {t0}\n'+z(aP(AA,AC))),*N(4,'agy_own_pre','ao-c',i));ap=_c(ab,w,a,'agy_own_pre');d=_s('a2');g=Q(a,d,'a1.jsonl',None,uuid=h,csid=r,extra={CD:f,B9:A1});K(g,d,'t-rep1',bM(d,'t-rep1',C(),z(H()),t0),F('rep-ca','t-rep1','under_a_before_cutoff',d,i));k=bC(g,d,a,AE,agent_uuid=h,client_session_id=r);assert k==[];D(g,aB('t-rep2'),F('rep-cb','t-rep2','under_b_after_cutoff',d,y));assert bA(g,d,a,posts=k,agent_uuid=h,client_session_id=r)==CS and[(p[Z],p[AY][BJ])for p in k]==[(h,aO('under_b_after_cutoff'))];b=_s('a3');c=Q(a,b,'a2.jsonl',x);K(c,b,'t-i1')
 with c.open('a',encoding=A5)as j:
  j.write('{corrupt\n')
 se=bK({AX:GL,DG:b,C9:'t-i1',E9:{'id':'paired-1',AX:DW,BR:E('paired_inc')}},ts=t0);le=eK(b,'t-i1','list_tools',{},z({W:True}),t0);D(c,se,le,F('paired-1','t-i1','paired_inc',b,i));o=bC(c,b,a,FF);assert o==[];l=[HI(ln)for ln in(bY(a)/'analysis'/CI).read_text(encoding=A5).splitlines()if ln.strip()];assert l[-1][ES]==DX and l[-1][IQ]==DX and(l[-1]['dropped_commands']==1)
 with c.open('a',encoding=A5)as j:
  j.write('{corrupt2\n')
 i0=eH(b,'t-i1',O(),z({W:True,Z:AA,FU:FV}),f);D(c,i0,F('imm-ok','t-i1','immediate_after_corrupt',b,y));assert bA(c,b,a,posts=o)==CS;bE(o,'immediate_after_corrupt');q=_s('a4');t,gt=I(a,m,q,x);B(gt,1,'gwn')
 for nn in(AG,AR):
  gi=bI(q,t,AQ,bO(nn,C()));assert aA(gi)[A6]==DM;gk=bI(q,t,AQ,bF(bF(bO(nn,C()))));assert aA(gk)[A6]==DM
 n='codex:r47:delayed';vf=J(E('x'),a,AF,AU,'1',n,100.0);aT(vf,DJ);v=J(E('y'),a,AF,slot=n,now=90.0);assert v[CA]==BA and v[BH]is None;u=J(E('x'),a,AF,slot=n,now=110.0);assert u[CA]==BA and u[BH]==10.0
def test_c51(tmp_path,monkeypatch):
 a=tmp_path;cF(a,monkeypatch);nd,d,p,t3,t,t5=aX(60,45,30,15,5);c='bbbbbbbb-8888-4888-8888-888888888888';h='agent-b888';uc='cccccccc-8888-4888-8888-888888888888';cc='agent-c888';o=C7;Y(a,o,d,extra=aS(DQ));p1={AS:o,AT:AR,BZ:'tu-col-1',BF:C()};x=HL(['/bin/bash',str(AN/'hooks'/B5),AL,S],input=z(p1),text=True,capture_output=True,cwd=str(a),env={**os.environ,'HOME':str(a)});assert x.returncode==0 and DQ in x.stdout;pi={AS:o,AT:AR,BZ:'tu-col-1',BF:C(),BY:cP(H(c,h))};HL(['/bin/bash',str(AN/'hooks'/CT),AL,S],input=z(pi),text=True,capture_output=True,cwd=str(a),env={**os.environ,'HOME':str(a)},check=True);s1=aH(a,o);assert s1[AW]==AA and s1[CU]==DQ;v=_s('a0');e,f=I(a,monkeypatch,v,d);B(f,1,'mx');mi=bI(v,e,AQ,{AT:A3,E4:{BU:C()}});cY(mi);b=_s('a1');q=Q(a,b,'a0.jsonl',None,uuid=c,csid=h,extra={CD:t,B9:A1});K(q,b,'t-mh1',bM(b,'t-mh1',C(),z(H()),d),dA(b,'t-mh1',O(cc),z(aP(uc,cc)),p));mp=bC(q,b,a,AE,agent_uuid=c,client_session_id=h);D(q,aB('t-mh2'),F('mh-c2','t-mh2','after_multi_hist',b,t5));assert bA(q,b,a,posts=mp,agent_uuid=c,client_session_id=h)==CS;bE(mp,'after_multi_hist');i=_s('a2');y=Q(a,i,'a1.jsonl',None,extra={CD:t,B9:A1});K(y,i,'t-fb1',F('fb-c1','t-fb1','before_failed_bind',i,d),bM(i,'t-fb1',C(),z({W:False,FJ:'transient'}),p));fp=dE(y,i,a,'before_failed_bind');n='codex:r48:delayed-fail';assert J(E('df'),a,AF,AU,'1',n,100.0)[CA]==DJ and J(E('df'),a,AF,AU,'1',n,90.0)[CA]==DJ;w=J(E('df'),a,AF,slot=n,now=95.0);assert w[CA]==BA and w[BH]is None;vd=J(E('df'),a,AF,slot=n,now=110.0);assert(vd[CA]==BA and vd[BH]==10.0)and gci._identity_call_mints_without_proof({DT:'X'})is True;s=_s('a3');nw=aZ(a/'nm_ws');g,j=M(a,monkeypatch,s);B(j,1,'nm',*cB(2,{DT:'X'},'nm-1',{W:True,Z:c,G:h,CY:DA,BV:True},p));aW(P(s,g),nw,s,BD);k=_s('a4');ct=Q(a,k,'a2.jsonl',d);K(ct,k,'t-cnm',eI(k,'t-cnm',{DT:'X',FL:'true'},z({W:True,Z:c,G:h,CY:DA}),p),F('cnm-1','t-cnm','after_name_mint',k,t));ez(ct,k,a,bind_ts=dW(d));l=bY(a)/to.CURSOR_DIRNAME;l.mkdir(parents=True,exist_ok=True);r=l/ f"cursor-{'01234567' * 4}.json";bU(r,'{}');u=l/'.disabled-shard-a.lock';bU(u,'');m=HJ.time()-(to.CURSOR_RETENTION_S+600.0);os.utime(r,(m,m));os.utime(u,(m,m));to._prune_stale_cursor_files(l);assert not r.exists()and u.exists()
def test_c52(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;cF(tp,mp);nd,ti,t2,t3,t4,t5=aX(60,45,30,15,5);ac='bbbbbbbb-9999-4999-8999-999999999999';ab='agent-b999';bs=C7;Y(tp,bs,ti,extra=aS(DQ));bsb,bst=M(tp,mp,D7);B(bst,1,'bs');bc=fj(D7,bsb,O());cY(bc);ob,ot=M(tp,mp,DQ);B(ot,1,'bs-own');bo=fj(DQ,ob,O('agent-new-csid'));dH(bo);ss=_s('a0');sw=aZ(tp/'sb_ws');sbb,sbt=I(tp,mp,ss,ti);B(sbt,1,'sb');ts=she._compute_agy_turn_fp_from_lines(sbt.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(sbt));aN(ss,'sy-rej',turn_fp=ts);D(sbt,cH(2,L(B6,{G:AC,CE:True},'id-reconf'),L(AM,{},'sy-rej')),T(3,dX(AA,AC),t2),T(4,{W:False,F3:True,FJ:'session_resolve_miss'},t3));aW(P(ss,sbb),sw,ss,BD);ns=dT(ss,sbb,{},'sy-next');assert CL not in aA(ns);aa='session_conc'
 def _racier_post(_u,_p,*_a):
  w_res=dP(tp,aa,name='a',mtype=DE,harness=DE,host_session_id='session.conc',post_json=lambda*_x:{BW:{W:True,AW:AA,CC:'a',G:AC,BV:True}});assert w_res[BB]=='ok';return{BW:{W:True,AW:ac,CC:'b',G:ab,BV:True}}
 c0=dP(tp,aa,name='b',mtype=DE,harness=DE,host_session_id='session_conc',post_json=_racier_post);assert c0[BB]==ED and AW not in c0;rs=_s('a1');rwb,rwt=I(tp,mp,rs,ti);ra=[cK(1,'rw'),aG(2,E('rw_a')),bZ(3,t2)];D(rwt,*ra);rp=cU(rs,rwb);r1=aM(rp,rs,'agy',tp);assert aJ(rp,rs,tp,posts=r1)==AE;rb=[cK(1,'rw'),aG(2,E('rw_b')),bZ(3,t2)];assert len('\n'.join((z(x)for x in rb))+'\n')==len('\n'.join((z(x)for x in ra))+'\n');bU(rwt,'\n'.join((z(x)for x in rb))+'\n');assert aJ(rp,rs,tp,posts=r1)==CS;bE(r1,'rw_a','rw_b');hs=_s('a2');ht=Q(tp,hs,'a0.jsonl',None,extra={CD:t4,B9:FB});K(ht,hs,'t-ht1',dA(hs,'t-ht1',O(),z(aP(AA,AC)),ti),bM(hs,'t-ht1',C(),z(H(ac,ab)),t2));hp=bC(ht,hs,tp,AE);D(ht,aB('t-ht2'),F('ht-c2','t-ht2','post_resume_ok',hs,t5));assert bA(ht,hs,tp,posts=hp)==CS;bE(hp,'post_resume_ok');ps='codex:r49:phantom';assert J(E('ph'),tp,AF,AU,'1',ps,100.0)[CA]==DJ;vp=J(E('ph'),tp,AF,slot=ps,now=110.0);assert vp[BH]==10.0 and J(E('ph'),tp,AF,AU,'1',ps,90.0)[CA]==DJ;v6=J(E('ph'),tp,AF,slot=ps,now=120.0);assert v6[BH]is None;rc=HL([sys.executable,str(AN/FC/'_slot_from_stdin.py'),'--raw-host-session-id'],input=z({AS:D7}),text=True,capture_output=True,check=True);assert rc.stdout.strip()==D7;tc=dO(bs,CQ,{CN:'s','tags':['Upper_Tag']});td=cZ(E7,tc);assert td is not None and td[DD]['updatedInput']['tags']==['upper-tag']and(G not in td[DD]['updatedInput']);cr=bY(tp)/to.CURSOR_DIRNAME;assert all((not p.name.endswith('.json.lock')for p in cr.iterdir()))
def test_c53(tmp_path,monkeypatch):
 a=tmp_path;n=monkeypatch;from _session_lookup import colliding_slot_owner_for_hook,load_usable_session_for_hook;cF(a,n);nd,m,t7,t,u,f=aX(60,45,30,15,5);c='bbbbbbbb-5050-4050-8050-505050505050';d='agent-b5050';i=_s('a0');s=Q(a,i,'a0.jsonl',None,uuid=c,csid=d,extra={CD:u,B9:A1});K(s,i,'t-hb1',bM(i,'t-hb1',C(),z(H()),m),aB('t-hb2'),eH(i,'t-hb2',O(),z({W:True,Z:AA,G:AC,FU:FV}),t7),F('hbc-t2','t-hb2','prior_u_turn2',i,t));y=bC(s,i,a,AE,agent_uuid=c,client_session_id=d);D(s,aB('t-hb3'),F('hbc-t3','t-hb3','new_v_turn3',i,f));assert bA(s,i,a,posts=y,agent_uuid=c,client_session_id=d)==CS and[(p[Z],p[AY][BJ],p[AY]['evidence_channel'])for p in y]==[(c,aO('new_v_turn3'),'host_transcript')];ha=_s('a1');ab,ad=I(a,n,ha,None,uuid=c,csid=d,extra={CD:u,B9:A1});B(ad,1,'t1',*aD(2,C(),'m1',H(),m),cK(4,'t2'),*N(5,'agy_u_turn2','c-u',t));hp=dV(ab,ha,a,AE,agent_uuid=c,client_session_id=d);q=_s('a2');x=aL(a,'a1.jsonl');pc=F('pg-c1','t-pg1','pg_foreign',q,t);p3=bB('x'*1100);K(x,q,'t-pg1',bM(q,'t-pg1',C(),z(H()),m),p3,p3,pc);R(n,to,CK,1000)
 for i2 in(False,True):
  af,e=eU(x,q,a,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=dW(u),is_auto_origin=True,ignore_pre_turn_binds=i2,read_bound=1000);assert af==[]and e.get(F4)is True;ac,g=bX(str(x),q,e,home=a,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=dW(u),is_auto_origin=True,ignore_pre_turn_binds=i2,read_bound=1000);assert ac==[]and g.get(F4)is False
 eA(a,C7,m);assert colliding_slot_owner_for_hook(z({AS:DQ}))==C7;br=dO(DQ,A2,O());assert cZ(E7,br)[DD][DV]==DM;Y(a,'owner_dot',m,extra=aS('owner.dot'));assert load_usable_session_for_hook(a,z({AS:'owner.dot'}))[AW]==AA and colliding_slot_owner_for_hook(z({AS:'owner+dot'}))=='owner.dot';w=_s('a3');j,l=I(a,n,w,m);B(l,1,'gw');ga=bI(w,j,AQ,bO(D8,bF({Z:c})),'gw-kw');assert CL not in aA(ga);gc=dO(w,BS,bO(D8,bF({Z:c})));assert cZ(E7,gc)is None;k=_s('a4');ae,b=I(a,n,k);np=cQ(L(BM,cT(E('noid'))));ng=cR(AP);B(b,1,'rot',{**np,A4:2},{**ng,A4:3});h:list[dict]=[];o=cU(k,ae);assert aJ(o,k,a,posts=h)==CS;D(b,{**np,A4:4},{**ng,A4:5});assert aJ(o,k,a,posts=h)==CS and len(h)==2;rt=b.parent/'transcript.jsonl.rot0';bN(rt,ey(b));rt.replace(b);assert aJ(o,k,a,posts=h)==AE and len(h)==2;ip=cQ(L(BM,cT(E('id_rot')),'dup-id'));D(b,{**ip,A4:6},bZ(7,t7));assert aJ(o,k,a,posts=h)==CS;s1=ey(b);r6=b.parent/'transcript.jsonl.rot';bN(r6,s1);r6.replace(b);D(b,{**ip,A4:8},bZ(9,t));assert aJ(o,k,a,posts=h)==CS;bE(h,'noid','noid','id_rot','id_rot');v=_s('a5');aN(v,FN,turn_fp='tfp-1',pinned=True);aN(v,FN,csid=d,turn_fp='tfp-2',pinned=False);pr=HW(v);assert[(r['turn_fp'],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',AC,True),('tfp-2',d,False)]
def test_c54(tmp_path,monkeypatch):
 a=tmp_path;c=monkeypatch;cF(a,c);nd,t,p,t3=aX(60,45,30);s='bbbbbbbb-5151-4151-8151-515151515151';i='agent-b5151';d=_s('a0');e,m=I(a,c,d,t);B(m,1,'kw');ka=dB(d,e,bF(C()));cY(ka);k1=dB(d,e,bF(C(AA,BG)));dH(k1);kc=dO(d,AR,bF(C()));assert cZ(E7,kc)[DD][DV]==DM;k2=dO(d,AR,bF(C(AA,BG)));assert cZ(E7,k2)is None
 for of in({E0:True},{'archived':True}):
  y=z({**of,BW:H(s,i)});w=aK(y);assert(w is not None and w[EQ]is True)and aE([(w,{CO:A3})],{},True,'s')==(None,False);u=HF(y,tool_hint=A3);assert(u is None or u.get(EQ)is True)and cW(u,A3,'',s,i,False)[3]is False
 k=_s('a1');s1=aZ(a/'st_ws');l,q=I(a,c,k,t);R(c,she,B0,2048);aN(k,FN,turn_fp='tfp-turn-1',last_step=2);B(q,1,'t2',cV(2,'y'*4096),*aR(10,{},FN,aC(),p));assert dK(P(k,l),s1,k)!=BD;s3=aH(a,k);assert s3.get(BI)is not True;R(c,she,B0,2*1024*1024);b=_s('a2');r=Q(a,b,'a0.jsonl');cc=F('crw-1','t-crw1','crw_a',b,t);pa=bB('a'*320);ro=[*dM(b,'t-crw1'),pa,cc];D(r,*ro);cp=bC(r,b,a);rr=[*dM(b,'t-crw1'),bM(b,'t-crw1',C(),z(H(s,i)),p),cc,F('crw-2','t-crw1','crw_b',b,t3)];bU(r,'\n'.join((z(x)for x in rr))+'\n');assert bA(r,b,a,posts=cp)==AE;bE(cp,'crw_a');h='session.5151';es='session_5151';Y(a,es,extra=aS(h));f,g=M(a,c,h);B(g,1,'eq',*N(2,'eq_once','eq-1',p));ep=aM(cI(h,f),es,'agy',a);assert aJ({B4:h,AS:h,H9:str(f),IT:[AF]},h,a,posts=ep)==AE and len(ep)==1;gb=bI(d,e,AQ,bF(bO(BP,O(i))));assert aA(gb)=={A6:B7};g0=dO(d,BS,bO(BP,O(i)));assert cZ(E7,g0)is None;n=_s('a3');sw=aZ(a/'sp_ws');spb,j=M(a,c,n);B(j,1,'sp',*cB(2,{DT:'NewName'},'id-nm',f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spb}/.system_generated/steps/99/output.txt."),*N(4,'after_spilled_name','c-sp',p));aW(P(n,spb),sw,n,BT);Y(a,n);sp=dV(spb,n,a,AE);o='takeover_51';Y(a,o,extra={CU:'takeover.51',BI:True,DB:BL,B9:A1,CD:t});HL([sys.executable,str(AN/FC/DF),'set',B1,A9,str(a),A7,o,FX,GB],input=z({AW:s,G:i,CU:'takeover+51',CR:o,A8:2,D6:''}),text=True,check=True);v=aH(a,o);assert v.get(BI)is not True and B9 not in v and(v[CU]=='takeover+51')
def test_c55(tmp_path,monkeypatch):
 a=tmp_path;b=monkeypatch;cF(a,b);nd,o,s,t3=aX(60,45,30);m='bbbbbbbb-5252-4252-8252-525252525252';i='agent-b5252';lc={CR:'session.52',AW:AA,G:AC,A8:2};q:list[dict]=[];lr=oh.run_onboard(server_url=DH,agent_name='b',model_type=S,workspace=a,slot='session+52',read_cache=lambda _w,_s=None:dict(lc),write_cache=lambda _w,d,_s=None:q.append(d),post_json=lambda*_a:{BW:{W:True,AW:m,CC:'b',G:i,BV:True}});assert lr[BB]==ED and q==[];k='conv.5252';c='conv_5252';v,ae=M(a,b,k);w,x=M(a,b,c);B(ae,1,'d',*N(2,'disabled_dot','dc1',o));B(x,1,'u');Y(a,c,extra=aS(k));aQ(b,'off');assert aJ(cI(k,v),c,a)==CM;aQ(b,'on');eA(a,c,uuid=m,csid=i);assert dD(w,c,a,sender=lambda*_a:'ok',agent_uuid=m,client_session_id=i)==AE;Y(a,c,extra=aS(k));y=aM(cI(k,v),c,'agy',a,AE);assert y==[];n=_s('a0');e,j=M(a,b,n);Y(a,n);B(j,1,'rn',*cB(2,{DT:'NewName'},'idn','',status=E6),*N(4,'after_running_name','crn',s));assert bG(P(n,e)).corrupt_or_gapped is True;eW(e,n,a);h=_s('a1');u=Q(a,h,'a0.jsonl');K(u,h,'t-kw2',bM(h,'t-kw2',bF(bF(C(reason=E3))),z(H(m,i)),s),F('kw2-c','t-kw2','after_kw2_sub',h,t3));kp=dE(u,h,a,'after_kw2_sub');l=_s('a2');g,f=M(a,b,l);Y(a,l,o);B(f,1,'rt',*aD(2,C(),'m-rt',H(),o),aG(4,E('retry_intx'),'c-rt'),T(5,f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));t=cU(l,g);r:list[dict]=[];assert aJ(t,l,a,sender=lambda*_a:C0)==BC and aJ(t,l,a,posts=r)==CS;bE(r,'retry_intx');cg=dO(h,BS,bO(CF,O(i)));assert cZ(S,cg)[DD][DV]==DM;c0=dO(h,BS,bO(CF));assert cZ(S,c0)is None;cM(b,CW);aV(b,G3,str(a/'empty-xdg'));p=a/'.config'/'cirwel'/GM;p.parent.mkdir(parents=True,exist_ok=True);bN(p,'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n');assert HP(a)=='cfg-fallback-tok'
def test_c56(tmp_path,monkeypatch):
 tp=tmp_path;eq(tp,monkeypatch);nd,ti,t6,t7=aX(60,45,30);t8=aI(nd,15);t9=aI(nd,5);ub='bbbbbbbb-5353-4353-8353-535353535353';cb='agent-b5353';gs=_s('a0');gwb,gwt=I(tp,monkeypatch,gs,ti);B(gwt,1,'gw');ag=bI(gs,gwb,AQ,{AT:CF,D6:'tok-foreign',BU:{}});cY(ag)
 for hn in(E7,S):
  hg=dO(gs,BS,{AT:CF,D6:'tok-foreign',BU:{}});assert cZ(hn,hg)[DD][DV]==DM
 fs=_s('a1');fgb,fgt=I(tp,monkeypatch,fs,None,uuid=ub,csid=cb,extra={CD:t8,B9:A1});B(fgt,1,'t1',*aR(2,O(),'g1',{W:True,Z:AA,FU:FV},t6),*N(4,'pre_fgov','c-old',t7));fp=cU(fs,fgb);f0=aM(fp,fs,'agy',tp,AE,agent_uuid=ub,client_session_id=cb);B(fgt,6,'t2',*N(7,'post_fgov','c-new',t9));assert aJ(fp,fs,tp,posts=f0,agent_uuid=ub,client_session_id=cb)==CS;bE(f0,'post_fgov');rs=_s('a2');rt=Q(tp,rs,'a0.jsonl');rc=F('rw-1','t-rw','rw1',rs,ti);r3=F('rw-2','t-rw','rw2',rs,t7);rp=bB('p'*320);K(rt,rs,'t-rw',rp,rc,r3);r5=aY(rs,rt);aa:list[dict]=[]
 def _one_then_fail(_u,_t,b):
  if not aa:
   aa.append(b);return 'ok'
  return C0
 assert X(r5,rs,tp,sender=_one_then_fail)==IV;r4=bV(tp,rs);assert r4.get(EO);rr=[*dM(rs,'t-rw'),bM(rs,'t-rw',C(),z(H(ub,cb)),t6),rc,r3];bU(rt,'\n'.join((z(x)for x in rr))+'\n');assert X(r5,rs,tp,posts=aa)==AE;bE(aa,'rw1');ls='leg_53';Y(tp,ls,ti,extra={CR:'leg.53'});bP(tp,ls).write_text(bP(tp,ls).read_text(encoding=A5),encoding=A5);sp=HL([sys.executable,str(AN/FC/DF),'set',B1,A9,str(tp),A7,'leg+53',FX,GB],input=z({AW:ub,G:cb,CR:'leg+53',A8:2,D6:''}),text=True,capture_output=True);assert sp.returncode==4 and 'NameError' not in sp.stderr;ae,ad=M(tp,monkeypatch,'leg+53');B(ad,1,'hi',*aD(2,C(),'lm1',H(ub,cb),t6));aW(P('leg+53',ae),tp,ls,B2);assert aH(tp,ls)[AW]==AA;gt=_s('a3');ac,ab=M(tp,monkeypatch,gt);B(ab,1,'m');ab.chmod(436);mp=eN(gt);dU(mp,{'ts':HJ.time()-3600.0});assert she._has_fresh_agy_turn_mint_marker(gt)is False and(not mp.exists());dU(mp,{'ts':HJ.time()});aW(P(gt,ac),tp,gt,BT);assert not mp.exists();lc=bL(tp,'r53-lock-slot',S);lf=lc.parent/ f'.{lc.stem}.lck';lc.parent.mkdir(parents=True,exist_ok=True);bU(lf,'');o4=HJ.time()-40.0*86400.0;os.utime(lf,(o4,o4))
 with to._state_lock(lc):
  to._prune_stale_cursor_files(lc.parent);assert lf.exists()
 p2=_s('a4');prb,prt=I(tp,monkeypatch,p2);B(prt,1,'run it',*N(2,'pr_rot','pr-c1',t6));pp=cU(p2,prb);p1=aM(pp,p2,'agy',tp);pr=prt.with_suffix('.rot');D(pr,{A4:1,AX:C8,D2:'run it',EV:t6,BB:EY},*N(2,'pr_rot','pr-c1',t6));HG(pr,384);pr.replace(prt);assert aJ(pp,p2,tp,posts=p1)==AE and len(p1)==1;pt=aL(tp,'a1.jsonl');K(pt,'pgov-53','t-pg',eO({AX:G5,E5:'call-pg1',GD:A0,DT:CF,BU:O(IG)}));_,ps=bD(pt,'pgov-53',tp);assert IG not in z(ps)and ps['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==to._csid_sha(IG);aN(p2,'c1');assert _d(p2).exists()and bL(tp,p2,'agy').exists();HL([sys.executable,str(AN/FC/DF),E8,B1,A9,str(tp),A7,p2],check=True);assert not _d(p2).exists()and(not bL(tp,p2,'agy').exists());bs=_s('a5');bt=Q(tp,bs,'a2.jsonl');K(bt,bs,'t-bd',F('bd-1','t-bd','bdef',bs,t6));bp=aY(bs,bt);assert X(bp,bs,tp,deadline=HH()+0.05)==DI;wt=(to._analysis_dir(tp)/CI).read_text(encoding=A5);assert '"kind": "budget_deferred"' in wt and '"suppress_reason": "helper_budget_deferred_for_retry"' in wt
def test_c57(tmp_path,monkeypatch):
 a=tmp_path;g=monkeypatch;eq(a,g);q,r,h,u=aX(60,45,30);l=aI(q,15);t3=aI(q,5);ub='bbbbbbbb-5454-4454-8454-545454545454';cb='agent-b5454';c=_s('a0');o=Q(a,c,'a0.jsonl',None,uuid=ub,csid=cb,extra={CD:l,B9:A1});K(o,c,'t-c1',F('c1-pre','t-c1','before_fgov',c,h),eH(c,'t-c1',O(),z({W:True,Z:AA,FU:FV}),u));dZ(o,c,a,agent_uuid=ub,client_session_id=cb);s=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{ub}", "client_session_id": "{cb}"}}';assert aK(s)is None and HF(s)is None;v=f'Failed to reach server.\n{{"agent_uuid": "{ub}", "client_session_id": "{cb}"}}';assert aK(v)is None and HF(v)is None;d='other-slot-54';Y(a,d);aN(d,'o1');k=bL(a,d,S);k.parent.mkdir(parents=True,exist_ok=True);bU(k,'{}');i=a/'ws54';bY(i).mkdir(parents=True,exist_ok=True);dU(bY(i)/'session-one_slot.json',aS(d));HL([sys.executable,str(AN/FC/DF),E8,B1,A9,str(i),A7,'one_slot'],check=True);assert _d(d).exists()and k.exists();j=_s('a1');f,e=I(a,g,j,r);R(g,she,B0,2048);aN(j,'sy-ro',turn_fp='tfp-orig',last_step=3);B(e,1,'go',cV(2,'x'*4096),T(3,'ok'),*aR(4,{},'sy-ro',aC(),h));p=bG(P(j,f));assert p.refusal_steps and p.refusal_steps[0][H6]==AC;R(g,she,B0,2*1024*1024)
 for ac in('pytest -o addopts=--collect-only tests/','pytest -o=addopts=--collect-only tests/',"pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
  w=J(ac,a,AF,'1 error in 0.1s\n','2','cdx:r54:ao');assert w[CA]==B8
 bb={B4:'c1',AS:'c2',BX:L(IZ,{'ServerName':A0,'ToolName':BP,'Arguments':'not JSON'})};cY(bb);b=_s('a2');m=Q(a,b,'a1.jsonl',r);y=F('ho-mid','t-ho','while_tainted',b,u);K(m,b,'t-ho',bM(b,'t-ho',C(AA,BG),z(H(ub,cb)),h),y,eH(b,'t-ho',{},z({W:True,Z:AA,FU:FV}),l),F('ho-aft','t-ho','after_untaint',b,t3));hp=dE(m,b,a,'after_untaint');assert '"kind": "foreign_tainted"' in(to._analysis_dir(a)/CI).read_text(encoding=A5);t=aL(a,'a2.jsonl');K(t,'pid-54','t-pid',eO({AX:G5,E5:'call-bs54',GD:A0,DT:BP,BU:O(IB)}));_,n=bD(t,'pid-54',a);assert(IB not in z(n)and n['pending_codex_id_calls']['call-bs54']['requested_csid_sha']==to._csid_sha(IB))and(sb.flatten_kwargs(bF(''))=={}and sb.flatten_kwargs(bF(None))=={})and she._flatten_onboard_tool_args(bF(''))=={};x=dO(b,AV,bF(''));assert cZ(E7,x)[DD]['updatedInput'][G]==AC
def test_c58(tmp_path,monkeypatch):
 a=tmp_path;i=monkeypatch;from _session_lookup import load_usable_session_for_hook;eq(a,i);y,t,o,u=aX(60,40,20);t3=aI(y,5);b='bbbbbbbb-5555-4555-8555-555555555555';d='agent-b5555';eA(a,'cf-a',t);l=z({AS:'cf-a',B4:'cf-b',AT:AV,BF:{}});assert load_usable_session_for_hook(a,l)=={}and gci._decide(S,HI(l),l)is None;c=_s('a0');r=Q(a,c,'a0.jsonl');K(r,c,'t-kw55',dA(c,'t-kw55',{G:d,E4:''},z(aP(b,d)),o),F('kw55-c','t-kw55','after_kw_bs',c,u));assert bA(r,c,a,sender=lambda*_a:'ok')==AE;n=_s('a1');e,j=I(a,i,n,t);B(j,1,'gw');gb=bI(n,e,AQ,{AT:BN,Z:b,BU:{}});cY(gb);ge=bI(n,e,AQ,{AT:A3,G:AC,BU:O('')});cY(ge);m=_s('a2');uw=aZ(a/'unb55_ws');x,ab=M(a,i,m);B(ab,1,'who',*bT(2,AQ,{AT:BN,Z:b,BU:{}},'ug1',dX(b,d),o));aW(P(m,x),uw,m,B2);assert _e1(GS,{AT:BN,Z:b,BU:{}},server_hint=A0)is True;k=_s('a3');g,f=I(a,i,k);s=cU(k,g);B(f,1,'t1',*cB(2,{DT:'Peer'},'rn1','',status=E6));assert aJ(s,k,a,sender=lambda*_a:'ok')==AE;B(f,4,'t2',*N(5,'next_turn_ok','c-t2',u));sp=aM(s,k,'agy',a);bE(sp,'next_turn_ok');aN(GN,'rd1');p=bL(a,GN,'agy');p.parent.mkdir(parents=True,exist_ok=True);bU(p,'{}');q=bL(a,ER,'agy');bU(q,'{}');HL([sys.executable,str(AN/FC/DF),E8,B1,A9,str(a),A7,ER],check=True);assert not q.exists()and p.exists()and _d(GN).exists();h=_s('a4');w=Q(a,h,'a1.jsonl');K(w,h,'t-nb55',dA(h,'t-nb55',O(d),z({W:True,'archived':True,Z:b,G:d}),o),F('nb55-c','t-nb55','after_arch_bs',h,t3));v:list[dict]=[];assert bA(w,h,a,posts=v)==CS and dN(v)==_t('after_arch_bs')
def test_c59(tmp_path,monkeypatch):
 tp=tmp_path;cF(tp,monkeypatch);_,ti,t39,t40,t41=aX(60,40,20,5);gs=U('e5600001');gb,gt=M(tp,monkeypatch,gs);B(gt,0,'hi',*aD(1,{FL:True},'c-gw',H(),t39));HG(gt,436);gp=bJ(gs,gb,tp);aW(gp,tp,gs,BT);aW(gp,tp,gs,BT);aa:list[dict]=[]
 class _BackstopProbeHandler(http.server.BaseHTTPRequestHandler):
  def do_POST(self)->None:
   ln=int(self.headers.get(G4,'0'));raw=self.rfile.read(ln).decode(A5)
   if '"onboard"' in raw or '"start_session"' in raw:
    aa.append(json.loads(raw))
   resp=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header(G4,str(len(resp)));self.end_headers();self.wfile.write(resp)
  def log_message(self,*_a)->None:
   return
 srv=http.server.HTTPServer(('127.0.0.1',0),_BackstopProbeHandler);th=threading.Thread(target=srv.serve_forever,daemon=True);th.start()
 try:
  he={'PATH':os.environ.get('PATH',H1),'HOME':str(tp),'PWD':str(tp),H4:str(tp/'agy-app'),'UNITARES_SERVER_URL':f'http://127.0.0.1:{srv.server_address[1]}','UNITARES_AUTO_ONBOARD':'on',EM:'off','UNITARES_CHECKIN_LOG':str(tp/'checkins.log')};g17=z(gp)
  for _ in range(2):
   ac=V('post-stop',AL,'agy',env=he,cwd=tp,inp=g17,check=False);assert ac.returncode==0,ac.stderr
  assert aa==[];o26=U('e5600009');ob,o27=M(tp,monkeypatch,o26);B(o27,0,'hi');op=V('post-stop',AL,'agy',env=he,cwd=tp,inp=z(bJ(o26,ob,tp)),check=False);assert op.returncode==0,op.stderr;assert len(aa)==1 and aa[0].get(DT)=='onboard'
 finally:
  srv.shutdown();srv.server_close()
 c3=U('e5600002');Y(tp,c3,ti);d14={AS:c3,'cwd':str(tp),AT:CQ,BF:{CN:'s',G:AD}};dd=cZ(S,d14);assert dd is not None and dd[DD][DV]==DM;od=bY(tp)/'test-outcomes';od.mkdir(mode=448,parents=True,exist_ok=True);HG(od,448);s38=od/ f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";bU(s38,'partial');ut=od/'tmp99aa11bb.tmp';bU(ut,'foreign-app');uc=od/'cursor-settings.json';bU(uc,'{}');u42=od/'.cursor-custom.tmp';bU(u42,'keep');ot=time.time()-(to.CURSOR_RETENTION_S+7200)
 for po in(s38,ut,uc,u42):
  os.utime(po,(ot,ot))
 to._prune_stale_cursor_files(od,now=time.time());assert not s38.exists()and(ut.exists()and uc.exists()and u42.exists());rs=U('e5600003');rt=Q(tp,rs,'a0.jsonl',ti);K(rt,rs,'t-ri',F('c-ri-ok','t-ri','ri_ok',rs,ti),cwd=tp,ts=ti);dE(rt,rs,tp,'ri_ok');D(rt,fy(t39,'call-ri-bind',BP,O(AD)),e6(t40,'call-ri-bind',{D5:True,Z:A,G:AD}),F('c-ri-after','t-ri','ri_foreign',rs,t41));rp=bC(rt,rs,tp,AE);assert rp==[]and bV(tp,rs)[BE]is True;lw=tp/'leg_ws'
 for bd in(bY(tp),bY(lw)):
  bd.mkdir(parents=True,exist_ok=True);lf=bd/'session-session_1.json';cO(lf,cS(FP,AA,AC))
 assert sl.load_session_for_hook(lw,H2).get(AW)==AA and HY(lw,H2).get(AW)==AA and I1(H2)==''
 for c8 in(HC,'session+1'):
  ri=z({AS:c8});assert sl.load_session_for_hook(lw,ri)=={}and HY(lw,ri)=={}and I1(ri)==FP
 cw=tp/'clr_ws';bY(cw).mkdir(parents=True,exist_ok=True);pc=bP(cw,GO);cO(pc,cS(GO,AA,AC,host_session_id=GO));di=_d(ER);aN(ER,'c-dot-clr');assert di.exists()and sc.list_session_slots(cw)[0][CR]==GN;c7=HL([sys.executable,str(AN/FC/DF),E8,B1,A9,str(cw),A7,ER],env=dG(tp),text=True,capture_output=True,timeout=10,check=False);assert c7.returncode==1 and GO in c7.stderr and pc.exists()and not di.exists();ns={FL:True,DP:'',E4:z({C4:AA,DP:E3})};assert HR(A3,ns,server_hint=A0)is None;nd={FL:True,DP:E3,E4:z({C4:AA,DP:F7})};md=HR(A3,nd,server_hint=A0);assert md is not None and md[CO]==A3;ah=f'Created At: {t39}\nCompleted At: {t39}\n\n'+z([bQ(dL())]);pa=aK(ah);assert pa is not None and pa[AW]==AA and pa[G]==AC and sb.canonical_inner_tool_name(AM)==CF and sb.canonical_inner_tool_name('mcp_unitares_governance_store_finding')=='store_finding'
 with pytest.raises(sb.InvalidCallArgumentsError):
  sb.canonical_inner_tool_name('mcp_other-server_sync_state')
 la=tp/'agy_leg_home';dF(monkeypatch,la);Y(la,C7,ti)
 for ra in(DQ,D7,C7):
  ai={B4:ra,BX:L(AM,{})};a0=z(ai);assert HY(la,a0)=={}and I1(a0)==C7 and CL not in aA(ai,a0);lb,lt=M(la,monkeypatch,ra);B(lt,0,'go',*N(1,'leg_ambig','c-la',t39));lp:list[dict]=[];assert aJ(bJ(ra,lb,la),C7,la,posts=lp)==C3 and lp==[]
 dF(monkeypatch,tp);kc={AS:c3,'cwd':str(tp),AT:AV,BF:{G:AC,E4:z(O(AD))}};dk=cZ(S,kc);assert dk is not None and dk[DD][DV]==DM;ag=bI(c3,tp,AQ,bO(CF,{G:AC,E4:z(O(AD))}));eA(tp,c3,ti);cY(ag);assert I0({DT:AQ,'args':{AT:CF,G:AC,BU:bF(O(AD),dump=True)}})==(True,'',False);rc=bL(tp,rs,S).read_text(encoding=A5);assert AC not in rc and AD not in rc;c13=J('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',tp,output='captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n',exit_code='1');aT(c13,B8,kind=FA,reason='clean_pytest_summary_with_contradictory_failure_text');m20=U('e5700009');mm=eN(m20);mm.parent.mkdir(parents=True,exist_ok=True);dU(mm,{'ts':time.time()});mp=bJ(m20,tp/'agy-app'/'brain'/m20,tp);aW(mp,tp,m20,BT);assert not mm.exists();aW(mp,tp,m20,B2);dF(monkeypatch,la);d15={B4:C7,AS:C7,BX:L(AM,{})};ds=z(d15);assert HY(la,ds)=={}and CL not in aA(d15,ds);lo=dP(la,C7,name='leg-col',mtype=DE,harness=DE,host_session_id=DQ,post_json=lambda*_x:{BW:cG()});assert lo[BB]==ED and dI(bY(la)/'session-session_123.json')[AW]==AA;dF(monkeypatch,tp);c12=z({AS:'cf-a',B4:'cf-b'});assert sfs.slot_from_payload(c12)=='cf-a' and sfs.host_session_id_from_payload(c12)=='' and sfs.raw_vendor_session_id_from_payload(c12)==''
 with pytest.raises(she.StopHookPayloadError):
  she.normalize_stop_hook(c12,host=S)
 eA(tp,'cf-a',ti);co=dP(tp,'cf-a',name='cf-col',mtype=S,harness=S,host_session_id=sfs.host_session_id_from_payload(c12),raw_host_session_id=sfs.raw_vendor_session_id_from_payload(c12),post_json=lambda*_x:{BW:cG()});assert co[BB]==ED;es=U('e5800001');eb,et=I(tp,monkeypatch,es,ti,extra=aS(es))
 for bi in('',None):
  ec=bI(es,eb,AQ,bO(CF,O(bi)),'c-emp');assert CL not in aA(ec)and I0({DT:AQ,'args':{AT:CF,G:AC,BU:O(bi)}})==(True,'',False)and HT(GS,{AT:CF,G:AC,BU:O(bi)},server_hint=A0)==(True,'',False)
 B(et,0,'hi',*bT(1,AQ,{AT:CF,G:AC,BU:O('')},'c-emp',{FQ:True,'error_code':'IDENTITY_REQUIRED'},t39));eF(es,eb,tp,B2);assert aH(tp,es).get(BI)is not True;r36=U('e5800002');r37=Q(tp,r36,'a1.jsonl',ti);p5='x'*5200;K(r37,r36,'t1',bM(r36,'t1',C(),H(),t39),bB(p5,key='message',ts=t39),F('c-rw5-ok','t1','rw5_ok',r36,t39),cwd=tp,ts=ti);dE(r37,r36,tp,'rw5_ok');r35:list[dict]=[];r37.write_text('\n'.join((z(r)for r in(*dM(r36,'t1',tp,ts=ti),bM(r36,'t1',C(),cG(),t39),bB(p5,key='message',ts=t39),F('c-rw5-ok','t1','rw5_ok',r36,t39),F('c-rw5','t1','rw5',r36,t40))))+'\n',encoding=A5);HG(r37,384);assert bA(r37,r36,tp,posts=r35)==AE and(r35==[]and bV(tp,r36)[BE]is True);m21=eN(DQ);m22=eN(D7);assert m21!=m22;dU(m21,{'ts':time.time()});pb,pt=M(tp,monkeypatch,D7);B(pt,0,'no onboard');aW(bJ(D7,pb,tp),tp,C7,B2);assert m21.exists();m21.unlink(missing_ok=True);Y(tp,GN,ti,extra=aS(GO));dU(pc,cS(ER,AA,AC,host_session_id=ER));cf=HL([sys.executable,str(AN/FC/DF),E8,B1,A9,str(cw),A7,ER],env=dG(tp),text=True,capture_output=True,timeout=10,check=False);assert cf.returncode==1 and(bY(tp)/'session-review_demo.json').exists();mw=aZ(tp/'mrg_ws');m24=dG(tp);cN('set',B1,A9,str(mw),A7,HC,EW,z({AW:AA,G:AC,CU:HC,A8:2}),env=m24);m23=cL('set',B1,FX,A9,str(mw),A7,'session+1',EW,z({AW:A,G:AD}),env=m24);assert m23.returncode==4;m25=cL('set',B1,FX,GB,A9,str(mw),A7,FP,EW,z({GG:1700000111}),env=m24);assert m25.returncode==0;me=cL('set',B1,FX,GB,A9,str(mw),A7,FP,EW,z({AW:AA,G:AC,GG:1700000222}),env=m24);assert me.returncode==0;mi=cL('set',B1,FX,GB,A9,str(mw),A7,FP,EW,z({AW:A,G:AD}),env=m24);assert mi.returncode==4;sd=dI(bY(tp)/'session-session_1.json');assert sd[CU]==HC and sd[GG]==1700000222;c2=aL(tp,'a2.jsonl');K(c2,FP,'tc1',F('cc1','tc1','cdx_col',FP,t39),cwd=tp,ts=ti);cc=bC(c2,FP,tp,C3);assert cc==[];mh=tp/'mig_home';dF(monkeypatch,mh);mc=bY(mh)/'session-mig_123.json';HE(mc,lambda _:{AW:AA,G:AC,CR:'mig_123',B9:A1,A8:2},home_path=mc);assert api.write_pending_notice('mig_123',conversation_id='mig.123')is True;p30=api.handle_pre_invocation(z({B4:'mig.123'}));assert 'injectSteps' in p30 and dI(mc).get(CU)=='mig.123';ms={B4:'mig.123',BX:L(AM,{})};assert AC in z(aA(ms))and CL not in aA({B4:'mig+123',BX:L(AM,{})});dF(monkeypatch,tp);fi=z({DG:'thread-only-59'});fs=sfs.slot_from_payload(fi);fr=dP(tp,fs,name='fb-ok',mtype=S,harness=S,host_session_id=sfs.host_session_id_from_payload(fi),raw_host_session_id=sfs.raw_vendor_session_id_from_payload(fi),post_json=lambda*_x:{BW:{W:True,AW:AA,CC:'fb-ok',G:AC,BV:True}});assert fr[BB]=='ok' and fr[AW]==AA;cs=U('e5900001');ct=Q(tp,cs,'a3.jsonl',ti);K(ct,cs,'tcap',*(eV(f'cm-{i}','tcap',f'pytest tests/test_cap_{i}.py -q',cs,t39)for i in range(20)),cwd=tp,ts=ti);cp=_e8(eB(cs,ct),cs,state={},host=S,home=tp,agent_uuid=AA,client_session_id=AC);assert cp is not None and len(cp['emittable'])==20 and(len(cp['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1);fm=U('e5900002');r31=she._inspect_current_turn_agy_onboards_internal;R(monkeypatch,she,'_inspect_current_turn_agy_onboards_internal',lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m1=dB(fm,tp,C(),'m-fb-1');m2=dB(fm,tp,C(),'m-fb-2');assert aA(m1)[A6]==B7 and aA(m2)[A6]==DM
 finally:
  R(monkeypatch,she,'_inspect_current_turn_agy_onboards_internal',r31)
 e16=to._recompute_prefix_shas_for_rewinds(eB(cs,ct),slot=cs,host=S,home=tp,offsets={cp['next_state'][CH]},deadline=HH()-1.0);assert len(e16.get(cp['next_state'][CH],''))==32 and bA(ct,cs,tp,deadline=HH()+0.05)==DI;us={**cp['next_state'],EO:''};ct.write_text('\n'.join((z(r)for r in(*dM(cs,'tcap',tp,ts=ti),F('cm-rw','tcap','cap_rw',cs,t39))))+'\n',encoding=A5);HG(ct,384);ui,_=bX(str(ct),cs,{**us,CH:ct.stat().st_size},home=tp,bound=True);bS(ui,'cap_rw');ak=eR(tp);ul=ak/'test-ledger-notes.json';bU(ul,'{}');os.utime(ul,(ot,ot));to._prune_stale_resolution_ledgers(ak,now=time.time());assert ul.exists();k18=U('e6000001');kb,k19=I(tp,monkeypatch,k18,ti,extra=aS(k18))
 for bk in('',None):
  kp=bI(k18,kb,AZ,bF(O(bk),dump=True),'c-kwb');assert CL not in aA(kp)and HW(k18)==[];ck={AS:k18,'cwd':str(tp),BZ:f'tu-{bk}',AT:FK,BF:bF(O(bk),dump=True)};assert cZ(S,ck)is None;pp=HL([str(AN/'hooks'/B5),AL,S],env=dG(tp,PWD=str(tp)),cwd=str(tp),input=z(ck),text=True,capture_output=True,timeout=10,check=False);assert pp.returncode==0;pi={**ck,BY:aC()};assert I3(tp,z(pi),host=S)==B8 and I0({DT:AZ,'args':bF(O(bk),dump=True)})==(True,'',False)and HT(D8,bF(O(bk),dump=True),server_hint=A0)==(True,'',False)
 B(k19,0,'go',*bT(1,AZ,bF(O(''),dump=True),'c-kwb',aC(),t39));eF(k18,kb,tp,B2);assert aH(tp,k18).get(BI)is not True;c10=U('e6000002');cb,c11=M(tp,monkeypatch,c10);cr=dS({W:True,Z:A,E0:True,G:None},H());B(c11,0,'mint',*aD(1,C(),'m-con-1',cr,t39));ci=bG(bJ(c10,cb,tp));assert ci.has_contradictory_onboard is True and ci.corrupt_or_gapped is True and(ci.failed_attempts==[]);eF(c10,cb,tp,BT);eP(c10,cb,C(),'m-con-2');ch=tp/'comp_notice_home';dF(monkeypatch,ch);c9=bY(ch)/'session-comp_1.json';HE(c9,lambda _:{AW:AA,G:AC,CR:'comp_1',B9:A1,A8:2},home_path=c9);assert api.write_pending_notice('comp_1',conversation_id='comp.1')is True and api.write_pending_notice('comp_1',conversation_id='comp+1')is True and sl._has_matching_agy_pending_notice('comp.1','comp_1',AA)is False and api.handle_pre_invocation(z({B4:'comp.1'}))=={};dF(monkeypatch,tp);assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]' in ey(tp/'checkins.log')
 for b1,bm in((CP,bF(O(None))),(AR,{FL:True,E4:O(None)})):
  dm=gci._decide(S,{AS:k18,'cwd':str(tp),AT:b1,BF:bm},z({AS:k18}));assert e9(dm)
 e8(k18,kb,B6,bF(O(None),dump=True));eP(k18,kb,{FL:True,E4:z(O(None))});se={AS:k18,CC:'sub-agent-1','cwd':str(tp),AT:CQ,BF:{CN:'ok',G:AD}};assert cZ(S,se)is None;og={AS:k18,'cwd':str(tp),BZ:'tu-oth-srv',AT:BS,BF:bO('mcp__other-server__sync_state')};HL([str(AN/'hooks'/B5),AL,E7],env=dG(tp,PWD=str(tp)),cwd=str(tp),input=z(og),text=True,capture_output=True,timeout=10,check=True);assert I3(tp,z({**og,BY:aC()}),host=E7)==B8;c6=U('e6100001');ad,ab=I(tp,monkeypatch,c6,ti,extra=aS(c6));B(ab,0,'handoff',*N(1,'pre_con_ok','c-ch0',t39));_c(ad,c6,tp,'pre_con_ok');D(ab,*aD(3,C(AA,BG),'h-con',cr,t40),*N(5,'after_con_handoff','c-ch',t41));c5:list[dict]=[];assert dD(ad,c6,tp,posts=c5)==AE and c5==[]and(eX(tp,c6)[BE]is True);c4=Q(tp,c6,'a4.jsonl',ti,extra=aS(c6));K(c4,c6,'tch',bM(c6,'tch',C(AA,BG),cr,t39),F('c-cdx-ch','tch','cdx_after_con',c6,t40),cwd=tp,ts=ti);assert bA(c4,c6,tp,posts=c5)==AE and c5==[]and(bV(tp,c6)[BE]is True);r32=U('e6100002');rb,r33=I(tp,monkeypatch,r32,ti,extra=aS(r32));br=[cK(0,'two'),cH(1,L(BM,cT(E('rot_one')),'rc-1'),L(BM,cT(E('rot_two')),'rc-2')),bZ(2,t39)];D(r33,*br,T(3,'',status=E6));pr=_c(rb,r32,tp,'rot_one');r34=r33.with_name('transcript.rot.jsonl');D(r34,*br,T(3,'',status=E6));os.replace(r34,r33);assert dD(rb,r32,tp)==AE;bN(r33,'\n'.join((z(r)for r in(*br,bZ(3,t40))))+'\n');p28=_c(rb,r32,tp,'rot_two');ph=aZ(tp/'pop_home');dF(monkeypatch,ph);pu=aZ(bY(ph))
 for ip in range(1100):
  bU(pu/ f'session-pad-{ip:04d}.json','{}')
 p29=pu/'session-pop_1.json';HE(p29,lambda _:{AW:AA,G:AC,CR:'pop_1',B9:A1,A8:2},home_path=p29);assert api.write_pending_notice('pop_1',conversation_id='pop.1')is True and sl._has_matching_agy_pending_notice('pop.1','pop_1',AA)is True;dF(monkeypatch,tp)
def test_c60(tmp_path,monkeypatch):
 tp=tmp_path;mp=monkeypatch;eq(tp,mp);_,ti,t23,t24,t25=aX(60,45,25,10);n11=U('e6200001');na=tp/'agy-app'/'brain'/n11;fg(n11,na,C(),'nt-m1');eP(n11,na,C(),'nt-m2');n12=dT(n11,na,{G:AD,CV:'ok'},'nt-s1');dH(n12);aW(bJ(n11,na,tp),tp,n11,BT);s21=U('e6200002');eA(tp,s21,ti);sp={AS:s21,BZ:'tu-s21-sub',AT:AR,BF:{FL:True,DP:E3,C4:AA},BY:cP(cG())};V(B5,AL,S,env=dG(tp,PWD=str(tp)),cwd=tp,inp=z(sp),check=True);pr=V(CT,AL,S,env=dG(tp,PWD=str(tp),UNITARES_HOOK_DEBUG='1'),cwd=tp,inp=z(sp),check=True);assert(pr.stdout=='' and 'subagent_onboard_not_cached' in ey(bY(tp)/'hook-skips.log'))and aH(tp,s21)[AW]==AA and dJ(S,s21,tp,CQ,{CN:'s',G:AD})is None and dJ(S,s21,tp,AV,{CV:'s',G:AD})is None and dJ(S,s21,tp,BS,bO('store_finding',{CN:'s',G:AD}))is None and dJ(S,s21,tp,CP,O(AD))is None;eL(S,s21,tp,AV,{G:AD,Z:AA});eL(S,s21,tp,AV,{G:AD,D6:'tok-bad'});eL(S,s21,tp,AR,O(AD));eL(S,s21,tp,CQ,{CN:'s',G:'agent-unminted'});assert HM(z({AS:s21}),AD)==A;cN(E8,B1,A9,str(tp),A7,s21,env=dG(tp));assert HM(z({AS:s21}),AD)is None;cN('set',B1,A9,str(tp),A7,s21,EW,z(cS(s21,extra=aS(s21))),env=dG(tp));eL(S,s21,tp,CQ,{CN:'s',G:AD});u28=dS(H(AA,AC),O(AD));assert she._parse_onboard_json_lines_detailed(z(u28))==(None,True)and HF(z(u28))is None;us=U('e6200003');ut=Q(tp,us,'a0.jsonl',ti);K(ut,us,'t-uc',bM(us,'t-uc',C(AA,BG),u28,t23),F('c-uc','t-uc','uc_blocked',us,t24),cwd=tp,ts=ti);dZ(ut,us,tp);assert bV(tp,us)[BE]is True;c4=U('e6200004');ct=Q(tp,c4,'a1.jsonl',ti);K(ct,c4,'t-ct',ev(t23,{AX:'custom_tool_call',E5:'ct-1',DT:A2,'input':z(O(AD))}),bB('p'*(to.READ_BOUND_BYTES+4096),key='message',ts=t23),ev(t24,{AX:'custom_tool_call_output',E5:'ct-1','output':z({D5:True,Z:A,G:AD})}),F('c-ct','t-ct','ct_foreign',c4,t25),cwd=tp,ts=ti);dZ(ct,c4,tp);c3=bV(tp,c4);assert c3[BE]is True and c3['pending_codex_id_calls']=={};ds=U('e6200005');dl_tr=Q(tp,ds,'a2.jsonl',ti);K(dl_tr,ds,'t-d1',F('c-d1','t-d1','def_t1',ds,t23),cwd=tp,ts=ti);o13=to._recompute_prefix_shas_for_rewinds;R(mp,to,DK,lambda _p,*,offsets,**_k:{o:f'partial:0::{dl_tr.stat().st_size}' for o in offsets if o>0})
 try:
  assert bA(dl_tr,ds,tp,sender=lambda*_a:False)==BC
 finally:
  R(mp,to,DK,o13)
 assert bV(tp,ds)[EO].startswith('partial:0::');D(dl_tr,aB('t-d2',ts=t24),F('c-d2','t-d2','def_t2',ds,t25));dp=dE(dl_tr,ds,tp,'def_t1','def_t2');assert len(bV(tp,ds)[EO])==32;memo_reads=0;ai=to._read_range
 def _counting_rr(fd,start,end):
  nonlocal memo_reads;memo_reads+=1;return ai(fd,start,end)
 R(mp,to,'_read_range',_counting_rr)
 try:
  aQ(mp,'off');assert bA(dl_tr,ds,tp)==CM;f6=memo_reads;memo_reads=0;assert bA(dl_tr,ds,tp)==CM and(memo_reads<=3 and f6<=4)
 finally:
  R(mp,to,'_read_range',ai);cM(mp,EM)
 assert to._PREFIX_SHA_MEMO=={};bp=tp/'big65m.bin';c1=b'a'*(1024*1024)
 with bp.open('wb')as bfh:
  for i8 in range(65):
   bfh.write(b'M'*(1024*1024)if i8==32 else c1)
 HG(bp,384)
 try:
  sm=to._file_prefix_tail_sha256(str(bp),bp.stat().st_size)
  with bp.open('r+b')as bo:
   bo.seek(32*1024*1024+123);bo.write(b'Z')
  s17=to._file_prefix_tail_sha256(str(bp),bp.stat().st_size);assert len(sm)==32 and len(s17)==32 and(sm!=s17)
 finally:
  bp.unlink(missing_ok=True)
 ns=U('e6200006');n9,nt=I(tp,mp,ns,extra=aS(ns));n10=AP;B(nt,0,'run same',aG(1,E(HD)),T(2,n10));_c(n9,ns,tp,HD);B(nt,3,'run same',aG(4,E(HD)),T(5,n10));_c(n9,ns,tp,HD);nr=nt.with_name('transcript.nid.rot');bN(nr,ey(nt));os.replace(nr,nt);assert dD(n9,ns,tp)==AE;p14=U('e6200007');pb,pt=I(tp,mp,p14,extra=aS(p14));B(pt,0,'p',aG(1,E('pos_aa'),'cid-1'),T(2,n10));_,p15=aU(pb,p14);bN(pt,'\n'.join((z(r)for r in(cK(0,'p'),aG(1,E('pos_bb'),'cid-1'),T(2,n10))))+'\n');pi,_=aU(pb,p14,{FI:pt.stat().st_ino,FH:pt.stat().st_dev,CH:1,BQ:p15[BQ]});bS(pi,'pos_bb')
 for bs in({GY:True,BW:cG()},dL(A,AD),{**dL(A,AD),BO:True},dS({Z:A,BV:True},{G:AD,BV:True})):
  assert sl.extract_subagent_mint_proof(bs)is None
 u27=U('e6300001');ue=dG(tp,PWD=str(tp));be={AS:u27,BZ:'tu-u27-s',AT:AR,BF:C(reason=E3),BY:cP(cG())};V(B5,AL,S,env=ue,cwd=tp,inp=z(be),check=True);V(CT,AL,S,env=ue,cwd=tp,inp=z(be),check=True)
 for bx in(CP,A2):
  V(CT,AL,S,env=ue,cwd=tp,inp=z({AS:u27,AT:bx,BF:O(AD),BY:cP(aP(A,AD))}),check=True)
 assert not bP(tp,u27).exists();cs=U('e6300002');cN('set',B1,A9,str(tp),A7,cs,EW,z(cS(cs,host_session_id=cs,last_checkin_ts=1000000000)),env=ue);cN(GR,A9,str(tp),A7,cs,GP,'a.py',env=ue);bv={AS:cs,BZ:'tu-cs-s',AT:AR,BF:C(AA,E3),BY:cP(cG())};V(B5,AL,S,env=ue,cwd=tp,inp=z(bv),check=True);V(CT,AL,S,env=ue,cwd=tp,inp=z(bv),check=True);s19={AS:cs,BZ:'tu-sub-kw',AT:AV,BF:bF({G:AD,CV:'sub'},dump=True)};V(B5,AL,S,env=ue,cwd=tp,inp=z(s19),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**s19,BY:cP({W:True})}),check=True);assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1 and aH(tp,cs)[GG]==1000000000;cN('set',B1,A9,str(tp),A7,'s.1',EW,z(cS('s.1',host_session_id='s.1')),env=ue);assert cL('set',B1,A9,str(tp),A7,'s+1',EW,z(cS('s+1',A,AD,**aS('s+1'))),env=ue).returncode==4 and aH(tp,'s.1')[AW]==AA;ps=U('e6300003');p3_tr=Q(tp,ps,'a3.jsonl',ti);K(p3_tr,ps,'tp3',bM(ps,'tp3',C(),H(),t23),F('cp3','tp3','p3_t',ps,t24),cwd=tp,ts=ti);R(mp,to,DK,lambda _p,*,offsets,**_k:{o:f'partial:0::{p3_tr.stat().st_size}' for o in offsets if o>0})
 try:
  assert bA(p3_tr,ps,tp,sender=lambda*_a:False)==BC
 finally:
  R(mp,to,DK,o13)
 bN(p3_tr,'\n'.join((z(r)for r in(*dM(ps,'tp3',tp,ts=ti),bM(ps,'tp3',C(),cG(),t23),F('cp3','tp3','p3_t',ps,t24))))+'\n');dZ(p3_tr,ps,tp);assert bV(tp,ps)[BE]is True;d5=U('e6300004');dt=Q(tp,d5,'a4.jsonl',ti);K(dt,d5,'tdo',F('cdo','tdo','dis_to',d5,t23),cwd=tp,ts=ti);aQ(mp,'off');assert bA(dt,d5,tp,deadline=HH()-1.0)==CM and to._disabled_marker_path(bL(tp,d5,S)).is_file();cM(mp,EM);dZ(dt,d5,tp);s18=U('e6300005');a7,bz=M(tp,mp,s18);b1=f"Created At: {t23}\nCompleted At: {t23}\n\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{a7}/.system_generated/steps/2/output.txt.";B(bz,0,'sp',*aD(1,C(),'sp-m1',b1,t23));si=bG(bJ(s18,a7,tp));assert si.corrupt_or_gapped is True and si.failed_attempts==[];fg(s18,a7,C(),'sp-m1');eP(s18,a7,C(),'sp-m2');assert sl.extract_subagent_mint_proof({**cG(),BO:False})==(AD,A)
 for rs in({**cG(),F3:True},{**cG(),'rebound':False},{**cG(),BB:FQ},{**cG(),'unbound_reason':{'code':'x'}},{**cG(),'surface_context':{'resume_rejected_reason':'x'}},{**cG(),BO:True}):
  assert sl.extract_subagent_mint_proof(rs)is None
 for t26 in('pytest /tmp/test_scratch.py -q','pytest /private/tmp/sub/test_s.py::test_x','pytest /var/folders/ab/cd/T/test_s.py','pytest --rootdir=/tmp tests/test_a.py','pytest --confcutdir /private/tmp tests/test_a.py','pytest -c /tmp/pytest.ini tests/test_a.py','pytest -o testpaths=/tmp','PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py','pytest -- /tmp/test_scratch.py','pytest ../../tmp/test_scratch.py'):
  assert J(t26,tp,'/workspace/repo',slot='codex:r64:tmp')[CA]==B8
 for s22 in({D6:'tok-sub',CV:'s'},{Z:A,CV:'s'},{CC:'sub-label',CV:'s'},bF({D6:'tok-sub',CV:'s'},dump=True)):
  bq={AS:cs,CC:'sub-h',BZ:f'tu-r64-{hash(str(s22)) & 65535}',AT:AV,BF:s22};V(B5,AL,S,env=ue,cwd=tp,inp=z(bq),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**bq,BY:cP({W:True,Z:A})}),check=True)
 assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1 and aH(tp,cs)[GG]==1000000000;ms=U('e6400001');mt=Q(tp,ms,'a5.jsonl',ti);K(mt,ms,'tmm',dA(ms,'tmm',O(AC),aP(A,AD),t23),F('cmm','tmm','mm_cdx',ms,t24),cwd=AF,ts=ti);dZ(mt,ms,tp);assert bV(tp,ms)[BE]is True;a0=U('e6400002');ab,at=I(tp,mp,a0,ti,extra=aS(a0));B(at,0,'mm',*bT(1,DC,O(AC),'ab1',z(aP(A,AD)),t23),*N(3,'mm_agy','ab2',t24));assert dD(ab,a0,tp)==AE and dI(bL(tp,a0,'agy'))[BE]is True;ss=U('e6400003');s16=Q(tp,ss,'a6.jsonl',ti,extra=aS(ss));assert HO(ss,AD,A)is True;K(s16,ss,'tsh',eI(ss,'tsh',O(AD),{**dL(A,AD),C5:CJ},t23),dA(ss,'tsh',O(AD),aP(A,AD),t23),F('csh','tsh','sh_ok',ss,t24),cwd=AF,ts=ti);assert dN(bC(s16,ss,tp))==[aO('sh_ok')];lp=sl._subagent_lock_path(sl._subagent_proof_ledger_path(ss,home=tp));assert lp.is_file();li=lp.stat().st_ino;cN(E8,B1,A9,str(tp),A7,ss,env=ue);assert sl.load_subagent_proof_csid_shas(ss,home=tp)==set()and lp.is_file()and(lp.stat().st_ino==li);b2=U('e6400004');bt=Q(tp,b2,'a7.jsonl',ti);R(mp,to,G1,4096)
 try:
  K(bt,b2,'tb1',*(bB('p'*3500)for _ in range(5)),F('cb1','tb1','blk1',b2,t23),cwd=AF,ts=ti);assert dN(bC(bt,b2,tp))==[aO('blk1')];cb=bV(tp,b2);assert len(cb[IO])>=4;D(bt,aB('tb2',ts=t24),F('cb2','tb2','blk2',b2,t24));assert bA(bt,b2,tp,deadline=HH()-1.0)==DI;cd=bV(tp,b2);assert cd.get(C6)==1 and bA(bt,b2,tp,deadline=HH()-1.0)==DI and bV(tp,b2).get(C6)==2 and dN(bC(bt,b2,tp))==[aO('blk2')]and C6 not in bV(tp,b2);D(bt,aB('tb3',ts=t24),*(bB('q'*3500)for _ in range(18)),F('cb3','tb3','blk3',b2,t24));assert dN(bC(bt,b2,tp))==[aO('blk3')];D(bt,aB('tb4',ts=t24),F('cb4','tb4','blk4',b2,t24))
  for _ in range(18):
   assert bA(bt,b2,tp,deadline=HH()-1.0)==DI
  assert bV(tp,b2).get(C6)==18
  with bt.open('r+b')as wfh:
   wfh.seek(68000);wfh.write(b'Z')
  with bt.open('rb')as rfd:
   sr=os.fstat(rfd.fileno());cr=bV(tp,b2);assert to._verify_cursor_prefix(rfd.fileno(),sr,cr[CH],cr[EO],prev_blocks_raw=cr.get(IO),next_block_raw=cr.get(C6,0),prev_head_sha=str(cr.get('prefix_verify_head_sha')or ''),prev_dirty_raw=cr.get('prefix_verify_dirty_before',0),prev_mtime_ns=cr.get('prefix_verify_mtime_ns'),prev_ctime_ns=cr.get('prefix_verify_ctime_ns'),prev_fsize=cr.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:
  R(mp,to,G1,64*1024*1024)
 for tc in('./scripts/dev/test-cache.sh -- --collect-only','./scripts/dev/test-cache.sh --quick -- --collect-only tests/','./scripts/dev/test-cache.sh -- --rootdir=/tmp','./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini','./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py','./scripts/dev/test-cache.sh -- --client-secret secret_test.py','pytest -- --client-secret secret_test.py'):
  assert J(tc,tp,AF,AU,'2',slot='codex:r65:tc')[CA]==B8
 assert J('./scripts/dev/test-cache.sh -- -k a -m b',tp,AF,CZ,apply_ledger=False)['_scope_keys']!=J('./scripts/dev/test-cache.sh -- -k b -m a',tp,AF,CZ,apply_ledger=False)['_scope_keys']
 for bc in({W:True,Z:A,G:AD,CY:DA,BV:False,C5:{DO:False,FO:'weak'}},{W:True,Z:A,G:AD,BV:True,BO:True}):
  assert she._parse_onboard_json_lines_detailed(z(bc))==(None,True)and HF(z(bc))is None
 de={AS:cs,BZ:'tu-r65-dp',AT:AV,BF:{CV:'ok'}};V(B5,AL,S,env=ue,cwd=tp,inp=z(de),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**de,BY:{BW:cP({W:True,Z:A,G:AD})}}),check=True);assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1;lr='sample.123';cN('set',B1,A9,str(tp),A7,lr,EW,z(cS(lr)),env=ue);le={AS:lr,BZ:'tu-leg-rot',AT:A2,BF:O(AD)};V(B5,AL,S,env=ue,cwd=tp,inp=z(le),check=True);V(CT,AL,S,env=ue,cwd=tp,inp=z({**le,BY:cP(aP(AA,AD))}),check=True);assert aH(tp,'sample_123')[G]==AD and aH(tp,'sample_123')[CU]==lr;cN('set',B1,A9,str(tp),A7,'sample_1',EW,z(cS('sample_1')),env=ue);assert cL('set',B1,A9,str(tp),A7,'sample_1',EW,z(cS('sample_1',A,AD,**aS('sample.1'))),env=ue).returncode==4
 for np in(G,D6,Z,CC):
  cN(GR,A9,str(tp),A7,cs,GP,'n.py',env=ue);ne={AS:cs,BZ:f'tu-null-{np}',AT:AV,BF:{CV:'ok',np:None if np==CC else ''}};V(B5,AL,S,env=ue,cwd=tp,inp=z(ne),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**ne,BY:cP({W:True})}),check=True);assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==0
 im,i7=I(tp,mp,U('e6600001'),ti,extra=aS(U('e6600001')));B(i7,0,'im',*cB(1,{CE:True,G:AC},'im1',z(dL(AA,AD)),t23));eF(U('e6600001'),im,tp,BT);uc=U('cccccccc');cc='agent-cccccccc-333';s20=U('e6600002');st=Q(tp,s20,'a8.jsonl',ti,extra=aS(s20));assert HO(s20,AD,A)and HO(s20,cc,uc);K(st,s20,'tsc',dA(s20,'tsc',O(AD),aP(uc,cc),t23),F('csc','tsc','sc_bad',s20,t24),cwd=AF,ts=ti);dZ(st,s20,tp);assert bV(tp,s20)[BE]is True;es=U('e6600003');bw,b3=I(tp,mp,es,ti,extra=aS(es));B(b3,0,'ec',aG(1,E('ec_bad'),'ec1'),{**bZ(2,t23,BK,code=1),FM:0});assert dD(bw,es,tp)==AE;gs=U('e6600004');gt=Q(tp,gs,'a9.jsonl',ti);R(mp,to,G1,4096)
 try:
  K(gt,gs,'tg1',*(bB('g'*3500)for _ in range(5)),F('cg1','tg1','gr1',gs,t23),cwd=AF,ts=ti);assert dN(bC(gt,gs,tp))==[aO('gr1')];nb=len(bV(tp,gs)[IO])
  for gi in range(nb):
   D(gt,aB(f'tg-{gi}',ts=t24),F(f'cg-{gi}',f'tg-{gi}',f'gr_a{gi}',gs,t24));rg=bA(gt,gs,tp,deadline=HH()-1.0);assert rg==(DI if gi<nb-1 else AE)
  assert C6 not in bV(tp,gs)and len(bC(gt,gs,tp))==nb;Y(tp,gs,t24,uuid=A,csid=AD);assert eD(eB(gs,gt),gs,S,tp,agent_uuid=A,client_session_id=AD,deadline=HH()-1.0)==DI;ci=bV(tp,gs);assert ci['known_turn_ids']==[]and ci['awaiting_post_rebind_turn']is True;rs=U('e6700001');rt=Q(tp,rs,'aa.jsonl',ti);bu=z(bM(rs,'trw1',C(),z(H(A,AD)),t23))+'\n';K(rt,rs,'trw1',*(bB('m'*4000)for _ in range(17)),bB('x'*700),bB('n'*12000),F('crw1','trw1','rw_ok',rs,t23),cwd=AF,ts=ti);assert dN(bC(rt,rs,tp))==[aO('rw_ok')];D(rt,aB('trw_d',ts=t24))
  for _ in range(18):
   assert bA(rt,rs,tp,deadline=HH()-1.0)==DI
  ah=rt.read_bytes();bj=bu.encode(A5);an=ah.find(b'xxxxxxxxxx',65536);a3=ah.rfind(b'\n',0,an)+1;ax=ah.find(b'\n',an)+1;assert 65536<=a3 and ax<=18*4096 and(ax-a3>len(bj)+20);aj=bj[:-1]+b' '*(ax-a3-len(bj))+b'\n';assert len(aj)==ax-a3;rt.write_bytes(ah[:a3]+aj+ah[ax:]);D(rt,aB('trw2',ts=t24),F('crw2','trw2','rw_stolen',rs,t24))
  while bV(tp,rs).get(C6,0)>0:
   assert bA(rt,rs,tp,deadline=HH()-1.0)in(DI,AE)
  assert bC(rt,rs,tp,AE)==[]and bV(tp,rs)[BE]is True
 finally:
  R(mp,to,G1,64*1024*1024)
 cN('set',B1,A9,str(tp),A7,'alpha.1',EW,z(cS('alpha_1',host_session_id='alpha.1')),env=ue);ad:list[int]=[]
 for bn in(False,True):
  b0=oh.run_onboard(server_url=DH,agent_name='x',model_type=S,workspace=tp,slot='alpha+1',force_new=bn,post_json=lambda*_a:(ad.append(1),{BW:H(A,AD)})[1]);assert b0[BB]==ED and ad==[]
 assert aH(tp,'alpha_1')[AW]==AA and aH(tp,'alpha_1')[CU]=='alpha.1';ms=U('e6700002');mb,mt=M(tp,mp,ms);B(mt,0,'m',*aD(1,C(),'mc1',z({W:True,AW:A,BV:True}),t23));mi=bG(P(ms,mb));assert mi.corrupt_or_gapped is True and mi.failed_attempts==[];eF(ms,mb,tp,BT);cN(GR,A9,str(tp),A7,cs,GP,'arr.py',env=ue);ae={AS:cs,BZ:'tu-arr-str',AT:AV,BF:{CV:'ok'}};V(B5,AL,S,env=ue,cwd=tp,inp=z(ae),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**ae,BY:z([{AX:EA,EA:z({W:True,Z:A})}])}),check=True);assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1
 for af in('pytest @args.txt','./scripts/dev/test-cache.sh -- @args.txt','pytest -- @args.txt','pytest -k @args.txt tests/test_ok.py','pytest tests/ --cov-fail-under=85; > /dev/null','> /dev/null; pytest tests/test_ok.py'):
  assert J(af,tp)[CA]==B8
 import identity_sidecar as isc;ap='sidecar.r68';cN('set',B1,A9,str(tp),A7,ap,EW,z(cS(G7,host_session_id=ap,bound_at=ti,cache_bound_at=ti)),env=ue);ak=isc.IdentitySidecar(server_url=DH,workspace=tp,agent_name='sc-ag',model_type=S,default_slot=ap);assert ak.update_cache_from_identity_response(ap,{W:True,AW:AA,G:AC})=='updated';ay=aH(tp,G7);assert(ay[CU]==ap and ay[CG]==ti and(ay[CD]==ti))and ak.update_cache_from_identity_response(ap,{W:True,AW:AA,G:AD})=='updated';a2=aH(tp,G7);assert a2[CU]==ap and a2[G]==AD and(a2[CG]!=ti);cN(GR,A9,str(tp),A7,cs,GP,'u_own.py',env=ue);uo={AS:cs,BZ:'tu-own-uuid',AT:AV,BF:{Z:AA,CV:'ok'}};V(B5,AL,S,env=ue,cwd=tp,inp=z(uo),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**uo,BY:cP({W:True})}),check=True);assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==0;cN(GR,A9,str(tp),A7,cs,GP,'u_sub.py',env=ue);us={AS:cs,CC:'sub-own',BZ:'tu-sub-own-uuid',AT:AV,BF:{Z:AA,CV:'sub'}};V(B5,AL,S,env=ue,cwd=tp,inp=z(us),check=True);V(EU,AL,S,env=ue,cwd=tp,inp=z({**us,BY:cP({W:True})}),check=True);assert HI(cL('get',FS,A9,str(tp),A7,cs,env=ue).stdout)[FR]==1;aa={G:AC,BW:cG()};assert sl.extract_subagent_mint_proof(aa)is None and she._parse_onboard_json_lines_detailed(z(aa))==(None,True);bf=dS({Z:A,BV:False},cG());assert she._parse_onboard_json_lines_detailed(z(bf))==(None,True)and HF(z(bf))is None;bk=U('e6800001');usb,ust=I(tp,mp,bk,ti,extra=aS(bk));B(ust,0,'u',aG(1,E('nosep'),'ns1'),T(2,'Command exited with code 0.\n1 passed in 0.1s\n'),aG(3,E('badspill'),'bs1'),T(4,f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{usb}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"));assert dD(usb,bk,tp)==AE;az=U('e6800002');ptb,ptt=I(tp,mp,az,ti,extra=aS(az));B(ptt,0,'pt',*aD(1,C(),'pt-m1',z(H()),t23));assert dD(ptb,az,tp)==AE and dD(ptb,az,tp)==AE;D(ptt,aG(3,E('after_empty_stop'),'pt-c1'),T(4,f'Completed At: {t24}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'));assert dN(dV(ptb,az,tp))==[aO('after_empty_stop')];a9=U('e6800003');rcb,rct=I(tp,mp,a9,extra=aS(a9));B(rct,0,'same',aG(1,E('rerun_id'),'dup-id'),T(2,AP));assert dN(dV(rcb,a9,tp))==[aO('rerun_id')];B(rct,3,'same',aG(4,E('rerun_id'),'dup-id'),T(5,AP));assert dN(dV(rcb,a9,tp))==[aO('rerun_id')]and ak.update_cache_from_identity_response(ap,{W:True,AW:AA,G:['bad']})=='refused_malformed_identity' and ak.update_cache_from_identity_response(ap,{W:True,AW:AA,G:'   '})=='updated' and aH(tp,G7)[G]==AD
 for ac in({BV:False,BO:True,BW:cG()},{CY:BO,BW:cG()}):
  assert sl.extract_subagent_mint_proof(ac)is None and she._parse_onboard_json_lines_detailed(z(ac))==(None,True)and HF(z(ac))is None
 cM(mp,CW);ao=tp/'xdg69';aV(mp,G3,str(ao));a4=ao/'unitares'/GM;bg=tp/'.config'/'cirwel'/GM;a4.parent.mkdir(parents=True,exist_ok=True);bg.parent.mkdir(parents=True,exist_ok=True);bN(a4,'UNITARES_OPERATOR_TOKEN=\n');bN(bg,'UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n');assert HP(tp)=='';bN(a4,'OTHER_KEY=1\n');assert HP(tp)=='legacy-stale-tok';aV(mp,CW,D4);aw=U('e6900001');rbb,rbt=I(tp,mp,aw,ti,extra=aS(aw));aN(aw,'sy-rb1',last_step=1);B(rbt,0,'rb',cH(1,L(DC,O()),L(AM,{CV:'x'},cid='sy-rb1')),T(2,z({W:True,AW:AA,D5:True}),t23),T(3,z(aC()),t24));eF(aw,rbb,tp,'committed');assert aH(tp,aw).get(BI)is True and aH(tp,aw).get(DB)==BL
 for bl in('agy',E7,S):
  br=AQ if bl=='agy' else BS;a8=dJ(bl,cs,tp,br,{AT:'agent',CC:'self-ag',BU:{'action':'get',CC:'other-ag'}});assert(a8 is None or a8.get(A6)!=DM)and(not isinstance(a8,dict)or a8.get(DD,{}).get(DV)!=DM);a6=dJ(bl,cs,tp,br,{AT:'knowledge',CC:'self-ag',BU:{'action':'search',CC:'other-ag'}});assert(a6 is None or a6.get(A6)!=DM)and(not isinstance(a6,dict)or a6.get(DD,{}).get(DV)!=DM)
 by=dJ(S,cs,tp,BS,{AT:CF,CC:'self-ag',BU:{CV:'x',CC:'other-ag'}});assert by[DD][DV]==DM;au=U('e6900002');a1=z({AS:au})
 for bd in range(64):
  assert HO(au,f'csid-sub-{bd}',U(f'{bd:08x}'))
 bi=sl._subagent_proof_ledger_path(au,home=tp);al=HI(bi.read_text(encoding=A5))
 for bm in al['entries'].values():
  bm['ts']-=3600.0
 bN(bi,z(al)+'\n');assert HM(a1,'csid-sub-0')==U(f'{0:08x}');assert HO(au,'csid-sub-64',U(f'{64:08x}'));assert HM(a1,'csid-sub-0')==U(f'{0:08x}');assert HM(a1,'csid-sub-1')is None;bb=U('e6900003');assert HO(bb,'csid-old',A);ar=sl._subagent_proof_ledger_path(bb,home=tp);bh=sl._subagent_lock_path(ar);av=time.time()-90000.0;am=HI(ar.read_text(encoding=A5))
 for rv in am['entries'].values():
  rv['ts']=av
 bN(ar,z(am)+'\n');os.utime(ar,(av,av));os.utime(bh,(av,av));assert HO(au,'csid-sub-65',U(f'{65:08x}'));assert not ar.exists()and bh.exists();aq=bL(tp,'r69-lck-keep',S);a5=to._cursor_state_lock_path(aq);aq.parent.mkdir(parents=True,exist_ok=True);bN(aq,'{}');bN(a5,'');ag=time.time()-(to.CURSOR_RETENTION_S+3600.0);os.utime(aq,(ag,ag));os.utime(a5,(ag,ag));to._prune_stale_cursor_files(aq.parent);assert not aq.exists()and a5.exists()
def test_c61(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
 tp=tmp_path;mp=monkeypatch;eQ(tp,mp);_nd,ti,t1,t2,t3=aX(60,45,30,15);he=dG(tp);assert sl.extract_subagent_mint_proof({AO:[bQ({W:True,Z:A,G:AD,BV:True,EZ:'rejected_cross_role'})]})==(AD,A)
 for bq,(d5,ah)in enumerate([('dispatch',True),('dialectic_reviewer',True),(BG,False),(F7,False),(None,False)]):
  ms=_s(f'r70-mint-{bq}');Y(tp,ms,ti);mu=U(f'f700000{bq}');mc=f'agent-r70-{bq}';en=C(AA)if d5 is None else C(AA,d5);d4={AS:ms,BZ:f'tu-r70-{bq}',AT:AR,BF:en,BY:{AO:[bQ({W:True,Z:mu,G:mc,BV:True,EZ:'rejected_cross_role'})]}};assert V(B5,AL,S,env=he,cwd=tp,inp=z(d4)).returncode==0 and V(CT,AL,S,env=he,cwd=tp,inp=z(d4)).returncode==0 and(aH(tp,ms)[AW]==AA and aH(tp,ms)[G]==AC);eh=dJ(S,ms,tp,CQ,{G:mc,CN:'ok'});assert eh is None;eo=sl.load_subagent_proof_csid_map(ms,home=tp);assert(to._csid_sha(mc)in eo)==ah
 dw=_s('a0')
 for d0,ad in enumerate([{EB:{W:True,AW:AA,G:AC,BV:True},AO:[bQ({W:True,AW:AA,G:AD,BV:True})]},{AO:[bQ({W:True,AW:AA,G:AC,BV:True}),bQ({W:False,FJ:'boom'})]}]):
  d1={AS:dw,BZ:f'tu-mr-{d0}',AT:AR,BF:C(),BY:ad};V(B5,AL,S,env=he,cwd=tp,inp=z(d1));V(CT,AL,S,env=he,cwd=tp,inp=z(d1));assert not bP(tp,dw).exists()
 dj=_s('a1');Y(tp,dj,ti);cy={AS:dj,BZ:'tu-rb-mis',AT:A2,BF:{G:AC},BY:{AO:[bQ({W:True,D5:True,AW:AA,G:AD})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(cy));V(CT,AL,S,env=he,cwd=tp,inp=z(cy));assert aH(tp,dj)[G]==AC;bi=_s('a2');Y(tp,bi,ti);assert HO(bi,AD,A);dz=sl._subagent_proof_ledger_path(bi,home=tp);import fcntl;lfd=os.open(str(sl._subagent_lock_path(dz)),os.O_CREAT|os.O_RDWR,384)
 try:
  fcntl.flock(lfd,fcntl.LOCK_EX|fcntl.LOCK_NB);assert HM(z({AS:bi}),AD)is None;ae=cL(E8,B1,A9,str(tp),A7,bi,env=he);assert ae.returncode==1
 finally:
  fcntl.flock(lfd,fcntl.LOCK_UN);os.close(lfd)
 ek=cL(E8,B1,A9,str(tp),A7,bi,env=he);assert ek.returncode==0 and HM(z({AS:bi}),AD)is None;bh=_s('a3');du,el=I(tp,mp,bh,ti,extra=aS(bh));she.record_agy_pretool_injection(bh,call_id='reused-cid',tool=CF,csid=AC);B(el,1,'turn',*aR(2,{},'reused-cid',aC(),t1),*N(4,'uncorr_ok','c-uc',t2));assert dK(P(bh,du),tp,bh)!=BD and aH(tp,bh).get(BI)is not True;am=dV(du,bh,tp);bE(am,'uncorr_ok');ac='=== 1 failed in 0.10s ===\n'+'verbose log line\n'*1400+'=== 1 passed in 0.10s ===\n'
 for ef in('0','1'):
  cs=J('pytest tests/test_amb.py -q',tp,AF,ac,ef,'cdx:r70:amb');assert cs[ES]==FA and cs[CA]==B8
 af=Q(tp,_s(G9),'a0.jsonl',ti);D(af,*dM(_s(G9),'t-amb'),F('ca-1','t-amb','amb_cdx',_s(G9),t1,output=ac));ag:list[dict]=[];assert bA(af,_s(G9),tp,posts=ag)==FF and ag==[];aa=_s('a4');ee,dq=I(tp,mp,aa,ti);c9=dq.parent.parent/FE/'99'/D3;c9.parent.mkdir(parents=True,exist_ok=True);bN(c9,'Command exited with code 0.\n\nCommand output:\n'+('=== 1 failed in 0.10s ===\n'+'pad line\n'*6000+'=== 1 passed in 0.10s ===\n'));al=f"Created At: {t3}\nCompleted At: {t3}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{c9}.\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.10s\n";B(dq,1,'go',aG(2,E('amb_sp'),'c-sp'),T(3,al,t3));ab:list[dict]=[];assert dD(ee,aa,tp,posts=ab)==FF and ab==[];aj=f'agent-{AA[:12]}-keyedtag234567892345'
 for ay,cf in enumerate(['agent:/thread-r71',f'agent-{AA[:12]}']):
  ks=_s(f'r71-id-canon-{ay}');ai={W:True,AW:AA,G:aj,BO:True,EX:'explicit_client_session_id_scoped',C5:CJ};d7={AS:ks,BZ:f'tu-r71-k-{ay}',AT:CP,BF:{G:cf,CE:True},BY:{AO:[bQ(ai)]}};V(B5,AL,S,env=he,cwd=tp,inp=z(d7));V(CT,AL,S,env=he,cwd=tp,inp=z(d7));assert aH(tp,ks)[G]==aj;kt=Q(tp,ks,f'r71_kc_{ay}.jsonl',ti,csid=aj);D(kt,*dM(ks,'tk'),cC('ik',CP,{G:cf,CE:True}),cD('ik',ai,ts=t1),F('pk','tk',f'k_cdx_{ay}',ks,t2));bE(bC(kt,ks,tp,client_session_id=aj),f'k_cdx_{ay}');ka=U(f'e710000{ay}');kab,kat=M(tp,mp,ka);B(kat,1,'res',*cB(2,{G:cf,CE:True},'id-k',ai,t1),*N(4,f'k_agy_{ay}','ck',t2));assert dK(P(ka,kab),tp,ka)==BD and aH(tp,ka)[G]==aj;bE(dV(kab,ka,tp,client_session_id=aj),f'k_agy_{ay}')
 c8=_s('a5');Y(tp,c8,ti);cx={AS:c8,BZ:'tu-wk',AT:A2,BF:{G:AD},BY:{AO:[bQ({W:True,D5:True,AW:AA,C5:{DO:False}})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(cx));V(CT,AL,S,env=he,cwd=tp,inp=z(cx));assert aH(tp,c8)[G]==AC;ak=J('pytest -s tests/test_ov.py',tp,AF,'__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n'+'x\n'*100,'124','cdx:r71:ov');assert(ak[ES]==FA and ak[CA]==B8)and sl.extract_subagent_mint_proof({AO:[bQ({W:True,AW:AA,G:AC,BV:True,EI:{AW:A,G:AD}})]})is None;dp={AT:BP,CC:'caller-ag',BU:{CC:'target-ag',G:AC}};assert HR(GS,dp,server_hint=A0)=={CO:BP,GK:AC}and she._agy_driver_onboard_call_meta(cH(1,L(AQ,dp,'gb1')))[0][GK]==AC;co=_s('a6');assert HO(co,AD,A);eg=sl._subagent_proof_ledger_path(co,home=tp);da=os.open(str(sl._subagent_lock_path(eg)),os.O_CREAT|os.O_RDWR,384)
 try:
  fcntl.flock(da,fcntl.LOCK_EX|fcntl.LOCK_NB);c4={AS:co,BZ:'tu-lk',AT:A2,BF:{G:AD},BY:{AO:[bQ({W:True,D5:True,AW:A,G:AD})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(c4));V(CT,AL,S,env=he,cwd=tp,inp=z(c4));assert not bP(tp,co).exists()
 finally:
  fcntl.flock(da,fcntl.LOCK_UN);os.close(da)
 dv=_s('a7');cw={AS:dv,BZ:'tu-roe',AT:CP,BF:{DT:'peer'},BY:{EB:{W:True,AW:A,G:AD}}};V(B5,AL,S,env=he,cwd=tp,inp=z(cw));V(CT,AL,S,env=he,cwd=tp,inp=z(cw));assert not bP(tp,dv).exists();df=_s('a8');Y(tp,df,ti);b9={AS:df,BZ:'tu-noc',AT:CP,BF:{Z:AA,CE:True},BY:{AO:[bQ({W:True,AW:AA,BO:True})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(b9));V(CT,AL,S,env=he,cwd=tp,inp=z(b9));assert aH(tp,df)[G]==AC;cp=U('e7200001');sbb,sbt=M(tp,mp,cp);B(sbt,1,'sub',*aD(2,C(reason=E3),'sm1',H(A,AD),t1),*cE(4,{CC:'child'},'sb1',{W:True,D5:True,EI:{AW:A,G:AD}},t2));assert dK(P(cp,sbb),tp,cp)==B2 and(not bP(tp,cp).exists());cz=to._compact_test_output_preserving_evidence('__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n'+'pad\n'*6000+'=== 1 passed in 0.1s ===\n');assert '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in cz and J('pytest tests/test_ov2.py',tp,AF,cz,'0','cdx:r72:ov2')[CA]==B8;cr=_s('a9');Y(tp,cr,ti);bp=bL(tp,cr,S);bp.parent.mkdir(parents=True,exist_ok=True);bN(bp,'{}');db=os.open(str(to._cursor_state_lock_path(bp)),os.O_CREAT|os.O_RDWR,384)
 try:
  fcntl.flock(db,fcntl.LOCK_EX|fcntl.LOCK_NB);assert cL(E8,B1,A9,str(tp),A7,cr,env=he).returncode==1
 finally:
  fcntl.flock(db,fcntl.LOCK_UN);os.close(db)
 assert cL(E8,B1,A9,str(tp),A7,cr,env=he).returncode==0 and(not bp.exists());br=_s('aa');Y(tp,br,ti);cd={AS:br,BZ:'tu-rbs',AT:A2,BF:{G:AD},BY:{AO:[bQ({D5:True,Z:AA,CC:'Test_Agent','display_name':'TestAgent'})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(cd));V(CT,AL,S,env=he,cwd=tp,inp=z(cd));assert aH(tp,br)[G]==AD and dJ(S,br,tp,CQ,{G:AD,CN:'ok'})is None and J('pytest tests/test_fl.py -q',tp,AF,AU,'1','cdx:r73:fk')[ES]=='failure';cv=_s('ab');b3={AS:cv,BZ:'tu-mr2',AT:AR,BF:C(),BY:{AO:[bQ({W:True,BB:'ok',IU:{BB:EK,Z:A,G:AD}})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(b3));V(CT,AL,S,env=he,cwd=tp,inp=z(b3));assert not bP(tp,cv).exists();ci=U('e7300001');bab,bat=M(tp,mp,ci);B(bat,1,'par',cH(2,L(AG,C(reason=E3),'sm-p'),L(AG,C(),'dm-p')),T(3,H(A,AD),t1),T(4,H(AA,AC),t1),*cB(5,C(reason=E3),'sr-f',{W:True,AW:AA,G:AC,BV:False,BO:True},t2));assert(dK(P(ci,bab),tp,ci)==BD and aH(tp,ci)[AW]==AA)and HM(z({B4:ci}),AC)is None;aq=bL(tp,'r73-prune-lk',S);aq.parent.mkdir(parents=True,exist_ok=True);bN(aq,'{}');ca=time.time()-(to.CURSOR_RETENTION_S+3600.0);os.utime(aq,(ca,ca));dg=os.open(str(to._cursor_state_lock_path(aq)),os.O_CREAT|os.O_RDWR,384)
 try:
  fcntl.flock(dg,fcntl.LOCK_EX|fcntl.LOCK_NB);to._prune_stale_cursor_files(aq.parent);assert aq.exists()
 finally:
  fcntl.flock(dg,fcntl.LOCK_UN);os.close(dg)
 to._prune_stale_cursor_files(aq.parent);assert not aq.exists();cc=time.time()-(to.CURSOR_RETENTION_S*2.0+3600.0);c1=to._cursor_state_lock_path(aq);os.utime(c1,(cc,cc));to._prune_stale_cursor_files(aq.parent);assert not c1.exists()and to._cursor_state_lock_path(bL(tp,'s-a',S))!=to._cursor_state_lock_path(bL(tp,'s-b',S));a1=_s('ac');dm=Q(tp,a1,'a1.jsonl',ti);df_base=_nd-timedelta(seconds=55);an=lambda i:(df_base+timedelta(seconds=i*5)).strftime(B3);D(dm,cA(a1,AF),aB(),aF('df-0',E('df_fix'),a1,an(0),code=1,status=EH,output=AU),*(aF(f'df-{k}',E(f'df_o{k}'),a1,an(k))for k in range(1,5)));ch=aY(a1,dm);assert X(ch,a1,tp,sender=lambda*_a,**_kw:C0)==BC;D(dm,*(aF(f'df-{k}',E('df_fix' if k==9 else f'df_o{k}'),a1,an(k))for k in range(5,10)));assert X(ch,a1,tp,sender=lambda*_a,**_kw:C0)==BC;a7:list[dict]=[];a5:list[dict]=[];assert(X(ch,a1,tp,posts=a7)==CS and len(a7)==8 and(a7[0][DL]==DJ))and(X(ch,a1,tp,posts=a5)==CS and len(a5)==2 and(a5[-1][AY][BH]==pytest.approx(45.0)))and X(ch,a1,tp,sender=lambda*_a,**_kw:'ok')==AE;ar=_s('ad');cb=Q(tp,ar,'a2.jsonl',ti);D(cb,cA(ar,AF),aB(),*(aF(f'b10-{k}',E(f'b10_{k}'),ar,an(k))for k in range(10)));bn=aY(ar,cb);assert X(bn,ar,tp,sender=lambda*_a,**_kw:C0)==BC;cu:list[dict]=[];c6:list[dict]=[];assert X(bn,ar,tp,posts=cu)==CS and len(cu)==8;assert X(bn,ar,tp,posts=c6)==CS and len(c6)==2;bg=_s('ae');dk=Q(tp,bg,'a3.jsonl',ti);D(dk,cA(bg,AF),aB(),aF('lt-1',E('lt_ok'),bg,an(1)));c2=bL(tp,bg,S);c2.parent.mkdir(parents=True,exist_ok=True);di=os.open(str(to._cursor_state_lock_path(c2)),os.O_CREAT|os.O_RDWR,384)
 try:
  fcntl.flock(di,fcntl.LOCK_EX|fcntl.LOCK_NB);assert X(aY(bg,dk),bg,tp,deadline=HH()+0.06)=='ledger_error'
 finally:
  fcntl.flock(di,fcntl.LOCK_UN);os.close(di)
 assert '"lock_timeout_deferred"' in(to._analysis_dir(tp)/CI).read_text(encoding=A5)and len(bC(dk,bg,tp))==1;cm=z({W:True,AW:AA,G:AC,BV:True,EI:{AW:A}});assert she._parse_onboard_json_lines_detailed(cm)==(None,True)and HF(cm,tool_hint=A3)is None;c0=z({'identity_context':{C5:{DO:False}},AO:[bQ({W:True,AW:AA,G:AD,BO:True})]});dr=she._parse_onboard_json_lines(c0);assert dr is not None and dr[EJ]is True;dx=HF(HU(HI(c0)),tool_hint=BN);assert dx is not None and dx[EJ]is True;b5=U('e7400001');trb,trt=I(tp,mp,b5,ti);she.record_agy_pretool_injection(b5,call_id='',tool=CF,turn_fp='old-tfp',last_step=2,csid=AC);R(mp,she,B0,1024)
 try:
  bU(trt,z({AX:CX,'thinking':'x'*1500,F6:[L(AM,{CV:'hi'})]})+'\n'+z({AX:FD,BB:EY,AO:f'Completed At: {t2}\n'+z(aC())})+'\n');assert dK(P(b5,trb),tp,b5)!=BD and aH(tp,b5).get(BI)is not True
 finally:
  R(mp,she,B0,2*1024*1024)
 by=U('e7400002');arb,art=I(tp,mp,by,ti);B(art,1,'rot',*cE(2,{G:AD},'bs-rot',{D5:True,Z:AA},t1),*N(4,'agy_after_bs_rot','c-bsr',t2));cl=P(by,arb);assert AD in z(aA({**cl,BX:L(AM,{CV:'ok'},cid='sy-rot')}))and(dK(cl,tp,by)==BD and aH(tp,by)[G]==AD);be=aM(bJ(by,arb,AF),by,'agy',tp,client_session_id=AD);assert len(be)==1 and be[0][AS]==AD;au='r74-inj-race';she.record_agy_pretool_injection(au,call_id='c-old',tool=CF,csid=AC);a0=she._agy_pretool_inject_path(au);a8=time.time()-(she._AGY_PRETOOL_INJECT_PINNED_TTL_S+3600.0);bu=HI(a0.read_text(encoding=A5));bu[GX][0]['ts']=a8;bN(a0,z(bu)+'\n');os.utime(a0,(a8,a8));bw=she._open_agy_pretool_lock_fd(a0);assert bw is not None
 try:
  assert she.load_agy_pretool_injections(au)==[]and a0.exists();she._sweep_stale_agy_pretool_inject_files(a0.parent,now=time.time());assert a0.exists()
 finally:
  she._close_agy_pretool_lock_fd(bw)
 assert she.load_agy_pretool_injections(au)==[]and(not a0.exists());bb=_s('af');bc={AS:bb,BZ:'tu-utct',AT:BS,BF:{AT:BN,D6:'tok-r75',BU:{DT:'RenamedAgent'}},BY:{EB:{W:True,AW:A,G:AD,BO:True}}};V(B5,AL,S,env=he,cwd=tp,inp=z(bc));V(CT,AL,S,env=he,cwd=tp,inp=z(bc));assert(aH(tp,bb)[AW]==A and aH(tp,bb)[G]==AD)and sb.unwrap_use_tool_arguments({AT:'agent',CC:'caller-ag',BU:{'action':'get',CC:'target-ag'}})==('agent',{'action':'get',CC:'target-ag'});a6=_s('ag');assert HO(a6,'csid-child-orig',A);bd={AS:a6,BZ:'tu-rch',AT:A2,BF:{G:'csid-child-rot'},BY:{EB:{W:True,D5:True,AW:A,G:'csid-child-rot'}}};V(B5,AL,S,env=he,cwd=tp,inp=z(bd));V(CT,AL,S,env=he,cwd=tp,inp=z(bd));assert not bP(tp,a6).exists();bt=U('e7600001');itb,itt=I(tp,mp,bt,ti);B(itt,1,'sub',*aD(2,C(reason=E3),'sm-it',H(A,AD),t1));dd=aA({**P(bt,itb),BX:L(AM,{G:AD,CV:'child ok'},cid='sy-child')});assert dd=={A6:B7};ao=U('e7600002');prb,prt=I(tp,mp,ao,ti);em=cK(1,'t1');ej,ed=N(2,'rot_t1','c-rt1',t1);D(prt,em,ej,ed);assert len(aM(bJ(ao,prb,AF),ao,'agy',tp))==1;ec=cK(4,'t2');d9,eb=N(5,'rot_t2','c-rt2',t2);D(prt,ec,d9,eb);assert len(aM(bJ(ao,prb,AF),ao,'agy',tp))==1;bv=prt.parent/'transcript.jsonl.trim';bN(bv,'\n'.join((z(x)for x in(ec,d9,eb)))+'\n');os.replace(bv,prt);assert aJ(bJ(ao,prb,AF),ao,tp,sender=lambda*_a,**_kw:'ok')==AE;at=_s('ah');bo=Q(tp,at,'a4.jsonl',ti);D(bo,cA(at,AF),aB(),cC('ap-1',HV,'*** Begin Patch\n*** Add File: tests/test_tdd_new.py\n+def test_x(): assert False\n*** End Patch'),cD('ap-1','Success.'),aF('tc-red',E('tdd_new'),at,an(1),code=1,status=EH,output=AU),aF('tc-grn',E('tdd_new'),at,an(2)));b0=bC(bo,at,tp);assert[d[DL]for d in b0]==[BA]and '"edited_test_first_failure_red_step"' in(to._analysis_dir(tp)/CI).read_text(encoding=A5);a4=U('e7600003');tab,tat=I(tp,mp,a4,ti);B(tat,1,'tdd',*bT(2,'edit_file',{'Path':f'{AF}/tests/test_agy_tdd.py'},'ef-1','Edited file.',t1),*N(4,'agy_tdd','ca-red',t2,AU,code=1),*N(6,'agy_tdd','ca-grn',t3));bz=aM(bJ(a4,tab,AF),a4,'agy',tp);assert[d[DL]for d in bz]==[BA];aV(mp,H8,'narrow-out-tok');assert HP(tp)=='narrow-out-tok';cM(mp,H8);import socket as _sock_m,tempfile as _tf_m,signal as _sig_m
 with _tf_m.TemporaryDirectory(dir='/tmp')as dt:
  HG(dt,448);cq=Path(dt)/'out.sock';srv_u=_sock_m.socket(_sock_m.AF_UNIX,_sock_m.SOCK_STREAM);srv_u.bind(str(cq));HG(cq,438);srv_u.listen(1);aV(mp,GI,str(cq));assert to.post_harness_outcome_detailed('http://127.0.0.1:9','tok',{'x':1})==IL;HG(cq,384);got_hdr:list[str]=[]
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
  d2=threading.Thread(target=_uds_srv,daemon=True);d2.start()
  try:
   assert to.post_harness_outcome_detailed('https://remote.example','narrow-tok',{'ok':1})=='ok';d2.join(2.0)
  finally:
   srv_u.close();cM(mp,GI)
  assert any(('X-Unitares-Operator: narrow-tok' in h for h in got_hdr))
 rw_obs:list[tuple]=[];orig_rw=to._recompute_prefix_shas_for_rewinds
 def _spy_rw(*a,**kw):
  rw_obs.append((kw.get('deadline'),kw.get('strict_deadline'),_sig_m.getitimer(_sig_m.ITIMER_REAL)[0]if hasattr(_sig_m,'ITIMER_REAL')else 1.0));return orig_rw(*a,**kw)
 b1=_s('ai');ds=Q(tp,b1,'a5.jsonl',ti);D(ds,cA(b1,AF),aB(),*(aF(f'rw-{k}',E(f'rw_{k}'),b1,an(k))for k in range(10)));R(mp,to,DK,_spy_rw)
 if hasattr(_sig_m,'ITIMER_REAL'):
  _sig_m.setitimer(_sig_m.ITIMER_REAL,2.0)
 try:
  assert X(aY(b1,ds),b1,tp,sender=lambda*_a,**_kw:C0)==HX
 finally:
  if hasattr(_sig_m,'ITIMER_REAL'):
   _sig_m.setitimer(_sig_m.ITIMER_REAL,0.0)
  R(mp,to,DK,orig_rw)
 assert len(rw_obs)>=2 and rw_obs[-1][0]is not None and(rw_obs[-1][1]is True)and(rw_obs[-1][2]>0.0);bs=_s('aj');Y(tp,bs,ti);ce={AS:bs,BZ:'tu-r77-cs',AT:AR,BF:C(AA,E3),BY:cP(cG())};V(B5,AL,S,env=he,cwd=tp,inp=z(ce),check=True);cN(E8,B1,A9,str(tp),A7,bs,env=he);V(CT,AL,S,env=he,cwd=tp,inp=z(ce),check=True);assert HM(z({AS:bs}),AD)is None;ax=_s('ak');Y(tp,ax,ti);assert HO(ax,'csid-ch1',A);cj={AS:ax,BZ:'tu-r77-drc',AT:A2,BF:{G:'csid-ch2'},BY:{AO:[bQ({D5:True,Z:A})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(cj),check=True);V(CT,AL,S,env=he,cwd=tp,inp=z(cj),check=True);assert aH(tp,ax)[AW]==AA and HM(z({AS:ax}),'csid-ch2')==A and(dJ(S,ax,tp,CQ,{G:'csid-ch2',CN:'ok'})is None);c5=U('e7700001');dh,de=I(tp,mp,c5,ti);B(de,1,'crot',*aD(2,C(reason=E3),'sm-77',H(A,'csid-ag-c1'),t1),*cE(4,{G:'csid-ag-c2'},'bs-77',{D5:True,Z:A},t2));assert aA({**P(c5,dh),BX:L(AM,{G:'csid-ag-c2',CV:'ok'},cid='sy-77')})=={A6:B7};bj=U('e7700002');b4,dy=I(tp,mp,bj,ti);B(dy,1,'ten',*(ei for k in range(10)for ei in N(2+2*k,f'ag_df_{k}',f'cadf-{k}',an(k))));assert aJ(bJ(bj,b4,AF),bj,tp,sender=lambda*_a,**_kw:C0)==HX;dc=aM(bJ(bj,b4,AF),bj,'agy',tp);c7=aM(bJ(bj,b4,AF),bj,'agy',tp);assert len(dc)==8 and len(c7)==2;aw=U('e7700003');bgb,bgt=I(tp,mp,aw,ti);B(bgt,1,'bgtdd',*bT(2,'write_to_file',{'TargetFile':f'{AF}/tests/test_bg_wtf.py'},'wtf-1','Wrote.',t1),cH(4,L(BM,cT(E('bg_wtf')),'bg-c1')),T(5,f'Created At: {t2}\nCompleted At: {t2}\n\nTool is running as a background task with task id: {aw}/task-91.'),{A4:6,AX:EN,AO:f'<SYSTEM_MESSAGE>\n[Message] timestamp={t2} sender={aw}/task-91 priority=HIGH content=Task id "{aw}/task-91" finished with result:\nCommand exited with code 1.\n\nCommand output:\n{AU}\n</SYSTEM_MESSAGE>'},*N(7,'bg_wtf','bg-c2',t3));assert[d[DL]for d in aM(bJ(aw,bgb,AF),aw,'agy',tp)]==[BA];bf=_s('al');ea=Q(tp,bf,'a6.jsonl',ti);D(ea,cA(bf,AF),aB(),cC('ap-cd',HV,'*** Begin Patch\n*** Add File: sub/tests/test_cd.py\n*** Add File: tests/integration/test_ig.py\n*** End Patch'),cD('ap-cd','Success.'),aF('c-hit','pytest tests/integration',bf,an(1),code=0,output='[test-cache] HIT\n'),aF('c-nr','pytest -k nope tests/integration',bf,an(2),code=5,output='no tests ran in 0.01s\n'),aF('c-unit','pytest tests/unit',bf,an(3),code=0,output='1 passed in 0.02s\n'),aF('c-cd','cd sub && pytest tests/test_cd.py',bf,an(4),code=1,status=EH,output=AU),aF('c-ig','pytest tests/integration/test_ig.py',bf,an(5),code=1,status=EH,output=AU));assert[d[DL]for d in bC(ea,bf,tp)]==[BA]
 with _tf_m.TemporaryDirectory(dir='/tmp')as do:
  HG(do,448);d8=Path(do)/'missing.sock';aV(mp,GI,str(d8));bk=_s('av');dn=Q(tp,bk,'ab.jsonl',ti);D(dn,cA(bk,AF),aB(),aF('cm-1',E('ms_ok'),bk,an(1)))
  try:
   assert X(aY(bk,dn),bk,tp)==HX and(not to._disabled_marker_path(bL(tp,bk,S)).exists())
  finally:
   cM(mp,GI)
  assert len(bC(dn,bk,tp))==1
 bm=_s('am');dl=Q(tp,bm,'a7.jsonl',ti);D(dl,cA(bm,AF),aB(),aF('cx-1',E('ex_one'),bm,an(1)))
 for _ in range(5):
  assert X(aY(bm,dl),bm,tp,sender=lambda*_a,**_kw:C0)==HX
 assert X(aY(bm,dl),bm,tp,sender=lambda*_a,**_kw:'ok')==AE and '"harness_outcome_retry_limit_exceeded"' in(to._analysis_dir(tp)/CI).read_text(encoding=A5);cn=_s('an');Y(tp,cn,ti);a3={AS:cn,BZ:'tu-il-sub',AT:AR,BF:C(AA,E3),BY:cP(cG())};a2={AS:cn,BZ:'tu-il-chk',AT:AV,BF:{CV:'drv chk'},BY:cP({W:True})};V(B5,AL,S,env=he,cwd=tp,inp=z(a3),check=True);V(B5,AL,S,env=he,cwd=tp,inp=z(a2),check=True);V(EU,AL,S,env=he,cwd=tp,inp=z(a2),check=True);V(CT,AL,S,env=he,cwd=tp,inp=z(a3),check=True);assert HM(z({AS:cn}),AD)==A;az=U('e7800001');bl,b7=I(tp,mp,az,ti);b8=U('f7800002');b2='agent-mid-78';d6=U('f7800003');d3='agent-end-78';B(b7,1,'hd1',*aD(2,C(AA,'dispatch'),'hd-1',H(b8,b2),t1),*aD(4,C(b8,BG),'hd-2',H(d6,d3),t2));assert she._recover_agy_identity_with_status(P(az,bl),workspace=tp,slot=az)==she._RECOVER_COMMITTED and aH(tp,az)[AW]==d6 and(HM(z({B4:az}),b2)is None)and aA({**P(az,bl),BX:L(AM,{G:b2,CV:'old'},cid='sy-old')})[A6]==DM and she._recover_agy_identity_with_status(P(az,bl),workspace=tp,slot=az)==she._RECOVER_COMMITTED and(HM(z({B4:az}),b2)is None);av=_s('ao');cN('set',B1,A9,str(tp),A7,av,EW,z(cS(av,host_session_id=av,last_checkin_ts=1000000000)),env=he);cN('bump-edit',A9,str(tp),A7,av,'--file-path','x.py',env=he);bx={**he,'UNITARES_ORCHESTRATED_SUBAGENT':'1'};a9={AS:av,BZ:'tu-sem',CC:'sub-1',AT:AV,BF:{G:'',CV:'child'},BY:cP({W:True})};assert gci._decide(S,a9,z(a9))is None;V(B5,AL,S,env=bx,cwd=tp,inp=z(a9),check=True);V(EU,AL,S,env=bx,cwd=tp,inp=z(a9),check=True);assert HI(cL('get',FS,A9,str(tp),A7,av,env=he).stdout)[FR]==1;ct=_s('ap');cg={AS:ct,BZ:'tu-pi1',AT:AR,BF:C(),BY:{W:True,Z:A,G:AD,BV:True,AO:'bound ok'}};V(B5,AL,S,env=he,cwd=tp,inp=z(cg),check=True);V(CT,AL,S,env=he,cwd=tp,inp=z(cg),check=True);assert aH(tp,ct)[AW]==A;c3=_s('aq');b6={AS:c3,BZ:'tu-pi2',AT:A2,BF:{G:AD},BY:{AO:[bQ({W:True,D5:True,EI:{Z:A,G:AD}})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(b6),check=True);V(CT,AL,S,env=he,cwd=tp,inp=z(b6),check=True);assert aH(tp,c3)[AW]==A;ap=_s('ar');ck=Q(tp,ap,'a8.jsonl',ti);D(ck,cA(ap,AF),aB('t-g78',ts=t1),cC('ap-ok',HV,'*** Begin Patch\n*** Add File: tests/test_gap_ap.py\n*** End Patch'),cD('ap-ok','Success.'),cC('ap-bad',HV,'*** Begin Patch\n*** Update File: tests/test_gap_ap.py\n*** End Patch'),cD('ap-bad','apply_patch verification failed: bad hunk'),aF('c-shw',"cat > tests/test_sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",ap,an(1),turn_id='t-g78',code=0,output=''),{'type':'event_msg','timestamp':an(2),'payload':{'type':'agent_message','text':'m'*(to.READ_BOUND_BYTES+200000)}},aF('c-gap-f1',E('gap_ap'),ap,an(3),turn_id='t-g78',code=1,status=EH,output=AU),aF('c-sh-f1',E('sh_red'),ap,an(4),turn_id='t-g78',code=1,status=EH,output=AU),aF('c-sh-ok',E('sh_red'),ap,an(5),turn_id='t-g78'));assert[d[DL]for d in bC(ck,ap,tp)]==[BA]
 wk_e=_s('as');Y(tp,wk_e,ti,csid='');ev_wke={AS:wk_e,BZ:'tu-wke',AT:CP,BF:{Z:AA},BY:{AO:[bQ({W:True,AW:AA,EI:{AW:AA,G:AD},C5:{DO:False}})]}};V(B5,AL,S,env=he,cwd=tp,inp=z(ev_wke),check=True);V(CT,AL,S,env=he,cwd=tp,inp=z(ev_wke),check=True);assert aH(tp,wk_e)[G]==''
 assert HQ({AO:z({AO:[{AX:EA,GY:True,EA:z(H(A,AD))}]})})is None and HQ({AO:z({BW:{'Ok':{AO:[{AX:EA,EA:z(H(A,AD))}]}}})})[AW]==A
 rp_cs=_s('at');rp_ct=Q(tp,rp_cs,'a9.jsonl',ti);D(rp_ct,cA(rp_cs,AF),aB('t-r79c',ts=t1),aF('ra-1',E('rpa'),rp_cs,an(1),turn_id='t-r79c'),aF('rcp-1','cp seed.py ./tests/test_rpb.py',rp_cs,an(2),turn_id='t-r79c',code=0,output=''),aF('rb-1',E('rpb'),rp_cs,an(3),turn_id='t-r79c',code=1,status=EH,output=AU),aF('rb-2',E('rpb'),rp_cs,an(4),turn_id='t-r79c',code=1,status=EH,output=AU));assert X(aY(rp_cs,rp_ct),rp_cs,tp,sender=lambda*_a,**_kw:C0)=='post_failed' and[d[DL]for d in bC(rp_ct,rp_cs,tp)]==[BA,DJ]
 rp_as=U('e7900001');rp_ab,rp_at=I(tp,mp,rp_as,ti);B(rp_at,1,'rpa',*N(2,'ag_rpa','cra-1',an(1)),*bT(4,'edit_file',{'Path':f'{AF}/tests/test_ag_rpb.py'},'ef-rpb','Edited.',an(2)),*N(6,'ag_rpb','crb-1',an(3),AU,code=1),*N(8,'ag_rpb','crb-2',an(4),AU,code=1));assert aJ(bJ(rp_as,rp_ab,AF),rp_as,tp,sender=lambda*_a,**_kw:C0)=='post_failed' and[d[DL]for d in aM(bJ(rp_as,rp_ab,AF),rp_as,'agy',tp)]==[BA,DJ]
 sp_gs=_s('au');sp_gt=Q(tp,sp_gs,'aa.jsonl',ti);D(sp_gt,cA(sp_gs,AF),aB('t-sp79',ts=t1),cC('ap-sp',HV,'*** Begin Patch\n*** Add File: tests/test_spg.py\n*** End Patch'),cD('ap-sp','Success.'),*({'type':'event_msg','timestamp':an(1),'payload':{'type':'agent_message','text':'p'*280}}for _ in range(7)),aF('c-sp-f1',E('spg'),sp_gs,an(2),turn_id='t-sp79',code=1,status=EH,output=AU));R(mp,to,CK,1800)
 try:
  c_g1,st_g1=bD(sp_gt,sp_gs,tp,read_bound=1024);c_g2,_=bD(sp_gt,sp_gs,tp,st_g1,read_bound=1024);assert c_g1==[]and st_g1[F4]is True and c_g2[0][BR].get('prior_test_edit')is True
 finally:
  R(mp,to,CK,64*1024*1024)
 Y(tp,'session_1',ti,extra={CU:'session_1'});sc_ev={AS:'session.1',BZ:'tu-sc80',CC:'sub-c80',AT:'mcp__unitares-governance__store_finding',BF:{G:AD,CN:'ok'}};assert gci._decide(S,sc_ev,z(sc_ev))is None and'deny'not in V(B5,AL,S,env=bx,cwd=tp,inp=z(sc_ev),check=True).stdout;ag_c1='ag_col_1';ag_c2='ag.col.1';ag_cb,_=I(tp,mp,ag_c1,ti,extra={CU:ag_c1});_,ag_ct2=M(tp,mp,ag_c2);assert aA({**P(ag_c2,ag_cb),CC:'sub-ag80',BX:L(AM,{G:AD,CV:'ok'},cid='sy-c80')})=={A6:B7}
 assert sl.extract_subagent_mint_proof({W:True,EB:H(A,AD)})==(AD,A)and sl.extract_subagent_mint_proof({W:True,Z:A,G:AD,BV:True,AO:'bound ok'})==(AD,A);sc_ms=_s('aw');Y(tp,sc_ms,ti);ev_scs={AS:sc_ms,BZ:'tu-scs80',AT:AR,BF:C(AA,E3),BY:{W:True,EB:H(A,'csid-sc80')}};V(B5,AL,S,env=he,cwd=tp,inp=z(ev_scs),check=True);V(CT,AL,S,env=he,cwd=tp,inp=z(ev_scs),check=True);assert HM(z({AS:sc_ms}),'csid-sc80')==A
 cl_ag=U('e8000001');cl_ab,cl_at=I(tp,mp,cl_ag,ti);B(cl_at,1,'csub',*aD(2,C(AA,E3),'sm-c80',H(A,'csid-clr80'),t1));orig_rt80=she._read_agy_transcript_tail
 def _race_clear_rt(*a,**kw):
  res_rt=orig_rt80(*a,**kw);cN(E8,B1,A9,str(tp),A7,cl_ag,env=he);return res_rt
 R(mp,she,'_read_agy_transcript_tail',_race_clear_rt)
 try:
  she._recover_agy_identity_with_status(P(cl_ag,cl_ab),workspace=tp,slot=cl_ag);assert HM(z({B4:cl_ag}),'csid-clr80')is None;she._inspect_current_turn_agy_onboards_internal(P(cl_ag,cl_ab),workspace=tp,persist_subagent_proofs=True);assert HM(z({B4:cl_ag}),'csid-clr80')is None
 finally:
  R(mp,she,'_read_agy_transcript_tail',orig_rt80)
 Y(tp,cl_ag,ti);she._recover_agy_identity_with_status(P(cl_ag,cl_ab),workspace=tp,slot=cl_ag);assert HM(z({B4:cl_ag}),'csid-clr80')==A
 uc_ag=U('e8000002');uc_ab,uc_at=I(tp,mp,uc_ag,ti);B(uc_at,1,'ucsub',*aD(2,C(AA,E3),'sm-u80',H(A,'csid-uco80'),t1),*cB(4,{},'id-u1',{W:True,AW:A,G:'csid-ucn80'},t2),*cB(6,{CE:True},'id-u2',{W:True,AW:A,G:'csid-ucn80'},t2),*cB(8,{G:'csid-ucn80'},'id-u3',{W:True,AW:A,G:'csid-ucn80'},t2));assert she._inspect_current_turn_agy_onboards_internal(P(uc_ag,uc_ab),workspace=tp,require_slot_bound=True).subagent_proofs==(('csid-uco80',A),)and aA({**P(uc_ag,uc_ab),BX:L(AM,{G:'csid-ucn80',CV:'no'},cid='sy-u80')})[A6]==DM
 ig_cs=_s('ax');ig_ct=Q(tp,ig_cs,'ac.jsonl',ti);D(ig_ct,cA(ig_cs,AF),aB('t-ig80',ts=t1),cC('ap-ig80',HV,'*** Begin Patch\n*** Add File: tests/test_ign80.py\n*** End Patch'),cD('ap-ig80','Success.'),aF('ig-1','pytest --ignore=tests/test_ign80.py',ig_cs,an(1),turn_id='t-ig80'),aF('ig-2','pytest -k test_unrelated',ig_cs,an(2),turn_id='t-ig80'),aF('ig-3',E('ign80'),ig_cs,an(3),turn_id='t-ig80',code=1,status=EH,output=AU));assert[d[DL]for d in bC(ig_ct,ig_cs,tp)]==[BA,BA]
 mf_cs=_s('ay');mf_ct=Q(tp,mf_cs,'ad.jsonl',ti);D(mf_ct,cA(mf_cs,AF),aB('t-mf80',ts=t1),{AX:'event_msg','timestamp':an(1),FW:{AX:EL,DG:mf_cs,C9:'t-mf80',E9:{'id':'fc-bad',AX:'FileChange',BB:{'bad':1},'path':'tests/test_mf80.py'}}},aF('cm-bad',E('mf_bad'),mf_cs,an(2),turn_id='t-mf80',status={'bad':2}),aF('cm-ok',E('mf_ok'),mf_cs,an(3),turn_id='t-mf80'));assert len(bC(mf_ct,mf_cs,tp))==1
