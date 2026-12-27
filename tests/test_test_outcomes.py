'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;BC='Command exited with code 0.\n\nCommand output:\n';Kp='-1111-4222-8333-444444444444';import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;_A='32cf1877-8670-465e-bae5-9357c1a96f14';C='c9e0ec04-30e8-42cf-b771-362e159bab5e';F='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;FC=time;JU=scio.update_session_cache;IS=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;B='client_session_id';S='/workspace';K='agent_uuid';BY='schema_version';BZ='start_session';AC='foreign_tainted';AW='resolved_after_s';B5='%Y-%m-%dT%H:%M:%SZ';Af='session_id';Ba='step_index';AB='prior_process';BH='--workspace';_j='test_passed';Dy='UNITARES_OPERATOR_TOKEN';D6='bind_session';Et='conversationId';B4='onboard_origin';Ad='run_command';_q='pre-governance-call';CS='post-identity';Dz='prior_process_reason';Ck='tool_input';D7='tool_response';DY='tool_use_id';_d='tool_name';Ho='ambiguous_output';EF='skip_disabled';HF='lineage_state';EY='identity_assurance';Eu='bound_identity';F9='structuredContent';EZ='mcp_unitares-governance_';DF='mcp__unitares-governance__';AM=EZ+'start_session';An=EZ+'sync_state';EG=EZ+'identity';IT=EZ+'bind_session';B7=EZ+'use_tool';DG=EZ+'check_working_state';A7=DF+'start_session';AL=DF+'sync_state';BW=DF+'identity';Cx=DF+'bind_session';DZ=DF+'use_tool';DH='unitares-governance';D8='harness_backstop';Ea='server_rejected';G='success';V='codex';G9='[test-cache] MISS\n1 passed in 0.1s\n';Ag='content';EC='decision';DR='PLANNER_RESPONSE';Cl='identity_status';EH='explicit';GA='MAX_GAP_BIND_SCAN_BYTES';AO='hookSpecificOutput';DX='arguments';GW='retryable_failure';FD='--host';Co='identity';DD='sync_state';Do='cache_bound_at';_o='response_text';HG='2 passed in 0.1s\n';AZ='targets';Eb='.system_generated';BE='--slot';Ae='toolCall';_U='status';BB='permissionDecision';BM='host_session_id';_h='resumed';Bd='overwrite';E0='completed';FE='CommandExecution';Hp='UNITARES_HOOK_HOST_PID';FA='bound_at';AK='session';GX='prefix_verify_next_block';FF='scan_incomplete';Dp='detail';E1='agent_id';E2='session_123';GB='_explicitly_unproven';G5='caller_proven';FG='utf-8';Ax='is_new';FH='_step_bound_at';EI='antigravity';IO='parent_agent_id';Da='USER_INPUT';IU='session_cache.py';FI='continuity_token';EJ='spawn_reason';BD='test_failed';AF='22222222-2222-4222-8222-222222222222';FX='command';Ev='session.123';JV='_state_lock';FY='slot_collision';GY='ambiguous_compound';GC='disabled_skip_until_offset';HH='_recompute_prefix_shas_for_rewinds';BU='offset';Hq='2026-12-25T12:00:01+00:00';Hr='2026-12-25T12:00:00+00:00';FJ='thread_id';GZ='/workspace/repo-a';Ga='credentials_withheld';IV='check_working_state';GD='rebind_refused';FZ='item_completed';Fa='session+123';Ec='user_input';FK='output.txt';Fb='outcome_type';HI='rejected_host_proc';Ew='UNITARES_TEST_OUTCOMES';IW='UNITARES_OPERATOR_TOKEN_FILE';BL='result';Gb='aggregated_output';EK='allow';Fu='SYSTEM_MESSAGE';Hs='cursor_prefix_sha256';Ht='UNITARES_SECRETS_ENV';Db='turn_id';DI='created';GE='_non_binding';HJ='rejected_binding';Hu='session_resolution_source';IX='2026-12-25T11:59:00+00:00';Hv='orchestrated_resume';Ex='response';Fv='scope_keys';GF='review.demo';Dl='resume';E3='summary';GG='op-token';EL='post-checkin';Gc='completed_at';L='uuid';_Z='type';_f='none';_l='emit';A5='tool';Cm='slot';AA='sent';Cy='bound';_v='deny';Hw='failed';Ak='name';Fw='--json';Hx='subagent';JW='./scripts/dev/test-cache.sh --quick';Ey='call_id';Ez='RUNNING';HK='_positive_mint';Cz='force_new';FL='exit_code';HC='kwargs';DS='scripts';FM='GENERIC';HL='resume_failed';Gd='cold_gap_scan';HM='agent-current';IY='rejected_coincidental';JX='_superseded_by_in_turn_eviction';AV='text';IZ='GAP_SCAN_CHUNK_BYTES';IP='session_1';Ed='last_checkin_ts';Hy='completed_at_ms';Ee='claude';Fc='edit_count';Ia='_PREFIX_BLOCK_BYTES';Ge='UNITARES_OUTCOME_UNIX_SOCKET';Hz='/usr/bin:/bin:/usr/local/bin';Gf='transcriptPath';I0='requested_csid';Ib='explicit_client_session_id';Ic='milestone';Id='file:///workspace';Ie='ANTIGRAVITY_APP_DATA_DIR';Dc='kind';IQ='pao';Fd='device';HN='tool_calls';HO='compaction';I1='item_started';JY='_server_proven_identity';HP='refused';Gg='sessions';If='XDG_CONFIG_HOME';JZ='observed_injected_csid';Ja='file:///workspace/repo';Gh='UNITARES_OUTCOME_TOKEN';FN='steps';DT='clear';Ig='call_1';HQ='monotonic';Gi='secrets.env';I2='review_demo';I3='review+demo';HR='--file-path';Jb='artifactDirectoryPath';EM='DONE';HS='Content-Length';Jc='2026-12-20T00:00:00Z';Fe='inode';FO='error';Ef='verdict';Eg='proceed';I4='payload';GH='--merge';Kq='t-dis-bind';Ih='mcp_tool_call';Ii='agent-foreign';Jd='secret-bind-csid-54';Je='binding_incarnation';Jf='_trusted_transcript';Jg='1 passed in 0.10s\n';Jh='1 passed in 0.01s\n';HT='|evicted';Ji='secret-raw-csid-53';Jj='explicit_sent_csid';MY='3 passed in 0.1s\n';HD='item';HU='bump-edit';TMO='uncertain_timeout';HV='permanent_failure';Jk='excluded_turn_ids';Jl='cursor_block_shas';Jm='_lineage_rejected';Gj='--stamp';Ij='sidecar_r68';Ik='rejected_at';Il='r70-cdx-amb';Kr='use_tool';I5='stepless';I6='/bin/zsh';Im='suppress_reason';Jn='agent-sibling-b';Jo='agent-new-owner';In='renumbered';Io='agent-sb-b';Jp='workspacePaths';Kj='raw_governance';Jq='partial_failed';Kk='turn-1';HW='server';HX='pytest';HY='.codex';Eh='tier';Gk='start';Ks='t-proof';I7='records';Fx='isError';I8='session.1';Jr='call_mcp_tool';Ff=lambda home=None,**k:to.resolve_operator_token(_TMP if home is None else home,**k);D9=time.monotonic;MZ=to.advance_and_classify;EX=json.loads;chmod=os.chmod;EN=to.extract_command_metadata;Fy=she._extract_onboard_response_from_generic;Kt=subprocess.run;Gl=to._extract_codex_tool_response_text;Au=sl.lookup_subagent_session_proof;EO=sl.record_subagent_session_proof;BT='post_failed';Ei='apply_patch';Cp='q.jsonl';ED='r.jsonl';B6='agy';G6='s.jsonl';_z=f'{_A}-a0';A2=f'{_A}-a2';Dx='\n';AN=f'{_A}-a3';HZ='off';B3=f'{_A}-a4';Js='{"session_id":"session-1"}';Fg='set';Gm='event_msg';Gn='timestamp';Fh='Success.';Jt='team_1';Ku='t.jsonl';I9='cwd';Dq=f'{_A}-a5';Ip='csid-clr80';JR='get';FP='HOME';F0='PATH';F1='weak';Ju='agent_message';Go='reason';Ha='output';MS='u.jsonl';Kv='turn 2';Gp='work';MT='sample_1';Iq='archived';IA='passed';Gq='updatedInput';Ir='checkins.log';Jv='CommandLine';Jw='ITIMER_REAL';Ma='agent-b-new';Is='agy-app';It='phantom';Iu='mig.123';Iv='turn_fp';MU='agent-f';Kw='t-rot';Kl='uaz';Km='uaA';Kx='cf-a';GI='agent';Jx='rebind_seq';Jy='created_at';Jz='next_state';K0='agent-sw-b';K1='ServerName';K2='error_code';Dr='hooks';K3='uncertain_http_5xx';Ky='outcome-tracker-withheld.jsonl';Iw='read_bound';F2='my_slot';MV='team_2_84';Kz='authorization_safe_urlopen';L0='http://127.0.0.1:8767';Ix='127.0.0.1';Hb='Command exited with code 1.\n\nCommand output:\n';Gr='\nTool is running as a background task with task id: ';JS='<SYSTEM_MESSAGE>\n[Message] timestamp=';_TMP=_MP=_ST=None;BV={EC:EK};Dm=lambda:P(C,EH);Cq=lambda:W('a1');IB=lambda x:EN(x,cwd=S,require_cwd_for_scope=True)
@pytest.fixture(autouse=True)
def _fx(tmp_path,monkeypatch):global _TMP,_MP,_ST;_TMP=tmp_path;_MP=monkeypatch;_ST=str(tmp_path);monkeypatch.setenv('UNITARES_TEST_OUTCOMES','on')
def Ds(s,r,**k):return ID(server_url=J7,agent_name='ag',model_type=V,workspace=_TMP,slot=s,post_json=(r if callable(r)else(lambda*_a:(r if isinstance(r,dict)and BL in r else{BL:r}))),**k)
from identity_sidecar import ForeignSlotProofError,IdentitySidecar
def HE(s,**k):return IdentitySidecar(workspace=_TMP,server_url=J7,agent_name='ag',model_type=V,default_slot=s,**k)
Fz=sl.extract_subagent_mint_proof;Hc=she._parse_onboard_json_lines_detailed;L1=she._recover_agy_identity_with_status;GJ=to._prune_stale_cursor_files;Gs=to._cursor_state_lock_path;Hd=to._parse_token_from_env_text;IC=sl._subagent_proof_ledger_path;GK=to._disabled_marker_path;utime=os.utime;approx=pytest.approx;Iy=she.record_agy_pretool_injection;Hn=json.dumps;Fi=to._analysis_dir;FQ=os.replace;K4='<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>';Fj=lambda p,workspace=None,slot=_A,**k:she.recover_agy_identity_from_transcript(p,workspace=(_TMP if workspace is None else workspace),slot=slot,**k);hv=to.CURSOR_RETENTION_S;K5=to._is_provable_pre_send_connect_error;Ej=time.time;hy=BC+'4 passed in 0.10s\n';Iz=api.write_pending_notice;J0=sl._subagent_lock_path;Gt=she.load_agy_pretool_injections;E4=gci._decide;K6=she._open_agy_pretool_lock_fd;K7=sb.canonical_inner_tool_name;L2='ERROR collecting tests/test_a.py\n1 error in 0.1s\n';j=os.stat;L3='pytest tests/test_a.py && pytest tests/test_b.py';hJ=os.environ;L4='./scripts/dev/test-cache.sh --quick -- -m smoke';L5='pytest tests/test_user.py::test_login[first] -q';K8=EZ+'search_shared_memory';L6='_inspect_current_turn_agy_onboards_internal';L7='.venv/bin/pytest tests/test_real_uri.py -q';hP=os.close;hQ=os.getpid;L8='pytest tests/test_a.py tests/test_b.py -q';FR=she._RECOVER_COMMITTED;hT=os.O_CREAT;Cs=DF+'store_finding';L9='pytest tests/test_user.py -k login -q';LA='__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n';ID=oh.run_onboard;LB=to._extract_valid_agy_binding_response;PYO='pytest -o python_files=test_good.py';h0=os.O_RDWR;LC=EZ+'list_tools';h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;LD=she._compute_agy_turn_fp_from_lines;LE=sl._has_matching_agy_pending_notice;LF=to._prune_stale_resolution_ledgers;J1='UNITARES_ORCHESTRATED_OWNER_PID';LG='===== 9 passed in 0.44s =====\n';J2=sl.colliding_slot_owner_for_hook;Gu=lambda w,r=None:(sl.load_usable_session_for_hook(_TMP,w)if r is None else sl.load_usable_session_for_hook(w,r));GL=she._agy_turn_mint_marker_path;LH='Hello from 0664 transcript.';LI='=== 1 passed in 0.10s ===\n';LJ='=== 1 failed in 0.10s ===\n';pob=she._parse_onboard_json_lines;J3='UNITARES_CLIENT_SESSION_ID';LK='stable_session_id_rejected';J4=she._agy_pretool_inject_path;LL='2026-12-25T12:00:02+00:00';J5='_read_agy_transcript_tail';iF=to.time;iG=os.open;LM=to._file_prefix_tail_sha256;LN='extract_command_metadata';LO='disabled_scan_incomplete';LP=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;LQ=api.handle_pre_invocation;LR='_slot_bound_transcript';LS='pytest tests/test_a.py';LT='_disabled_sidecar_lock';K9='simulated lock timeout';LU='session-session_1.json';LV='resume_rejected_reason';LW='pending_codex_id_calls';KA=sl.load_session_for_hook;LX='UNITARES_SECRETS_FILE';LY='classify_test_command';J6='UNITARES_ORCHESTRATED';J7='http://localhost:8767';LZ=she.normalize_stop_hook;JT=to._HelperBudgetTimeout;La='2026-12-20T00:00:10Z';Lb='collect_agy_commands';Lc='late-started-under-a';Ld='transcript.jsonl.new';Le='transcript.jsonl.rot';J8='disabled_tail_sha256';Gv='UNITARES_CHECKIN_LOG';KB='session_resolve_miss';jr=to.RESOLUTION_WINDOW_S;KC=to._csid_sha;Lf='2 passed in 0.10s\n';Lg='1 passed in 0.20s\n';J9='1 failed in 0.10s\n';IE='UNITARES_SERVER_URL';Lh='--client-session-id';Li='1 passed in 0.05s\n';Lj='rejected_cross_role';Dd='http://127.0.0.1:9';Lk='disabled_file_size';JA='leg+53';KD='last_step';JB='post-stop';Ll='1 passed in 0.2s\n';KE='owner.dot';KF='target-ag';Lm='dialectic_reviewer';MW='comp_1';Ln='agent-earlier-csid';Gw='action';KG='UNITARES_CHECKINS';Lo='agent:/thread-r46';Lp='1 error in 0.1s\n';Lq='auto_injects_csid';Lr='agy_cold_gap_scan';Ls='IDENTITY_REQUIRED';KH='transcript.jsonl';KI='unitares';KJ='analysis';KK='red_step';Lt='test_outcomes.py';Lu='agent-outer-csid';Lv='pre-mint-gap-cmd';KL='pid:999999:other';Mb='t-mc-cur';KM='e6600001';KN='csid-ch2';JC='application/json';IF='dispatch';KO='ToolName';KP='other-ag';Lw='agent-unverified';Lx='call-pre-bind-ms';GM='transcript_path';Ly='surface_context';Lz='op-secret-token';Kn='tp3';IG='brain';M0='agent:/thread-1';M1='/workspace/repo';M2='turn_transcript';KQ='server_inferred';M3='conv-untr-named';M4='ambiguous_shell';M5='seen_bound_uuid';JD=time.perf_counter;k9=to.CURSOR_DIRNAME;M6=sb.flatten_kwargs;Mc='alpha.1';M7='narrow-out-tok';M8='secret_test.py';M9='conv-untr-bare';MA='conv-ws-forged';MB='known_turn_ids';MC='dis-inflight-1';MD='response_item';KR='store_finding';Md='turn-a';ME='task_started';JE='Content-Type';MF='_snapshot_agy_clear_guard';KS='slot_demo82';Me='{"ts":1}';KT='codex:s1:u1';KU=timezone.utc;Ft=datetime.now;Fk=sys.executable;He=http.server;G0="The tool's output was truncated due to being too long. You can find the full output in a file at file://";Hf="The tool's output was truncated. You can find the full output in a file at file://";F3='*** Begin Patch\n*** Add File: ';Ek='\n*** End Patch';DE='1 passed in 0.1s\n';MG='advance_clear_generation_unlocked';Cn='1 failed in 0.1s\n';KV='edit_file';MH='write_to_file';raises=pytest.raises;G1=lambda*_a,**_k:'ok';IH=lambda*_a,**_k:GW;bds=lambda*_a,**_k:False;JF='sender';El=lambda:Ft(KU).replace(microsecond=0)
def BO(p):return f'{p * 4}-1111-4222-8333-{p * 6}' if len(p)==2 else f'{p * 8}-{p * 4}-4{p * 3}-8{p * 3}-{p * 12}'
def Gx(e=None,f=None,home=True,token=GG,pid=False,g=None):
 for k in(IW,Ht,LX,Gh,'UNITARES_OUTCOME_TOKEN_FILE',Ge):f.delenv(k,raising=False)
 e=_TMP if e is None else e;f=_MP if f is None else f
 if home:f.setenv(FP,str(e))
 if token is not None:f.setenv(Dy,token)
 if pid:f.setenv(Hp,str(hQ()))
 if g is not None:f.setenv(Ew,g)
A3=lambda a,b:(a-timedelta(0,b)).strftime(B5)
def _i(*b):e=El();return(e,*(A3(e,a)for a in b))
GN=lambda e,f,slot=_A:Mf(e,f,slot)
def Bc(e,slot=_A,state=None,bound=False,read_bound=None,**a):
 if read_bound is not None:a[Iw]=read_bound
 if bound:a.update(target_agent_uuid=C,target_client_session_id=F)
 return to.collect_agy_commands(e,{}if state is None else state,slot=slot,**a)
def Ct(e,slot=_A,state=None,bound=False,home=None,read_bound=None,**a):
 if home is not None:a['home']=home
 if read_bound is not None:a[Iw]=read_bound
 if bound:a.update(target_agent_uuid=C,target_client_session_id=F)
 f=e if isinstance(e,str)else Hn(e);return to.collect_codex_commands(f,{}if state is None else state,slot=slot,**a)
Fl=lambda home,slot=_A:home/'.unitares'/_slot_filename(slot);G7=lambda e:EX(Az(e))
def II(e,f):A8(e,Hn(f))
def P(e=None,reason=None,**a):
 d={Cz:True}
 if e is not None:d[IO]=e
 if reason is not None:d[EJ]=reason
 d.update(a);return d
def JG(host,e,cwd,tool=None,inp=None,**extra):
 if inp is None and isinstance(cwd,str):inp=tool;tool=cwd;cwd=_TMP
 d={Af:e,I9:str(cwd),_d:tool,Ck:inp,**extra};return E4(host,d,D(d))
D0=lambda slot,a=C,b=F,**extra:{L:a,B:b,Cm:slot,BY:2,**extra};AP=BC+DE
def B9(e=None,f=None,**a):e=_TMP if e is None else e;f=_MP if f is None else f;Gx(e,f,**a);f.chdir(e)
KW=lambda home=None:AG(Fi(_TMP if home is None else home))
def W(tag=None,_c=itertools.count()):return f'{_A}-z{next(_c)}' if tag is None else f'{_A}-{tag}'
FS=lambda e,f:{Ba:e,_Z:Fu,Ag:f};CI=Ky;Em=lambda workspace,slot=None,a='ag',b=V,c=V,e=Dd,post_json=None,**d:(ID(server_url=c if isinstance(c,str)and c.startswith('http')else e,agent_name=slot or'ag',model_type=a,workspace=_TMP,slot=workspace,host_harness=b,post_json=e if callable(e)else post_json,**d)if isinstance(workspace,str)else ID(server_url=e,agent_name=a,model_type=b,workspace=workspace,slot=slot,host_harness=c,post_json=post_json,**d));BJ=lambda e:{_Z:AV,AV:D(e)if isinstance(e,(dict,list))else e};G2=to.SCHEMA_VERSION;_L='skip_nothing_new';Gy='skip_stale_binding';E5='withheld';G3='budget_exhausted';MI=sb.evict_if_stale;Dt=sb.current_host_process_anchor;KX=she._agy_governance_call_sent_csid;GO=to._codex_governance_call_sent_csid;G4=lambda n,a,server_hint=None,**k:to._codex_driver_onboard_call_meta(n,a,server_hint=server_hint,**k);AT=lambda t,tool_hint='',allow_empty_csid=False,**k:to._parse_valid_binding_json_lines(t,tool_hint=tool_hint,allow_empty_csid=bool(allow_empty_csid),**k);Gz=sl.load_authoritative_session_for_hook;BP=lambda e=None:(_TMP if e is None else e)/'.unitares';KY=lambda e,*a,env=None,cwd=None,inp=None,check=False:subprocess.run([str(ROOT/Dr/e),*a],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check);EP=lambda**x:{**Ah(),'PWD':str(_TMP),**x};AR=lambda h,a,cwd=None,env=None,host=V,b=True:(KY(h,FD,host,env=cwd,cwd=_TMP,inp=D(a)if isinstance(a,dict)else a,check=b)if isinstance(cwd,dict)else KY(h,FD,host,env=(EP()if env is None else env),cwd=(_TMP if cwd is None else cwd),inp=D(a)if isinstance(a,dict)else a,check=b))
def Bb(a,c=None,e=None,h=V,b=True):AR(_q,a,c,e,h,b);return AR(CS,a,c,e,h,b)
AH=lambda s,i,t,a,b,**x:{Af:s,DY:i,_d:t,Ck:a,D7:b,**x};AE=lambda text,fallback_csid='',**a:pob(text,fallback_csid=fallback_csid,**a);B8=lambda e,**a:she._inspect_current_turn_agy_onboards_internal(e,**a)
def AD(slot,call_id,tool=DD,csid=F,**c):
 if Iv not in c and KD not in c and call_id:
  e=hJ.get(Ie,'');a=Path(e)/IG/slot/Eb/'logs'/KH if e else None
  if a is not None and a.is_file():
   b=a.read_bytes().splitlines();j=LD(b,truncated_at_start=False,transcript_path=str(a))
   if j:c[Iv]=j
   for g in reversed(b):
    try:
     f=EX(g)
    except Exception:continue
    if isinstance(f,dict)and f.get(_Z)==DR and isinstance(f.get(Ba),int):
     l=f.get(HN)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in l)):c[KD]=f[Ba];break
 return Iy(slot,call_id=call_id,tool=tool,csid=csid,**c)
A1=lambda call_id,command,thread_id=_A,timestamp=None,turn_id=None,status=E0,code=0,output=DE:Kb(call_id,command,turn_id,status,code,output,thread_id,timestamp);_T=lambda e,f=None:gci._decide_agy(e,Hn(e)if f is None else f);EQ=lambda e,f=None:gci._agy_effective_binding(e,Hn(e)if f is None else f);FB=lambda e,workspace,slot=None:L1(e,workspace=_TMP,slot=workspace)if slot is None else L1(e,workspace=workspace,slot=slot);Du=lambda a:{Jv:a};DJ=lambda e,f:{Ba:e,_Z:Da,Ec:f};BA=lambda e,f:{Ba:e,_Z:Da,Ag:f}
def _B(a,e,b=None):
 if b is None:return{Ak:a,'args':e}
 return{'id':b,Ak:a,'args':e}
Cu=lambda e,*a:{Ba:e,_Z:DR,HN:list(a)};BS=lambda e,a,f,b=None:Cu(e,_B(a,f,b));A4=lambda e,a,b=None:Cu(e,_B(Ad,Du(a),b))
def _P(e,f,g=None,status=EM,kind=FM):
 j=Hn(f)if isinstance(f,(dict,list))else f;l={Ba:e,_Z:kind,_U:status,Ag:j}
 if g is not None:l[Gc]=g
 return l
def IJ(ts,summary=DE,end_ts=None,code=0):done=ts if end_ts is None else end_ts;return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'
Cv=lambda e,ts,a=DE,f=None,end_ts=None,code=0,status=EM,kind=FM:_P(e,IJ(ts,a,end_ts,code),f,status,kind)
def _J(a,e,b=None,tc=None):
 f={Et:a,Jb:str(e)}
 if b is not None:f[Jp]=[str(p)for p in b]if isinstance(b,list)else b
 if tc is not None:f[Ae]=tc
 return f
H0=lambda e,a:{Af:e,GM:str(a)};_m=lambda e,a:Hn(H0(e,a));Fm=lambda a,e,b=None,tc=None:Hn(_J(a,e,b,tc));En=lambda agent_uuid=C,csid=F,a=False:{G:True,K:agent_uuid,B:csid,Ax:a};_n=lambda reason='no_such_agent':{HP:True,Ly:{LV:LK},Go:reason}
def DK(e,cwd=None):
 a={'id':e}
 if cwd is not None:a[I9]=str(cwd)
 return{_Z:'session_meta',I4:a}
def BG(e,ts=None):
 f={_Z:Gm,I4:e}
 if ts is not None:f[Gn]=ts
 return f
def _e(turn_id=None,ts=None):
 p={_Z:ME}
 if turn_id is not None:p[Db]=turn_id
 return BG(p,ts)
KZ=lambda ts,e:{_Z:MD,Gn:ts,I4:e};Hg=lambda thread_id,turn_id,e,kind=FZ:{_Z:kind,FJ:thread_id,Db:turn_id,HD:e}
def JH(tool,e,f,status=E0,a=DH,b='McpToolCall'):g={Ag:[{_Z:AV,AV:Hn(f)}]}if isinstance(f,dict)and Ag not in f and(F9 not in f)else f;return{_Z:b,HW:a,A5:tool,DX:e,_U:status,BL:g}
Ka=lambda thread_id,turn_id,tool,e,f,ts=None,kind=FZ,status=E0,a=DH,b='McpToolCall':BG(Hg(thread_id,turn_id,JH(tool,e,f,status,a,b),kind),ts);clfr=lambda command,home,output=DE,exit_code='0',slot=KT,**a:to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**a)
def H1(e,slot,host,home,posts=None,agent_uuid=C,client_session_id=F,server_url=L0,**a):
 if posts is not None and JF not in a:a[JF]=lambda _u,_t,b:(posts.append(b),True)[1]
 f=e if isinstance(e,str)else Hn(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**a)
def N(e,*b):
 AG(e.parent)
 with e.open('a',encoding=FG)as a:
  for f in b:a.write(Hn(f)+Dx)
 chmod(e,384)
JI=lambda home,a='rollout.jsonl':home/HY/Gg/'2026'/'12'/'25'/a
@pytest.fixture
def codex_transcript(tmp_path):f=JI(tmp_path);N(f,DK(_A),_e());return f
def Kb(call_id,command,turn_id=None,status=E0,code=0,output='',thread_id=_A,timestamp=None):
 a={_Z:FZ,FJ:thread_id,HD:{'id':call_id,_Z:FE,_U:status,FX:command,I9:S,FL:code,Gb:output}}
 if turn_id is not None:a[Db]=turn_id
 e={_Z:Gm,I4:a}
 if timestamp is not None:e[Gn]=timestamp
 return e
def Mf(e,f,slot=_A):b=e/Is;c=b/IG/slot;a=c/Eb/'logs'/KH;AG(a.parent);f.setenv(Ie,str(b));return(c,a)
def F4(home,slot=_A,bound_at=None,uuid=C,csid=F,extra=None):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 elif isinstance(uuid,dict):extra=uuid;uuid=C
 from _session_lookup import _slot_filename;a=BP(home)/_slot_filename(slot);AG(a.parent);b=D0(slot,uuid,csid)
 if bound_at is not None:b[FA]=bound_at
 if extra:b.update(extra)
 A8(a,Hn(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=True);return a
def FT(e,f,slot=_A,bound_at=None,extra=None,uuid=C,csid=F,**a):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 F4(e,slot,bound_at,uuid,csid,extra,**a);return GN(e,f,slot)
def ER(e,slot=_A,a='rollout.jsonl',bound_at=None,extra=None,**b):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 F4(e,slot,bound_at,extra=extra,**b);return JI(e,a)
JJ=lambda e,a,b,ts,c=DE,**d:(A4(e,a,b),Cv(e+1,ts,c,**d))
def O(stem):return f'pytest tests/test_{stem}.py -q'
def AG(e):e.mkdir(parents=True,exist_ok=True);return e
BK=lambda e,a,f,b,g,j=None,**c:(BS(e,a,f,b),_P(e+1,g,j,**c));FU=lambda e,turn_id=None,cwd=S,ts=None:(DK(e,cwd),_e(turn_id,ts));D=Hn
def BI(e,f):II(e,f);chmod(e,384)
DA=lambda posts:[p[Dp][AZ]for p in posts];H2=lambda e:[x[FX][AZ]for x in e]
def _g(e,slot,host,home=None,f=AA,**a):
 if isinstance(home,str):f=home;home=_TMP
 g=[]
 assert H1(e,slot,host,_TMP if home is None else home,posts=g,**a)==f
 return g
DB=lambda a,e:_J(a,e,[S]);De=lambda a,e:Fm(a,e,[S]);Av=lambda*a,env=None,check=False:subprocess.run([Fk,str(ROOT/DS/IU),*(a[:-1]if env is None and a and isinstance(a[-1],dict)else a)],env=(a[-1]if env is None and a and isinstance(a[-1],dict)else env),text=True,capture_output=True,timeout=10,check=check);Ac=lambda b,e,a,f,call_id=None:_J(b,e,tc=_B(a,f,call_id));Kc=lambda a,slot,home=None,state=None,**b:Ct(str(a),slot,state,home=(_TMP if home is None else home),**b);Fn=lambda a,slot,home=None,e=AA,**b:_g(H0(slot,a),slot,V,_TMP if home is None else home,e,**b);Fo=lambda e,slot,home=None,f=AA,**a:_g(DB(slot,e),slot,B6,_TMP if home is None else home,f,**a);MJ=lambda e,slot=_A,state=None,**a:Bc(DB(slot,e),slot,state,**a);Ap=lambda a,slot,home=None,**b:H1(H0(slot,a),slot,V,_TMP if home is None else home,**b);ES=lambda e,slot,home=None,**a:H1(DB(slot,e),slot,B6,_TMP if home is None else home,**a);Mg=lambda a,e,b,slot=None:FB(_J(a,e,[b]),b,a if slot is None else slot);Mh=lambda ts,b,tool,e,a=DH:KZ(ts,{_Z:Ih,Ey:b,HW:a,A5:tool,DX:e});MK=lambda ts,a,e:KZ(ts,{_Z:'mcp_tool_call_output',Ey:a,Ha:D(e)if isinstance(e,(dict,list))else e});Az=lambda e:e.read_text(encoding=FG)
def A8(e,text):e.write_text(text,encoding=FG)
def Eo(e,f=None):(_MP.setenv(FP,str(e))if f is None else e.setenv(FP,str(f)))
Ai=lambda home,slot,host=None:to.cursor_path(_TMP,home,slot)if host is None else to.cursor_path(home,slot,host);E6=she._RECOVER_NONE;Df=she._RECOVER_INCONCLUSIVE;_9='bbbbbbbb-2222-4333-8444-555555555555';T='agent-bbbbbbbb-222'
def JK(e):
 f=to._parse_entry_timestamp(e)
 assert f is not None
 return f
IR=lambda slot:J4(slot);MX=lambda slot:GL(slot)
def Ay(e,text):A8(e,text);chmod(e,384)
Aq=lambda a,e,b=S:_J(a,e,[b])
def Hh(uid,cid,e,a):return{AB:True,Dz:Ea,HJ:f'{uid}:{cid}',HI:e,Ik:a}
CJ={'tier':'strong',G5:True};DU={G:True,'tool':IV,Cl:'unbound','state_summary':{_U:'⚪ unbound'},'next_action':{'tool':BZ,'note':'No active agent owns this client_session_id.'}}
def Ah(home=None,**extra):h=_TMP if home is None else home;d={F0:hJ.get(F0,Hz),FP:str(h)};d.update(extra);return d
Z=lambda agent_uuid=C,csid=F:En(agent_uuid,csid,True)
def BX(stem):return[f'tests/test_{stem}.py']
F5=lambda*a:[BX(s)for s in a];ML=lambda b,e,a,f,call_id=None:_T(Ac(b,e,a,f,call_id));Kd=lambda call_id,turn_id,command,thread_id=_A,timestamp=None,**a:A1(call_id,command,thread_id,timestamp,turn_id=turn_id,**a);Y=lambda call_id,turn_id,a,thread_id=_A,timestamp=None,output=DE,**b:Kd(call_id,turn_id,O(a),thread_id,timestamp,output=output,**b);_E=lambda e,a,b,ts,c=DE,**d:JJ(e,O(a),b,ts,c,**d)
def IK(e,f):e.setenv(Ew,f)
JL=lambda e:{_Z:MD,I4:e}
def B2(call_id,a,e=None,ts=None):f=e if isinstance(e,str)else D({}if e is None else e);p={_Z:'function_call',Ey:call_id,Ak:a,DX:f};return KZ(ts,p)if ts is not None else JL(p)
def B1(call_id,output,ts=None):e=output if isinstance(output,str)else D(output);p={_Z:'function_call_output',Ey:call_id,Ha:e};return KZ(ts,p)if ts is not None else JL(p)
def FV(command,home,cwd=None,output=DE,exit_code='0',slot=KT,now=None,**a):
 if cwd is not None:a[I9]=cwd
 if now is not None:a['now']=now
 return to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**a)
A0=lambda e,current=None,inherited=False,slot=_A,refusal_steps=(),**a:she.resolve_agy_turn_candidates(e,slot=slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);_X=lambda e,f,a,g,j=None,**b:BK(e,AM,f,a,g,j,**b);AU=lambda e,f,a,g,j=None,**b:BK(e,An,f,a,g,j,**b);D1=lambda e,f,a,g,j=None,**b:BK(e,IT,f,a,g,j,**b);BR=lambda e,f,a,g,j=None,**b:BK(e,EG,f,a,g,j,**b)
def _O(prefix=None,_c=itertools.count(1)):return f'e9{next(_c):06x}{Kp}' if prefix is None else f'{prefix}{Kp}'
Al=lambda text,a=AV,ts=None:BG({_Z:Ju,a:text},ts);_I=lambda e=F:{B:e};Ab=lambda e:{BM:e};At=lambda e,f=None:{_d:e,DX:{}if f is None else f}
def AJ(agent_uuid=C,csid=None):
 d={G:True,Cy:True,K:agent_uuid}
 if csid is not None:d[B]=csid
 return d
Dv=lambda e,f:{Ba:e,_Z:DR,Ag:f};Dg=lambda*a:{_Z:DR,HN:list(a)}
def Dh(e,status=EM):f=D(e)if isinstance(e,(dict,list))else e;return{_Z:FM,_U:status,Ag:f}
H3=lambda e,f,tool,g,j,ts=None,**a:Ka(e,f,tool,g,j,ts=ts,**a);Dw=lambda e,tool,f='',a=C,b=F,g=False,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c)
def X(e,f,g,*a,cwd=S,ts=None):
 if isinstance(g,tuple):g,ts=g
 N(e,*FU(f,g,cwd,ts),*a)
def H(e,f,g=None,*a):
 if not isinstance(f,int):a=((g,*a)if g is not None else a);g=f;f=1
 N(e,DJ(f,g),*a)
def FW(slot,uid,cid,e,a=None):
 d=D0(slot,uid,cid,prior_process=True,prior_process_reason=Ea,rejected_binding=f'{uid}:{cid}',rejected_host_proc=e)
 if a is not None:d[Ik]=a
 return d
Di=lambda a,cwd:{Jv:a,'Cwd':cwd};GP=lambda b=C,c=F,a=CJ:{G:True,K:b,B:c,EY:a};B0=lambda e,a=False:{HC:D(e)if a else e}
def MM(e,slot,home,posts=None,sender=None,agent_uuid=C,client_session_id=F,**a):
 if sender is not None:a[JF]=sender
 return H1(e,slot,V,home,posts,agent_uuid,client_session_id,**a)
def JM(e,slot,home,posts=None,sender=None,agent_uuid=C,client_session_id=F,**a):
 if sender is not None:a[JF]=sender
 return H1(e,slot,B6,home,posts,agent_uuid,client_session_id,**a)
Fp=lambda a,b,code=0,e=DE,cwd=S,status=E0:{'id':a,_Z:FE,_U:status,FX:b,I9:cwd,FL:code,Gb:e};GQ=lambda e,f,g,j,l,kind=FZ:{_Z:kind,FJ:e,Db:f,'started_at_ms':g,Hy:j,HD:l};AI=lambda e:{Ag:[BJ(e)]};Ep=lambda a,e:{F9:a,Ag:[BJ(e)]};DQ=lambda e,tool,inp,u=None:({Af:e,_d:tool,Ck:inp}if u is None else{Af:e,DY:u,_d:tool,Ck:inp})
def Aj(e,slot=_A,state=None,read_bound=None,**a):
 if read_bound is not None:a[Iw]=read_bound
 return MJ(e,slot,state,bound=True,**a)
def As(a,slot,home=None,state=None,read_bound=None,**b):
 if isinstance(home,dict):read_bound=state;state=home;home=_TMP
 elif isinstance(home,int):read_bound=home;home=_TMP
 if read_bound is not None:b[Iw]=read_bound
 return Kc(a,slot,home,state,bound=True,**b)
def D2(a,target,b,e):a.setattr(target,b,e)
def IL(a,b,e):a.setenv(b,e)
def DV(a,b=None):(_MP.delenv(a,raising=False)if b is None else a.delenv(b,raising=False))
def F6(e):
 assert _T(e)[EC]==EK
def E7(e):
 f=_T(e)
 assert f[EC]==_v
 return f
def Mi(b,e,a,f,call_id=None):
 assert ML(b,e,a,f,call_id)[EC]==EK
def MN(b,e,a,f,call_id=None):
 g=ML(b,e,a,f,call_id)
 assert g[EC]==_v
 return g
def IM(host,e,cwd,tool,inp,**extra):
 f=JG(host,e,cwd,tool,inp,**extra)
 assert f is not None
 assert f[AO][BB]==_v
 return f
def Aw(posts,*b):
 assert DA(posts)==F5(*b)
def BQ(e,*a):
 assert H2(e)==F5(*a)
def ET(a,slot,home,*b,**c):
 if isinstance(home,str):b=(home,*b);home=_TMP
 e=Fn(a,slot,home,**c);Aw(e,*b);return e
def Fq(e,slot,home,*a,**b):
 if isinstance(home,str):a=(home,*a);home=_TMP
 f=Fo(e,slot,home,**b);Aw(f,*a);return f
def GR(a,slot,home=None,**b):
 e=[]
 assert Ap(a,slot,home,posts=e,**b)==_L
 assert e==[]
def Ke(e,slot,home=None,**a):
 f=[]
 assert ES(e,slot,home,posts=f,**a)==_L
 assert f==[]
Ar=lambda home,slot=None:G7(Ai(home,V)if slot is None else Ai(home,slot,V));Mj=lambda home,slot=None:G7(Ai(home,B6)if slot is None else Ai(home,slot,B6));EU=lambda home,slot=_A:G7(Fl(home,slot));MO=lambda e:e is not None and e[AO][BB]==_v;E8=lambda host,e:E4(host,e,D(e))
def Am(e,a,slot,f=None):
 assert (FB(e,a)==slot if f is None else FB(e,a,slot)==f)
def Hi(a,e,b,f,slot=None):
 assert Mg(a,e,b,slot)==f
def Dn(v,e,kind=...,reason=...,targets=...,passed=...,f=...):
 assert v[_l]==e
 if kind is not...:
  assert v[Dc]==kind
 if reason is not...:
  assert v[Im]==reason
 if targets is not...:
  assert v[AZ]==targets
 if passed is not...:
  assert v[IA]==passed
 if f is not...:
  assert v[Hw]==f
JN=lambda a,e,f,call_id=None:MN(a,e,AM,f,call_id)
def MP(a,e,f,call_id=None):Mi(a,e,AM,f,call_id)
def H4(a,slot,home=None,state=None,**c):
 home=_TMP if home is None else home;e,b=As(a,slot,home,state,**c)
 assert e==[]
 assert b[AC]is True
 return b
def Hj(e,slot=_A,state=None,**b):
 f,a=Aj(e,slot,state,**b)
 assert f==[]
 assert a[AC]is True
 return a
AX=lambda home=None,slot=None,bound_at=None,**a:(F4(_TMP,home,slot,extra=Ab(home),**a)if isinstance(home,str)else F4(_TMP if home is None else home,_A if slot is None else slot,bound_at,extra=Ab(_A if slot is None else slot),**a))
def DC(*a,env=None):
 p=Av(*a,env=env)
 assert p.returncode==0
 return p
def Mk(e=None,f=None):Gx(e,f,pid=True)
def Fr(e=None,f=None):B9(e,f,pid=True)
A9=lambda:Z(_9,T);Eq=lambda e,f,g,j,ts=None,**a:H3(e,f,BZ,g,j,ts,**a);Ko=lambda e,f,g,j,ts=None,**a:H3(e,f,DD,g,j,ts,**a);GS=lambda e,f,g,j,ts=None,**a:H3(e,f,Co,g,j,ts,**a);H5=lambda e,f,g,j,ts=None,**a:H3(e,f,D6,g,j,ts,**a);E9=lambda a,e,f,call_id=None:Ac(a,e,AM,f,call_id);Fs=lambda a,e,f,call_id=None:Ac(a,e,An,f,call_id);MQ=lambda a,e,f,call_id=None:Ac(a,e,IT,f,call_id);_G=lambda*a,**k:GN(_TMP,_MP,*a,**k);_D=lambda*a,**k:FT(_TMP,_MP,*a,**k);EA=lambda*a,**k:Gx(_TMP,_MP,*a,**k);D3=lambda*a,**k:Mk(_TMP,_MP,*a,**k);Aa=lambda*a,**k:D2(_MP,*a,**k);MR=lambda*a,**k:IK(_MP,*a,**k);Dj=lambda*a,**k:IL(_MP,*a,**k);_R=lambda*a,**k:F4(_TMP,*a,**k);_Q=lambda*a,**k:ER(_TMP,*a,**k);Cr=lambda*a,**k:JI(_TMP,*a,**k);_M=lambda*a,**k:EU(_TMP,*a,**k);Ao=lambda*a,**k:Fl(_TMP,*a,**k);_y=lambda a,*r,**k:FV(a,_TMP,*r,**k);D4=lambda a,b,*r,**k:Fn(a,b,_TMP,*r,**k);_S=lambda a,b,*r,**k:MM(a,b,_TMP,*r,**k);A6=lambda a,b,*r,**k:JM(a,b,_TMP,*r,**k);EE=lambda s:timedelta(0,s);H6=lambda r:[d[Fb]for d in r];AS=lambda x:D({Af:x});Cw=lambda x:D({Et:x});Kf=sfs.raw_vendor_session_id_from_payload;H7=Dx.join;Kg=sfs.host_session_id_from_payload;F7=FC.time;H8=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;BF=threading;AQ=she;Kh='The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n';JO=' priority=MESSAGE_PRIORITY_HIGH content=Task id "';Ki=' priority=HIGH content=Task id "';H9='" finished with result:\n';DL='\nCompleted At: ';BN='Created At: ';hkem=lambda s,i,t,a,b,**x:AH(s,i,t,a,AI(b),**x);DM=lambda s,i,t,a,b,*r,**k:Bb(AH(s,i,t,a,AI(b)),*r,**k);DW=lambda p,s,*a,**k:H6(D4(p,s,*a,**k));GV=lambda*a,**k:JG(V,*a,**k);Er=lambda e,*a,**k:_S(e,_A,*a,**k);GT=lambda*a,host=V,u=C,c=F,home=None,**k:MZ(*a,host=host,home=(_TMP if home is None else home),agent_uuid=u,client_session_id=c,**k);AY=lambda i,c,t=_A,ts=None,u=None,o=Cn:A1(i,c,t,ts,u,Hw,1,o);Dk=lambda i,c,t=_A,ts=None,u=None,o=DE:A1(i,c,t,ts,u,E0,0,o);HA=lambda i,u,s,t=_A,ts=None,o=Cn:Y(i,u,s,t,ts,code=1,status=Hw,output=o);DN=lambda s,n,sl,r,a=None,**k:s.process_tool_response(name=n,slot=sl,raw=r,arguments=a,**k);DO=lambda:MR(HZ);G8=lambda:MR('on');EV=lambda n=2097152:Aa(AQ,'_AGY_TRANSCRIPT_TAIL_BYTES',n);Hk=lambda n=1<<26:Aa(to,GA,n);F8=lambda f:Aa(to,JV,f);GU=lambda v=GG:Dj(Dy,v);Hl=lambda:Dj(Hp,str(hQ()));D5=lambda p=C:P(p,Hx);Es=lambda:Ej()-108000;EW=lambda s=_A,ts=None,**k:_D(s,ts,Ab(s),**k);DP=lambda s,fn=None,ts=None,**k:_Q(s,f'{s}.jsonl'if fn is None or(isinstance(fn,str)and not fn.endswith('.jsonl'))else fn,(fn if isinstance(fn,str)and not fn.endswith('.jsonl')else ts),Ab(s),**k);HB=lambda c,cs,j:EX(Av(JR,Ic,BH,str(c),BE,cs,env=j).stdout);EB=lambda a,inp=None,cwd=None,env=None,**k:Kt(a,input=inp,text=True,capture_output=True,cwd=cwd,env=env,**k);JP=str(ROOT/DS/'run_test_outcomes.py');IN='refused_failed_response';JQ='refused_malformed_identity';Hm='onboard_failed';Ml='https://gov.example.com'
Be='permissionDecisionReason';Bf='myslot86';Bg='agent-c9e0ec04-30e-d2';Bh='agent-c9e0ec04-30e-d4';Bi='agent-c9e0ec04-30e-d6';Bj="cat <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF";Bk='--client-session-id';Bl='updated';Bm='task_one_93';Bn='.unitares';Bo='pytest --rootdir=tests tests/test_rd86.py -q';Bp='refused_weak_assurance';Bq='agent-ch95-rot';Br='agent-c9e0ec04-30e-d1';Bs='agent-c9e0ec04-30e-d3';Bt='agent-c9e0ec04-30e-d5';Bu='wrote_test';Bv='_session_cache_io.py';Bw='FAILED tests/test_same98.py::test_a\n';Bx='FAILED tests/test_new101.py::test_a\n';By='--server-url';Bz='thr-fb-86';C0='FAILED tests/test_new97.py::test_a\n';C1='FAILED tests/test_ord99.py::test_a\n';C2='FAILED tests/test_ac100.py::test_a\n';C3='C:/Users/dev/repo';C4='amb_slot_93';C5='advance_clear_generation_unlocked';C6='--uuid';C7='pytest tests/test_new101.py -q';C8='mcp__other-server__sync_state';C9='pytest tests/test_rep90.py -q';CA='unstamped pre-upgrade binding';CB='pytest tests/test_new97.py -q';CC='pytest tests/test_ord99.py -q';CD='.config';CE='pytest tests/test_wb89.py -q';CF='s-conf-86';CG='thr-fb-94';CH='governance_call_inject.py';CK='bash';CL='proof_origin';CM='bound ok';CN='pytest tests';CO='agent-c9e0ec04-30e-drv89';CP='agent-c9e0ec04-30e-rot92';CQ='agent-c9e0ec04-30e-drv95';CR='agent-c9e0ec04-30e-rot98'
def test_classifier_distinguish():
 f=_y("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0);Dn(f,_f,'not_a_test_run','pytest_only_inside_heredoc');h=_y('pytest -xvs -rA -n4 tests/test_bits.py',None,'3 passed in 0.10s\n');Dn(h,_j,targets=BX('bits'));c='[test-cache] HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===== 140 passed in 9.80s =====\n'
 assert len(c)>20000
 j=_y(L4,None,c);Dn(j,_f,reason='test_cache_hit');g=_y(L4,None,'[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n');Dn(g,_j,passed=140);m=_y('pytest -s tests/test_meta.py',None,'FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n');Dn(m,_f,Ho);n=_y(L9,None,'1 failed in 0.20s\n','1',KT,1000.0);Dn(n,BD);b=_y('pytest tests/test_user.py -k logout -q',output=Lg,now=1010.0);Dn(b,_j)
 assert b[AW]is None
 d=_y(L9,output=Lg,now=1025.0);Dn(d,_j)
 assert d[AW]==approx(25.0)
 i=_y(L5,None,J9,'1','sI',2000.0);Dn(i,BD,targets=['tests/test_user.py::test_login']);e=_y('pytest tests/test_user.py::test_login[second] -q',None,Jg,'0','sI',2010.0);Dn(e,_j)
 assert e[AW]is None
 k=_y(L5,None,Jg,'0','sI',2022.0)
 assert k[AW]==approx(22.0)
 l=_y(L3,None,J9,'1','sC',3000.0);Dn(l,_f,GY)
def test_base64_token_file():
 DV(Dy);e=_TMP/'xdg';g=e/KI/Gi;g.parent.mkdir(parents=True);Ay(g,'UNITARES_OPERATOR_TOKEN=wrong-fallback\n');Dj(If,str(e));d=_TMP/'op.tok';Ay(d,'dGVzdA==\n');Dj(IW,str(d))
 assert Ff()=='dGVzdA=='
 Dj(IW,str(_TMP/'missing.tok'))
 assert Ff()==''
 for f in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py','pytest --client-secret</dev/null secret_test.py tests/test_auth.py','pytest --client-secret< /dev/null secret_test.py tests/test_auth.py',[HX,'--client-secret','2>/dev/null',M8,'tests/test_auth.py']):
  c=_y(f,None,Li,'0','sac')
  assert c[AZ]==[]
  assert M8 not in D(c)
def test_codex_rebind_mid(codex_transcript):
 Dj(Dy,Lz);_R();N(codex_transcript,A1('c1',O('a'),output=HG));a=[];e=_m(_A,codex_transcript)
 assert Er(e,a)==AA
 assert len(a)==1
 N(codex_transcript,_e(),AY('kcN',O('mid'),_A,None,None));c='11111111-2222-4333-8444-555555555555';d='agent-11111111-222';_R(_A,None,c,d)
 assert Er(e,a,None,c,d)==_L
 assert len(a)==1
 N(codex_transcript,_e(),A1('c_b',O('b'),output='5 passed in 0.1s\n'))
 assert Er(e,a,None,c,d)==AA
 assert len(a)==2
 assert a[1][K]==c
 assert a[1][Dp][AZ]==BX('b')
def test_agy_stop_hook():
 GU();g,h=_G();N(h,BA(1,Gk),A4(2,'"pytest tests/test_pre_block.py -q"'),{Ba:3,_Z:FM,_U:EM,FL:1,Ag:Hb+J9},FS(4,'<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'),A4(5,'"pytest tests/test_post_block.py -q"'),{Ba:6,_Z:FM,_U:EM,FL:0,Ag:hy},Dv(7,'done'));a=_J(_A,g);d,f=Bc(a,deadline=D9()-1.0)
 assert d==[]
 c,_=Bc(a,_A,f,deadline=D9()+5.0)
 assert len(c)==1
 assert c[0][FX][AZ]==BX('post_block')
def test_agy_high_step():
 GU();j,g=_G();k=j/Eb/FN/'502';AG(k);d=k/FK;Ay(d,'[test-cache] MISS — running pytest\n'+'line\n'*100+LG);N(g,BA(500,'run tests'),A4(501,'./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'),_P(502,f'{BN}2026-12-25T03:32:10-07:00{DL}2026-12-25T03:32:18-07:00\n{G0}{d}.\n\nHere is a preview with the middle of the output truncated:\n{BC}truncated preview\n'),A4(503,O('bg')),_P(504,f'{BN}2026-12-25T03:36:26-07:00{Gr}{_A}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=Ez),Dv(505,'waiting for background task'));a=_J(_A,j);e,h=Bc(a,read_bound=4096)
 assert len(e)==1
 assert e[0][FX][AZ]==BX('spilled')
 assert e[0]['cache_miss']is True
 assert '9 passed in 0.44s'in e[0][Ha]
 assert f'{_A}/task-504' in h['pending_tasks']
 _R();i,_,_=GT(a,_A,host=B6)
 assert len(i)==1
 assert i[0][1][_l]==_j
 N(g,{Ba:506,_Z:Fu,Ag:f'{Kh}{JS}2026-12-25T10:37:14Z sender={_A}/task-504{JO}{_A}/task-504{H9}Duration: 4s\n{BC}7 passed in 0.30s\n</SYSTEM_MESSAGE>'},Dv(507,'Background tests passed.'));b=to.collect_agy_commands
 def collect_then_expire(*a,**c):c['deadline']=None;return b(*a,**c)
 Aa(to,Lb,collect_then_expire);n,_,f=GT(a,_A,host=B6,deadline=D9()-1.0)
 assert f is True
 assert n==[]
 Aa(to,Lb,b);c,_,m=GT(a,_A,host=B6,deadline=D9()+5.0)
 assert m is False
 assert len(c)==1
 assert c[0][1][_l]==_j
 assert c[0][1][IA]==7
 assert c[0][1][AZ]==BX('bg')
 N(g,BA(508,'next'));l,_=Bc(a)
 assert l==[]
def test_helper_budget_timeout():
 assert issubclass(JT,BaseException)
 assert not issubclass(JT,Exception)
def test_post_stop_hook():
 b=[]
 class Handler(He.BaseHTTPRequestHandler):
  def do_POST(a):
   c=int(a.headers.get(HS,'0'));e=a.rfile.read(c).decode(FG)
   if a.path=='/v1/harness/outcome':b.append((a.headers.get('X-Unitares-Operator',''),EX(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   a.send_response(200);a.send_header(JE,JC);a.send_header(HS,str(len(d)));a.end_headers();a.wfile.write(d)
  def log_message(a,*b):return
 c=He.HTTPServer((Ix,0),Handler);l=c.server_address[1];i=BF.Thread(target=c.serve_forever,daemon=True);i.start()
 try:
  k=Ao();AG(k.parent);BI(k,{L:C,B:F,BY:2,Cm:_A});f=Cr(Cp);N(f,DK(_A),_e(),A1('kdp',O('e2e'),output='6 passed in 0.22s\n'));j=D({'hook_event_name':'Stop',Af:_A,'last_assistant_message':'All tests green.',GM:str(f)});d={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,IE:f'http://127.0.0.1:{l}',Dy:'e2e-op-token',Ew:'on',Gv:str(_TMP/Ir)};e=AR(JB,j,_TMP,d,V,False)
  assert e.returncode==0
  assert e.stdout.strip()=='{}'
  assert len(b)==1
  h,a=b[0]
  assert h=='e2e-op-token'
  assert a[K]==C
  assert a[Af]==F
  assert a[Fb]==_j
  assert a['verification_source']=='external_signal'
  assert a[Dp][IA]==6
  assert a[Dp]['runner']==HX
  assert a[Dp][AZ]==BX('e2e')
 finally:c.shutdown();c.server_close()
def test_classifier_coverage_fl():
 for g in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py','pytest --cov --client-secret secret_test.py tests/test_ok.py','pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
  v=_y(g,None,Li,'0','sV')
  assert v[AZ]==[]
 f=_y('pytest --cov -q tests/test_cov_ok.py',None,'2 passed in 0.05s\n','0','sT');Dn(f,_j,targets=BX('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp pytest tests/test_a.py','export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py','/tmp/pytest tests/test_a.py','/tmp/bin/pytest tests/test_a.py','./pytest tests/test_a.py','./scratch/test-cache.sh --quick','bash /tmp/test-cache.sh --quick'):
  a=_y(k,None,'[test-cache] MISS\n3 passed in 0.05s\n','0','sK')
  assert a[_l]==_f
  assert a[Dc]==GY
 e=_y('./.venv/bin/pytest tests/test_trusted.py -q',None,'3 passed in 0.05s\n','0','sK');Dn(e,_j,targets=BX('trusted'));d=_y(L8,GZ,'1 failed, 1 passed in 0.10s\n','1','sH',5000.0);Dn(d,BD)
 for j,i in((O('b'),GZ),(L8,'/workspace/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',GZ),('pytest --lf tests/test_a.py tests/test_b.py -q',GZ),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',GZ),('pytest -qx tests/test_a.py tests/test_b.py',GZ)):
  c=_y(j,i,Lf,'0','sH',5015.0)
  assert c[_l]==_j
  assert c[AW]is None
 b=_y('pytest tests/test_b.py tests/test_a.py -q',GZ,Lf,'0','sH',5030.0);Dn(b,_j)
 assert b[AW]==approx(30.0)
def test_agy_spilled_output():
 GU();i,f=_G();h=i/Eb/FN/'12';AG(h);b=h/FK;Ay(b,BC+'test line\n'*40+LG);N(f,BA(8,'pi'),A4(9,O('zaQ')),_P(10,'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+Hb+J9),*BK(11,Jr,{K1:DH,KO:Kr,'Arguments':At(BZ,P())},None,Z()),A4(13,O('zaO')),_P(14,f'{BN}2026-12-25T10:00:05Z{DL}2026-12-25T10:00:09Z\n{G0}{b}.\n\nHere is a preview with the middle of the output truncated:\n{BC}preview head\n<truncated>\n===== 9 passed in 0.44s =====\n'),Cu(15,_B(EG,{}),_B(AM,P()),_B(Jr,{K1:'other-server',KO:BZ})),_P(16,{G:True,K:C,B:F}),_P(17,{G:True,HP:True,_U:'duplicate_mint_refused'}),_P(18,'{"ok": true}'));c=Aq(_A,i,'/workspace/proj');_R();a=[];j=A6(c,_A,a)
 assert j==AA
 assert len(a)==1
 assert a[0][Fb]==_j
 assert a[0][Dp][IA]==9
 assert a[0][Dp][AZ]==BX('zaO')
 N(f,A4(19,O('zbv')));e='22222222-3333-4444-8555-666666666666';d='agent-22222222-333';_R(_A,None,e,d)
 assert A6(c,_A,a,None,e,d)==_L
 N(f,_P(20,hy))
 assert A6(c,_A,a,None,e,d)==_L
 assert len(a)==1
def test_workspace_and_home():
 i=_MP;IL(i,Dy,Lz);b=Ft(KU);l=b.strftime(B5);o=A3(b,60);h=(b+EE(10)).strftime(B5);Cd=(b+EE(25)).strftime(B5);n=(b+EE(40)).strftime(B5);k=_TMP/'forged-ws';j=Fl(k);AG(j.parent);BI(j,{L:C,B:F,Cm:_A,B4:D8});IL(i,'PWD',str(k));g=Ao();AG(g.parent);BI(g,{L:C,B:F,Cm:_A,BY:2,B4:GI,FA:l,'updated_at':n});e=Cr(Cp);y=HA('kk','us','zbg',_A,h);v=AY('kd',O('za0'),_A,h,None);x=HA('kl',Kk,'zc3',_A,o);q=HA('km',Kk,'retry',_A,h);X(e,_A,'us',_e(Kk),y,v,x,q,Y('kn',Kk,'retry',_A,Cd));c=_m(_A,e);a=[];calls=0
 def flaky_sender(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:a.append(d);return True
  return False
 z=Er(c,None,flaky_sender)
 assert z==Jq
 assert len(a)==1
 assert a[0][Fb]==BD
 assert a[0][Dp][AZ]==BX('retry')
 assert Er(c,None,lambda _u,_t,_b:False)==BT
 CV=BP()/KJ/CI;CX=[EX(ab)for ab in Az(CV).splitlines()];p=[r for r in CX if r[Dc]==BT]
 assert len(p)==1
 N(e,_e('uK'));A=Er(c,a)
 assert A==AA
 assert len(a)==2
 assert a[1][Fb]==_j
 assert a[1][Dp][AZ]==BX('retry')
 assert a[1][Dp][AW]==approx(15.0)
 f='33333333-4444-4555-8666-777777777777';d='agent-33333333-444'
 assert Er(c,a,None,f,d)==Gy
 u=(b+EE(50)).strftime(B5);BI(g,{L:f,B:d,Cm:_A,BY:2,B4:GI,FA:u})
 assert Er(c,a,None,f,d)==_L
 m=Y('kr','uK','zcd');N(e,m,A1('kt',O('zbw')))
 assert Er(c,a,None,f,d)==_L
 assert len(a)==2
def test_interpreter_path_valid():
 GU()
 for z in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest','python3 -mhttp.server -m pytest'):
  v=_y(z,slot='s8')
  assert v[_l]==_f
 for u in('python3 -mpytest tests/test_real.py -q','python3 -Bum pytest tests/test_real.py -q'):
  l=_y(u,S,HG,'0','s8')
  assert l[_l]==_j
  assert l[AZ]==BX('real')
 _y(O('full'),S,Cn,'1','st',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
  m=_y(r,S,DE,'0','st',1010.0)
  assert m[_l]==_j
  assert m[AW]is None
 x,y=_G(W(I5));N(y,{_Z:Da,Ag:'test two dirs'},Dg(_B(Ad,Di(O('same'),'/project/a'))),Dh('Completed At: 2026-12-25T10:00:00Z\n'+Hb+Cn),Dg(_B(Ad,Di(O('same'),'/project/b'))),Dh('Completed At: 2026-12-25T10:00:10Z\n'+BC+DE),Dg(_B(Ad,Di(O('same'),'/project/a'))),Dh('Completed At: 2026-12-25T10:00:25Z\n'+BC+DE));e=[];j=Fm(W(I5),x,['/project']);_R(W(I5))
 assert A6(j,W(I5),e)==AA
 assert H6(e)==[BD,_j,_j]
 assert e[1][Dp][AW]is None
 assert e[2][Dp][AW]==approx(25.0)
 q=datetime(2026,12,25,11,0,0,tzinfo=KU);g=lambda idx:(q+EE(idx*5)).strftime(B5);c=_z;p=_Q(c,Cp);N(p,DK(c,S),_e(),AY('ked',O('cap'),c,g(0),None),A1('kee',O('cap'),c,g(1)));a=D4(p,c)
 assert a[1][Dp][AW]==approx(5.0)
 i=Cr(ED);_R();n=[DK(_A,S),_e(),AY('kE',O('cap'),_A,g(0),None)]
 for k in range(1,9):n.append(A1(f'cap-{k}-pass',O('cap'),_A,g(k)))
 N(i,*n);h=[];f=_m(_A,i)
 assert Er(f,h)=='sent_capped'
 assert len(h)==8
 assert all((d[Dp][AW]is None for d in h))
 N(i,A1('kcO',O('tmo')),A1('kbH',O('perm')))
 assert Er(f,None,lambda _u,_t,_b:TMO)==BT
 o=[]
 assert Er(f,None,lambda _u,_t,b:(o.append(b[Dp][AZ]),HV)[1])==BT
 assert o==F5('perm')
 assert Er(f,None,lambda _u,_t,_b:'ok')==_L
def test_agy_multicall_planner():
 import http.client;EA();e=_z;v,Cd=_G(e);f=Ft(KU);y=A3(f,30);a=A3(f,20);g=A3(f,10);N(Cd,BA(1,'pU'),A4(2,O('za6')),_P(3,f'Completed At: {y}\n{Hb}1 failed in 0.1s\n'),*_X(4,P(),None,f'Completed At: {a}\n'+D(Z())),*BK(6,Ad,Di('python3 -mpytest tests/test_after_bind.py -q',S),None,f'Completed At: {g}\n{BC}4 passed in 0.1s\n'));m=Aq(e,v,_ST);Am(m,e,FR);i=_g(m,e,B6)
 assert len(i)==1
 assert i[0][Fb]==_j
 assert i[0][Dp][AZ]==BX('after_bind')
 j=Cq();u,o=_G(j);N(o,{_Z:Da,Ag:'multi'},Dg(_B(Ad,Du('pytest tests/test_mc.py')),_B(Ad,Du('cat last-run.log'))),Dh(BC+'3 passed in 0.3s\n'));I,_=Bc(_J(j,u),j)
 assert I==[]
 for J in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 pytest tests/test_real.py','/tmp/uv run pytest tests/test_real.py',['/tmp/bash','-c',O('real')]):
  A=_y(J,slot='sN')
  assert A[_l]==_f
  assert A[Dc]==GY
 r=_y("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",None,Cn,'1','sL');Dn(r,_f,KK);_y('./scripts/dev/test-cache.sh --full',S,'[test-cache] MISS\n1 failed in 0.1s\n','1','s0',2000.0);p=_y(JW,S,G9,'0','s0',2010.0)
 assert p[AW]is None
 _y(HX,S,Cn,'1','s2',2000.0);n=_y(PYO,S,DE,'0','s2',2010.0)
 assert n[AW]is None
 b=A2;h=Ao(b);AG(h.parent);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-1',Jx:1,FA:y});c=Cr(Cp);X(c,b,Md,A1('kcP','python3 -mpytest tests/test_mpytest.py -q',b,a,output=HG));l=[EX(x)for x in Az(c).splitlines()];l[-1][I4][Db]=Md;Ay(c,H7((D(x)for x in l))+Dx);d=[];k=_m(b,c)
 assert _S(k,b,d)==AA
 assert len(d)==1
 assert d[0][Dp][AZ]==BX('mpytest')
 q=f.strftime(B5);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-2',Jx:2,FA:q});N(c,Y('kX',Md,'zbI',b,g))
 assert _S(k,b,d)==_L
 assert len(d)==1
 assert not K5(http.client.RemoteDisconnected('closed'))
 assert not K5(ConnectionResetError('reset'))
 assert K5(ConnectionRefusedError(HP))
def test_onboard_helper_orchest():
 g=_MP;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;Gx(_TMP,g);v=[]
 for ac,ca,of in(({G:True,L:C,B:F,Ax:True,B4:D8},'',False),({G:True,L:C,B:M0,Ax:False,B4:Hv},M0,True)):
  v.clear();ro=Ds('oh-slot',lambda _u,_b,_t,_a=None:{BL:AI(ac)},client_session_id=ca,orchestrated=of,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:v.append(dict(data)))
  assert ro[_U]=='ok'
  assert len(v)==1
  assert FA not in v[0]
 b=_z;u=Fl(_TMP/'ws',b);e=Ao(b);j=Ft(KU);I=A3(j,60);t5=A3(j,45);l=Cr(Cp);X(l,b,Ks,Y('kef',Ks,'proof',b,t5,HG));f=_m(b,l);c=_g(f,b,V,Gy)
 for bc in({L:C,B:F,Cm:b,BY:2,AB:True},{L:C,B:F,Cm:b,BY:1},{L:C,B:'c-K',Cm:b,BY:2},{L:C,B:F,BY:2}):
  a(u,bc,home_path=e);chmod(e,384)
  assert _S(f,b,c)==Gy
 d(u,home_path=e)
 assert _S(f,b,c)==Gy
 assert c==[]
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I},home_path=e);chmod(e,384)
 assert _S(f,b,c)==AA
 assert len(c)==1
 tf=A3(j,30);Ce=A3(j,10);N(l,HA('kfs',Ks,'res',b,tf))
 assert _S(f,b,c)==AA
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I,Je:'new-inc-from-readonly-identity',Jx:9},home_path=e);chmod(e,384);N(l,Y('kft',Ks,'res',b,Ce))
 assert _S(f,b,c)==AA
 assert len(c)==3
 assert c[2][Dp][AW]==approx(20.0)
 N(l,HA('kak',Ks,'res',b,Ce))
 assert _S(f,b,c)==AA
 t4=j.strftime(B5);t6=(j+EE(12)).strftime(B5);a(u,{L:C,B:F,Cm:b,BY:2,FA:t4},home_path=e);chmod(e,384)
 assert _S(f,b,c)==_L
 N(l,_e('ue'),Y('ku','ue','res',b,t6))
 assert _S(f,b,c)==AA
 assert c[-1][Dp][AW]is None
 y=Cq();db,dt=GN(_TMP,g,y);du='99999999-8888-4777-8666-555555555555';N(dt,BA(1,'pc'),*_X(2,P(),None,f'Completed At: {I}\n'+D(Z())),*BK(4,Ad,Di(O('zb8'),S),None,f'Completed At: {tf}\n{BC}5 passed in 0.1s\n'),*_X(6,P(),None,f'Completed At: {Ce}\n'+D(Z(du,'c-2'))),A4(8,O('za7')),_P(9,f'Completed At: {t4}\n{BC}3 passed in 0.1s\n'));dp=Aq(y,db,_ST);Am(dp,y,FR);CZ=_g(dp,y,B6)
 assert len(CZ)==1
 assert CZ[0][Dp][AZ]==BX('zb8')
 for up in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/python3 -m pytest tests/test_a.py','cd /tmp/demo && .venv/bin/pytest tests/test_a.py','cd /tmp/demo && ./scripts/dev/test-cache.sh --quick','pushd sub && .venv/bin/pytest tests/test_a.py','/other/repo/scripts/dev/test-cache.sh --quick'):
  vu=_y(up,S,G9,'0','sA')
  assert vu[_l]==_f
  assert vu[Dc]==GY
 for Cd in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/pytest tests/test_a.py -q','/workspace/.venv/bin/pytest tests/test_a.py -q','/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
  ae=_y(Cd,S,G9,'0','sA')
  assert ae[_l]==_j
 f3=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));f1=f3+' tests/test_f32.py';FV(f'pytest {f1} -q',_TMP,S,'1 failed, 32 passed in 0.2s\n','1','sr',3000.0);vo=FV(f'pytest {f3} -q',_TMP,S,'32 passed in 0.2s\n',slot='sr',now=3015.0)
 assert vo[AW]is None
 oc="pytest tests/test_ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1 passed in 0.01s'";Cf=_y(oc,S,Jh,'0','sD');Dn(Cf,_f,GY,targets=[])
 def _raise_http(code):
  def _inner(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
  return _inner
 for code,e0 in((429,GW),(503,GW),(401,HV),(403,HV),(404,HV),(422,HV),(500,K3),(502,K3)):
  D2(g,to,Kz,_raise_http(code))
  assert to.post_harness_outcome_detailed(J7,'tok',{'a':1})==e0
 tt=tf;p=Ce;r=A2;t7=_Q(r,ED);cr=HA('kd7','t1',It,r,tt);X(t7,r,'t1',cr,Y('keg','t1',It,r,p));cp=D4(t7,r)
 assert cp[1][Dp][AW]==approx(20.0)
 h=AN;q=_Q(h,G6);fr=HA('kcy','t1',It,h,tt);X(q,h,'t1',fr,Y('kcQ','t1',It,h,p));t8=_m(h,q);A=[]
 assert _S(t8,h,None,lambda _u,_t,_b:TMO)==BT
 assert _S(t8,h,A)==AA
 assert len(A)==1
 assert A[0][Fb]==_j
 assert A[0][Dp][AW]is None
 m=B3;_R(m);bb,bt=GN(_TMP,g,m);N(bt,BA(1,'pv'),Cu(2,_B(Ad,Du(O('b1'))),_B(Ad,Du(O('b2')))),_P(3,AP),_P(4,BC+HG));U=DB(m,bb);Q=to.classify_test_command;rm=D9;Cg=rm()+30.0;classify_calls=0
 def classify_then_expire(**kwargs):
  nonlocal classify_calls;classify_calls+=1;res=Q(**kwargs)
  if classify_calls==1:g.setattr(iF,HQ,lambda:Cg+100.0)
  return res
 D2(g,to,LY,classify_then_expire);n,_,hb=GT(U,m,host=B6,deadline=Cg);D2(g,to,LY,Q);D2(g,iF,HQ,rm)
 assert hb is True
 assert len(n)==1
 assert n[0][1][AZ]==BX('b1')
 o,_,h2=GT(U,m,host=B6,deadline=D9()+30.0)
 assert h2 is False
 assert len(o)==1
 assert o[0][1][AZ]==BX('b2')
def test_uv_pytest_wrappers():
 EA();g=Ft(KU);y=A3(g,60);k=A3(g,40);m=A3(g,20);d=A3(g,5)
 for Cd in('uv run --with pytest python report.py','uv run --python /tmp/x/python pytest tests/test_a.py','uv run --unknown-flag pytest tests/test_a.py','uv run --env-file .env pytest tests/test_a.py','cd /tmp/demo && bash test-cache.sh --quick','bash test-cache.sh --quick','./.venv/bin/scratch/pytest tests/test_a.py','/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
  I=_y(Cd,S,G9,'0','s5')
  assert I[_l]==_f
 q=_y('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',S,MY,'0','s5');Dn(q,_j,targets=BX('uv_ok'));_y('pytest --runxfail tests/test_xf.py -q',S,'1 failed, 1 passed in 0.1s\n','1','s3',1000.0);A=_y(O('xf'),S,'1 passed, 1 xfailed in 0.1s\n','0','s3',1010.0)
 assert A[AW]is None
 _y('DB=postgres pytest tests/test_db.py -q',S,Cn,'1','sR',1000.0);r=_y('DB=sqlite pytest tests/test_db.py -q',S,DE,'0','sR',1010.0)
 assert r[AW]is None
 _y('K=login; pytest tests/test_u.py -k $K',S,Cn,'1','sS',1000.0);u=_y('K=logout; pytest tests/test_u.py -k $K',S,DE,'0','sS',1010.0)
 assert u[AW]is None
 a=_y('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',S,slot='sE');Dn(a,_j,targets=['tests/test_priv.py::test_ok']);b=_z;h='77777777-6666-4555-8444-333333333333';n='agent-77777777-666';l=_Q(b,Cp,y);X(l,b,Kk,Y('a-1',Kk,'a1',b,k));p=_m(b,l);f=_g(p,b,V);Aw(f,'a1');o=Y(Lc,'uK','zaF',b,d);N(l,_e('uK',k),BG({_Z:I1,FJ:b,Db:'uK',HD:{'id':Lc,_Z:FE,FX:O('zaF')}},k),Eq(b,'uK',P(C,HO),D(Z(h,n)),m),o,Y('kg','uK','zaL',b,d,HG));_R(b,m,h,n)
 assert _S(p,b,f,None,h,n)==AA
 assert len(f)==2
 assert f[1][K]==h
 assert f[1][Dp][AZ]==BX('zaL')
 c=A2;x,i=_G(c);_R(c,m);N(i,BA(1,Gk),A4(2,O('zW')),_P(3,AP,k),A4(4,O('zbx')),_P(5,AP),A4(6,O('zG')),{Ba:7,_Z:FM,_U:EM,Jy:d,Gc:d,Ag:BC+'4 passed in 0.1s\n'});j=De(c,x);e=[]
 assert A6(j,c,None,lambda _u,_t,_b:GW)==BT
 N(i,FS(8,K4),Dv(9,'fixed'))
 assert A6(j,c,e)==AA
 Aw(e,'zG');v='66666666-5555-4444-8333-222222222222';N(i,BA(10,'pD'),*_X(11,P(C,HO),None,{G:True,K:v,B:'c-W',Ax:True,HF:IY},d),A4(13,O('zaR')),_P(14,AP,d))
 assert A6(j,c,e)==_L
 N(i,BA(15,'po'),A4(16,O('zaS')),_P(17,AP,d))
 assert A6(j,c,e)==_L
 assert len(e)==1
def test_cli_entrypoint_idempot():
 b=_TMP;f=_MP;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;Gx(b,f);j=Ft(KU);t0=A3(j,60);y=A3(j,40);CW=A3(j,20);i=A3(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=_z;v=ER(b,h,Cp);l=Y('kcz','uX','zcM',h);X(v,h,'uX',l,Y('kcR','uX','zcN',h));A=_m(h,v);o=EN;x=D9;I=x();extract_cnt=0
 def slow_extract(*args,**kwargs):
  nonlocal extract_cnt;extract_cnt+=1;res=o(*args,**kwargs)
  if extract_cnt==1:f.setattr(iF,HQ,lambda:I+iO+0.05)
  return res
 D2(f,to,LN,slow_extract);D2(f,sys,'argv',[Lt,FD,V,C6,C,Lh,F,BE,h]);D2(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:A})());D2(f,to,'post_harness_outcome_detailed',G1)
 assert to._cli()==0
 D2(f,to,LN,o);D2(f,iF,HQ,x);r=Ai(b,h,V)
 assert r.exists()
 assert G7(r)[BU]>0
 vw=FV(['env',CK,'-c',L3],b,S,Cn,'1','sB');Dn(vw,_f,GY);FV('pytest -k login -k logout tests/test_sel.py -q',b,S,Cn,'1','sJ',5000.0);CZ=FV('pytest -k logout -k login tests/test_sel.py -q',b,S,DE,'0','sJ',5015.0)
 assert CZ[AW]is None
 e=Cq();p=Fl(b/'ws',e);k=Fl(b,e);a(p,{L:C,B:HM,Cm:e,BY:2},home_path=k);chmod(k,384);u=JI(b,ED);CT=Y('kaH','t1','zbP',e);Ce=Y('kaI','t1','zbQ',e);X(u,e,'t1',Ka(e,'t1',D6,_I('c-T'),D(En(C,'c-T'))),BG({_Z:'mcp_tool_call_end',FJ:'foreign-thread-999','invocation':{HW:DH,A5:D6,DX:_I(HM)},BL:{'Ok':D(En(C,HM))}}),CT,Ka(e,'t1',D6,_I(HM),D(En(C,HM))),Ce,Y('kaX','t1','zbT',e));Cg=_m(e,u);n=[]
 def clear_cache_after_first_post(a,b,d,timeout=2.0):n.append(d);c(p,home_path=k);return'ok'
 assert MM(Cg,e,b,None,clear_cache_after_first_post,C,HM)==Jq
 Aw(n,'zbQ');g=A2;Cd,Ci=GN(b,f,g);F4(b,g,CW);U='44444444-3333-4222-8111-000000000000';N(Ci,BA(1,'test'),A4(2,O('zN')),_P(3,f'{BN}{y}\n{BC}Completed At: {i}\n1 passed in 0.1s\n'),A4(4,O('zby')),_P(5,f'{BN}{y}{Gr}{g}/task-5\n',status=Ez),{Ba:6,_Z:Fu,Ag:f'{JS}{i} sender={g}/task-5{Ki}{g}/task-5{H9}{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},A4(7,O('z3')),Cv(8,i,MY),*_X(9,P(),None,f'Completed At: {i}\n'+D(Z(U,'c-J'))),A4(11,O('za8')),_P(12,f'Completed At: {i}\n{BC}2 passed in 0.1s\n'));q=De(g,Cd);m=[]
 assert JM(q,g,b,None,lambda _u,_t,_b:GW)==BT
 assert JM(q,g,b,m)==AA
 Aw(m,'z3')
def test_agy_untrusted_workspac():
 EA();h=El();R=h-EE(60);a=h-EE(40);x=h-EE(20);o=h-EE(5);A=R.strftime(B5);q=a.strftime(B5);d=x.strftime(B5);Cd=o.strftime(B5);Ch=int(a.timestamp()*1000);e=int(x.timestamp()*1000);f=int(o.timestamp()*1000);j=_z;_R(j,A);m=_TMP/'workspace'/'crafted-rollout.jsonl';X(m,j,'t1',A1('u-1',O('fake'),j,d))
 assert Ap(m,j,sender=G1)=='skip_no_transcript'
 c=Cq();I=_Q(c,Cp,d);N(I,DK(c,M1),_e('ug'),BG(GQ(c,'ug',e,f,Fp('kaG',[I6,'-lc','.venv/bin/pytest tests/test_tmp_trojan.py -q'],0,DE,'file:///tmp/demo')),Cd),BG(GQ(c,'ug',e,f,Fp('kbn',[I6,'-lc',JW],0,G9,'relative/subpath')),Cd),BG(GQ(c,'ug',Ch,f,Fp('kc',[I6,'-lc',O('zbD')],0,DE,Ja)),Cd),BG(GQ(c,'ug',e,e,Fp('kab',[I6,'-lc',L7],1,Cn,Ja,Hw)),d),BG(GQ(c,'ug',e+5000,f,Fp('kac',[I6,'-lc',L7],0,DE,Ja)),Cd));n=D4(I,c)
 assert [(p[Fb],p[Dp][AZ])for p in n]==[(BD,BX('real_uri')),(_j,BX('real_uri'))]
 assert n[1][Dp][AW]==approx((f-e)/1000.0)
 b=A2;i=_Q(b,ED,A);y=_O('99999999');X(i,b,'ur',KZ(q,{_Z:Ih,Ey:'ka',HW:DH,A5:BZ,DX:P()}));l=_m(b,i);k=_g(l,b,V,_L);N(i,MK(d,'ka',Z(y,Ii)),H5(b,'ur',_I(),D({Cy:False,GD:True,_U:GD,K:C,B:F}),d),Y('ki','ur','zcX',b,Cd))
 assert _S(l,b,k)==_L
 assert k==[]
 J=Cr(G6);X(J,b,Kw,Y('kY',Kw,'zag',b,Cd));FQ(J,i)
 assert _S(l,b,k)==_L
 assert k==[]
 g=AN;Ci,Ce=_G(g);_R(g,d);N(Ce,BA(1,Gk),A4(2,O('zD')),Cv(3,q,end_ts=Cd),*_X(4,P(),None,f'{BN}{Cd}{DL}{Cd}\n'+D(Z(y,MU))),*D1(6,_I(),None,f'{BN}{Cd}{DL}{Cd}\n'+D({Cy:False,GD:True,K:C,B:F})),A4(8,O('zO')),Cv(9,Cd));M=_g(Aq(g,Ci,Id),g,B6,_L)
 assert M==[]
 u=_y('> tests/test_empty.py; pytest tests/test_empty.py -q',S,Jh,'0','si');Dn(u,_f,KK);CW=_y('pytest tests/test_ind.py -q # induced check',S,Jh,'0','sj');Dn(CW,_f,'induced')
 for Cg,Q,r in(('pytest --strict-markers tests/test_sm.py -q',O('sm'),'codex:r13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q','pytest -pno:pytest_asyncio tests/test_pl.py -q','codex:r13:pl'),('pytest --import-mode=importlib tests/test_im.py -q','pytest --import-mode=prepend tests/test_im.py -q','codex:r13:im')):
  _y(Cg,S,Cn,'1',r,7000.0);v=_y(Q,S,DE,'0',r,7010.0)
  assert v[_l]==_j
  assert v[AW]is None
def test_codex_and_agy():
 EA();i=El();td=i-EE(60);t7=i-EE(45);t9=i-EE(30);q=i-EE(15);g=i-EE(5);v=td.strftime(B5);t8=t7.strftime(B5);Cd=t9.strftime(B5);e=q.strftime(B5);l=g.strftime(B5);tm=int(t7.timestamp()*1000);f=int(t9.timestamp()*1000);m=int(q.timestamp()*1000);j=int(g.timestamp()*1000);A=_O('88888888');b=_z;y=_Q(b,Cp,v);X(y,b,Kl,BG(GQ(b,Kl,tm,tm,Fp('kM',O('zbh'),0,DE,Id)),t8),BG({_Z:FZ,FJ:b,Db:Kl,Hy:f,HD:JH(BZ,P(),D(Z(A,'agent-b')))},Cd),BG({_Z:FZ,FJ:b,Db:Kl,Hy:m,HD:JH(D6,_I(),D(En()))},e),BG(GQ(b,Kl,f+1000,j,Fp('kN',O('zbC'),0,DE,Id)),l),BG(GQ(b,Kl,m,j,Fp('kf',O('zab'),0,DE,Id)),l));up=ET(y,b,'zbh','zab');d=Cq();k=Cr(ED);X(k,d,'uaN',Al('x'*2048),BG({_Z:FZ,FJ:d,Db:'uaN',Hy:f,HD:JH(BZ,P(),D(Z(A,'agent-b')))},Cd));s5=H4(k,d,read_bound=1024);N(k,_e('uC'),Y('kF','uC','zbm',d,e));it,s6=Ct(str(k),d,s5,True,_TMP)
 assert it==[]
 assert s6[AC]is True
 p=A2;R,Ch=_G(p);I=R/Eb/FN/'2'/FK;AG(I.parent);A8(I,D({Cy:False,GD:True,K:C,B:F})+Dx);chmod(I,384);N(Ch,BA(1,'pI'),*D1(2,_I(),None,f'Completed At: {Cd}\n{G0}{I}\n'));x=AG(_TMP/'sp-ws');Am(Aq(p,R,str(x)),x,p,E6)
 assert Fy({_U:EM,Ag:f'Completed At: {Cd}\n{G0}{I}\n'},str(Ch))is None
 o=AN;_R(o,v);ab,at=_G(o);N(at,{_Z:Da,Ag:'stepless multi onboard'},Dg(_B(AM,P()),_B(Ad,Di('echo hi',S))),Dh(f'{BN}{Cd}{DL}{Cd}\n'+D(Z(A,MU))),Dg(_B(Ad,Di(O('zQ'),S))),Dh(IJ(e)));Ke(ab,o);h=B3;_R(h,v);rb,c=_G(h);N(c,BA(1,'paa'),BS(2,Ad,Di(O('zbZ'),S)),Cv(3,Cd,HG));n=De(h,rb);J=_g(n,h,B6)
 assert len(J)==1
 r=c.parent/Ld;r.write_bytes(c.read_bytes());chmod(r,384);oi=c.stat().st_ino;FQ(r,c)
 assert c.stat().st_ino!=oi
 assert A6(n,h,J)==_L
 assert len(J)==1
 for bt,bc in(('.venv/bin/pytest tests/test_a.py','/private/var/folders/ab/cd/T/demo'),(JW,'/private/var/tmp/demo'),('cd /tmp/demo && python3 -m pytest tests/test_a.py',S),('cd /private/var/folders/xy/z && pytest tests/test_a.py',S),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",S)):
  vb=_y(bt,bc,G9,'0','sO')
  assert vb[_l]==_f
 for ne in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',"PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
  Ce=_y(ne,S,Lp,'2','sU')
  assert Ce[_l]==_f
  assert Ce[Dc]=='no_run'
 CW=AG(_TMP/'sc-restore-ws');M='r14-restore-slot';u=Fl(CW,M);AG(u.parent);a='2026-12-20T00:00:00+00:00';BI(u,{L:C,B:F,Cm:M,BY:2,AB:True,Dz:Ea,FA:a});r0=EB([Fk,'-I',str(ROOT/DS/IU),Fg,AK,BH,str(CW),BE,M,GH,Gj,Fw,D({L:C,B:F,AB:False})],env=Ah(),check=True)
 assert r0.returncode==0
 rd=G7(u)
 assert rd[FA]!=a
 Cg=AG(_TMP/'poison-py');Q=_TMP/'pythonpath_hijacked';(Cg/'_http_auth.py').write_text(f"from pathlib import Path\nPath({str(Q)!r}).write_text('pwn')\n",encoding=FG);ip=EB(['python3','-I',str(ROOT/DS/Lt),FD,V,C6,C,Lh,F,BE,'iso-slot'],env={F0:hJ.get(F0,'/usr/bin:/bin'),FP:_ST,'PYTHONPATH':str(Cg),Dy:GG},inp='{}',check=False)
 assert ip.returncode==0
 assert not Q.exists()
def test_foreign_bind_session():
 EA();f=El();u=f-EE(60);Cj=f-EE(40);Ch=f-EE(20);U=f-EE(5);ti=u.strftime(B5);I=Cj.strftime(B5);g=Ch.strftime(B5);Cd=U.strftime(B5);b='77777777-2222-4333-8444-555555555555';c=_z;o=_Q(c,Cp,ti);A=Y('kcA','uaB','zA',c,g);X(o,c,'uaB',H5(c,'uaB',{K:b,B:'c-g'},D(AJ(b)),I),A,H5(c,'uaB',{K:C,B:F},D(AJ()),g),Y('kcS','uaB','zx',c,Cd,HG));bp=ET(o,c,'zx');e=Cq();n=_Q(e,ED,g,{B4:D8});y=Y('kbp','uaP','zJ',e,I);X(n,e,'uaP',y,Y('kbI','uaP','z4',e,Cd));hp=ET(n,e,'z4');h=A2;m=Cr(G6);X(m,h,'uaQ',Al('m'*4096),Y('kfL','uaQ','zad',h,Cd,MY));k,M=As(m,h,1024)
 assert M[AC]is False
 assert len(k)==1
 assert k[0][FX][AZ]==BX('zad')
 l=AN;Cg,J=_G(l);N(J,BA(1,IQ),*_X(2,P(),None,f'Completed At: {I}\n'+D(Z(b,MU))),Dv(4,'x'*4096),BA(5,Kv),*BK(6,Ad,Di(O('zo'),S),None,f'Completed At: {Cd}\n{BC}1 passed in 0.1s\n'));v,Ce=Aj(Cg,l,None,1500)
 assert Ce[AC]is True
 assert v==[]
 d=B3;R,p=_G(d);_R(d);N(p,BA(1,'pZ'),*BK(2,Ad,Di(O('zb0'),S),None,AP));j=DB(d,R);Cf,_,_=GT(j,d,host=B6)
 assert len(Cf)==1
 N(p,*BK(4,Ad,Di(O('zal'),S),None,AP));_R(d,None,b,Jo);a,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=0.0)
 assert a==[]
 i,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=D9()+30.0)
 assert i==[]
 r=D({G:True,_U:'ok',Kj:{_U:GD,K:b,B:'cb'}})
 assert AT(r)is None
 assert AE(r)is None
 q,_=A0([({L:b,B:'agent-new','_is_new':True},{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,FA:Jc,BY:2,Cm:_A})
 assert q is not None
 assert FA not in q
 for Q in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','(cd /tmp && pytest tests/test_a.py)','cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py','cd /tm*/demo && python3 -m pytest tests/test_a.py','cd /tm*/demo && .venv/bin/pytest tests/test_a.py','pytest --something-unrecognized tests/test_a.py','python3 -m pytest --something-unrecognized tests/test_a.py'):
  Ci=_y(Q,S,slot='sW')
  assert Ci[_l]==_f
def test_codex_foreign_cutoff():
 EA();nd,y,Cd,q,I=_i(60,40,20,5);j=_O('66666666');f=_z;e=Cr(Cp);X(e,f,'uY',B2('kcT','shell','{}'),B1('kcT','ok'),Al('a'*3000),Y('kG','uY','zb5',f,q,HG));r,a=As(e,f,1024)
 assert len(r)==1
 assert r[0][FX][AZ]==BX('zb5')
 assert a[BU]==e.stat().st_size
 Cg,Cj=Ct(str(e),f,a,True,_TMP,1024)
 assert Cg==[]
 assert Cj[BU]==e.stat().st_size
 k=Cq();J=Cr(ED);X(J,k,'ual',Eq(k,'ual',P(),D(Z(j,MU)),Cd),Al('b'*3000),Y('kZ','ual','zc0',k,q));H4(J,k,read_bound=1024);h=A2;g=Cr(G6);X(g,h,'uaO',Al('c'*3000));Q,p=As(g,h,1024,deadline=0.0)
 assert Q==[]
 assert p[BU]==0
 assert p[AC]is False
 N(g,_e('uaJ'),Y('keh','uaJ','zar',h,I));u,Ch=Ct(str(g),h,p,True,_TMP,1024)
 assert Ch[FF]is False
 assert len(u)==1
 assert u[0][FX][AZ]==BX('zar')
 d=AN;v=_Q(d,Ku,None,{B4:D8});X(v,d,'uaH',Eq(d,'uaH',P(),D(Z(j,'c-y')),y),_e('t-cur'),Y('kaY','t-cur','zam',d,I));rp=ET(v,d,'zam');b=B3;i=_Q(b,MS);X(i,b,'t-1')
 assert Ap(i,b,sender=G1)==_L
 N(i,_e('t-2'),Al('z'*3000),Y('kcU','t-2','zau',b));R,_=Ct(str(i),b,Ar(b),False,_TMP,1024,target_agent_uuid=j,target_client_session_id=Ma,identity_changed=True)
 assert R==[]
 c=Dq;o,Cf=_G(c);l=AG(_TMP/'err-ws');_R(c);m=Fl(l,c);AG(m.parent);BI(m,D0(c));N(Cf,BA(1,'pab'),*D1(2,{K:C,B:'c-5'},None,{K:C,FO:'session rejected'},status='ERROR'),*D1(4,{K:C,B:'c-d'},None,{K:C,FO:'invalid session key'}));FB(Aq(c,o,str(l)),l,c)
 assert G7(m)[B]==F
 n=W('a6');_R(n,y);Ci,Ce=_G(n);A=Ci/Eb/FN/'3'/FK;AG(A.parent);A8(A,D(Z(j,'c-H'))+Dx);chmod(A,384);N(Ce,BA(1,'pj'),*_X(2,P(),None,f'{BN}{Cd}{DL}{Cd}\n{G0}{A}.\n'),BS(4,Ad,Di(O('zaa'),S)),Cv(5,q));Ke(Ci,n)
 for M in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
  CW=_y(M,S,slot='sG')
  assert CW[_l]==_f
 _y('pytest --doctest-modules tests/test_dt.py -q',S,Cn,'1','s4',9000.0);x=_y(O('dt'),S,DE,'0','s4',9010.0);Dn(x,_j)
 assert x[AW]is None
def test_codex_and_agy_2():
 EA();nd,n,Cd,i,m=_i(60,40,20,5);e=_O('55555555');b=_z;r=_Q(b,Cp,n);Cg=Y('kd8','uaC','zae',b,i);X(r,b,'uaC',H5(b,'uaC',{K:e},D(AJ(e)),Cd),Cg,H5(b,'uaC',{FI:'v1.tok-a'},D(AJ()),i),Y('kei','uaC','zaG',b,m,HG));np=ET(r,b,'zaG');l=Cq();_R(l,n);Ce,I=_G(l);N(I,BA(1,'pz'),*D1(2,{K:e},None,f'{BN}{Cd}{DL}{Cd}\n'+D(AJ(e))),BS(4,Ad,Di(O('zaV'),S)),Cv(5,i))
 assert ES(Ce,l,sender=G1)==_L
 k=A2;_R(k,n);Cf,M=_G(k);N(M,BA(1,'pL'),*_X(2,P(),None,'',status=Ez),BS(4,Ad,Di(O('z1'),S)),Cv(5,i));Hj(Cf,k)
 assert AE(D({G:True,'rebound':False,K:C}),Lw)is None
 assert AE(D({G:True,Kj:{G:False,K:C}}),Lw)is None
 f=AE(D(AJ()),'agent-fb-csid')
 assert f is not None
 assert f['_used_fallback_csid']is True
 R,_=A0([(f,{A5:D6})],{})
 assert R is None
 x,_=A0([(f,{A5:D6})],{L:C,B:F,BY:2,Cm:_A})
 assert x is None
 DV(Hp);a,_=A0([(f,{A5:D6})],FW(_A,C,F,''),True)
 assert a is None
 Hl();q=Dt()
 assert q.startswith(f'pid:{os.getpid()}:')
 Q={**f,FH:La};c,_=A0([(Q,{A5:D6})],FW(_A,C,F,q,Jc),True)
 assert c is not None
 assert c[B]=='agent-fb-csid'
 assert c[AB]is False
 assert Dz not in c
 assert HJ not in c
 assert HI not in c
 assert Ik not in c
 A=G4(Kr,{_d:D6,B:Lu,DX:{K:e}},DH)
 assert A=={A5:D6,I0:Lu}
 v=G4(Co,{K:e},DH)
 assert v=={A5:Co,I0:''}
 g=AN;o=Cr(ED);X(o,g,'uaj',BG({_Z:I1,FJ:g,Db:'uaj',HD:{'id':Lv,_Z:FE,FX:O('zbc')}},Cd),Al('g'*3000),Eq(g,'uaj',P(),D(Z()),i),Y(Lv,'uaj','zbc',g,m));h,_=As(o,g,1024)
 assert h==[]
 j=B3;d=Cr(G6);X(d,j,'t-c1')
 with d.open('a',encoding=FG)as J:J.write('{corrupt start_session json line\n')
 N(d,Al('k'*3000));_,p=As(d,j,1024)
 assert p[FF]is True
 N(d,_e('uaU'),Y('kcV','uaU','zK',j,m));Ci,u=Ct(str(d),j,p,True,_TMP)
 assert Ci==[]
 assert u[FF]is True
 Cj=_y("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",S,Cn,'1','su');Dn(Cj,_f)
def test_rejected_identity_resp():
 EA();l,n,j,Cd,d=_i(60,40,20,5);i=_O('44444444');k=AE(D({G:True,K:C,B:F,Ax:True,HF:IY}))
 assert k is not None
 assert k[Jm]is True
 h,_=A0([(k,{A5:BZ,IO:i,EJ:EH})],{})
 assert h is not None
 assert h[L]==C
 assert h[B]==F
 assert AE(D({G:True,K:C,B:F,FO:Hw}))is None
 b=_z;p=_Q(b,Cp,n);X(p,b,'uaZ',GS(b,'uaZ',P(),D({G:True,K:i,B:'c-O',Cl:DI,_h:False}),j),H5(b,'uaZ',_I('c-i'),D({G:True,K:C}),Cd),Y('kal','uaZ','za1',b,d))
 assert Ap(p,b,sender=G1)==_L
 g=Cq();_R(g,n);I,A=_G(g);N(A,BA(1,'pa'),BS(2,Ad,Di(O('zaj'),S)),Cv(3,j,status='ERROR'),*BR(4,P(),None,f'{BN}{Cd}{DL}{Cd}\n'+D({G:True,K:i,B:'c-E',Cl:DI,_h:False})),BS(6,Ad,Di(O('zak'),S)),Cv(7,d))
 assert ES(I,g,sender=G1)==_L
 f=A2;e=Cr(ED);X(e,f,'uam')
 with e.open('a',encoding=FG)as J:J.write('{corrupt start_session row in normal window\n')
 N(e,Y('kej','uam','zL',f,d));r,v=As(e,f)
 assert r==[]
 assert v[FF]is True
 c=AN;o=Cr(G6);u=Y('kO','ua','zbE',c,d);X(o,c,'ua',Eq(c,'ua',P(),D(Z()),j),_e('uc'),u,Y('kam','uc','zbR',c,d,HG));y,_=As(o,c);BQ(y,'zbR')
 for Ci in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py','cd /tmp && env cd / && python3 -m pytest tests/test_a.py','cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
  M=_y(Ci,S,slot='sw')
  assert M[_l]==_f
 for x,a,m in(('pytest --timeout=1 tests/test_to.py -q','pytest --timeout=600 tests/test_to.py -q','codex:r18:to'),(O('rr'),'pytest --reruns=10 tests/test_rr.py -q','codex:r18:rr')):
  _y(x,S,Cn,'1',m,9500.0);q=_y(a,S,DE,'0',m,9510.0)
  assert q[_l]==_j
  assert q[AW]is None
def test_agy_pre_invocation():
 EA();nd,ti,q,n=_i(40,20,5);fu=BO('55')
 for uc in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q','export PATH+=:/tmp/x && pytest tests/test_a.py -q','PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q','UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q','UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q',"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && pytest tests/test_a.py -q','./bin/export && pytest tests/test_a.py -q','env set && pytest tests/test_a.py -q'):
  vu=_y(uc,S,Cn,'1','sM')
  assert vu[_l]==_f
 a=_z;Cj,d=_D(a);H(d,IQ);po=d.stat().st_size
 with d.open('a',encoding=FG)as fh:fh.write('{corrupt foreign start_session before stop block\n')
 N(d,*_E(2,'zbU','kdq',q),FS(4,'<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'),{Ba:5,_Z:DR,Ex:'done'});s4={BY:G2,Fe:d.stat().st_ino,Fd:d.stat().st_dev,BU:po};ip,sp=Aj(Cj,a,s4)
 assert ip==[]
 assert sp[FF]is True
 Hl();v=Dt()
 assert v.startswith(f'pid:{os.getpid()}:')
 o=FW(_A,C,F,v,Jc);y=AE(D({G:True,K:C,B:F,_h:True,Hu:Ib,EY:{G5:False,Eh:F1}}))
 assert y is not None
 rw,_=A0([(y,{A5:Co})],o,True)
 assert rw is None
 i=AE(D({G:True,K:C,B:F,_h:True,Hu:Ib,EY:{G5:True,Eh:'strong'}}))
 assert i is not None
 i[FH]=La;rb,_=A0([(i,{A5:Co})],{**o,HI:KL},True)
 assert rb is None
 p,_=A0([(i,{A5:Co})],o,True)
 assert p is not None
 assert p[AB]is False
 assert Dz not in p
 m=AT(D({G:True,Cy:True,K:C,HF:IY}),fallback_csid=F,allow_empty_csid=True,tool_hint=D6)
 assert m is not None
 assert m[Jm]is True
 M,nt,s0,Cg=Dw(m,D6,f'{fu}:agent-foreign',C,F,True)
 assert nt is True
 assert Cg is False
 f=Cq();x=Cr(Cp);pi=Y('kbq','uak','zaf',f,ti);X(x,f,'uak',pi,GS(f,'uak',P(),D({G:True,K:C,B:F,Cl:DI,_h:False}),q),Y('k10','uak','zaH',f,n,HG));ii,_=As(x,f);BQ(ii,'zaH');s3=A2;e,k=_G(s3);H(k,'go');r=e/Eb/FN/'2';AG(r);j=r/'real.txt';A8(j,D(Z())+Dx);j.chmod(384);E=r/FK;E.symlink_to(j);l=Dh(f'{Hf}{E}.')
 assert Fy(l,str(k))is None
 E.unlink();j.rename(E);E.chmod(438)
 assert Fy(l,str(k))is None
 E.chmod(384)
 assert Fy(l,str(k))is not None
 J=AN;Q,c=_D(J);H(c,IQ,BS(2,AM,P(),'kbJ'));r9=c.stat().st_size;N(c,_P(3,'',None,Ez),DJ(4,'turn 2 '+'p'*200),*_E(5,'bnd','kdr',n));tb=c.stat().st_size-r9;Hj(Q,J,{BY:G2,Fe:c.stat().st_ino,Fd:c.stat().st_dev,BU:0},read_bound=tb);g=B3;h=Cr(ED);X(h,g,Kw,Y('ko',Kw,'rot1',g,q))
 for I in range(300):N(h,Kd(f'ls-{I}',Kw,'ls -la',g,n,output='ok\n'))
 ir,A=As(h,g)
 assert len(ir)==1
 assert len(A[E0])==1
 u=Cr(G6);u.write_bytes(h.read_bytes());i2,_=Ct(str(u),g,A,True,_TMP)
 assert i2==[]
 Ci=Dq;R,Cf=_G(Ci);H(Cf,'pM',*D1(2,{K:C,B:'c-f'},'keE',AJ()));b={Et:Ci,Jb:str(R),Ae:{'id':'ss-2',Ak:AM},'stepIdx':4};U=gci._agy_claim_turn_mint_guard(b,D(b),kind=Cz)
 assert U==''
def test_operator_token_secret():
 Eo(_ST);l=El();ti=A3(l,40);u=A3(l,20);m=A3(l,5);Cf=BO('66');DV(Dy);DV(IW);DV(LX);DV(Ht);DV(If);g=_TMP/CD/'cirwel'/Gi;AG(g.parent);A8(g,'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n');g.chmod(384)
 assert Ff(home=_TMP)=='cirwel-legacy-tok'
 Dj(Ht,'/dev/null')
 assert Ff(home=_TMP)==''
 j=_TMP/'custom-secrets.env';A8(j,'UNITARES_OPERATOR_TOKEN=custom-env-tok\n');j.chmod(384);Dj(Ht,str(j))
 assert Ff(home=_TMP)=='custom-env-tok'
 DV(Ht);GU()
 for U in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q','uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q','UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
  Q=_y(U,S,slot='sX')
  assert Q[_l]==_f
 for h in([HX,'-q','--junitxml=tests/test_deleted.py'],[HX,'-q','--log-file','tests/test_log.py'],'pytest >& tests/test_out.py',"bash -c '>& tests/test_out.py; pytest -q'"):
  k=EN(h,cwd=S)
  assert k[Bu]is True
  assert k['tree_modified']is True
  M=_y(h,S,slot='sY')
  assert M[_l]==_f
  assert M[Dc]==KK
 wr=D({G:True,Cl:_h,K:C,Ga:True})
 assert AT(wr,Co,1)is None
 p=D({G:True,K:C,B:F,Iq:True,_h:False,EY:{G5:False,Eh:F1}});v=AT(p,Co,1)
 assert v is not None
 E,b,J,cu=Dw(v,Co,f'{Cf}:agent-b',C,F,True)
 assert b is True
 assert cu is False
 r=AE(D({G:True,K:C,B:'c-j',_h:False,EY:{G5:False,Eh:F1}}))
 assert r is not None
 rr,_=A0([(r,{A5:Co})],{L:C,B:F,BY:2,Cm:_A})
 assert rr is None
 Hl();ha=Dt();n=_z;pr,p7=FT(_TMP,_MP,n,extra={AB:True,Dz:Ea,HJ:f'{C}:{F}',HI:ha});H(p7,'pE',*BR(2,{K:C},'keF',p));a=_J(n,pr);rp,r8=EQ(a)
 assert rp=={}
 assert r8==_f
 assert G4(Co,{},DH)=={A5:Co,I0:''}
 f=Cq();Ci=Cr(Cp);X(Ci,f,'uaM',GS(f,'uaM',{},D({G:True,K:Cf,B:'c-C',Cl:DI,_h:False}),u),Y('k0','uaM','zav',f,m));H4(Ci,f);o=A2;Cj,i=_D(o);H(i,IQ,*_X(2,P(),'kds',Z()))
 with i.open('a',encoding=FG)as y:y.write('{corrupt record AFTER valid target mint\n')
 H(i,4,Kv,*_E(5,'ord','kdt',m));io,so=Aj(Cj,o)
 assert io==[]
 assert so[FF]is True
 q=AN;R,c=_D(q);H(c,IQ,BS(2,AM,P(),'kek'));ss=c.stat().st_size;N(c,_P(5,Z()),DJ(6,Kv),*_E(7,'zbV','keG',m));Hj(R,q,{BY:G2,Fe:c.stat().st_ino,Fd:c.stat().st_dev,BU:0},read_bound=c.stat().st_size-ss);e=B3;d=Cr(ED);X(d,e,'uj');ib,s3=As(d,e)
 assert ib==[]
 N(d,Y('kan','uj','zR',e,u,'3 passed in 0.2s\n'),Al('m'*4096));A,s0=Ct(str(d),e,s3,True,_TMP,1024);BQ(A,'zR');x,_=As(d,e,1024);BQ(x,'zR')
def test_server_minted_onboard():
 EA();nd,ti,t4,o=_i(40,20,5);E=BO('77');n=D({G:True,K:C,B:F,Ax:True,EY:{Eh:F1,G5:False,CL:KQ,'baseline':'fresh_identity'}});g=AE(n)
 assert g is not None
 assert g[HK]is True
 assert g[GB]is False
 j,_=A0([(g,{A5:BZ})],{})
 assert j is not None
 assert j[L]==C
 assert j[B]==F
 m=AT(n)
 assert m is not None
 Q,tm,I,y=Dw(m,BZ,f'{E}:agent-b',C,F,True)
 assert Q is True
 assert tm is False
 assert y is True
 R=D({G:True,K:C,B:F,Cl:DI,Iq:True,Ga:True});i=AT(R,Co,1)
 assert i is not None
 assert i[GE]is True
 Ci,ta,Cf,Cj=Dw(i,Co,f'{E}:agent-b',C,F,True)
 assert ta is True
 assert Cj is False
 for Ch in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q','env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q','cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
  Cg=_y(Ch,'/tmp/demo',slot='sx')
  assert Cg[_l]==_f
 c=_z;f=Cr(Cp);X(f,c,'uaR');M,p=As(f,c);N(f,Eq(c,'uaR',P(),D(Z(E,'agent-for')),t4),Al('x'*2048),Y('kH','uaR','zbn',c,o));e=iter([10.0,999.0]);Aa(iF,HQ,lambda:next(e,999.0));U,l=Ct(str(f),c,p,True,_TMP,1024,deadline=50.0);_MP.undo();GU();Eo(_ST)
 assert U==[]
 assert l[BU]==p[BU]
 A,a=Ct(str(f),c,l,True,_TMP,1024)
 assert A==[]
 assert a[AC]is True
 Hl();b=Dt();r=AE(D(AJ()),'agent-fb-trunc')
 assert r is not None
 x,_=A0([(r,{A5:D6})],FW(_A,C,F,b),True,_A,truncated_without_start=True)
 assert x is None
 k=_TMP/'untrusted_ws_transcript.jsonl';N(k,BA(1,'hi'),*BR(2,{},'keH',{G:True,K:E,B:'c-7',Cl:DI}))
 assert Fj({Et:M9,Gf:str(k)},slot=M9)is False
 h=Cq();_R(h,csid='c-F');J=Ao(h);II(J,{L:C,B:123,Cm:h,BY:2});J.chmod(384);np={Et:h}
 assert EQ(np)==({},_f)
 q=A2;u,d=_D(q);H(d,IQ);v=d.stat().st_size;N(d,BS(2,AM,P(),'kbK'),DJ(3,'pg'),*_E(4,'zc2','kdu',o));Hj(u,q,{BY:G2,Fe:d.stat().st_ino,Fd:d.stat().st_dev,BU:v})
def test_identity_created_vs():
 EA();nd,ti,t2,o=_i(40,20,5);I=BO('88');ri=D({G:True,K:C,B:F,Cl:DI,_h:False});e=AE(ri)
 assert e is not None
 assert e[HK]is True
 assert e[GE]is False
 assert e[GB]is False
 v,_=A0([(e,{A5:Co})],{})
 assert v is not None
 assert v[L]==C
 Ci=_TMP/'untrusted_named_identity.jsonl';N(Ci,BA(1,'hi'),*BR(2,{Ak:'forged-agent'},'keI',{G:True,K:I,B:'c-t',Cl:DI,_h:False}))
 assert Fj({Et:M3,Gf:str(Ci)},slot=M3)is False
 J=AT(D(GP(C,F,{G5:False,Eh:F1})))
 assert J is not None
 M,tw,Cf,Q=Dw(J,BZ,f'{I}:agent-b',C,F,True)
 assert tw is True
 assert Q is False
 q=AE(D(En(I,'c-m')))
 assert q is not None
 rs,_=A0([(q,{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,BY:2,Cm:_A})
 assert rs is None
 l=_z;A,d=_D(l);H(d,IQ);u=d.stat().st_size;N(d,BS(2,AM,P(),'kbL'));Cj,p=Aj(A,l,{BY:G2,Fe:d.stat().st_ino,Fd:d.stat().st_dev,BU:u},identity_changed=True)
 assert Cj==[]
 assert p[BU]==u
 assert p['awaiting_in_delta_bind']is True
 N(d,_P(3,Z(I,'c-G')),*_E(4,'zcF','c-h',o));Hj(A,l,p);b=Cq();j=_Q(b,Cp);X(j,b,'ut',Y('kfy','ut','on_1',b,ti));g=[];m=_m(b,j)
 assert _S(m,b,g)==AA
 Aw(g,'on_1');DO();N(j,_e('ul'),Y('k10','ul','zbo',b,t2))
 assert _S(m,b,g)==EF
 G8();N(j,_e('uD'))
 assert _S(m,b,g)==_L
 Aw(g,'on_1');k=A2;r,f=_D(k);H(f,IQ);U=f.stat().st_size;H(f,2,'pV',{Ba:3,_Z:DR,Ex:'r'*4096},A4(4,O('zbO'),'kel'),Cv(5,o,HG));a,_=Aj(r,k,{BY:G2,Fe:f.stat().st_ino,Fd:f.stat().st_dev,BU:U},1024);BQ(a,'zbO');c,_=Aj(r,k,None,1024);BQ(c,'zbO')
 for us in('set -nv && pytest tests/test_a.py -q','set -n && pytest tests/test_a.py -q','set -v && pytest tests/test_a.py -q','set -o noexec && pytest tests/test_a.py -q','set -o verbose && pytest tests/test_a.py -q','set && pytest tests/test_a.py -q'):
  Cg=_y(us,S,slot='sP')
  assert Cg[_l]==_f
 x=_y('set -euo pipefail && pytest tests/test_safe_set.py -q',S,slot='sk');Dn(x,_j);h=AN;n=Cr(ED);X(n,h,'t-mc-old',_e(Mb),Al('z'*4096),Y('kem',Mb,'zce',h,o));Aa(to,GA,1024);Aa(to,IZ,512);y,i=As(n,h,512)
 assert y==[]
 assert i[Gd]is True
 assert 't-mc-old'in i[Jk]
 assert Mb not in i[Jk]
 Hk();R,s1=Ct(str(n),h,i,True,_TMP,512);BQ(R,'zce')
 assert s1[Gd]is False
def test_weak_readonly_success():
 D3();ha=Dt()
 assert ha.startswith(f'pid:{os.getpid()}:')
 k=El();td=k-EE(45);t6=k-EE(30);t8=k-EE(15);f=k-EE(5);R=td.strftime(B5);J=t6.strftime(B5);Q=t8.strftime(B5);Cg=f.strftime(B5);Ci=BO('99');i=FW(_A,C,F,ha);ws=AE(D(GP(Ci,'agent-weak-succ',{G5:False,Eh:F1})))
 assert ws is not None
 rw,_=A0([(ws,{A5:BZ,IO:C,EJ:EH})],i,True)
 assert rw is None
 rs=AE(D({G:True,K:Ci,B:'c-k',_h:True}))
 assert rs is not None
 r3,_=A0([(rs,{A5:BZ,IO:C,EJ:EH})],i,True)
 assert r3 is None
 x=AE(D(Z()))
 assert x is not None
 A,_=A0([(x,{A5:BZ})],i,True)
 assert A is None
 rr,_=A0([(x,{A5:BZ})],{**i,HI:KL},True)
 assert rr is None
 I=_z;bo,a=_D(I);H(a,'pp',A4(2,O('bg_on_ok'),'kaZ'),_P(3,f'{BN}{R}{Gr}{I}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status=Ez),Dv(4,'waiting for task-76'));n=[];v=De(I,bo)
 assert A6(v,I,n)==_L
 DO();H(a,5,'pl',A4(6,O('secret_bg_off'),'kao'),_P(7,f'{BN}{J}{Gr}{I}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status=Ez),Dv(8,'waiting for task-77'))
 assert A6(v,I,n)==EF
 G8();N(a,{Ba:9,_Z:Fu,Ag:f'{Kh}{JS}{Q} sender={I}/task-76{JO}{I}/task-76{H9}Duration: 2s\n{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{Ba:10,_Z:Fu,Ag:f'{Kh}{JS}{Cg} sender={I}/task-77{JO}{I}/task-77{H9}Duration: 2s\n{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},Dv(11,'both done'))
 assert A6(v,I,n)==AA
 Aw(n,'bg_on_ok');h=Cq();e=Cr(Cp);X(e,h,'ub',Y('kI','ub','zS',h,J),Al('m'*4096));Aa(to,GA,1024);Aa(to,IZ,512);im,r=As(e,h,512)
 assert im==[]
 assert r[Gd]is True
 assert len(r['cold_test_spans'])==1
 Hk();y,s5=Ct(str(e),h,r,True,_TMP,512);BQ(y,'zS')
 assert s5[Gd]is False
 b=A2;ah,a1=_G(b);H(a1,'go',*_E(2,'zy','keJ',J),{Ba:4,_Z:DR,Ex:'x'*3000});ih,_=Aj(ah,b,None,1024);BQ(ih,'zy');M=AN;U,a3=_G(M);H(a3,'go',*_E(2,'zas','keK',R),*_X(4,P(),'kdv',Z(Ci,'c-D')),{Ba:6,_Z:DR,Ex:'p'*2048},*_E(7,'zaC','keL',Q));io,so=Aj(U,M,None,1024);g,ab=Aj(U,M,None,8192)
 assert H2(io)==H2(g)==F5('zas')
 assert so[AC]is True
 assert ab[AC]is True
 p=B3;Cj,c=_G(p);H(c,'t1');op=c.stat().st_size;H(c,2,'t2',*_E(3,'zaD','keM',R),*D1(5,_I(),'kdw',f'{BN}{J}{DL}{J}\n'+D(AJ(C,F))),{Ba:7,_Z:DR,Ex:'q'*2048},*_E(8,'zcZ','keN',Q));oi={BY:G2,Fe:c.stat().st_ino,Fd:c.stat().st_dev,BU:op};l,_=Aj(Cj,p,oi,1024,identity_changed=True);j,_=Aj(Cj,p,oi,8192,identity_changed=True)
 assert H2(l)==H2(j)==F5('zcZ')
 for rc in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest=tests/test_helper.py; pytest -q >$dest','pytest -q >tests/test_*.py'):
  aa=_y(rc,S,slot='sy')
  assert aa[_l]==_f
 o=AT(D({G:True,K:C,B:F,Ax:True,HF:IY}))
 assert o is not None
 c0,m,sr,c1=Dw(o,BZ)
 assert c0 is True
 assert m is False
 assert c1 is True
 assert sr==f'{C}:{to._csid_sha(F)}'
 cr,tr,_,q=Dw(o,BZ,f'{Ci}:agent-b',C,F,True)
 assert cr is False
 assert tr is True
 assert q is False
 d=Dq;mt=Cr(ED);tm=int(td.timestamp()*1000);u=int(f.timestamp()*1000);X(mt,d,'uP',BG({_Z:I1,FJ:d,Db:'uP','started_at_ms':tm,HD:{'id':Lx,_Z:FE,FX:O('zbf')}}),BG({_Z:FZ,FJ:d,Db:'uP',Hy:u,HD:{'id':Lx,_Z:FE,FX:O('zbf'),_U:E0,FL:0,Gb:DE}}));i2,_=As(mt,d,bind_ts=t6.timestamp())
 assert i2==[]
def test_forged_workspace_trans():
 D3();ha=Dt();p=El();q=A3(p,40);A=A3(p,25);e=A3(p,10);r=BO('aa')
 assert AE(D({G:True,Eu:{K:r},B:'cb',Ax:True}))is None
 m=AE(D(Z(r,'cb')))
 assert m is not None
 m[Jf]=False
 assert A0([(m,{A5:BZ})],{})[0]is None
 M=AG(_TMP/'agent_ws');Q=M/'forged_transcript.jsonl';N(Q,BA(1,'hi'),*_X(2,P(),'keO',Z(r,'c-o')))
 assert Fj({Et:MA,Gf:str(Q)},workspace=M,slot=MA)is False
 for J in(123,True,{'abc':True},['csid']):
  assert AE(D({G:True,K:C,B:J,Cl:DI}))is None
  assert AT(D({G:True,K:C,B:J,Cl:DI}),Co,1)is None
 b=_z;g=_Q(b,Cp);X(g,b,'uq',Y('kap','uq','zaw',b,q),BG({_Z:I1,FJ:b,Db:'uq',HD:{'id':MC,_Z:FE,FX:O('zaZ')}}),Al('d'*2048));_,a=As(g,b,512,skip_watermark_only=True,deadline=0.0)
 assert a[GC]==g.stat().st_size
 Cj=Y('kb','uq','zV',b,e);N(g,_e('uE'),BG(Hg(b,'uq',{'id':MC,_Z:FE,FX:O('zaZ'),_U:E0,FL:0,Gb:DE})),Cj,Y('kJ','uE','zcY',b,e));ia,_=Ct(str(g),b,a,True,_TMP,512,skip_watermark_only=False);BQ(ia,'zcY');n=FW(_A,C,F,ha,A);f=Fy({_U:EM,Gc:q,Ag:D(AJ())},fallback_csid=F)
 assert f is not None
 f[Jf]=True;f[LR]=True
 assert A0([(f,{A5:D6})],n,True)[0]is None
 pe={**f,FH:e};Ch={k:v for k,v in n.items()if k!=Ik}
 assert A0([(pe,{A5:D6})],Ch,True)[0]is None
 h=Cq();U,et=_G(h);H(et,'go',*D1(2,_I(),'b1',AJ(),e),*AU(4,{},'s1',_n(),e));AD(h,'s1');o=B8(_J(h,U))
 assert len(o.candidates)==1
 assert o.candidates[0][0].get(JX)is True
 assert A0(o.candidates,{**n,Cm:h},True,h)[0]is None
 j=A2;R,l=_G(j);H(l,'p4',*_E(2,'zX','c-old',q),{Ba:4,_Z:DR,Ex:'h'*1200},DJ(5,'pR'),*_E(6,'zaM','k10',A),{Ba:8,_Z:DR,Ex:'z'*3000});u=DB(j,R);Aa(to,GA,900);Aa(to,IZ,450);c={};d=[]
 for _ in range(10):
  i4,c=Bc(u,j,c,True,512);d.extend((x[FX][AZ]for x in i4))
  if not c.get(Lr):break
 assert d==F5('zaM')
 H(l,9,'pA',*_E(10,'zU','kfX',e),{Ba:12,_Z:DR,Ex:'w'*3000});I=[]
 for _ in range(10):
  ii,c=Bc(u,j,c,True,512);I.extend((x[FX][AZ]for x in ii))
  if c[BU]==l.stat().st_size:break
 Hk()
 assert I==F5('zU')
 i=EN('pytest -n4 tests/test_a.py',cwd=S)[Fv];sp=EN('pytest --numprocesses=4 tests/test_a.py',cwd=S)[Fv];Ci=EN('pytest --dist=each -n 4 tests/test_a.py',cwd=S)[Fv];y=EN(LS,cwd=S)[Fv]
 assert i
 assert i==sp
 assert i!=y
 assert Ci!=i
 assert Ci!=y
 for up in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q','HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q','VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
  vp=_y(up,S,slot='ss')
  assert vp[_l]==_f
 vc=_y('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other',slot='sc');Dn(vc,_j);vu=_y('cd /workspace\npytest tests/test_a.py -q\n','/other',slot='se');Dn(vu,_f)
def test_agy_unbounded_eviction():
 EA();nd,A,m=_i(30,10);h=BO('bb');c=_z;ub,p=_G(c);f=_J(c,ub);Cj={**f,Ae:_B(AM,P(),'m-a')}
 assert _T(Cj)==BV
 H(p,Gk,*_X(2,P(),'m-a',Z(),A),*AU(4,{},'s-a',_n(),A));AD(c,'s-a');y=B8(f)
 assert A0(y.candidates,{},False,c)[0]is None
 a={**f,Ae:_B(AM,P(),'m-b')}
 assert _T(a)==BV
 N(p,*_X(6,P(),'m-b',Z(h,Ma),m));U=B8(f);o,_=A0(U.candidates,{},False,c)
 assert o is not None
 assert o[L]==h
 assert o[B]==Ma
 n=Cq();r,rt=_D(n);H(rt,'pq',Cu(2,_B(EG,{Ak:'peer-agent'},'kfY'),_B(An,{E3:'ok'},'kea')));ri=B8(_J(n,r),require_slot_bound=True)
 assert ri.corrupt_or_gapped is False
 rs=Fs(n,r,{E3:'ok'});v=_T(rs)
 assert v[EC]==EK
 assert v[Bd][B]==F
 i=_TMP/'umask_0664_stop.jsonl';N(i,BA(1,'hi'),Dv(2,LH));i.chmod(436);R=LZ({Et:'conv-umask',Gf:str(i)},host=B6)
 assert R.response_text==LH
 l=AE(D(Z()))
 assert l is not None
 l[FH]='not-a-valid-timestamp';q,_=A0([(l,{A5:BZ})],{})
 assert q is not None
 assert FA not in q
 j=A2;Q,Ce=_G(j);d=[DJ(1,'go'),BS(2,AM,P(),'f-m'),_P(3,Z(h,'c-A'))];e=4
 for Cc in range(140):d.append(A4(e,f'pytest tests/test_ov_{Cc}.py -q',f'c-{Cc}'));d.append(Cv(e+1,m));e+=2
 d.append({Ba:e,_Z:DR,Ex:'z'*2048});N(Ce,*d);Aa(to,GA,16384);CZ=DB(j,Q);g={};I=[]
 for _ in range(20):
  CW,g=Bc(CZ,j,g,True,512);I.extend(CW)
  if not g.get(Lr):break
 Hk()
 assert I==[]
 assert g[AC]is True
 k=AN;J=Cr(Cp);X(J,k,'uan',A1('p-1',O('zcQ'),k,m),Al('p'*4096));Aa(to,IZ,512);pt=iter([10.0,49.99,999.0]);Aa(iF,HQ,lambda:next(pt,999.0));M,b=As(J,k,512,deadline=50.0);_MP.undo();GU();Eo(_ST)
 assert b[BU]>0
 for Cf in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py','env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
  va=_y(Cf,S,L2,'2','sl')
  assert va[_l]==_f
 x=[LS,'python3.12 -m pytest tests/test_a.py','python3.13 -m pytest tests/test_a.py','python3.13 -O -m pytest tests/test_a.py','./scripts/dev/test-cache.sh tests/test_a.py','./.venv/bin/pytest tests/test_a.py'];u=[tuple(EN(rf,cwd=S)[Fv])for rf in x]
 assert all((len(sk)==1 for sk in u))
 assert len(set(u))==len(x)
def test_delayed_background_com():
 EA();v,f,i=_i(30,10);n=BO('cc');b=_z;c=Cr(Cp);X(c,b,Kq,H5(b,Kq,_I(),D(AJ(C,F)),f));_,g=As(c,b,skip_watermark_only=True)
 assert Kq in g[Jk]
 assert Kq not in g[MB]
 N(c,_e('uf'),Y('k1',Kq,'zax',b,i));u,_=Ct(str(c),b,g,True,_TMP,skip_watermark_only=False)
 assert u==[]
 assert AE(D({HL:True,K:C,B:F}))is None
 assert AT(D({HL:True,K:C,B:F}),Co,1)is None
 h=Cq();p,r=_G(h);H(r,'go',*_X(2,P(),'m1',Z(),f),*AU(4,_I('c-c'),'kba',_n(),f),*AU(6,{},'kaB',{FO:LK,Go:'lookup_unavailable'},i));e=B8(_J(h,p))
 assert len(e.candidates)==1
 assert not e.candidates[0][0].get(JX)
 k,_=A0(e.candidates,{},False,h)
 assert k is not None
 assert k[L]==C
 a=AG(_TMP/'uri_workspace');j=a/'forged_uri_tx.jsonl';N(j,BA(1,'hi'),*_X(2,P(),'u1',Z(n,'c-l')));q=B8({Et:'conv-uri-ws',Gf:str(j),Jp:[f'file://{a}']})
 assert q.candidates==[]
 l=A2;d,o=_G(l);H(o,'pB',Cu(2,_B(Ad,Du(O('zan')),'keP'),_B(EG,{Ak:'peer-agent'},'kcc')),Cv(3,i),_P(4,'',None,Ez));x,m=Aj(d,l);BQ(x,'zan')
 assert m[AC]is False
def test_subsecond_timestamp_ti():
 D3();ha=Dt();i=El();j=A3(i,30);tm=(i-EE(15)).replace(microsecond=789123).isoformat();n=A3(i,15);ts=(i-EE(15)).replace(microsecond=100000).isoformat();e=A3(i,5);c=BO('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({DH,'unitares_governance'})
 for J in('governance',KI,'plugin_unitares-governance_unitares-governance'):
  assert G4(BZ,P(),J)is None
  assert G4(f'mcp__{J}__start_session',P())is None
 m=FW(_A,C,F,ha,tm)
 for Ce,k in((Z(C,'c-s'),{A5:BZ}),(Z(c,'c-x'),{A5:BZ}),(Z(c,'c-B'),{A5:BZ,IO:C,EJ:EH}),({G:True,K:c,B:'c-M',Cl:DI},{A5:Co})):
  g=AE(D(Ce))
  assert g is not None
  g[FH]=j
  assert A0([(g,k)],m,True)[0]is None
  M={**g,FH:ts}
  assert A0([(M,k)],m,True)[0]is None
  R={**g,FH:n}
  assert A0([(R,k)],m,True)[0]is None
  Q={**g,FH:e};u,_=A0([(Q,k)],m,True)
  assert u is not None
  assert u[AB]is False
 r=_z;n5,f=_G(r);H(f,'go',*_X(2,P(),'m1',Z(),j),Cu(4,_B(EG,{K:c,Dl:True},'kdx'),_B(B7,At(Co,{K:c,Dl:True}),'kdy')),_P(5,_n(),n),_P(6,_n(),n));p=B8(_J(r,n5))
 assert len(p.candidates)==1
 assert not p.candidates[0][0].get(JX)
 a,_=A0(p.candidates,{},False,r)
 assert a is not None
 assert a[B]==F
 l=Cq();lw=AG(_TMP/'lc_ws');lb,I=_D(l);H(I,Kv,*AU(2,{E3:'ping'},'kaJ',_n(),j));h=_J(l,lb);AD(l,'kaJ');d,es=EQ(h)
 assert d=={}
 assert es==_f
 Cf={**h,Ae:_B(DG,{})}
 assert _T(Cf)==BV
 ma={**h,Ae:_B(AM,P(),'kcW')}
 assert _T(ma)==BV
 N(I,*_X(4,P(),'kcW',Z(c,'agent-lc-b'),e));A,U=EQ(h)
 assert U==M2
 assert A[L]==c
 assert A[B]=='agent-lc-b'
 Am(h,lw,l,FR);q=A2;nb,n8=_G(q);n7=_J(q,nb);E={**n7,Ae:_B(AM,P())}
 assert _T(E)==BV
 H(n8,Gk,*_X(2,P(),None,Z(),j),*AU(4,{},None,_n(),n));AD(q,'',last_step=3)
 assert _T(E)==BV
 E7(E);b=AN;x=_Q(b,Cp);X(x,b,'uh',Y('kaq','uh','zC',b,j));v=_m(b,x);o=[];Dj(KG,HZ)
 assert _S(v,b,o)==EF
 assert Ai(b,V).is_file()
 Dj(KG,'on')
 assert _S(v,b,o)==_L
 assert o==[]
 y=Cr(ED);N(y,DK(b,S));_,sn=As(y,b)
 assert 'disabled_turn_ids'in sn
 ve=_y('pytest tests/test_a.py -k nonexistent',S,'captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','sv');Dn(ve,_f,'no_run','pytest_no_tests_collected')
def test_stale_binding_recovery():
 D3();ha=Dt();r=El();k=A3(r,40);g=A3(r,25);m=A3(r,10);E=BO('ee');uc=BO('ff');c=_z;A=AG(_TMP/'sb_ws');s3,Ce=_D(c);h=_J(c,s3);H(Ce,Gp,*AU(2,{},'kf9',_n(),k),*_X(4,P(),'m-b',Z(E,Io),g));AD(c,'kf9');Am(h,A,c,FR);cc={**h,Ae:_B(DG,{})};M=_T(cc)
 assert M[EC]==EK
 assert M[Bd][B]==Io
 AD(c,'kf9');Am(h,A,c,FR);eb,e0=EQ(h)
 assert e0=='live'
 assert eb[B]==Io
 N(Ce,*AU(6,{},'kP',_n(),m));AD(c,'kP',DD,Io)
 assert EQ(h)==({},_f)
 i=Cq();p=_Q(i,Cp);u=Cr(ED);x=[*FU(i,'uaK'),Y('kj','uaK','za2',i,k)];N(p,*x);N(u,*x)
 assert p.stat().st_ino!=u.stat().st_ino
 o=[];DO()
 assert Ap(p,i,posts=o)==EF
 G8()
 assert Ap(u,i,posts=o)==_L
 assert o==[]
 for J in(True,False):
  e=f"{_A}-r28-sw-ev-{('exp' if J else 'inj')}";s4,q=_D(e);ss=_I(K0)if J else{};H(q,'pak',*_X(2,Dm(),'kfo',Z(E,K0),k),*AU(4,ss,'kfZ',_n(),g))
  if not J:AD(e,'kfZ',DD,K0)
  l=_J(e,s4);a=B8(l);f,_=A0(a.candidates,{L:C,B:F,AB:False,BY:2,Cm:e},False,e,a.refusal_steps)
  assert f is not None
  assert f[AB]is True
  assert f[L]==E
  assert f[HJ]==f'{E}:agent-sw-b'
  assert EQ(l)==({},_f)
 sr=AT(D({G:True,K:C,B:'c-e',_h:True,Hu:Ib}));fr=AT(D(Z(uc,'c-6')));uo=AT(D(AJ()),D6,1);e2=AT(D(AJ()),fallback_csid=F,allow_empty_csid=True,tool_hint=D6);_,v,s7,cs=Dw(sr,Co)
 assert v is True
 assert cs is False
 _,Cb,s8,Cj=Dw(fr,BZ,s7,C,F,v)
 assert Cb is True
 assert Cj is False
 _,y,s9,Ch=Dw(uo,D6,s8,C,F,Cb)
 assert y is True
 assert Ch is False
 _,R,Q,U=Dw(e2,D6,s9,C,F,y)
 assert R is False
 assert U is True
 assert Q==f'{C}:{to._csid_sha(F)}'
 d=A2;tw=AG(_TMP/'tr_ws');tb,tt=_D(d);EV(2048);H(tt,Gk,{Ba:2,_Z:DR,Ex:'x'*4096},*AU(3,{},'kfw',_n(),k),*_X(5,P(),'kcd',Z(E,'c-P'),g));j=_J(d,tb);AD(d,'kfw')
 assert EQ(j)==({},'truncated')
 Am(j,tw,d,Df);b=_M(d)
 assert b[AB]is True
 assert b[Dz]==Ea
 EV();lr=FW(_A,C,F,ha);I=AE(D(Z(E,'c-n')))
 assert I is not None
 I[FH]=m;n,_=A0([(I,{A5:BZ})],lr,True)
 assert n is not None
 assert n[L]==E
 assert n[AB]is False
def test_host_process_anchor():
 from contextlib import contextmanager as E;D3();nd,m,f,h=_i(40,20,5);k=BO('12')
 for M in('pid:999999:restarted',''):
  c=f"{_A}-r29-rej-{('empty' if not M else 'mismatch')}";F4(_TMP,c,extra={AB:True,Dz:Ea,HJ:f'{C}:{F}',HI:M});J,_=_G(c);uc=E9(c,J,P());u=_T(uc)
  assert u[EC]==_v
  assert f'parent_agent_id="{C}"' in u[Go]
  wp=E9(c,J,P(k,EH))
  assert _T(wp)[EC]==_v
  ol=E9(c,J,Dm())
  assert _T(ol)==BV
 x=_z;b1,bt=_D(x);H(bt,'pr',Cu(2,_B(AM,Dm(),'keQ'),_B(An,{},'keR')),_P(3,Z(k,'agent-batch-b'),m),_P(4,_n(),m));bb=_J(x,b1);v,b2=EQ(bb)
 assert b2==M2
 assert v[L]==k
 assert v[B]=='agent-batch-b'
 l=Cq();ob,ot=_D(l);H(ot,'go',{Ba:2,_Z:DR,Ex:'r'*(1048576+32),HN:[_B(AM,P(),'kd4')]},_P(3,Z(k,'c-N')),*_E(4,'zbz','kce',f),{Ba:6,_Z:DR,Ex:'z'*4096});y=DB(l,ob);Aa(to,GA,1048576+2048);io,g=Bc(y,l,None,True,2048)
 assert io==[]
 assert g[AC]is True
 Hk();i7,r=Bc(y,l,g,True,2048)
 assert i7==[]
 assert r[AC]is True
 i=A2;Cf=_Q(i,Cp);A=Cr(ED);a=[*FU(i,'ui'),Y('k2','ui','zbp',i,m),Al('pad'*1024)];N(Cf,*a);N(A,*a);DO()
 assert Ap(Cf,i,deadline=0.0)==EF
 G8();GR(A,i);d=AN;q=_Q(d,G6);X(q,d,'uu');n=_m(d,q)
 assert _S(n,d)==_L
 N(q,Y('kar','uu','zi',d,f));rs=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention')
  yield
 DO();F8(_failing_lock)
 assert _S(n,d)==EF
 assert GK(Ai(d,V)).is_file()
 F8(rs);G8();l8=_g(n,d,V,_L)
 assert l8==[]
 oe=[{'turn_seq':1,'batch_id':1,'objs':[_n()],Jj:F,Lq:True,'step_at':m}];ro,_=A0([],{L:C,B:F,FA:h,AB:False,BY:2,Cm:_A},False,_A,oe)
 assert ro is None
 I=D(AJ(C,F));Q=D({G:False,Cy:False,GD:True,K:C})
 for b in(f'{I}\n{Q}',f'{Q}\n{I}'):
  assert AE(b)is None
  assert AT(b,D6,1)is None
 j=B3;e=Cr(Ku);X(e,j,'uv');pl=e.stat().st_size;pp='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8388608+512)
 with e.open('ab')as o:o.write(pp.encode(FG))
 ip,p=As(e,j,4096)
 assert ip==[]
 assert p[FF]is False
 assert p[BU]==pl
 with e.open('ab')as o:o.write(b'"}}\n')
 N(e,Y('kcX','uv','zz',j,h));i6,U=Ct(str(e),j,p,True,_TMP,4096)
 assert U[FF]is False
 BQ(i6,'zz')
 for vf in('flag=--collect-only; pytest "$flag" tests/test_a.py','pytest $EXTRA_FLAGS tests/test_a.py','pytest --junitxml="$OUT" tests/test_a.py'):
  R=_y(vf,S,L2,'2','sn')
  assert R[_l]==_f
def test_cursor_lock_contention():
 from contextlib import contextmanager as E;D3();nd,g,h,A=_i(35,20,5);f=BO('34');rs=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention')
  yield
 d=_z;I=_Q(d,Cp);X(I,d,'uw',Y('kas','uw','zv',d,g));r=_m(d,I)
 assert not Ai(d,V).exists()
 DO();F8(_failing_lock)
 assert _S(r,d)==EF
 assert not Ai(d,V).exists()
 assert GK(Ai(d,V)).is_file()
 F8(rs);G8();Ce=_g(r,d,V,_L)
 assert Ce==[]
 a=Cq();c=_Q(a,ED);X(c,a,'ux');q=_m(a,c)
 assert _S(q,a)==_L
 N(c,Y('kat','ux','zM',a,h));CU=_m(a,str(c)+'.missing');DO()
 assert _S(CU,a)==EF
 N(c,_e('uF'));G8();u9=_g(q,a,V,_L)
 assert u9==[]
 l=A2;u8,v=_D(l);H(v,'check',*AU(2,{},'kfF',_n(),g),*BR(4,_I(),'kcf',{G:True,K:C,B:F,_h:True},h));y=_J(l,u8);AD(l,'kfF');uc={**y,Ae:_B(DG,{})}
 assert _T(uc)==BV
 e=AN;J=_Q(e,G6);X(J,e,'uQ',Eq(e,'uQ',P(),D(Z(f,'c-v'),indent=2),g),Y('kcY','uQ','zr',e,h));H4(J,e)
 assert G4(Cx,_I(),'foreign-mock-server')is None
 n=B3;R,U=_D(n);H(U,Gp,*AU(2,{},'kcB',_n(),g));k=_J(n,R);AD(n,'kcB');x={**k,Ae:_B(AM,P(f,EH))};E7(x);b={**k,Ae:_B(AM,P(None,EH))};E7(b);Q={**k,Ae:_B(AM,P())}
 assert _T(Q)==BV
 o=Dq;pb,pt=_G(o);m=[DJ(1,'p7'),*_X(2,P(),'m0',Z(),g)];j=4
 for i in range(1000):m.append(BS(j,An,{},f's-{i}'));m.append(_P(j+1,{G:True,Ef:Eg},A));j+=2
 N(pt,*m);u=FC.monotonic();p=B8(_J(o,pb),require_slot_bound=True);M=FC.monotonic()-u
 assert len(p.candidates)==1
 assert p.refusal_steps==()
 assert M<0.8
def test_activity_observer_orig():
 D3();ha=Dt();CZ,ti,b,J=_i(60,45,30);c=A3(CZ,15);l=A3(CZ,5);p=BO('45')
 for M in(D8,Hv):
  f=f'{_A}-r31-ao-{M}';F4(_TMP,f,uuid=p,csid=f'agent-ao-{M}',extra={BM:f,B4:M,Do:c});a1,at=_G(f);H(at,Gp,*AU(2,{},'kfv',_n(),b));AD(f,'kfv',csid=f'agent-ao-{M}');ab=_J(f,a1);e,a3=EQ(ab)
  assert a3=='live'
  assert e[L]==p
 a=_z;sw=AG(_TMP/'ss_ws');s9,g=_D(a,ti);H(g,IQ);n=DB(a,s9)
 assert A6(n,a)==_L
 H(g,2,Kv,*AU(3,{},'kbr',_n(),b),*_E(5,'zc','kfB',J),*D1(7,_I(),'kdz',AJ(),c),*_E(9,'zT','kbP',l));AD(a,'kbr');Am(n,sw,a,FR);m=_M(a)
 assert m[FA]==c
 q=_g(n,a,B6);Aw(q,'zT');I=Cq();Ca=_Q(I,Cp);X(Ca,I,'uy',Y('kfM','uy','zaP',I,b));R=Ai(I,V);Q=_m(I,Ca);aa=[]
 def _racing_sender(a,b,c):d=Kb('rc-dis',O('zaE'),'t-rc-2',E0,0,DE,I,J);N(Ca,_e('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(EX(Q),slot=I,host=V,home=_TMP);aa.append(to._write_disabled_sidecar(R,e));return'ok'
 assert _S(Q,I,None,_racing_sender)==AA
 assert GK(R).is_file()
 x=_g(Q,I,V,_L)
 assert x==[]
 j=A2;U=_Q(j,ED);s8=D([BJ(Z(p,'c-I'))]);X(U,j,'uk',B2('kau',A7,P()),B1('kau',s8,b),Y('kbM','uk','ze',j,J));H4(U,j);d=AN;h=_Q(d,G6);X(h,d,'t-open-1');o=_m(d,h)
 assert _S(o,d)==_L
 DO();N(h,Al('still in t-open-1'))
 assert _S(o,d)==EF
 G8();N(h,Y('k3','t-open-1','za',d,c));o6=_g(o,d,V,_L)
 assert o6==[]
 v=B3;l5,_=_D(v,None,Hh(C,F,ha,b));y=_J(v,l5)
 for bm in(P(C),P(C,'new_session'),P(None,IF),P(None,Lm)):
  bc={**y,Ae:_B(AM,bm)}
  assert _T(bc)[EC]==_v
 A=Dq;fb,ft=_G(A);k=[DJ(1,'go'),*_X(2,P(),'m0',Z(),b)];r=4
 for i in range(1800):k.append(BS(r,An,{},f'f-{i}'));k.append(_P(r+1,{G:False,FO:'invalid argument'},J));r+=2
 N(ft,*k);ag=FC.monotonic();u=B8(_J(A,fb),require_slot_bound=True);ef=FC.monotonic()-ag
 assert len(u.candidates)==1
 assert u.refusal_steps==()
 assert ef<0.8
def test_nested_identity_unwrap():
 from contextlib import contextmanager as E;D3();nd,Q,c,a,p=_i(60,45,30,15);e=BO('56');uu=BO('78');j='agent-r32-b';k={K:e,B:j,Ax:True}
 for M in({Fx:True,Ag:[BJ(k)]},{'is_error':True,F9:k},{G:False,BL:k},{'Err':AI(k)}):
  r=D(M)
  assert AE(r)is None
  assert AT(r)is None
  assert Gl(M)==''
  assert Gl(r)==''
 q=_z;fw=AG(_TMP/'fe_ws');f2,ft=_G(q);H(ft,Gk,*_X(2,P(),'kdA',{Fx:True,Ag:[BJ(k)]},c));v=_J(q,f2)
 assert EQ(v)==({},_f)
 Am(v,fw,q,E6);A=Cq();ie,i5=_D(A,Q);H(i5,'turn',*BR(2,_I(),'kfu',_n(),a),*_E(4,'zY','keS',a),*D1(6,_I(),'kv',AJ(),a),*_E(8,'zp','kbb',a));i3=Fq(ie,A,'zp');i=A2;d=_Q(i,Cp,Q);U=Y('kfG','uR','zu',i,a);X(d,i,'uR',B2('k4',BW,_I()),B1('k4',_n(),a),U,B2('kav',Cx,_I()),B1('kav',AJ(),a),Y('ken','uR','zH',i,a));ce=ET(d,i,'zH');J=AN;t9,tt=_G(J);H(tt,IQ,*_X(2,P(),'keT',Z(),c),*AU(4,{},'kaC',_n(),a));b=_J(J,t9);tu={**b,Ae:_B(AM,P(uu,EH))};E7(tu);tv={**b,Ae:_B(AM,Dm())}
 assert _T(tv)==BV
 f=B3;l=_Q(f,ED);X(l,f,'uaI',Y('k10','uaI','zc1',f,c));g=_m(f,l);x=to._state_lock
 @E
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert _S(g,f)==EF
 F8(x);G8();N(l,_e('um'),Y('kfz','um','zf',f,a))
 assert _S(g,f,None,lambda _u,_t,_b:GW)==BT
 r6=_g(g,f,V);Aw(r6,'zf');N(l,_e('ud'),Y('kfr','ud','zay',f,p));DO();F8(_failing_lock)
 assert _S(g,f)==EF
 F8(x);G8();r7=_g(g,f,V,_L)
 assert r7==[]
 u=Dq;pb,pt=_D(u,c,None,e,j);H(pt,'pJ',Cu(2,_B(AM,Dm(),'sw-b'),_B(An,{},'kf9')),_P(3,Z(e,j),c),_P(4,_n(),c),*_E(5,'zg','keU',a));pp=Fq(pb,u,'zg',agent_uuid=e,client_session_id=j);m=IB('uv run --group db --group test pytest tests/test_pkg_groups.py');n=IB('uv run --group web --group test pytest tests/test_pkg_groups.py')
 assert m[Fv]
 assert n[Fv]
 assert set(m[Fv]).isdisjoint(set(n[Fv]))
 vf=_y(m,None,'FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n','1','sf',1000.0);Dn(vf,BD);h=_y(n,None,Ll,'0','sf',1015.0);Dn(h,_j)
 assert h[AW]is None
 R=_y(m,None,Ll,'0','sf',1025.0);Dn(R,_j)
 assert R[AW]==25.0
 I=W('a6');uw=AG(_TMP/'um_ws');ub,o=_G(I);H(o,'hi',*_X(2,P(),'keV',Z(e,j),c));o.chmod(438)
 try:
  y=_J(I,ub)
  assert EQ(y)==({},'truncated')
  assert FB(y,uw,I)==Df
 finally:o.chmod(384)
def test_codex_rejected_rebind():
 D3();nd,k,i,d,h,r=_i(60,45,30,15,5);e=BO('67');m='agent-r33-b';b=_z;Ca=_Q(b,Cp,k);J=Y('kaK','uS','zd',b,d);X(Ca,b,'uS',B2('k5',AL,'{}'),B1('k5',_n(),i),J,Al('x'*16384),B2('k6',Cx,_I()),B1('k6',AJ(),h),Y('ka0','uS','zj',b,r));A,_=As(Ca,b,4096);BQ(A,'zj');n=Cq();I,y=_D(n,k);H(y,'p5',*AU(2,{},'k7',_n(),i),*_E(4,'zl','kbc',d),Dv(6,'y'*16384),*D1(7,_I(),'k8',AJ(),h),*_E(9,'zs','kbd',r));R,_=Aj(I,n,None,4096);BQ(R,'zs');g=A2;q=_Q(g,ED);v=Y('kfH','uz','zB',g,h);a={Ag:[{_Z:AV,AV:D(AJ())},{_Z:AV,AV:D({G:False,Cy:False,GD:True,K:C})}]};X(q,g,'uz',B2('kbN',A7,P()),B1('kbN',Z(e,m),i),B2('kaw',Cx,_I()),B1('kaw',a,d),v);H4(q,g);f=AN;M,o=_D(f,k);H(o,'turn',BS(2,An,{},'kaL'));E=DB(f,M);U,sg=Bc(E,f,None,True)
 assert U==[]
 N(o,_P(3,_n(),i),*_E(4,'zm','kp',d));AD(f,'kaL');Q,s1=Bc(E,f,sg,True)
 assert Q==[]
 assert s1[AC]is True
 l=B3;t1,t3=_D(l,k);EV(4096);H(t3,'pai',Dv(2,'z'*8192),*AU(3,{},'kad',_n(),d));te=_J(l,t1);AD(l,'kad')
 for tm in(Dm(),P()):
  t8={**te,Ae:_B(AM,tm)}
  assert _T(t8)[EC]==_v
 EV();j=Dq;ub,u=_D(j,None,{B4:D8,Do:h},e,m);H(u,Gp,*AU(2,{},'ky',_n()));u9=_J(j,ub);AD(j,'ky',DD,m)
 assert EQ(u9)==(_M(j),'live')
 x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert AQ._is_group_writable_to_others(x)is True
 assert GO(Cs,{})==(True,'',False)
 assert GO(DZ,At(DD))==(True,'',False)
 assert GO(AL,{})==(True,'',True)
 c=W('a6');p=_Q(c,G6);X(p,c,'uA');tp=_m(c,p);tc=Ai(c,V);DO()
 for _ in range(5):
  assert _S(tp,c)==EF
 assert not GK(tc).exists()
def test_concurrent_stop_lock():
 import shutil;from contextlib import contextmanager as CY;D3();v=Dt();x,p,o,U=_i(60,45,30);aa=A3(x,15);E=BO('89');Ca='agent-r34-b';c=_z;r=_Q(c,Cp);X(r,c,'uB',Y('kax','uB','zb',c,o));l=_m(c,r);R=to._state_lock;Ch=to._disabled_sidecar_lock
 @CY
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert _S(l,c)==EF
 F8(R);G8();Aa(to,LT,_failing_lock);i=_g(l,c,V,'ledger_error')
 assert i==[]
 Aa(to,LT,Ch)
 assert _S(l,c,i)==_L
 assert i==[]
 d=A2;q,g=_D(d,p);H(g,'pah',*_E(2,'zZ','kdB',o));DO()
 assert A6(Aq(d,q,'/workspace-old'),d)==EF
 u=g.parent/Le;shutil.copyfile(g,u);FQ(u,g);G8();M=_g(Aq(d,q,'/workspace-new'),d,B6,_L)
 assert M==[]
 f=AN;y=AG(_TMP/'ab_ws');a,Cf=_D(f,None,Hh(C,F,v,p));H(Cf,'pC',*_X(2,Dm(),'kaD',Z(E,Ca),o),*AU(4,{},'kaM',_n(),U));b=_J(f,a);AD(f,'kaM',DD,Ca);Am(b,y,f,FR);h=_M(f)
 assert h[L]==E
 assert h[AB]is True
 assert h[Dz]==Ea
 assert h[HJ]==f'{E}:{Ca}'
 e=B3;m,j=_D(e,None,Hh(C,F,v,p));EV(4096);H(j,'pe',Dv(2,'q'*8192));n=_J(e,m)
 for tr in(Dm(),P()):
  k={**n,Ae:_B(AM,tr)}
  assert _T(k)[EC]==_v
 EV()
 for J in({F9:Z(E,Ca),Ag:[{_Z:AV,AV:D({G:False,HP:True,K:E})}]},Ep({G:False,HP:True,K:E},Z(E,Ca))):
  I=D(J)
  assert AE(I)is None
  assert AT(I)is None
  assert Gl(J)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
 assert GO(DF+'record_result',{})==(True,'',False)
 assert GO(DF+'list_tools',{})==(True,'',True)
 assert GO(AL,{E1:'a1'})==(True,'',False)
 for Q in('pytest tests/test_demo.py -q # expected failure','pytest tests/test_demo.py -q # expecting failure'):
  A=_y(Q,S,'FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n','1','so')
  assert A[_l]==_f
  assert A[Dc]=='induced'
def test_aba_rebind_cycle():
 D3();nd,d,c,u,Cb=_i(60,45,30,15);I='agent-r35-b';k=_z;A,q=_D(k,c);H(q,'pal',*BR(2,{Dl:True},'kf0',{G:True,_h:True,K:C,B:I},c),*_E(4,'zc5','c-b',c),*BR(6,{Dl:True},'kf1',{G:True,_h:True,K:C,B:F},c),*_E(8,'zbF','c-a',c));ap=Fq(A,k,'zbF');e=Cq();y,E=_D(e,d);EV(4096);H(E,'huge',Dv(2,'w'*8192),*AU(3,{},'kfF',_n(),c));n=_J(e,y)
 for o in({**n,Ae:_B(EG,{})},{**n,Ae:_B(B7,At(Co))}):
  assert _T(o)[EC]==_v
 EV();l=A2;Cc,b=_D(l,d);N(b,{_Z:Da,Ec:I5},Dg(_B(An,{},'kdC'),_B(Ad,Du('echo hi'),'kdD')),{_Z:FM,_U:EM,Gc:c,Ag:D(_n())});r=_J(l,Cc)
 assert EQ(r)[1]=='live'
 g=AN;p,v=_D(g,None,{B4:D8,Do:u});H(v,'pF',*AU(2,{},'k9',_n(),c),*_E(4,'zq','kbe',Cb));hp=Fq(p,g,'zq');h=D(Ep(Z(C,'c-U'),Z(C,'c-V')))
 assert AE(h)is None
 assert AT(h)is None
 i=_y(['env',CK,'-c','pytest tests/test_one.py # expected failure'],S,'FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n','1','sg')
 assert i[_l]==_f
 assert i[Dc]=='induced'
 j=B3;a,J=_D(j,d);H(J,'ps',Cu(2,_B(EG,{},'kbf'),_B(An,{},'kbs')));x=Fs(j,a,{},'kbs');f=_T(x)
 assert f[EC]==EK
 assert f[Bd][B]==F
 for M in('path=/tmp/evil pytest tests/test_a.py','path=/tmp/evil; pytest tests/test_a.py','export path=/tmp/evil && pytest tests/test_a.py','env path=/tmp/evil pytest tests/test_a.py'):
  CV=_y(M,S,slot='sz')
  assert CV[_l]==_f
 m=_y('pytest -s --cov-fail-under=90 tests/test_meta.py',S,'1 failed in 0.02s\n5 passed in 0.40s\n','1','sh')
 assert m[_l]==_f
 assert m[Dc]==Ho
def test_conflicting_mcp_identi():
 M=AF;k=Hr;t1=Hq;c7=Ep(Z(),Z());A=Ep(Z(),Z(M,Ii))
 assert AT(Gl(c7),BZ)is not None
 assert AT(Gl(A),BZ)is None
 assert AT(Gl(D(A)),BZ)is None
 Q={L:C,B:F,AB:False,Cm:_A,FA:k};a=_z;ie,i9=_G(a);H(i9,'pG',*D1(2,_I(),'kcg',AJ(),k),*AU(4,{},'kfF',_n(),t1));AD(a,'kfF');o=B8(_J(a,ie));Cc,_=A0(o.candidates,{**Q,Cm:a},True,a,o.refusal_steps)
 assert Cc is not None
 assert Cc[AB]is True
 assert Cc[Dz]==Ea
 ei=[{**r,Jj:F}for r in o.refusal_steps];f,_=A0([],{**Q,Cm:a},True,a,ei)
 assert f is not None
 assert f[AB]is True
 assert f[Dz]==Ea
 fr={L:M,B:'c-z','_is_new':True,HK:True,Jm:True};_,c,v,fc=Dw(fr,BZ,f'{C}:{F}|evicted',C,F,True)
 assert c is True
 assert fc is False
 assert v.endswith(HT)
 ul={L:C,B:F,'_is_new':False,HK:False,JY:False,GB:False,GE:False};_,ad,m,pl=Dw(ul,Co,v,C,F,c,legacy_identity_resume=True)
 assert ad is True
 assert pl is False
 assert m.endswith(HT)
 g='codex-r36-rot-inc';x=_TMP/'r36_rot_home';p=x/HY/Gg;p.mkdir(parents=True);d=p/'rot1.jsonl';e=p/'rot2.jsonl'
 for aa,I in((d,'old disabled'),(e,'rewritten disabled')):X(aa,g,'t-dis',B2('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {I}','workdir':S}),B1('c-dis','Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
 ip={BY:G2,Fe:j(d).st_ino,Fd:j(d).st_dev,BU:0,GC:j(d).st_size,LO:True,Lk:j(d).st_size,J8:'deadbeef'*4};y=Ct(str(e),g,ip,home=x)
 assert y is not None
 ri,rn=y
 assert ri==[]
 assert rn[GC]==j(e).st_size
 n=Cq();ar,b=_G(n);H(b,'pah',*_E(2,'zco','c1',k));R=j(b).st_ino;J=b.parent/Ld;H(J,'pu',*_E(2,'zco','c1',k));FQ(J,b)
 assert j(b).st_ino!=R
 u=Bc(_J(n,ar),n,{BY:G2,Fe:R,Fd:j(b).st_dev,BU:0,GC:200,LO:True,Lk:200,J8:'cafebabe'*4})
 assert u is not None
 U,a1=u
 assert U==[]
 assert a1[GC]==j(b).st_size
 Ci=D({Fx:True,'padding':'x'*620000,Ag:[BJ(Z())]})
 assert AE(Ci)is None
 assert AT(Ci)is None
 l=D({G:True,Cy:True,Eu:{K:C,B:Jn}});h=AE(l,fallback_csid=F,allow_bound_identity=True)
 assert h is not None
 assert h[B]==Jn
 assert h[GE]is True
 assert h[GB]is True
 assert h['_bound_ok']is False
 assert AE(D({G:True,Cy:True,Eu:{K:C,B:123}}),fallback_csid=F,allow_bound_identity=True)is None
 assert AE(D({G:True,Cy:True,B:F,Eu:{K:C,B:Jn}}),fallback_csid=F,allow_bound_identity=True)is None
 b6=Dx*16000+Jg;t0=JD();Ch=_y(O('zc9'),S,b6,'0','sF');es=JD()-t0
 assert Ch[_l]==_j
 assert Ch[IA]==1
 assert es<0.15
 assert Hd('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'
 assert Hd("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=='abc#123'
 assert Hd('UNITARES_OPERATOR_TOKEN="unterminated\n')==''
 assert Hd('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 CV=AG(_TMP/'sym_user_home');i=_TMP/'dotfiles_codex';(i/Gg).mkdir(parents=True);chmod(i,448);chmod(i/Gg,448);(CV/HY).symlink_to(i);q=CV/HY/Gg/'sym_sess.jsonl';N(q,DK('sym-slot',S));chmod(q,384);Cj=to._open_trusted_codex_jsonl_fd(str(q),home=CV)
 assert Cj is not None
 hP(Cj)
def test_codex_home_session():
 D3();ub=AF;p=BO('3');i=IX;c=Hr;b=Hq;ha=Dt();l='codex-r37-csid-conflict';y=_TMP/'r37_c1_home';r=y/HY/Gg;r.mkdir(parents=True);n=r/'c1.jsonl';X(n,l,'t1',B2('2',BW,{Dl:True}),B1('2',{G:True,K:C,B:'b',_h:True},c),B2('4',Cx,_I('a')),B1('4',{Cy:True,G:True,K:C,B:'a',Eu:{K:C,B:'b'}},c),BG(Hg(l,'t1',{_Z:FE,'id':'test-c1',_U:E0,FX:'pytest tests/test_api.py',FL:0,Gb:DE}),b));chmod(n,384);v=Kc(n,l,y,target_agent_uuid=C,target_client_session_id='a')
 assert v is not None
 CU,U=v
 assert CU==[]
 assert U[AC]is True
 I='{"isError": true, "structuredContent": '+D(Z())+', "content": [{"type": "text", "text": "truncated mid-string...'
 assert AE(I)is None
 assert AT(I)is None
 ss=_z;s7,A=_G(ss);a=s7/Eb/FN/'3';a.mkdir(parents=True);M=a/FK;BI(M,{Fx:True,F9:Z()});J=_P(3,f'{Hf}{M}.\n\n'+D(Z()))
 assert Fy(J,str(A))is None
 assert LB(J,str(A))is None
 for Cc in(In,'stepless_shifted'):
  d=f'{_A}-r37-dis-{Cc}';AX(d,i);db,f=_G(d)
  if Cc==In:H(f,'disabled',*_E(2,'d3','c1',c))
  else:N(f,{_Z:Da,Ec:'short'},Dg(_B(Ad,Du(O('d3')),'c1')),Dh(IJ(c)))
  k=De(d,db);DO()
  assert A6(k,d)==EF
  o=f.parent/'transcript.jsonl.rewritten'
  if Cc==In:H(o,10,'disabled',*_E(11,'d3','c1',c))
  else:N(o,{_Z:Da,Ec:'much longer shifted prefix padding'},Dg(_B(Ad,Du(O('d3')),'c1')),_P(None,IJ(c)))
  FQ(o,f);G8();g=_g(k,d,B6,_L)
  assert g==[]
  if Cc==In:
   H(f,13,'p0',*_E(14,'zb1','c2',b))
   assert A6(k,d,g)==AA
   assert len(g)==1
   assert g[0][Dp][AZ]==BX('zb1')
 e=Cq();m,pt=_D(e,None,Hh(C,F,ha,i));q=Dm();H(pt,'p2',BS(2,AM,q,'kcC'));pc=E9(e,m,q,'kcC');F6(pc);p6=E9(e,m,P(p,EH),'kcC');x=_T(p6)
 assert x[EC]==_v
 assert 'does not match the evicted slot owner'in x[Go]
 Am(_J(e,m),e,Df);_MP.setattr('binding_activity.is_idle',lambda*_a,**_kw:True);h=A2;i2,i5=_D(h,i);H(i5,'pw',*AU(2,{},'kx',{HP:True,K2:Ls},c));iw=AG(_TMP/'idle6_ws');Am(_J(h,i2),iw,h,E6);i3=_M(h)
 assert i3.get(AB)is not True
 j=AN;u,it=_D(j,i);H(it,'px',*AU(2,_I(),'kch',_n(),c));Cj=E9(j,u,P(p,EH),'kaN');E7(Cj);gp=E9(j,u,Dm(),'kae');F6(gp)
 assert ub!=p
 for R in(['env',CK,'-c','OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'],['env','OUT=tests/test_x.py',CK,'-c','pytest tests/test_a.py 2>$OUT']):
  Q=_y(R,S,slot='sa')
  assert Q[_l]==_f
def test_idless_agy_tool():
 D3();k=AF;I='agent-r38-b';o=IX;c=Hr;d=Hq;t4=LL;ha=Dt();R=_z;ib,it=_D(R,o);H(it,'pak',Cu(2,_B(AM,Dm()),_B(An,{})));i4=Fs(R,ib,{});a=_T(i4)
 assert a==BV
 assert Bd not in a
 v=Cq();i1,i3=_D(v,None,Hh(C,F,ha,o));H(i3,'pN',BS(2,AM,Dm()));ir=E9(v,i1,Dm());F6(ir);us=A2;ub,ut=_G(us);ue=_P(3,{G:True,K:k,B:I,Ax:True,'workspace':'file:///workspace/project'},c);pu=Fy(ue,str(ut));U=LB(ue,str(ut))
 assert pu is not None
 assert pu[L]==k
 assert U is not None
 assert U[L]==k
 e=AN;sr,u=_D(e,o);l=sr/Eb/FN/'3';l.mkdir(parents=True);CY=l/FK;BI(CY,_n());H(u,'pK',*AU(2,{},'kcD',f'{Hf}{CY}.',c),*_E(4,'sp_ref','kga',d));AD(e,'kcD');f=DB(e,sr);s9=Bc(f,e,None,True)
 assert s9 is not None
 aa,g=s9
 assert aa==[]
 assert g[AC]is True
 assert g[M5].endswith(HT)
 q=AG(_TMP/'sp_ref_ws');Am(f,q,e,FR);m=_M(e)
 assert m[AB]is True
 assert m[Dz]==Ea
 j={G:True,K:C,B:F,_h:True,EY:CJ};wo={G:True,K:C,B:F,_h:True,EY:{Eh:F1,G5:False,CL:KQ}}
 for fo,s8 in((j,wo),(wo,j)):
  Cj=D(fo)+Dx+D(s8);p=AE(Cj);h=AT(Cj,Co)
  assert p is not None
  assert p[GB]is True
  assert p[JY]is False
  assert h is not None
  assert h[GB]is True
  assert h[JY]is False
  _,at,a0,ac=Dw(h,Co,f'{C}:{F}|evicted',C,F,True,legacy_identity_resume=True)
  assert at is True
  assert ac is False
  assert a0.endswith(HT)
 r='codex-r38-evict-under-foreign';J=_TMP/'r38_c5_home';A=J/HY/Gg;A.mkdir(parents=True);Cc=A/'c5.jsonl';X(Cc,r,'uao',B2('m-b',A7,P()),B1('m-b',Z(k,I),c),B2('kcZ',AL,_I()),B1('kcZ',_n(),d),B2('kbO',BW,{Dl:True}),B1('kbO',{G:True,K:C,B:F,_h:True},d),BG(Hg(r,'uao',{_Z:FE,'id':'cmd-c5',_U:E0,FX:'pytest tests/test_c5.py',FL:0,Gb:DE}),t4));chmod(Cc,384);M=As(Cc,r,J)
 assert M is not None
 ci,x=M
 assert ci==[]
 assert x[AC]is True
 assert x[M5].endswith(HT)
 n=B3;fb,ft=_G(n);H(ft,'pd',*D1(2,_I(),'keW',AJ(),c),*AU(4,{},'kf2',_n(),d));Q=B8(_J(n,fb));tc={L:C,B:F,AB:False,Cm:n,FA:t4}
 assert A0(Q.candidates,tc,False,n,Q.refusal_steps)[0]is None
 i=Dq;rb,rt=_D(i,o);y=AP;H(rt,'pah',A4(2,O('rep'),'c-dis'),{Ba:3,_Z:FM,_U:EM,Jy:c,Gc:c,Ag:y});b=De(i,rb);DO()
 assert A6(b,i)==EF
 H(rt,4,'pO',A4(5,O('rep'),'keo'),{Ba:6,_Z:FM,_U:EM,Jy:d,Gc:d,Ag:y});G8();r7=_g(b,i,B6)
 assert len(r7)==1
 assert r7[0][Dp][AZ]==BX('rep')
def test_csid_mismatch_rejectio():
 D3();f=AF;o='agent-r39-b';u='agent-r39-c';i=IX;d=Hr;y=Hq;g=LL;ha=Dt();n=_z;J=FW(n,C,F,'pid:999999:other-host',i);cb,_=_D(n,None,J);U=_J(n,cb)
 for it in(_B(EG,{}),_B(EG,P()),_B(B7,At(Co)),_B(B7,At(Co,P()))):
  cp={**U,Ae:it}
  assert _T(cp)[EC]==_v
 v=AE(D({G:True,K:f,B:o,Cl:DI}))
 assert v is not None
 v[FH]=d
 assert A0([(v,{A5:Co})],J,True,n)[0]is None
 k=Cq();ib,CX=_D(k,i);H(CX,'short',*_E(2,'ip_dis','c1',d));oi=j(CX).st_ino;I=De(k,ib);DO()
 assert A6(I,k)==EF
 rl=[D(DJ(1,'p'*1024)),D(A4(2,O('ip_dis'),'c1')),D(Cv(3,d))]
 with open(CX,'w',encoding=FG)as fh:fh.write(H7(rl)+Dx)
 assert j(CX).st_ino==oi
 G8();i0=_g(I,k,B6,_L)
 assert i0==[]
 x=AT(D({G:True,K:C,B:F}),fallback_csid=F,tool_hint=D6)
 assert x is not None
 assert x['_bound_ok']is False
 _,ut,l,uc=Dw(x,D6,f'{C}:{F}|evicted',C,F,True)
 assert ut is True
 assert uc is False
 assert l.endswith(HT)
 h=D(_n());q=A2;s3,s7=_D(q,i);s4=D({Ag:[{_Z:AV,AV:D({G:True,'results':[{E3:'past note',Ag:h,AV:h}],BL:{Dp:h}})}]});H(s7,'pS',*BK(2,K8,{'query':'stale'},'kdE',s4,d),*_E(4,'zbJ','kdF',y));b=DB(q,s3);sw=AG(_TMP/'ssm_ws');Am(b,sw,q,E6);A=Bc(b,q,None,True)
 assert A is not None
 assert len(A[0])==1
 assert A[1][AC]is False
 c=AN;Cb,M=_G(c);H(M,'pm',*D1(2,_I(o),'r1',AJ(C,o),d),*AU(4,{},'sy-r',h,y));AD(c,'sy-r',DD,o);a=B8(_J(c,Cb));nt={L:C,B:u,AB:False,Cm:c,FA:g,'eviction_seq':1}
 assert A0(a.candidates,nt,False,c,a.refusal_steps)[0]is None
 N(M,*D1(6,_I(u),'r3',AJ(C,u),y));r=B8(_J(c,Cb));Cc,_=A0(r.candidates,{L:C,B:F,AB:False,Cm:c,FA:i},False,c,r.refusal_steps)
 assert Cc is not None
 assert Cc[B]==u
 assert Cc['eviction_seq']==1
 rc,rm=A0(r.candidates,Cc,False,c,r.refusal_steps)
 assert rc is None
 assert rm is True
 e=B3;m,Cj=_G(e);ms=m/Eb/FN/'3'/FK;uf=E9(e,m,P(),'kbt');F6(uf);H(Cj,'pn',*_X(2,P(),'kbt',f'{Hf}{ms}.',d));R=B8(_J(e,m))
 assert R.corrupt_or_gapped is True
 assert R.failed_attempts==[]
 us=E9(e,m,P(),'kbu');E7(us);p=Dq;s2,st=_G(p);H(st,'pf',Cu(2,_B(EG,_I(),'kf1'),_B(An,{},'kf9')),_P(3,{G:True,K:C,B:F,_h:True,EY:CJ},d),_P(4,h,d));Q=B8(_J(p,s2));sr,sm=A0(Q.candidates,{L:C,B:F,AB:False,Cm:p,FA:i},False,p,Q.refusal_steps)
 assert sr is None
 assert sm is True
 assert ha
def test_partial_eof_transcript():
 D3();b=IX;d=Hr;k=Hq;n=_z;z,r=_D(n,b);H(r,'partial',BS(2,An,{},'kep'))
 with open(r,'ab')as CY:CY.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 CV=Fs(n,z,{});q=_T(CV)
 assert q==BV
 assert Bd not in q
 for Cc in('pytest -o log_file=tests/test_log.py tests/test_a.py','pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
  J=_y(Cc,S,slot='sd')
  assert J[_l]==_f
 e=Ev;j=IS(Cw(e))
 assert j==E2
 _R(j,b,Ab(e));x,E=_G(e);H(E,'pP',*_E(2,'zbW','kfC',d));m=_g(DB(e,x),j,B6)
 assert len(m)==1
 assert m[0][Dp][AZ]==BX('zbW')
 c=Cq();y,i=_D(c,b);H(i,'pW',*_E(2,'t1','c1',d));l=De(c,y);f=_g(l,c,B6)
 assert len(f)==1
 H(i,4,'pT',*_E(6,'zbK','c2',k))
 assert A6(l,c,f)==_L
 H(i,8,'pX',*_E(9,'zbS','c3',k))
 assert A6(l,c,f)==AA
 Aw(f,'t1','zbS');g=A2;u,I=_D(g,b);H(I,'p8',*JJ(2,'.venv/bin/pytest tests/test_mw.py -q','keX',d));a=_g(_J(g,u,['/tmp/x','/repo']),g,B6,E5)
 assert a==[]
 o=AN;p,v=_D(o,b);CX=p/Eb/FN/'3'/FK;H(v,'pY',*BK(2,K8,{'query':'q'},'ssm',f'{Hf}{CX}.',d),*_E(4,'zah','keY',k));h=Aj(p,o)
 assert h is not None
 assert len(h[0])==1
 assert h[1][AC]is False
 Aa(to,'MAX_WITHHELD_LEDGER_BYTES',128);A=Fi(_TMP)/CI
 for Ca in range(4):to._append_withheld_ledger(home=_TMP,agent_uuid=C,host=V,verdict={'runner':HX,Dc:GY,Im:f'r-{Ca}',AZ:[]})
 assert A.exists()
 assert Path(f'{A}.1').exists()
def test_split_onboard_steps():
 from contextlib import contextmanager as Cb;Fr();ha=Dt();l=El();j=A3(l,60);J=A3(l,20);tm=(l-EE(20)).replace(microsecond=960000).isoformat();d=A3(l,10);ub=BO('91');i=_z;b,v=_D(i,j);mo=b/Eb/FN/'3'/FK;H(v,'pam',*_X(2,Dm(),'kf3',f'{Hf}{mo}.',J),*_E(4,'zw','kga',d));a=Aj(b,i)
 assert a is not None
 assert a[0]==[]
 assert a[1][AC]is True
 rl=FW(_A,C,F,ha,tm);h=AE(D(AJ()),fallback_csid=F,allow_bound_identity=True)
 assert h is not None
 h[FH]=J;h[Jf]=True;h[LR]=True
 assert A0([(h,{A5:D6})],rl,True)[0]is None
 i3=[{'turn_seq':1,'batch_id':1,'objs':[_n()],Jj:F,Lq:False,'step_at':tm}];fi={**h,'_turn_seq':2,'_batch_id':2};lc={L:C,B:F,AB:False,BY:2,Cm:_A,FA:j};i2,_=A0([(fi,{A5:D6})],lc,False,_A,i3)
 assert i2 is not None
 assert i2[AB]is False
 Q=D(Ep({G:True,K:ub,Ga:True,B:None},Z()))
 assert AE(Q)is None
 assert AT(Q,BZ)is None
 su=D(Ep({G:True,K:C,Ga:True,B:None},Z()));q=AE(su)
 assert q is not None
 assert q[GE]is True
 assert q[HK]is False
 p=AT(su,BZ)
 assert p is not None
 assert p[GE]is True
 assert p[HK]is False
 I=Cq();i1=AG(_TMP/'idle_re_ws');_R(I,j);Cg=BP()/'binding-activity'/f'{I}.json';AG(Cg.parent);II(Cg,{L:C,B:F,'last_active':1.0});utime(Ao(I),(1.0,1.0));y=sl.resolve_proof_session_file(I)
 assert y is not None
 assert ba.is_idle(y,I,C,F)is True
 ib,it=_G(I);H(it,'p3',*D1(2,_I(),'kbg',AJ(),J));ic=Ac(I,ib,DG,{},'cws-idle');Cj=_T(ic)
 assert Cj[EC]==EK
 assert Cj[Bd][B]==F
 Am(ic,i1,I,FR)
 assert ba.is_idle(y,I,C,F)is False
 E=A2;rb,m=_G(E)
 def _agy_turn_rows(step0,tag):return[DJ(step0,f't-{tag}'),{Ba:step0+1,_Z:DR,HN:[{'id':f'c-{tag}',Ak:Ad,'args':{Jv:f'pytest tests/test_{tag}.py -q'}}]},{Ba:step0+2,_Z:FM,_U:EM,Ag:f'{BN}{J}{DL}{J}\n{BC}1 passed in 0.1s\n'}]
 n=DB(E,rb);A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'a'))));chmod(m,384);_,sr=Bc(n,E,None,True,skip_watermark_only=True);A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'b'))));i6,A=Bc(n,E,sr,True)
 assert i6==[]
 N(m,*_agy_turn_rows(4,'c'));i7,_=Bc(n,E,A,True);BQ(i7,'c');f=Cr(Cp);AG(f.parent)
 def _cdx_rows(tag):c=Kb(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=DE,thread_id=E,timestamp=J,turn_id=f'turn-{tag}');return[DK(E,S),{_Z:Gm,I4:{_Z:ME,Db:f'turn-{tag}'}},c]
 Ay(f,''.join((D(r)+Dx for r in _cdx_rows('a'))));_,ag=As(f,E,skip_watermark_only=True);A8(f,''.join((D(r)+Dx for r in _cdx_rows('b'))));i4,ad=Ct(str(f),E,ag,True,_TMP)
 assert i4==[]
 N(f,_e('uaL'),Y('id-c','uaL','c',E,d));i5,_=Ct(str(f),E,ad,True,_TMP);BQ(i5,'c')
 for ac in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",'pytest tests/test_a.py <<EOF\nunterminated',"pytest tests/test_a.py -k 'unclosed_quote",'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
  ma=IB(ac)
  assert ma[M4]is True
  va=_y(ma,slot=_A)
  assert va[_l]==_f
 e=AN;ww=AG(_TMP/'wh_ws');u,k=_D(e,j);H(k,Gp,BS(2,DG,{},'cws-wh'))
 with k.open('ab')as fh:fh.write(b'{"type":"GENERIC","step_index":3')
 wp=Ac(e,u,DG,{},'cws-wh')
 assert _T(wp)==BV
 A8(k,'');R=D(DU);H(k,Gp,*BK(2,DG,{},'cws-wh',R,J),*_E(4,'zb9','keZ',d));g=DB(e,u);Am(g,ww,e,E6);M=Bc(g,e,None,True)
 assert M is not None
 assert len(M[0])==1
 assert M[1][AC]is False
 io=Ac(e,u,DG,{},'cws-inj')
 assert _T(io)[Bd][B]==F
 N(k,*BK(6,DG,{},'cws-inj',R,d));Am(g,ww,e,FR);wd=_M(e)
 assert wd[AB]is True
 assert wd[Dz]==Ea
 x='session.r41.dot';Ci='session_r41_dot';_R(Ci,j,Ab(x));db,U=_G(x);N(U,*_agy_turn_rows(1,'dis_dot'));Ch=De(x,db);rs=to._state_lock
 @Cb
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy')
  yield
 DO();F8(_contended_lock)
 assert A6(Ch,Ci)==EF
 F8(rs);G8();N(U,*_agy_turn_rows(4,'en_dot'));d0=_g(Ch,Ci,B6);Aw(d0,'en_dot')
def test_stale_pretool_injectio():
 Fr();ha=Dt();n=El();o=A3(n,60);v=(n-EE(20)).replace(microsecond=10000).isoformat();tl=(n-EE(20)).replace(microsecond=900000).isoformat();I=A3(n,10);p=A3(n,5);d=BO('92');k='agent-r42-b';e=BP()/'.agy-pretool-inject-stale_old.json';AG(e.parent);BI(e,{BY:1,Cm:'stale_old',I7:[]});om=F7()-(h3+120.0);utime(e,(om,om));AD(_A,'kh')
 assert not e.exists()
 R=KW();f=R/f"test-ledger-{'deadbeef' * 4}.json";BI(f,{'scope:old':1.0});ol=F7()-(jr+120.0);utime(f,(ol,ol));Q=to._resolution_ledger_path(R,'active-scope');LP(Q,{'scope:live':F7()})
 assert not f.exists()
 assert Q.exists()
 LP(Q,{})
 assert not Q.exists()
 h=_z;p5,p2=_G(h);H(p2,'p7',*_X(2,P(),'m-a',Z(),o),*AU(4,{},'s-rej',_n(),v),*_X(6,P(),'m-b',Z(d,k),I));AD(h,'s-rej');a=_J(h,p5);U=B8(a);Cj,_=A0(U.candidates,{},True,h,U.refusal_steps)
 assert Cj is not None
 assert Cj[L]==d
 for i4 in range(80):AD(h,f'later-{i4}',csid=k)
 pf=IR(h);pd=G7(pf)
 for j in pd[I7]:
  if j.get(Ey)=='s-rej':j['ts']=F7()-5000.0
 BI(pf,pd);b=B8(a);s7,_=A0(b.candidates,{},True,h,b.refusal_steps)
 assert s7 is not None
 assert s7[L]==d
 J=Cq();br,b2=_D(J,o);H(b2,'pQ',A4(2,O('zbi'),'kfN'),_P(3,f'{BN}{I}{Gr}{J}/task-3\n',status=Ez),BS(4,AM,Dm(),'sw-b'),{Ba:5,_Z:Fu,Ag:f'{JS}{I} sender={J}/task-3{JO}{J}/task-3{H9}{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_P(6,Z(d,k),p),*_E(7,'zaT','c-b',p));y=De(J,br)
 assert A6(y,J,None,IH)==BT
 rp=_g(y,J,B6);Aw(rp,'zbi');ps=A2;pb,pt=_D(ps,I,None,d,k);H(pt,'paj',Cu(2,_B(AM,P(),'m-p'),_B(Ad,Du(O('z2')),'c-p')),_P(3,Z(d,k),I),_P(4,AP,p),A4(5,O('zaW'),'kbP'),_P(6,AP,p));pi,_=MJ(pb,ps,target_agent_uuid=d,target_client_session_id=k,bind_ts=JK(I),identity_changed=True);BQ(pi,'zaW');CZ=AN;gb,gt=_D(CZ,None,Hh(C,F,ha,o));H(gt,'py',BS(2,B7,At(BZ,Dm())));gm=Ac(CZ,gb,B7,At(BZ,Dm()));F6(gm);A=B3;gl,g0=_D(A,o);H(g0,'pH');gs=Ac(A,gl,B7,At(DD,{_o:'ok'}));dg=_T(gs)
 assert dg[Bd][B]==F
 u=Gt(A)
 assert u
 assert u[-1][A5]==DD
 assert u[-1]['csid']==F
 M=Dq;sw=AG(_TMP/'sl_ws');s8,i=_D(M,o);N(i,{_Z:Da,Ec:'go'},Dg(_B(DG,{})));s9=Ac(M,s8,DG,{})
 assert _T(s9)[Bd][B]==F
 N(i,Dh({G:True,A5:IV}));N(i,{_Z:Da,Ec:'go'},Dg(_B(DG,{})))
 with i.open('ab')as fh:fh.write(b'{"type":"GENERIC"')
 assert _T(s9)==BV
 rl=[ln for ln in i.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(rl)+b'\n');cu=D(DU);N(i,Dh(cu));Am(_J(M,s8),sw,M,E6);c=W('a6');r=JK(tl)
 assert r is not None
 m,s4=_G(c);AD(c,'kaO',last_step=2);H(s4,'pan',*AU(2,{},'kaO',_n(),v),*_E(4,'zbA','keP',I));sa=Aj(m,c,bind_ts=r,refusal_cutoff_ts=r)
 assert sa is not None
 assert [x[FX][AZ]for x in sa[0]]==F5('zbA')
 g=Cr(Cp);X(g,c,'uZ',Ko(c,'uZ',_I(),D(_n()),v),Y('ka1','uZ','zbq',c,I));q,l=As(g,c,refusal_cutoff_ts=r)
 assert l[AC]is False
 assert H2(q)==F5('zbq')
def test_noisy_step_indices():
 Fr();ha=Dt();nd,h,e=_i(60,20);u=BO('93');A=KW()
 for i0 in range(180):(A/f'noise-{i0:03d}.txt').write_text('x',encoding=FG)
 a=A/f"test-ledger-{'abcd1234' * 4}.json";BI(a,{'s:old':1.0});R=F7()-(jr+120.0);utime(a,(R,R));LF(A)
 assert not a.exists()
 i3=AQ._agy_pretool_inject_dir();i3.mkdir(mode=448,parents=True,exist_ok=True)
 for i2 in range(200):(BP()/f'session-pad-{i2:03d}.json').write_text('{}',encoding=FG)
 p=IR('expired-slot');BI(p,{BY:1,Cm:'expired-slot',I7:[]});Q=F7()-(h3+120.0);utime(p,(Q,Q));I='pinned-10d-slot';n=F7()-10*86400.0;Cc=IR(I);BI(Cc,{BY:1,Cm:I,I7:[{Ey:'p1',A5:DD,KD:1,Iv:'tf','csid':F,'ts':n,'pinned':True}]});utime(Cc,(n,n));AD(_A,'kfI')
 assert not p.exists()
 assert Cc.exists()
 assert len(Gt(I))==1
 i=_z;AD(i,'pin-keep',pinned=True);lc='agent-'+'x'*122
 for i1 in range(600):AD(i,f'c-{i1}',csid=lc)
 bp=IR(i)
 assert bp.stat().st_size<=AQ._AGY_PRETOOL_INJECT_MAX_BYTES
 lb=Gt(i)
 assert any((r.get(Ey)=='pin-keep'and r.get('pinned')is True for r in lb))
 b,z=('session.r43','session_r43');o=IS(Cw(b))
 assert o==z
 db,dt=_G(b);ub,ut=_G(z);H(dt,'a',*_E(2,'dot','d1',e));H(ut,'b',*_E(2,'und','u1',e));do,ds=Bc(DB(b,db),o,None,True);BQ(do,'dot')
 assert Bc(DB(z,ub),o,ds,True)is None
 Ch=Cq();rb,r9=_G(Ch);H(r9,Dl,*_E(2,'zca','kdG',h),*BR(4,{B:F,Dl:True},'kci',{G:True,K:C,B:F,_h:True,EY:CJ}),*_E(6,'zc4','k10',e));ri,_=Aj(rb,Ch,bind_ts=None);BQ(ri,'zc4');d=A2;l,g=_D(d,h);Cj='p'*600000;N(g,{_Z:Da,Ec:'t1'},Dh(Cj),{_Z:Da,Ec:'t2'},Dg(_B(An,{})));rp=Fs(d,l,{})
 assert _T(rp)[Bd][B]==F
 N(g,Dh(_n()));CX=B8(_J(d,l))
 assert CX.refusal_steps
 assert CX.refusal_steps[0][JZ]==F
 N(g,Dh(Cj*3))
 assert g.stat().st_size>2097152
 c=B8(_J(d,l))
 assert not c.truncated_without_start
 assert c.turn_fp==CX.turn_fp
 assert c.refusal_steps
 assert c.refusal_steps[0][JZ]==F
 y=AN;U,Cb=_D(y,h);N(Cb,{_Z:Da,Ec:'go'},Dg(_B(DG,{})));ac=Ac(y,U,DG,{})
 assert _T(ac)[Bd][B]==F
 N(Cb,Dh({G:True,A5:IV}));N(Cb,{_Z:Da,Ec:'go'},Dg(_B(DG,{})),Dh(DU),Dg(_B(Ad,Du(O('zbe')),'kbh')),Dh(IJ(e)));j=Aj(U,y)
 assert j is not None
 assert j[1][AC]is False
 assert [x[FX][AZ]for x in j[0]]==F5('zbe')
 k=B3;q,f=_G(k);H(f,5,'r',*_E(6,'rot','kaE',e));r4,r7=Aj(q,k)
 assert len(r4)==1
 m=f.with_suffix('.rot');H(m,'r',*_E(2,'rot','kaE',e));chmod(m,384);FQ(m,f);r5,r8=Aj(q,k,r7)
 assert r5==[]
 J=f.with_suffix('.rot2');H(J,'r',*_E(2,'rot','kbi',e));chmod(J,384);FQ(J,f);r6,_=Aj(q,k,r8)
 assert len(r6)==1
 v=Dq;M,ab=_D(v,h);H(ab,'kw');ki=Ac(v,M,B7,B0(At(Co,_I())));F6(ki);km=Ac(v,M,B7,B0(At(BZ,Dm())));F6(km)
 assert ha
 assert u
def test_refused_surface_contex():
 Fr();nd,c,I,b=_i(60,30,10);e,h=(BO('94'),'agent-r44-b');r=D(_n());g=_z;n,p=_G(g);H(p,Gp,*_X(2,P(),None,Z(),c),BS(4,An,{}));a=Fs(g,n,{})
 assert _T(a)[Bd][B]==F
 N(p,_P(5,r,I));y=B8(_J(g,n))
 assert A0(y.candidates,{},True,g,y.refusal_steps)[0]is None
 N(p,FS(6,K4))
 assert _T(a)==BV
 sm=E9(g,n,P());F6(sm);J=Cq();v,d=_D(J,c);H(d,'bg',Dv(2,'wait'),{Ba:3,_Z:Fu,Ag:f'{JS}{I} sender={J}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},BS(4,An,{}));w6=Fs(J,v,{})
 assert _T(w6)[Bd][B]==F
 N(d,_P(5,r,b),*_E(6,'zbB','ke0',b));m=Aj(v,J,bind_ts=JK(c))
 assert m is not None
 assert m[1][AC]is True
 assert m[0]==[]
 i=Cr(Cp);X(i,_A,'uaS');_,o0=Ct(str(i),_A,None,True,_TMP);b9='z'*9437184;N(i,Al(b9),Eq(_A,'uaS',P(),D(Z(e,h)),I),Y('kc0','uaS','zaz',_A,b),Al('t'*4096));oi,o1=Ct(str(i),_A,o0,True,_TMP,2048)
 assert o1[AC]is True
 assert oi==[]
 k,j=('session.r44','session_r44');u=IS(Cw(k));_R(u,c,Ab(k))
 assert Gu(Cw(k))[L]==C
 assert Gu(Cw(j))=={}
 sa={Et:j,Ae:_B(AM,D5(None))};F6(sa);dd={Et:j,Ae:_B(AM,P())};Q=_T(dd)
 assert Q[EC]==_v
 assert k in Q[Go]
 assert Em(u,'a',EI,B6,host_session_id=j)[_U]==FY
 q=A2;U,CU=_G(q);AD(q,'kd9',last_step=2);H(CU,'ev',*AU(2,{},'kd9',r,I),*D1(4,{},'ke1',AJ(),b),*_E(6,'z9','ke2',b));o=Aj(U,q,bind_ts=JK(c))
 assert o is not None
 assert o[1][AC]is True
 assert o[0]==[]
 x=AN;Cj,al=_G(x);H(al,'who',*BR(2,{Ak:'peer'},'ro1',GP(e,h),I));r2=B8(_J(x,Cj))
 assert r2.candidates==[]
 A=B3;ak,CZ=_D(A,c);H(CZ,'pak',Cu(2,_B(An,{},'kea'),_B(AM,Dm(),'ke3')));pc=Fs(A,ak,{},'kea')
 assert _T(pc)==BV
 l=Dq;M,Cf=_D(l,c);H(Cf,'t1',BS(2,LC,{},Ig));rp=Ac(l,M,LC,{},Ig)
 assert _T(rp)[Bd][B]==F
 N(Cf,_P(3,{G:True}),DJ(4,'t2'),*BK(5,DG,{},Ig,DU,b));rw=AG(_TMP/'rc_ws');Am(_J(l,M),rw,l,E6);f=W('a6');R=_Q(f,ED,c,uuid=e,csid=h);X(R,f,'uaF',Eq(f,'uaF',P(),D(Z(e,h)),b),BG(Hg(f,'uaF',Fp('kcs',O('zba'))),I),BG(Hg(f,'uaF',Fp('kct',O('zao'))),b));dp=ET(R,f,'zao',agent_uuid=e,client_session_id=h)
def test_ansi_stripped_pytest():
 B9(_TMP,_MP,token=None,pid=True);nd,h,l,m=_i(60,20,10);e,CY=(BO('95'),'agent-r45-b')
 for I in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",'pytest -k $"foo" tests/test_a.py'):
  f=IB(I)
  assert f[M4]is True
  assert _y(f,slot=_A)[_l]==_f
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)=='abc#123'
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)=='abc#123'
 GU();AD(_A,'keb');import hashlib;Ca=IR(_A);j=Ca.parent/f'.shard-{hashlib.sha256(Ca.name.encode(FG)).hexdigest()[0]}.lock'
 assert j.exists()
 q=F7()-(h4+300.0);utime(j,(q,q));AD(B3,'kec')
 assert j.exists()
 i=_z;R,J=_D(i,h);H(J,'fk');M=Ac(i,R,B7,{_d:DD,HC:{DX:_I(Ii)}});E7(M);Q=DQ(i,DZ,{_d:DD,HC:{DX:_I(Ii)}});Ci=E8(Ee,Q)
 assert MO(Ci)
 g=Cq();b=AG(_TMP/'ns_ws');p,A=_D(g,h);H(A,'ns',*BK(2,B7,At('mcp_unitares_start_session',Dm()),'ke4',Z(e,CY),l),*_E(4,'zcR','ke5',m));Am(_J(g,p),b,g,FR);n=Aj(p,g,bind_ts=JK(h))
 assert n is not None
 assert n[0]==[]
 k=A2;r,o=_G(k);H(o,'t1',*_E(2,'zcz',Ig,l));U,Ch=Aj(r,k);BQ(U,'zcz');H(o,4,'t2',*_E(5,'zcA',Ig,m));x,_=Aj(r,k,Ch);BQ(x,'zcA');d=AN;E=Cr(Cp);X(E,d,'u0',GS(d,'u0',{Ak:'peer'},D(GP(e,CY)),l),Y('kc1','u0','zaY',d,m));u,v=As(E,d)
 assert v[AC]is False
 assert H2(u)==F5('zaY')
 c='session_r45_gen';_R(c,h,Ab('session.r45.gen'));a=Ao(c);_,Cj=oh._read_cache_snapshot(_TMP,c)
 assert Em(c,'a',EI,B6,host_session_id=c)[_U]==FY
 assert scio.read_cache_generation_unlocked(a)==Cj[0]
def test_lossy_slot_sanitizatio():
 import fcntl as M;import hashlib;from _slot_from_stdin import host_session_id_from_payload as I,raw_vendor_session_id_from_payload as J;EA();nd,m,Ci,e,g=_i(60,40,20,5);v=_O();a='agent-bbbb2222';k=Cw(Fa);Q=IS(k)
 assert Q==E2
 assert I(k)==''
 assert J(k)==Fa
 _R(Q,m,Ab(E2))
 assert Em(Q,'ex',EI,EI,host_session_id=I(k))[_U]==FY
 q='session_rev_123';rr=Cw('session+rev+123');sr=[];rf=Em(q,'ex',EI,EI,Dd,lambda _u,p,*_a:(sr.append(p),{BL:{G:True,L:C,E1:'a',B:F,Ax:True}})[1],host_session_id=I(rr),raw_host_session_id=J(rr))
 assert rf[_U]=='ok'
 assert 'host_session'not in sr[0][DX]
 assert Em(q,'ex',EI,EI,host_session_id=q)[_U]==FY
 ws=_z;ag,af=_D(ws,m);wr={BL:{Ag:[{_Z:AV,AV:'informational banner'},{_Z:AV,AV:D({G:False,HL:True,B:F,FO:KB})}]}};H(af,'wr',*AU(2,_I(),'ke6',f'{BN}{Ci}{DL}{Ci}\n'+D(wr)),*_E(4,'zn','ke7',e));Hj(ag,ws,bind_ts=JK(m));ps=Cq();ae,ah=_G(ps);H(ah,'pb',*_E(2,'zai','kdH',Ci),*BR(4,{B:Ln,Dl:True},'kdI',GP(C,Ln)),*BR(6,{B:F,Dl:True},'kdJ',GP()),*_E(8,'z5','kdK',e));pi,_=Aj(ae,ps);BQ(pi,'z5');l=A2;Cg,i=_G(l);A=[DJ(1,'rn'),A4(2,O('renum')),Cv(3,Ci)];N(i,*A);ri,r6=Aj(Cg,l)
 assert len(ri)==1
 r5=[{**r,Ba:r[Ba]+20}for r in A];A8(i,H7((D(x)for x in r5))+Dx);r0,r7=Aj(Cg,l,r6)
 assert r0==[]
 b=i.parent/'transcript_rot.jsonl';A8(b,H7((D({**r,Ba:r[Ba]+100})for r in A))+Dx);FQ(b,i);r1,_=Aj(Cg,l,r7)
 assert r1==[]
 Dj(J6,'1');Dj(J3,Lo);Dj(J1,str(hQ()));Hl();U=AN;gb,gt=_G(U);H(gt,'gws');gs=Ac(U,gb,B7,B0(At(BZ,'{}')));u=_T(gs)
 assert u[EC]==EK
 assert isinstance(u[Bd][HC][DX],str)
 assert EX(u[Bd][HC][DX])[B]==Lo
 DV(J6);DV(J3);DV(J1);DV(Hp);vp=_y(PYO,S,slot='sq');Dn(vp,_j);c=B3;d=_Q(c,Cp,m);X(d,c,'uap')
 with d.open('a',encoding=FG)as fh:fh.write('{corrupt json row\n')
 N(d,Y('kbQ','uap','za3',c,Ci));y=D4(d,c,E5)
 assert y==[]
 wl=[EX(ln)for ln in Az(BP()/KJ/CI).splitlines()if ln.strip()]
 assert any((r.get(Dc)==FF for r in wl))
 N(d,_e('uav'),Ko(c,'uav',_I(),D({G:True,K:C,Ef:Eg}),e),Y('kbR','uav','zaI',c,g))
 assert Ap(d,c,posts=y)==AA
 Aw(y,'zaI');o=Dq;Cj,Ch=_D(o,None,{Do:e,B4:D8},v,a);H(Ch,'t1',*_X(2,P(),'ke8',f'{BN}{Ci}{DL}{Ci}\n'+D(Z())),*AU(4,_I(),'ke9',f'{BN}{Ci}{DL}{Ci}\n'+D({G:False,HL:True,K2:'SESSION_NOT_FOUND',B:F,FO:'rejected'})));hp=Fo(Cj,o,_L,agent_uuid=v,client_session_id=a);H(Ch,6,'t2',*_E(7,'zac','kf4',g))
 assert ES(Cj,o,posts=hp,agent_uuid=v,client_session_id=a)==AA
 Aw(hp,'zac');h=_TMP/'agy-locks';h.mkdir(mode=448)
 for R in range(25):
  j=h/f'inj-slot-{R}.json';f=K6(j)
  assert f is not None
  hP(f)
 l2=[p.name for p in h.iterdir()]
 assert all((n.startswith('.shard-')and n.endswith('.lock')for n in l2))
 assert len(l2)<=16
 ti=h/'inj-timeout.json';sh=hashlib.sha256(ti.name.encode(FG)).hexdigest()[0];hf=iG(str(h/f'.shard-{sh}.lock'),h0|hT,384)
 try:
  M.flock(hf,M.LOCK_EX|M.LOCK_NB)
  assert K6(ti,timeout_s=0.03)is None
 finally:hP(hf)
def test_same_owner_rebind():
 EA();nd,x,Ca,i,f,y=_i(60,45,30,15,5);h='bbbbbbbb-7777-4777-8777-777777777777';r='agent-b777';e=_z;J=_Q(e,Cp,None,{Do:f,B4:Hv});X(J,e,'u2',H5(e,'u2',_I(),D(AJ(C,F)),Ca),Y('kc2','u2','zap',e,i));op=ET(J,e,'zap');A=Cq();Ci,M=_D(A,None,{Do:f,B4:Hv});H(M,'own',*D1(2,_I(),'kfa',f'{BN}{Ca}{DL}{Ca}\n'+D(AJ(C,F))),*_E(4,'zbb','kfb',i));ap=Fq(Ci,A,'zbb');d=A2;g=_Q(d,ED,None,{Do:f,B4:D8},uuid=h,csid=r);X(g,d,'uT',Eq(d,'uT',P(),D(Z()),Ca),Y('kbS','uT','zk',d,i));k=D4(g,d,_L,agent_uuid=h,client_session_id=r)
 assert k==[]
 N(g,_e('uG'),Y('kbT','uG','zt',d,y))
 assert Ap(g,d,posts=k,agent_uuid=h,client_session_id=r)==AA
 assert [(p[K],p[Dp][AZ])for p in k]==[(h,BX('zt'))]
 b=AN;c=_Q(b,G6,x);X(c,b,Km)
 with c.open('a',encoding=FG)as j:j.write('{corrupt\n')
 Ch=BG({_Z:I1,FJ:b,Db:Km,HD:{'id':'paired-1',_Z:FE,FX:O('zbr')}},Ca);Cj=H3(b,Km,'list_tools',{},D({G:True}),Ca);N(c,Ch,Cj,Y('paired-1',Km,'zbr',b,i));o=D4(c,b,E5)
 assert o==[]
 l=[EX(ln)for ln in Az(BP()/KJ/CI).splitlines()if ln.strip()]
 assert l[-1][Dc]==FF
 assert l[-1][Im]==FF
 assert l[-1]['dropped_commands']==1
 with c.open('a',encoding=FG)as j:j.write('{corrupt2\n')
 R=Ko(b,Km,_I(),D({G:True,K:C,Ef:Eg}),f);N(c,R,Y('kbU',Km,'zh',b,y))
 assert Ap(c,b,posts=o)==AA
 Aw(o,'zh');q=B3;I,Q=_D(q,x);H(Q,'gwn')
 for a in(AM,A7):
  m=Ac(q,I,B7,At(a,P()))
  assert _T(m)[EC]==_v
  Cg=Ac(q,I,B7,B0(B0(At(a,P()))))
  assert _T(Cg)[EC]==_v
 n='codex:r47:delayed';U=_y(O('x'),S,Cn,'1',n,100.0);Dn(U,BD);v=_y(O('y'),S,DE,'0',n,90.0)
 assert v[_l]==_j
 assert v[AW]is None
 u=_y(O('x'),S,DE,'0',n,110.0)
 assert u[_l]==_j
 assert u[AW]==10.0
def test_hook_slot_collision():
 D3();nd,d,I,t3,Ci,t5=_i(60,45,30,15,5);c='bbbbbbbb-8888-4888-8888-888888888888';h='agent-b888';uc=_O();a='agent-c888';o=E2;_R(o,d,Ab(Ev));p1=DQ(o,A7,P(),'kaf');x=EB(['/bin/bash',str(ROOT/Dr/_q),FD,V],inp=D(p1),cwd=_ST,env={**hJ,FP:_ST})
 assert x.returncode==0
 assert Ev in x.stdout
 pi=AH(o,'kaf',A7,P(),AI(Z(c,h)));EB(['/bin/bash',str(ROOT/Dr/CS),FD,V],inp=D(pi),cwd=_ST,env={**hJ,FP:_ST},check=True);U=_M(o)
 assert U[L]==C
 assert U[BM]==Ev
 Q=_z;e,f=_D(Q,d);H(f,'mx');mi=Ac(Q,e,B7,{_d:BZ,HC:{DX:P()}});E7(mi);b=Cq();A=_Q(b,Cp,None,{Do:Ci,B4:D8},uuid=c,csid=h);X(A,b,'u3',Eq(b,'u3',P(),D(Z()),d),H5(b,'u3',_I(a),D(AJ(uc,a)),I));Ch=D4(A,b,_L,agent_uuid=c,client_session_id=h);N(A,_e('uab'),Y('kc3','uab','z6',b,t5))
 assert Ap(A,b,posts=Ch,agent_uuid=c,client_session_id=h)==AA
 Aw(Ch,'z6');i=A2;Ce=_Q(i,ED,None,{Do:Ci,B4:D8});X(Ce,i,'u4',Y('kc4','u4','zI',i,d),Eq(i,'u4',P(),D({G:False,FO:'transient'}),I));fp=ET(Ce,i,'zI');n='codex:r48:delayed-fail'
 assert _y(O('df'),S,Cn,'1',n,100.0)[_l]==BD
 assert _y(O('df'),S,Cn,'1',n,90.0)[_l]==BD
 m=_y(O('df'),S,DE,'0',n,95.0)
 assert m[_l]==_j
 assert m[AW]is None
 vd=_y(O('df'),S,DE,'0',n,110.0)
 assert vd[_l]==_j
 assert vd[AW]==10.0
 assert gci._identity_call_mints_without_proof({Ak:'X'})is True
 M=AN;nw=AG(_TMP/'nm_ws');ad,j=_G(M);H(j,'nm',*BR(2,{Ak:'X'},'kf5',{G:True,K:c,B:h,Cl:DI,Ax:True},I));Am(_J(M,ad),nw,M,FR);k=B3;R=_Q(k,G6,d);X(R,k,'u5',GS(k,'u5',{Ak:'X',Cz:'true'},D({G:True,K:c,B:h,Cl:DI}),I),Y('kc5','u5','z8',k,Ci));H4(R,k,bind_ts=JK(d));l=BP()/k9;AG(l);r=l/f"cursor-{'01234567' * 4}.json";A8(r,'{}');u=l/'.disabled-shard-a.lock';A8(u,'');J=F7()-(hv+600.0);utime(r,(J,J));utime(u,(J,J));GJ(l)
 assert not r.exists()
 assert u.exists()
def test_bare_bind_session():
 D3();nd,k,h,y,t4,t5=_i(60,45,30,15,5);J='bbbbbbbb-9999-4999-8999-999999999999';I='agent-b999';M=E2;_R(M,k,Ab(Ev));r,m=_G(Fa);H(m,'bs');R=MQ(Fa,r,_I());E7(R);ob,ot=_G(Ev);H(ot,'pac');Cj=MQ(Ev,ob,_I('c-q'));F6(Cj);c=_z;sw=AG(_TMP/'sb_ws');d,a=_D(c,k);H(a,'sb');ts=LD(a.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(a));AD(c,'kbv',turn_fp=ts);N(a,Cu(2,_B(EG,{B:F,Dl:True},'kaa'),_B(An,{},'kbv')),_P(3,GP(),h),_P(4,{G:False,HL:True,FO:KB},y));Am(_J(c,d),sw,c,FR);CZ=Fs(c,d,{},'kaP')
 assert Bd not in _T(CZ)
 A='session_conc'
 def _racier_post(_u,_p,*_r):
  w_res=Em(A,'a',EI,EI,Dd,lambda*_x:{BL:{G:True,L:C,E1:'a',B:F,Ax:True}},host_session_id='session.conc')
  assert w_res[_U]=='ok'
  return{BL:{G:True,L:J,E1:'b',B:I,Ax:True}}
 Ce=Em(A,'b',EI,EI,Dd,_racier_post,host_session_id='session_conc')
 assert Ce[_U]==FY
 assert L not in Ce
 e=Cq();q,f=_D(e,k);v=[DJ(1,'rw'),A4(2,O('zc6')),Cv(3,h)];N(f,*v);l=De(e,q);n=_g(l,e,B6)
 assert A6(l,e,n)==_L
 g=[DJ(1,'rw'),A4(2,O('zc7')),Cv(3,h)]
 assert len(H7((D(x)for x in g))+Dx)==len(H7((D(x)for x in v))+Dx)
 A8(f,H7((D(x)for x in g))+Dx)
 assert A6(l,e,n)==AA
 Aw(n,'zc6','zc7');b=A2;j=_Q(b,Cp,None,{Do:t4,B4:Hv});X(j,b,'u6',H5(b,'u6',_I(),D(AJ(C,F)),k),Eq(b,'u6',P(),D(Z(J,I)),h));u=D4(j,b,_L);N(j,_e('uac'),Y('kc6','uac','zaq',b,t5))
 assert Ap(j,b,posts=u)==AA
 Aw(u,'zaq');i='codex:r49:phantom'
 assert _y(O('ph'),S,Cn,'1',i,100.0)[_l]==BD
 vp=_y(O('ph'),S,DE,'0',i,110.0)
 assert vp[AW]==10.0
 assert _y(O('ph'),S,Cn,'1',i,90.0)[_l]==BD
 v6=_y(O('ph'),S,DE,'0',i,120.0)
 assert v6[AW]is None
 Q=EB([Fk,str(ROOT/DS/'_slot_from_stdin.py'),'--raw-host-session-id'],inp=AS(Fa),check=True)
 assert Q.stdout.strip()==Fa
 tc=DQ(M,Cs,{E3:'s','tags':['Upper_Tag']});o=E8(Ee,tc)
 assert o is not None
 assert o[AO][Gq]['tags']==['upper-tag']
 assert B not in o[AO][Gq]
 U=BP()/k9
 assert all((not p.name.endswith('.json.lock')for p in U.iterdir()))
def test_harness_backstop_mint():
 from _session_lookup import colliding_slot_owner_for_hook as A,load_usable_session_for_hook as I;D3();nd,m,t7,J,u,f=_i(60,45,30,15,5);c='bbbbbbbb-5050-4050-8050-505050505050';d='agent-b5050';i=_z;M=_Q(i,Cp,None,{Do:u,B4:D8},uuid=c,csid=d);X(M,i,'u7',Eq(i,'u7',P(),D(Z()),m),_e('uad'),Ko(i,'uad',_I(),D({G:True,K:C,B:F,Ef:Eg}),t7),Y('kbV','uad','zaA',i,J));y=D4(M,i,_L,agent_uuid=c,client_session_id=d);N(M,_e('uae'),Y('kbW','uae','zbd',i,f))
 assert Ap(M,i,posts=y,agent_uuid=c,client_session_id=d)==AA
 assert [(p[K],p[Dp][AZ],p[Dp]['evidence_channel'])for p in y]==[(c,BX('zbd'),'host_transcript')]
 n=Cq();ab,ad=_D(n,None,{Do:u,B4:D8},c,d);H(ad,'t1',*_X(2,P(),'m1',Z(),m),DJ(4,'t2'),*_E(5,'za9','c-u',J));hp=Fo(ab,n,_L,agent_uuid=c,client_session_id=d);q=A2;x=Cr(ED);pc=Y('kcE','u8','zbj',q,J);Cj=Al('x'*1100);X(x,q,'u8',Eq(q,'u8',P(),D(Z()),m),Cj,Cj,pc);Aa(to,GA,1000)
 for a in(False,True):
  af,e=Kc(x,q,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=JK(u),is_auto_origin=True,ignore_pre_turn_binds=a,read_bound=1000)
  assert af==[]
  assert e.get(Gd)is True
  ac,ah=Ct(str(x),q,e,False,_TMP,1000,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=JK(u),is_auto_origin=True,ignore_pre_turn_binds=a)
  assert ac==[]
  assert ah.get(Gd)is False
 AX(E2,m)
 assert A(AS(Ev))==E2
 br=DQ(Ev,Cx,_I())
 assert E8(Ee,br)[AO][BB]==_v
 _R('owner_dot',m,Ab(KE))
 assert I(_TMP,AS(KE))[L]==C
 assert A(AS('owner+dot'))==KE
 g=AN;j,l=_D(g,m);H(l,'gw');ga=Ac(g,j,B7,At(IV,B0({K:c})),'gw-kw')
 assert Bd not in _T(ga)
 gc=DQ(g,DZ,At(IV,B0({K:c})))
 assert E8(Ee,gc)is None
 k=B3;ae,b=_D(k);R=Dg(_B(Ad,Du(O('zc8'))));Q=Dh(AP);H(b,'rot',{**R,Ba:2},{**Q,Ba:3});h=[];o=De(k,ae)
 assert A6(o,k,h)==AA
 N(b,{**R,Ba:4},{**Q,Ba:5})
 assert A6(o,k,h)==AA
 assert len(h)==2
 U=b.parent/'transcript.jsonl.rot0';Ay(U,Az(b));U.replace(b)
 assert A6(o,k,h)==_L
 assert len(h)==2
 Cg=Dg(_B(Ad,Du(O('zcx')),'kcx'));N(b,{**Cg,Ba:6},Cv(7,t7))
 assert A6(o,k,h)==AA
 s1=Az(b);Ch=b.parent/Le;Ay(Ch,s1);Ch.replace(b);N(b,{**Cg,Ba:8},Cv(9,J))
 assert A6(o,k,h)==AA
 Aw(h,'zc8','zc8','zcx','zcx');v=Dq;AD(v,Ig,turn_fp='tfp-1',pinned=True);AD(v,Ig,DD,d,turn_fp='tfp-2',pinned=False);pr=Gt(v)
 assert [(r[Iv],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',F,True),('tfp-2',d,False)]
def test_nested_kwargs_proof():
 D3();nd,I,p,t3=_i(60,45,30);J='bbbbbbbb-5151-4151-8151-515151515151';i='agent-b5151';d=_z;e,m=_D(d,I);H(m,'kw');U=E9(d,e,B0(P()));E7(U);Cj=E9(d,e,B0(Dm()));F6(Cj);CW=DQ(d,A7,B0(P()))
 assert E8(Ee,CW)[AO][BB]==_v
 Ch=DQ(d,A7,B0(Dm()))
 assert E8(Ee,Ch)is None
 for CZ in({Ga:True},{Iq:True}):
  y=D({**CZ,BL:Z(J,i)});A=AE(y)
  assert A is not None
  assert A[GE]is True
  assert A0([(A,{A5:BZ})],{},True,'s')==(None,False)
  u=AT(y,BZ)
  assert u is None or u.get(GE)is True
  assert Dw(u,BZ,'',J,i)[3]is False
 k=Cq();s1=AG(_TMP/'st_ws');l,q=_D(k,I);EV(2048);AD(k,Ig,turn_fp='tfp-turn-1',last_step=2);H(q,'t2',Dv(2,'y'*4096),*AU(10,{},Ig,_n(),p))
 assert FB(_J(k,l),s1,k)!=FR
 s3=_M(k)
 assert s3.get(AB)is not True
 EV();b=A2;r=_Q(b,Cp);Cb=Y('kcF','uL','zcB',b,I);pa=Al('a'*320);ro=[*FU(b,'uL'),pa,Cb];N(r,*ro);Ci=D4(r,b);rr=[*FU(b,'uL'),Eq(b,'uL',P(),D(Z(J,i)),p),Cb,Y('kc7','uL','zcD',b,t3)];A8(r,H7((D(x)for x in rr))+Dx)
 assert Ap(r,b,posts=Ci)==_L
 Aw(Ci,'zcB');h='session.5151';a='session_5151';_R(a,Ab(h));f,M=_G(h);H(M,'eq',*_E(2,'zcb','kfc',p));c=_g(DB(h,f),a,B6)
 assert A6({Et:h,Af:h,Jb:str(f),Jp:[S]},h,c)==_L
 assert len(c)==1
 R=Ac(d,e,B7,B0(At(D6,_I(i))))
 assert _T(R)==BV
 Q=DQ(d,DZ,At(D6,_I(i)))
 assert E8(Ee,Q)is None
 n=AN;sw=AG(_TMP/'sp_ws');E,j=_G(n);H(j,'sp',*BR(2,{Ak:'NewName'},'kdL',f'{G0}{E}/.system_generated/steps/99/output.txt.'),*_E(4,'zE','kga',p));Am(_J(n,E),sw,n,Df);_R(n);sp=Fo(E,n,_L);o='takeover_51';_R(o,{BM:'takeover.51',AB:True,Dz:Ea,B4:D8,Do:I});Kt([Fk,str(ROOT/DS/IU),Fg,AK,BH,_ST,BE,o,GH,Gj],input=D({L:J,B:i,BM:'takeover+51',Cm:o,BY:2,FI:''}),text=True,check=True);v=_M(o)
 assert v.get(AB)is not True
 assert B4 not in v
 assert v[BM]=='takeover+51'
def test_legacy_slotless_cache():
 D3();nd,o,I,J=_i(60,45,30);m='bbbbbbbb-5252-4252-8252-525252525252';i='agent-b5252';M={Cm:'session.52',L:C,B:F,BY:2};q=[];Q=ID(server_url=Dd,agent_name='b',model_type=V,workspace=_TMP,slot='session+52',read_cache=lambda _w,_s=None:dict(M),write_cache=lambda _w,d,_s=None:q.append(d),post_json=lambda*_a:{BL:{G:True,L:m,E1:'b',B:i,Ax:True}})
 assert Q[_U]==FY
 assert q==[]
 k='conv.5252';c='conv_5252';v,a=_G(k);A,x=_G(c);H(a,'d',*_E(2,'zaU','dc1',o));H(x,'u');_R(c,Ab(k));DO()
 assert A6(DB(k,v),c)==EF
 G8();AX(c,uuid=m,csid=i)
 assert ES(A,c,sender=G1,agent_uuid=m,client_session_id=i)==_L
 _R(c,Ab(k));y=_g(DB(k,v),c,B6,_L)
 assert y==[]
 n=_z;e,j=_G(n);_R(n);H(j,'rn',*BR(2,{Ak:'NewName'},'idn','',status=Ez),*_E(4,'zF','crn',I))
 assert B8(_J(n,e)).corrupt_or_gapped is True
 Ke(e,n);h=Cq();u=_Q(h,Cp);X(u,h,'u9',Eq(h,'u9',B0(B0(D5(None))),D(Z(m,i)),I),Y('kc8','u9','zaJ',h,J));kp=ET(u,h,'zaJ');l=A2;g,f=_G(l);_R(l,o);H(f,'rt',*_X(2,P(),'kfd',Z(),o),A4(4,O('zbk'),'kfO'),_P(5,f'Completed At: {J}\n{BC}1 passed in 0.1s\n'));CY=De(l,g);r=[]
 assert A6(CY,l,None,IH)==BT
 assert A6(CY,l,r)==AA
 Aw(r,'zbk');Ci=DQ(h,DZ,At(DD,_I(i)))
 assert E8(V,Ci)[AO][BB]==_v
 b=DQ(h,DZ,At(DD))
 assert E8(V,b)is None
 DV(Dy);Dj(If,str(_TMP/'empty-xdg'));p=_TMP/CD/'cirwel'/Gi;AG(p.parent);Ay(p,'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n')
 assert Ff()=='cfg-fallback-tok'
def test_use_tool_two():
 Fr();M,v,e,t7=_i(60,45,30);t8=A3(M,15);t9=A3(M,5);h='bbbbbbbb-5353-4353-8353-535353535353';g='agent-b5353';o=_z;q,u=_D(o,v);H(u,'gw');ag=Ac(o,q,B7,{_d:DD,FI:'tok-foreign',DX:{}});E7(ag)
 for hn in(Ee,V):
  hg=DQ(o,DZ,{_d:DD,FI:'tok-foreign',DX:{}})
  assert E8(hn,hg)[AO][BB]==_v
 m=Cq();r,i=_D(m,None,{Do:t8,B4:D8},h,g);H(i,'t1',*AU(2,_I(),'g1',{G:True,K:C,Ef:Eg},e),*_E(4,'zbX','c-old',t7));Ch=De(m,r);R=_g(Ch,m,B6,_L,agent_uuid=h,client_session_id=g);H(i,6,'t2',*_E(7,'zbG','kfD',t9))
 assert A6(Ch,m,R,None,h,g)==AA
 Aw(R,'zbG');d=A2;p=_Q(d,Cp);rc=Y('kfJ','uaD','rw1',d,v);r3=Y('kfK','uaD','rw2',d,t7);rp=Al('p'*320);X(p,d,'uaD',rp,rc,r3);r5=_m(d,p);E=[]
 def _one_then_fail(a,c,b):
  if not E:E.append(b);return'ok'
  return GW
 assert _S(r5,d,None,_one_then_fail)==Jq
 r4=Ar(d)
 assert r4.get(Hs)
 rr=[*FU(d,'uaD'),Eq(d,'uaD',P(),D(Z(h,g)),e),rc,r3];A8(p,H7((D(x)for x in rr))+Dx)
 assert _S(r5,d,E)==_L
 Aw(E,'rw1');l='leg_53';_R(l,v,{Cm:'leg.53'});A8(Ao(l),Az(Ao(l)));sp=EB([Fk,str(ROOT/DS/IU),Fg,AK,BH,_ST,BE,JA,GH,Gj],inp=D({L:h,B:g,Cm:JA,BY:2,FI:''}))
 assert sp.returncode==4
 assert 'NameError'not in sp.stderr
 ae,ad=_G(JA);H(ad,'hi',*_X(2,P(),'lm1',Z(h,g),e));Am(_J(JA,ae),l,E6)
 assert _M(l)[L]==C
 k=AN;ac,Ci=_G(k);H(Ci,'m');Ci.chmod(436);n=MX(k);II(n,{'ts':F7()-3600.0})
 assert AQ._has_fresh_agy_turn_mint_marker(k)is False
 assert not n.exists()
 II(n,{'ts':F7()});Am(_J(k,ac),k,Df)
 assert not n.exists()
 A=Ai('r53-lock-slot',V);I=A.parent/f'.{A.stem}.lck';AG(A.parent);A8(I,'');U=F7()-40.0*86400.0;utime(I,(U,U))
 with to._state_lock(A):
  GJ(A.parent)
  assert I.exists()
 c=B3;ah,f=_D(c);H(f,'run it',*_E(2,'zcp','kcY',e));a=De(c,ah);p1=_g(a,c,B6);J=f.with_suffix('.rot');N(J,{Ba:1,_Z:Da,Ec:'run it',Gc:e,_U:EM},*_E(2,'zcp','kcY',e));chmod(J,384);J.replace(f)
 assert A6(a,c,p1)==_L
 assert len(p1)==1
 pt=Cr(ED);X(pt,'pgov-53','uaT',JL({_Z:Ih,Ey:'call-pg1',HW:DH,Ak:DD,DX:_I(Ji)}));_,ps=As(pt,'pgov-53')
 assert Ji not in D(ps)
 assert ps['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==KC(Ji)
 AD(c,'c1')
 assert IR(c).exists()
 assert Ai(c,B6).exists()
 Av(DT,AK,BH,_ST,BE,c,check=True)
 assert not IR(c).exists()
 assert not Ai(c,B6).exists()
 j=Dq;Q=_Q(j,G6);X(Q,j,'uaq',Y('keq','uaq','zcO',j,e));bp=_m(j,Q)
 assert _S(bp,j,deadline=D9()+0.05)==G3
 wt=Az(Fi(_TMP)/CI)
 assert '"kind": "budget_deferred"'in wt
 assert '"suppress_reason": "helper_budget_deferred_for_retry"'in wt
def test_codex_pre_cutoff():
 Fr();q,r,h,u=_i(60,45,30);l=A3(q,15);a=A3(q,5);E='bbbbbbbb-5454-4454-8454-545454545454';CY='agent-b5454';c=_z;o=_Q(c,Cp,None,{Do:l,B4:D8},uuid=E,csid=CY);X(o,c,'t-c1',Y('kbX','t-c1','za4',c,h),Ko(c,'t-c1',_I(),D({G:True,K:C,Ef:Eg}),u));GR(o,c,agent_uuid=E,client_session_id=CY);J=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{E}", "client_session_id": "{CY}"}}'
 assert AE(J)is None
 assert AT(J)is None
 v=f'Failed to reach server.\n{{"agent_uuid": "{E}", "client_session_id": "{CY}"}}'
 assert AE(v)is None
 assert AT(v)is None
 d='other-slot-54';_R(d);AD(d,'o1');k=Ai(d,V);AG(k.parent);A8(k,'{}');i=_TMP/'ws54';AG(BP(i));II(BP(i)/'session-one_slot.json',Ab(d));Av(DT,AK,BH,str(i),BE,'one_slot',check=True)
 assert IR(d).exists()
 assert k.exists()
 j=Cq();f,e=_D(j,r);EV(2048);AD(j,'kfx',turn_fp='tfp-orig',last_step=3);H(e,'go',Dv(2,'x'*4096),_P(3,'ok'),*AU(4,{},'kfx',_n(),h));p=B8(_J(j,f))
 assert p.refusal_steps
 assert p.refusal_steps[0][JZ]==F
 EV()
 for M in('pytest -o addopts=--collect-only tests/','pytest -o=addopts=--collect-only tests/',"pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
  A=_y(M,S,Lp,'2','saa')
  assert A[_l]==_f
 Ce={Et:'c1',Af:'c2',Ae:_B(Jr,{K1:DH,KO:D6,'Arguments':'not JSON'})};E7(Ce);b=A2;m=_Q(b,ED,r);y=Y('kbw','uaE','zat',b,u);X(m,b,'uaE',Eq(b,'uaE',Dm(),D(Z(E,CY)),h),y,Ko(b,'uaE',{},D({G:True,K:C,Ef:Eg}),l),Y('kbY','uaE','zaK',b,a));hp=ET(m,b,'zaK')
 assert '"kind": "foreign_tainted"'in Az(Fi(_TMP)/CI)
 I=Cr(G6);X(I,'pid-54','uaa',JL({_Z:Ih,Ey:'call-bs54',HW:DH,Ak:D6,DX:_I(Jd)}));_,n=As(I,'pid-54')
 assert Jd not in D(n)
 assert n[LW]['call-bs54']['requested_csid_sha']==KC(Jd)
 assert M6(B0(''))=={}
 assert M6(B0(None))=={}
 assert AQ._flatten_onboard_tool_args(B0(''))=={}
 x=DQ(b,AL,B0(''))
 assert E8(Ee,x)[AO][Gq][B]==F
def test_conflicting_vendor_ids():
 from _session_lookup import load_usable_session_for_hook as CV;Fr();J,CY,o,u=_i(60,40,20);Ch=A3(J,5);b='bbbbbbbb-5555-4555-8555-555555555555';d='agent-b5555';AX(Kx,CY);l=D({Af:Kx,Et:'cf-b',_d:AL,Ck:{}})
 assert CV(_TMP,l)=={}
 assert E4(V,EX(l),l)is None
 c=_z;r=_Q(c,Cp);X(r,c,'uU',H5(c,'uU',{B:d,HC:''},D(AJ(b,d)),o),Y('kbZ','uU','za5',c,u))
 assert Ap(r,c,sender=G1)==_L
 n=Cq();e,j=_D(n,CY);H(j,'gw');Q=Ac(n,e,B7,{_d:Co,K:b,DX:{}});E7(Q);R=Ac(n,e,B7,{_d:BZ,B:F,DX:_I('')});E7(R);m=A2;i=AG(_TMP/'unb55_ws');x,I=_G(m);H(I,'who',*BK(2,B7,{_d:Co,K:b,DX:{}},'ug1',GP(b,d),o));Am(_J(m,x),i,m,E6)
 assert to._is_codex_readonly_identity_lookup(Kr,{_d:Co,K:b,DX:{}},server_hint=DH)is True
 k=AN;Ci,f=_D(k);E=De(k,Ci);H(f,'t1',*BR(2,{Ak:'Peer'},'rn1','',status=Ez))
 assert A6(E,k,None,G1)==_L
 H(f,4,'t2',*_E(5,'zaX','kf6',u));M=_g(E,k,B6);Aw(M,'zaX');AD(I2,'rd1');p=Ai(I2,B6);AG(p.parent);A8(p,'{}');CX=Ai(GF,B6);A8(CX,'{}');Av(DT,AK,BH,_ST,BE,GF,check=True)
 assert not CX.exists()
 assert p.exists()
 assert IR(I2).exists()
 h=B3;A=_Q(h,ED);X(A,h,'uV',H5(h,'uV',_I(d),D({G:True,Iq:True,K:b,B:d}),o),Y('kb0','uV','zaN',h,Ch));v=[]
 assert Ap(A,h,posts=v)==AA
 assert DA(v)==F5('zaN')
def test_agy_transcript_permiss():
 D3();_,d,I,j,an=_i(60,40,20,5);gs=_O();gb,gt=_G(gs);H(gt,0,'hi',*_X(1,{Cz:True},'kfe',Z(),I));chmod(gt,436);gp=Aq(gs,gb,_TMP);Am(gp,gs,Df);Am(gp,gs,Df);aa=[]
 class _BackstopProbeHandler(He.BaseHTTPRequestHandler):
  def do_POST(a):
   d=int(a.headers.get(HS,'0'));c=a.rfile.read(d).decode(FG)
   if'"onboard"'in c or'"start_session"'in c:aa.append(EX(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';a.send_response(200);a.send_header(JE,JC);a.send_header(HS,str(len(b)));a.end_headers();a.wfile.write(b)
  def log_message(a,*b):return
 J=He.HTTPServer((Ix,0),_BackstopProbeHandler);th=BF.Thread(target=J.serve_forever,daemon=True);th.start()
 try:
  he={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,Ie:str(_TMP/Is),IE:f'http://127.0.0.1:{J.server_address[1]}','UNITARES_AUTO_ONBOARD':'on',Ew:HZ,Gv:str(_TMP/Ir)};au=D(gp)
  for _ in range(2):
   ac=AR(JB,au,_TMP,he,B6,False)
   assert ac.returncode==0
  assert aa==[]
  aj=_O();ob,ao=_G(aj);H(ao,0,'hi');op=AR(JB,Aq(aj,ob,_TMP),_TMP,he,B6,False)
  assert op.returncode==0
  assert len(aa)==1
  assert aa[0].get(Ak)=='onboard'
 finally:J.shutdown();J.server_close()
 c3=_O();_R(c3,d);ar={Af:c3,I9:_ST,_d:Cs,Ck:{E3:'s',B:T}};dd=E8(V,ar)
 assert dd is not None
 assert dd[AO][BB]==_v
 R=BP()/'test-outcomes';R.mkdir(mode=448,parents=True,exist_ok=True);chmod(R,448);be=R/f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";A8(be,'partial');ut=R/'tmp99aa11bb.tmp';A8(ut,'foreign-app');uc=R/'cursor-settings.json';A8(uc,'{}');a5=R/'.cursor-custom.tmp';A8(a5,'keep');ot=Ej()-(hv+7200)
 for po in(be,ut,uc,a5):utime(po,(ot,ot))
 GJ(R,now=Ej())
 assert not be.exists()
 assert ut.exists()
 assert uc.exists()
 assert a5.exists()
 Q=_O();rt=_Q(Q,Cp,d);X(rt,Q,'uar',Y('ka2','uar','zcC',Q,d),cwd=_TMP,ts=d);ET(rt,Q,'zcC');N(rt,Mh(I,'kq',D6,_I(T)),MK(j,'kq',{Cy:True,K:_9,B:T}),Y('kK','uar','zbs',Q,an));rp=D4(rt,Q,_L)
 assert rp==[]
 assert Ar(Q)[AC]is True
 a=_TMP/'leg_ws'
 for bd in(BP(),BP(a)):AG(bd);BI(bd/'session-session-1.json',D0('session-1'));lf=bd/LU;BI(lf,D0(IP))
 assert KA(a,Js).get(L)==C
 assert Gz(a,Js).get(L)==C
 assert J2(Js)==''
 for c8 in(IP,I8,'session+1'):
  ri=AS(c8)
  assert KA(a,ri)=={}
  assert Gz(a,ri)=={}
  assert J2(ri)==IP
 cw=_TMP/'clr_ws';AG(BP(cw));pc=Fl(cw,I3);BI(pc,D0(I3,C,F,host_session_id=I3));di=IR(GF);AD(GF,'kQ')
 assert di.exists()
 assert sc.list_session_slots(cw)[0][Cm]==I2
 c7=Av(DT,AK,BH,str(cw),BE,GF,Ah())
 assert c7.returncode==1
 assert I3 in c7.stderr
 assert pc.exists()
 assert not di.exists()
 ns={Cz:True,EJ:'',HC:D({IO:C,EJ:Hx})}
 assert G4(BZ,ns,DH)is None
 nd={Cz:True,EJ:Hx,HC:D({IO:C,EJ:HO})};md=G4(BZ,nd,DH)
 assert md is not None
 assert md[A5]==BZ
 ah=f'{BN}{I}{DL}{I}\n\n'+D([BJ(En())]);pa=AE(ah)
 assert pa is not None
 assert pa[L]==C
 assert pa[B]==F
 assert K7(An)==DD
 assert K7('mcp_unitares_governance_store_finding')==KR
 with raises(sb.InvalidCallArgumentsError):K7('mcp_other-server_sync_state')
 n=_TMP/'agy_leg_home';Eo(n);F4(n,E2,d)
 for ra in(Ev,Fa,E2):
  ai={Et:ra,Ae:_B(An,{})};a0=D(ai)
  assert Gz(n,a0)=={}
  assert J2(a0)==E2
  assert Bd not in _T(ai,a0)
  lb,lt=GN(n,_MP,ra);H(lt,0,'go',*_E(1,'zbM','kfp',I));lp=[]
  assert JM(Aq(ra,lb,n),E2,n,lp)==Gy
  assert lp==[]
 Eo(_ST);kc={Af:c3,I9:_ST,_d:AL,Ck:{B:F,HC:D(_I(T))}};dk=E8(V,kc)
 assert dk is not None
 assert dk[AO][BB]==_v
 ag=Ac(c3,_TMP,B7,At(DD,{B:F,HC:D(_I(T))}));AX(c3,d);E7(ag)
 assert KX({Ak:B7,'args':{_d:DD,B:F,DX:B0(_I(T),True)}})==(True,'',False)
 rc=Az(Ai(Q,V))
 assert F not in rc
 assert T not in rc
 aw=_y('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',None,'captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n','1');Dn(aw,_f,Ho,'clean_pytest_summary_with_contradictory_failure_text');bf=_O();mm=MX(bf);AG(mm.parent);II(mm,{'ts':Ej()});mp=Aq(bf,_TMP/Is/IG/bf,_TMP);Am(mp,bf,Df)
 assert not mm.exists()
 Am(mp,bf,E6);Eo(n);af={Et:E2,Af:E2,Ae:_B(An,{})};ds=D(af)
 assert Gz(n,ds)=={}
 assert Bd not in _T(af,ds)
 lo=Em(n,E2,'leg-col',EI,EI,Dd,lambda*_x:{BL:A9()},host_session_id=Ev)
 assert lo[_U]==FY
 assert G7(BP(n)/'session-session_123.json')[L]==C
 Eo(_ST);e=D({Af:Kx,Et:'cf-b'})
 assert H8(e)==''
 assert Kg(e)==''
 assert Kf(e)==''
 with raises(AQ.StopHookPayloadError):LZ(e,host=V)
 AX(Kx,d);co=Em(Kx,'cf-col',V,V,Dd,lambda*_x:{BL:A9()},host_session_id=Kg(e),raw_host_session_id=Kf(e))
 assert co[_U]==FY
 es=_O();eb,et=EW(es,d)
 for bi in('',None):
  ec=Ac(es,eb,B7,At(DD,_I(bi)),'c-emp')
  assert Bd not in _T(ec)
  assert KX({Ak:B7,'args':{_d:DD,B:F,DX:_I(bi)}})==(True,'',False)
  assert GO(Kr,{_d:DD,B:F,DX:_I(bi)},server_hint=DH)==(True,'',False)
 H(et,0,'hi',*BK(1,B7,{_d:DD,B:F,DX:_I('')},'c-emp',{HP:True,K2:Ls},I));Hi(es,eb,_TMP,E6)
 assert _M(es).get(AB)is not True
 c=_O();bc=_Q(c,ED,d);p5='x'*5200;X(bc,c,'t1',Eq(c,'t1',P(),Z(),I),Al(p5,'message',I),Y('kay','t1','zcy',c,I),cwd=_TMP,ts=d);ET(bc,c,'zcy');am=[];A8(bc,H7((D(r)for r in(*FU(c,'t1',_TMP,d),Eq(c,'t1',P(),A9(),I),Al(p5,'message',I),Y('kay','t1','zcy',c,I),Y('kfE','t1','rw5',c,j))))+Dx);chmod(bc,384)
 assert Ap(bc,c,posts=am)==_L
 assert am==[]
 assert Ar(c)[AC]is True
 o=MX(Ev);av=MX(Fa)
 assert o!=av
 II(o,{'ts':Ej()});pb,pt=_G(Fa);H(pt,0,'p6');Am(Aq(Fa,pb,_TMP),E2,E6)
 assert o.exists()
 o.unlink(missing_ok=True);_R(I2,d,Ab(I3));II(pc,D0(GF,C,F,host_session_id=GF));cf=Av(DT,AK,BH,str(cw),BE,GF,Ah())
 assert cf.returncode==1
 assert(BP()/'session-review_demo.json').exists()
 a6=AG(_TMP/'mrg_ws');a7=Ah();DC(Fg,AK,BH,str(a6),BE,I8,Fw,D({L:C,B:F,BM:I8,BY:2}),a7);ay=Av(Fg,AK,GH,BH,str(a6),BE,'session+1',Fw,D({L:_9,B:T}),a7)
 assert ay.returncode==4
 az=Av(Fg,AK,GH,Gj,BH,str(a6),BE,IP,Fw,D({Ed:1700000111}),a7)
 assert az.returncode==0
 me=Av(Fg,AK,GH,Gj,BH,str(a6),BE,IP,Fw,D({L:C,B:F,Ed:1700000222}),a7)
 assert me.returncode==0
 mi=Av(Fg,AK,GH,Gj,BH,str(a6),BE,IP,Fw,D({L:_9,B:T}),a7)
 assert mi.returncode==4
 sd=G7(BP()/LU)
 assert sd[BM]==I8
 assert sd[Ed]==1700000222
 c2=Cr(G6);X(c2,IP,'tc1',Y('cc1','tc1','zb6',IP,I),cwd=_TMP,ts=d);cc=D4(c2,IP,Gy)
 assert cc==[]
 mh=_TMP/'mig_home';Eo(mh);mc=BP(mh)/'session-mig_123.json';JU(mc,lambda _:{L:C,B:F,Cm:'mig_123',B4:D8,BY:2},home_path=mc)
 assert Iz('mig_123',conversation_id=Iu)is True
 ax=LQ(Cw(Iu))
 assert 'injectSteps'in ax
 assert G7(mc).get(BM)==Iu
 ms={Et:Iu,Ae:_B(An,{})}
 assert F in D(_T(ms))
 assert Bd not in _T({Et:'mig+123',Ae:_B(An,{})})
 Eo(_ST);fi=D({FJ:'thread-only-59'});fs=H8(fi);fr=Em(fs,'fb-ok',V,V,Dd,lambda*_x:{BL:{G:True,L:C,E1:'fb-ok',B:F,Ax:True}},host_session_id=Kg(fi),raw_host_session_id=Kf(fi))
 assert fr[_U]=='ok'
 assert fr[L]==C
 h=_O();Cg=_Q(h,Ku,d);X(Cg,h,'uaG',*(Kd(f'cm-{i}','uaG',f'pytest tests/test_cap_{i}.py -q',h,I)for i in range(20)),cwd=_TMP,ts=d);x=to._collect_and_classify_unlocked(H0(h,Cg),h,state={},host=V,home=_TMP,agent_uuid=C,client_session_id=F)
 assert x is not None
 assert len(x['emittable'])==20
 assert len(x['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 fm=_O();ap=AQ._inspect_current_turn_agy_onboards_internal;Aa(AQ,L6,lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m1=E9(fm,_TMP,P(),'kb1');m2=E9(fm,_TMP,P(),'kb2')
  assert _T(m1)[EC]==EK
  assert _T(m2)[EC]==_v
 finally:Aa(AQ,L6,ap)
 aq=to._recompute_prefix_shas_for_rewinds(H0(h,Cg),slot=h,host=V,home=_TMP,offsets={x[Jz][BU]},deadline=D9()-1.0)
 assert len(aq.get(x[Jz][BU],''))==32
 assert Ap(Cg,h,deadline=D9()+0.05)==G3
 us={**x[Jz],Hs:''};A8(Cg,H7((D(r)for r in(*FU(h,'uaG',_TMP,d),Y('kd6','uaG','zcf',h,I))))+Dx);chmod(Cg,384);ui,_=Ct(str(Cg),h,{**us,BU:Cg.stat().st_size},True,_TMP);BQ(ui,'zcf');ak=KW();ul=ak/'test-ledger-notes.json';A8(ul,'{}');utime(ul,(ot,ot));LF(ak,now=Ej())
 assert ul.exists()
 b=_O();kb,at=EW(b,d)
 for bk in('',None):
  kp=Ac(b,kb,DG,B0(_I(bk),True),'c-kwb')
  assert Bd not in _T(kp)
  assert Gt(b)==[]
  ck={Af:b,I9:_ST,DY:f'tu-{bk}',_d:DF+IV,Ck:B0(_I(bk),True)}
  assert E8(V,ck)is None
  pp=EB([str(ROOT/Dr/_q),FD,V],env=Ah(_TMP,PWD=_ST),cwd=_ST,inp=D(ck),timeout=10,check=False)
  assert pp.returncode==0
  pi={**ck,D7:_n()}
  assert MI(_TMP,D(pi),host=V)==_f
  assert KX({Ak:DG,'args':B0(_I(bk),True)})==(True,'',False)
  assert GO(IV,B0(_I(bk),True),server_hint=DH)==(True,'',False)
 H(at,0,'go',*BK(1,DG,B0(_I(''),True),'c-kwb',_n(),I));Hi(b,kb,_TMP,E6)
 assert _M(b).get(AB)is not True
 a8=_O();cb,a1=_G(a8);cr=Ep({G:True,K:_9,Ga:True,B:None},Z());H(a1,0,'mint',*_X(1,P(),'kbj',cr,I));ci=B8(Aq(a8,cb,_TMP))
 assert ci.has_contradictory_onboard is True
 assert ci.corrupt_or_gapped is True
 assert ci.failed_attempts==[]
 Hi(a8,cb,_TMP,Df);JN(a8,cb,P(),'kaQ');ch=_TMP/'comp_notice_home';Eo(ch);c9=BP(ch)/'session-comp_1.json';JU(c9,lambda _:{L:C,B:F,Cm:MW,B4:D8,BY:2},home_path=c9)
 assert Iz(MW,conversation_id='comp.1')is True
 assert Iz(MW,conversation_id='comp+1')is True
 assert LE('comp.1',MW,C)is False
 assert LQ(Cw('comp.1'))=={}
 Eo(_ST)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]'in Az(_TMP/Ir)
 for b1,bm in((BW,B0(_I(None))),(A7,{Cz:True,HC:_I(None)})):
  dm=E4(V,{Af:b,I9:_ST,_d:b1,Ck:bm},AS(b))
  assert MO(dm)
 MN(b,kb,EG,B0(_I(None),True));JN(b,kb,{Cz:True,HC:D(_I(None))});se={Af:b,E1:'sub-agent-1',I9:_ST,_d:Cs,Ck:{E3:'ok',B:T}}
 assert E8(V,se)is None
 og={Af:b,I9:_ST,DY:'kz',_d:DZ,Ck:At(C8)};EB([str(ROOT/Dr/_q),FD,Ee],env=Ah(_TMP,PWD=_ST),cwd=_ST,inp=D(og),timeout=10,check=True)
 assert MI(_TMP,D({**og,D7:_n()}),host=Ee)==_f
 f=_O();ad,ab=EW(f,d);H(ab,0,'pak',*_E(1,'zbl','kdM',I));Fq(ad,f,'zbl');N(ab,*_X(3,Dm(),'kdN',cr,j),*_E(5,'zP','kf7',an));c5=[]
 assert ES(ad,f,posts=c5)==_L
 assert c5==[]
 assert Mj(f)[AC]is True
 c4=DP(f,MS,d);X(c4,f,'tch',Eq(f,'tch',Dm(),cr,I),Y('kaz','tch','zaB',f,j),cwd=_TMP,ts=d)
 assert Ap(c4,f,posts=c5)==_L
 assert c5==[]
 assert Ar(f)[AC]is True
 k=_O();rb,a9=EW(k,d);br=[DJ(0,'two'),Cu(1,_B(Ad,Du(O('zb3')),'kfM'),_B(Ad,Du(O('zb4')),'rc-2')),Cv(2,I)];N(a9,*br,_P(3,'',None,Ez));pr=Fq(rb,k,'zb3');ae=a9.with_name('transcript.rot.jsonl');N(ae,*br,_P(3,'',None,Ez));FQ(ae,a9)
 assert ES(rb,k)==_L
 Ay(a9,H7((D(r)for r in(*br,Cv(3,j))))+Dx);a2=Fq(rb,k,'zb4');ph=AG(_TMP/'pop_home');Eo(ph);pu=AG(BP(ph))
 for ip in range(1100):A8(pu/f'session-pad-{ip:04d}.json','{}')
 al=pu/'session-pop_1.json';JU(al,lambda _:{L:C,B:F,Cm:'pop_1',B4:D8,BY:2},home_path=al)
 assert Iz('pop_1',conversation_id='pop.1')is True
 assert LE('pop.1','pop_1',C)is True
 Eo(_ST)
def test_agy_pretool_receipts():
 c=_TMP;mp=_MP;Fr(c,mp);_,l,d,h,cq=_i(60,45,25,10);b6=_O();na=c/Is/IG/b6;MP(b6,na,P(),'kcG');JN(b6,na,P(),'kcH');cy=Fs(b6,na,{B:T,_o:'ok'},'kcI');F6(cy);Am(Aq(b6,na,c),c,b6,Df);k=_O();AX(c,k,l);sp=AH(k,'kA',A7,{Cz:True,EJ:Hx,IO:C},AI(A9()));AR(_q,sp,c,Ah(c,PWD=str(c)));pr=AR(CS,sp,c,Ah(c,PWD=str(c),UNITARES_HOOK_DEBUG='1'))
 assert pr.stdout==''
 assert 'subagent_onboard_not_cached'in Az(BP(c)/'hook-skips.log')
 assert EU(c,k)[L]==C
 assert GV(k,c,Cs,{E3:'s',B:T})is None
 assert GV(k,c,AL,{_o:'s',B:T})is None
 assert GV(k,c,DZ,At(KR,{E3:'s',B:T}))is None
 assert GV(k,c,BW,_I(T))is None
 IM(V,k,c,AL,{B:T,K:C});IM(V,k,c,AL,{B:T,FI:'tok-bad'});IM(V,k,c,A7,_I(T));IM(V,k,c,Cs,{E3:'s',B:'c-r'})
 assert Au(AS(k),T)==_9
 DC(DT,AK,BH,str(c),BE,k,Ah(c))
 assert Au(AS(k),T)is None
 DC(Fg,AK,BH,str(c),BE,k,Fw,D(D0(k,extra=Ab(k))),Ah(c));IM(V,k,c,Cs,{E3:'s',B:T})
def test_agy_pretool_receipts_2():
 c=_TMP;mp=_MP;Fr(c,mp);_,l,d,h,cq=_i(60,45,25,10);import identity_sidecar as cx;cf=Ep(Z(),_I(T))
 assert Hc(D(cf))==(None,True)
 assert AT(D(cf))is None
 us=_O();ut=ER(c,us,Cp,l);X(ut,us,'uas',Eq(us,'uas',Dm(),cf,d),Y('ker','uas','zbt',us,h),cwd=c,ts=l);GR(ut,us,c)
 assert Ar(c,us)[AC]is True
 c4=_O();ct=ER(c,c4,ED,l);X(ct,c4,'uat',KZ(d,{_Z:'custom_tool_call',Ey:'kff',Ak:Cx,'input':D(_I(T))}),Al('p'*(lX+4096),'message',d),KZ(h,{_Z:'custom_tool_call_output',Ey:'kff',Ha:D({Cy:True,K:_9,B:T})}),Y('kes','uat','zbu',c4,cq),cwd=c,ts=l);GR(ct,c4,c);c3=Ar(c,c4)
 assert c3[AC]is True
 assert c3[LW]=={}
 ds=_O();x=ER(c,ds,G6,l);X(x,ds,'uau',Y('ket','uau','zcg',ds,d),cwd=c,ts=l);cg=to._recompute_prefix_shas_for_rewinds;D2(mp,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{x.stat().st_size}' for o in offsets if o>0})
 try:
  assert Ap(x,ds,c,sender=bds)==BT
 finally:D2(mp,to,HH,cg)
 assert Ar(c,ds)[Hs].startswith('partial:0::')
 N(x,_e('uaw',h),Y('keu','uaw','zch',ds,cq));dp=ET(x,ds,c,'zcg','zch')
 assert len(Ar(c,ds)[Hs])==32
 memo_reads=0;ai=to._read_range
 def _counting_rr(a,b,c):nonlocal memo_reads;memo_reads+=1;return ai(a,b,c)
 D2(mp,to,'_read_range',_counting_rr)
 try:
  IK(mp,HZ)
  assert Ap(x,ds,c)==EF
  f6=memo_reads;memo_reads=0
  assert Ap(x,ds,c)==EF
  assert memo_reads<=3
  assert f6<=4
 finally:D2(mp,to,'_read_range',ai);IK(mp,'on')
 assert to._PREFIX_SHA_MEMO=={}
 bp=c/'big65m.bin';c1=b'a'*1048576
 with bp.open('wb')as cw:
  for i8 in range(65):cw.write(b'M'*1048576 if i8==32 else c1)
 chmod(bp,384)
 try:
  sm=LM(str(bp),bp.stat().st_size)
  with bp.open('r+b')as bo:bo.seek((1<<25)+123);bo.write(b'Z')
  cn=LM(str(bp),bp.stat().st_size)
  assert len(sm)==32
  assert len(cn)==32
  assert sm!=cn
 finally:bp.unlink(missing_ok=True)
 ns=_O();n9,nt=FT(c,mp,ns,None,Ab(ns));b7=AP;H(nt,0,'p9',A4(1,O('zbN')),_P(2,b7));Fq(n9,ns,c,'zbN');H(nt,3,'p9',A4(4,O('zbN')),_P(5,b7));Fq(n9,ns,c,'zbN');nr=nt.with_name('transcript.nid.rot');Ay(nr,Az(nt));FQ(nr,nt)
 assert ES(n9,ns,c)==_L
 b8=_O();pb,pt=FT(c,mp,b8,None,Ab(b8));H(pt,0,'p',A4(1,O('zcq'),'kc9'),_P(2,b7));_,cz=Aj(pb,b8);Ay(pt,H7((D(r)for r in(DJ(0,'p'),A4(1,O('zci'),'kc9'),_P(2,b7))))+Dx);pi,_=Aj(pb,b8,{Fe:pt.stat().st_ino,Fd:pt.stat().st_dev,BU:1,E0:cz[E0]});BQ(pi,'zci')
 for bs in({Fx:True,BL:A9()},En(_9,T),{**En(_9,T),_h:True},Ep({K:_9,Ax:True},{B:T,Ax:True})):
  assert Fz(bs)is None
 ce=_O();j=Ah(c,PWD=str(c));be=AH(ce,'kag',A7,D5(None),AI(A9()));Bb(be,c,j)
 for bx in(BW,Cx):AR(CS,{Af:ce,_d:bx,Ck:_I(T),D7:AI(AJ(_9,T))},c,j)
 assert not Fl(c,ce).exists()
 cs=_O();DC(Fg,AK,BH,str(c),BE,cs,Fw,D(D0(cs,host_session_id=cs,last_checkin_ts=1000000000)),j);DC(HU,BH,str(c),BE,cs,HR,'a.py',j);bv=AH(cs,'kaR',A7,D5(),AI(A9()));Bb(bv,c,j);co=DQ(cs,AL,B0({B:T,_o:'sub'},True),'kR');AR(_q,co,c,j);AR(EL,{**co,D7:AI({G:True})},c,j)
 assert HB(c,cs,j)[Fc]==1
 assert EU(c,cs)[Ed]==1000000000
 DC(Fg,AK,BH,str(c),BE,'s.1',Fw,D(D0('s.1',host_session_id='s.1')),j)
 assert Av(Fg,AK,BH,str(c),BE,'s+1',Fw,D(D0('s+1',_9,T,**Ab('s+1'))),j).returncode==4
 assert EU(c,'s.1')[L]==C
 ps=_O();b4=ER(c,ps,Ku,l);X(b4,ps,Kn,Eq(ps,Kn,P(),Z(),d),Y('cp3',Kn,'zcP',ps,h),cwd=c,ts=l);D2(mp,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{b4.stat().st_size}' for o in offsets if o>0})
 try:
  assert Ap(b4,ps,c,sender=bds)==BT
 finally:D2(mp,to,HH,cg)
 Ay(b4,H7((D(r)for r in(*FU(ps,Kn,c,l),Eq(ps,Kn,P(),A9(),d),Y('cp3',Kn,'zcP',ps,h))))+Dx);GR(b4,ps,c)
 assert Ar(c,ps)[AC]is True
 d5=_O();dt=ER(c,d5,MS,l);X(dt,d5,'tdo',Y('cdo','tdo','zcl',d5,d),cwd=c,ts=l);IK(mp,HZ)
 assert Ap(dt,d5,c,deadline=D9()-1.0)==EF
 assert GK(Ai(c,d5,V)).is_file()
 IK(mp,'on');GR(dt,d5,c);b9=_O();a7,bz=GN(c,mp,b9);b1=f'{BN}{d}{DL}{d}\n\n{G0}{a7}/.system_generated/steps/2/output.txt.';H(bz,0,'sp',*_X(1,P(),'kcJ',b1,d));si=B8(Aq(b9,a7,c))
 assert si.corrupt_or_gapped is True
 assert si.failed_attempts==[]
 MP(b9,a7,P(),'kcJ');JN(b9,a7,P(),'kcK')
 assert Fz({**A9(),_h:False})==(T,_9)
 for rs in({**A9(),HL:True},{**A9(),'rebound':False},{**A9(),_U:HP},{**A9(),'unbound_reason':{'code':'x'}},{**A9(),Ly:{LV:'x'}},{**A9(),_h:True}):
  assert Fz(rs)is None
 for c5 in('pytest /tmp/test_scratch.py -q','pytest /private/tmp/sub/test_s.py::test_x','pytest /var/folders/ab/cd/T/test_s.py','pytest --rootdir=/tmp tests/test_a.py','pytest --confcutdir /private/tmp tests/test_a.py','pytest -c /tmp/pytest.ini tests/test_a.py','pytest -o testpaths=/tmp','PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py','pytest -- /tmp/test_scratch.py','pytest ../../tmp/test_scratch.py'):
  assert FV(c5,c,M1,slot='sQ')[_l]==_f
 for cp in({FI:'tok-sub',_o:'s'},{K:_9,_o:'s'},{E1:'sub-label',_o:'s'},B0({FI:'tok-sub',_o:'s'},True)):bq={Af:cs,E1:'sub-h',DY:f'tu-r64-{hash(str(cp)) & 65535}',_d:AL,Ck:cp};AR(_q,bq,c,j);AR(EL,{**bq,D7:AI({G:True,K:_9})},c,j)
 assert HB(c,cs,j)[Fc]==1
 assert EU(c,cs)[Ed]==1000000000
 ms=_O();mt=ER(c,ms,'h.jsonl',l);X(mt,ms,'tmm',H5(ms,'tmm',_I(),AJ(_9,T),d),Y('cmm','tmm','zcm',ms,h),cwd=S,ts=l);GR(mt,ms,c)
 assert Ar(c,ms)[AC]is True
 a0=_O();ab,at=FT(c,mp,a0,l,Ab(a0));H(at,0,'mm',*BK(1,IT,_I(),'ab1',D(AJ(_9,T)),d),*_E(3,'zcr','ab2',h))
 assert ES(ab,a0,c)==_L
 assert G7(Ai(c,a0,B6))[AC]is True
 ss=_O();cm=ER(c,ss,'i.jsonl',l,Ab(ss))
 assert EO(ss,T,_9)is True
 X(cm,ss,'tsh',GS(ss,'tsh',_I(T),{**En(_9,T),EY:CJ},d),H5(ss,'tsh',_I(T),AJ(_9,T),d),Y('csh','tsh','zcE',ss,h),cwd=S,ts=l)
 assert DA(Fn(cm,ss,c))==[BX('zcE')]
 lp=J0(IC(ss,home=c))
 assert lp.is_file()
 li=lp.stat().st_ino;DC(DT,AK,BH,str(c),BE,ss,j)
 assert sl.load_subagent_proof_csid_shas(ss,home=c)==set()
 assert lp.is_file()
 assert lp.stat().st_ino==li
 b2=_O();bt=ER(c,b2,'j.jsonl',l);D2(mp,to,Ia,4096)
 try:
  X(bt,b2,'tb1',*(Al('p'*3500)for _ in range(5)),Y('cb1','tb1','zcS',b2,d),cwd=S,ts=l)
  assert DA(Fn(bt,b2,c))==[BX('zcS')]
  cb=Ar(c,b2)
  assert len(cb[Jl])>=4
  N(bt,_e('tb2',h),Y('cb2','tb2','zcT',b2,h))
  assert Ap(bt,b2,c,deadline=D9()-1.0)==G3
  cd=Ar(c,b2)
  assert cd.get(GX)==1
  assert Ap(bt,b2,c,deadline=D9()-1.0)==G3
  assert Ar(c,b2).get(GX)==2
  assert DA(Fn(bt,b2,c))==[BX('zcT')]
  assert GX not in Ar(c,b2)
  N(bt,_e('tb3',h),*(Al('q'*3500)for _ in range(18)),Y('cb3','tb3','zcU',b2,h))
  assert DA(Fn(bt,b2,c))==[BX('zcU')]
  N(bt,_e('tb4',h),Y('cb4','tb4','zcV',b2,h))
  for _ in range(18):
   assert Ap(bt,b2,c,deadline=D9()-1.0)==G3
  assert Ar(c,b2).get(GX)==18
  with bt.open('r+b')as cv:cv.seek(68000);cv.write(b'Z')
  with bt.open('rb')as cl:
   sr=os.fstat(cl.fileno());cr=Ar(c,b2)
   assert to._verify_cursor_prefix(cl.fileno(),sr,cr[BU],cr[Hs],prev_blocks_raw=cr.get(Jl),next_block_raw=cr.get(GX,0),prev_head_sha=str(cr.get('prefix_verify_head_sha')or''),prev_dirty_raw=cr.get('prefix_verify_dirty_before',0),prev_mtime_ns=cr.get('prefix_verify_mtime_ns'),prev_ctime_ns=cr.get('prefix_verify_ctime_ns'),prev_fsize=cr.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:D2(mp,to,Ia,1<<26)
 for tc in('./scripts/dev/test-cache.sh -- --collect-only','./scripts/dev/test-cache.sh --quick -- --collect-only tests/','./scripts/dev/test-cache.sh -- --rootdir=/tmp','./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini','./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py','./scripts/dev/test-cache.sh -- --client-secret secret_test.py','pytest -- --client-secret secret_test.py'):
  assert FV(tc,c,S,Cn,'2','sZ')[_l]==_f
 assert FV('./scripts/dev/test-cache.sh -- -k a -m b',c,S,G9,apply_ledger=False)['_scope_keys']!=FV('./scripts/dev/test-cache.sh -- -k b -m a',c,S,G9,apply_ledger=False)['_scope_keys']
 for bc in({G:True,K:_9,B:T,Cl:DI,Ax:False,EY:{G5:False,Eh:F1}},{G:True,K:_9,B:T,Ax:True,_h:True}):
  assert Hc(D(bc))==(None,True)
  assert AT(D(bc))is None
 de=DQ(cs,AL,{_o:'ok'},'kS');AR(_q,de,c,j);AR(EL,{**de,D7:{BL:AI({G:True,K:_9,B:T})}},c,j)
 assert HB(c,cs,j)[Fc]==1
 lr='sample.123';DC(Fg,AK,BH,str(c),BE,lr,Fw,D(D0(lr)),j);le=DQ(lr,Cx,_I(T),'kB');AR(_q,le,c,j);AR(CS,{**le,D7:AI(AJ(C,T))},c,j)
 assert EU(c,'sample_123')[B]==T
 assert EU(c,'sample_123')[BM]==lr
 DC(Fg,AK,BH,str(c),BE,MT,Fw,D(D0(MT)),j)
 assert Av(Fg,AK,BH,str(c),BE,MT,Fw,D(D0(MT,_9,T,**Ab('sample.1'))),j).returncode==4
 for np in(B,FI,K,E1):
  DC(HU,BH,str(c),BE,cs,HR,'n.py',j);ne=DQ(cs,AL,{_o:'ok',np:None if np==E1 else ''},f'tu-null-{np}');AR(_q,ne,c,j);AR(EL,{**ne,D7:AI({G:True})},c,j)
  assert HB(c,cs,j)[Fc]==0
 im,i7=FT(c,mp,_O(KM),l,Ab(_O(KM)));H(i7,0,'im',*BR(1,{Dl:True,B:F},'im1',D(En(C,T)),d));Hi(_O(KM),im,c,Df);uc=_O('cccccccc');cc='agent-cccccccc-333';b5=_O();st=ER(c,b5,'k.jsonl',l,Ab(b5))
 assert EO(b5,T,_9)
 assert EO(b5,cc,uc)
 X(st,b5,'tsc',H5(b5,'tsc',_I(T),AJ(uc,cc),d),Y('csc','tsc','zcn',b5,h),cwd=S,ts=l);GR(st,b5,c)
 assert Ar(c,b5)[AC]is True
 es=_O();bw,b3=FT(c,mp,es,l,Ab(es));H(b3,0,'ec',A4(1,O('zcs'),'ec1'),{**Cv(2,d,DE,code=1),FL:0})
 assert ES(bw,es,c)==_L
 gs=_O();gt=ER(c,gs,'l.jsonl',l);D2(mp,to,Ia,4096)
 try:
  X(gt,gs,'tg1',*(Al('g'*3500)for _ in range(5)),Y('cg1','tg1','gr1',gs,d),cwd=S,ts=l)
  assert DA(Fn(gt,gs,c))==[BX('gr1')]
  nb=len(Ar(c,gs)[Jl])
  for gi in range(nb):
   N(gt,_e(f'tg-{gi}',ts=h),Y(f'cg-{gi}',f'tg-{gi}',f'gr_a{gi}',gs,h));rg=Ap(gt,gs,c,deadline=D9()-1.0)
   assert rg==(G3 if gi<nb-1 else _L)
  assert GX not in Ar(c,gs)
  assert len(Fn(gt,gs,c))==nb
  F4(c,gs,h,_9,T)
  assert H1(H0(gs,gt),gs,V,c,None,_9,T,deadline=D9()-1.0)==G3
  ci=Ar(c,gs)
  assert ci[MB]==[]
  assert ci['awaiting_post_rebind_turn']is True
  rs=_O();rt=ER(c,rs,'m.jsonl',l);bu=D(Eq(rs,'uax',P(),D(A9()),d))+Dx;X(rt,rs,'uax',*(Al('m'*4000)for _ in range(17)),Al('x'*700),Al('n'*12000),Y('kf8','uax','zcG',rs,d),cwd=S,ts=l)
  assert DA(Fn(rt,rs,c))==[BX('zcG')]
  N(rt,_e('uah',h))
  for _ in range(18):
   assert Ap(rt,rs,c,deadline=D9()-1.0)==G3
  ah=rt.read_bytes();bj=bu.encode(FG);an=ah.find(b'xxxxxxxxxx',65536);a3=ah.rfind(b'\n',0,an)+1;ax=ah.find(b'\n',an)+1
  assert 65536<=a3
  assert ax<=73728
  assert ax-a3>len(bj)+20
  aj=bj[:-1]+b' '*(ax-a3-len(bj))+b'\n'
  assert len(aj)==ax-a3
  rt.write_bytes(ah[:a3]+aj+ah[ax:]);N(rt,_e('uay',h),Y('kfg','uay','zbL',rs,h))
  while Ar(c,rs).get(GX,0)>0:
   assert Ap(rt,rs,c,deadline=D9()-1.0)in(G3,_L)
  assert Fn(rt,rs,c,_L)==[]
  assert Ar(c,rs)[AC]is True
 finally:D2(mp,to,Ia,1<<26)
 DC(Fg,AK,BH,str(c),BE,Mc,Fw,D(D0('alpha_1',host_session_id=Mc)),j);ad=[]
 for bn in(False,True):
  b0=ID(server_url=Dd,agent_name='x',model_type=V,workspace=c,slot='alpha+1',force_new=bn,post_json=lambda*_a:(ad.append(1),{BL:A9()})[1])
  assert b0[_U]==FY
  assert ad==[]
 assert EU(c,'alpha_1')[L]==C
 assert EU(c,'alpha_1')[BM]==Mc
 ms=_O();mb,mt=GN(c,mp,ms);H(mt,0,'m',*_X(1,P(),'mc1',D({G:True,L:_9,Ax:True}),d));mi=B8(_J(ms,mb))
 assert mi.corrupt_or_gapped is True
 assert mi.failed_attempts==[]
 Hi(ms,mb,c,Df);DC(HU,BH,str(c),BE,cs,HR,'arr.py',j);ae=DQ(cs,AL,{_o:'ok'},'kC');AR(_q,ae,c,j);AR(EL,{**ae,D7:D([{_Z:AV,AV:D({G:True,K:_9})}])},c,j)
 assert HB(c,cs,j)[Fc]==1
 for af in('pytest @args.txt','./scripts/dev/test-cache.sh -- @args.txt','pytest -- @args.txt','pytest -k @args.txt tests/test_ok.py','pytest tests/ --cov-fail-under=85; > /dev/null','> /dev/null; pytest tests/test_ok.py'):
  assert FV(af,c)[_l]==_f
 ap='sidecar.r68';DC(Fg,AK,BH,str(c),BE,ap,Fw,D(D0(Ij,host_session_id=ap,bound_at=l,cache_bound_at=l)),j);ak=cx.IdentitySidecar(server_url=Dd,workspace=c,agent_name='sc-ag',model_type=V,default_slot=ap)
 assert ak.update_cache_from_identity_response(ap,{G:True,L:C,B:F})==Bl
 ay=EU(c,Ij)
 assert ay[BM]==ap
 assert ay[FA]==l
 assert ay[Do]==l
 assert ak.update_cache_from_identity_response(ap,{G:True,L:C,B:T})==Bl
 a2=EU(c,Ij)
 assert a2[BM]==ap
 assert a2[B]==T
 assert a2[FA]!=l
 DC(HU,BH,str(c),BE,cs,HR,'u_own.py',j);uo=DQ(cs,AL,{K:C,_o:'ok'},'ks');AR(_q,uo,c,j);AR(EL,{**uo,D7:AI({G:True})},c,j)
 assert HB(c,cs,j)[Fc]==0
 DC(HU,BH,str(c),BE,cs,HR,'u_sub.py',j);us={Af:cs,E1:'sub-own',DY:'ke',_d:AL,Ck:{K:C,_o:'sub'}};AR(_q,us,c,j);AR(EL,{**us,D7:AI({G:True})},c,j)
 assert HB(c,cs,j)[Fc]==1
 aa={B:F,BL:A9()}
 assert Fz(aa)is None
 assert Hc(D(aa))==(None,True)
 bf=Ep({K:_9,Ax:False},A9())
 assert Hc(D(bf))==(None,True)
 assert AT(D(bf))is None
 bk=_O();cu,c6=FT(c,mp,bk,l,Ab(bk));H(c6,0,'u',A4(1,O('zcH'),'ns1'),_P(2,'Command exited with code 0.\n1 passed in 0.1s\n'),A4(3,O('zbY'),'bs1'),_P(4,f'{G0}{cu}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\n{BC}1 passed in 0.1s\n'))
 assert ES(cu,bk,c)==_L
 az=_O();ca,ch=FT(c,mp,az,l,Ab(az));H(ch,0,'pt',*_X(1,P(),'kdO',D(Z()),d))
 assert ES(ca,az,c)==_L
 assert ES(ca,az,c)==_L
 N(ch,A4(3,O('z7'),'kda'),_P(4,f'Completed At: {h}\n{BC}1 passed in 0.1s\n'))
 assert DA(Fo(ca,az,c))==[BX('z7')]
 a9=_O();cj,ck=FT(c,mp,a9,None,Ab(a9));H(ck,0,'same',A4(1,O('zb2'),'kcx'),_P(2,AP))
 assert DA(Fo(cj,a9,c))==[BX('zb2')]
 H(ck,3,'same',A4(4,O('zb2'),'kcx'),_P(5,AP))
 assert DA(Fo(cj,a9,c))==[BX('zb2')]
 assert ak.update_cache_from_identity_response(ap,{G:True,L:C,B:['bad']})==JQ
 assert ak.update_cache_from_identity_response(ap,{G:True,L:C,B:'   '})==Bl
 assert EU(c,Ij)[B]==T
 for ac in({Ax:False,_h:True,BL:A9()},{Cl:_h,BL:A9()}):
  assert Fz(ac)is None
  assert Hc(D(ac))==(None,True)
  assert AT(D(ac))is None
 DV(mp,Dy);ao=c/'xdg69';IL(mp,If,str(ao));a4=ao/KI/Gi;bg=c/CD/'cirwel'/Gi;AG(a4.parent);AG(bg.parent);Ay(a4,'UNITARES_OPERATOR_TOKEN=\n');Ay(bg,'UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n')
 assert Ff(c)==''
 Ay(a4,'OTHER_KEY=1\n')
 assert Ff(c)=='legacy-stale-tok'
 IL(mp,Dy,GG);aw=_O();c0,c2=FT(c,mp,aw,l,Ab(aw));AD(aw,'kbx',last_step=1);H(c2,0,'rb',Cu(1,_B(IT,_I()),_B(An,{_o:'x'},'kbx')),_P(2,D({G:True,L:C,Cy:True}),d),_P(3,D(_n()),h));Hi(aw,c0,c,'committed')
 assert EU(c,aw).get(AB)is True
 assert EU(c,aw).get(Dz)==Ea
 for bl in(B6,Ee,V):
  br=B7 if bl==B6 else DZ;a8=JG(bl,cs,c,br,{_d:GI,E1:'self-ag',DX:{Gw:JR,E1:KP}})
  assert a8 is None or a8.get(EC)!=_v
  assert not isinstance(a8,dict)or a8.get(AO,{}).get(BB)!=_v
  a6=JG(bl,cs,c,br,{_d:'knowledge',E1:'self-ag',DX:{Gw:'search',E1:KP}})
  assert a6 is None or a6.get(EC)!=_v
  assert not isinstance(a6,dict)or a6.get(AO,{}).get(BB)!=_v
 by=GV(cs,c,DZ,{_d:DD,E1:'self-ag',DX:{_o:'x',E1:KP}})
 assert by[AO][BB]==_v
def test_agy_pretool_receipts_3():
 c=_TMP;mp=_MP;Fr(c,mp);_,l,d,h,cq=_i(60,45,25,10);au=_O();a1=AS(au)
 for bd in range(64):
  assert EO(au,f'csid-sub-{bd}',_O(f'{bd:08x}'))
 bi=IC(au,home=c);al=EX(Az(bi))
 for bm in al['entries'].values():bm['ts']-=3600.0
 Ay(bi,D(al)+Dx)
 assert Au(a1,'csid-sub-0')==_O(f'{0:08x}')
 assert EO(au,'csid-sub-64',_O(f'{64:08x}'))
 assert Au(a1,'csid-sub-0')==_O(f'{0:08x}')
 assert Au(a1,'csid-sub-1')is None
 bb=_O()
 assert EO(bb,'csid-old',_9)
 ar=IC(bb,home=c);bh=J0(ar);av=Ej()-90000.0;am=EX(Az(ar))
 for rv in am['entries'].values():rv['ts']=av
 Ay(ar,D(am)+Dx);utime(ar,(av,av));utime(bh,(av,av))
 assert EO(au,'csid-sub-65',_O(f'{65:08x}'))
 assert not ar.exists()
 assert bh.exists()
 aq=Ai(c,'r69-lck-keep',V);a5=Gs(aq);AG(aq.parent);Ay(aq,'{}');Ay(a5,'');ag=Ej()-(hv+3600.0);utime(aq,(ag,ag));utime(a5,(ag,ag));GJ(aq.parent)
 assert not aq.exists()
 assert a5.exists()
def test_live_slot_subagent():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I
 assert Fz({Ag:[BJ({G:True,K:_9,B:T,Ax:True,HF:Lj})]})==(T,_9)
 for bq,(d5,ah)in enumerate([(IF,True),(Lm,True),(EH,False),(HO,False),(None,False)]):
  ms=W(f'r70-mint-{bq}');_R(ms,b);mu=_O(f'f700000{bq}');mc=f'agent-r70-{bq}';en=P(C)if d5 is None else P(C,d5);d4={Af:ms,DY:f'tu-r70-{bq}',_d:A7,Ck:en,D7:{Ag:[BJ({G:True,K:mu,B:mc,Ax:True,HF:Lj})]}}
  assert AR(_q,d4,_TMP,M,V,False).returncode==0
  assert AR(CS,d4,_TMP,M,V,False).returncode==0
  assert _M(ms)[L]==C
  assert _M(ms)[B]==F
  eh=GV(ms,Cs,{B:mc,E3:'ok'})
  assert eh is None
  eo=sl.load_subagent_proof_csid_map(ms,home=_TMP)
  assert(KC(mc)in eo)==ah
 dw=_z
 for d0,ad in enumerate([{F9:{G:True,L:C,B:F,Ax:True},Ag:[BJ({G:True,L:C,B:T,Ax:True})]},{Ag:[BJ({G:True,L:C,B:F,Ax:True}),BJ({G:False,FO:'boom'})]}]):
  d1={Af:dw,DY:f'tu-mr-{d0}',_d:A7,Ck:P(),D7:ad};Bb(d1,_TMP,M,V,False)
  assert not Ao(dw).exists()
 dj=Cq();_R(dj,b);cy=AH(dj,'kT',Cx,{B:F},{Ag:[BJ({G:True,Cy:True,L:C,B:T})]});Bb(cy,_TMP,M,V,False)
 assert _M(dj)[B]==F
 bi=A2;_R(bi,b)
 assert EO(bi,T,_9)
 dz=IC(bi,home=_TMP);fu=iG(str(J0(dz)),hT|h0,384)
 try:
  I.flock(fu,I.LOCK_EX|I.LOCK_NB)
  assert Au(AS(bi),T)is None
  ae=Av(DT,AK,BH,_ST,BE,bi,M)
  assert ae.returncode==1
 finally:I.flock(fu,I.LOCK_UN);hP(fu)
 ek=Av(DT,AK,BH,_ST,BE,bi,M)
 assert ek.returncode==0
 assert Au(AS(bi),T)is None
 bh=AN;du,el=EW(bh,b);Iy(bh,call_id='kL',tool=DD,csid=F);H(el,'turn',*AU(2,{},'kL',_n(),l),*_E(4,'zbH','ker',t2))
 assert FB(_J(bh,du),bh)!=FR
 assert _M(bh).get(AB)is not True
 am=Fo(du,bh);Aw(am,'zbH');ac=LJ+'verbose log line\n'*1400+LI
 for ef in('0','1'):
  cs=_y(O('amb'),S,ac,ef,'s6')
  assert cs[Dc]==Ho
  assert cs[_l]==_f
 af=_Q(W(Il),Cp,b);N(af,*FU(W(Il),'uaf'),Y('kev','uaf','zb7',W(Il),l,ac));ag=[]
 assert Ap(af,W(Il),posts=ag)==E5
 assert ag==[]
def test_live_slot_subagent_2():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I;aa=B3;ee,dq=_D(aa,b);c9=dq.parent.parent/FN/'99'/FK;AG(c9.parent);Ay(c9,BC+(LJ+'pad line\n'*6000+LI));al=f'{BN}{t3}{DL}{t3}\n{G0}{c9}.\n{BC}1 passed in 0.10s\n';H(dq,'go',A4(2,O('zct'),'kga'),_P(3,al,t3));ab=[]
 assert ES(ee,aa,posts=ab)==E5
 assert ab==[]
 aj=f'agent-{C[:12]}-keyedtag234567892345'
 for ay,cf in enumerate(['agent:/thread-r71',f'agent-{C[:12]}']):
  ks=W(f'r71-id-canon-{ay}');ai={G:True,L:C,B:aj,_h:True,Hu:'explicit_client_session_id_scoped',EY:CJ};d7={Af:ks,DY:f'tu-r71-k-{ay}',_d:BW,Ck:{B:cf,Dl:True},D7:{Ag:[BJ(ai)]}};Bb(d7,_TMP,M,V,False)
  assert _M(ks)[B]==aj
  kt=ER(_TMP,ks,f'r71_kc_{ay}.jsonl',b,csid=aj);N(kt,*FU(ks,'tk'),B2('ik',BW,{B:cf,Dl:True}),B1('ik',ai,l),Y('pk','tk',f'k_cdx_{ay}',ks,t2));Aw(D4(kt,ks,client_session_id=aj),f'k_cdx_{ay}');ka=_O(f'e710000{ay}');f3,gp=_G(ka);H(gp,'res',*BR(2,{B:cf,Dl:True},'kfq',ai,l),*_E(4,f'k_agy_{ay}','ck',t2))
  assert FB(_J(ka,f3),ka)==FR
  assert _M(ka)[B]==aj
  Aw(Fo(f3,ka,client_session_id=aj),f'k_agy_{ay}')
 c8=Dq;_R(c8,b);cx=AH(c8,'k10',Cx,{B:T},{Ag:[BJ({G:True,Cy:True,L:C,EY:{G5:False}})]});Bb(cx,_TMP,M,V,False)
 assert _M(c8)[B]==F
 ak=_y('pytest -s tests/test_ov.py',S,LA+'x\n'*100,'124','s9')
 assert ak[Dc]==Ho
 assert ak[_l]==_f
 assert Fz({Ag:[BJ({G:True,L:C,B:F,Ax:True,Eu:{L:_9,B:T}})]})is None
 dp={_d:D6,E1:'caller-ag',DX:{E1:KF,B:F}}
 assert G4(Kr,dp,DH)=={A5:D6,I0:F}
 assert AQ._agy_driver_onboard_call_meta(Cu(1,_B(B7,dp,'gb1')))[0][I0]==F
 co=W('a6')
 assert EO(co,T,_9)
 eg=IC(co,home=_TMP);da=iG(str(J0(eg)),hT|h0,384)
 try:
  I.flock(da,I.LOCK_EX|I.LOCK_NB);c4=AH(co,'kdb',Cx,{B:T},{Ag:[BJ({G:True,Cy:True,L:_9,B:T})]});Bb(c4,_TMP,M,V,False)
  assert not Ao(co).exists()
 finally:I.flock(da,I.LOCK_UN);hP(da)
def test_live_slot_subagent_3():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I;dv=W();cw=AH(dv,'kby',BW,{Ak:'peer'},{F9:{G:True,L:_9,B:T}});Bb(cw,_TMP,M,V,False)
 assert not Ao(dv).exists()
 df=W();_R(df,b);b9=AH(df,'kbz',BW,{K:C,Dl:True},{Ag:[BJ({G:True,L:C,_h:True})]});Bb(b9,_TMP,M,V,False)
 assert _M(df)[B]==F
 cp=_O();g0,g1=_G(cp);H(g1,'sub',*_X(2,D5(None),'sm1',A9(),l),*D1(4,{E1:'child'},'sb1',{G:True,Cy:True,Eu:{L:_9,B:T}},t2))
 assert FB(_J(cp,g0),cp)==E6
 assert not Ao(cp).exists()
 cz=to._compact_test_output_preserving_evidence(LA+'pad\n'*6000+'=== 1 passed in 0.1s ===\n')
 assert '__UNITARES_OUTPUT_PREFIX_OVERFLOW__'in cz
 assert _y('pytest tests/test_ov2.py',S,cz,'0','s7')[_l]==_f
 cr=W();_R(cr,b);bp=Ai(cr,V);AG(bp.parent);Ay(bp,'{}');db=iG(str(Gs(bp)),hT|h0,384)
 try:
  I.flock(db,I.LOCK_EX|I.LOCK_NB)
  assert Av(DT,AK,BH,_ST,BE,cr,M).returncode==1
 finally:I.flock(db,I.LOCK_UN);hP(db)
 assert Av(DT,AK,BH,_ST,BE,cr,M).returncode==0
 assert not bp.exists()
 br=W('aa');_R(br,b);cd=AH(br,'kbA',Cx,{B:T},{Ag:[BJ({Cy:True,K:C,E1:'Test_Agent','display_name':'TestAgent'})]});Bb(cd,_TMP,M,V,False)
 assert _M(br)[B]==T
 assert GV(br,Cs,{B:T,E3:'ok'})is None
def test_live_slot_subagent_4():
 B9();mb,b,l,t2,t3=_i(60,45,30,15);M=Ah();import fcntl as I;import socket as ln,tempfile as lZ,signal as J;import identity_sidecar as Cf
 assert _y(O('fl'),S,Cn,'1','sab')[Dc]=='failure'
 cv=W('ab');b3=AH(cv,'kbB',A7,P(),{Ag:[BJ({G:True,_U:'ok',Kj:{_U:GD,K:_9,B:T}})]});Bb(b3,_TMP,M,V,False)
 assert not Ao(cv).exists()
 ci=_O();gi,gt=_G(ci);H(gt,'par',Cu(2,_B(AM,D5(None),'kfh'),_B(AM,P(),'kfi')),_P(3,A9(),l),_P(4,Z(),l),*BR(5,D5(None),'kfj',{G:True,L:C,B:F,Ax:False,_h:True},t2))
 assert FB(_J(ci,gi),ci)==FR
 assert _M(ci)[L]==C
 assert Au(Cw(ci),F)is None
 aq=Ai('r73-prune-lk',V);AG(aq.parent);Ay(aq,'{}');ca=Ej()-(hv+3600.0);utime(aq,(ca,ca));dg=iG(str(Gs(aq)),hT|h0,384)
 try:
  I.flock(dg,I.LOCK_EX|I.LOCK_NB);GJ(aq.parent)
  assert aq.exists()
 finally:I.flock(dg,I.LOCK_UN);hP(dg)
 GJ(aq.parent)
 assert not aq.exists()
 cc=Ej()-(hv*2.0+3600.0);c1=Gs(aq);utime(c1,(cc,cc));GJ(aq.parent)
 assert not c1.exists()
 assert Gs(Ai('s-a',V))!=Gs(Ai('s-b',V))
 f=W('ac');dm=_Q(f,ED,b);fm=mb-EE(55);c=lambda i:(fm+EE(i*5)).strftime(B5);N(dm,DK(f,S),_e(),AY('kew',O('df_fix'),f,c(0),None),*(A1(f'df-{k}',O(f'df_o{k}'),f,c(k))for k in range(1,5)));ch=_m(f,dm)
 assert _S(ch,f,None,IH)==BT
 N(dm,*(A1(f'df-{k}',O('df_fix' if k==9 else f'df_o{k}'),f,c(k))for k in range(5,10)))
 assert _S(ch,f,None,IH)==BT
 a7=[];a5=[]
 assert _S(ch,f,a7)==AA
 assert len(a7)==8
 assert a7[0][Fb]==BD
 assert _S(ch,f,a5)==AA
 assert len(a5)==2
 assert a5[-1][Dp][AW]==approx(45.0)
 assert _S(ch,f,None,G1)==_L
 ar=W();cb=_Q(ar,G6,b);N(cb,DK(ar,S),_e(),*(A1(f'b10-{k}',O(f'b10_{k}'),ar,c(k))for k in range(10)));bn=_m(ar,cb)
 assert _S(bn,ar,None,IH)==BT
 cu=[];c6=[]
 assert _S(bn,ar,cu)==AA
 assert len(cu)==8
 assert _S(bn,ar,c6)==AA
 assert len(c6)==2
 bg=W();dk=_Q(bg,Ku,b);N(dk,DK(bg,S),_e(),A1('kex',O('zcI'),bg,c(1)));c2=Ai(bg,V);AG(c2.parent);di=iG(str(Gs(c2)),hT|h0,384)
 try:
  I.flock(di,I.LOCK_EX|I.LOCK_NB)
  assert _S(_m(bg,dk),bg,deadline=D9()+0.06)=='ledger_error'
 finally:I.flock(di,I.LOCK_UN);hP(di)
 assert '"lock_timeout_deferred"'in Az(Fi(_TMP)/CI)
 assert len(D4(dk,bg))==1
 cm=D({G:True,L:C,B:F,Ax:True,Eu:{L:_9}})
 assert Hc(cm)==(None,True)
 assert AT(cm,BZ)is None
 c0=D({'identity_context':{EY:{G5:False}},Ag:[BJ({G:True,L:C,B:T,_h:True})]});dr=pob(c0)
 assert dr is not None
 assert dr[GB]is True
 dx=AT(Gl(EX(c0)),Co)
 assert dx is not None
 assert dx[GB]is True
 b5=_O();gk,gm=_D(b5,b);Iy(b5,call_id='',tool=DD,turn_fp='old-tfp',last_step=2,csid=F);EV(1024)
 try:
  A8(gm,D({_Z:DR,'thinking':'x'*1500,HN:[_B(An,{_o:'hi'})]})+Dx+D({_Z:FM,_U:EM,Ag:f'Completed At: {t2}\n'+D(_n())})+Dx)
  assert FB(_J(b5,gk),b5)!=FR
  assert _M(b5).get(AB)is not True
 finally:EV()
 by=_O();f6,gf=_D(by,b);H(gf,'rot',*D1(2,{B:T},'kcj',{Cy:True,K:C},l),*_E(4,'z0','kdP',t2));cl=_J(by,f6)
 assert T in D(_T({**cl,Ae:_B(An,{_o:'ok'},'kcv')}))
 assert FB(cl,by)==FR
 assert _M(by)[B]==T
 be=_g(Aq(by,f6),by,B6,client_session_id=T)
 assert len(be)==1
 assert be[0][Af]==T
 au='r74-inj-race';Iy(au,call_id='c-old',tool=DD,csid=F);a0=J4(au);a8=Ej()-(h4+3600.0);bu=EX(Az(a0));bu[I7][0]['ts']=a8;Ay(a0,D(bu)+Dx);utime(a0,(a8,a8));bw=K6(a0)
 assert bw is not None
 try:
  assert Gt(au)==[]
  assert a0.exists()
  AQ._sweep_stale_agy_pretool_inject_files(a0.parent,now=Ej())
  assert a0.exists()
 finally:AQ._close_agy_pretool_lock_fd(bw)
 assert Gt(au)==[]
 assert not a0.exists()
 bb=W();bc=AH(bb,'kaS',DZ,{_d:Co,FI:'tok-r75',DX:{Ak:'RenamedAgent'}},{F9:{G:True,L:_9,B:T,_h:True}});Bb(bc,_TMP,M,V,False)
 assert _M(bb)[L]==_9
 assert _M(bb)[B]==T
 assert sb.unwrap_use_tool_arguments({_d:GI,E1:'caller-ag',DX:{Gw:JR,E1:KF}})==(GI,{Gw:JR,E1:KF})
 a6=W('ag')
 assert EO(a6,'csid-child-orig',_9)
 bd=AH(a6,'kbC',Cx,{B:'c-w'},{F9:{G:True,Cy:True,L:_9,B:'c-w'}});Bb(bd,_TMP,M,V,False)
 assert not Ao(a6).exists()
 bt=_O();gl,ge=_D(bt,b);H(ge,'sub',*_X(2,D5(None),'kdQ',A9(),l));dd=_T({**_J(bt,gl),Ae:_B(An,{B:T,_o:'child ok'},'kaF')})
 assert dd==BV
 ao=_O();fw,fp=_D(ao,b);em=DJ(1,'t1');ej,ed=_E(2,'zcj','kcL',l);N(fp,em,ej,ed)
 assert len(_g(Aq(ao,fw),ao,B6))==1
 ec=DJ(4,'t2');d9,eb=_E(5,'zck','kcM',t2);N(fp,ec,d9,eb)
 assert len(_g(Aq(ao,fw),ao,B6))==1
 bv=fp.parent/'transcript.jsonl.trim';Ay(bv,H7((D(x)for x in(ec,d9,eb)))+Dx);FQ(bv,fp)
 assert A6(Aq(ao,fw),ao,None,G1)==_L
 at=W();bo=_Q(at,MS,b);N(bo,DK(at,S),_e(),B2('key',Ei,F3+'tests/test_tdd_new.py\n+def test_x(): assert False'+Ek),B1('key',Fh),AY('kb3',O('tdd_new'),at,c(1),None),A1('kb4',O('tdd_new'),at,c(2)));b0=D4(bo,at)
 assert H6(b0)==[_j]
 assert '"edited_test_first_failure_red_step"'in Az(Fi(_TMP)/CI)
 a4=_O();g6,gc=_D(a4,b);H(gc,'tdd',*BK(2,KV,{'Path':f'{S}/tests/test_agy_tdd.py'},'kfk','Edited file.',l),*_E(4,'agy_tdd','kck',t2,Cn,code=1),*_E(6,'agy_tdd','kcl',t3));bz=_g(Aq(a4,g6),a4,B6)
 assert H6(bz)==[_j]
 Dj(Gh,M7)
 assert Ff()==M7
 DV(Gh)
 with lZ.TemporaryDirectory(dir='/tmp')as dt:
  chmod(dt,448);cq=Path(dt)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(str(cq));chmod(cq,438);lt.listen(1);Dj(Ge,str(cq))
  assert to.post_harness_outcome_detailed(Dd,'tok',{'x':1})==HV
  chmod(cq,384);lw=[]
  def _uds_srv():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}'not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    lw.append(c.decode(FG,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  d2=BF.Thread(target=_uds_srv,daemon=True);d2.start()
  try:
   assert to.post_harness_outcome_detailed('https://remote.example','narrow-tok',{'ok':1})=='ok'
   d2.join(2.0)
  finally:lt.close();DV(Ge)
  assert any(('X-Unitares-Operator: narrow-tok'in h for h in lw))
 lf=[];lY=to._recompute_prefix_shas_for_rewinds
 def _spy_rw(*a,**b):lf.append((b.get('deadline'),b.get('strict_deadline'),J.getitimer(J.ITIMER_REAL)[0]if hasattr(J,Jw)else 1.0));return lY(*a,**b)
 b1=W();ds=_Q(b1,'h.jsonl',b);N(ds,DK(b1,S),_e(),*(A1(f'rw-{k}',O(f'rw_{k}'),b1,c(k))for k in range(10)));Aa(to,HH,_spy_rw)
 if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,2.0)
 try:
  assert _S(_m(b1,ds),b1,None,IH)==BT
 finally:
  if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,0.0)
  Aa(to,HH,lY)
 assert len(lf)>=2
 assert lf[-1][0]is not None
 assert lf[-1][1]is True
 assert lf[-1][2]>0.0
 bs=W();_R(bs,b);ce=AH(bs,'kU',A7,D5(),AI(A9()));AR(_q,ce,M);DC(DT,AK,BH,_ST,BE,bs,M);AR(CS,ce,M)
 assert Au(AS(bs),T)is None
 ax=W();_R(ax,b)
 assert EO(ax,'csid-ch1',_9)
 cj=AH(ax,'kD',Cx,{B:KN},{Ag:[BJ({Cy:True,K:_9})]});Bb(cj,M)
 assert _M(ax)[L]==C
 assert Au(AS(ax),KN)==_9
 assert GV(ax,Cs,{B:KN,E3:'ok'})is None
 c5=_O();dh,de=_D(c5,b);H(de,'pag',*_X(2,D5(None),'kdR',Z(_9,'c-Q'),l),*D1(4,{B:'c-R'},'kdS',{Cy:True,K:_9},t2))
 assert _T({**_J(c5,dh),Ae:_B(An,{B:'c-R',_o:'ok'},'kd5')})==BV
 bj=_O();b4,dy=_D(bj,b);H(dy,'ten',*(ei for k in range(10)for ei in _E(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert A6(Aq(bj,b4),bj,None,IH)==BT
 dc=_g(Aq(bj,b4),bj,B6);c7=_g(Aq(bj,b4),bj,B6)
 assert len(dc)==8
 assert len(c7)==2
 aw=_O();gs,gb=_D(aw,b);H(gb,'pae',*BK(2,MH,{'TargetFile':f'{S}/tests/test_bg_wtf.py'},'kdT','Wrote.',l),Cu(4,_B(Ad,Du(O('bg_wtf')),'kdU')),_P(5,f'{BN}{t2}{DL}{t2}\n{Gr}{aw}/task-91.'),{Ba:6,_Z:Fu,Ag:f'{JS}{t2} sender={aw}/task-91{Ki}{aw}/task-91{H9}{Hb}{Cn}\n</SYSTEM_MESSAGE>'},*_E(7,'bg_wtf','kdV',t3))
 assert H6(_g(Aq(aw,gs),aw,B6))==[_j]
 bf=W();ea=_Q(bf,'i.jsonl',b);N(ea,DK(bf,S),_e(),B2('kdc',Ei,F3+'sub/tests/test_cd.py\n*** Add File: tests/integration/test_ig.py'+Ek),B1('kdc',Fh),Dk('kdd','pytest tests/integration',bf,c(1),None,'[test-cache] HIT\n'),A1('kez','pytest -k nope tests/integration',bf,c(2),None,E0,5,'no tests ran in 0.01s\n'),Dk('kb5','pytest tests/unit',bf,c(3),None,'1 passed in 0.02s\n'),AY('kfP','cd sub && pytest tests/test_cd.py',bf,c(4),None),AY('keA','pytest tests/integration/test_ig.py',bf,c(5),None))
 assert DW(ea,bf)==[_j]
 with lZ.TemporaryDirectory(dir='/tmp')as do:
  chmod(do,448);d8=Path(do)/'missing.sock';Dj(Ge,str(d8));bk=W();dn=_Q(bk,'p.jsonl',b);N(dn,DK(bk,S),_e(),A1('kfl',O('zcL'),bk,c(1)))
  try:
   assert _S(_m(bk,dn),bk)==BT
   assert not GK(Ai(bk,V)).exists()
  finally:DV(Ge)
  assert len(D4(dn,bk))==1
 bm=W('am');dl=_Q(bm,'j.jsonl',b);N(dl,DK(bm,S),_e(),A1('keB',O('zcu'),bm,c(1)))
 for _ in range(5):
  assert _S(_m(bm,dl),bm,None,IH)==BT
 assert _S(_m(bm,dl),bm,None,G1)==_L
 assert '"harness_outcome_retry_limit_exceeded"'in Az(Fi(_TMP)/CI)
 cn=W();_R(cn,b);a3=AH(cn,'kV',A7,D5(),AI(A9()));a2=AH(cn,'kW',AL,{_o:'drv chk'},AI({G:True}));AR(_q,a3,M);AR(_q,a2,M);AR(EL,a2,M);AR(CS,a3,M)
 assert Au(AS(cn),T)==_9
 az=_O();bl,b7=_D(az,b);b8=_O();b2='agent-mid-78';d6=_O();d3='agent-end-78';H(b7,'hd1',*_X(2,P(C,IF),'kfm',Z(b8,b2),l),*_X(4,P(b8,EH),'kfn',Z(d6,d3),t2))
 assert FB(_J(az,bl),az)==FR
 assert _M(az)[L]==d6
 assert Au(Cw(az),b2)is None
 assert _T({**_J(az,bl),Ae:_B(An,{B:b2,_o:'old'},'kfv')})[EC]==_v
 assert FB(_J(az,bl),az)==FR
 assert Au(Cw(az),b2)is None
 av=W('ao');DC(Fg,AK,BH,_ST,BE,av,Fw,D(D0(av,host_session_id=av,last_checkin_ts=1000000000)),M);DC('bump-edit',BH,_ST,BE,av,'--file-path','x.py',M);bx={**M,'UNITARES_ORCHESTRATED_SUBAGENT':'1'};a9={Af:av,DY:'kbD',E1:'sub-1',_d:AL,Ck:{B:'',_o:'child'},D7:AI({G:True})}
 assert E4(V,a9,D(a9))is None
 AR(_q,a9,bx);AR(EL,a9,bx)
 assert EX(Av(JR,Ic,BH,_ST,BE,av,M).stdout)[Fc]==1
 ct=W('ap');cg=AH(ct,'kbE',A7,P(),{G:True,K:_9,B:T,Ax:True,Ag:CM});Bb(cg,M)
 assert _M(ct)[L]==_9
 c3=W();b6=AH(c3,'kbF',Cx,{B:T},{Ag:[BJ({G:True,Cy:True,Eu:{K:_9,B:T}})]});Bb(b6,M)
 assert _M(c3)[L]==_9
 ap=W();ck=_Q(ap,'k.jsonl',b);X(ck,ap,('uai',l),B2('kde',Ei,F3+'tests/test_gap_ap.py'+Ek),B1('kde',Fh),B2('kb6',Ei,'*** Begin Patch\n*** Update File: tests/test_gap_ap.py'+Ek),B1('kb6','apply_patch verification failed: bad hunk'),Dk('kdf',"cat > tests/test_sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",ap,c(1),'uai',''),{_Z:Gm,Gn:c(2),I4:{_Z:Ju,AV:'m'*(lX+200000)}},AY('kaA',O('gap_ap'),ap,c(3),'uai'),AY('ka3',O('sh_red'),ap,c(4),'uai'),A1('ka4',O('sh_red'),ap,c(5),'uai'))
 assert DW(ck,ap)==[_j]
 fi=W();_R(fi,b,C,'');kp=AH(fi,'kbG',BW,{K:C},{Ag:[BJ({G:True,L:C,Eu:{L:C,B:T},EY:{G5:False}})]});Bb(kp,M)
 assert _M(fi)[B]==''
 assert Fy({Ag:D({Ag:[{_Z:AV,Fx:True,AV:D(A9())}]})})is None
 assert Fy({Ag:D({BL:{'Ok':{Ag:[{_Z:AV,AV:D(A9())}]}}})})[L]==_9
 e=W();d=_Q(e,'l.jsonl',b);X(d,e,('uM',l),A1('kfQ',O('rpa'),e,c(1),'uM'),Dk('kdg','cp seed.py ./tests/test_rpb.py',e,c(2),'uM',''),AY('kfR',O('rpb'),e,c(3),'uM'),AY('kfS',O('rpb'),e,c(4),'uM'))
 assert _S(_m(e,d),e,None,IH)==BT
 assert DW(d,e)==[_j,BD]
 n=_O();e0,f1=_D(n,b);H(f1,'rpa',*_E(2,'zcv','kdW',c(1)),*BK(4,KV,{'Path':f'{S}/tests/test_ag_rpb.py'},'kcm','Edited.',c(2)),*_E(6,'ag_rpb','kdX',c(3),Cn,code=1),*_E(8,'ag_rpb','kdY',c(4),Cn,code=1))
 assert A6(Aq(n,e0),n,None,IH)==BT
 assert H6(_g(Aq(n,e0),n,B6))==[_j,BD]
 lc=W();k2=_Q(lc,'m.jsonl',b);X(k2,lc,('uH',l),B2('kdh',Ei,F3+'tests/test_spg.py'+Ek),B1('kdh',Fh),*({_Z:Gm,Gn:c(1),I4:{_Z:Ju,AV:'p'*280}}for _ in range(7)),AY('ka5',O('spg'),lc,c(2),'uH'));Aa(to,GA,1800)
 try:
  f4,e2=As(k2,lc,1024);f2,_=As(k2,lc,e2,1024)
  assert f4==[]
  assert e2[Gd]is True
  assert f2[0][FX].get('prior_test_edit')is True
 finally:Hk()
 AX(IP,b);ki={Af:I8,DY:'kaT',E1:'sub-c80',_d:Cs,Ck:{B:T,E3:'ok'}}
 assert E4(V,ki,D(ki))is None
 assert _v not in AR(_q,ki,bx).stdout
 fe='ag_col_1';fo='ag.col.1';ft,_=EW(fe,b);_,ga=_G(fo)
 assert _T({**_J(fo,ft),E1:'sub-ag80',Ae:_B(An,{B:T,_o:'ok'},'kcu')})==BV
 assert Fz({G:True,F9:A9()})==(T,_9)
 assert Fz({G:True,K:_9,B:T,Ax:True,Ag:CM})==(T,_9)
 a1=W();_R(a1,b);es=AH(a1,'kah',A7,D5(),{G:True,F9:Z(_9,'csid-sc80')});Bb(es,M)
 assert Au(AS(a1),'csid-sc80')==_9
 Cb=_O();km,f0=_D(Cb,b);H(f0,'pap',*_X(2,D5(),'kcn',Z(_9,Ip),l));lp=AQ._read_agy_transcript_tail
 def _race_clear_rt(*a,**b):c=lp(*a,**b);DC(DT,AK,BH,_ST,BE,Cb,M);return c
 Aa(AQ,J5,_race_clear_rt)
 try:
  FB(_J(Cb,km),Cb)
  assert Au(Cw(Cb),Ip)is None
  AQ._inspect_current_turn_agy_onboards_internal(_J(Cb,km),workspace=_TMP,persist_subagent_proofs=True)
  assert Au(Cw(Cb),Ip)is None
 finally:Aa(AQ,J5,lp)
 _R(Cb,b);FB(_J(Cb,km),Cb)
 assert Au(Cw(Cb),Ip)==_9
 lb=_O();e4,fs=_D(lb,b);H(fs,'paf',*_X(2,D5(),'kco',Z(_9,'csid-uco80'),l),*BR(4,{},'kdZ',{G:True,L:_9,B:'c-S'},t2),*BR(6,{Dl:True},'kd0',{G:True,L:_9,B:'c-S'},t2),*BR(8,{B:'c-S'},'kd1',{G:True,L:_9,B:'c-S'},t2))
 assert AQ._inspect_current_turn_agy_onboards_internal(_J(lb,e4),workspace=_TMP,require_slot_bound=True).subagent_proofs==(('csid-uco80',_9),)
 assert _T({**_J(lb,e4),Ae:_B(An,{B:'c-S',_o:'no'},'kcw')})[EC]==_v
 j=W();fa=_Q(j,'n.jsonl',b);X(fa,j,('uN',l),B2('ka6',Ei,F3+'tests/test_ign80.py'+Ek),B1('ka6',Fh),A1('kfT','pytest --ignore=tests/test_ign80.py',j,c(1),'uN'),A1('keh','pytest -k test_unrelated',j,c(2),'uN'),AY('keC',O('ign80'),j,c(3),'uN'))
 assert DW(fa,j)==[_j,_j]
 k1=W();eu=_Q(k1,'o.jsonl',b);X(eu,k1,('uO',l),{_Z:Gm,Gn:c(1),I4:{_Z:FZ,FJ:k1,Db:'uO',HD:{'id':'fc-bad',_Z:'FileChange',_U:{'bad':1},'path':'tests/test_mf80.py'}}},A1('kb7',O('zcw'),k1,c(2),'uO',{'bad':2}),A1('kdi',O('zcJ'),k1,c(3),'uO'))
 assert len(D4(eu,k1))==1
 _R(Jt,b);fr=Cr('e.jsonl');X(fr,Jt,('uag',l),A1('kdj',O('zcK'),Jt,c(1),'uag'))
 assert _S(_m(Jt,fr),Jt)==Gy
 assert J2(AS(Jt))==Jt
 la=W('inh81');_R(la,b,{AB:True});ep=AH(la,'kai',A7,D5(),{G:True,F9:Z(_9,'csid-inh81')});AR(_q,ep,M);_R(la,b,AF,'agent-succ81');AR(CS,ep,M)
 assert Au(AS(la),'csid-inh81')is None
 fc='conv-untr81';fd=GL(fc);AG(fd.parent);A8(fd,Me);fb=_TMP/'untr81.jsonl';N(fb,{Ba:1,_Z:Da,Ec:'go'},*_X(2,P(),'kbk',Z(_9,'c-X'),l))
 assert FB({Et:fc,Gf:str(fb)},fc)==Df
 assert fd.exists()
 le={Af:'cf-s81',Et:'cf-c81',DY:'kaU',_d:A7,Ck:P()}
 assert E4(V,le,D(le))[AO][BB]==_v
 assert '"deny"'in AR(_q,le,M).stdout
 et=W('apf81');e1=_Q(et,'a.jsonl',b);X(e1,et,('un',l),B2('kb8',Ei,F3+'tests/test_apf81.py'+Ek),B1('kb8',D({Ha:'Failed','metadata':{FL:1}})),AY('ka7',O('apf81'),et,c(1),'un'))
 assert DW(e1,et)==[BD]
 o=W();fh=_Q(o,'b.jsonl',b);X(fh,o,('uo',l),B2('kdk',Ei,F3+'tests/test_mf081.py'+Ek),B1('kdk',Fh),AY('keD','pytest --maxfail=0 tests',o,c(1),'uo'))
 assert _S(_m(o,fh),o,None,G1)==E5
 an=W();ia=_Q(an,'c.jsonl',b);X(ia,an,('up',l),B2('kb9',Ei,F3+'tests/test_payment_declined.py'+Ek),B1('kb9',D({Ha:'Success. Updated the following files:\nA tests/test_payment_declined.py\n','metadata':{FL:0}})),AY('kdl','pytest tests/test_payment_declined.py',an,c(1),'up','FAILED tests/test_payment_declined.py::test_x\n1 failed in 0.1s\n'))
 assert _S(_m(an,ia),an,None,G1)==E5
 ha=W('idl82');_R(ha,b);hg=Es();utime(Ao(ha),(hg,hg));hn=AH(ha,'kaj',A7,Dm(),AI(Z(AF,'agent-idl82')));Bb(hn,M)
 assert _M(ha)[L]==AF
 assert _M(ha)[AB]is False
 assert Au(AS(ha),'agent-idl82')is None
 io=W();ii=AH(io,'kaV',A7,P(),{B:'c-L',F9:{G:True,L:AF,Ax:True}});Bb(ii,M)
 assert not Ao(io).exists()
 h2=Cf.IdentitySidecar(workspace=_TMP,server_url=Dd,agent_name='sc82',model_type=V,default_slot=KS,capability_token='tok82');h2.write_session(KS,{L:C,B:F})
 assert h2.read_session(KS)[L]==C
 ip=D({GM:'/tmp/r82/rollout.jsonl'});hf=H8(ip);_R(hf,b);il=Cr('f.jsonl');X(il,hf,('uI',l),A1('kca',O('zcc'),hf,c(1),'uI'))
 assert Gu(AS(hf))[L]==C
 assert len(D4(il,hf))==1
 ih='leg_col82';_R(ih,b)
 assert Em(ih,raw_host_session_id='leg.col82')[_U]==FY
 with lZ.TemporaryDirectory(dir='/tmp')as ig:
  chmod(ig,448);hc=Path(ig)/'other82.jsonl';N(hc,{Ba:1,_Z:Da,Ec:'go'},*_X(2,P(),'kbo',Z(_9,'c-0'),l));chmod(hc,384);hp='conv_ext82';ie=GL(hp);AG(ie.parent);A8(ie,Me)
  assert FB({Et:hp,Gf:str(hc)},hp)==Df
  assert ie.exists()
  assert not Ao(hp).exists()
 R=_O();ic,ir=_G(R);H(ir,'paq',*_X(2,P(),'kbl',Z(_9,'c-Y'),l));lo=GL(R);AG(lo.parent);A8(lo,Me);ib=AQ._snapshot_agy_clear_guard;Aa(AQ,MF,lambda*_a,**_k:None)
 try:
  assert FB(_J(R,ic),R)==Df
  assert lo.exists()
  assert not Ao(R).exists()
 finally:Aa(AQ,MF,ib)
 lr=AQ._read_agy_transcript_tail
 def _race_clr82(*a,**b):c=lr(*a,**b);DC(DT,AK,BH,_ST,BE,R,M);A8(lo,'{"ts":2}');return c
 Aa(AQ,J5,_race_clr82)
 try:
  assert FB(_J(R,ic),R)==Df
  assert lo.exists()
  assert not Ao(R).exists()
 finally:Aa(AQ,J5,lr)
 hb=W();im=_Q(hb,'g.jsonl',b);X(im,hb,('uW',l),B2('ka8',Ei,F3+'tests/test_new82.py'+Ek),B1('ka8',Fh),AY('kdm',CN,hb,c(1),'uW','FAILED tests/test_other82.py::test_o\n1 failed in 0.1s\n'),AY('kdn','pytest -x tests',hb,c(2),'uW','FAILED tests/test_new82.py::test_n\n1 failed in 0.1s\n'),A1('kdo','pytest tests/test_new82.py',hb,c(3),'uW'))
 assert DW(im,hb)==[BD,_j]
 i8=W();i6=AH(i8,'kaW',A7,P(),{G:True,F9:{G:True,Ax:True,Kj:{Fx:True,Eu:Z(AF,'c-1')}}});Bb(i6,M)
 assert not Ao(i8).exists()
 DV(Ie);iw='conv_7_83';i9=_TMP/IG/iw;kb=i9/Eb/'logs'/KH;AG(kb.parent);H(kb,'pas',*_X(2,P(),'kbm',Z(_9,'c-Z'),l));i7=AG(_TMP/'hb_ws83')
 assert FB(_J(iw,i9),i7,iw)==Df
 assert Gz(i7,Cw(iw))=={}
 kd,j9=_G(iw);H(j9,'pas',*_X(2,P(),'kbm',Z(_9,'c-Z'),l))
 assert FB(_J(iw,kd),i7,iw)==FR
 assert Gz(i7,Cw(iw))[L]==_9
 _G(_A);li=_O();i3,i1=_D(li,b);H(i1,'bg83',*BK(2,MH,{'TargetFile':f'{S}/pkg/tests/test_bg83.py'},'kcp','Wrote.',l),Cu(4,_B(Ad,Di(CN,f'{S}/pkg'),'kcq')),_P(5,f'{BN}{t2}{DL}{t2}\n{Gr}{li}/task-83.'))
 assert A6(Aq(li,i3),li)==_L
 N(i1,{Ba:6,_Z:Fu,Ag:f'{JS}{t2} sender={li}/task-83{Ki}{li}/task-83{H9}{Hb}FAILED tests/test_bg83.py::test_r\n1 failed in 0.1s\n</SYSTEM_MESSAGE>'})
 assert A6(Aq(li,i3),li)==E5
 it=_O();i2,i4=_D(it,b);H(i4,'ed83',Cu(2,_B('read_file',{'Path':f'{S}/a.py'},'kd2'),_B(KV,{'Path':f'{S}/tests/test_ed83.py'},'kd3')),_P(3,'contents',l))
 assert A6(Aq(it,i2),it)==_L
 N(i4,_P(4,'Edited.',l),*_E(5,'ed83','kcr',t2,'FAILED tests/test_ed83.py::test_e\n1 failed in 0.1s\n',code=1))
 assert A6(Aq(it,i2),it)==E5
 kc=W();i5=_R(kc,b);i0=scio.advance_clear_generation_unlocked;Aa(scio,MG,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):scio.clear_session_cache(i5,home_path=i5)
  assert i5.exists()
 finally:Aa(scio,MG,i0)
 jH=W();jY=_Q(jH,'d.jsonl',b);X(jY,jH,('uJ',l),A1('kcb',O('zcW'),jH,c(1),'uJ'))
 assert _S(_m(jH,jY),jH,None,lambda _u,_t,_b:K3)==BT
 j1=EX(Az(Fi(_TMP)/Ky).splitlines()[-1])
 assert j1[Dc]=='post_http_5xx_uncertain'
 assert j1[Im]=='harness_outcome_http_5xx_not_retried'
 jE=W();_R(jE,b);utime(Ao(jE),(hg,hg))
 for bm in({G:True,K:AF,B:'c-4'},{G:True,K:AF,Ax:True}):
  eb=AH(jE,'ka9',A7,P(),AI(bm));Bb(eb,M)
  assert _M(jE)[L]==C
  assert _M(jE)[B]==F
 l5=AH(av,'k85u',AL,{E1:C,_o:'ok'},AI({G:True}))
 assert E4(V,l5,D(l5))is None
 assert _v not in AR(_q,l5,M).stdout
 AR(EL,l5,M)
 assert EX(Av(JR,Ic,BH,_ST,BE,av,M).stdout)[Fc]==0
 assert to._extract_shell_written_test_tokens('echo x > tests/test_rd85.py && cd tests && ls',S)==[to._edited_test_token('tests/test_rd85.py',S)]
 l2=W();l8=_Q(l2,'v.jsonl',b);X(l8,l2,('uaV',l),H3(l2,'uaV',BZ,P(),A9(),l),B2('kfU',Ei,F3+'tests/test_f85.py'+Ek,l),B1('kfU',Fh,l),_e('uaW',t2),H3(l2,'uaW',BZ,P(),Z(),t2),_e('uaX',t3),AY('kfV',O('f85'),l2,t3,'uaX','FAILED tests/test_f85.py::test_x\n'+Cn))
 assert DW(l8,l2)==[BD]
 l4=W();ma=_Q(l4,'w.jsonl',b);X(ma,l4,('uaY',l),B2('kfW',Ei,F3+'tests/test_rt85.py'+Ek),B1('kfW',Fh),AY('kfA','pytest --rootdir=tests tests/test_rt85.py -v',l4,c(1),'uaY','test_rt85.py::test_c FAILED\n'+Cn))
 assert _S(_m(l4,ma),l4,None,G1)==E5
def test_identity_sidecar_refus():
 B9();AG(BP());import identity_sidecar as id_sc,io as io_mod;BI(Ao(F2),{L:C,B:F,Cm:F2,BY:2});BI(Ao(Bf),{L:C,B:F,Cm:Bf,BY:2});II(Ao('bad85'),{L:C,B:F,Cm:'bad85',BY:2});chmod(Ao('bad85'),420);sc1=id_sc.IdentitySidecar(workspace=_TMP,server_url=Dd,agent_name='sc86',model_type=V,default_slot=F2,capability_token='tk86')
 assert sc1.read_session(F2)=={}
 assert sc1.read_session(Bf)[L]==C
 assert BM not in G7(Ao(Bf))
 assert sc1.read_session('bad85')=={}
 assert DN(sc1,D6,Bf,{BL:{G:True,Cy:True,K:C,B:'c-new',Eu:{L:_9,B:'c-other'}}})==JQ
 for a in({_U:'rebind_refused',Eu:{L:C,B:'c-r1'}},{Ga:True,Eu:{L:C,B:'c-r2'}},{Cl:'unbound',Eu:{L:C,B:'c-r3'}}):
  assert DN(sc1,D6,Bf,{BL:a})==IN
 assert sc1.read_session(Bf)[B]==F
 assert DN(sc1,D6,Bf,{BL:{G:True,Cy:True,Eu:{K:C,B:'c-rot87'}}})==Bl
 assert sc1.read_session(Bf)[B]=='c-rot87'
 sc2=id_sc.IdentitySidecar(workspace=_TMP,server_url=L0,agent_name='sc86',model_type=V,default_slot=MV,capability_token='tk86');Aa(oh,Kz,lambda*_a,**_k:io_mod.BytesIO(D({BL:AI({G:True,L:AF,B:'c-3',Ax:True})}).encode()));srv=id_sc.ThreadingHTTPServer((Ix,0),id_sc.make_handler(sc2));thr=BF.Thread(target=srv.serve_forever,daemon=True);thr.start()
 try:
  req=id_sc.urllib.request.Request(f'http://127.0.0.1:{srv.server_address[1]}/session/start',data=b'{}',headers={'Authorization':'Bearer tk86',JE:JC},method='POST')
  with id_sc.urllib.request.urlopen(req,timeout=5)as b:
   assert b.status==200
  assert sc2.read_session(MV)[BM]==MV
  assert sc2.read_session(MV)[L]==AF
 finally:srv.shutdown();srv.server_close();thr.join(timeout=2)
def test_resolve_operator_token():
 B9();a=_TMP/CD/'unitares'/Gi;AG(a.parent);Ay(a,'UNITARES_OPERATOR_TOKEN=broad-unitares\n');b=_TMP/CD/'cirwel'/Gi;AG(b.parent);Ay(b,'UNITARES_OUTCOME_TOKEN=narrow-cirwel\n');_MP.setenv(Dy,'broad-env')
 assert to.resolve_operator_token_with_source(_TMP)==('narrow-cirwel','outcome')
 assert Ff()=='narrow-cirwel'
 c=_TMP/'outcome.tok';Ay(c,'narrow-file\n');_MP.setenv('UNITARES_OUTCOME_TOKEN_FILE',str(c))
 assert to.resolve_operator_token_with_source(_TMP)==('narrow-file','outcome')
def test_auto_mode_requires():
 B9();_,ts,t1,t2=_i(30,20,10);_MP.delenv(Ew,raising=False);sl=W();tr=DP(sl,ts);X(tr,sl,('uauto1',t1),A1('ka1',O('auto_pre'),sl,t1,'uauto1'));a=[]
 assert _S(_m(sl,tr),sl,a)==EF
 assert a==[]
 assert Ar(sl)[GC]>0
 _MP.setenv(Gh,'narrow-auto-86');N(tr,_e('uauto2',t2),A1('ka2',O('auto_post'),sl,t2,'uauto2'));b=D4(tr,sl)
 assert DA(b)==[BX('auto_post')]
def test_run_test_outcomes():
 B9();rec=[]
 class _H(He.BaseHTTPRequestHandler):
  def do_POST(self):
   ln_b=int(self.headers.get(HS,'0'));raw_b=self.rfile.read(ln_b).decode(FG)
   if self.path=='/v1/harness/outcome':rec.append((self.headers.get('X-Unitares-Operator',''),EX(raw_b)));ans=b'{"success":true}'
   else:ans=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   self.send_response(200);self.send_header(JE,JC);self.send_header(HS,str(len(ans)));self.end_headers();self.wfile.write(ans)
  def log_message(self,*_a):return
 srv=He.HTTPServer((Ix,0),_H);thr=BF.Thread(target=srv.serve_forever,daemon=True);thr.start()
 try:
  AG(BP());BI(Ao(_A),{L:C,B:F,BY:2,Cm:_A,BM:_A});tr=Cr('launch86.jsonl');N(tr,DK(_A),_e(),A1('kl86',O('launch86'),output='2 passed in 0.05s\n'));pay=D({'hook_event_name':'Stop',Af:_A,'last_assistant_message':'Done.',GM:str(tr)});env={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,IE:f'http://127.0.0.1:{srv.server_address[1]}',Gh:'narrow-launch-86',Gv:str(_TMP/Ir)};res=AR(JB,pay,_TMP,env,V,False)
  assert res.returncode==0
  assert len(rec)==1
  assert rec[0][0]=='narrow-launch-86'
  assert rec[0][1][Fb]==_j
  assert list((ROOT/DS/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:srv.shutdown();srv.server_close()
def test_readonly_subagent_snap():
 B9();_,ts=_i(30);env=EP();sl=W();AX(sl,ts);ev=AH(sl,'kro86',A7,D5(),AI(A9()));pre=AR(_q,ev)
 assert pre.returncode==0
 c=sc._session_snapshot_path(_TMP,'kro86')
 assert c.is_file()
 assert G7(c).get('read_only')is True
 rej=Av(Fg,AK,BH,_ST,BE,sl,'--snapshot-id','kro86',Fw,D(D0(sl,_9,T)),env)
 assert rej.returncode==3
 b=Es();utime(Ao(sl),(b,b));e=AR(CS,ev)
 assert e.returncode==0
 assert _M(sl)[L]==C
 assert _M(sl)[B]==F
 assert Au(AS(sl),T)==_9
 a=W();AX(a,ts);d=AH(a,'k10',A7,Dm(),AI(Z(AF,'agent-exp87')))
 assert AR(_q,d).returncode==0
 utime(Ao(a),(b,b))
 assert AR(CS,d).returncode==0
 assert _M(a)[L]==C
 assert _M(a)[B]==F
 assert Au(AS(a),'agent-exp87')==AF
def test_conflicting_vendor_ses():
 B9();env={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,IE:Dd,'UNITARES_AUTO_ONBOARD':'on','UNITARES_EAGER_BIND':'on'};res=KY('session-start',env=env,cwd=_TMP,inp=D({Af:CF,Et:'c-conf-86','source':'startup'}))
 assert res.returncode==0
 assert not Ao(CF).exists()
 assert not Ao('c-conf-86').exists()
 out=Em(CF,'ag-conf',V,V,Dd,lambda*_a:{BL:A9()},host_session_id='',raw_host_session_id='')
 assert out[_U]=='invalid_host_session_id'
 assert not Ao(CF).exists()
 c=subprocess.run([Fk,str(ROOT/DS/'onboard_helper.py'),By,Dd,'--name','ag-conf',BH,_ST,BE,'over256-slot','--host-harness',V,'--raw-host-session-id',''],env=env,capture_output=True,text=True,timeout=10,check=True)
 assert EX(c.stdout)[_U]=='invalid_host_session_id'
 assert not Ao('over256-slot').exists()
 for b in('failed','rejected'):
  a=AH('s-bad88','kb88',Cx,_I('c-b88'),{F9:{_U:b,Eu:{K:_9,B:'c-b88'}}})
  assert AR(CS,a,_TMP,EP(),V,False).returncode==0
  assert not Ao('s-bad88').exists()
 sup_slot='sup_slot88'
 def _race_post(*_a,**_k):F4(_TMP,sup_slot,extra={AB:True,BM:'other.raw88'},uuid=AF,csid='c-other88');scio.replace_session_cache(_TMP/Bn/_slot_filename(sup_slot),_M(sup_slot),home_path=Ao(sup_slot));return{BL:AI({G:True,L:_9,B:T,Ax:True})}
 assert Em(sup_slot,'ag-sup',V,V,J7,_race_post,host_session_id='sup_slot88',raw_host_session_id='sup_slot88')[_U]=='onboard_superseded'
def test_codex_hashed_fallback():
 B9();_,ts,t1,t2=_i(45,30,15);e=Cr('fb_tid86.jsonl');b={FJ:Bz,GM:str(e)};a=H8(D(b));g=Cr('fb_tp86.jsonl');d={GM:str(g)};c=H8(D(d))
 assert a.startswith('codex-thread_id-')
 assert c.startswith('codex-transcript_path-')
 _R(a,ts);_R(c,ts);X(e,Bz,('ut1',t1),A1('kt1',O('fb_tid1'),Bz,t1,'ut1'));X(g,'thr-tp-86',('up1',t1),A1('kp1',O('fb_tp1'),'thr-tp-86',t1,'up1'));DO()
 assert _S(b,a)==EF
 assert _S(d,c)==EF
 assert Ar(a)[GC]>0
 assert Ar(c)[GC]>0
 G8();N(e,_e('ut2',t2),A1('kt2',O('fb_tid2'),Bz,t2,'ut2'));N(g,_e('up2',t2),A1('kp2',O('fb_tp2'),'thr-tp-86',t2,'up2'))
 assert DA(_g(b,a,V))==[BX('fb_tid2')]
 assert DA(_g(d,c,V))==[BX('fb_tp2')]
 f=Cr('fb_bad86.jsonl');X(f,'other-thr',('ub1',t2),A1('kb1',O('fb_bad'),'other-thr',t2,'ub1'))
 assert _S({FJ:Bz,GM:str(f)},a)=='skip_no_transcript'
def test_pytest_rootdir_flag():
 B9();_,ts,t1,t2=_i(30,20,10);sl=W();tr=DP(sl,ts);X(tr,sl,('urd86',t1),B2('krd1',Ei,F3+'tests/test_rd86.py'+Ek),B1('krd1',Fh),AY('krd2',Bo,sl,t1,'urd86','FAILED tests/test_rd86.py::test_x\n'+Cn))
 assert _S(_m(sl,tr),sl,None,G1)==E5
 N(tr,Dk('krd3',Bo,sl,t2,'urd86'))
 assert DW(tr,sl)==[_j]
 d='apply_patch <<PATCH\n*** Begin Patch\n*** Add File: tests/test_argv87.py\n+def test_x(): assert False\n*** End Patch\nPATCH\n'
 assert to._extract_shell_written_test_tokens(d,S)==[to._edited_test_token('tests/test_argv87.py',S)]
 b=W();f=DP(b,ts);X(f,b,('uav87',t1),Dk('kav1',d,b,t1,'uav87',''),AY('kav2',['pytest','--rootdir=tests','tests','-v'],b,t1,'uav87','FAILED test_argv87.py::test_x - assert False\n'+Cn))
 assert _S(_m(b,f),b,None,G1)==E5
 N(f,Dk('kav3',['pytest','--rootdir=tests','tests','-v'],b,t2,'uav87'))
 assert DW(f,b)==[_j]
 l="python3 -c \"from pathlib import Path; txt = Path('tests/test_ro88.py').read_text(); Path('report.txt').write_text(txt)\""
 assert to._extract_shell_written_test_tokens(l,S)==[]
 k=''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6)))+'FAILED tests/test_other88.py::test_ex - AssertionError\n'+''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6,506)))+'507 failed in 0.20s\n';g=to._codex_command_output_and_cache_flags({Gb:k})[0];h=to.extract_command_metadata(CN,cwd=S,require_cwd_for_scope=True)
 assert not to._consume_matching_dirty_tests([to._edited_test_token('tests/test_new88.py',S)],h,S,outcome_emit=BD,output=g)
 a=W();c=DP(a,A3(El(),1200));e=A3(El(),900);X(c,a,('ued88',e),A1('ked1',O('stale88'),a,e,'ued88'))
 assert _S(_m(a,c),a,None,IH)==BT
 assert _S(_m(a,c),a,[])==E5
 assert '"deferred_outcome_stale"'in Az(Fi(_TMP)/CI)
def test_sidecar_assurance_suba():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();b=W();AX(b,ts);d=HE(b)
 assert d.update_cache_from_identity_response(b,{G:True,Cy:True,Eu:{K:C,B:'agent-other-89'}},arguments={B:F},tool_name=D6)==IN
 assert d.update_cache_from_identity_response(b,{G:True,Eu:{K:C,B:'agent-other-89'}},arguments={Dl:True},tool_name=Co)=='no_identity'
 assert d.update_cache_from_identity_response(b,{G:True,K:C,B:'agent-weak-89',_h:True,EY:{Eh:F1,G5:False,CL:KQ}},arguments={Dl:True},tool_name=Co)==Bp
 assert _M(b)[B]==F
 assert d.update_cache_from_identity_response(b,{G:True,Cy:True,Eu:{K:C}},arguments={B:'agent-rebound-89'},tool_name=D6)==Bl
 assert _M(b)[B]=='agent-rebound-89'
 a=W();AX(a,ts)
 assert DM(a,'kchm89',A7,D5(),A9()).returncode==0
 h=AH(a,'k10',BW,{B:F,Dl:True},AI({G:True,K:C,B:CO,_h:True,Hu:Ib}))
 assert AR(_q,h).returncode==0
 e=AH(a,'ksbs89',Cx,{B:T},AI({G:True,Cy:True,K:_9,B:T}))
 assert AR(_q,e).returncode==0
 assert G7(sc._session_snapshot_path(_TMP,'ksbs89')).get('read_only')is True
 assert AR(CS,e).returncode==0
 assert AR(CS,h).returncode==0
 assert _M(a)[B]==CO
 i=Es();utime(Ao(a),(i,i))
 assert GV(a,Cs,{B:T,E3:'idle-child'})[AO][BB]==_v
 assert DM(a,'ksuc89',A7,Dm(),En(AF,'agent-succ-89',True)).returncode==0
 assert _M(a)[L]==AF
 assert Au(AS(a),T)is None
 assert GV(a,Cs,{B:T,E3:'stale-child'})[AO][BB]==_v
 f=('a'*256)+'1';k=('a'*256)+'2'
 assert DM(f,'klng89',A7,P(),En(C,F,True)).returncode==0
 assert Gu(D({Af:f}))[L]==C
 assert Gu(D({Af:k}))=={}
 assert Av(Fg,AK,BH,_ST,BE,sfs.slot_from_payload(D({Af:f})),GH,Gj,Fw,'{}',env).returncode==0
 assert Gu(D({Af:f}))[L]==C
 l="python3 -c \"from pathlib import Path; Path('tests/test_wb89.py').write_bytes(b'def test_x(): assert 0\\\\n')\"";c=W();g=DP(c,ts);X(g,c,('uwb89',t1),Dk('kwb1',l,c,t1,'uwb89',''),AY('kwb2',CE,c,t1,'uwb89','FAILED tests/test_wb89.py::test_x\n'+Cn))
 assert _S(_m(c,g),c,None,G1)==E5
 N(g,Dk('kwb3',CE,c,t2,'uwb89'))
 assert DW(g,c)==[_j]
def test_empty_slot_subagent():
 B9();_,ts,t1,t2,t3=_i(40,30,20,10);a=W('emp90')
 assert DM(a,'kemp1',A7,D5(None),A9()).returncode==0
 assert not Ao(a).exists()
 assert Au(AS(a),T)==_9
 i=AH(a,'kemp2',Cx,{B:T},AI({G:True,Cy:True,K:_9,B:T}))
 assert AR(_q,i).returncode==0
 assert G7(sc._session_snapshot_path(_TMP,'kemp2')).get('read_only')is True
 assert AR(CS,i).returncode==0
 assert not Ao(a).exists()
 assert DM(a,'kemp3',A7,P(),Z()).returncode==0
 assert _M(a)[L]==C
 assert GV(a,Cs,{B:T,E3:'pre-onboard-child'})is None
 k=Es();utime(Ao(a),(k,k))
 assert DM(a,'kemp4',A7,Dm(),Z(AF,'agent-emp90-b')).returncode==0
 assert _M(a)[L]==AF
 assert GV(a,Cs,{B:T,E3:'prior-driver-child'})[AO][BB]==_v
 f=W();m,q=EW(f,ts);H(q,'go',*_X(2,D5(),'k10',A9(),t1),*_X(4,Dm(),'k11',Z(AF,'agent-ag90-b'),t2))
 assert _T(Ac(f,m,EZ+KR,{B:T,E3:'child-of-a'}))[EC]==_v
 Fj(Fm(f,m,[_ST]),slot=f)
 assert _M(f)[L]==AF
 assert Au(Cw(f),T)is None
 e=W('sc90');AX(e,ts);o=HE(e)
 assert DN(o,D6,e,{BL:Ep({G:True,Cy:True,K:C,B:'agent-sc90-a'},{G:True,Cy:True,K:C,B:'agent-sc90-b'})},{B:'agent-sc90-a'})==JQ
 assert DN(o,D6,e,{'is_error':True,BL:{G:True,Cy:True,K:C,B:'agent-sc90-err'}},{B:'agent-sc90-err'})==IN
 assert DN(o,Co,e,{BL:Ep({G:True,K:C,B:'agent-c9e0ec04-30e-w90',_h:True},{G:True,K:C,B:'agent-c9e0ec04-30e-w90',_h:True,EY:{Eh:F1,G5:False}})},{Dl:True})==Bp
 assert _M(e)[B]==F
 g=W();r,n=EW(g,ts);l=De(g,r);H(n,'t1',*_E(2,'wm_t1','kwm1',t1))
 assert DA(_g(l,g,B6))==[BX('wm_t1')]
 H(n,4,'t2',*_E(5,'wm_pre','kwm2',t2),FS(7,K4),*_E(8,'wm_post','kwm3',t3))
 assert DA(_g(l,g,B6))==[BX('wm_post')]
 c='s'*300;d=HE(c);_MP.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*_a:{BL:{G:True,L:C,B:F,Ax:True}})
 assert d.ensure_session(c)[_U]=='ok'
 assert d.ensure_session(c)[_U]=='cached'
 assert DN(d,D6,c,{BL:{G:True,Cy:True,K:C}},{B:'agent-long-rot90'})==Bl
 assert d.read_session(c)[B]=='agent-long-rot90'
 p="python3 -c \"from pathlib import Path; Path('staged.py').replace('tests/test_rep90.py')\"";b=W();h=DP(b,ts);X(h,b,('urp90',t1),Dk('krp1',p,b,t1,'urp90',''),AY('krp2',C9,b,t1,'urp90','FAILED tests/test_rep90.py::test_x\n'+Cn))
 assert _S(_m(b,h),b,None,G1)==E5
 N(h,Dk('krp3',C9,b,t2,'urp90'))
 assert DW(h,b)==[_j]
def test_round91_clear_mirror():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();l=AG(_TMP/'ws_ro91');d=W();scio.replace_session_cache(l/Bn/_slot_filename(d),D0(d,C,F,host_session_id=d),home_path=Ao(d))
 assert EO(d,T,_9,owner_uuid=C)
 chmod(l/Bn,0o500)
 try:
  assert Av(DT,AK,BH,str(l),BE,d,env).returncode==0
  assert not Ao(d).exists()
  assert Au(AS(d),T)is None
 finally:chmod(l/Bn,0o700)
 assert Ds('ob91',{G:False,HP:True,Ag:[BJ({G:True,L:C,B:F,Ax:True})]})[_U]==Hm
 e=W('sc91');AX(e,ts);o=HE(e)
 assert DN(o,D6,e,{BL:{Cy:False,F9:{G:True,Cy:True,K:C,B:'agent-sc91-x'}}},{B:'agent-sc91-x'})==IN
 assert DN(o,Co,e,{BL:{EY:{G5:False},F9:{G:True,K:C,B:'agent-c9e0ec04-30e-91',_h:True}}},{Dl:True})==Bp
 assert _M(e)[B]==F
 f=_TMP/Bn/'session.json';BI(f,{L:C,B:F,BY:2});g='x'*16385
 assert Av(Fg,AK,BH,_ST,BE,g,Fw,D(D0('x',_9,T)),env).returncode!=0
 assert Av(DT,AK,BH,_ST,BE,g,env).returncode!=0
 assert G7(f)[L]==C
 b=W();h,m=_G(b);H(m,'t1',*_X(2,D5(None),'k10',A9(),t1))
 assert FB(_J(b,h,[_ST]),b)==E6
 assert Au(Cw(b),T)==_9
 H(m,4,'t2',*_X(5,P(),'k11',Z(),t2))
 assert FB(_J(b,h,[_ST]),b)==FR
 assert _M(b)[L]==C
 assert _T(Ac(b,h,EZ+KR,{B:T,E3:'adopted-child'}))==BV
 k=H8(D({FJ:'thr-coll-91'}));_R(k,ts,{BM:k.replace('thread_id','thread.id')})
 assert Gz(_TMP,D({FJ:'thr-coll-91'}))=={}
 assert KA(_TMP,D({FJ:'thr-coll-91'}))=={}
 a=('c'*256)+'91';c=sfs.slot_key_for_vendor_id(a,sanitize=False);_R(c,ts,{BM:sfs.canonical_vendor_owner_id(a)});n=Cr('lc91.jsonl');X(n,a,('ulc91',t1),A1('klc1',O('lc91'),a,t1,'ulc91'))
 assert DA(_g(H0(a,n),c,V))==[BX('lc91')]
 assert Ai(c,V).exists()
 assert Av(DT,AK,BH,_ST,BE,a,env).returncode==0
 assert not Ai(c,V).exists()
 i=_TMP/'chk91.log'
 assert EB([Fk,JP,'--host',V,C6,C,Bk,F,'--slot',e],inp='{}',env={**env,Ew:'on',Gv:str(i)}).returncode==0
 assert 'status=skip_no_operator_token'in Az(i)
def test_round92_identity_creat():
 from contextlib import contextmanager as ctxm;B9();_,ts,t1,t2=_i(30,20,10);d=W();AX(d,ts)
 assert DM(d,'kid92a',BW,{Ak:'CoRes92'},{G:True,K:_9,B:T,Cl:DI}).returncode==0
 assert _M(d)[L]==C
 assert GV(d,Cs,{B:T,E3:'co-res-92'})is None
 q=Es();utime(Ao(d),(q,q))
 assert DM(d,'kid92b',BW,{Cz:True},{G:True,K:AF,B:'agent-idle92',Cl:DI}).returncode==0
 assert _M(d)[L]==AF
 assert GV(d,Cs,{B:T,E3:'stale-co-92'})[AO][BB]==_v
 c=W();m,t=EW(c,ts);H(t,'go',*BK(2,EG,{Ak:'AgCo92'},'kagi92',D({G:True,K:_9,B:T,Cl:DI}),t1))
 assert _T(Ac(c,m,EZ+KR,{B:T,E3:'ag-co-92'}))==BV
 Fj(Fm(c,m,[_ST]),slot=c)
 assert _M(c)[L]==C
 assert Au(Cw(c),T)==_9
 g=W();AX(g,ts);i=AH(g,'k10',BW,{B:F},AI({G:True,K:C,B:CP,_h:True,EY:CJ}))
 assert AR(_q,i).returncode==0
 o=AH(g,'k11',A7,{HC:D({Cz:True})},AI({}))
 assert EX(AR(_q,o).stdout)[AO][BB]==_v
 assert AR(CS,i).returncode==0
 assert _M(g)[B]==CP
 s=D({Af:'s-a-92',Et:'s-b-92',DY:'koth92',_d:C8,Ck:{B:'foreign-92'}})
 assert AR(_q,s).stdout.strip()==''
 assert Ds('ob92a',{HP:True,BL:{G:True,L:C,B:F}})[_U]==Hm
 assert Ds('ob92b',{G:True,L:C,B:F,Kj:{G:False,HP:True}})[_U]==Hm
 scio.replace_session_cache(_TMP/Bn/_slot_filename(F2),D0(F2,C,F),home_path=Ao(F2))
 assert Ds(F2,{G:True,L:AF,B:'agent-rep92',Ax:True},raw_host_session_id=F2)[_U]=='ok'
 assert _M(F2)[L]==AF
 assert _M(F2)[BM]==F2
 f=W();AX(f,ts);r=HE(f);DN(r,DD,f,{BL:{G:True,HP:True}});DN(r,DD,f,{BL:{Ag:[{_Z:AV,AV:D({G:True})},{_Z:AV,Fx:True,AV:'boom'}]}})
 assert Ed not in _M(f)
 DN(r,DD,f,{BL:{G:True,Ef:{_U:Eg}}})
 assert Ed in _M(f)
 b=W('uds92');l=DP(b,ts);X(l,b,('uuds92',t1),A1('k12',O('uds92'),b,t1,'uuds92'));_MP.setenv(Ew,'auto');_MP.setenv(Ge,str(_TMP/'missing92.sock'))
 assert H1(_m(b,l),b,V,_TMP)==BT
 _MP.delenv(Ge,raising=False);_MP.setenv(Gh,'narrow-uds-92')
 assert DA(D4(l,b))==[BX('uds92')]
 _MP.delenv(Gh,raising=False);a=W();e=DP(a,ts);X(e,a,('uua1',t1),A1('kua1',O('ua_dis1'),a,t1,'uua1'));n=to._state_lock
 @ctxm
 def _busy_lk(*_a,**_k):
  raise TimeoutError(K9)
  yield
 _MP.setattr(to,JV,_busy_lk)
 assert _S(_m(a,e),a)==EF
 assert GK(Ai(a,V)).exists()
 _MP.setattr(to,JV,n)
 assert _S(_m(a,e),a)==EF
 assert not GK(Ai(a,V)).exists()
 assert Ar(a)[J8]!=''
 k=j(e).st_ino
 with open(e,'w',encoding=FG)as fh:fh.write('\n'.join((D(DK(a,S)),D(_e('uua_rw',t1)),D(Dk('k15','pytest tests/test_ua_rw.py -q # '+'p'*256,a,t1,'uua_rw'))))+'\n')
 chmod(e,384)
 assert j(e).st_ino==k
 _MP.setenv(Ew,'on')
 assert _g(_m(a,e),a,V,_L)==[]
 h=W();p=DP(h,ts);u="python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"";X(p,h,('usr92',t1),Dk('ksr1',u,h,t1,'usr92','tests/test_srep92.py\n'),AY('ksr2','pytest tests/test_srep92.py -q',h,t1,'usr92','FAILED tests/test_srep92.py::test_x\n'+Cn))
 assert DW(p,h)==[BD]
def test_round93_pretool_atomic():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();a=W('agr93');e,l=EW(a,ts);H(l,'go',*_X(2,D5(),'k10',A9(),t1),*_X(4,Dm(),'k11',Z(AF,'agent-agr93-b'),t2))
 assert _T(Ac(a,e,EZ+KR,{B:T,E3:'pre-handoff'}))[EC]==_v
 Fj(Fm(a,e,[_ST]),slot=a)
 assert _M(a)[L]==AF
 assert _T(Ac(a,e,EZ+KR,{B:T,E3:'replay-after-stop'}))[EC]==_v
 Fj(Fm(a,e,[_ST]),slot=a)
 assert Au(Cw(a),T)is None
 b=W();AX(b,ts);m=HE(b)
 assert DN(m,Co,b,{BL:Ep({G:True,K:C,_h:True},{G:True,B:'agent-c9e0ec04-30e-spliced',_h:True})},{Dl:True})==JQ
 assert _M(b)[B]==F
 BI(Ao(C4),{L:C,B:F,Cm:C4,BY:2});g=HE(C4)
 with raises(ForeignSlotProofError):g.prepare_tool_arguments(name=DD,arguments={_o:'x'},slot=C4)
 k,_=g.tool_call({Ak:DD,DX:{_o:'x'}},headers={})
 assert k==409
 assert Ds(Bm,{G:True,L:AF,B:'agent-task-one-93',Ax:True})[_U]=='ok'
 assert Gu(D({Af:Bm}))[L]==AF
 assert _M(Bm)[BM]==Bm
 assert Ds(Bm,{G:True,L:AF,B:'agent-task-one-93b',Ax:True},host_harness='claude-code',host_session_id=Bm)[_U]=='ok'
 c=_TMP/'rem93.log';_MP.setenv(Ew,'auto')
 assert EB([Fk,JP,'--host',V,C6,C,Bk,F,'--slot',b,By,Ml],inp='{}',env={**env,Ew:'auto',Dy:GG,Gv:str(c)}).stdout.strip()==EF
 assert not c.exists()
 assert EB([Fk,JP,'--host',V,C6,C,Bk,F,'--slot',b,By,Ml],inp='{}',env={**env,Ew:'on',Dy:GG,Gv:str(c)}).stdout.strip()=='skip_untrusted_remote_server'
 assert 'status=skip_untrusted_remote_server'in Az(c)
 h=_TMP/'fifo93.log';os.mkfifo(h);n=JD();f=EB([Fk,JP,'--host',V,C6,C,Bk,F,'--slot',b,By,Ml],inp='{}',timeout=3,env={**env,Ew:'on',Dy:GG,Gv:str(h)})
 assert f.returncode==0
 assert JD()-n<1.5
 d=W();AX(d,ts);i=EX(AR(_q,DQ(d,AL,{_o:'hi'},'kat93'),env).stdout)
 assert i[AO][Gq][B]==F
 assert sb.evict_if_stale(_TMP,D({Af:d,DY:'kat93',_d:AL,Ck:{_o:'hi'},D7:AI(DU)}),host=V)=='marked_prior_process'
def test_round94_sidecar_readon():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();c=W();n=HE(c)
 assert DN(n,Co,c,{BL:{F9:{G:True,K:_9,B:T}}},{Ak:'peer94'})=='refused_readonly_lookup'
 assert n.read_session(c)=={}
 a=AG(_TMP/'fk94');AG(a/Dr);AG(a/DS);A8(a/Dr/_q,Az(ROOT/Dr/_q));chmod(a/Dr/_q,0o755)
 for m in(ROOT/DS).glob('*.py'):
  if m.name!=CH:os.symlink(m,a/DS/m.name)
 A8(a/DS/CH,'def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["client_session_id"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for f in({_o:'x',B:None},{_o:'x',B:''}):
  l=EB([CK,str(a/Dr/_q),FD,V],inp=D(DQ(W(),AL,f,'k14')),cwd=_TMP,env=env)
  assert l.stdout.strip()==''
 for o in(CM,[]):
  assert oh.is_successful_onboard(oh.unwrap_tool_response({BL:{G:True,Ax:True,L:C,B:F,Ag:o}}))is True
 h=H8(D({FJ:CG}))
 assert Ds(h,{G:True,L:C,B:F,Ax:True})[_U]=='ok'
 k=Cr('fb94.jsonl');X(k,CG,('ufb94',t1),A1('k10',O('fb94'),CG,t1,'ufb94'))
 assert DA(_g({FJ:CG,GM:str(k)},h,V))==[BX('fb94')]
 g=IB('pytest --rootdir=tests tests/unit tests/test_b.py');e=[to._edited_test_token('tests/unit/test_a.py',S)]
 assert to._consume_matching_dirty_tests(e,g,S,outcome_emit=BD,output='FAILED unit/test_a.py::test_new - AssertionError\n'+Cn)is True
 assert e==[]
 b=W();AX(b,ts);i=Es();utime(Ao(b),(i,i))
 assert DM(b,'kidl94',A7,P(None,IF),Z(AF,'agent-disp-idle94')).returncode==0
 assert _M(b)[L]==AF
 assert GV(b,Cs,{B:'agent-disp-idle94',E3:'disp-idle'})is None
 d=W('pp94');_R(d,ts,{BM:d,AB:True})
 assert DM(d,'kpp94a',A7,P(None,IF),A9()).returncode==0
 assert _M(d)[AB]is True
 assert DM(d,'kpp94b',A7,Dm(),Z(AF,'agent-drv-pp94')).returncode==0
 assert _M(d)[L]==AF
 assert GV(d,Cs,{B:T,E3:'disp-adopted'})is None
def test_round95_sidecar_explic():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();e=W();i=HE(e)
 assert DN(i,Co,e,{BL:{F9:{G:True,Ax:False,_h:False,K:_9,B:T}}},{K:_9})=='refused_readonly_lookup'
 assert i.read_session(e)=={}
 assert DN(i,Co,e,{BL:{G:True,Ax:True,L:C,B:F,Ag:CM}},{Cz:True})==Bl
 assert i.read_session(e)[L]==C
 f=W();k=HE(f)
 assert DN(k,Co,f,{BL:{G:True,Ax:True,L:_9,B:T,Ag:[]}},{Cz:True})==Bl
 assert k.read_session(f)[L]==_9
 c=W('ch95');AX(c,ts);EO(c,T,_9,owner_uuid=C)
 assert AR(_q,DQ(c,BW,{K:C,Dl:True},'kdrv95'),env).returncode==0
 assert AR(_q,DQ(c,Cx,_I(Bq),'kch95'),env).returncode==0
 assert DM(c,'kch95',Cx,_I(Bq),{G:True,Cy:True,K:_9,B:Bq}).returncode==0
 assert Au(Cw(c),Bq)==_9
 assert DM(c,'kdrv95',BW,{K:C,Dl:True},{G:True,_h:True,K:C,B:CQ}).returncode==0
 assert _M(c)[B]==CQ
 assert EN(Bj)[Bu]is False
 assert EN("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")[Bu]is True
 d=W();l=DP(d,ts);X(l,d,('uct95',t1),Dk('kct1',Bj,d,t1,'uct95','ok\n'),AY('kct2','pytest tests/test_cat95.py -q',d,t1,'uct95','FAILED tests/test_cat95.py::test_a\n'+Cn))
 assert DW(l,d)==[BD]
 a='agy-long95-'+'a'*260;AG(GL(a).parent);II(GL(a),{'ts':Ej()});AD(a,'klg95')
 assert GL(a).exists()
 assert J4(a).exists()
 assert Av(DT,AK,BH,_ST,BE,a).returncode==0
 assert not GL(a).exists()
 assert not J4(a).exists()
 h=Ds(W(),{Fx:True,Ag:[{_Z:AV,AV:D({FO:'need traj','recovery':{Go:'trajectory_required','hint':'boot'}})}]})
 assert h[_U]=='trajectory_required'
 assert h['recovery_hint']=='boot'
 F4(_TMP,'self_95',ts);m=EX(AR(_q,DQ('self_95',BW,{},'ksf95'),env).stdout)
 assert CA in m[AO][Be]
 assert CA in str(_T({Et:'self_95',Ae:_B(EG,{})}))
 b=W();g=DP(b,ts);X(g,b,('uqh1',t1),Al('p'*70000,'message',t1),A1('kqh1',O('qh_old'),b,t1,'uqh1'));Gx(_TMP,_MP,token=None,g='auto')
 assert _g(_m(b,g),b,V,EF)==[]
 assert Ar(b)[J8].startswith('ht:')
 Gx(_TMP,_MP,token=GG,g='on');N(g,_e('uqh2',t2),A1('kqh2',O('qh_new'),b,t2,'uqh2'))
 assert DA(_g(_m(b,g),b,V))==[BX('qh_new')]
def test_round96_agy_coresident():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();b=W();h,o=EW(b,ts);H(o,'go',*_X(2,{Cz:True,EJ:EH},'k10',A9(),t1),*_E(4,'zco96','k11',t2));Fj(Fm(b,h,[_ST]),slot=b)
 assert sl.check_subagent_session_proof_entry(D({Et:b}),T)==('present',_9,'co_resident')
 assert _g(Fm(b,h,[_ST]),b,B6,_L)==[]
 assert G7(Ai(b,B6))[AC]is True
 g=W();m=Ds(g,{F9:{G:True,K:C,B:F,Ax:True},Ag:[{_Z:AV,AV:D({G:True,L:C,K:C,B:F,Ax:True})}]})
 assert m[_U]=='ok'
 assert _M(g)[L]==C
 f=W();n=Ds(f,{F9:{G:True,L:_9,Eu:{L:_9,B:T}},Ag:[{_Z:AV,AV:D({G:True,L:_9,B:T})}]})
 assert n[_U]=='ok'
 assert _M(f)[B]==T
 e='x'*257
 assert Ds(e,{G:True,L:C,B:F,Ax:True})[_U]=='ok'
 assert Ds(e,{G:True,L:_9,B:T,Ax:True})[_U]=='ok'
 a=W();AX(a,ts);i=Es();utime(Ao(a),(i,i))
 assert EX(AR(_q,DQ(a,AL,{_o:'hi'},'kidl96'),env).stdout)[AO][BB]==_v
 assert E4(Ee,{Af:a,_d:AL,Ck:{_o:'hi'}},D({Af:a}))[AO][BB]==_v
 assert E4(Ee,{Af:a,_d:DF+'search_shared_memory',Ck:{'query':'q'}},D({Af:a}))is None
 assert not sc._session_snapshot_path(_TMP,'kidl96').exists()
 c=W();AX(c,ts);d=AG(_TMP/'fk96');AG(d/Dr);AG(d/DS);A8(d/Dr/_q,Az(ROOT/Dr/_q));chmod(d/Dr/_q,0o755)
 for l in(ROOT/DS).glob('*.py'):
  if l.name!=Bv:A8(d/DS/l.name,Az(l))
 A8(d/DS/Bv,Az(ROOT/DS/Bv)+'\n_orig_res=reserve_session_cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None,include_clear_counters=False):\n replace_session_cache(p,{"uuid":"'+AF+'","client_session_id":"agent-b-race96","slot":"'+c+'","host_session_id":"'+c+'","schema_version":2,"prior_process":False},home_path=home_path)\n return _orig_res(p,home_path=home_path,include_clear_counters=include_clear_counters)\n');k=EX(EB([CK,str(d/Dr/_q),FD,V],inp=D(DQ(c,AL,{_o:'hi'},'kck96')),cwd=_TMP,env={**env,'CLAUDE_PLUGIN_ROOT':str(d)}).stdout)
 assert k[AO][Gq][B]=='agent-b-race96'
 assert G7(sc._session_snapshot_path(_TMP,'kck96'))['owner_uuid']==AF
def test_round97_idle_compact():
 import compaction_report as cr;B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=EP();g=Es();b=W();AX(b,ts);utime(Ao(b),(g,g))
 assert cr.build_payload(D({Af:b,'source':'compact'}),host=V,cwd=_ST)is None
 i=EB([CK,str(ROOT/Dr/'session-start'),FD,V],inp=D({Af:b,'source':'compact'}),cwd=_TMP,env={**env,IE:Dd,KG:HZ}).stdout
 assert 'resumed an earlier host process'in i
 assert ba.is_idle(Ao(b),b,C,F)is True
 a=W();AX(a,ts)
 assert AR(_q,DQ(a,AL,{_o:'hi'},'kck97'),env).returncode==0
 assert AR(EL,{Af:a,DY:'kck97',_d:AL,Ck:{_o:'hi'},D7:AI({G:True,Ef:Eg})},env).returncode==0
 utime(Ao(a),(g,g))
 assert ba.is_idle(Ao(a),a,C,F)is False
 d=W();AX(d,ts);chmod(Ao(d),0o644)
 assert AR(_q,DQ(d,AL,{_o:'hi'},'k644'),env).stdout.strip()==''
 assert not sc._session_snapshot_path(_TMP,'k644').exists()
 assert Ds(W(),{F9:{G:True,L:C,B:F,Ax:False,EY:{G5:False,Eh:F1}}})[_U]==Hm
 assert Ds(W(),{F9:{G:True,L:C,B:F,Ax:True,_h:True}})[_U]==Hm
 e=W();AX(e,ts)
 assert AR(_q,DQ(e,A7,{B:F,Dl:True},'krm97'),env).returncode==0
 assert DM(e,'krm97',A7,{B:F,Dl:True},{G:True,Ax:False,_h:True,K:C,Eu:{L:C,B:'agent-unproven-rot97'}}).returncode==0
 assert _M(e)[B]==F
 f=W();_R(f,ts,uuid=_9,csid=T,extra=Ab(f));k=HE(f);DN(k,DD,f,{BL:{G:True,K:C,B:F,Ef:Eg}},{B:F})
 assert Ed not in _M(f)
 c=W();h=DP(c,ts);X(h,c,('ucp97',t1),Dk('kcp1','cp seed.py tests/test_new97.py && pytest tests/test_old97.py -q',c,t1,'ucp97'),AY('kcp2',CB,c,t2,'ucp97',C0+Cn),AY('kcp3',CB,c,t3,'ucp97',C0+Cn))
 assert DW(h,c)==[BD]
 assert EN('python3 -c "p=Path(\'tests/test_seq97.py\');p.write_text(\'x\');p=Path(\'README.md\')"')[Bu]is True
 assert EN('python3 -c "p=Path(\'README.md\');p.write_text(\'x\');p=Path(\'tests/test_seq97.py\')"')[Bu]is False
def test_round98_idle_proofless():
 import identity_sidecar as isc;B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=EP();g=Es();a=W();p,q=EW(a,ts);H(q,'go');utime(Ao(a),(g,g))
 assert E4(V,{Af:a,_d:Cs,Ck:{E3:'s'}},D({Af:a}))[AO][BB]==_v
 assert E4(Ee,{Af:a,_d:DZ,Ck:At(DD,{_o:'x'})},D({Af:a}))[AO][BB]==_v
 assert _T(Ac(a,p,An,{_o:'x'}))==BV
 assert _T(Ac(a,p,K8,{'query':'q'}))==BV
 assert E4(V,{Af:a,_d:AL,Ck:{B:F,_o:'x'}},D({Af:a}))is None
 b=W();AX(b,ts);m=HE(b);ev=threading.Event();dn=threading.Event()
 def _post_sg(_u,pl,*_r):
  if pl.get(Ak)==Co:ev.set();dn.wait(3);return({BL:{G:True,K:C,B:CR,_h:True,EY:CJ}},1,'')
  return({BL:{G:True,K:C,B:F,Ef:Eg}},1,'')
 _MP.setattr(isc,'_post_json',_post_sg);rs=[];th=threading.Thread(target=lambda:rs.append(m.tool_call({Ak:Co,DX:{K:C,Dl:True}},headers={})));th.start();ev.wait(3)
 assert m.tool_call({Ak:DD,DX:{_o:'mid'}},headers={})[0]==200
 dn.set();th.join(3)
 assert rs[0][1]['sidecar']['identity_cache_update']==Bl
 assert _M(b)[B]==CR
 c=W();AX(c,ts);n=HE(c);_MP.setattr(isc,'_post_json_any',lambda*_a:(_R(c,ts,uuid=_9,csid=T,extra=Ab(c)),({BL:{G:True,Ef:Eg},'id':1},200,1,''))[1]);n.mcp_proxy({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{Ak:DD,DX:{_o:'late'}}},headers={},path='/mcp/')
 assert Ed not in _M(c)
 _MP.setattr(isc,'submit_checkin',lambda**_k:(_R(c,ts,uuid=AF,csid='agent-tc98-b',extra=Ab(c)),'sent')[1]);n.turn_checkin({_o:'tc'},headers={})
 assert Ed not in _M(c)
 d=W();u_rsp={G:True,_h:True,Eu:{L:_9,B:T}}
 assert DM(d,'kru98',BW,{K:C,Dl:True},u_rsp).returncode==0
 assert not Ao(d).exists()
 assert DN(HE(d),Co,d,{BL:{G:True,_h:True,K:_9,B:T}},{K:C,Dl:True})==IN
 e=W();r,w=_G(e);H(w,'go',*BR(2,{K:C,Dl:True},'k10',u_rsp,t1),*_X(4,{B:F,Dl:True},'k11',{G:True,Ax:False,_h:True,K:C,Eu:{L:C,B:T}},t2),*_E(6,'zag98','k12',t3));Fj(Fm(e,r,[_ST]),slot=e)
 assert not Ao(e).exists()
 assert Bc(_J(e,r,[_ST]),e,bound=True)[1][AC]is True
 f=W();_R(f,ts,{BM:f,FI:'v1.secret-98'})
 assert AR(_q,DQ(f,AL,{_o:'hi'},'kck98a'),env).returncode==0
 assert AR(EL,{Af:f,DY:'kck98a',_d:AL,Ck:{_o:'hi'},D7:AI({G:True,Kj:{HP:True}})},env).returncode==0
 assert Ed not in _M(f)
 assert AR(_q,DQ(f,AL,{_o:'hi'},'kck98b'),env).returncode==0
 assert AR(EL,{Af:f,DY:'kck98b',_d:AL,Ck:{_o:'hi'},D7:AI({G:True,Ef:Eg})},env).returncode==0
 assert Ed in _M(f)
 h=W();x=DP(h,ts);X(x,h,('usm98',t1),AY('ksm1','cp seed.py tests/test_same98.py && pytest tests/test_same98.py -q',h,t1,'usm98',Bw+Cn),AY('ksm2','pytest tests/test_same98.py -q',h,t2,'usm98',Bw+Cn))
 assert DW(x,h)==[BD]
def test_round99_idle_resume_and_codex_uuid():
 B9();_,ts,t1,t2,t3,t4=_i(50,40,30,20,10);g=Es();a=W();AX(a,ts);ba.touch(a,C,F);utime(Ao(a),(g,g));utime(ba.activity_path(a),(g,g));dm=E4(V,{Af:a,_d:AL,Ck:{_o:'x'}},D({Af:a}))
 assert 'pass client_session_id explicitly'in dm[AO][Be]
 assert DM(a,'kir99',BW,{B:F,Dl:True},{G:True,K:C,B:F,_h:True,EY:CJ}).returncode==0
 assert ba.is_idle(Ao(a),a,C,F)is False
 assert E4(V,{Af:a,_d:AL,Ck:{_o:'x'}},D({Af:a}))[AO][Gq][B]==F
 b=W('io99');_R(b,ts,{BM:b,B4:D8});utime(Ao(b),(g,g))
 assert DM(b,'kio99',BW,{Cz:True},{G:True,K:AF,B:'agent-io99',Cl:DI}).returncode==0
 assert _M(b)[B4]==GI
 c=W();AX(c,ts)
 assert Ds(c,{F9:{G:True,K:_9,Ax:True}})[_U]==Hm
 assert _M(c)[L]==C
 d=W();p=DP(d,ts);X(p,d,('ucu99',t1),Eq(d,'ucu99',Dm(),D(A9()),t1),GS(d,'ucu99',{K:_9,Dl:True},D({G:True,_h:True,K:C,B:F,EY:CJ}),t2),Y('kcu1','ucu99','zcu99',d,t3))
 assert _g(_m(d,p),d,V,_L)==[]
 assert Ar(d)[AC]is True
 e=W();q=DP(e,ts);X(q,e,('ucf99',t1),GS(e,'ucf99',{K:_9},D({G:True,_h:True,K:_9,B:T,EY:CJ}),t1),Y('kcf1','ucf99','zcf99',e,t2))
 assert _g(_m(e,q),e,V,_L)==[]
 assert Ar(e)[AC]is True
 f=W();r=DP(f,ts);X(r,f,('uor99',t1),Dk('kor1','pytest tests/test_ord99.py -q && cp seed.py tests/test_ord99.py',f,t1,'uor99'),AY('kor2',CC,f,t2,'uor99',C1+Cn),AY('kor3',CC,f,t3,'uor99',C1+Cn))
 assert DW(r,f)==[BD]
def test_round100_idle_reads_rejected_id_agy_cmp_and_win():
 B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g))
 assert E4(V,{Af:a,_d:DF+IV,Ck:{}},AS(a))is None
 assert E4(Ee,{Af:a,_d:DF+'get_governance_metrics',Ck:{}},AS(a))is None
 assert E4(Ee,{Af:a,_d:DZ,Ck:At('dialectic',{Gw:JR})},AS(a))is None
 assert E4(Ee,{Af:a,_d:DZ,Ck:{_d:DD,B:F,DX:{B:None,_o:'x'}}},AS(a))[AO][BB]==_v
 b=W();BI(Ao(b),{**FW(b,C,F,KL,ts),BM:b})
 assert EX(AR(_q,DQ(b,BW,{Cz:True},'krj100'),env).stdout)[AO][BB]==_v
 assert E4(Ee,{Af:b,_d:DZ,Ck:At(Co,{Cz:True})},AS(b))[AO][BB]==_v
 assert AR(CS,AH(b,'krj100',BW,{Cz:True},AI(A9())),env).returncode==0
 assert _M(b)[L]==C
 assert _M(b)[AB]is True
 c=W();p,q=EW(c,ts);H(q,'go',*JJ(2,'cp seed.py tests/test_ac100.py && pytest tests/test_ac100.py -q','kac1',t1,C2+Cn,code=1),*JJ(4,'pytest tests/test_ac100.py -q','kac2',t2,C2+Cn,code=1))
 assert H6(Fo(p,c))==[BD]
 d=W();u,v=EW(d,ts);H(v,'go',*BR(2,{K:C},'k10',{G:True,_h:True,K:C,B:'agent-rot100',EY:CJ},t1));Fj(Fm(d,u,[_ST]),slot=d)
 assert _M(d)[B]=='agent-rot100'
 assert to._normalize_host_cwd('file:///C:/Users/dev/repo')==(C3,False)
 assert to._normalize_host_cwd('C:\\Users\\dev\\repo')==(C3,False)
 assert EN(['.venv\\Scripts\\pytest.exe','C:\\Users\\dev\\repo\\tests\\test_win.py','-q'],cwd='C:\\Users\\dev\\repo')['targets']==['tests/test_win.py']
 assert EN('.venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win.py -q',cwd=C3)['targets']==['tests/test_win.py']
 _MP.delattr(os,'geteuid',raising=False);_MP.delattr(os,'getuid',raising=False);_MP.delattr(os,'O_NONBLOCK',raising=False)
 assert to._read_private_file_text(Ao(b))!=''
 GJ(Fi(_TMP)/k9)
def test_round101_idle_marked_unbound_checkin_and_snapshot_slot():
 B9();_,ts,t1,t2,t3=_i(40,30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g));id_d=E4(V,{Af:a,_d:BW,Ck:{}},AS(a))
 assert 'check_working_state directly'not in id_d[AO][Be]
 assert E4(Ee,{Af:a,_d:DF+GI,Ck:{Gw:'archive',E1:'target-ag'}},AS(a))[AO][BB]==_v
 assert E4(Ee,{Af:a,_d:DZ,Ck:At(GI,{Gw:'archive',E1:'target-ag'})},AS(a))[AO][BB]==_v
 assert ba.mark(_ST,AS(a))=='marked_prior_process'
 assert _M(a)[Dz]=='idle'
 assert E4(Ee,{Af:a,_d:Cs,Ck:{E3:'s'}},AS(a))[AO][BB]==_v
 assert E4(V,{Af:a,_d:DF+IV,Ck:{}},AS(a))is None
 assert DM(a,'km101',A7,{Cz:True},{G:True,K:AF,B:'agent-m101',Ax:True}).returncode==0
 assert _M(a)[L]==AF
 assert _M(a)[AB]is False
 assert E4(V,{Af:a,_d:AL,Ck:{_o:'ok'}},AS(a))[AO][Gq][B]=='agent-m101'
 b=W()
 assert DM(b,'knc101',A7,{Cz:True},{G:True,K:_9,Ax:True}).returncode==0
 assert not Ao(b).exists()
 c=W();AX(c,ts);Av(HU,BH,_ST,BE,c,HR,'a.py',env)
 assert AR(_q,DQ(c,AL,{_o:'hi'},'kub101'),env).returncode==0
 assert AR(EL,AH(c,'kub101',AL,{_o:'hi'},AI({G:True,'status':'unbound','unbound_reason':{Go:KB}})),env).returncode==0
 assert Ed not in _M(c)
 assert EX(Av(JR,Ic,BH,_ST,BE,c,env).stdout)[Fc]==1
 d=W();e=W();AX(d,ts)
 assert Av('snapshot-session',BH,_ST,BE,d,'--event-id','sh101',env).returncode==0
 sp=sc._session_snapshot_path(_TMP,'sh101')
 assert sp.exists()
 assert sc.consume_snapshot_and_record_subagent_proof(_TMP,e,'sh101',T,_9)is False
 assert sp.exists()
 assert AR(CS,AH(e,'sh101',A7,{Cz:True,EJ:Hx},AI(A9())),env).returncode==0
 assert sp.exists()
 f=W();r=DP(f,ts);X(r,f,('u101',t1),Dk('kc101a','cp seed.py tests/test_new101.py && pytest tests/unit -q',f,t1,'u101'),AY('kc101b',C7,f,t2,'u101',Bx+Cn),AY('kc101c',C7,f,t3,'u101',Bx+Cn))
 assert DW(r,f)==[BD]
def test_round102_anchored_idle_peek_order_clear_and_win_locks():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g))
 assert E4(Ee,{Af:a,_d:DF+'knowledge',Ck:{'action':'audit'}},AS(a))[AO][BB]==_v
 assert E4(Ee,{Af:a,_d:DF+'knowledge',Ck:{'action':'notices'}},AS(a))[AO][BB]==_v
 assert E4(Ee,{Af:a,_d:DF+'dialectic',Ck:{}},AS(a))is None
 assert E4(Ee,{Af:a,_d:DF+'calibration',Ck:{}},AS(a))is None
 Hl();_MP.setenv(J6,'1');_MP.setenv(J3,'agent:/thread-102');_MP.setenv(J1,str(hQ()));dm=E4(Ee,{Af:a,_d:Cs,Ck:{E3:'s'}},AS(a))
 assert 'never force_new=true'in dm[AO][Be]
 _MP.delenv(J6,raising=False);_MP.delenv(J3,raising=False);_MP.delenv(J1,raising=False);_MP.delenv(Hp,raising=False)
 assert AR(CS,AH(a,'kwk102',BW,{B:F,'resume':True},AI({G:True,'resumed':True,K:C,B:F,EY:{G5:False,Eh:F1}})),env).returncode==0
 assert ba.is_idle(Ao(a),a,C,F)is True
 b=W()
 assert AR(CS,AH(b,'kub102',BW,{B:'c-dead'},AI({G:True,'status':'unbound','next_action':{'tool':'start_session'},Eu:{L:_9,B:T}})),env).returncode==0
 assert not Ao(b).exists()
 c=W();AX(c,ts);EO(c,T,_9,owner_uuid=C);cxbs=DF+'bind_session'
 assert AR(_q,DQ(c,cxbs,{B:Br},'kpk1'),env).returncode==0
 assert AR(_q,DQ(c,cxbs,{B:Bg},'kpk2'),env).returncode==0
 assert AR(CS,AH(c,'kpk1',cxbs,{B:Br},AI({G:True,Cy:True,K:C,B:Br})),env).returncode==0
 assert AR(CS,AH(c,'kpk2',cxbs,{B:Bg},AI({G:True,Cy:True,K:C,B:Bg})),env).returncode==0
 assert _M(c)[B]==Bg
 assert AR(_q,DQ(c,cxbs,{B:Bs},'kpk3'),env).returncode==0
 assert AR(_q,DQ(c,cxbs,{B:Bh},'kpk4'),env).returncode==0
 assert AR(CS,AH(c,'kpk4',cxbs,{B:Bh},AI({G:True,Cy:True,K:C,B:Bh})),env).returncode==0
 assert AR(CS,AH(c,'kpk3',cxbs,{B:Bs},AI({G:True,Cy:True,K:C,B:Bs})),env).returncode==0
 assert _M(c)[B]==Bh
 assert AR(_q,DQ(c,cxbs,{B:Bt},'kpk5'),env).returncode==0
 assert AR(_q,DQ(c,cxbs,{B:Bi},'kpk6'),env).returncode==0
 assert AR(CS,AH(c,'kpk5',cxbs,{B:Bt},AI({G:True,Cy:True,K:C,B:Bt})),env).returncode==0
 assert AR(CS,AH(c,'kpk6',cxbs,{B:Bi},AI({G:True,Cy:True,K:C,B:Bi})),env).returncode==0
 assert _M(c)[B]==Bi
 d=W();dp=AX(d,ts);orig_acg=scio.advance_clear_generation_unlocked;_MP.setattr(scio,C5,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 with raises(OSError):scio.clear_session_cache(dp,home_path=dp)
 assert scio.home_session_mirror_is_valid(dp)is True
 _MP.setattr(scio,C5,orig_acg);e=W();r=DP(e,ts);X(r,e,('u102',t1),{_Z:Gm,Gn:t1,I4:{_Z:FZ,FJ:e,Db:'u102',HD:{'id':'fcr','type':'FileChange','status':'rejected','path':'tests/test_rj102.py'}}},AY('kfc102','pytest tests/test_rj102.py -q',e,t2,'u102','FAILED tests/test_rj102.py::test_a\n'+Cn))
 assert DW(r,e)==[BD]
 class _FakeMs:
  LK_NBLCK=1;LK_UNLCK=2;held=False
  @classmethod
  def locking(cls,_fd,mode,_n):
   if mode==1:
    if cls.held:raise OSError('busy')
    cls.held=True
   else:cls.held=False
 _MP.setattr(to,'fcntl',None);_MP.setattr(to,'msvcrt',_FakeMs);_MP.setattr(sl,'_fc_sl',None);_MP.setattr(sl,'_ms_sl',_FakeMs)
 with to._flock_exclusive_file(_TMP/'w102.lck',timeout_s=0.01,err_msg='busy102'):
  assert _FakeMs.held is True
  with raises(TimeoutError):
   with to._flock_exclusive_file(_TMP/'w102.lck',timeout_s=0.01,err_msg='busy102'):pass
 assert _FakeMs.held is False
 sfd=sl._acquire_subagent_lock(_TMP/'sl102.lck',timeout_s=0.01)
 assert isinstance(sfd,int)and sfd>=0 and _FakeMs.held is True
 assert sl._acquire_subagent_lock(_TMP/'sl102.lck',timeout_s=0.01)is None
 sl._release_subagent_lock(sfd)
 assert _FakeMs.held is False
