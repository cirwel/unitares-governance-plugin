'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;BC='Command exited with code 0.\n\nCommand output:\n';USFX='-1111-4222-8333-444444444444';import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;_A='32cf1877-8670-465e-bae5-9357c1a96f14';_0='c9e0ec04-30e8-42cf-b771-362e159bab5e';_1='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;time_v=time;updc=scio.update_session_cache;gslt=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;_2='client_session_id';WS='/workspace';_3='agent_uuid';BY='schema_version';BZ='start_session';AC='foreign_tainted';AW='resolved_after_s';B5='%Y-%m-%dT%H:%M:%SZ';Af='session_id';Ba='step_index';AB='prior_process';BH='--workspace';_j='test_passed';EOTK='UNITARES_OPERATOR_TOKEN';TBS='bind_session';CID='conversationId';B4='onboard_origin';Ad='run_command';_q='pre-governance-call';HPID='post-identity';PRSN='prior_process_reason';TIN='tool_input';TOUT='tool_response';TUID='tool_use_id';_d='tool_name';AMOU='ambiguous_output';OFF='skip_disabled';LIST='lineage_state';ASR='identity_assurance';BID='bound_identity';SCT='structuredContent';AGPX='mcp_unitares-governance_';CXPX='mcp__unitares-governance__';AM=AGPX+'start_session';An=AGPX+'sync_state';AGID=AGPX+'identity';AGBS=AGPX+'bind_session';B7=AGPX+'use_tool';AGCW=AGPX+'check_working_state';A7=CXPX+'start_session';AL=CXPX+'sync_state';BW=CXPX+'identity';CXBS=CXPX+'bind_session';CXUT=CXPX+'use_tool';UNGO='unitares-governance';HABA='harness_backstop';SERE='server_rejected';OK='success';_V='codex';TECA='[test-cache] MISS\n1 passed in 0.1s\n';Ag='content';DEC='decision';SPLN='PLANNER_RESPONSE';IDST='identity_status';REXP='explicit';MAGA='MAX_GAP_BIND_SCAN_BYTES';AO='hookSpecificOutput';ARG='arguments';RTRY='retryable_failure';HOST='--host';TID='identity';TSY='sync_state';CBAT='cache_bound_at';_o='response_text';OK2='2 passed in 0.1s\n';AZ='targets';SYGE='.system_generated';BE='--slot';Ae='toolCall';_U='status';BB='permissionDecision';BM='host_session_id';_h='resumed';Bd='overwrite';COMP='completed';ICMD='CommandExecution';EPID='UNITARES_HOOK_HOST_PID';BAT='bound_at';AK='session';PRVE='prefix_verify_next_block';KINC='scan_incomplete';DET='detail';AID='agent_id';SE12='session_123';EXUN='_explicitly_unproven';PRV='caller_proven';UT8='utf-8';Ax='is_new';STBO='_step_bound_at';ANTI='antigravity';PID='parent_agent_id';SUSR='USER_INPUT';SECA='session_cache.py';CTOK='continuity_token';SPWN='spawn_reason';BD='test_failed';AF='22222222-2222-4222-8222-222222222222';CMD='command';SE13='session.123';STLO='_state_lock';SLCO='slot_collision';AMCO='ambiguous_compound';DISK='disabled_skip_until_offset';REPR='_recompute_prefix_shas_for_rewinds';BU='offset';C_20='2026-12-25T12:00:01+00:00';C_22='2026-12-25T12:00:00+00:00';KTH='thread_id';WORE='/workspace/repo-a';CRWI='credentials_withheld';TCW='check_working_state';RERE='rebind_refused';EDON='item_completed';SE14='session+123';USIN='user_input';OUTX='output.txt';OTYP='outcome_type';REHO='rejected_host_proc';EMOD='UNITARES_TEST_OUTCOMES';EOFL='UNITARES_OPERATOR_TOKEN_FILE';BL='result';AOUT='aggregated_output';ALLOW='allow';SSYS='SYSTEM_MESSAGE';KSHA='cursor_prefix_sha256';ESEN='UNITARES_SECRETS_ENV';KTRN='turn_id';CREA='created';NOBI='_non_binding';REBI='rejected_binding';SER2='session_resolution_source';C_23='2026-12-25T11:59:00+00:00';ORRE='orchestrated_resume';RESP='response';SCKE='scope_keys';REDE='review.demo';RSM='resume';SUM='summary';OPTO='op-token';HCHK='post-checkin';COAT='completed_at';_F='uuid';_Z='type';_f='none';_l='emit';A5='tool';KSL='slot';AA='sent';BND='bound';_v='deny';FAI2='failed';Ak='name';FJS='--json';RSUB='subagent';SCDE='./scripts/dev/test-cache.sh --quick';CAID='call_id';RUNN='RUNNING';POMI='_positive_mint';FNEW='force_new';CODE='exit_code';KWG='kwargs';SCRI='scripts';SGEN='GENERIC';REFA='resume_failed';COGA='cold_gap_scan';AGCU='agent-current';RECO='rejected_coincidental';SUBY='_superseded_by_in_turn_eviction';AV='text';GASC='GAP_SCAN_CHUNK_BYTES';SE1='session_1';LACH='last_checkin_ts';COA2='completed_at_ms';CLD='claude';EDCO='edit_count';PRBL='_PREFIX_BLOCK_BYTES';EUDS='UNITARES_OUTCOME_UNIX_SOCKET';USBI='/usr/bin:/bin:/usr/local/bin';TRAN='transcriptPath';RECS='requested_csid';EXCL='explicit_client_session_id';MILE='milestone';FIWO='file:///workspace';EAGD='ANTIGRAVITY_APP_DATA_DIR';KIND='kind';PAO='pao';DEVI='device';TOCA='tool_calls';RCMP='compaction';ESTR='item_started';SEPR='_server_proven_identity';REF='refused';SES2='sessions';EXDG='XDG_CONFIG_HOME';OBIN='observed_injected_csid';FIW2='file:///workspace/repo';ENTK='UNITARES_OUTCOME_TOKEN';STEP='steps';CLEA='clear';CA1='call_1';MONO='monotonic';SEEN='secrets.env';RED2='review_demo';RED3='review+demo';FIPA='--file-path';ARTI='artifactDirectoryPath';DONE='DONE';COLE='Content-Length';C_24='2026-12-20T00:00:00Z';INOD='inode';ERRO='error';VERD='verdict';PROC='proceed';PAY='payload';MERG='--merge';TDI='t-dis-bind';MCTO='mcp_tool_call';AGFO='agent-foreign';SEBI='secret-bind-csid-54';BIIN='binding_incarnation';TRTR='_trusted_transcript';C_1P='1 passed in 0.10s\n';C_12='1 passed in 0.01s\n';EVIC='|evicted';SERA='secret-raw-csid-53';EXSE='explicit_sent_csid';OK3='3 passed in 0.1s\n';KIT='item';BUED='bump-edit';TMO='uncertain_timeout';PFAL='permanent_failure';EXTU='excluded_turn_ids';CUBL='cursor_block_shas';LIRE='_lineage_rejected';STAM='--stamp';SIR6='sidecar_r68';REAT='rejected_at';R7CD='r70-cdx-amb';TUT='use_tool';STE2='stepless';BIZS='/bin/zsh';SRSN='suppress_reason';AGSI='agent-sibling-b';AGNE='agent-new-owner';RENU='renumbered';AGSB='agent-sb-b';WORK='workspacePaths';RWG='raw_governance';PART='partial_failed';TU1='turn-1';SERV='server';PYTE='pytest';COD2='.codex';TIER='tier';STAR='start';TPR='t-proof';REC2='records';IERR='isError';SE15='session.1';CAMC='call_mcp_tool';gtok=lambda home=None,**k:to.resolve_operator_token(_TMP if home is None else home,**k);mono=time.monotonic;aclf=to.advance_and_classify;jld=json.loads;chmod=os.chmod;cmet=to.extract_command_metadata;aobr=she._extract_onboard_response_from_generic;sprc=subprocess.run;crtx=to._extract_codex_tool_response_text;Au=sl.lookup_subagent_session_proof;rprf=sl.record_subagent_session_proof;BT='post_failed';TPAT='apply_patch';QJS='q.jsonl';RJS='r.jsonl';B6='agy';SJS='s.jsonl';_z=f'{_A}-a0';A2=f'{_A}-a2';STR='\n';AN=f'{_A}-a3';OFF2='off';B3=f'{_A}-a4';SEID='{"session_id":"session-1"}';SET='set';REVT='event_msg';TIME='timestamp';SUCC='Success.';TE1='team_1';TJS='t.jsonl';CWD='cwd';SLA5=f'{_A}-a5';CSCL='csid-clr80';GET='get';HOME='HOME';PATH='PATH';WEAK='weak';AGME='agent_message';REAS='reason';OUTP='output';UJS='u.jsonl';TU2='turn 2';WOR2='work';SA1='sample_1';ARCH='archived';PAS2='passed';UPIN='updatedInput';CHLO='checkins.log';COMM='CommandLine';ITRE='ITIMER_REAL';AGB='agent-b-new';AGAP='agy-app';PHAN='phantom';MI12='mig.123';TUFP='turn_fp';AGF='agent-f';TRO='t-rot';UAZ='uaz';UAA='uaA';CFA='cf-a';AGEN='agent';RESE='rebind_seq';CRA2='created_at';NEST='next_state';AGSW='agent-sw-b';SER3='ServerName';ERCO='error_code';HOOK='hooks';E5XX='uncertain_http_5xx';OUTR='outcome-tracker-withheld.jsonl';REBO='read_bound';MYSL='my_slot';TE2='team_2_84';AUSA='authorization_safe_urlopen';HT12='http://127.0.0.1:8767';C_13='127.0.0.1';HFL1='Command exited with code 1.\n\nCommand output:\n';LBGT='\nTool is running as a background task with task id: ';OSM='<SYSTEM_MESSAGE>\n[Message] timestamp=';_TMP=_MP=_ST=None;BV={DEC:ALLOW};mxp=lambda:_5(_0,REXP);ma1=lambda:_8('a1');cmtw=lambda x:cmet(x,cwd=WS,require_cwd_for_scope=True)
@pytest.fixture(autouse=True)
def _fx(tmp_path,monkeypatch):global _TMP,_MP,_ST;_TMP=tmp_path;_MP=monkeypatch;_ST=str(tmp_path);monkeypatch.setenv('UNITARES_TEST_OUTCOMES','on')
def monb(s,r,**k):return ronb(server_url=HTLO,agent_name='ag',model_type=_V,workspace=_TMP,slot=s,post_json=(r if callable(r)else(lambda*_a:(r if isinstance(r,dict)and BL in r else{BL:r}))),**k)
from identity_sidecar import ForeignSlotProofError,IdentitySidecar
def msc(s,**k):return IdentitySidecar(workspace=_TMP,server_url=HTLO,agent_name='ag',model_type=_V,default_slot=s,**k)
mprf=sl.extract_subagent_mint_proof;pobd=she._parse_onboard_json_lines_detailed;rags=she._recover_agy_identity_with_status;pcur=to._prune_stale_cursor_files;clck=to._cursor_state_lock_path;tenv=to._parse_token_from_env_text;sldg=sl._subagent_proof_ledger_path;dmrk=to._disabled_marker_path;utime=os.utime;approx=pytest.approx;rprt=she.record_agy_pretool_injection;jds=json.dumps;adir=to._analysis_dir;repl=os.replace;SYME='<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>';ragx=lambda p,workspace=None,slot=_A,**k:she.recover_agy_identity_from_transcript(p,workspace=(_TMP if workspace is None else workspace),slot=slot,**k);hv=to.CURSOR_RETENTION_S;psnd=to._is_provable_pre_send_connect_error;nows=time.time;hy=BC+'4 passed in 0.10s\n';wnot=api.write_pending_notice;slck=sl._subagent_lock_path;lprt=she.load_agy_pretool_injections;dhk=gci._decide;optl=she._open_agy_pretool_lock_fd;itol=sb.canonical_inner_tool_name;ERC2='ERROR collecting tests/test_a.py\n1 error in 0.1s\n';j=os.stat;PYT2='pytest tests/test_a.py && pytest tests/test_b.py';hJ=os.environ;SCD2='./scripts/dev/test-cache.sh --quick -- -m smoke';PYT3='pytest tests/test_user.py::test_login[first] -q';AGSM=AGPX+'search_shared_memory';INCU='_inspect_current_turn_agy_onboards_internal';VEBI='.venv/bin/pytest tests/test_real_uri.py -q';hP=os.close;hQ=os.getpid;PYT4='pytest tests/test_a.py tests/test_b.py -q';ROK=she._RECOVER_COMMITTED;hT=os.O_CREAT;CXSF=CXPX+'store_finding';PYT5='pytest tests/test_user.py -k login -q';UNOU='__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n';ronb=oh.run_onboard;vabd=to._extract_valid_agy_binding_response;PYO='pytest -o python_files=test_good.py';h0=os.O_RDWR;AGLT=AGPX+'list_tools';h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;atfp=she._compute_agy_turn_fp_from_lines;hnot=sl._has_matching_agy_pending_notice;pldg=to._prune_stale_resolution_ledgers;UNOR='UNITARES_ORCHESTRATED_OWNER_PID';C_9P='===== 9 passed in 0.44s =====\n';cown=sl.colliding_slot_owner_for_hook;uses=lambda w,r=None:(sl.load_usable_session_for_hook(_TMP,w)if r is None else sl.load_usable_session_for_hook(w,r));mmrk=she._agy_turn_mint_marker_path;HEFR='Hello from 0664 transcript.';C_14='=== 1 passed in 0.10s ===\n';C_1F='=== 1 failed in 0.10s ===\n';pob=she._parse_onboard_json_lines;UNCL='UNITARES_CLIENT_SESSION_ID';STSE='stable_session_id_rejected';ptip=she._agy_pretool_inject_path;C_25='2026-12-25T12:00:02+00:00';REAG='_read_agy_transcript_tail';iF=to.time;iG=os.open;psha=to._file_prefix_tail_sha256;EXCO='extract_command_metadata';DISC='disabled_scan_incomplete';sled=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;apiv=api.handle_pre_invocation;SLBO='_slot_bound_transcript';PYT6='pytest tests/test_a.py';DISI='_disabled_sidecar_lock';SILO='simulated lock timeout';SESE='session-session_1.json';RER2='resume_rejected_reason';PECO='pending_codex_id_calls';hses=sl.load_session_for_hook;ESFL='UNITARES_SECRETS_FILE';CLTE='classify_test_command';UNO2='UNITARES_ORCHESTRATED';HTLO='http://localhost:8767';nstp=she.normalize_stop_hook;BdgEr=to._HelperBudgetTimeout;C_26='2026-12-20T00:00:10Z';COAG='collect_agy_commands';LAST='late-started-under-a';TRJS='transcript.jsonl.new';TRJ2='transcript.jsonl.rot';DITA='disabled_tail_sha256';UNCH='UNITARES_CHECKIN_LOG';SER4='session_resolve_miss';jr=to.RESOLUTION_WINDOW_S;csha=to._csid_sha;C_2P='2 passed in 0.10s\n';C_15='1 passed in 0.20s\n';C_16='1 failed in 0.10s\n';UNSE='UNITARES_SERVER_URL';CLSE='--client-session-id';C_17='1 passed in 0.05s\n';RECR='rejected_cross_role';HT13='http://127.0.0.1:9';DIFI='disabled_file_size';LE53='leg+53';LAS2='last_step';HSTP='post-stop';C_18='1 passed in 0.2s\n';OWDO='owner.dot';TAAG='target-ag';RDIA='dialectic_reviewer';CO1='comp_1';AGEA='agent-earlier-csid';ACTI='action';UNC2='UNITARES_CHECKINS';AGTH='agent:/thread-r46';C_1E='1 error in 0.1s\n';AUIN='auto_injects_csid';AGCO='agy_cold_gap_scan';IDRE='IDENTITY_REQUIRED';TRJ3='transcript.jsonl';UNIT='unitares';ANAL='analysis';REST='red_step';TEOU='test_outcomes.py';AGOU='agent-outer-csid';PRMI='pre-mint-gap-cmd';PI99='pid:999999:other';TMC='t-mc-cur';E660='e6600001';CSCH='csid-ch2';APJS='application/json';RDSP='dispatch';TOO3='ToolName';OTAG='other-ag';AGUN='agent-unverified';CAPR='call-pre-bind-ms';TRPA='transcript_path';SUCO='surface_context';OPSE='op-secret-token';TP3='tp3';BRAI='brain';AGT2='agent:/thread-1';WOR3='/workspace/repo';TUTR='turn_transcript';SEIN='server_inferred';COUN='conv-untr-named';AMSH='ambiguous_shell';SEBO='seen_bound_uuid';perf=time.perf_counter;k9=to.CURSOR_DIRNAME;flkw=sb.flatten_kwargs;AL1='alpha.1';NAOU='narrow-out-tok';SETE='secret_test.py';COU2='conv-untr-bare';COWS='conv-ws-forged';KNTU='known_turn_ids';DIIN='dis-inflight-1';RRES='response_item';TSF='store_finding';TUA='turn-a';ETRN='task_started';COTY='Content-Type';SNAG='_snapshot_agy_clear_guard';SLDE='slot_demo82';TS1='{"ts":1}';COS1='codex:s1:u1';UTC=timezone.utc;dtnow=datetime.now;PYEX=sys.executable;hsrv=http.server;HTRL="The tool's output was truncated due to being too long. You can find the full output in a file at file://";HTRS="The tool's output was truncated. You can find the full output in a file at file://";PADD='*** Begin Patch\n*** Add File: ';PEND='\n*** End Patch';OK1='1 passed in 0.1s\n';ADCL='advance_clear_generation_unlocked';FL1='1 failed in 0.1s\n';TEDT='edit_file';TWRT='write_to_file';raises=pytest.raises;oks=lambda*_a,**_k:'ok';rts=lambda*_a,**_k:RTRY;bds=lambda*_a,**_k:False;SEND='sender';utcn=lambda:dtnow(UTC).replace(microsecond=0)
def BO(p):return f'{p * 4}-1111-4222-8333-{p * 6}' if len(p)==2 else f'{p * 8}-{p * 4}-4{p * 3}-8{p * 3}-{p * 12}'
def sevh(e=None,f=None,home=True,token=OPTO,pid=False,g=None):
 for k in(EOFL,ESEN,ESFL,ENTK,'UNITARES_OUTCOME_TOKEN_FILE',EUDS):f.delenv(k,raising=False)
 e=_TMP if e is None else e;f=_MP if f is None else f
 if home:f.setenv(HOME,str(e))
 if token is not None:f.setenv(EOTK,token)
 if pid:f.setenv(EPID,str(hQ()))
 if g is not None:f.setenv(EMOD,g)
A3=lambda a,b:(a-timedelta(0,b)).strftime(B5)
def _i(*b):e=utcn();return(e,*(A3(e,a)for a in b))
magh=lambda e,f,slot=_A:iagy(e,f,slot)
def Bc(e,slot=_A,state=None,bound=False,read_bound=None,**a):
 if read_bound is not None:a[REBO]=read_bound
 if bound:a.update(target_agent_uuid=_0,target_client_session_id=_1)
 return to.collect_agy_commands(e,{}if state is None else state,slot=slot,**a)
def ccdx(e,slot=_A,state=None,bound=False,home=None,read_bound=None,**a):
 if home is not None:a['home']=home
 if read_bound is not None:a[REBO]=read_bound
 if bound:a.update(target_agent_uuid=_0,target_client_session_id=_1)
 f=e if isinstance(e,str)else jds(e);return to.collect_codex_commands(f,{}if state is None else state,slot=slot,**a)
hslp=lambda home,slot=_A:home/'.unitares'/_slot_filename(slot);rjs=lambda e:jld(Az(e))
def wjs(e,f):A8(e,jds(f))
def _5(e=None,reason=None,**a):
 d={FNEW:True}
 if e is not None:d[PID]=e
 if reason is not None:d[SPWN]=reason
 d.update(a);return d
def dcal(host,e,cwd,tool=None,inp=None,**extra):
 if inp is None and isinstance(cwd,str):inp=tool;tool=cwd;cwd=_TMP
 d={Af:e,CWD:str(cwd),_d:tool,TIN:inp,**extra};return dhk(host,d,_4(d))
srec=lambda slot,a=_0,b=_1,**extra:{_F:a,_2:b,KSL:slot,BY:2,**extra};AP=BC+OK1
def B9(e=None,f=None,**a):e=_TMP if e is None else e;f=_MP if f is None else f;sevh(e,f,**a);f.chdir(e)
madr=lambda home=None:AG(adir(_TMP if home is None else home))
def _8(tag=None,_c=itertools.count()):return f'{_A}-z{next(_c)}' if tag is None else f'{_A}-{tag}'
agsy_m=lambda e,f:{Ba:e,_Z:SSYS,Ag:f};CI=OUTR;onbc=lambda workspace,slot=None,a='ag',b=_V,c=_V,e=HT13,post_json=None,**d:(ronb(server_url=c if isinstance(c,str)and c.startswith('http')else e,agent_name=slot or'ag',model_type=a,workspace=_TMP,slot=workspace,host_harness=b,post_json=e if callable(e)else post_json,**d)if isinstance(workspace,str)else ronb(server_url=e,agent_name=a,model_type=b,workspace=workspace,slot=slot,host_harness=c,post_json=post_json,**d));BJ=lambda e:{_Z:AV,AV:_4(e)if isinstance(e,(dict,list))else e};SVER=to.SCHEMA_VERSION;_L='skip_nothing_new';STAL='skip_stale_binding';HELD='withheld';BUDG='budget_exhausted';evct=sb.evict_if_stale;hanc=sb.current_host_process_anchor;acsd=she._agy_governance_call_sent_csid;ccsd=to._codex_governance_call_sent_csid;cobm=lambda n,a,server_hint=None,**k:to._codex_driver_onboard_call_meta(n,a,server_hint=server_hint,**k);AT=lambda t,tool_hint='',allow_empty_csid=False,**k:to._parse_valid_binding_json_lines(t,tool_hint=tool_hint,allow_empty_csid=bool(allow_empty_csid),**k);ases=sl.load_authoritative_session_for_hook;BP=lambda e=None:(_TMP if e is None else e)/'.unitares';exhk=lambda e,*a,env=None,cwd=None,inp=None,check=False:subprocess.run([str(ROOT/HOOK/e),*a],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check);henv=lambda**x:{**Ah(),'PWD':str(_TMP),**x};AR=lambda h,a,cwd=None,env=None,host=_V,b=True:(exhk(h,HOST,host,env=cwd,cwd=_TMP,inp=_4(a)if isinstance(a,dict)else a,check=b)if isinstance(cwd,dict)else exhk(h,HOST,host,env=(henv()if env is None else env),cwd=(_TMP if cwd is None else cwd),inp=_4(a)if isinstance(a,dict)else a,check=b))
def Bb(a,c=None,e=None,h=_V,b=True):AR(_q,a,c,e,h,b);return AR(HPID,a,c,e,h,b)
AH=lambda s,i,t,a,b,**x:{Af:s,TUID:i,_d:t,TIN:a,TOUT:b,**x};AE=lambda text,fallback_csid='',**a:pob(text,fallback_csid=fallback_csid,**a);B8=lambda e,**a:she._inspect_current_turn_agy_onboards_internal(e,**a)
def AD(slot,call_id,tool=TSY,csid=_1,**c):
 if TUFP not in c and LAS2 not in c and call_id:
  e=hJ.get(EAGD,'');a=Path(e)/BRAI/slot/SYGE/'logs'/TRJ3 if e else None
  if a is not None and a.is_file():
   b=a.read_bytes().splitlines();j=atfp(b,truncated_at_start=False,transcript_path=str(a))
   if j:c[TUFP]=j
   for g in reversed(b):
    try:
     f=jld(g)
    except Exception:continue
    if isinstance(f,dict)and f.get(_Z)==SPLN and isinstance(f.get(Ba),int):
     l=f.get(TOCA)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in l)):c[LAS2]=f[Ba];break
 return rprt(slot,call_id=call_id,tool=tool,csid=csid,**c)
A1=lambda call_id,command,thread_id=_A,timestamp=None,turn_id=None,status=COMP,code=0,output=OK1:cexc(call_id,command,turn_id,status,code,output,thread_id,timestamp);_T=lambda e,f=None:gci._decide_agy(e,jds(e)if f is None else f);agbd=lambda e,f=None:gci._agy_effective_binding(e,jds(e)if f is None else f);rag=lambda e,workspace,slot=None:rags(e,workspace=_TMP,slot=workspace)if slot is None else rags(e,workspace=workspace,slot=slot);rcin=lambda a:{COMM:a};agui=lambda e,f:{Ba:e,_Z:SUSR,USIN:f};BA=lambda e,f:{Ba:e,_Z:SUSR,Ag:f}
def _B(a,e,b=None):
 if b is None:return{Ak:a,'args':e}
 return{'id':b,Ak:a,'args':e}
agpl=lambda e,*a:{Ba:e,_Z:SPLN,TOCA:list(a)};BS=lambda e,a,f,b=None:agpl(e,_B(a,f,b));A4=lambda e,a,b=None:agpl(e,_B(Ad,rcin(a),b))
def _P(e,f,g=None,status=DONE,kind=SGEN):
 j=jds(f)if isinstance(f,(dict,list))else f;l={Ba:e,_Z:kind,_U:status,Ag:j}
 if g is not None:l[COAT]=g
 return l
def agot(ts,summary=OK1,end_ts=None,code=0):done=ts if end_ts is None else end_ts;return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'
agcg=lambda e,ts,a=OK1,f=None,end_ts=None,code=0,status=DONE,kind=SGEN:_P(e,agot(ts,a,end_ts,code),f,status,kind)
def _J(a,e,b=None,tc=None):
 f={CID:a,ARTI:str(e)}
 if b is not None:f[WORK]=[str(p)for p in b]if isinstance(b,list)else b
 if tc is not None:f[Ae]=tc
 return f
cxev=lambda e,a:{Af:e,TRPA:str(a)};_m=lambda e,a:jds(cxev(e,a));agej=lambda a,e,b=None,tc=None:jds(_J(a,e,b,tc));idrs=lambda agent_uuid=_0,csid=_1,a=False:{OK:True,_3:agent_uuid,_2:csid,Ax:a};_n=lambda reason='no_such_agent':{REF:True,SUCO:{RER2:STSE},REAS:reason}
def cmta(e,cwd=None):
 a={'id':e}
 if cwd is not None:a[CWD]=str(cwd)
 return{_Z:'session_meta',PAY:a}
def BG(e,ts=None):
 f={_Z:REVT,PAY:e}
 if ts is not None:f[TIME]=ts
 return f
def _e(turn_id=None,ts=None):
 p={_Z:ETRN}
 if turn_id is not None:p[KTRN]=turn_id
 return BG(p,ts)
cri=lambda ts,e:{_Z:RRES,TIME:ts,PAY:e};idon=lambda thread_id,turn_id,e,kind=EDON:{_Z:kind,KTH:thread_id,KTRN:turn_id,KIT:e}
def mitm(tool,e,f,status=COMP,a=UNGO,b='McpToolCall'):g={Ag:[{_Z:AV,AV:jds(f)}]}if isinstance(f,dict)and Ag not in f and(SCT not in f)else f;return{_Z:b,SERV:a,A5:tool,ARG:e,_U:status,BL:g}
cmcf=lambda thread_id,turn_id,tool,e,f,ts=None,kind=EDON,status=COMP,a=UNGO,b='McpToolCall':BG(idon(thread_id,turn_id,mitm(tool,e,f,status,a,b),kind),ts);clfr=lambda command,home,output=OK1,exit_code='0',slot=COS1,**a:to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**a)
def rout(e,slot,host,home,posts=None,agent_uuid=_0,client_session_id=_1,server_url=HT12,**a):
 if posts is not None and SEND not in a:a[SEND]=lambda _u,_t,b:(posts.append(b),True)[1]
 f=e if isinstance(e,str)else jds(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**a)
def _K(e,*b):
 AG(e.parent)
 with e.open('a',encoding=UT8)as a:
  for f in b:a.write(jds(f)+STR)
 chmod(e,384)
cxph=lambda home,a='rollout.jsonl':home/COD2/SES2/'2026'/'12'/'25'/a
@pytest.fixture
def codex_transcript(tmp_path):f=cxph(tmp_path);_K(f,cmta(_A),_e());return f
def cexc(call_id,command,turn_id=None,status=COMP,code=0,output='',thread_id=_A,timestamp=None):
 a={_Z:EDON,KTH:thread_id,KIT:{'id':call_id,_Z:ICMD,_U:status,CMD:command,CWD:WS,CODE:code,AOUT:output}}
 if turn_id is not None:a[KTRN]=turn_id
 e={_Z:REVT,PAY:a}
 if timestamp is not None:e[TIME]=timestamp
 return e
def iagy(e,f,slot=_A):b=e/AGAP;c=b/BRAI/slot;a=c/SYGE/'logs'/TRJ3;AG(a.parent);f.setenv(EAGD,str(b));return(c,a)
def wslh(home,slot=_A,bound_at=None,uuid=_0,csid=_1,extra=None):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 elif isinstance(uuid,dict):extra=uuid;uuid=_0
 from _session_lookup import _slot_filename;a=BP(home)/_slot_filename(slot);AG(a.parent);b=srec(slot,uuid,csid)
 if bound_at is not None:b[BAT]=bound_at
 if extra:b.update(extra)
 A8(a,jds(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=True);return a
def bagh(e,f,slot=_A,bound_at=None,extra=None,uuid=_0,csid=_1,**a):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 wslh(e,slot,bound_at,uuid,csid,extra,**a);return magh(e,f,slot)
def bcph(e,slot=_A,a='rollout.jsonl',bound_at=None,extra=None,**b):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 wslh(e,slot,bound_at,extra=extra,**b);return cxph(e,a)
agcs=lambda e,a,b,ts,c=OK1,**d:(A4(e,a,b),agcg(e+1,ts,c,**d))
def _N(stem):return f'pytest tests/test_{stem}.py -q'
def AG(e):e.mkdir(parents=True,exist_ok=True);return e
BK=lambda e,a,f,b,g,j=None,**c:(BS(e,a,f,b),_P(e+1,g,j,**c));chdr=lambda e,turn_id=None,cwd=WS,ts=None:(cmta(e,cwd),_e(turn_id,ts));_4=jds
def BI(e,f):wjs(e,f);chmod(e,384)
ptgt=lambda posts:[p[DET][AZ]for p in posts];ctgt=lambda e:[x[CMD][AZ]for x in e]
def _g(e,slot,host,home=None,f=AA,**a):
 if isinstance(home,str):f=home;home=_TMP
 g=[]
 assert rout(e,slot,host,_TMP if home is None else home,posts=g,**a)==f
 return g
agdv=lambda a,e:_J(a,e,[WS]);agdj=lambda a,e:agej(a,e,[WS]);Av=lambda*a,env=None,check=False:subprocess.run([PYEX,str(ROOT/SCRI/SECA),*(a[:-1]if env is None and a and isinstance(a[-1],dict)else a)],env=(a[-1]if env is None and a and isinstance(a[-1],dict)else env),text=True,capture_output=True,timeout=10,check=check);Ac=lambda b,e,a,f,call_id=None:_J(b,e,tc=_B(a,f,call_id));ccxp=lambda a,slot,home=None,state=None,**b:ccdx(str(a),slot,state,home=(_TMP if home is None else home),**b);pcxh=lambda a,slot,home=None,e=AA,**b:_g(cxev(slot,a),slot,_V,_TMP if home is None else home,e,**b);pagh=lambda e,slot,home=None,f=AA,**a:_g(agdv(slot,e),slot,B6,_TMP if home is None else home,f,**a);cagw=lambda e,slot=_A,state=None,**a:Bc(agdv(slot,e),slot,state,**a);Ap=lambda a,slot,home=None,**b:rout(cxev(slot,a),slot,_V,_TMP if home is None else home,**b);eagh=lambda e,slot,home=None,**a:rout(agdv(slot,e),slot,B6,_TMP if home is None else home,**a);ragw=lambda a,e,b,slot=None:rag(_J(a,e,[b]),b,a if slot is None else slot);mcal=lambda ts,b,tool,e,a=UNGO:cri(ts,{_Z:MCTO,CAID:b,SERV:a,A5:tool,ARG:e});mout=lambda ts,a,e:cri(ts,{_Z:'mcp_tool_call_output',CAID:a,OUTP:_4(e)if isinstance(e,(dict,list))else e});Az=lambda e:e.read_text(encoding=UT8)
def A8(e,text):e.write_text(text,encoding=UT8)
def shom(e,f=None):(_MP.setenv(HOME,str(e))if f is None else e.setenv(HOME,str(f)))
Ai=lambda home,slot,host=None:to.cursor_path(_TMP,home,slot)if host is None else to.cursor_path(home,slot,host);RNON=she._RECOVER_NONE;RINC=she._RECOVER_INCONCLUSIVE;_9='bbbbbbbb-2222-4333-8444-555555555555';_6='agent-bbbbbbbb-222'
def pts(e):
 f=to._parse_entry_timestamp(e)
 assert f is not None
 return f
ptf=lambda slot:ptip(slot);mkf=lambda slot:mmrk(slot)
def Ay(e,text):A8(e,text);chmod(e,384)
Aq=lambda a,e,b=WS:_J(a,e,[b])
def rjfl(uid,cid,e,a):return{AB:True,PRSN:SERE,REBI:f'{uid}:{cid}',REHO:e,REAT:a}
CJ={'tier':'strong',PRV:True};DU={OK:True,'tool':TCW,IDST:'unbound','state_summary':{_U:'⚪ unbound'},'next_action':{'tool':BZ,'note':'No active agent owns this client_session_id.'}}
def Ah(home=None,**extra):h=_TMP if home is None else home;d={PATH:hJ.get(PATH,USBI),HOME:str(h)};d.update(extra);return d
_Y=lambda agent_uuid=_0,csid=_1:idrs(agent_uuid,csid,True)
def BX(stem):return[f'tests/test_{stem}.py']
tpys=lambda*a:[BX(s)for s in a];dagt=lambda b,e,a,f,call_id=None:_T(Ac(b,e,a,f,call_id));ctcm=lambda call_id,turn_id,command,thread_id=_A,timestamp=None,**a:A1(call_id,command,thread_id,timestamp,turn_id=turn_id,**a);_7=lambda call_id,turn_id,a,thread_id=_A,timestamp=None,output=OK1,**b:ctcm(call_id,turn_id,_N(a),thread_id,timestamp,output=output,**b);_E=lambda e,a,b,ts,c=OK1,**d:agcs(e,_N(a),b,ts,c,**d)
def smdh(e,f):e.setenv(EMOD,f)
cbri=lambda e:{_Z:RRES,PAY:e}
def B2(call_id,a,e=None,ts=None):f=e if isinstance(e,str)else _4({}if e is None else e);p={_Z:'function_call',CAID:call_id,Ak:a,ARG:f};return cri(ts,p)if ts is not None else cbri(p)
def B1(call_id,output,ts=None):e=output if isinstance(output,str)else _4(output);p={_Z:'function_call_output',CAID:call_id,OUTP:e};return cri(ts,p)if ts is not None else cbri(p)
def clfh(command,home,cwd=None,output=OK1,exit_code='0',slot=COS1,now=None,**a):
 if cwd is not None:a[CWD]=cwd
 if now is not None:a['now']=now
 return to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**a)
A0=lambda e,current=None,inherited=False,slot=_A,refusal_steps=(),**a:she.resolve_agy_turn_candidates(e,slot=slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);_X=lambda e,f,a,g,j=None,**b:BK(e,AM,f,a,g,j,**b);AU=lambda e,f,a,g,j=None,**b:BK(e,An,f,a,g,j,**b);agbs=lambda e,f,a,g,j=None,**b:BK(e,AGBS,f,a,g,j,**b);BR=lambda e,f,a,g,j=None,**b:BK(e,AGID,f,a,g,j,**b)
def _O(prefix=None,_c=itertools.count(1)):return f'e9{next(_c):06x}{USFX}' if prefix is None else f'{prefix}{USFX}'
Al=lambda text,a=AV,ts=None:BG({_Z:AGME,a:text},ts);_I=lambda e=_1:{_2:e};Ab=lambda e:{BM:e};At=lambda e,f=None:{_d:e,ARG:{}if f is None else f}
def AJ(agent_uuid=_0,csid=None):
 d={OK:True,BND:True,_3:agent_uuid}
 if csid is not None:d[_2]=csid
 return d
agtx=lambda e,f:{Ba:e,_Z:SPLN,Ag:f};agbp=lambda*a:{_Z:SPLN,TOCA:list(a)}
def agbg(e,status=DONE):f=_4(e)if isinstance(e,(dict,list))else e;return{_Z:SGEN,_U:status,Ag:f}
cmcp=lambda e,f,tool,g,j,ts=None,**a:cmcf(e,f,tool,g,j,ts=ts,**a);abnd=lambda e,tool,f='',a=_0,b=_1,g=False,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c)
def _W(e,f,g,*a,cwd=WS,ts=None):
 if isinstance(g,tuple):g,ts=g
 _K(e,*chdr(f,g,cwd,ts),*a)
def _C(e,f,g=None,*a):
 if not isinstance(f,int):a=((g,*a)if g is not None else a);g=f;f=1
 _K(e,agui(f,g),*a)
def rjsr(slot,uid,cid,e,a=None):
 d=srec(slot,uid,cid,prior_process=True,prior_process_reason=SERE,rejected_binding=f'{uid}:{cid}',rejected_host_proc=e)
 if a is not None:d[REAT]=a
 return d
rccw=lambda a,cwd:{COMM:a,'Cwd':cwd};asrs=lambda b=_0,c=_1,a=CJ:{OK:True,_3:b,_2:c,ASR:a};B0=lambda e,a=False:{KWG:_4(e)if a else e}
def rcxh(e,slot,home,posts=None,sender=None,agent_uuid=_0,client_session_id=_1,**a):
 if sender is not None:a[SEND]=sender
 return rout(e,slot,_V,home,posts,agent_uuid,client_session_id,**a)
def ragh(e,slot,home,posts=None,sender=None,agent_uuid=_0,client_session_id=_1,**a):
 if sender is not None:a[SEND]=sender
 return rout(e,slot,B6,home,posts,agent_uuid,client_session_id,**a)
citm=lambda a,b,code=0,e=OK1,cwd=WS,status=COMP:{'id':a,_Z:ICMD,_U:status,CMD:b,CWD:cwd,CODE:code,AOUT:e};ctev=lambda e,f,g,j,l,kind=EDON:{_Z:kind,KTH:e,KTRN:f,'started_at_ms':g,COA2:j,KIT:l};AI=lambda e:{Ag:[BJ(e)]};scrs=lambda a,e:{SCT:a,Ag:[BJ(e)]};tev=lambda e,tool,inp,u=None:({Af:e,_d:tool,TIN:inp}if u is None else{Af:e,TUID:u,_d:tool,TIN:inp})
def Aj(e,slot=_A,state=None,read_bound=None,**a):
 if read_bound is not None:a[REBO]=read_bound
 return cagw(e,slot,state,bound=True,**a)
def As(a,slot,home=None,state=None,read_bound=None,**b):
 if isinstance(home,dict):read_bound=state;state=home;home=_TMP
 elif isinstance(home,int):read_bound=home;home=_TMP
 if read_bound is not None:b[REBO]=read_bound
 return ccxp(a,slot,home,state,bound=True,**b)
def satr(a,target,b,e):a.setattr(target,b,e)
def sevk(a,b,e):a.setenv(b,e)
def devh(a,b=None):(_MP.delenv(a,raising=False)if b is None else a.delenv(b,raising=False))
def okag(e):
 assert _T(e)[DEC]==ALLOW
def noag(e):
 f=_T(e)
 assert f[DEC]==_v
 return f
def okat(b,e,a,f,call_id=None):
 assert dagt(b,e,a,f,call_id)[DEC]==ALLOW
def noat(b,e,a,f,call_id=None):
 g=dagt(b,e,a,f,call_id)
 assert g[DEC]==_v
 return g
def cdny(host,e,cwd,tool,inp,**extra):
 f=dcal(host,e,cwd,tool,inp,**extra)
 assert f is not None
 assert f[AO][BB]==_v
 return f
def Aw(posts,*b):
 assert ptgt(posts)==tpys(*b)
def BQ(e,*a):
 assert ctgt(e)==tpys(*a)
def ckct(a,slot,home,*b,**c):
 if isinstance(home,str):b=(home,*b);home=_TMP
 e=pcxh(a,slot,home,**c);Aw(e,*b);return e
def ckat(e,slot,home,*a,**b):
 if isinstance(home,str):a=(home,*a);home=_TMP
 f=pagh(e,slot,home,**b);Aw(f,*a);return f
def ckc0(a,slot,home=None,**b):
 e=[]
 assert Ap(a,slot,home,posts=e,**b)==_L
 assert e==[]
def cka0(e,slot,home=None,**a):
 f=[]
 assert eagh(e,slot,home,posts=f,**a)==_L
 assert f==[]
Ar=lambda home,slot=None:rjs(Ai(home,_V)if slot is None else Ai(home,slot,_V));racr=lambda home,slot=None:rjs(Ai(home,B6)if slot is None else Ai(home,slot,B6));rhsl=lambda home,slot=_A:rjs(hslp(home,slot));idny=lambda e:e is not None and e[AO][BB]==_v;draw=lambda host,e:dhk(host,e,_4(e))
def Am(e,a,slot,f=None):
 assert (rag(e,a)==slot if f is None else rag(e,a,slot)==f)
def ckrw(a,e,b,f,slot=None):
 assert ragw(a,e,b,slot)==f
def chk(v,e,kind=...,reason=...,targets=...,passed=...,f=...):
 assert v[_l]==e
 if kind is not...:
  assert v[KIND]==kind
 if reason is not...:
  assert v[SRSN]==reason
 if targets is not...:
  assert v[AZ]==targets
 if passed is not...:
  assert v[PAS2]==passed
 if f is not...:
  assert v[FAI2]==f
noas=lambda a,e,f,call_id=None:noat(a,e,AM,f,call_id)
def okas(a,e,f,call_id=None):okat(a,e,AM,f,call_id)
def ckcx(a,slot,home=None,state=None,**c):
 home=_TMP if home is None else home;e,b=As(a,slot,home,state,**c)
 assert e==[]
 assert b[AC]is True
 return b
def ckax(e,slot=_A,state=None,**b):
 f,a=Aj(e,slot,state,**b)
 assert f==[]
 assert a[AC]is True
 return a
AX=lambda home=None,slot=None,bound_at=None,**a:(wslh(_TMP,home,slot,extra=Ab(home),**a)if isinstance(home,str)else wslh(_TMP if home is None else home,_A if slot is None else slot,bound_at,extra=Ab(_A if slot is None else slot),**a))
def scok(*a,env=None):
 p=Av(*a,env=env)
 assert p.returncode==0
 return p
def pevh(e=None,f=None):sevh(e,f,pid=True)
def cpev(e=None,f=None):B9(e,f,pid=True)
A9=lambda:_Y(_9,_6);css=lambda e,f,g,j,ts=None,**a:cmcp(e,f,BZ,g,j,ts,**a);csy=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TSY,g,j,ts,**a);cide=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TID,g,j,ts,**a);cbs=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TBS,g,j,ts,**a);agps=lambda a,e,f,call_id=None:Ac(a,e,AM,f,call_id);agpy=lambda a,e,f,call_id=None:Ac(a,e,An,f,call_id);agpb=lambda a,e,f,call_id=None:Ac(a,e,AGBS,f,call_id);_G=lambda*a,**k:magh(_TMP,_MP,*a,**k);_D=lambda*a,**k:bagh(_TMP,_MP,*a,**k);ienv=lambda*a,**k:sevh(_TMP,_MP,*a,**k);ipev=lambda*a,**k:pevh(_TMP,_MP,*a,**k);Aa=lambda*a,**k:satr(_MP,*a,**k);smod=lambda*a,**k:smdh(_MP,*a,**k);penv=lambda*a,**k:sevk(_MP,*a,**k);_R=lambda*a,**k:wslh(_TMP,*a,**k);_Q=lambda*a,**k:bcph(_TMP,*a,**k);cxp=lambda*a,**k:cxph(_TMP,*a,**k);_M=lambda*a,**k:rhsl(_TMP,*a,**k);Ao=lambda*a,**k:hslp(_TMP,*a,**k);_y=lambda a,*r,**k:clfh(a,_TMP,*r,**k);pcdx=lambda a,b,*r,**k:pcxh(a,b,_TMP,*r,**k);_S=lambda a,b,*r,**k:rcxh(a,b,_TMP,*r,**k);A6=lambda a,b,*r,**k:ragh(a,b,_TMP,*r,**k);sdt=lambda s:timedelta(0,s);otcs=lambda r:[d[OTYP]for d in r];AS=lambda x:_4({Af:x});cdjs=lambda x:_4({CID:x});rvsd=sfs.raw_vendor_session_id_from_payload;jnl=STR.join;hsid=sfs.host_session_id_from_payload;epnw=time_v.time;pslt=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;BF=threading;AQ=she;SWRP='The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n';PFUL=' priority=MESSAGE_PRIORITY_HIGH content=Task id "';PHIG=' priority=HIGH content=Task id "';TFIN='" finished with result:\n';DNAT='\nCompleted At: ';BN='Created At: ';hkem=lambda s,i,t,a,b,**x:AH(s,i,t,a,AI(b),**x);ridm=lambda s,i,t,a,b,*r,**k:Bb(AH(s,i,t,a,AI(b)),*r,**k);otcx=lambda p,s,*a,**k:otcs(pcdx(p,s,*a,**k));dcx=lambda*a,**k:dcal(_V,*a,**k);rcd0=lambda e,*a,**k:_S(e,_A,*a,**k);aclb=lambda*a,host=_V,u=_0,c=_1,home=None,**k:aclf(*a,host=host,home=(_TMP if home is None else home),agent_uuid=u,client_session_id=c,**k);AY=lambda i,c,t=_A,ts=None,u=None,o=FL1:A1(i,c,t,ts,u,FAI2,1,o);ocmd=lambda i,c,t=_A,ts=None,u=None,o=OK1:A1(i,c,t,ts,u,COMP,0,o);fpyt=lambda i,u,s,t=_A,ts=None,o=FL1:_7(i,u,s,t,ts,code=1,status=FAI2,output=o);sptr=lambda s,n,sl,r,a=None,**k:s.process_tool_response(name=n,slot=sl,raw=r,arguments=a,**k);soff=lambda:smod(OFF2);son=lambda:smod('on');pt2m=lambda n=2097152:Aa(AQ,'_AGY_TRANSCRIPT_TAIL_BYTES',n);pmga=lambda n=1<<26:Aa(to,MAGA,n);pflk=lambda f:Aa(to,STLO,f);potk=lambda v=OPTO:penv(EOTK,v);ppid=lambda:penv(EPID,str(hQ()));msub=lambda p=_0:_5(p,RSUB);idlt=lambda:nows()-108000;bhag=lambda s=_A,ts=None,**k:_D(s,ts,Ab(s),**k);bhcx=lambda s,fn=None,ts=None,**k:_Q(s,f'{s}.jsonl'if fn is None or(isinstance(fn,str)and not fn.endswith('.jsonl'))else fn,(fn if isinstance(fn,str)and not fn.endswith('.jsonl')else ts),Ab(s),**k);gmle=lambda c,cs,j:jld(Av(GET,MILE,BH,str(c),BE,cs,env=j).stdout);runp=lambda a,inp=None,cwd=None,env=None,**k:sprc(a,input=inp,text=True,capture_output=True,cwd=cwd,env=env,**k);RTOU=str(ROOT/SCRI/'run_test_outcomes.py');RFFR='refused_failed_response';RFMI='refused_malformed_identity';ONBF='onboard_failed';GEX='https://gov.example.com'
def test_classifier_distinguish():
 f=_y("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0);chk(f,_f,'not_a_test_run','pytest_only_inside_heredoc');h=_y('pytest -xvs -rA -n4 tests/test_bits.py',None,'3 passed in 0.10s\n');chk(h,_j,targets=BX('bits'));c='[test-cache] HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===== 140 passed in 9.80s =====\n'
 assert len(c)>20000
 j=_y(SCD2,None,c);chk(j,_f,reason='test_cache_hit');g=_y(SCD2,None,'[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n');chk(g,_j,passed=140);m=_y('pytest -s tests/test_meta.py',None,'FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n');chk(m,_f,AMOU);n=_y(PYT5,None,'1 failed in 0.20s\n','1',COS1,1000.0);chk(n,BD);b=_y('pytest tests/test_user.py -k logout -q',output=C_15,now=1010.0);chk(b,_j)
 assert b[AW]is None
 d=_y(PYT5,output=C_15,now=1025.0);chk(d,_j)
 assert d[AW]==approx(25.0)
 i=_y(PYT3,None,C_16,'1','sI',2000.0);chk(i,BD,targets=['tests/test_user.py::test_login']);e=_y('pytest tests/test_user.py::test_login[second] -q',None,C_1P,'0','sI',2010.0);chk(e,_j)
 assert e[AW]is None
 k=_y(PYT3,None,C_1P,'0','sI',2022.0)
 assert k[AW]==approx(22.0)
 l=_y(PYT2,None,C_16,'1','sC',3000.0);chk(l,_f,AMCO)
def test_base64_token_file():
 devh(EOTK);e=_TMP/'xdg';g=e/UNIT/SEEN;g.parent.mkdir(parents=True);Ay(g,'UNITARES_OPERATOR_TOKEN=wrong-fallback\n');penv(EXDG,str(e));d=_TMP/'op.tok';Ay(d,'dGVzdA==\n');penv(EOFL,str(d))
 assert gtok()=='dGVzdA=='
 penv(EOFL,str(_TMP/'missing.tok'))
 assert gtok()==''
 for f in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py','pytest --client-secret</dev/null secret_test.py tests/test_auth.py','pytest --client-secret< /dev/null secret_test.py tests/test_auth.py',[PYTE,'--client-secret','2>/dev/null',SETE,'tests/test_auth.py']):
  c=_y(f,None,C_17,'0','sac')
  assert c[AZ]==[]
  assert SETE not in _4(c)
def test_codex_rebind_mid(codex_transcript):
 penv(EOTK,OPSE);_R();_K(codex_transcript,A1('c1',_N('a'),output=OK2));a=[];e=_m(_A,codex_transcript)
 assert rcd0(e,a)==AA
 assert len(a)==1
 _K(codex_transcript,_e(),AY('kcN',_N('mid'),_A,None,None));c='11111111-2222-4333-8444-555555555555';d='agent-11111111-222';_R(_A,None,c,d)
 assert rcd0(e,a,None,c,d)==_L
 assert len(a)==1
 _K(codex_transcript,_e(),A1('c_b',_N('b'),output='5 passed in 0.1s\n'))
 assert rcd0(e,a,None,c,d)==AA
 assert len(a)==2
 assert a[1][_3]==c
 assert a[1][DET][AZ]==BX('b')
def test_agy_stop_hook():
 potk();g,h=_G();_K(h,BA(1,STAR),A4(2,'"pytest tests/test_pre_block.py -q"'),{Ba:3,_Z:SGEN,_U:DONE,CODE:1,Ag:HFL1+C_16},agsy_m(4,'<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'),A4(5,'"pytest tests/test_post_block.py -q"'),{Ba:6,_Z:SGEN,_U:DONE,CODE:0,Ag:hy},agtx(7,'done'));a=_J(_A,g);d,f=Bc(a,deadline=mono()-1.0)
 assert d==[]
 c,_=Bc(a,_A,f,deadline=mono()+5.0)
 assert len(c)==1
 assert c[0][CMD][AZ]==BX('post_block')
def test_agy_high_step():
 potk();j,g=_G();k=j/SYGE/STEP/'502';AG(k);d=k/OUTX;Ay(d,'[test-cache] MISS — running pytest\n'+'line\n'*100+C_9P);_K(g,BA(500,'run tests'),A4(501,'./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'),_P(502,f'{BN}2026-12-25T03:32:10-07:00{DNAT}2026-12-25T03:32:18-07:00\n{HTRL}{d}.\n\nHere is a preview with the middle of the output truncated:\n{BC}truncated preview\n'),A4(503,_N('bg')),_P(504,f'{BN}2026-12-25T03:36:26-07:00{LBGT}{_A}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=RUNN),agtx(505,'waiting for background task'));a=_J(_A,j);e,h=Bc(a,read_bound=4096)
 assert len(e)==1
 assert e[0][CMD][AZ]==BX('spilled')
 assert e[0]['cache_miss']is True
 assert '9 passed in 0.44s'in e[0][OUTP]
 assert f'{_A}/task-504' in h['pending_tasks']
 _R();i,_,_=aclb(a,_A,host=B6)
 assert len(i)==1
 assert i[0][1][_l]==_j
 _K(g,{Ba:506,_Z:SSYS,Ag:f'{SWRP}{OSM}2026-12-25T10:37:14Z sender={_A}/task-504{PFUL}{_A}/task-504{TFIN}Duration: 4s\n{BC}7 passed in 0.30s\n</SYSTEM_MESSAGE>'},agtx(507,'Background tests passed.'));b=to.collect_agy_commands
 def collect_then_expire(*a,**c):c['deadline']=None;return b(*a,**c)
 Aa(to,COAG,collect_then_expire);n,_,f=aclb(a,_A,host=B6,deadline=mono()-1.0)
 assert f is True
 assert n==[]
 Aa(to,COAG,b);c,_,m=aclb(a,_A,host=B6,deadline=mono()+5.0)
 assert m is False
 assert len(c)==1
 assert c[0][1][_l]==_j
 assert c[0][1][PAS2]==7
 assert c[0][1][AZ]==BX('bg')
 _K(g,BA(508,'next'));l,_=Bc(a)
 assert l==[]
def test_helper_budget_timeout():
 assert issubclass(BdgEr,BaseException)
 assert not issubclass(BdgEr,Exception)
def test_post_stop_hook():
 b=[]
 class Handler(hsrv.BaseHTTPRequestHandler):
  def do_POST(a):
   c=int(a.headers.get(COLE,'0'));e=a.rfile.read(c).decode(UT8)
   if a.path=='/v1/harness/outcome':b.append((a.headers.get('X-Unitares-Operator',''),jld(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   a.send_response(200);a.send_header(COTY,APJS);a.send_header(COLE,str(len(d)));a.end_headers();a.wfile.write(d)
  def log_message(a,*b):return
 c=hsrv.HTTPServer((C_13,0),Handler);l=c.server_address[1];i=BF.Thread(target=c.serve_forever,daemon=True);i.start()
 try:
  k=Ao();AG(k.parent);BI(k,{_F:_0,_2:_1,BY:2,KSL:_A});f=cxp(QJS);_K(f,cmta(_A),_e(),A1('kdp',_N('e2e'),output='6 passed in 0.22s\n'));j=_4({'hook_event_name':'Stop',Af:_A,'last_assistant_message':'All tests green.',TRPA:str(f)});d={PATH:hJ.get(PATH,USBI),HOME:_ST,'PWD':_ST,UNSE:f'http://127.0.0.1:{l}',EOTK:'e2e-op-token',EMOD:'on',UNCH:str(_TMP/CHLO)};e=AR(HSTP,j,_TMP,d,_V,False)
  assert e.returncode==0
  assert e.stdout.strip()=='{}'
  assert len(b)==1
  h,a=b[0]
  assert h=='e2e-op-token'
  assert a[_3]==_0
  assert a[Af]==_1
  assert a[OTYP]==_j
  assert a['verification_source']=='external_signal'
  assert a[DET][PAS2]==6
  assert a[DET]['runner']==PYTE
  assert a[DET][AZ]==BX('e2e')
 finally:c.shutdown();c.server_close()
def test_classifier_coverage_fl():
 for g in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py','pytest --cov --client-secret secret_test.py tests/test_ok.py','pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
  v=_y(g,None,C_17,'0','sV')
  assert v[AZ]==[]
 f=_y('pytest --cov -q tests/test_cov_ok.py',None,'2 passed in 0.05s\n','0','sT');chk(f,_j,targets=BX('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp pytest tests/test_a.py','export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py','/tmp/pytest tests/test_a.py','/tmp/bin/pytest tests/test_a.py','./pytest tests/test_a.py','./scratch/test-cache.sh --quick','bash /tmp/test-cache.sh --quick'):
  a=_y(k,None,'[test-cache] MISS\n3 passed in 0.05s\n','0','sK')
  assert a[_l]==_f
  assert a[KIND]==AMCO
 e=_y('./.venv/bin/pytest tests/test_trusted.py -q',None,'3 passed in 0.05s\n','0','sK');chk(e,_j,targets=BX('trusted'));d=_y(PYT4,WORE,'1 failed, 1 passed in 0.10s\n','1','sH',5000.0);chk(d,BD)
 for j,i in((_N('b'),WORE),(PYT4,'/workspace/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',WORE),('pytest --lf tests/test_a.py tests/test_b.py -q',WORE),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',WORE),('pytest -qx tests/test_a.py tests/test_b.py',WORE)):
  c=_y(j,i,C_2P,'0','sH',5015.0)
  assert c[_l]==_j
  assert c[AW]is None
 b=_y('pytest tests/test_b.py tests/test_a.py -q',WORE,C_2P,'0','sH',5030.0);chk(b,_j)
 assert b[AW]==approx(30.0)
def test_agy_spilled_output():
 potk();i,f=_G();h=i/SYGE/STEP/'12';AG(h);b=h/OUTX;Ay(b,BC+'test line\n'*40+C_9P);_K(f,BA(8,'pi'),A4(9,_N('zaQ')),_P(10,'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+HFL1+C_16),*BK(11,CAMC,{SER3:UNGO,TOO3:TUT,'Arguments':At(BZ,_5())},None,_Y()),A4(13,_N('zaO')),_P(14,f'{BN}2026-12-25T10:00:05Z{DNAT}2026-12-25T10:00:09Z\n{HTRL}{b}.\n\nHere is a preview with the middle of the output truncated:\n{BC}preview head\n<truncated>\n===== 9 passed in 0.44s =====\n'),agpl(15,_B(AGID,{}),_B(AM,_5()),_B(CAMC,{SER3:'other-server',TOO3:BZ})),_P(16,{OK:True,_3:_0,_2:_1}),_P(17,{OK:True,REF:True,_U:'duplicate_mint_refused'}),_P(18,'{"ok": true}'));c=Aq(_A,i,'/workspace/proj');_R();a=[];j=A6(c,_A,a)
 assert j==AA
 assert len(a)==1
 assert a[0][OTYP]==_j
 assert a[0][DET][PAS2]==9
 assert a[0][DET][AZ]==BX('zaO')
 _K(f,A4(19,_N('zbv')));e='22222222-3333-4444-8555-666666666666';d='agent-22222222-333';_R(_A,None,e,d)
 assert A6(c,_A,a,None,e,d)==_L
 _K(f,_P(20,hy))
 assert A6(c,_A,a,None,e,d)==_L
 assert len(a)==1
def test_workspace_and_home():
 i=_MP;sevk(i,EOTK,OPSE);b=dtnow(UTC);l=b.strftime(B5);o=A3(b,60);h=(b+sdt(10)).strftime(B5);B=(b+sdt(25)).strftime(B5);n=(b+sdt(40)).strftime(B5);k=_TMP/'forged-ws';j=hslp(k);AG(j.parent);BI(j,{_F:_0,_2:_1,KSL:_A,B4:HABA});sevk(i,'PWD',str(k));g=Ao();AG(g.parent);BI(g,{_F:_0,_2:_1,KSL:_A,BY:2,B4:AGEN,BAT:l,'updated_at':n});e=cxp(QJS);y=fpyt('kk','us','zbg',_A,h);v=AY('kd',_N('za0'),_A,h,None);x=fpyt('kl',TU1,'zc3',_A,o);q=fpyt('km',TU1,'retry',_A,h);_W(e,_A,'us',_e(TU1),y,v,x,q,_7('kn',TU1,'retry',_A,B));c=_m(_A,e);a=[];calls=0
 def flaky_sender(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:a.append(d);return True
  return False
 z=rcd0(c,None,flaky_sender)
 assert z==PART
 assert len(a)==1
 assert a[0][OTYP]==BD
 assert a[0][DET][AZ]==BX('retry')
 assert rcd0(c,None,lambda _u,_t,_b:False)==BT
 C=BP()/ANAL/CI;H=[jld(ab)for ab in Az(C).splitlines()];p=[r for r in H if r[KIND]==BT]
 assert len(p)==1
 _K(e,_e('uK'));A=rcd0(c,a)
 assert A==AA
 assert len(a)==2
 assert a[1][OTYP]==_j
 assert a[1][DET][AZ]==BX('retry')
 assert a[1][DET][AW]==approx(15.0)
 f='33333333-4444-4555-8666-777777777777';d='agent-33333333-444'
 assert rcd0(c,a,None,f,d)==STAL
 u=(b+sdt(50)).strftime(B5);BI(g,{_F:f,_2:d,KSL:_A,BY:2,B4:AGEN,BAT:u})
 assert rcd0(c,a,None,f,d)==_L
 m=_7('kr','uK','zcd');_K(e,m,A1('kt',_N('zbw')))
 assert rcd0(c,a,None,f,d)==_L
 assert len(a)==2
def test_interpreter_path_valid():
 potk()
 for z in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest','python3 -mhttp.server -m pytest'):
  v=_y(z,slot='s8')
  assert v[_l]==_f
 for u in('python3 -mpytest tests/test_real.py -q','python3 -Bum pytest tests/test_real.py -q'):
  l=_y(u,WS,OK2,'0','s8')
  assert l[_l]==_j
  assert l[AZ]==BX('real')
 _y(_N('full'),WS,FL1,'1','st',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
  m=_y(r,WS,OK1,'0','st',1010.0)
  assert m[_l]==_j
  assert m[AW]is None
 x,y=_G(_8(STE2));_K(y,{_Z:SUSR,Ag:'test two dirs'},agbp(_B(Ad,rccw(_N('same'),'/project/a'))),agbg('Completed At: 2026-12-25T10:00:00Z\n'+HFL1+FL1),agbp(_B(Ad,rccw(_N('same'),'/project/b'))),agbg('Completed At: 2026-12-25T10:00:10Z\n'+BC+OK1),agbp(_B(Ad,rccw(_N('same'),'/project/a'))),agbg('Completed At: 2026-12-25T10:00:25Z\n'+BC+OK1));e=[];j=agej(_8(STE2),x,['/project']);_R(_8(STE2))
 assert A6(j,_8(STE2),e)==AA
 assert otcs(e)==[BD,_j,_j]
 assert e[1][DET][AW]is None
 assert e[2][DET][AW]==approx(25.0)
 q=datetime(2026,12,25,11,0,0,tzinfo=UTC);g=lambda idx:(q+sdt(idx*5)).strftime(B5);c=_z;p=_Q(c,QJS);_K(p,cmta(c,WS),_e(),AY('ked',_N('cap'),c,g(0),None),A1('kee',_N('cap'),c,g(1)));a=pcdx(p,c)
 assert a[1][DET][AW]==approx(5.0)
 i=cxp(RJS);_R();n=[cmta(_A,WS),_e(),AY('kE',_N('cap'),_A,g(0),None)]
 for k in range(1,9):n.append(A1(f'cap-{k}-pass',_N('cap'),_A,g(k)))
 _K(i,*n);h=[];f=_m(_A,i)
 assert rcd0(f,h)=='sent_capped'
 assert len(h)==8
 assert all((d[DET][AW]is None for d in h))
 _K(i,A1('kcO',_N('tmo')),A1('kbH',_N('perm')))
 assert rcd0(f,None,lambda _u,_t,_b:TMO)==BT
 o=[]
 assert rcd0(f,None,lambda _u,_t,b:(o.append(b[DET][AZ]),PFAL)[1])==BT
 assert o==tpys('perm')
 assert rcd0(f,None,lambda _u,_t,_b:'ok')==_L
def test_agy_multicall_planner():
 import http.client;ienv();e=_z;v,B=_G(e);f=dtnow(UTC);y=A3(f,30);a=A3(f,20);g=A3(f,10);_K(B,BA(1,'pU'),A4(2,_N('za6')),_P(3,f'Completed At: {y}\n{HFL1}1 failed in 0.1s\n'),*_X(4,_5(),None,f'Completed At: {a}\n'+_4(_Y())),*BK(6,Ad,rccw('python3 -mpytest tests/test_after_bind.py -q',WS),None,f'Completed At: {g}\n{BC}4 passed in 0.1s\n'));m=Aq(e,v,_ST);Am(m,e,ROK);i=_g(m,e,B6)
 assert len(i)==1
 assert i[0][OTYP]==_j
 assert i[0][DET][AZ]==BX('after_bind')
 j=ma1();u,o=_G(j);_K(o,{_Z:SUSR,Ag:'multi'},agbp(_B(Ad,rcin('pytest tests/test_mc.py')),_B(Ad,rcin('cat last-run.log'))),agbg(BC+'3 passed in 0.3s\n'));I,_=Bc(_J(j,u),j)
 assert I==[]
 for J in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 pytest tests/test_real.py','/tmp/uv run pytest tests/test_real.py',['/tmp/bash','-c',_N('real')]):
  A=_y(J,slot='sN')
  assert A[_l]==_f
  assert A[KIND]==AMCO
 r=_y("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",None,FL1,'1','sL');chk(r,_f,REST);_y('./scripts/dev/test-cache.sh --full',WS,'[test-cache] MISS\n1 failed in 0.1s\n','1','s0',2000.0);p=_y(SCDE,WS,TECA,'0','s0',2010.0)
 assert p[AW]is None
 _y(PYTE,WS,FL1,'1','s2',2000.0);n=_y(PYO,WS,OK1,'0','s2',2010.0)
 assert n[AW]is None
 b=A2;h=Ao(b);AG(h.parent);BI(h,{_F:_0,_2:_1,KSL:b,BY:2,BIIN:'inc-1',RESE:1,BAT:y});c=cxp(QJS);_W(c,b,TUA,A1('kcP','python3 -mpytest tests/test_mpytest.py -q',b,a,output=OK2));l=[jld(x)for x in Az(c).splitlines()];l[-1][PAY][KTRN]=TUA;Ay(c,jnl((_4(x)for x in l))+STR);d=[];k=_m(b,c)
 assert _S(k,b,d)==AA
 assert len(d)==1
 assert d[0][DET][AZ]==BX('mpytest')
 q=f.strftime(B5);BI(h,{_F:_0,_2:_1,KSL:b,BY:2,BIIN:'inc-2',RESE:2,BAT:q});_K(c,_7('kX',TUA,'zbI',b,g))
 assert _S(k,b,d)==_L
 assert len(d)==1
 assert not psnd(http.client.RemoteDisconnected('closed'))
 assert not psnd(ConnectionResetError('reset'))
 assert psnd(ConnectionRefusedError(REF))
def test_onboard_helper_orchest():
 g=_MP;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;sevh(_TMP,g);v=[]
 for ac,ca,of in(({OK:True,_F:_0,_2:_1,Ax:True,B4:HABA},'',False),({OK:True,_F:_0,_2:AGT2,Ax:False,B4:ORRE},AGT2,True)):
  v.clear();ro=monb('oh-slot',lambda _u,_b,_t,_a=None:{BL:AI(ac)},client_session_id=ca,orchestrated=of,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:v.append(dict(data)))
  assert ro[_U]=='ok'
  assert len(v)==1
  assert BAT not in v[0]
 b=_z;u=hslp(_TMP/'ws',b);e=Ao(b);j=dtnow(UTC);I=A3(j,60);t5=A3(j,45);l=cxp(QJS);_W(l,b,TPR,_7('kef',TPR,'proof',b,t5,OK2));f=_m(b,l);c=_g(f,b,_V,STAL)
 for bc in({_F:_0,_2:_1,KSL:b,BY:2,AB:True},{_F:_0,_2:_1,KSL:b,BY:1},{_F:_0,_2:'c-K',KSL:b,BY:2},{_F:_0,_2:_1,BY:2}):
  a(u,bc,home_path=e);chmod(e,384)
  assert _S(f,b,c)==STAL
 d(u,home_path=e)
 assert _S(f,b,c)==STAL
 assert c==[]
 a(u,{_F:_0,_2:_1,KSL:b,BY:2,BAT:I},home_path=e);chmod(e,384)
 assert _S(f,b,c)==AA
 assert len(c)==1
 tf=A3(j,30);N=A3(j,10);_K(l,fpyt('kfs',TPR,'res',b,tf))
 assert _S(f,b,c)==AA
 a(u,{_F:_0,_2:_1,KSL:b,BY:2,BAT:I,BIIN:'new-inc-from-readonly-identity',RESE:9},home_path=e);chmod(e,384);_K(l,_7('kft',TPR,'res',b,N))
 assert _S(f,b,c)==AA
 assert len(c)==3
 assert c[2][DET][AW]==approx(20.0)
 _K(l,fpyt('kak',TPR,'res',b,N))
 assert _S(f,b,c)==AA
 t4=j.strftime(B5);t6=(j+sdt(12)).strftime(B5);a(u,{_F:_0,_2:_1,KSL:b,BY:2,BAT:t4},home_path=e);chmod(e,384)
 assert _S(f,b,c)==_L
 _K(l,_e('ue'),_7('ku','ue','res',b,t6))
 assert _S(f,b,c)==AA
 assert c[-1][DET][AW]is None
 y=ma1();db,dt=magh(_TMP,g,y);du='99999999-8888-4777-8666-555555555555';_K(dt,BA(1,'pc'),*_X(2,_5(),None,f'Completed At: {I}\n'+_4(_Y())),*BK(4,Ad,rccw(_N('zb8'),WS),None,f'Completed At: {tf}\n{BC}5 passed in 0.1s\n'),*_X(6,_5(),None,f'Completed At: {N}\n'+_4(_Y(du,'c-2'))),A4(8,_N('za7')),_P(9,f'Completed At: {t4}\n{BC}3 passed in 0.1s\n'));dp=Aq(y,db,_ST);Am(dp,y,ROK);Z=_g(dp,y,B6)
 assert len(Z)==1
 assert Z[0][DET][AZ]==BX('zb8')
 for up in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/python3 -m pytest tests/test_a.py','cd /tmp/demo && .venv/bin/pytest tests/test_a.py','cd /tmp/demo && ./scripts/dev/test-cache.sh --quick','pushd sub && .venv/bin/pytest tests/test_a.py','/other/repo/scripts/dev/test-cache.sh --quick'):
  vu=_y(up,WS,TECA,'0','sA')
  assert vu[_l]==_f
  assert vu[KIND]==AMCO
 for B in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/pytest tests/test_a.py -q','/workspace/.venv/bin/pytest tests/test_a.py -q','/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
  ae=_y(B,WS,TECA,'0','sA')
  assert ae[_l]==_j
 f3=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));f1=f3+' tests/test_f32.py';clfh(f'pytest {f1} -q',_TMP,WS,'1 failed, 32 passed in 0.2s\n','1','sr',3000.0);vo=clfh(f'pytest {f3} -q',_TMP,WS,'32 passed in 0.2s\n',slot='sr',now=3015.0)
 assert vo[AW]is None
 oc="pytest tests/test_ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1 passed in 0.01s'";O=_y(oc,WS,C_12,'0','sD');chk(O,_f,AMCO,targets=[])
 def _raise_http(code):
  def _inner(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
  return _inner
 for code,e0 in((429,RTRY),(503,RTRY),(401,PFAL),(403,PFAL),(404,PFAL),(422,PFAL),(500,E5XX),(502,E5XX)):
  satr(g,to,AUSA,_raise_http(code))
  assert to.post_harness_outcome_detailed(HTLO,'tok',{'a':1})==e0
 tt=tf;p=N;r=A2;t7=_Q(r,RJS);cr=fpyt('kd7','t1',PHAN,r,tt);_W(t7,r,'t1',cr,_7('keg','t1',PHAN,r,p));cp=pcdx(t7,r)
 assert cp[1][DET][AW]==approx(20.0)
 h=AN;q=_Q(h,SJS);fr=fpyt('kcy','t1',PHAN,h,tt);_W(q,h,'t1',fr,_7('kcQ','t1',PHAN,h,p));t8=_m(h,q);A=[]
 assert _S(t8,h,None,lambda _u,_t,_b:TMO)==BT
 assert _S(t8,h,A)==AA
 assert len(A)==1
 assert A[0][OTYP]==_j
 assert A[0][DET][AW]is None
 m=B3;_R(m);bb,bt=magh(_TMP,g,m);_K(bt,BA(1,'pv'),agpl(2,_B(Ad,rcin(_N('b1'))),_B(Ad,rcin(_N('b2')))),_P(3,AP),_P(4,BC+OK2));U=agdv(m,bb);Q=to.classify_test_command;rm=mono;P=rm()+30.0;classify_calls=0
 def classify_then_expire(**kwargs):
  nonlocal classify_calls;classify_calls+=1;res=Q(**kwargs)
  if classify_calls==1:g.setattr(iF,MONO,lambda:P+100.0)
  return res
 satr(g,to,CLTE,classify_then_expire);n,_,hb=aclb(U,m,host=B6,deadline=P);satr(g,to,CLTE,Q);satr(g,iF,MONO,rm)
 assert hb is True
 assert len(n)==1
 assert n[0][1][AZ]==BX('b1')
 o,_,h2=aclb(U,m,host=B6,deadline=mono()+30.0)
 assert h2 is False
 assert len(o)==1
 assert o[0][1][AZ]==BX('b2')
def test_uv_pytest_wrappers():
 ienv();g=dtnow(UTC);y=A3(g,60);k=A3(g,40);m=A3(g,20);d=A3(g,5)
 for B in('uv run --with pytest python report.py','uv run --python /tmp/x/python pytest tests/test_a.py','uv run --unknown-flag pytest tests/test_a.py','uv run --env-file .env pytest tests/test_a.py','cd /tmp/demo && bash test-cache.sh --quick','bash test-cache.sh --quick','./.venv/bin/scratch/pytest tests/test_a.py','/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
  I=_y(B,WS,TECA,'0','s5')
  assert I[_l]==_f
 q=_y('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',WS,OK3,'0','s5');chk(q,_j,targets=BX('uv_ok'));_y('pytest --runxfail tests/test_xf.py -q',WS,'1 failed, 1 passed in 0.1s\n','1','s3',1000.0);A=_y(_N('xf'),WS,'1 passed, 1 xfailed in 0.1s\n','0','s3',1010.0)
 assert A[AW]is None
 _y('DB=postgres pytest tests/test_db.py -q',WS,FL1,'1','sR',1000.0);r=_y('DB=sqlite pytest tests/test_db.py -q',WS,OK1,'0','sR',1010.0)
 assert r[AW]is None
 _y('K=login; pytest tests/test_u.py -k $K',WS,FL1,'1','sS',1000.0);u=_y('K=logout; pytest tests/test_u.py -k $K',WS,OK1,'0','sS',1010.0)
 assert u[AW]is None
 a=_y('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',WS,slot='sE');chk(a,_j,targets=['tests/test_priv.py::test_ok']);b=_z;h='77777777-6666-4555-8444-333333333333';n='agent-77777777-666';l=_Q(b,QJS,y);_W(l,b,TU1,_7('a-1',TU1,'a1',b,k));p=_m(b,l);f=_g(p,b,_V);Aw(f,'a1');o=_7(LAST,'uK','zaF',b,d);_K(l,_e('uK',k),BG({_Z:ESTR,KTH:b,KTRN:'uK',KIT:{'id':LAST,_Z:ICMD,CMD:_N('zaF')}},k),css(b,'uK',_5(_0,RCMP),_4(_Y(h,n)),m),o,_7('kg','uK','zaL',b,d,OK2));_R(b,m,h,n)
 assert _S(p,b,f,None,h,n)==AA
 assert len(f)==2
 assert f[1][_3]==h
 assert f[1][DET][AZ]==BX('zaL')
 c=A2;x,i=_G(c);_R(c,m);_K(i,BA(1,STAR),A4(2,_N('zW')),_P(3,AP,k),A4(4,_N('zbx')),_P(5,AP),A4(6,_N('zG')),{Ba:7,_Z:SGEN,_U:DONE,CRA2:d,COAT:d,Ag:BC+'4 passed in 0.1s\n'});j=agdj(c,x);e=[]
 assert A6(j,c,None,lambda _u,_t,_b:RTRY)==BT
 _K(i,agsy_m(8,SYME),agtx(9,'fixed'))
 assert A6(j,c,e)==AA
 Aw(e,'zG');v='66666666-5555-4444-8333-222222222222';_K(i,BA(10,'pD'),*_X(11,_5(_0,RCMP),None,{OK:True,_3:v,_2:'c-W',Ax:True,LIST:RECO},d),A4(13,_N('zaR')),_P(14,AP,d))
 assert A6(j,c,e)==_L
 _K(i,BA(15,'po'),A4(16,_N('zaS')),_P(17,AP,d))
 assert A6(j,c,e)==_L
 assert len(e)==1
def test_cli_entrypoint_idempot():
 b=_TMP;f=_MP;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;sevh(b,f);j=dtnow(UTC);t0=A3(j,60);y=A3(j,40);W=A3(j,20);i=A3(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=_z;v=bcph(b,h,QJS);l=_7('kcz','uX','zcM',h);_W(v,h,'uX',l,_7('kcR','uX','zcN',h));A=_m(h,v);o=cmet;x=mono;I=x();extract_cnt=0
 def slow_extract(*args,**kwargs):
  nonlocal extract_cnt;extract_cnt+=1;res=o(*args,**kwargs)
  if extract_cnt==1:f.setattr(iF,MONO,lambda:I+iO+0.05)
  return res
 satr(f,to,EXCO,slow_extract);satr(f,sys,'argv',[TEOU,HOST,_V,'--uuid',_0,CLSE,_1,BE,h]);satr(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:A})());satr(f,to,'post_harness_outcome_detailed',oks)
 assert to._cli()==0
 satr(f,to,EXCO,o);satr(f,iF,MONO,x);r=Ai(b,h,_V)
 assert r.exists()
 assert rjs(r)[BU]>0
 vw=clfh(['env','bash','-c',PYT2],b,WS,FL1,'1','sB');chk(vw,_f,AMCO);clfh('pytest -k login -k logout tests/test_sel.py -q',b,WS,FL1,'1','sJ',5000.0);Z=clfh('pytest -k logout -k login tests/test_sel.py -q',b,WS,OK1,'0','sJ',5015.0)
 assert Z[AW]is None
 e=ma1();p=hslp(b/'ws',e);k=hslp(b,e);a(p,{_F:_0,_2:AGCU,KSL:e,BY:2},home_path=k);chmod(k,384);u=cxph(b,RJS);V=_7('kaH','t1','zbP',e);N=_7('kaI','t1','zbQ',e);_W(u,e,'t1',cmcf(e,'t1',TBS,_I('c-T'),_4(idrs(_0,'c-T'))),BG({_Z:'mcp_tool_call_end',KTH:'foreign-thread-999','invocation':{SERV:UNGO,A5:TBS,ARG:_I(AGCU)},BL:{'Ok':_4(idrs(_0,AGCU))}}),V,cmcf(e,'t1',TBS,_I(AGCU),_4(idrs(_0,AGCU))),N,_7('kaX','t1','zbT',e));P=_m(e,u);n=[]
 def clear_cache_after_first_post(a,b,d,timeout=2.0):n.append(d);c(p,home_path=k);return'ok'
 assert rcxh(P,e,b,None,clear_cache_after_first_post,_0,AGCU)==PART
 Aw(n,'zbQ');g=A2;B,L=magh(b,f,g);wslh(b,g,W);U='44444444-3333-4222-8111-000000000000';_K(L,BA(1,'test'),A4(2,_N('zN')),_P(3,f'{BN}{y}\n{BC}Completed At: {i}\n1 passed in 0.1s\n'),A4(4,_N('zby')),_P(5,f'{BN}{y}{LBGT}{g}/task-5\n',status=RUNN),{Ba:6,_Z:SSYS,Ag:f'{OSM}{i} sender={g}/task-5{PHIG}{g}/task-5{TFIN}{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},A4(7,_N('z3')),agcg(8,i,OK3),*_X(9,_5(),None,f'Completed At: {i}\n'+_4(_Y(U,'c-J'))),A4(11,_N('za8')),_P(12,f'Completed At: {i}\n{BC}2 passed in 0.1s\n'));q=agdj(g,B);m=[]
 assert ragh(q,g,b,None,lambda _u,_t,_b:RTRY)==BT
 assert ragh(q,g,b,m)==AA
 Aw(m,'z3')
def test_agy_untrusted_workspac():
 ienv();h=utcn();R=h-sdt(60);a=h-sdt(40);x=h-sdt(20);o=h-sdt(5);A=R.strftime(B5);q=a.strftime(B5);d=x.strftime(B5);B=o.strftime(B5);T=int(a.timestamp()*1000);e=int(x.timestamp()*1000);f=int(o.timestamp()*1000);j=_z;_R(j,A);m=_TMP/'workspace'/'crafted-rollout.jsonl';_W(m,j,'t1',A1('u-1',_N('fake'),j,d))
 assert Ap(m,j,sender=oks)=='skip_no_transcript'
 c=ma1();I=_Q(c,QJS,d);_K(I,cmta(c,WOR3),_e('ug'),BG(ctev(c,'ug',e,f,citm('kaG',[BIZS,'-lc','.venv/bin/pytest tests/test_tmp_trojan.py -q'],0,OK1,'file:///tmp/demo')),B),BG(ctev(c,'ug',e,f,citm('kbn',[BIZS,'-lc',SCDE],0,TECA,'relative/subpath')),B),BG(ctev(c,'ug',T,f,citm('kc',[BIZS,'-lc',_N('zbD')],0,OK1,FIW2)),B),BG(ctev(c,'ug',e,e,citm('kab',[BIZS,'-lc',VEBI],1,FL1,FIW2,FAI2)),d),BG(ctev(c,'ug',e+5000,f,citm('kac',[BIZS,'-lc',VEBI],0,OK1,FIW2)),B));n=pcdx(I,c)
 assert [(p[OTYP],p[DET][AZ])for p in n]==[(BD,BX('real_uri')),(_j,BX('real_uri'))]
 assert n[1][DET][AW]==approx((f-e)/1000.0)
 b=A2;i=_Q(b,RJS,A);y=_O('99999999');_W(i,b,'ur',cri(q,{_Z:MCTO,CAID:'ka',SERV:UNGO,A5:BZ,ARG:_5()}));l=_m(b,i);k=_g(l,b,_V,_L);_K(i,mout(d,'ka',_Y(y,AGFO)),cbs(b,'ur',_I(),_4({BND:False,RERE:True,_U:RERE,_3:_0,_2:_1}),d),_7('ki','ur','zcX',b,B))
 assert _S(l,b,k)==_L
 assert k==[]
 J=cxp(SJS);_W(J,b,TRO,_7('kY',TRO,'zag',b,B));repl(J,i)
 assert _S(l,b,k)==_L
 assert k==[]
 g=AN;L,N=_G(g);_R(g,d);_K(N,BA(1,STAR),A4(2,_N('zD')),agcg(3,q,end_ts=B),*_X(4,_5(),None,f'{BN}{B}{DNAT}{B}\n'+_4(_Y(y,AGF))),*agbs(6,_I(),None,f'{BN}{B}{DNAT}{B}\n'+_4({BND:False,RERE:True,_3:_0,_2:_1})),A4(8,_N('zO')),agcg(9,B));M=_g(Aq(g,L,FIWO),g,B6,_L)
 assert M==[]
 u=_y('> tests/test_empty.py; pytest tests/test_empty.py -q',WS,C_12,'0','si');chk(u,_f,REST);W=_y('pytest tests/test_ind.py -q # induced check',WS,C_12,'0','sj');chk(W,_f,'induced')
 for P,Q,r in(('pytest --strict-markers tests/test_sm.py -q',_N('sm'),'codex:r13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q','pytest -pno:pytest_asyncio tests/test_pl.py -q','codex:r13:pl'),('pytest --import-mode=importlib tests/test_im.py -q','pytest --import-mode=prepend tests/test_im.py -q','codex:r13:im')):
  _y(P,WS,FL1,'1',r,7000.0);v=_y(Q,WS,OK1,'0',r,7010.0)
  assert v[_l]==_j
  assert v[AW]is None
def test_codex_and_agy():
 ienv();i=utcn();td=i-sdt(60);t7=i-sdt(45);t9=i-sdt(30);q=i-sdt(15);g=i-sdt(5);v=td.strftime(B5);t8=t7.strftime(B5);B=t9.strftime(B5);e=q.strftime(B5);l=g.strftime(B5);tm=int(t7.timestamp()*1000);f=int(t9.timestamp()*1000);m=int(q.timestamp()*1000);j=int(g.timestamp()*1000);A=_O('88888888');b=_z;y=_Q(b,QJS,v);_W(y,b,UAZ,BG(ctev(b,UAZ,tm,tm,citm('kM',_N('zbh'),0,OK1,FIWO)),t8),BG({_Z:EDON,KTH:b,KTRN:UAZ,COA2:f,KIT:mitm(BZ,_5(),_4(_Y(A,'agent-b')))},B),BG({_Z:EDON,KTH:b,KTRN:UAZ,COA2:m,KIT:mitm(TBS,_I(),_4(idrs()))},e),BG(ctev(b,UAZ,f+1000,j,citm('kN',_N('zbC'),0,OK1,FIWO)),l),BG(ctev(b,UAZ,m,j,citm('kf',_N('zab'),0,OK1,FIWO)),l));up=ckct(y,b,'zbh','zab');d=ma1();k=cxp(RJS);_W(k,d,'uaN',Al('x'*2048),BG({_Z:EDON,KTH:d,KTRN:'uaN',COA2:f,KIT:mitm(BZ,_5(),_4(_Y(A,'agent-b')))},B));s5=ckcx(k,d,read_bound=1024);_K(k,_e('uC'),_7('kF','uC','zbm',d,e));it,s6=ccdx(str(k),d,s5,True,_TMP)
 assert it==[]
 assert s6[AC]is True
 p=A2;R,T=_G(p);I=R/SYGE/STEP/'2'/OUTX;AG(I.parent);A8(I,_4({BND:False,RERE:True,_3:_0,_2:_1})+STR);chmod(I,384);_K(T,BA(1,'pI'),*agbs(2,_I(),None,f'Completed At: {B}\n{HTRL}{I}\n'));x=AG(_TMP/'sp-ws');Am(Aq(p,R,str(x)),x,p,RNON)
 assert aobr({_U:DONE,Ag:f'Completed At: {B}\n{HTRL}{I}\n'},str(T))is None
 o=AN;_R(o,v);ab,at=_G(o);_K(at,{_Z:SUSR,Ag:'stepless multi onboard'},agbp(_B(AM,_5()),_B(Ad,rccw('echo hi',WS))),agbg(f'{BN}{B}{DNAT}{B}\n'+_4(_Y(A,AGF))),agbp(_B(Ad,rccw(_N('zQ'),WS))),agbg(agot(e)));cka0(ab,o);h=B3;_R(h,v);rb,c=_G(h);_K(c,BA(1,'paa'),BS(2,Ad,rccw(_N('zbZ'),WS)),agcg(3,B,OK2));n=agdj(h,rb);J=_g(n,h,B6)
 assert len(J)==1
 r=c.parent/TRJS;r.write_bytes(c.read_bytes());chmod(r,384);oi=c.stat().st_ino;repl(r,c)
 assert c.stat().st_ino!=oi
 assert A6(n,h,J)==_L
 assert len(J)==1
 for bt,bc in(('.venv/bin/pytest tests/test_a.py','/private/var/folders/ab/cd/T/demo'),(SCDE,'/private/var/tmp/demo'),('cd /tmp/demo && python3 -m pytest tests/test_a.py',WS),('cd /private/var/folders/xy/z && pytest tests/test_a.py',WS),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",WS)):
  vb=_y(bt,bc,TECA,'0','sO')
  assert vb[_l]==_f
 for ne in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',"PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
  N=_y(ne,WS,C_1E,'2','sU')
  assert N[_l]==_f
  assert N[KIND]=='no_run'
 W=AG(_TMP/'sc-restore-ws');M='r14-restore-slot';u=hslp(W,M);AG(u.parent);a='2026-12-20T00:00:00+00:00';BI(u,{_F:_0,_2:_1,KSL:M,BY:2,AB:True,PRSN:SERE,BAT:a});r0=runp([PYEX,'-I',str(ROOT/SCRI/SECA),SET,AK,BH,str(W),BE,M,MERG,STAM,FJS,_4({_F:_0,_2:_1,AB:False})],env=Ah(),check=True)
 assert r0.returncode==0
 rd=rjs(u)
 assert rd[BAT]!=a
 P=AG(_TMP/'poison-py');Q=_TMP/'pythonpath_hijacked';(P/'_http_auth.py').write_text(f"from pathlib import Path\nPath({str(Q)!r}).write_text('pwn')\n",encoding=UT8);ip=runp(['python3','-I',str(ROOT/SCRI/TEOU),HOST,_V,'--uuid',_0,CLSE,_1,BE,'iso-slot'],env={PATH:hJ.get(PATH,'/usr/bin:/bin'),HOME:_ST,'PYTHONPATH':str(P),EOTK:OPTO},inp='{}',check=False)
 assert ip.returncode==0
 assert not Q.exists()
def test_foreign_bind_session():
 ienv();f=utcn();u=f-sdt(60);S=f-sdt(40);T=f-sdt(20);U=f-sdt(5);ti=u.strftime(B5);I=S.strftime(B5);g=T.strftime(B5);B=U.strftime(B5);b='77777777-2222-4333-8444-555555555555';c=_z;o=_Q(c,QJS,ti);A=_7('kcA','uaB','zA',c,g);_W(o,c,'uaB',cbs(c,'uaB',{_3:b,_2:'c-g'},_4(AJ(b)),I),A,cbs(c,'uaB',{_3:_0,_2:_1},_4(AJ()),g),_7('kcS','uaB','zx',c,B,OK2));bp=ckct(o,c,'zx');e=ma1();n=_Q(e,RJS,g,{B4:HABA});y=_7('kbp','uaP','zJ',e,I);_W(n,e,'uaP',y,_7('kbI','uaP','z4',e,B));hp=ckct(n,e,'z4');h=A2;m=cxp(SJS);_W(m,h,'uaQ',Al('m'*4096),_7('kfL','uaQ','zad',h,B,OK3));k,M=As(m,h,1024)
 assert M[AC]is False
 assert len(k)==1
 assert k[0][CMD][AZ]==BX('zad')
 l=AN;P,J=_G(l);_K(J,BA(1,PAO),*_X(2,_5(),None,f'Completed At: {I}\n'+_4(_Y(b,AGF))),agtx(4,'x'*4096),BA(5,TU2),*BK(6,Ad,rccw(_N('zo'),WS),None,f'Completed At: {B}\n{BC}1 passed in 0.1s\n'));v,N=Aj(P,l,None,1500)
 assert N[AC]is True
 assert v==[]
 d=B3;R,p=_G(d);_R(d);_K(p,BA(1,'pZ'),*BK(2,Ad,rccw(_N('zb0'),WS),None,AP));j=agdv(d,R);O,_,_=aclb(j,d,host=B6)
 assert len(O)==1
 _K(p,*BK(4,Ad,rccw(_N('zal'),WS),None,AP));_R(d,None,b,AGNE);a,_,_=aclb(j,d,host=B6,u=b,c=AGNE,deadline=0.0)
 assert a==[]
 i,_,_=aclb(j,d,host=B6,u=b,c=AGNE,deadline=mono()+30.0)
 assert i==[]
 r=_4({OK:True,_U:'ok',RWG:{_U:RERE,_3:b,_2:'cb'}})
 assert AT(r)is None
 assert AE(r)is None
 q,_=A0([({_F:b,_2:'agent-new','_is_new':True},{A5:BZ,PID:_0,SPWN:RCMP})],{_F:_0,_2:_1,BAT:C_24,BY:2,KSL:_A})
 assert q is not None
 assert BAT not in q
 for Q in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','(cd /tmp && pytest tests/test_a.py)','cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py','cd /tm*/demo && python3 -m pytest tests/test_a.py','cd /tm*/demo && .venv/bin/pytest tests/test_a.py','pytest --something-unrecognized tests/test_a.py','python3 -m pytest --something-unrecognized tests/test_a.py'):
  L=_y(Q,WS,slot='sW')
  assert L[_l]==_f
def test_codex_foreign_cutoff():
 ienv();nd,y,B,q,I=_i(60,40,20,5);j=_O('66666666');f=_z;e=cxp(QJS);_W(e,f,'uY',B2('kcT','shell','{}'),B1('kcT','ok'),Al('a'*3000),_7('kG','uY','zb5',f,q,OK2));r,a=As(e,f,1024)
 assert len(r)==1
 assert r[0][CMD][AZ]==BX('zb5')
 assert a[BU]==e.stat().st_size
 P,S=ccdx(str(e),f,a,True,_TMP,1024)
 assert P==[]
 assert S[BU]==e.stat().st_size
 k=ma1();J=cxp(RJS);_W(J,k,'ual',css(k,'ual',_5(),_4(_Y(j,AGF)),B),Al('b'*3000),_7('kZ','ual','zc0',k,q));ckcx(J,k,read_bound=1024);h=A2;g=cxp(SJS);_W(g,h,'uaO',Al('c'*3000));Q,p=As(g,h,1024,deadline=0.0)
 assert Q==[]
 assert p[BU]==0
 assert p[AC]is False
 _K(g,_e('uaJ'),_7('keh','uaJ','zar',h,I));u,T=ccdx(str(g),h,p,True,_TMP,1024)
 assert T[KINC]is False
 assert len(u)==1
 assert u[0][CMD][AZ]==BX('zar')
 d=AN;v=_Q(d,TJS,None,{B4:HABA});_W(v,d,'uaH',css(d,'uaH',_5(),_4(_Y(j,'c-y')),y),_e('t-cur'),_7('kaY','t-cur','zam',d,I));rp=ckct(v,d,'zam');b=B3;i=_Q(b,UJS);_W(i,b,'t-1')
 assert Ap(i,b,sender=oks)==_L
 _K(i,_e('t-2'),Al('z'*3000),_7('kcU','t-2','zau',b));R,_=ccdx(str(i),b,Ar(b),False,_TMP,1024,target_agent_uuid=j,target_client_session_id=AGB,identity_changed=True)
 assert R==[]
 c=SLA5;o,O=_G(c);l=AG(_TMP/'err-ws');_R(c);m=hslp(l,c);AG(m.parent);BI(m,srec(c));_K(O,BA(1,'pab'),*agbs(2,{_3:_0,_2:'c-5'},None,{_3:_0,ERRO:'session rejected'},status='ERROR'),*agbs(4,{_3:_0,_2:'c-d'},None,{_3:_0,ERRO:'invalid session key'}));rag(Aq(c,o,str(l)),l,c)
 assert rjs(m)[_2]==_1
 n=_8('a6');_R(n,y);L,N=_G(n);A=L/SYGE/STEP/'3'/OUTX;AG(A.parent);A8(A,_4(_Y(j,'c-H'))+STR);chmod(A,384);_K(N,BA(1,'pj'),*_X(2,_5(),None,f'{BN}{B}{DNAT}{B}\n{HTRL}{A}.\n'),BS(4,Ad,rccw(_N('zaa'),WS)),agcg(5,q));cka0(L,n)
 for M in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
  W=_y(M,WS,slot='sG')
  assert W[_l]==_f
 _y('pytest --doctest-modules tests/test_dt.py -q',WS,FL1,'1','s4',9000.0);x=_y(_N('dt'),WS,OK1,'0','s4',9010.0);chk(x,_j)
 assert x[AW]is None
def test_codex_and_agy_2():
 ienv();nd,n,B,i,m=_i(60,40,20,5);e=_O('55555555');b=_z;r=_Q(b,QJS,n);P=_7('kd8','uaC','zae',b,i);_W(r,b,'uaC',cbs(b,'uaC',{_3:e},_4(AJ(e)),B),P,cbs(b,'uaC',{CTOK:'v1.tok-a'},_4(AJ()),i),_7('kei','uaC','zaG',b,m,OK2));np=ckct(r,b,'zaG');l=ma1();_R(l,n);N,I=_G(l);_K(I,BA(1,'pz'),*agbs(2,{_3:e},None,f'{BN}{B}{DNAT}{B}\n'+_4(AJ(e))),BS(4,Ad,rccw(_N('zaV'),WS)),agcg(5,i))
 assert eagh(N,l,sender=oks)==_L
 k=A2;_R(k,n);O,M=_G(k);_K(M,BA(1,'pL'),*_X(2,_5(),None,'',status=RUNN),BS(4,Ad,rccw(_N('z1'),WS)),agcg(5,i));ckax(O,k)
 assert AE(_4({OK:True,'rebound':False,_3:_0}),AGUN)is None
 assert AE(_4({OK:True,RWG:{OK:False,_3:_0}}),AGUN)is None
 f=AE(_4(AJ()),'agent-fb-csid')
 assert f is not None
 assert f['_used_fallback_csid']is True
 R,_=A0([(f,{A5:TBS})],{})
 assert R is None
 x,_=A0([(f,{A5:TBS})],{_F:_0,_2:_1,BY:2,KSL:_A})
 assert x is None
 devh(EPID);a,_=A0([(f,{A5:TBS})],rjsr(_A,_0,_1,''),True)
 assert a is None
 ppid();q=hanc()
 assert q.startswith(f'pid:{os.getpid()}:')
 Q={**f,STBO:C_26};c,_=A0([(Q,{A5:TBS})],rjsr(_A,_0,_1,q,C_24),True)
 assert c is not None
 assert c[_2]=='agent-fb-csid'
 assert c[AB]is False
 assert PRSN not in c
 assert REBI not in c
 assert REHO not in c
 assert REAT not in c
 A=cobm(TUT,{_d:TBS,_2:AGOU,ARG:{_3:e}},UNGO)
 assert A=={A5:TBS,RECS:AGOU}
 v=cobm(TID,{_3:e},UNGO)
 assert v=={A5:TID,RECS:''}
 g=AN;o=cxp(RJS);_W(o,g,'uaj',BG({_Z:ESTR,KTH:g,KTRN:'uaj',KIT:{'id':PRMI,_Z:ICMD,CMD:_N('zbc')}},B),Al('g'*3000),css(g,'uaj',_5(),_4(_Y()),i),_7(PRMI,'uaj','zbc',g,m));h,_=As(o,g,1024)
 assert h==[]
 j=B3;d=cxp(SJS);_W(d,j,'t-c1')
 with d.open('a',encoding=UT8)as J:J.write('{corrupt start_session json line\n')
 _K(d,Al('k'*3000));_,p=As(d,j,1024)
 assert p[KINC]is True
 _K(d,_e('uaU'),_7('kcV','uaU','zK',j,m));L,u=ccdx(str(d),j,p,True,_TMP)
 assert L==[]
 assert u[KINC]is True
 S=_y("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",WS,FL1,'1','su');chk(S,_f)
def test_rejected_identity_resp():
 ienv();l,n,j,B,d=_i(60,40,20,5);i=_O('44444444');k=AE(_4({OK:True,_3:_0,_2:_1,Ax:True,LIST:RECO}))
 assert k is not None
 assert k[LIRE]is True
 h,_=A0([(k,{A5:BZ,PID:i,SPWN:REXP})],{})
 assert h is not None
 assert h[_F]==_0
 assert h[_2]==_1
 assert AE(_4({OK:True,_3:_0,_2:_1,ERRO:FAI2}))is None
 b=_z;p=_Q(b,QJS,n);_W(p,b,'uaZ',cide(b,'uaZ',_5(),_4({OK:True,_3:i,_2:'c-O',IDST:CREA,_h:False}),j),cbs(b,'uaZ',_I('c-i'),_4({OK:True,_3:_0}),B),_7('kal','uaZ','za1',b,d))
 assert Ap(p,b,sender=oks)==_L
 g=ma1();_R(g,n);I,A=_G(g);_K(A,BA(1,'pa'),BS(2,Ad,rccw(_N('zaj'),WS)),agcg(3,j,status='ERROR'),*BR(4,_5(),None,f'{BN}{B}{DNAT}{B}\n'+_4({OK:True,_3:i,_2:'c-E',IDST:CREA,_h:False})),BS(6,Ad,rccw(_N('zak'),WS)),agcg(7,d))
 assert eagh(I,g,sender=oks)==_L
 f=A2;e=cxp(RJS);_W(e,f,'uam')
 with e.open('a',encoding=UT8)as J:J.write('{corrupt start_session row in normal window\n')
 _K(e,_7('kej','uam','zL',f,d));r,v=As(e,f)
 assert r==[]
 assert v[KINC]is True
 c=AN;o=cxp(SJS);u=_7('kO','ua','zbE',c,d);_W(o,c,'ua',css(c,'ua',_5(),_4(_Y()),j),_e('uc'),u,_7('kam','uc','zbR',c,d,OK2));y,_=As(o,c);BQ(y,'zbR')
 for L in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py','cd /tmp && env cd / && python3 -m pytest tests/test_a.py','cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
  M=_y(L,WS,slot='sw')
  assert M[_l]==_f
 for x,a,m in(('pytest --timeout=1 tests/test_to.py -q','pytest --timeout=600 tests/test_to.py -q','codex:r18:to'),(_N('rr'),'pytest --reruns=10 tests/test_rr.py -q','codex:r18:rr')):
  _y(x,WS,FL1,'1',m,9500.0);q=_y(a,WS,OK1,'0',m,9510.0)
  assert q[_l]==_j
  assert q[AW]is None
def test_agy_pre_invocation():
 ienv();nd,ti,q,n=_i(40,20,5);fu=BO('55')
 for uc in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q','export PATH+=:/tmp/x && pytest tests/test_a.py -q','PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q','UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q','UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q',"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && pytest tests/test_a.py -q','./bin/export && pytest tests/test_a.py -q','env set && pytest tests/test_a.py -q'):
  vu=_y(uc,WS,FL1,'1','sM')
  assert vu[_l]==_f
 a=_z;S,d=_D(a);_C(d,PAO);po=d.stat().st_size
 with d.open('a',encoding=UT8)as fh:fh.write('{corrupt foreign start_session before stop block\n')
 _K(d,*_E(2,'zbU','kdq',q),agsy_m(4,'<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'),{Ba:5,_Z:SPLN,RESP:'done'});s4={BY:SVER,INOD:d.stat().st_ino,DEVI:d.stat().st_dev,BU:po};ip,sp=Aj(S,a,s4)
 assert ip==[]
 assert sp[KINC]is True
 ppid();v=hanc()
 assert v.startswith(f'pid:{os.getpid()}:')
 o=rjsr(_A,_0,_1,v,C_24);y=AE(_4({OK:True,_3:_0,_2:_1,_h:True,SER2:EXCL,ASR:{PRV:False,TIER:WEAK}}))
 assert y is not None
 rw,_=A0([(y,{A5:TID})],o,True)
 assert rw is None
 i=AE(_4({OK:True,_3:_0,_2:_1,_h:True,SER2:EXCL,ASR:{PRV:True,TIER:'strong'}}))
 assert i is not None
 i[STBO]=C_26;rb,_=A0([(i,{A5:TID})],{**o,REHO:PI99},True)
 assert rb is None
 p,_=A0([(i,{A5:TID})],o,True)
 assert p is not None
 assert p[AB]is False
 assert PRSN not in p
 m=AT(_4({OK:True,BND:True,_3:_0,LIST:RECO}),fallback_csid=_1,allow_empty_csid=True,tool_hint=TBS)
 assert m is not None
 assert m[LIRE]is True
 M,nt,s0,P=abnd(m,TBS,f'{fu}:agent-foreign',_0,_1,True)
 assert nt is True
 assert P is False
 f=ma1();x=cxp(QJS);pi=_7('kbq','uak','zaf',f,ti);_W(x,f,'uak',pi,cide(f,'uak',_5(),_4({OK:True,_3:_0,_2:_1,IDST:CREA,_h:False}),q),_7('k10','uak','zaH',f,n,OK2));ii,_=As(x,f);BQ(ii,'zaH');s3=A2;e,k=_G(s3);_C(k,'go');r=e/SYGE/STEP/'2';AG(r);j=r/'real.txt';A8(j,_4(_Y())+STR);j.chmod(384);E=r/OUTX;E.symlink_to(j);l=agbg(f'{HTRS}{E}.')
 assert aobr(l,str(k))is None
 E.unlink();j.rename(E);E.chmod(438)
 assert aobr(l,str(k))is None
 E.chmod(384)
 assert aobr(l,str(k))is not None
 J=AN;Q,c=_D(J);_C(c,PAO,BS(2,AM,_5(),'kbJ'));r9=c.stat().st_size;_K(c,_P(3,'',None,RUNN),agui(4,'turn 2 '+'p'*200),*_E(5,'bnd','kdr',n));tb=c.stat().st_size-r9;ckax(Q,J,{BY:SVER,INOD:c.stat().st_ino,DEVI:c.stat().st_dev,BU:0},read_bound=tb);g=B3;h=cxp(RJS);_W(h,g,TRO,_7('ko',TRO,'rot1',g,q))
 for I in range(300):_K(h,ctcm(f'ls-{I}',TRO,'ls -la',g,n,output='ok\n'))
 ir,A=As(h,g)
 assert len(ir)==1
 assert len(A[COMP])==1
 u=cxp(SJS);u.write_bytes(h.read_bytes());i2,_=ccdx(str(u),g,A,True,_TMP)
 assert i2==[]
 L=SLA5;R,O=_G(L);_C(O,'pM',*agbs(2,{_3:_0,_2:'c-f'},'keE',AJ()));b={CID:L,ARTI:str(R),Ae:{'id':'ss-2',Ak:AM},'stepIdx':4};U=gci._agy_claim_turn_mint_guard(b,_4(b),kind=FNEW)
 assert U==''
def test_operator_token_secret():
 shom(_ST);l=utcn();ti=A3(l,40);u=A3(l,20);m=A3(l,5);O=BO('66');devh(EOTK);devh(EOFL);devh(ESFL);devh(ESEN);devh(EXDG);g=_TMP/'.config'/'cirwel'/SEEN;AG(g.parent);A8(g,'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n');g.chmod(384)
 assert gtok(home=_TMP)=='cirwel-legacy-tok'
 penv(ESEN,'/dev/null')
 assert gtok(home=_TMP)==''
 j=_TMP/'custom-secrets.env';A8(j,'UNITARES_OPERATOR_TOKEN=custom-env-tok\n');j.chmod(384);penv(ESEN,str(j))
 assert gtok(home=_TMP)=='custom-env-tok'
 devh(ESEN);potk()
 for U in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q','uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q','UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
  Q=_y(U,WS,slot='sX')
  assert Q[_l]==_f
 for h in([PYTE,'-q','--junitxml=tests/test_deleted.py'],[PYTE,'-q','--log-file','tests/test_log.py'],'pytest >& tests/test_out.py',"bash -c '>& tests/test_out.py; pytest -q'"):
  k=cmet(h,cwd=WS)
  assert k['wrote_test']is True
  assert k['tree_modified']is True
  M=_y(h,WS,slot='sY')
  assert M[_l]==_f
  assert M[KIND]==REST
 wr=_4({OK:True,IDST:_h,_3:_0,CRWI:True})
 assert AT(wr,TID,1)is None
 p=_4({OK:True,_3:_0,_2:_1,ARCH:True,_h:False,ASR:{PRV:False,TIER:WEAK}});v=AT(p,TID,1)
 assert v is not None
 E,b,J,cu=abnd(v,TID,f'{O}:agent-b',_0,_1,True)
 assert b is True
 assert cu is False
 r=AE(_4({OK:True,_3:_0,_2:'c-j',_h:False,ASR:{PRV:False,TIER:WEAK}}))
 assert r is not None
 rr,_=A0([(r,{A5:TID})],{_F:_0,_2:_1,BY:2,KSL:_A})
 assert rr is None
 ppid();ha=hanc();n=_z;pr,p7=bagh(_TMP,_MP,n,extra={AB:True,PRSN:SERE,REBI:f'{_0}:{_1}',REHO:ha});_C(p7,'pE',*BR(2,{_3:_0},'keF',p));a=_J(n,pr);rp,r8=agbd(a)
 assert rp=={}
 assert r8==_f
 assert cobm(TID,{},UNGO)=={A5:TID,RECS:''}
 f=ma1();L=cxp(QJS);_W(L,f,'uaM',cide(f,'uaM',{},_4({OK:True,_3:O,_2:'c-C',IDST:CREA,_h:False}),u),_7('k0','uaM','zav',f,m));ckcx(L,f);o=A2;S,i=_D(o);_C(i,PAO,*_X(2,_5(),'kds',_Y()))
 with i.open('a',encoding=UT8)as y:y.write('{corrupt record AFTER valid target mint\n')
 _C(i,4,TU2,*_E(5,'ord','kdt',m));io,so=Aj(S,o)
 assert io==[]
 assert so[KINC]is True
 q=AN;R,c=_D(q);_C(c,PAO,BS(2,AM,_5(),'kek'));ss=c.stat().st_size;_K(c,_P(5,_Y()),agui(6,TU2),*_E(7,'zbV','keG',m));ckax(R,q,{BY:SVER,INOD:c.stat().st_ino,DEVI:c.stat().st_dev,BU:0},read_bound=c.stat().st_size-ss);e=B3;d=cxp(RJS);_W(d,e,'uj');ib,s3=As(d,e)
 assert ib==[]
 _K(d,_7('kan','uj','zR',e,u,'3 passed in 0.2s\n'),Al('m'*4096));A,s0=ccdx(str(d),e,s3,True,_TMP,1024);BQ(A,'zR');x,_=As(d,e,1024);BQ(x,'zR')
def test_server_minted_onboard():
 ienv();nd,ti,t4,o=_i(40,20,5);E=BO('77');n=_4({OK:True,_3:_0,_2:_1,Ax:True,ASR:{TIER:WEAK,PRV:False,'proof_origin':SEIN,'baseline':'fresh_identity'}});g=AE(n)
 assert g is not None
 assert g[POMI]is True
 assert g[EXUN]is False
 j,_=A0([(g,{A5:BZ})],{})
 assert j is not None
 assert j[_F]==_0
 assert j[_2]==_1
 m=AT(n)
 assert m is not None
 Q,tm,I,y=abnd(m,BZ,f'{E}:agent-b',_0,_1,True)
 assert Q is True
 assert tm is False
 assert y is True
 R=_4({OK:True,_3:_0,_2:_1,IDST:CREA,ARCH:True,CRWI:True});i=AT(R,TID,1)
 assert i is not None
 assert i[NOBI]is True
 L,ta,O,S=abnd(i,TID,f'{E}:agent-b',_0,_1,True)
 assert ta is True
 assert S is False
 for T in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q','env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q','cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
  P=_y(T,'/tmp/demo',slot='sx')
  assert P[_l]==_f
 c=_z;f=cxp(QJS);_W(f,c,'uaR');M,p=As(f,c);_K(f,css(c,'uaR',_5(),_4(_Y(E,'agent-for')),t4),Al('x'*2048),_7('kH','uaR','zbn',c,o));e=iter([10.0,999.0]);Aa(iF,MONO,lambda:next(e,999.0));U,l=ccdx(str(f),c,p,True,_TMP,1024,deadline=50.0);_MP.undo();potk();shom(_ST)
 assert U==[]
 assert l[BU]==p[BU]
 A,a=ccdx(str(f),c,l,True,_TMP,1024)
 assert A==[]
 assert a[AC]is True
 ppid();b=hanc();r=AE(_4(AJ()),'agent-fb-trunc')
 assert r is not None
 x,_=A0([(r,{A5:TBS})],rjsr(_A,_0,_1,b),True,_A,truncated_without_start=True)
 assert x is None
 k=_TMP/'untrusted_ws_transcript.jsonl';_K(k,BA(1,'hi'),*BR(2,{},'keH',{OK:True,_3:E,_2:'c-7',IDST:CREA}))
 assert ragx({CID:COU2,TRAN:str(k)},slot=COU2)is False
 h=ma1();_R(h,csid='c-F');J=Ao(h);wjs(J,{_F:_0,_2:123,KSL:h,BY:2});J.chmod(384);np={CID:h}
 assert agbd(np)==({},_f)
 q=A2;u,d=_D(q);_C(d,PAO);v=d.stat().st_size;_K(d,BS(2,AM,_5(),'kbK'),agui(3,'pg'),*_E(4,'zc2','kdu',o));ckax(u,q,{BY:SVER,INOD:d.stat().st_ino,DEVI:d.stat().st_dev,BU:v})
def test_identity_created_vs():
 ienv();nd,ti,t2,o=_i(40,20,5);I=BO('88');ri=_4({OK:True,_3:_0,_2:_1,IDST:CREA,_h:False});e=AE(ri)
 assert e is not None
 assert e[POMI]is True
 assert e[NOBI]is False
 assert e[EXUN]is False
 v,_=A0([(e,{A5:TID})],{})
 assert v is not None
 assert v[_F]==_0
 L=_TMP/'untrusted_named_identity.jsonl';_K(L,BA(1,'hi'),*BR(2,{Ak:'forged-agent'},'keI',{OK:True,_3:I,_2:'c-t',IDST:CREA,_h:False}))
 assert ragx({CID:COUN,TRAN:str(L)},slot=COUN)is False
 J=AT(_4(asrs(_0,_1,{PRV:False,TIER:WEAK})))
 assert J is not None
 M,tw,O,Q=abnd(J,BZ,f'{I}:agent-b',_0,_1,True)
 assert tw is True
 assert Q is False
 q=AE(_4(idrs(I,'c-m')))
 assert q is not None
 rs,_=A0([(q,{A5:BZ,PID:_0,SPWN:RCMP})],{_F:_0,_2:_1,BY:2,KSL:_A})
 assert rs is None
 l=_z;A,d=_D(l);_C(d,PAO);u=d.stat().st_size;_K(d,BS(2,AM,_5(),'kbL'));S,p=Aj(A,l,{BY:SVER,INOD:d.stat().st_ino,DEVI:d.stat().st_dev,BU:u},identity_changed=True)
 assert S==[]
 assert p[BU]==u
 assert p['awaiting_in_delta_bind']is True
 _K(d,_P(3,_Y(I,'c-G')),*_E(4,'zcF','c-h',o));ckax(A,l,p);b=ma1();j=_Q(b,QJS);_W(j,b,'ut',_7('kfy','ut','on_1',b,ti));g=[];m=_m(b,j)
 assert _S(m,b,g)==AA
 Aw(g,'on_1');soff();_K(j,_e('ul'),_7('k10','ul','zbo',b,t2))
 assert _S(m,b,g)==OFF
 son();_K(j,_e('uD'))
 assert _S(m,b,g)==_L
 Aw(g,'on_1');k=A2;r,f=_D(k);_C(f,PAO);U=f.stat().st_size;_C(f,2,'pV',{Ba:3,_Z:SPLN,RESP:'r'*4096},A4(4,_N('zbO'),'kel'),agcg(5,o,OK2));a,_=Aj(r,k,{BY:SVER,INOD:f.stat().st_ino,DEVI:f.stat().st_dev,BU:U},1024);BQ(a,'zbO');c,_=Aj(r,k,None,1024);BQ(c,'zbO')
 for us in('set -nv && pytest tests/test_a.py -q','set -n && pytest tests/test_a.py -q','set -v && pytest tests/test_a.py -q','set -o noexec && pytest tests/test_a.py -q','set -o verbose && pytest tests/test_a.py -q','set && pytest tests/test_a.py -q'):
  P=_y(us,WS,slot='sP')
  assert P[_l]==_f
 x=_y('set -euo pipefail && pytest tests/test_safe_set.py -q',WS,slot='sk');chk(x,_j);h=AN;n=cxp(RJS);_W(n,h,'t-mc-old',_e(TMC),Al('z'*4096),_7('kem',TMC,'zce',h,o));Aa(to,MAGA,1024);Aa(to,GASC,512);y,i=As(n,h,512)
 assert y==[]
 assert i[COGA]is True
 assert 't-mc-old'in i[EXTU]
 assert TMC not in i[EXTU]
 pmga();R,s1=ccdx(str(n),h,i,True,_TMP,512);BQ(R,'zce')
 assert s1[COGA]is False
def test_weak_readonly_success():
 ipev();ha=hanc()
 assert ha.startswith(f'pid:{os.getpid()}:')
 k=utcn();td=k-sdt(45);t6=k-sdt(30);t8=k-sdt(15);f=k-sdt(5);R=td.strftime(B5);J=t6.strftime(B5);Q=t8.strftime(B5);P=f.strftime(B5);L=BO('99');i=rjsr(_A,_0,_1,ha);ws=AE(_4(asrs(L,'agent-weak-succ',{PRV:False,TIER:WEAK})))
 assert ws is not None
 rw,_=A0([(ws,{A5:BZ,PID:_0,SPWN:REXP})],i,True)
 assert rw is None
 rs=AE(_4({OK:True,_3:L,_2:'c-k',_h:True}))
 assert rs is not None
 r3,_=A0([(rs,{A5:BZ,PID:_0,SPWN:REXP})],i,True)
 assert r3 is None
 x=AE(_4(_Y()))
 assert x is not None
 A,_=A0([(x,{A5:BZ})],i,True)
 assert A is None
 rr,_=A0([(x,{A5:BZ})],{**i,REHO:PI99},True)
 assert rr is None
 I=_z;bo,a=_D(I);_C(a,'pp',A4(2,_N('bg_on_ok'),'kaZ'),_P(3,f'{BN}{R}{LBGT}{I}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status=RUNN),agtx(4,'waiting for task-76'));n=[];v=agdj(I,bo)
 assert A6(v,I,n)==_L
 soff();_C(a,5,'pl',A4(6,_N('secret_bg_off'),'kao'),_P(7,f'{BN}{J}{LBGT}{I}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status=RUNN),agtx(8,'waiting for task-77'))
 assert A6(v,I,n)==OFF
 son();_K(a,{Ba:9,_Z:SSYS,Ag:f'{SWRP}{OSM}{Q} sender={I}/task-76{PFUL}{I}/task-76{TFIN}Duration: 2s\n{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{Ba:10,_Z:SSYS,Ag:f'{SWRP}{OSM}{P} sender={I}/task-77{PFUL}{I}/task-77{TFIN}Duration: 2s\n{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},agtx(11,'both done'))
 assert A6(v,I,n)==AA
 Aw(n,'bg_on_ok');h=ma1();e=cxp(QJS);_W(e,h,'ub',_7('kI','ub','zS',h,J),Al('m'*4096));Aa(to,MAGA,1024);Aa(to,GASC,512);im,r=As(e,h,512)
 assert im==[]
 assert r[COGA]is True
 assert len(r['cold_test_spans'])==1
 pmga();y,s5=ccdx(str(e),h,r,True,_TMP,512);BQ(y,'zS')
 assert s5[COGA]is False
 b=A2;ah,a1=_G(b);_C(a1,'go',*_E(2,'zy','keJ',J),{Ba:4,_Z:SPLN,RESP:'x'*3000});ih,_=Aj(ah,b,None,1024);BQ(ih,'zy');M=AN;U,a3=_G(M);_C(a3,'go',*_E(2,'zas','keK',R),*_X(4,_5(),'kdv',_Y(L,'c-D')),{Ba:6,_Z:SPLN,RESP:'p'*2048},*_E(7,'zaC','keL',Q));io,so=Aj(U,M,None,1024);g,ab=Aj(U,M,None,8192)
 assert ctgt(io)==ctgt(g)==tpys('zas')
 assert so[AC]is True
 assert ab[AC]is True
 p=B3;S,c=_G(p);_C(c,'t1');op=c.stat().st_size;_C(c,2,'t2',*_E(3,'zaD','keM',R),*agbs(5,_I(),'kdw',f'{BN}{J}{DNAT}{J}\n'+_4(AJ(_0,_1))),{Ba:7,_Z:SPLN,RESP:'q'*2048},*_E(8,'zcZ','keN',Q));oi={BY:SVER,INOD:c.stat().st_ino,DEVI:c.stat().st_dev,BU:op};l,_=Aj(S,p,oi,1024,identity_changed=True);j,_=Aj(S,p,oi,8192,identity_changed=True)
 assert ctgt(l)==ctgt(j)==tpys('zcZ')
 for rc in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest=tests/test_helper.py; pytest -q >$dest','pytest -q >tests/test_*.py'):
  aa=_y(rc,WS,slot='sy')
  assert aa[_l]==_f
 o=AT(_4({OK:True,_3:_0,_2:_1,Ax:True,LIST:RECO}))
 assert o is not None
 c0,m,sr,c1=abnd(o,BZ)
 assert c0 is True
 assert m is False
 assert c1 is True
 assert sr==f'{_0}:{to._csid_sha(_1)}'
 cr,tr,_,q=abnd(o,BZ,f'{L}:agent-b',_0,_1,True)
 assert cr is False
 assert tr is True
 assert q is False
 d=SLA5;mt=cxp(RJS);tm=int(td.timestamp()*1000);u=int(f.timestamp()*1000);_W(mt,d,'uP',BG({_Z:ESTR,KTH:d,KTRN:'uP','started_at_ms':tm,KIT:{'id':CAPR,_Z:ICMD,CMD:_N('zbf')}}),BG({_Z:EDON,KTH:d,KTRN:'uP',COA2:u,KIT:{'id':CAPR,_Z:ICMD,CMD:_N('zbf'),_U:COMP,CODE:0,AOUT:OK1}}));i2,_=As(mt,d,bind_ts=t6.timestamp())
 assert i2==[]
def test_forged_workspace_trans():
 ipev();ha=hanc();p=utcn();q=A3(p,40);A=A3(p,25);e=A3(p,10);r=BO('aa')
 assert AE(_4({OK:True,BID:{_3:r},_2:'cb',Ax:True}))is None
 m=AE(_4(_Y(r,'cb')))
 assert m is not None
 m[TRTR]=False
 assert A0([(m,{A5:BZ})],{})[0]is None
 M=AG(_TMP/'agent_ws');Q=M/'forged_transcript.jsonl';_K(Q,BA(1,'hi'),*_X(2,_5(),'keO',_Y(r,'c-o')))
 assert ragx({CID:COWS,TRAN:str(Q)},workspace=M,slot=COWS)is False
 for J in(123,True,{'abc':True},['csid']):
  assert AE(_4({OK:True,_3:_0,_2:J,IDST:CREA}))is None
  assert AT(_4({OK:True,_3:_0,_2:J,IDST:CREA}),TID,1)is None
 b=_z;g=_Q(b,QJS);_W(g,b,'uq',_7('kap','uq','zaw',b,q),BG({_Z:ESTR,KTH:b,KTRN:'uq',KIT:{'id':DIIN,_Z:ICMD,CMD:_N('zaZ')}}),Al('d'*2048));_,a=As(g,b,512,skip_watermark_only=True,deadline=0.0)
 assert a[DISK]==g.stat().st_size
 S=_7('kb','uq','zV',b,e);_K(g,_e('uE'),BG(idon(b,'uq',{'id':DIIN,_Z:ICMD,CMD:_N('zaZ'),_U:COMP,CODE:0,AOUT:OK1})),S,_7('kJ','uE','zcY',b,e));ia,_=ccdx(str(g),b,a,True,_TMP,512,skip_watermark_only=False);BQ(ia,'zcY');n=rjsr(_A,_0,_1,ha,A);f=aobr({_U:DONE,COAT:q,Ag:_4(AJ())},fallback_csid=_1)
 assert f is not None
 f[TRTR]=True;f[SLBO]=True
 assert A0([(f,{A5:TBS})],n,True)[0]is None
 pe={**f,STBO:e};T={k:v for k,v in n.items()if k!=REAT}
 assert A0([(pe,{A5:TBS})],T,True)[0]is None
 h=ma1();U,et=_G(h);_C(et,'go',*agbs(2,_I(),'b1',AJ(),e),*AU(4,{},'s1',_n(),e));AD(h,'s1');o=B8(_J(h,U))
 assert len(o.candidates)==1
 assert o.candidates[0][0].get(SUBY)is True
 assert A0(o.candidates,{**n,KSL:h},True,h)[0]is None
 j=A2;R,l=_G(j);_C(l,'p4',*_E(2,'zX','c-old',q),{Ba:4,_Z:SPLN,RESP:'h'*1200},agui(5,'pR'),*_E(6,'zaM','k10',A),{Ba:8,_Z:SPLN,RESP:'z'*3000});u=agdv(j,R);Aa(to,MAGA,900);Aa(to,GASC,450);c={};d=[]
 for _ in range(10):
  i4,c=Bc(u,j,c,True,512);d.extend((x[CMD][AZ]for x in i4))
  if not c.get(AGCO):break
 assert d==tpys('zaM')
 _C(l,9,'pA',*_E(10,'zU','kfX',e),{Ba:12,_Z:SPLN,RESP:'w'*3000});I=[]
 for _ in range(10):
  ii,c=Bc(u,j,c,True,512);I.extend((x[CMD][AZ]for x in ii))
  if c[BU]==l.stat().st_size:break
 pmga()
 assert I==tpys('zU')
 i=cmet('pytest -n4 tests/test_a.py',cwd=WS)[SCKE];sp=cmet('pytest --numprocesses=4 tests/test_a.py',cwd=WS)[SCKE];L=cmet('pytest --dist=each -n 4 tests/test_a.py',cwd=WS)[SCKE];y=cmet(PYT6,cwd=WS)[SCKE]
 assert i
 assert i==sp
 assert i!=y
 assert L!=i
 assert L!=y
 for up in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q','HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q','VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
  vp=_y(up,WS,slot='ss')
  assert vp[_l]==_f
 vc=_y('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other',slot='sc');chk(vc,_j);vu=_y('cd /workspace\npytest tests/test_a.py -q\n','/other',slot='se');chk(vu,_f)
def test_agy_unbounded_eviction():
 ienv();nd,A,m=_i(30,10);h=BO('bb');c=_z;ub,p=_G(c);f=_J(c,ub);S={**f,Ae:_B(AM,_5(),'m-a')}
 assert _T(S)==BV
 _C(p,STAR,*_X(2,_5(),'m-a',_Y(),A),*AU(4,{},'s-a',_n(),A));AD(c,'s-a');y=B8(f)
 assert A0(y.candidates,{},False,c)[0]is None
 a={**f,Ae:_B(AM,_5(),'m-b')}
 assert _T(a)==BV
 _K(p,*_X(6,_5(),'m-b',_Y(h,AGB),m));U=B8(f);o,_=A0(U.candidates,{},False,c)
 assert o is not None
 assert o[_F]==h
 assert o[_2]==AGB
 n=ma1();r,rt=_D(n);_C(rt,'pq',agpl(2,_B(AGID,{Ak:'peer-agent'},'kfY'),_B(An,{SUM:'ok'},'kea')));ri=B8(_J(n,r),require_slot_bound=True)
 assert ri.corrupt_or_gapped is False
 rs=agpy(n,r,{SUM:'ok'});v=_T(rs)
 assert v[DEC]==ALLOW
 assert v[Bd][_2]==_1
 i=_TMP/'umask_0664_stop.jsonl';_K(i,BA(1,'hi'),agtx(2,HEFR));i.chmod(436);R=nstp({CID:'conv-umask',TRAN:str(i)},host=B6)
 assert R.response_text==HEFR
 l=AE(_4(_Y()))
 assert l is not None
 l[STBO]='not-a-valid-timestamp';q,_=A0([(l,{A5:BZ})],{})
 assert q is not None
 assert BAT not in q
 j=A2;Q,N=_G(j);d=[agui(1,'go'),BS(2,AM,_5(),'f-m'),_P(3,_Y(h,'c-A'))];e=4
 for F in range(140):d.append(A4(e,f'pytest tests/test_ov_{F}.py -q',f'c-{F}'));d.append(agcg(e+1,m));e+=2
 d.append({Ba:e,_Z:SPLN,RESP:'z'*2048});_K(N,*d);Aa(to,MAGA,16384);Z=agdv(j,Q);g={};I=[]
 for _ in range(20):
  W,g=Bc(Z,j,g,True,512);I.extend(W)
  if not g.get(AGCO):break
 pmga()
 assert I==[]
 assert g[AC]is True
 k=AN;J=cxp(QJS);_W(J,k,'uan',A1('p-1',_N('zcQ'),k,m),Al('p'*4096));Aa(to,GASC,512);pt=iter([10.0,49.99,999.0]);Aa(iF,MONO,lambda:next(pt,999.0));M,b=As(J,k,512,deadline=50.0);_MP.undo();potk();shom(_ST)
 assert b[BU]>0
 for O in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py','env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
  va=_y(O,WS,ERC2,'2','sl')
  assert va[_l]==_f
 x=[PYT6,'python3.12 -m pytest tests/test_a.py','python3.13 -m pytest tests/test_a.py','python3.13 -O -m pytest tests/test_a.py','./scripts/dev/test-cache.sh tests/test_a.py','./.venv/bin/pytest tests/test_a.py'];u=[tuple(cmet(rf,cwd=WS)[SCKE])for rf in x]
 assert all((len(sk)==1 for sk in u))
 assert len(set(u))==len(x)
def test_delayed_background_com():
 ienv();v,f,i=_i(30,10);n=BO('cc');b=_z;c=cxp(QJS);_W(c,b,TDI,cbs(b,TDI,_I(),_4(AJ(_0,_1)),f));_,g=As(c,b,skip_watermark_only=True)
 assert TDI in g[EXTU]
 assert TDI not in g[KNTU]
 _K(c,_e('uf'),_7('k1',TDI,'zax',b,i));u,_=ccdx(str(c),b,g,True,_TMP,skip_watermark_only=False)
 assert u==[]
 assert AE(_4({REFA:True,_3:_0,_2:_1}))is None
 assert AT(_4({REFA:True,_3:_0,_2:_1}),TID,1)is None
 h=ma1();p,r=_G(h);_C(r,'go',*_X(2,_5(),'m1',_Y(),f),*AU(4,_I('c-c'),'kba',_n(),f),*AU(6,{},'kaB',{ERRO:STSE,REAS:'lookup_unavailable'},i));e=B8(_J(h,p))
 assert len(e.candidates)==1
 assert not e.candidates[0][0].get(SUBY)
 k,_=A0(e.candidates,{},False,h)
 assert k is not None
 assert k[_F]==_0
 a=AG(_TMP/'uri_workspace');j=a/'forged_uri_tx.jsonl';_K(j,BA(1,'hi'),*_X(2,_5(),'u1',_Y(n,'c-l')));q=B8({CID:'conv-uri-ws',TRAN:str(j),WORK:[f'file://{a}']})
 assert q.candidates==[]
 l=A2;d,o=_G(l);_C(o,'pB',agpl(2,_B(Ad,rcin(_N('zan')),'keP'),_B(AGID,{Ak:'peer-agent'},'kcc')),agcg(3,i),_P(4,'',None,RUNN));x,m=Aj(d,l);BQ(x,'zan')
 assert m[AC]is False
def test_subsecond_timestamp_ti():
 ipev();ha=hanc();i=utcn();j=A3(i,30);tm=(i-sdt(15)).replace(microsecond=789123).isoformat();n=A3(i,15);ts=(i-sdt(15)).replace(microsecond=100000).isoformat();e=A3(i,5);c=BO('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({UNGO,'unitares_governance'})
 for J in('governance',UNIT,'plugin_unitares-governance_unitares-governance'):
  assert cobm(BZ,_5(),J)is None
  assert cobm(f'mcp__{J}__start_session',_5())is None
 m=rjsr(_A,_0,_1,ha,tm)
 for N,k in((_Y(_0,'c-s'),{A5:BZ}),(_Y(c,'c-x'),{A5:BZ}),(_Y(c,'c-B'),{A5:BZ,PID:_0,SPWN:REXP}),({OK:True,_3:c,_2:'c-M',IDST:CREA},{A5:TID})):
  g=AE(_4(N))
  assert g is not None
  g[STBO]=j
  assert A0([(g,k)],m,True)[0]is None
  M={**g,STBO:ts}
  assert A0([(M,k)],m,True)[0]is None
  R={**g,STBO:n}
  assert A0([(R,k)],m,True)[0]is None
  Q={**g,STBO:e};u,_=A0([(Q,k)],m,True)
  assert u is not None
  assert u[AB]is False
 r=_z;n5,f=_G(r);_C(f,'go',*_X(2,_5(),'m1',_Y(),j),agpl(4,_B(AGID,{_3:c,RSM:True},'kdx'),_B(B7,At(TID,{_3:c,RSM:True}),'kdy')),_P(5,_n(),n),_P(6,_n(),n));p=B8(_J(r,n5))
 assert len(p.candidates)==1
 assert not p.candidates[0][0].get(SUBY)
 a,_=A0(p.candidates,{},False,r)
 assert a is not None
 assert a[_2]==_1
 l=ma1();lw=AG(_TMP/'lc_ws');lb,I=_D(l);_C(I,TU2,*AU(2,{SUM:'ping'},'kaJ',_n(),j));h=_J(l,lb);AD(l,'kaJ');d,es=agbd(h)
 assert d=={}
 assert es==_f
 O={**h,Ae:_B(AGCW,{})}
 assert _T(O)==BV
 ma={**h,Ae:_B(AM,_5(),'kcW')}
 assert _T(ma)==BV
 _K(I,*_X(4,_5(),'kcW',_Y(c,'agent-lc-b'),e));A,U=agbd(h)
 assert U==TUTR
 assert A[_F]==c
 assert A[_2]=='agent-lc-b'
 Am(h,lw,l,ROK);q=A2;nb,n8=_G(q);n7=_J(q,nb);E={**n7,Ae:_B(AM,_5())}
 assert _T(E)==BV
 _C(n8,STAR,*_X(2,_5(),None,_Y(),j),*AU(4,{},None,_n(),n));AD(q,'',last_step=3)
 assert _T(E)==BV
 noag(E);b=AN;x=_Q(b,QJS);_W(x,b,'uh',_7('kaq','uh','zC',b,j));v=_m(b,x);o=[];penv(UNC2,OFF2)
 assert _S(v,b,o)==OFF
 assert Ai(b,_V).is_file()
 penv(UNC2,'on')
 assert _S(v,b,o)==_L
 assert o==[]
 y=cxp(RJS);_K(y,cmta(b,WS));_,sn=As(y,b)
 assert 'disabled_turn_ids'in sn
 ve=_y('pytest tests/test_a.py -k nonexistent',WS,'captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','sv');chk(ve,_f,'no_run','pytest_no_tests_collected')
def test_stale_binding_recovery():
 ipev();ha=hanc();r=utcn();k=A3(r,40);g=A3(r,25);m=A3(r,10);E=BO('ee');uc=BO('ff');c=_z;A=AG(_TMP/'sb_ws');s3,N=_D(c);h=_J(c,s3);_C(N,WOR2,*AU(2,{},'kf9',_n(),k),*_X(4,_5(),'m-b',_Y(E,AGSB),g));AD(c,'kf9');Am(h,A,c,ROK);cc={**h,Ae:_B(AGCW,{})};M=_T(cc)
 assert M[DEC]==ALLOW
 assert M[Bd][_2]==AGSB
 AD(c,'kf9');Am(h,A,c,ROK);eb,e0=agbd(h)
 assert e0=='live'
 assert eb[_2]==AGSB
 _K(N,*AU(6,{},'kP',_n(),m));AD(c,'kP',TSY,AGSB)
 assert agbd(h)==({},_f)
 i=ma1();p=_Q(i,QJS);u=cxp(RJS);x=[*chdr(i,'uaK'),_7('kj','uaK','za2',i,k)];_K(p,*x);_K(u,*x)
 assert p.stat().st_ino!=u.stat().st_ino
 o=[];soff()
 assert Ap(p,i,posts=o)==OFF
 son()
 assert Ap(u,i,posts=o)==_L
 assert o==[]
 for J in(True,False):
  e=f"{_A}-r28-sw-ev-{('exp' if J else 'inj')}";s4,q=_D(e);ss=_I(AGSW)if J else{};_C(q,'pak',*_X(2,mxp(),'kfo',_Y(E,AGSW),k),*AU(4,ss,'kfZ',_n(),g))
  if not J:AD(e,'kfZ',TSY,AGSW)
  l=_J(e,s4);a=B8(l);f,_=A0(a.candidates,{_F:_0,_2:_1,AB:False,BY:2,KSL:e},False,e,a.refusal_steps)
  assert f is not None
  assert f[AB]is True
  assert f[_F]==E
  assert f[REBI]==f'{E}:agent-sw-b'
  assert agbd(l)==({},_f)
 sr=AT(_4({OK:True,_3:_0,_2:'c-e',_h:True,SER2:EXCL}));fr=AT(_4(_Y(uc,'c-6')));uo=AT(_4(AJ()),TBS,1);e2=AT(_4(AJ()),fallback_csid=_1,allow_empty_csid=True,tool_hint=TBS);_,v,s7,cs=abnd(sr,TID)
 assert v is True
 assert cs is False
 _,K,s8,S=abnd(fr,BZ,s7,_0,_1,v)
 assert K is True
 assert S is False
 _,y,s9,T=abnd(uo,TBS,s8,_0,_1,K)
 assert y is True
 assert T is False
 _,R,Q,U=abnd(e2,TBS,s9,_0,_1,y)
 assert R is False
 assert U is True
 assert Q==f'{_0}:{to._csid_sha(_1)}'
 d=A2;tw=AG(_TMP/'tr_ws');tb,tt=_D(d);pt2m(2048);_C(tt,STAR,{Ba:2,_Z:SPLN,RESP:'x'*4096},*AU(3,{},'kfw',_n(),k),*_X(5,_5(),'kcd',_Y(E,'c-P'),g));j=_J(d,tb);AD(d,'kfw')
 assert agbd(j)==({},'truncated')
 Am(j,tw,d,RINC);b=_M(d)
 assert b[AB]is True
 assert b[PRSN]==SERE
 pt2m();lr=rjsr(_A,_0,_1,ha);I=AE(_4(_Y(E,'c-n')))
 assert I is not None
 I[STBO]=m;n,_=A0([(I,{A5:BZ})],lr,True)
 assert n is not None
 assert n[_F]==E
 assert n[AB]is False
def test_host_process_anchor():
 from contextlib import contextmanager as E;ipev();nd,m,f,h=_i(40,20,5);k=BO('12')
 for M in('pid:999999:restarted',''):
  c=f"{_A}-r29-rej-{('empty' if not M else 'mismatch')}";wslh(_TMP,c,extra={AB:True,PRSN:SERE,REBI:f'{_0}:{_1}',REHO:M});J,_=_G(c);uc=agps(c,J,_5());u=_T(uc)
  assert u[DEC]==_v
  assert f'parent_agent_id="{_0}"' in u[REAS]
  wp=agps(c,J,_5(k,REXP))
  assert _T(wp)[DEC]==_v
  ol=agps(c,J,mxp())
  assert _T(ol)==BV
 x=_z;b1,bt=_D(x);_C(bt,'pr',agpl(2,_B(AM,mxp(),'keQ'),_B(An,{},'keR')),_P(3,_Y(k,'agent-batch-b'),m),_P(4,_n(),m));bb=_J(x,b1);v,b2=agbd(bb)
 assert b2==TUTR
 assert v[_F]==k
 assert v[_2]=='agent-batch-b'
 l=ma1();ob,ot=_D(l);_C(ot,'go',{Ba:2,_Z:SPLN,RESP:'r'*(1048576+32),TOCA:[_B(AM,_5(),'kd4')]},_P(3,_Y(k,'c-N')),*_E(4,'zbz','kce',f),{Ba:6,_Z:SPLN,RESP:'z'*4096});y=agdv(l,ob);Aa(to,MAGA,1048576+2048);io,g=Bc(y,l,None,True,2048)
 assert io==[]
 assert g[AC]is True
 pmga();i7,r=Bc(y,l,g,True,2048)
 assert i7==[]
 assert r[AC]is True
 i=A2;O=_Q(i,QJS);A=cxp(RJS);a=[*chdr(i,'ui'),_7('k2','ui','zbp',i,m),Al('pad'*1024)];_K(O,*a);_K(A,*a);soff()
 assert Ap(O,i,deadline=0.0)==OFF
 son();ckc0(A,i);d=AN;q=_Q(d,SJS);_W(q,d,'uu');n=_m(d,q)
 assert _S(n,d)==_L
 _K(q,_7('kar','uu','zi',d,f));rs=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention')
  yield
 soff();pflk(_failing_lock)
 assert _S(n,d)==OFF
 assert dmrk(Ai(d,_V)).is_file()
 pflk(rs);son();l8=_g(n,d,_V,_L)
 assert l8==[]
 oe=[{'turn_seq':1,'batch_id':1,'objs':[_n()],EXSE:_1,AUIN:True,'step_at':m}];ro,_=A0([],{_F:_0,_2:_1,BAT:h,AB:False,BY:2,KSL:_A},False,_A,oe)
 assert ro is None
 I=_4(AJ(_0,_1));Q=_4({OK:False,BND:False,RERE:True,_3:_0})
 for b in(f'{I}\n{Q}',f'{Q}\n{I}'):
  assert AE(b)is None
  assert AT(b,TBS,1)is None
 j=B3;e=cxp(TJS);_W(e,j,'uv');pl=e.stat().st_size;pp='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8388608+512)
 with e.open('ab')as o:o.write(pp.encode(UT8))
 ip,p=As(e,j,4096)
 assert ip==[]
 assert p[KINC]is False
 assert p[BU]==pl
 with e.open('ab')as o:o.write(b'"}}\n')
 _K(e,_7('kcX','uv','zz',j,h));i6,U=ccdx(str(e),j,p,True,_TMP,4096)
 assert U[KINC]is False
 BQ(i6,'zz')
 for vf in('flag=--collect-only; pytest "$flag" tests/test_a.py','pytest $EXTRA_FLAGS tests/test_a.py','pytest --junitxml="$OUT" tests/test_a.py'):
  R=_y(vf,WS,ERC2,'2','sn')
  assert R[_l]==_f
def test_cursor_lock_contention():
 from contextlib import contextmanager as E;ipev();nd,g,h,A=_i(35,20,5);f=BO('34');rs=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention')
  yield
 d=_z;I=_Q(d,QJS);_W(I,d,'uw',_7('kas','uw','zv',d,g));r=_m(d,I)
 assert not Ai(d,_V).exists()
 soff();pflk(_failing_lock)
 assert _S(r,d)==OFF
 assert not Ai(d,_V).exists()
 assert dmrk(Ai(d,_V)).is_file()
 pflk(rs);son();N=_g(r,d,_V,_L)
 assert N==[]
 a=ma1();c=_Q(a,RJS);_W(c,a,'ux');q=_m(a,c)
 assert _S(q,a)==_L
 _K(c,_7('kat','ux','zM',a,h));Y=_m(a,str(c)+'.missing');soff()
 assert _S(Y,a)==OFF
 _K(c,_e('uF'));son();u9=_g(q,a,_V,_L)
 assert u9==[]
 l=A2;u8,v=_D(l);_C(v,'check',*AU(2,{},'kfF',_n(),g),*BR(4,_I(),'kcf',{OK:True,_3:_0,_2:_1,_h:True},h));y=_J(l,u8);AD(l,'kfF');uc={**y,Ae:_B(AGCW,{})}
 assert _T(uc)==BV
 e=AN;J=_Q(e,SJS);_W(J,e,'uQ',css(e,'uQ',_5(),_4(_Y(f,'c-v'),indent=2),g),_7('kcY','uQ','zr',e,h));ckcx(J,e)
 assert cobm(CXBS,_I(),'foreign-mock-server')is None
 n=B3;R,U=_D(n);_C(U,WOR2,*AU(2,{},'kcB',_n(),g));k=_J(n,R);AD(n,'kcB');x={**k,Ae:_B(AM,_5(f,REXP))};noag(x);b={**k,Ae:_B(AM,_5(None,REXP))};noag(b);Q={**k,Ae:_B(AM,_5())}
 assert _T(Q)==BV
 o=SLA5;pb,pt=_G(o);m=[agui(1,'p7'),*_X(2,_5(),'m0',_Y(),g)];j=4
 for i in range(1000):m.append(BS(j,An,{},f's-{i}'));m.append(_P(j+1,{OK:True,VERD:PROC},A));j+=2
 _K(pt,*m);u=time_v.monotonic();p=B8(_J(o,pb),require_slot_bound=True);M=time_v.monotonic()-u
 assert len(p.candidates)==1
 assert p.refusal_steps==()
 assert M<0.8
def test_activity_observer_orig():
 ipev();ha=hanc();Z,ti,b,J=_i(60,45,30);c=A3(Z,15);l=A3(Z,5);p=BO('45')
 for M in(HABA,ORRE):
  f=f'{_A}-r31-ao-{M}';wslh(_TMP,f,uuid=p,csid=f'agent-ao-{M}',extra={BM:f,B4:M,CBAT:c});a1,at=_G(f);_C(at,WOR2,*AU(2,{},'kfv',_n(),b));AD(f,'kfv',csid=f'agent-ao-{M}');ab=_J(f,a1);e,a3=agbd(ab)
  assert a3=='live'
  assert e[_F]==p
 a=_z;sw=AG(_TMP/'ss_ws');s9,g=_D(a,ti);_C(g,PAO);n=agdv(a,s9)
 assert A6(n,a)==_L
 _C(g,2,TU2,*AU(3,{},'kbr',_n(),b),*_E(5,'zc','kfB',J),*agbs(7,_I(),'kdz',AJ(),c),*_E(9,'zT','kbP',l));AD(a,'kbr');Am(n,sw,a,ROK);m=_M(a)
 assert m[BAT]==c
 q=_g(n,a,B6);Aw(q,'zT');I=ma1();G=_Q(I,QJS);_W(G,I,'uy',_7('kfM','uy','zaP',I,b));R=Ai(I,_V);Q=_m(I,G);aa=[]
 def _racing_sender(a,b,c):d=cexc('rc-dis',_N('zaE'),'t-rc-2',COMP,0,OK1,I,J);_K(G,_e('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(jld(Q),slot=I,host=_V,home=_TMP);aa.append(to._write_disabled_sidecar(R,e));return'ok'
 assert _S(Q,I,None,_racing_sender)==AA
 assert dmrk(R).is_file()
 x=_g(Q,I,_V,_L)
 assert x==[]
 j=A2;U=_Q(j,RJS);s8=_4([BJ(_Y(p,'c-I'))]);_W(U,j,'uk',B2('kau',A7,_5()),B1('kau',s8,b),_7('kbM','uk','ze',j,J));ckcx(U,j);d=AN;h=_Q(d,SJS);_W(h,d,'t-open-1');o=_m(d,h)
 assert _S(o,d)==_L
 soff();_K(h,Al('still in t-open-1'))
 assert _S(o,d)==OFF
 son();_K(h,_7('k3','t-open-1','za',d,c));o6=_g(o,d,_V,_L)
 assert o6==[]
 v=B3;l5,_=_D(v,None,rjfl(_0,_1,ha,b));y=_J(v,l5)
 for bm in(_5(_0),_5(_0,'new_session'),_5(None,RDSP),_5(None,RDIA)):
  bc={**y,Ae:_B(AM,bm)}
  assert _T(bc)[DEC]==_v
 A=SLA5;fb,ft=_G(A);k=[agui(1,'go'),*_X(2,_5(),'m0',_Y(),b)];r=4
 for i in range(1800):k.append(BS(r,An,{},f'f-{i}'));k.append(_P(r+1,{OK:False,ERRO:'invalid argument'},J));r+=2
 _K(ft,*k);ag=time_v.monotonic();u=B8(_J(A,fb),require_slot_bound=True);ef=time_v.monotonic()-ag
 assert len(u.candidates)==1
 assert u.refusal_steps==()
 assert ef<0.8
def test_nested_identity_unwrap():
 from contextlib import contextmanager as E;ipev();nd,Q,c,a,p=_i(60,45,30,15);e=BO('56');uu=BO('78');j='agent-r32-b';k={_3:e,_2:j,Ax:True}
 for M in({IERR:True,Ag:[BJ(k)]},{'is_error':True,SCT:k},{OK:False,BL:k},{'Err':AI(k)}):
  r=_4(M)
  assert AE(r)is None
  assert AT(r)is None
  assert crtx(M)==''
  assert crtx(r)==''
 q=_z;fw=AG(_TMP/'fe_ws');f2,ft=_G(q);_C(ft,STAR,*_X(2,_5(),'kdA',{IERR:True,Ag:[BJ(k)]},c));v=_J(q,f2)
 assert agbd(v)==({},_f)
 Am(v,fw,q,RNON);A=ma1();ie,i5=_D(A,Q);_C(i5,'turn',*BR(2,_I(),'kfu',_n(),a),*_E(4,'zY','keS',a),*agbs(6,_I(),'kv',AJ(),a),*_E(8,'zp','kbb',a));i3=ckat(ie,A,'zp');i=A2;d=_Q(i,QJS,Q);U=_7('kfG','uR','zu',i,a);_W(d,i,'uR',B2('k4',BW,_I()),B1('k4',_n(),a),U,B2('kav',CXBS,_I()),B1('kav',AJ(),a),_7('ken','uR','zH',i,a));ce=ckct(d,i,'zH');J=AN;t9,tt=_G(J);_C(tt,PAO,*_X(2,_5(),'keT',_Y(),c),*AU(4,{},'kaC',_n(),a));b=_J(J,t9);tu={**b,Ae:_B(AM,_5(uu,REXP))};noag(tu);tv={**b,Ae:_B(AM,mxp())}
 assert _T(tv)==BV
 f=B3;l=_Q(f,RJS);_W(l,f,'uaI',_7('k10','uaI','zc1',f,c));g=_m(f,l);x=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(SILO)
  yield
 soff();pflk(_failing_lock)
 assert _S(g,f)==OFF
 pflk(x);son();_K(l,_e('um'),_7('kfz','um','zf',f,a))
 assert _S(g,f,None,lambda _u,_t,_b:RTRY)==BT
 r6=_g(g,f,_V);Aw(r6,'zf');_K(l,_e('ud'),_7('kfr','ud','zay',f,p));soff();pflk(_failing_lock)
 assert _S(g,f)==OFF
 pflk(x);son();r7=_g(g,f,_V,_L)
 assert r7==[]
 u=SLA5;pb,pt=_D(u,c,None,e,j);_C(pt,'pJ',agpl(2,_B(AM,mxp(),'sw-b'),_B(An,{},'kf9')),_P(3,_Y(e,j),c),_P(4,_n(),c),*_E(5,'zg','keU',a));pp=ckat(pb,u,'zg',agent_uuid=e,client_session_id=j);m=cmtw('uv run --group db --group test pytest tests/test_pkg_groups.py');n=cmtw('uv run --group web --group test pytest tests/test_pkg_groups.py')
 assert m[SCKE]
 assert n[SCKE]
 assert set(m[SCKE]).isdisjoint(set(n[SCKE]))
 vf=_y(m,None,'FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n','1','sf',1000.0);chk(vf,BD);h=_y(n,None,C_18,'0','sf',1015.0);chk(h,_j)
 assert h[AW]is None
 R=_y(m,None,C_18,'0','sf',1025.0);chk(R,_j)
 assert R[AW]==25.0
 I=_8('a6');uw=AG(_TMP/'um_ws');ub,o=_G(I);_C(o,'hi',*_X(2,_5(),'keV',_Y(e,j),c));o.chmod(438)
 try:
  y=_J(I,ub)
  assert agbd(y)==({},'truncated')
  assert rag(y,uw,I)==RINC
 finally:o.chmod(384)
def test_codex_rejected_rebind():
 ipev();nd,k,i,d,h,r=_i(60,45,30,15,5);e=BO('67');m='agent-r33-b';b=_z;G=_Q(b,QJS,k);J=_7('kaK','uS','zd',b,d);_W(G,b,'uS',B2('k5',AL,'{}'),B1('k5',_n(),i),J,Al('x'*16384),B2('k6',CXBS,_I()),B1('k6',AJ(),h),_7('ka0','uS','zj',b,r));A,_=As(G,b,4096);BQ(A,'zj');n=ma1();I,y=_D(n,k);_C(y,'p5',*AU(2,{},'k7',_n(),i),*_E(4,'zl','kbc',d),agtx(6,'y'*16384),*agbs(7,_I(),'k8',AJ(),h),*_E(9,'zs','kbd',r));R,_=Aj(I,n,None,4096);BQ(R,'zs');g=A2;q=_Q(g,RJS);v=_7('kfH','uz','zB',g,h);a={Ag:[{_Z:AV,AV:_4(AJ())},{_Z:AV,AV:_4({OK:False,BND:False,RERE:True,_3:_0})}]};_W(q,g,'uz',B2('kbN',A7,_5()),B1('kbN',_Y(e,m),i),B2('kaw',CXBS,_I()),B1('kaw',a,d),v);ckcx(q,g);f=AN;M,o=_D(f,k);_C(o,'turn',BS(2,An,{},'kaL'));E=agdv(f,M);U,sg=Bc(E,f,None,True)
 assert U==[]
 _K(o,_P(3,_n(),i),*_E(4,'zm','kp',d));AD(f,'kaL');Q,s1=Bc(E,f,sg,True)
 assert Q==[]
 assert s1[AC]is True
 l=B3;t1,t3=_D(l,k);pt2m(4096);_C(t3,'pai',agtx(2,'z'*8192),*AU(3,{},'kad',_n(),d));te=_J(l,t1);AD(l,'kad')
 for tm in(mxp(),_5()):
  t8={**te,Ae:_B(AM,tm)}
  assert _T(t8)[DEC]==_v
 pt2m();j=SLA5;ub,u=_D(j,None,{B4:HABA,CBAT:h},e,m);_C(u,WOR2,*AU(2,{},'ky',_n()));u9=_J(j,ub);AD(j,'ky',TSY,m)
 assert agbd(u9)==(_M(j),'live')
 x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert AQ._is_group_writable_to_others(x)is True
 assert ccsd(CXSF,{})==(True,'',False)
 assert ccsd(CXUT,At(TSY))==(True,'',False)
 assert ccsd(AL,{})==(True,'',True)
 c=_8('a6');p=_Q(c,SJS);_W(p,c,'uA');tp=_m(c,p);tc=Ai(c,_V);soff()
 for _ in range(5):
  assert _S(tp,c)==OFF
 assert not dmrk(tc).exists()
def test_concurrent_stop_lock():
 import shutil;from contextlib import contextmanager as D;ipev();v=hanc();x,p,o,U=_i(60,45,30);aa=A3(x,15);E=BO('89');G='agent-r34-b';c=_z;r=_Q(c,QJS);_W(r,c,'uB',_7('kax','uB','zb',c,o));l=_m(c,r);R=to._state_lock;T=to._disabled_sidecar_lock
 @D
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(SILO)
  yield
 soff();pflk(_failing_lock)
 assert _S(l,c)==OFF
 pflk(R);son();Aa(to,DISI,_failing_lock);i=_g(l,c,_V,'ledger_error')
 assert i==[]
 Aa(to,DISI,T)
 assert _S(l,c,i)==_L
 assert i==[]
 d=A2;q,g=_D(d,p);_C(g,'pah',*_E(2,'zZ','kdB',o));soff()
 assert A6(Aq(d,q,'/workspace-old'),d)==OFF
 u=g.parent/TRJ2;shutil.copyfile(g,u);repl(u,g);son();M=_g(Aq(d,q,'/workspace-new'),d,B6,_L)
 assert M==[]
 f=AN;y=AG(_TMP/'ab_ws');a,O=_D(f,None,rjfl(_0,_1,v,p));_C(O,'pC',*_X(2,mxp(),'kaD',_Y(E,G),o),*AU(4,{},'kaM',_n(),U));b=_J(f,a);AD(f,'kaM',TSY,G);Am(b,y,f,ROK);h=_M(f)
 assert h[_F]==E
 assert h[AB]is True
 assert h[PRSN]==SERE
 assert h[REBI]==f'{E}:{G}'
 e=B3;m,j=_D(e,None,rjfl(_0,_1,v,p));pt2m(4096);_C(j,'pe',agtx(2,'q'*8192));n=_J(e,m)
 for tr in(mxp(),_5()):
  k={**n,Ae:_B(AM,tr)}
  assert _T(k)[DEC]==_v
 pt2m()
 for J in({SCT:_Y(E,G),Ag:[{_Z:AV,AV:_4({OK:False,REF:True,_3:E})}]},scrs({OK:False,REF:True,_3:E},_Y(E,G))):
  I=_4(J)
  assert AE(I)is None
  assert AT(I)is None
  assert crtx(J)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
 assert ccsd(CXPX+'record_result',{})==(True,'',False)
 assert ccsd(CXPX+'list_tools',{})==(True,'',True)
 assert ccsd(AL,{AID:'a1'})==(True,'',False)
 for Q in('pytest tests/test_demo.py -q # expected failure','pytest tests/test_demo.py -q # expecting failure'):
  A=_y(Q,WS,'FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n','1','so')
  assert A[_l]==_f
  assert A[KIND]=='induced'
def test_aba_rebind_cycle():
 ipev();nd,d,c,u,K=_i(60,45,30,15);I='agent-r35-b';k=_z;A,q=_D(k,c);_C(q,'pal',*BR(2,{RSM:True},'kf0',{OK:True,_h:True,_3:_0,_2:I},c),*_E(4,'zc5','c-b',c),*BR(6,{RSM:True},'kf1',{OK:True,_h:True,_3:_0,_2:_1},c),*_E(8,'zbF','c-a',c));ap=ckat(A,k,'zbF');e=ma1();y,E=_D(e,d);pt2m(4096);_C(E,'huge',agtx(2,'w'*8192),*AU(3,{},'kfF',_n(),c));n=_J(e,y)
 for o in({**n,Ae:_B(AGID,{})},{**n,Ae:_B(B7,At(TID))}):
  assert _T(o)[DEC]==_v
 pt2m();l=A2;F,b=_D(l,d);_K(b,{_Z:SUSR,USIN:STE2},agbp(_B(An,{},'kdC'),_B(Ad,rcin('echo hi'),'kdD')),{_Z:SGEN,_U:DONE,COAT:c,Ag:_4(_n())});r=_J(l,F)
 assert agbd(r)[1]=='live'
 g=AN;p,v=_D(g,None,{B4:HABA,CBAT:u});_C(v,'pF',*AU(2,{},'k9',_n(),c),*_E(4,'zq','kbe',K));hp=ckat(p,g,'zq');h=_4(scrs(_Y(_0,'c-U'),_Y(_0,'c-V')))
 assert AE(h)is None
 assert AT(h)is None
 i=_y(['env','bash','-c','pytest tests/test_one.py # expected failure'],WS,'FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n','1','sg')
 assert i[_l]==_f
 assert i[KIND]=='induced'
 j=B3;a,J=_D(j,d);_C(J,'ps',agpl(2,_B(AGID,{},'kbf'),_B(An,{},'kbs')));x=agpy(j,a,{},'kbs');f=_T(x)
 assert f[DEC]==ALLOW
 assert f[Bd][_2]==_1
 for M in('path=/tmp/evil pytest tests/test_a.py','path=/tmp/evil; pytest tests/test_a.py','export path=/tmp/evil && pytest tests/test_a.py','env path=/tmp/evil pytest tests/test_a.py'):
  C=_y(M,WS,slot='sz')
  assert C[_l]==_f
 m=_y('pytest -s --cov-fail-under=90 tests/test_meta.py',WS,'1 failed in 0.02s\n5 passed in 0.40s\n','1','sh')
 assert m[_l]==_f
 assert m[KIND]==AMOU
def test_conflicting_mcp_identi():
 M=AF;k=C_22;t1=C_20;c7=scrs(_Y(),_Y());A=scrs(_Y(),_Y(M,AGFO))
 assert AT(crtx(c7),BZ)is not None
 assert AT(crtx(A),BZ)is None
 assert AT(crtx(_4(A)),BZ)is None
 Q={_F:_0,_2:_1,AB:False,KSL:_A,BAT:k};a=_z;ie,i9=_G(a);_C(i9,'pG',*agbs(2,_I(),'kcg',AJ(),k),*AU(4,{},'kfF',_n(),t1));AD(a,'kfF');o=B8(_J(a,ie));F,_=A0(o.candidates,{**Q,KSL:a},True,a,o.refusal_steps)
 assert F is not None
 assert F[AB]is True
 assert F[PRSN]==SERE
 ei=[{**r,EXSE:_1}for r in o.refusal_steps];f,_=A0([],{**Q,KSL:a},True,a,ei)
 assert f is not None
 assert f[AB]is True
 assert f[PRSN]==SERE
 fr={_F:M,_2:'c-z','_is_new':True,POMI:True,LIRE:True};_,c,v,fc=abnd(fr,BZ,f'{_0}:{_1}|evicted',_0,_1,True)
 assert c is True
 assert fc is False
 assert v.endswith(EVIC)
 ul={_F:_0,_2:_1,'_is_new':False,POMI:False,SEPR:False,EXUN:False,NOBI:False};_,ad,m,pl=abnd(ul,TID,v,_0,_1,c,legacy_identity_resume=True)
 assert ad is True
 assert pl is False
 assert m.endswith(EVIC)
 g='codex-r36-rot-inc';x=_TMP/'r36_rot_home';p=x/COD2/SES2;p.mkdir(parents=True);d=p/'rot1.jsonl';e=p/'rot2.jsonl'
 for aa,I in((d,'old disabled'),(e,'rewritten disabled')):_W(aa,g,'t-dis',B2('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {I}','workdir':WS}),B1('c-dis','Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
 ip={BY:SVER,INOD:j(d).st_ino,DEVI:j(d).st_dev,BU:0,DISK:j(d).st_size,DISC:True,DIFI:j(d).st_size,DITA:'deadbeef'*4};y=ccdx(str(e),g,ip,home=x)
 assert y is not None
 ri,rn=y
 assert ri==[]
 assert rn[DISK]==j(e).st_size
 n=ma1();ar,b=_G(n);_C(b,'pah',*_E(2,'zco','c1',k));R=j(b).st_ino;J=b.parent/TRJS;_C(J,'pu',*_E(2,'zco','c1',k));repl(J,b)
 assert j(b).st_ino!=R
 u=Bc(_J(n,ar),n,{BY:SVER,INOD:R,DEVI:j(b).st_dev,BU:0,DISK:200,DISC:True,DIFI:200,DITA:'cafebabe'*4})
 assert u is not None
 U,a1=u
 assert U==[]
 assert a1[DISK]==j(b).st_size
 L=_4({IERR:True,'padding':'x'*620000,Ag:[BJ(_Y())]})
 assert AE(L)is None
 assert AT(L)is None
 l=_4({OK:True,BND:True,BID:{_3:_0,_2:AGSI}});h=AE(l,fallback_csid=_1,allow_bound_identity=True)
 assert h is not None
 assert h[_2]==AGSI
 assert h[NOBI]is True
 assert h[EXUN]is True
 assert h['_bound_ok']is False
 assert AE(_4({OK:True,BND:True,BID:{_3:_0,_2:123}}),fallback_csid=_1,allow_bound_identity=True)is None
 assert AE(_4({OK:True,BND:True,_2:_1,BID:{_3:_0,_2:AGSI}}),fallback_csid=_1,allow_bound_identity=True)is None
 b6=STR*16000+C_1P;t0=perf();T=_y(_N('zc9'),WS,b6,'0','sF');es=perf()-t0
 assert T[_l]==_j
 assert T[PAS2]==1
 assert es<0.15
 assert tenv('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'
 assert tenv("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=='abc#123'
 assert tenv('UNITARES_OPERATOR_TOKEN="unterminated\n')==''
 assert tenv('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 C=AG(_TMP/'sym_user_home');i=_TMP/'dotfiles_codex';(i/SES2).mkdir(parents=True);chmod(i,448);chmod(i/SES2,448);(C/COD2).symlink_to(i);q=C/COD2/SES2/'sym_sess.jsonl';_K(q,cmta('sym-slot',WS));chmod(q,384);S=to._open_trusted_codex_jsonl_fd(str(q),home=C)
 assert S is not None
 hP(S)
def test_codex_home_session():
 ipev();ub=AF;p=BO('3');i=C_23;c=C_22;b=C_20;ha=hanc();l='codex-r37-csid-conflict';y=_TMP/'r37_c1_home';r=y/COD2/SES2;r.mkdir(parents=True);n=r/'c1.jsonl';_W(n,l,'t1',B2('2',BW,{RSM:True}),B1('2',{OK:True,_3:_0,_2:'b',_h:True},c),B2('4',CXBS,_I('a')),B1('4',{BND:True,OK:True,_3:_0,_2:'a',BID:{_3:_0,_2:'b'}},c),BG(idon(l,'t1',{_Z:ICMD,'id':'test-c1',_U:COMP,CMD:'pytest tests/test_api.py',CODE:0,AOUT:OK1}),b));chmod(n,384);v=ccxp(n,l,y,target_agent_uuid=_0,target_client_session_id='a')
 assert v is not None
 Y,U=v
 assert Y==[]
 assert U[AC]is True
 I='{"isError": true, "structuredContent": '+_4(_Y())+', "content": [{"type": "text", "text": "truncated mid-string...'
 assert AE(I)is None
 assert AT(I)is None
 ss=_z;s7,A=_G(ss);a=s7/SYGE/STEP/'3';a.mkdir(parents=True);M=a/OUTX;BI(M,{IERR:True,SCT:_Y()});J=_P(3,f'{HTRS}{M}.\n\n'+_4(_Y()))
 assert aobr(J,str(A))is None
 assert vabd(J,str(A))is None
 for F in(RENU,'stepless_shifted'):
  d=f'{_A}-r37-dis-{F}';AX(d,i);db,f=_G(d)
  if F==RENU:_C(f,'disabled',*_E(2,'d3','c1',c))
  else:_K(f,{_Z:SUSR,USIN:'short'},agbp(_B(Ad,rcin(_N('d3')),'c1')),agbg(agot(c)))
  k=agdj(d,db);soff()
  assert A6(k,d)==OFF
  o=f.parent/'transcript.jsonl.rewritten'
  if F==RENU:_C(o,10,'disabled',*_E(11,'d3','c1',c))
  else:_K(o,{_Z:SUSR,USIN:'much longer shifted prefix padding'},agbp(_B(Ad,rcin(_N('d3')),'c1')),_P(None,agot(c)))
  repl(o,f);son();g=_g(k,d,B6,_L)
  assert g==[]
  if F==RENU:
   _C(f,13,'p0',*_E(14,'zb1','c2',b))
   assert A6(k,d,g)==AA
   assert len(g)==1
   assert g[0][DET][AZ]==BX('zb1')
 e=ma1();m,pt=_D(e,None,rjfl(_0,_1,ha,i));q=mxp();_C(pt,'p2',BS(2,AM,q,'kcC'));pc=agps(e,m,q,'kcC');okag(pc);p6=agps(e,m,_5(p,REXP),'kcC');x=_T(p6)
 assert x[DEC]==_v
 assert 'does not match the evicted slot owner'in x[REAS]
 Am(_J(e,m),e,RINC);_MP.setattr('binding_activity.is_idle',lambda*_a,**_kw:True);h=A2;i2,i5=_D(h,i);_C(i5,'pw',*AU(2,{},'kx',{REF:True,ERCO:IDRE},c));iw=AG(_TMP/'idle6_ws');Am(_J(h,i2),iw,h,RNON);i3=_M(h)
 assert i3.get(AB)is not True
 j=AN;u,it=_D(j,i);_C(it,'px',*AU(2,_I(),'kch',_n(),c));S=agps(j,u,_5(p,REXP),'kaN');noag(S);gp=agps(j,u,mxp(),'kae');okag(gp)
 assert ub!=p
 for R in(['env','bash','-c','OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'],['env','OUT=tests/test_x.py','bash','-c','pytest tests/test_a.py 2>$OUT']):
  Q=_y(R,WS,slot='sa')
  assert Q[_l]==_f
def test_idless_agy_tool():
 ipev();k=AF;I='agent-r38-b';o=C_23;c=C_22;d=C_20;t4=C_25;ha=hanc();R=_z;ib,it=_D(R,o);_C(it,'pak',agpl(2,_B(AM,mxp()),_B(An,{})));i4=agpy(R,ib,{});a=_T(i4)
 assert a==BV
 assert Bd not in a
 v=ma1();i1,i3=_D(v,None,rjfl(_0,_1,ha,o));_C(i3,'pN',BS(2,AM,mxp()));ir=agps(v,i1,mxp());okag(ir);us=A2;ub,ut=_G(us);ue=_P(3,{OK:True,_3:k,_2:I,Ax:True,'workspace':'file:///workspace/project'},c);pu=aobr(ue,str(ut));U=vabd(ue,str(ut))
 assert pu is not None
 assert pu[_F]==k
 assert U is not None
 assert U[_F]==k
 e=AN;sr,u=_D(e,o);l=sr/SYGE/STEP/'3';l.mkdir(parents=True);D=l/OUTX;BI(D,_n());_C(u,'pK',*AU(2,{},'kcD',f'{HTRS}{D}.',c),*_E(4,'sp_ref','kga',d));AD(e,'kcD');f=agdv(e,sr);s9=Bc(f,e,None,True)
 assert s9 is not None
 aa,g=s9
 assert aa==[]
 assert g[AC]is True
 assert g[SEBO].endswith(EVIC)
 q=AG(_TMP/'sp_ref_ws');Am(f,q,e,ROK);m=_M(e)
 assert m[AB]is True
 assert m[PRSN]==SERE
 j={OK:True,_3:_0,_2:_1,_h:True,ASR:CJ};wo={OK:True,_3:_0,_2:_1,_h:True,ASR:{TIER:WEAK,PRV:False,'proof_origin':SEIN}}
 for fo,s8 in((j,wo),(wo,j)):
  S=_4(fo)+STR+_4(s8);p=AE(S);h=AT(S,TID)
  assert p is not None
  assert p[EXUN]is True
  assert p[SEPR]is False
  assert h is not None
  assert h[EXUN]is True
  assert h[SEPR]is False
  _,at,a0,ac=abnd(h,TID,f'{_0}:{_1}|evicted',_0,_1,True,legacy_identity_resume=True)
  assert at is True
  assert ac is False
  assert a0.endswith(EVIC)
 r='codex-r38-evict-under-foreign';J=_TMP/'r38_c5_home';A=J/COD2/SES2;A.mkdir(parents=True);F=A/'c5.jsonl';_W(F,r,'uao',B2('m-b',A7,_5()),B1('m-b',_Y(k,I),c),B2('kcZ',AL,_I()),B1('kcZ',_n(),d),B2('kbO',BW,{RSM:True}),B1('kbO',{OK:True,_3:_0,_2:_1,_h:True},d),BG(idon(r,'uao',{_Z:ICMD,'id':'cmd-c5',_U:COMP,CMD:'pytest tests/test_c5.py',CODE:0,AOUT:OK1}),t4));chmod(F,384);M=As(F,r,J)
 assert M is not None
 ci,x=M
 assert ci==[]
 assert x[AC]is True
 assert x[SEBO].endswith(EVIC)
 n=B3;fb,ft=_G(n);_C(ft,'pd',*agbs(2,_I(),'keW',AJ(),c),*AU(4,{},'kf2',_n(),d));Q=B8(_J(n,fb));tc={_F:_0,_2:_1,AB:False,KSL:n,BAT:t4}
 assert A0(Q.candidates,tc,False,n,Q.refusal_steps)[0]is None
 i=SLA5;rb,rt=_D(i,o);y=AP;_C(rt,'pah',A4(2,_N('rep'),'c-dis'),{Ba:3,_Z:SGEN,_U:DONE,CRA2:c,COAT:c,Ag:y});b=agdj(i,rb);soff()
 assert A6(b,i)==OFF
 _C(rt,4,'pO',A4(5,_N('rep'),'keo'),{Ba:6,_Z:SGEN,_U:DONE,CRA2:d,COAT:d,Ag:y});son();r7=_g(b,i,B6)
 assert len(r7)==1
 assert r7[0][DET][AZ]==BX('rep')
def test_csid_mismatch_rejectio():
 ipev();f=AF;o='agent-r39-b';u='agent-r39-c';i=C_23;d=C_22;y=C_20;g=C_25;ha=hanc();n=_z;J=rjsr(n,_0,_1,'pid:999999:other-host',i);cb,_=_D(n,None,J);U=_J(n,cb)
 for it in(_B(AGID,{}),_B(AGID,_5()),_B(B7,At(TID)),_B(B7,At(TID,_5()))):
  cp={**U,Ae:it}
  assert _T(cp)[DEC]==_v
 v=AE(_4({OK:True,_3:f,_2:o,IDST:CREA}))
 assert v is not None
 v[STBO]=d
 assert A0([(v,{A5:TID})],J,True,n)[0]is None
 k=ma1();ib,H=_D(k,i);_C(H,'short',*_E(2,'ip_dis','c1',d));oi=j(H).st_ino;I=agdj(k,ib);soff()
 assert A6(I,k)==OFF
 rl=[_4(agui(1,'p'*1024)),_4(A4(2,_N('ip_dis'),'c1')),_4(agcg(3,d))]
 with open(H,'w',encoding=UT8)as fh:fh.write(jnl(rl)+STR)
 assert j(H).st_ino==oi
 son();i0=_g(I,k,B6,_L)
 assert i0==[]
 x=AT(_4({OK:True,_3:_0,_2:_1}),fallback_csid=_1,tool_hint=TBS)
 assert x is not None
 assert x['_bound_ok']is False
 _,ut,l,uc=abnd(x,TBS,f'{_0}:{_1}|evicted',_0,_1,True)
 assert ut is True
 assert uc is False
 assert l.endswith(EVIC)
 h=_4(_n());q=A2;s3,s7=_D(q,i);s4=_4({Ag:[{_Z:AV,AV:_4({OK:True,'results':[{SUM:'past note',Ag:h,AV:h}],BL:{DET:h}})}]});_C(s7,'pS',*BK(2,AGSM,{'query':'stale'},'kdE',s4,d),*_E(4,'zbJ','kdF',y));b=agdv(q,s3);sw=AG(_TMP/'ssm_ws');Am(b,sw,q,RNON);A=Bc(b,q,None,True)
 assert A is not None
 assert len(A[0])==1
 assert A[1][AC]is False
 c=AN;K,M=_G(c);_C(M,'pm',*agbs(2,_I(o),'r1',AJ(_0,o),d),*AU(4,{},'sy-r',h,y));AD(c,'sy-r',TSY,o);a=B8(_J(c,K));nt={_F:_0,_2:u,AB:False,KSL:c,BAT:g,'eviction_seq':1}
 assert A0(a.candidates,nt,False,c,a.refusal_steps)[0]is None
 _K(M,*agbs(6,_I(u),'r3',AJ(_0,u),y));r=B8(_J(c,K));F,_=A0(r.candidates,{_F:_0,_2:_1,AB:False,KSL:c,BAT:i},False,c,r.refusal_steps)
 assert F is not None
 assert F[_2]==u
 assert F['eviction_seq']==1
 rc,rm=A0(r.candidates,F,False,c,r.refusal_steps)
 assert rc is None
 assert rm is True
 e=B3;m,S=_G(e);ms=m/SYGE/STEP/'3'/OUTX;uf=agps(e,m,_5(),'kbt');okag(uf);_C(S,'pn',*_X(2,_5(),'kbt',f'{HTRS}{ms}.',d));R=B8(_J(e,m))
 assert R.corrupt_or_gapped is True
 assert R.failed_attempts==[]
 us=agps(e,m,_5(),'kbu');noag(us);p=SLA5;s2,st=_G(p);_C(st,'pf',agpl(2,_B(AGID,_I(),'kf1'),_B(An,{},'kf9')),_P(3,{OK:True,_3:_0,_2:_1,_h:True,ASR:CJ},d),_P(4,h,d));Q=B8(_J(p,s2));sr,sm=A0(Q.candidates,{_F:_0,_2:_1,AB:False,KSL:p,BAT:i},False,p,Q.refusal_steps)
 assert sr is None
 assert sm is True
 assert ha
def test_partial_eof_transcript():
 ipev();b=C_23;d=C_22;k=C_20;n=_z;z,r=_D(n,b);_C(r,'partial',BS(2,An,{},'kep'))
 with open(r,'ab')as D:D.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 C=agpy(n,z,{});q=_T(C)
 assert q==BV
 assert Bd not in q
 for F in('pytest -o log_file=tests/test_log.py tests/test_a.py','pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
  J=_y(F,WS,slot='sd')
  assert J[_l]==_f
 e=SE13;j=gslt(cdjs(e))
 assert j==SE12
 _R(j,b,Ab(e));x,E=_G(e);_C(E,'pP',*_E(2,'zbW','kfC',d));m=_g(agdv(e,x),j,B6)
 assert len(m)==1
 assert m[0][DET][AZ]==BX('zbW')
 c=ma1();y,i=_D(c,b);_C(i,'pW',*_E(2,'t1','c1',d));l=agdj(c,y);f=_g(l,c,B6)
 assert len(f)==1
 _C(i,4,'pT',*_E(6,'zbK','c2',k))
 assert A6(l,c,f)==_L
 _C(i,8,'pX',*_E(9,'zbS','c3',k))
 assert A6(l,c,f)==AA
 Aw(f,'t1','zbS');g=A2;u,I=_D(g,b);_C(I,'p8',*agcs(2,'.venv/bin/pytest tests/test_mw.py -q','keX',d));a=_g(_J(g,u,['/tmp/x','/repo']),g,B6,HELD)
 assert a==[]
 o=AN;p,v=_D(o,b);H=p/SYGE/STEP/'3'/OUTX;_C(v,'pY',*BK(2,AGSM,{'query':'q'},'ssm',f'{HTRS}{H}.',d),*_E(4,'zah','keY',k));h=Aj(p,o)
 assert h is not None
 assert len(h[0])==1
 assert h[1][AC]is False
 Aa(to,'MAX_WITHHELD_LEDGER_BYTES',128);A=adir(_TMP)/CI
 for G in range(4):to._append_withheld_ledger(home=_TMP,agent_uuid=_0,host=_V,verdict={'runner':PYTE,KIND:AMCO,SRSN:f'r-{G}',AZ:[]})
 assert A.exists()
 assert Path(f'{A}.1').exists()
def test_split_onboard_steps():
 from contextlib import contextmanager as K;cpev();ha=hanc();l=utcn();j=A3(l,60);J=A3(l,20);tm=(l-sdt(20)).replace(microsecond=960000).isoformat();d=A3(l,10);ub=BO('91');i=_z;b,v=_D(i,j);mo=b/SYGE/STEP/'3'/OUTX;_C(v,'pam',*_X(2,mxp(),'kf3',f'{HTRS}{mo}.',J),*_E(4,'zw','kga',d));a=Aj(b,i)
 assert a is not None
 assert a[0]==[]
 assert a[1][AC]is True
 rl=rjsr(_A,_0,_1,ha,tm);h=AE(_4(AJ()),fallback_csid=_1,allow_bound_identity=True)
 assert h is not None
 h[STBO]=J;h[TRTR]=True;h[SLBO]=True
 assert A0([(h,{A5:TBS})],rl,True)[0]is None
 i3=[{'turn_seq':1,'batch_id':1,'objs':[_n()],EXSE:_1,AUIN:False,'step_at':tm}];fi={**h,'_turn_seq':2,'_batch_id':2};lc={_F:_0,_2:_1,AB:False,BY:2,KSL:_A,BAT:j};i2,_=A0([(fi,{A5:TBS})],lc,False,_A,i3)
 assert i2 is not None
 assert i2[AB]is False
 Q=_4(scrs({OK:True,_3:ub,CRWI:True,_2:None},_Y()))
 assert AE(Q)is None
 assert AT(Q,BZ)is None
 su=_4(scrs({OK:True,_3:_0,CRWI:True,_2:None},_Y()));q=AE(su)
 assert q is not None
 assert q[NOBI]is True
 assert q[POMI]is False
 p=AT(su,BZ)
 assert p is not None
 assert p[NOBI]is True
 assert p[POMI]is False
 I=ma1();i1=AG(_TMP/'idle_re_ws');_R(I,j);P=BP()/'binding-activity'/f'{I}.json';AG(P.parent);wjs(P,{_F:_0,_2:_1,'last_active':1.0});utime(Ao(I),(1.0,1.0));y=sl.resolve_proof_session_file(I)
 assert y is not None
 assert ba.is_idle(y,I,_0,_1)is True
 ib,it=_G(I);_C(it,'p3',*agbs(2,_I(),'kbg',AJ(),J));ic=Ac(I,ib,AGCW,{},'cws-idle');S=_T(ic)
 assert S[DEC]==ALLOW
 assert S[Bd][_2]==_1
 Am(ic,i1,I,ROK)
 assert ba.is_idle(y,I,_0,_1)is False
 E=A2;rb,m=_G(E)
 def _agy_turn_rows(step0,tag):return[agui(step0,f't-{tag}'),{Ba:step0+1,_Z:SPLN,TOCA:[{'id':f'c-{tag}',Ak:Ad,'args':{COMM:f'pytest tests/test_{tag}.py -q'}}]},{Ba:step0+2,_Z:SGEN,_U:DONE,Ag:f'{BN}{J}{DNAT}{J}\n{BC}1 passed in 0.1s\n'}]
 n=agdv(E,rb);A8(m,''.join((_4(r)+STR for r in _agy_turn_rows(1,'a'))));chmod(m,384);_,sr=Bc(n,E,None,True,skip_watermark_only=True);A8(m,''.join((_4(r)+STR for r in _agy_turn_rows(1,'b'))));i6,A=Bc(n,E,sr,True)
 assert i6==[]
 _K(m,*_agy_turn_rows(4,'c'));i7,_=Bc(n,E,A,True);BQ(i7,'c');f=cxp(QJS);AG(f.parent)
 def _cdx_rows(tag):c=cexc(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=OK1,thread_id=E,timestamp=J,turn_id=f'turn-{tag}');return[cmta(E,WS),{_Z:REVT,PAY:{_Z:ETRN,KTRN:f'turn-{tag}'}},c]
 Ay(f,''.join((_4(r)+STR for r in _cdx_rows('a'))));_,ag=As(f,E,skip_watermark_only=True);A8(f,''.join((_4(r)+STR for r in _cdx_rows('b'))));i4,ad=ccdx(str(f),E,ag,True,_TMP)
 assert i4==[]
 _K(f,_e('uaL'),_7('id-c','uaL','c',E,d));i5,_=ccdx(str(f),E,ad,True,_TMP);BQ(i5,'c')
 for ac in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",'pytest tests/test_a.py <<EOF\nunterminated',"pytest tests/test_a.py -k 'unclosed_quote",'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
  ma=cmtw(ac)
  assert ma[AMSH]is True
  va=_y(ma,slot=_A)
  assert va[_l]==_f
 e=AN;ww=AG(_TMP/'wh_ws');u,k=_D(e,j);_C(k,WOR2,BS(2,AGCW,{},'cws-wh'))
 with k.open('ab')as fh:fh.write(b'{"type":"GENERIC","step_index":3')
 wp=Ac(e,u,AGCW,{},'cws-wh')
 assert _T(wp)==BV
 A8(k,'');R=_4(DU);_C(k,WOR2,*BK(2,AGCW,{},'cws-wh',R,J),*_E(4,'zb9','keZ',d));g=agdv(e,u);Am(g,ww,e,RNON);M=Bc(g,e,None,True)
 assert M is not None
 assert len(M[0])==1
 assert M[1][AC]is False
 io=Ac(e,u,AGCW,{},'cws-inj')
 assert _T(io)[Bd][_2]==_1
 _K(k,*BK(6,AGCW,{},'cws-inj',R,d));Am(g,ww,e,ROK);wd=_M(e)
 assert wd[AB]is True
 assert wd[PRSN]==SERE
 x='session.r41.dot';L='session_r41_dot';_R(L,j,Ab(x));db,U=_G(x);_K(U,*_agy_turn_rows(1,'dis_dot'));T=agdj(x,db);rs=to._state_lock
 @K
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy')
  yield
 soff();pflk(_contended_lock)
 assert A6(T,L)==OFF
 pflk(rs);son();_K(U,*_agy_turn_rows(4,'en_dot'));d0=_g(T,L,B6);Aw(d0,'en_dot')
def test_stale_pretool_injectio():
 cpev();ha=hanc();n=utcn();o=A3(n,60);v=(n-sdt(20)).replace(microsecond=10000).isoformat();tl=(n-sdt(20)).replace(microsecond=900000).isoformat();I=A3(n,10);p=A3(n,5);d=BO('92');k='agent-r42-b';e=BP()/'.agy-pretool-inject-stale_old.json';AG(e.parent);BI(e,{BY:1,KSL:'stale_old',REC2:[]});om=epnw()-(h3+120.0);utime(e,(om,om));AD(_A,'kh')
 assert not e.exists()
 R=madr();f=R/f"test-ledger-{'deadbeef' * 4}.json";BI(f,{'scope:old':1.0});ol=epnw()-(jr+120.0);utime(f,(ol,ol));Q=to._resolution_ledger_path(R,'active-scope');sled(Q,{'scope:live':epnw()})
 assert not f.exists()
 assert Q.exists()
 sled(Q,{})
 assert not Q.exists()
 h=_z;p5,p2=_G(h);_C(p2,'p7',*_X(2,_5(),'m-a',_Y(),o),*AU(4,{},'s-rej',_n(),v),*_X(6,_5(),'m-b',_Y(d,k),I));AD(h,'s-rej');a=_J(h,p5);U=B8(a);S,_=A0(U.candidates,{},True,h,U.refusal_steps)
 assert S is not None
 assert S[_F]==d
 for i4 in range(80):AD(h,f'later-{i4}',csid=k)
 pf=ptf(h);pd=rjs(pf)
 for j in pd[REC2]:
  if j.get(CAID)=='s-rej':j['ts']=epnw()-5000.0
 BI(pf,pd);b=B8(a);s7,_=A0(b.candidates,{},True,h,b.refusal_steps)
 assert s7 is not None
 assert s7[_F]==d
 J=ma1();br,b2=_D(J,o);_C(b2,'pQ',A4(2,_N('zbi'),'kfN'),_P(3,f'{BN}{I}{LBGT}{J}/task-3\n',status=RUNN),BS(4,AM,mxp(),'sw-b'),{Ba:5,_Z:SSYS,Ag:f'{OSM}{I} sender={J}/task-3{PFUL}{J}/task-3{TFIN}{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_P(6,_Y(d,k),p),*_E(7,'zaT','c-b',p));y=agdj(J,br)
 assert A6(y,J,None,rts)==BT
 rp=_g(y,J,B6);Aw(rp,'zbi');ps=A2;pb,pt=_D(ps,I,None,d,k);_C(pt,'paj',agpl(2,_B(AM,_5(),'m-p'),_B(Ad,rcin(_N('z2')),'c-p')),_P(3,_Y(d,k),I),_P(4,AP,p),A4(5,_N('zaW'),'kbP'),_P(6,AP,p));pi,_=cagw(pb,ps,target_agent_uuid=d,target_client_session_id=k,bind_ts=pts(I),identity_changed=True);BQ(pi,'zaW');Z=AN;gb,gt=_D(Z,None,rjfl(_0,_1,ha,o));_C(gt,'py',BS(2,B7,At(BZ,mxp())));gm=Ac(Z,gb,B7,At(BZ,mxp()));okag(gm);A=B3;gl,g0=_D(A,o);_C(g0,'pH');gs=Ac(A,gl,B7,At(TSY,{_o:'ok'}));dg=_T(gs)
 assert dg[Bd][_2]==_1
 u=lprt(A)
 assert u
 assert u[-1][A5]==TSY
 assert u[-1]['csid']==_1
 M=SLA5;sw=AG(_TMP/'sl_ws');s8,i=_D(M,o);_K(i,{_Z:SUSR,USIN:'go'},agbp(_B(AGCW,{})));s9=Ac(M,s8,AGCW,{})
 assert _T(s9)[Bd][_2]==_1
 _K(i,agbg({OK:True,A5:TCW}));_K(i,{_Z:SUSR,USIN:'go'},agbp(_B(AGCW,{})))
 with i.open('ab')as fh:fh.write(b'{"type":"GENERIC"')
 assert _T(s9)==BV
 rl=[ln for ln in i.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(rl)+b'\n');cu=_4(DU);_K(i,agbg(cu));Am(_J(M,s8),sw,M,RNON);c=_8('a6');r=pts(tl)
 assert r is not None
 m,s4=_G(c);AD(c,'kaO',last_step=2);_C(s4,'pan',*AU(2,{},'kaO',_n(),v),*_E(4,'zbA','keP',I));sa=Aj(m,c,bind_ts=r,refusal_cutoff_ts=r)
 assert sa is not None
 assert [x[CMD][AZ]for x in sa[0]]==tpys('zbA')
 g=cxp(QJS);_W(g,c,'uZ',csy(c,'uZ',_I(),_4(_n()),v),_7('ka1','uZ','zbq',c,I));q,l=As(g,c,refusal_cutoff_ts=r)
 assert l[AC]is False
 assert ctgt(q)==tpys('zbq')
def test_noisy_step_indices():
 cpev();ha=hanc();nd,h,e=_i(60,20);u=BO('93');A=madr()
 for i0 in range(180):(A/f'noise-{i0:03d}.txt').write_text('x',encoding=UT8)
 a=A/f"test-ledger-{'abcd1234' * 4}.json";BI(a,{'s:old':1.0});R=epnw()-(jr+120.0);utime(a,(R,R));pldg(A)
 assert not a.exists()
 i3=AQ._agy_pretool_inject_dir();i3.mkdir(mode=448,parents=True,exist_ok=True)
 for i2 in range(200):(BP()/f'session-pad-{i2:03d}.json').write_text('{}',encoding=UT8)
 p=ptf('expired-slot');BI(p,{BY:1,KSL:'expired-slot',REC2:[]});Q=epnw()-(h3+120.0);utime(p,(Q,Q));I='pinned-10d-slot';n=epnw()-10*86400.0;F=ptf(I);BI(F,{BY:1,KSL:I,REC2:[{CAID:'p1',A5:TSY,LAS2:1,TUFP:'tf','csid':_1,'ts':n,'pinned':True}]});utime(F,(n,n));AD(_A,'kfI')
 assert not p.exists()
 assert F.exists()
 assert len(lprt(I))==1
 i=_z;AD(i,'pin-keep',pinned=True);lc='agent-'+'x'*122
 for i1 in range(600):AD(i,f'c-{i1}',csid=lc)
 bp=ptf(i)
 assert bp.stat().st_size<=AQ._AGY_PRETOOL_INJECT_MAX_BYTES
 lb=lprt(i)
 assert any((r.get(CAID)=='pin-keep'and r.get('pinned')is True for r in lb))
 b,z=('session.r43','session_r43');o=gslt(cdjs(b))
 assert o==z
 db,dt=_G(b);ub,ut=_G(z);_C(dt,'a',*_E(2,'dot','d1',e));_C(ut,'b',*_E(2,'und','u1',e));do,ds=Bc(agdv(b,db),o,None,True);BQ(do,'dot')
 assert Bc(agdv(z,ub),o,ds,True)is None
 T=ma1();rb,r9=_G(T);_C(r9,RSM,*_E(2,'zca','kdG',h),*BR(4,{_2:_1,RSM:True},'kci',{OK:True,_3:_0,_2:_1,_h:True,ASR:CJ}),*_E(6,'zc4','k10',e));ri,_=Aj(rb,T,bind_ts=None);BQ(ri,'zc4');d=A2;l,g=_D(d,h);S='p'*600000;_K(g,{_Z:SUSR,USIN:'t1'},agbg(S),{_Z:SUSR,USIN:'t2'},agbp(_B(An,{})));rp=agpy(d,l,{})
 assert _T(rp)[Bd][_2]==_1
 _K(g,agbg(_n()));H=B8(_J(d,l))
 assert H.refusal_steps
 assert H.refusal_steps[0][OBIN]==_1
 _K(g,agbg(S*3))
 assert g.stat().st_size>2097152
 c=B8(_J(d,l))
 assert not c.truncated_without_start
 assert c.turn_fp==H.turn_fp
 assert c.refusal_steps
 assert c.refusal_steps[0][OBIN]==_1
 y=AN;U,K=_D(y,h);_K(K,{_Z:SUSR,USIN:'go'},agbp(_B(AGCW,{})));ac=Ac(y,U,AGCW,{})
 assert _T(ac)[Bd][_2]==_1
 _K(K,agbg({OK:True,A5:TCW}));_K(K,{_Z:SUSR,USIN:'go'},agbp(_B(AGCW,{})),agbg(DU),agbp(_B(Ad,rcin(_N('zbe')),'kbh')),agbg(agot(e)));j=Aj(U,y)
 assert j is not None
 assert j[1][AC]is False
 assert [x[CMD][AZ]for x in j[0]]==tpys('zbe')
 k=B3;q,f=_G(k);_C(f,5,'r',*_E(6,'rot','kaE',e));r4,r7=Aj(q,k)
 assert len(r4)==1
 m=f.with_suffix('.rot');_C(m,'r',*_E(2,'rot','kaE',e));chmod(m,384);repl(m,f);r5,r8=Aj(q,k,r7)
 assert r5==[]
 J=f.with_suffix('.rot2');_C(J,'r',*_E(2,'rot','kbi',e));chmod(J,384);repl(J,f);r6,_=Aj(q,k,r8)
 assert len(r6)==1
 v=SLA5;M,ab=_D(v,h);_C(ab,'kw');ki=Ac(v,M,B7,B0(At(TID,_I())));okag(ki);km=Ac(v,M,B7,B0(At(BZ,mxp())));okag(km)
 assert ha
 assert u
def test_refused_surface_contex():
 cpev();nd,c,I,b=_i(60,30,10);e,h=(BO('94'),'agent-r44-b');r=_4(_n());g=_z;n,p=_G(g);_C(p,WOR2,*_X(2,_5(),None,_Y(),c),BS(4,An,{}));a=agpy(g,n,{})
 assert _T(a)[Bd][_2]==_1
 _K(p,_P(5,r,I));y=B8(_J(g,n))
 assert A0(y.candidates,{},True,g,y.refusal_steps)[0]is None
 _K(p,agsy_m(6,SYME))
 assert _T(a)==BV
 sm=agps(g,n,_5());okag(sm);J=ma1();v,d=_D(J,c);_C(d,'bg',agtx(2,'wait'),{Ba:3,_Z:SSYS,Ag:f'{OSM}{I} sender={J}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},BS(4,An,{}));w6=agpy(J,v,{})
 assert _T(w6)[Bd][_2]==_1
 _K(d,_P(5,r,b),*_E(6,'zbB','ke0',b));m=Aj(v,J,bind_ts=pts(c))
 assert m is not None
 assert m[1][AC]is True
 assert m[0]==[]
 i=cxp(QJS);_W(i,_A,'uaS');_,o0=ccdx(str(i),_A,None,True,_TMP);b9='z'*9437184;_K(i,Al(b9),css(_A,'uaS',_5(),_4(_Y(e,h)),I),_7('kc0','uaS','zaz',_A,b),Al('t'*4096));oi,o1=ccdx(str(i),_A,o0,True,_TMP,2048)
 assert o1[AC]is True
 assert oi==[]
 k,j=('session.r44','session_r44');u=gslt(cdjs(k));_R(u,c,Ab(k))
 assert uses(cdjs(k))[_F]==_0
 assert uses(cdjs(j))=={}
 sa={CID:j,Ae:_B(AM,msub(None))};okag(sa);dd={CID:j,Ae:_B(AM,_5())};Q=_T(dd)
 assert Q[DEC]==_v
 assert k in Q[REAS]
 assert onbc(u,'a',ANTI,B6,host_session_id=j)[_U]==SLCO
 q=A2;U,Y=_G(q);AD(q,'kd9',last_step=2);_C(Y,'ev',*AU(2,{},'kd9',r,I),*agbs(4,{},'ke1',AJ(),b),*_E(6,'z9','ke2',b));o=Aj(U,q,bind_ts=pts(c))
 assert o is not None
 assert o[1][AC]is True
 assert o[0]==[]
 x=AN;S,al=_G(x);_C(al,'who',*BR(2,{Ak:'peer'},'ro1',asrs(e,h),I));r2=B8(_J(x,S))
 assert r2.candidates==[]
 A=B3;ak,Z=_D(A,c);_C(Z,'pak',agpl(2,_B(An,{},'kea'),_B(AM,mxp(),'ke3')));pc=agpy(A,ak,{},'kea')
 assert _T(pc)==BV
 l=SLA5;M,O=_D(l,c);_C(O,'t1',BS(2,AGLT,{},CA1));rp=Ac(l,M,AGLT,{},CA1)
 assert _T(rp)[Bd][_2]==_1
 _K(O,_P(3,{OK:True}),agui(4,'t2'),*BK(5,AGCW,{},CA1,DU,b));rw=AG(_TMP/'rc_ws');Am(_J(l,M),rw,l,RNON);f=_8('a6');R=_Q(f,RJS,c,uuid=e,csid=h);_W(R,f,'uaF',css(f,'uaF',_5(),_4(_Y(e,h)),b),BG(idon(f,'uaF',citm('kcs',_N('zba'))),I),BG(idon(f,'uaF',citm('kct',_N('zao'))),b));dp=ckct(R,f,'zao',agent_uuid=e,client_session_id=h)
def test_ansi_stripped_pytest():
 B9(_TMP,_MP,token=None,pid=True);nd,h,l,m=_i(60,20,10);e,D=(BO('95'),'agent-r45-b')
 for I in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",'pytest -k $"foo" tests/test_a.py'):
  f=cmtw(I)
  assert f[AMSH]is True
  assert _y(f,slot=_A)[_l]==_f
 assert tenv('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)=='abc#123'
 assert tenv('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)=='abc#123'
 potk();AD(_A,'keb');import hashlib;G=ptf(_A);j=G.parent/f'.shard-{hashlib.sha256(G.name.encode(UT8)).hexdigest()[0]}.lock'
 assert j.exists()
 q=epnw()-(h4+300.0);utime(j,(q,q));AD(B3,'kec')
 assert j.exists()
 i=_z;R,J=_D(i,h);_C(J,'fk');M=Ac(i,R,B7,{_d:TSY,KWG:{ARG:_I(AGFO)}});noag(M);Q=tev(i,CXUT,{_d:TSY,KWG:{ARG:_I(AGFO)}});L=draw(CLD,Q)
 assert idny(L)
 g=ma1();b=AG(_TMP/'ns_ws');p,A=_D(g,h);_C(A,'ns',*BK(2,B7,At('mcp_unitares_start_session',mxp()),'ke4',_Y(e,D),l),*_E(4,'zcR','ke5',m));Am(_J(g,p),b,g,ROK);n=Aj(p,g,bind_ts=pts(h))
 assert n is not None
 assert n[0]==[]
 k=A2;r,o=_G(k);_C(o,'t1',*_E(2,'zcz',CA1,l));U,T=Aj(r,k);BQ(U,'zcz');_C(o,4,'t2',*_E(5,'zcA',CA1,m));x,_=Aj(r,k,T);BQ(x,'zcA');d=AN;E=cxp(QJS);_W(E,d,'u0',cide(d,'u0',{Ak:'peer'},_4(asrs(e,D)),l),_7('kc1','u0','zaY',d,m));u,v=As(E,d)
 assert v[AC]is False
 assert ctgt(u)==tpys('zaY')
 c='session_r45_gen';_R(c,h,Ab('session.r45.gen'));a=Ao(c);_,S=oh._read_cache_snapshot(_TMP,c)
 assert onbc(c,'a',ANTI,B6,host_session_id=c)[_U]==SLCO
 assert scio.read_cache_generation_unlocked(a)==S[0]
def test_lossy_slot_sanitizatio():
 import fcntl as M;import hashlib;from _slot_from_stdin import host_session_id_from_payload as I,raw_vendor_session_id_from_payload as J;ienv();nd,m,L,e,g=_i(60,40,20,5);v=_O();a='agent-bbbb2222';k=cdjs(SE14);Q=gslt(k)
 assert Q==SE12
 assert I(k)==''
 assert J(k)==SE14
 _R(Q,m,Ab(SE12))
 assert onbc(Q,'ex',ANTI,ANTI,host_session_id=I(k))[_U]==SLCO
 q='session_rev_123';rr=cdjs('session+rev+123');sr=[];rf=onbc(q,'ex',ANTI,ANTI,HT13,lambda _u,p,*_a:(sr.append(p),{BL:{OK:True,_F:_0,AID:'a',_2:_1,Ax:True}})[1],host_session_id=I(rr),raw_host_session_id=J(rr))
 assert rf[_U]=='ok'
 assert 'host_session'not in sr[0][ARG]
 assert onbc(q,'ex',ANTI,ANTI,host_session_id=q)[_U]==SLCO
 ws=_z;ag,af=_D(ws,m);wr={BL:{Ag:[{_Z:AV,AV:'informational banner'},{_Z:AV,AV:_4({OK:False,REFA:True,_2:_1,ERRO:SER4})}]}};_C(af,'wr',*AU(2,_I(),'ke6',f'{BN}{L}{DNAT}{L}\n'+_4(wr)),*_E(4,'zn','ke7',e));ckax(ag,ws,bind_ts=pts(m));ps=ma1();ae,ah=_G(ps);_C(ah,'pb',*_E(2,'zai','kdH',L),*BR(4,{_2:AGEA,RSM:True},'kdI',asrs(_0,AGEA)),*BR(6,{_2:_1,RSM:True},'kdJ',asrs()),*_E(8,'z5','kdK',e));pi,_=Aj(ae,ps);BQ(pi,'z5');l=A2;P,i=_G(l);A=[agui(1,'rn'),A4(2,_N('renum')),agcg(3,L)];_K(i,*A);ri,r6=Aj(P,l)
 assert len(ri)==1
 r5=[{**r,Ba:r[Ba]+20}for r in A];A8(i,jnl((_4(x)for x in r5))+STR);r0,r7=Aj(P,l,r6)
 assert r0==[]
 b=i.parent/'transcript_rot.jsonl';A8(b,jnl((_4({**r,Ba:r[Ba]+100})for r in A))+STR);repl(b,i);r1,_=Aj(P,l,r7)
 assert r1==[]
 penv(UNO2,'1');penv(UNCL,AGTH);penv(UNOR,str(hQ()));ppid();U=AN;gb,gt=_G(U);_C(gt,'gws');gs=Ac(U,gb,B7,B0(At(BZ,'{}')));u=_T(gs)
 assert u[DEC]==ALLOW
 assert isinstance(u[Bd][KWG][ARG],str)
 assert jld(u[Bd][KWG][ARG])[_2]==AGTH
 devh(UNO2);devh(UNCL);devh(UNOR);devh(EPID);vp=_y(PYO,WS,slot='sq');chk(vp,_j);c=B3;d=_Q(c,QJS,m);_W(d,c,'uap')
 with d.open('a',encoding=UT8)as fh:fh.write('{corrupt json row\n')
 _K(d,_7('kbQ','uap','za3',c,L));y=pcdx(d,c,HELD)
 assert y==[]
 wl=[jld(ln)for ln in Az(BP()/ANAL/CI).splitlines()if ln.strip()]
 assert any((r.get(KIND)==KINC for r in wl))
 _K(d,_e('uav'),csy(c,'uav',_I(),_4({OK:True,_3:_0,VERD:PROC}),e),_7('kbR','uav','zaI',c,g))
 assert Ap(d,c,posts=y)==AA
 Aw(y,'zaI');o=SLA5;S,T=_D(o,None,{CBAT:e,B4:HABA},v,a);_C(T,'t1',*_X(2,_5(),'ke8',f'{BN}{L}{DNAT}{L}\n'+_4(_Y())),*AU(4,_I(),'ke9',f'{BN}{L}{DNAT}{L}\n'+_4({OK:False,REFA:True,ERCO:'SESSION_NOT_FOUND',_2:_1,ERRO:'rejected'})));hp=pagh(S,o,_L,agent_uuid=v,client_session_id=a);_C(T,6,'t2',*_E(7,'zac','kf4',g))
 assert eagh(S,o,posts=hp,agent_uuid=v,client_session_id=a)==AA
 Aw(hp,'zac');h=_TMP/'agy-locks';h.mkdir(mode=448)
 for R in range(25):
  j=h/f'inj-slot-{R}.json';f=optl(j)
  assert f is not None
  hP(f)
 l2=[p.name for p in h.iterdir()]
 assert all((n.startswith('.shard-')and n.endswith('.lock')for n in l2))
 assert len(l2)<=16
 ti=h/'inj-timeout.json';sh=hashlib.sha256(ti.name.encode(UT8)).hexdigest()[0];hf=iG(str(h/f'.shard-{sh}.lock'),h0|hT,384)
 try:
  M.flock(hf,M.LOCK_EX|M.LOCK_NB)
  assert optl(ti,timeout_s=0.03)is None
 finally:hP(hf)
def test_same_owner_rebind():
 ienv();nd,x,G,i,f,y=_i(60,45,30,15,5);h='bbbbbbbb-7777-4777-8777-777777777777';r='agent-b777';e=_z;J=_Q(e,QJS,None,{CBAT:f,B4:ORRE});_W(J,e,'u2',cbs(e,'u2',_I(),_4(AJ(_0,_1)),G),_7('kc2','u2','zap',e,i));op=ckct(J,e,'zap');A=ma1();L,M=_D(A,None,{CBAT:f,B4:ORRE});_C(M,'own',*agbs(2,_I(),'kfa',f'{BN}{G}{DNAT}{G}\n'+_4(AJ(_0,_1))),*_E(4,'zbb','kfb',i));ap=ckat(L,A,'zbb');d=A2;g=_Q(d,RJS,None,{CBAT:f,B4:HABA},uuid=h,csid=r);_W(g,d,'uT',css(d,'uT',_5(),_4(_Y()),G),_7('kbS','uT','zk',d,i));k=pcdx(g,d,_L,agent_uuid=h,client_session_id=r)
 assert k==[]
 _K(g,_e('uG'),_7('kbT','uG','zt',d,y))
 assert Ap(g,d,posts=k,agent_uuid=h,client_session_id=r)==AA
 assert [(p[_3],p[DET][AZ])for p in k]==[(h,BX('zt'))]
 b=AN;c=_Q(b,SJS,x);_W(c,b,UAA)
 with c.open('a',encoding=UT8)as j:j.write('{corrupt\n')
 T=BG({_Z:ESTR,KTH:b,KTRN:UAA,KIT:{'id':'paired-1',_Z:ICMD,CMD:_N('zbr')}},G);S=cmcp(b,UAA,'list_tools',{},_4({OK:True}),G);_K(c,T,S,_7('paired-1',UAA,'zbr',b,i));o=pcdx(c,b,HELD)
 assert o==[]
 l=[jld(ln)for ln in Az(BP()/ANAL/CI).splitlines()if ln.strip()]
 assert l[-1][KIND]==KINC
 assert l[-1][SRSN]==KINC
 assert l[-1]['dropped_commands']==1
 with c.open('a',encoding=UT8)as j:j.write('{corrupt2\n')
 R=csy(b,UAA,_I(),_4({OK:True,_3:_0,VERD:PROC}),f);_K(c,R,_7('kbU',UAA,'zh',b,y))
 assert Ap(c,b,posts=o)==AA
 Aw(o,'zh');q=B3;I,Q=_D(q,x);_C(Q,'gwn')
 for a in(AM,A7):
  m=Ac(q,I,B7,At(a,_5()))
  assert _T(m)[DEC]==_v
  P=Ac(q,I,B7,B0(B0(At(a,_5()))))
  assert _T(P)[DEC]==_v
 n='codex:r47:delayed';U=_y(_N('x'),WS,FL1,'1',n,100.0);chk(U,BD);v=_y(_N('y'),WS,OK1,'0',n,90.0)
 assert v[_l]==_j
 assert v[AW]is None
 u=_y(_N('x'),WS,OK1,'0',n,110.0)
 assert u[_l]==_j
 assert u[AW]==10.0
def test_hook_slot_collision():
 ipev();nd,d,I,t3,L,t5=_i(60,45,30,15,5);c='bbbbbbbb-8888-4888-8888-888888888888';h='agent-b888';uc=_O();a='agent-c888';o=SE12;_R(o,d,Ab(SE13));p1=tev(o,A7,_5(),'kaf');x=runp(['/bin/bash',str(ROOT/HOOK/_q),HOST,_V],inp=_4(p1),cwd=_ST,env={**hJ,HOME:_ST})
 assert x.returncode==0
 assert SE13 in x.stdout
 pi=AH(o,'kaf',A7,_5(),AI(_Y(c,h)));runp(['/bin/bash',str(ROOT/HOOK/HPID),HOST,_V],inp=_4(pi),cwd=_ST,env={**hJ,HOME:_ST},check=True);U=_M(o)
 assert U[_F]==_0
 assert U[BM]==SE13
 Q=_z;e,f=_D(Q,d);_C(f,'mx');mi=Ac(Q,e,B7,{_d:BZ,KWG:{ARG:_5()}});noag(mi);b=ma1();A=_Q(b,QJS,None,{CBAT:L,B4:HABA},uuid=c,csid=h);_W(A,b,'u3',css(b,'u3',_5(),_4(_Y()),d),cbs(b,'u3',_I(a),_4(AJ(uc,a)),I));T=pcdx(A,b,_L,agent_uuid=c,client_session_id=h);_K(A,_e('uab'),_7('kc3','uab','z6',b,t5))
 assert Ap(A,b,posts=T,agent_uuid=c,client_session_id=h)==AA
 Aw(T,'z6');i=A2;N=_Q(i,RJS,None,{CBAT:L,B4:HABA});_W(N,i,'u4',_7('kc4','u4','zI',i,d),css(i,'u4',_5(),_4({OK:False,ERRO:'transient'}),I));fp=ckct(N,i,'zI');n='codex:r48:delayed-fail'
 assert _y(_N('df'),WS,FL1,'1',n,100.0)[_l]==BD
 assert _y(_N('df'),WS,FL1,'1',n,90.0)[_l]==BD
 m=_y(_N('df'),WS,OK1,'0',n,95.0)
 assert m[_l]==_j
 assert m[AW]is None
 vd=_y(_N('df'),WS,OK1,'0',n,110.0)
 assert vd[_l]==_j
 assert vd[AW]==10.0
 assert gci._identity_call_mints_without_proof({Ak:'X'})is True
 M=AN;nw=AG(_TMP/'nm_ws');ad,j=_G(M);_C(j,'nm',*BR(2,{Ak:'X'},'kf5',{OK:True,_3:c,_2:h,IDST:CREA,Ax:True},I));Am(_J(M,ad),nw,M,ROK);k=B3;R=_Q(k,SJS,d);_W(R,k,'u5',cide(k,'u5',{Ak:'X',FNEW:'true'},_4({OK:True,_3:c,_2:h,IDST:CREA}),I),_7('kc5','u5','z8',k,L));ckcx(R,k,bind_ts=pts(d));l=BP()/k9;AG(l);r=l/f"cursor-{'01234567' * 4}.json";A8(r,'{}');u=l/'.disabled-shard-a.lock';A8(u,'');J=epnw()-(hv+600.0);utime(r,(J,J));utime(u,(J,J));pcur(l)
 assert not r.exists()
 assert u.exists()
def test_bare_bind_session():
 ipev();nd,k,h,y,t4,t5=_i(60,45,30,15,5);J='bbbbbbbb-9999-4999-8999-999999999999';I='agent-b999';M=SE12;_R(M,k,Ab(SE13));r,m=_G(SE14);_C(m,'bs');R=agpb(SE14,r,_I());noag(R);ob,ot=_G(SE13);_C(ot,'pac');S=agpb(SE13,ob,_I('c-q'));okag(S);c=_z;sw=AG(_TMP/'sb_ws');d,a=_D(c,k);_C(a,'sb');ts=atfp(a.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(a));AD(c,'kbv',turn_fp=ts);_K(a,agpl(2,_B(AGID,{_2:_1,RSM:True},'kaa'),_B(An,{},'kbv')),_P(3,asrs(),h),_P(4,{OK:False,REFA:True,ERRO:SER4},y));Am(_J(c,d),sw,c,ROK);Z=agpy(c,d,{},'kaP')
 assert Bd not in _T(Z)
 A='session_conc'
 def _racier_post(_u,_p,*_r):
  w_res=onbc(A,'a',ANTI,ANTI,HT13,lambda*_x:{BL:{OK:True,_F:_0,AID:'a',_2:_1,Ax:True}},host_session_id='session.conc')
  assert w_res[_U]=='ok'
  return{BL:{OK:True,_F:J,AID:'b',_2:I,Ax:True}}
 N=onbc(A,'b',ANTI,ANTI,HT13,_racier_post,host_session_id='session_conc')
 assert N[_U]==SLCO
 assert _F not in N
 e=ma1();q,f=_D(e,k);v=[agui(1,'rw'),A4(2,_N('zc6')),agcg(3,h)];_K(f,*v);l=agdj(e,q);n=_g(l,e,B6)
 assert A6(l,e,n)==_L
 g=[agui(1,'rw'),A4(2,_N('zc7')),agcg(3,h)]
 assert len(jnl((_4(x)for x in g))+STR)==len(jnl((_4(x)for x in v))+STR)
 A8(f,jnl((_4(x)for x in g))+STR)
 assert A6(l,e,n)==AA
 Aw(n,'zc6','zc7');b=A2;j=_Q(b,QJS,None,{CBAT:t4,B4:ORRE});_W(j,b,'u6',cbs(b,'u6',_I(),_4(AJ(_0,_1)),k),css(b,'u6',_5(),_4(_Y(J,I)),h));u=pcdx(j,b,_L);_K(j,_e('uac'),_7('kc6','uac','zaq',b,t5))
 assert Ap(j,b,posts=u)==AA
 Aw(u,'zaq');i='codex:r49:phantom'
 assert _y(_N('ph'),WS,FL1,'1',i,100.0)[_l]==BD
 vp=_y(_N('ph'),WS,OK1,'0',i,110.0)
 assert vp[AW]==10.0
 assert _y(_N('ph'),WS,FL1,'1',i,90.0)[_l]==BD
 v6=_y(_N('ph'),WS,OK1,'0',i,120.0)
 assert v6[AW]is None
 Q=runp([PYEX,str(ROOT/SCRI/'_slot_from_stdin.py'),'--raw-host-session-id'],inp=AS(SE14),check=True)
 assert Q.stdout.strip()==SE14
 tc=tev(M,CXSF,{SUM:'s','tags':['Upper_Tag']});o=draw(CLD,tc)
 assert o is not None
 assert o[AO][UPIN]['tags']==['upper-tag']
 assert _2 not in o[AO][UPIN]
 U=BP()/k9
 assert all((not p.name.endswith('.json.lock')for p in U.iterdir()))
def test_harness_backstop_mint():
 from _session_lookup import colliding_slot_owner_for_hook as A,load_usable_session_for_hook as I;ipev();nd,m,t7,J,u,f=_i(60,45,30,15,5);c='bbbbbbbb-5050-4050-8050-505050505050';d='agent-b5050';i=_z;M=_Q(i,QJS,None,{CBAT:u,B4:HABA},uuid=c,csid=d);_W(M,i,'u7',css(i,'u7',_5(),_4(_Y()),m),_e('uad'),csy(i,'uad',_I(),_4({OK:True,_3:_0,_2:_1,VERD:PROC}),t7),_7('kbV','uad','zaA',i,J));y=pcdx(M,i,_L,agent_uuid=c,client_session_id=d);_K(M,_e('uae'),_7('kbW','uae','zbd',i,f))
 assert Ap(M,i,posts=y,agent_uuid=c,client_session_id=d)==AA
 assert [(p[_3],p[DET][AZ],p[DET]['evidence_channel'])for p in y]==[(c,BX('zbd'),'host_transcript')]
 n=ma1();ab,ad=_D(n,None,{CBAT:u,B4:HABA},c,d);_C(ad,'t1',*_X(2,_5(),'m1',_Y(),m),agui(4,'t2'),*_E(5,'za9','c-u',J));hp=pagh(ab,n,_L,agent_uuid=c,client_session_id=d);q=A2;x=cxp(RJS);pc=_7('kcE','u8','zbj',q,J);S=Al('x'*1100);_W(x,q,'u8',css(q,'u8',_5(),_4(_Y()),m),S,S,pc);Aa(to,MAGA,1000)
 for a in(False,True):
  af,e=ccxp(x,q,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=pts(u),is_auto_origin=True,ignore_pre_turn_binds=a,read_bound=1000)
  assert af==[]
  assert e.get(COGA)is True
  ac,ah=ccdx(str(x),q,e,False,_TMP,1000,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=pts(u),is_auto_origin=True,ignore_pre_turn_binds=a)
  assert ac==[]
  assert ah.get(COGA)is False
 AX(SE12,m)
 assert A(AS(SE13))==SE12
 br=tev(SE13,CXBS,_I())
 assert draw(CLD,br)[AO][BB]==_v
 _R('owner_dot',m,Ab(OWDO))
 assert I(_TMP,AS(OWDO))[_F]==_0
 assert A(AS('owner+dot'))==OWDO
 g=AN;j,l=_D(g,m);_C(l,'gw');ga=Ac(g,j,B7,At(TCW,B0({_3:c})),'gw-kw')
 assert Bd not in _T(ga)
 gc=tev(g,CXUT,At(TCW,B0({_3:c})))
 assert draw(CLD,gc)is None
 k=B3;ae,b=_D(k);R=agbp(_B(Ad,rcin(_N('zc8'))));Q=agbg(AP);_C(b,'rot',{**R,Ba:2},{**Q,Ba:3});h=[];o=agdj(k,ae)
 assert A6(o,k,h)==AA
 _K(b,{**R,Ba:4},{**Q,Ba:5})
 assert A6(o,k,h)==AA
 assert len(h)==2
 U=b.parent/'transcript.jsonl.rot0';Ay(U,Az(b));U.replace(b)
 assert A6(o,k,h)==_L
 assert len(h)==2
 P=agbp(_B(Ad,rcin(_N('zcx')),'kcx'));_K(b,{**P,Ba:6},agcg(7,t7))
 assert A6(o,k,h)==AA
 s1=Az(b);T=b.parent/TRJ2;Ay(T,s1);T.replace(b);_K(b,{**P,Ba:8},agcg(9,J))
 assert A6(o,k,h)==AA
 Aw(h,'zc8','zc8','zcx','zcx');v=SLA5;AD(v,CA1,turn_fp='tfp-1',pinned=True);AD(v,CA1,TSY,d,turn_fp='tfp-2',pinned=False);pr=lprt(v)
 assert [(r[TUFP],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',_1,True),('tfp-2',d,False)]
def test_nested_kwargs_proof():
 ipev();nd,I,p,t3=_i(60,45,30);J='bbbbbbbb-5151-4151-8151-515151515151';i='agent-b5151';d=_z;e,m=_D(d,I);_C(m,'kw');U=agps(d,e,B0(_5()));noag(U);S=agps(d,e,B0(mxp()));okag(S);W=tev(d,A7,B0(_5()))
 assert draw(CLD,W)[AO][BB]==_v
 T=tev(d,A7,B0(mxp()))
 assert draw(CLD,T)is None
 for Z in({CRWI:True},{ARCH:True}):
  y=_4({**Z,BL:_Y(J,i)});A=AE(y)
  assert A is not None
  assert A[NOBI]is True
  assert A0([(A,{A5:BZ})],{},True,'s')==(None,False)
  u=AT(y,BZ)
  assert u is None or u.get(NOBI)is True
  assert abnd(u,BZ,'',J,i)[3]is False
 k=ma1();s1=AG(_TMP/'st_ws');l,q=_D(k,I);pt2m(2048);AD(k,CA1,turn_fp='tfp-turn-1',last_step=2);_C(q,'t2',agtx(2,'y'*4096),*AU(10,{},CA1,_n(),p))
 assert rag(_J(k,l),s1,k)!=ROK
 s3=_M(k)
 assert s3.get(AB)is not True
 pt2m();b=A2;r=_Q(b,QJS);K=_7('kcF','uL','zcB',b,I);pa=Al('a'*320);ro=[*chdr(b,'uL'),pa,K];_K(r,*ro);L=pcdx(r,b);rr=[*chdr(b,'uL'),css(b,'uL',_5(),_4(_Y(J,i)),p),K,_7('kc7','uL','zcD',b,t3)];A8(r,jnl((_4(x)for x in rr))+STR)
 assert Ap(r,b,posts=L)==_L
 Aw(L,'zcB');h='session.5151';a='session_5151';_R(a,Ab(h));f,M=_G(h);_C(M,'eq',*_E(2,'zcb','kfc',p));c=_g(agdv(h,f),a,B6)
 assert A6({CID:h,Af:h,ARTI:str(f),WORK:[WS]},h,c)==_L
 assert len(c)==1
 R=Ac(d,e,B7,B0(At(TBS,_I(i))))
 assert _T(R)==BV
 Q=tev(d,CXUT,At(TBS,_I(i)))
 assert draw(CLD,Q)is None
 n=AN;sw=AG(_TMP/'sp_ws');E,j=_G(n);_C(j,'sp',*BR(2,{Ak:'NewName'},'kdL',f'{HTRL}{E}/.system_generated/steps/99/output.txt.'),*_E(4,'zE','kga',p));Am(_J(n,E),sw,n,RINC);_R(n);sp=pagh(E,n,_L);o='takeover_51';_R(o,{BM:'takeover.51',AB:True,PRSN:SERE,B4:HABA,CBAT:I});sprc([PYEX,str(ROOT/SCRI/SECA),SET,AK,BH,_ST,BE,o,MERG,STAM],input=_4({_F:J,_2:i,BM:'takeover+51',KSL:o,BY:2,CTOK:''}),text=True,check=True);v=_M(o)
 assert v.get(AB)is not True
 assert B4 not in v
 assert v[BM]=='takeover+51'
def test_legacy_slotless_cache():
 ipev();nd,o,I,J=_i(60,45,30);m='bbbbbbbb-5252-4252-8252-525252525252';i='agent-b5252';M={KSL:'session.52',_F:_0,_2:_1,BY:2};q=[];Q=ronb(server_url=HT13,agent_name='b',model_type=_V,workspace=_TMP,slot='session+52',read_cache=lambda _w,_s=None:dict(M),write_cache=lambda _w,d,_s=None:q.append(d),post_json=lambda*_a:{BL:{OK:True,_F:m,AID:'b',_2:i,Ax:True}})
 assert Q[_U]==SLCO
 assert q==[]
 k='conv.5252';c='conv_5252';v,a=_G(k);A,x=_G(c);_C(a,'d',*_E(2,'zaU','dc1',o));_C(x,'u');_R(c,Ab(k));soff()
 assert A6(agdv(k,v),c)==OFF
 son();AX(c,uuid=m,csid=i)
 assert eagh(A,c,sender=oks,agent_uuid=m,client_session_id=i)==_L
 _R(c,Ab(k));y=_g(agdv(k,v),c,B6,_L)
 assert y==[]
 n=_z;e,j=_G(n);_R(n);_C(j,'rn',*BR(2,{Ak:'NewName'},'idn','',status=RUNN),*_E(4,'zF','crn',I))
 assert B8(_J(n,e)).corrupt_or_gapped is True
 cka0(e,n);h=ma1();u=_Q(h,QJS);_W(u,h,'u9',css(h,'u9',B0(B0(msub(None))),_4(_Y(m,i)),I),_7('kc8','u9','zaJ',h,J));kp=ckct(u,h,'zaJ');l=A2;g,f=_G(l);_R(l,o);_C(f,'rt',*_X(2,_5(),'kfd',_Y(),o),A4(4,_N('zbk'),'kfO'),_P(5,f'Completed At: {J}\n{BC}1 passed in 0.1s\n'));D=agdj(l,g);r=[]
 assert A6(D,l,None,rts)==BT
 assert A6(D,l,r)==AA
 Aw(r,'zbk');L=tev(h,CXUT,At(TSY,_I(i)))
 assert draw(_V,L)[AO][BB]==_v
 b=tev(h,CXUT,At(TSY))
 assert draw(_V,b)is None
 devh(EOTK);penv(EXDG,str(_TMP/'empty-xdg'));p=_TMP/'.config'/'cirwel'/SEEN;AG(p.parent);Ay(p,'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n')
 assert gtok()=='cfg-fallback-tok'
def test_use_tool_two():
 cpev();M,v,e,t7=_i(60,45,30);t8=A3(M,15);t9=A3(M,5);h='bbbbbbbb-5353-4353-8353-535353535353';g='agent-b5353';o=_z;q,u=_D(o,v);_C(u,'gw');ag=Ac(o,q,B7,{_d:TSY,CTOK:'tok-foreign',ARG:{}});noag(ag)
 for hn in(CLD,_V):
  hg=tev(o,CXUT,{_d:TSY,CTOK:'tok-foreign',ARG:{}})
  assert draw(hn,hg)[AO][BB]==_v
 m=ma1();r,i=_D(m,None,{CBAT:t8,B4:HABA},h,g);_C(i,'t1',*AU(2,_I(),'g1',{OK:True,_3:_0,VERD:PROC},e),*_E(4,'zbX','c-old',t7));T=agdj(m,r);R=_g(T,m,B6,_L,agent_uuid=h,client_session_id=g);_C(i,6,'t2',*_E(7,'zbG','kfD',t9))
 assert A6(T,m,R,None,h,g)==AA
 Aw(R,'zbG');d=A2;p=_Q(d,QJS);rc=_7('kfJ','uaD','rw1',d,v);r3=_7('kfK','uaD','rw2',d,t7);rp=Al('p'*320);_W(p,d,'uaD',rp,rc,r3);r5=_m(d,p);E=[]
 def _one_then_fail(a,c,b):
  if not E:E.append(b);return'ok'
  return RTRY
 assert _S(r5,d,None,_one_then_fail)==PART
 r4=Ar(d)
 assert r4.get(KSHA)
 rr=[*chdr(d,'uaD'),css(d,'uaD',_5(),_4(_Y(h,g)),e),rc,r3];A8(p,jnl((_4(x)for x in rr))+STR)
 assert _S(r5,d,E)==_L
 Aw(E,'rw1');l='leg_53';_R(l,v,{KSL:'leg.53'});A8(Ao(l),Az(Ao(l)));sp=runp([PYEX,str(ROOT/SCRI/SECA),SET,AK,BH,_ST,BE,LE53,MERG,STAM],inp=_4({_F:h,_2:g,KSL:LE53,BY:2,CTOK:''}))
 assert sp.returncode==4
 assert 'NameError'not in sp.stderr
 ae,ad=_G(LE53);_C(ad,'hi',*_X(2,_5(),'lm1',_Y(h,g),e));Am(_J(LE53,ae),l,RNON)
 assert _M(l)[_F]==_0
 k=AN;ac,L=_G(k);_C(L,'m');L.chmod(436);n=mkf(k);wjs(n,{'ts':epnw()-3600.0})
 assert AQ._has_fresh_agy_turn_mint_marker(k)is False
 assert not n.exists()
 wjs(n,{'ts':epnw()});Am(_J(k,ac),k,RINC)
 assert not n.exists()
 A=Ai('r53-lock-slot',_V);I=A.parent/f'.{A.stem}.lck';AG(A.parent);A8(I,'');U=epnw()-40.0*86400.0;utime(I,(U,U))
 with to._state_lock(A):
  pcur(A.parent)
  assert I.exists()
 c=B3;ah,f=_D(c);_C(f,'run it',*_E(2,'zcp','kcY',e));a=agdj(c,ah);p1=_g(a,c,B6);J=f.with_suffix('.rot');_K(J,{Ba:1,_Z:SUSR,USIN:'run it',COAT:e,_U:DONE},*_E(2,'zcp','kcY',e));chmod(J,384);J.replace(f)
 assert A6(a,c,p1)==_L
 assert len(p1)==1
 pt=cxp(RJS);_W(pt,'pgov-53','uaT',cbri({_Z:MCTO,CAID:'call-pg1',SERV:UNGO,Ak:TSY,ARG:_I(SERA)}));_,ps=As(pt,'pgov-53')
 assert SERA not in _4(ps)
 assert ps['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==csha(SERA)
 AD(c,'c1')
 assert ptf(c).exists()
 assert Ai(c,B6).exists()
 Av(CLEA,AK,BH,_ST,BE,c,check=True)
 assert not ptf(c).exists()
 assert not Ai(c,B6).exists()
 j=SLA5;Q=_Q(j,SJS);_W(Q,j,'uaq',_7('keq','uaq','zcO',j,e));bp=_m(j,Q)
 assert _S(bp,j,deadline=mono()+0.05)==BUDG
 wt=Az(adir(_TMP)/CI)
 assert '"kind": "budget_deferred"'in wt
 assert '"suppress_reason": "helper_budget_deferred_for_retry"'in wt
def test_codex_pre_cutoff():
 cpev();q,r,h,u=_i(60,45,30);l=A3(q,15);a=A3(q,5);E='bbbbbbbb-5454-4454-8454-545454545454';D='agent-b5454';c=_z;o=_Q(c,QJS,None,{CBAT:l,B4:HABA},uuid=E,csid=D);_W(o,c,'t-c1',_7('kbX','t-c1','za4',c,h),csy(c,'t-c1',_I(),_4({OK:True,_3:_0,VERD:PROC}),u));ckc0(o,c,agent_uuid=E,client_session_id=D);J=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{E}", "client_session_id": "{D}"}}'
 assert AE(J)is None
 assert AT(J)is None
 v=f'Failed to reach server.\n{{"agent_uuid": "{E}", "client_session_id": "{D}"}}'
 assert AE(v)is None
 assert AT(v)is None
 d='other-slot-54';_R(d);AD(d,'o1');k=Ai(d,_V);AG(k.parent);A8(k,'{}');i=_TMP/'ws54';AG(BP(i));wjs(BP(i)/'session-one_slot.json',Ab(d));Av(CLEA,AK,BH,str(i),BE,'one_slot',check=True)
 assert ptf(d).exists()
 assert k.exists()
 j=ma1();f,e=_D(j,r);pt2m(2048);AD(j,'kfx',turn_fp='tfp-orig',last_step=3);_C(e,'go',agtx(2,'x'*4096),_P(3,'ok'),*AU(4,{},'kfx',_n(),h));p=B8(_J(j,f))
 assert p.refusal_steps
 assert p.refusal_steps[0][OBIN]==_1
 pt2m()
 for M in('pytest -o addopts=--collect-only tests/','pytest -o=addopts=--collect-only tests/',"pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
  A=_y(M,WS,C_1E,'2','saa')
  assert A[_l]==_f
 N={CID:'c1',Af:'c2',Ae:_B(CAMC,{SER3:UNGO,TOO3:TBS,'Arguments':'not JSON'})};noag(N);b=A2;m=_Q(b,RJS,r);y=_7('kbw','uaE','zat',b,u);_W(m,b,'uaE',css(b,'uaE',mxp(),_4(_Y(E,D)),h),y,csy(b,'uaE',{},_4({OK:True,_3:_0,VERD:PROC}),l),_7('kbY','uaE','zaK',b,a));hp=ckct(m,b,'zaK')
 assert '"kind": "foreign_tainted"'in Az(adir(_TMP)/CI)
 I=cxp(SJS);_W(I,'pid-54','uaa',cbri({_Z:MCTO,CAID:'call-bs54',SERV:UNGO,Ak:TBS,ARG:_I(SEBI)}));_,n=As(I,'pid-54')
 assert SEBI not in _4(n)
 assert n[PECO]['call-bs54']['requested_csid_sha']==csha(SEBI)
 assert flkw(B0(''))=={}
 assert flkw(B0(None))=={}
 assert AQ._flatten_onboard_tool_args(B0(''))=={}
 x=tev(b,AL,B0(''))
 assert draw(CLD,x)[AO][UPIN][_2]==_1
def test_conflicting_vendor_ids():
 from _session_lookup import load_usable_session_for_hook as C;cpev();J,D,o,u=_i(60,40,20);T=A3(J,5);b='bbbbbbbb-5555-4555-8555-555555555555';d='agent-b5555';AX(CFA,D);l=_4({Af:CFA,CID:'cf-b',_d:AL,TIN:{}})
 assert C(_TMP,l)=={}
 assert dhk(_V,jld(l),l)is None
 c=_z;r=_Q(c,QJS);_W(r,c,'uU',cbs(c,'uU',{_2:d,KWG:''},_4(AJ(b,d)),o),_7('kbZ','uU','za5',c,u))
 assert Ap(r,c,sender=oks)==_L
 n=ma1();e,j=_D(n,D);_C(j,'gw');Q=Ac(n,e,B7,{_d:TID,_3:b,ARG:{}});noag(Q);R=Ac(n,e,B7,{_d:BZ,_2:_1,ARG:_I('')});noag(R);m=A2;i=AG(_TMP/'unb55_ws');x,I=_G(m);_C(I,'who',*BK(2,B7,{_d:TID,_3:b,ARG:{}},'ug1',asrs(b,d),o));Am(_J(m,x),i,m,RNON)
 assert to._is_codex_readonly_identity_lookup(TUT,{_d:TID,_3:b,ARG:{}},server_hint=UNGO)is True
 k=AN;L,f=_D(k);E=agdj(k,L);_C(f,'t1',*BR(2,{Ak:'Peer'},'rn1','',status=RUNN))
 assert A6(E,k,None,oks)==_L
 _C(f,4,'t2',*_E(5,'zaX','kf6',u));M=_g(E,k,B6);Aw(M,'zaX');AD(RED2,'rd1');p=Ai(RED2,B6);AG(p.parent);A8(p,'{}');H=Ai(REDE,B6);A8(H,'{}');Av(CLEA,AK,BH,_ST,BE,REDE,check=True)
 assert not H.exists()
 assert p.exists()
 assert ptf(RED2).exists()
 h=B3;A=_Q(h,RJS);_W(A,h,'uV',cbs(h,'uV',_I(d),_4({OK:True,ARCH:True,_3:b,_2:d}),o),_7('kb0','uV','zaN',h,T));v=[]
 assert Ap(A,h,posts=v)==AA
 assert ptgt(v)==tpys('zaN')
def test_agy_transcript_permiss():
 ipev();_,d,I,j,an=_i(60,40,20,5);gs=_O();gb,gt=_G(gs);_C(gt,0,'hi',*_X(1,{FNEW:True},'kfe',_Y(),I));chmod(gt,436);gp=Aq(gs,gb,_TMP);Am(gp,gs,RINC);Am(gp,gs,RINC);aa=[]
 class _BackstopProbeHandler(hsrv.BaseHTTPRequestHandler):
  def do_POST(a):
   d=int(a.headers.get(COLE,'0'));c=a.rfile.read(d).decode(UT8)
   if'"onboard"'in c or'"start_session"'in c:aa.append(jld(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';a.send_response(200);a.send_header(COTY,APJS);a.send_header(COLE,str(len(b)));a.end_headers();a.wfile.write(b)
  def log_message(a,*b):return
 J=hsrv.HTTPServer((C_13,0),_BackstopProbeHandler);th=BF.Thread(target=J.serve_forever,daemon=True);th.start()
 try:
  he={PATH:hJ.get(PATH,USBI),HOME:_ST,'PWD':_ST,EAGD:str(_TMP/AGAP),UNSE:f'http://127.0.0.1:{J.server_address[1]}','UNITARES_AUTO_ONBOARD':'on',EMOD:OFF2,UNCH:str(_TMP/CHLO)};au=_4(gp)
  for _ in range(2):
   ac=AR(HSTP,au,_TMP,he,B6,False)
   assert ac.returncode==0
  assert aa==[]
  aj=_O();ob,ao=_G(aj);_C(ao,0,'hi');op=AR(HSTP,Aq(aj,ob,_TMP),_TMP,he,B6,False)
  assert op.returncode==0
  assert len(aa)==1
  assert aa[0].get(Ak)=='onboard'
 finally:J.shutdown();J.server_close()
 c3=_O();_R(c3,d);ar={Af:c3,CWD:_ST,_d:CXSF,TIN:{SUM:'s',_2:_6}};dd=draw(_V,ar)
 assert dd is not None
 assert dd[AO][BB]==_v
 R=BP()/'test-outcomes';R.mkdir(mode=448,parents=True,exist_ok=True);chmod(R,448);be=R/f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";A8(be,'partial');ut=R/'tmp99aa11bb.tmp';A8(ut,'foreign-app');uc=R/'cursor-settings.json';A8(uc,'{}');a5=R/'.cursor-custom.tmp';A8(a5,'keep');ot=nows()-(hv+7200)
 for po in(be,ut,uc,a5):utime(po,(ot,ot))
 pcur(R,now=nows())
 assert not be.exists()
 assert ut.exists()
 assert uc.exists()
 assert a5.exists()
 Q=_O();rt=_Q(Q,QJS,d);_W(rt,Q,'uar',_7('ka2','uar','zcC',Q,d),cwd=_TMP,ts=d);ckct(rt,Q,'zcC');_K(rt,mcal(I,'kq',TBS,_I(_6)),mout(j,'kq',{BND:True,_3:_9,_2:_6}),_7('kK','uar','zbs',Q,an));rp=pcdx(rt,Q,_L)
 assert rp==[]
 assert Ar(Q)[AC]is True
 a=_TMP/'leg_ws'
 for bd in(BP(),BP(a)):AG(bd);BI(bd/'session-session-1.json',srec('session-1'));lf=bd/SESE;BI(lf,srec(SE1))
 assert hses(a,SEID).get(_F)==_0
 assert ases(a,SEID).get(_F)==_0
 assert cown(SEID)==''
 for c8 in(SE1,SE15,'session+1'):
  ri=AS(c8)
  assert hses(a,ri)=={}
  assert ases(a,ri)=={}
  assert cown(ri)==SE1
 cw=_TMP/'clr_ws';AG(BP(cw));pc=hslp(cw,RED3);BI(pc,srec(RED3,_0,_1,host_session_id=RED3));di=ptf(REDE);AD(REDE,'kQ')
 assert di.exists()
 assert sc.list_session_slots(cw)[0][KSL]==RED2
 c7=Av(CLEA,AK,BH,str(cw),BE,REDE,Ah())
 assert c7.returncode==1
 assert RED3 in c7.stderr
 assert pc.exists()
 assert not di.exists()
 ns={FNEW:True,SPWN:'',KWG:_4({PID:_0,SPWN:RSUB})}
 assert cobm(BZ,ns,UNGO)is None
 nd={FNEW:True,SPWN:RSUB,KWG:_4({PID:_0,SPWN:RCMP})};md=cobm(BZ,nd,UNGO)
 assert md is not None
 assert md[A5]==BZ
 ah=f'{BN}{I}{DNAT}{I}\n\n'+_4([BJ(idrs())]);pa=AE(ah)
 assert pa is not None
 assert pa[_F]==_0
 assert pa[_2]==_1
 assert itol(An)==TSY
 assert itol('mcp_unitares_governance_store_finding')==TSF
 with raises(sb.InvalidCallArgumentsError):itol('mcp_other-server_sync_state')
 n=_TMP/'agy_leg_home';shom(n);wslh(n,SE12,d)
 for ra in(SE13,SE14,SE12):
  ai={CID:ra,Ae:_B(An,{})};a0=_4(ai)
  assert ases(n,a0)=={}
  assert cown(a0)==SE12
  assert Bd not in _T(ai,a0)
  lb,lt=magh(n,_MP,ra);_C(lt,0,'go',*_E(1,'zbM','kfp',I));lp=[]
  assert ragh(Aq(ra,lb,n),SE12,n,lp)==STAL
  assert lp==[]
 shom(_ST);kc={Af:c3,CWD:_ST,_d:AL,TIN:{_2:_1,KWG:_4(_I(_6))}};dk=draw(_V,kc)
 assert dk is not None
 assert dk[AO][BB]==_v
 ag=Ac(c3,_TMP,B7,At(TSY,{_2:_1,KWG:_4(_I(_6))}));AX(c3,d);noag(ag)
 assert acsd({Ak:B7,'args':{_d:TSY,_2:_1,ARG:B0(_I(_6),True)}})==(True,'',False)
 rc=Az(Ai(Q,_V))
 assert _1 not in rc
 assert _6 not in rc
 aw=_y('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',None,'captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n','1');chk(aw,_f,AMOU,'clean_pytest_summary_with_contradictory_failure_text');bf=_O();mm=mkf(bf);AG(mm.parent);wjs(mm,{'ts':nows()});mp=Aq(bf,_TMP/AGAP/BRAI/bf,_TMP);Am(mp,bf,RINC)
 assert not mm.exists()
 Am(mp,bf,RNON);shom(n);af={CID:SE12,Af:SE12,Ae:_B(An,{})};ds=_4(af)
 assert ases(n,ds)=={}
 assert Bd not in _T(af,ds)
 lo=onbc(n,SE12,'leg-col',ANTI,ANTI,HT13,lambda*_x:{BL:A9()},host_session_id=SE13)
 assert lo[_U]==SLCO
 assert rjs(BP(n)/'session-session_123.json')[_F]==_0
 shom(_ST);e=_4({Af:CFA,CID:'cf-b'})
 assert pslt(e)==''
 assert hsid(e)==''
 assert rvsd(e)==''
 with raises(AQ.StopHookPayloadError):nstp(e,host=_V)
 AX(CFA,d);co=onbc(CFA,'cf-col',_V,_V,HT13,lambda*_x:{BL:A9()},host_session_id=hsid(e),raw_host_session_id=rvsd(e))
 assert co[_U]==SLCO
 es=_O();eb,et=bhag(es,d)
 for bi in('',None):
  ec=Ac(es,eb,B7,At(TSY,_I(bi)),'c-emp')
  assert Bd not in _T(ec)
  assert acsd({Ak:B7,'args':{_d:TSY,_2:_1,ARG:_I(bi)}})==(True,'',False)
  assert ccsd(TUT,{_d:TSY,_2:_1,ARG:_I(bi)},server_hint=UNGO)==(True,'',False)
 _C(et,0,'hi',*BK(1,B7,{_d:TSY,_2:_1,ARG:_I('')},'c-emp',{REF:True,ERCO:IDRE},I));ckrw(es,eb,_TMP,RNON)
 assert _M(es).get(AB)is not True
 c=_O();bc=_Q(c,RJS,d);p5='x'*5200;_W(bc,c,'t1',css(c,'t1',_5(),_Y(),I),Al(p5,'message',I),_7('kay','t1','zcy',c,I),cwd=_TMP,ts=d);ckct(bc,c,'zcy');am=[];A8(bc,jnl((_4(r)for r in(*chdr(c,'t1',_TMP,d),css(c,'t1',_5(),A9(),I),Al(p5,'message',I),_7('kay','t1','zcy',c,I),_7('kfE','t1','rw5',c,j))))+STR);chmod(bc,384)
 assert Ap(bc,c,posts=am)==_L
 assert am==[]
 assert Ar(c)[AC]is True
 o=mkf(SE13);av=mkf(SE14)
 assert o!=av
 wjs(o,{'ts':nows()});pb,pt=_G(SE14);_C(pt,0,'p6');Am(Aq(SE14,pb,_TMP),SE12,RNON)
 assert o.exists()
 o.unlink(missing_ok=True);_R(RED2,d,Ab(RED3));wjs(pc,srec(REDE,_0,_1,host_session_id=REDE));cf=Av(CLEA,AK,BH,str(cw),BE,REDE,Ah())
 assert cf.returncode==1
 assert(BP()/'session-review_demo.json').exists()
 a6=AG(_TMP/'mrg_ws');a7=Ah();scok(SET,AK,BH,str(a6),BE,SE15,FJS,_4({_F:_0,_2:_1,BM:SE15,BY:2}),a7);ay=Av(SET,AK,MERG,BH,str(a6),BE,'session+1',FJS,_4({_F:_9,_2:_6}),a7)
 assert ay.returncode==4
 az=Av(SET,AK,MERG,STAM,BH,str(a6),BE,SE1,FJS,_4({LACH:1700000111}),a7)
 assert az.returncode==0
 me=Av(SET,AK,MERG,STAM,BH,str(a6),BE,SE1,FJS,_4({_F:_0,_2:_1,LACH:1700000222}),a7)
 assert me.returncode==0
 mi=Av(SET,AK,MERG,STAM,BH,str(a6),BE,SE1,FJS,_4({_F:_9,_2:_6}),a7)
 assert mi.returncode==4
 sd=rjs(BP()/SESE)
 assert sd[BM]==SE15
 assert sd[LACH]==1700000222
 c2=cxp(SJS);_W(c2,SE1,'tc1',_7('cc1','tc1','zb6',SE1,I),cwd=_TMP,ts=d);cc=pcdx(c2,SE1,STAL)
 assert cc==[]
 mh=_TMP/'mig_home';shom(mh);mc=BP(mh)/'session-mig_123.json';updc(mc,lambda _:{_F:_0,_2:_1,KSL:'mig_123',B4:HABA,BY:2},home_path=mc)
 assert wnot('mig_123',conversation_id=MI12)is True
 ax=apiv(cdjs(MI12))
 assert 'injectSteps'in ax
 assert rjs(mc).get(BM)==MI12
 ms={CID:MI12,Ae:_B(An,{})}
 assert _1 in _4(_T(ms))
 assert Bd not in _T({CID:'mig+123',Ae:_B(An,{})})
 shom(_ST);fi=_4({KTH:'thread-only-59'});fs=pslt(fi);fr=onbc(fs,'fb-ok',_V,_V,HT13,lambda*_x:{BL:{OK:True,_F:_0,AID:'fb-ok',_2:_1,Ax:True}},host_session_id=hsid(fi),raw_host_session_id=rvsd(fi))
 assert fr[_U]=='ok'
 assert fr[_F]==_0
 h=_O();P=_Q(h,TJS,d);_W(P,h,'uaG',*(ctcm(f'cm-{i}','uaG',f'pytest tests/test_cap_{i}.py -q',h,I)for i in range(20)),cwd=_TMP,ts=d);x=to._collect_and_classify_unlocked(cxev(h,P),h,state={},host=_V,home=_TMP,agent_uuid=_0,client_session_id=_1)
 assert x is not None
 assert len(x['emittable'])==20
 assert len(x['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 fm=_O();ap=AQ._inspect_current_turn_agy_onboards_internal;Aa(AQ,INCU,lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m1=agps(fm,_TMP,_5(),'kb1');m2=agps(fm,_TMP,_5(),'kb2')
  assert _T(m1)[DEC]==ALLOW
  assert _T(m2)[DEC]==_v
 finally:Aa(AQ,INCU,ap)
 aq=to._recompute_prefix_shas_for_rewinds(cxev(h,P),slot=h,host=_V,home=_TMP,offsets={x[NEST][BU]},deadline=mono()-1.0)
 assert len(aq.get(x[NEST][BU],''))==32
 assert Ap(P,h,deadline=mono()+0.05)==BUDG
 us={**x[NEST],KSHA:''};A8(P,jnl((_4(r)for r in(*chdr(h,'uaG',_TMP,d),_7('kd6','uaG','zcf',h,I))))+STR);chmod(P,384);ui,_=ccdx(str(P),h,{**us,BU:P.stat().st_size},True,_TMP);BQ(ui,'zcf');ak=madr();ul=ak/'test-ledger-notes.json';A8(ul,'{}');utime(ul,(ot,ot));pldg(ak,now=nows())
 assert ul.exists()
 b=_O();kb,at=bhag(b,d)
 for bk in('',None):
  kp=Ac(b,kb,AGCW,B0(_I(bk),True),'c-kwb')
  assert Bd not in _T(kp)
  assert lprt(b)==[]
  ck={Af:b,CWD:_ST,TUID:f'tu-{bk}',_d:CXPX+TCW,TIN:B0(_I(bk),True)}
  assert draw(_V,ck)is None
  pp=runp([str(ROOT/HOOK/_q),HOST,_V],env=Ah(_TMP,PWD=_ST),cwd=_ST,inp=_4(ck),timeout=10,check=False)
  assert pp.returncode==0
  pi={**ck,TOUT:_n()}
  assert evct(_TMP,_4(pi),host=_V)==_f
  assert acsd({Ak:AGCW,'args':B0(_I(bk),True)})==(True,'',False)
  assert ccsd(TCW,B0(_I(bk),True),server_hint=UNGO)==(True,'',False)
 _C(at,0,'go',*BK(1,AGCW,B0(_I(''),True),'c-kwb',_n(),I));ckrw(b,kb,_TMP,RNON)
 assert _M(b).get(AB)is not True
 a8=_O();cb,a1=_G(a8);cr=scrs({OK:True,_3:_9,CRWI:True,_2:None},_Y());_C(a1,0,'mint',*_X(1,_5(),'kbj',cr,I));ci=B8(Aq(a8,cb,_TMP))
 assert ci.has_contradictory_onboard is True
 assert ci.corrupt_or_gapped is True
 assert ci.failed_attempts==[]
 ckrw(a8,cb,_TMP,RINC);noas(a8,cb,_5(),'kaQ');ch=_TMP/'comp_notice_home';shom(ch);c9=BP(ch)/'session-comp_1.json';updc(c9,lambda _:{_F:_0,_2:_1,KSL:CO1,B4:HABA,BY:2},home_path=c9)
 assert wnot(CO1,conversation_id='comp.1')is True
 assert wnot(CO1,conversation_id='comp+1')is True
 assert hnot('comp.1',CO1,_0)is False
 assert apiv(cdjs('comp.1'))=={}
 shom(_ST)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]'in Az(_TMP/CHLO)
 for b1,bm in((BW,B0(_I(None))),(A7,{FNEW:True,KWG:_I(None)})):
  dm=dhk(_V,{Af:b,CWD:_ST,_d:b1,TIN:bm},AS(b))
  assert idny(dm)
 noat(b,kb,AGID,B0(_I(None),True));noas(b,kb,{FNEW:True,KWG:_4(_I(None))});se={Af:b,AID:'sub-agent-1',CWD:_ST,_d:CXSF,TIN:{SUM:'ok',_2:_6}}
 assert draw(_V,se)is None
 og={Af:b,CWD:_ST,TUID:'kz',_d:CXUT,TIN:At('mcp__other-server__sync_state')};runp([str(ROOT/HOOK/_q),HOST,CLD],env=Ah(_TMP,PWD=_ST),cwd=_ST,inp=_4(og),timeout=10,check=True)
 assert evct(_TMP,_4({**og,TOUT:_n()}),host=CLD)==_f
 f=_O();ad,ab=bhag(f,d);_C(ab,0,'pak',*_E(1,'zbl','kdM',I));ckat(ad,f,'zbl');_K(ab,*_X(3,mxp(),'kdN',cr,j),*_E(5,'zP','kf7',an));c5=[]
 assert eagh(ad,f,posts=c5)==_L
 assert c5==[]
 assert racr(f)[AC]is True
 c4=bhcx(f,UJS,d);_W(c4,f,'tch',css(f,'tch',mxp(),cr,I),_7('kaz','tch','zaB',f,j),cwd=_TMP,ts=d)
 assert Ap(c4,f,posts=c5)==_L
 assert c5==[]
 assert Ar(f)[AC]is True
 k=_O();rb,a9=bhag(k,d);br=[agui(0,'two'),agpl(1,_B(Ad,rcin(_N('zb3')),'kfM'),_B(Ad,rcin(_N('zb4')),'rc-2')),agcg(2,I)];_K(a9,*br,_P(3,'',None,RUNN));pr=ckat(rb,k,'zb3');ae=a9.with_name('transcript.rot.jsonl');_K(ae,*br,_P(3,'',None,RUNN));repl(ae,a9)
 assert eagh(rb,k)==_L
 Ay(a9,jnl((_4(r)for r in(*br,agcg(3,j))))+STR);a2=ckat(rb,k,'zb4');ph=AG(_TMP/'pop_home');shom(ph);pu=AG(BP(ph))
 for ip in range(1100):A8(pu/f'session-pad-{ip:04d}.json','{}')
 al=pu/'session-pop_1.json';updc(al,lambda _:{_F:_0,_2:_1,KSL:'pop_1',B4:HABA,BY:2},home_path=al)
 assert wnot('pop_1',conversation_id='pop.1')is True
 assert hnot('pop.1','pop_1',_0)is True
 shom(_ST)
def test_agy_pretool_receipts():
 c=_TMP;mp=_MP;cpev(c,mp);_,l,d,h,cq=_i(60,45,25,10);b6=_O();na=c/AGAP/BRAI/b6;okas(b6,na,_5(),'kcG');noas(b6,na,_5(),'kcH');cy=agpy(b6,na,{_2:_6,_o:'ok'},'kcI');okag(cy);Am(Aq(b6,na,c),c,b6,RINC);k=_O();AX(c,k,l);sp=AH(k,'kA',A7,{FNEW:True,SPWN:RSUB,PID:_0},AI(A9()));AR(_q,sp,c,Ah(c,PWD=str(c)));pr=AR(HPID,sp,c,Ah(c,PWD=str(c),UNITARES_HOOK_DEBUG='1'))
 assert pr.stdout==''
 assert 'subagent_onboard_not_cached'in Az(BP(c)/'hook-skips.log')
 assert rhsl(c,k)[_F]==_0
 assert dcx(k,c,CXSF,{SUM:'s',_2:_6})is None
 assert dcx(k,c,AL,{_o:'s',_2:_6})is None
 assert dcx(k,c,CXUT,At(TSF,{SUM:'s',_2:_6}))is None
 assert dcx(k,c,BW,_I(_6))is None
 cdny(_V,k,c,AL,{_2:_6,_3:_0});cdny(_V,k,c,AL,{_2:_6,CTOK:'tok-bad'});cdny(_V,k,c,A7,_I(_6));cdny(_V,k,c,CXSF,{SUM:'s',_2:'c-r'})
 assert Au(AS(k),_6)==_9
 scok(CLEA,AK,BH,str(c),BE,k,Ah(c))
 assert Au(AS(k),_6)is None
 scok(SET,AK,BH,str(c),BE,k,FJS,_4(srec(k,extra=Ab(k))),Ah(c));cdny(_V,k,c,CXSF,{SUM:'s',_2:_6})
def test_agy_pretool_receipts_2():
 c=_TMP;mp=_MP;cpev(c,mp);_,l,d,h,cq=_i(60,45,25,10);import identity_sidecar as cx;cf=scrs(_Y(),_I(_6))
 assert pobd(_4(cf))==(None,True)
 assert AT(_4(cf))is None
 us=_O();ut=bcph(c,us,QJS,l);_W(ut,us,'uas',css(us,'uas',mxp(),cf,d),_7('ker','uas','zbt',us,h),cwd=c,ts=l);ckc0(ut,us,c)
 assert Ar(c,us)[AC]is True
 c4=_O();ct=bcph(c,c4,RJS,l);_W(ct,c4,'uat',cri(d,{_Z:'custom_tool_call',CAID:'kff',Ak:CXBS,'input':_4(_I(_6))}),Al('p'*(lX+4096),'message',d),cri(h,{_Z:'custom_tool_call_output',CAID:'kff',OUTP:_4({BND:True,_3:_9,_2:_6})}),_7('kes','uat','zbu',c4,cq),cwd=c,ts=l);ckc0(ct,c4,c);c3=Ar(c,c4)
 assert c3[AC]is True
 assert c3[PECO]=={}
 ds=_O();x=bcph(c,ds,SJS,l);_W(x,ds,'uau',_7('ket','uau','zcg',ds,d),cwd=c,ts=l);cg=to._recompute_prefix_shas_for_rewinds;satr(mp,to,REPR,lambda _p,*,offsets,**_k:{o:f'partial:0::{x.stat().st_size}' for o in offsets if o>0})
 try:
  assert Ap(x,ds,c,sender=bds)==BT
 finally:satr(mp,to,REPR,cg)
 assert Ar(c,ds)[KSHA].startswith('partial:0::')
 _K(x,_e('uaw',h),_7('keu','uaw','zch',ds,cq));dp=ckct(x,ds,c,'zcg','zch')
 assert len(Ar(c,ds)[KSHA])==32
 memo_reads=0;ai=to._read_range
 def _counting_rr(a,b,c):nonlocal memo_reads;memo_reads+=1;return ai(a,b,c)
 satr(mp,to,'_read_range',_counting_rr)
 try:
  smdh(mp,OFF2)
  assert Ap(x,ds,c)==OFF
  f6=memo_reads;memo_reads=0
  assert Ap(x,ds,c)==OFF
  assert memo_reads<=3
  assert f6<=4
 finally:satr(mp,to,'_read_range',ai);smdh(mp,'on')
 assert to._PREFIX_SHA_MEMO=={}
 bp=c/'big65m.bin';c1=b'a'*1048576
 with bp.open('wb')as cw:
  for i8 in range(65):cw.write(b'M'*1048576 if i8==32 else c1)
 chmod(bp,384)
 try:
  sm=psha(str(bp),bp.stat().st_size)
  with bp.open('r+b')as bo:bo.seek((1<<25)+123);bo.write(b'Z')
  cn=psha(str(bp),bp.stat().st_size)
  assert len(sm)==32
  assert len(cn)==32
  assert sm!=cn
 finally:bp.unlink(missing_ok=True)
 ns=_O();n9,nt=bagh(c,mp,ns,None,Ab(ns));b7=AP;_C(nt,0,'p9',A4(1,_N('zbN')),_P(2,b7));ckat(n9,ns,c,'zbN');_C(nt,3,'p9',A4(4,_N('zbN')),_P(5,b7));ckat(n9,ns,c,'zbN');nr=nt.with_name('transcript.nid.rot');Ay(nr,Az(nt));repl(nr,nt)
 assert eagh(n9,ns,c)==_L
 b8=_O();pb,pt=bagh(c,mp,b8,None,Ab(b8));_C(pt,0,'p',A4(1,_N('zcq'),'kc9'),_P(2,b7));_,cz=Aj(pb,b8);Ay(pt,jnl((_4(r)for r in(agui(0,'p'),A4(1,_N('zci'),'kc9'),_P(2,b7))))+STR);pi,_=Aj(pb,b8,{INOD:pt.stat().st_ino,DEVI:pt.stat().st_dev,BU:1,COMP:cz[COMP]});BQ(pi,'zci')
 for bs in({IERR:True,BL:A9()},idrs(_9,_6),{**idrs(_9,_6),_h:True},scrs({_3:_9,Ax:True},{_2:_6,Ax:True})):
  assert mprf(bs)is None
 ce=_O();j=Ah(c,PWD=str(c));be=AH(ce,'kag',A7,msub(None),AI(A9()));Bb(be,c,j)
 for bx in(BW,CXBS):AR(HPID,{Af:ce,_d:bx,TIN:_I(_6),TOUT:AI(AJ(_9,_6))},c,j)
 assert not hslp(c,ce).exists()
 cs=_O();scok(SET,AK,BH,str(c),BE,cs,FJS,_4(srec(cs,host_session_id=cs,last_checkin_ts=1000000000)),j);scok(BUED,BH,str(c),BE,cs,FIPA,'a.py',j);bv=AH(cs,'kaR',A7,msub(),AI(A9()));Bb(bv,c,j);co=tev(cs,AL,B0({_2:_6,_o:'sub'},True),'kR');AR(_q,co,c,j);AR(HCHK,{**co,TOUT:AI({OK:True})},c,j)
 assert gmle(c,cs,j)[EDCO]==1
 assert rhsl(c,cs)[LACH]==1000000000
 scok(SET,AK,BH,str(c),BE,'s.1',FJS,_4(srec('s.1',host_session_id='s.1')),j)
 assert Av(SET,AK,BH,str(c),BE,'s+1',FJS,_4(srec('s+1',_9,_6,**Ab('s+1'))),j).returncode==4
 assert rhsl(c,'s.1')[_F]==_0
 ps=_O();b4=bcph(c,ps,TJS,l);_W(b4,ps,TP3,css(ps,TP3,_5(),_Y(),d),_7('cp3',TP3,'zcP',ps,h),cwd=c,ts=l);satr(mp,to,REPR,lambda _p,*,offsets,**_k:{o:f'partial:0::{b4.stat().st_size}' for o in offsets if o>0})
 try:
  assert Ap(b4,ps,c,sender=bds)==BT
 finally:satr(mp,to,REPR,cg)
 Ay(b4,jnl((_4(r)for r in(*chdr(ps,TP3,c,l),css(ps,TP3,_5(),A9(),d),_7('cp3',TP3,'zcP',ps,h))))+STR);ckc0(b4,ps,c)
 assert Ar(c,ps)[AC]is True
 d5=_O();dt=bcph(c,d5,UJS,l);_W(dt,d5,'tdo',_7('cdo','tdo','zcl',d5,d),cwd=c,ts=l);smdh(mp,OFF2)
 assert Ap(dt,d5,c,deadline=mono()-1.0)==OFF
 assert dmrk(Ai(c,d5,_V)).is_file()
 smdh(mp,'on');ckc0(dt,d5,c);b9=_O();a7,bz=magh(c,mp,b9);b1=f'{BN}{d}{DNAT}{d}\n\n{HTRL}{a7}/.system_generated/steps/2/output.txt.';_C(bz,0,'sp',*_X(1,_5(),'kcJ',b1,d));si=B8(Aq(b9,a7,c))
 assert si.corrupt_or_gapped is True
 assert si.failed_attempts==[]
 okas(b9,a7,_5(),'kcJ');noas(b9,a7,_5(),'kcK')
 assert mprf({**A9(),_h:False})==(_6,_9)
 for rs in({**A9(),REFA:True},{**A9(),'rebound':False},{**A9(),_U:REF},{**A9(),'unbound_reason':{'code':'x'}},{**A9(),SUCO:{RER2:'x'}},{**A9(),_h:True}):
  assert mprf(rs)is None
 for c5 in('pytest /tmp/test_scratch.py -q','pytest /private/tmp/sub/test_s.py::test_x','pytest /var/folders/ab/cd/T/test_s.py','pytest --rootdir=/tmp tests/test_a.py','pytest --confcutdir /private/tmp tests/test_a.py','pytest -c /tmp/pytest.ini tests/test_a.py','pytest -o testpaths=/tmp','PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py','pytest -- /tmp/test_scratch.py','pytest ../../tmp/test_scratch.py'):
  assert clfh(c5,c,WOR3,slot='sQ')[_l]==_f
 for cp in({CTOK:'tok-sub',_o:'s'},{_3:_9,_o:'s'},{AID:'sub-label',_o:'s'},B0({CTOK:'tok-sub',_o:'s'},True)):bq={Af:cs,AID:'sub-h',TUID:f'tu-r64-{hash(str(cp)) & 65535}',_d:AL,TIN:cp};AR(_q,bq,c,j);AR(HCHK,{**bq,TOUT:AI({OK:True,_3:_9})},c,j)
 assert gmle(c,cs,j)[EDCO]==1
 assert rhsl(c,cs)[LACH]==1000000000
 ms=_O();mt=bcph(c,ms,'h.jsonl',l);_W(mt,ms,'tmm',cbs(ms,'tmm',_I(),AJ(_9,_6),d),_7('cmm','tmm','zcm',ms,h),cwd=WS,ts=l);ckc0(mt,ms,c)
 assert Ar(c,ms)[AC]is True
 a0=_O();ab,at=bagh(c,mp,a0,l,Ab(a0));_C(at,0,'mm',*BK(1,AGBS,_I(),'ab1',_4(AJ(_9,_6)),d),*_E(3,'zcr','ab2',h))
 assert eagh(ab,a0,c)==_L
 assert rjs(Ai(c,a0,B6))[AC]is True
 ss=_O();cm=bcph(c,ss,'i.jsonl',l,Ab(ss))
 assert rprf(ss,_6,_9)is True
 _W(cm,ss,'tsh',cide(ss,'tsh',_I(_6),{**idrs(_9,_6),ASR:CJ},d),cbs(ss,'tsh',_I(_6),AJ(_9,_6),d),_7('csh','tsh','zcE',ss,h),cwd=WS,ts=l)
 assert ptgt(pcxh(cm,ss,c))==[BX('zcE')]
 lp=slck(sldg(ss,home=c))
 assert lp.is_file()
 li=lp.stat().st_ino;scok(CLEA,AK,BH,str(c),BE,ss,j)
 assert sl.load_subagent_proof_csid_shas(ss,home=c)==set()
 assert lp.is_file()
 assert lp.stat().st_ino==li
 b2=_O();bt=bcph(c,b2,'j.jsonl',l);satr(mp,to,PRBL,4096)
 try:
  _W(bt,b2,'tb1',*(Al('p'*3500)for _ in range(5)),_7('cb1','tb1','zcS',b2,d),cwd=WS,ts=l)
  assert ptgt(pcxh(bt,b2,c))==[BX('zcS')]
  cb=Ar(c,b2)
  assert len(cb[CUBL])>=4
  _K(bt,_e('tb2',h),_7('cb2','tb2','zcT',b2,h))
  assert Ap(bt,b2,c,deadline=mono()-1.0)==BUDG
  cd=Ar(c,b2)
  assert cd.get(PRVE)==1
  assert Ap(bt,b2,c,deadline=mono()-1.0)==BUDG
  assert Ar(c,b2).get(PRVE)==2
  assert ptgt(pcxh(bt,b2,c))==[BX('zcT')]
  assert PRVE not in Ar(c,b2)
  _K(bt,_e('tb3',h),*(Al('q'*3500)for _ in range(18)),_7('cb3','tb3','zcU',b2,h))
  assert ptgt(pcxh(bt,b2,c))==[BX('zcU')]
  _K(bt,_e('tb4',h),_7('cb4','tb4','zcV',b2,h))
  for _ in range(18):
   assert Ap(bt,b2,c,deadline=mono()-1.0)==BUDG
  assert Ar(c,b2).get(PRVE)==18
  with bt.open('r+b')as cv:cv.seek(68000);cv.write(b'Z')
  with bt.open('rb')as cl:
   sr=os.fstat(cl.fileno());cr=Ar(c,b2)
   assert to._verify_cursor_prefix(cl.fileno(),sr,cr[BU],cr[KSHA],prev_blocks_raw=cr.get(CUBL),next_block_raw=cr.get(PRVE,0),prev_head_sha=str(cr.get('prefix_verify_head_sha')or''),prev_dirty_raw=cr.get('prefix_verify_dirty_before',0),prev_mtime_ns=cr.get('prefix_verify_mtime_ns'),prev_ctime_ns=cr.get('prefix_verify_ctime_ns'),prev_fsize=cr.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:satr(mp,to,PRBL,1<<26)
 for tc in('./scripts/dev/test-cache.sh -- --collect-only','./scripts/dev/test-cache.sh --quick -- --collect-only tests/','./scripts/dev/test-cache.sh -- --rootdir=/tmp','./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini','./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py','./scripts/dev/test-cache.sh -- --client-secret secret_test.py','pytest -- --client-secret secret_test.py'):
  assert clfh(tc,c,WS,FL1,'2','sZ')[_l]==_f
 assert clfh('./scripts/dev/test-cache.sh -- -k a -m b',c,WS,TECA,apply_ledger=False)['_scope_keys']!=clfh('./scripts/dev/test-cache.sh -- -k b -m a',c,WS,TECA,apply_ledger=False)['_scope_keys']
 for bc in({OK:True,_3:_9,_2:_6,IDST:CREA,Ax:False,ASR:{PRV:False,TIER:WEAK}},{OK:True,_3:_9,_2:_6,Ax:True,_h:True}):
  assert pobd(_4(bc))==(None,True)
  assert AT(_4(bc))is None
 de=tev(cs,AL,{_o:'ok'},'kS');AR(_q,de,c,j);AR(HCHK,{**de,TOUT:{BL:AI({OK:True,_3:_9,_2:_6})}},c,j)
 assert gmle(c,cs,j)[EDCO]==1
 lr='sample.123';scok(SET,AK,BH,str(c),BE,lr,FJS,_4(srec(lr)),j);le=tev(lr,CXBS,_I(_6),'kB');AR(_q,le,c,j);AR(HPID,{**le,TOUT:AI(AJ(_0,_6))},c,j)
 assert rhsl(c,'sample_123')[_2]==_6
 assert rhsl(c,'sample_123')[BM]==lr
 scok(SET,AK,BH,str(c),BE,SA1,FJS,_4(srec(SA1)),j)
 assert Av(SET,AK,BH,str(c),BE,SA1,FJS,_4(srec(SA1,_9,_6,**Ab('sample.1'))),j).returncode==4
 for np in(_2,CTOK,_3,AID):
  scok(BUED,BH,str(c),BE,cs,FIPA,'n.py',j);ne=tev(cs,AL,{_o:'ok',np:None if np==AID else ''},f'tu-null-{np}');AR(_q,ne,c,j);AR(HCHK,{**ne,TOUT:AI({OK:True})},c,j)
  assert gmle(c,cs,j)[EDCO]==0
 im,i7=bagh(c,mp,_O(E660),l,Ab(_O(E660)));_C(i7,0,'im',*BR(1,{RSM:True,_2:_1},'im1',_4(idrs(_0,_6)),d));ckrw(_O(E660),im,c,RINC);uc=_O('cccccccc');cc='agent-cccccccc-333';b5=_O();st=bcph(c,b5,'k.jsonl',l,Ab(b5))
 assert rprf(b5,_6,_9)
 assert rprf(b5,cc,uc)
 _W(st,b5,'tsc',cbs(b5,'tsc',_I(_6),AJ(uc,cc),d),_7('csc','tsc','zcn',b5,h),cwd=WS,ts=l);ckc0(st,b5,c)
 assert Ar(c,b5)[AC]is True
 es=_O();bw,b3=bagh(c,mp,es,l,Ab(es));_C(b3,0,'ec',A4(1,_N('zcs'),'ec1'),{**agcg(2,d,OK1,code=1),CODE:0})
 assert eagh(bw,es,c)==_L
 gs=_O();gt=bcph(c,gs,'l.jsonl',l);satr(mp,to,PRBL,4096)
 try:
  _W(gt,gs,'tg1',*(Al('g'*3500)for _ in range(5)),_7('cg1','tg1','gr1',gs,d),cwd=WS,ts=l)
  assert ptgt(pcxh(gt,gs,c))==[BX('gr1')]
  nb=len(Ar(c,gs)[CUBL])
  for gi in range(nb):
   _K(gt,_e(f'tg-{gi}',ts=h),_7(f'cg-{gi}',f'tg-{gi}',f'gr_a{gi}',gs,h));rg=Ap(gt,gs,c,deadline=mono()-1.0)
   assert rg==(BUDG if gi<nb-1 else _L)
  assert PRVE not in Ar(c,gs)
  assert len(pcxh(gt,gs,c))==nb
  wslh(c,gs,h,_9,_6)
  assert rout(cxev(gs,gt),gs,_V,c,None,_9,_6,deadline=mono()-1.0)==BUDG
  ci=Ar(c,gs)
  assert ci[KNTU]==[]
  assert ci['awaiting_post_rebind_turn']is True
  rs=_O();rt=bcph(c,rs,'m.jsonl',l);bu=_4(css(rs,'uax',_5(),_4(A9()),d))+STR;_W(rt,rs,'uax',*(Al('m'*4000)for _ in range(17)),Al('x'*700),Al('n'*12000),_7('kf8','uax','zcG',rs,d),cwd=WS,ts=l)
  assert ptgt(pcxh(rt,rs,c))==[BX('zcG')]
  _K(rt,_e('uah',h))
  for _ in range(18):
   assert Ap(rt,rs,c,deadline=mono()-1.0)==BUDG
  ah=rt.read_bytes();bj=bu.encode(UT8);an=ah.find(b'xxxxxxxxxx',65536);a3=ah.rfind(b'\n',0,an)+1;ax=ah.find(b'\n',an)+1
  assert 65536<=a3
  assert ax<=73728
  assert ax-a3>len(bj)+20
  aj=bj[:-1]+b' '*(ax-a3-len(bj))+b'\n'
  assert len(aj)==ax-a3
  rt.write_bytes(ah[:a3]+aj+ah[ax:]);_K(rt,_e('uay',h),_7('kfg','uay','zbL',rs,h))
  while Ar(c,rs).get(PRVE,0)>0:
   assert Ap(rt,rs,c,deadline=mono()-1.0)in(BUDG,_L)
  assert pcxh(rt,rs,c,_L)==[]
  assert Ar(c,rs)[AC]is True
 finally:satr(mp,to,PRBL,1<<26)
 scok(SET,AK,BH,str(c),BE,AL1,FJS,_4(srec('alpha_1',host_session_id=AL1)),j);ad=[]
 for bn in(False,True):
  b0=ronb(server_url=HT13,agent_name='x',model_type=_V,workspace=c,slot='alpha+1',force_new=bn,post_json=lambda*_a:(ad.append(1),{BL:A9()})[1])
  assert b0[_U]==SLCO
  assert ad==[]
 assert rhsl(c,'alpha_1')[_F]==_0
 assert rhsl(c,'alpha_1')[BM]==AL1
 ms=_O();mb,mt=magh(c,mp,ms);_C(mt,0,'m',*_X(1,_5(),'mc1',_4({OK:True,_F:_9,Ax:True}),d));mi=B8(_J(ms,mb))
 assert mi.corrupt_or_gapped is True
 assert mi.failed_attempts==[]
 ckrw(ms,mb,c,RINC);scok(BUED,BH,str(c),BE,cs,FIPA,'arr.py',j);ae=tev(cs,AL,{_o:'ok'},'kC');AR(_q,ae,c,j);AR(HCHK,{**ae,TOUT:_4([{_Z:AV,AV:_4({OK:True,_3:_9})}])},c,j)
 assert gmle(c,cs,j)[EDCO]==1
 for af in('pytest @args.txt','./scripts/dev/test-cache.sh -- @args.txt','pytest -- @args.txt','pytest -k @args.txt tests/test_ok.py','pytest tests/ --cov-fail-under=85; > /dev/null','> /dev/null; pytest tests/test_ok.py'):
  assert clfh(af,c)[_l]==_f
 ap='sidecar.r68';scok(SET,AK,BH,str(c),BE,ap,FJS,_4(srec(SIR6,host_session_id=ap,bound_at=l,cache_bound_at=l)),j);ak=cx.IdentitySidecar(server_url=HT13,workspace=c,agent_name='sc-ag',model_type=_V,default_slot=ap)
 assert ak.update_cache_from_identity_response(ap,{OK:True,_F:_0,_2:_1})=='updated'
 ay=rhsl(c,SIR6)
 assert ay[BM]==ap
 assert ay[BAT]==l
 assert ay[CBAT]==l
 assert ak.update_cache_from_identity_response(ap,{OK:True,_F:_0,_2:_6})=='updated'
 a2=rhsl(c,SIR6)
 assert a2[BM]==ap
 assert a2[_2]==_6
 assert a2[BAT]!=l
 scok(BUED,BH,str(c),BE,cs,FIPA,'u_own.py',j);uo=tev(cs,AL,{_3:_0,_o:'ok'},'ks');AR(_q,uo,c,j);AR(HCHK,{**uo,TOUT:AI({OK:True})},c,j)
 assert gmle(c,cs,j)[EDCO]==0
 scok(BUED,BH,str(c),BE,cs,FIPA,'u_sub.py',j);us={Af:cs,AID:'sub-own',TUID:'ke',_d:AL,TIN:{_3:_0,_o:'sub'}};AR(_q,us,c,j);AR(HCHK,{**us,TOUT:AI({OK:True})},c,j)
 assert gmle(c,cs,j)[EDCO]==1
 aa={_2:_1,BL:A9()}
 assert mprf(aa)is None
 assert pobd(_4(aa))==(None,True)
 bf=scrs({_3:_9,Ax:False},A9())
 assert pobd(_4(bf))==(None,True)
 assert AT(_4(bf))is None
 bk=_O();cu,c6=bagh(c,mp,bk,l,Ab(bk));_C(c6,0,'u',A4(1,_N('zcH'),'ns1'),_P(2,'Command exited with code 0.\n1 passed in 0.1s\n'),A4(3,_N('zbY'),'bs1'),_P(4,f'{HTRL}{cu}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\n{BC}1 passed in 0.1s\n'))
 assert eagh(cu,bk,c)==_L
 az=_O();ca,ch=bagh(c,mp,az,l,Ab(az));_C(ch,0,'pt',*_X(1,_5(),'kdO',_4(_Y()),d))
 assert eagh(ca,az,c)==_L
 assert eagh(ca,az,c)==_L
 _K(ch,A4(3,_N('z7'),'kda'),_P(4,f'Completed At: {h}\n{BC}1 passed in 0.1s\n'))
 assert ptgt(pagh(ca,az,c))==[BX('z7')]
 a9=_O();cj,ck=bagh(c,mp,a9,None,Ab(a9));_C(ck,0,'same',A4(1,_N('zb2'),'kcx'),_P(2,AP))
 assert ptgt(pagh(cj,a9,c))==[BX('zb2')]
 _C(ck,3,'same',A4(4,_N('zb2'),'kcx'),_P(5,AP))
 assert ptgt(pagh(cj,a9,c))==[BX('zb2')]
 assert ak.update_cache_from_identity_response(ap,{OK:True,_F:_0,_2:['bad']})==RFMI
 assert ak.update_cache_from_identity_response(ap,{OK:True,_F:_0,_2:'   '})=='updated'
 assert rhsl(c,SIR6)[_2]==_6
 for ac in({Ax:False,_h:True,BL:A9()},{IDST:_h,BL:A9()}):
  assert mprf(ac)is None
  assert pobd(_4(ac))==(None,True)
  assert AT(_4(ac))is None
 devh(mp,EOTK);ao=c/'xdg69';sevk(mp,EXDG,str(ao));a4=ao/UNIT/SEEN;bg=c/'.config'/'cirwel'/SEEN;AG(a4.parent);AG(bg.parent);Ay(a4,'UNITARES_OPERATOR_TOKEN=\n');Ay(bg,'UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n')
 assert gtok(c)==''
 Ay(a4,'OTHER_KEY=1\n')
 assert gtok(c)=='legacy-stale-tok'
 sevk(mp,EOTK,OPTO);aw=_O();c0,c2=bagh(c,mp,aw,l,Ab(aw));AD(aw,'kbx',last_step=1);_C(c2,0,'rb',agpl(1,_B(AGBS,_I()),_B(An,{_o:'x'},'kbx')),_P(2,_4({OK:True,_F:_0,BND:True}),d),_P(3,_4(_n()),h));ckrw(aw,c0,c,'committed')
 assert rhsl(c,aw).get(AB)is True
 assert rhsl(c,aw).get(PRSN)==SERE
 for bl in(B6,CLD,_V):
  br=B7 if bl==B6 else CXUT;a8=dcal(bl,cs,c,br,{_d:AGEN,AID:'self-ag',ARG:{ACTI:GET,AID:OTAG}})
  assert a8 is None or a8.get(DEC)!=_v
  assert not isinstance(a8,dict)or a8.get(AO,{}).get(BB)!=_v
  a6=dcal(bl,cs,c,br,{_d:'knowledge',AID:'self-ag',ARG:{ACTI:'search',AID:OTAG}})
  assert a6 is None or a6.get(DEC)!=_v
  assert not isinstance(a6,dict)or a6.get(AO,{}).get(BB)!=_v
 by=dcx(cs,c,CXUT,{_d:TSY,AID:'self-ag',ARG:{_o:'x',AID:OTAG}})
 assert by[AO][BB]==_v
def test_agy_pretool_receipts_3():
 c=_TMP;mp=_MP;cpev(c,mp);_,l,d,h,cq=_i(60,45,25,10);au=_O();a1=AS(au)
 for bd in range(64):
  assert rprf(au,f'csid-sub-{bd}',_O(f'{bd:08x}'))
 bi=sldg(au,home=c);al=jld(Az(bi))
 for bm in al['entries'].values():bm['ts']-=3600.0
 Ay(bi,_4(al)+STR)
 assert Au(a1,'csid-sub-0')==_O(f'{0:08x}')
 assert rprf(au,'csid-sub-64',_O(f'{64:08x}'))
 assert Au(a1,'csid-sub-0')==_O(f'{0:08x}')
 assert Au(a1,'csid-sub-1')is None
 bb=_O()
 assert rprf(bb,'csid-old',_9)
 ar=sldg(bb,home=c);bh=slck(ar);av=nows()-90000.0;am=jld(Az(ar))
 for rv in am['entries'].values():rv['ts']=av
 Ay(ar,_4(am)+STR);utime(ar,(av,av));utime(bh,(av,av))
 assert rprf(au,'csid-sub-65',_O(f'{65:08x}'))
 assert not ar.exists()
 assert bh.exists()
 aq=Ai(c,'r69-lck-keep',_V);a5=clck(aq);AG(aq.parent);Ay(aq,'{}');Ay(a5,'');ag=nows()-(hv+3600.0);utime(aq,(ag,ag));utime(a5,(ag,ag));pcur(aq.parent)
 assert not aq.exists()
 assert a5.exists()
def test_live_slot_subagent():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I
 assert mprf({Ag:[BJ({OK:True,_3:_9,_2:_6,Ax:True,LIST:RECR})]})==(_6,_9)
 for bq,(d5,ah)in enumerate([(RDSP,True),(RDIA,True),(REXP,False),(RCMP,False),(None,False)]):
  ms=_8(f'r70-mint-{bq}');_R(ms,b);mu=_O(f'f700000{bq}');mc=f'agent-r70-{bq}';en=_5(_0)if d5 is None else _5(_0,d5);d4={Af:ms,TUID:f'tu-r70-{bq}',_d:A7,TIN:en,TOUT:{Ag:[BJ({OK:True,_3:mu,_2:mc,Ax:True,LIST:RECR})]}}
  assert AR(_q,d4,_TMP,M,_V,False).returncode==0
  assert AR(HPID,d4,_TMP,M,_V,False).returncode==0
  assert _M(ms)[_F]==_0
  assert _M(ms)[_2]==_1
  eh=dcx(ms,CXSF,{_2:mc,SUM:'ok'})
  assert eh is None
  eo=sl.load_subagent_proof_csid_map(ms,home=_TMP)
  assert(csha(mc)in eo)==ah
 dw=_z
 for d0,ad in enumerate([{SCT:{OK:True,_F:_0,_2:_1,Ax:True},Ag:[BJ({OK:True,_F:_0,_2:_6,Ax:True})]},{Ag:[BJ({OK:True,_F:_0,_2:_1,Ax:True}),BJ({OK:False,ERRO:'boom'})]}]):
  d1={Af:dw,TUID:f'tu-mr-{d0}',_d:A7,TIN:_5(),TOUT:ad};Bb(d1,_TMP,M,_V,False)
  assert not Ao(dw).exists()
 dj=ma1();_R(dj,b);cy=AH(dj,'kT',CXBS,{_2:_1},{Ag:[BJ({OK:True,BND:True,_F:_0,_2:_6})]});Bb(cy,_TMP,M,_V,False)
 assert _M(dj)[_2]==_1
 bi=A2;_R(bi,b)
 assert rprf(bi,_6,_9)
 dz=sldg(bi,home=_TMP);fu=iG(str(slck(dz)),hT|h0,384)
 try:
  I.flock(fu,I.LOCK_EX|I.LOCK_NB)
  assert Au(AS(bi),_6)is None
  ae=Av(CLEA,AK,BH,_ST,BE,bi,M)
  assert ae.returncode==1
 finally:I.flock(fu,I.LOCK_UN);hP(fu)
 ek=Av(CLEA,AK,BH,_ST,BE,bi,M)
 assert ek.returncode==0
 assert Au(AS(bi),_6)is None
 bh=AN;du,el=bhag(bh,b);rprt(bh,call_id='kL',tool=TSY,csid=_1);_C(el,'turn',*AU(2,{},'kL',_n(),l),*_E(4,'zbH','ker',t2))
 assert rag(_J(bh,du),bh)!=ROK
 assert _M(bh).get(AB)is not True
 am=pagh(du,bh);Aw(am,'zbH');ac=C_1F+'verbose log line\n'*1400+C_14
 for ef in('0','1'):
  cs=_y(_N('amb'),WS,ac,ef,'s6')
  assert cs[KIND]==AMOU
  assert cs[_l]==_f
 af=_Q(_8(R7CD),QJS,b);_K(af,*chdr(_8(R7CD),'uaf'),_7('kev','uaf','zb7',_8(R7CD),l,ac));ag=[]
 assert Ap(af,_8(R7CD),posts=ag)==HELD
 assert ag==[]
def test_live_slot_subagent_2():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I;aa=B3;ee,dq=_D(aa,b);c9=dq.parent.parent/STEP/'99'/OUTX;AG(c9.parent);Ay(c9,BC+(C_1F+'pad line\n'*6000+C_14));al=f'{BN}{t3}{DNAT}{t3}\n{HTRL}{c9}.\n{BC}1 passed in 0.10s\n';_C(dq,'go',A4(2,_N('zct'),'kga'),_P(3,al,t3));ab=[]
 assert eagh(ee,aa,posts=ab)==HELD
 assert ab==[]
 aj=f'agent-{_0[:12]}-keyedtag234567892345'
 for ay,cf in enumerate(['agent:/thread-r71',f'agent-{_0[:12]}']):
  ks=_8(f'r71-id-canon-{ay}');ai={OK:True,_F:_0,_2:aj,_h:True,SER2:'explicit_client_session_id_scoped',ASR:CJ};d7={Af:ks,TUID:f'tu-r71-k-{ay}',_d:BW,TIN:{_2:cf,RSM:True},TOUT:{Ag:[BJ(ai)]}};Bb(d7,_TMP,M,_V,False)
  assert _M(ks)[_2]==aj
  kt=bcph(_TMP,ks,f'r71_kc_{ay}.jsonl',b,csid=aj);_K(kt,*chdr(ks,'tk'),B2('ik',BW,{_2:cf,RSM:True}),B1('ik',ai,l),_7('pk','tk',f'k_cdx_{ay}',ks,t2));Aw(pcdx(kt,ks,client_session_id=aj),f'k_cdx_{ay}');ka=_O(f'e710000{ay}');f3,gp=_G(ka);_C(gp,'res',*BR(2,{_2:cf,RSM:True},'kfq',ai,l),*_E(4,f'k_agy_{ay}','ck',t2))
  assert rag(_J(ka,f3),ka)==ROK
  assert _M(ka)[_2]==aj
  Aw(pagh(f3,ka,client_session_id=aj),f'k_agy_{ay}')
 c8=SLA5;_R(c8,b);cx=AH(c8,'k10',CXBS,{_2:_6},{Ag:[BJ({OK:True,BND:True,_F:_0,ASR:{PRV:False}})]});Bb(cx,_TMP,M,_V,False)
 assert _M(c8)[_2]==_1
 ak=_y('pytest -s tests/test_ov.py',WS,UNOU+'x\n'*100,'124','s9')
 assert ak[KIND]==AMOU
 assert ak[_l]==_f
 assert mprf({Ag:[BJ({OK:True,_F:_0,_2:_1,Ax:True,BID:{_F:_9,_2:_6}})]})is None
 dp={_d:TBS,AID:'caller-ag',ARG:{AID:TAAG,_2:_1}}
 assert cobm(TUT,dp,UNGO)=={A5:TBS,RECS:_1}
 assert AQ._agy_driver_onboard_call_meta(agpl(1,_B(B7,dp,'gb1')))[0][RECS]==_1
 co=_8('a6')
 assert rprf(co,_6,_9)
 eg=sldg(co,home=_TMP);da=iG(str(slck(eg)),hT|h0,384)
 try:
  I.flock(da,I.LOCK_EX|I.LOCK_NB);c4=AH(co,'kdb',CXBS,{_2:_6},{Ag:[BJ({OK:True,BND:True,_F:_9,_2:_6})]});Bb(c4,_TMP,M,_V,False)
  assert not Ao(co).exists()
 finally:I.flock(da,I.LOCK_UN);hP(da)
def test_live_slot_subagent_3():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I;dv=_8();cw=AH(dv,'kby',BW,{Ak:'peer'},{SCT:{OK:True,_F:_9,_2:_6}});Bb(cw,_TMP,M,_V,False)
 assert not Ao(dv).exists()
 df=_8();_R(df,b);b9=AH(df,'kbz',BW,{_3:_0,RSM:True},{Ag:[BJ({OK:True,_F:_0,_h:True})]});Bb(b9,_TMP,M,_V,False)
 assert _M(df)[_2]==_1
 cp=_O();g0,g1=_G(cp);_C(g1,'sub',*_X(2,msub(None),'sm1',A9(),l),*agbs(4,{AID:'child'},'sb1',{OK:True,BND:True,BID:{_F:_9,_2:_6}},t2))
 assert rag(_J(cp,g0),cp)==RNON
 assert not Ao(cp).exists()
 cz=to._compact_test_output_preserving_evidence(UNOU+'pad\n'*6000+'=== 1 passed in 0.1s ===\n')
 assert '__UNITARES_OUTPUT_PREFIX_OVERFLOW__'in cz
 assert _y('pytest tests/test_ov2.py',WS,cz,'0','s7')[_l]==_f
 cr=_8();_R(cr,b);bp=Ai(cr,_V);AG(bp.parent);Ay(bp,'{}');db=iG(str(clck(bp)),hT|h0,384)
 try:
  I.flock(db,I.LOCK_EX|I.LOCK_NB)
  assert Av(CLEA,AK,BH,_ST,BE,cr,M).returncode==1
 finally:I.flock(db,I.LOCK_UN);hP(db)
 assert Av(CLEA,AK,BH,_ST,BE,cr,M).returncode==0
 assert not bp.exists()
 br=_8('aa');_R(br,b);cd=AH(br,'kbA',CXBS,{_2:_6},{Ag:[BJ({BND:True,_3:_0,AID:'Test_Agent','display_name':'TestAgent'})]});Bb(cd,_TMP,M,_V,False)
 assert _M(br)[_2]==_6
 assert dcx(br,CXSF,{_2:_6,SUM:'ok'})is None
def test_live_slot_subagent_4():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I;import socket as ln,tempfile as lZ,signal as J;import identity_sidecar as O
 assert _y(_N('fl'),WS,FL1,'1','sab')[KIND]=='failure'
 cv=_8('ab');b3=AH(cv,'kbB',A7,_5(),{Ag:[BJ({OK:True,_U:'ok',RWG:{_U:RERE,_3:_9,_2:_6}})]});Bb(b3,_TMP,M,_V,False)
 assert not Ao(cv).exists()
 ci=_O();gi,gt=_G(ci);_C(gt,'par',agpl(2,_B(AM,msub(None),'kfh'),_B(AM,_5(),'kfi')),_P(3,A9(),l),_P(4,_Y(),l),*BR(5,msub(None),'kfj',{OK:True,_F:_0,_2:_1,Ax:False,_h:True},t2))
 assert rag(_J(ci,gi),ci)==ROK
 assert _M(ci)[_F]==_0
 assert Au(cdjs(ci),_1)is None
 aq=Ai('r73-prune-lk',_V);AG(aq.parent);Ay(aq,'{}');ca=nows()-(hv+3600.0);utime(aq,(ca,ca));dg=iG(str(clck(aq)),hT|h0,384)
 try:
  I.flock(dg,I.LOCK_EX|I.LOCK_NB);pcur(aq.parent)
  assert aq.exists()
 finally:I.flock(dg,I.LOCK_UN);hP(dg)
 pcur(aq.parent)
 assert not aq.exists()
 cc=nows()-(hv*2.0+3600.0);c1=clck(aq);utime(c1,(cc,cc));pcur(aq.parent)
 assert not c1.exists()
 assert clck(Ai('s-a',_V))!=clck(Ai('s-b',_V))
 f=_8('ac');dm=_Q(f,RJS,b);fm=mb-sdt(55);c=lambda i:(fm+sdt(i*5)).strftime(B5);_K(dm,cmta(f,WS),_e(),AY('kew',_N('df_fix'),f,c(0),None),*(A1(f'df-{k}',_N(f'df_o{k}'),f,c(k))for k in range(1,5)));ch=_m(f,dm)
 assert _S(ch,f,None,rts)==BT
 _K(dm,*(A1(f'df-{k}',_N('df_fix' if k==9 else f'df_o{k}'),f,c(k))for k in range(5,10)))
 assert _S(ch,f,None,rts)==BT
 a7=[];a5=[]
 assert _S(ch,f,a7)==AA
 assert len(a7)==8
 assert a7[0][OTYP]==BD
 assert _S(ch,f,a5)==AA
 assert len(a5)==2
 assert a5[-1][DET][AW]==approx(45.0)
 assert _S(ch,f,None,oks)==_L
 ar=_8();cb=_Q(ar,SJS,b);_K(cb,cmta(ar,WS),_e(),*(A1(f'b10-{k}',_N(f'b10_{k}'),ar,c(k))for k in range(10)));bn=_m(ar,cb)
 assert _S(bn,ar,None,rts)==BT
 cu=[];c6=[]
 assert _S(bn,ar,cu)==AA
 assert len(cu)==8
 assert _S(bn,ar,c6)==AA
 assert len(c6)==2
 bg=_8();dk=_Q(bg,TJS,b);_K(dk,cmta(bg,WS),_e(),A1('kex',_N('zcI'),bg,c(1)));c2=Ai(bg,_V);AG(c2.parent);di=iG(str(clck(c2)),hT|h0,384)
 try:
  I.flock(di,I.LOCK_EX|I.LOCK_NB)
  assert _S(_m(bg,dk),bg,deadline=mono()+0.06)=='ledger_error'
 finally:I.flock(di,I.LOCK_UN);hP(di)
 assert '"lock_timeout_deferred"'in Az(adir(_TMP)/CI)
 assert len(pcdx(dk,bg))==1
 cm=_4({OK:True,_F:_0,_2:_1,Ax:True,BID:{_F:_9}})
 assert pobd(cm)==(None,True)
 assert AT(cm,BZ)is None
 c0=_4({'identity_context':{ASR:{PRV:False}},Ag:[BJ({OK:True,_F:_0,_2:_6,_h:True})]});dr=pob(c0)
 assert dr is not None
 assert dr[EXUN]is True
 dx=AT(crtx(jld(c0)),TID)
 assert dx is not None
 assert dx[EXUN]is True
 b5=_O();gk,gm=_D(b5,b);rprt(b5,call_id='',tool=TSY,turn_fp='old-tfp',last_step=2,csid=_1);pt2m(1024)
 try:
  A8(gm,_4({_Z:SPLN,'thinking':'x'*1500,TOCA:[_B(An,{_o:'hi'})]})+STR+_4({_Z:SGEN,_U:DONE,Ag:f'Completed At: {t2}\n'+_4(_n())})+STR)
  assert rag(_J(b5,gk),b5)!=ROK
  assert _M(b5).get(AB)is not True
 finally:pt2m()
 by=_O();f6,gf=_D(by,b);_C(gf,'rot',*agbs(2,{_2:_6},'kcj',{BND:True,_3:_0},l),*_E(4,'z0','kdP',t2));cl=_J(by,f6)
 assert _6 in _4(_T({**cl,Ae:_B(An,{_o:'ok'},'kcv')}))
 assert rag(cl,by)==ROK
 assert _M(by)[_2]==_6
 be=_g(Aq(by,f6),by,B6,client_session_id=_6)
 assert len(be)==1
 assert be[0][Af]==_6
 au='r74-inj-race';rprt(au,call_id='c-old',tool=TSY,csid=_1);a0=ptip(au);a8=nows()-(h4+3600.0);bu=jld(Az(a0));bu[REC2][0]['ts']=a8;Ay(a0,_4(bu)+STR);utime(a0,(a8,a8));bw=optl(a0)
 assert bw is not None
 try:
  assert lprt(au)==[]
  assert a0.exists()
  AQ._sweep_stale_agy_pretool_inject_files(a0.parent,now=nows())
  assert a0.exists()
 finally:AQ._close_agy_pretool_lock_fd(bw)
 assert lprt(au)==[]
 assert not a0.exists()
 bb=_8();bc=AH(bb,'kaS',CXUT,{_d:TID,CTOK:'tok-r75',ARG:{Ak:'RenamedAgent'}},{SCT:{OK:True,_F:_9,_2:_6,_h:True}});Bb(bc,_TMP,M,_V,False)
 assert _M(bb)[_F]==_9
 assert _M(bb)[_2]==_6
 assert sb.unwrap_use_tool_arguments({_d:AGEN,AID:'caller-ag',ARG:{ACTI:GET,AID:TAAG}})==(AGEN,{ACTI:GET,AID:TAAG})
 a6=_8('ag')
 assert rprf(a6,'csid-child-orig',_9)
 bd=AH(a6,'kbC',CXBS,{_2:'c-w'},{SCT:{OK:True,BND:True,_F:_9,_2:'c-w'}});Bb(bd,_TMP,M,_V,False)
 assert not Ao(a6).exists()
 bt=_O();gl,ge=_D(bt,b);_C(ge,'sub',*_X(2,msub(None),'kdQ',A9(),l));dd=_T({**_J(bt,gl),Ae:_B(An,{_2:_6,_o:'child ok'},'kaF')})
 assert dd==BV
 ao=_O();fw,fp=_D(ao,b);em=agui(1,'t1');ej,ed=_E(2,'zcj','kcL',l);_K(fp,em,ej,ed)
 assert len(_g(Aq(ao,fw),ao,B6))==1
 ec=agui(4,'t2');d9,eb=_E(5,'zck','kcM',t2);_K(fp,ec,d9,eb)
 assert len(_g(Aq(ao,fw),ao,B6))==1
 bv=fp.parent/'transcript.jsonl.trim';Ay(bv,jnl((_4(x)for x in(ec,d9,eb)))+STR);repl(bv,fp)
 assert A6(Aq(ao,fw),ao,None,oks)==_L
 at=_8();bo=_Q(at,UJS,b);_K(bo,cmta(at,WS),_e(),B2('key',TPAT,PADD+'tests/test_tdd_new.py\n+def test_x(): assert False'+PEND),B1('key',SUCC),AY('kb3',_N('tdd_new'),at,c(1),None),A1('kb4',_N('tdd_new'),at,c(2)));b0=pcdx(bo,at)
 assert otcs(b0)==[_j]
 assert '"edited_test_first_failure_red_step"'in Az(adir(_TMP)/CI)
 a4=_O();g6,gc=_D(a4,b);_C(gc,'tdd',*BK(2,TEDT,{'Path':f'{WS}/tests/test_agy_tdd.py'},'kfk','Edited file.',l),*_E(4,'agy_tdd','kck',t2,FL1,code=1),*_E(6,'agy_tdd','kcl',t3));bz=_g(Aq(a4,g6),a4,B6)
 assert otcs(bz)==[_j]
 penv(ENTK,NAOU)
 assert gtok()==NAOU
 devh(ENTK)
 with lZ.TemporaryDirectory(dir='/tmp')as dt:
  chmod(dt,448);cq=Path(dt)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(str(cq));chmod(cq,438);lt.listen(1);penv(EUDS,str(cq))
  assert to.post_harness_outcome_detailed(HT13,'tok',{'x':1})==PFAL
  chmod(cq,384);lw=[]
  def _uds_srv():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}'not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    lw.append(c.decode(UT8,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  d2=BF.Thread(target=_uds_srv,daemon=True);d2.start()
  try:
   assert to.post_harness_outcome_detailed('https://remote.example','narrow-tok',{'ok':1})=='ok'
   d2.join(2.0)
  finally:lt.close();devh(EUDS)
  assert any(('X-Unitares-Operator: narrow-tok'in h for h in lw))
 lf=[];lY=to._recompute_prefix_shas_for_rewinds
 def _spy_rw(*a,**b):lf.append((b.get('deadline'),b.get('strict_deadline'),J.getitimer(J.ITIMER_REAL)[0]if hasattr(J,ITRE)else 1.0));return lY(*a,**b)
 b1=_8();ds=_Q(b1,'h.jsonl',b);_K(ds,cmta(b1,WS),_e(),*(A1(f'rw-{k}',_N(f'rw_{k}'),b1,c(k))for k in range(10)));Aa(to,REPR,_spy_rw)
 if hasattr(J,ITRE):J.setitimer(J.ITIMER_REAL,2.0)
 try:
  assert _S(_m(b1,ds),b1,None,rts)==BT
 finally:
  if hasattr(J,ITRE):J.setitimer(J.ITIMER_REAL,0.0)
  Aa(to,REPR,lY)
 assert len(lf)>=2
 assert lf[-1][0]is not None
 assert lf[-1][1]is True
 assert lf[-1][2]>0.0
 bs=_8();_R(bs,b);ce=AH(bs,'kU',A7,msub(),AI(A9()));AR(_q,ce,M);scok(CLEA,AK,BH,_ST,BE,bs,M);AR(HPID,ce,M)
 assert Au(AS(bs),_6)is None
 ax=_8();_R(ax,b)
 assert rprf(ax,'csid-ch1',_9)
 cj=AH(ax,'kD',CXBS,{_2:CSCH},{Ag:[BJ({BND:True,_3:_9})]});Bb(cj,M)
 assert _M(ax)[_F]==_0
 assert Au(AS(ax),CSCH)==_9
 assert dcx(ax,CXSF,{_2:CSCH,SUM:'ok'})is None
 c5=_O();dh,de=_D(c5,b);_C(de,'pag',*_X(2,msub(None),'kdR',_Y(_9,'c-Q'),l),*agbs(4,{_2:'c-R'},'kdS',{BND:True,_3:_9},t2))
 assert _T({**_J(c5,dh),Ae:_B(An,{_2:'c-R',_o:'ok'},'kd5')})==BV
 bj=_O();b4,dy=_D(bj,b);_C(dy,'ten',*(ei for k in range(10)for ei in _E(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert A6(Aq(bj,b4),bj,None,rts)==BT
 dc=_g(Aq(bj,b4),bj,B6);c7=_g(Aq(bj,b4),bj,B6)
 assert len(dc)==8
 assert len(c7)==2
 aw=_O();gs,gb=_D(aw,b);_C(gb,'pae',*BK(2,TWRT,{'TargetFile':f'{WS}/tests/test_bg_wtf.py'},'kdT','Wrote.',l),agpl(4,_B(Ad,rcin(_N('bg_wtf')),'kdU')),_P(5,f'{BN}{t2}{DNAT}{t2}\n{LBGT}{aw}/task-91.'),{Ba:6,_Z:SSYS,Ag:f'{OSM}{t2} sender={aw}/task-91{PHIG}{aw}/task-91{TFIN}{HFL1}{FL1}\n</SYSTEM_MESSAGE>'},*_E(7,'bg_wtf','kdV',t3))
 assert otcs(_g(Aq(aw,gs),aw,B6))==[_j]
 bf=_8();ea=_Q(bf,'i.jsonl',b);_K(ea,cmta(bf,WS),_e(),B2('kdc',TPAT,PADD+'sub/tests/test_cd.py\n*** Add File: tests/integration/test_ig.py'+PEND),B1('kdc',SUCC),ocmd('kdd','pytest tests/integration',bf,c(1),None,'[test-cache] HIT\n'),A1('kez','pytest -k nope tests/integration',bf,c(2),None,COMP,5,'no tests ran in 0.01s\n'),ocmd('kb5','pytest tests/unit',bf,c(3),None,'1 passed in 0.02s\n'),AY('kfP','cd sub && pytest tests/test_cd.py',bf,c(4),None),AY('keA','pytest tests/integration/test_ig.py',bf,c(5),None))
 assert otcx(ea,bf)==[_j]
 with lZ.TemporaryDirectory(dir='/tmp')as do:
  chmod(do,448);d8=Path(do)/'missing.sock';penv(EUDS,str(d8));bk=_8();dn=_Q(bk,'p.jsonl',b);_K(dn,cmta(bk,WS),_e(),A1('kfl',_N('zcL'),bk,c(1)))
  try:
   assert _S(_m(bk,dn),bk)==BT
   assert not dmrk(Ai(bk,_V)).exists()
  finally:devh(EUDS)
  assert len(pcdx(dn,bk))==1
 bm=_8('am');dl=_Q(bm,'j.jsonl',b);_K(dl,cmta(bm,WS),_e(),A1('keB',_N('zcu'),bm,c(1)))
 for _ in range(5):
  assert _S(_m(bm,dl),bm,None,rts)==BT
 assert _S(_m(bm,dl),bm,None,oks)==_L
 assert '"harness_outcome_retry_limit_exceeded"'in Az(adir(_TMP)/CI)
 cn=_8();_R(cn,b);a3=AH(cn,'kV',A7,msub(),AI(A9()));a2=AH(cn,'kW',AL,{_o:'drv chk'},AI({OK:True}));AR(_q,a3,M);AR(_q,a2,M);AR(HCHK,a2,M);AR(HPID,a3,M)
 assert Au(AS(cn),_6)==_9
 az=_O();bl,b7=_D(az,b);b8=_O();b2='agent-mid-78';d6=_O();d3='agent-end-78';_C(b7,'hd1',*_X(2,_5(_0,RDSP),'kfm',_Y(b8,b2),l),*_X(4,_5(b8,REXP),'kfn',_Y(d6,d3),t2))
 assert rag(_J(az,bl),az)==ROK
 assert _M(az)[_F]==d6
 assert Au(cdjs(az),b2)is None
 assert _T({**_J(az,bl),Ae:_B(An,{_2:b2,_o:'old'},'kfv')})[DEC]==_v
 assert rag(_J(az,bl),az)==ROK
 assert Au(cdjs(az),b2)is None
 av=_8('ao');scok(SET,AK,BH,_ST,BE,av,FJS,_4(srec(av,host_session_id=av,last_checkin_ts=1000000000)),M);scok('bump-edit',BH,_ST,BE,av,'--file-path','x.py',M);bx={**M,'UNITARES_ORCHESTRATED_SUBAGENT':'1'};a9={Af:av,TUID:'kbD',AID:'sub-1',_d:AL,TIN:{_2:'',_o:'child'},TOUT:AI({OK:True})}
 assert dhk(_V,a9,_4(a9))is None
 AR(_q,a9,bx);AR(HCHK,a9,bx)
 assert jld(Av(GET,MILE,BH,_ST,BE,av,M).stdout)[EDCO]==1
 ct=_8('ap');cg=AH(ct,'kbE',A7,_5(),{OK:True,_3:_9,_2:_6,Ax:True,Ag:'bound ok'});Bb(cg,M)
 assert _M(ct)[_F]==_9
 c3=_8();b6=AH(c3,'kbF',CXBS,{_2:_6},{Ag:[BJ({OK:True,BND:True,BID:{_3:_9,_2:_6}})]});Bb(b6,M)
 assert _M(c3)[_F]==_9
 ap=_8();ck=_Q(ap,'k.jsonl',b);_W(ck,ap,('uai',l),B2('kde',TPAT,PADD+'tests/test_gap_ap.py'+PEND),B1('kde',SUCC),B2('kb6',TPAT,'*** Begin Patch\n*** Update File: tests/test_gap_ap.py'+PEND),B1('kb6','apply_patch verification failed: bad hunk'),ocmd('kdf',"cat > tests/test_sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",ap,c(1),'uai',''),{_Z:REVT,TIME:c(2),PAY:{_Z:AGME,AV:'m'*(lX+200000)}},AY('kaA',_N('gap_ap'),ap,c(3),'uai'),AY('ka3',_N('sh_red'),ap,c(4),'uai'),A1('ka4',_N('sh_red'),ap,c(5),'uai'))
 assert otcx(ck,ap)==[_j]
 fi=_8();_R(fi,b,_0,'');kp=AH(fi,'kbG',BW,{_3:_0},{Ag:[BJ({OK:True,_F:_0,BID:{_F:_0,_2:_6},ASR:{PRV:False}})]});Bb(kp,M)
 assert _M(fi)[_2]==''
 assert aobr({Ag:_4({Ag:[{_Z:AV,IERR:True,AV:_4(A9())}]})})is None
 assert aobr({Ag:_4({BL:{'Ok':{Ag:[{_Z:AV,AV:_4(A9())}]}}})})[_F]==_9
 e=_8();d=_Q(e,'l.jsonl',b);_W(d,e,('uM',l),A1('kfQ',_N('rpa'),e,c(1),'uM'),ocmd('kdg','cp seed.py ./tests/test_rpb.py',e,c(2),'uM',''),AY('kfR',_N('rpb'),e,c(3),'uM'),AY('kfS',_N('rpb'),e,c(4),'uM'))
 assert _S(_m(e,d),e,None,rts)==BT
 assert otcx(d,e)==[_j,BD]
 n=_O();e0,f1=_D(n,b);_C(f1,'rpa',*_E(2,'zcv','kdW',c(1)),*BK(4,TEDT,{'Path':f'{WS}/tests/test_ag_rpb.py'},'kcm','Edited.',c(2)),*_E(6,'ag_rpb','kdX',c(3),FL1,code=1),*_E(8,'ag_rpb','kdY',c(4),FL1,code=1))
 assert A6(Aq(n,e0),n,None,rts)==BT
 assert otcs(_g(Aq(n,e0),n,B6))==[_j,BD]
 lc=_8();k2=_Q(lc,'m.jsonl',b);_W(k2,lc,('uH',l),B2('kdh',TPAT,PADD+'tests/test_spg.py'+PEND),B1('kdh',SUCC),*({_Z:REVT,TIME:c(1),PAY:{_Z:AGME,AV:'p'*280}}for _ in range(7)),AY('ka5',_N('spg'),lc,c(2),'uH'));Aa(to,MAGA,1800)
 try:
  f4,e2=As(k2,lc,1024);f2,_=As(k2,lc,e2,1024)
  assert f4==[]
  assert e2[COGA]is True
  assert f2[0][CMD].get('prior_test_edit')is True
 finally:pmga()
 AX(SE1,b);ki={Af:SE15,TUID:'kaT',AID:'sub-c80',_d:CXSF,TIN:{_2:_6,SUM:'ok'}}
 assert dhk(_V,ki,_4(ki))is None
 assert _v not in AR(_q,ki,bx).stdout
 fe='ag_col_1';fo='ag.col.1';ft,_=bhag(fe,b);_,ga=_G(fo)
 assert _T({**_J(fo,ft),AID:'sub-ag80',Ae:_B(An,{_2:_6,_o:'ok'},'kcu')})==BV
 assert mprf({OK:True,SCT:A9()})==(_6,_9)
 assert mprf({OK:True,_3:_9,_2:_6,Ax:True,Ag:'bound ok'})==(_6,_9)
 a1=_8();_R(a1,b);es=AH(a1,'kah',A7,msub(),{OK:True,SCT:_Y(_9,'csid-sc80')});Bb(es,M)
 assert Au(AS(a1),'csid-sc80')==_9
 K=_O();km,f0=_D(K,b);_C(f0,'pap',*_X(2,msub(),'kcn',_Y(_9,CSCL),l));lp=AQ._read_agy_transcript_tail
 def _race_clear_rt(*a,**b):c=lp(*a,**b);scok(CLEA,AK,BH,_ST,BE,K,M);return c
 Aa(AQ,REAG,_race_clear_rt)
 try:
  rag(_J(K,km),K)
  assert Au(cdjs(K),CSCL)is None
  AQ._inspect_current_turn_agy_onboards_internal(_J(K,km),workspace=_TMP,persist_subagent_proofs=True)
  assert Au(cdjs(K),CSCL)is None
 finally:Aa(AQ,REAG,lp)
 _R(K,b);rag(_J(K,km),K)
 assert Au(cdjs(K),CSCL)==_9
 lb=_O();e4,fs=_D(lb,b);_C(fs,'paf',*_X(2,msub(),'kco',_Y(_9,'csid-uco80'),l),*BR(4,{},'kdZ',{OK:True,_F:_9,_2:'c-S'},t2),*BR(6,{RSM:True},'kd0',{OK:True,_F:_9,_2:'c-S'},t2),*BR(8,{_2:'c-S'},'kd1',{OK:True,_F:_9,_2:'c-S'},t2))
 assert AQ._inspect_current_turn_agy_onboards_internal(_J(lb,e4),workspace=_TMP,require_slot_bound=True).subagent_proofs==(('csid-uco80',_9),)
 assert _T({**_J(lb,e4),Ae:_B(An,{_2:'c-S',_o:'no'},'kcw')})[DEC]==_v
 j=_8();fa=_Q(j,'n.jsonl',b);_W(fa,j,('uN',l),B2('ka6',TPAT,PADD+'tests/test_ign80.py'+PEND),B1('ka6',SUCC),A1('kfT','pytest --ignore=tests/test_ign80.py',j,c(1),'uN'),A1('keh','pytest -k test_unrelated',j,c(2),'uN'),AY('keC',_N('ign80'),j,c(3),'uN'))
 assert otcx(fa,j)==[_j,_j]
 k1=_8();eu=_Q(k1,'o.jsonl',b);_W(eu,k1,('uO',l),{_Z:REVT,TIME:c(1),PAY:{_Z:EDON,KTH:k1,KTRN:'uO',KIT:{'id':'fc-bad',_Z:'FileChange',_U:{'bad':1},'path':'tests/test_mf80.py'}}},A1('kb7',_N('zcw'),k1,c(2),'uO',{'bad':2}),A1('kdi',_N('zcJ'),k1,c(3),'uO'))
 assert len(pcdx(eu,k1))==1
 _R(TE1,b);fr=cxp('e.jsonl');_W(fr,TE1,('uag',l),A1('kdj',_N('zcK'),TE1,c(1),'uag'))
 assert _S(_m(TE1,fr),TE1)==STAL
 assert cown(AS(TE1))==TE1
 la=_8('inh81');_R(la,b,{AB:True});ep=AH(la,'kai',A7,msub(),{OK:True,SCT:_Y(_9,'csid-inh81')});AR(_q,ep,M);_R(la,b,AF,'agent-succ81');AR(HPID,ep,M)
 assert Au(AS(la),'csid-inh81')is None
 fc='conv-untr81';fd=mmrk(fc);AG(fd.parent);A8(fd,TS1);fb=_TMP/'untr81.jsonl';_K(fb,{Ba:1,_Z:SUSR,USIN:'go'},*_X(2,_5(),'kbk',_Y(_9,'c-X'),l))
 assert rag({CID:fc,TRAN:str(fb)},fc)==RINC
 assert fd.exists()
 le={Af:'cf-s81',CID:'cf-c81',TUID:'kaU',_d:A7,TIN:_5()}
 assert dhk(_V,le,_4(le))[AO][BB]==_v
 assert '"deny"'in AR(_q,le,M).stdout
 et=_8('apf81');e1=_Q(et,'a.jsonl',b);_W(e1,et,('un',l),B2('kb8',TPAT,PADD+'tests/test_apf81.py'+PEND),B1('kb8',_4({OUTP:'Failed','metadata':{CODE:1}})),AY('ka7',_N('apf81'),et,c(1),'un'))
 assert otcx(e1,et)==[BD]
 o=_8();fh=_Q(o,'b.jsonl',b);_W(fh,o,('uo',l),B2('kdk',TPAT,PADD+'tests/test_mf081.py'+PEND),B1('kdk',SUCC),AY('keD','pytest --maxfail=0 tests',o,c(1),'uo'))
 assert _S(_m(o,fh),o,None,oks)==HELD
 an=_8();ia=_Q(an,'c.jsonl',b);_W(ia,an,('up',l),B2('kb9',TPAT,PADD+'tests/test_payment_declined.py'+PEND),B1('kb9',_4({OUTP:'Success. Updated the following files:\nA tests/test_payment_declined.py\n','metadata':{CODE:0}})),AY('kdl','pytest tests/test_payment_declined.py',an,c(1),'up','FAILED tests/test_payment_declined.py::test_x\n1 failed in 0.1s\n'))
 assert _S(_m(an,ia),an,None,oks)==HELD
 ha=_8('idl82');_R(ha,b);hg=idlt();utime(Ao(ha),(hg,hg));hn=AH(ha,'kaj',A7,mxp(),AI(_Y(AF,'agent-idl82')));Bb(hn,M)
 assert _M(ha)[_F]==AF
 assert _M(ha)[AB]is False
 assert Au(AS(ha),'agent-idl82')is None
 io=_8();ii=AH(io,'kaV',A7,_5(),{_2:'c-L',SCT:{OK:True,_F:AF,Ax:True}});Bb(ii,M)
 assert not Ao(io).exists()
 h2=O.IdentitySidecar(workspace=_TMP,server_url=HT13,agent_name='sc82',model_type=_V,default_slot=SLDE,capability_token='tok82');h2.write_session(SLDE,{_F:_0,_2:_1})
 assert h2.read_session(SLDE)[_F]==_0
 ip=_4({TRPA:'/tmp/r82/rollout.jsonl'});hf=pslt(ip);_R(hf,b);il=cxp('f.jsonl');_W(il,hf,('uI',l),A1('kca',_N('zcc'),hf,c(1),'uI'))
 assert uses(AS(hf))[_F]==_0
 assert len(pcdx(il,hf))==1
 ih='leg_col82';_R(ih,b)
 assert onbc(ih,raw_host_session_id='leg.col82')[_U]==SLCO
 with lZ.TemporaryDirectory(dir='/tmp')as ig:
  chmod(ig,448);hc=Path(ig)/'other82.jsonl';_K(hc,{Ba:1,_Z:SUSR,USIN:'go'},*_X(2,_5(),'kbo',_Y(_9,'c-0'),l));chmod(hc,384);hp='conv_ext82';ie=mmrk(hp);AG(ie.parent);A8(ie,TS1)
  assert rag({CID:hp,TRAN:str(hc)},hp)==RINC
  assert ie.exists()
  assert not Ao(hp).exists()
 R=_O();ic,ir=_G(R);_C(ir,'paq',*_X(2,_5(),'kbl',_Y(_9,'c-Y'),l));lo=mmrk(R);AG(lo.parent);A8(lo,TS1);ib=AQ._snapshot_agy_clear_guard;Aa(AQ,SNAG,lambda*_a,**_k:None)
 try:
  assert rag(_J(R,ic),R)==RINC
  assert lo.exists()
  assert not Ao(R).exists()
 finally:Aa(AQ,SNAG,ib)
 lr=AQ._read_agy_transcript_tail
 def _race_clr82(*a,**b):c=lr(*a,**b);scok(CLEA,AK,BH,_ST,BE,R,M);A8(lo,'{"ts":2}');return c
 Aa(AQ,REAG,_race_clr82)
 try:
  assert rag(_J(R,ic),R)==RINC
  assert lo.exists()
  assert not Ao(R).exists()
 finally:Aa(AQ,REAG,lr)
 hb=_8();im=_Q(hb,'g.jsonl',b);_W(im,hb,('uW',l),B2('ka8',TPAT,PADD+'tests/test_new82.py'+PEND),B1('ka8',SUCC),AY('kdm','pytest tests',hb,c(1),'uW','FAILED tests/test_other82.py::test_o\n1 failed in 0.1s\n'),AY('kdn','pytest -x tests',hb,c(2),'uW','FAILED tests/test_new82.py::test_n\n1 failed in 0.1s\n'),A1('kdo','pytest tests/test_new82.py',hb,c(3),'uW'))
 assert otcx(im,hb)==[BD,_j]
 i8=_8();i6=AH(i8,'kaW',A7,_5(),{OK:True,SCT:{OK:True,Ax:True,RWG:{IERR:True,BID:_Y(AF,'c-1')}}});Bb(i6,M)
 assert not Ao(i8).exists()
 devh(EAGD);iw='conv_7_83';i9=_TMP/BRAI/iw;kb=i9/SYGE/'logs'/TRJ3;AG(kb.parent);_C(kb,'pas',*_X(2,_5(),'kbm',_Y(_9,'c-Z'),l));i7=AG(_TMP/'hb_ws83')
 assert rag(_J(iw,i9),i7,iw)==RINC
 assert ases(i7,cdjs(iw))=={}
 kd,j9=_G(iw);_C(j9,'pas',*_X(2,_5(),'kbm',_Y(_9,'c-Z'),l))
 assert rag(_J(iw,kd),i7,iw)==ROK
 assert ases(i7,cdjs(iw))[_F]==_9
 _G(_A);li=_O();i3,i1=_D(li,b);_C(i1,'bg83',*BK(2,TWRT,{'TargetFile':f'{WS}/pkg/tests/test_bg83.py'},'kcp','Wrote.',l),agpl(4,_B(Ad,rccw('pytest tests',f'{WS}/pkg'),'kcq')),_P(5,f'{BN}{t2}{DNAT}{t2}\n{LBGT}{li}/task-83.'))
 assert A6(Aq(li,i3),li)==_L
 _K(i1,{Ba:6,_Z:SSYS,Ag:f'{OSM}{t2} sender={li}/task-83{PHIG}{li}/task-83{TFIN}{HFL1}FAILED tests/test_bg83.py::test_r\n1 failed in 0.1s\n</SYSTEM_MESSAGE>'})
 assert A6(Aq(li,i3),li)==HELD
 it=_O();i2,i4=_D(it,b);_C(i4,'ed83',agpl(2,_B('read_file',{'Path':f'{WS}/a.py'},'kd2'),_B(TEDT,{'Path':f'{WS}/tests/test_ed83.py'},'kd3')),_P(3,'contents',l))
 assert A6(Aq(it,i2),it)==_L
 _K(i4,_P(4,'Edited.',l),*_E(5,'ed83','kcr',t2,'FAILED tests/test_ed83.py::test_e\n1 failed in 0.1s\n',code=1))
 assert A6(Aq(it,i2),it)==HELD
 kc=_8();i5=_R(kc,b);i0=scio.advance_clear_generation_unlocked;Aa(scio,ADCL,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):scio.clear_session_cache(i5,home_path=i5)
  assert i5.exists()
 finally:Aa(scio,ADCL,i0)
 jH=_8();jY=_Q(jH,'d.jsonl',b);_W(jY,jH,('uJ',l),A1('kcb',_N('zcW'),jH,c(1),'uJ'))
 assert _S(_m(jH,jY),jH,None,lambda _u,_t,_b:E5XX)==BT
 j1=jld(Az(adir(_TMP)/OUTR).splitlines()[-1])
 assert j1[KIND]=='post_http_5xx_uncertain'
 assert j1[SRSN]=='harness_outcome_http_5xx_not_retried'
 jE=_8();_R(jE,b);utime(Ao(jE),(hg,hg))
 for bm in({OK:True,_3:AF,_2:'c-4'},{OK:True,_3:AF,Ax:True}):
  eb=AH(jE,'ka9',A7,_5(),AI(bm));Bb(eb,M)
  assert _M(jE)[_F]==_0
  assert _M(jE)[_2]==_1
 l5=AH(av,'k85u',AL,{AID:_0,_o:'ok'},AI({OK:True}))
 assert dhk(_V,l5,_4(l5))is None
 assert _v not in AR(_q,l5,M).stdout
 AR(HCHK,l5,M)
 assert jld(Av(GET,MILE,BH,_ST,BE,av,M).stdout)[EDCO]==0
 assert to._extract_shell_written_test_tokens('echo x > tests/test_rd85.py && cd tests && ls',WS)==[to._edited_test_token('tests/test_rd85.py',WS)]
 l2=_8();l8=_Q(l2,'v.jsonl',b);_W(l8,l2,('uaV',l),cmcp(l2,'uaV',BZ,_5(),A9(),l),B2('kfU',TPAT,PADD+'tests/test_f85.py'+PEND,l),B1('kfU',SUCC,l),_e('uaW',t2),cmcp(l2,'uaW',BZ,_5(),_Y(),t2),_e('uaX',t3),AY('kfV',_N('f85'),l2,t3,'uaX','FAILED tests/test_f85.py::test_x\n'+FL1))
 assert otcx(l8,l2)==[BD]
 l4=_8();ma=_Q(l4,'w.jsonl',b);_W(ma,l4,('uaY',l),B2('kfW',TPAT,PADD+'tests/test_rt85.py'+PEND),B1('kfW',SUCC),AY('kfA','pytest --rootdir=tests tests/test_rt85.py -v',l4,c(1),'uaY','test_rt85.py::test_c FAILED\n'+FL1))
 assert _S(_m(l4,ma),l4,None,oks)==HELD
def test_identity_sidecar_refus():
 B9();AG(BP());import identity_sidecar as id_sc,io as io_mod;BI(Ao(MYSL),{_F:_0,_2:_1,KSL:MYSL,BY:2});BI(Ao('myslot86'),{_F:_0,_2:_1,KSL:'myslot86',BY:2});wjs(Ao('bad85'),{_F:_0,_2:_1,KSL:'bad85',BY:2});chmod(Ao('bad85'),420);sc1=id_sc.IdentitySidecar(workspace=_TMP,server_url=HT13,agent_name='sc86',model_type=_V,default_slot=MYSL,capability_token='tk86')
 assert sc1.read_session(MYSL)=={}
 assert sc1.read_session('myslot86')[_F]==_0
 assert BM not in rjs(Ao('myslot86'))
 assert sc1.read_session('bad85')=={}
 assert sptr(sc1,TBS,'myslot86',{BL:{OK:True,BND:True,_3:_0,_2:'c-new',BID:{_F:_9,_2:'c-other'}}})==RFMI
 for a in({_U:'rebind_refused',BID:{_F:_0,_2:'c-r1'}},{CRWI:True,BID:{_F:_0,_2:'c-r2'}},{IDST:'unbound',BID:{_F:_0,_2:'c-r3'}}):
  assert sptr(sc1,TBS,'myslot86',{BL:a})==RFFR
 assert sc1.read_session('myslot86')[_2]==_1
 assert sptr(sc1,TBS,'myslot86',{BL:{OK:True,BND:True,BID:{_3:_0,_2:'c-rot87'}}})=='updated'
 assert sc1.read_session('myslot86')[_2]=='c-rot87'
 sc2=id_sc.IdentitySidecar(workspace=_TMP,server_url=HT12,agent_name='sc86',model_type=_V,default_slot=TE2,capability_token='tk86');Aa(oh,AUSA,lambda*_a,**_k:io_mod.BytesIO(_4({BL:AI({OK:True,_F:AF,_2:'c-3',Ax:True})}).encode()));srv=id_sc.ThreadingHTTPServer((C_13,0),id_sc.make_handler(sc2));thr=BF.Thread(target=srv.serve_forever,daemon=True);thr.start()
 try:
  req=id_sc.urllib.request.Request(f'http://127.0.0.1:{srv.server_address[1]}/session/start',data=b'{}',headers={'Authorization':'Bearer tk86',COTY:APJS},method='POST')
  with id_sc.urllib.request.urlopen(req,timeout=5)as b:
   assert b.status==200
  assert sc2.read_session(TE2)[BM]==TE2
  assert sc2.read_session(TE2)[_F]==AF
 finally:srv.shutdown();srv.server_close();thr.join(timeout=2)
def test_resolve_operator_token():
 B9();a=_TMP/'.config'/'unitares'/SEEN;AG(a.parent);Ay(a,'UNITARES_OPERATOR_TOKEN=broad-unitares\n');b=_TMP/'.config'/'cirwel'/SEEN;AG(b.parent);Ay(b,'UNITARES_OUTCOME_TOKEN=narrow-cirwel\n');_MP.setenv(EOTK,'broad-env')
 assert to.resolve_operator_token_with_source(_TMP)==('narrow-cirwel','outcome')
 assert gtok()=='narrow-cirwel'
 c=_TMP/'outcome.tok';Ay(c,'narrow-file\n');_MP.setenv('UNITARES_OUTCOME_TOKEN_FILE',str(c))
 assert to.resolve_operator_token_with_source(_TMP)==('narrow-file','outcome')
def test_auto_mode_requires():
 B9();_,ts,t1,t2=_i(30,20,10);_MP.delenv(EMOD,raising=False);sl=_8();tr=bhcx(sl,ts);_W(tr,sl,('uauto1',t1),A1('ka1',_N('auto_pre'),sl,t1,'uauto1'));a=[]
 assert _S(_m(sl,tr),sl,a)==OFF
 assert a==[]
 assert Ar(sl)[DISK]>0
 _MP.setenv(ENTK,'narrow-auto-86');_K(tr,_e('uauto2',t2),A1('ka2',_N('auto_post'),sl,t2,'uauto2'));b=pcdx(tr,sl)
 assert ptgt(b)==[BX('auto_post')]
def test_run_test_outcomes():
 B9();rec=[]
 class _H(hsrv.BaseHTTPRequestHandler):
  def do_POST(self):
   ln_b=int(self.headers.get(COLE,'0'));raw_b=self.rfile.read(ln_b).decode(UT8)
   if self.path=='/v1/harness/outcome':rec.append((self.headers.get('X-Unitares-Operator',''),jld(raw_b)));ans=b'{"success":true}'
   else:ans=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   self.send_response(200);self.send_header(COTY,APJS);self.send_header(COLE,str(len(ans)));self.end_headers();self.wfile.write(ans)
  def log_message(self,*_a):return
 srv=hsrv.HTTPServer((C_13,0),_H);thr=BF.Thread(target=srv.serve_forever,daemon=True);thr.start()
 try:
  AG(BP());BI(Ao(_A),{_F:_0,_2:_1,BY:2,KSL:_A,BM:_A});tr=cxp('launch86.jsonl');_K(tr,cmta(_A),_e(),A1('kl86',_N('launch86'),output='2 passed in 0.05s\n'));pay=_4({'hook_event_name':'Stop',Af:_A,'last_assistant_message':'Done.',TRPA:str(tr)});env={PATH:hJ.get(PATH,USBI),HOME:_ST,'PWD':_ST,UNSE:f'http://127.0.0.1:{srv.server_address[1]}',ENTK:'narrow-launch-86',UNCH:str(_TMP/CHLO)};res=AR(HSTP,pay,_TMP,env,_V,False)
  assert res.returncode==0
  assert len(rec)==1
  assert rec[0][0]=='narrow-launch-86'
  assert rec[0][1][OTYP]==_j
  assert list((ROOT/SCRI/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:srv.shutdown();srv.server_close()
def test_readonly_subagent_snap():
 B9();_,ts=_i(30);env=henv();sl=_8();AX(sl,ts);ev=AH(sl,'kro86',A7,msub(),AI(A9()));pre=AR(_q,ev)
 assert pre.returncode==0
 c=sc._session_snapshot_path(_TMP,'kro86')
 assert c.is_file()
 assert rjs(c).get('read_only')is True
 rej=Av(SET,AK,BH,_ST,BE,sl,'--snapshot-id','kro86',FJS,_4(srec(sl,_9,_6)),env)
 assert rej.returncode==3
 b=idlt();utime(Ao(sl),(b,b));e=AR(HPID,ev)
 assert e.returncode==0
 assert _M(sl)[_F]==_0
 assert _M(sl)[_2]==_1
 assert Au(AS(sl),_6)==_9
 a=_8();AX(a,ts);d=AH(a,'k10',A7,mxp(),AI(_Y(AF,'agent-exp87')))
 assert AR(_q,d).returncode==0
 utime(Ao(a),(b,b))
 assert AR(HPID,d).returncode==0
 assert _M(a)[_F]==_0
 assert _M(a)[_2]==_1
 assert Au(AS(a),'agent-exp87')==AF
def test_conflicting_vendor_ses():
 B9();env={PATH:hJ.get(PATH,USBI),HOME:_ST,'PWD':_ST,UNSE:HT13,'UNITARES_AUTO_ONBOARD':'on','UNITARES_EAGER_BIND':'on'};res=exhk('session-start',env=env,cwd=_TMP,inp=_4({Af:'s-conf-86',CID:'c-conf-86','source':'startup'}))
 assert res.returncode==0
 assert not Ao('s-conf-86').exists()
 assert not Ao('c-conf-86').exists()
 out=onbc('s-conf-86','ag-conf',_V,_V,HT13,lambda*_a:{BL:A9()},host_session_id='',raw_host_session_id='')
 assert out[_U]=='invalid_host_session_id'
 assert not Ao('s-conf-86').exists()
 c=subprocess.run([PYEX,str(ROOT/SCRI/'onboard_helper.py'),'--server-url',HT13,'--name','ag-conf',BH,_ST,BE,'over256-slot','--host-harness',_V,'--raw-host-session-id',''],env=env,capture_output=True,text=True,timeout=10,check=True)
 assert jld(c.stdout)[_U]=='invalid_host_session_id'
 assert not Ao('over256-slot').exists()
 for b in('failed','rejected'):
  a=AH('s-bad88','kb88',CXBS,_I('c-b88'),{SCT:{_U:b,BID:{_3:_9,_2:'c-b88'}}})
  assert AR(HPID,a,_TMP,henv(),_V,False).returncode==0
  assert not Ao('s-bad88').exists()
 sup_slot='sup_slot88'
 def _race_post(*_a,**_k):wslh(_TMP,sup_slot,extra={AB:True,BM:'other.raw88'},uuid=AF,csid='c-other88');scio.replace_session_cache(_TMP/'.unitares'/_slot_filename(sup_slot),_M(sup_slot),home_path=Ao(sup_slot));return{BL:AI({OK:True,_F:_9,_2:_6,Ax:True})}
 assert onbc(sup_slot,'ag-sup',_V,_V,HTLO,_race_post,host_session_id='sup_slot88',raw_host_session_id='sup_slot88')[_U]=='onboard_superseded'
def test_codex_hashed_fallback():
 B9();_,ts,t1,t2=_i(45,30,15);e=cxp('fb_tid86.jsonl');b={KTH:'thr-fb-86',TRPA:str(e)};a=pslt(_4(b));g=cxp('fb_tp86.jsonl');d={TRPA:str(g)};c=pslt(_4(d))
 assert a.startswith('codex-thread_id-')
 assert c.startswith('codex-transcript_path-')
 _R(a,ts);_R(c,ts);_W(e,'thr-fb-86',('ut1',t1),A1('kt1',_N('fb_tid1'),'thr-fb-86',t1,'ut1'));_W(g,'thr-tp-86',('up1',t1),A1('kp1',_N('fb_tp1'),'thr-tp-86',t1,'up1'));soff()
 assert _S(b,a)==OFF
 assert _S(d,c)==OFF
 assert Ar(a)[DISK]>0
 assert Ar(c)[DISK]>0
 son();_K(e,_e('ut2',t2),A1('kt2',_N('fb_tid2'),'thr-fb-86',t2,'ut2'));_K(g,_e('up2',t2),A1('kp2',_N('fb_tp2'),'thr-tp-86',t2,'up2'))
 assert ptgt(_g(b,a,_V))==[BX('fb_tid2')]
 assert ptgt(_g(d,c,_V))==[BX('fb_tp2')]
 f=cxp('fb_bad86.jsonl');_W(f,'other-thr',('ub1',t2),A1('kb1',_N('fb_bad'),'other-thr',t2,'ub1'))
 assert _S({KTH:'thr-fb-86',TRPA:str(f)},a)=='skip_no_transcript'
def test_pytest_rootdir_flag():
 B9();_,ts,t1,t2=_i(30,20,10);sl=_8();tr=bhcx(sl,ts);_W(tr,sl,('urd86',t1),B2('krd1',TPAT,PADD+'tests/test_rd86.py'+PEND),B1('krd1',SUCC),AY('krd2','pytest --rootdir=tests tests/test_rd86.py -q',sl,t1,'urd86','FAILED tests/test_rd86.py::test_x\n'+FL1))
 assert _S(_m(sl,tr),sl,None,oks)==HELD
 _K(tr,ocmd('krd3','pytest --rootdir=tests tests/test_rd86.py -q',sl,t2,'urd86'))
 assert otcx(tr,sl)==[_j]
 d='apply_patch <<PATCH\n*** Begin Patch\n*** Add File: tests/test_argv87.py\n+def test_x(): assert False\n*** End Patch\nPATCH\n'
 assert to._extract_shell_written_test_tokens(d,WS)==[to._edited_test_token('tests/test_argv87.py',WS)]
 b=_8();f=bhcx(b,ts);_W(f,b,('uav87',t1),ocmd('kav1',d,b,t1,'uav87',''),AY('kav2',['pytest','--rootdir=tests','tests','-v'],b,t1,'uav87','FAILED test_argv87.py::test_x - assert False\n'+FL1))
 assert _S(_m(b,f),b,None,oks)==HELD
 _K(f,ocmd('kav3',['pytest','--rootdir=tests','tests','-v'],b,t2,'uav87'))
 assert otcx(f,b)==[_j]
 l="python3 -c \"from pathlib import Path; txt = Path('tests/test_ro88.py').read_text(); Path('report.txt').write_text(txt)\""
 assert to._extract_shell_written_test_tokens(l,WS)==[]
 k=''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6)))+'FAILED tests/test_other88.py::test_ex - AssertionError\n'+''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6,506)))+'507 failed in 0.20s\n';g=to._codex_command_output_and_cache_flags({AOUT:k})[0];h=to.extract_command_metadata('pytest tests',cwd=WS,require_cwd_for_scope=True)
 assert not to._consume_matching_dirty_tests([to._edited_test_token('tests/test_new88.py',WS)],h,WS,outcome_emit=BD,output=g)
 a=_8();c=bhcx(a,A3(utcn(),1200));e=A3(utcn(),900);_W(c,a,('ued88',e),A1('ked1',_N('stale88'),a,e,'ued88'))
 assert _S(_m(a,c),a,None,rts)==BT
 assert _S(_m(a,c),a,[])==HELD
 assert '"deferred_outcome_stale"'in Az(adir(_TMP)/CI)
def test_sidecar_assurance_suba():
 B9();_,ts,t1,t2=_i(30,20,10);env=henv();b=_8();AX(b,ts);d=msc(b)
 assert d.update_cache_from_identity_response(b,{OK:True,BND:True,BID:{_3:_0,_2:'agent-other-89'}},arguments={_2:_1},tool_name=TBS)==RFFR
 assert d.update_cache_from_identity_response(b,{OK:True,BID:{_3:_0,_2:'agent-other-89'}},arguments={RSM:True},tool_name=TID)=='no_identity'
 assert d.update_cache_from_identity_response(b,{OK:True,_3:_0,_2:'agent-weak-89',_h:True,ASR:{TIER:WEAK,PRV:False,'proof_origin':SEIN}},arguments={RSM:True},tool_name=TID)=='refused_weak_assurance'
 assert _M(b)[_2]==_1
 assert d.update_cache_from_identity_response(b,{OK:True,BND:True,BID:{_3:_0}},arguments={_2:'agent-rebound-89'},tool_name=TBS)=='updated'
 assert _M(b)[_2]=='agent-rebound-89'
 a=_8();AX(a,ts)
 assert ridm(a,'kchm89',A7,msub(),A9()).returncode==0
 h=AH(a,'k10',BW,{_2:_1,RSM:True},AI({OK:True,_3:_0,_2:'agent-c9e0ec04-30e-drv89',_h:True,SER2:EXCL}))
 assert AR(_q,h).returncode==0
 e=AH(a,'ksbs89',CXBS,{_2:_6},AI({OK:True,BND:True,_3:_9,_2:_6}))
 assert AR(_q,e).returncode==0
 assert rjs(sc._session_snapshot_path(_TMP,'ksbs89')).get('read_only')is True
 assert AR(HPID,e).returncode==0
 assert AR(HPID,h).returncode==0
 assert _M(a)[_2]=='agent-c9e0ec04-30e-drv89'
 i=idlt();utime(Ao(a),(i,i))
 assert dcx(a,CXSF,{_2:_6,SUM:'idle-child'})[AO][BB]==_v
 assert ridm(a,'ksuc89',A7,mxp(),idrs(AF,'agent-succ-89',True)).returncode==0
 assert _M(a)[_F]==AF
 assert Au(AS(a),_6)is None
 assert dcx(a,CXSF,{_2:_6,SUM:'stale-child'})[AO][BB]==_v
 f=('a'*256)+'1';k=('a'*256)+'2'
 assert ridm(f,'klng89',A7,_5(),idrs(_0,_1,True)).returncode==0
 assert uses(_4({Af:f}))[_F]==_0
 assert uses(_4({Af:k}))=={}
 assert Av(SET,AK,BH,_ST,BE,sfs.slot_from_payload(_4({Af:f})),MERG,STAM,FJS,'{}',env).returncode==0
 assert uses(_4({Af:f}))[_F]==_0
 l="python3 -c \"from pathlib import Path; Path('tests/test_wb89.py').write_bytes(b'def test_x(): assert 0\\\\n')\"";c=_8();g=bhcx(c,ts);_W(g,c,('uwb89',t1),ocmd('kwb1',l,c,t1,'uwb89',''),AY('kwb2','pytest tests/test_wb89.py -q',c,t1,'uwb89','FAILED tests/test_wb89.py::test_x\n'+FL1))
 assert _S(_m(c,g),c,None,oks)==HELD
 _K(g,ocmd('kwb3','pytest tests/test_wb89.py -q',c,t2,'uwb89'))
 assert otcx(g,c)==[_j]
def test_empty_slot_subagent():
 B9();_,ts,t1,t2,t3=_i(40,30,20,10);a=_8('emp90')
 assert ridm(a,'kemp1',A7,msub(None),A9()).returncode==0
 assert not Ao(a).exists()
 assert Au(AS(a),_6)==_9
 i=AH(a,'kemp2',CXBS,{_2:_6},AI({OK:True,BND:True,_3:_9,_2:_6}))
 assert AR(_q,i).returncode==0
 assert rjs(sc._session_snapshot_path(_TMP,'kemp2')).get('read_only')is True
 assert AR(HPID,i).returncode==0
 assert not Ao(a).exists()
 assert ridm(a,'kemp3',A7,_5(),_Y()).returncode==0
 assert _M(a)[_F]==_0
 assert dcx(a,CXSF,{_2:_6,SUM:'pre-onboard-child'})is None
 k=idlt();utime(Ao(a),(k,k))
 assert ridm(a,'kemp4',A7,mxp(),_Y(AF,'agent-emp90-b')).returncode==0
 assert _M(a)[_F]==AF
 assert dcx(a,CXSF,{_2:_6,SUM:'prior-driver-child'})[AO][BB]==_v
 f=_8();m,q=bhag(f,ts);_C(q,'go',*_X(2,msub(),'k10',A9(),t1),*_X(4,mxp(),'k11',_Y(AF,'agent-ag90-b'),t2))
 assert _T(Ac(f,m,AGPX+TSF,{_2:_6,SUM:'child-of-a'}))[DEC]==_v
 ragx(agej(f,m,[_ST]),slot=f)
 assert _M(f)[_F]==AF
 assert Au(cdjs(f),_6)is None
 e=_8('sc90');AX(e,ts);o=msc(e)
 assert sptr(o,TBS,e,{BL:scrs({OK:True,BND:True,_3:_0,_2:'agent-sc90-a'},{OK:True,BND:True,_3:_0,_2:'agent-sc90-b'})},{_2:'agent-sc90-a'})==RFMI
 assert sptr(o,TBS,e,{'is_error':True,BL:{OK:True,BND:True,_3:_0,_2:'agent-sc90-err'}},{_2:'agent-sc90-err'})==RFFR
 assert sptr(o,TID,e,{BL:scrs({OK:True,_3:_0,_2:'agent-c9e0ec04-30e-w90',_h:True},{OK:True,_3:_0,_2:'agent-c9e0ec04-30e-w90',_h:True,ASR:{TIER:WEAK,PRV:False}})},{RSM:True})=='refused_weak_assurance'
 assert _M(e)[_2]==_1
 g=_8();r,n=bhag(g,ts);l=agdj(g,r);_C(n,'t1',*_E(2,'wm_t1','kwm1',t1))
 assert ptgt(_g(l,g,B6))==[BX('wm_t1')]
 _C(n,4,'t2',*_E(5,'wm_pre','kwm2',t2),agsy_m(7,SYME),*_E(8,'wm_post','kwm3',t3))
 assert ptgt(_g(l,g,B6))==[BX('wm_post')]
 c='s'*300;d=msc(c);_MP.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*_a:{BL:{OK:True,_F:_0,_2:_1,Ax:True}})
 assert d.ensure_session(c)[_U]=='ok'
 assert d.ensure_session(c)[_U]=='cached'
 assert sptr(d,TBS,c,{BL:{OK:True,BND:True,_3:_0}},{_2:'agent-long-rot90'})=='updated'
 assert d.read_session(c)[_2]=='agent-long-rot90'
 p="python3 -c \"from pathlib import Path; Path('staged.py').replace('tests/test_rep90.py')\"";b=_8();h=bhcx(b,ts);_W(h,b,('urp90',t1),ocmd('krp1',p,b,t1,'urp90',''),AY('krp2','pytest tests/test_rep90.py -q',b,t1,'urp90','FAILED tests/test_rep90.py::test_x\n'+FL1))
 assert _S(_m(b,h),b,None,oks)==HELD
 _K(h,ocmd('krp3','pytest tests/test_rep90.py -q',b,t2,'urp90'))
 assert otcx(h,b)==[_j]
def test_round91_clear_mirror():
 B9();_,ts,t1,t2=_i(30,20,10);env=henv();l=AG(_TMP/'ws_ro91');d=_8();scio.replace_session_cache(l/'.unitares'/_slot_filename(d),srec(d,_0,_1,host_session_id=d),home_path=Ao(d))
 assert rprf(d,_6,_9,owner_uuid=_0)
 chmod(l/'.unitares',0o500)
 try:
  assert Av(CLEA,AK,BH,str(l),BE,d,env).returncode==0
  assert not Ao(d).exists()
  assert Au(AS(d),_6)is None
 finally:chmod(l/'.unitares',0o700)
 assert monb('ob91',{OK:False,REF:True,Ag:[BJ({OK:True,_F:_0,_2:_1,Ax:True})]})[_U]==ONBF
 e=_8('sc91');AX(e,ts);o=msc(e)
 assert sptr(o,TBS,e,{BL:{BND:False,SCT:{OK:True,BND:True,_3:_0,_2:'agent-sc91-x'}}},{_2:'agent-sc91-x'})==RFFR
 assert sptr(o,TID,e,{BL:{ASR:{PRV:False},SCT:{OK:True,_3:_0,_2:'agent-c9e0ec04-30e-91',_h:True}}},{RSM:True})=='refused_weak_assurance'
 assert _M(e)[_2]==_1
 f=_TMP/'.unitares'/'session.json';BI(f,{_F:_0,_2:_1,BY:2});g='x'*16385
 assert Av(SET,AK,BH,_ST,BE,g,FJS,_4(srec('x',_9,_6)),env).returncode!=0
 assert Av(CLEA,AK,BH,_ST,BE,g,env).returncode!=0
 assert rjs(f)[_F]==_0
 b=_8();h,m=_G(b);_C(m,'t1',*_X(2,msub(None),'k10',A9(),t1))
 assert rag(_J(b,h,[_ST]),b)==RNON
 assert Au(cdjs(b),_6)==_9
 _C(m,4,'t2',*_X(5,_5(),'k11',_Y(),t2))
 assert rag(_J(b,h,[_ST]),b)==ROK
 assert _M(b)[_F]==_0
 assert _T(Ac(b,h,AGPX+TSF,{_2:_6,SUM:'adopted-child'}))==BV
 k=pslt(_4({KTH:'thr-coll-91'}));_R(k,ts,{BM:k.replace('thread_id','thread.id')})
 assert ases(_TMP,_4({KTH:'thr-coll-91'}))=={}
 assert hses(_TMP,_4({KTH:'thr-coll-91'}))=={}
 a=('c'*256)+'91';c=sfs.slot_key_for_vendor_id(a,sanitize=False);_R(c,ts,{BM:sfs.canonical_vendor_owner_id(a)});n=cxp('lc91.jsonl');_W(n,a,('ulc91',t1),A1('klc1',_N('lc91'),a,t1,'ulc91'))
 assert ptgt(_g(cxev(a,n),c,_V))==[BX('lc91')]
 assert Ai(c,_V).exists()
 assert Av(CLEA,AK,BH,_ST,BE,a,env).returncode==0
 assert not Ai(c,_V).exists()
 i=_TMP/'chk91.log'
 assert runp([PYEX,RTOU,'--host',_V,'--uuid',_0,'--client-session-id',_1,'--slot',e],inp='{}',env={**env,EMOD:'on',UNCH:str(i)}).returncode==0
 assert 'status=skip_no_operator_token'in Az(i)
def test_round92_identity_creat():
 from contextlib import contextmanager as ctxm;B9();_,ts,t1,t2=_i(30,20,10);d=_8();AX(d,ts)
 assert ridm(d,'kid92a',BW,{Ak:'CoRes92'},{OK:True,_3:_9,_2:_6,IDST:CREA}).returncode==0
 assert _M(d)[_F]==_0
 assert dcx(d,CXSF,{_2:_6,SUM:'co-res-92'})is None
 q=idlt();utime(Ao(d),(q,q))
 assert ridm(d,'kid92b',BW,{FNEW:True},{OK:True,_3:AF,_2:'agent-idle92',IDST:CREA}).returncode==0
 assert _M(d)[_F]==AF
 assert dcx(d,CXSF,{_2:_6,SUM:'stale-co-92'})[AO][BB]==_v
 c=_8();m,t=bhag(c,ts);_C(t,'go',*BK(2,AGID,{Ak:'AgCo92'},'kagi92',_4({OK:True,_3:_9,_2:_6,IDST:CREA}),t1))
 assert _T(Ac(c,m,AGPX+TSF,{_2:_6,SUM:'ag-co-92'}))==BV
 ragx(agej(c,m,[_ST]),slot=c)
 assert _M(c)[_F]==_0
 assert Au(cdjs(c),_6)==_9
 g=_8();AX(g,ts);i=AH(g,'k10',BW,{_2:_1},AI({OK:True,_3:_0,_2:'agent-c9e0ec04-30e-rot92',_h:True,ASR:CJ}))
 assert AR(_q,i).returncode==0
 o=AH(g,'k11',A7,{KWG:_4({FNEW:True})},AI({}))
 assert jld(AR(_q,o).stdout)[AO][BB]==_v
 assert AR(HPID,i).returncode==0
 assert _M(g)[_2]=='agent-c9e0ec04-30e-rot92'
 s=_4({Af:'s-a-92',CID:'s-b-92',TUID:'koth92',_d:'mcp__other-server__sync_state',TIN:{_2:'foreign-92'}})
 assert AR(_q,s).stdout.strip()==''
 assert monb('ob92a',{REF:True,BL:{OK:True,_F:_0,_2:_1}})[_U]==ONBF
 assert monb('ob92b',{OK:True,_F:_0,_2:_1,RWG:{OK:False,REF:True}})[_U]==ONBF
 scio.replace_session_cache(_TMP/'.unitares'/_slot_filename(MYSL),srec(MYSL,_0,_1),home_path=Ao(MYSL))
 assert monb(MYSL,{OK:True,_F:AF,_2:'agent-rep92',Ax:True},raw_host_session_id=MYSL)[_U]=='ok'
 assert _M(MYSL)[_F]==AF
 assert _M(MYSL)[BM]==MYSL
 f=_8();AX(f,ts);r=msc(f);sptr(r,TSY,f,{BL:{OK:True,REF:True}});sptr(r,TSY,f,{BL:{Ag:[{_Z:AV,AV:_4({OK:True})},{_Z:AV,IERR:True,AV:'boom'}]}})
 assert LACH not in _M(f)
 sptr(r,TSY,f,{BL:{OK:True,VERD:{_U:PROC}}})
 assert LACH in _M(f)
 b=_8('uds92');l=bhcx(b,ts);_W(l,b,('uuds92',t1),A1('k12',_N('uds92'),b,t1,'uuds92'));_MP.setenv(EMOD,'auto');_MP.setenv(EUDS,str(_TMP/'missing92.sock'))
 assert rout(_m(b,l),b,_V,_TMP)==BT
 _MP.delenv(EUDS,raising=False);_MP.setenv(ENTK,'narrow-uds-92')
 assert ptgt(pcdx(l,b))==[BX('uds92')]
 _MP.delenv(ENTK,raising=False);a=_8();e=bhcx(a,ts);_W(e,a,('uua1',t1),A1('kua1',_N('ua_dis1'),a,t1,'uua1'));n=to._state_lock
 @ctxm
 def _busy_lk(*_a,**_k):
  raise TimeoutError(SILO)
  yield
 _MP.setattr(to,STLO,_busy_lk)
 assert _S(_m(a,e),a)==OFF
 assert dmrk(Ai(a,_V)).exists()
 _MP.setattr(to,STLO,n)
 assert _S(_m(a,e),a)==OFF
 assert not dmrk(Ai(a,_V)).exists()
 assert Ar(a)[DITA]!=''
 k=j(e).st_ino
 with open(e,'w',encoding=UT8)as fh:fh.write('\n'.join((_4(cmta(a,WS)),_4(_e('uua_rw',t1)),_4(ocmd('k15','pytest tests/test_ua_rw.py -q # '+'p'*256,a,t1,'uua_rw'))))+'\n')
 chmod(e,384)
 assert j(e).st_ino==k
 _MP.setenv(EMOD,'on')
 assert _g(_m(a,e),a,_V,_L)==[]
 h=_8();p=bhcx(h,ts);u="python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"";_W(p,h,('usr92',t1),ocmd('ksr1',u,h,t1,'usr92','tests/test_srep92.py\n'),AY('ksr2','pytest tests/test_srep92.py -q',h,t1,'usr92','FAILED tests/test_srep92.py::test_x\n'+FL1))
 assert otcx(p,h)==[BD]
def test_round93_pretool_atomic():
 B9();_,ts,t1,t2=_i(30,20,10);env=henv();a=_8('agr93');e,l=bhag(a,ts);_C(l,'go',*_X(2,msub(),'k10',A9(),t1),*_X(4,mxp(),'k11',_Y(AF,'agent-agr93-b'),t2))
 assert _T(Ac(a,e,AGPX+TSF,{_2:_6,SUM:'pre-handoff'}))[DEC]==_v
 ragx(agej(a,e,[_ST]),slot=a)
 assert _M(a)[_F]==AF
 assert _T(Ac(a,e,AGPX+TSF,{_2:_6,SUM:'replay-after-stop'}))[DEC]==_v
 ragx(agej(a,e,[_ST]),slot=a)
 assert Au(cdjs(a),_6)is None
 b=_8();AX(b,ts);m=msc(b)
 assert sptr(m,TID,b,{BL:scrs({OK:True,_3:_0,_h:True},{OK:True,_2:'agent-c9e0ec04-30e-spliced',_h:True})},{RSM:True})==RFMI
 assert _M(b)[_2]==_1
 BI(Ao('amb_slot_93'),{_F:_0,_2:_1,KSL:'amb_slot_93',BY:2});g=msc('amb_slot_93')
 with raises(ForeignSlotProofError):g.prepare_tool_arguments(name=TSY,arguments={_o:'x'},slot='amb_slot_93')
 k,_=g.tool_call({Ak:TSY,ARG:{_o:'x'}},headers={})
 assert k==409
 assert monb('task_one_93',{OK:True,_F:AF,_2:'agent-task-one-93',Ax:True})[_U]=='ok'
 assert uses(_4({Af:'task_one_93'}))[_F]==AF
 assert _M('task_one_93')[BM]=='task_one_93'
 assert monb('task_one_93',{OK:True,_F:AF,_2:'agent-task-one-93b',Ax:True},host_harness='claude-code',host_session_id='task_one_93')[_U]=='ok'
 c=_TMP/'rem93.log';_MP.setenv(EMOD,'auto')
 assert runp([PYEX,RTOU,'--host',_V,'--uuid',_0,'--client-session-id',_1,'--slot',b,'--server-url',GEX],inp='{}',env={**env,EMOD:'auto',EOTK:OPTO,UNCH:str(c)}).stdout.strip()==OFF
 assert not c.exists()
 assert runp([PYEX,RTOU,'--host',_V,'--uuid',_0,'--client-session-id',_1,'--slot',b,'--server-url',GEX],inp='{}',env={**env,EMOD:'on',EOTK:OPTO,UNCH:str(c)}).stdout.strip()=='skip_untrusted_remote_server'
 assert 'status=skip_untrusted_remote_server'in Az(c)
 h=_TMP/'fifo93.log';os.mkfifo(h);n=perf();f=runp([PYEX,RTOU,'--host',_V,'--uuid',_0,'--client-session-id',_1,'--slot',b,'--server-url',GEX],inp='{}',timeout=3,env={**env,EMOD:'on',EOTK:OPTO,UNCH:str(h)})
 assert f.returncode==0
 assert perf()-n<1.5
 d=_8();AX(d,ts);i=jld(AR(_q,tev(d,AL,{_o:'hi'},'kat93'),env).stdout)
 assert i[AO][UPIN][_2]==_1
 assert sb.evict_if_stale(_TMP,_4({Af:d,TUID:'kat93',_d:AL,TIN:{_o:'hi'},TOUT:AI(DU)}),host=_V)=='marked_prior_process'
def test_round94_sidecar_readon():
 B9();_,ts,t1,t2=_i(30,20,10);env=henv();c=_8();n=msc(c)
 assert sptr(n,TID,c,{BL:{SCT:{OK:True,_3:_9,_2:_6}}},{Ak:'peer94'})=='refused_readonly_lookup'
 assert n.read_session(c)=={}
 a=AG(_TMP/'fk94');AG(a/HOOK);AG(a/SCRI);A8(a/HOOK/_q,Az(ROOT/HOOK/_q));chmod(a/HOOK/_q,0o755)
 for m in(ROOT/SCRI).glob('*.py'):
  if m.name!='governance_call_inject.py':os.symlink(m,a/SCRI/m.name)
 A8(a/SCRI/'governance_call_inject.py','def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["client_session_id"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for f in({_o:'x',_2:None},{_o:'x',_2:''}):
  l=runp(['bash',str(a/HOOK/_q),HOST,_V],inp=_4(tev(_8(),AL,f,'k14')),cwd=_TMP,env=env)
  assert l.stdout.strip()==''
 for o in('bound ok',[]):
  assert oh.is_successful_onboard(oh.unwrap_tool_response({BL:{OK:True,Ax:True,_F:_0,_2:_1,Ag:o}}))is True
 h=pslt(_4({KTH:'thr-fb-94'}))
 assert monb(h,{OK:True,_F:_0,_2:_1,Ax:True})[_U]=='ok'
 k=cxp('fb94.jsonl');_W(k,'thr-fb-94',('ufb94',t1),A1('k10',_N('fb94'),'thr-fb-94',t1,'ufb94'))
 assert ptgt(_g({KTH:'thr-fb-94',TRPA:str(k)},h,_V))==[BX('fb94')]
 g=cmtw('pytest --rootdir=tests tests/unit tests/test_b.py');e=[to._edited_test_token('tests/unit/test_a.py',WS)]
 assert to._consume_matching_dirty_tests(e,g,WS,outcome_emit=BD,output='FAILED unit/test_a.py::test_new - AssertionError\n'+FL1)is True
 assert e==[]
 b=_8();AX(b,ts);i=idlt();utime(Ao(b),(i,i))
 assert ridm(b,'kidl94',A7,_5(None,RDSP),_Y(AF,'agent-disp-idle94')).returncode==0
 assert _M(b)[_F]==AF
 assert dcx(b,CXSF,{_2:'agent-disp-idle94',SUM:'disp-idle'})is None
 d=_8('pp94');_R(d,ts,{BM:d,AB:True})
 assert ridm(d,'kpp94a',A7,_5(None,RDSP),A9()).returncode==0
 assert _M(d)[AB]is True
 assert ridm(d,'kpp94b',A7,mxp(),_Y(AF,'agent-drv-pp94')).returncode==0
 assert _M(d)[_F]==AF
 assert dcx(d,CXSF,{_2:_6,SUM:'disp-adopted'})is None
def test_round95_sidecar_explic():
 B9();_,ts,t1,t2=_i(30,20,10);env=henv();e=_8();i=msc(e)
 assert sptr(i,TID,e,{BL:{SCT:{OK:True,Ax:False,_h:False,_3:_9,_2:_6}}},{_3:_9})=='refused_readonly_lookup'
 assert i.read_session(e)=={}
 assert sptr(i,TID,e,{BL:{OK:True,Ax:True,_F:_0,_2:_1,Ag:'bound ok'}},{FNEW:True})=='updated'
 assert i.read_session(e)[_F]==_0
 f=_8();k=msc(f)
 assert sptr(k,TID,f,{BL:{OK:True,Ax:True,_F:_9,_2:_6,Ag:[]}},{FNEW:True})=='updated'
 assert k.read_session(f)[_F]==_9
 c=_8('ch95');AX(c,ts);rprf(c,_6,_9,owner_uuid=_0)
 assert AR(_q,tev(c,BW,{_3:_0,RSM:True},'kdrv95'),env).returncode==0
 assert AR(_q,tev(c,CXBS,_I('agent-ch95-rot'),'kch95'),env).returncode==0
 assert ridm(c,'kch95',CXBS,_I('agent-ch95-rot'),{OK:True,BND:True,_3:_9,_2:'agent-ch95-rot'}).returncode==0
 assert Au(cdjs(c),'agent-ch95-rot')==_9
 assert ridm(c,'kdrv95',BW,{_3:_0,RSM:True},{OK:True,_h:True,_3:_0,_2:'agent-c9e0ec04-30e-drv95'}).returncode==0
 assert _M(c)[_2]=='agent-c9e0ec04-30e-drv95'
 assert cmet("cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")['wrote_test']is False
 assert cmet("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")['wrote_test']is True
 d=_8();l=bhcx(d,ts);_W(l,d,('uct95',t1),ocmd('kct1',"cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF",d,t1,'uct95','ok\n'),AY('kct2','pytest tests/test_cat95.py -q',d,t1,'uct95','FAILED tests/test_cat95.py::test_a\n'+FL1))
 assert otcx(l,d)==[BD]
 a='agy-long95-'+'a'*260;AG(mmrk(a).parent);wjs(mmrk(a),{'ts':nows()});AD(a,'klg95')
 assert mmrk(a).exists()
 assert ptip(a).exists()
 assert Av(CLEA,AK,BH,_ST,BE,a).returncode==0
 assert not mmrk(a).exists()
 assert not ptip(a).exists()
 h=monb(_8(),{IERR:True,Ag:[{_Z:AV,AV:_4({ERRO:'need traj','recovery':{REAS:'trajectory_required','hint':'boot'}})}]})
 assert h[_U]=='trajectory_required'
 assert h['recovery_hint']=='boot'
 wslh(_TMP,'self_95',ts);m=jld(AR(_q,tev('self_95',BW,{},'ksf95'),env).stdout)
 assert 'unstamped pre-upgrade binding'in m[AO]['permissionDecisionReason']
 assert 'unstamped pre-upgrade binding'in str(_T({CID:'self_95',Ae:_B(AGID,{})}))
 b=_8();g=bhcx(b,ts);_W(g,b,('uqh1',t1),Al('p'*70000,'message',t1),A1('kqh1',_N('qh_old'),b,t1,'uqh1'));sevh(_TMP,_MP,token=None,g='auto')
 assert _g(_m(b,g),b,_V,OFF)==[]
 assert Ar(b)[DITA].startswith('ht:')
 sevh(_TMP,_MP,token=OPTO,g='on');_K(g,_e('uqh2',t2),A1('kqh2',_N('qh_new'),b,t2,'uqh2'))
 assert ptgt(_g(_m(b,g),b,_V))==[BX('qh_new')]
def test_round96_agy_coresident():
 B9();_,ts,t1,t2=_i(30,20,10);env=henv();b=_8();h,o=bhag(b,ts);_C(o,'go',*_X(2,{FNEW:True,SPWN:REXP},'k10',A9(),t1),*_E(4,'zco96','k11',t2));ragx(agej(b,h,[_ST]),slot=b)
 assert sl.check_subagent_session_proof_entry(_4({CID:b}),_6)==('present',_9,'co_resident')
 assert _g(agej(b,h,[_ST]),b,B6,_L)==[]
 assert rjs(Ai(b,B6))[AC]is True
 g=_8();m=monb(g,{SCT:{OK:True,_3:_0,_2:_1,Ax:True},Ag:[{_Z:AV,AV:_4({OK:True,_F:_0,_3:_0,_2:_1,Ax:True})}]})
 assert m[_U]=='ok'
 assert _M(g)[_F]==_0
 f=_8();n=monb(f,{SCT:{OK:True,_F:_9,BID:{_F:_9,_2:_6}},Ag:[{_Z:AV,AV:_4({OK:True,_F:_9,_2:_6})}]})
 assert n[_U]=='ok'
 assert _M(f)[_2]==_6
 e='x'*257
 assert monb(e,{OK:True,_F:_0,_2:_1,Ax:True})[_U]=='ok'
 assert monb(e,{OK:True,_F:_9,_2:_6,Ax:True})[_U]=='ok'
 a=_8();AX(a,ts);i=idlt();utime(Ao(a),(i,i))
 assert jld(AR(_q,tev(a,AL,{_o:'hi'},'kidl96'),env).stdout)[AO][BB]==_v
 assert dhk(CLD,{Af:a,_d:AL,TIN:{_o:'hi'}},_4({Af:a}))[AO][BB]==_v
 assert dhk(CLD,{Af:a,_d:CXPX+'search_shared_memory',TIN:{'query':'q'}},_4({Af:a}))is None
 assert not sc._session_snapshot_path(_TMP,'kidl96').exists()
 c=_8();AX(c,ts);d=AG(_TMP/'fk96');AG(d/HOOK);AG(d/SCRI);A8(d/HOOK/_q,Az(ROOT/HOOK/_q));chmod(d/HOOK/_q,0o755)
 for l in(ROOT/SCRI).glob('*.py'):
  if l.name!='_session_cache_io.py':A8(d/SCRI/l.name,Az(l))
 A8(d/SCRI/'_session_cache_io.py',Az(ROOT/SCRI/'_session_cache_io.py')+'\n_orig_res=reserve_session_cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None,include_clear_counters=False):\n replace_session_cache(p,{"uuid":"'+AF+'","client_session_id":"agent-b-race96","slot":"'+c+'","host_session_id":"'+c+'","schema_version":2,"prior_process":False},home_path=home_path)\n return _orig_res(p,home_path=home_path,include_clear_counters=include_clear_counters)\n');k=jld(runp(['bash',str(d/HOOK/_q),HOST,_V],inp=_4(tev(c,AL,{_o:'hi'},'kck96')),cwd=_TMP,env={**env,'CLAUDE_PLUGIN_ROOT':str(d)}).stdout)
 assert k[AO][UPIN][_2]=='agent-b-race96'
 assert rjs(sc._session_snapshot_path(_TMP,'kck96'))['owner_uuid']==AF
def test_round97_idle_compact():
 import compaction_report as cr;B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=henv();g=idlt();b=_8();AX(b,ts);utime(Ao(b),(g,g))
 assert cr.build_payload(_4({Af:b,'source':'compact'}),host=_V,cwd=_ST)is None
 i=runp(['bash',str(ROOT/HOOK/'session-start'),HOST,_V],inp=_4({Af:b,'source':'compact'}),cwd=_TMP,env={**env,UNSE:HT13,UNC2:OFF2}).stdout
 assert 'resumed an earlier host process'in i
 assert ba.is_idle(Ao(b),b,_0,_1)is True
 a=_8();AX(a,ts)
 assert AR(_q,tev(a,AL,{_o:'hi'},'kck97'),env).returncode==0
 assert AR(HCHK,{Af:a,TUID:'kck97',_d:AL,TIN:{_o:'hi'},TOUT:AI({OK:True,VERD:PROC})},env).returncode==0
 utime(Ao(a),(g,g))
 assert ba.is_idle(Ao(a),a,_0,_1)is False
 d=_8();AX(d,ts);chmod(Ao(d),0o644)
 assert AR(_q,tev(d,AL,{_o:'hi'},'k644'),env).stdout.strip()==''
 assert not sc._session_snapshot_path(_TMP,'k644').exists()
 assert monb(_8(),{SCT:{OK:True,_F:_0,_2:_1,Ax:False,ASR:{PRV:False,TIER:WEAK}}})[_U]==ONBF
 assert monb(_8(),{SCT:{OK:True,_F:_0,_2:_1,Ax:True,_h:True}})[_U]==ONBF
 e=_8();AX(e,ts)
 assert AR(_q,tev(e,A7,{_2:_1,RSM:True},'krm97'),env).returncode==0
 assert ridm(e,'krm97',A7,{_2:_1,RSM:True},{OK:True,Ax:False,_h:True,_3:_0,BID:{_F:_0,_2:'agent-unproven-rot97'}}).returncode==0
 assert _M(e)[_2]==_1
 f=_8();_R(f,ts,uuid=_9,csid=_6,extra=Ab(f));k=msc(f);sptr(k,TSY,f,{BL:{OK:True,_3:_0,_2:_1,VERD:PROC}},{_2:_1})
 assert LACH not in _M(f)
 c=_8();h=bhcx(c,ts);_W(h,c,('ucp97',t1),ocmd('kcp1','cp seed.py tests/test_new97.py && pytest tests/test_old97.py -q',c,t1,'ucp97'),AY('kcp2','pytest tests/test_new97.py -q',c,t2,'ucp97','FAILED tests/test_new97.py::test_a\n'+FL1),AY('kcp3','pytest tests/test_new97.py -q',c,t3,'ucp97','FAILED tests/test_new97.py::test_a\n'+FL1))
 assert otcx(h,c)==[BD]
 assert cmet('python3 -c "p=Path(\'tests/test_seq97.py\');p.write_text(\'x\');p=Path(\'README.md\')"')['wrote_test']is True
 assert cmet('python3 -c "p=Path(\'README.md\');p.write_text(\'x\');p=Path(\'tests/test_seq97.py\')"')['wrote_test']is False
def test_round98_idle_proofless():
 import identity_sidecar as isc;B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=henv();g=idlt();a=_8();p,q=bhag(a,ts);_C(q,'go');utime(Ao(a),(g,g))
 assert dhk(_V,{Af:a,_d:CXSF,TIN:{SUM:'s'}},_4({Af:a}))[AO][BB]==_v
 assert dhk(CLD,{Af:a,_d:CXUT,TIN:At(TSY,{_o:'x'})},_4({Af:a}))[AO][BB]==_v
 assert _T(Ac(a,p,An,{_o:'x'}))==BV
 assert _T(Ac(a,p,AGSM,{'query':'q'}))==BV
 assert dhk(_V,{Af:a,_d:AL,TIN:{_2:_1,_o:'x'}},_4({Af:a}))is None
 b=_8();AX(b,ts);m=msc(b);ev=threading.Event();dn=threading.Event()
 def _post_sg(_u,pl,*_r):
  if pl.get(Ak)==TID:ev.set();dn.wait(3);return({BL:{OK:True,_3:_0,_2:'agent-c9e0ec04-30e-rot98',_h:True,ASR:CJ}},1,'')
  return({BL:{OK:True,_3:_0,_2:_1,VERD:PROC}},1,'')
 _MP.setattr(isc,'_post_json',_post_sg);rs=[];th=threading.Thread(target=lambda:rs.append(m.tool_call({Ak:TID,ARG:{_3:_0,RSM:True}},headers={})));th.start();ev.wait(3)
 assert m.tool_call({Ak:TSY,ARG:{_o:'mid'}},headers={})[0]==200
 dn.set();th.join(3)
 assert rs[0][1]['sidecar']['identity_cache_update']=='updated'
 assert _M(b)[_2]=='agent-c9e0ec04-30e-rot98'
 c=_8();AX(c,ts);n=msc(c);_MP.setattr(isc,'_post_json_any',lambda*_a:(_R(c,ts,uuid=_9,csid=_6,extra=Ab(c)),({BL:{OK:True,VERD:PROC},'id':1},200,1,''))[1]);n.mcp_proxy({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{Ak:TSY,ARG:{_o:'late'}}},headers={},path='/mcp/')
 assert LACH not in _M(c)
 _MP.setattr(isc,'submit_checkin',lambda**_k:(_R(c,ts,uuid=AF,csid='agent-tc98-b',extra=Ab(c)),'sent')[1]);n.turn_checkin({_o:'tc'},headers={})
 assert LACH not in _M(c)
 d=_8();u_rsp={OK:True,_h:True,BID:{_F:_9,_2:_6}}
 assert ridm(d,'kru98',BW,{_3:_0,RSM:True},u_rsp).returncode==0
 assert not Ao(d).exists()
 assert sptr(msc(d),TID,d,{BL:{OK:True,_h:True,_3:_9,_2:_6}},{_3:_0,RSM:True})==RFFR
 e=_8();r,w=_G(e);_C(w,'go',*BR(2,{_3:_0,RSM:True},'k10',u_rsp,t1),*_X(4,{_2:_1,RSM:True},'k11',{OK:True,Ax:False,_h:True,_3:_0,BID:{_F:_0,_2:_6}},t2),*_E(6,'zag98','k12',t3));ragx(agej(e,r,[_ST]),slot=e)
 assert not Ao(e).exists()
 assert Bc(_J(e,r,[_ST]),e,bound=True)[1][AC]is True
 f=_8();_R(f,ts,{BM:f,CTOK:'v1.secret-98'})
 assert AR(_q,tev(f,AL,{_o:'hi'},'kck98a'),env).returncode==0
 assert AR(HCHK,{Af:f,TUID:'kck98a',_d:AL,TIN:{_o:'hi'},TOUT:AI({OK:True,RWG:{REF:True}})},env).returncode==0
 assert LACH not in _M(f)
 assert AR(_q,tev(f,AL,{_o:'hi'},'kck98b'),env).returncode==0
 assert AR(HCHK,{Af:f,TUID:'kck98b',_d:AL,TIN:{_o:'hi'},TOUT:AI({OK:True,VERD:PROC})},env).returncode==0
 assert LACH in _M(f)
 h=_8();x=bhcx(h,ts);_W(x,h,('usm98',t1),AY('ksm1','cp seed.py tests/test_same98.py && pytest tests/test_same98.py -q',h,t1,'usm98','FAILED tests/test_same98.py::test_a\n'+FL1),AY('ksm2','pytest tests/test_same98.py -q',h,t2,'usm98','FAILED tests/test_same98.py::test_a\n'+FL1))
 assert otcx(x,h)==[BD]
def test_round99_idle_resume_and_codex_uuid():
 B9();_,ts,t1,t2,t3,t4=_i(50,40,30,20,10);g=idlt();a=_8();AX(a,ts);ba.touch(a,_0,_1);utime(Ao(a),(g,g));utime(ba.activity_path(a),(g,g));dm=dhk(_V,{Af:a,_d:AL,TIN:{_o:'x'}},_4({Af:a}))
 assert 'pass client_session_id explicitly'in dm[AO]['permissionDecisionReason']
 assert ridm(a,'kir99',BW,{_2:_1,RSM:True},{OK:True,_3:_0,_2:_1,_h:True,ASR:CJ}).returncode==0
 assert ba.is_idle(Ao(a),a,_0,_1)is False
 assert dhk(_V,{Af:a,_d:AL,TIN:{_o:'x'}},_4({Af:a}))[AO][UPIN][_2]==_1
 b=_8('io99');_R(b,ts,{BM:b,B4:HABA});utime(Ao(b),(g,g))
 assert ridm(b,'kio99',BW,{FNEW:True},{OK:True,_3:AF,_2:'agent-io99',IDST:CREA}).returncode==0
 assert _M(b)[B4]==AGEN
 c=_8();AX(c,ts)
 assert monb(c,{SCT:{OK:True,_3:_9,Ax:True}})[_U]==ONBF
 assert _M(c)[_F]==_0
 d=_8();p=bhcx(d,ts);_W(p,d,('ucu99',t1),css(d,'ucu99',mxp(),_4(A9()),t1),cide(d,'ucu99',{_3:_9,RSM:True},_4({OK:True,_h:True,_3:_0,_2:_1,ASR:CJ}),t2),_7('kcu1','ucu99','zcu99',d,t3))
 assert _g(_m(d,p),d,_V,_L)==[]
 assert Ar(d)[AC]is True
 e=_8();q=bhcx(e,ts);_W(q,e,('ucf99',t1),cide(e,'ucf99',{_3:_9},_4({OK:True,_h:True,_3:_9,_2:_6,ASR:CJ}),t1),_7('kcf1','ucf99','zcf99',e,t2))
 assert _g(_m(e,q),e,_V,_L)==[]
 assert Ar(e)[AC]is True
 f=_8();r=bhcx(f,ts);_W(r,f,('uor99',t1),ocmd('kor1','pytest tests/test_ord99.py -q && cp seed.py tests/test_ord99.py',f,t1,'uor99'),AY('kor2','pytest tests/test_ord99.py -q',f,t2,'uor99','FAILED tests/test_ord99.py::test_a\n'+FL1),AY('kor3','pytest tests/test_ord99.py -q',f,t3,'uor99','FAILED tests/test_ord99.py::test_a\n'+FL1))
 assert otcx(r,f)==[BD]
def test_round100_idle_reads_rejected_id_agy_cmp_and_win():
 B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=henv();g=idlt();a=_8();AX(a,ts);utime(Ao(a),(g,g))
 assert dhk(_V,{Af:a,_d:CXPX+TCW,TIN:{}},AS(a))is None
 assert dhk(CLD,{Af:a,_d:CXPX+'get_governance_metrics',TIN:{}},AS(a))is None
 assert dhk(CLD,{Af:a,_d:CXUT,TIN:At('dialectic',{ACTI:GET})},AS(a))is None
 assert dhk(CLD,{Af:a,_d:CXUT,TIN:{_d:TSY,_2:_1,ARG:{_2:None,_o:'x'}}},AS(a))[AO][BB]==_v
 b=_8();BI(Ao(b),{**rjsr(b,_0,_1,PI99,ts),BM:b})
 assert jld(AR(_q,tev(b,BW,{FNEW:True},'krj100'),env).stdout)[AO][BB]==_v
 assert dhk(CLD,{Af:b,_d:CXUT,TIN:At(TID,{FNEW:True})},AS(b))[AO][BB]==_v
 assert AR(HPID,AH(b,'krj100',BW,{FNEW:True},AI(A9())),env).returncode==0
 assert _M(b)[_F]==_0
 assert _M(b)[AB]is True
 c=_8();p,q=bhag(c,ts);_C(q,'go',*agcs(2,'cp seed.py tests/test_ac100.py && pytest tests/test_ac100.py -q','kac1',t1,'FAILED tests/test_ac100.py::test_a\n'+FL1,code=1),*agcs(4,'pytest tests/test_ac100.py -q','kac2',t2,'FAILED tests/test_ac100.py::test_a\n'+FL1,code=1))
 assert otcs(pagh(p,c))==[BD]
 d=_8();u,v=bhag(d,ts);_C(v,'go',*BR(2,{_3:_0},'k10',{OK:True,_h:True,_3:_0,_2:'agent-rot100',ASR:CJ},t1));ragx(agej(d,u,[_ST]),slot=d)
 assert _M(d)[_2]=='agent-rot100'
 assert to._normalize_host_cwd('file:///C:/Users/dev/repo')==('C:/Users/dev/repo',False)
 assert to._normalize_host_cwd('C:\\Users\\dev\\repo')==('C:/Users/dev/repo',False)
 assert cmet(['.venv\\Scripts\\pytest.exe','C:\\Users\\dev\\repo\\tests\\test_win.py','-q'],cwd='C:\\Users\\dev\\repo')['targets']==['tests/test_win.py']
 assert cmet('.venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win.py -q',cwd='C:/Users/dev/repo')['targets']==['tests/test_win.py']
 _MP.delattr(os,'geteuid',raising=False);_MP.delattr(os,'getuid',raising=False);_MP.delattr(os,'O_NONBLOCK',raising=False)
 assert to._read_private_file_text(Ao(b))!=''
 pcur(adir(_TMP)/k9)
def test_round101_idle_marked_unbound_checkin_and_snapshot_slot():
 B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=henv();g=idlt();a=_8();AX(a,ts);utime(Ao(a),(g,g));id_d=dhk(_V,{Af:a,_d:BW,TIN:{}},AS(a))
 assert 'check_working_state directly'not in id_d[AO]['permissionDecisionReason']
 assert dhk(CLD,{Af:a,_d:CXPX+AGEN,TIN:{ACTI:'archive',AID:'target-ag'}},AS(a))[AO][BB]==_v
 assert dhk(CLD,{Af:a,_d:CXUT,TIN:At(AGEN,{ACTI:'archive',AID:'target-ag'})},AS(a))[AO][BB]==_v
 assert ba.mark(_ST,AS(a))=='marked_prior_process'
 assert _M(a)[PRSN]=='idle'
 assert dhk(CLD,{Af:a,_d:CXSF,TIN:{SUM:'s'}},AS(a))[AO][BB]==_v
 assert dhk(_V,{Af:a,_d:CXPX+TCW,TIN:{}},AS(a))is None
 assert ridm(a,'km101',A7,{FNEW:True},{OK:True,_3:AF,_2:'agent-m101',Ax:True}).returncode==0
 assert _M(a)[_F]==AF
 assert _M(a)[AB]is False
 assert dhk(_V,{Af:a,_d:AL,TIN:{_o:'ok'}},AS(a))[AO][UPIN][_2]=='agent-m101'
 b=_8()
 assert ridm(b,'knc101',A7,{FNEW:True},{OK:True,_3:_9,Ax:True}).returncode==0
 assert not Ao(b).exists()
 c=_8();AX(c,ts);Av(BUED,BH,_ST,BE,c,FIPA,'a.py',env)
 assert AR(_q,tev(c,AL,{_o:'hi'},'kub101'),env).returncode==0
 assert AR(HCHK,AH(c,'kub101',AL,{_o:'hi'},AI({OK:True,'status':'unbound','unbound_reason':{REAS:SER4}})),env).returncode==0
 assert LACH not in _M(c)
 assert jld(Av(GET,MILE,BH,_ST,BE,c,env).stdout)[EDCO]==1
 d=_8();e=_8();AX(d,ts)
 assert Av('snapshot-session',BH,_ST,BE,d,'--event-id','sh101',env).returncode==0
 sp=sc._session_snapshot_path(_TMP,'sh101')
 assert sp.exists()
 assert sc.consume_snapshot_and_record_subagent_proof(_TMP,e,'sh101',_6,_9)is False
 assert sp.exists()
 assert AR(HPID,AH(e,'sh101',A7,{FNEW:True,SPWN:RSUB},AI(A9())),env).returncode==0
 assert sp.exists()
 f=_8();r=bhcx(f,ts);_W(r,f,('u101',t1),ocmd('kc101a','cp seed.py tests/test_new101.py && pytest tests/unit -q',f,t1,'u101'),AY('kc101b','pytest tests/test_new101.py -q',f,t2,'u101','FAILED tests/test_new101.py::test_a\n'+FL1),AY('kc101c','pytest tests/test_new101.py -q',f,t3,'u101','FAILED tests/test_new101.py::test_a\n'+FL1))
 assert otcx(r,f)==[BD]
