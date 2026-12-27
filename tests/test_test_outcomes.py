'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;HOK0='Command exited with code 0.\n\nCommand output:\n';FLLN='1 failed in 0.1s\n';USFX='-1111-4222-8333-444444444444';import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;SLOT='32cf1877-8670-465e-bae5-9357c1a96f14';UUID='c9e0ec04-30e8-42cf-b771-362e159bab5e';CSID='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;time_v=time;updc=scio.update_session_cache;pfil=sl.resolve_proof_session_file;gslt=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;CSD='client_session_id';WS='/workspace';AUID='agent_uuid';VER='schema_version';TSS='start_session'
KTNT='foreign_tainted';RAFS='resolved_after_s';C_YM='%Y-%m-%dT%H:%M:%SZ';SID='session_id';STP='step_index';PPRC='prior_process';FWS='--workspace';PASS='test_passed';EOTK='UNITARES_OPERATOR_TOKEN';TBS='bind_session';CID='conversationId';ORIG='onboard_origin';TRUN='run_command';HPRE='pre-governance-call';HPID='post-identity';PRSN='prior_process_reason';TIN='tool_input';TOUT='tool_response';TUID='tool_use_id';TNAM='tool_name';AMOU='ambiguous_output';OFF='skip_disabled';LIST='lineage_state';ASR='identity_assurance';BID='bound_identity';SCT='structuredContent';AGPX='mcp_unitares-governance_';CXPX='mcp__unitares-governance__';AGSS=AGPX+'start_session';AGSY=AGPX+'sync_state';AGID=AGPX+'identity';AGBS=AGPX+'bind_session';AGUT=AGPX+'use_tool';AGCW=AGPX+'check_working_state';CXSS=CXPX+'start_session';CXSY=CXPX+'sync_state';CXID=CXPX+'identity'
CXBS=CXPX+'bind_session';CXUT=CXPX+'use_tool';UNGO='unitares-governance';HABA='harness_backstop';SERE='server_rejected';OK='success';CDX='codex';AGTR='_AGY_TRANSCRIPT_TAIL_BYTES';TECA='[test-cache] MISS\n1 passed in 0.1s\n';CNT='content';DEC='decision';SPLN='PLANNER_RESPONSE';IDST='identity_status';REXP='explicit';MAGA='MAX_GAP_BIND_SCAN_BYTES';HOUT='hookSpecificOutput';ARG='arguments';RTRY='retryable_failure';HOST='--host';TID='identity';TSY='sync_state';CBAT='cache_bound_at';RTXT='response_text';OK2='2 passed in 0.1s\n';TGTS='targets';SYGE='.system_generated';FSL='--slot';TOOL='toolCall';STAT='status';PDEC='permissionDecision';HSID='host_session_id';RSMD='resumed';OVER='overwrite';COMP='completed';ICMD='CommandExecution';EPID='UNITARES_HOOK_HOST_PID';BAT='bound_at';SESS='session';PRVE='prefix_verify_next_block';KINC='scan_incomplete'
DET='detail';AID='agent_id';SE12='session_123';EXUN='_explicitly_unproven';PRV='caller_proven';UT8='utf-8';NEW='is_new';STBO='_step_bound_at';ANTI='antigravity';PID='parent_agent_id';SUSR='USER_INPUT';SECA='session_cache.py';CTOK='continuity_token';SPWN='spawn_reason';FAIL='test_failed';UID3='22222222-2222-4222-8222-222222222222';CMD='command';SE13='session.123';STLO='_state_lock';SLCO='slot_collision';AMCO='ambiguous_compound';DISK='disabled_skip_until_offset';REPR='_recompute_prefix_shas_for_rewinds';KOFF='offset';C_20='2026-12-25T12:00:01+00:00';C_22='2026-12-25T12:00:00+00:00';KTH='thread_id';WORE='/workspace/repo-a';CRWI='credentials_withheld';TCW='check_working_state';RERE='rebind_refused';EDON='item_completed';SE14='session+123';USIN='user_input';OUTX='output.txt';OTYP='outcome_type';REHO='rejected_host_proc';EMOD='UNITARES_TEST_OUTCOMES';EOFL='UNITARES_OPERATOR_TOKEN_FILE';RES='result'
AOUT='aggregated_output';ALLOW='allow';SSYS='SYSTEM_MESSAGE';KSHA='cursor_prefix_sha256';ESEN='UNITARES_SECRETS_ENV';KTRN='turn_id';CREA='created';NOBI='_non_binding';REBI='rejected_binding';SER2='session_resolution_source';C_23='2026-12-25T11:59:00+00:00';ORRE='orchestrated_resume';RESP='response';SCKE='scope_keys';REDE='review.demo';RSM='resume';SUM='summary';OPTO='op-token';HCHK='post-checkin';COAT='completed_at';UID='uuid';TYP='type';NONE='none';EMIT='emit';TOO2='tool';KSL='slot';SENT='sent';BND='bound';DENY='deny';FAI2='failed';NAME='name';FJS='--json';RSUB='subagent';SCDE='./scripts/dev/test-cache.sh --quick';CAID='call_id';RUNN='RUNNING';POMI='_positive_mint';FNEW='force_new';CODE='exit_code';KWG='kwargs';SCRI='scripts';SGEN='GENERIC';REFA='resume_failed';COGA='cold_gap_scan';AGCU='agent-current';RECO='rejected_coincidental'
SUBY='_superseded_by_in_turn_eviction';TEXT='text';GASC='GAP_SCAN_CHUNK_BYTES';SE1='session_1';LACH='last_checkin_ts';COA2='completed_at_ms';CLD='claude';EDCO='edit_count';PRBL='_PREFIX_BLOCK_BYTES';EUDS='UNITARES_OUTCOME_UNIX_SOCKET';USBI='/usr/bin:/bin:/usr/local/bin';TRAN='transcriptPath';RECS='requested_csid';EXCL='explicit_client_session_id';MILE='milestone';FIWO='file:///workspace';EAGD='ANTIGRAVITY_APP_DATA_DIR';KIND='kind';PAO='pao';DEVI='device';TOCA='tool_calls';RCMP='compaction';ESTR='item_started';SEPR='_server_proven_identity';REF='refused';SES2='sessions';EXDG='XDG_CONFIG_HOME';OBIN='observed_injected_csid';FIW2='file:///workspace/repo';ENTK='UNITARES_OUTCOME_TOKEN';STEP='steps';CLEA='clear';CA1='call_1';MONO='monotonic';SEEN='secrets.env';RED2='review_demo';RED3='review+demo';FIPA='--file-path';ARTI='artifactDirectoryPath';DONE='DONE';COLE='Content-Length';C_24='2026-12-20T00:00:00Z'
INOD='inode';ERRO='error';VERD='verdict';PROC='proceed';PAY='payload';MERG='--merge';TDI='t-dis-bind';MCTO='mcp_tool_call';AGFO='agent-foreign';SEBI='secret-bind-csid-54';BIIN='binding_incarnation';TRTR='_trusted_transcript';C_1P='1 passed in 0.10s\n';C_12='1 passed in 0.01s\n';EVIC='|evicted';SERA='secret-raw-csid-53';EXSE='explicit_sent_csid';OK3='3 passed in 0.1s\n';KIT='item';BUED='bump-edit';TMO='uncertain_timeout';PFAL='permanent_failure';EXTU='excluded_turn_ids';CUBL='cursor_block_shas';LIRE='_lineage_rejected';STAM='--stamp';SIR6='sidecar_r68';REAT='rejected_at';R7CD='r70-cdx-amb';TUT='use_tool';STE2='stepless';BIZS='/bin/zsh';SRSN='suppress_reason';AGSI='agent-sibling-b';AGNE='agent-new-owner';RENU='renumbered';AGSB='agent-sb-b';WORK='workspacePaths';RWG='raw_governance';PART='partial_failed';TU1='turn-1';SERV='server';PYTE='pytest';COD2='.codex';TIER='tier'
STAR='start';TPR='t-proof';REC2='records';IERR='isError';SE15='session.1';CAMC='call_mcp_tool';gtok=to.resolve_operator_token;mono=time.monotonic;aclf=to.advance_and_classify;jld=json.loads;chmod=os.chmod;cmet=to.extract_command_metadata;aobr=she._extract_onboard_response_from_generic;sprc=subprocess.run;crtx=to._extract_codex_tool_response_text;sprf=sl.lookup_subagent_session_proof;rprf=sl.record_subagent_session_proof;PERR='post_failed';TPAT='apply_patch';QJS='q.jsonl';RJS='r.jsonl';AGY='agy';SJS='s.jsonl';SLA0=f'{SLOT}-a0';SLA2=f'{SLOT}-a2';STR='\n';SLA3=f'{SLOT}-a3';OFF2='off';SLA4=f'{SLOT}-a4';SEID='{"session_id":"session-1"}';SET='set';REVT='event_msg';TIME='timestamp';SUCC='Success.';TE1='team_1';TJS='t.jsonl';CWD='cwd';SLA5=f'{SLOT}-a5';CSCL='csid-clr80';GET='get';HOME='HOME';PATH='PATH';WEAK='weak';AGME='agent_message'
REAS='reason';OUTP='output';UJS='u.jsonl';TU2='turn 2';WOR2='work';SA1='sample_1';ARCH='archived';PAS2='passed';UPIN='updatedInput';CHLO='checkins.log';COMM='CommandLine';ITRE='ITIMER_REAL';AGB='agent-b-new';AGAP='agy-app';PHAN='phantom';MI12='mig.123';TUFP='turn_fp';AGF='agent-f';TRO='t-rot';UAZ='uaz';UAA='uaA';CFA='cf-a';AGEN='agent';RESE='rebind_seq';CRA2='created_at';NEST='next_state';AGSW='agent-sw-b';SER3='ServerName';ERCO='error_code';HOOK='hooks';E5XX='uncertain_http_5xx';OUTR='outcome-tracker-withheld.jsonl';REBO='read_bound';MYSL='my_slot';TE2='team_2_84';AUSA='authorization_safe_urlopen';HT12='http://127.0.0.1:8767';C_13='127.0.0.1';BOK0='Command exited with code 0.\n\nCommand output:\n';HFL1='Command exited with code 1.\n\nCommand output:\n';LBGT='\nTool is running as a background task with task id: ';OSM='<SYSTEM_MESSAGE>\n[Message] timestamp=';_TMP=_MP=None
@pytest.fixture(autouse=True)
def _fx(tmp_path,monkeypatch):global _TMP,_MP;_TMP=tmp_path;_MP=monkeypatch;monkeypatch.setenv('UNITARES_TEST_OUTCOMES','on')
mprf=sl.extract_subagent_mint_proof;pobd=she._parse_onboard_json_lines_detailed;rags=she._recover_agy_identity_with_status;pcur=to._prune_stale_cursor_files;clck=to._cursor_state_lock_path;tenv=to._parse_token_from_env_text;sldg=sl._subagent_proof_ledger_path;dmrk=to._disabled_marker_path;utime=os.utime;approx=pytest.approx;rprt=she.record_agy_pretool_injection;jds=json.dumps;adir=to._analysis_dir;repl=os.replace;SYME='<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>';ragx=she.recover_agy_identity_from_transcript;hv=to.CURSOR_RETENTION_S;psnd=to._is_provable_pre_send_connect_error;nows=time.time;hy=BOK0+'4 passed in 0.10s\n';wnot=api.write_pending_notice;slck=sl._subagent_lock_path;lprt=she.load_agy_pretool_injections;dhk=gci._decide;optl=she._open_agy_pretool_lock_fd;itol=sb.canonical_inner_tool_name;ERC2='ERROR collecting tests/test_a.py\n1 error in 0.1s\n';j=os.stat;PYT2='pytest tests/test_a.py && pytest tests/test_b.py';POK0=BOK0;hJ=os.environ
SCD2='./scripts/dev/test-cache.sh --quick -- -m smoke';PYT3='pytest tests/test_user.py::test_login[first] -q';AGSM=AGPX+'search_shared_memory';INCU='_inspect_current_turn_agy_onboards_internal';VEBI='.venv/bin/pytest tests/test_real_uri.py -q';hP=os.close;hQ=os.getpid;PYT4='pytest tests/test_a.py tests/test_b.py -q';ROK=she._RECOVER_COMMITTED;hT=os.O_CREAT;CXSF=CXPX+'store_finding';PYT5='pytest tests/test_user.py -k login -q';UNOU='__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n';ronb=oh.run_onboard;vabd=to._extract_valid_agy_binding_response;PYO='pytest -o python_files=test_good.py';h0=os.O_RDWR;AGLT=AGPX+'list_tools';h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;atfp=she._compute_agy_turn_fp_from_lines;hnot=sl._has_matching_agy_pending_notice;pldg=to._prune_stale_resolution_ledgers;UNOR='UNITARES_ORCHESTRATED_OWNER_PID';C_9P='===== 9 passed in 0.44s =====\n'
cown=sl.colliding_slot_owner_for_hook;uses=sl.load_usable_session_for_hook;mmrk=she._agy_turn_mint_marker_path;HEFR='Hello from 0664 transcript.';C_14='=== 1 passed in 0.10s ===\n';C_1F='=== 1 failed in 0.10s ===\n';pob=she._parse_onboard_json_lines;UNCL='UNITARES_CLIENT_SESSION_ID';STSE='stable_session_id_rejected';ptip=she._agy_pretool_inject_path;C_25='2026-12-25T12:00:02+00:00';REAG='_read_agy_transcript_tail';iF=to.time;iG=os.open;psha=to._file_prefix_tail_sha256;EXCO='extract_command_metadata';DISC='disabled_scan_incomplete';sled=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;apiv=api.handle_pre_invocation;SLBO='_slot_bound_transcript';PYT6='pytest tests/test_a.py';DISI='_disabled_sidecar_lock';SILO='simulated lock timeout';SESE='session-session_1.json';RER2='resume_rejected_reason';PECO='pending_codex_id_calls';hses=sl.load_session_for_hook;ESFL='UNITARES_SECRETS_FILE'
CLTE='classify_test_command';UNO2='UNITARES_ORCHESTRATED';HTLO='http://localhost:8767';nstp=she.normalize_stop_hook;BdgEr=to._HelperBudgetTimeout;C_26='2026-12-20T00:00:10Z';COAG='collect_agy_commands';LAST='late-started-under-a';TRJS='transcript.jsonl.new';TRJ2='transcript.jsonl.rot';DITA='disabled_tail_sha256';UNCH='UNITARES_CHECKIN_LOG';SER4='session_resolve_miss';jr=to.RESOLUTION_WINDOW_S;csha=to._csid_sha;C_2P='2 passed in 0.10s\n';C_15='1 passed in 0.20s\n';C_16='1 failed in 0.10s\n';UNSE='UNITARES_SERVER_URL';CLSE='--client-session-id';C_17='1 passed in 0.05s\n';RECR='rejected_cross_role';HT13='http://127.0.0.1:9';DIFI='disabled_file_size';LE53='leg+53';LAS2='last_step';HSTP='post-stop';C_18='1 passed in 0.2s\n';OWDO='owner.dot';TAAG='target-ag';RDIA='dialectic_reviewer';CO1='comp_1';AGEA='agent-earlier-csid';ACTI='action';UNC2='UNITARES_CHECKINS';AGTH='agent:/thread-r46'
C_1E='1 error in 0.1s\n';AUIN='auto_injects_csid';AGCO='agy_cold_gap_scan';IDRE='IDENTITY_REQUIRED';TRJ3='transcript.jsonl';UNIT='unitares';ANAL='analysis';REST='red_step';TEOU='test_outcomes.py';AGOU='agent-outer-csid';PRMI='pre-mint-gap-cmd';PI99='pid:999999:other';TMC='t-mc-cur';E660='e6600001';CSCH='csid-ch2';APJS='application/json';RDSP='dispatch';TOO3='ToolName';OTAG='other-ag';AGUN='agent-unverified';CAPR='call-pre-bind-ms';TRPA='transcript_path';SUCO='surface_context';OPSE='op-secret-token';TP3='tp3';BRAI='brain';AGT2='agent:/thread-1';WOR3='/workspace/repo';TUTR='turn_transcript';SEIN='server_inferred';COUN='conv-untr-named';AMSH='ambiguous_shell';SEBO='seen_bound_uuid';perf=time.perf_counter;k9=to.CURSOR_DIRNAME;flkw=sb.flatten_kwargs;AL1='alpha.1';NAOU='narrow-out-tok';SETE='secret_test.py';COU2='conv-untr-bare';COWS='conv-ws-forged';KNTU='known_turn_ids';DIIN='dis-inflight-1'
RRES='response_item';TSF='store_finding';TUA='turn-a';ETRN='task_started';COTY='Content-Type';SNAG='_snapshot_agy_clear_guard';SLDE='slot_demo82';TS1='{"ts":1}';COS1='codex:s1:u1';UTC=timezone.utc;dtnow=datetime.now;PYEX=sys.executable;hsrv=http.server;fixture=pytest.fixture;HTRL="The tool's output was truncated due to being too long. You can find the full output in a file at file://";HTRS="The tool's output was truncated. You can find the full output in a file at file://";PFL1=HFL1;HBGT=LBGT;PADD='*** Begin Patch\n*** Add File: ';PEND='\n*** End Patch';HSM=OSM;OK1='1 passed in 0.1s\n';ADCL='advance_clear_generation_unlocked';FL1='1 failed in 0.1s\n';TEDT='edit_file';TWRT='write_to_file';raises=pytest.raises;oks=lambda*_a,**_k:'ok';rts=lambda*_a,**_k:RTRY;bds=lambda*_a,**_k:False;SEND='sender';utcn=lambda:dtnow(UTC).replace(microsecond=0)
def uidp(p):return f'{p * 4}-1111-4222-8333-{p * 6}' if len(p)==2 else f'{p * 8}-{p * 4}-4{p * 3}-8{p * 3}-{p * 12}'
def sevh(e,f,home=True,token=OPTO,pid=False,g=None):
 for k in(EOFL,ESEN,ESFL,ENTK,'UNITARES_OUTCOME_TOKEN_FILE',EUDS):f.delenv(k,raising=False)
 if home:f.setenv(HOME,str(e))
 if token is not None:f.setenv(EOTK,token)
 if pid:f.setenv(EPID,str(hQ()))
 if g is not None:f.setenv(EMOD,g)
iago=lambda a,b:(a-timedelta(0,b)).strftime(C_YM)
def tssq(*b):e=utcn();return(e,*(iago(e,a)for a in b))
magh=lambda e,f,slot=SLOT:iagy(e,f,slot)
def cagy(e,slot=SLOT,state=None,bound=False,read_bound=None,**a):
 if read_bound is not None:a[REBO]=read_bound
 if bound:a.update(target_agent_uuid=UUID,target_client_session_id=CSID)
 return to.collect_agy_commands(e,{}if state is None else state,slot=slot,**a)
def ccdx(e,slot=SLOT,state=None,bound=False,home=None,read_bound=None,**a):
 if home is not None:a['home']=home
 if read_bound is not None:a[REBO]=read_bound
 if bound:a.update(target_agent_uuid=UUID,target_client_session_id=CSID)
 f=e if isinstance(e,str)else jds(e);return to.collect_codex_commands(f,{}if state is None else state,slot=slot,**a)
hslp=lambda home,slot=SLOT:home/'.unitares'/_slot_filename(slot);rjs=lambda e:jld(rtxt(e))
def wjs(e,f):wtxt(e,jds(f))
def mint(e=None,reason=None,**a):
 d={FNEW:True}
 if e is not None:d[PID]=e
 if reason is not None:d[SPWN]=reason
 d.update(a);return d
def dcal(host,e,cwd,tool,inp,**extra):d={SID:e,CWD:str(cwd),TNAM:tool,TIN:inp,**extra};return dhk(host,d,jst(d))
srec=lambda slot,a=UUID,b=CSID,**extra:{UID:a,CSD:b,KSL:slot,VER:2,**extra};AP=POK0+OK1
def cenv(e,f,**a):sevh(e,f,**a);f.chdir(e)
madr=lambda home:mkd(adir(home))
def mslt(tag=None,_c=itertools.count()):return f'{SLOT}-z{next(_c)}' if tag is None else f'{SLOT}-{tag}'
agsy_m=lambda e,f:{STP:e,TYP:SSYS,CNT:f};CI=OUTR;onbc=lambda workspace,slot,a='ag',b=CDX,c=CDX,e=HT13,post_json=None,**d:ronb(server_url=e,agent_name=a,model_type=b,workspace=workspace,slot=slot,host_harness=c,post_json=post_json,**d);txbk=lambda e:{TYP:TEXT,TEXT:jst(e)if isinstance(e,(dict,list))else e};SVER=to.SCHEMA_VERSION;IDLE='skip_nothing_new';STAL='skip_stale_binding';HELD='withheld';BUDG='budget_exhausted';evct=sb.evict_if_stale;hanc=sb.current_host_process_anchor;culk=to._collect_and_classify_unlocked;acsd=she._agy_governance_call_sent_csid;ccsd=to._codex_governance_call_sent_csid;cobm=to._codex_driver_onboard_call_meta;cxro=to._is_codex_readonly_identity_lookup;pbnd=to._parse_valid_binding_json_lines;ases=sl.load_authoritative_session_for_hook;duni=lambda e:e/'.unitares';exhk=lambda e,*a,env=None,cwd=None,inp=None,check=False:subprocess.run([str(ROOT/HOOK/e),*a],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check);rhk=lambda h,a,cwd,env,host=CDX,b=True:exhk(h,HOST,host,env=env,cwd=cwd,inp=jst(a)if isinstance(a,dict)else a,check=b)
def ridh(a,c,e,h=CDX,b=True):rhk(HPRE,a,c,e,h,b);return rhk(HPID,a,c,e,h,b)
hkev=lambda s,i,t,a,b,**x:{SID:s,TUID:i,TNAM:t,TIN:a,TOUT:b,**x};agcd=lambda e,slot=SLOT,**a:she.resolve_agy_turn_candidates(e,slot=slot,**a);pajs=lambda text,**a:pob(text,**a);itrn=lambda e,**a:she._inspect_current_turn_agy_onboards_internal(e,**a)
def rtpt(slot,call_id,tool=TSY,csid=CSID,**c):
 if TUFP not in c and LAS2 not in c and call_id:
  e=hJ.get(EAGD,'');a=Path(e)/BRAI/slot/SYGE/'logs'/TRJ3 if e else None
  if a is not None and a.is_file():
   b=a.read_bytes().splitlines();j=atfp(b,truncated_at_start=False,transcript_path=str(a))
   if j:c[TUFP]=j
   for g in reversed(b):
    try:
     f=jld(g)
    except Exception:continue
    if isinstance(f,dict)and f.get(TYP)==SPLN and isinstance(f.get(STP),int):
     l=f.get(TOCA)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in l)):c[LAS2]=f[STP];break
 return rprt(slot,call_id=call_id,tool=tool,csid=csid,**c)
ccmd=lambda call_id,command,thread_id=SLOT,timestamp=None,turn_id=None,status=COMP,code=0,output=OK1:cexc(call_id,command,turn_id,status,code,output,thread_id,timestamp);dagy=lambda e,f=None:gci._decide_agy(e,jds(e)if f is None else f);agbd=lambda e,f=None:gci._agy_effective_binding(e,jds(e)if f is None else f);rag=lambda e,workspace,slot:rags(e,workspace=workspace,slot=slot);rcin=lambda a:{COMM:a};agui=lambda e,f:{STP:e,TYP:SUSR,USIN:f};agus=lambda e,f:{STP:e,TYP:SUSR,CNT:f}
def agtc(a,e,b=None):
 if b is None:return{NAME:a,'args':e}
 return{'id':b,NAME:a,'args':e}
agpl=lambda e,*a:{STP:e,TYP:SPLN,TOCA:list(a)};ag1c=lambda e,a,f,b=None:agpl(e,agtc(a,f,b));agrc=lambda e,a,b=None:agpl(e,agtc(TRUN,rcin(a),b))
def agen(e,f,g=None,status=DONE,kind=SGEN):
 j=jds(f)if isinstance(f,(dict,list))else f;l={STP:e,TYP:kind,STAT:status,CNT:j}
 if g is not None:l[COAT]=g
 return l
def agot(ts,summary=OK1,end_ts=None,code=0):done=ts if end_ts is None else end_ts;return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'
agcg=lambda e,ts,a=OK1,f=None,end_ts=None,code=0,status=DONE,kind=SGEN:agen(e,agot(ts,a,end_ts,code),f,status,kind)
def agev(a,e,b=None,tc=None):
 f={CID:a,ARTI:str(e)}
 if b is not None:f[WORK]=[str(p)for p in b]if isinstance(b,list)else b
 if tc is not None:f[TOOL]=tc
 return f
cxev=lambda e,a:{SID:e,TRPA:str(a)};cxej=lambda e,a:jds(cxev(e,a));agej=lambda a,e,b=None,tc=None:jds(agev(a,e,b,tc));idrs=lambda agent_uuid=UUID,csid=CSID,a=False:{OK:True,AUID:agent_uuid,CSD:csid,NEW:a};rfrs=lambda reason,a='mcp':{REF:True,SUCO:a,REAS:reason};rjrs=lambda reason='no_such_agent':rfrs(reason,{RER2:STSE})
def cmta(e,cwd=None):
 a={'id':e}
 if cwd is not None:a[CWD]=str(cwd)
 return{TYP:'session_meta',PAY:a}
def cevt(e,ts=None):
 f={TYP:REVT,PAY:e}
 if ts is not None:f[TIME]=ts
 return f
def ctrn(turn_id=None,ts=None):
 p={TYP:ETRN}
 if turn_id is not None:p[KTRN]=turn_id
 return cevt(p,ts)
cri=lambda ts,e:{TYP:RRES,TIME:ts,PAY:e};idon=lambda thread_id,turn_id,e,kind=EDON:{TYP:kind,KTH:thread_id,KTRN:turn_id,KIT:e}
def mitm(tool,e,f,status=COMP,a=UNGO,b='McpToolCall'):g={CNT:[{TYP:TEXT,TEXT:jds(f)}]}if isinstance(f,dict)and CNT not in f and(SCT not in f)else f;return{TYP:b,SERV:a,TOO2:tool,ARG:e,STAT:status,RES:g}
cmcf=lambda thread_id,turn_id,tool,e,f,ts=None,kind=EDON,status=COMP,a=UNGO,b='McpToolCall':cevt(idon(thread_id,turn_id,mitm(tool,e,f,status,a,b),kind),ts);clfr=lambda command,home,output=OK1,exit_code='0',slot=COS1,**a:to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**a)
def rout(e,slot,host,home,posts=None,agent_uuid=UUID,client_session_id=CSID,server_url=HT12,**a):
 if posts is not None and SEND not in a:a[SEND]=lambda _u,_t,b:(posts.append(b),True)[1]
 f=e if isinstance(e,str)else jds(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**a)
def wjl(e,*b):
 mkd(e.parent)
 with e.open('a',encoding=UT8)as a:
  for f in b:a.write(jds(f)+STR)
 chmod(e,384)
cxph=lambda home,a='rollout.jsonl':home/COD2/SES2/'2026'/'12'/'25'/a
@fixture
def codex_transcript(tmp_path):f=cxph(tmp_path);wjl(f,cmta(SLOT),ctrn());return f
def cexc(call_id,command,turn_id=None,status=COMP,code=0,output='',thread_id=SLOT,timestamp=None):
 a={TYP:EDON,KTH:thread_id,KIT:{'id':call_id,TYP:ICMD,STAT:status,CMD:command,CWD:WS,CODE:code,AOUT:output}}
 if turn_id is not None:a[KTRN]=turn_id
 e={TYP:REVT,PAY:a}
 if timestamp is not None:e[TIME]=timestamp
 return e
def iagy(e,f,slot=SLOT):b=e/AGAP;c=b/BRAI/slot;a=c/SYGE/'logs'/TRJ3;mkd(a.parent);f.setenv(EAGD,str(b));return(c,a)
def wslh(home,slot=SLOT,bound_at=None,uuid=UUID,csid=CSID,extra=None):
 from _session_lookup import _slot_filename;a=duni(home)/_slot_filename(slot);mkd(a.parent);b=srec(slot,uuid,csid)
 if bound_at is not None:b[BAT]=bound_at
 if extra:b.update(extra)
 wtxt(a,jds(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=True);return a
def bagh(e,f,slot=SLOT,bound_at=None,extra=None,uuid=UUID,csid=CSID,**a):wslh(e,slot,bound_at,uuid,csid,extra,**a);return magh(e,f,slot)
def bcph(e,slot=SLOT,a='rollout.jsonl',bound_at=None,extra=None,**b):wslh(e,slot,bound_at,extra=extra,**b);return cxph(e,a)
agcs=lambda e,a,b,ts,c=OK1,**d:(agrc(e,a,b),agcg(e+1,ts,c,**d))
def pyt(stem):return f'pytest tests/test_{stem}.py -q'
def mkd(e):e.mkdir(parents=True,exist_ok=True);return e
agts=lambda e,a,f,b,g,j=None,**c:(ag1c(e,a,f,b),agen(e+1,g,j,**c));chdr=lambda e,turn_id=None,cwd=WS,ts=None:(cmta(e,cwd),ctrn(turn_id,ts));jst=jds
def wpjs(e,f):wjs(e,f);chmod(e,384)
ptgt=lambda posts:[p[DET][TGTS]for p in posts];ctgt=lambda e:[x[CMD][TGTS]for x in e]
def epst(e,slot,host,home,f=SENT,**a):
 g=[]
 assert rout(e,slot,host,home,posts=g,**a)==f
 return g
agdv=lambda a,e:agev(a,e,[WS]);agdj=lambda a,e:agej(a,e,[WS]);scli=lambda*a,env=None,check=False:subprocess.run([PYEX,str(ROOT/SCRI/SECA),*a],env=env,text=True,capture_output=True,timeout=10,check=check);agpv=lambda b,e,a,f,call_id=None:agev(b,e,tc=agtc(a,f,call_id));ccxp=lambda a,slot,home,state=None,**b:ccdx(str(a),slot,state,home=home,**b);pcxh=lambda a,slot,home,e=SENT,**b:epst(cxev(slot,a),slot,CDX,home,e,**b);pagh=lambda e,slot,home,f=SENT,**a:epst(agdv(slot,e),slot,AGY,home,f,**a);cagw=lambda e,slot=SLOT,state=None,**a:cagy(agdv(slot,e),slot,state,**a);ecxh=lambda a,slot,home,**b:rout(cxev(slot,a),slot,CDX,home,**b);eagh=lambda e,slot,home,**a:rout(agdv(slot,e),slot,AGY,home,**a);ragw=lambda a,e,b,slot=None:rag(agev(a,e,[b]),b,a if slot is None else slot);mcal=lambda ts,b,tool,e,a=UNGO:cri(ts,{TYP:MCTO,CAID:b,SERV:a,TOO2:tool,ARG:e});mout=lambda ts,a,e:cri(ts,{TYP:'mcp_tool_call_output',CAID:a,OUTP:jst(e)if isinstance(e,(dict,list))else e});rtxt=lambda e:e.read_text(encoding=UT8)
def wtxt(e,text):e.write_text(text,encoding=UT8)
def shom(e,f):e.setenv(HOME,str(f))
curp=lambda home,slot,host:to.cursor_path(home,slot,host);RNON=she._RECOVER_NONE;RINC=she._RECOVER_INCONCLUSIVE;UID2='bbbbbbbb-2222-4333-8444-555555555555';CSD2='agent-bbbbbbbb-222'
def pts(e):
 f=to._parse_entry_timestamp(e)
 assert f is not None
 return f
ldgp=lambda e,f:to._resolution_ledger_path(e,f);ptf=lambda slot:ptip(slot);mkf=lambda slot:mmrk(slot)
def wptx(e,text):wtxt(e,text);chmod(e,384)
agwv=lambda a,e,b=WS:agev(a,e,[b])
def rjfl(uid,cid,e,a):return{PPRC:True,PRSN:SERE,REBI:f'{uid}:{cid}',REHO:e,REAT:a}
CJ={'tier':'strong',PRV:True};DU={OK:True,'tool':TCW,IDST:'unbound','state_summary':{STAT:'⚪ unbound'},'next_action':{'tool':TSS,'note':'No active agent owns this client_session_id.'}}
def hkev_e(home,**extra):d={PATH:hJ.get(PATH,USBI),HOME:str(home)};d.update(extra);return d
nid=lambda agent_uuid=UUID,csid=CSID:idrs(agent_uuid,csid,True)
def tpy(stem):return[f'tests/test_{stem}.py']
tpys=lambda*a:[tpy(s)for s in a];dagt=lambda b,e,a,f,call_id=None:dagy(agpv(b,e,a,f,call_id));ctcm=lambda call_id,turn_id,command,thread_id=SLOT,timestamp=None,**a:ccmd(call_id,command,thread_id,timestamp,turn_id=turn_id,**a);cpyt=lambda call_id,turn_id,a,thread_id=SLOT,timestamp=None,**b:ctcm(call_id,turn_id,pyt(a),thread_id,timestamp,**b);apyt=lambda e,a,b,ts,c=OK1,**d:agcs(e,pyt(a),b,ts,c,**d)
def smdh(e,f):e.setenv(EMOD,f)
cbri=lambda e:{TYP:RRES,PAY:e}
def fcal(call_id,a,e=None,ts=None):f=e if isinstance(e,str)else jst({}if e is None else e);p={TYP:'function_call',CAID:call_id,NAME:a,ARG:f};return cri(ts,p)if ts is not None else cbri(p)
def fout(call_id,output,ts=None):e=output if isinstance(output,str)else jst(output);p={TYP:'function_call_output',CAID:call_id,OUTP:e};return cri(ts,p)if ts is not None else cbri(p)
def clfh(command,home,cwd=None,output=OK1,exit_code='0',slot=COS1,now=None,**a):
 if cwd is not None:a[CWD]=cwd
 if now is not None:a['now']=now
 return clfr(command,home,output=output,exit_code=exit_code,slot=slot,**a)
trcd=lambda e,current=None,inherited=False,slot=SLOT,refusal_steps=(),**a:agcd(e,slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);agss=lambda e,f,a,g,j=None,**b:agts(e,AGSS,f,a,g,j,**b);agsy=lambda e,f,a,g,j=None,**b:agts(e,AGSY,f,a,g,j,**b);agbs=lambda e,f,a,g,j=None,**b:agts(e,AGBS,f,a,g,j,**b);agid=lambda e,f,a,g,j=None,**b:agts(e,AGID,f,a,g,j,**b)
def muid(prefix=None,_c=itertools.count(1)):return f'e9{next(_c):06x}{USFX}' if prefix is None else f'{prefix}{USFX}'
cmsg=lambda text,a=TEXT,ts=None:cevt({TYP:AGME,a:text},ts);csin=lambda e=CSID:{CSD:e};hsin=lambda e:{HSID:e};utin=lambda e,f=None:{TNAM:e,ARG:{}if f is None else f}
def bdrs(agent_uuid=UUID,csid=None):
 d={OK:True,BND:True,AUID:agent_uuid}
 if csid is not None:d[CSD]=csid
 return d
agtx=lambda e,f:{STP:e,TYP:SPLN,CNT:f};agbp=lambda*a:{TYP:SPLN,TOCA:list(a)}
def agbg(e,status=DONE):f=jst(e)if isinstance(e,(dict,list))else e;return{TYP:SGEN,STAT:status,CNT:f}
cmcp=lambda e,f,tool,g,j,ts=None,**a:cmcf(e,f,tool,g,j,ts=ts,**a);abnd=lambda e,tool,f='',a=UUID,b=CSID,g=False,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c)
def wcx(e,f,g,*a,cwd=WS,ts=None):wjl(e,*chdr(f,g,cwd,ts),*a)
def wag(e,f,g,*a):wjl(e,agui(f,g),*a)
def rjsr(slot,uid,cid,e,a=None):
 d=srec(slot,uid,cid,prior_process=True,prior_process_reason=SERE,rejected_binding=f'{uid}:{cid}',rejected_host_proc=e)
 if a is not None:d[REAT]=a
 return d
rccw=lambda a,cwd:{COMM:a,'Cwd':cwd};asrs=lambda b=UUID,c=CSID,a=CJ:{OK:True,AUID:b,CSD:c,ASR:a};kwin=lambda e,a=False:{KWG:jst(e)if a else e}
def rcxh(e,slot,home,posts=None,sender=None,agent_uuid=UUID,client_session_id=CSID,**a):
 if sender is not None:a[SEND]=sender
 return rout(e,slot,CDX,home,posts,agent_uuid,client_session_id,**a)
def ragh(e,slot,home,posts=None,sender=None,agent_uuid=UUID,client_session_id=CSID,**a):
 if sender is not None:a[SEND]=sender
 return rout(e,slot,AGY,home,posts,agent_uuid,client_session_id,**a)
citm=lambda a,b,code=0,e=OK1,cwd=WS,status=COMP:{'id':a,TYP:ICMD,STAT:status,CMD:b,CWD:cwd,CODE:code,AOUT:e};ctev=lambda e,f,g,j,l,kind=EDON:{TYP:kind,KTH:e,KTRN:f,'started_at_ms':g,COA2:j,KIT:l};mrsp=lambda e:{CNT:[txbk(e)]};scrs=lambda a,e:{SCT:a,CNT:[txbk(e)]};tev=lambda e,tool,inp:{SID:e,TNAM:tool,TIN:inp}
def cbag(e,slot=SLOT,state=None,read_bound=None,**a):
 if read_bound is not None:a[REBO]=read_bound
 return cagw(e,slot,state,bound=True,**a)
def cbcx(a,slot,home,state=None,read_bound=None,**b):
 if read_bound is not None:b[REBO]=read_bound
 return ccxp(a,slot,home,state,bound=True,**b)
def satr(a,target,b,e):a.setattr(target,b,e)
def sevk(a,b,e):a.setenv(b,e)
def devh(a,b):a.delenv(b,raising=False)
def okag(e):
 assert dagy(e)[DEC]==ALLOW
def noag(e):
 f=dagy(e)
 assert f[DEC]==DENY
 return f
def okat(b,e,a,f,call_id=None):
 assert dagt(b,e,a,f,call_id)[DEC]==ALLOW
def noat(b,e,a,f,call_id=None):
 g=dagt(b,e,a,f,call_id)
 assert g[DEC]==DENY
 return g
def cdny(host,e,cwd,tool,inp,**extra):
 f=dcal(host,e,cwd,tool,inp,**extra)
 assert f is not None
 assert f[HOUT][PDEC]==DENY
 return f
def chkp(posts,*b):
 assert ptgt(posts)==tpys(*b)
def chkc(e,*a):
 assert ctgt(e)==tpys(*a)
def ckct(a,slot,home,*b,**c):e=pcxh(a,slot,home,**c);chkp(e,*b);return e
def ckat(e,slot,home,*a,**b):f=pagh(e,slot,home,**b);chkp(f,*a);return f
def ckc0(a,slot,home,**b):
 e=[]
 assert ecxh(a,slot,home,posts=e,**b)==IDLE
 assert e==[]
def cka0(e,slot,home,**a):
 f=[]
 assert eagh(e,slot,home,posts=f,**a)==IDLE
 assert f==[]
rccr=lambda home,slot:rjs(curp(home,slot,CDX));racr=lambda home,slot:rjs(curp(home,slot,AGY));rhsl=lambda home,slot=SLOT:rjs(hslp(home,slot));idny=lambda e:e is not None and e[HOUT][PDEC]==DENY;draw=lambda host,e:dhk(host,e,jst(e))
def chkr(e,a,slot,f):
 assert rag(e,a,slot)==f
def ckrw(a,e,b,f,slot=None):
 assert ragw(a,e,b,slot)==f
def chk(v,e,kind=...,reason=...,targets=...,passed=...,f=...):
 assert v[EMIT]==e
 if kind is not...:
  assert v[KIND]==kind
 if reason is not...:
  assert v[SRSN]==reason
 if targets is not...:
  assert v[TGTS]==targets
 if passed is not...:
  assert v[PAS2]==passed
 if f is not...:
  assert v[FAI2]==f
noas=lambda a,e,f,call_id=None:noat(a,e,AGSS,f,call_id)
def okas(a,e,f,call_id=None):okat(a,e,AGSS,f,call_id)
def ckcx(a,slot,home,state=None,**c):
 e,b=cbcx(a,slot,home,state,**c)
 assert e==[]
 assert b[KTNT]is True
 return b
def ckax(e,slot=SLOT,state=None,**b):
 f,a=cbag(e,slot,state,**b)
 assert f==[]
 assert a[KTNT]is True
 return a
whsl=lambda home,slot=SLOT,bound_at=None,**a:wslh(home,slot,bound_at,extra=hsin(slot),**a)
def scok(*a,env=None):
 p=scli(*a,env=env)
 assert p.returncode==0
 return p
def pevh(e,f):sevh(e,f,pid=True)
def cpev(e,f):cenv(e,f,pid=True)
nid2=lambda:nid(UID2,CSD2);css=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TSS,g,j,ts,**a);csy=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TSY,g,j,ts,**a);cide=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TID,g,j,ts,**a);cbs=lambda e,f,g,j,ts=None,**a:cmcp(e,f,TBS,g,j,ts,**a);agps=lambda a,e,f,call_id=None:agpv(a,e,AGSS,f,call_id);agpy=lambda a,e,f,call_id=None:agpv(a,e,AGSY,f,call_id);agpb=lambda a,e,f,call_id=None:agpv(a,e,AGBS,f,call_id);magy=lambda*a,**k:magh(_TMP,_MP,*a,**k);bagy=lambda*a,**k:bagh(_TMP,_MP,*a,**k);ienv=lambda*a,**k:sevh(_TMP,_MP,*a,**k);ipev=lambda*a,**k:pevh(_TMP,_MP,*a,**k);ptch=lambda*a,**k:satr(_MP,*a,**k);smod=lambda*a,**k:smdh(_MP,*a,**k);penv=lambda*a,**k:sevk(_MP,*a,**k);bslt=lambda*a,**k:wslh(_TMP,*a,**k);bcdx=lambda*a,**k:bcph(_TMP,*a,**k);cxp=lambda*a,**k:cxph(_TMP,*a,**k)
rslt=lambda*a,**k:rhsl(_TMP,*a,**k);slp=lambda*a,**k:hslp(_TMP,*a,**k);clf=lambda a,*r,**k:clfh(a,_TMP,*r,**k);pcdx=lambda a,b,*r,**k:pcxh(a,b,_TMP,*r,**k);rcdx=lambda a,b,*r,**k:rcxh(a,b,_TMP,*r,**k);ragy=lambda a,b,*r,**k:ragh(a,b,_TMP,*r,**k);sdt=lambda s:timedelta(0,s);otcs=lambda r:[d[OTYP]for d in r];sdjs=lambda x:jst({SID:x});cdjs=lambda x:jst({CID:x});rvsd=sfs.raw_vendor_session_id_from_payload;jnl=STR.join;hsid=sfs.host_session_id_from_payload;epnw=time_v.time;pslt=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;threading_v=threading;she_v=she;SWRP='The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n';PFUL=' priority=MESSAGE_PRIORITY_HIGH content=Task id "';PHIG=' priority=HIGH content=Task id "';TFIN='" finished with result:\n';DNAT='\nCompleted At: ';CRAT='Created At: '
def test_classifier_distinguishes_regressions_from_red_steps_cache_hits_and_nested_output(tmp_path):
 f=clf("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0);chk(f,NONE,'not_a_test_run','pytest_only_inside_heredoc');h=clf('pytest -xvs -rA -n4 tests/test_bits.py',None,'3 passed in 0.10s\n');chk(h,PASS,targets=tpy('bits'));c='[test-cache] HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===== 140 passed in 9.80s =====\n'
 assert len(c)>20000
 j=clf(SCD2,None,c);chk(j,NONE,reason='test_cache_hit');g=clf(SCD2,None,'[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n');chk(g,PASS,passed=140);m=clf('pytest -s tests/test_meta.py',None,'FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n');chk(m,NONE,AMOU);n=clf(PYT5,None,'1 failed in 0.20s\n','1',COS1,1000.0);chk(n,FAIL);b=clf('pytest tests/test_user.py -k logout -q',output=C_15,now=1010.0);chk(b,PASS)
 assert b[RAFS]is None
 d=clf(PYT5,output=C_15,now=1025.0);chk(d,PASS)
 assert d[RAFS]==approx(25.0)
 i=clf(PYT3,None,C_16,'1','sI',2000.0);chk(i,FAIL,targets=['tests/test_user.py::test_login']);e=clf('pytest tests/test_user.py::test_login[second] -q',None,C_1P,'0','sI',2010.0);chk(e,PASS)
 assert e[RAFS]is None
 k=clf(PYT3,None,C_1P,'0','sI',2022.0)
 assert k[RAFS]==approx(22.0)
 l=clf(PYT2,None,C_16,'1','sC',3000.0);chk(l,NONE,AMCO)
def test_base64_token_file_no_fallback_and_redirect_unknown_flag_target_safety(tmp_path,monkeypatch):
 devh(monkeypatch,EOTK);e=tmp_path/'xdg';g=e/UNIT/SEEN;g.parent.mkdir(parents=True);wptx(g,'UNITARES_OPERATOR_TOKEN=wrong-fallback\n');penv(EXDG,str(e));d=tmp_path/'op.tok';wptx(d,'dGVzdA==\n');penv(EOFL,str(d))
 assert gtok(tmp_path)=='dGVzdA=='
 penv(EOFL,str(tmp_path/'missing.tok'))
 assert gtok(tmp_path)==''
 for f in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py','pytest --client-secret</dev/null secret_test.py tests/test_auth.py','pytest --client-secret< /dev/null secret_test.py tests/test_auth.py',[PYTE,'--client-secret','2>/dev/null',SETE,'tests/test_auth.py']):
  c=clf(f,None,C_17,'0','sac')
  assert c[TGTS]==[]
  assert SETE not in jst(c)
def test_codex_rebind_mid_turn_and_cross_turn_isolation(codex_transcript,tmp_path,monkeypatch):
 penv(EOTK,OPSE);bslt();wjl(codex_transcript,ccmd('c1',pyt('a'),output=OK2));a=[];e=cxej(SLOT,codex_transcript)
 assert rcdx(e,SLOT,a)==SENT
 assert len(a)==1
 wjl(codex_transcript,ctrn(),ccmd('kcN',pyt('mid'),SLOT,None,None,FAI2,1,FL1));c='11111111-2222-4333-8444-555555555555';d='agent-11111111-222';bslt(SLOT,None,c,d)
 assert rcdx(e,SLOT,a,None,c,d)==IDLE
 assert len(a)==1
 wjl(codex_transcript,ctrn(),ccmd('c_b',pyt('b'),output='5 passed in 0.1s\n'))
 assert rcdx(e,SLOT,a,None,c,d)==SENT
 assert len(a)==2
 assert a[1][AUID]==c
 assert a[1][DET][TGTS]==tpy('b')
def test_agy_stop_hook_block_and_deadline_non_lossy_cursor(tmp_path,monkeypatch):
 penv(EOTK,OPTO);g,h=magy();wjl(h,agus(1,STAR),agrc(2,'"pytest tests/test_pre_block.py -q"'),{STP:3,TYP:SGEN,STAT:DONE,CODE:1,CNT:PFL1+C_16},agsy_m(4,'<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'),agrc(5,'"pytest tests/test_post_block.py -q"'),{STP:6,TYP:SGEN,STAT:DONE,CODE:0,CNT:hy},agtx(7,'done'));a=agev(SLOT,g);d,f=cagy(a,deadline=mono()-1.0)
 assert d==[]
 c,_=cagy(a,SLOT,f,deadline=mono()+5.0)
 assert len(c)==1
 assert c[0][CMD][TGTS]==tpy('post_block')
def test_agy_high_step_truncated_tail_real_timestamps_spilled_output_and_wakeup_bg_rollback(tmp_path):
 penv(EOTK,OPTO);j,g=magy();k=j/SYGE/STEP/'502';mkd(k);d=k/OUTX;wptx(d,'[test-cache] MISS — running pytest\n'+'line\n'*100+C_9P);wjl(g,agus(500,'run tests'),agrc(501,'./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'),agen(502,f'{CRAT}2026-12-25T03:32:10-07:00{DNAT}2026-12-25T03:32:18-07:00\n{HTRL}{d}.\n\nHere is a preview with the middle of the output truncated:\n{HOK0}truncated preview\n'),agrc(503,pyt('bg')),agen(504,f'{CRAT}2026-12-25T03:36:26-07:00{HBGT}{SLOT}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=RUNN),agtx(505,'waiting for background task'));a=agev(SLOT,j);e,h=cagy(a,read_bound=4096)
 assert len(e)==1
 assert e[0][CMD][TGTS]==tpy('spilled')
 assert e[0]['cache_miss']is True
 assert '9 passed in 0.44s' in e[0][OUTP]
 assert f'{SLOT}/task-504' in h['pending_tasks']
 bslt();i,_,_=aclf(a,SLOT,host=AGY,home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
 assert len(i)==1
 assert i[0][1][EMIT]==PASS
 wjl(g,{STP:506,TYP:SSYS,CNT:f'{SWRP}{HSM}2026-12-25T10:37:14Z sender={SLOT}/task-504{PFUL}{SLOT}/task-504{TFIN}Duration: 4s\n{HOK0}7 passed in 0.30s\n</SYSTEM_MESSAGE>'},agtx(507,'Background tests passed.'));b=to.collect_agy_commands
 def collect_then_expire(*a,**c):c['deadline']=None;return b(*a,**c)
 ptch(to,COAG,collect_then_expire);n,_,f=aclf(a,SLOT,host=AGY,home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=mono()-1.0)
 assert f is True
 assert n==[]
 ptch(to,COAG,b);c,_,m=aclf(a,SLOT,host=AGY,home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=mono()+5.0)
 assert m is False
 assert len(c)==1
 assert c[0][1][EMIT]==PASS
 assert c[0][1][PAS2]==7
 assert c[0][1][TGTS]==tpy('bg')
 wjl(g,agus(508,'next'));l,_=cagy(a)
 assert l==[]
def test_helper_budget_timeout_inherits_from_base_exception():
 assert issubclass(BdgEr,BaseException)
 assert not issubclass(BdgEr,Exception)
def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path):
 b=[]
 class Handler(hsrv.BaseHTTPRequestHandler):
  def do_POST(a):
   c=int(a.headers.get(COLE,'0'));e=a.rfile.read(c).decode(UT8)
   if a.path=='/v1/harness/outcome':b.append((a.headers.get('X-Unitares-Operator',''),jld(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   a.send_response(200);a.send_header(COTY,APJS);a.send_header(COLE,str(len(d)));a.end_headers();a.wfile.write(d)
  def log_message(a,*b):return
 c=hsrv.HTTPServer((C_13,0),Handler);l=c.server_address[1];i=threading_v.Thread(target=c.serve_forever,daemon=True);i.start()
 try:
  k=slp();mkd(k.parent);wpjs(k,{UID:UUID,CSD:CSID,VER:2,KSL:SLOT});f=cxp(QJS);wjl(f,cmta(SLOT),ctrn(),ccmd('kdp',pyt('e2e'),output='6 passed in 0.22s\n'));j=jst({'hook_event_name':'Stop',SID:SLOT,'last_assistant_message':'All tests green.',TRPA:str(f)});d={PATH:hJ.get(PATH,USBI),HOME:str(tmp_path),'PWD':str(tmp_path),UNSE:f'http://127.0.0.1:{l}',EOTK:'e2e-op-token',EMOD:'on',UNCH:str(tmp_path/CHLO)};e=rhk(HSTP,j,tmp_path,d,CDX,False)
  assert e.returncode==0
  assert e.stdout.strip()=='{}'
  assert len(b)==1
  h,a=b[0]
  assert h=='e2e-op-token'
  assert a[AUID]==UUID
  assert a[SID]==CSID
  assert a[OTYP]==PASS
  assert a['verification_source']=='external_signal'
  assert a[DET][PAS2]==6
  assert a[DET]['runner']==PYTE
  assert a[DET][TGTS]==tpy('e2e')
 finally:c.shutdown();c.server_close()
def test_classifier_coverage_flags_untrusted_wrappers_and_non_test_commands():
 for g in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py','pytest --cov --client-secret secret_test.py tests/test_ok.py','pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
  v=clf(g,None,C_17,'0','sV')
  assert v[TGTS]==[]
 f=clf('pytest --cov -q tests/test_cov_ok.py',None,'2 passed in 0.05s\n','0','sT');chk(f,PASS,targets=tpy('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp pytest tests/test_a.py','export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py','/tmp/pytest tests/test_a.py','/tmp/bin/pytest tests/test_a.py','./pytest tests/test_a.py','./scratch/test-cache.sh --quick','bash /tmp/test-cache.sh --quick'):
  a=clf(k,None,'[test-cache] MISS\n3 passed in 0.05s\n','0','sK')
  assert a[EMIT]==NONE
  assert a[KIND]==AMCO
 e=clf('./.venv/bin/pytest tests/test_trusted.py -q',None,'3 passed in 0.05s\n','0','sK');chk(e,PASS,targets=tpy('trusted'));d=clf(PYT4,WORE,'1 failed, 1 passed in 0.10s\n','1','sH',5000.0);chk(d,FAIL)
 for j,i in((pyt('b'),WORE),(PYT4,'/workspace/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',WORE),('pytest --lf tests/test_a.py tests/test_b.py -q',WORE),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',WORE),('pytest -qx tests/test_a.py tests/test_b.py',WORE)):
  c=clf(j,i,C_2P,'0','sH',5015.0)
  assert c[EMIT]==PASS
  assert c[RAFS]is None
 b=clf('pytest tests/test_b.py tests/test_a.py -q',WORE,C_2P,'0','sH',5030.0);chk(b,PASS)
 assert b[RAFS]==approx(30.0)
def test_agy_spilled_output_ownership_and_rebind_suppression(tmp_path,monkeypatch):
 penv(EOTK,OPTO);i,f=magy();h=i/SYGE/STEP/'12';mkd(h);b=h/OUTX;wptx(b,POK0+'test line\n'*40+C_9P);wjl(f,agus(8,'pi'),agrc(9,pyt('zaQ')),agen(10,'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+PFL1+C_16),*agts(11,CAMC,{SER3:UNGO,TOO3:TUT,'Arguments':utin(TSS,mint())},None,nid()),agrc(13,pyt('zaO')),agen(14,f'{CRAT}2026-12-25T10:00:05Z{DNAT}2026-12-25T10:00:09Z\n{HTRL}{b}.\n\nHere is a preview with the middle of the output truncated:\n{HOK0}preview head\n<truncated>\n===== 9 passed in 0.44s =====\n'),agpl(15,agtc(AGID,{}),agtc(AGSS,mint()),agtc(CAMC,{SER3:'other-server',TOO3:TSS})),agen(16,{OK:True,AUID:UUID,CSD:CSID}),agen(17,{OK:True,REF:True,STAT:'duplicate_mint_refused'}),agen(18,'{"ok": true}'));c=agwv(SLOT,i,'/workspace/proj');bslt();a=[];j=ragy(c,SLOT,a)
 assert j==SENT
 assert len(a)==1
 assert a[0][OTYP]==PASS
 assert a[0][DET][PAS2]==9
 assert a[0][DET][TGTS]==tpy('zaO')
 wjl(f,agrc(19,pyt('zbv')));e='22222222-3333-4444-8555-666666666666';d='agent-22222222-333';bslt(SLOT,None,e,d)
 assert ragy(c,SLOT,a,None,e,d)==IDLE
 wjl(f,agen(20,hy))
 assert ragy(c,SLOT,a,None,e,d)==IDLE
 assert len(a)==1
def test_workspace_and_home_cache_cutoff_precedence(tmp_path,monkeypatch):
 i=monkeypatch;sevk(i,EOTK,OPSE);b=dtnow(UTC);l=b.strftime(C_YM);o=iago(b,60);h=(b+sdt(10)).strftime(C_YM);B=(b+sdt(25)).strftime(C_YM);n=(b+sdt(40)).strftime(C_YM);k=tmp_path/'forged-ws';j=hslp(k);mkd(j.parent);wpjs(j,{UID:UUID,CSD:CSID,KSL:SLOT,ORIG:HABA});sevk(i,'PWD',str(k));g=slp();mkd(g.parent);wpjs(g,{UID:UUID,CSD:CSID,KSL:SLOT,VER:2,ORIG:AGEN,BAT:l,'updated_at':n});e=cxp(QJS);y=cpyt('kk','us','zbg',SLOT,h,code=1,status=FAI2,output=FL1);v=ccmd('kd',pyt('za0'),SLOT,h,None,FAI2,1,FL1);x=cpyt('kl',TU1,'zc3',SLOT,o,code=1,status=FAI2,output=FL1);q=cpyt('km',TU1,'retry',SLOT,h,code=1,status=FAI2,output=FL1);wcx(e,SLOT,'us',ctrn(TU1),y,v,x,q,cpyt('kn',TU1,'retry',SLOT,B));c=cxej(SLOT,e);a=[];calls=0
 def flaky_sender(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:a.append(d);return True
  return False
 z=rcdx(c,SLOT,None,flaky_sender)
 assert z==PART
 assert len(a)==1
 assert a[0][OTYP]==FAIL
 assert a[0][DET][TGTS]==tpy('retry')
 assert rcdx(c,SLOT,None,lambda _u,_t,_b:False)==PERR
 C=duni(tmp_path)/ANAL/CI;H=[jld(ab)for ab in rtxt(C).splitlines()];p=[r for r in H if r[KIND]==PERR]
 assert len(p)==1
 wjl(e,ctrn('uK'));A=rcdx(c,SLOT,a)
 assert A==SENT
 assert len(a)==2
 assert a[1][OTYP]==PASS
 assert a[1][DET][TGTS]==tpy('retry')
 assert a[1][DET][RAFS]==approx(15.0)
 f='33333333-4444-4555-8666-777777777777';d='agent-33333333-444'
 assert rcdx(c,SLOT,a,None,f,d)==STAL
 u=(b+sdt(50)).strftime(C_YM);wpjs(g,{UID:f,CSD:d,KSL:SLOT,VER:2,ORIG:AGEN,BAT:u})
 assert rcdx(c,SLOT,a,None,f,d)==IDLE
 m=cpyt('kr','uK','zcd');wjl(e,m,ccmd('kt',pyt('zbw')))
 assert rcdx(c,SLOT,a,None,f,d)==IDLE
 assert len(a)==2
def test_interpreter_path_validation_and_subset_pytest_targets():
 penv(EOTK,OPTO)
 for z in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest','python3 -mhttp.server -m pytest'):
  v=clf(z,slot='s8')
  assert v[EMIT]==NONE
 for u in('python3 -mpytest tests/test_real.py -q','python3 -Bum pytest tests/test_real.py -q'):
  l=clf(u,WS,OK2,'0','s8')
  assert l[EMIT]==PASS
  assert l[TGTS]==tpy('real')
 clf(pyt('full'),WS,FL1,'1','st',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
  m=clf(r,WS,OK1,'0','st',1010.0)
  assert m[EMIT]==PASS
  assert m[RAFS]is None
 x,y=magy(mslt(STE2));wjl(y,{TYP:SUSR,CNT:'test two dirs'},agbp(agtc(TRUN,rccw(pyt('same'),'/project/a'))),agbg('Completed At: 2026-12-25T10:00:00Z\n'+PFL1+FL1),agbp(agtc(TRUN,rccw(pyt('same'),'/project/b'))),agbg('Completed At: 2026-12-25T10:00:10Z\n'+POK0+OK1),agbp(agtc(TRUN,rccw(pyt('same'),'/project/a'))),agbg('Completed At: 2026-12-25T10:00:25Z\n'+POK0+OK1));e=[];j=agej(mslt(STE2),x,['/project']);bslt(mslt(STE2))
 assert ragy(j,mslt(STE2),e)==SENT
 assert otcs(e)==[FAIL,PASS,PASS]
 assert e[1][DET][RAFS]is None
 assert e[2][DET][RAFS]==approx(25.0)
 q=datetime(2026,12,25,11,0,0,tzinfo=UTC);g=lambda idx:(q+sdt(idx*5)).strftime(C_YM);c=SLA0;p=bcdx(c,QJS);wjl(p,cmta(c,WS),ctrn(),ccmd('ked',pyt('cap'),c,g(0),None,FAI2,1,FL1),ccmd('kee',pyt('cap'),c,g(1)));a=pcdx(p,c)
 assert a[1][DET][RAFS]==approx(5.0)
 i=cxp(RJS);bslt();n=[cmta(SLOT,WS),ctrn(),ccmd('kE',pyt('cap'),SLOT,g(0),None,FAI2,1,FL1)]
 for k in range(1,9):n.append(ccmd(f'cap-{k}-pass',pyt('cap'),SLOT,g(k)))
 wjl(i,*n);h=[];f=cxej(SLOT,i)
 assert rcdx(f,SLOT,h)=='sent_capped'
 assert len(h)==8
 assert all((d[DET][RAFS]is None for d in h))
 wjl(i,ccmd('kcO',pyt('tmo')),ccmd('kbH',pyt('perm')))
 assert rcdx(f,SLOT,None,lambda _u,_t,_b:TMO)==PERR
 o=[]
 assert rcdx(f,SLOT,None,lambda _u,_t,b:(o.append(b[DET][TGTS]),PFAL)[1])==PERR
 assert o==tpys('perm')
 assert rcdx(f,SLOT,None,lambda _u,_t,_b:'ok')==IDLE
def test_agy_multicall_planner_steps_and_recovered_delivery(tmp_path):
 import http.client;ienv();e=SLA0;v,B=magy(e);f=dtnow(UTC);y=iago(f,30);a=iago(f,20);g=iago(f,10);wjl(B,agus(1,'pU'),agrc(2,pyt('za6')),agen(3,f'Completed At: {y}\n{PFL1}1 failed in 0.1s\n'),*agss(4,mint(),None,f'Completed At: {a}\n'+jst(nid())),*agts(6,TRUN,rccw('python3 -mpytest tests/test_after_bind.py -q',WS),None,f'Completed At: {g}\n{HOK0}4 passed in 0.1s\n'));m=agwv(e,v,str(tmp_path));chkr(m,tmp_path,e,ROK);i=epst(m,e,AGY,tmp_path)
 assert len(i)==1
 assert i[0][OTYP]==PASS
 assert i[0][DET][TGTS]==tpy('after_bind')
 j=mslt('a1');u,o=magy(j);wjl(o,{TYP:SUSR,CNT:'multi'},agbp(agtc(TRUN,rcin('pytest tests/test_mc.py')),agtc(TRUN,rcin('cat last-run.log'))),agbg(POK0+'3 passed in 0.3s\n'));I,_=cagy(agev(j,u),j)
 assert I==[]
 for J in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 pytest tests/test_real.py','/tmp/uv run pytest tests/test_real.py',['/tmp/bash','-c',pyt('real')]):
  A=clf(J,slot='sN')
  assert A[EMIT]==NONE
  assert A[KIND]==AMCO
 r=clf("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",None,FL1,'1','sL');chk(r,NONE,REST);clf('./scripts/dev/test-cache.sh --full',WS,'[test-cache] MISS\n1 failed in 0.1s\n','1','s0',2000.0);p=clf(SCDE,WS,TECA,'0','s0',2010.0)
 assert p[RAFS]is None
 clf(PYTE,WS,FL1,'1','s2',2000.0);n=clf(PYO,WS,OK1,'0','s2',2010.0)
 assert n[RAFS]is None
 b=SLA2;h=slp(b);mkd(h.parent);wpjs(h,{UID:UUID,CSD:CSID,KSL:b,VER:2,BIIN:'inc-1',RESE:1,BAT:y});c=cxp(QJS);wcx(c,b,TUA,ccmd('kcP','python3 -mpytest tests/test_mpytest.py -q',b,a,output=OK2));l=[jld(x)for x in rtxt(c).splitlines()];l[-1][PAY][KTRN]=TUA;wptx(c,jnl((jst(x)for x in l))+STR);d=[];k=cxej(b,c)
 assert rcdx(k,b,d)==SENT
 assert len(d)==1
 assert d[0][DET][TGTS]==tpy('mpytest')
 q=f.strftime(C_YM);wpjs(h,{UID:UUID,CSD:CSID,KSL:b,VER:2,BIIN:'inc-2',RESE:2,BAT:q});wjl(c,cpyt('kX',TUA,'zbI',b,g))
 assert rcdx(k,b,d)==IDLE
 assert len(d)==1
 assert not psnd(http.client.RemoteDisconnected('closed'))
 assert not psnd(ConnectionResetError('reset'))
 assert psnd(ConnectionRefusedError(REF))
def test_onboard_helper_orchestrated_anchor_and_slot_proof_injection(tmp_path,monkeypatch):
 g=monkeypatch;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;sevh(tmp_path,g);v=[]
 for ac,ca,of in(({OK:True,UID:UUID,CSD:CSID,NEW:True,ORIG:HABA},'',False),({OK:True,UID:UUID,CSD:AGT2,NEW:False,ORIG:ORRE},AGT2,True)):
  v.clear();ro=ronb(server_url=HTLO,agent_name='codex-proj',model_type=CDX,workspace=tmp_path,slot='oh-slot',client_session_id=ca,orchestrated=of,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:v.append(dict(data)),post_json=lambda _u,_b,_t,_a=None:{RES:mrsp(ac)})
  assert ro[STAT]=='ok'
  assert len(v)==1
  assert BAT not in v[0]
 b=SLA0;u=hslp(tmp_path/'ws',b);e=slp(b);j=dtnow(UTC);I=iago(j,60);t5=iago(j,45);l=cxp(QJS);wcx(l,b,TPR,cpyt('kef',TPR,'proof',b,t5,output=OK2));f=cxej(b,l);c=epst(f,b,CDX,tmp_path,STAL)
 for bc in({UID:UUID,CSD:CSID,KSL:b,VER:2,PPRC:True},{UID:UUID,CSD:CSID,KSL:b,VER:1},{UID:UUID,CSD:'c-K',KSL:b,VER:2},{UID:UUID,CSD:CSID,VER:2}):
  a(u,bc,home_path=e);chmod(e,384)
  assert rcdx(f,b,c)==STAL
 d(u,home_path=e)
 assert rcdx(f,b,c)==STAL
 assert c==[]
 a(u,{UID:UUID,CSD:CSID,KSL:b,VER:2,BAT:I},home_path=e);chmod(e,384)
 assert rcdx(f,b,c)==SENT
 assert len(c)==1
 tf=iago(j,30);N=iago(j,10);wjl(l,cpyt('kfs',TPR,'res',b,tf,code=1,status=FAI2,output=FL1))
 assert rcdx(f,b,c)==SENT
 a(u,{UID:UUID,CSD:CSID,KSL:b,VER:2,BAT:I,BIIN:'new-inc-from-readonly-identity',RESE:9},home_path=e);chmod(e,384);wjl(l,cpyt('kft',TPR,'res',b,N))
 assert rcdx(f,b,c)==SENT
 assert len(c)==3
 assert c[2][DET][RAFS]==approx(20.0)
 wjl(l,cpyt('kak',TPR,'res',b,N,code=1,status=FAI2,output=FL1))
 assert rcdx(f,b,c)==SENT
 t4=j.strftime(C_YM);t6=(j+sdt(12)).strftime(C_YM);a(u,{UID:UUID,CSD:CSID,KSL:b,VER:2,BAT:t4},home_path=e);chmod(e,384)
 assert rcdx(f,b,c)==IDLE
 wjl(l,ctrn('ue'),cpyt('ku','ue','res',b,t6))
 assert rcdx(f,b,c)==SENT
 assert c[-1][DET][RAFS]is None
 y=mslt('a1');db,dt=magh(tmp_path,g,y);du='99999999-8888-4777-8666-555555555555';wjl(dt,agus(1,'pc'),*agss(2,mint(),None,f'Completed At: {I}\n'+jst(nid())),*agts(4,TRUN,rccw(pyt('zb8'),WS),None,f'Completed At: {tf}\n{HOK0}5 passed in 0.1s\n'),*agss(6,mint(),None,f'Completed At: {N}\n'+jst(nid(du,'c-2'))),agrc(8,pyt('za7')),agen(9,f'Completed At: {t4}\n{HOK0}3 passed in 0.1s\n'));dp=agwv(y,db,str(tmp_path));chkr(dp,tmp_path,y,ROK);Z=epst(dp,y,AGY,tmp_path)
 assert len(Z)==1
 assert Z[0][DET][TGTS]==tpy('zb8')
 for up in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/python3 -m pytest tests/test_a.py','cd /tmp/demo && .venv/bin/pytest tests/test_a.py','cd /tmp/demo && ./scripts/dev/test-cache.sh --quick','pushd sub && .venv/bin/pytest tests/test_a.py','/other/repo/scripts/dev/test-cache.sh --quick'):
  vu=clf(up,WS,TECA,'0','sA')
  assert vu[EMIT]==NONE
  assert vu[KIND]==AMCO
 for B in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/pytest tests/test_a.py -q','/workspace/.venv/bin/pytest tests/test_a.py -q','/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
  ae=clf(B,WS,TECA,'0','sA')
  assert ae[EMIT]==PASS
 f3=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));f1=f3+' tests/test_f32.py';clfh(f'pytest {f1} -q',tmp_path,WS,'1 failed, 32 passed in 0.2s\n','1','sr',3000.0);vo=clfh(f'pytest {f3} -q',tmp_path,WS,'32 passed in 0.2s\n',slot='sr',now=3015.0)
 assert vo[RAFS]is None
 oc="pytest tests/test_ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1 passed in 0.01s'";O=clf(oc,WS,C_12,'0','sD');chk(O,NONE,AMCO,targets=[])
 def _raise_http(code):
  def _inner(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
  return _inner
 for code,e0 in((429,RTRY),(503,RTRY),(401,PFAL),(403,PFAL),(404,PFAL),(422,PFAL),(500,E5XX),(502,E5XX)):
  satr(g,to,AUSA,_raise_http(code))
  assert to.post_harness_outcome_detailed(HTLO,'tok',{'a':1})==e0
 tt=tf;p=N;r=SLA2;t7=bcdx(r,RJS);cr=cpyt('kd7','t1',PHAN,r,tt,code=1,status=FAI2,output=FL1);wcx(t7,r,'t1',cr,cpyt('keg','t1',PHAN,r,p));cp=pcdx(t7,r)
 assert cp[1][DET][RAFS]==approx(20.0)
 h=SLA3;q=bcdx(h,SJS);fr=cpyt('kcy','t1',PHAN,h,tt,code=1,status=FAI2,output=FL1);wcx(q,h,'t1',fr,cpyt('kcQ','t1',PHAN,h,p));t8=cxej(h,q);A=[]
 assert rcdx(t8,h,None,lambda _u,_t,_b:TMO)==PERR
 assert rcdx(t8,h,A)==SENT
 assert len(A)==1
 assert A[0][OTYP]==PASS
 assert A[0][DET][RAFS]is None
 m=SLA4;bslt(m);bb,bt=magh(tmp_path,g,m);wjl(bt,agus(1,'pv'),agpl(2,agtc(TRUN,rcin(pyt('b1'))),agtc(TRUN,rcin(pyt('b2')))),agen(3,AP),agen(4,POK0+OK2));U=agdv(m,bb);Q=to.classify_test_command;rm=mono;P=rm()+30.0;classify_calls=0
 def classify_then_expire(**kwargs):
  nonlocal classify_calls;classify_calls+=1;res=Q(**kwargs)
  if classify_calls==1:g.setattr(iF,MONO,lambda:P+100.0)
  return res
 satr(g,to,CLTE,classify_then_expire);n,_,hb=aclf(U,m,host=AGY,home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=P);satr(g,to,CLTE,Q);satr(g,iF,MONO,rm)
 assert hb is True
 assert len(n)==1
 assert n[0][1][TGTS]==tpy('b1')
 o,_,h2=aclf(U,m,host=AGY,home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=mono()+30.0)
 assert h2 is False
 assert len(o)==1
 assert o[0][1][TGTS]==tpy('b2')
def test_uv_pytest_wrappers_and_runxfail_suppression(tmp_path):
 ienv();g=dtnow(UTC);y=iago(g,60);k=iago(g,40);m=iago(g,20);d=iago(g,5)
 for B in('uv run --with pytest python report.py','uv run --python /tmp/x/python pytest tests/test_a.py','uv run --unknown-flag pytest tests/test_a.py','uv run --env-file .env pytest tests/test_a.py','cd /tmp/demo && bash test-cache.sh --quick','bash test-cache.sh --quick','./.venv/bin/scratch/pytest tests/test_a.py','/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
  I=clf(B,WS,TECA,'0','s5')
  assert I[EMIT]==NONE
 q=clf('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',WS,OK3,'0','s5');chk(q,PASS,targets=tpy('uv_ok'));clf('pytest --runxfail tests/test_xf.py -q',WS,'1 failed, 1 passed in 0.1s\n','1','s3',1000.0);A=clf(pyt('xf'),WS,'1 passed, 1 xfailed in 0.1s\n','0','s3',1010.0)
 assert A[RAFS]is None
 clf('DB=postgres pytest tests/test_db.py -q',WS,FL1,'1','sR',1000.0);r=clf('DB=sqlite pytest tests/test_db.py -q',WS,OK1,'0','sR',1010.0)
 assert r[RAFS]is None
 clf('K=login; pytest tests/test_u.py -k $K',WS,FL1,'1','sS',1000.0);u=clf('K=logout; pytest tests/test_u.py -k $K',WS,OK1,'0','sS',1010.0)
 assert u[RAFS]is None
 a=clf('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',WS,slot='sE');chk(a,PASS,targets=['tests/test_priv.py::test_ok']);b=SLA0;h='77777777-6666-4555-8444-333333333333';n='agent-77777777-666';l=bcdx(b,QJS,y);wcx(l,b,TU1,cpyt('a-1',TU1,'a1',b,k));p=cxej(b,l);f=epst(p,b,CDX,tmp_path);chkp(f,'a1');o=cpyt(LAST,'uK','zaF',b,d);wjl(l,ctrn('uK',k),cevt({TYP:ESTR,KTH:b,KTRN:'uK',KIT:{'id':LAST,TYP:ICMD,CMD:pyt('zaF')}},k),css(b,'uK',mint(UUID,RCMP),jst(nid(h,n)),m),o,cpyt('kg','uK','zaL',b,d,output=OK2));bslt(b,m,h,n)
 assert rcdx(p,b,f,None,h,n)==SENT
 assert len(f)==2
 assert f[1][AUID]==h
 assert f[1][DET][TGTS]==tpy('zaL')
 c=SLA2;x,i=magy(c);bslt(c,m);wjl(i,agus(1,STAR),agrc(2,pyt('zW')),agen(3,AP,k),agrc(4,pyt('zbx')),agen(5,AP),agrc(6,pyt('zG')),{STP:7,TYP:SGEN,STAT:DONE,CRA2:d,COAT:d,CNT:POK0+'4 passed in 0.1s\n'});j=agdj(c,x);e=[]
 assert ragy(j,c,None,lambda _u,_t,_b:RTRY)==PERR
 wjl(i,agsy_m(8,SYME),agtx(9,'fixed'))
 assert ragy(j,c,e)==SENT
 chkp(e,'zG');v='66666666-5555-4444-8333-222222222222';wjl(i,agus(10,'pD'),*agss(11,mint(UUID,RCMP),None,{OK:True,AUID:v,CSD:'c-W',NEW:True,LIST:RECO},d),agrc(13,pyt('zaR')),agen(14,AP,d))
 assert ragy(j,c,e)==IDLE
 wjl(i,agus(15,'po'),agrc(16,pyt('zaS')),agen(17,AP,d))
 assert ragy(j,c,e)==IDLE
 assert len(e)==1
def test_cli_entrypoint_idempotent_cursor_advancement(tmp_path,monkeypatch):
 b=tmp_path;f=monkeypatch;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;sevh(b,f);j=dtnow(UTC);t0=iago(j,60);y=iago(j,40);W=iago(j,20);i=iago(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=SLA0;v=bcph(b,h,QJS);l=cpyt('kcz','uX','zcM',h);wcx(v,h,'uX',l,cpyt('kcR','uX','zcN',h));A=cxej(h,v);o=cmet;x=mono;I=x();extract_cnt=0
 def slow_extract(*args,**kwargs):
  nonlocal extract_cnt;extract_cnt+=1;res=o(*args,**kwargs)
  if extract_cnt==1:f.setattr(iF,MONO,lambda:I+iO+0.05)
  return res
 satr(f,to,EXCO,slow_extract);satr(f,sys,'argv',[TEOU,HOST,CDX,'--uuid',UUID,CLSE,CSID,FSL,h]);satr(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:A})());satr(f,to,'post_harness_outcome_detailed',oks)
 assert to._cli()==0
 satr(f,to,EXCO,o);satr(f,iF,MONO,x);r=curp(b,h,CDX)
 assert r.exists()
 assert rjs(r)[KOFF]>0
 vw=clfh(['env','bash','-c',PYT2],b,WS,FL1,'1','sB');chk(vw,NONE,AMCO);clfh('pytest -k login -k logout tests/test_sel.py -q',b,WS,FL1,'1','sJ',5000.0);Z=clfh('pytest -k logout -k login tests/test_sel.py -q',b,WS,OK1,'0','sJ',5015.0)
 assert Z[RAFS]is None
 e=mslt('a1');p=hslp(b/'ws',e);k=hslp(b,e);a(p,{UID:UUID,CSD:AGCU,KSL:e,VER:2},home_path=k);chmod(k,384);u=cxph(b,RJS);V=cpyt('kaH','t1','zbP',e);N=cpyt('kaI','t1','zbQ',e);wcx(u,e,'t1',cmcf(e,'t1',TBS,csin('c-T'),jst(idrs(UUID,'c-T'))),cevt({TYP:'mcp_tool_call_end',KTH:'foreign-thread-999','invocation':{SERV:UNGO,TOO2:TBS,ARG:csin(AGCU)},RES:{'Ok':jst(idrs(UUID,AGCU))}}),V,cmcf(e,'t1',TBS,csin(AGCU),jst(idrs(UUID,AGCU))),N,cpyt('kaX','t1','zbT',e));P=cxej(e,u);n=[]
 def clear_cache_after_first_post(a,b,d,timeout=2.0):n.append(d);c(p,home_path=k);return 'ok'
 assert rcxh(P,e,b,None,clear_cache_after_first_post,UUID,AGCU)==PART
 chkp(n,'zbQ');g=SLA2;B,L=magh(b,f,g);wslh(b,g,W);U='44444444-3333-4222-8111-000000000000';wjl(L,agus(1,'test'),agrc(2,pyt('zN')),agen(3,f'{CRAT}{y}\n{HOK0}Completed At: {i}\n1 passed in 0.1s\n'),agrc(4,pyt('zby')),agen(5,f'{CRAT}{y}{HBGT}{g}/task-5\n',status=RUNN),{STP:6,TYP:SSYS,CNT:f'{HSM}{i} sender={g}/task-5{PHIG}{g}/task-5{TFIN}{HOK0}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},agrc(7,pyt('z3')),agcg(8,i,OK3),*agss(9,mint(),None,f'Completed At: {i}\n'+jst(nid(U,'c-J'))),agrc(11,pyt('za8')),agen(12,f'Completed At: {i}\n{HOK0}2 passed in 0.1s\n'));q=agdj(g,B);m=[]
 assert ragh(q,g,b,None,lambda _u,_t,_b:RTRY)==PERR
 assert ragh(q,g,b,m)==SENT
 chkp(m,'z3')
def test_agy_untrusted_workspace_and_timestamp_ordering(tmp_path):
 ienv();h=utcn();R=h-sdt(60);a=h-sdt(40);x=h-sdt(20);o=h-sdt(5);A=R.strftime(C_YM);q=a.strftime(C_YM);d=x.strftime(C_YM);B=o.strftime(C_YM);T=int(a.timestamp()*1000);e=int(x.timestamp()*1000);f=int(o.timestamp()*1000);j=SLA0;bslt(j,A);m=tmp_path/'workspace'/'crafted-rollout.jsonl';wcx(m,j,'t1',ccmd('u-1',pyt('fake'),j,d))
 assert ecxh(m,j,tmp_path,sender=oks)=='skip_no_transcript'
 c=mslt('a1');I=bcdx(c,QJS,d);wjl(I,cmta(c,WOR3),ctrn('ug'),cevt(ctev(c,'ug',e,f,citm('kaG',[BIZS,'-lc','.venv/bin/pytest tests/test_tmp_trojan.py -q'],0,OK1,'file:///tmp/demo')),B),cevt(ctev(c,'ug',e,f,citm('kbn',[BIZS,'-lc',SCDE],0,TECA,'relative/subpath')),B),cevt(ctev(c,'ug',T,f,citm('kc',[BIZS,'-lc',pyt('zbD')],0,OK1,FIW2)),B),cevt(ctev(c,'ug',e,e,citm('kab',[BIZS,'-lc',VEBI],1,FL1,FIW2,FAI2)),d),cevt(ctev(c,'ug',e+5000,f,citm('kac',[BIZS,'-lc',VEBI],0,OK1,FIW2)),B));n=pcdx(I,c)
 assert[(p[OTYP],p[DET][TGTS])for p in n]==[(FAIL,tpy('real_uri')),(PASS,tpy('real_uri'))]
 assert n[1][DET][RAFS]==approx((f-e)/1000.0)
 b=SLA2;i=bcdx(b,RJS,A);y=muid('99999999');wcx(i,b,'ur',cri(q,{TYP:MCTO,CAID:'ka',SERV:UNGO,TOO2:TSS,ARG:mint()}));l=cxej(b,i);k=epst(l,b,CDX,tmp_path,IDLE);wjl(i,mout(d,'ka',nid(y,AGFO)),cbs(b,'ur',csin(),jst({BND:False,RERE:True,STAT:RERE,AUID:UUID,CSD:CSID}),d),cpyt('ki','ur','zcX',b,B))
 assert rcdx(l,b,k)==IDLE
 assert k==[]
 J=cxp(SJS);wcx(J,b,TRO,cpyt('kY',TRO,'zag',b,B));repl(J,i)
 assert rcdx(l,b,k)==IDLE
 assert k==[]
 g=SLA3;L,N=magy(g);bslt(g,d);wjl(N,agus(1,STAR),agrc(2,pyt('zD')),agcg(3,q,end_ts=B),*agss(4,mint(),None,f'{CRAT}{B}{DNAT}{B}\n'+jst(nid(y,AGF))),*agbs(6,csin(),None,f'{CRAT}{B}{DNAT}{B}\n'+jst({BND:False,RERE:True,AUID:UUID,CSD:CSID})),agrc(8,pyt('zO')),agcg(9,B));M=epst(agwv(g,L,FIWO),g,AGY,tmp_path,IDLE)
 assert M==[]
 u=clf('> tests/test_empty.py; pytest tests/test_empty.py -q',WS,C_12,'0','si');chk(u,NONE,REST);W=clf('pytest tests/test_ind.py -q # induced check',WS,C_12,'0','sj');chk(W,NONE,'induced')
 for P,Q,r in(('pytest --strict-markers tests/test_sm.py -q',pyt('sm'),'codex:r13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q','pytest -pno:pytest_asyncio tests/test_pl.py -q','codex:r13:pl'),('pytest --import-mode=importlib tests/test_im.py -q','pytest --import-mode=prepend tests/test_im.py -q','codex:r13:im')):
  clf(P,WS,FL1,'1',r,7000.0);v=clf(Q,WS,OK1,'0',r,7010.0)
  assert v[EMIT]==PASS
  assert v[RAFS]is None
def test_codex_and_agy_mid_turn_bind_cutoff_filtering(tmp_path):
 ienv();i=utcn();td=i-sdt(60);t7=i-sdt(45);t9=i-sdt(30);q=i-sdt(15);g=i-sdt(5);v=td.strftime(C_YM);t8=t7.strftime(C_YM);B=t9.strftime(C_YM);e=q.strftime(C_YM);l=g.strftime(C_YM);tm=int(t7.timestamp()*1000);f=int(t9.timestamp()*1000);m=int(q.timestamp()*1000);j=int(g.timestamp()*1000);A=muid('88888888');b=SLA0;y=bcdx(b,QJS,v);wcx(y,b,UAZ,cevt(ctev(b,UAZ,tm,tm,citm('kM',pyt('zbh'),0,OK1,FIWO)),t8),cevt({TYP:EDON,KTH:b,KTRN:UAZ,COA2:f,KIT:mitm(TSS,mint(),jst(nid(A,'agent-b')))},B),cevt({TYP:EDON,KTH:b,KTRN:UAZ,COA2:m,KIT:mitm(TBS,csin(),jst(idrs()))},e),cevt(ctev(b,UAZ,f+1000,j,citm('kN',pyt('zbC'),0,OK1,FIWO)),l),cevt(ctev(b,UAZ,m,j,citm('kf',pyt('zab'),0,OK1,FIWO)),l));up=ckct(y,b,tmp_path,'zbh','zab');d=mslt('a1');k=cxp(RJS);wcx(k,d,'uaN',cmsg('x'*2048),cevt({TYP:EDON,KTH:d,KTRN:'uaN',COA2:f,KIT:mitm(TSS,mint(),jst(nid(A,'agent-b')))},B));s5=ckcx(k,d,tmp_path,read_bound=1024);wjl(k,ctrn('uC'),cpyt('kF','uC','zbm',d,e));it,s6=ccdx(str(k),d,s5,True,tmp_path)
 assert it==[]
 assert s6[KTNT]is True
 p=SLA2;R,T=magy(p);I=R/SYGE/STEP/'2'/OUTX;mkd(I.parent);wtxt(I,jst({BND:False,RERE:True,AUID:UUID,CSD:CSID})+STR);chmod(I,384);wjl(T,agus(1,'pI'),*agbs(2,csin(),None,f'Completed At: {B}\n{HTRL}{I}\n'));x=mkd(tmp_path/'sp-ws');chkr(agwv(p,R,str(x)),x,p,RNON)
 assert aobr({STAT:DONE,CNT:f'Completed At: {B}\n{HTRL}{I}\n'},str(T))is None
 o=SLA3;bslt(o,v);ab,at=magy(o);wjl(at,{TYP:SUSR,CNT:'stepless multi onboard'},agbp(agtc(AGSS,mint()),agtc(TRUN,rccw('echo hi',WS))),agbg(f'{CRAT}{B}{DNAT}{B}\n'+jst(nid(A,AGF))),agbp(agtc(TRUN,rccw(pyt('zQ'),WS))),agbg(agot(e)));cka0(ab,o,tmp_path);h=SLA4;bslt(h,v);rb,c=magy(h);wjl(c,agus(1,'paa'),ag1c(2,TRUN,rccw(pyt('zbZ'),WS)),agcg(3,B,OK2));n=agdj(h,rb);J=epst(n,h,AGY,tmp_path)
 assert len(J)==1
 r=c.parent/TRJS;r.write_bytes(c.read_bytes());chmod(r,384);oi=c.stat().st_ino;repl(r,c)
 assert c.stat().st_ino!=oi
 assert ragy(n,h,J)==IDLE
 assert len(J)==1
 for bt,bc in(('.venv/bin/pytest tests/test_a.py','/private/var/folders/ab/cd/T/demo'),(SCDE,'/private/var/tmp/demo'),('cd /tmp/demo && python3 -m pytest tests/test_a.py',WS),('cd /private/var/folders/xy/z && pytest tests/test_a.py',WS),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",WS)):
  vb=clf(bt,bc,TECA,'0','sO')
  assert vb[EMIT]==NONE
 for ne in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',"PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
  N=clf(ne,WS,C_1E,'2','sU')
  assert N[EMIT]==NONE
  assert N[KIND]=='no_run'
 W=mkd(tmp_path/'sc-restore-ws');M='r14-restore-slot';u=hslp(W,M);mkd(u.parent);a='2026-12-20T00:00:00+00:00';wpjs(u,{UID:UUID,CSD:CSID,KSL:M,VER:2,PPRC:True,PRSN:SERE,BAT:a});r0=sprc([PYEX,'-I',str(ROOT/SCRI/SECA),SET,SESS,FWS,str(W),FSL,M,MERG,STAM,FJS,jst({UID:UUID,CSD:CSID,PPRC:False})],env=hkev_e(tmp_path),capture_output=True,text=True,check=True)
 assert r0.returncode==0
 rd=rjs(u)
 assert rd[BAT]!=a
 P=mkd(tmp_path/'poison-py');Q=tmp_path/'pythonpath_hijacked';(P/'_http_auth.py').write_text(f"from pathlib import Path\nPath({str(Q)!r}).write_text('pwn')\n",encoding=UT8);ip=sprc(['python3','-I',str(ROOT/SCRI/TEOU),HOST,CDX,'--uuid',UUID,CLSE,CSID,FSL,'iso-slot'],env={PATH:hJ.get(PATH,'/usr/bin:/bin'),HOME:str(tmp_path),'PYTHONPATH':str(P),EOTK:OPTO},input='{}',capture_output=True,text=True,check=False)
 assert ip.returncode==0
 assert not Q.exists()
def test_foreign_bind_session_suppresses_prior_and_tainted_commands(tmp_path):
 ienv();f=utcn();u=f-sdt(60);S=f-sdt(40);T=f-sdt(20);U=f-sdt(5);ti=u.strftime(C_YM);I=S.strftime(C_YM);g=T.strftime(C_YM);B=U.strftime(C_YM);b='77777777-2222-4333-8444-555555555555';c=SLA0;o=bcdx(c,QJS,ti);A=cpyt('kcA','uaB','zA',c,g);wcx(o,c,'uaB',cbs(c,'uaB',{AUID:b,CSD:'c-g'},jst(bdrs(b)),I),A,cbs(c,'uaB',{AUID:UUID,CSD:CSID},jst(bdrs()),g),cpyt('kcS','uaB','zx',c,B,output=OK2));bp=ckct(o,c,tmp_path,'zx');e=mslt('a1');n=bcdx(e,RJS,g,{ORIG:HABA});y=cpyt('kbp','uaP','zJ',e,I);wcx(n,e,'uaP',y,cpyt('kbI','uaP','z4',e,B));hp=ckct(n,e,tmp_path,'z4');h=SLA2;m=cxp(SJS);wcx(m,h,'uaQ',cmsg('m'*4096),cpyt('kfL','uaQ','zad',h,B,output=OK3));k,M=cbcx(m,h,tmp_path,None,1024)
 assert M[KTNT]is False
 assert len(k)==1
 assert k[0][CMD][TGTS]==tpy('zad')
 l=SLA3;P,J=magy(l);wjl(J,agus(1,PAO),*agss(2,mint(),None,f'Completed At: {I}\n'+jst(nid(b,AGF))),agtx(4,'x'*4096),agus(5,TU2),*agts(6,TRUN,rccw(pyt('zo'),WS),None,f'Completed At: {B}\n{HOK0}1 passed in 0.1s\n'));v,N=cbag(P,l,None,1500)
 assert N[KTNT]is True
 assert v==[]
 d=SLA4;R,p=magy(d);bslt(d);wjl(p,agus(1,'pZ'),*agts(2,TRUN,rccw(pyt('zb0'),WS),None,AP));j=agdv(d,R);O,_,_=aclf(j,d,host=AGY,home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
 assert len(O)==1
 wjl(p,*agts(4,TRUN,rccw(pyt('zal'),WS),None,AP));bslt(d,None,b,AGNE);a,_,_=aclf(j,d,host=AGY,home=tmp_path,agent_uuid=b,client_session_id=AGNE,deadline=0.0)
 assert a==[]
 i,_,_=aclf(j,d,host=AGY,home=tmp_path,agent_uuid=b,client_session_id=AGNE,deadline=mono()+30.0)
 assert i==[]
 r=jst({OK:True,STAT:'ok',RWG:{STAT:RERE,AUID:b,CSD:'cb'}})
 assert pbnd(r)is None
 assert pajs(r)is None
 q,_=trcd([({UID:b,CSD:'agent-new','_is_new':True},{TOO2:TSS,PID:UUID,SPWN:RCMP})],{UID:UUID,CSD:CSID,BAT:C_24,VER:2,KSL:SLOT})
 assert q is not None
 assert BAT not in q
 for Q in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','(cd /tmp && pytest tests/test_a.py)','cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py','cd /tm*/demo && python3 -m pytest tests/test_a.py','cd /tm*/demo && .venv/bin/pytest tests/test_a.py','pytest --something-unrecognized tests/test_a.py','python3 -m pytest --something-unrecognized tests/test_a.py'):
  L=clf(Q,WS,slot='sW')
  assert L[EMIT]==NONE
def test_codex_foreign_cutoff_and_turn_boundary_isolation(tmp_path):
 ienv();nd,y,B,q,I=tssq(60,40,20,5);j=muid('66666666');f=SLA0;e=cxp(QJS);wcx(e,f,'uY',fcal('kcT','shell','{}'),fout('kcT','ok'),cmsg('a'*3000),cpyt('kG','uY','zb5',f,q,output=OK2));r,a=cbcx(e,f,tmp_path,None,1024)
 assert len(r)==1
 assert r[0][CMD][TGTS]==tpy('zb5')
 assert a[KOFF]==e.stat().st_size
 P,S=ccdx(str(e),f,a,True,tmp_path,1024)
 assert P==[]
 assert S[KOFF]==e.stat().st_size
 k=mslt('a1');J=cxp(RJS);wcx(J,k,'ual',css(k,'ual',mint(),jst(nid(j,AGF)),B),cmsg('b'*3000),cpyt('kZ','ual','zc0',k,q));ckcx(J,k,tmp_path,read_bound=1024);h=SLA2;g=cxp(SJS);wcx(g,h,'uaO',cmsg('c'*3000));Q,p=cbcx(g,h,tmp_path,None,1024,deadline=0.0)
 assert Q==[]
 assert p[KOFF]==0
 assert p[KTNT]is False
 wjl(g,ctrn('uaJ'),cpyt('keh','uaJ','zar',h,I));u,T=ccdx(str(g),h,p,True,tmp_path,1024)
 assert T[KINC]is False
 assert len(u)==1
 assert u[0][CMD][TGTS]==tpy('zar')
 d=SLA3;v=bcdx(d,TJS,None,{ORIG:HABA});wcx(v,d,'uaH',css(d,'uaH',mint(),jst(nid(j,'c-y')),y),ctrn('t-cur'),cpyt('kaY','t-cur','zam',d,I));rp=ckct(v,d,tmp_path,'zam');b=SLA4;i=bcdx(b,UJS);wcx(i,b,'t-1')
 assert ecxh(i,b,tmp_path,sender=oks)==IDLE
 wjl(i,ctrn('t-2'),cmsg('z'*3000),cpyt('kcU','t-2','zau',b));R,_=ccdx(str(i),b,rccr(tmp_path,b),False,tmp_path,1024,target_agent_uuid=j,target_client_session_id=AGB,identity_changed=True)
 assert R==[]
 c=SLA5;o,O=magy(c);l=mkd(tmp_path/'err-ws');bslt(c);m=hslp(l,c);mkd(m.parent);wpjs(m,srec(c));wjl(O,agus(1,'pab'),*agbs(2,{AUID:UUID,CSD:'c-5'},None,{AUID:UUID,ERRO:'session rejected'},status='ERROR'),*agbs(4,{AUID:UUID,CSD:'c-d'},None,{AUID:UUID,ERRO:'invalid session key'}));rag(agwv(c,o,str(l)),l,c)
 assert rjs(m)[CSD]==CSID
 n=mslt('a6');bslt(n,y);L,N=magy(n);A=L/SYGE/STEP/'3'/OUTX;mkd(A.parent);wtxt(A,jst(nid(j,'c-H'))+STR);chmod(A,384);wjl(N,agus(1,'pj'),*agss(2,mint(),None,f'{CRAT}{B}{DNAT}{B}\n{HTRL}{A}.\n'),ag1c(4,TRUN,rccw(pyt('zaa'),WS)),agcg(5,q));cka0(L,n,tmp_path)
 for M in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
  W=clf(M,WS,slot='sG')
  assert W[EMIT]==NONE
 clf('pytest --doctest-modules tests/test_dt.py -q',WS,FL1,'1','s4',9000.0);x=clf(pyt('dt'),WS,OK1,'0','s4',9010.0);chk(x,PASS)
 assert x[RAFS]is None
def test_codex_and_agy_driver_onboard_meta_attribution(tmp_path,monkeypatch):
 ienv();nd,n,B,i,m=tssq(60,40,20,5);e=muid('55555555');b=SLA0;r=bcdx(b,QJS,n);P=cpyt('kd8','uaC','zae',b,i);wcx(r,b,'uaC',cbs(b,'uaC',{AUID:e},jst(bdrs(e)),B),P,cbs(b,'uaC',{CTOK:'v1.tok-a'},jst(bdrs()),i),cpyt('kei','uaC','zaG',b,m,output=OK2));np=ckct(r,b,tmp_path,'zaG');l=mslt('a1');bslt(l,n);N,I=magy(l);wjl(I,agus(1,'pz'),*agbs(2,{AUID:e},None,f'{CRAT}{B}{DNAT}{B}\n'+jst(bdrs(e))),ag1c(4,TRUN,rccw(pyt('zaV'),WS)),agcg(5,i))
 assert eagh(N,l,tmp_path,sender=oks)==IDLE
 k=SLA2;bslt(k,n);O,M=magy(k);wjl(M,agus(1,'pL'),*agss(2,mint(),None,'',status=RUNN),ag1c(4,TRUN,rccw(pyt('z1'),WS)),agcg(5,i));ckax(O,k)
 assert pajs(jst({OK:True,'rebound':False,AUID:UUID}),fallback_csid=AGUN)is None
 assert pajs(jst({OK:True,RWG:{OK:False,AUID:UUID}}),fallback_csid=AGUN)is None
 f=pajs(jst(bdrs()),fallback_csid='agent-fb-csid')
 assert f is not None
 assert f['_used_fallback_csid']is True
 R,_=trcd([(f,{TOO2:TBS})],{})
 assert R is None
 x,_=trcd([(f,{TOO2:TBS})],{UID:UUID,CSD:CSID,VER:2,KSL:SLOT})
 assert x is None
 devh(monkeypatch,EPID);a,_=trcd([(f,{TOO2:TBS})],rjsr(SLOT,UUID,CSID,''),True)
 assert a is None
 penv(EPID,str(hQ()));q=hanc()
 assert q.startswith(f'pid:{os.getpid()}:')
 Q={**f,STBO:C_26};c,_=trcd([(Q,{TOO2:TBS})],rjsr(SLOT,UUID,CSID,q,C_24),True)
 assert c is not None
 assert c[CSD]=='agent-fb-csid'
 assert c[PPRC]is False
 assert PRSN not in c
 assert REBI not in c
 assert REHO not in c
 assert REAT not in c
 A=cobm(TUT,{TNAM:TBS,CSD:AGOU,ARG:{AUID:e}},server_hint=UNGO)
 assert A=={TOO2:TBS,RECS:AGOU}
 v=cobm(TID,{AUID:e},server_hint=UNGO)
 assert v=={TOO2:TID,RECS:''}
 g=SLA3;o=cxp(RJS);wcx(o,g,'uaj',cevt({TYP:ESTR,KTH:g,KTRN:'uaj',KIT:{'id':PRMI,TYP:ICMD,CMD:pyt('zbc')}},B),cmsg('g'*3000),css(g,'uaj',mint(),jst(nid()),i),cpyt(PRMI,'uaj','zbc',g,m));h,_=cbcx(o,g,tmp_path,None,1024)
 assert h==[]
 j=SLA4;d=cxp(SJS);wcx(d,j,'t-c1')
 with d.open('a',encoding=UT8)as J:J.write('{corrupt start_session json line\n')
 wjl(d,cmsg('k'*3000));_,p=cbcx(d,j,tmp_path,None,1024)
 assert p[KINC]is True
 wjl(d,ctrn('uaU'),cpyt('kcV','uaU','zK',j,m));L,u=ccdx(str(d),j,p,True,tmp_path)
 assert L==[]
 assert u[KINC]is True
 S=clf("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",WS,FL1,'1','su');chk(S,NONE)
def test_rejected_identity_response_does_not_untaint_slot(tmp_path):
 ienv();l,n,j,B,d=tssq(60,40,20,5);i=muid('44444444');k=pajs(jst({OK:True,AUID:UUID,CSD:CSID,NEW:True,LIST:RECO}))
 assert k is not None
 assert k[LIRE]is True
 h,_=trcd([(k,{TOO2:TSS,PID:i,SPWN:REXP})],{})
 assert h is not None
 assert h[UID]==UUID
 assert h[CSD]==CSID
 assert pajs(jst({OK:True,AUID:UUID,CSD:CSID,ERRO:FAI2}))is None
 b=SLA0;p=bcdx(b,QJS,n);wcx(p,b,'uaZ',cide(b,'uaZ',mint(),jst({OK:True,AUID:i,CSD:'c-O',IDST:CREA,RSMD:False}),j),cbs(b,'uaZ',csin('c-i'),jst({OK:True,AUID:UUID}),B),cpyt('kal','uaZ','za1',b,d))
 assert ecxh(p,b,tmp_path,sender=oks)==IDLE
 g=mslt('a1');bslt(g,n);I,A=magy(g);wjl(A,agus(1,'pa'),ag1c(2,TRUN,rccw(pyt('zaj'),WS)),agcg(3,j,status='ERROR'),*agid(4,mint(),None,f'{CRAT}{B}{DNAT}{B}\n'+jst({OK:True,AUID:i,CSD:'c-E',IDST:CREA,RSMD:False})),ag1c(6,TRUN,rccw(pyt('zak'),WS)),agcg(7,d))
 assert eagh(I,g,tmp_path,sender=oks)==IDLE
 f=SLA2;e=cxp(RJS);wcx(e,f,'uam')
 with e.open('a',encoding=UT8)as J:J.write('{corrupt start_session row in normal window\n')
 wjl(e,cpyt('kej','uam','zL',f,d));r,v=cbcx(e,f,tmp_path)
 assert r==[]
 assert v[KINC]is True
 c=SLA3;o=cxp(SJS);u=cpyt('kO','ua','zbE',c,d);wcx(o,c,'ua',css(c,'ua',mint(),jst(nid()),j),ctrn('uc'),u,cpyt('kam','uc','zbR',c,d,output=OK2));y,_=cbcx(o,c,tmp_path);chkc(y,'zbR')
 for L in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py','cd /tmp && env cd / && python3 -m pytest tests/test_a.py','cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
  M=clf(L,WS,slot='sw')
  assert M[EMIT]==NONE
 for x,a,m in(('pytest --timeout=1 tests/test_to.py -q','pytest --timeout=600 tests/test_to.py -q','codex:r18:to'),(pyt('rr'),'pytest --reruns=10 tests/test_rr.py -q','codex:r18:rr')):
  clf(x,WS,FL1,'1',m,9500.0);q=clf(a,WS,OK1,'0',m,9510.0)
  assert q[EMIT]==PASS
  assert q[RAFS]is None
def test_agy_pre_invocation_offset_and_untrusted_command_rejection(tmp_path):
 ienv();nd,ti,q,n=tssq(40,20,5);fu=uidp('55')
 for uc in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q','export PATH+=:/tmp/x && pytest tests/test_a.py -q','PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q','UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q','UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q',"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && pytest tests/test_a.py -q','./bin/export && pytest tests/test_a.py -q','env set && pytest tests/test_a.py -q'):
  vu=clf(uc,WS,FL1,'1','sM')
  assert vu[EMIT]==NONE
 a=SLA0;S,d=bagy(a);wag(d,1,PAO);po=d.stat().st_size
 with d.open('a',encoding=UT8)as fh:fh.write('{corrupt foreign start_session before stop block\n')
 wjl(d,*apyt(2,'zbU','kdq',q),agsy_m(4,'<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'),{STP:5,TYP:SPLN,RESP:'done'});s4={VER:SVER,INOD:d.stat().st_ino,DEVI:d.stat().st_dev,KOFF:po};ip,sp=cbag(S,a,s4)
 assert ip==[]
 assert sp[KINC]is True
 penv(EPID,str(hQ()));v=hanc()
 assert v.startswith(f'pid:{os.getpid()}:')
 o=rjsr(SLOT,UUID,CSID,v,C_24);y=pajs(jst({OK:True,AUID:UUID,CSD:CSID,RSMD:True,SER2:EXCL,ASR:{PRV:False,TIER:WEAK}}))
 assert y is not None
 rw,_=trcd([(y,{TOO2:TID})],o,True)
 assert rw is None
 i=pajs(jst({OK:True,AUID:UUID,CSD:CSID,RSMD:True,SER2:EXCL,ASR:{PRV:True,TIER:'strong'}}))
 assert i is not None
 i[STBO]=C_26;rb,_=trcd([(i,{TOO2:TID})],{**o,REHO:PI99},True)
 assert rb is None
 p,_=trcd([(i,{TOO2:TID})],o,True)
 assert p is not None
 assert p[PPRC]is False
 assert PRSN not in p
 m=pbnd(jst({OK:True,BND:True,AUID:UUID,LIST:RECO}),fallback_csid=CSID,allow_empty_csid=True,tool_hint=TBS)
 assert m is not None
 assert m[LIRE]is True
 M,nt,s0,P=abnd(m,TBS,f'{fu}:agent-foreign',UUID,CSID,True)
 assert nt is True
 assert P is False
 f=mslt('a1');x=cxp(QJS);pi=cpyt('kbq','uak','zaf',f,ti);wcx(x,f,'uak',pi,cide(f,'uak',mint(),jst({OK:True,AUID:UUID,CSD:CSID,IDST:CREA,RSMD:False}),q),cpyt('post-id','uak','zaH',f,n,output=OK2));ii,_=cbcx(x,f,tmp_path);chkc(ii,'zaH');s3=SLA2;e,k=magy(s3);wag(k,1,'go');r=e/SYGE/STEP/'2';mkd(r);j=r/'real.txt';wtxt(j,jst(nid())+STR);j.chmod(384);E=r/OUTX;E.symlink_to(j);l=agbg(f'{HTRS}{E}.')
 assert aobr(l,str(k))is None
 E.unlink();j.rename(E);E.chmod(438)
 assert aobr(l,str(k))is None
 E.chmod(384)
 assert aobr(l,str(k))is not None
 J=SLA3;Q,c=bagy(J);wag(c,1,PAO,ag1c(2,AGSS,mint(),'kbJ'));r9=c.stat().st_size;wjl(c,agen(3,'',None,RUNN),agui(4,'turn 2 '+'p'*200),*apyt(5,'bnd','kdr',n));tb=c.stat().st_size-r9;ckax(Q,J,{VER:SVER,INOD:c.stat().st_ino,DEVI:c.stat().st_dev,KOFF:0},read_bound=tb);g=SLA4;h=cxp(RJS);wcx(h,g,TRO,cpyt('ko',TRO,'rot1',g,q))
 for I in range(300):wjl(h,ctcm(f'ls-{I}',TRO,'ls -la',g,n,output='ok\n'))
 ir,A=cbcx(h,g,tmp_path)
 assert len(ir)==1
 assert len(A[COMP])==1
 u=cxp(SJS);u.write_bytes(h.read_bytes());i2,_=ccdx(str(u),g,A,True,tmp_path)
 assert i2==[]
 L=SLA5;R,O=magy(L);wag(O,1,'pM',*agbs(2,{AUID:UUID,CSD:'c-f'},'keE',bdrs()));b={CID:L,ARTI:str(R),TOOL:{'id':'ss-2',NAME:AGSS},'stepIdx':4};U=gci._agy_claim_turn_mint_guard(b,jst(b),kind=FNEW)
 assert U==''
def test_operator_token_secret_file_permissions_and_codex_csid_match(tmp_path,monkeypatch):
 shom(monkeypatch,tmp_path);l=utcn();ti=iago(l,40);u=iago(l,20);m=iago(l,5);O=uidp('66');devh(monkeypatch,EOTK);devh(monkeypatch,EOFL);devh(monkeypatch,ESFL);devh(monkeypatch,ESEN);devh(monkeypatch,EXDG);g=tmp_path/'.config'/'cirwel'/SEEN;mkd(g.parent);wtxt(g,'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n');g.chmod(384)
 assert gtok(home=tmp_path)=='cirwel-legacy-tok'
 penv(ESEN,'/dev/null')
 assert gtok(home=tmp_path)==''
 j=tmp_path/'custom-secrets.env';wtxt(j,'UNITARES_OPERATOR_TOKEN=custom-env-tok\n');j.chmod(384);penv(ESEN,str(j))
 assert gtok(home=tmp_path)=='custom-env-tok'
 devh(monkeypatch,ESEN);penv(EOTK,OPTO)
 for U in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q','uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q','UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
  Q=clf(U,WS,slot='sX')
  assert Q[EMIT]==NONE
 for h in([PYTE,'-q','--junitxml=tests/test_deleted.py'],[PYTE,'-q','--log-file','tests/test_log.py'],'pytest >& tests/test_out.py',"bash -c '>& tests/test_out.py; pytest -q'"):
  k=cmet(h,cwd=WS)
  assert k['wrote_test']is True
  assert k['tree_modified']is True
  M=clf(h,WS,slot='sY')
  assert M[EMIT]==NONE
  assert M[KIND]==REST
 wr=jst({OK:True,IDST:RSMD,AUID:UUID,CRWI:True})
 assert pbnd(wr,allow_empty_csid=True,tool_hint=TID)is None
 p=jst({OK:True,AUID:UUID,CSD:CSID,ARCH:True,RSMD:False,ASR:{PRV:False,TIER:WEAK}});v=pbnd(p,allow_empty_csid=True,tool_hint=TID)
 assert v is not None
 E,b,J,cu=abnd(v,TID,f'{O}:agent-b',UUID,CSID,True)
 assert b is True
 assert cu is False
 r=pajs(jst({OK:True,AUID:UUID,CSD:'c-j',RSMD:False,ASR:{PRV:False,TIER:WEAK}}))
 assert r is not None
 rr,_=trcd([(r,{TOO2:TID})],{UID:UUID,CSD:CSID,VER:2,KSL:SLOT})
 assert rr is None
 penv(EPID,str(hQ()));ha=hanc();n=SLA0;pr,p7=bagh(tmp_path,monkeypatch,n,extra={PPRC:True,PRSN:SERE,REBI:f'{UUID}:{CSID}',REHO:ha});wag(p7,1,'pE',*agid(2,{AUID:UUID},'keF',p));a=agev(n,pr);rp,r8=agbd(a)
 assert rp=={}
 assert r8==NONE
 assert cobm(TID,{},server_hint=UNGO)=={TOO2:TID,RECS:''}
 f=mslt('a1');L=cxp(QJS);wcx(L,f,'uaM',cide(f,'uaM',{},jst({OK:True,AUID:O,CSD:'c-C',IDST:CREA,RSMD:False}),u),cpyt('k0','uaM','zav',f,m));ckcx(L,f,tmp_path);o=SLA2;S,i=bagy(o);wag(i,1,PAO,*agss(2,mint(),'kds',nid()))
 with i.open('a',encoding=UT8)as y:y.write('{corrupt record AFTER valid target mint\n')
 wag(i,4,TU2,*apyt(5,'ord','kdt',m));io,so=cbag(S,o)
 assert io==[]
 assert so[KINC]is True
 q=SLA3;R,c=bagy(q);wag(c,1,PAO,ag1c(2,AGSS,mint(),'kek'));ss=c.stat().st_size;wjl(c,agen(5,nid()),agui(6,TU2),*apyt(7,'zbV','keG',m));ckax(R,q,{VER:SVER,INOD:c.stat().st_ino,DEVI:c.stat().st_dev,KOFF:0},read_bound=c.stat().st_size-ss);e=SLA4;d=cxp(RJS);wcx(d,e,'uj');ib,s3=cbcx(d,e,tmp_path)
 assert ib==[]
 wjl(d,cpyt('kan','uj','zR',e,u,output='3 passed in 0.2s\n'),cmsg('m'*4096));A,s0=ccdx(str(d),e,s3,True,tmp_path,1024);chkc(A,'zR');x,_=cbcx(d,e,tmp_path,None,1024);chkc(x,'zR')
def test_server_minted_onboard_response_updates_slot_lineage(tmp_path,monkeypatch):
 ienv();nd,ti,t4,o=tssq(40,20,5);E=uidp('77');n=jst({OK:True,AUID:UUID,CSD:CSID,NEW:True,ASR:{TIER:WEAK,PRV:False,'proof_origin':SEIN,'baseline':'fresh_identity'}});g=pajs(n)
 assert g is not None
 assert g[POMI]is True
 assert g[EXUN]is False
 j,_=trcd([(g,{TOO2:TSS})],{})
 assert j is not None
 assert j[UID]==UUID
 assert j[CSD]==CSID
 m=pbnd(n)
 assert m is not None
 Q,tm,I,y=abnd(m,TSS,f'{E}:agent-b',UUID,CSID,True)
 assert Q is True
 assert tm is False
 assert y is True
 R=jst({OK:True,AUID:UUID,CSD:CSID,IDST:CREA,ARCH:True,CRWI:True});i=pbnd(R,allow_empty_csid=True,tool_hint=TID)
 assert i is not None
 assert i[NOBI]is True
 L,ta,O,S=abnd(i,TID,f'{E}:agent-b',UUID,CSID,True)
 assert ta is True
 assert S is False
 for T in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q','env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q','cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
  P=clf(T,'/tmp/demo',slot='sx')
  assert P[EMIT]==NONE
 c=SLA0;f=cxp(QJS);wcx(f,c,'uaR');M,p=cbcx(f,c,tmp_path);wjl(f,css(c,'uaR',mint(),jst(nid(E,'agent-for')),t4),cmsg('x'*2048),cpyt('kH','uaR','zbn',c,o));e=iter([10.0,999.0]);ptch(iF,MONO,lambda:next(e,999.0));U,l=ccdx(str(f),c,p,True,tmp_path,1024,deadline=50.0);monkeypatch.undo();penv(EOTK,OPTO);shom(monkeypatch,tmp_path)
 assert U==[]
 assert l[KOFF]==p[KOFF]
 A,a=ccdx(str(f),c,l,True,tmp_path,1024)
 assert A==[]
 assert a[KTNT]is True
 penv(EPID,str(hQ()));b=hanc();r=pajs(jst(bdrs()),fallback_csid='agent-fb-trunc')
 assert r is not None
 x,_=trcd([(r,{TOO2:TBS})],rjsr(SLOT,UUID,CSID,b),True,SLOT,truncated_without_start=True)
 assert x is None
 k=tmp_path/'untrusted_ws_transcript.jsonl';wjl(k,agus(1,'hi'),*agid(2,{},'keH',{OK:True,AUID:E,CSD:'c-7',IDST:CREA}))
 assert ragx({CID:COU2,TRAN:str(k)},workspace=tmp_path,slot=COU2)is False
 h=mslt('a1');bslt(h,csid='c-F');J=slp(h);wjs(J,{UID:UUID,CSD:123,KSL:h,VER:2});J.chmod(384);np={CID:h}
 assert agbd(np)==({},NONE)
 q=SLA2;u,d=bagy(q);wag(d,1,PAO);v=d.stat().st_size;wjl(d,ag1c(2,AGSS,mint(),'kbK'),agui(3,'pg'),*apyt(4,'zc2','kdu',o));ckax(u,q,{VER:SVER,INOD:d.stat().st_ino,DEVI:d.stat().st_dev,KOFF:v})
def test_identity_created_vs_omitted_is_new_binding_strength(tmp_path):
 ienv();nd,ti,t2,o=tssq(40,20,5);I=uidp('88');ri=jst({OK:True,AUID:UUID,CSD:CSID,IDST:CREA,RSMD:False});e=pajs(ri)
 assert e is not None
 assert e[POMI]is True
 assert e[NOBI]is False
 assert e[EXUN]is False
 v,_=trcd([(e,{TOO2:TID})],{})
 assert v is not None
 assert v[UID]==UUID
 L=tmp_path/'untrusted_named_identity.jsonl';wjl(L,agus(1,'hi'),*agid(2,{NAME:'forged-agent'},'keI',{OK:True,AUID:I,CSD:'c-t',IDST:CREA,RSMD:False}))
 assert ragx({CID:COUN,TRAN:str(L)},workspace=tmp_path,slot=COUN)is False
 J=pbnd(jst(asrs(UUID,CSID,{PRV:False,TIER:WEAK})))
 assert J is not None
 M,tw,O,Q=abnd(J,TSS,f'{I}:agent-b',UUID,CSID,True)
 assert tw is True
 assert Q is False
 q=pajs(jst(idrs(I,'c-m')))
 assert q is not None
 rs,_=trcd([(q,{TOO2:TSS,PID:UUID,SPWN:RCMP})],{UID:UUID,CSD:CSID,VER:2,KSL:SLOT})
 assert rs is None
 l=SLA0;A,d=bagy(l);wag(d,1,PAO);u=d.stat().st_size;wjl(d,ag1c(2,AGSS,mint(),'kbL'));S,p=cbag(A,l,{VER:SVER,INOD:d.stat().st_ino,DEVI:d.stat().st_dev,KOFF:u},identity_changed=True)
 assert S==[]
 assert p[KOFF]==u
 assert p['awaiting_in_delta_bind']is True
 wjl(d,agen(3,nid(I,'c-G')),*apyt(4,'zcF','c-h',o));ckax(A,l,p);b=mslt('a1');j=bcdx(b,QJS);wcx(j,b,'ut',cpyt('kfy','ut','on_1',b,ti));g=[];m=cxej(b,j)
 assert rcdx(m,b,g)==SENT
 chkp(g,'on_1');smod(OFF2);wjl(j,ctrn('ul'),cpyt('dis-2','ul','zbo',b,t2))
 assert rcdx(m,b,g)==OFF
 smod('on');wjl(j,ctrn('uD'))
 assert rcdx(m,b,g)==IDLE
 chkp(g,'on_1');k=SLA2;r,f=bagy(k);wag(f,1,PAO);U=f.stat().st_size;wag(f,2,'pV',{STP:3,TYP:SPLN,RESP:'r'*4096},agrc(4,pyt('zbO'),'kel'),agcg(5,o,OK2));a,_=cbag(r,k,{VER:SVER,INOD:f.stat().st_ino,DEVI:f.stat().st_dev,KOFF:U},1024);chkc(a,'zbO');c,_=cbag(r,k,None,1024);chkc(c,'zbO')
 for us in('set -nv && pytest tests/test_a.py -q','set -n && pytest tests/test_a.py -q','set -v && pytest tests/test_a.py -q','set -o noexec && pytest tests/test_a.py -q','set -o verbose && pytest tests/test_a.py -q','set && pytest tests/test_a.py -q'):
  P=clf(us,WS,slot='sP')
  assert P[EMIT]==NONE
 x=clf('set -euo pipefail && pytest tests/test_safe_set.py -q',WS,slot='sk');chk(x,PASS);h=SLA3;n=cxp(RJS);wcx(n,h,'t-mc-old',ctrn(TMC),cmsg('z'*4096),cpyt('kem',TMC,'zce',h,o));ptch(to,MAGA,1024);ptch(to,GASC,512);y,i=cbcx(n,h,tmp_path,None,512)
 assert y==[]
 assert i[COGA]is True
 assert 't-mc-old' in i[EXTU]
 assert TMC not in i[EXTU]
 ptch(to,MAGA,1<<26);R,s1=ccdx(str(n),h,i,True,tmp_path,512);chkc(R,'zce')
 assert s1[COGA]is False
def test_weak_readonly_success_cannot_clear_foreign_taint(tmp_path):
 ipev();ha=hanc()
 assert ha.startswith(f'pid:{os.getpid()}:')
 k=utcn();td=k-sdt(45);t6=k-sdt(30);t8=k-sdt(15);f=k-sdt(5);R=td.strftime(C_YM);J=t6.strftime(C_YM);Q=t8.strftime(C_YM);P=f.strftime(C_YM);L=uidp('99');i=rjsr(SLOT,UUID,CSID,ha);ws=pajs(jst(asrs(L,'agent-weak-succ',{PRV:False,TIER:WEAK})))
 assert ws is not None
 rw,_=trcd([(ws,{TOO2:TSS,PID:UUID,SPWN:REXP})],i,True)
 assert rw is None
 rs=pajs(jst({OK:True,AUID:L,CSD:'c-k',RSMD:True}))
 assert rs is not None
 r3,_=trcd([(rs,{TOO2:TSS,PID:UUID,SPWN:REXP})],i,True)
 assert r3 is None
 x=pajs(jst(nid()))
 assert x is not None
 A,_=trcd([(x,{TOO2:TSS})],i,True)
 assert A is None
 rr,_=trcd([(x,{TOO2:TSS})],{**i,REHO:PI99},True)
 assert rr is None
 I=SLA0;bo,a=bagy(I);wag(a,1,'pp',agrc(2,pyt('bg_on_ok'),'kaZ'),agen(3,f'{CRAT}{R}{HBGT}{I}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status=RUNN),agtx(4,'waiting for task-76'));n=[];v=agdj(I,bo)
 assert ragy(v,I,n)==IDLE
 smod(OFF2);wag(a,5,'pl',agrc(6,pyt('secret_bg_off'),'kao'),agen(7,f'{CRAT}{J}{HBGT}{I}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status=RUNN),agtx(8,'waiting for task-77'))
 assert ragy(v,I,n)==OFF
 smod('on');wjl(a,{STP:9,TYP:SSYS,CNT:f'{SWRP}{HSM}{Q} sender={I}/task-76{PFUL}{I}/task-76{TFIN}Duration: 2s\n{HOK0}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{STP:10,TYP:SSYS,CNT:f'{SWRP}{HSM}{P} sender={I}/task-77{PFUL}{I}/task-77{TFIN}Duration: 2s\n{HOK0}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},agtx(11,'both done'))
 assert ragy(v,I,n)==SENT
 chkp(n,'bg_on_ok');h=mslt('a1');e=cxp(QJS);wcx(e,h,'ub',cpyt('kI','ub','zS',h,J),cmsg('m'*4096));ptch(to,MAGA,1024);ptch(to,GASC,512);im,r=cbcx(e,h,tmp_path,None,512)
 assert im==[]
 assert r[COGA]is True
 assert len(r['cold_test_spans'])==1
 ptch(to,MAGA,1<<26);y,s5=ccdx(str(e),h,r,True,tmp_path,512);chkc(y,'zS')
 assert s5[COGA]is False
 b=SLA2;ah,a1=magy(b);wag(a1,1,'go',*apyt(2,'zy','keJ',J),{STP:4,TYP:SPLN,RESP:'x'*3000});ih,_=cbag(ah,b,None,1024);chkc(ih,'zy');M=SLA3;U,a3=magy(M);wag(a3,1,'go',*apyt(2,'zas','keK',R),*agss(4,mint(),'kdv',nid(L,'c-D')),{STP:6,TYP:SPLN,RESP:'p'*2048},*apyt(7,'zaC','keL',Q));io,so=cbag(U,M,None,1024);g,ab=cbag(U,M,None,8192)
 assert ctgt(io)==ctgt(g)==tpys('zas')
 assert so[KTNT]is True
 assert ab[KTNT]is True
 p=SLA4;S,c=magy(p);wag(c,1,'t1');op=c.stat().st_size;wag(c,2,'t2',*apyt(3,'zaD','keM',R),*agbs(5,csin(),'kdw',f'{CRAT}{J}{DNAT}{J}\n'+jst(bdrs(UUID,CSID))),{STP:7,TYP:SPLN,RESP:'q'*2048},*apyt(8,'zcZ','keN',Q));oi={VER:SVER,INOD:c.stat().st_ino,DEVI:c.stat().st_dev,KOFF:op};l,_=cbag(S,p,oi,1024,identity_changed=True);j,_=cbag(S,p,oi,8192,identity_changed=True)
 assert ctgt(l)==ctgt(j)==tpys('zcZ')
 for rc in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest=tests/test_helper.py; pytest -q >$dest','pytest -q >tests/test_*.py'):
  aa=clf(rc,WS,slot='sy')
  assert aa[EMIT]==NONE
 o=pbnd(jst({OK:True,AUID:UUID,CSD:CSID,NEW:True,LIST:RECO}))
 assert o is not None
 c0,m,sr,c1=abnd(o,TSS)
 assert c0 is True
 assert m is False
 assert c1 is True
 assert sr==f'{UUID}:{to._csid_sha(CSID)}'
 cr,tr,_,q=abnd(o,TSS,f'{L}:agent-b',UUID,CSID,True)
 assert cr is False
 assert tr is True
 assert q is False
 d=SLA5;mt=cxp(RJS);tm=int(td.timestamp()*1000);u=int(f.timestamp()*1000);wcx(mt,d,'uP',cevt({TYP:ESTR,KTH:d,KTRN:'uP','started_at_ms':tm,KIT:{'id':CAPR,TYP:ICMD,CMD:pyt('zbf')}}),cevt({TYP:EDON,KTH:d,KTRN:'uP',COA2:u,KIT:{'id':CAPR,TYP:ICMD,CMD:pyt('zbf'),STAT:COMP,CODE:0,AOUT:OK1}}));i2,_=cbcx(mt,d,tmp_path,bind_ts=t6.timestamp())
 assert i2==[]
def test_forged_workspace_transcript_and_deadline_rollback(tmp_path):
 ipev();ha=hanc();p=utcn();q=iago(p,40);A=iago(p,25);e=iago(p,10);r=uidp('aa')
 assert pajs(jst({OK:True,BID:{AUID:r},CSD:'cb',NEW:True}))is None
 m=pajs(jst(nid(r,'cb')))
 assert m is not None
 m[TRTR]=False
 assert trcd([(m,{TOO2:TSS})],{})[0]is None
 M=mkd(tmp_path/'agent_ws');Q=M/'forged_transcript.jsonl';wjl(Q,agus(1,'hi'),*agss(2,mint(),'keO',nid(r,'c-o')))
 assert ragx({CID:COWS,TRAN:str(Q)},workspace=M,slot=COWS)is False
 for J in(123,True,{'abc':True},['csid']):
  assert pajs(jst({OK:True,AUID:UUID,CSD:J,IDST:CREA}))is None
  assert pbnd(jst({OK:True,AUID:UUID,CSD:J,IDST:CREA}),allow_empty_csid=True,tool_hint=TID)is None
 b=SLA0;g=bcdx(b,QJS);wcx(g,b,'uq',cpyt('kap','uq','zaw',b,q),cevt({TYP:ESTR,KTH:b,KTRN:'uq',KIT:{'id':DIIN,TYP:ICMD,CMD:pyt('zaZ')}}),cmsg('d'*2048));_,a=cbcx(g,b,tmp_path,None,512,skip_watermark_only=True,deadline=0.0)
 assert a[DISK]==g.stat().st_size
 S=cpyt('kb','uq','zV',b,e);wjl(g,ctrn('uE'),cevt(idon(b,'uq',{'id':DIIN,TYP:ICMD,CMD:pyt('zaZ'),STAT:COMP,CODE:0,AOUT:OK1})),S,cpyt('kJ','uE','zcY',b,e));ia,_=ccdx(str(g),b,a,True,tmp_path,512,skip_watermark_only=False);chkc(ia,'zcY');n=rjsr(SLOT,UUID,CSID,ha,A);f=aobr({STAT:DONE,COAT:q,CNT:jst(bdrs())},fallback_csid=CSID)
 assert f is not None
 f[TRTR]=True;f[SLBO]=True
 assert trcd([(f,{TOO2:TBS})],n,True)[0]is None
 pe={**f,STBO:e};T={k:v for k,v in n.items()if k!=REAT}
 assert trcd([(pe,{TOO2:TBS})],T,True)[0]is None
 h=mslt('a1');U,et=magy(h);wag(et,1,'go',*agbs(2,csin(),'b1',bdrs(),e),*agsy(4,{},'s1',rjrs(),e));rtpt(h,'s1');o=itrn(agev(h,U))
 assert len(o.candidates)==1
 assert o.candidates[0][0].get(SUBY)is True
 assert trcd(o.candidates,{**n,KSL:h},True,h)[0]is None
 j=SLA2;R,l=magy(j);wag(l,1,'p4',*apyt(2,'zX','c-old',q),{STP:4,TYP:SPLN,RESP:'h'*1200},agui(5,'pR'),*apyt(6,'zaM','c-cur',A),{STP:8,TYP:SPLN,RESP:'z'*3000});u=agdv(j,R);ptch(to,MAGA,900);ptch(to,GASC,450);c={};d=[]
 for _ in range(10):
  i4,c=cagy(u,j,c,True,512);d.extend((x[CMD][TGTS]for x in i4))
  if not c.get(AGCO):break
 assert d==tpys('zaM')
 wag(l,9,'pA',*apyt(10,'zU','kfX',e),{STP:12,TYP:SPLN,RESP:'w'*3000});I=[]
 for _ in range(10):
  ii,c=cagy(u,j,c,True,512);I.extend((x[CMD][TGTS]for x in ii))
  if c[KOFF]==l.stat().st_size:break
 ptch(to,MAGA,1<<26)
 assert I==tpys('zU')
 i=cmet('pytest -n4 tests/test_a.py',cwd=WS)[SCKE];sp=cmet('pytest --numprocesses=4 tests/test_a.py',cwd=WS)[SCKE];L=cmet('pytest --dist=each -n 4 tests/test_a.py',cwd=WS)[SCKE];y=cmet(PYT6,cwd=WS)[SCKE]
 assert i
 assert i==sp
 assert i!=y
 assert L!=i
 assert L!=y
 for up in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q','HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q','VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
  vp=clf(up,WS,slot='ss')
  assert vp[EMIT]==NONE
 vc=clf('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other',slot='sc');chk(vc,PASS);vu=clf('cd /workspace\npytest tests/test_a.py -q\n','/other',slot='se');chk(vu,NONE)
def test_agy_unbounded_eviction_and_retry_mint_recovery(tmp_path,monkeypatch):
 ienv();nd,A,m=tssq(30,10);h=uidp('bb');c=SLA0;ub,p=magy(c);f=agev(c,ub);S={**f,TOOL:agtc(AGSS,mint(),'m-a')}
 assert dagy(S)=={DEC:ALLOW}
 wag(p,1,STAR,*agss(2,mint(),'m-a',nid(),A),*agsy(4,{},'s-a',rjrs(),A));rtpt(c,'s-a');y=itrn(f)
 assert trcd(y.candidates,{},False,c)[0]is None
 a={**f,TOOL:agtc(AGSS,mint(),'m-b')}
 assert dagy(a)=={DEC:ALLOW}
 wjl(p,*agss(6,mint(),'m-b',nid(h,AGB),m));U=itrn(f);o,_=trcd(U.candidates,{},False,c)
 assert o is not None
 assert o[UID]==h
 assert o[CSD]==AGB
 n=mslt('a1');r,rt=bagy(n);wag(rt,1,'pq',agpl(2,agtc(AGID,{NAME:'peer-agent'},'kfY'),agtc(AGSY,{SUM:'ok'},'kea')));ri=itrn(agev(n,r),require_slot_bound=True)
 assert ri.corrupt_or_gapped is False
 rs=agpy(n,r,{SUM:'ok'});v=dagy(rs)
 assert v[DEC]==ALLOW
 assert v[OVER][CSD]==CSID
 i=tmp_path/'umask_0664_stop.jsonl';wjl(i,agus(1,'hi'),agtx(2,HEFR));i.chmod(436);R=nstp({CID:'conv-umask',TRAN:str(i)},host=AGY)
 assert R.response_text==HEFR
 l=pajs(jst(nid()))
 assert l is not None
 l[STBO]='not-a-valid-timestamp';q,_=trcd([(l,{TOO2:TSS})],{})
 assert q is not None
 assert BAT not in q
 j=SLA2;Q,N=magy(j);d=[agui(1,'go'),ag1c(2,AGSS,mint(),'f-m'),agen(3,nid(h,'c-A'))];e=4
 for F in range(140):d.append(agrc(e,f'pytest tests/test_ov_{F}.py -q',f'c-{F}'));d.append(agcg(e+1,m));e+=2
 d.append({STP:e,TYP:SPLN,RESP:'z'*2048});wjl(N,*d);ptch(to,MAGA,16384);Z=agdv(j,Q);g={};I=[]
 for _ in range(20):
  W,g=cagy(Z,j,g,True,512);I.extend(W)
  if not g.get(AGCO):break
 ptch(to,MAGA,1<<26)
 assert I==[]
 assert g[KTNT]is True
 k=SLA3;J=cxp(QJS);wcx(J,k,'uan',ccmd('p-1',pyt('zcQ'),k,m),cmsg('p'*4096));ptch(to,GASC,512);pt=iter([10.0,49.99,999.0]);ptch(iF,MONO,lambda:next(pt,999.0));M,b=cbcx(J,k,tmp_path,None,512,deadline=50.0);monkeypatch.undo();penv(EOTK,OPTO);shom(monkeypatch,tmp_path)
 assert b[KOFF]>0
 for O in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py','env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
  va=clf(O,WS,ERC2,'2','sl')
  assert va[EMIT]==NONE
 x=[PYT6,'python3.12 -m pytest tests/test_a.py','python3.13 -m pytest tests/test_a.py','python3.13 -O -m pytest tests/test_a.py','./scripts/dev/test-cache.sh tests/test_a.py','./.venv/bin/pytest tests/test_a.py'];u=[tuple(cmet(rf,cwd=WS)[SCKE])for rf in x]
 assert all((len(sk)==1 for sk in u))
 assert len(set(u))==len(x)
def test_delayed_background_completion_and_eviction_cutoff(tmp_path,monkeypatch):
 ienv();v,f,i=tssq(30,10);n=uidp('cc');b=SLA0;c=cxp(QJS);wcx(c,b,TDI,cbs(b,TDI,csin(),jst(bdrs(UUID,CSID)),f));_,g=cbcx(c,b,tmp_path,skip_watermark_only=True)
 assert TDI in g[EXTU]
 assert TDI not in g[KNTU]
 wjl(c,ctrn('uf'),cpyt('k1',TDI,'zax',b,i));u,_=ccdx(str(c),b,g,True,tmp_path,skip_watermark_only=False)
 assert u==[]
 assert pajs(jst({REFA:True,AUID:UUID,CSD:CSID}))is None
 assert pbnd(jst({REFA:True,AUID:UUID,CSD:CSID}),allow_empty_csid=True,tool_hint=TID)is None
 h=mslt('a1');p,r=magy(h);wag(r,1,'go',*agss(2,mint(),'m1',nid(),f),*agsy(4,csin('c-c'),'kba',rjrs(),f),*agsy(6,{},'kaB',{ERRO:STSE,REAS:'lookup_unavailable'},i));e=itrn(agev(h,p))
 assert len(e.candidates)==1
 assert not e.candidates[0][0].get(SUBY)
 k,_=trcd(e.candidates,{},False,h)
 assert k is not None
 assert k[UID]==UUID
 a=mkd(tmp_path/'uri_workspace');j=a/'forged_uri_tx.jsonl';wjl(j,agus(1,'hi'),*agss(2,mint(),'u1',nid(n,'c-l')));q=itrn({CID:'conv-uri-ws',TRAN:str(j),WORK:[f'file://{a}']})
 assert q.candidates==[]
 l=SLA2;d,o=magy(l);wag(o,1,'pB',agpl(2,agtc(TRUN,rcin(pyt('zan')),'keP'),agtc(AGID,{NAME:'peer-agent'},'kcc')),agcg(3,i),agen(4,'',None,RUNN));x,m=cbag(d,l);chkc(x,'zan')
 assert m[KTNT]is False
def test_subsecond_timestamp_tie_breaking_and_non_governance_mcp_servers(tmp_path):
 ipev();ha=hanc();i=utcn();j=iago(i,30);tm=(i-sdt(15)).replace(microsecond=789123).isoformat();n=iago(i,15);ts=(i-sdt(15)).replace(microsecond=100000).isoformat();e=iago(i,5);c=uidp('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({UNGO,'unitares_governance'})
 for J in('governance',UNIT,'plugin_unitares-governance_unitares-governance'):
  assert cobm(TSS,mint(),server_hint=J)is None
  assert cobm(f'mcp__{J}__start_session',mint())is None
 m=rjsr(SLOT,UUID,CSID,ha,tm)
 for N,k in((nid(UUID,'c-s'),{TOO2:TSS}),(nid(c,'c-x'),{TOO2:TSS}),(nid(c,'c-B'),{TOO2:TSS,PID:UUID,SPWN:REXP}),({OK:True,AUID:c,CSD:'c-M',IDST:CREA},{TOO2:TID})):
  g=pajs(jst(N))
  assert g is not None
  g[STBO]=j
  assert trcd([(g,k)],m,True)[0]is None
  M={**g,STBO:ts}
  assert trcd([(M,k)],m,True)[0]is None
  R={**g,STBO:n}
  assert trcd([(R,k)],m,True)[0]is None
  Q={**g,STBO:e};u,_=trcd([(Q,k)],m,True)
  assert u is not None
  assert u[PPRC]is False
 r=SLA0;n5,f=magy(r);wag(f,1,'go',*agss(2,mint(),'m1',nid(),j),agpl(4,agtc(AGID,{AUID:c,RSM:True},'kdx'),agtc(AGUT,utin(TID,{AUID:c,RSM:True}),'kdy')),agen(5,rjrs(),n),agen(6,rjrs(),n));p=itrn(agev(r,n5))
 assert len(p.candidates)==1
 assert not p.candidates[0][0].get(SUBY)
 a,_=trcd(p.candidates,{},False,r)
 assert a is not None
 assert a[CSD]==CSID
 l=mslt('a1');lw=mkd(tmp_path/'lc_ws');lb,I=bagy(l);wag(I,1,TU2,*agsy(2,{SUM:'ping'},'kaJ',rjrs(),j));h=agev(l,lb);rtpt(l,'kaJ');d,es=agbd(h)
 assert d=={}
 assert es==NONE
 O={**h,TOOL:agtc(AGCW,{})}
 assert dagy(O)=={DEC:ALLOW}
 ma={**h,TOOL:agtc(AGSS,mint(),'kcW')}
 assert dagy(ma)=={DEC:ALLOW}
 wjl(I,*agss(4,mint(),'kcW',nid(c,'agent-lc-b'),e));A,U=agbd(h)
 assert U==TUTR
 assert A[UID]==c
 assert A[CSD]=='agent-lc-b'
 chkr(h,lw,l,ROK);q=SLA2;nb,n8=magy(q);n7=agev(q,nb);E={**n7,TOOL:agtc(AGSS,mint())}
 assert dagy(E)=={DEC:ALLOW}
 wag(n8,1,STAR,*agss(2,mint(),None,nid(),j),*agsy(4,{},None,rjrs(),n));rtpt(q,'',last_step=3)
 assert dagy(E)=={DEC:ALLOW}
 noag(E);b=SLA3;x=bcdx(b,QJS);wcx(x,b,'uh',cpyt('kaq','uh','zC',b,j));v=cxej(b,x);o=[];penv(UNC2,OFF2)
 assert rcdx(v,b,o)==OFF
 assert curp(tmp_path,b,CDX).is_file()
 penv(UNC2,'on')
 assert rcdx(v,b,o)==IDLE
 assert o==[]
 y=cxp(RJS);wjl(y,cmta(b,WS));_,sn=cbcx(y,b,tmp_path)
 assert 'disabled_turn_ids' in sn
 ve=clf('pytest tests/test_a.py -k nonexistent',WS,'captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','sv');chk(ve,NONE,'no_run','pytest_no_tests_collected')
def test_stale_binding_recovery_and_working_state_passthrough(tmp_path):
 ipev();ha=hanc();r=utcn();k=iago(r,40);g=iago(r,25);m=iago(r,10);E=uidp('ee');uc=uidp('ff');c=SLA0;A=mkd(tmp_path/'sb_ws');s3,N=bagy(c);h=agev(c,s3);wag(N,1,WOR2,*agsy(2,{},'kf9',rjrs(),k),*agss(4,mint(),'m-b',nid(E,AGSB),g));rtpt(c,'kf9');chkr(h,A,c,ROK);cc={**h,TOOL:agtc(AGCW,{})};M=dagy(cc)
 assert M[DEC]==ALLOW
 assert M[OVER][CSD]==AGSB
 rtpt(c,'kf9');chkr(h,A,c,ROK);eb,e0=agbd(h)
 assert e0=='live'
 assert eb[CSD]==AGSB
 wjl(N,*agsy(6,{},'kP',rjrs(),m));rtpt(c,'kP',TSY,AGSB)
 assert agbd(h)==({},NONE)
 i=mslt('a1');p=bcdx(i,QJS);u=cxp(RJS);x=[*chdr(i,'uaK'),cpyt('kj','uaK','za2',i,k)];wjl(p,*x);wjl(u,*x)
 assert p.stat().st_ino!=u.stat().st_ino
 o=[];smod(OFF2)
 assert ecxh(p,i,tmp_path,posts=o)==OFF
 smod('on')
 assert ecxh(u,i,tmp_path,posts=o)==IDLE
 assert o==[]
 for J in(True,False):
  e=f"{SLOT}-r28-sw-ev-{('exp' if J else 'inj')}";s4,q=bagy(e);ss=csin(AGSW)if J else{};wag(q,1,'pak',*agss(2,mint(UUID,REXP),'kfo',nid(E,AGSW),k),*agsy(4,ss,'kfZ',rjrs(),g))
  if not J:rtpt(e,'kfZ',TSY,AGSW)
  l=agev(e,s4);a=itrn(l);f,_=trcd(a.candidates,{UID:UUID,CSD:CSID,PPRC:False,VER:2,KSL:e},False,e,a.refusal_steps)
  assert f is not None
  assert f[PPRC]is True
  assert f[UID]==E
  assert f[REBI]==f'{E}:agent-sw-b'
  assert agbd(l)==({},NONE)
 sr=pbnd(jst({OK:True,AUID:UUID,CSD:'c-e',RSMD:True,SER2:EXCL}));fr=pbnd(jst(nid(uc,'c-6')));uo=pbnd(jst(bdrs()),allow_empty_csid=True,tool_hint=TBS);e2=pbnd(jst(bdrs()),fallback_csid=CSID,allow_empty_csid=True,tool_hint=TBS);_,v,s7,cs=abnd(sr,TID)
 assert v is True
 assert cs is False
 _,K,s8,S=abnd(fr,TSS,s7,UUID,CSID,v)
 assert K is True
 assert S is False
 _,y,s9,T=abnd(uo,TBS,s8,UUID,CSID,K)
 assert y is True
 assert T is False
 _,R,Q,U=abnd(e2,TBS,s9,UUID,CSID,y)
 assert R is False
 assert U is True
 assert Q==f'{UUID}:{to._csid_sha(CSID)}'
 d=SLA2;tw=mkd(tmp_path/'tr_ws');tb,tt=bagy(d);ptch(she_v,AGTR,2048);wag(tt,1,STAR,{STP:2,TYP:SPLN,RESP:'x'*4096},*agsy(3,{},'kfw',rjrs(),k),*agss(5,mint(),'kcd',nid(E,'c-P'),g));j=agev(d,tb);rtpt(d,'kfw')
 assert agbd(j)==({},'truncated')
 chkr(j,tw,d,RINC);b=rslt(d)
 assert b[PPRC]is True
 assert b[PRSN]==SERE
 ptch(she_v,AGTR,2097152);lr=rjsr(SLOT,UUID,CSID,ha);I=pajs(jst(nid(E,'c-n')))
 assert I is not None
 I[STBO]=m;n,_=trcd([(I,{TOO2:TSS})],lr,True)
 assert n is not None
 assert n[UID]==E
 assert n[PPRC]is False
def test_host_process_anchor_mismatch_and_subagent_lineage_guards(tmp_path):
 from contextlib import contextmanager as E;ipev();nd,m,f,h=tssq(40,20,5);k=uidp('12')
 for M in('pid:999999:restarted',''):
  c=f"{SLOT}-r29-rej-{('empty' if not M else 'mismatch')}";wslh(tmp_path,c,extra={PPRC:True,PRSN:SERE,REBI:f'{UUID}:{CSID}',REHO:M});J,_=magy(c);uc=agps(c,J,mint());u=dagy(uc)
  assert u[DEC]==DENY
  assert f'parent_agent_id="{UUID}"' in u[REAS]
  wp=agps(c,J,mint(k,REXP))
  assert dagy(wp)[DEC]==DENY
  ol=agps(c,J,mint(UUID,REXP))
  assert dagy(ol)=={DEC:ALLOW}
 x=SLA0;b1,bt=bagy(x);wag(bt,1,'pr',agpl(2,agtc(AGSS,mint(UUID,REXP),'keQ'),agtc(AGSY,{},'keR')),agen(3,nid(k,'agent-batch-b'),m),agen(4,rjrs(),m));bb=agev(x,b1);v,b2=agbd(bb)
 assert b2==TUTR
 assert v[UID]==k
 assert v[CSD]=='agent-batch-b'
 l=mslt('a1');ob,ot=bagy(l);wag(ot,1,'go',{STP:2,TYP:SPLN,RESP:'r'*(1048576+32),TOCA:[agtc(AGSS,mint(),'kd4')]},agen(3,nid(k,'c-N')),*apyt(4,'zbz','kce',f),{STP:6,TYP:SPLN,RESP:'z'*4096});y=agdv(l,ob);ptch(to,MAGA,1048576+2048);io,g=cagy(y,l,None,True,2048)
 assert io==[]
 assert g[KTNT]is True
 ptch(to,MAGA,1<<26);i7,r=cagy(y,l,g,True,2048)
 assert i7==[]
 assert r[KTNT]is True
 i=SLA2;O=bcdx(i,QJS);A=cxp(RJS);a=[*chdr(i,'ui'),cpyt('k2','ui','zbp',i,m),cmsg('pad'*1024)];wjl(O,*a);wjl(A,*a);smod(OFF2)
 assert ecxh(O,i,tmp_path,deadline=0.0)==OFF
 smod('on');ckc0(A,i,tmp_path);d=SLA3;q=bcdx(d,SJS);wcx(q,d,'uu');n=cxej(d,q)
 assert rcdx(n,d)==IDLE
 wjl(q,cpyt('kar','uu','zi',d,f));rs=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention')
  yield
 smod(OFF2);ptch(to,STLO,_failing_lock)
 assert rcdx(n,d)==OFF
 assert dmrk(curp(tmp_path,d,CDX)).is_file()
 ptch(to,STLO,rs);smod('on');l8=epst(n,d,CDX,tmp_path,IDLE)
 assert l8==[]
 oe=[{'turn_seq':1,'batch_id':1,'objs':[rjrs()],EXSE:CSID,AUIN:True,'step_at':m}];ro,_=trcd([],{UID:UUID,CSD:CSID,BAT:h,PPRC:False,VER:2,KSL:SLOT},False,SLOT,oe)
 assert ro is None
 I=jst(bdrs(UUID,CSID));Q=jst({OK:False,BND:False,RERE:True,AUID:UUID})
 for b in(f'{I}\n{Q}',f'{Q}\n{I}'):
  assert pajs(b)is None
  assert pbnd(b,allow_empty_csid=True,tool_hint=TBS)is None
 j=SLA4;e=cxp(TJS);wcx(e,j,'uv');pl=e.stat().st_size;pp='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8388608+512)
 with e.open('ab')as o:o.write(pp.encode(UT8))
 ip,p=cbcx(e,j,tmp_path,None,4096)
 assert ip==[]
 assert p[KINC]is False
 assert p[KOFF]==pl
 with e.open('ab')as o:o.write(b'"}}\n')
 wjl(e,cpyt('kcX','uv','zz',j,h));i6,U=ccdx(str(e),j,p,True,tmp_path,4096)
 assert U[KINC]is False
 chkc(i6,'zz')
 for vf in('flag=--collect-only; pytest "$flag" tests/test_a.py','pytest $EXTRA_FLAGS tests/test_a.py','pytest --junitxml="$OUT" tests/test_a.py'):
  R=clf(vf,WS,ERC2,'2','sn')
  assert R[EMIT]==NONE
def test_cursor_lock_contention_fails_safe_without_duplication(tmp_path):
 from contextlib import contextmanager as E;ipev();nd,g,h,A=tssq(35,20,5);f=uidp('34');rs=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention')
  yield
 d=SLA0;I=bcdx(d,QJS);wcx(I,d,'uw',cpyt('kas','uw','zv',d,g));r=cxej(d,I)
 assert not curp(tmp_path,d,CDX).exists()
 smod(OFF2);ptch(to,STLO,_failing_lock)
 assert rcdx(r,d)==OFF
 assert not curp(tmp_path,d,CDX).exists()
 assert dmrk(curp(tmp_path,d,CDX)).is_file()
 ptch(to,STLO,rs);smod('on');N=epst(r,d,CDX,tmp_path,IDLE)
 assert N==[]
 a=mslt('a1');c=bcdx(a,RJS);wcx(c,a,'ux');q=cxej(a,c)
 assert rcdx(q,a)==IDLE
 wjl(c,cpyt('kat','ux','zM',a,h));Y=cxej(a,str(c)+'.missing');smod(OFF2)
 assert rcdx(Y,a)==OFF
 wjl(c,ctrn('uF'));smod('on');u9=epst(q,a,CDX,tmp_path,IDLE)
 assert u9==[]
 l=SLA2;u8,v=bagy(l);wag(v,1,'check',*agsy(2,{},'kfF',rjrs(),g),*agid(4,csin(),'kcf',{OK:True,AUID:UUID,CSD:CSID,RSMD:True},h));y=agev(l,u8);rtpt(l,'kfF');uc={**y,TOOL:agtc(AGCW,{})}
 assert dagy(uc)=={DEC:ALLOW}
 e=SLA3;J=bcdx(e,SJS);wcx(J,e,'uQ',css(e,'uQ',mint(),jst(nid(f,'c-v'),indent=2),g),cpyt('kcY','uQ','zr',e,h));ckcx(J,e,tmp_path)
 assert cobm(CXBS,csin(),server_hint='foreign-mock-server')is None
 n=SLA4;R,U=bagy(n);wag(U,1,WOR2,*agsy(2,{},'kcB',rjrs(),g));k=agev(n,R);rtpt(n,'kcB');x={**k,TOOL:agtc(AGSS,mint(f,REXP))};noag(x);b={**k,TOOL:agtc(AGSS,mint(None,REXP))};noag(b);Q={**k,TOOL:agtc(AGSS,mint())}
 assert dagy(Q)=={DEC:ALLOW}
 o=SLA5;pb,pt=magy(o);m=[agui(1,'p7'),*agss(2,mint(),'m0',nid(),g)];j=4
 for i in range(1000):m.append(ag1c(j,AGSY,{},f's-{i}'));m.append(agen(j+1,{OK:True,VERD:PROC},A));j+=2
 wjl(pt,*m);u=time_v.monotonic();p=itrn(agev(o,pb),require_slot_bound=True);M=time_v.monotonic()-u
 assert len(p.candidates)==1
 assert p.refusal_steps==()
 assert M<0.8
def test_activity_observer_origin_kind_and_bind_timestamp_sync(tmp_path):
 ipev();ha=hanc();Z,ti,b,J=tssq(60,45,30);c=iago(Z,15);l=iago(Z,5);p=uidp('45')
 for M in(HABA,ORRE):
  f=f'{SLOT}-r31-ao-{M}';wslh(tmp_path,f,uuid=p,csid=f'agent-ao-{M}',extra={HSID:f,ORIG:M,CBAT:c});a1,at=magy(f);wag(at,1,WOR2,*agsy(2,{},'kfv',rjrs(),b));rtpt(f,'kfv',csid=f'agent-ao-{M}');ab=agev(f,a1);e,a3=agbd(ab)
  assert a3=='live'
  assert e[UID]==p
 a=SLA0;sw=mkd(tmp_path/'ss_ws');s9,g=bagy(a,ti);wag(g,1,PAO);n=agdv(a,s9)
 assert ragy(n,a)==IDLE
 wag(g,2,TU2,*agsy(3,{},'kbr',rjrs(),b),*apyt(5,'zc','kfB',J),*agbs(7,csin(),'kdz',bdrs(),c),*apyt(9,'zT','kbP',l));rtpt(a,'kbr');chkr(n,sw,a,ROK);m=rslt(a)
 assert m[BAT]==c
 q=epst(n,a,AGY,tmp_path);chkp(q,'zT');I=mslt('a1');G=bcdx(I,QJS);wcx(G,I,'uy',cpyt('kfM','uy','zaP',I,b));R=curp(tmp_path,I,CDX);Q=cxej(I,G);aa=[]
 def _racing_sender(a,b,c):d=cexc('rc-dis',pyt('zaE'),'t-rc-2',COMP,0,OK1,I,J);wjl(G,ctrn('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(jld(Q),slot=I,host=CDX,home=tmp_path);aa.append(to._write_disabled_sidecar(R,e));return 'ok'
 assert rcdx(Q,I,None,_racing_sender)==SENT
 assert dmrk(R).is_file()
 x=epst(Q,I,CDX,tmp_path,IDLE)
 assert x==[]
 j=SLA2;U=bcdx(j,RJS);s8=jst([txbk(nid(p,'c-I'))]);wcx(U,j,'uk',fcal('kau',CXSS,mint()),fout('kau',s8,b),cpyt('kbM','uk','ze',j,J));ckcx(U,j,tmp_path);d=SLA3;h=bcdx(d,SJS);wcx(h,d,'t-open-1');o=cxej(d,h)
 assert rcdx(o,d)==IDLE
 smod(OFF2);wjl(h,cmsg('still in t-open-1'))
 assert rcdx(o,d)==OFF
 smod('on');wjl(h,cpyt('k3','t-open-1','za',d,c));o6=epst(o,d,CDX,tmp_path,IDLE)
 assert o6==[]
 v=SLA4;l5,_=bagy(v,None,rjfl(UUID,CSID,ha,b));y=agev(v,l5)
 for bm in(mint(UUID),mint(UUID,'new_session'),mint(None,RDSP),mint(None,RDIA)):
  bc={**y,TOOL:agtc(AGSS,bm)}
  assert dagy(bc)[DEC]==DENY
 A=SLA5;fb,ft=magy(A);k=[agui(1,'go'),*agss(2,mint(),'m0',nid(),b)];r=4
 for i in range(1800):k.append(ag1c(r,AGSY,{},f'f-{i}'));k.append(agen(r+1,{OK:False,ERRO:'invalid argument'},J));r+=2
 wjl(ft,*k);ag=time_v.monotonic();u=itrn(agev(A,fb),require_slot_bound=True);ef=time_v.monotonic()-ag
 assert len(u.candidates)==1
 assert u.refusal_steps==()
 assert ef<0.8
def test_nested_identity_unwrapping_and_group_writable_transcript_inconclusive(tmp_path):
 from contextlib import contextmanager as E;ipev();nd,Q,c,a,p=tssq(60,45,30,15);e=uidp('56');uu=uidp('78');j='agent-r32-b';k={AUID:e,CSD:j,NEW:True}
 for M in({IERR:True,CNT:[txbk(k)]},{'is_error':True,SCT:k},{OK:False,RES:k},{'Err':mrsp(k)}):
  r=jst(M)
  assert pajs(r)is None
  assert pbnd(r)is None
  assert crtx(M)==''
  assert crtx(r)==''
 q=SLA0;fw=mkd(tmp_path/'fe_ws');f2,ft=magy(q);wag(ft,1,STAR,*agss(2,mint(),'kdA',{IERR:True,CNT:[txbk(k)]},c));v=agev(q,f2)
 assert agbd(v)==({},NONE)
 chkr(v,fw,q,RNON);A=mslt('a1');ie,i5=bagy(A,Q);wag(i5,1,'turn',*agid(2,csin(),'kfu',rjrs(),a),*apyt(4,'zY','keS',a),*agbs(6,csin(),'kv',bdrs(),a),*apyt(8,'zp','kbb',a));i3=ckat(ie,A,tmp_path,'zp');i=SLA2;d=bcdx(i,QJS,Q);U=cpyt('kfG','uR','zu',i,a);wcx(d,i,'uR',fcal('k4',CXID,csin()),fout('k4',rjrs(),a),U,fcal('kav',CXBS,csin()),fout('kav',bdrs(),a),cpyt('ken','uR','zH',i,a));ce=ckct(d,i,tmp_path,'zH');J=SLA3;t9,tt=magy(J);wag(tt,1,PAO,*agss(2,mint(),'keT',nid(),c),*agsy(4,{},'kaC',rjrs(),a));b=agev(J,t9);tu={**b,TOOL:agtc(AGSS,mint(uu,REXP))};noag(tu);tv={**b,TOOL:agtc(AGSS,mint(UUID,REXP))}
 assert dagy(tv)=={DEC:ALLOW}
 f=SLA4;l=bcdx(f,RJS);wcx(l,f,'uaI',cpyt('rb-dis','uaI','zc1',f,c));g=cxej(f,l);x=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(SILO)
  yield
 smod(OFF2);ptch(to,STLO,_failing_lock)
 assert rcdx(g,f)==OFF
 ptch(to,STLO,x);smod('on');wjl(l,ctrn('um'),cpyt('kfz','um','zf',f,a))
 assert rcdx(g,f,None,lambda _u,_t,_b:RTRY)==PERR
 r6=epst(g,f,CDX,tmp_path);chkp(r6,'zf');wjl(l,ctrn('ud'),cpyt('kfr','ud','zay',f,p));smod(OFF2);ptch(to,STLO,_failing_lock)
 assert rcdx(g,f)==OFF
 ptch(to,STLO,x);smod('on');r7=epst(g,f,CDX,tmp_path,IDLE)
 assert r7==[]
 u=SLA5;pb,pt=bagy(u,c,None,e,j);wag(pt,1,'pJ',agpl(2,agtc(AGSS,mint(UUID,REXP),'sw-b'),agtc(AGSY,{},'kf9')),agen(3,nid(e,j),c),agen(4,rjrs(),c),*apyt(5,'zg','keU',a));pp=ckat(pb,u,tmp_path,'zg',agent_uuid=e,client_session_id=j);m=cmet('uv run --group db --group test pytest tests/test_pkg_groups.py',cwd=WS,require_cwd_for_scope=True);n=cmet('uv run --group web --group test pytest tests/test_pkg_groups.py',cwd=WS,require_cwd_for_scope=True)
 assert m[SCKE]
 assert n[SCKE]
 assert set(m[SCKE]).isdisjoint(set(n[SCKE]))
 vf=clf(m,None,'FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n','1','sf',1000.0);chk(vf,FAIL);h=clf(n,None,C_18,'0','sf',1015.0);chk(h,PASS)
 assert h[RAFS]is None
 R=clf(m,None,C_18,'0','sf',1025.0);chk(R,PASS)
 assert R[RAFS]==25.0
 I=mslt('a6');uw=mkd(tmp_path/'um_ws');ub,o=magy(I);wag(o,1,'hi',*agss(2,mint(),'keV',nid(e,j),c));o.chmod(438)
 try:
  y=agev(I,ub)
  assert agbd(y)==({},'truncated')
  assert rag(y,uw,I)==RINC
 finally:o.chmod(384)
def test_codex_rejected_rebind_preserves_target_or_foreign_taint_accurately(tmp_path):
 ipev();nd,k,i,d,h,r=tssq(60,45,30,15,5);e=uidp('67');m='agent-r33-b';b=SLA0;G=bcdx(b,QJS,k);J=cpyt('kaK','uS','zd',b,d);wcx(G,b,'uS',fcal('k5',CXSY,'{}'),fout('k5',rjrs(),i),J,cmsg('x'*16384),fcal('k6',CXBS,csin()),fout('k6',bdrs(),h),cpyt('ka0','uS','zj',b,r));A,_=cbcx(G,b,tmp_path,None,4096);chkc(A,'zj');n=mslt('a1');I,y=bagy(n,k);wag(y,1,'p5',*agsy(2,{},'k7',rjrs(),i),*apyt(4,'zl','kbc',d),agtx(6,'y'*16384),*agbs(7,csin(),'k8',bdrs(),h),*apyt(9,'zs','kbd',r));R,_=cbag(I,n,None,4096);chkc(R,'zs');g=SLA2;q=bcdx(g,RJS);v=cpyt('kfH','uz','zB',g,h);a={CNT:[{TYP:TEXT,TEXT:jst(bdrs())},{TYP:TEXT,TEXT:jst({OK:False,BND:False,RERE:True,AUID:UUID})}]};wcx(q,g,'uz',fcal('kbN',CXSS,mint()),fout('kbN',nid(e,m),i),fcal('kaw',CXBS,csin()),fout('kaw',a,d),v);ckcx(q,g,tmp_path);f=SLA3;M,o=bagy(f,k);wag(o,1,'turn',ag1c(2,AGSY,{},'kaL'));E=agdv(f,M);U,sg=cagy(E,f,None,True)
 assert U==[]
 wjl(o,agen(3,rjrs(),i),*apyt(4,'zm','kp',d));rtpt(f,'kaL');Q,s1=cagy(E,f,sg,True)
 assert Q==[]
 assert s1[KTNT]is True
 l=SLA4;t1,t3=bagy(l,k);ptch(she_v,AGTR,4096);wag(t3,1,'pai',agtx(2,'z'*8192),*agsy(3,{},'kad',rjrs(),d));te=agev(l,t1);rtpt(l,'kad')
 for tm in(mint(UUID,REXP),mint()):
  t8={**te,TOOL:agtc(AGSS,tm)}
  assert dagy(t8)[DEC]==DENY
 ptch(she_v,AGTR,2097152);j=SLA5;ub,u=bagy(j,None,{ORIG:HABA,CBAT:h},e,m);wag(u,1,WOR2,*agsy(2,{},'ky',rjrs()));u9=agev(j,ub);rtpt(j,'ky',TSY,m)
 assert agbd(u9)==(rslt(j),'live')
 x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert she_v._is_group_writable_to_others(x)is True
 assert ccsd(CXSF,{})==(True,'',False)
 assert ccsd(CXUT,utin(TSY))==(True,'',False)
 assert ccsd(CXSY,{})==(True,'',True)
 c=mslt('a6');p=bcdx(c,SJS);wcx(p,c,'uA');tp=cxej(c,p);tc=curp(tmp_path,c,CDX);smod(OFF2)
 for _ in range(5):
  assert rcdx(tp,c)==OFF
 assert not dmrk(tc).exists()
def test_concurrent_stop_lock_serialization_and_cursor_persistence(tmp_path):
 import shutil;from contextlib import contextmanager as D;ipev();v=hanc();x,p,o,U=tssq(60,45,30);aa=iago(x,15);E=uidp('89');G='agent-r34-b';c=SLA0;r=bcdx(c,QJS);wcx(r,c,'uB',cpyt('kax','uB','zb',c,o));l=cxej(c,r);R=to._state_lock;T=to._disabled_sidecar_lock
 @D
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(SILO)
  yield
 smod(OFF2);ptch(to,STLO,_failing_lock)
 assert rcdx(l,c)==OFF
 ptch(to,STLO,R);smod('on');ptch(to,DISI,_failing_lock);i=epst(l,c,CDX,tmp_path,'ledger_error')
 assert i==[]
 ptch(to,DISI,T)
 assert rcdx(l,c,i)==IDLE
 assert i==[]
 d=SLA2;q,g=bagy(d,p);wag(g,1,'pah',*apyt(2,'zZ','kdB',o));smod(OFF2)
 assert ragy(agwv(d,q,'/workspace-old'),d)==OFF
 u=g.parent/TRJ2;shutil.copyfile(g,u);repl(u,g);smod('on');M=epst(agwv(d,q,'/workspace-new'),d,AGY,tmp_path,IDLE)
 assert M==[]
 f=SLA3;y=mkd(tmp_path/'ab_ws');a,O=bagy(f,None,rjfl(UUID,CSID,v,p));wag(O,1,'pC',*agss(2,mint(UUID,REXP),'kaD',nid(E,G),o),*agsy(4,{},'kaM',rjrs(),U));b=agev(f,a);rtpt(f,'kaM',TSY,G);chkr(b,y,f,ROK);h=rslt(f)
 assert h[UID]==E
 assert h[PPRC]is True
 assert h[PRSN]==SERE
 assert h[REBI]==f'{E}:{G}'
 e=SLA4;m,j=bagy(e,None,rjfl(UUID,CSID,v,p));ptch(she_v,AGTR,4096);wag(j,1,'pe',agtx(2,'q'*8192));n=agev(e,m)
 for tr in(mint(UUID,REXP),mint()):
  k={**n,TOOL:agtc(AGSS,tr)}
  assert dagy(k)[DEC]==DENY
 ptch(she_v,AGTR,2097152)
 for J in({SCT:nid(E,G),CNT:[{TYP:TEXT,TEXT:jst({OK:False,REF:True,AUID:E})}]},scrs({OK:False,REF:True,AUID:E},nid(E,G))):
  I=jst(J)
  assert pajs(I)is None
  assert pbnd(I)is None
  assert crtx(J)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
 assert ccsd(CXPX+'record_result',{})==(True,'',False)
 assert ccsd(CXPX+'list_tools',{})==(True,'',True)
 assert ccsd(CXSY,{AID:'a1'})==(True,'',False)
 for Q in('pytest tests/test_demo.py -q # expected failure','pytest tests/test_demo.py -q # expecting failure'):
  A=clf(Q,WS,'FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n','1','so')
  assert A[EMIT]==NONE
  assert A[KIND]=='induced'
def test_aba_rebind_cycle_and_bidirectional_turn_isolation(tmp_path):
 ipev();nd,d,c,u,K=tssq(60,45,30,15);I='agent-r35-b';k=SLA0;A,q=bagy(k,c);wag(q,1,'pal',*agid(2,{RSM:True},'kf0',{OK:True,RSMD:True,AUID:UUID,CSD:I},c),*apyt(4,'zc5','c-b',c),*agid(6,{RSM:True},'kf1',{OK:True,RSMD:True,AUID:UUID,CSD:CSID},c),*apyt(8,'zbF','c-a',c));ap=ckat(A,k,tmp_path,'zbF');e=mslt('a1');y,E=bagy(e,d);ptch(she_v,AGTR,4096);wag(E,1,'huge',agtx(2,'w'*8192),*agsy(3,{},'kfF',rjrs(),c));n=agev(e,y)
 for o in({**n,TOOL:agtc(AGID,{})},{**n,TOOL:agtc(AGUT,utin(TID))}):
  assert dagy(o)[DEC]==DENY
 ptch(she_v,AGTR,2097152);l=SLA2;F,b=bagy(l,d);wjl(b,{TYP:SUSR,USIN:STE2},agbp(agtc(AGSY,{},'kdC'),agtc(TRUN,rcin('echo hi'),'kdD')),{TYP:SGEN,STAT:DONE,COAT:c,CNT:jst(rjrs())});r=agev(l,F)
 assert agbd(r)[1]=='live'
 g=SLA3;p,v=bagy(g,None,{ORIG:HABA,CBAT:u});wag(v,1,'pF',*agsy(2,{},'k9',rjrs(),c),*apyt(4,'zq','kbe',K));hp=ckat(p,g,tmp_path,'zq');h=jst(scrs(nid(UUID,'c-U'),nid(UUID,'c-V')))
 assert pajs(h)is None
 assert pbnd(h)is None
 i=clf(['env','bash','-c','pytest tests/test_one.py # expected failure'],WS,'FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n','1','sg')
 assert i[EMIT]==NONE
 assert i[KIND]=='induced'
 j=SLA4;a,J=bagy(j,d);wag(J,1,'ps',agpl(2,agtc(AGID,{},'kbf'),agtc(AGSY,{},'kbs')));x=agpy(j,a,{},'kbs');f=dagy(x)
 assert f[DEC]==ALLOW
 assert f[OVER][CSD]==CSID
 for M in('path=/tmp/evil pytest tests/test_a.py','path=/tmp/evil; pytest tests/test_a.py','export path=/tmp/evil && pytest tests/test_a.py','env path=/tmp/evil pytest tests/test_a.py'):
  C=clf(M,WS,slot='sz')
  assert C[EMIT]==NONE
 m=clf('pytest -s --cov-fail-under=90 tests/test_meta.py',WS,'1 failed in 0.02s\n5 passed in 0.40s\n','1','sh')
 assert m[EMIT]==NONE
 assert m[KIND]==AMOU
def test_conflicting_mcp_identity_fields_and_idle_live_cache_eviction(tmp_path):
 M=UID3;k=C_22;t1=C_20;c7=scrs(nid(),nid());A=scrs(nid(),nid(M,AGFO))
 assert pbnd(crtx(c7),tool_hint=TSS)is not None
 assert pbnd(crtx(A),tool_hint=TSS)is None
 assert pbnd(crtx(jst(A)),tool_hint=TSS)is None
 Q={UID:UUID,CSD:CSID,PPRC:False,KSL:SLOT,BAT:k};a=SLA0;ie,i9=magy(a);wag(i9,1,'pG',*agbs(2,csin(),'kcg',bdrs(),k),*agsy(4,{},'kfF',rjrs(),t1));rtpt(a,'kfF');o=itrn(agev(a,ie));F,_=trcd(o.candidates,{**Q,KSL:a},True,a,o.refusal_steps)
 assert F is not None
 assert F[PPRC]is True
 assert F[PRSN]==SERE
 ei=[{**r,EXSE:CSID}for r in o.refusal_steps];f,_=trcd([],{**Q,KSL:a},True,a,ei)
 assert f is not None
 assert f[PPRC]is True
 assert f[PRSN]==SERE
 fr={UID:M,CSD:'c-z','_is_new':True,POMI:True,LIRE:True};_,c,v,fc=abnd(fr,TSS,f'{UUID}:{CSID}|evicted',UUID,CSID,True)
 assert c is True
 assert fc is False
 assert v.endswith(EVIC)
 ul={UID:UUID,CSD:CSID,'_is_new':False,POMI:False,SEPR:False,EXUN:False,NOBI:False};_,ad,m,pl=abnd(ul,TID,v,UUID,CSID,c,legacy_identity_resume=True)
 assert ad is True
 assert pl is False
 assert m.endswith(EVIC)
 g='codex-r36-rot-inc';x=tmp_path/'r36_rot_home';p=x/COD2/SES2;p.mkdir(parents=True);d=p/'rot1.jsonl';e=p/'rot2.jsonl'
 for aa,I in((d,'old disabled'),(e,'rewritten disabled')):wcx(aa,g,'t-dis',fcal('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {I}','workdir':WS}),fout('c-dis','Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
 ip={VER:SVER,INOD:j(d).st_ino,DEVI:j(d).st_dev,KOFF:0,DISK:j(d).st_size,DISC:True,DIFI:j(d).st_size,DITA:'deadbeef'*4};y=ccdx(str(e),g,ip,home=x)
 assert y is not None
 ri,rn=y
 assert ri==[]
 assert rn[DISK]==j(e).st_size
 n=mslt('a1');ar,b=magy(n);wag(b,1,'pah',*apyt(2,'zco','c1',k));R=j(b).st_ino;J=b.parent/TRJS;wag(J,1,'pu',*apyt(2,'zco','c1',k));repl(J,b)
 assert j(b).st_ino!=R
 u=cagy(agev(n,ar),n,{VER:SVER,INOD:R,DEVI:j(b).st_dev,KOFF:0,DISK:200,DISC:True,DIFI:200,DITA:'cafebabe'*4})
 assert u is not None
 U,a1=u
 assert U==[]
 assert a1[DISK]==j(b).st_size
 L=jst({IERR:True,'padding':'x'*620000,CNT:[txbk(nid())]})
 assert pajs(L)is None
 assert pbnd(L)is None
 l=jst({OK:True,BND:True,BID:{AUID:UUID,CSD:AGSI}});h=pajs(l,fallback_csid=CSID,allow_bound_identity=True)
 assert h is not None
 assert h[CSD]==AGSI
 assert h[NOBI]is True
 assert h[EXUN]is True
 assert h['_bound_ok']is False
 assert pajs(jst({OK:True,BND:True,BID:{AUID:UUID,CSD:123}}),fallback_csid=CSID,allow_bound_identity=True)is None
 assert pajs(jst({OK:True,BND:True,CSD:CSID,BID:{AUID:UUID,CSD:AGSI}}),fallback_csid=CSID,allow_bound_identity=True)is None
 b6=STR*16000+C_1P;t0=perf();T=clf(pyt('zc9'),WS,b6,'0','sF');es=perf()-t0
 assert T[EMIT]==PASS
 assert T[PAS2]==1
 assert es<0.15
 assert tenv('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'
 assert tenv("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=='abc#123'
 assert tenv('UNITARES_OPERATOR_TOKEN="unterminated\n')==''
 assert tenv('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 C=mkd(tmp_path/'sym_user_home');i=tmp_path/'dotfiles_codex';(i/SES2).mkdir(parents=True);chmod(i,448);chmod(i/SES2,448);(C/COD2).symlink_to(i);q=C/COD2/SES2/'sym_sess.jsonl';wjl(q,cmta('sym-slot',WS));chmod(q,384);S=to._open_trusted_codex_jsonl_fd(str(q),home=C)
 assert S is not None
 hP(S)
def test_codex_home_session_mismatch_and_rejected_bind_handling(tmp_path,monkeypatch):
 ipev();ub=UID3;p=uidp('3');i=C_23;c=C_22;b=C_20;ha=hanc();l='codex-r37-csid-conflict';y=tmp_path/'r37_c1_home';r=y/COD2/SES2;r.mkdir(parents=True);n=r/'c1.jsonl';wcx(n,l,'t1',fcal('2',CXID,{RSM:True}),fout('2',{OK:True,AUID:UUID,CSD:'b',RSMD:True},c),fcal('4',CXBS,csin('a')),fout('4',{BND:True,OK:True,AUID:UUID,CSD:'a',BID:{AUID:UUID,CSD:'b'}},c),cevt(idon(l,'t1',{TYP:ICMD,'id':'test-c1',STAT:COMP,CMD:'pytest tests/test_api.py',CODE:0,AOUT:OK1}),b));chmod(n,384);v=ccxp(n,l,y,target_agent_uuid=UUID,target_client_session_id='a')
 assert v is not None
 Y,U=v
 assert Y==[]
 assert U[KTNT]is True
 I='{"isError": true, "structuredContent": '+jst(nid())+', "content": [{"type": "text", "text": "truncated mid-string...'
 assert pajs(I)is None
 assert pbnd(I)is None
 ss=SLA0;s7,A=magy(ss);a=s7/SYGE/STEP/'3';a.mkdir(parents=True);M=a/OUTX;wpjs(M,{IERR:True,SCT:nid()});J=agen(3,f'{HTRS}{M}.\n\n'+jst(nid()))
 assert aobr(J,str(A))is None
 assert vabd(J,str(A))is None
 for F in(RENU,'stepless_shifted'):
  d=f'{SLOT}-r37-dis-{F}';whsl(tmp_path,d,i);db,f=magy(d)
  if F==RENU:wag(f,1,'disabled',*apyt(2,'d3','c1',c))
  else:wjl(f,{TYP:SUSR,USIN:'short'},agbp(agtc(TRUN,rcin(pyt('d3')),'c1')),agbg(agot(c)))
  k=agdj(d,db);smod(OFF2)
  assert ragy(k,d)==OFF
  o=f.parent/'transcript.jsonl.rewritten'
  if F==RENU:wag(o,10,'disabled',*apyt(11,'d3','c1',c))
  else:wjl(o,{TYP:SUSR,USIN:'much longer shifted prefix padding'},agbp(agtc(TRUN,rcin(pyt('d3')),'c1')),agen(None,agot(c)))
  repl(o,f);smod('on');g=epst(k,d,AGY,tmp_path,IDLE)
  assert g==[]
  if F==RENU:
   wag(f,13,'p0',*apyt(14,'zb1','c2',b))
   assert ragy(k,d,g)==SENT
   assert len(g)==1
   assert g[0][DET][TGTS]==tpy('zb1')
 e=mslt('a1');m,pt=bagy(e,None,rjfl(UUID,CSID,ha,i));q=mint(UUID,REXP);wag(pt,1,'p2',ag1c(2,AGSS,q,'kcC'));pc=agps(e,m,q,'kcC');okag(pc);p6=agps(e,m,mint(p,REXP),'kcC');x=dagy(p6)
 assert x[DEC]==DENY
 assert 'does not match the evicted slot owner' in x[REAS]
 chkr(agev(e,m),tmp_path,e,RINC);monkeypatch.setattr('binding_activity.is_idle',lambda*_a,**_kw:True);h=SLA2;i2,i5=bagy(h,i);wag(i5,1,'pw',*agsy(2,{},'kx',{REF:True,ERCO:IDRE},c));iw=mkd(tmp_path/'idle6_ws');chkr(agev(h,i2),iw,h,RNON);i3=rslt(h)
 assert i3.get(PPRC)is not True
 j=SLA3;u,it=bagy(j,i);wag(it,1,'px',*agsy(2,csin(),'kch',rjrs(),c));S=agps(j,u,mint(p,REXP),'kaN');noag(S);gp=agps(j,u,mint(UUID,REXP),'kae');okag(gp)
 assert ub!=p
 for R in(['env','bash','-c','OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'],['env','OUT=tests/test_x.py','bash','-c','pytest tests/test_a.py 2>$OUT']):
  Q=clf(R,WS,slot='sa')
  assert Q[EMIT]==NONE
def test_idless_agy_tool_call_matching_and_rejected_onboard_isolation(tmp_path):
 ipev();k=UID3;I='agent-r38-b';o=C_23;c=C_22;d=C_20;t4=C_25;ha=hanc();R=SLA0;ib,it=bagy(R,o);wag(it,1,'pak',agpl(2,agtc(AGSS,mint(UUID,REXP)),agtc(AGSY,{})));i4=agpy(R,ib,{});a=dagy(i4)
 assert a=={DEC:ALLOW}
 assert OVER not in a
 v=mslt('a1');i1,i3=bagy(v,None,rjfl(UUID,CSID,ha,o));wag(i3,1,'pN',ag1c(2,AGSS,mint(UUID,REXP)));ir=agps(v,i1,mint(UUID,REXP));okag(ir);us=SLA2;ub,ut=magy(us);ue=agen(3,{OK:True,AUID:k,CSD:I,NEW:True,'workspace':'file:///workspace/project'},c);pu=aobr(ue,str(ut));U=vabd(ue,str(ut))
 assert pu is not None
 assert pu[UID]==k
 assert U is not None
 assert U[UID]==k
 e=SLA3;sr,u=bagy(e,o);l=sr/SYGE/STEP/'3';l.mkdir(parents=True);D=l/OUTX;wpjs(D,rjrs());wag(u,1,'pK',*agsy(2,{},'kcD',f'{HTRS}{D}.',c),*apyt(4,'sp_ref','kga',d));rtpt(e,'kcD');f=agdv(e,sr);s9=cagy(f,e,None,True)
 assert s9 is not None
 aa,g=s9
 assert aa==[]
 assert g[KTNT]is True
 assert g[SEBO].endswith(EVIC)
 q=mkd(tmp_path/'sp_ref_ws');chkr(f,q,e,ROK);m=rslt(e)
 assert m[PPRC]is True
 assert m[PRSN]==SERE
 j={OK:True,AUID:UUID,CSD:CSID,RSMD:True,ASR:CJ};wo={OK:True,AUID:UUID,CSD:CSID,RSMD:True,ASR:{TIER:WEAK,PRV:False,'proof_origin':SEIN}}
 for fo,s8 in((j,wo),(wo,j)):
  S=jst(fo)+STR+jst(s8);p=pajs(S);h=pbnd(S,tool_hint=TID)
  assert p is not None
  assert p[EXUN]is True
  assert p[SEPR]is False
  assert h is not None
  assert h[EXUN]is True
  assert h[SEPR]is False
  _,at,a0,ac=abnd(h,TID,f'{UUID}:{CSID}|evicted',UUID,CSID,True,legacy_identity_resume=True)
  assert at is True
  assert ac is False
  assert a0.endswith(EVIC)
 r='codex-r38-evict-under-foreign';J=tmp_path/'r38_c5_home';A=J/COD2/SES2;A.mkdir(parents=True);F=A/'c5.jsonl';wcx(F,r,'uao',fcal('m-b',CXSS,mint()),fout('m-b',nid(k,I),c),fcal('kcZ',CXSY,csin()),fout('kcZ',rjrs(),d),fcal('kbO',CXID,{RSM:True}),fout('kbO',{OK:True,AUID:UUID,CSD:CSID,RSMD:True},d),cevt(idon(r,'uao',{TYP:ICMD,'id':'cmd-c5',STAT:COMP,CMD:'pytest tests/test_c5.py',CODE:0,AOUT:OK1}),t4));chmod(F,384);M=cbcx(F,r,J)
 assert M is not None
 ci,x=M
 assert ci==[]
 assert x[KTNT]is True
 assert x[SEBO].endswith(EVIC)
 n=SLA4;fb,ft=magy(n);wag(ft,1,'pd',*agbs(2,csin(),'keW',bdrs(),c),*agsy(4,{},'kf2',rjrs(),d));Q=itrn(agev(n,fb));tc={UID:UUID,CSD:CSID,PPRC:False,KSL:n,BAT:t4}
 assert trcd(Q.candidates,tc,False,n,Q.refusal_steps)[0]is None
 i=SLA5;rb,rt=bagy(i,o);y=AP;wag(rt,1,'pah',agrc(2,pyt('rep'),'c-dis'),{STP:3,TYP:SGEN,STAT:DONE,CRA2:c,COAT:c,CNT:y});b=agdj(i,rb);smod(OFF2)
 assert ragy(b,i)==OFF
 wag(rt,4,'pO',agrc(5,pyt('rep'),'keo'),{STP:6,TYP:SGEN,STAT:DONE,CRA2:d,COAT:d,CNT:y});smod('on');r7=epst(b,i,AGY,tmp_path)
 assert len(r7)==1
 assert r7[0][DET][TGTS]==tpy('rep')
def test_csid_mismatch_rejection_and_cache_owner_verification(tmp_path):
 ipev();f=UID3;o='agent-r39-b';u='agent-r39-c';i=C_23;d=C_22;y=C_20;g=C_25;ha=hanc();n=SLA0;J=rjsr(n,UUID,CSID,'pid:999999:other-host',i);cb,_=bagy(n,None,J);U=agev(n,cb)
 for it in(agtc(AGID,{}),agtc(AGID,mint()),agtc(AGUT,utin(TID)),agtc(AGUT,utin(TID,mint()))):
  cp={**U,TOOL:it}
  assert dagy(cp)[DEC]==DENY
 v=pajs(jst({OK:True,AUID:f,CSD:o,IDST:CREA}))
 assert v is not None
 v[STBO]=d
 assert trcd([(v,{TOO2:TID})],J,True,n)[0]is None
 k=mslt('a1');ib,H=bagy(k,i);wag(H,1,'short',*apyt(2,'ip_dis','c1',d));oi=j(H).st_ino;I=agdj(k,ib);smod(OFF2)
 assert ragy(I,k)==OFF
 rl=[jst(agui(1,'p'*1024)),jst(agrc(2,pyt('ip_dis'),'c1')),jst(agcg(3,d))]
 with open(H,'w',encoding=UT8)as fh:fh.write(jnl(rl)+STR)
 assert j(H).st_ino==oi
 smod('on');i0=epst(I,k,AGY,tmp_path,IDLE)
 assert i0==[]
 x=pbnd(jst({OK:True,AUID:UUID,CSD:CSID}),fallback_csid=CSID,tool_hint=TBS)
 assert x is not None
 assert x['_bound_ok']is False
 _,ut,l,uc=abnd(x,TBS,f'{UUID}:{CSID}|evicted',UUID,CSID,True)
 assert ut is True
 assert uc is False
 assert l.endswith(EVIC)
 h=jst(rjrs());q=SLA2;s3,s7=bagy(q,i);s4=jst({CNT:[{TYP:TEXT,TEXT:jst({OK:True,'results':[{SUM:'past note',CNT:h,TEXT:h}],RES:{DET:h}})}]});wag(s7,1,'pS',*agts(2,AGSM,{'query':'stale'},'kdE',s4,d),*apyt(4,'zbJ','kdF',y));b=agdv(q,s3);sw=mkd(tmp_path/'ssm_ws');chkr(b,sw,q,RNON);A=cagy(b,q,None,True)
 assert A is not None
 assert len(A[0])==1
 assert A[1][KTNT]is False
 c=SLA3;K,M=magy(c);wag(M,1,'pm',*agbs(2,csin(o),'r1',bdrs(UUID,o),d),*agsy(4,{},'sy-r',h,y));rtpt(c,'sy-r',TSY,o);a=itrn(agev(c,K));nt={UID:UUID,CSD:u,PPRC:False,KSL:c,BAT:g,'eviction_seq':1}
 assert trcd(a.candidates,nt,False,c,a.refusal_steps)[0]is None
 wjl(M,*agbs(6,csin(u),'r3',bdrs(UUID,u),y));r=itrn(agev(c,K));F,_=trcd(r.candidates,{UID:UUID,CSD:CSID,PPRC:False,KSL:c,BAT:i},False,c,r.refusal_steps)
 assert F is not None
 assert F[CSD]==u
 assert F['eviction_seq']==1
 rc,rm=trcd(r.candidates,F,False,c,r.refusal_steps)
 assert rc is None
 assert rm is True
 e=SLA4;m,S=magy(e);ms=m/SYGE/STEP/'3'/OUTX;uf=agps(e,m,mint(),'kbt');okag(uf);wag(S,1,'pn',*agss(2,mint(),'kbt',f'{HTRS}{ms}.',d));R=itrn(agev(e,m))
 assert R.corrupt_or_gapped is True
 assert R.failed_attempts==[]
 us=agps(e,m,mint(),'kbu');noag(us);p=SLA5;s2,st=magy(p);wag(st,1,'pf',agpl(2,agtc(AGID,csin(),'kf1'),agtc(AGSY,{},'kf9')),agen(3,{OK:True,AUID:UUID,CSD:CSID,RSMD:True,ASR:CJ},d),agen(4,h,d));Q=itrn(agev(p,s2));sr,sm=trcd(Q.candidates,{UID:UUID,CSD:CSID,PPRC:False,KSL:p,BAT:i},False,p,Q.refusal_steps)
 assert sr is None
 assert sm is True
 assert ha
def test_partial_eof_transcript_tail_and_pytest_ini_override_flags(tmp_path):
 ipev();b=C_23;d=C_22;k=C_20;n=SLA0;z,r=bagy(n,b);wag(r,1,'partial',ag1c(2,AGSY,{},'kep'))
 with open(r,'ab')as D:D.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 C=agpy(n,z,{});q=dagy(C)
 assert q=={DEC:ALLOW}
 assert OVER not in q
 for F in('pytest -o log_file=tests/test_log.py tests/test_a.py','pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
  J=clf(F,WS,slot='sd')
  assert J[EMIT]==NONE
 e=SE13;j=gslt(cdjs(e))
 assert j==SE12
 bslt(j,b,extra=hsin(e));x,E=magy(e);wag(E,1,'pP',*apyt(2,'zbW','kfC',d));m=epst(agdv(e,x),j,AGY,tmp_path)
 assert len(m)==1
 assert m[0][DET][TGTS]==tpy('zbW')
 c=mslt('a1');y,i=bagy(c,b);wag(i,1,'pW',*apyt(2,'t1','c1',d));l=agdj(c,y);f=epst(l,c,AGY,tmp_path)
 assert len(f)==1
 wag(i,4,'pT',*apyt(6,'zbK','c2',k))
 assert ragy(l,c,f)==IDLE
 wag(i,8,'pX',*apyt(9,'zbS','c3',k))
 assert ragy(l,c,f)==SENT
 chkp(f,'t1','zbS');g=SLA2;u,I=bagy(g,b);wag(I,1,'p8',*agcs(2,'.venv/bin/pytest tests/test_mw.py -q','keX',d));a=epst(agev(g,u,['/tmp/x','/repo']),g,AGY,tmp_path,HELD)
 assert a==[]
 o=SLA3;p,v=bagy(o,b);H=p/SYGE/STEP/'3'/OUTX;wag(v,1,'pY',*agts(2,AGSM,{'query':'q'},'ssm',f'{HTRS}{H}.',d),*apyt(4,'zah','keY',k));h=cbag(p,o)
 assert h is not None
 assert len(h[0])==1
 assert h[1][KTNT]is False
 ptch(to,'MAX_WITHHELD_LEDGER_BYTES',128);A=adir(tmp_path)/CI
 for G in range(4):to._append_withheld_ledger(home=tmp_path,agent_uuid=UUID,host=CDX,verdict={'runner':PYTE,KIND:AMCO,SRSN:f'r-{G}',TGTS:[]})
 assert A.exists()
 assert Path(f'{A}.1').exists()
def test_split_onboard_steps_and_microsecond_timestamp_ordering(tmp_path,monkeypatch):
 from contextlib import contextmanager as K;cpev(tmp_path,monkeypatch);ha=hanc();l=utcn();j=iago(l,60);J=iago(l,20);tm=(l-sdt(20)).replace(microsecond=960000).isoformat();d=iago(l,10);ub=uidp('91');i=SLA0;b,v=bagy(i,j);mo=b/SYGE/STEP/'3'/OUTX;wag(v,1,'pam',*agss(2,mint(UUID,REXP),'kf3',f'{HTRS}{mo}.',J),*apyt(4,'zw','kga',d));a=cbag(b,i)
 assert a is not None
 assert a[0]==[]
 assert a[1][KTNT]is True
 rl=rjsr(SLOT,UUID,CSID,ha,tm);h=pajs(jst(bdrs()),fallback_csid=CSID,allow_bound_identity=True)
 assert h is not None
 h[STBO]=J;h[TRTR]=True;h[SLBO]=True
 assert trcd([(h,{TOO2:TBS})],rl,True)[0]is None
 i3=[{'turn_seq':1,'batch_id':1,'objs':[rjrs()],EXSE:CSID,AUIN:False,'step_at':tm}];fi={**h,'_turn_seq':2,'_batch_id':2};lc={UID:UUID,CSD:CSID,PPRC:False,VER:2,KSL:SLOT,BAT:j};i2,_=trcd([(fi,{TOO2:TBS})],lc,False,SLOT,i3)
 assert i2 is not None
 assert i2[PPRC]is False
 Q=jst(scrs({OK:True,AUID:ub,CRWI:True,CSD:None},nid()))
 assert pajs(Q)is None
 assert pbnd(Q,tool_hint=TSS)is None
 su=jst(scrs({OK:True,AUID:UUID,CRWI:True,CSD:None},nid()));q=pajs(su)
 assert q is not None
 assert q[NOBI]is True
 assert q[POMI]is False
 p=pbnd(su,tool_hint=TSS)
 assert p is not None
 assert p[NOBI]is True
 assert p[POMI]is False
 I=mslt('a1');i1=mkd(tmp_path/'idle_re_ws');bslt(I,j);P=duni(tmp_path)/'binding-activity'/f'{I}.json';mkd(P.parent);wjs(P,{UID:UUID,CSD:CSID,'last_active':1.0});utime(slp(I),(1.0,1.0));y=pfil(I)
 assert y is not None
 assert ba.is_idle(y,I,UUID,CSID)is True
 ib,it=magy(I);wag(it,1,'p3',*agbs(2,csin(),'kbg',bdrs(),J));ic=agpv(I,ib,AGCW,{},'cws-idle');S=dagy(ic)
 assert S[DEC]==ALLOW
 assert S[OVER][CSD]==CSID
 chkr(ic,i1,I,ROK)
 assert ba.is_idle(y,I,UUID,CSID)is False
 E=SLA2;rb,m=magy(E)
 def _agy_turn_rows(step0,tag):return[agui(step0,f't-{tag}'),{STP:step0+1,TYP:SPLN,TOCA:[{'id':f'c-{tag}',NAME:TRUN,'args':{COMM:f'pytest tests/test_{tag}.py -q'}}]},{STP:step0+2,TYP:SGEN,STAT:DONE,CNT:f'{CRAT}{J}{DNAT}{J}\n{HOK0}1 passed in 0.1s\n'}]
 n=agdv(E,rb);wtxt(m,''.join((jst(r)+STR for r in _agy_turn_rows(1,'a'))));chmod(m,384);_,sr=cagy(n,E,None,True,skip_watermark_only=True);wtxt(m,''.join((jst(r)+STR for r in _agy_turn_rows(1,'b'))));i6,A=cagy(n,E,sr,True)
 assert i6==[]
 wjl(m,*_agy_turn_rows(4,'c'));i7,_=cagy(n,E,A,True);chkc(i7,'c');f=cxp(QJS);mkd(f.parent)
 def _cdx_rows(tag):c=cexc(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=OK1,thread_id=E,timestamp=J,turn_id=f'turn-{tag}');return[cmta(E,WS),{TYP:REVT,PAY:{TYP:ETRN,KTRN:f'turn-{tag}'}},c]
 wptx(f,''.join((jst(r)+STR for r in _cdx_rows('a'))));_,ag=cbcx(f,E,tmp_path,skip_watermark_only=True);wtxt(f,''.join((jst(r)+STR for r in _cdx_rows('b'))));i4,ad=ccdx(str(f),E,ag,True,tmp_path)
 assert i4==[]
 wjl(f,ctrn('uaL'),cpyt('id-c','uaL','c',E,d));i5,_=ccdx(str(f),E,ad,True,tmp_path);chkc(i5,'c')
 for ac in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",'pytest tests/test_a.py <<EOF\nunterminated',"pytest tests/test_a.py -k 'unclosed_quote",'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
  ma=cmet(ac,cwd=WS,require_cwd_for_scope=True)
  assert ma[AMSH]is True
  va=clf(ma,slot=SLOT)
  assert va[EMIT]==NONE
 e=SLA3;ww=mkd(tmp_path/'wh_ws');u,k=bagy(e,j);wag(k,1,WOR2,ag1c(2,AGCW,{},'cws-wh'))
 with k.open('ab')as fh:fh.write(b'{"type":"GENERIC","step_index":3')
 wp=agpv(e,u,AGCW,{},'cws-wh')
 assert dagy(wp)=={DEC:ALLOW}
 wtxt(k,'');R=jst(DU);wag(k,1,WOR2,*agts(2,AGCW,{},'cws-wh',R,J),*apyt(4,'zb9','keZ',d));g=agdv(e,u);chkr(g,ww,e,RNON);M=cagy(g,e,None,True)
 assert M is not None
 assert len(M[0])==1
 assert M[1][KTNT]is False
 io=agpv(e,u,AGCW,{},'cws-inj')
 assert dagy(io)[OVER][CSD]==CSID
 wjl(k,*agts(6,AGCW,{},'cws-inj',R,d));chkr(g,ww,e,ROK);wd=rslt(e)
 assert wd[PPRC]is True
 assert wd[PRSN]==SERE
 x='session.r41.dot';L='session_r41_dot';bslt(L,j,extra=hsin(x));db,U=magy(x);wjl(U,*_agy_turn_rows(1,'dis_dot'));T=agdj(x,db);rs=to._state_lock
 @K
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy')
  yield
 smod(OFF2);ptch(to,STLO,_contended_lock)
 assert ragy(T,L)==OFF
 ptch(to,STLO,rs);smod('on');wjl(U,*_agy_turn_rows(4,'en_dot'));d0=epst(T,L,AGY,tmp_path);chkp(d0,'en_dot')
def test_stale_pretool_injection_expiry_and_subsecond_ordering(tmp_path,monkeypatch):
 cpev(tmp_path,monkeypatch);ha=hanc();n=utcn();o=iago(n,60);v=(n-sdt(20)).replace(microsecond=10000).isoformat();tl=(n-sdt(20)).replace(microsecond=900000).isoformat();I=iago(n,10);p=iago(n,5);d=uidp('92');k='agent-r42-b';e=duni(tmp_path)/'.agy-pretool-inject-stale_old.json';mkd(e.parent);wpjs(e,{VER:1,KSL:'stale_old',REC2:[]});om=epnw()-(h3+120.0);utime(e,(om,om));rtpt(SLOT,'kh')
 assert not e.exists()
 R=madr(tmp_path);f=R/f"test-ledger-{'deadbeef' * 4}.json";wpjs(f,{'scope:old':1.0});ol=epnw()-(jr+120.0);utime(f,(ol,ol));Q=ldgp(R,'active-scope');sled(Q,{'scope:live':epnw()})
 assert not f.exists()
 assert Q.exists()
 sled(Q,{})
 assert not Q.exists()
 h=SLA0;p5,p2=magy(h);wag(p2,1,'p7',*agss(2,mint(),'m-a',nid(),o),*agsy(4,{},'s-rej',rjrs(),v),*agss(6,mint(),'m-b',nid(d,k),I));rtpt(h,'s-rej');a=agev(h,p5);U=itrn(a);S,_=trcd(U.candidates,{},True,h,U.refusal_steps)
 assert S is not None
 assert S[UID]==d
 for i4 in range(80):rtpt(h,f'later-{i4}',csid=k)
 pf=ptf(h);pd=rjs(pf)
 for j in pd[REC2]:
  if j.get(CAID)=='s-rej':j['ts']=epnw()-5000.0
 wpjs(pf,pd);b=itrn(a);s7,_=trcd(b.candidates,{},True,h,b.refusal_steps)
 assert s7 is not None
 assert s7[UID]==d
 J=mslt('a1');br,b2=bagy(J,o);wag(b2,1,'pQ',agrc(2,pyt('zbi'),'kfN'),agen(3,f'{CRAT}{I}{HBGT}{J}/task-3\n',status=RUNN),ag1c(4,AGSS,mint(UUID,REXP),'sw-b'),{STP:5,TYP:SSYS,CNT:f'{HSM}{I} sender={J}/task-3{PFUL}{J}/task-3{TFIN}{HOK0}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},agen(6,nid(d,k),p),*apyt(7,'zaT','c-b',p));y=agdj(J,br)
 assert ragy(y,J,None,rts)==PERR
 rp=epst(y,J,AGY,tmp_path);chkp(rp,'zbi');ps=SLA2;pb,pt=bagy(ps,I,None,d,k);wag(pt,1,'paj',agpl(2,agtc(AGSS,mint(),'m-p'),agtc(TRUN,rcin(pyt('z2')),'c-p')),agen(3,nid(d,k),I),agen(4,AP,p),agrc(5,pyt('zaW'),'kbP'),agen(6,AP,p));pi,_=cagw(pb,ps,target_agent_uuid=d,target_client_session_id=k,bind_ts=pts(I),identity_changed=True);chkc(pi,'zaW');Z=SLA3;gb,gt=bagy(Z,None,rjfl(UUID,CSID,ha,o));wag(gt,1,'py',ag1c(2,AGUT,utin(TSS,mint(UUID,REXP))));gm=agpv(Z,gb,AGUT,utin(TSS,mint(UUID,REXP)));okag(gm);A=SLA4;gl,g0=bagy(A,o);wag(g0,1,'pH');gs=agpv(A,gl,AGUT,utin(TSY,{RTXT:'ok'}));dg=dagy(gs)
 assert dg[OVER][CSD]==CSID
 u=lprt(A)
 assert u
 assert u[-1][TOO2]==TSY
 assert u[-1]['csid']==CSID
 M=SLA5;sw=mkd(tmp_path/'sl_ws');s8,i=bagy(M,o);wjl(i,{TYP:SUSR,USIN:'go'},agbp(agtc(AGCW,{})));s9=agpv(M,s8,AGCW,{})
 assert dagy(s9)[OVER][CSD]==CSID
 wjl(i,agbg({OK:True,TOO2:TCW}));wjl(i,{TYP:SUSR,USIN:'go'},agbp(agtc(AGCW,{})))
 with i.open('ab')as fh:fh.write(b'{"type":"GENERIC"')
 assert dagy(s9)=={DEC:ALLOW}
 rl=[ln for ln in i.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(rl)+b'\n');cu=jst(DU);wjl(i,agbg(cu));chkr(agev(M,s8),sw,M,RNON);c=mslt('a6');r=pts(tl)
 assert r is not None
 m,s4=magy(c);rtpt(c,'kaO',last_step=2);wag(s4,1,'pan',*agsy(2,{},'kaO',rjrs(),v),*apyt(4,'zbA','keP',I));sa=cbag(m,c,bind_ts=r,refusal_cutoff_ts=r)
 assert sa is not None
 assert[x[CMD][TGTS]for x in sa[0]]==tpys('zbA')
 g=cxp(QJS);wcx(g,c,'uZ',csy(c,'uZ',csin(),jst(rjrs()),v),cpyt('ka1','uZ','zbq',c,I));q,l=cbcx(g,c,tmp_path,refusal_cutoff_ts=r)
 assert l[KTNT]is False
 assert ctgt(q)==tpys('zbq')
def test_noisy_step_indices_and_stale_withheld_ledger_pruning(tmp_path,monkeypatch):
 cpev(tmp_path,monkeypatch);ha=hanc();nd,h,e=tssq(60,20);u=uidp('93');A=madr(tmp_path)
 for i0 in range(180):(A/f'noise-{i0:03d}.txt').write_text('x',encoding=UT8)
 a=A/f"test-ledger-{'abcd1234' * 4}.json";wpjs(a,{'s:old':1.0});R=epnw()-(jr+120.0);utime(a,(R,R));pldg(A)
 assert not a.exists()
 i3=she_v._agy_pretool_inject_dir();i3.mkdir(mode=448,parents=True,exist_ok=True)
 for i2 in range(200):(duni(tmp_path)/f'session-pad-{i2:03d}.json').write_text('{}',encoding=UT8)
 p=ptf('expired-slot');wpjs(p,{VER:1,KSL:'expired-slot',REC2:[]});Q=epnw()-(h3+120.0);utime(p,(Q,Q));I='pinned-10d-slot';n=epnw()-10*86400.0;F=ptf(I);wpjs(F,{VER:1,KSL:I,REC2:[{CAID:'p1',TOO2:TSY,LAS2:1,TUFP:'tf','csid':CSID,'ts':n,'pinned':True}]});utime(F,(n,n));rtpt(SLOT,'kfI')
 assert not p.exists()
 assert F.exists()
 assert len(lprt(I))==1
 i=SLA0;rtpt(i,'pin-keep',pinned=True);lc='agent-'+'x'*122
 for i1 in range(600):rtpt(i,f'c-{i1}',csid=lc)
 bp=ptf(i)
 assert bp.stat().st_size<=she_v._AGY_PRETOOL_INJECT_MAX_BYTES
 lb=lprt(i)
 assert any((r.get(CAID)=='pin-keep' and r.get('pinned')is True for r in lb))
 b,z=('session.r43','session_r43');o=gslt(cdjs(b))
 assert o==z
 db,dt=magy(b);ub,ut=magy(z);wag(dt,1,'a',*apyt(2,'dot','d1',e));wag(ut,1,'b',*apyt(2,'und','u1',e));do,ds=cagy(agdv(b,db),o,None,True);chkc(do,'dot')
 assert cagy(agdv(z,ub),o,ds,True)is None
 T=mslt('a1');rb,r9=magy(T);wag(r9,1,RSM,*apyt(2,'zca','kdG',h),*agid(4,{CSD:CSID,RSM:True},'kci',{OK:True,AUID:UUID,CSD:CSID,RSMD:True,ASR:CJ}),*apyt(6,'zc4','post-c',e));ri,_=cbag(rb,T,bind_ts=None);chkc(ri,'zc4');d=SLA2;l,g=bagy(d,h);S='p'*600000;wjl(g,{TYP:SUSR,USIN:'t1'},agbg(S),{TYP:SUSR,USIN:'t2'},agbp(agtc(AGSY,{})));rp=agpy(d,l,{})
 assert dagy(rp)[OVER][CSD]==CSID
 wjl(g,agbg(rjrs()));H=itrn(agev(d,l))
 assert H.refusal_steps
 assert H.refusal_steps[0][OBIN]==CSID
 wjl(g,agbg(S*3))
 assert g.stat().st_size>2097152
 c=itrn(agev(d,l))
 assert not c.truncated_without_start
 assert c.turn_fp==H.turn_fp
 assert c.refusal_steps
 assert c.refusal_steps[0][OBIN]==CSID
 y=SLA3;U,K=bagy(y,h);wjl(K,{TYP:SUSR,USIN:'go'},agbp(agtc(AGCW,{})));ac=agpv(y,U,AGCW,{})
 assert dagy(ac)[OVER][CSD]==CSID
 wjl(K,agbg({OK:True,TOO2:TCW}));wjl(K,{TYP:SUSR,USIN:'go'},agbp(agtc(AGCW,{})),agbg(DU),agbp(agtc(TRUN,rcin(pyt('zbe')),'kbh')),agbg(agot(e)));j=cbag(U,y)
 assert j is not None
 assert j[1][KTNT]is False
 assert[x[CMD][TGTS]for x in j[0]]==tpys('zbe')
 k=SLA4;q,f=magy(k);wag(f,5,'r',*apyt(6,'rot','kaE',e));r4,r7=cbag(q,k)
 assert len(r4)==1
 m=f.with_suffix('.rot');wag(m,1,'r',*apyt(2,'rot','kaE',e));chmod(m,384);repl(m,f);r5,r8=cbag(q,k,r7)
 assert r5==[]
 J=f.with_suffix('.rot2');wag(J,1,'r',*apyt(2,'rot','kbi',e));chmod(J,384);repl(J,f);r6,_=cbag(q,k,r8)
 assert len(r6)==1
 v=SLA5;M,ab=bagy(v,h);wag(ab,1,'kw');ki=agpv(v,M,AGUT,kwin(utin(TID,csin())));okag(ki);km=agpv(v,M,AGUT,kwin(utin(TSS,mint(UUID,REXP))));okag(km)
 assert ha
 assert u
def test_refused_surface_context_and_pre_block_command_filtering(tmp_path,monkeypatch):
 cpev(tmp_path,monkeypatch);nd,c,I,b=tssq(60,30,10);e,h=(uidp('94'),'agent-r44-b');r=jst(rjrs());g=SLA0;n,p=magy(g);wag(p,1,WOR2,*agss(2,mint(),None,nid(),c),ag1c(4,AGSY,{}));a=agpy(g,n,{})
 assert dagy(a)[OVER][CSD]==CSID
 wjl(p,agen(5,r,I));y=itrn(agev(g,n))
 assert trcd(y.candidates,{},True,g,y.refusal_steps)[0]is None
 wjl(p,agsy_m(6,SYME))
 assert dagy(a)=={DEC:ALLOW}
 sm=agps(g,n,mint());okag(sm);J=mslt('a1');v,d=bagy(J,c);wag(d,1,'bg',agtx(2,'wait'),{STP:3,TYP:SSYS,CNT:f'{HSM}{I} sender={J}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},ag1c(4,AGSY,{}));w6=agpy(J,v,{})
 assert dagy(w6)[OVER][CSD]==CSID
 wjl(d,agen(5,r,b),*apyt(6,'zbB','ke0',b));m=cbag(v,J,bind_ts=pts(c))
 assert m is not None
 assert m[1][KTNT]is True
 assert m[0]==[]
 i=cxp(QJS);wcx(i,SLOT,'uaS');_,o0=ccdx(str(i),SLOT,None,True,tmp_path);b9='z'*9437184;wjl(i,cmsg(b9),css(SLOT,'uaS',mint(),jst(nid(e,h)),I),cpyt('kc0','uaS','zaz',SLOT,b),cmsg('t'*4096));oi,o1=ccdx(str(i),SLOT,o0,True,tmp_path,2048)
 assert o1[KTNT]is True
 assert oi==[]
 k,j=('session.r44','session_r44');u=gslt(cdjs(k));bslt(u,c,extra=hsin(k))
 assert uses(tmp_path,cdjs(k))[UID]==UUID
 assert uses(tmp_path,cdjs(j))=={}
 sa={CID:j,TOOL:agtc(AGSS,mint(None,RSUB))};okag(sa);dd={CID:j,TOOL:agtc(AGSS,mint())};Q=dagy(dd)
 assert Q[DEC]==DENY
 assert k in Q[REAS]
 assert onbc(tmp_path,u,'a',ANTI,AGY,host_session_id=j)[STAT]==SLCO
 q=SLA2;U,Y=magy(q);rtpt(q,'kd9',last_step=2);wag(Y,1,'ev',*agsy(2,{},'kd9',r,I),*agbs(4,{},'ke1',bdrs(),b),*apyt(6,'z9','ke2',b));o=cbag(U,q,bind_ts=pts(c))
 assert o is not None
 assert o[1][KTNT]is True
 assert o[0]==[]
 x=SLA3;S,al=magy(x);wag(al,1,'who',*agid(2,{NAME:'peer'},'ro1',asrs(e,h),I));r2=itrn(agev(x,S))
 assert r2.candidates==[]
 A=SLA4;ak,Z=bagy(A,c);wag(Z,1,'pak',agpl(2,agtc(AGSY,{},'kea'),agtc(AGSS,mint(UUID,REXP),'ke3')));pc=agpy(A,ak,{},'kea')
 assert dagy(pc)=={DEC:ALLOW}
 l=SLA5;M,O=bagy(l,c);wag(O,1,'t1',ag1c(2,AGLT,{},CA1));rp=agpv(l,M,AGLT,{},CA1)
 assert dagy(rp)[OVER][CSD]==CSID
 wjl(O,agen(3,{OK:True}),agui(4,'t2'),*agts(5,AGCW,{},CA1,DU,b));rw=mkd(tmp_path/'rc_ws');chkr(agev(l,M),rw,l,RNON);f=mslt('a6');R=bcdx(f,RJS,c,uuid=e,csid=h);wcx(R,f,'uaF',css(f,'uaF',mint(),jst(nid(e,h)),b),cevt(idon(f,'uaF',citm('kcs',pyt('zba'))),I),cevt(idon(f,'uaF',citm('kct',pyt('zao'))),b));dp=ckct(R,f,tmp_path,'zao',agent_uuid=e,client_session_id=h)
def test_ansi_stripped_pytest_output_and_lock_file_mtime_refresh(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch,token=None,pid=True);nd,h,l,m=tssq(60,20,10);e,D=(uidp('95'),'agent-r45-b')
 for I in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",'pytest -k $"foo" tests/test_a.py'):
  f=cmet(I,cwd=WS,require_cwd_for_scope=True)
  assert f[AMSH]is True
  assert clf(f,slot=SLOT)[EMIT]==NONE
 assert tenv('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)=='abc#123'
 assert tenv('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)=='abc#123'
 penv(EOTK,OPTO);rtpt(SLOT,'keb');import hashlib;G=ptf(SLOT);j=G.parent/f'.shard-{hashlib.sha256(G.name.encode(UT8)).hexdigest()[0]}.lock'
 assert j.exists()
 q=epnw()-(h4+300.0);utime(j,(q,q));rtpt(SLA4,'kec')
 assert j.exists()
 i=SLA0;R,J=bagy(i,h);wag(J,1,'fk');M=agpv(i,R,AGUT,{TNAM:TSY,KWG:{ARG:csin(AGFO)}});noag(M);Q=tev(i,CXUT,{TNAM:TSY,KWG:{ARG:csin(AGFO)}});L=draw(CLD,Q)
 assert idny(L)
 g=mslt('a1');b=mkd(tmp_path/'ns_ws');p,A=bagy(g,h);wag(A,1,'ns',*agts(2,AGUT,utin('mcp_unitares_start_session',mint(UUID,REXP)),'ke4',nid(e,D),l),*apyt(4,'zcR','ke5',m));chkr(agev(g,p),b,g,ROK);n=cbag(p,g,bind_ts=pts(h))
 assert n is not None
 assert n[0]==[]
 k=SLA2;r,o=magy(k);wag(o,1,'t1',*apyt(2,'zcz',CA1,l));U,T=cbag(r,k);chkc(U,'zcz');wag(o,4,'t2',*apyt(5,'zcA',CA1,m));x,_=cbag(r,k,T);chkc(x,'zcA');d=SLA3;E=cxp(QJS);wcx(E,d,'u0',cide(d,'u0',{NAME:'peer'},jst(asrs(e,D)),l),cpyt('kc1','u0','zaY',d,m));u,v=cbcx(E,d,tmp_path)
 assert v[KTNT]is False
 assert ctgt(u)==tpys('zaY')
 c='session_r45_gen';bslt(c,h,extra=hsin('session.r45.gen'));a=slp(c);_,S=oh._read_cache_snapshot(tmp_path,c)
 assert onbc(tmp_path,c,'a',ANTI,AGY,host_session_id=c)[STAT]==SLCO
 assert scio.read_cache_generation_unlocked(a)==S[0]
def test_lossy_slot_sanitization_collision_isolation(tmp_path,monkeypatch):
 import fcntl as M;import hashlib;from _slot_from_stdin import host_session_id_from_payload as I,raw_vendor_session_id_from_payload as J;ienv();nd,m,L,e,g=tssq(60,40,20,5);v='bbbbbbbb-2222-4222-8222-222222222222';a='agent-bbbb2222';k=cdjs(SE14);Q=gslt(k)
 assert Q==SE12
 assert I(k)==''
 assert J(k)==SE14
 bslt(Q,m,extra=hsin(SE12))
 assert onbc(tmp_path,Q,'ex',ANTI,ANTI,host_session_id=I(k))[STAT]==SLCO
 q='session_rev_123';rr=cdjs('session+rev+123');sr=[];rf=onbc(tmp_path,q,'ex',ANTI,ANTI,HT13,lambda _u,p,*_a:(sr.append(p),{RES:{OK:True,UID:UUID,AID:'a',CSD:CSID,NEW:True}})[1],host_session_id=I(rr),raw_host_session_id=J(rr))
 assert rf[STAT]=='ok'
 assert 'host_session' not in sr[0][ARG]
 assert onbc(tmp_path,q,'ex',ANTI,ANTI,host_session_id=q)[STAT]==SLCO
 ws=SLA0;ag,af=bagy(ws,m);wr={RES:{CNT:[{TYP:TEXT,TEXT:'informational banner'},{TYP:TEXT,TEXT:jst({OK:False,REFA:True,CSD:CSID,ERRO:SER4})}]}};wag(af,1,'wr',*agsy(2,csin(),'ke6',f'{CRAT}{L}{DNAT}{L}\n'+jst(wr)),*apyt(4,'zn','ke7',e));ckax(ag,ws,bind_ts=pts(m));ps=mslt('a1');ae,ah=magy(ps);wag(ah,1,'pb',*apyt(2,'zai','kdH',L),*agid(4,{CSD:AGEA,RSM:True},'kdI',asrs(UUID,AGEA)),*agid(6,{CSD:CSID,RSM:True},'kdJ',asrs()),*apyt(8,'z5','kdK',e));pi,_=cbag(ae,ps);chkc(pi,'z5');l=SLA2;P,i=magy(l);A=[agui(1,'rn'),agrc(2,pyt('renum')),agcg(3,L)];wjl(i,*A);ri,r6=cbag(P,l)
 assert len(ri)==1
 r5=[{**r,STP:r[STP]+20}for r in A];wtxt(i,jnl((jst(x)for x in r5))+STR);r0,r7=cbag(P,l,r6)
 assert r0==[]
 b=i.parent/'transcript_rot.jsonl';wtxt(b,jnl((jst({**r,STP:r[STP]+100})for r in A))+STR);repl(b,i);r1,_=cbag(P,l,r7)
 assert r1==[]
 penv(UNO2,'1');penv(UNCL,AGTH);penv(UNOR,str(hQ()));penv(EPID,str(hQ()));U=SLA3;gb,gt=magy(U);wag(gt,1,'gws');gs=agpv(U,gb,AGUT,kwin(utin(TSS,'{}')));u=dagy(gs)
 assert u[DEC]==ALLOW
 assert isinstance(u[OVER][KWG][ARG],str)
 assert jld(u[OVER][KWG][ARG])[CSD]==AGTH
 devh(monkeypatch,UNO2);devh(monkeypatch,UNCL);devh(monkeypatch,UNOR);devh(monkeypatch,EPID);vp=clf(PYO,WS,slot='sq');chk(vp,PASS);c=SLA4;d=bcdx(c,QJS,m);wcx(d,c,'uap')
 with d.open('a',encoding=UT8)as fh:fh.write('{corrupt json row\n')
 wjl(d,cpyt('kbQ','uap','za3',c,L));y=pcdx(d,c,HELD)
 assert y==[]
 wl=[jld(ln)for ln in rtxt(duni(tmp_path)/ANAL/CI).splitlines()if ln.strip()]
 assert any((r.get(KIND)==KINC for r in wl))
 wjl(d,ctrn('uav'),csy(c,'uav',csin(),jst({OK:True,AUID:UUID,VERD:PROC}),e),cpyt('kbR','uav','zaI',c,g))
 assert ecxh(d,c,tmp_path,posts=y)==SENT
 chkp(y,'zaI');o=SLA5;S,T=bagy(o,None,{CBAT:e,ORIG:HABA},v,a);wag(T,1,'t1',*agss(2,mint(),'ke8',f'{CRAT}{L}{DNAT}{L}\n'+jst(nid())),*agsy(4,csin(),'ke9',f'{CRAT}{L}{DNAT}{L}\n'+jst({OK:False,REFA:True,ERCO:'SESSION_NOT_FOUND',CSD:CSID,ERRO:'rejected'})));hp=pagh(S,o,tmp_path,IDLE,agent_uuid=v,client_session_id=a);wag(T,6,'t2',*apyt(7,'zac','kf4',g))
 assert eagh(S,o,tmp_path,posts=hp,agent_uuid=v,client_session_id=a)==SENT
 chkp(hp,'zac');h=tmp_path/'agy-locks';h.mkdir(mode=448)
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
def test_same_owner_rebind_continuation_across_codex_and_agy(tmp_path):
 ienv();nd,x,G,i,f,y=tssq(60,45,30,15,5);h='bbbbbbbb-7777-4777-8777-777777777777';r='agent-b777';e=SLA0;J=bcdx(e,QJS,None,{CBAT:f,ORIG:ORRE});wcx(J,e,'u2',cbs(e,'u2',csin(),jst(bdrs(UUID,CSID)),G),cpyt('kc2','u2','zap',e,i));op=ckct(J,e,tmp_path,'zap');A=mslt('a1');L,M=bagy(A,None,{CBAT:f,ORIG:ORRE});wag(M,1,'own',*agbs(2,csin(),'kfa',f'{CRAT}{G}{DNAT}{G}\n'+jst(bdrs(UUID,CSID))),*apyt(4,'zbb','kfb',i));ap=ckat(L,A,tmp_path,'zbb');d=SLA2;g=bcdx(d,RJS,None,{CBAT:f,ORIG:HABA},uuid=h,csid=r);wcx(g,d,'uT',css(d,'uT',mint(),jst(nid()),G),cpyt('kbS','uT','zk',d,i));k=pcdx(g,d,IDLE,agent_uuid=h,client_session_id=r)
 assert k==[]
 wjl(g,ctrn('uG'),cpyt('kbT','uG','zt',d,y))
 assert ecxh(g,d,tmp_path,posts=k,agent_uuid=h,client_session_id=r)==SENT
 assert[(p[AUID],p[DET][TGTS])for p in k]==[(h,tpy('zt'))]
 b=SLA3;c=bcdx(b,SJS,x);wcx(c,b,UAA)
 with c.open('a',encoding=UT8)as j:j.write('{corrupt\n')
 T=cevt({TYP:ESTR,KTH:b,KTRN:UAA,KIT:{'id':'paired-1',TYP:ICMD,CMD:pyt('zbr')}},G);S=cmcp(b,UAA,'list_tools',{},jst({OK:True}),G);wjl(c,T,S,cpyt('paired-1',UAA,'zbr',b,i));o=pcdx(c,b,HELD)
 assert o==[]
 l=[jld(ln)for ln in rtxt(duni(tmp_path)/ANAL/CI).splitlines()if ln.strip()]
 assert l[-1][KIND]==KINC
 assert l[-1][SRSN]==KINC
 assert l[-1]['dropped_commands']==1
 with c.open('a',encoding=UT8)as j:j.write('{corrupt2\n')
 R=csy(b,UAA,csin(),jst({OK:True,AUID:UUID,VERD:PROC}),f);wjl(c,R,cpyt('kbU',UAA,'zh',b,y))
 assert ecxh(c,b,tmp_path,posts=o)==SENT
 chkp(o,'zh');q=SLA4;I,Q=bagy(q,x);wag(Q,1,'gwn')
 for a in(AGSS,CXSS):
  m=agpv(q,I,AGUT,utin(a,mint()))
  assert dagy(m)[DEC]==DENY
  P=agpv(q,I,AGUT,kwin(kwin(utin(a,mint()))))
  assert dagy(P)[DEC]==DENY
 n='codex:r47:delayed';U=clf(pyt('x'),WS,FL1,'1',n,100.0);chk(U,FAIL);v=clf(pyt('y'),WS,OK1,'0',n,90.0)
 assert v[EMIT]==PASS
 assert v[RAFS]is None
 u=clf(pyt('x'),WS,OK1,'0',n,110.0)
 assert u[EMIT]==PASS
 assert u[RAFS]==10.0
def test_hook_slot_collision_denial_and_repo_root_cache_guards(tmp_path,monkeypatch):
 ipev();nd,d,I,t3,L,t5=tssq(60,45,30,15,5);c='bbbbbbbb-8888-4888-8888-888888888888';h='agent-b888';uc='cccccccc-8888-4888-8888-888888888888';a='agent-c888';o=SE12;bslt(o,d,extra=hsin(SE13));p1={SID:o,TNAM:CXSS,TUID:'kaf',TIN:mint()};x=sprc(['/bin/bash',str(ROOT/HOOK/HPRE),HOST,CDX],input=jst(p1),text=True,capture_output=True,cwd=str(tmp_path),env={**hJ,HOME:str(tmp_path)})
 assert x.returncode==0
 assert SE13 in x.stdout
 pi=hkev(o,'kaf',CXSS,mint(),mrsp(nid(c,h)));sprc(['/bin/bash',str(ROOT/HOOK/HPID),HOST,CDX],input=jst(pi),text=True,capture_output=True,cwd=str(tmp_path),env={**hJ,HOME:str(tmp_path)},check=True);U=rslt(o)
 assert U[UID]==UUID
 assert U[HSID]==SE13
 Q=SLA0;e,f=bagy(Q,d);wag(f,1,'mx');mi=agpv(Q,e,AGUT,{TNAM:TSS,KWG:{ARG:mint()}});noag(mi);b=mslt('a1');A=bcdx(b,QJS,None,{CBAT:L,ORIG:HABA},uuid=c,csid=h);wcx(A,b,'u3',css(b,'u3',mint(),jst(nid()),d),cbs(b,'u3',csin(a),jst(bdrs(uc,a)),I));T=pcdx(A,b,IDLE,agent_uuid=c,client_session_id=h);wjl(A,ctrn('uab'),cpyt('kc3','uab','z6',b,t5))
 assert ecxh(A,b,tmp_path,posts=T,agent_uuid=c,client_session_id=h)==SENT
 chkp(T,'z6');i=SLA2;N=bcdx(i,RJS,None,{CBAT:L,ORIG:HABA});wcx(N,i,'u4',cpyt('kc4','u4','zI',i,d),css(i,'u4',mint(),jst({OK:False,ERRO:'transient'}),I));fp=ckct(N,i,tmp_path,'zI');n='codex:r48:delayed-fail'
 assert clf(pyt('df'),WS,FL1,'1',n,100.0)[EMIT]==FAIL
 assert clf(pyt('df'),WS,FL1,'1',n,90.0)[EMIT]==FAIL
 m=clf(pyt('df'),WS,OK1,'0',n,95.0)
 assert m[EMIT]==PASS
 assert m[RAFS]is None
 vd=clf(pyt('df'),WS,OK1,'0',n,110.0)
 assert vd[EMIT]==PASS
 assert vd[RAFS]==10.0
 assert gci._identity_call_mints_without_proof({NAME:'X'})is True
 M=SLA3;nw=mkd(tmp_path/'nm_ws');ad,j=magy(M);wag(j,1,'nm',*agid(2,{NAME:'X'},'kf5',{OK:True,AUID:c,CSD:h,IDST:CREA,NEW:True},I));chkr(agev(M,ad),nw,M,ROK);k=SLA4;R=bcdx(k,SJS,d);wcx(R,k,'u5',cide(k,'u5',{NAME:'X',FNEW:'true'},jst({OK:True,AUID:c,CSD:h,IDST:CREA}),I),cpyt('kc5','u5','z8',k,L));ckcx(R,k,tmp_path,bind_ts=pts(d));l=duni(tmp_path)/k9;mkd(l);r=l/f"cursor-{'01234567' * 4}.json";wtxt(r,'{}');u=l/'.disabled-shard-a.lock';wtxt(u,'');J=epnw()-(hv+600.0);utime(r,(J,J));utime(u,(J,J));pcur(l)
 assert not r.exists()
 assert u.exists()
def test_bare_bind_session_and_owner_scoped_cache_lookup(tmp_path):
 ipev();nd,k,h,y,t4,t5=tssq(60,45,30,15,5);J='bbbbbbbb-9999-4999-8999-999999999999';I='agent-b999';M=SE12;bslt(M,k,extra=hsin(SE13));r,m=magy(SE14);wag(m,1,'bs');R=agpb(SE14,r,csin());noag(R);ob,ot=magy(SE13);wag(ot,1,'pac');S=agpb(SE13,ob,csin('c-q'));okag(S);c=SLA0;sw=mkd(tmp_path/'sb_ws');d,a=bagy(c,k);wag(a,1,'sb');ts=atfp(a.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(a));rtpt(c,'kbv',turn_fp=ts);wjl(a,agpl(2,agtc(AGID,{CSD:CSID,RSM:True},'kaa'),agtc(AGSY,{},'kbv')),agen(3,asrs(),h),agen(4,{OK:False,REFA:True,ERRO:SER4},y));chkr(agev(c,d),sw,c,ROK);Z=agpy(c,d,{},'kaP')
 assert OVER not in dagy(Z)
 A='session_conc'
 def _racier_post(_u,_p,*_r):
  w_res=onbc(tmp_path,A,'a',ANTI,ANTI,HT13,lambda*_x:{RES:{OK:True,UID:UUID,AID:'a',CSD:CSID,NEW:True}},host_session_id='session.conc')
  assert w_res[STAT]=='ok'
  return{RES:{OK:True,UID:J,AID:'b',CSD:I,NEW:True}}
 N=onbc(tmp_path,A,'b',ANTI,ANTI,HT13,_racier_post,host_session_id='session_conc')
 assert N[STAT]==SLCO
 assert UID not in N
 e=mslt('a1');q,f=bagy(e,k);v=[agui(1,'rw'),agrc(2,pyt('zc6')),agcg(3,h)];wjl(f,*v);l=agdj(e,q);n=epst(l,e,AGY,tmp_path)
 assert ragy(l,e,n)==IDLE
 g=[agui(1,'rw'),agrc(2,pyt('zc7')),agcg(3,h)]
 assert len(jnl((jst(x)for x in g))+STR)==len(jnl((jst(x)for x in v))+STR)
 wtxt(f,jnl((jst(x)for x in g))+STR)
 assert ragy(l,e,n)==SENT
 chkp(n,'zc6','zc7');b=SLA2;j=bcdx(b,QJS,None,{CBAT:t4,ORIG:ORRE});wcx(j,b,'u6',cbs(b,'u6',csin(),jst(bdrs(UUID,CSID)),k),css(b,'u6',mint(),jst(nid(J,I)),h));u=pcdx(j,b,IDLE);wjl(j,ctrn('uac'),cpyt('kc6','uac','zaq',b,t5))
 assert ecxh(j,b,tmp_path,posts=u)==SENT
 chkp(u,'zaq');i='codex:r49:phantom'
 assert clf(pyt('ph'),WS,FL1,'1',i,100.0)[EMIT]==FAIL
 vp=clf(pyt('ph'),WS,OK1,'0',i,110.0)
 assert vp[RAFS]==10.0
 assert clf(pyt('ph'),WS,FL1,'1',i,90.0)[EMIT]==FAIL
 v6=clf(pyt('ph'),WS,OK1,'0',i,120.0)
 assert v6[RAFS]is None
 Q=sprc([PYEX,str(ROOT/SCRI/'_slot_from_stdin.py'),'--raw-host-session-id'],input=sdjs(SE14),text=True,capture_output=True,check=True)
 assert Q.stdout.strip()==SE14
 tc=tev(M,CXSF,{SUM:'s','tags':['Upper_Tag']});o=draw(CLD,tc)
 assert o is not None
 assert o[HOUT][UPIN]['tags']==['upper-tag']
 assert CSD not in o[HOUT][UPIN]
 U=duni(tmp_path)/k9
 assert all((not p.name.endswith('.json.lock')for p in U.iterdir()))
def test_harness_backstop_mint_cutoff_across_turns(tmp_path):
 from _session_lookup import colliding_slot_owner_for_hook as A,load_usable_session_for_hook as I;ipev();nd,m,t7,J,u,f=tssq(60,45,30,15,5);c='bbbbbbbb-5050-4050-8050-505050505050';d='agent-b5050';i=SLA0;M=bcdx(i,QJS,None,{CBAT:u,ORIG:HABA},uuid=c,csid=d);wcx(M,i,'u7',css(i,'u7',mint(),jst(nid()),m),ctrn('uad'),csy(i,'uad',csin(),jst({OK:True,AUID:UUID,CSD:CSID,VERD:PROC}),t7),cpyt('kbV','uad','zaA',i,J));y=pcdx(M,i,IDLE,agent_uuid=c,client_session_id=d);wjl(M,ctrn('uae'),cpyt('kbW','uae','zbd',i,f))
 assert ecxh(M,i,tmp_path,posts=y,agent_uuid=c,client_session_id=d)==SENT
 assert[(p[AUID],p[DET][TGTS],p[DET]['evidence_channel'])for p in y]==[(c,tpy('zbd'),'host_transcript')]
 n=mslt('a1');ab,ad=bagy(n,None,{CBAT:u,ORIG:HABA},c,d);wag(ad,1,'t1',*agss(2,mint(),'m1',nid(),m),agui(4,'t2'),*apyt(5,'za9','c-u',J));hp=pagh(ab,n,tmp_path,IDLE,agent_uuid=c,client_session_id=d);q=SLA2;x=cxp(RJS);pc=cpyt('kcE','u8','zbj',q,J);S=cmsg('x'*1100);wcx(x,q,'u8',css(q,'u8',mint(),jst(nid()),m),S,S,pc);ptch(to,MAGA,1000)
 for a in(False,True):
  af,e=ccxp(x,q,tmp_path,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=pts(u),is_auto_origin=True,ignore_pre_turn_binds=a,read_bound=1000)
  assert af==[]
  assert e.get(COGA)is True
  ac,ah=ccdx(str(x),q,e,False,tmp_path,1000,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=pts(u),is_auto_origin=True,ignore_pre_turn_binds=a)
  assert ac==[]
  assert ah.get(COGA)is False
 whsl(tmp_path,SE12,m)
 assert A(sdjs(SE13))==SE12
 br=tev(SE13,CXBS,csin())
 assert draw(CLD,br)[HOUT][PDEC]==DENY
 bslt('owner_dot',m,extra=hsin(OWDO))
 assert I(tmp_path,sdjs(OWDO))[UID]==UUID
 assert A(sdjs('owner+dot'))==OWDO
 g=SLA3;j,l=bagy(g,m);wag(l,1,'gw');ga=agpv(g,j,AGUT,utin(TCW,kwin({AUID:c})),'gw-kw')
 assert OVER not in dagy(ga)
 gc=tev(g,CXUT,utin(TCW,kwin({AUID:c})))
 assert draw(CLD,gc)is None
 k=SLA4;ae,b=bagy(k);R=agbp(agtc(TRUN,rcin(pyt('zc8'))));Q=agbg(AP);wag(b,1,'rot',{**R,STP:2},{**Q,STP:3});h=[];o=agdj(k,ae)
 assert ragy(o,k,h)==SENT
 wjl(b,{**R,STP:4},{**Q,STP:5})
 assert ragy(o,k,h)==SENT
 assert len(h)==2
 U=b.parent/'transcript.jsonl.rot0';wptx(U,rtxt(b));U.replace(b)
 assert ragy(o,k,h)==IDLE
 assert len(h)==2
 P=agbp(agtc(TRUN,rcin(pyt('zcx')),'kcx'));wjl(b,{**P,STP:6},agcg(7,t7))
 assert ragy(o,k,h)==SENT
 s1=rtxt(b);T=b.parent/TRJ2;wptx(T,s1);T.replace(b);wjl(b,{**P,STP:8},agcg(9,J))
 assert ragy(o,k,h)==SENT
 chkp(h,'zc8','zc8','zcx','zcx');v=SLA5;rtpt(v,CA1,turn_fp='tfp-1',pinned=True);rtpt(v,CA1,TSY,d,turn_fp='tfp-2',pinned=False);pr=lprt(v)
 assert[(r[TUFP],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',CSID,True),('tfp-2',d,False)]
def test_nested_kwargs_proof_conflict_detection_across_hosts(tmp_path):
 ipev();nd,I,p,t3=tssq(60,45,30);J='bbbbbbbb-5151-4151-8151-515151515151';i='agent-b5151';d=SLA0;e,m=bagy(d,I);wag(m,1,'kw');U=agps(d,e,kwin(mint()));noag(U);S=agps(d,e,kwin(mint(UUID,REXP)));okag(S);W=tev(d,CXSS,kwin(mint()))
 assert draw(CLD,W)[HOUT][PDEC]==DENY
 T=tev(d,CXSS,kwin(mint(UUID,REXP)))
 assert draw(CLD,T)is None
 for Z in({CRWI:True},{ARCH:True}):
  y=jst({**Z,RES:nid(J,i)});A=pajs(y)
  assert A is not None
  assert A[NOBI]is True
  assert trcd([(A,{TOO2:TSS})],{},True,'s')==(None,False)
  u=pbnd(y,tool_hint=TSS)
  assert u is None or u.get(NOBI)is True
  assert abnd(u,TSS,'',J,i)[3]is False
 k=mslt('a1');s1=mkd(tmp_path/'st_ws');l,q=bagy(k,I);ptch(she_v,AGTR,2048);rtpt(k,CA1,turn_fp='tfp-turn-1',last_step=2);wag(q,1,'t2',agtx(2,'y'*4096),*agsy(10,{},CA1,rjrs(),p))
 assert rag(agev(k,l),s1,k)!=ROK
 s3=rslt(k)
 assert s3.get(PPRC)is not True
 ptch(she_v,AGTR,2097152);b=SLA2;r=bcdx(b,QJS);K=cpyt('kcF','uL','zcB',b,I);pa=cmsg('a'*320);ro=[*chdr(b,'uL'),pa,K];wjl(r,*ro);L=pcdx(r,b);rr=[*chdr(b,'uL'),css(b,'uL',mint(),jst(nid(J,i)),p),K,cpyt('kc7','uL','zcD',b,t3)];wtxt(r,jnl((jst(x)for x in rr))+STR)
 assert ecxh(r,b,tmp_path,posts=L)==IDLE
 chkp(L,'zcB');h='session.5151';a='session_5151';bslt(a,extra=hsin(h));f,M=magy(h);wag(M,1,'eq',*apyt(2,'zcb','kfc',p));c=epst(agdv(h,f),a,AGY,tmp_path)
 assert ragy({CID:h,SID:h,ARTI:str(f),WORK:[WS]},h,c)==IDLE
 assert len(c)==1
 R=agpv(d,e,AGUT,kwin(utin(TBS,csin(i))))
 assert dagy(R)=={DEC:ALLOW}
 Q=tev(d,CXUT,utin(TBS,csin(i)))
 assert draw(CLD,Q)is None
 n=SLA3;sw=mkd(tmp_path/'sp_ws');E,j=magy(n);wag(j,1,'sp',*agid(2,{NAME:'NewName'},'kdL',f'{HTRL}{E}/.system_generated/steps/99/output.txt.'),*apyt(4,'zE','kga',p));chkr(agev(n,E),sw,n,RINC);bslt(n);sp=pagh(E,n,tmp_path,IDLE);o='takeover_51';bslt(o,extra={HSID:'takeover.51',PPRC:True,PRSN:SERE,ORIG:HABA,CBAT:I});sprc([PYEX,str(ROOT/SCRI/SECA),SET,SESS,FWS,str(tmp_path),FSL,o,MERG,STAM],input=jst({UID:J,CSD:i,HSID:'takeover+51',KSL:o,VER:2,CTOK:''}),text=True,check=True);v=rslt(o)
 assert v.get(PPRC)is not True
 assert ORIG not in v
 assert v[HSID]=='takeover+51'
def test_legacy_slotless_cache_and_punctuation_slot_isolation(tmp_path,monkeypatch):
 ipev();nd,o,I,J=tssq(60,45,30);m='bbbbbbbb-5252-4252-8252-525252525252';i='agent-b5252';M={KSL:'session.52',UID:UUID,CSD:CSID,VER:2};q=[];Q=ronb(server_url=HT13,agent_name='b',model_type=CDX,workspace=tmp_path,slot='session+52',read_cache=lambda _w,_s=None:dict(M),write_cache=lambda _w,d,_s=None:q.append(d),post_json=lambda*_a:{RES:{OK:True,UID:m,AID:'b',CSD:i,NEW:True}})
 assert Q[STAT]==SLCO
 assert q==[]
 k='conv.5252';c='conv_5252';v,a=magy(k);A,x=magy(c);wag(a,1,'d',*apyt(2,'zaU','dc1',o));wag(x,1,'u');bslt(c,extra=hsin(k));smod(OFF2)
 assert ragy(agdv(k,v),c)==OFF
 smod('on');whsl(tmp_path,c,uuid=m,csid=i)
 assert eagh(A,c,tmp_path,sender=oks,agent_uuid=m,client_session_id=i)==IDLE
 bslt(c,extra=hsin(k));y=epst(agdv(k,v),c,AGY,tmp_path,IDLE)
 assert y==[]
 n=SLA0;e,j=magy(n);bslt(n);wag(j,1,'rn',*agid(2,{NAME:'NewName'},'idn','',status=RUNN),*apyt(4,'zF','crn',I))
 assert itrn(agev(n,e)).corrupt_or_gapped is True
 cka0(e,n,tmp_path);h=mslt('a1');u=bcdx(h,QJS);wcx(u,h,'u9',css(h,'u9',kwin(kwin(mint(None,RSUB))),jst(nid(m,i)),I),cpyt('kc8','u9','zaJ',h,J));kp=ckct(u,h,tmp_path,'zaJ');l=SLA2;g,f=magy(l);bslt(l,o);wag(f,1,'rt',*agss(2,mint(),'kfd',nid(),o),agrc(4,pyt('zbk'),'kfO'),agen(5,f'Completed At: {J}\n{HOK0}1 passed in 0.1s\n'));D=agdj(l,g);r=[]
 assert ragy(D,l,None,rts)==PERR
 assert ragy(D,l,r)==SENT
 chkp(r,'zbk');L=tev(h,CXUT,utin(TSY,csin(i)))
 assert draw(CDX,L)[HOUT][PDEC]==DENY
 b=tev(h,CXUT,utin(TSY))
 assert draw(CDX,b)is None
 devh(monkeypatch,EOTK);penv(EXDG,str(tmp_path/'empty-xdg'));p=tmp_path/'.config'/'cirwel'/SEEN;mkd(p.parent);wptx(p,'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n')
 assert gtok(tmp_path)=='cfg-fallback-tok'
def test_use_tool_two_view_forwarding_and_clear_session_sidecars(tmp_path,monkeypatch):
 cpev(tmp_path,monkeypatch);M,v,e,t7=tssq(60,45,30);t8=iago(M,15);t9=iago(M,5);h='bbbbbbbb-5353-4353-8353-535353535353';g='agent-b5353';o=SLA0;q,u=bagy(o,v);wag(u,1,'gw');ag=agpv(o,q,AGUT,{TNAM:TSY,CTOK:'tok-foreign',ARG:{}});noag(ag)
 for hn in(CLD,CDX):
  hg=tev(o,CXUT,{TNAM:TSY,CTOK:'tok-foreign',ARG:{}})
  assert draw(hn,hg)[HOUT][PDEC]==DENY
 m=mslt('a1');r,i=bagy(m,None,{CBAT:t8,ORIG:HABA},h,g);wag(i,1,'t1',*agsy(2,csin(),'g1',{OK:True,AUID:UUID,VERD:PROC},e),*apyt(4,'zbX','c-old',t7));T=agdj(m,r);R=epst(T,m,AGY,tmp_path,IDLE,agent_uuid=h,client_session_id=g);wag(i,6,'t2',*apyt(7,'zbG','kfD',t9))
 assert ragy(T,m,R,None,h,g)==SENT
 chkp(R,'zbG');d=SLA2;p=bcdx(d,QJS);rc=cpyt('kfJ','uaD','rw1',d,v);r3=cpyt('kfK','uaD','rw2',d,t7);rp=cmsg('p'*320);wcx(p,d,'uaD',rp,rc,r3);r5=cxej(d,p);E=[]
 def _one_then_fail(a,c,b):
  if not E:E.append(b);return 'ok'
  return RTRY
 assert rcdx(r5,d,None,_one_then_fail)==PART
 r4=rccr(tmp_path,d)
 assert r4.get(KSHA)
 rr=[*chdr(d,'uaD'),css(d,'uaD',mint(),jst(nid(h,g)),e),rc,r3];wtxt(p,jnl((jst(x)for x in rr))+STR)
 assert rcdx(r5,d,E)==IDLE
 chkp(E,'rw1');l='leg_53';bslt(l,v,extra={KSL:'leg.53'});wtxt(slp(l),rtxt(slp(l)));sp=sprc([PYEX,str(ROOT/SCRI/SECA),SET,SESS,FWS,str(tmp_path),FSL,LE53,MERG,STAM],input=jst({UID:h,CSD:g,KSL:LE53,VER:2,CTOK:''}),text=True,capture_output=True)
 assert sp.returncode==4
 assert 'NameError' not in sp.stderr
 ae,ad=magy(LE53);wag(ad,1,'hi',*agss(2,mint(),'lm1',nid(h,g),e));chkr(agev(LE53,ae),tmp_path,l,RNON)
 assert rslt(l)[UID]==UUID
 k=SLA3;ac,L=magy(k);wag(L,1,'m');L.chmod(436);n=mkf(k);wjs(n,{'ts':epnw()-3600.0})
 assert she_v._has_fresh_agy_turn_mint_marker(k)is False
 assert not n.exists()
 wjs(n,{'ts':epnw()});chkr(agev(k,ac),tmp_path,k,RINC)
 assert not n.exists()
 A=curp(tmp_path,'r53-lock-slot',CDX);I=A.parent/f'.{A.stem}.lck';mkd(A.parent);wtxt(I,'');U=epnw()-40.0*86400.0;utime(I,(U,U))
 with to._state_lock(A):
  pcur(A.parent)
  assert I.exists()
 c=SLA4;ah,f=bagy(c);wag(f,1,'run it',*apyt(2,'zcp','kcY',e));a=agdj(c,ah);p1=epst(a,c,AGY,tmp_path);J=f.with_suffix('.rot');wjl(J,{STP:1,TYP:SUSR,USIN:'run it',COAT:e,STAT:DONE},*apyt(2,'zcp','kcY',e));chmod(J,384);J.replace(f)
 assert ragy(a,c,p1)==IDLE
 assert len(p1)==1
 pt=cxp(RJS);wcx(pt,'pgov-53','uaT',cbri({TYP:MCTO,CAID:'call-pg1',SERV:UNGO,NAME:TSY,ARG:csin(SERA)}));_,ps=cbcx(pt,'pgov-53',tmp_path)
 assert SERA not in jst(ps)
 assert ps['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==csha(SERA)
 rtpt(c,'c1')
 assert ptf(c).exists()
 assert curp(tmp_path,c,AGY).exists()
 sprc([PYEX,str(ROOT/SCRI/SECA),CLEA,SESS,FWS,str(tmp_path),FSL,c],check=True)
 assert not ptf(c).exists()
 assert not curp(tmp_path,c,AGY).exists()
 j=SLA5;Q=bcdx(j,SJS);wcx(Q,j,'uaq',cpyt('keq','uaq','zcO',j,e));bp=cxej(j,Q)
 assert rcdx(bp,j,deadline=mono()+0.05)==BUDG
 wt=rtxt(adir(tmp_path)/CI)
 assert '"kind": "budget_deferred"' in wt
 assert '"suppress_reason": "helper_budget_deferred_for_retry"' in wt
def test_codex_pre_cutoff_clear_and_non_eviction_positive_untaint(tmp_path,monkeypatch):
 cpev(tmp_path,monkeypatch);q,r,h,u=tssq(60,45,30);l=iago(q,15);a=iago(q,5);E='bbbbbbbb-5454-4454-8454-545454545454';D='agent-b5454';c=SLA0;o=bcdx(c,QJS,None,{CBAT:l,ORIG:HABA},uuid=E,csid=D);wcx(o,c,'t-c1',cpyt('kbX','t-c1','za4',c,h),csy(c,'t-c1',csin(),jst({OK:True,AUID:UUID,VERD:PROC}),u));ckc0(o,c,tmp_path,agent_uuid=E,client_session_id=D);J=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{E}", "client_session_id": "{D}"}}'
 assert pajs(J)is None
 assert pbnd(J)is None
 v=f'Failed to reach server.\n{{"agent_uuid": "{E}", "client_session_id": "{D}"}}'
 assert pajs(v)is None
 assert pbnd(v)is None
 d='other-slot-54';bslt(d);rtpt(d,'o1');k=curp(tmp_path,d,CDX);mkd(k.parent);wtxt(k,'{}');i=tmp_path/'ws54';mkd(duni(i));wjs(duni(i)/'session-one_slot.json',hsin(d));sprc([PYEX,str(ROOT/SCRI/SECA),CLEA,SESS,FWS,str(i),FSL,'one_slot'],check=True)
 assert ptf(d).exists()
 assert k.exists()
 j=mslt('a1');f,e=bagy(j,r);ptch(she_v,AGTR,2048);rtpt(j,'kfx',turn_fp='tfp-orig',last_step=3);wag(e,1,'go',agtx(2,'x'*4096),agen(3,'ok'),*agsy(4,{},'kfx',rjrs(),h));p=itrn(agev(j,f))
 assert p.refusal_steps
 assert p.refusal_steps[0][OBIN]==CSID
 ptch(she_v,AGTR,2097152)
 for M in('pytest -o addopts=--collect-only tests/','pytest -o=addopts=--collect-only tests/',"pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
  A=clf(M,WS,C_1E,'2','saa')
  assert A[EMIT]==NONE
 N={CID:'c1',SID:'c2',TOOL:agtc(CAMC,{SER3:UNGO,TOO3:TBS,'Arguments':'not JSON'})};noag(N);b=SLA2;m=bcdx(b,RJS,r);y=cpyt('kbw','uaE','zat',b,u);wcx(m,b,'uaE',css(b,'uaE',mint(UUID,REXP),jst(nid(E,D)),h),y,csy(b,'uaE',{},jst({OK:True,AUID:UUID,VERD:PROC}),l),cpyt('kbY','uaE','zaK',b,a));hp=ckct(m,b,tmp_path,'zaK')
 assert '"kind": "foreign_tainted"' in rtxt(adir(tmp_path)/CI)
 I=cxp(SJS);wcx(I,'pid-54','uaa',cbri({TYP:MCTO,CAID:'call-bs54',SERV:UNGO,NAME:TBS,ARG:csin(SEBI)}));_,n=cbcx(I,'pid-54',tmp_path)
 assert SEBI not in jst(n)
 assert n[PECO]['call-bs54']['requested_csid_sha']==csha(SEBI)
 assert flkw(kwin(''))=={}
 assert flkw(kwin(None))=={}
 assert she_v._flatten_onboard_tool_args(kwin(''))=={}
 x=tev(b,CXSY,kwin(''))
 assert draw(CLD,x)[HOUT][UPIN][CSD]==CSID
def test_conflicting_vendor_ids_blank_kwargs_and_prose_json_rejection(tmp_path,monkeypatch):
 from _session_lookup import load_usable_session_for_hook as C;cpev(tmp_path,monkeypatch);J,D,o,u=tssq(60,40,20);T=iago(J,5);b='bbbbbbbb-5555-4555-8555-555555555555';d='agent-b5555';whsl(tmp_path,CFA,D);l=jst({SID:CFA,CID:'cf-b',TNAM:CXSY,TIN:{}})
 assert C(tmp_path,l)=={}
 assert dhk(CDX,jld(l),l)is None
 c=SLA0;r=bcdx(c,QJS);wcx(r,c,'uU',cbs(c,'uU',{CSD:d,KWG:''},jst(bdrs(b,d)),o),cpyt('kbZ','uU','za5',c,u))
 assert ecxh(r,c,tmp_path,sender=oks)==IDLE
 n=mslt('a1');e,j=bagy(n,D);wag(j,1,'gw');Q=agpv(n,e,AGUT,{TNAM:TID,AUID:b,ARG:{}});noag(Q);R=agpv(n,e,AGUT,{TNAM:TSS,CSD:CSID,ARG:csin('')});noag(R);m=SLA2;i=mkd(tmp_path/'unb55_ws');x,I=magy(m);wag(I,1,'who',*agts(2,AGUT,{TNAM:TID,AUID:b,ARG:{}},'ug1',asrs(b,d),o));chkr(agev(m,x),i,m,RNON)
 assert cxro(TUT,{TNAM:TID,AUID:b,ARG:{}},server_hint=UNGO)is True
 k=SLA3;L,f=bagy(k);E=agdj(k,L);wag(f,1,'t1',*agid(2,{NAME:'Peer'},'rn1','',status=RUNN))
 assert ragy(E,k,None,oks)==IDLE
 wag(f,4,'t2',*apyt(5,'zaX','kf6',u));M=epst(E,k,AGY,tmp_path);chkp(M,'zaX');rtpt(RED2,'rd1');p=curp(tmp_path,RED2,AGY);mkd(p.parent);wtxt(p,'{}');H=curp(tmp_path,REDE,AGY);wtxt(H,'{}');sprc([PYEX,str(ROOT/SCRI/SECA),CLEA,SESS,FWS,str(tmp_path),FSL,REDE],check=True)
 assert not H.exists()
 assert p.exists()
 assert ptf(RED2).exists()
 h=SLA4;A=bcdx(h,RJS);wcx(A,h,'uV',cbs(h,'uV',csin(d),jst({OK:True,ARCH:True,AUID:b,CSD:d}),o),cpyt('kb0','uV','zaN',h,T));v=[]
 assert ecxh(A,h,tmp_path,posts=v)==SENT
 assert ptgt(v)==tpys('zaN')
def test_agy_transcript_permissions_and_backstop_recovery(tmp_path,monkeypatch):
 ipev();_,d,I,j,an=tssq(60,40,20,5);gs=muid();gb,gt=magy(gs);wag(gt,0,'hi',*agss(1,{FNEW:True},'kfe',nid(),I));chmod(gt,436);gp=agwv(gs,gb,tmp_path);chkr(gp,tmp_path,gs,RINC);chkr(gp,tmp_path,gs,RINC);aa=[]
 class _BackstopProbeHandler(hsrv.BaseHTTPRequestHandler):
  def do_POST(a):
   d=int(a.headers.get(COLE,'0'));c=a.rfile.read(d).decode(UT8)
   if '"onboard"' in c or '"start_session"' in c:aa.append(jld(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';a.send_response(200);a.send_header(COTY,APJS);a.send_header(COLE,str(len(b)));a.end_headers();a.wfile.write(b)
  def log_message(a,*b):return
 J=hsrv.HTTPServer((C_13,0),_BackstopProbeHandler);th=threading_v.Thread(target=J.serve_forever,daemon=True);th.start()
 try:
  he={PATH:hJ.get(PATH,USBI),HOME:str(tmp_path),'PWD':str(tmp_path),EAGD:str(tmp_path/AGAP),UNSE:f'http://127.0.0.1:{J.server_address[1]}','UNITARES_AUTO_ONBOARD':'on',EMOD:OFF2,UNCH:str(tmp_path/CHLO)};au=jst(gp)
  for _ in range(2):
   ac=rhk(HSTP,au,tmp_path,he,AGY,False)
   assert ac.returncode==0
  assert aa==[]
  aj=muid();ob,ao=magy(aj);wag(ao,0,'hi');op=rhk(HSTP,agwv(aj,ob,tmp_path),tmp_path,he,AGY,False)
  assert op.returncode==0
  assert len(aa)==1
  assert aa[0].get(NAME)=='onboard'
 finally:J.shutdown();J.server_close()
 c3=muid();bslt(c3,d);ar={SID:c3,CWD:str(tmp_path),TNAM:CXSF,TIN:{SUM:'s',CSD:CSD2}};dd=draw(CDX,ar)
 assert dd is not None
 assert dd[HOUT][PDEC]==DENY
 R=duni(tmp_path)/'test-outcomes';R.mkdir(mode=448,parents=True,exist_ok=True);chmod(R,448);be=R/f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";wtxt(be,'partial');ut=R/'tmp99aa11bb.tmp';wtxt(ut,'foreign-app');uc=R/'cursor-settings.json';wtxt(uc,'{}');a5=R/'.cursor-custom.tmp';wtxt(a5,'keep');ot=nows()-(hv+7200)
 for po in(be,ut,uc,a5):utime(po,(ot,ot))
 pcur(R,now=nows())
 assert not be.exists()
 assert ut.exists()
 assert uc.exists()
 assert a5.exists()
 Q=muid();rt=bcdx(Q,QJS,d);wcx(rt,Q,'uar',cpyt('ka2','uar','zcC',Q,d),cwd=tmp_path,ts=d);ckct(rt,Q,tmp_path,'zcC');wjl(rt,mcal(I,'kq',TBS,csin(CSD2)),mout(j,'kq',{BND:True,AUID:UID2,CSD:CSD2}),cpyt('kK','uar','zbs',Q,an));rp=pcdx(rt,Q,IDLE)
 assert rp==[]
 assert rccr(tmp_path,Q)[KTNT]is True
 a=tmp_path/'leg_ws'
 for bd in(duni(tmp_path),duni(a)):mkd(bd);wpjs(bd/'session-session-1.json',srec('session-1'));lf=bd/SESE;wpjs(lf,srec(SE1))
 assert hses(a,SEID).get(UID)==UUID
 assert ases(a,SEID).get(UID)==UUID
 assert cown(SEID)==''
 for c8 in(SE1,SE15,'session+1'):
  ri=sdjs(c8)
  assert hses(a,ri)=={}
  assert ases(a,ri)=={}
  assert cown(ri)==SE1
 cw=tmp_path/'clr_ws';mkd(duni(cw));pc=hslp(cw,RED3);wpjs(pc,srec(RED3,UUID,CSID,host_session_id=RED3));di=ptf(REDE);rtpt(REDE,'kQ')
 assert di.exists()
 assert sc.list_session_slots(cw)[0][KSL]==RED2
 c7=sprc([PYEX,str(ROOT/SCRI/SECA),CLEA,SESS,FWS,str(cw),FSL,REDE],env=hkev_e(tmp_path),text=True,capture_output=True,timeout=10,check=False)
 assert c7.returncode==1
 assert RED3 in c7.stderr
 assert pc.exists()
 assert not di.exists()
 ns={FNEW:True,SPWN:'',KWG:jst({PID:UUID,SPWN:RSUB})}
 assert cobm(TSS,ns,server_hint=UNGO)is None
 nd={FNEW:True,SPWN:RSUB,KWG:jst({PID:UUID,SPWN:RCMP})};md=cobm(TSS,nd,server_hint=UNGO)
 assert md is not None
 assert md[TOO2]==TSS
 ah=f'{CRAT}{I}{DNAT}{I}\n\n'+jst([txbk(idrs())]);pa=pajs(ah)
 assert pa is not None
 assert pa[UID]==UUID
 assert pa[CSD]==CSID
 assert itol(AGSY)==TSY
 assert itol('mcp_unitares_governance_store_finding')==TSF
 with raises(sb.InvalidCallArgumentsError):itol('mcp_other-server_sync_state')
 n=tmp_path/'agy_leg_home';shom(monkeypatch,n);wslh(n,SE12,d)
 for ra in(SE13,SE14,SE12):
  ai={CID:ra,TOOL:agtc(AGSY,{})};a0=jst(ai)
  assert ases(n,a0)=={}
  assert cown(a0)==SE12
  assert OVER not in dagy(ai,a0)
  lb,lt=magh(n,monkeypatch,ra);wag(lt,0,'go',*apyt(1,'zbM','kfp',I));lp=[]
  assert ragh(agwv(ra,lb,n),SE12,n,lp)==STAL
  assert lp==[]
 shom(monkeypatch,tmp_path);kc={SID:c3,CWD:str(tmp_path),TNAM:CXSY,TIN:{CSD:CSID,KWG:jst(csin(CSD2))}};dk=draw(CDX,kc)
 assert dk is not None
 assert dk[HOUT][PDEC]==DENY
 ag=agpv(c3,tmp_path,AGUT,utin(TSY,{CSD:CSID,KWG:jst(csin(CSD2))}));whsl(tmp_path,c3,d);noag(ag)
 assert acsd({NAME:AGUT,'args':{TNAM:TSY,CSD:CSID,ARG:kwin(csin(CSD2),True)}})==(True,'',False)
 rc=rtxt(curp(tmp_path,Q,CDX))
 assert CSID not in rc
 assert CSD2 not in rc
 aw=clf('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',None,'captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n','1');chk(aw,NONE,AMOU,'clean_pytest_summary_with_contradictory_failure_text');bf=muid();mm=mkf(bf);mkd(mm.parent);wjs(mm,{'ts':nows()});mp=agwv(bf,tmp_path/AGAP/BRAI/bf,tmp_path);chkr(mp,tmp_path,bf,RINC)
 assert not mm.exists()
 chkr(mp,tmp_path,bf,RNON);shom(monkeypatch,n);af={CID:SE12,SID:SE12,TOOL:agtc(AGSY,{})};ds=jst(af)
 assert ases(n,ds)=={}
 assert OVER not in dagy(af,ds)
 lo=onbc(n,SE12,'leg-col',ANTI,ANTI,HT13,lambda*_x:{RES:nid2()},host_session_id=SE13)
 assert lo[STAT]==SLCO
 assert rjs(duni(n)/'session-session_123.json')[UID]==UUID
 shom(monkeypatch,tmp_path);e=jst({SID:CFA,CID:'cf-b'})
 assert pslt(e)==''
 assert hsid(e)==''
 assert rvsd(e)==''
 with raises(she_v.StopHookPayloadError):nstp(e,host=CDX)
 whsl(tmp_path,CFA,d);co=onbc(tmp_path,CFA,'cf-col',CDX,CDX,HT13,lambda*_x:{RES:nid2()},host_session_id=hsid(e),raw_host_session_id=rvsd(e))
 assert co[STAT]==SLCO
 es=muid();eb,et=bagy(es,d,hsin(es))
 for bi in('',None):
  ec=agpv(es,eb,AGUT,utin(TSY,csin(bi)),'c-emp')
  assert OVER not in dagy(ec)
  assert acsd({NAME:AGUT,'args':{TNAM:TSY,CSD:CSID,ARG:csin(bi)}})==(True,'',False)
  assert ccsd(TUT,{TNAM:TSY,CSD:CSID,ARG:csin(bi)},server_hint=UNGO)==(True,'',False)
 wag(et,0,'hi',*agts(1,AGUT,{TNAM:TSY,CSD:CSID,ARG:csin('')},'c-emp',{REF:True,ERCO:IDRE},I));ckrw(es,eb,tmp_path,RNON)
 assert rslt(es).get(PPRC)is not True
 c=muid();bc=bcdx(c,RJS,d);p5='x'*5200;wcx(bc,c,'t1',css(c,'t1',mint(),nid(),I),cmsg(p5,'message',I),cpyt('kay','t1','zcy',c,I),cwd=tmp_path,ts=d);ckct(bc,c,tmp_path,'zcy');am=[];wtxt(bc,jnl((jst(r)for r in(*chdr(c,'t1',tmp_path,d),css(c,'t1',mint(),nid2(),I),cmsg(p5,'message',I),cpyt('kay','t1','zcy',c,I),cpyt('kfE','t1','rw5',c,j))))+STR);chmod(bc,384)
 assert ecxh(bc,c,tmp_path,posts=am)==IDLE
 assert am==[]
 assert rccr(tmp_path,c)[KTNT]is True
 o=mkf(SE13);av=mkf(SE14)
 assert o!=av
 wjs(o,{'ts':nows()});pb,pt=magy(SE14);wag(pt,0,'p6');chkr(agwv(SE14,pb,tmp_path),tmp_path,SE12,RNON)
 assert o.exists()
 o.unlink(missing_ok=True);bslt(RED2,d,extra=hsin(RED3));wjs(pc,srec(REDE,UUID,CSID,host_session_id=REDE));cf=sprc([PYEX,str(ROOT/SCRI/SECA),CLEA,SESS,FWS,str(cw),FSL,REDE],env=hkev_e(tmp_path),text=True,capture_output=True,timeout=10,check=False)
 assert cf.returncode==1
 assert(duni(tmp_path)/'session-review_demo.json').exists()
 a6=mkd(tmp_path/'mrg_ws');a7=hkev_e(tmp_path);scok(SET,SESS,FWS,str(a6),FSL,SE15,FJS,jst({UID:UUID,CSD:CSID,HSID:SE15,VER:2}),env=a7);ay=scli(SET,SESS,MERG,FWS,str(a6),FSL,'session+1',FJS,jst({UID:UID2,CSD:CSD2}),env=a7)
 assert ay.returncode==4
 az=scli(SET,SESS,MERG,STAM,FWS,str(a6),FSL,SE1,FJS,jst({LACH:1700000111}),env=a7)
 assert az.returncode==0
 me=scli(SET,SESS,MERG,STAM,FWS,str(a6),FSL,SE1,FJS,jst({UID:UUID,CSD:CSID,LACH:1700000222}),env=a7)
 assert me.returncode==0
 mi=scli(SET,SESS,MERG,STAM,FWS,str(a6),FSL,SE1,FJS,jst({UID:UID2,CSD:CSD2}),env=a7)
 assert mi.returncode==4
 sd=rjs(duni(tmp_path)/SESE)
 assert sd[HSID]==SE15
 assert sd[LACH]==1700000222
 c2=cxp(SJS);wcx(c2,SE1,'tc1',cpyt('cc1','tc1','zb6',SE1,I),cwd=tmp_path,ts=d);cc=pcdx(c2,SE1,STAL)
 assert cc==[]
 mh=tmp_path/'mig_home';shom(monkeypatch,mh);mc=duni(mh)/'session-mig_123.json';updc(mc,lambda _:{UID:UUID,CSD:CSID,KSL:'mig_123',ORIG:HABA,VER:2},home_path=mc)
 assert wnot('mig_123',conversation_id=MI12)is True
 ax=apiv(cdjs(MI12))
 assert 'injectSteps' in ax
 assert rjs(mc).get(HSID)==MI12
 ms={CID:MI12,TOOL:agtc(AGSY,{})}
 assert CSID in jst(dagy(ms))
 assert OVER not in dagy({CID:'mig+123',TOOL:agtc(AGSY,{})})
 shom(monkeypatch,tmp_path);fi=jst({KTH:'thread-only-59'});fs=pslt(fi);fr=onbc(tmp_path,fs,'fb-ok',CDX,CDX,HT13,lambda*_x:{RES:{OK:True,UID:UUID,AID:'fb-ok',CSD:CSID,NEW:True}},host_session_id=hsid(fi),raw_host_session_id=rvsd(fi))
 assert fr[STAT]=='ok'
 assert fr[UID]==UUID
 h=muid();P=bcdx(h,TJS,d);wcx(P,h,'uaG',*(ctcm(f'cm-{i}','uaG',f'pytest tests/test_cap_{i}.py -q',h,I)for i in range(20)),cwd=tmp_path,ts=d);x=culk(cxev(h,P),h,state={},host=CDX,home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
 assert x is not None
 assert len(x['emittable'])==20
 assert len(x['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 fm=muid();ap=she_v._inspect_current_turn_agy_onboards_internal;ptch(she_v,INCU,lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m1=agps(fm,tmp_path,mint(),'kb1');m2=agps(fm,tmp_path,mint(),'kb2')
  assert dagy(m1)[DEC]==ALLOW
  assert dagy(m2)[DEC]==DENY
 finally:ptch(she_v,INCU,ap)
 aq=to._recompute_prefix_shas_for_rewinds(cxev(h,P),slot=h,host=CDX,home=tmp_path,offsets={x[NEST][KOFF]},deadline=mono()-1.0)
 assert len(aq.get(x[NEST][KOFF],''))==32
 assert ecxh(P,h,tmp_path,deadline=mono()+0.05)==BUDG
 us={**x[NEST],KSHA:''};wtxt(P,jnl((jst(r)for r in(*chdr(h,'uaG',tmp_path,d),cpyt('kd6','uaG','zcf',h,I))))+STR);chmod(P,384);ui,_=ccdx(str(P),h,{**us,KOFF:P.stat().st_size},True,tmp_path);chkc(ui,'zcf');ak=madr(tmp_path);ul=ak/'test-ledger-notes.json';wtxt(ul,'{}');utime(ul,(ot,ot));pldg(ak,now=nows())
 assert ul.exists()
 b=muid();kb,at=bagy(b,d,hsin(b))
 for bk in('',None):
  kp=agpv(b,kb,AGCW,kwin(csin(bk),True),'c-kwb')
  assert OVER not in dagy(kp)
  assert lprt(b)==[]
  ck={SID:b,CWD:str(tmp_path),TUID:f'tu-{bk}',TNAM:CXPX+TCW,TIN:kwin(csin(bk),True)}
  assert draw(CDX,ck)is None
  pp=sprc([str(ROOT/HOOK/HPRE),HOST,CDX],env=hkev_e(tmp_path,PWD=str(tmp_path)),cwd=str(tmp_path),input=jst(ck),text=True,capture_output=True,timeout=10,check=False)
  assert pp.returncode==0
  pi={**ck,TOUT:rjrs()}
  assert evct(tmp_path,jst(pi),host=CDX)==NONE
  assert acsd({NAME:AGCW,'args':kwin(csin(bk),True)})==(True,'',False)
  assert ccsd(TCW,kwin(csin(bk),True),server_hint=UNGO)==(True,'',False)
 wag(at,0,'go',*agts(1,AGCW,kwin(csin(''),True),'c-kwb',rjrs(),I));ckrw(b,kb,tmp_path,RNON)
 assert rslt(b).get(PPRC)is not True
 a8=muid();cb,a1=magy(a8);cr=scrs({OK:True,AUID:UID2,CRWI:True,CSD:None},nid());wag(a1,0,'mint',*agss(1,mint(),'kbj',cr,I));ci=itrn(agwv(a8,cb,tmp_path))
 assert ci.has_contradictory_onboard is True
 assert ci.corrupt_or_gapped is True
 assert ci.failed_attempts==[]
 ckrw(a8,cb,tmp_path,RINC);noas(a8,cb,mint(),'kaQ');ch=tmp_path/'comp_notice_home';shom(monkeypatch,ch);c9=duni(ch)/'session-comp_1.json';updc(c9,lambda _:{UID:UUID,CSD:CSID,KSL:CO1,ORIG:HABA,VER:2},home_path=c9)
 assert wnot(CO1,conversation_id='comp.1')is True
 assert wnot(CO1,conversation_id='comp+1')is True
 assert hnot('comp.1',CO1,UUID)is False
 assert apiv(cdjs('comp.1'))=={}
 shom(monkeypatch,tmp_path)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]' in rtxt(tmp_path/CHLO)
 for b1,bm in((CXID,kwin(csin(None))),(CXSS,{FNEW:True,KWG:csin(None)})):
  dm=dhk(CDX,{SID:b,CWD:str(tmp_path),TNAM:b1,TIN:bm},sdjs(b))
  assert idny(dm)
 noat(b,kb,AGID,kwin(csin(None),True));noas(b,kb,{FNEW:True,KWG:jst(csin(None))});se={SID:b,AID:'sub-agent-1',CWD:str(tmp_path),TNAM:CXSF,TIN:{SUM:'ok',CSD:CSD2}}
 assert draw(CDX,se)is None
 og={SID:b,CWD:str(tmp_path),TUID:'kz',TNAM:CXUT,TIN:utin('mcp__other-server__sync_state')};sprc([str(ROOT/HOOK/HPRE),HOST,CLD],env=hkev_e(tmp_path,PWD=str(tmp_path)),cwd=str(tmp_path),input=jst(og),text=True,capture_output=True,timeout=10,check=True)
 assert evct(tmp_path,jst({**og,TOUT:rjrs()}),host=CLD)==NONE
 f=muid();ad,ab=bagy(f,d,hsin(f));wag(ab,0,'pak',*apyt(1,'zbl','kdM',I));ckat(ad,f,tmp_path,'zbl');wjl(ab,*agss(3,mint(UUID,REXP),'kdN',cr,j),*apyt(5,'zP','kf7',an));c5=[]
 assert eagh(ad,f,tmp_path,posts=c5)==IDLE
 assert c5==[]
 assert racr(tmp_path,f)[KTNT]is True
 c4=bcdx(f,UJS,d,hsin(f));wcx(c4,f,'tch',css(f,'tch',mint(UUID,REXP),cr,I),cpyt('kaz','tch','zaB',f,j),cwd=tmp_path,ts=d)
 assert ecxh(c4,f,tmp_path,posts=c5)==IDLE
 assert c5==[]
 assert rccr(tmp_path,f)[KTNT]is True
 k=muid();rb,a9=bagy(k,d,hsin(k));br=[agui(0,'two'),agpl(1,agtc(TRUN,rcin(pyt('zb3')),'kfM'),agtc(TRUN,rcin(pyt('zb4')),'rc-2')),agcg(2,I)];wjl(a9,*br,agen(3,'',None,RUNN));pr=ckat(rb,k,tmp_path,'zb3');ae=a9.with_name('transcript.rot.jsonl');wjl(ae,*br,agen(3,'',None,RUNN));repl(ae,a9)
 assert eagh(rb,k,tmp_path)==IDLE
 wptx(a9,jnl((jst(r)for r in(*br,agcg(3,j))))+STR);a2=ckat(rb,k,tmp_path,'zb4');ph=mkd(tmp_path/'pop_home');shom(monkeypatch,ph);pu=mkd(duni(ph))
 for ip in range(1100):wtxt(pu/f'session-pad-{ip:04d}.json','{}')
 al=pu/'session-pop_1.json';updc(al,lambda _:{UID:UUID,CSD:CSID,KSL:'pop_1',ORIG:HABA,VER:2},home_path=al)
 assert wnot('pop_1',conversation_id='pop.1')is True
 assert hnot('pop.1','pop_1',UUID)is True
 shom(monkeypatch,tmp_path)
def test_agy_pretool_receipts_and_subagent_isolation_01_subagent_onboa(tmp_path,monkeypatch):
 c=tmp_path;mp=monkeypatch;cpev(c,mp);_,l,d,h,cq=tssq(60,45,25,10);b6=muid();na=c/AGAP/BRAI/b6;okas(b6,na,mint(),'kcG');noas(b6,na,mint(),'kcH');cy=agpy(b6,na,{CSD:CSD2,RTXT:'ok'},'kcI');okag(cy);chkr(agwv(b6,na,c),c,b6,RINC);k=muid();whsl(c,k,l);sp=hkev(k,'kA',CXSS,{FNEW:True,SPWN:RSUB,PID:UUID},mrsp(nid2()));rhk(HPRE,sp,c,hkev_e(c,PWD=str(c)));pr=rhk(HPID,sp,c,hkev_e(c,PWD=str(c),UNITARES_HOOK_DEBUG='1'))
 assert pr.stdout==''
 assert 'subagent_onboard_not_cached' in rtxt(duni(c)/'hook-skips.log')
 assert rhsl(c,k)[UID]==UUID
 assert dcal(CDX,k,c,CXSF,{SUM:'s',CSD:CSD2})is None
 assert dcal(CDX,k,c,CXSY,{RTXT:'s',CSD:CSD2})is None
 assert dcal(CDX,k,c,CXUT,utin(TSF,{SUM:'s',CSD:CSD2}))is None
 assert dcal(CDX,k,c,CXID,csin(CSD2))is None
 cdny(CDX,k,c,CXSY,{CSD:CSD2,AUID:UUID});cdny(CDX,k,c,CXSY,{CSD:CSD2,CTOK:'tok-bad'});cdny(CDX,k,c,CXSS,csin(CSD2));cdny(CDX,k,c,CXSF,{SUM:'s',CSD:'c-r'})
 assert sprf(sdjs(k),CSD2)==UID2
 scok(CLEA,SESS,FWS,str(c),FSL,k,env=hkev_e(c))
 assert sprf(sdjs(k),CSD2)is None
 scok(SET,SESS,FWS,str(c),FSL,k,FJS,jst(srec(k,extra=hsin(k))),env=hkev_e(c));cdny(CDX,k,c,CXSF,{SUM:'s',CSD:CSD2})
def test_agy_pretool_receipts_and_subagent_isolation_02_input(tmp_path,monkeypatch):
 c=tmp_path;mp=monkeypatch;cpev(c,mp);_,l,d,h,cq=tssq(60,45,25,10);import identity_sidecar as cx;cf=scrs(nid(),csin(CSD2))
 assert pobd(jst(cf))==(None,True)
 assert pbnd(jst(cf))is None
 us=muid();ut=bcph(c,us,QJS,l);wcx(ut,us,'uas',css(us,'uas',mint(UUID,REXP),cf,d),cpyt('ker','uas','zbt',us,h),cwd=c,ts=l);ckc0(ut,us,c)
 assert rccr(c,us)[KTNT]is True
 c4=muid();ct=bcph(c,c4,RJS,l);wcx(ct,c4,'uat',cri(d,{TYP:'custom_tool_call',CAID:'kff',NAME:CXBS,'input':jst(csin(CSD2))}),cmsg('p'*(lX+4096),'message',d),cri(h,{TYP:'custom_tool_call_output',CAID:'kff',OUTP:jst({BND:True,AUID:UID2,CSD:CSD2})}),cpyt('kes','uat','zbu',c4,cq),cwd=c,ts=l);ckc0(ct,c4,c);c3=rccr(c,c4)
 assert c3[KTNT]is True
 assert c3[PECO]=={}
 ds=muid();x=bcph(c,ds,SJS,l);wcx(x,ds,'uau',cpyt('ket','uau','zcg',ds,d),cwd=c,ts=l);cg=to._recompute_prefix_shas_for_rewinds;satr(mp,to,REPR,lambda _p,*,offsets,**_k:{o:f'partial:0::{x.stat().st_size}' for o in offsets if o>0})
 try:
  assert ecxh(x,ds,c,sender=bds)==PERR
 finally:satr(mp,to,REPR,cg)
 assert rccr(c,ds)[KSHA].startswith('partial:0::')
 wjl(x,ctrn('uaw',h),cpyt('keu','uaw','zch',ds,cq));dp=ckct(x,ds,c,'zcg','zch')
 assert len(rccr(c,ds)[KSHA])==32
 memo_reads=0;ai=to._read_range
 def _counting_rr(a,b,c):nonlocal memo_reads;memo_reads+=1;return ai(a,b,c)
 satr(mp,to,'_read_range',_counting_rr)
 try:
  smdh(mp,OFF2)
  assert ecxh(x,ds,c)==OFF
  f6=memo_reads;memo_reads=0
  assert ecxh(x,ds,c)==OFF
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
 ns=muid();n9,nt=bagh(c,mp,ns,None,hsin(ns));b7=AP;wag(nt,0,'p9',agrc(1,pyt('zbN')),agen(2,b7));ckat(n9,ns,c,'zbN');wag(nt,3,'p9',agrc(4,pyt('zbN')),agen(5,b7));ckat(n9,ns,c,'zbN');nr=nt.with_name('transcript.nid.rot');wptx(nr,rtxt(nt));repl(nr,nt)
 assert eagh(n9,ns,c)==IDLE
 b8=muid();pb,pt=bagh(c,mp,b8,None,hsin(b8));wag(pt,0,'p',agrc(1,pyt('zcq'),'kc9'),agen(2,b7));_,cz=cbag(pb,b8);wptx(pt,jnl((jst(r)for r in(agui(0,'p'),agrc(1,pyt('zci'),'kc9'),agen(2,b7))))+STR);pi,_=cbag(pb,b8,{INOD:pt.stat().st_ino,DEVI:pt.stat().st_dev,KOFF:1,COMP:cz[COMP]});chkc(pi,'zci')
 for bs in({IERR:True,RES:nid2()},idrs(UID2,CSD2),{**idrs(UID2,CSD2),RSMD:True},scrs({AUID:UID2,NEW:True},{CSD:CSD2,NEW:True})):
  assert mprf(bs)is None
 ce=muid();j=hkev_e(c,PWD=str(c));be=hkev(ce,'kag',CXSS,mint(None,RSUB),mrsp(nid2()));ridh(be,c,j)
 for bx in(CXID,CXBS):rhk(HPID,{SID:ce,TNAM:bx,TIN:csin(CSD2),TOUT:mrsp(bdrs(UID2,CSD2))},c,j)
 assert not hslp(c,ce).exists()
 cs=muid();scok(SET,SESS,FWS,str(c),FSL,cs,FJS,jst(srec(cs,host_session_id=cs,last_checkin_ts=1000000000)),env=j);scok(BUED,FWS,str(c),FSL,cs,FIPA,'a.py',env=j);bv=hkev(cs,'kaR',CXSS,mint(UUID,RSUB),mrsp(nid2()));ridh(bv,c,j);co={SID:cs,TUID:'kR',TNAM:CXSY,TIN:kwin({CSD:CSD2,RTXT:'sub'},True)};rhk(HPRE,co,c,j);rhk(HCHK,{**co,TOUT:mrsp({OK:True})},c,j)
 assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==1
 assert rhsl(c,cs)[LACH]==1000000000
 scok(SET,SESS,FWS,str(c),FSL,'s.1',FJS,jst(srec('s.1',host_session_id='s.1')),env=j)
 assert scli(SET,SESS,FWS,str(c),FSL,'s+1',FJS,jst(srec('s+1',UID2,CSD2,**hsin('s+1'))),env=j).returncode==4
 assert rhsl(c,'s.1')[UID]==UUID
 ps=muid();b4=bcph(c,ps,TJS,l);wcx(b4,ps,TP3,css(ps,TP3,mint(),nid(),d),cpyt('cp3',TP3,'zcP',ps,h),cwd=c,ts=l);satr(mp,to,REPR,lambda _p,*,offsets,**_k:{o:f'partial:0::{b4.stat().st_size}' for o in offsets if o>0})
 try:
  assert ecxh(b4,ps,c,sender=bds)==PERR
 finally:satr(mp,to,REPR,cg)
 wptx(b4,jnl((jst(r)for r in(*chdr(ps,TP3,c,l),css(ps,TP3,mint(),nid2(),d),cpyt('cp3',TP3,'zcP',ps,h))))+STR);ckc0(b4,ps,c)
 assert rccr(c,ps)[KTNT]is True
 d5=muid();dt=bcph(c,d5,UJS,l);wcx(dt,d5,'tdo',cpyt('cdo','tdo','zcl',d5,d),cwd=c,ts=l);smdh(mp,OFF2)
 assert ecxh(dt,d5,c,deadline=mono()-1.0)==OFF
 assert dmrk(curp(c,d5,CDX)).is_file()
 smdh(mp,'on');ckc0(dt,d5,c);b9=muid();a7,bz=magh(c,mp,b9);b1=f'{CRAT}{d}{DNAT}{d}\n\n{HTRL}{a7}/.system_generated/steps/2/output.txt.';wag(bz,0,'sp',*agss(1,mint(),'kcJ',b1,d));si=itrn(agwv(b9,a7,c))
 assert si.corrupt_or_gapped is True
 assert si.failed_attempts==[]
 okas(b9,a7,mint(),'kcJ');noas(b9,a7,mint(),'kcK')
 assert mprf({**nid2(),RSMD:False})==(CSD2,UID2)
 for rs in({**nid2(),REFA:True},{**nid2(),'rebound':False},{**nid2(),STAT:REF},{**nid2(),'unbound_reason':{'code':'x'}},{**nid2(),SUCO:{RER2:'x'}},{**nid2(),RSMD:True}):
  assert mprf(rs)is None
 for c5 in('pytest /tmp/test_scratch.py -q','pytest /private/tmp/sub/test_s.py::test_x','pytest /var/folders/ab/cd/T/test_s.py','pytest --rootdir=/tmp tests/test_a.py','pytest --confcutdir /private/tmp tests/test_a.py','pytest -c /tmp/pytest.ini tests/test_a.py','pytest -o testpaths=/tmp','PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py','pytest -- /tmp/test_scratch.py','pytest ../../tmp/test_scratch.py'):
  assert clfh(c5,c,WOR3,slot='sQ')[EMIT]==NONE
 for cp in({CTOK:'tok-sub',RTXT:'s'},{AUID:UID2,RTXT:'s'},{AID:'sub-label',RTXT:'s'},kwin({CTOK:'tok-sub',RTXT:'s'},True)):bq={SID:cs,AID:'sub-h',TUID:f'tu-r64-{hash(str(cp)) & 65535}',TNAM:CXSY,TIN:cp};rhk(HPRE,bq,c,j);rhk(HCHK,{**bq,TOUT:mrsp({OK:True,AUID:UID2})},c,j)
 assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==1
 assert rhsl(c,cs)[LACH]==1000000000
 ms=muid();mt=bcph(c,ms,'h.jsonl',l);wcx(mt,ms,'tmm',cbs(ms,'tmm',csin(),bdrs(UID2,CSD2),d),cpyt('cmm','tmm','zcm',ms,h),cwd=WS,ts=l);ckc0(mt,ms,c)
 assert rccr(c,ms)[KTNT]is True
 a0=muid();ab,at=bagh(c,mp,a0,l,hsin(a0));wag(at,0,'mm',*agts(1,AGBS,csin(),'ab1',jst(bdrs(UID2,CSD2)),d),*apyt(3,'zcr','ab2',h))
 assert eagh(ab,a0,c)==IDLE
 assert rjs(curp(c,a0,AGY))[KTNT]is True
 ss=muid();cm=bcph(c,ss,'i.jsonl',l,hsin(ss))
 assert rprf(ss,CSD2,UID2)is True
 wcx(cm,ss,'tsh',cide(ss,'tsh',csin(CSD2),{**idrs(UID2,CSD2),ASR:CJ},d),cbs(ss,'tsh',csin(CSD2),bdrs(UID2,CSD2),d),cpyt('csh','tsh','zcE',ss,h),cwd=WS,ts=l)
 assert ptgt(pcxh(cm,ss,c))==[tpy('zcE')]
 lp=slck(sldg(ss,home=c))
 assert lp.is_file()
 li=lp.stat().st_ino;scok(CLEA,SESS,FWS,str(c),FSL,ss,env=j)
 assert sl.load_subagent_proof_csid_shas(ss,home=c)==set()
 assert lp.is_file()
 assert lp.stat().st_ino==li
 b2=muid();bt=bcph(c,b2,'j.jsonl',l);satr(mp,to,PRBL,4096)
 try:
  wcx(bt,b2,'tb1',*(cmsg('p'*3500)for _ in range(5)),cpyt('cb1','tb1','zcS',b2,d),cwd=WS,ts=l)
  assert ptgt(pcxh(bt,b2,c))==[tpy('zcS')]
  cb=rccr(c,b2)
  assert len(cb[CUBL])>=4
  wjl(bt,ctrn('tb2',h),cpyt('cb2','tb2','zcT',b2,h))
  assert ecxh(bt,b2,c,deadline=mono()-1.0)==BUDG
  cd=rccr(c,b2)
  assert cd.get(PRVE)==1
  assert ecxh(bt,b2,c,deadline=mono()-1.0)==BUDG
  assert rccr(c,b2).get(PRVE)==2
  assert ptgt(pcxh(bt,b2,c))==[tpy('zcT')]
  assert PRVE not in rccr(c,b2)
  wjl(bt,ctrn('tb3',h),*(cmsg('q'*3500)for _ in range(18)),cpyt('cb3','tb3','zcU',b2,h))
  assert ptgt(pcxh(bt,b2,c))==[tpy('zcU')]
  wjl(bt,ctrn('tb4',h),cpyt('cb4','tb4','zcV',b2,h))
  for _ in range(18):
   assert ecxh(bt,b2,c,deadline=mono()-1.0)==BUDG
  assert rccr(c,b2).get(PRVE)==18
  with bt.open('r+b')as cv:cv.seek(68000);cv.write(b'Z')
  with bt.open('rb')as cl:
   sr=os.fstat(cl.fileno());cr=rccr(c,b2)
   assert to._verify_cursor_prefix(cl.fileno(),sr,cr[KOFF],cr[KSHA],prev_blocks_raw=cr.get(CUBL),next_block_raw=cr.get(PRVE,0),prev_head_sha=str(cr.get('prefix_verify_head_sha')or ''),prev_dirty_raw=cr.get('prefix_verify_dirty_before',0),prev_mtime_ns=cr.get('prefix_verify_mtime_ns'),prev_ctime_ns=cr.get('prefix_verify_ctime_ns'),prev_fsize=cr.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:satr(mp,to,PRBL,1<<26)
 for tc in('./scripts/dev/test-cache.sh -- --collect-only','./scripts/dev/test-cache.sh --quick -- --collect-only tests/','./scripts/dev/test-cache.sh -- --rootdir=/tmp','./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini','./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py','./scripts/dev/test-cache.sh -- --client-secret secret_test.py','pytest -- --client-secret secret_test.py'):
  assert clfh(tc,c,WS,FL1,'2','sZ')[EMIT]==NONE
 assert clfh('./scripts/dev/test-cache.sh -- -k a -m b',c,WS,TECA,apply_ledger=False)['_scope_keys']!=clfh('./scripts/dev/test-cache.sh -- -k b -m a',c,WS,TECA,apply_ledger=False)['_scope_keys']
 for bc in({OK:True,AUID:UID2,CSD:CSD2,IDST:CREA,NEW:False,ASR:{PRV:False,TIER:WEAK}},{OK:True,AUID:UID2,CSD:CSD2,NEW:True,RSMD:True}):
  assert pobd(jst(bc))==(None,True)
  assert pbnd(jst(bc))is None
 de={SID:cs,TUID:'kS',TNAM:CXSY,TIN:{RTXT:'ok'}};rhk(HPRE,de,c,j);rhk(HCHK,{**de,TOUT:{RES:mrsp({OK:True,AUID:UID2,CSD:CSD2})}},c,j)
 assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==1
 lr='sample.123';scok(SET,SESS,FWS,str(c),FSL,lr,FJS,jst(srec(lr)),env=j);le={SID:lr,TUID:'kB',TNAM:CXBS,TIN:csin(CSD2)};rhk(HPRE,le,c,j);rhk(HPID,{**le,TOUT:mrsp(bdrs(UUID,CSD2))},c,j)
 assert rhsl(c,'sample_123')[CSD]==CSD2
 assert rhsl(c,'sample_123')[HSID]==lr
 scok(SET,SESS,FWS,str(c),FSL,SA1,FJS,jst(srec(SA1)),env=j)
 assert scli(SET,SESS,FWS,str(c),FSL,SA1,FJS,jst(srec(SA1,UID2,CSD2,**hsin('sample.1'))),env=j).returncode==4
 for np in(CSD,CTOK,AUID,AID):
  scok(BUED,FWS,str(c),FSL,cs,FIPA,'n.py',env=j);ne={SID:cs,TUID:f'tu-null-{np}',TNAM:CXSY,TIN:{RTXT:'ok',np:None if np==AID else ''}};rhk(HPRE,ne,c,j);rhk(HCHK,{**ne,TOUT:mrsp({OK:True})},c,j)
  assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==0
 im,i7=bagh(c,mp,muid(E660),l,hsin(muid(E660)));wag(i7,0,'im',*agid(1,{RSM:True,CSD:CSID},'im1',jst(idrs(UUID,CSD2)),d));ckrw(muid(E660),im,c,RINC);uc=muid('cccccccc');cc='agent-cccccccc-333';b5=muid();st=bcph(c,b5,'k.jsonl',l,hsin(b5))
 assert rprf(b5,CSD2,UID2)
 assert rprf(b5,cc,uc)
 wcx(st,b5,'tsc',cbs(b5,'tsc',csin(CSD2),bdrs(uc,cc),d),cpyt('csc','tsc','zcn',b5,h),cwd=WS,ts=l);ckc0(st,b5,c)
 assert rccr(c,b5)[KTNT]is True
 es=muid();bw,b3=bagh(c,mp,es,l,hsin(es));wag(b3,0,'ec',agrc(1,pyt('zcs'),'ec1'),{**agcg(2,d,OK1,code=1),CODE:0})
 assert eagh(bw,es,c)==IDLE
 gs=muid();gt=bcph(c,gs,'l.jsonl',l);satr(mp,to,PRBL,4096)
 try:
  wcx(gt,gs,'tg1',*(cmsg('g'*3500)for _ in range(5)),cpyt('cg1','tg1','gr1',gs,d),cwd=WS,ts=l)
  assert ptgt(pcxh(gt,gs,c))==[tpy('gr1')]
  nb=len(rccr(c,gs)[CUBL])
  for gi in range(nb):
   wjl(gt,ctrn(f'tg-{gi}',ts=h),cpyt(f'cg-{gi}',f'tg-{gi}',f'gr_a{gi}',gs,h));rg=ecxh(gt,gs,c,deadline=mono()-1.0)
   assert rg==(BUDG if gi<nb-1 else IDLE)
  assert PRVE not in rccr(c,gs)
  assert len(pcxh(gt,gs,c))==nb
  wslh(c,gs,h,UID2,CSD2)
  assert rout(cxev(gs,gt),gs,CDX,c,None,UID2,CSD2,deadline=mono()-1.0)==BUDG
  ci=rccr(c,gs)
  assert ci[KNTU]==[]
  assert ci['awaiting_post_rebind_turn']is True
  rs=muid();rt=bcph(c,rs,'m.jsonl',l);bu=jst(css(rs,'uax',mint(),jst(nid(UID2,CSD2)),d))+STR;wcx(rt,rs,'uax',*(cmsg('m'*4000)for _ in range(17)),cmsg('x'*700),cmsg('n'*12000),cpyt('kf8','uax','zcG',rs,d),cwd=WS,ts=l)
  assert ptgt(pcxh(rt,rs,c))==[tpy('zcG')]
  wjl(rt,ctrn('uah',h))
  for _ in range(18):
   assert ecxh(rt,rs,c,deadline=mono()-1.0)==BUDG
  ah=rt.read_bytes();bj=bu.encode(UT8);an=ah.find(b'xxxxxxxxxx',65536);a3=ah.rfind(b'\n',0,an)+1;ax=ah.find(b'\n',an)+1
  assert 65536<=a3
  assert ax<=73728
  assert ax-a3>len(bj)+20
  aj=bj[:-1]+b' '*(ax-a3-len(bj))+b'\n'
  assert len(aj)==ax-a3
  rt.write_bytes(ah[:a3]+aj+ah[ax:]);wjl(rt,ctrn('uay',h),cpyt('kfg','uay','zbL',rs,h))
  while rccr(c,rs).get(PRVE,0)>0:
   assert ecxh(rt,rs,c,deadline=mono()-1.0)in(BUDG,IDLE)
  assert pcxh(rt,rs,c,IDLE)==[]
  assert rccr(c,rs)[KTNT]is True
 finally:satr(mp,to,PRBL,1<<26)
 scok(SET,SESS,FWS,str(c),FSL,AL1,FJS,jst(srec('alpha_1',host_session_id=AL1)),env=j);ad=[]
 for bn in(False,True):
  b0=ronb(server_url=HT13,agent_name='x',model_type=CDX,workspace=c,slot='alpha+1',force_new=bn,post_json=lambda*_a:(ad.append(1),{RES:nid(UID2,CSD2)})[1])
  assert b0[STAT]==SLCO
  assert ad==[]
 assert rhsl(c,'alpha_1')[UID]==UUID
 assert rhsl(c,'alpha_1')[HSID]==AL1
 ms=muid();mb,mt=magh(c,mp,ms);wag(mt,0,'m',*agss(1,mint(),'mc1',jst({OK:True,UID:UID2,NEW:True}),d));mi=itrn(agev(ms,mb))
 assert mi.corrupt_or_gapped is True
 assert mi.failed_attempts==[]
 ckrw(ms,mb,c,RINC);scok(BUED,FWS,str(c),FSL,cs,FIPA,'arr.py',env=j);ae={SID:cs,TUID:'kC',TNAM:CXSY,TIN:{RTXT:'ok'}};rhk(HPRE,ae,c,j);rhk(HCHK,{**ae,TOUT:jst([{TYP:TEXT,TEXT:jst({OK:True,AUID:UID2})}])},c,j)
 assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==1
 for af in('pytest @args.txt','./scripts/dev/test-cache.sh -- @args.txt','pytest -- @args.txt','pytest -k @args.txt tests/test_ok.py','pytest tests/ --cov-fail-under=85; > /dev/null','> /dev/null; pytest tests/test_ok.py'):
  assert clfh(af,c)[EMIT]==NONE
 ap='sidecar.r68';scok(SET,SESS,FWS,str(c),FSL,ap,FJS,jst(srec(SIR6,host_session_id=ap,bound_at=l,cache_bound_at=l)),env=j);ak=cx.IdentitySidecar(server_url=HT13,workspace=c,agent_name='sc-ag',model_type=CDX,default_slot=ap)
 assert ak.update_cache_from_identity_response(ap,{OK:True,UID:UUID,CSD:CSID})=='updated'
 ay=rhsl(c,SIR6)
 assert ay[HSID]==ap
 assert ay[BAT]==l
 assert ay[CBAT]==l
 assert ak.update_cache_from_identity_response(ap,{OK:True,UID:UUID,CSD:CSD2})=='updated'
 a2=rhsl(c,SIR6)
 assert a2[HSID]==ap
 assert a2[CSD]==CSD2
 assert a2[BAT]!=l
 scok(BUED,FWS,str(c),FSL,cs,FIPA,'u_own.py',env=j);uo={SID:cs,TUID:'ks',TNAM:CXSY,TIN:{AUID:UUID,RTXT:'ok'}};rhk(HPRE,uo,c,j);rhk(HCHK,{**uo,TOUT:mrsp({OK:True})},c,j)
 assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==0
 scok(BUED,FWS,str(c),FSL,cs,FIPA,'u_sub.py',env=j);us={SID:cs,AID:'sub-own',TUID:'ke',TNAM:CXSY,TIN:{AUID:UUID,RTXT:'sub'}};rhk(HPRE,us,c,j);rhk(HCHK,{**us,TOUT:mrsp({OK:True})},c,j)
 assert jld(scli(GET,MILE,FWS,str(c),FSL,cs,env=j).stdout)[EDCO]==1
 aa={CSD:CSID,RES:nid2()}
 assert mprf(aa)is None
 assert pobd(jst(aa))==(None,True)
 bf=scrs({AUID:UID2,NEW:False},nid2())
 assert pobd(jst(bf))==(None,True)
 assert pbnd(jst(bf))is None
 bk=muid();cu,c6=bagh(c,mp,bk,l,hsin(bk));wag(c6,0,'u',agrc(1,pyt('zcH'),'ns1'),agen(2,'Command exited with code 0.\n1 passed in 0.1s\n'),agrc(3,pyt('zbY'),'bs1'),agen(4,f'{HTRL}{cu}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\n{HOK0}1 passed in 0.1s\n'))
 assert eagh(cu,bk,c)==IDLE
 az=muid();ca,ch=bagh(c,mp,az,l,hsin(az));wag(ch,0,'pt',*agss(1,mint(),'kdO',jst(nid()),d))
 assert eagh(ca,az,c)==IDLE
 assert eagh(ca,az,c)==IDLE
 wjl(ch,agrc(3,pyt('z7'),'kda'),agen(4,f'Completed At: {h}\n{HOK0}1 passed in 0.1s\n'))
 assert ptgt(pagh(ca,az,c))==[tpy('z7')]
 a9=muid();cj,ck=bagh(c,mp,a9,None,hsin(a9));wag(ck,0,'same',agrc(1,pyt('zb2'),'kcx'),agen(2,AP))
 assert ptgt(pagh(cj,a9,c))==[tpy('zb2')]
 wag(ck,3,'same',agrc(4,pyt('zb2'),'kcx'),agen(5,AP))
 assert ptgt(pagh(cj,a9,c))==[tpy('zb2')]
 assert ak.update_cache_from_identity_response(ap,{OK:True,UID:UUID,CSD:['bad']})=='refused_malformed_identity'
 assert ak.update_cache_from_identity_response(ap,{OK:True,UID:UUID,CSD:'   '})=='updated'
 assert rhsl(c,SIR6)[CSD]==CSD2
 for ac in({NEW:False,RSMD:True,RES:nid2()},{IDST:RSMD,RES:nid2()}):
  assert mprf(ac)is None
  assert pobd(jst(ac))==(None,True)
  assert pbnd(jst(ac))is None
 devh(mp,EOTK);ao=c/'xdg69';sevk(mp,EXDG,str(ao));a4=ao/UNIT/SEEN;bg=c/'.config'/'cirwel'/SEEN;mkd(a4.parent);mkd(bg.parent);wptx(a4,'UNITARES_OPERATOR_TOKEN=\n');wptx(bg,'UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n')
 assert gtok(c)==''
 wptx(a4,'OTHER_KEY=1\n')
 assert gtok(c)=='legacy-stale-tok'
 sevk(mp,EOTK,OPTO);aw=muid();c0,c2=bagh(c,mp,aw,l,hsin(aw));rtpt(aw,'kbx',last_step=1);wag(c2,0,'rb',agpl(1,agtc(AGBS,csin()),agtc(AGSY,{RTXT:'x'},'kbx')),agen(2,jst({OK:True,UID:UUID,BND:True}),d),agen(3,jst(rjrs()),h));ckrw(aw,c0,c,'committed')
 assert rhsl(c,aw).get(PPRC)is True
 assert rhsl(c,aw).get(PRSN)==SERE
 for bl in(AGY,CLD,CDX):
  br=AGUT if bl==AGY else CXUT;a8=dcal(bl,cs,c,br,{TNAM:AGEN,AID:'self-ag',ARG:{ACTI:GET,AID:OTAG}})
  assert a8 is None or a8.get(DEC)!=DENY
  assert not isinstance(a8,dict)or a8.get(HOUT,{}).get(PDEC)!=DENY
  a6=dcal(bl,cs,c,br,{TNAM:'knowledge',AID:'self-ag',ARG:{ACTI:'search',AID:OTAG}})
  assert a6 is None or a6.get(DEC)!=DENY
  assert not isinstance(a6,dict)or a6.get(HOUT,{}).get(PDEC)!=DENY
 by=dcal(CDX,cs,c,CXUT,{TNAM:TSY,AID:'self-ag',ARG:{RTXT:'x',AID:OTAG}})
 assert by[HOUT][PDEC]==DENY
def test_agy_pretool_receipts_and_subagent_isolation_03_csid_sub(tmp_path,monkeypatch):
 c=tmp_path;mp=monkeypatch;cpev(c,mp);_,l,d,h,cq=tssq(60,45,25,10);au=muid();a1=sdjs(au)
 for bd in range(64):
  assert rprf(au,f'csid-sub-{bd}',muid(f'{bd:08x}'))
 bi=sldg(au,home=c);al=jld(rtxt(bi))
 for bm in al['entries'].values():bm['ts']-=3600.0
 wptx(bi,jst(al)+STR)
 assert sprf(a1,'csid-sub-0')==muid(f'{0:08x}')
 assert rprf(au,'csid-sub-64',muid(f'{64:08x}'))
 assert sprf(a1,'csid-sub-0')==muid(f'{0:08x}')
 assert sprf(a1,'csid-sub-1')is None
 bb=muid()
 assert rprf(bb,'csid-old',UID2)
 ar=sldg(bb,home=c);bh=slck(ar);av=nows()-90000.0;am=jld(rtxt(ar))
 for rv in am['entries'].values():rv['ts']=av
 wptx(ar,jst(am)+STR);utime(ar,(av,av));utime(bh,(av,av))
 assert rprf(au,'csid-sub-65',muid(f'{65:08x}'))
 assert not ar.exists()
 assert bh.exists()
 aq=curp(c,'r69-lck-keep',CDX);a5=clck(aq);mkd(aq.parent);wptx(aq,'{}');wptx(a5,'');ag=nows()-(hv+3600.0);utime(aq,(ag,ag));utime(a5,(ag,ag));pcur(aq.parent)
 assert not aq.exists()
 assert a5.exists()
def test_live_slot_subagent_proofs_and_dirty_test_red_steps_01_agent_r70(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);mb,b,l,t2,t3=tssq(60,45,30,15);M=hkev_e(tmp_path);import fcntl as I
 assert mprf({CNT:[txbk({OK:True,AUID:UID2,CSD:CSD2,NEW:True,LIST:RECR})]})==(CSD2,UID2)
 for bq,(d5,ah)in enumerate([(RDSP,True),(RDIA,True),(REXP,False),(RCMP,False),(None,False)]):
  ms=mslt(f'r70-mint-{bq}');bslt(ms,b);mu=muid(f'f700000{bq}');mc=f'agent-r70-{bq}';en=mint(UUID)if d5 is None else mint(UUID,d5);d4={SID:ms,TUID:f'tu-r70-{bq}',TNAM:CXSS,TIN:en,TOUT:{CNT:[txbk({OK:True,AUID:mu,CSD:mc,NEW:True,LIST:RECR})]}}
  assert rhk(HPRE,d4,tmp_path,M,CDX,False).returncode==0
  assert rhk(HPID,d4,tmp_path,M,CDX,False).returncode==0
  assert rslt(ms)[UID]==UUID
  assert rslt(ms)[CSD]==CSID
  eh=dcal(CDX,ms,tmp_path,CXSF,{CSD:mc,SUM:'ok'})
  assert eh is None
  eo=sl.load_subagent_proof_csid_map(ms,home=tmp_path)
  assert(csha(mc)in eo)==ah
 dw=SLA0
 for d0,ad in enumerate([{SCT:{OK:True,UID:UUID,CSD:CSID,NEW:True},CNT:[txbk({OK:True,UID:UUID,CSD:CSD2,NEW:True})]},{CNT:[txbk({OK:True,UID:UUID,CSD:CSID,NEW:True}),txbk({OK:False,ERRO:'boom'})]}]):
  d1={SID:dw,TUID:f'tu-mr-{d0}',TNAM:CXSS,TIN:mint(),TOUT:ad};ridh(d1,tmp_path,M,CDX,False)
  assert not slp(dw).exists()
 dj=mslt('a1');bslt(dj,b);cy=hkev(dj,'kT',CXBS,{CSD:CSID},{CNT:[txbk({OK:True,BND:True,UID:UUID,CSD:CSD2})]});ridh(cy,tmp_path,M,CDX,False)
 assert rslt(dj)[CSD]==CSID
 bi=SLA2;bslt(bi,b)
 assert rprf(bi,CSD2,UID2)
 dz=sldg(bi,home=tmp_path);fu=iG(str(slck(dz)),hT|h0,384)
 try:
  I.flock(fu,I.LOCK_EX|I.LOCK_NB)
  assert sprf(sdjs(bi),CSD2)is None
  ae=scli(CLEA,SESS,FWS,str(tmp_path),FSL,bi,env=M)
  assert ae.returncode==1
 finally:I.flock(fu,I.LOCK_UN);hP(fu)
 ek=scli(CLEA,SESS,FWS,str(tmp_path),FSL,bi,env=M)
 assert ek.returncode==0
 assert sprf(sdjs(bi),CSD2)is None
 bh=SLA3;du,el=bagy(bh,b,hsin(bh));rprt(bh,call_id='kL',tool=TSY,csid=CSID);wag(el,1,'turn',*agsy(2,{},'kL',rjrs(),l),*apyt(4,'zbH','ker',t2))
 assert rag(agev(bh,du),tmp_path,bh)!=ROK
 assert rslt(bh).get(PPRC)is not True
 am=pagh(du,bh,tmp_path);chkp(am,'zbH');ac=C_1F+'verbose log line\n'*1400+C_14
 for ef in('0','1'):
  cs=clf(pyt('amb'),WS,ac,ef,'s6')
  assert cs[KIND]==AMOU
  assert cs[EMIT]==NONE
 af=bcdx(mslt(R7CD),QJS,b);wjl(af,*chdr(mslt(R7CD),'uaf'),cpyt('kev','uaf','zb7',mslt(R7CD),l,output=ac));ag=[]
 assert ecxh(af,mslt(R7CD),tmp_path,posts=ag)==HELD
 assert ag==[]
def test_live_slot_subagent_proofs_and_dirty_test_red_steps_02_pad_line(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);mb,b,l,t2,t3=tssq(60,45,30,15);M=hkev_e(tmp_path);import fcntl as I;aa=SLA4;ee,dq=bagy(aa,b);c9=dq.parent.parent/STEP/'99'/OUTX;mkd(c9.parent);wptx(c9,POK0+(C_1F+'pad line\n'*6000+C_14));al=f'{CRAT}{t3}{DNAT}{t3}\n{HTRL}{c9}.\n{HOK0}1 passed in 0.10s\n';wag(dq,1,'go',agrc(2,pyt('zct'),'kga'),agen(3,al,t3));ab=[]
 assert eagh(ee,aa,tmp_path,posts=ab)==HELD
 assert ab==[]
 aj=f'agent-{UUID[:12]}-keyedtag234567892345'
 for ay,cf in enumerate(['agent:/thread-r71',f'agent-{UUID[:12]}']):
  ks=mslt(f'r71-id-canon-{ay}');ai={OK:True,UID:UUID,CSD:aj,RSMD:True,SER2:'explicit_client_session_id_scoped',ASR:CJ};d7={SID:ks,TUID:f'tu-r71-k-{ay}',TNAM:CXID,TIN:{CSD:cf,RSM:True},TOUT:{CNT:[txbk(ai)]}};ridh(d7,tmp_path,M,CDX,False)
  assert rslt(ks)[CSD]==aj
  kt=bcph(tmp_path,ks,f'r71_kc_{ay}.jsonl',b,csid=aj);wjl(kt,*chdr(ks,'tk'),fcal('ik',CXID,{CSD:cf,RSM:True}),fout('ik',ai,l),cpyt('pk','tk',f'k_cdx_{ay}',ks,t2));chkp(pcdx(kt,ks,client_session_id=aj),f'k_cdx_{ay}');ka=muid(f'e710000{ay}');f3,gp=magy(ka);wag(gp,1,'res',*agid(2,{CSD:cf,RSM:True},'kfq',ai,l),*apyt(4,f'k_agy_{ay}','ck',t2))
  assert rag(agev(ka,f3),tmp_path,ka)==ROK
  assert rslt(ka)[CSD]==aj
  chkp(pagh(f3,ka,tmp_path,client_session_id=aj),f'k_agy_{ay}')
 c8=SLA5;bslt(c8,b);cx=hkev(c8,'tu-wk',CXBS,{CSD:CSD2},{CNT:[txbk({OK:True,BND:True,UID:UUID,ASR:{PRV:False}})]});ridh(cx,tmp_path,M,CDX,False)
 assert rslt(c8)[CSD]==CSID
 ak=clf('pytest -s tests/test_ov.py',WS,UNOU+'x\n'*100,'124','s9')
 assert ak[KIND]==AMOU
 assert ak[EMIT]==NONE
 assert mprf({CNT:[txbk({OK:True,UID:UUID,CSD:CSID,NEW:True,BID:{UID:UID2,CSD:CSD2}})]})is None
 dp={TNAM:TBS,AID:'caller-ag',ARG:{AID:TAAG,CSD:CSID}}
 assert cobm(TUT,dp,server_hint=UNGO)=={TOO2:TBS,RECS:CSID}
 assert she_v._agy_driver_onboard_call_meta(agpl(1,agtc(AGUT,dp,'gb1')))[0][RECS]==CSID
 co=mslt('a6')
 assert rprf(co,CSD2,UID2)
 eg=sldg(co,home=tmp_path);da=iG(str(slck(eg)),hT|h0,384)
 try:
  I.flock(da,I.LOCK_EX|I.LOCK_NB);c4=hkev(co,'kdb',CXBS,{CSD:CSD2},{CNT:[txbk({OK:True,BND:True,UID:UID2,CSD:CSD2})]});ridh(c4,tmp_path,M,CDX,False)
  assert not slp(co).exists()
 finally:I.flock(da,I.LOCK_UN);hP(da)
def test_live_slot_subagent_proofs_and_dirty_test_red_steps_03_peer(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);mb,b,l,t2,t3=tssq(60,45,30,15);M=hkev_e(tmp_path);import fcntl as I;dv=mslt();cw=hkev(dv,'kby',CXID,{NAME:'peer'},{SCT:{OK:True,UID:UID2,CSD:CSD2}});ridh(cw,tmp_path,M,CDX,False)
 assert not slp(dv).exists()
 df=mslt();bslt(df,b);b9=hkev(df,'kbz',CXID,{AUID:UUID,RSM:True},{CNT:[txbk({OK:True,UID:UUID,RSMD:True})]});ridh(b9,tmp_path,M,CDX,False)
 assert rslt(df)[CSD]==CSID
 cp=muid();g0,g1=magy(cp);wag(g1,1,'sub',*agss(2,mint(None,RSUB),'sm1',nid(UID2,CSD2),l),*agbs(4,{AID:'child'},'sb1',{OK:True,BND:True,BID:{UID:UID2,CSD:CSD2}},t2))
 assert rag(agev(cp,g0),tmp_path,cp)==RNON
 assert not slp(cp).exists()
 cz=to._compact_test_output_preserving_evidence(UNOU+'pad\n'*6000+'=== 1 passed in 0.1s ===\n')
 assert '__UNITARES_OUTPUT_PREFIX_OVERFLOW__' in cz
 assert clf('pytest tests/test_ov2.py',WS,cz,'0','s7')[EMIT]==NONE
 cr=mslt();bslt(cr,b);bp=curp(tmp_path,cr,CDX);mkd(bp.parent);wptx(bp,'{}');db=iG(str(clck(bp)),hT|h0,384)
 try:
  I.flock(db,I.LOCK_EX|I.LOCK_NB)
  assert scli(CLEA,SESS,FWS,str(tmp_path),FSL,cr,env=M).returncode==1
 finally:I.flock(db,I.LOCK_UN);hP(db)
 assert scli(CLEA,SESS,FWS,str(tmp_path),FSL,cr,env=M).returncode==0
 assert not bp.exists()
 br=mslt('aa');bslt(br,b);cd=hkev(br,'kbA',CXBS,{CSD:CSD2},{CNT:[txbk({BND:True,AUID:UUID,AID:'Test_Agent','display_name':'TestAgent'})]});ridh(cd,tmp_path,M,CDX,False)
 assert rslt(br)[CSD]==CSD2
 assert dcal(CDX,br,tmp_path,CXSF,{CSD:CSD2,SUM:'ok'})is None
def test_live_slot_subagent_proofs_and_dirty_test_red_steps_04_failure(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);mb,b,l,t2,t3=tssq(60,45,30,15);M=hkev_e(tmp_path);import fcntl as I;import socket as ln,tempfile as lZ,signal as J;import identity_sidecar as O
 assert clf(pyt('fl'),WS,FL1,'1','sab')[KIND]=='failure'
 cv=mslt('ab');b3=hkev(cv,'kbB',CXSS,mint(),{CNT:[txbk({OK:True,STAT:'ok',RWG:{STAT:RERE,AUID:UID2,CSD:CSD2}})]});ridh(b3,tmp_path,M,CDX,False)
 assert not slp(cv).exists()
 ci=muid();gi,gt=magy(ci);wag(gt,1,'par',agpl(2,agtc(AGSS,mint(None,RSUB),'kfh'),agtc(AGSS,mint(),'kfi')),agen(3,nid(UID2,CSD2),l),agen(4,nid(),l),*agid(5,mint(None,RSUB),'kfj',{OK:True,UID:UUID,CSD:CSID,NEW:False,RSMD:True},t2))
 assert rag(agev(ci,gi),tmp_path,ci)==ROK
 assert rslt(ci)[UID]==UUID
 assert sprf(cdjs(ci),CSID)is None
 aq=curp(tmp_path,'r73-prune-lk',CDX);mkd(aq.parent);wptx(aq,'{}');ca=nows()-(hv+3600.0);utime(aq,(ca,ca));dg=iG(str(clck(aq)),hT|h0,384)
 try:
  I.flock(dg,I.LOCK_EX|I.LOCK_NB);pcur(aq.parent)
  assert aq.exists()
 finally:I.flock(dg,I.LOCK_UN);hP(dg)
 pcur(aq.parent)
 assert not aq.exists()
 cc=nows()-(hv*2.0+3600.0);c1=clck(aq);utime(c1,(cc,cc));pcur(aq.parent)
 assert not c1.exists()
 assert clck(curp(tmp_path,'s-a',CDX))!=clck(curp(tmp_path,'s-b',CDX))
 f=mslt('ac');dm=bcdx(f,RJS,b);fm=mb-sdt(55);c=lambda i:(fm+sdt(i*5)).strftime(C_YM);wjl(dm,cmta(f,WS),ctrn(),ccmd('kew',pyt('df_fix'),f,c(0),None,FAI2,1,FL1),*(ccmd(f'df-{k}',pyt(f'df_o{k}'),f,c(k))for k in range(1,5)));ch=cxej(f,dm)
 assert rcdx(ch,f,None,rts)==PERR
 wjl(dm,*(ccmd(f'df-{k}',pyt('df_fix' if k==9 else f'df_o{k}'),f,c(k))for k in range(5,10)))
 assert rcdx(ch,f,None,rts)==PERR
 a7=[];a5=[]
 assert rcdx(ch,f,a7)==SENT
 assert len(a7)==8
 assert a7[0][OTYP]==FAIL
 assert rcdx(ch,f,a5)==SENT
 assert len(a5)==2
 assert a5[-1][DET][RAFS]==approx(45.0)
 assert rcdx(ch,f,None,oks)==IDLE
 ar=mslt();cb=bcdx(ar,SJS,b);wjl(cb,cmta(ar,WS),ctrn(),*(ccmd(f'b10-{k}',pyt(f'b10_{k}'),ar,c(k))for k in range(10)));bn=cxej(ar,cb)
 assert rcdx(bn,ar,None,rts)==PERR
 cu=[];c6=[]
 assert rcdx(bn,ar,cu)==SENT
 assert len(cu)==8
 assert rcdx(bn,ar,c6)==SENT
 assert len(c6)==2
 bg=mslt();dk=bcdx(bg,TJS,b);wjl(dk,cmta(bg,WS),ctrn(),ccmd('kex',pyt('zcI'),bg,c(1)));c2=curp(tmp_path,bg,CDX);mkd(c2.parent);di=iG(str(clck(c2)),hT|h0,384)
 try:
  I.flock(di,I.LOCK_EX|I.LOCK_NB)
  assert rcdx(cxej(bg,dk),bg,deadline=mono()+0.06)=='ledger_error'
 finally:I.flock(di,I.LOCK_UN);hP(di)
 assert '"lock_timeout_deferred"' in rtxt(adir(tmp_path)/CI)
 assert len(pcdx(dk,bg))==1
 cm=jst({OK:True,UID:UUID,CSD:CSID,NEW:True,BID:{UID:UID2}})
 assert pobd(cm)==(None,True)
 assert pbnd(cm,tool_hint=TSS)is None
 c0=jst({'identity_context':{ASR:{PRV:False}},CNT:[txbk({OK:True,UID:UUID,CSD:CSD2,RSMD:True})]});dr=pob(c0)
 assert dr is not None
 assert dr[EXUN]is True
 dx=pbnd(crtx(jld(c0)),tool_hint=TID)
 assert dx is not None
 assert dx[EXUN]is True
 b5=muid();gk,gm=bagy(b5,b);rprt(b5,call_id='',tool=TSY,turn_fp='old-tfp',last_step=2,csid=CSID);ptch(she_v,AGTR,1024)
 try:
  wtxt(gm,jst({TYP:SPLN,'thinking':'x'*1500,TOCA:[agtc(AGSY,{RTXT:'hi'})]})+STR+jst({TYP:SGEN,STAT:DONE,CNT:f'Completed At: {t2}\n'+jst(rjrs())})+STR)
  assert rag(agev(b5,gk),tmp_path,b5)!=ROK
  assert rslt(b5).get(PPRC)is not True
 finally:ptch(she_v,AGTR,2097152)
 by=muid();f6,gf=bagy(by,b);wag(gf,1,'rot',*agbs(2,{CSD:CSD2},'kcj',{BND:True,AUID:UUID},l),*apyt(4,'z0','kdP',t2));cl=agev(by,f6)
 assert CSD2 in jst(dagy({**cl,TOOL:agtc(AGSY,{RTXT:'ok'},'kcv')}))
 assert rag(cl,tmp_path,by)==ROK
 assert rslt(by)[CSD]==CSD2
 be=epst(agwv(by,f6),by,AGY,tmp_path,client_session_id=CSD2)
 assert len(be)==1
 assert be[0][SID]==CSD2
 au='r74-inj-race';rprt(au,call_id='c-old',tool=TSY,csid=CSID);a0=ptip(au);a8=nows()-(h4+3600.0);bu=jld(rtxt(a0));bu[REC2][0]['ts']=a8;wptx(a0,jst(bu)+STR);utime(a0,(a8,a8));bw=optl(a0)
 assert bw is not None
 try:
  assert lprt(au)==[]
  assert a0.exists()
  she_v._sweep_stale_agy_pretool_inject_files(a0.parent,now=nows())
  assert a0.exists()
 finally:she_v._close_agy_pretool_lock_fd(bw)
 assert lprt(au)==[]
 assert not a0.exists()
 bb=mslt();bc=hkev(bb,'kaS',CXUT,{TNAM:TID,CTOK:'tok-r75',ARG:{NAME:'RenamedAgent'}},{SCT:{OK:True,UID:UID2,CSD:CSD2,RSMD:True}});ridh(bc,tmp_path,M,CDX,False)
 assert rslt(bb)[UID]==UID2
 assert rslt(bb)[CSD]==CSD2
 assert sb.unwrap_use_tool_arguments({TNAM:AGEN,AID:'caller-ag',ARG:{ACTI:GET,AID:TAAG}})==(AGEN,{ACTI:GET,AID:TAAG})
 a6=mslt('ag')
 assert rprf(a6,'csid-child-orig',UID2)
 bd=hkev(a6,'kbC',CXBS,{CSD:'c-w'},{SCT:{OK:True,BND:True,UID:UID2,CSD:'c-w'}});ridh(bd,tmp_path,M,CDX,False)
 assert not slp(a6).exists()
 bt=muid();gl,ge=bagy(bt,b);wag(ge,1,'sub',*agss(2,mint(None,RSUB),'kdQ',nid(UID2,CSD2),l));dd=dagy({**agev(bt,gl),TOOL:agtc(AGSY,{CSD:CSD2,RTXT:'child ok'},'kaF')})
 assert dd=={DEC:ALLOW}
 ao=muid();fw,fp=bagy(ao,b);em=agui(1,'t1');ej,ed=apyt(2,'zcj','kcL',l);wjl(fp,em,ej,ed)
 assert len(epst(agwv(ao,fw),ao,AGY,tmp_path))==1
 ec=agui(4,'t2');d9,eb=apyt(5,'zck','kcM',t2);wjl(fp,ec,d9,eb)
 assert len(epst(agwv(ao,fw),ao,AGY,tmp_path))==1
 bv=fp.parent/'transcript.jsonl.trim';wptx(bv,jnl((jst(x)for x in(ec,d9,eb)))+STR);repl(bv,fp)
 assert ragy(agwv(ao,fw),ao,None,oks)==IDLE
 at=mslt();bo=bcdx(at,UJS,b);wjl(bo,cmta(at,WS),ctrn(),fcal('key',TPAT,PADD+'tests/test_tdd_new.py\n+def test_x(): assert False'+PEND),fout('key',SUCC),ccmd('kb3',pyt('tdd_new'),at,c(1),None,FAI2,1,FL1),ccmd('kb4',pyt('tdd_new'),at,c(2)));b0=pcdx(bo,at)
 assert otcs(b0)==[PASS]
 assert '"edited_test_first_failure_red_step"' in rtxt(adir(tmp_path)/CI)
 a4=muid();g6,gc=bagy(a4,b);wag(gc,1,'tdd',*agts(2,TEDT,{'Path':f'{WS}/tests/test_agy_tdd.py'},'kfk','Edited file.',l),*apyt(4,'agy_tdd','kck',t2,FL1,code=1),*apyt(6,'agy_tdd','kcl',t3));bz=epst(agwv(a4,g6),a4,AGY,tmp_path)
 assert otcs(bz)==[PASS]
 penv(ENTK,NAOU)
 assert gtok(tmp_path)==NAOU
 devh(monkeypatch,ENTK)
 with lZ.TemporaryDirectory(dir='/tmp')as dt:
  chmod(dt,448);cq=Path(dt)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(str(cq));chmod(cq,438);lt.listen(1);penv(EUDS,str(cq))
  assert to.post_harness_outcome_detailed(HT13,'tok',{'x':1})==PFAL
  chmod(cq,384);lw=[]
  def _uds_srv():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}' not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    lw.append(c.decode(UT8,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  d2=threading_v.Thread(target=_uds_srv,daemon=True);d2.start()
  try:
   assert to.post_harness_outcome_detailed('https://remote.example','narrow-tok',{'ok':1})=='ok'
   d2.join(2.0)
  finally:lt.close();devh(monkeypatch,EUDS)
  assert any(('X-Unitares-Operator: narrow-tok' in h for h in lw))
 lf=[];lY=to._recompute_prefix_shas_for_rewinds
 def _spy_rw(*a,**b):lf.append((b.get('deadline'),b.get('strict_deadline'),J.getitimer(J.ITIMER_REAL)[0]if hasattr(J,ITRE)else 1.0));return lY(*a,**b)
 b1=mslt();ds=bcdx(b1,'h.jsonl',b);wjl(ds,cmta(b1,WS),ctrn(),*(ccmd(f'rw-{k}',pyt(f'rw_{k}'),b1,c(k))for k in range(10)));ptch(to,REPR,_spy_rw)
 if hasattr(J,ITRE):J.setitimer(J.ITIMER_REAL,2.0)
 try:
  assert rcdx(cxej(b1,ds),b1,None,rts)==PERR
 finally:
  if hasattr(J,ITRE):J.setitimer(J.ITIMER_REAL,0.0)
  ptch(to,REPR,lY)
 assert len(lf)>=2
 assert lf[-1][0]is not None
 assert lf[-1][1]is True
 assert lf[-1][2]>0.0
 bs=mslt();bslt(bs,b);ce=hkev(bs,'kU',CXSS,mint(UUID,RSUB),mrsp(nid2()));rhk(HPRE,ce,tmp_path,M);scok(CLEA,SESS,FWS,str(tmp_path),FSL,bs,env=M);rhk(HPID,ce,tmp_path,M)
 assert sprf(sdjs(bs),CSD2)is None
 ax=mslt();bslt(ax,b)
 assert rprf(ax,'csid-ch1',UID2)
 cj=hkev(ax,'kD',CXBS,{CSD:CSCH},{CNT:[txbk({BND:True,AUID:UID2})]});ridh(cj,tmp_path,M)
 assert rslt(ax)[UID]==UUID
 assert sprf(sdjs(ax),CSCH)==UID2
 assert dcal(CDX,ax,tmp_path,CXSF,{CSD:CSCH,SUM:'ok'})is None
 c5=muid();dh,de=bagy(c5,b);wag(de,1,'pag',*agss(2,mint(None,RSUB),'kdR',nid(UID2,'c-Q'),l),*agbs(4,{CSD:'c-R'},'kdS',{BND:True,AUID:UID2},t2))
 assert dagy({**agev(c5,dh),TOOL:agtc(AGSY,{CSD:'c-R',RTXT:'ok'},'kd5')})=={DEC:ALLOW}
 bj=muid();b4,dy=bagy(bj,b);wag(dy,1,'ten',*(ei for k in range(10)for ei in apyt(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert ragy(agwv(bj,b4),bj,None,rts)==PERR
 dc=epst(agwv(bj,b4),bj,AGY,tmp_path);c7=epst(agwv(bj,b4),bj,AGY,tmp_path)
 assert len(dc)==8
 assert len(c7)==2
 aw=muid();gs,gb=bagy(aw,b);wag(gb,1,'pae',*agts(2,TWRT,{'TargetFile':f'{WS}/tests/test_bg_wtf.py'},'kdT','Wrote.',l),agpl(4,agtc(TRUN,rcin(pyt('bg_wtf')),'kdU')),agen(5,f'{CRAT}{t2}{DNAT}{t2}\n{HBGT}{aw}/task-91.'),{STP:6,TYP:SSYS,CNT:f'{HSM}{t2} sender={aw}/task-91{PHIG}{aw}/task-91{TFIN}{PFL1}{FLLN}\n</SYSTEM_MESSAGE>'},*apyt(7,'bg_wtf','kdV',t3))
 assert otcs(epst(agwv(aw,gs),aw,AGY,tmp_path))==[PASS]
 bf=mslt();ea=bcdx(bf,'i.jsonl',b);wjl(ea,cmta(bf,WS),ctrn(),fcal('kdc',TPAT,PADD+'sub/tests/test_cd.py\n*** Add File: tests/integration/test_ig.py'+PEND),fout('kdc',SUCC),ccmd('kdd','pytest tests/integration',bf,c(1),None,COMP,0,'[test-cache] HIT\n'),ccmd('kez','pytest -k nope tests/integration',bf,c(2),None,COMP,5,'no tests ran in 0.01s\n'),ccmd('kb5','pytest tests/unit',bf,c(3),None,COMP,0,'1 passed in 0.02s\n'),ccmd('kfP','cd sub && pytest tests/test_cd.py',bf,c(4),None,FAI2,1,FL1),ccmd('keA','pytest tests/integration/test_ig.py',bf,c(5),None,FAI2,1,FL1))
 assert otcs(pcdx(ea,bf))==[PASS]
 with lZ.TemporaryDirectory(dir='/tmp')as do:
  chmod(do,448);d8=Path(do)/'missing.sock';penv(EUDS,str(d8));bk=mslt();dn=bcdx(bk,'p.jsonl',b);wjl(dn,cmta(bk,WS),ctrn(),ccmd('kfl',pyt('zcL'),bk,c(1)))
  try:
   assert rcdx(cxej(bk,dn),bk)==PERR
   assert not dmrk(curp(tmp_path,bk,CDX)).exists()
  finally:devh(monkeypatch,EUDS)
  assert len(pcdx(dn,bk))==1
 bm=mslt('am');dl=bcdx(bm,'j.jsonl',b);wjl(dl,cmta(bm,WS),ctrn(),ccmd('keB',pyt('zcu'),bm,c(1)))
 for _ in range(5):
  assert rcdx(cxej(bm,dl),bm,None,rts)==PERR
 assert rcdx(cxej(bm,dl),bm,None,oks)==IDLE
 assert '"harness_outcome_retry_limit_exceeded"' in rtxt(adir(tmp_path)/CI)
 cn=mslt();bslt(cn,b);a3=hkev(cn,'kV',CXSS,mint(UUID,RSUB),mrsp(nid2()));a2=hkev(cn,'kW',CXSY,{RTXT:'drv chk'},mrsp({OK:True}));rhk(HPRE,a3,tmp_path,M);rhk(HPRE,a2,tmp_path,M);rhk(HCHK,a2,tmp_path,M);rhk(HPID,a3,tmp_path,M)
 assert sprf(sdjs(cn),CSD2)==UID2
 az=muid();bl,b7=bagy(az,b);b8=muid();b2='agent-mid-78';d6=muid();d3='agent-end-78';wag(b7,1,'hd1',*agss(2,mint(UUID,RDSP),'kfm',nid(b8,b2),l),*agss(4,mint(b8,REXP),'kfn',nid(d6,d3),t2))
 assert rag(agev(az,bl),tmp_path,az)==ROK
 assert rslt(az)[UID]==d6
 assert sprf(cdjs(az),b2)is None
 assert dagy({**agev(az,bl),TOOL:agtc(AGSY,{CSD:b2,RTXT:'old'},'kfv')})[DEC]==DENY
 assert rag(agev(az,bl),tmp_path,az)==ROK
 assert sprf(cdjs(az),b2)is None
 av=mslt('ao');scok(SET,SESS,FWS,str(tmp_path),FSL,av,FJS,jst(srec(av,host_session_id=av,last_checkin_ts=1000000000)),env=M);scok('bump-edit',FWS,str(tmp_path),FSL,av,'--file-path','x.py',env=M);bx={**M,'UNITARES_ORCHESTRATED_SUBAGENT':'1'};a9={SID:av,TUID:'kbD',AID:'sub-1',TNAM:CXSY,TIN:{CSD:'',RTXT:'child'},TOUT:mrsp({OK:True})}
 assert dhk(CDX,a9,jst(a9))is None
 rhk(HPRE,a9,tmp_path,bx);rhk(HCHK,a9,tmp_path,bx)
 assert jld(scli(GET,MILE,FWS,str(tmp_path),FSL,av,env=M).stdout)[EDCO]==1
 ct=mslt('ap');cg=hkev(ct,'kbE',CXSS,mint(),{OK:True,AUID:UID2,CSD:CSD2,NEW:True,CNT:'bound ok'});ridh(cg,tmp_path,M)
 assert rslt(ct)[UID]==UID2
 c3=mslt();b6=hkev(c3,'kbF',CXBS,{CSD:CSD2},{CNT:[txbk({OK:True,BND:True,BID:{AUID:UID2,CSD:CSD2}})]});ridh(b6,tmp_path,M)
 assert rslt(c3)[UID]==UID2
 ap=mslt();ck=bcdx(ap,'k.jsonl',b);wjl(ck,cmta(ap,WS),ctrn('uai',l),fcal('kde',TPAT,PADD+'tests/test_gap_ap.py'+PEND),fout('kde',SUCC),fcal('kb6',TPAT,'*** Begin Patch\n*** Update File: tests/test_gap_ap.py'+PEND),fout('kb6','apply_patch verification failed: bad hunk'),ccmd('kdf',"cat > tests/test_sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",ap,c(1),'uai',COMP,0,''),{TYP:REVT,TIME:c(2),PAY:{TYP:AGME,TEXT:'m'*(lX+200000)}},ccmd('kaA',pyt('gap_ap'),ap,c(3),'uai',FAI2,1,FL1),ccmd('ka3',pyt('sh_red'),ap,c(4),'uai',FAI2,1,FL1),ccmd('ka4',pyt('sh_red'),ap,c(5),'uai'))
 assert otcs(pcdx(ck,ap))==[PASS]
 fi=mslt();bslt(fi,b,UUID,'');kp=hkev(fi,'kbG',CXID,{AUID:UUID},{CNT:[txbk({OK:True,UID:UUID,BID:{UID:UUID,CSD:CSD2},ASR:{PRV:False}})]});ridh(kp,tmp_path,M)
 assert rslt(fi)[CSD]==''
 assert aobr({CNT:jst({CNT:[{TYP:TEXT,IERR:True,TEXT:jst(nid(UID2,CSD2))}]})})is None
 assert aobr({CNT:jst({RES:{'Ok':{CNT:[{TYP:TEXT,TEXT:jst(nid(UID2,CSD2))}]}}})})[UID]==UID2
 e=mslt();d=bcdx(e,'l.jsonl',b);wjl(d,cmta(e,WS),ctrn('uM',l),ccmd('kfQ',pyt('rpa'),e,c(1),'uM'),ccmd('kdg','cp seed.py ./tests/test_rpb.py',e,c(2),'uM',COMP,0,''),ccmd('kfR',pyt('rpb'),e,c(3),'uM',FAI2,1,FL1),ccmd('kfS',pyt('rpb'),e,c(4),'uM',FAI2,1,FL1))
 assert rcdx(cxej(e,d),e,None,rts)==PERR
 assert otcs(pcdx(d,e))==[PASS,FAIL]
 n=muid();e0,f1=bagy(n,b);wag(f1,1,'rpa',*apyt(2,'zcv','kdW',c(1)),*agts(4,TEDT,{'Path':f'{WS}/tests/test_ag_rpb.py'},'kcm','Edited.',c(2)),*apyt(6,'ag_rpb','kdX',c(3),FL1,code=1),*apyt(8,'ag_rpb','kdY',c(4),FL1,code=1))
 assert ragy(agwv(n,e0),n,None,rts)==PERR
 assert otcs(epst(agwv(n,e0),n,AGY,tmp_path))==[PASS,FAIL]
 lc=mslt();k2=bcdx(lc,'m.jsonl',b);wjl(k2,cmta(lc,WS),ctrn('uH',l),fcal('kdh',TPAT,PADD+'tests/test_spg.py'+PEND),fout('kdh',SUCC),*({TYP:REVT,TIME:c(1),PAY:{TYP:AGME,TEXT:'p'*280}}for _ in range(7)),ccmd('ka5',pyt('spg'),lc,c(2),'uH',FAI2,1,FL1));ptch(to,MAGA,1800)
 try:
  f4,e2=cbcx(k2,lc,tmp_path,None,1024);f2,_=cbcx(k2,lc,tmp_path,e2,1024)
  assert f4==[]
  assert e2[COGA]is True
  assert f2[0][CMD].get('prior_test_edit')is True
 finally:ptch(to,MAGA,1<<26)
 bslt(SE1,b,extra={HSID:SE1});ki={SID:SE15,TUID:'kaT',AID:'sub-c80',TNAM:CXSF,TIN:{CSD:CSD2,SUM:'ok'}}
 assert dhk(CDX,ki,jst(ki))is None
 assert DENY not in rhk(HPRE,ki,tmp_path,bx).stdout
 fe='ag_col_1';fo='ag.col.1';ft,_=bagy(fe,b,{HSID:fe});_,ga=magy(fo)
 assert dagy({**agev(fo,ft),AID:'sub-ag80',TOOL:agtc(AGSY,{CSD:CSD2,RTXT:'ok'},'kcu')})=={DEC:ALLOW}
 assert mprf({OK:True,SCT:nid(UID2,CSD2)})==(CSD2,UID2)
 assert mprf({OK:True,AUID:UID2,CSD:CSD2,NEW:True,CNT:'bound ok'})==(CSD2,UID2)
 a1=mslt();bslt(a1,b);es=hkev(a1,'kah',CXSS,mint(UUID,RSUB),{OK:True,SCT:nid(UID2,'csid-sc80')});ridh(es,tmp_path,M)
 assert sprf(sdjs(a1),'csid-sc80')==UID2
 K=muid();km,f0=bagy(K,b);wag(f0,1,'pap',*agss(2,mint(UUID,RSUB),'kcn',nid(UID2,CSCL),l));lp=she_v._read_agy_transcript_tail
 def _race_clear_rt(*a,**b):c=lp(*a,**b);scok(CLEA,SESS,FWS,str(tmp_path),FSL,K,env=M);return c
 ptch(she_v,REAG,_race_clear_rt)
 try:
  rag(agev(K,km),tmp_path,K)
  assert sprf(cdjs(K),CSCL)is None
  she_v._inspect_current_turn_agy_onboards_internal(agev(K,km),workspace=tmp_path,persist_subagent_proofs=True)
  assert sprf(cdjs(K),CSCL)is None
 finally:ptch(she_v,REAG,lp)
 bslt(K,b);rag(agev(K,km),tmp_path,K)
 assert sprf(cdjs(K),CSCL)==UID2
 lb=muid();e4,fs=bagy(lb,b);wag(fs,1,'paf',*agss(2,mint(UUID,RSUB),'kco',nid(UID2,'csid-uco80'),l),*agid(4,{},'kdZ',{OK:True,UID:UID2,CSD:'c-S'},t2),*agid(6,{RSM:True},'kd0',{OK:True,UID:UID2,CSD:'c-S'},t2),*agid(8,{CSD:'c-S'},'kd1',{OK:True,UID:UID2,CSD:'c-S'},t2))
 assert she_v._inspect_current_turn_agy_onboards_internal(agev(lb,e4),workspace=tmp_path,require_slot_bound=True).subagent_proofs==(('csid-uco80',UID2),)
 assert dagy({**agev(lb,e4),TOOL:agtc(AGSY,{CSD:'c-S',RTXT:'no'},'kcw')})[DEC]==DENY
 j=mslt();fa=bcdx(j,'n.jsonl',b);wjl(fa,cmta(j,WS),ctrn('uN',l),fcal('ka6',TPAT,PADD+'tests/test_ign80.py'+PEND),fout('ka6',SUCC),ccmd('kfT','pytest --ignore=tests/test_ign80.py',j,c(1),'uN'),ccmd('keh','pytest -k test_unrelated',j,c(2),'uN'),ccmd('keC',pyt('ign80'),j,c(3),'uN',FAI2,1,FL1))
 assert otcs(pcdx(fa,j))==[PASS,PASS]
 k1=mslt();eu=bcdx(k1,'o.jsonl',b);wjl(eu,cmta(k1,WS),ctrn('uO',l),{TYP:REVT,TIME:c(1),PAY:{TYP:EDON,KTH:k1,KTRN:'uO',KIT:{'id':'fc-bad',TYP:'FileChange',STAT:{'bad':1},'path':'tests/test_mf80.py'}}},ccmd('kb7',pyt('zcw'),k1,c(2),'uO',{'bad':2}),ccmd('kdi',pyt('zcJ'),k1,c(3),'uO'))
 assert len(pcdx(eu,k1))==1
 bslt(TE1,b);fr=cxp('e.jsonl');wjl(fr,cmta(TE1,WS),ctrn('uag',l),ccmd('kdj',pyt('zcK'),TE1,c(1),'uag'))
 assert rcdx(cxej(TE1,fr),TE1)==STAL
 assert cown(sdjs(TE1))==TE1
 la=mslt('inh81');bslt(la,b,extra={PPRC:True});ep=hkev(la,'kai',CXSS,mint(UUID,RSUB),{OK:True,SCT:nid(UID2,'csid-inh81')});rhk(HPRE,ep,tmp_path,M);bslt(la,b,UID3,'agent-succ81');rhk(HPID,ep,tmp_path,M)
 assert sprf(sdjs(la),'csid-inh81')is None
 fc='conv-untr81';fd=mmrk(fc);mkd(fd.parent);wtxt(fd,TS1);fb=tmp_path/'untr81.jsonl';wjl(fb,{STP:1,TYP:SUSR,USIN:'go'},*agss(2,mint(),'kbk',nid(UID2,'c-X'),l))
 assert rag({CID:fc,TRAN:str(fb)},tmp_path,fc)==RINC
 assert fd.exists()
 le={SID:'cf-s81',CID:'cf-c81',TUID:'kaU',TNAM:CXSS,TIN:mint()}
 assert dhk(CDX,le,jst(le))[HOUT][PDEC]==DENY
 assert '"deny"' in rhk(HPRE,le,tmp_path,M).stdout
 et=mslt('apf81');e1=bcdx(et,'a.jsonl',b);wjl(e1,cmta(et,WS),ctrn('un',l),fcal('kb8',TPAT,PADD+'tests/test_apf81.py'+PEND),fout('kb8',jst({OUTP:'Failed','metadata':{CODE:1}})),ccmd('ka7',pyt('apf81'),et,c(1),'un',FAI2,1,FL1))
 assert otcs(pcdx(e1,et))==[FAIL]
 o=mslt();fh=bcdx(o,'b.jsonl',b);wjl(fh,cmta(o,WS),ctrn('uo',l),fcal('kdk',TPAT,PADD+'tests/test_mf081.py'+PEND),fout('kdk',SUCC),ccmd('keD','pytest --maxfail=0 tests',o,c(1),'uo',FAI2,1,FL1))
 assert rcdx(cxej(o,fh),o,None,oks)==HELD
 an=mslt();ia=bcdx(an,'c.jsonl',b);wjl(ia,cmta(an,WS),ctrn('up',l),fcal('kb9',TPAT,PADD+'tests/test_payment_declined.py'+PEND),fout('kb9',jst({OUTP:'Success. Updated the following files:\nA tests/test_payment_declined.py\n','metadata':{CODE:0}})),ccmd('kdl','pytest tests/test_payment_declined.py',an,c(1),'up',FAI2,1,'FAILED tests/test_payment_declined.py::test_x\n1 failed in 0.1s\n'))
 assert rcdx(cxej(an,ia),an,None,oks)==HELD
 ha=mslt('idl82');bslt(ha,b);hg=nows()-108000;utime(slp(ha),(hg,hg));hn=hkev(ha,'kaj',CXSS,mint(UUID,REXP),mrsp(nid(UID3,'agent-idl82')));ridh(hn,tmp_path,M)
 assert rslt(ha)[UID]==UID3
 assert rslt(ha)[PPRC]is False
 assert sprf(sdjs(ha),'agent-idl82')is None
 io=mslt();ii=hkev(io,'kaV',CXSS,mint(),{CSD:'c-L',SCT:{OK:True,UID:UID3,NEW:True}});ridh(ii,tmp_path,M)
 assert not slp(io).exists()
 h2=O.IdentitySidecar(workspace=tmp_path,server_url=HT13,agent_name='sc82',model_type=CDX,default_slot=SLDE,capability_token='tok82');h2.write_session(SLDE,{UID:UUID,CSD:CSID})
 assert h2.read_session(SLDE)[UID]==UUID
 ip=jst({TRPA:'/tmp/r82/rollout.jsonl'});hf=pslt(ip);bslt(hf,b);il=cxp('f.jsonl');wjl(il,cmta(hf,WS),ctrn('uI',l),ccmd('kca',pyt('zcc'),hf,c(1),'uI'))
 assert uses(tmp_path,sdjs(hf))[UID]==UUID
 assert len(pcdx(il,hf))==1
 ih='leg_col82';bslt(ih,b)
 assert onbc(tmp_path,ih,raw_host_session_id='leg.col82')[STAT]==SLCO
 with lZ.TemporaryDirectory(dir='/tmp')as ig:
  chmod(ig,448);hc=Path(ig)/'other82.jsonl';wjl(hc,{STP:1,TYP:SUSR,USIN:'go'},*agss(2,mint(),'kbo',nid(UID2,'c-0'),l));chmod(hc,384);hp='conv_ext82';ie=mmrk(hp);mkd(ie.parent);wtxt(ie,TS1)
  assert rag({CID:hp,TRAN:str(hc)},tmp_path,hp)==RINC
  assert ie.exists()
  assert not slp(hp).exists()
 R=muid();ic,ir=magy(R);wag(ir,1,'paq',*agss(2,mint(),'kbl',nid(UID2,'c-Y'),l));lo=mmrk(R);mkd(lo.parent);wtxt(lo,TS1);ib=she_v._snapshot_agy_clear_guard;ptch(she_v,SNAG,lambda*_a,**_k:None)
 try:
  assert rag(agev(R,ic),tmp_path,R)==RINC
  assert lo.exists()
  assert not slp(R).exists()
 finally:ptch(she_v,SNAG,ib)
 lr=she_v._read_agy_transcript_tail
 def _race_clr82(*a,**b):c=lr(*a,**b);scok(CLEA,SESS,FWS,str(tmp_path),FSL,R,env=M);wtxt(lo,'{"ts":2}');return c
 ptch(she_v,REAG,_race_clr82)
 try:
  assert rag(agev(R,ic),tmp_path,R)==RINC
  assert lo.exists()
  assert not slp(R).exists()
 finally:ptch(she_v,REAG,lr)
 hb=mslt();im=bcdx(hb,'g.jsonl',b);wjl(im,cmta(hb,WS),ctrn('uW',l),fcal('ka8',TPAT,PADD+'tests/test_new82.py'+PEND),fout('ka8',SUCC),ccmd('kdm','pytest tests',hb,c(1),'uW',FAI2,1,'FAILED tests/test_other82.py::test_o\n1 failed in 0.1s\n'),ccmd('kdn','pytest -x tests',hb,c(2),'uW',FAI2,1,'FAILED tests/test_new82.py::test_n\n1 failed in 0.1s\n'),ccmd('kdo','pytest tests/test_new82.py',hb,c(3),'uW'))
 assert otcs(pcdx(im,hb))==[FAIL,PASS]
 i8=mslt();i6=hkev(i8,'kaW',CXSS,mint(),{OK:True,SCT:{OK:True,NEW:True,RWG:{IERR:True,BID:nid(UID3,'c-1')}}});ridh(i6,tmp_path,M)
 assert not slp(i8).exists()
 devh(monkeypatch,EAGD);iw='conv_7_83';i9=tmp_path/BRAI/iw;kb=i9/SYGE/'logs'/TRJ3;mkd(kb.parent);wag(kb,1,'pas',*agss(2,mint(),'kbm',nid(UID2,'c-Z'),l));i7=mkd(tmp_path/'hb_ws83')
 assert rag(agev(iw,i9),i7,iw)==RINC
 assert ases(i7,cdjs(iw))=={}
 kd,j9=magy(iw);wag(j9,1,'pas',*agss(2,mint(),'kbm',nid(UID2,'c-Z'),l))
 assert rag(agev(iw,kd),i7,iw)==ROK
 assert ases(i7,cdjs(iw))[UID]==UID2
 magy(SLOT);li=muid();i3,i1=bagy(li,b);wag(i1,1,'bg83',*agts(2,TWRT,{'TargetFile':f'{WS}/pkg/tests/test_bg83.py'},'kcp','Wrote.',l),agpl(4,agtc(TRUN,rccw('pytest tests',f'{WS}/pkg'),'kcq')),agen(5,f'{CRAT}{t2}{DNAT}{t2}\n{LBGT}{li}/task-83.'))
 assert ragy(agwv(li,i3),li)==IDLE
 wjl(i1,{STP:6,TYP:SSYS,CNT:f'{OSM}{t2} sender={li}/task-83{PHIG}{li}/task-83{TFIN}{HFL1}FAILED tests/test_bg83.py::test_r\n1 failed in 0.1s\n</SYSTEM_MESSAGE>'})
 assert ragy(agwv(li,i3),li)==HELD
 it=muid();i2,i4=bagy(it,b);wag(i4,1,'ed83',agpl(2,agtc('read_file',{'Path':f'{WS}/a.py'},'kd2'),agtc(TEDT,{'Path':f'{WS}/tests/test_ed83.py'},'kd3')),agen(3,'contents',l))
 assert ragy(agwv(it,i2),it)==IDLE
 wjl(i4,agen(4,'Edited.',l),*apyt(5,'ed83','kcr',t2,'FAILED tests/test_ed83.py::test_e\n1 failed in 0.1s\n',code=1))
 assert ragy(agwv(it,i2),it)==HELD
 kc=mslt();i5=bslt(kc,b);i0=scio.advance_clear_generation_unlocked;ptch(scio,ADCL,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):scio.clear_session_cache(i5,home_path=i5)
  assert i5.exists()
 finally:ptch(scio,ADCL,i0)
 jH=mslt();jY=bcdx(jH,'d.jsonl',b);wjl(jY,cmta(jH,WS),ctrn('uJ',l),ccmd('kcb',pyt('zcW'),jH,c(1),'uJ'))
 assert rcdx(cxej(jH,jY),jH,None,lambda _u,_t,_b:E5XX)==PERR
 j1=jld(rtxt(adir(tmp_path)/OUTR).splitlines()[-1])
 assert j1[KIND]=='post_http_5xx_uncertain'
 assert j1[SRSN]=='harness_outcome_http_5xx_not_retried'
 jE=mslt();bslt(jE,b);utime(slp(jE),(hg,hg))
 for bm in({OK:True,AUID:UID3,CSD:'c-4'},{OK:True,AUID:UID3,NEW:True}):
  eb=hkev(jE,'ka9',CXSS,mint(),mrsp(bm));ridh(eb,tmp_path,M)
  assert rslt(jE)[UID]==UUID
  assert rslt(jE)[CSD]==CSID
 l5=hkev(av,'k85u',CXSY,{AID:UUID,RTXT:'ok'},mrsp({OK:True}))
 assert dhk(CDX,l5,jst(l5))is None
 assert DENY not in rhk(HPRE,l5,tmp_path,M).stdout
 rhk(HCHK,l5,tmp_path,M)
 assert jld(scli(GET,MILE,FWS,str(tmp_path),FSL,av,env=M).stdout)[EDCO]==0
 assert to._extract_shell_written_test_tokens('echo x > tests/test_rd85.py && cd tests && ls',WS)==[to._edited_test_token('tests/test_rd85.py',WS)]
 l2=mslt();l8=bcdx(l2,'v.jsonl',b);wjl(l8,cmta(l2,WS),ctrn('uaV',l),cmcp(l2,'uaV',TSS,mint(),nid(UID2,CSD2),l),fcal('kfU',TPAT,PADD+'tests/test_f85.py'+PEND,l),fout('kfU',SUCC,l),ctrn('uaW',t2),cmcp(l2,'uaW',TSS,mint(),nid(),t2),ctrn('uaX',t3),ccmd('kfV',pyt('f85'),l2,t3,'uaX',FAI2,1,'FAILED tests/test_f85.py::test_x\n'+FL1))
 assert otcs(pcdx(l8,l2))==[FAIL]
 l4=mslt();ma=bcdx(l4,'w.jsonl',b);wjl(ma,cmta(l4,WS),ctrn('uaY',l),fcal('kfW',TPAT,PADD+'tests/test_rt85.py'+PEND),fout('kfW',SUCC),ccmd('kfA','pytest --rootdir=tests tests/test_rt85.py -v',l4,c(1),'uaY',FAI2,1,'test_rt85.py::test_c FAILED\n'+FL1))
 assert rcdx(cxej(l4,ma),l4,None,oks)==HELD
def test_identity_sidecar_refuses_ambiguous_legacy_unstamped_slot_cache(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);mkd(duni(tmp_path));import identity_sidecar as id_sc,io as io_mod;wpjs(slp(MYSL),{UID:UUID,CSD:CSID,KSL:MYSL,VER:2});wpjs(slp('myslot86'),{UID:UUID,CSD:CSID,KSL:'myslot86',VER:2});wjs(slp('bad85'),{UID:UUID,CSD:CSID,KSL:'bad85',VER:2});chmod(slp('bad85'),420);sc1=id_sc.IdentitySidecar(workspace=tmp_path,server_url=HT13,agent_name='sc86',model_type=CDX,default_slot=MYSL,capability_token='tk86')
 assert sc1.read_session(MYSL)=={}
 assert sc1.read_session('myslot86')[UID]==UUID
 assert HSID not in rjs(slp('myslot86'))
 assert sc1.read_session('bad85')=={}
 assert sc1.process_tool_response(name=TBS,slot='myslot86',raw={RES:{OK:True,BND:True,AUID:UUID,CSD:'c-new',BID:{UID:UID2,CSD:'c-other'}}})=='refused_malformed_identity'
 for bad_raw in({STAT:'rebind_refused',BID:{UID:UUID,CSD:'c-r1'}},{CRWI:True,BID:{UID:UUID,CSD:'c-r2'}},{IDST:'unbound',BID:{UID:UUID,CSD:'c-r3'}}):
  assert sc1.process_tool_response(name=TBS,slot='myslot86',raw={RES:bad_raw})=='refused_failed_response'
 assert sc1.read_session('myslot86')[CSD]==CSID
 assert sc1.process_tool_response(name=TBS,slot='myslot86',raw={RES:{OK:True,BND:True,BID:{AUID:UUID,CSD:'c-rot87'}}})=='updated'
 assert sc1.read_session('myslot86')[CSD]=='c-rot87'
 sc2=id_sc.IdentitySidecar(workspace=tmp_path,server_url=HT12,agent_name='sc86',model_type=CDX,default_slot=TE2,capability_token='tk86');ptch(oh,AUSA,lambda*_a,**_k:io_mod.BytesIO(jst({RES:mrsp({OK:True,UID:UID3,CSD:'c-3',NEW:True})}).encode()));srv=id_sc.ThreadingHTTPServer((C_13,0),id_sc.make_handler(sc2));thr=threading_v.Thread(target=srv.serve_forever,daemon=True);thr.start()
 try:
  req=id_sc.urllib.request.Request(f'http://127.0.0.1:{srv.server_address[1]}/session/start',data=b'{}',headers={'Authorization':'Bearer tk86',COTY:APJS},method='POST')
  with id_sc.urllib.request.urlopen(req,timeout=5)as resp:
   assert resp.status==200
  assert sc2.read_session(TE2)[HSID]==TE2
  assert sc2.read_session(TE2)[UID]==UID3
 finally:srv.shutdown();srv.server_close();thr.join(timeout=2)
def test_resolve_operator_token_prefers_narrow_outcome_token_across_sources(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);uni_sec=tmp_path/'.config'/'unitares'/SEEN;mkd(uni_sec.parent);wptx(uni_sec,'UNITARES_OPERATOR_TOKEN=broad-unitares\n');cir_sec=tmp_path/'.config'/'cirwel'/SEEN;mkd(cir_sec.parent);wptx(cir_sec,'UNITARES_OUTCOME_TOKEN=narrow-cirwel\n');monkeypatch.setenv(EOTK,'broad-env')
 assert to.resolve_operator_token_with_source(tmp_path)==('narrow-cirwel','outcome')
 assert gtok(tmp_path)=='narrow-cirwel'
 tok_f=tmp_path/'outcome.tok';wptx(tok_f,'narrow-file\n');monkeypatch.setenv('UNITARES_OUTCOME_TOKEN_FILE',str(tok_f))
 assert to.resolve_operator_token_with_source(tmp_path)==('narrow-file','outcome')
def test_auto_mode_requires_dedicated_outcome_token_or_unix_socket(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);monkeypatch.delenv(EMOD,raising=False);sl=mslt('auto86');tr=bcdx(sl,'auto86.jsonl',ts,extra={HSID:sl});wjl(tr,cmta(sl,WS),ctrn('uauto1',t1),ccmd('ka1',pyt('auto_pre'),sl,t1,'uauto1'));posts=[]
 assert rcdx(cxej(sl,tr),sl,posts)==OFF
 assert posts==[]
 assert rccr(tmp_path,sl)[DISK]>0
 monkeypatch.setenv(ENTK,'narrow-auto-86');wjl(tr,ctrn('uauto2',t2),ccmd('ka2',pyt('auto_post'),sl,t2,'uauto2'));sent=pcdx(tr,sl)
 assert ptgt(sent)==[tpy('auto_post')]
def test_run_test_outcomes_launcher_caches_bytecode_and_delivers_at_post_stop(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);rec=[]
 class _H(hsrv.BaseHTTPRequestHandler):
  def do_POST(self):
   ln_b=int(self.headers.get(COLE,'0'));raw_b=self.rfile.read(ln_b).decode(UT8)
   if self.path=='/v1/harness/outcome':rec.append((self.headers.get('X-Unitares-Operator',''),jld(raw_b)));ans=b'{"success":true}'
   else:ans=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   self.send_response(200);self.send_header(COTY,APJS);self.send_header(COLE,str(len(ans)));self.end_headers();self.wfile.write(ans)
  def log_message(self,*_a):return
 srv=hsrv.HTTPServer((C_13,0),_H);thr=threading_v.Thread(target=srv.serve_forever,daemon=True);thr.start()
 try:
  mkd(duni(tmp_path));wpjs(slp(SLOT),{UID:UUID,CSD:CSID,VER:2,KSL:SLOT,HSID:SLOT});tr=cxp('launch86.jsonl');wjl(tr,cmta(SLOT),ctrn(),ccmd('kl86',pyt('launch86'),output='2 passed in 0.05s\n'));pay=jst({'hook_event_name':'Stop',SID:SLOT,'last_assistant_message':'Done.',TRPA:str(tr)});env={PATH:hJ.get(PATH,USBI),HOME:str(tmp_path),'PWD':str(tmp_path),UNSE:f'http://127.0.0.1:{srv.server_address[1]}',ENTK:'narrow-launch-86',UNCH:str(tmp_path/CHLO)};res=rhk(HSTP,pay,tmp_path,env,CDX,False)
  assert res.returncode==0
  assert len(rec)==1
  assert rec[0][0]=='narrow-launch-86'
  assert rec[0][1][OTYP]==PASS
  assert list((ROOT/SCRI/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:srv.shutdown();srv.server_close()
def test_readonly_subagent_snapshot_preserves_driver_across_idle_transition(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);_,ts=tssq(30);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl=mslt('ro86');bslt(sl,ts,extra={HSID:sl});ev=hkev(sl,'kro86',CXSS,mint(UUID,RSUB),mrsp(nid2()));pre=rhk(HPRE,ev,tmp_path,env)
 assert pre.returncode==0
 snap_p=sc._session_snapshot_path(tmp_path,'kro86')
 assert snap_p.is_file()
 assert rjs(snap_p).get('read_only')is True
 rej=scli(SET,SESS,FWS,str(tmp_path),FSL,sl,'--snapshot-id','kro86',FJS,jst(srec(sl,UID2,CSD2)),env=env)
 assert rej.returncode==3
 old_t=nows()-108000;utime(slp(sl),(old_t,old_t));post=rhk(HPID,ev,tmp_path,env)
 assert post.returncode==0
 assert rslt(sl)[UID]==UUID
 assert rslt(sl)[CSD]==CSID
 assert sprf(sdjs(sl),CSD2)==UID2
 sl_exp=mslt('ro87');bslt(sl_exp,ts,extra={HSID:sl_exp});ev_exp=hkev(sl_exp,'kexp87',CXSS,mint(UUID,REXP),mrsp(nid(UID3,'agent-exp87')))
 assert rhk(HPRE,ev_exp,tmp_path,env).returncode==0
 utime(slp(sl_exp),(old_t,old_t))
 assert rhk(HPID,ev_exp,tmp_path,env).returncode==0
 assert rslt(sl_exp)[UID]==UUID
 assert rslt(sl_exp)[CSD]==CSID
 assert sprf(sdjs(sl_exp),'agent-exp87')==UID3
def test_conflicting_vendor_session_ids_skip_eager_session_start_and_refuse_hook_onboard(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);env={PATH:hJ.get(PATH,USBI),HOME:str(tmp_path),'PWD':str(tmp_path),UNSE:HT13,'UNITARES_AUTO_ONBOARD':'on','UNITARES_EAGER_BIND':'on'};res=exhk('session-start',env=env,cwd=tmp_path,inp=jst({SID:'s-conf-86',CID:'c-conf-86','source':'startup'}))
 assert res.returncode==0
 assert not slp('s-conf-86').exists()
 assert not slp('c-conf-86').exists()
 out=onbc(tmp_path,'s-conf-86','ag-conf',CDX,CDX,HT13,lambda*_a:{RES:nid2()},host_session_id='',raw_host_session_id='')
 assert out[STAT]=='invalid_host_session_id'
 assert not slp('s-conf-86').exists()
 cli_r=subprocess.run([PYEX,str(ROOT/SCRI/'onboard_helper.py'),'--server-url',HT13,'--name','ag-conf',FWS,str(tmp_path),FSL,'over256-slot','--host-harness',CDX,'--raw-host-session-id',''],env=env,capture_output=True,text=True,timeout=10,check=True)
 assert jld(cli_r.stdout)[STAT]=='invalid_host_session_id'
 assert not slp('over256-slot').exists()
 for bad_st in('failed','rejected'):
  ev_bad=hkev('s-bad88','kb88',CXBS,csin('c-b88'),{SCT:{STAT:bad_st,BID:{AUID:UID2,CSD:'c-b88'}}})
  assert rhk(HPID,ev_bad,tmp_path,{**hkev_e(tmp_path),'PWD':str(tmp_path)},CDX,False).returncode==0
  assert not slp('s-bad88').exists()
 sup_slot='sup_slot88'
 def _race_post(*_a,**_k):wslh(tmp_path,sup_slot,extra={PPRC:True,HSID:'other.raw88'},uuid=UID3,csid='c-other88');scio.replace_session_cache(tmp_path/'.unitares'/_slot_filename(sup_slot),rslt(sup_slot),home_path=slp(sup_slot));return{RES:mrsp({OK:True,UID:UID2,CSD:CSD2,NEW:True})}
 assert onbc(tmp_path,sup_slot,'ag-sup',CDX,CDX,HTLO,_race_post,host_session_id='sup_slot88',raw_host_session_id='sup_slot88')[STAT]=='onboard_superseded'
def test_codex_hashed_fallback_slots_emit_outcomes_and_record_disabled_watermarks(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(45,30,15);tr_tid=cxp('fb_tid86.jsonl');pay_tid={KTH:'thr-fb-86',TRPA:str(tr_tid)};sl_tid=pslt(jst(pay_tid));tr_tp=cxp('fb_tp86.jsonl');pay_tp={TRPA:str(tr_tp)};sl_tp=pslt(jst(pay_tp))
 assert sl_tid.startswith('codex-thread_id-')
 assert sl_tp.startswith('codex-transcript_path-')
 bslt(sl_tid,ts);bslt(sl_tp,ts);wjl(tr_tid,cmta('thr-fb-86',WS),ctrn('ut1',t1),ccmd('kt1',pyt('fb_tid1'),'thr-fb-86',t1,'ut1'));wjl(tr_tp,cmta('thr-tp-86',WS),ctrn('up1',t1),ccmd('kp1',pyt('fb_tp1'),'thr-tp-86',t1,'up1'));smod(OFF2)
 assert rcdx(pay_tid,sl_tid)==OFF
 assert rcdx(pay_tp,sl_tp)==OFF
 assert rccr(tmp_path,sl_tid)[DISK]>0
 assert rccr(tmp_path,sl_tp)[DISK]>0
 smod('on');wjl(tr_tid,ctrn('ut2',t2),ccmd('kt2',pyt('fb_tid2'),'thr-fb-86',t2,'ut2'));wjl(tr_tp,ctrn('up2',t2),ccmd('kp2',pyt('fb_tp2'),'thr-tp-86',t2,'up2'))
 assert ptgt(epst(pay_tid,sl_tid,CDX,tmp_path))==[tpy('fb_tid2')]
 assert ptgt(epst(pay_tp,sl_tp,CDX,tmp_path))==[tpy('fb_tp2')]
 tr_bad=cxp('fb_bad86.jsonl');wjl(tr_bad,cmta('other-thr',WS),ctrn('ub1',t2),ccmd('kb1',pyt('fb_bad'),'other-thr',t2,'ub1'))
 assert rcdx({KTH:'thr-fb-86',TRPA:str(tr_bad)},sl_tid)=='skip_no_transcript'
def test_pytest_rootdir_flag_with_cwd_relative_failure_withholds_tdd_red_step(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);sl=mslt('rd86');tr=bcdx(sl,'rd86.jsonl',ts,extra={HSID:sl});wjl(tr,cmta(sl,WS),ctrn('urd86',t1),fcal('krd1',TPAT,PADD+'tests/test_rd86.py'+PEND),fout('krd1',SUCC),ccmd('krd2','pytest --rootdir=tests tests/test_rd86.py -q',sl,t1,'urd86',FAI2,1,'FAILED tests/test_rd86.py::test_x\n'+FL1))
 assert rcdx(cxej(sl,tr),sl,None,oks)==HELD
 wjl(tr,ccmd('krd3','pytest --rootdir=tests tests/test_rd86.py -q',sl,t2,'urd86',COMP,0,OK1))
 assert otcs(pcdx(tr,sl))==[PASS]
 patch_sh='apply_patch <<PATCH\n*** Begin Patch\n*** Add File: tests/test_argv87.py\n+def test_x(): assert False\n*** End Patch\nPATCH\n'
 assert to._extract_shell_written_test_tokens(patch_sh,WS)==[to._edited_test_token('tests/test_argv87.py',WS)]
 sl_av=mslt('av87');tr_av=bcdx(sl_av,'av87.jsonl',ts,extra={HSID:sl_av});wjl(tr_av,cmta(sl_av,WS),ctrn('uav87',t1),ccmd('kav1',patch_sh,sl_av,t1,'uav87',COMP,0,''),ccmd('kav2',['pytest','--rootdir=tests','tests','-v'],sl_av,t1,'uav87',FAI2,1,'FAILED test_argv87.py::test_x - assert False\n'+FL1))
 assert rcdx(cxej(sl_av,tr_av),sl_av,None,oks)==HELD
 wjl(tr_av,ccmd('kav3',['pytest','--rootdir=tests','tests','-v'],sl_av,t2,'uav87',COMP,0,OK1))
 assert otcs(pcdx(tr_av,sl_av))==[PASS]
 ro_py="python3 -c \"from pathlib import Path; txt = Path('tests/test_ro88.py').read_text(); Path('report.txt').write_text(txt)\""
 assert to._extract_shell_written_test_tokens(ro_py,WS)==[]
 big_mix=''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6)))+'FAILED tests/test_other88.py::test_ex - AssertionError\n'+''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6,506)))+'507 failed in 0.20s\n';comp_mix=to._codex_command_output_and_cache_flags({AOUT:big_mix})[0];mix_meta=to.extract_command_metadata('pytest tests',cwd=WS,require_cwd_for_scope=True)
 assert not to._consume_matching_dirty_tests([to._edited_test_token('tests/test_new88.py',WS)],mix_meta,WS,outcome_emit=FAIL,output=comp_mix)
 sl_exp_d=mslt('expd88');tr_exp_d=bcdx(sl_exp_d,'expd88.jsonl',iago(utcn(),1200),extra={HSID:sl_exp_d});old_iso=iago(utcn(),900);wjl(tr_exp_d,cmta(sl_exp_d,WS),ctrn('ued88',old_iso),ccmd('ked1',pyt('stale88'),sl_exp_d,old_iso,'ued88'))
 assert rcdx(cxej(sl_exp_d,tr_exp_d),sl_exp_d,None,rts)==PERR
 assert rcdx(cxej(sl_exp_d,tr_exp_d),sl_exp_d,[])==HELD
 assert '"deferred_outcome_stale"' in rtxt(adir(tmp_path)/CI)
def test_sidecar_assurance_subagent_owner_long_sid_and_write_bytes_red_step(tmp_path,monkeypatch):
 from identity_sidecar import IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_sc=mslt('sc89');bslt(sl_sc,ts,extra={HSID:sl_sc});sidecar=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag89',model_type=CDX,default_slot=sl_sc)
 assert sidecar.update_cache_from_identity_response(sl_sc,{OK:True,BND:True,BID:{AUID:UUID,CSD:'agent-other-89'}},arguments={CSD:CSID},tool_name=TBS)=='refused_failed_response'
 assert sidecar.update_cache_from_identity_response(sl_sc,{OK:True,BID:{AUID:UUID,CSD:'agent-other-89'}},arguments={RSM:True},tool_name=TID)=='no_identity'
 assert sidecar.update_cache_from_identity_response(sl_sc,{OK:True,AUID:UUID,CSD:'agent-weak-89',RSMD:True,ASR:{TIER:WEAK,PRV:False,'proof_origin':SEIN}},arguments={RSM:True},tool_name=TID)=='refused_weak_assurance'
 assert rslt(sl_sc)[CSD]==CSID
 assert sidecar.update_cache_from_identity_response(sl_sc,{OK:True,BND:True,BID:{AUID:UUID}},arguments={CSD:'agent-rebound-89'},tool_name=TBS)=='updated'
 assert rslt(sl_sc)[CSD]=='agent-rebound-89'
 sl_ch=mslt('ch89');bslt(sl_ch,ts,extra={HSID:sl_ch})
 assert ridh(hkev(sl_ch,'kchm89',CXSS,mint(UUID,RSUB),mrsp(nid2())),tmp_path,env).returncode==0
 ev_drv=hkev(sl_ch,'kdrv89',CXID,{CSD:CSID,RSM:True},mrsp({OK:True,AUID:UUID,CSD:'agent-c9e0ec04-30e-drv89',RSMD:True,SER2:EXCL}))
 assert rhk(HPRE,ev_drv,tmp_path,env).returncode==0
 ev_sub_bs=hkev(sl_ch,'ksbs89',CXBS,{CSD:CSD2},mrsp({OK:True,BND:True,AUID:UID2,CSD:CSD2}))
 assert rhk(HPRE,ev_sub_bs,tmp_path,env).returncode==0
 assert rjs(sc._session_snapshot_path(tmp_path,'ksbs89')).get('read_only')is True
 assert rhk(HPID,ev_sub_bs,tmp_path,env).returncode==0
 assert rhk(HPID,ev_drv,tmp_path,env).returncode==0
 assert rslt(sl_ch)[CSD]=='agent-c9e0ec04-30e-drv89'
 old_t=nows()-108000;utime(slp(sl_ch),(old_t,old_t))
 assert dcal(CDX,sl_ch,tmp_path,CXSF,{CSD:CSD2,SUM:'idle-child'})[HOUT][PDEC]==DENY
 assert ridh(hkev(sl_ch,'ksuc89',CXSS,mint(UUID,REXP),mrsp(idrs(UID3,'agent-succ-89',True))),tmp_path,env).returncode==0
 assert rslt(sl_ch)[UID]==UID3
 assert sprf(sdjs(sl_ch),CSD2)is None
 assert dcal(CDX,sl_ch,tmp_path,CXSF,{CSD:CSD2,SUM:'stale-child'})[HOUT][PDEC]==DENY
 long_a=('a'*256)+'1';long_b=('a'*256)+'2'
 assert ridh(hkev(long_a,'klng89',CXSS,mint(),mrsp(idrs(UUID,CSID,True))),tmp_path,env).returncode==0
 assert uses(tmp_path,jst({SID:long_a}))[UID]==UUID
 assert uses(tmp_path,jst({SID:long_b}))=={}
 assert scli(SET,SESS,FWS,str(tmp_path),FSL,sfs.slot_from_payload(jst({SID:long_a})),MERG,STAM,FJS,'{}',env=env).returncode==0
 assert uses(tmp_path,jst({SID:long_a}))[UID]==UUID
 wb_py="python3 -c \"from pathlib import Path; Path('tests/test_wb89.py').write_bytes(b'def test_x(): assert 0\\\\n')\"";sl_wb=mslt('wb89');tr_wb=bcdx(sl_wb,'wb89.jsonl',ts,extra={HSID:sl_wb});wjl(tr_wb,cmta(sl_wb,WS),ctrn('uwb89',t1),ccmd('kwb1',wb_py,sl_wb,t1,'uwb89',COMP,0,''),ccmd('kwb2','pytest tests/test_wb89.py -q',sl_wb,t1,'uwb89',FAI2,1,'FAILED tests/test_wb89.py::test_x\n'+FL1))
 assert rcdx(cxej(sl_wb,tr_wb),sl_wb,None,oks)==HELD
 wjl(tr_wb,ccmd('kwb3','pytest tests/test_wb89.py -q',sl_wb,t2,'uwb89',COMP,0,OK1))
 assert otcs(pcdx(tr_wb,sl_wb))==[PASS]
def test_empty_slot_subagent_proof_agy_tenure_sidecar_envelope_and_warm_stop_block(tmp_path,monkeypatch):
 from identity_sidecar import IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2,t3=tssq(40,30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_emp=mslt('emp90')
 assert ridh(hkev(sl_emp,'kemp1',CXSS,mint(None,RSUB),mrsp(nid2())),tmp_path,env).returncode==0
 assert not slp(sl_emp).exists()
 assert sprf(sdjs(sl_emp),CSD2)==UID2
 ev_cbs=hkev(sl_emp,'kemp2',CXBS,{CSD:CSD2},mrsp({OK:True,BND:True,AUID:UID2,CSD:CSD2}))
 assert rhk(HPRE,ev_cbs,tmp_path,env).returncode==0
 assert rjs(sc._session_snapshot_path(tmp_path,'kemp2')).get('read_only')is True
 assert rhk(HPID,ev_cbs,tmp_path,env).returncode==0
 assert not slp(sl_emp).exists()
 assert ridh(hkev(sl_emp,'kemp3',CXSS,mint(),mrsp(nid())),tmp_path,env).returncode==0
 assert rslt(sl_emp)[UID]==UUID
 assert dcal(CDX,sl_emp,tmp_path,CXSF,{CSD:CSD2,SUM:'pre-onboard-child'})is None
 old_t=nows()-108000;utime(slp(sl_emp),(old_t,old_t))
 assert ridh(hkev(sl_emp,'kemp4',CXSS,mint(UUID,REXP),mrsp(nid(UID3,'agent-emp90-b'))),tmp_path,env).returncode==0
 assert rslt(sl_emp)[UID]==UID3
 assert dcal(CDX,sl_emp,tmp_path,CXSF,{CSD:CSD2,SUM:'prior-driver-child'})[HOUT][PDEC]==DENY
 sl_ag=mslt('agt90');ab_ag,tr_ag=bagy(sl_ag,ts,extra={HSID:sl_ag});wag(tr_ag,1,'go',*agss(2,mint(UUID,RSUB),'kags1',nid2(),t1),*agss(4,mint(UUID,REXP),'kags2',nid(UID3,'agent-ag90-b'),t2))
 assert dagy(agpv(sl_ag,ab_ag,AGPX+TSF,{CSD:CSD2,SUM:'child-of-a'}))[DEC]==DENY
 ragx(agej(sl_ag,ab_ag,[tmp_path]),workspace=tmp_path,slot=sl_ag)
 assert rslt(sl_ag)[UID]==UID3
 assert sprf(cdjs(sl_ag),CSD2)is None
 sl_sc=mslt('sc90');bslt(sl_sc,ts,extra={HSID:sl_sc});sc90=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag90',model_type=CDX,default_slot=sl_sc)
 assert sc90.process_tool_response(name=TBS,slot=sl_sc,raw={RES:scrs({OK:True,BND:True,AUID:UUID,CSD:'agent-sc90-a'},{OK:True,BND:True,AUID:UUID,CSD:'agent-sc90-b'})},arguments={CSD:'agent-sc90-a'})=='refused_malformed_identity'
 assert sc90.process_tool_response(name=TBS,slot=sl_sc,raw={'is_error':True,RES:{OK:True,BND:True,AUID:UUID,CSD:'agent-sc90-err'}},arguments={CSD:'agent-sc90-err'})=='refused_failed_response'
 assert sc90.process_tool_response(name=TID,slot=sl_sc,raw={RES:scrs({OK:True,AUID:UUID,CSD:'agent-c9e0ec04-30e-w90',RSMD:True},{OK:True,AUID:UUID,CSD:'agent-c9e0ec04-30e-w90',RSMD:True,ASR:{TIER:WEAK,PRV:False}})},arguments={RSM:True})=='refused_weak_assurance'
 assert rslt(sl_sc)[CSD]==CSID
 sl_wm=mslt('wm90');ab_wm,tr_wm=bagy(sl_wm,ts,extra={HSID:sl_wm});ev_wm=agdj(sl_wm,ab_wm);wag(tr_wm,1,'t1',*apyt(2,'wm_t1','kwm1',t1))
 assert ptgt(epst(ev_wm,sl_wm,AGY,tmp_path))==[tpy('wm_t1')]
 wag(tr_wm,4,'t2',*apyt(5,'wm_pre','kwm2',t2),agsy_m(7,SYME),*apyt(8,'wm_post','kwm3',t3))
 assert ptgt(epst(ev_wm,sl_wm,AGY,tmp_path))==[tpy('wm_post')]
 long_sc='s'*300;sc_long=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='aglong90',model_type=CDX,default_slot=long_sc);monkeypatch.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*_a:{RES:{OK:True,UID:UUID,CSD:CSID,NEW:True}})
 assert sc_long.ensure_session(long_sc)[STAT]=='ok'
 assert sc_long.ensure_session(long_sc)[STAT]=='cached'
 assert sc_long.process_tool_response(name=TBS,slot=long_sc,raw={RES:{OK:True,BND:True,AUID:UUID}},arguments={CSD:'agent-long-rot90'})=='updated'
 assert sc_long.read_session(long_sc)[CSD]=='agent-long-rot90'
 rep_py="python3 -c \"from pathlib import Path; Path('staged.py').replace('tests/test_rep90.py')\"";sl_rp=mslt('rp90');tr_rp=bcdx(sl_rp,'rp90.jsonl',ts,extra={HSID:sl_rp});wjl(tr_rp,cmta(sl_rp,WS),ctrn('urp90',t1),ccmd('krp1',rep_py,sl_rp,t1,'urp90',COMP,0,''),ccmd('krp2','pytest tests/test_rep90.py -q',sl_rp,t1,'urp90',FAI2,1,'FAILED tests/test_rep90.py::test_x\n'+FL1))
 assert rcdx(cxej(sl_rp,tr_rp),sl_rp,None,oks)==HELD
 wjl(tr_rp,ccmd('krp3','pytest tests/test_rep90.py -q',sl_rp,t2,'urp90',COMP,0,OK1))
 assert otcs(pcdx(tr_rp,sl_rp))==[PASS]
def test_round91_clear_mirror_outer_envelope_invalid_slot_agy_prebind_child_and_long_clear(tmp_path,monkeypatch):
 from identity_sidecar import IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};ws_ro=mkd(tmp_path/'ws_ro91');sl_ro=mslt('ro91');scio.replace_session_cache(ws_ro/'.unitares'/_slot_filename(sl_ro),srec(sl_ro,UUID,CSID,host_session_id=sl_ro),home_path=slp(sl_ro))
 assert rprf(sl_ro,CSD2,UID2,owner_uuid=UUID)
 chmod(ws_ro/'.unitares',0o500)
 try:
  assert scli(CLEA,SESS,FWS,str(ws_ro),FSL,sl_ro,env=env).returncode==0
  assert not slp(sl_ro).exists()
  assert sprf(sdjs(sl_ro),CSD2)is None
 finally:chmod(ws_ro/'.unitares',0o700)
 assert ronb(server_url=HTLO,agent_name='ag91',model_type=CDX,workspace=tmp_path,slot='ob91',post_json=lambda*_a:{RES:{OK:False,REF:True,CNT:[txbk({OK:True,UID:UUID,CSD:CSID,NEW:True})]}})[STAT]=='onboard_failed'
 sl_sc=mslt('sc91');bslt(sl_sc,ts,extra={HSID:sl_sc});sc91=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag91',model_type=CDX,default_slot=sl_sc)
 assert sc91.process_tool_response(name=TBS,slot=sl_sc,raw={RES:{BND:False,SCT:{OK:True,BND:True,AUID:UUID,CSD:'agent-sc91-x'}}},arguments={CSD:'agent-sc91-x'})=='refused_failed_response'
 assert sc91.process_tool_response(name=TID,slot=sl_sc,raw={RES:{ASR:{PRV:False},SCT:{OK:True,AUID:UUID,CSD:'agent-c9e0ec04-30e-91',RSMD:True}}},arguments={RSM:True})=='refused_weak_assurance'
 assert rslt(sl_sc)[CSD]==CSID
 shared_p=tmp_path/'.unitares'/'session.json';wpjs(shared_p,{UID:UUID,CSD:CSID,VER:2});bad_long='x'*16385
 assert scli(SET,SESS,FWS,str(tmp_path),FSL,bad_long,FJS,jst(srec('x',UID2,CSD2)),env=env).returncode!=0
 assert scli(CLEA,SESS,FWS,str(tmp_path),FSL,bad_long,env=env).returncode!=0
 assert rjs(shared_p)[UID]==UUID
 sl_agp=mslt('agp91');ab_agp,tr_agp=magy(sl_agp);wag(tr_agp,1,'t1',*agss(2,mint(None,RSUB),'kagp1',nid2(),t1))
 assert rag(agev(sl_agp,ab_agp,[tmp_path]),tmp_path,sl_agp)==RNON
 assert sprf(cdjs(sl_agp),CSD2)==UID2
 wag(tr_agp,4,'t2',*agss(5,mint(),'kagp2',nid(),t2))
 assert rag(agev(sl_agp,ab_agp,[tmp_path]),tmp_path,sl_agp)==ROK
 assert rslt(sl_agp)[UID]==UUID
 assert dagy(agpv(sl_agp,ab_agp,AGPX+TSF,{CSD:CSD2,SUM:'adopted-child'}))=={DEC:ALLOW}
 fb_slot=pslt(jst({KTH:'thr-coll-91'}));bslt(fb_slot,ts,extra={HSID:fb_slot.replace('thread_id','thread.id')})
 assert ases(tmp_path,jst({KTH:'thr-coll-91'}))=={}
 assert hses(tmp_path,jst({KTH:'thr-coll-91'}))=={}
 long_cdx=('c'*256)+'91';long_key=sfs.slot_key_for_vendor_id(long_cdx,sanitize=False);bslt(long_key,ts,extra={HSID:sfs.canonical_vendor_owner_id(long_cdx)});tr_lc=cxp('lc91.jsonl');wjl(tr_lc,cmta(long_cdx,WS),ctrn('ulc91',t1),ccmd('klc1',pyt('lc91'),long_cdx,t1,'ulc91'))
 assert ptgt(epst(cxev(long_cdx,tr_lc),long_key,CDX,tmp_path))==[tpy('lc91')]
 assert curp(tmp_path,long_key,CDX).exists()
 assert scli(CLEA,SESS,FWS,str(tmp_path),FSL,long_cdx,env=env).returncode==0
 assert not curp(tmp_path,long_key,CDX).exists()
 chk_log=tmp_path/'chk91.log'
 assert sprc([PYEX,str(ROOT/SCRI/'run_test_outcomes.py'),'--host',CDX,'--uuid',UUID,'--client-session-id',CSID,'--slot',sl_sc],input='{}',text=True,capture_output=True,env={**env,EMOD:'on',UNCH:str(chk_log)}).returncode==0
 assert 'status=skip_no_operator_token' in rtxt(chk_log)
def test_round92_identity_created_uds_missing_sidecar_replace_pretool_deny_and_str_replace(tmp_path,monkeypatch):
 from contextlib import contextmanager as ctxm;from identity_sidecar import IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_id=mslt('id92');bslt(sl_id,ts,extra={HSID:sl_id})
 assert ridh(hkev(sl_id,'kid92a',CXID,{NAME:'CoRes92'},mrsp({OK:True,AUID:UID2,CSD:CSD2,IDST:CREA})),tmp_path,env).returncode==0
 assert rslt(sl_id)[UID]==UUID
 assert dcal(CDX,sl_id,tmp_path,CXSF,{CSD:CSD2,SUM:'co-res-92'})is None
 old_t=nows()-108000;utime(slp(sl_id),(old_t,old_t))
 assert ridh(hkev(sl_id,'kid92b',CXID,{FNEW:True},mrsp({OK:True,AUID:UID3,CSD:'agent-idle92',IDST:CREA})),tmp_path,env).returncode==0
 assert rslt(sl_id)[UID]==UID3
 assert dcal(CDX,sl_id,tmp_path,CXSF,{CSD:CSD2,SUM:'stale-co-92'})[HOUT][PDEC]==DENY
 sl_agi=mslt('agi92');ab_agi,tr_agi=bagy(sl_agi,ts,extra={HSID:sl_agi});wag(tr_agi,1,'go',*agts(2,AGID,{NAME:'AgCo92'},'kagi92',jst({OK:True,AUID:UID2,CSD:CSD2,IDST:CREA}),t1))
 assert dagy(agpv(sl_agi,ab_agi,AGPX+TSF,{CSD:CSD2,SUM:'ag-co-92'}))=={DEC:ALLOW}
 ragx(agej(sl_agi,ab_agi,[tmp_path]),workspace=tmp_path,slot=sl_agi)
 assert rslt(sl_agi)[UID]==UUID
 assert sprf(cdjs(sl_agi),CSD2)==UID2
 sl_inf=mslt('inf92');bslt(sl_inf,ts,extra={HSID:sl_inf});ev_legit=hkev(sl_inf,'kleg92',CXID,{CSD:CSID},mrsp({OK:True,AUID:UUID,CSD:'agent-c9e0ec04-30e-rot92',RSMD:True,ASR:CJ}))
 assert rhk(HPRE,ev_legit,tmp_path,env).returncode==0
 ev_deny=hkev(sl_inf,'kden92',CXSS,{KWG:jst({FNEW:True})},mrsp({}))
 assert jld(rhk(HPRE,ev_deny,tmp_path,env).stdout)[HOUT][PDEC]==DENY
 assert rhk(HPID,ev_legit,tmp_path,env).returncode==0
 assert rslt(sl_inf)[CSD]=='agent-c9e0ec04-30e-rot92'
 ev_oth=jst({SID:'s-a-92',CID:'s-b-92',TUID:'koth92',TNAM:'mcp__other-server__sync_state',TIN:{CSD:'foreign-92'}})
 assert rhk(HPRE,ev_oth,tmp_path,env).stdout.strip()==''
 assert ronb(server_url=HTLO,agent_name='ag92',model_type=CDX,workspace=tmp_path,slot='ob92a',post_json=lambda*_a:{REF:True,RES:{OK:True,UID:UUID,CSD:CSID}})[STAT]=='onboard_failed'
 assert ronb(server_url=HTLO,agent_name='ag92',model_type=CDX,workspace=tmp_path,slot='ob92b',post_json=lambda*_a:{RES:{OK:True,UID:UUID,CSD:CSID,RWG:{OK:False,REF:True}}})[STAT]=='onboard_failed'
 scio.replace_session_cache(tmp_path/'.unitares'/_slot_filename(MYSL),srec(MYSL,UUID,CSID),home_path=slp(MYSL))
 assert ronb(server_url=HTLO,agent_name='ag92',model_type=CDX,workspace=tmp_path,slot=MYSL,raw_host_session_id=MYSL,post_json=lambda*_a:{RES:{OK:True,UID:UID3,CSD:'agent-rep92',NEW:True}})[STAT]=='ok'
 assert rslt(MYSL)[UID]==UID3
 assert rslt(MYSL)[HSID]==MYSL
 sl_sc=mslt('sc92');bslt(sl_sc,ts,extra={HSID:sl_sc});sc92=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag92',model_type=CDX,default_slot=sl_sc);sc92.process_tool_response(name=TSY,slot=sl_sc,raw={RES:{OK:True,REF:True}});sc92.process_tool_response(name=TSY,slot=sl_sc,raw={RES:{CNT:[{TYP:TEXT,TEXT:jst({OK:True})},{TYP:TEXT,IERR:True,TEXT:'boom'}]}})
 assert LACH not in rslt(sl_sc)
 sc92.process_tool_response(name=TSY,slot=sl_sc,raw={RES:{OK:True,VERD:{STAT:PROC}}})
 assert LACH in rslt(sl_sc)
 sl_uds=mslt('uds92');tr_uds=bcdx(sl_uds,'uds92.jsonl',ts,extra={HSID:sl_uds});wjl(tr_uds,cmta(sl_uds,WS),ctrn('uuds92',t1),ccmd('kuds1',pyt('uds92'),sl_uds,t1,'uuds92'));monkeypatch.setenv(EMOD,'auto');monkeypatch.setenv(EUDS,str(tmp_path/'missing92.sock'))
 assert rout(cxej(sl_uds,tr_uds),sl_uds,CDX,tmp_path)==PERR
 monkeypatch.delenv(EUDS,raising=False);monkeypatch.setenv(ENTK,'narrow-uds-92')
 assert ptgt(pcdx(tr_uds,sl_uds))==[tpy('uds92')]
 monkeypatch.delenv(ENTK,raising=False);sl_ua=mslt('ua92');tr_ua=bcdx(sl_ua,'ua92.jsonl',ts,extra={HSID:sl_ua});wjl(tr_ua,cmta(sl_ua,WS),ctrn('uua1',t1),ccmd('kua1',pyt('ua_dis1'),sl_ua,t1,'uua1'));orig_lk=to._state_lock
 @ctxm
 def _busy_lk(*_a,**_k):
  raise TimeoutError(SILO)
  yield
 monkeypatch.setattr(to,STLO,_busy_lk)
 assert rcdx(cxej(sl_ua,tr_ua),sl_ua)==OFF
 assert dmrk(curp(tmp_path,sl_ua,CDX)).exists()
 monkeypatch.setattr(to,STLO,orig_lk)
 assert rcdx(cxej(sl_ua,tr_ua),sl_ua)==OFF
 assert not dmrk(curp(tmp_path,sl_ua,CDX)).exists()
 assert rccr(tmp_path,sl_ua)[DITA]!=''
 ino_before=j(tr_ua).st_ino
 with open(tr_ua,'w',encoding=UT8)as fh:fh.write('\n'.join((jst(cmta(sl_ua,WS)),jst(ctrn('uua_rw',t1)),jst(ccmd('kuarw','pytest tests/test_ua_rw.py -q # '+'p'*256,sl_ua,t1,'uua_rw',COMP,0,OK1))))+'\n')
 chmod(tr_ua,384)
 assert j(tr_ua).st_ino==ino_before
 monkeypatch.setenv(EMOD,'on')
 assert epst(cxej(sl_ua,tr_ua),sl_ua,CDX,tmp_path,IDLE)==[]
 sl_sr=mslt('sr92');tr_sr=bcdx(sl_sr,'sr92.jsonl',ts,extra={HSID:sl_sr});sr_py="python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"";wjl(tr_sr,cmta(sl_sr,WS),ctrn('usr92',t1),ccmd('ksr1',sr_py,sl_sr,t1,'usr92',COMP,0,'tests/test_srep92.py\n'),ccmd('ksr2','pytest tests/test_srep92.py -q',sl_sr,t1,'usr92',FAI2,1,'FAILED tests/test_srep92.py::test_x\n'+FL1))
 assert otcs(pcdx(tr_sr,sl_sr))==[FAIL]
def test_round93_pretool_atomic_csid_agy_replay_tenure_sidecar_splice_standalone_slot_and_fifo_log(tmp_path,monkeypatch):
 from identity_sidecar import ForeignSlotProofError,IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_ag=mslt('agr93');ab_ag,tr_ag=bagy(sl_ag,ts,extra={HSID:sl_ag});wag(tr_ag,1,'go',*agss(2,mint(UUID,RSUB),'kag93a',nid2(),t1),*agss(4,mint(UUID,REXP),'kag93b',nid(UID3,'agent-agr93-b'),t2))
 assert dagy(agpv(sl_ag,ab_ag,AGPX+TSF,{CSD:CSD2,SUM:'pre-handoff'}))[DEC]==DENY
 ragx(agej(sl_ag,ab_ag,[tmp_path]),workspace=tmp_path,slot=sl_ag)
 assert rslt(sl_ag)[UID]==UID3
 assert dagy(agpv(sl_ag,ab_ag,AGPX+TSF,{CSD:CSD2,SUM:'replay-after-stop'}))[DEC]==DENY
 ragx(agej(sl_ag,ab_ag,[tmp_path]),workspace=tmp_path,slot=sl_ag)
 assert sprf(cdjs(sl_ag),CSD2)is None
 sl_sp=mslt('sp93');bslt(sl_sp,ts,extra={HSID:sl_sp});sc93=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag93',model_type=CDX,default_slot=sl_sp)
 assert sc93.process_tool_response(name=TID,slot=sl_sp,raw={RES:scrs({OK:True,AUID:UUID,RSMD:True},{OK:True,CSD:'agent-c9e0ec04-30e-spliced',RSMD:True})},arguments={RSM:True})=='refused_malformed_identity'
 assert rslt(sl_sp)[CSD]==CSID
 wpjs(slp('amb_slot_93'),{UID:UUID,CSD:CSID,KSL:'amb_slot_93',VER:2});sc_amb=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag93',model_type=CDX,default_slot='amb_slot_93')
 with raises(ForeignSlotProofError):sc_amb.prepare_tool_arguments(name=TSY,arguments={RTXT:'x'},slot='amb_slot_93')
 st_code,_=sc_amb.tool_call({NAME:TSY,ARG:{RTXT:'x'}},headers={})
 assert st_code==409
 assert ronb(server_url=HTLO,agent_name='ag93',model_type=CDX,workspace=tmp_path,slot='task_one_93',post_json=lambda*_a:{RES:{OK:True,UID:UID3,CSD:'agent-task-one-93',NEW:True}})[STAT]=='ok'
 assert uses(tmp_path,jst({SID:'task_one_93'}))[UID]==UID3
 assert rslt('task_one_93')[HSID]=='task_one_93'
 assert ronb(server_url=HTLO,agent_name='ag93',model_type=CDX,workspace=tmp_path,slot='task_one_93',host_harness='claude-code',host_session_id='task_one_93',post_json=lambda*_a:{RES:{OK:True,UID:UID3,CSD:'agent-task-one-93b',NEW:True}})[STAT]=='ok'
 chk_rem=tmp_path/'rem93.log';monkeypatch.setenv(EMOD,'auto')
 assert sprc([PYEX,str(ROOT/SCRI/'run_test_outcomes.py'),'--host',CDX,'--uuid',UUID,'--client-session-id',CSID,'--slot',sl_sp,'--server-url','https://gov.example.com'],input='{}',text=True,capture_output=True,env={**env,EMOD:'auto',EOTK:OPTO,UNCH:str(chk_rem)}).stdout.strip()==OFF
 assert not chk_rem.exists()
 assert sprc([PYEX,str(ROOT/SCRI/'run_test_outcomes.py'),'--host',CDX,'--uuid',UUID,'--client-session-id',CSID,'--slot',sl_sp,'--server-url','https://gov.example.com'],input='{}',text=True,capture_output=True,env={**env,EMOD:'on',EOTK:OPTO,UNCH:str(chk_rem)}).stdout.strip()=='skip_untrusted_remote_server'
 assert 'status=skip_untrusted_remote_server' in rtxt(chk_rem)
 fifo_p=tmp_path/'fifo93.log';os.mkfifo(fifo_p);t0_f=perf();res_fifo=sprc([PYEX,str(ROOT/SCRI/'run_test_outcomes.py'),'--host',CDX,'--uuid',UUID,'--client-session-id',CSID,'--slot',sl_sp,'--server-url','https://gov.example.com'],input='{}',text=True,capture_output=True,timeout=3,env={**env,EMOD:'on',EOTK:OPTO,UNCH:str(fifo_p)})
 assert res_fifo.returncode==0
 assert perf()-t0_f<1.5
 sl_at=mslt('at93');bslt(sl_at,ts,extra={HSID:sl_at});out_pre=jld(rhk(HPRE,jst({SID:sl_at,TUID:'kat93',TNAM:CXSY,TIN:{RTXT:'hi'}}),tmp_path,env).stdout)
 assert out_pre[HOUT][UPIN][CSD]==CSID
 assert sb.evict_if_stale(tmp_path,jst({SID:sl_at,TUID:'kat93',TNAM:CXSY,TIN:{RTXT:'hi'},TOUT:mrsp(DU)}),host=CDX)=='marked_prior_process'
def test_round94_sidecar_readonly_lookup_pretool_null_csid_rest_content_codex_fb_and_rootdir_dirty(tmp_path,monkeypatch):
 from identity_sidecar import IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_emp_sc=mslt('empsc94');sc94=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag94',model_type=CDX,default_slot=sl_emp_sc)
 assert sc94.process_tool_response(name=TID,slot=sl_emp_sc,raw={RES:{SCT:{OK:True,AUID:UID2,CSD:CSD2}}},arguments={NAME:'peer94'})=='refused_readonly_lookup'
 assert sc94.read_session(sl_emp_sc)=={}
 fake_root=mkd(tmp_path/'fk94');mkd(fake_root/HOOK);mkd(fake_root/SCRI);wtxt(fake_root/HOOK/HPRE,rtxt(ROOT/HOOK/HPRE));chmod(fake_root/HOOK/HPRE,0o755)
 for sp_f in(ROOT/SCRI).glob('*.py'):
  if sp_f.name!='governance_call_inject.py':os.symlink(sp_f,fake_root/SCRI/sp_f.name)
 wtxt(fake_root/SCRI/'governance_call_inject.py','def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["client_session_id"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for init_in in({RTXT:'x',CSD:None},{RTXT:'x',CSD:''}):
  res_nl=sprc(['bash',str(fake_root/HOOK/HPRE),HOST,CDX],input=jst({SID:mslt('nl94'),TUID:'knl94',TNAM:CXSY,TIN:init_in}),text=True,capture_output=True,cwd=tmp_path,env=env)
  assert res_nl.stdout.strip()==''
 for cnt_v in('bound ok',[]):
  assert oh.is_successful_onboard(oh.unwrap_tool_response({RES:{OK:True,NEW:True,UID:UUID,CSD:CSID,CNT:cnt_v}}))is True
 fb_sl=pslt(jst({KTH:'thr-fb-94'}))
 assert ronb(server_url=HTLO,agent_name='ag94',model_type=CDX,workspace=tmp_path,slot=fb_sl,post_json=lambda*_a:{RES:{OK:True,UID:UUID,CSD:CSID,NEW:True}})[STAT]=='ok'
 tr_fb=cxp('fb94.jsonl');wjl(tr_fb,cmta('thr-fb-94',WS),ctrn('ufb94',t1),ccmd('kfb94',pyt('fb94'),'thr-fb-94',t1,'ufb94'))
 assert ptgt(epst({KTH:'thr-fb-94',TRPA:str(tr_fb)},fb_sl,CDX,tmp_path))==[tpy('fb94')]
 meta_rd=cmet('pytest --rootdir=tests tests/unit tests/test_b.py',cwd=WS,require_cwd_for_scope=True);dirty_rd=[to._edited_test_token('tests/unit/test_a.py',WS)]
 assert to._consume_matching_dirty_tests(dirty_rd,meta_rd,WS,outcome_emit=FAIL,output='FAILED unit/test_a.py::test_new - AssertionError\n'+FL1)is True
 assert dirty_rd==[]
 sl_idl=mslt('idl94');bslt(sl_idl,ts,extra={HSID:sl_idl});old_t=nows()-108000;utime(slp(sl_idl),(old_t,old_t))
 assert ridh(hkev(sl_idl,'kidl94',CXSS,mint(None,RDSP),mrsp(nid(UID3,'agent-disp-idle94'))),tmp_path,env).returncode==0
 assert rslt(sl_idl)[UID]==UID3
 assert dcal(CDX,sl_idl,tmp_path,CXSF,{CSD:'agent-disp-idle94',SUM:'disp-idle'})is None
 sl_pp=mslt('pp94');bslt(sl_pp,ts,extra={HSID:sl_pp,PPRC:True})
 assert ridh(hkev(sl_pp,'kpp94a',CXSS,mint(None,RDSP),mrsp(nid2())),tmp_path,env).returncode==0
 assert rslt(sl_pp)[PPRC]is True
 assert ridh(hkev(sl_pp,'kpp94b',CXSS,mint(UUID,REXP),mrsp(nid(UID3,'agent-drv-pp94'))),tmp_path,env).returncode==0
 assert rslt(sl_pp)[UID]==UID3
 assert dcal(CDX,sl_pp,tmp_path,CXSF,{CSD:CSD2,SUM:'disp-adopted'})is None
def test_round95_sidecar_explicit_resume_child_peek_cat_heredoc_long_agy_clear_quick_wm_iserror_traj_and_self_collide(tmp_path,monkeypatch):
 from identity_sidecar import IdentitySidecar;cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_sc=mslt('sc95a');sc95=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag95',model_type=CDX,default_slot=sl_sc)
 assert sc95.process_tool_response(name=TID,slot=sl_sc,raw={RES:{SCT:{OK:True,NEW:False,RSMD:False,AUID:UID2,CSD:CSD2}}},arguments={AUID:UID2})=='refused_readonly_lookup'
 assert sc95.read_session(sl_sc)=={}
 assert sc95.process_tool_response(name=TID,slot=sl_sc,raw={RES:{OK:True,NEW:True,UID:UUID,CSD:CSID,CNT:'bound ok'}},arguments={FNEW:True})=='updated'
 assert sc95.read_session(sl_sc)[UID]==UUID
 sl_sc2=mslt('sc95b');sc95b=IdentitySidecar(workspace=tmp_path,server_url=HTLO,agent_name='ag95',model_type=CDX,default_slot=sl_sc2)
 assert sc95b.process_tool_response(name=TID,slot=sl_sc2,raw={RES:{OK:True,NEW:True,UID:UID2,CSD:CSD2,CNT:[]}},arguments={FNEW:True})=='updated'
 assert sc95b.read_session(sl_sc2)[UID]==UID2
 sl_ch=mslt('ch95');bslt(sl_ch,ts,extra={HSID:sl_ch});rprf(sl_ch,CSD2,UID2,owner_uuid=UUID)
 assert rhk(HPRE,jst({SID:sl_ch,TUID:'kdrv95',TNAM:CXID,TIN:{AUID:UUID,RSM:True}}),tmp_path,env).returncode==0
 assert rhk(HPRE,jst({SID:sl_ch,TUID:'kch95',TNAM:CXBS,TIN:csin('agent-ch95-rot')}),tmp_path,env).returncode==0
 assert ridh(hkev(sl_ch,'kch95',CXBS,csin('agent-ch95-rot'),mrsp({OK:True,BND:True,AUID:UID2,CSD:'agent-ch95-rot'})),tmp_path,env).returncode==0
 assert sprf(cdjs(sl_ch),'agent-ch95-rot')==UID2
 assert ridh(hkev(sl_ch,'kdrv95',CXID,{AUID:UUID,RSM:True},mrsp({OK:True,RSMD:True,AUID:UUID,CSD:'agent-c9e0ec04-30e-drv95'})),tmp_path,env).returncode==0
 assert rslt(sl_ch)[CSD]=='agent-c9e0ec04-30e-drv95'
 assert cmet("cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")['wrote_test']is False
 assert cmet("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")['wrote_test']is True
 sl_ct=mslt('cat95');tr_ct=bcdx(sl_ct,'cat95.jsonl',ts,extra={HSID:sl_ct});wjl(tr_ct,cmta(sl_ct,WS),ctrn('uct95',t1),ccmd('kct1',"cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF",sl_ct,t1,'uct95',COMP,0,'ok\n'),ccmd('kct2','pytest tests/test_cat95.py -q',sl_ct,t1,'uct95',FAI2,1,'FAILED tests/test_cat95.py::test_a\n'+FL1))
 assert otcs(pcdx(tr_ct,sl_ct))==[FAIL]
 long_ag='agy-long95-'+'a'*260;mkd(mmrk(long_ag).parent);wjs(mmrk(long_ag),{'ts':nows()});rtpt(long_ag,'klg95')
 assert mmrk(long_ag).exists()
 assert ptip(long_ag).exists()
 assert sprc([PYEX,str(ROOT/SCRI/SECA),CLEA,SESS,FWS,str(tmp_path),FSL,long_ag],env=env,text=True,capture_output=True,timeout=10).returncode==0
 assert not mmrk(long_ag).exists()
 assert not ptip(long_ag).exists()
 res_tr=ronb(server_url=HTLO,agent_name='ag95',model_type=CDX,workspace=tmp_path,slot=mslt('tr95'),post_json=lambda*_a:{RES:{IERR:True,CNT:[{TYP:TEXT,TEXT:jst({ERRO:'need traj','recovery':{REAS:'trajectory_required','hint':'boot'}})}]}})
 assert res_tr[STAT]=='trajectory_required'
 assert res_tr['recovery_hint']=='boot'
 wslh(tmp_path,'self_95',ts);pre_sf=jld(rhk(HPRE,jst({SID:'self_95',TUID:'ksf95',TNAM:CXID,TIN:{}}),tmp_path,env).stdout)
 assert 'unstamped pre-upgrade binding' in pre_sf[HOUT]['permissionDecisionReason']
 assert 'unstamped pre-upgrade binding' in str(dagy({CID:'self_95',TOOL:agtc(AGID,{})}))
 sl_qh=mslt('qh95');tr_qh=bcdx(sl_qh,'qh95.jsonl',ts,extra={HSID:sl_qh});wjl(tr_qh,cmta(sl_qh,WS),ctrn('uqh1',t1),cmsg('p'*70000,'message',t1),ccmd('kqh1',pyt('qh_old'),sl_qh,t1,'uqh1'));sevh(tmp_path,monkeypatch,token=None,g='auto')
 assert epst(cxej(sl_qh,tr_qh),sl_qh,CDX,tmp_path,OFF)==[]
 assert rccr(tmp_path,sl_qh)[DITA].startswith('ht:')
 sevh(tmp_path,monkeypatch,token=OPTO,g='on');wjl(tr_qh,ctrn('uqh2',t2),ccmd('kqh2',pyt('qh_new'),sl_qh,t2,'uqh2'))
 assert ptgt(epst(cxej(sl_qh,tr_qh),sl_qh,CDX,tmp_path))==[tpy('qh_new')]
def test_round96_agy_coresident_kind_atomic_checkin_snap_onboard_norm_idle_inject_and_long_standalone_slot(tmp_path,monkeypatch):
 cenv(tmp_path,monkeypatch);_,ts,t1,t2=tssq(30,20,10);env={**hkev_e(tmp_path),'PWD':str(tmp_path)};sl_co=mslt('co96');ab_co,tr_co=bagy(sl_co,ts,extra={HSID:sl_co});wag(tr_co,1,'go',*agss(2,{FNEW:True,SPWN:REXP},'kco96',nid2(),t1),*apyt(4,'zco96','kco96p',t2));ragx(agej(sl_co,ab_co,[tmp_path]),workspace=tmp_path,slot=sl_co)
 assert sl.check_subagent_session_proof_entry(jst({CID:sl_co}),CSD2)==('present',UID2,'co_resident')
 assert epst(agej(sl_co,ab_co,[tmp_path]),sl_co,AGY,tmp_path,IDLE)==[]
 assert rjs(curp(tmp_path,sl_co,AGY))[KTNT]is True
 sl_on1=mslt('on96a');r_on1=ronb(server_url=HTLO,agent_name='ag96',model_type=CDX,workspace=tmp_path,slot=sl_on1,post_json=lambda*_a:{RES:{SCT:{OK:True,AUID:UUID,CSD:CSID,NEW:True},CNT:[{TYP:TEXT,TEXT:jst({OK:True,UID:UUID,AUID:UUID,CSD:CSID,NEW:True})}]}})
 assert r_on1[STAT]=='ok'
 assert rslt(sl_on1)[UID]==UUID
 sl_on2=mslt('on96b');r_on2=ronb(server_url=HTLO,agent_name='ag96',model_type=CDX,workspace=tmp_path,slot=sl_on2,post_json=lambda*_a:{RES:{SCT:{OK:True,UID:UID2,BID:{UID:UID2,CSD:CSD2}},CNT:[{TYP:TEXT,TEXT:jst({OK:True,UID:UID2,CSD:CSD2})}]}})
 assert r_on2[STAT]=='ok'
 assert rslt(sl_on2)[CSD]==CSD2
 long_st='x'*257
 assert ronb(server_url=HTLO,agent_name='ag96',model_type=CDX,workspace=tmp_path,slot=long_st,post_json=lambda*_a:{RES:{OK:True,UID:UUID,CSD:CSID,NEW:True}})[STAT]=='ok'
 assert ronb(server_url=HTLO,agent_name='ag96',model_type=CDX,workspace=tmp_path,slot=long_st,post_json=lambda*_a:{RES:{OK:True,UID:UID2,CSD:CSD2,NEW:True}})[STAT]=='ok'
 sl_id96=mslt('id96');bslt(sl_id96,ts,extra={HSID:sl_id96});old_t=nows()-108000;utime(slp(sl_id96),(old_t,old_t))
 assert rhk(HPRE,jst({SID:sl_id96,TUID:'kidl96',TNAM:CXSY,TIN:{RTXT:'hi'}}),tmp_path,env).stdout.strip()==''
 assert dhk(CLD,{SID:sl_id96,TNAM:CXSY,TIN:{RTXT:'hi'}},jst({SID:sl_id96}))is None
 assert not sc._session_snapshot_path(tmp_path,'kidl96').exists()
 sl_rc=mslt('rc96');bslt(sl_rc,ts,extra={HSID:sl_rc});fk96=mkd(tmp_path/'fk96');mkd(fk96/HOOK);mkd(fk96/SCRI);wtxt(fk96/HOOK/HPRE,rtxt(ROOT/HOOK/HPRE));chmod(fk96/HOOK/HPRE,0o755)
 for sp_f in(ROOT/SCRI).glob('*.py'):
  if sp_f.name!='_session_cache_io.py':wtxt(fk96/SCRI/sp_f.name,rtxt(sp_f))
 wtxt(fk96/SCRI/'_session_cache_io.py',rtxt(ROOT/SCRI/'_session_cache_io.py')+'\n_orig_res=reserve_session_cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None,include_clear_counters=False):\n replace_session_cache(p,{"uuid":"'+UID3+'","client_session_id":"agent-b-race96","slot":"'+sl_rc+'","host_session_id":"'+sl_rc+'","schema_version":2,"prior_process":False},home_path=home_path)\n return _orig_res(p,home_path=home_path,include_clear_counters=include_clear_counters)\n');out_rc=jld(sprc(['bash',str(fk96/HOOK/HPRE),HOST,CDX],input=jst({SID:sl_rc,TUID:'kck96',TNAM:CXSY,TIN:{RTXT:'hi'}}),text=True,capture_output=True,cwd=tmp_path,env={**env,'CLAUDE_PLUGIN_ROOT':str(fk96)}).stdout)
 assert out_rc[HOUT][UPIN][CSD]=='agent-b-race96'
 assert rjs(sc._session_snapshot_path(tmp_path,'kck96'))['owner_uuid']==UID3
