'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;BC='Command exited with code 0.\n\nCommand output:\n';Kp='-1111-4222-8333-444444444444';import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;z='32cf1877-8670-465e-bae5-9357c1a96f14';C='c9e0ec04-30e8-42cf-b771-362e159bab5e';F='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;FC=time;JU=scio.update_session_cache;IS=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;B='client_session_id';S='/workspace';K='agent_uuid';BY='schema_version';BZ='start_session';AC='foreign_tainted';AW='resolved_after_s';B5='%Y-%m-%dT%H:%M:%SZ';Af='session_id';Ba='step_index';AB='prior_process';BH='--workspace';_j='test_passed';Dy='UNITARES_OPERATOR_TOKEN';D6='bind_session';Et='conversationId';B4='onboard_origin';Ad='run_command';_q='pre-governance-call';CS='post-identity';Dz='prior_process_reason';Ck='tool_input';D7='tool_response';DY='tool_use_id';_d='tool_name';Ho='ambiguous_output';EF='skip_disabled';HF='lineage_state';EY='identity_assurance';Eu='bound_identity';F9='structuredContent';EZ='mcp_unitares-governance_';DF='mcp__unitares-governance__';AM=EZ+'start_session';An=EZ+'sync_state';EG=EZ+'identity';IT=EZ+'bind_session';B7=EZ+'use_tool';DG=EZ+'check_working_state';A7=DF+'start_session';AL=DF+'sync_state';BW=DF+'identity';Cx=DF+'bind_session';DZ=DF+'use_tool';DH='unitares-governance';D8='harness_backstop';Ea='server_rejected';G='success';V='codex';G9='[test-cache] MISS\n1 passed in 0.1s\n';Ag='content';EC='decision';DR='PLANNER_RESPONSE';Cl='identity_status';EH='explicit';GA='MAX_GAP_BIND_SCAN_BYTES';AO='hookSpecificOutput';DX='arguments';GW='retryable_failure';FD='--host';Co='identity';DD='sync_state';Do='cache_bound_at';_o='response_text';HG='2 passed in 0.1s\n';AZ='targets';Eb='.system_generated';BE='--slot';Ae='toolCall';_U='status';BB='permissionDecision';BM='host_session_id';_h='resumed';Bd='overwrite';E0='completed';FE='CommandExecution';Hp='UNITARES_HOOK_HOST_PID';FA='bound_at';AK='session';GX='prefix_verify_next_block';FF='scan_incomplete';Dp='detail';E1='agent_id';E2='session_123';GB='_explicitly_unproven';G5='caller_proven';FG='utf-8';Ax='is_new';FH='_step_bound_at';EI='antigravity';IO='parent_agent_id';Da='USER_INPUT';IU='session_cache.py';FI='continuity_token';EJ='spawn_reason';BD='test_failed';AF='22222222-2222-4222-8222-222222222222';FX='command';Ev='session.123';JV='_state_lock';FY='slot_collision';GY='ambiguous_compound';GC='disabled_skip_until_offset';HH='_recompute_prefix_shas_for_rewinds';BU='offset';Hq='2026-12-25T12:00:01+00:00';Hr='2026-12-25T12:00:00+00:00';FJ='thread_id';GZ='/workspace/repo-a';Ga='credentials_withheld';IV='check_working_state';GD='rebind_refused';FZ='item_completed';Fa='session+123';Ec='user_input';FK='output.txt';Fb='outcome_type';HI='rejected_host_proc';Ew='UNITARES_TEST_OUTCOMES';IW='UNITARES_OPERATOR_TOKEN_FILE';BL='result';Gb='aggregated_output';EK='allow';Fu='SYSTEM_MESSAGE';Hs='cursor_prefix_sha256';Ht='UNITARES_SECRETS_ENV';Db='turn_id';DI='created';GE='_non_binding';HJ='rejected_binding';Hu='session_resolution_source';IX='2026-12-25T11:59:00+00:00';Hv='orchestrated_resume';Ex='response';Fv='scope_keys';GF='review.demo';Dl='resume';E3='summary';GG='op-token';EL='post-checkin';Gc='completed_at';L='uuid';E='type';_f='none';_l='emit';A5='tool';Cm='slot';AA='sent';Cy='bound';_v='deny';Hw='failed';Ak='name';Fw='--json';Hx='subagent';JW='./scripts/dev/test-cache.sh --quick';Ey='call_id';Ez='RUNNING';HK='_positive_mint';Cz='force_new';FL='exit_code';HC='kwargs';DS='scripts';FM='GENERIC';HL='resume_failed';Gd='cold_gap_scan';HM='agent-current';IY='rejected_coincidental';JX='_superseded_by_in_turn_eviction';AV='text';IZ='GAP_SCAN_CHUNK_BYTES';IP='session_1';Ed='last_checkin_ts';Hy='completed_at_ms';Ee='claude';Fc='edit_count';Ia='_PREFIX_BLOCK_BYTES';Ge='UNITARES_OUTCOME_UNIX_SOCKET';Hz='/usr/bin:/bin:/usr/local/bin';Gf='transcriptPath';I0='requested_csid';Ib='explicit_client_session_id';Ic='milestone';Id='file:///workspace';Ie='ANTIGRAVITY_APP_DATA_DIR';Dc='kind';IQ='pao';Fd='device';HN='tool_calls';HO='compaction';I1='item_started';JY='_server_proven_identity';HP='refused';Gg='sessions';If='XDG_CONFIG_HOME';JZ='observed_injected_csid';Ja='file:///workspace/repo';Gh='UNITARES_OUTCOME_TOKEN';FN='steps';DT='clear';Ig='call_1';HQ='monotonic';Gi='secrets.env';I2='review_demo';I3='review+demo';HR='--file-path';Jb='artifactDirectoryPath';EM='DONE';HS='Content-Length';Jc='2026-12-20T00:00:00Z';Fe='inode';FO='error';Ef='verdict';Eg='proceed';I4='payload';GH='--merge';Kq='t-dis-bind';Ih='mcp_tool_call';Ii='agent-foreign';Jd='secret-bind-csid-54';Je='binding_incarnation';Jf='_trusted_transcript';Jg='1 passed in 0.10s\n';Jh='1 passed in 0.01s\n';HT='|evicted';Ji='secret-raw-csid-53';Jj='explicit_sent_csid';MY='3 passed in 0.1s\n';HD='item';HU='bump-edit';TMO='uncertain_timeout';HV='permanent_failure';Jk='excluded_turn_ids';Jl='cursor_block_shas';Jm='_lineage_rejected';Gj='--stamp';Ij='sidecar_r68';Ik='rejected_at';Il='r70-cdx-amb';Kr='use_tool';I5='stepless';I6='/bin/zsh';Im='suppress_reason';Jn='agent-sibling-b';Jo='agent-new-owner';In='renumbered';Io='agent-sb-b';Jp='workspacePaths';Kj='raw_governance';Jq='partial_failed';Kk='turn-1';HW='server';HX='pytest';HY='.codex';Eh='tier';Gk='start';Ks='t-proof';I7='records';Fx='isError';I8='session.1';Jr='call_mcp_tool';Ff=lambda home=None,**k:to.resolve_operator_token(_TMP if home is None else home,**k);D9=time.monotonic;MZ=to.advance_and_classify;EX=json.loads;chmod=os.chmod;EN=to.extract_command_metadata;Fy=she._extract_onboard_response_from_generic;Kt=subprocess.run;Gl=to._extract_codex_tool_response_text;Au=sl.lookup_subagent_session_proof;EO=sl.record_subagent_session_proof;BT='post_failed';Ei='apply_patch';Cp='q.jsonl';ED='r.jsonl';B6='agy';G6='s.jsonl';_z=f'{z}-a0';A2=f'{z}-a2';Dx='\n';AN=f'{z}-a3';HZ='off';B3=f'{z}-a4';Js='{"session_id":"session-1"}';Fg='set';Gm='event_msg';Gn='timestamp';Fh='Success.';Jt='team_1';Ku='t.jsonl';I9='cwd';Dq=f'{z}-a5';Ip='csid-clr80';JR='get';FP='HOME';F0='PATH';F1='weak';Ju='agent_message';Go='reason';Ha='output';MS='u.jsonl';Kv='turn 2';Gp='work';MT='sample_1';Iq='archived';IA='passed';Gq='updatedInput';Ir='checkins.log';Jv='CommandLine';Jw='ITIMER_REAL';Ma='agent-b-new';Is='agy-app';It='phantom';Iu='mig.123';Iv='turn_fp';MU='agent-f';Kw='t-rot';Kl='uaz';Km='uaA';Kx='cf-a';GI='agent';Jx='rebind_seq';Jy='created_at';Jz='next_state';K0='agent-sw-b';K1='ServerName';K2='error_code';Dr='hooks';K3='uncertain_http_5xx';Ky='outcome-tracker-withheld.jsonl';Iw='read_bound';F2='my_slot';MV='team_2_84';Kz='authorization_safe_urlopen';L0='http://127.0.0.1:8767';Ix='127.0.0.1';Hb='Command exited with code 1.\n\nCommand output:\n';Gr='\nTool is running as a background task with task id: ';JS='<SYSTEM_MESSAGE>\n[Message] timestamp=';_TMP=_MP=_ST=None;BV={EC:EK};Dm=lambda:P(C,EH);Cq=lambda:W('a1');IB=lambda x:EN(x,cwd=S,require_cwd_for_scope=True);Nh='pytest tests/test_';O8='agent-c9e0ec04-30e-';O9='tests/test_';OA='agent-';OB=' passed in 0.';OC='UNITARES_';OD='transcript';OE='-2222-4333-8444-555555555555';OF='client_session_id';OG='disabled';OH='session';OI='identity';OJ='1 failed in 0.';OK='skip_untrusted_remote_server';OL='./scripts/dev/test-cache.sh';OM='workspace';ON='rollout.jsonl';OO="The tool's output was trunca";OP='advance_clear_generation_unl';OQ='refused_weak_assurance';OR='http://localhost:8767';OS='narrow-';OT='foreign';OU='<SYSTEM_MESSAGE>';OV='--client-session-id';OW='agent:/thread-';OX='target-ag';OY='tool_call';OZ='governance';Oa='C:\\Users\\dev\\repo';Ob='harness_outcome_';Oc='dispatch';Od='HIGH content=Task id "';Ph='\n1 failed in 0.1s\n';Pi='FAILED ';Pj='--client-secret';Pk='PYTEST_ADDOPTS';Pl='.py::test_';Pm='.py && pytest ';Pn=' --quick -- ';Po='.py -q';Pp='payment_declined';Pq='def test_x(): assert ';Pr='--junitxml=';Ps='= 140 passed in 9.80s =====\n';Pt='--something-unrecognized ';Pu='--rootdir=tests';Pv='cd "$TMPDIR/demo" && ';Pw='UV_ENV_FILE=/tmp/x.env ';Px='Stop hook blocked terminatio';Py='UV_WORKING_DIR=/tmp/x ';Pz='. You can find the full';Q0='cp seed.py ';Q1='/workspace/';Q2='cd /tm*/demo && ';Q3='path=/tmp/evil';Q4='tests/';Q5='_session_';Q6=' failed in 0.';Q7='auth.py';Q8='cirwel-legacy-tok';Q9='include_clear_counters';QA='scratch/';QB='cd /tmp && ';QC='pytest';QD='Created At: ';QE='failure';QF='-c /tmp/pytest.ini';Oe=Q4+'test_';Of=Pl;Og='.venv/bin/';Oh='.jsonl';Oi=Po;Oj='python3 -m ';Ok=Pi;Ol='[test-cache] ';Om='uv run ';On='--collect-only';Oo='SYSTEM_MESSAGE>';Op=' passed in 0.';Oq=Q4+'integration';Or='* Begin Patch\n*** Add File: ';Os='secret_test.py';Ot=' output in a file at file://';Ou='OUTPUT_PREFIX_OVERFLOW__';Ov='python3';Ow='search_shared_memory';Ox='list_tools';Oy='rejected';Oz='77777777';P0='unbound';P1='ORCHESTRATED';P2='action';P3='status';P4='/tmp/demo';P5=Q0;P6='export ';P7=Pp+'.py';P8=QC;P9='agent-';PA='/dev/null';PB='waiting for ';PC='/project';PD='kck103';PE='1 error in 0.1s\n';PF='/tmp/test_scratch.py';PG='store_finding';PH='metadata';PI='_resolve_miss';PJ='pid:999999:other';PK='state_summary';PL='started_at_ms';PM='refused';PN='turn_seq';PO='batch_id';PP='demo.py -q # expect';PQ='cfg-fallback-tok';PR='legacy-stale-tok';PS='explicit';PT='2026-12-2';PU='resume';PV='other-';PW='onboard';PX='OPERATOR_TOKEN=';PY='e2e-op-token';PZ='1 failed';Pa='/var/folders/ab/cd/T/';Pb='truncated';Pc='ledger_error';Pd='cws-wh';Pe='takeover';Pf='source';Pg=','+Q9+'='
@pytest.fixture(autouse=True)
def _fx(tmp_path,monkeypatch):global _TMP,_MP,_ST;_TMP=tmp_path;_MP=monkeypatch;_ST=str(tmp_path);monkeypatch.setenv('UNITARES_TEST_OUTCOMES','on')
def Ds(s,r,**k):return ID(server_url=J7,agent_name='ag',model_type=V,workspace=_TMP,slot=s,post_json=(r if callable(r)else(lambda*_a:(r if isinstance(r,dict)and BL in r else{BL:r}))),**k)
from identity_sidecar import ForeignSlotProofError,IdentitySidecar
def HE(s,**k):return IdentitySidecar(workspace=_TMP,server_url=J7,agent_name='ag',model_type=V,default_slot=s,**k)
Fz=sl.extract_subagent_mint_proof;Hc=she._parse_onboard_json_lines_detailed;L1=she._recover_agy_identity_with_status;GJ=to._prune_stale_cursor_files;Gs=to._cursor_state_lock_path;Hd=to._parse_token_from_env_text;IC=sl._subagent_proof_ledger_path;GK=to._disabled_marker_path;utime=os.utime;approx=pytest.approx;Iy=she.record_agy_pretool_injection;Hn=json.dumps;Fi=to._analysis_dir;FQ=os.replace;K4=OU+'\n'+Px+'n: fix lint\n</'+Oo;Fj=lambda p,workspace=None,slot=z,**k:she.recover_agy_identity_from_transcript(p,workspace=(_TMP if workspace is None else workspace),slot=slot,**k);hv=to.CURSOR_RETENTION_S;K5=to._is_provable_pre_send_connect_error;Ej=time.time;hy=BC+'4'+Op+'10s\n';Iz=api.write_pending_notice;J0=sl._subagent_lock_path;Gt=she.load_agy_pretool_injections;E4=gci._decide;K6=she._open_agy_pretool_lock_fd;K7=sb.canonical_inner_tool_name;L2='ERROR collecting '+O9+'a.py\n'+PE;j=os.stat;L3=Nh+'a'+Pm+Oe+'b.py';hJ=os.environ;L4=OL+Pn+'-m smoke';L5=Nh+'user'+Of+'login[first] -q';K8=EZ+Ow;L6='_inspect_current_turn_agy_onboards_internal';L7=Og+Nh+'real_uri'+Oi;hP=os.close;hQ=os.getpid;L8=Nh+'a.py '+Oe+'b'+Po;FR=she._RECOVER_COMMITTED;hT=os.O_CREAT;Cs=DF+PG;L9=Nh+'user.py -k login -q';LA='__'+OC+Ou+'\n';ID=oh.run_onboard;LB=to._extract_valid_agy_binding_response;PYO=P8+' -o python_files=test_good.py';h0=os.O_RDWR;LC=EZ+Ox;h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;LD=she._compute_agy_turn_fp_from_lines;LE=sl._has_matching_agy_pending_notice;LF=to._prune_stale_resolution_ledgers;J1=OC+P1+'_OWNER_PID';LG='===== 9'+OB+'44s =====\n';J2=sl.colliding_slot_owner_for_hook;Gu=lambda w,r=None:(sl.load_usable_session_for_hook(_TMP,w)if r is None else sl.load_usable_session_for_hook(w,r));GL=she._agy_turn_mint_marker_path;LH='Hello from 0664 '+OD+'.';LI='=== 1'+OB+'10s ===\n';LJ='=== '+OJ+'10s ===\n';pob=she._parse_onboard_json_lines;J3=OC+'CLIENT_SESSION_ID';LK='stable'+Q5+'id_'+Oy;J4=she._agy_pretool_inject_path;LL=PT+'5T12:00:02+00:00';J5='_read_agy_'+OD+'_tail';iF=to.time;iG=os.open;LM=to._file_prefix_tail_sha256;LN='extract_command_'+PH;LO=OG+'_scan_incomplete';LP=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;LQ=api.handle_pre_invocation;LR='_slot_bound_'+OD;LS=Nh+'a.py';LT='_disabled_sidecar_lock';K9='simulated lock timeout';LU=OH+'-session_1.json';LV=PU+'_rejected_reason';LW='pending_codex_id_calls';KA=sl.load_session_for_hook;LX=OC+'SECRETS_FILE';LY='classify_test_command';J6=OC+P1;J7=OR;LZ=she.normalize_stop_hook;JT=to._HelperBudgetTimeout;La=PT+'0T00:00:10Z';Lb='collect_agy_commands';Lc='late-started-under-a';Ld=OD+Oh+'.new';Le=OD+Oh+'.rot';J8=OG+'_tail_sha256';Gv=OC+'CHECKIN_LOG';KB=OH+PI;jr=to.RESOLUTION_WINDOW_S;KC=to._csid_sha;Lf='2'+OB+'10s\n';Lg='1'+OB+'20s\n';J9=OJ+'10s\n';IE=OC+'SERVER_URL';Lh=OV;Li='1'+OB+'05s\n';Lj=Oy+'_cross_role';Dd='http://127.0.0.1:9';Lk=OG+'_file_size';JA='leg+53';KD='last_step';JB='post-stop';Ll='1'+OB+'2s\n';KE='owner.dot';KF=OX;Lm='dialectic_reviewer';MW='comp_1';Ln=OA+'earlier-csid';Gw=P2;KG=OC+'CHECKINS';Lo=OW+'r46';Lp=PE;Lq='auto_injects_csid';Lr='agy_cold_gap_scan';Ls='IDENTITY_REQUIRED';KH=OD+Oh;KI='unitares';KJ='analysis';KK='red_step';Lt='test_outcomes.py';Lu=OA+'outer-csid';Lv='pre-mint-gap-cmd';KL=PJ;Mb='t-mc-cur';KM='e6600001';KN='csid-ch2';JC='application/json';IF=Oc;KO='ToolName';KP=PV+'ag';Lw=OA+'unverified';Lx='call-pre-bind-ms';GM=OD+'_path';Ly='surface_context';Lz='op-secret-token';Kn='tp3';IG='brain';M0=OW+'1';M1='/'+OM+'/repo';M2='turn_'+OD;KQ='server_inferred';M3='conv-untr-named';M4='ambiguous_shell';M5='seen_bound_uuid';JD=time.perf_counter;k9=to.CURSOR_DIRNAME;M6=sb.flatten_kwargs;Mc='alpha.1';M7=OS+'out-tok';M8=Os;M9='conv-untr-bare';MA='conv-ws-forged';MB='known_turn_ids';MC='dis-inflight-1';MD='response_item';KR=PG;Md='turn-a';ME='task_started';JE='Content-Type';MF='_snapshot_agy_clear_guard';KS='slot_demo82';Me='{"ts":1}';KT='codex:s1:u1';KU=timezone.utc;Ft=datetime.now;Fk=sys.executable;He=http.server;G0=OO+'ted due to being too long'+Pz+Ot;Hf=OO+'ted'+Pz+Ot;F3='**'+Or;Ek='\n*** End Patch';DE='1'+OB+'1s\n';MG=OP+'ocked';Cn=OJ+'1s\n';KV='edit_file';MH='write_to_file';raises=pytest.raises;G1=lambda*_a,**_k:'ok';IH=lambda*_a,**_k:GW;bds=lambda*_a,**_k:False;JF='sender';El=lambda:Ft(KU).replace(microsecond=0)
def BO(p):return f'{p * 4}-1111-4222-8333-{p * 6}' if len(p)==2 else f'{p * 8}-{p * 4}-4{p * 3}-8{p * 3}-{p * 12}'
def Gx(e=None,f=None,home=True,token=GG,pid=False,g=None):
 for k in(IW,Ht,LX,Gh,OC+'OUTCOME_TOKEN_FILE',Ge):f.delenv(k,raising=False)
 e=_TMP if e is None else e;f=_MP if f is None else f
 if home:f.setenv(FP,str(e))
 if token is not None:f.setenv(Dy,token)
 if pid:f.setenv(Hp,str(hQ()))
 if g is not None:f.setenv(Ew,g)
A3=lambda a,b:(a-timedelta(0,b)).strftime(B5)
def _i(*b):e=El();return(e,*(A3(e,a)for a in b))
GN=lambda e,f,slot=z:Mf(e,f,slot)
def Bc(e,slot=z,state=None,bound=False,read_bound=None,**a):
 if read_bound is not None:a[Iw]=read_bound
 if bound:a.update(target_agent_uuid=C,target_client_session_id=F)
 return to.collect_agy_commands(e,{}if state is None else state,slot=slot,**a)
def Ct(e,slot=z,state=None,bound=False,home=None,read_bound=None,**a):
 if home is not None:a['home']=home
 if read_bound is not None:a[Iw]=read_bound
 if bound:a.update(target_agent_uuid=C,target_client_session_id=F)
 f=e if isinstance(e,str)else Hn(e);return to.collect_codex_commands(f,{}if state is None else state,slot=slot,**a)
Fl=lambda home,slot=z:home/'.unitares'/_slot_filename(slot);G7=lambda e:EX(Az(e))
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
def W(tag=None,_c=itertools.count()):return f'{z}-z{next(_c)}' if tag is None else f'{z}-{tag}'
FS=lambda e,f:{Ba:e,E:Fu,Ag:f};CI=Ky;Em=lambda workspace,slot=None,a='ag',b=V,c=V,e=Dd,post_json=None,**d:(ID(server_url=c if isinstance(c,str)and c.startswith('http')else e,agent_name=slot or'ag',model_type=a,workspace=_TMP,slot=workspace,host_harness=b,post_json=e if callable(e)else post_json,**d)if isinstance(workspace,str)else ID(server_url=e,agent_name=a,model_type=b,workspace=workspace,slot=slot,host_harness=c,post_json=post_json,**d));BJ=lambda e:{E:AV,AV:D(e)if isinstance(e,(dict,list))else e};G2=to.SCHEMA_VERSION;_L='skip_nothing_new';Gy='skip_stale_binding';E5='withheld';G3='budget_exhausted';MI=sb.evict_if_stale;Dt=sb.current_host_process_anchor;KX=she._agy_governance_call_sent_csid;GO=to._codex_governance_call_sent_csid;G4=lambda n,a,server_hint=None,**k:to._codex_driver_onboard_call_meta(n,a,server_hint=server_hint,**k);AT=lambda t,tool_hint='',allow_empty_csid=False,**k:to._parse_valid_binding_json_lines(t,tool_hint=tool_hint,allow_empty_csid=bool(allow_empty_csid),**k);Gz=sl.load_authoritative_session_for_hook;BP=lambda e=None:(_TMP if e is None else e)/'.unitares';KY=lambda e,*a,env=None,cwd=None,inp=None,check=False:subprocess.run([str(ROOT/Dr/e),*a],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check);EP=lambda**x:{**Ah(),'PWD':str(_TMP),**x};AR=lambda h,a,cwd=None,env=None,host=V,b=True:(KY(h,FD,host,env=cwd,cwd=_TMP,inp=D(a)if isinstance(a,dict)else a,check=b)if isinstance(cwd,dict)else KY(h,FD,host,env=(EP()if env is None else env),cwd=(_TMP if cwd is None else cwd),inp=D(a)if isinstance(a,dict)else a,check=b))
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
    if isinstance(f,dict)and f.get(E)==DR and isinstance(f.get(Ba),int):
     l=f.get(HN)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in l)):c[KD]=f[Ba];break
 return Iy(slot,call_id=call_id,tool=tool,csid=csid,**c)
A1=lambda call_id,command,thread_id=z,timestamp=None,turn_id=None,status=E0,code=0,output=DE:Kb(call_id,command,turn_id,status,code,output,thread_id,timestamp);_T=lambda e,f=None:gci._decide_agy(e,Hn(e)if f is None else f);EQ=lambda e,f=None:gci._agy_effective_binding(e,Hn(e)if f is None else f);FB=lambda e,workspace,slot=None:L1(e,workspace=_TMP,slot=workspace)if slot is None else L1(e,workspace=workspace,slot=slot);Du=lambda a:{Jv:a};DJ=lambda e,f:{Ba:e,E:Da,Ec:f};BA=lambda e,f:{Ba:e,E:Da,Ag:f}
def _B(a,e,b=None):
 if b is None:return{Ak:a,'args':e}
 return{'id':b,Ak:a,'args':e}
Cu=lambda e,*a:{Ba:e,E:DR,HN:list(a)};BS=lambda e,a,f,b=None:Cu(e,_B(a,f,b));A4=lambda e,a,b=None:Cu(e,_B(Ad,Du(a),b))
def _P(e,f,g=None,status=EM,kind=FM):
 j=Hn(f)if isinstance(f,(dict,list))else f;l={Ba:e,E:kind,_U:status,Ag:j}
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
 return{E:OH+'_meta',I4:a}
def BG(e,ts=None):
 f={E:Gm,I4:e}
 if ts is not None:f[Gn]=ts
 return f
def _e(turn_id=None,ts=None):
 p={E:ME}
 if turn_id is not None:p[Db]=turn_id
 return BG(p,ts)
KZ=lambda ts,e:{E:MD,Gn:ts,I4:e};Hg=lambda thread_id,turn_id,e,kind=FZ:{E:kind,FJ:thread_id,Db:turn_id,HD:e}
def JH(tool,e,f,status=E0,a=DH,b='McpToolCall'):g={Ag:[{E:AV,AV:Hn(f)}]}if isinstance(f,dict)and Ag not in f and(F9 not in f)else f;return{E:b,HW:a,A5:tool,DX:e,_U:status,BL:g}
Ka=lambda thread_id,turn_id,tool,e,f,ts=None,kind=FZ,status=E0,a=DH,b='McpToolCall':BG(Hg(thread_id,turn_id,JH(tool,e,f,status,a,b),kind),ts)
def H1(e,slot,host,home,posts=None,agent_uuid=C,client_session_id=F,server_url=L0,**a):
 if posts is not None and JF not in a:a[JF]=lambda _u,_t,b:(posts.append(b),True)[1]
 f=e if isinstance(e,str)else Hn(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**a)
def N(e,*b):
 AG(e.parent)
 with e.open('a',encoding=FG)as a:
  for f in b:a.write(Hn(f)+Dx)
 chmod(e,384)
JI=lambda home,a=ON:home/HY/Gg/'2026'/'12'/'25'/a
@pytest.fixture
def codex_transcript(tmp_path):f=JI(tmp_path);N(f,DK(z),_e());return f
def Kb(call_id,command,turn_id=None,status=E0,code=0,output='',thread_id=z,timestamp=None):
 a={E:FZ,FJ:thread_id,HD:{'id':call_id,E:FE,_U:status,FX:command,I9:S,FL:code,Gb:output}}
 if turn_id is not None:a[Db]=turn_id
 e={E:Gm,I4:a}
 if timestamp is not None:e[Gn]=timestamp
 return e
def Mf(e,f,slot=z):b=e/Is;c=b/IG/slot;a=c/Eb/'logs'/KH;AG(a.parent);f.setenv(Ie,str(b));return(c,a)
def F4(home,slot=z,bound_at=None,uuid=C,csid=F,extra=None):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 elif isinstance(uuid,dict):extra=uuid;uuid=C
 from _session_lookup import _slot_filename;a=BP(home)/_slot_filename(slot);AG(a.parent);b=D0(slot,uuid,csid)
 if bound_at is not None:b[FA]=bound_at
 if extra:b.update(extra)
 A8(a,Hn(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=True);return a
def FT(e,f,slot=z,bound_at=None,extra=None,uuid=C,csid=F,**a):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=None
 F4(e,slot,bound_at,uuid,csid,extra,**a);return GN(e,f,slot)
def ER(e,slot=z,a=ON,bound_at=None,extra=None,**b):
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
 assert H1(e,slot,host,_TMP if home is None else home,g,**a)==f
 return g
DB=lambda a,e:_J(a,e,[S]);De=lambda a,e:Fm(a,e,[S]);Av=lambda*a,env=None,check=False:subprocess.run([Fk,str(ROOT/DS/IU),*(a[:-1]if env is None and a and isinstance(a[-1],dict)else a)],env=(a[-1]if env is None and a and isinstance(a[-1],dict)else env),text=True,capture_output=True,timeout=10,check=check);Ac=lambda b,e,a,f,call_id=None:_J(b,e,tc=_B(a,f,call_id));Kc=lambda a,slot,home=None,state=None,**b:Ct(str(a),slot,state,home=(_TMP if home is None else home),**b);Fn=lambda a,slot,home=None,e=AA,**b:_g(H0(slot,a),slot,V,_TMP if home is None else home,e,**b);Fo=lambda e,slot,home=None,f=AA,**a:_g(DB(slot,e),slot,B6,_TMP if home is None else home,f,**a);MJ=lambda e,slot=z,state=None,**a:Bc(DB(slot,e),slot,state,**a);Ap=lambda a,slot,home=None,**b:H1(H0(slot,a),slot,V,_TMP if home is None else home,**b);ES=lambda e,slot,home=None,**a:H1(DB(slot,e),slot,B6,_TMP if home is None else home,**a);Mg=lambda a,e,b,slot=None:FB(_J(a,e,[b]),b,a if slot is None else slot);Mh=lambda ts,b,tool,e,a=DH:KZ(ts,{E:Ih,Ey:b,HW:a,A5:tool,DX:e});MK=lambda ts,a,e:KZ(ts,{E:'mcp_'+OY+'_output',Ey:a,Ha:D(e)if isinstance(e,(dict,list))else e});Az=lambda e:e.read_text(encoding=FG)
def A8(e,text):e.write_text(text,encoding=FG)
def Eo(e,f=None):(_MP.setenv(FP,str(e))if f is None else e.setenv(FP,str(f)))
Ai=lambda home,slot,host=None:to.cursor_path(_TMP,home,slot)if host is None else to.cursor_path(home,slot,host);E6=she._RECOVER_NONE;Df=she._RECOVER_INCONCLUSIVE;U='bbbbbbbb'+OE;T=OA+'bbbbbbbb-222'
def JK(e):
 f=to._parse_entry_timestamp(e)
 assert f is not None
 return f
IR=lambda slot:J4(slot);MX=lambda slot:GL(slot)
def Ay(e,text):A8(e,text);chmod(e,384)
Aq=lambda a,e,b=S:_J(a,e,[b])
def Hh(uid,cid,e,a):return{AB:True,Dz:Ea,HJ:f'{uid}:{cid}',HI:e,Ik:a}
CJ={'tier':'strong',G5:True};DU={G:True,'tool':IV,Cl:P0,PK:{_U:'⚪ '+P0},'next_'+P2:{'tool':BZ,'note':'No active agent owns this '+OF+'.'}}
def Ah(home=None,**extra):h=_TMP if home is None else home;d={F0:hJ.get(F0,Hz),FP:str(h)};d.update(extra);return d
Z=lambda agent_uuid=C,csid=F:En(agent_uuid,csid,True)
def BX(stem):return[f'tests/test_{stem}.py']
F5=lambda*a:[BX(s)for s in a];ML=lambda b,e,a,f,call_id=None:_T(Ac(b,e,a,f,call_id));Kd=lambda call_id,turn_id,command,thread_id=z,timestamp=None,**a:A1(call_id,command,thread_id,timestamp,turn_id,**a);Y=lambda call_id,turn_id,a,thread_id=z,timestamp=None,output=DE,**b:Kd(call_id,turn_id,O(a),thread_id,timestamp,output=output,**b);_E=lambda e,a,b,ts,c=DE,**d:JJ(e,O(a),b,ts,c,**d)
def IK(e,f):e.setenv(Ew,f)
JL=lambda e:{E:MD,I4:e}
def B2(call_id,a,e=None,ts=None):f=e if isinstance(e,str)else D({}if e is None else e);p={E:'function_call',Ey:call_id,Ak:a,DX:f};return KZ(ts,p)if ts is not None else JL(p)
def B1(call_id,output,ts=None):e=output if isinstance(output,str)else D(output);p={E:'function_call_output',Ey:call_id,Ha:e};return KZ(ts,p)if ts is not None else JL(p)
def FV(command,home,cwd=None,output=DE,exit_code='0',slot=KT,now=None,**a):
 if cwd is not None:a[I9]=cwd
 if now is not None:a['now']=now
 return to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**a)
A0=lambda e,current=None,inherited=False,slot=z,refusal_steps=(),**a:she.resolve_agy_turn_candidates(e,slot=slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);_X=lambda e,f,a,g,j=None,**b:BK(e,AM,f,a,g,j,**b);AU=lambda e,f,a,g,j=None,**b:BK(e,An,f,a,g,j,**b);D1=lambda e,f,a,g,j=None,**b:BK(e,IT,f,a,g,j,**b);BR=lambda e,f,a,g,j=None,**b:BK(e,EG,f,a,g,j,**b)
def _O(prefix=None,_c=itertools.count(1)):return f'e9{next(_c):06x}{Kp}' if prefix is None else f'{prefix}{Kp}'
Al=lambda text,a=AV,ts=None:BG({E:Ju,a:text},ts);_I=lambda e=F:{B:e};Ab=lambda e:{BM:e};At=lambda e,f=None:{_d:e,DX:{}if f is None else f}
def AJ(agent_uuid=C,csid=None):
 d={G:True,Cy:True,K:agent_uuid}
 if csid is not None:d[B]=csid
 return d
Dv=lambda e,f:{Ba:e,E:DR,Ag:f};Dg=lambda*a:{E:DR,HN:list(a)}
def Dh(e,status=EM):f=D(e)if isinstance(e,(dict,list))else e;return{E:FM,_U:status,Ag:f}
H3=lambda e,f,tool,g,j,ts=None,**a:Ka(e,f,tool,g,j,ts,**a);Dw=lambda e,tool,f='',a=C,b=F,g=False,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c)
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
Fp=lambda a,b,code=0,e=DE,cwd=S,status=E0:{'id':a,E:FE,_U:status,FX:b,I9:cwd,FL:code,Gb:e};GQ=lambda e,f,g,j,l,kind=FZ:{E:kind,FJ:e,Db:f,PL:g,Hy:j,HD:l};AI=lambda e:{Ag:[BJ(e)]};Ep=lambda a,e:{F9:a,Ag:[BJ(e)]};DQ=lambda e,tool,inp,u=None:({Af:e,_d:tool,Ck:inp}if u is None else{Af:e,DY:u,_d:tool,Ck:inp})
def Aj(e,slot=z,state=None,read_bound=None,**a):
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
Ar=lambda home,slot=None:G7(Ai(home,V)if slot is None else Ai(home,slot,V));Mj=lambda home,slot=None:G7(Ai(home,B6)if slot is None else Ai(home,slot,B6));EU=lambda home,slot=z:G7(Fl(home,slot));MO=lambda e:e is not None and e[AO][BB]==_v;E8=lambda host,e:E4(host,e,D(e))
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
def Hj(e,slot=z,state=None,**b):
 f,a=Aj(e,slot,state,**b)
 assert f==[]
 assert a[AC]is True
 return a
AX=lambda home=None,slot=None,bound_at=None,**a:(F4(_TMP,home,slot,extra=Ab(home),**a)if isinstance(home,str)else F4(_TMP if home is None else home,z if slot is None else slot,bound_at,extra=Ab(z if slot is None else slot),**a))
def DC(*a,env=None):
 p=Av(*a,env=env)
 assert p.returncode==0
 return p
def Mk(e=None,f=None):Gx(e,f,pid=True)
def Fr(e=None,f=None):B9(e,f,pid=True)
A9=lambda:Z(U,T);Eq=lambda e,f,g,j,ts=None,**a:H3(e,f,BZ,g,j,ts,**a);Ko=lambda e,f,g,j,ts=None,**a:H3(e,f,DD,g,j,ts,**a);GS=lambda e,f,g,j,ts=None,**a:H3(e,f,Co,g,j,ts,**a);H5=lambda e,f,g,j,ts=None,**a:H3(e,f,D6,g,j,ts,**a);E9=lambda a,e,f,call_id=None:Ac(a,e,AM,f,call_id);Fs=lambda a,e,f,call_id=None:Ac(a,e,An,f,call_id);MQ=lambda a,e,f,call_id=None:Ac(a,e,IT,f,call_id);_G=lambda*a,**k:GN(_TMP,_MP,*a,**k);_D=lambda*a,**k:FT(_TMP,_MP,*a,**k);EA=lambda*a,**k:Gx(_TMP,_MP,*a,**k);D3=lambda*a,**k:Mk(_TMP,_MP,*a,**k);Aa=lambda*a,**k:D2(_MP,*a,**k);MR=lambda*a,**k:IK(_MP,*a,**k);Dj=lambda*a,**k:IL(_MP,*a,**k);_R=lambda*a,**k:F4(_TMP,*a,**k);_Q=lambda*a,**k:ER(_TMP,*a,**k);Cr=lambda*a,**k:JI(_TMP,*a,**k);_M=lambda*a,**k:EU(_TMP,*a,**k);Ao=lambda*a,**k:Fl(_TMP,*a,**k);_y=lambda a,*r,**k:FV(a,_TMP,*r,**k);D4=lambda a,b,*r,**k:Fn(a,b,_TMP,*r,**k);_S=lambda a,b,*r,**k:MM(a,b,_TMP,*r,**k);A6=lambda a,b,*r,**k:JM(a,b,_TMP,*r,**k);EE=lambda s:timedelta(0,s);H6=lambda r:[d[Fb]for d in r];AS=lambda x:D({Af:x});Cw=lambda x:D({Et:x});Kf=sfs.raw_vendor_session_id_from_payload;H7=Dx.join;Kg=sfs.host_session_id_from_payload;F7=FC.time;H8=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;BF=threading;AQ=she;Kh='The following is a '+OU+' not actually sent by the user.\n\n';JO=' priority=MESSAGE_PRIORITY_'+Od;Ki=' priority='+Od;H9='" finished with result:\n';DL='\nCompleted At: ';BN=QD;DM=lambda s,i,t,a,b,*r,**k:Bb(AH(s,i,t,a,AI(b)),*r,**k);DW=lambda p,s,*a,**k:H6(D4(p,s,*a,**k));GV=lambda*a,**k:JG(V,*a,**k);Er=lambda e,*a,**k:_S(e,z,*a,**k);GT=lambda*a,host=V,u=C,c=F,home=None,**k:MZ(*a,host=host,home=(_TMP if home is None else home),agent_uuid=u,client_session_id=c,**k);AY=lambda i,c,t=z,ts=None,u=None,o=Cn:A1(i,c,t,ts,u,Hw,1,o);Dk=lambda i,c,t=z,ts=None,u=None,o=DE:A1(i,c,t,ts,u,E0,0,o);HA=lambda i,u,s,t=z,ts=None,o=Cn:Y(i,u,s,t,ts,code=1,status=Hw,output=o);DN=lambda s,n,sl,r,a=None,**k:s.process_tool_response(name=n,slot=sl,raw=r,arguments=a,**k);DO=lambda:MR(HZ);G8=lambda:MR('on');EV=lambda n=2097152:Aa(AQ,'_AGY_TRANSCRIPT_TAIL_BYTES',n);Hk=lambda n=1<<26:Aa(to,GA,n);F8=lambda f:Aa(to,JV,f);GU=lambda v=GG:Dj(Dy,v);Hl=lambda:Dj(Hp,str(hQ()));D5=lambda p=C:P(p,Hx);Es=lambda:Ej()-108000;EW=lambda s=z,ts=None,**k:_D(s,ts,Ab(s),**k);DP=lambda s,fn=None,ts=None,**k:_Q(s,f'{s}.jsonl'if fn is None or(isinstance(fn,str)and not fn.endswith('.jsonl'))else fn,(fn if isinstance(fn,str)and not fn.endswith('.jsonl')else ts),Ab(s),**k);HB=lambda c,cs,j:EX(Av(JR,Ic,BH,str(c),BE,cs,env=j).stdout);EB=lambda a,inp=None,cwd=None,env=None,**k:Kt(a,input=inp,text=True,capture_output=True,cwd=cwd,env=env,**k);JP=str(ROOT/DS/'run_test_outcomes.py');IN=PM+'_failed_response';JQ=PM+'_malformed_'+OI;Hm=PW+'_failed';Ml='https://gov.example.com';Be='permissionDecisionReason';Bf='myslot86';Bg=O8+'d2';Bh=O8+'d4';Bi=O8+'d6';Bj="cat <<'EOF'\nPath('"+O9+"cat95.py').write_text('x')\nEOF";Bk=OV;Bl='updated';Bm='task_one_93';Bn='.unitares';Bo=P8+' '+Pu+' '+O9+'rd86'+Oi;Bp=OQ;Bq=OA+'ch95-rot';Br=O8+'d1';Bs=O8+'d3';Bt=O8+'d5';Bu='wrote_test';Bv=Q5+'cache_io.py';Bw=Ok+O9+'same98'+Of+'a\n';Bx=Ok+O9+'new101'+Of+'a\n';By='--server-url';Bz='thr-fb-86';C0=Ok+O9+'new97'+Of+'a\n';C1=Ok+O9+'ord99'+Of+'a\n';C2=Ok+O9+'ac100'+Of+'a\n';C3='C:/Users/dev/repo';C4='amb_slot_93';C5=OP+'ocked';C6='--uuid';C7=Nh+'new101'+Oi;C8='mcp__other-server__sync_state';C9=Nh+'rep90'+Oi;CA='unstamped pre-upgrade binding';CB=Nh+'new97'+Oi;CC=Nh+'ord99'+Oi;CD='.config';CE=Nh+'wb89'+Oi;CF='s-conf-86';CG='thr-fb-94';CH=OZ+'_call_inject.py';CK='bash';CL='proof_origin';CM='bound ok';CN=P8+' tests';CO=O8+'drv89';CP=O8+'rot92';CQ=O8+'drv95';CR=O8+'rot98';_0=OF;_1='k10';_2=Ok+O9+'sc103'+Of+'a\n';_3=P3;_4='agent_uuid';_5=P0+'_reason';_6='success';_7='invalid_host'+Q5+'id';_8=PM+'_readonly_lookup';_C='last_assistant_message';_F=O8+'w90';_K='thr-coll-91';_N='--raw-host-session-id';_V=OC+'AUTO_ONBOARD';_W='message';_Y=P0;Mm='sup_slot88';Mn='marked_prior_process';Mo=Oa;Mp='/v1/harness/outcome';Mq='X-Unitares-Operator';Mr='2'+OB+'05s\n';Ms='trajectory_required';Mt='skip_no_'+OD;Mu='cirwel';Mv='knowledge';Mw='read_only';Mx='thr-tp-86';My='--host';Mz='--slot';N0=OA+'disp-idle94';N1=O9+'win.py';N2='same';N3=Oy;N4=OS+'launch-86';N5=OA+'rebound-89';N6=OA+'long-rot90';N7='snapshot-'+OH;N8='hook_event_name';N9='retry';NA='m-b';NB='query';NC='bad85';ND='uav87';NE=Pu;NF='uwb89';NG='k11';NH='urp90';NI='ucp97';NJ='ucu99';NK='uor99';NL='sh101';NM='induced';NN='_is_new';NO='abc#123';NP='alpha_1';NQ='self-ag';NR='rebind_'+PM;NS=OA+PV+'89';NT=OA+'sc90-err';NU='self_95';NV=Nh;NW=Ok+O9;NX=OL;NY=O8;NZ=O9;Na=lambda x:x.returncode==0;Nb=lambda x:x.exists();Nc=lambda k:_MP.delenv(k,raising=False);CT=Nh+'a.py';CU=Nh+'a'+Oi;CW=P8+' ';CZ=OC+PX;Cc='test-cache.sh --quick';Cd=P5+O9;Ce='session';Ch=Ov+' -c "from pathlib import Path';Ci=P9+'b';Cj=P9+'r';Nd='bbbbbbbb-';Ne='ed in 0.1s\n';_9=lambda*a,**k:_MP.setattr(*a,**k);_A=lambda*a,**k:_MP.setenv(*a,**k);_Z=lambda x:x[AO][BB]==_v;Ni=lambda a,b,c:{Af:a,_d:b,Ck:c};Nj='/'+OM;Nk=OB+'2s\n';Nl='codex:r';Nm='csid-sub-';Nn=P9+'s';No=lambda*a,**k:_MP.setattr(*a,**k);Np=lambda*a,**k:_MP.setenv(*a,**k);Nq=lambda x:x[AO][BB]==_v;Nr=lambda a,b,c:{Af:a,_d:b,Ck:c};Ns='step_index';Nt='parent_agent_id';Nu='spawn_reason';Nv='force_new';Nw='bind_'+OH;Nx='type';Ny=OR;Nz='args';O0='is_new';O1='Path';O2='uuid';O3='c-rot104';O4='PLANNER_RESPONSE';O5='prior_test_edit';O6='submit_checkin';O7='bound_'+OI;QG=lambda a0,a1,a2,a3,a4,a5,a6,a7:Em(a0,a1,a2,a3,a4,a5,host_session_id=a6,raw_host_session_id=a7);QH=lambda a0,a1:BF.Thread(target=a0,daemon=a1);QI=lambda a0,a1,a2:_y(a0,a1,slot=a2);QJ=lambda a0,a1,a2:scio.replace_session_cache(a0,a1,home_path=a2);QK=lambda a0,a1,a2:AE(a0,a1,allow_bound_identity=a2);QL=lambda a0,a1,a2,a3,a4:Ap(a0,a1,posts=a2,agent_uuid=a3,client_session_id=a4);QM=lambda a0,a1,a2,a3,a4:IdentitySidecar(workspace=a0,server_url=a1,agent_name=a2,model_type=a3,default_slot=a4);QN=lambda a0,a1,a2:Ap(a0,a1,posts=a2);QO=lambda a0,a1:Iz(a0,conversation_id=a1);QP=lambda x:x is None;QQ=lambda x:x is not None;QR=lambda x:x is True;QS=lambda x:x is False;QT=lambda*a,**k:AR(_q,*a,**k);QU=lambda*a,**k:AR(CS,*a,**k);QV=len;Qe=lambda x:x==[];Qd=str
def test_classifier_distinguish():
 f=_y("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0);Dn(f,_f,'not_a_test_run',P8+'_only_inside_heredoc');h=_y('pytest -xvs -rA -n4 tests/test_bits.py',None,'3'+OB+'10s\n');Dn(h,_j,targets=BX('bits'));c=Ol+'HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===='+Ps
 assert QV(c)>20000
 j=_y(L4,None,c);Dn(j,_f,reason='test_cache_hit');g=_y(L4,None,Ol+'MISS — running pytest\n===='+Ps);Dn(g,_j,passed=140);m=_y('pytest -s tests/test_meta.py',None,NW+'inner'+Of+'x\n1'+Q6+'02s\n5 passed in 0.40s\n');Dn(m,_f,Ho);n=_y(L9,None,OJ+'20s\n','1',KT,1000.0);Dn(n,BD);b=_y(NV+'user.py -k logout -q',output=Lg,now=1010.0);Dn(b,_j)
 assert QP(b[AW])
 d=_y(L9,output=Lg,now=1025.0);Dn(d,_j)
 assert d[AW]==approx(25.0)
 i=_y(L5,None,J9,'1','sI',2000.0);Dn(i,BD,targets=[NZ+'user'+Of+'login']);e=_y(NV+'user'+Of+'login[second] -q',None,Jg,'0','sI',2010.0);Dn(e,_j)
 assert QP(e[AW])
 k=_y(L5,None,Jg,'0','sI',2022.0)
 assert k[AW]==approx(22.0)
 l=_y(L3,None,J9,'1','sC',3000.0);Dn(l,_f,GY)
def test_base64_token_file():
 DV(Dy);e=_TMP/'xdg';g=e/KI/Gi;g.parent.mkdir(parents=True);Ay(g,CZ+'wrong-fallback\n');Dj(If,Qd(e));d=_TMP/'op.tok';Ay(d,'dGVzdA==\n');Dj(IW,Qd(d))
 assert Ff()=='dGVzdA=='
 Dj(IW,Qd(_TMP/'missing.tok'))
 assert Ff()==''
 for f in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py',CW+Pj+'</dev/null secret_test.py '+Oe+Q7,CW+Pj+'< /dev/null secret_test.py '+Oe+Q7,[HX,Pj,'2>'+PA,M8,NZ+Q7]):
  c=_y(f,None,Li,'0','sac')
  assert c[AZ]==[]
  assert M8 not in D(c)
def test_codex_rebind_mid(codex_transcript):
 Dj(Dy,Lz);_R();N(codex_transcript,A1('c1',O('a'),output=HG));a=[];e=_m(z,codex_transcript)
 assert Er(e,a)==AA
 assert QV(a)==1
 N(codex_transcript,_e(),AY('kcN',O('mid'),z,None,None));c='11111111'+OE;d=OA+'11111111-222';_R(z,None,c,d)
 assert Er(e,a,None,c,d)==_L
 assert QV(a)==1
 N(codex_transcript,_e(),A1('c_b',O('b'),output='5 pass'+Ne))
 assert Er(e,a,None,c,d)==AA
 assert QV(a)==2
 assert a[1][K]==c
 assert a[1][Dp][AZ]==BX('b')
def test_agy_stop_hook():
 GU();g,h=_G();N(h,BA(1,Gk),A4(2,'"'+Nh+'pre_block.py -q"'),{Ba:3,E:FM,_U:EM,FL:1,Ag:Hb+J9},FS(4,OU+Px+'n: finish tests</'+Oo),A4(5,'"'+Nh+'post_block.py -q"'),{Ba:6,E:FM,_U:EM,FL:0,Ag:hy},Dv(7,'done'));a=_J(z,g);d,f=Bc(a,deadline=D9()-1.0)
 assert d==[]
 c,_=Bc(a,z,f,deadline=D9()+5.0)
 assert QV(c)==1
 assert c[0][FX][AZ]==BX('post_block')
def test_agy_high_step():
 GU();j,g=_G();k=j/Eb/FN/'502';AG(k);d=k/FK;Ay(d,Ol+'MISS — running pytest\n'+'line\n'*100+LG);N(g,BA(500,'run tests'),A4(501,NX+Pn+Oe+'spilled.py'),_P(502,f'{BN}2026-12-25T03:32:10-07:00{DL}2026-12-25T03:32:18-07:00\n{G0}{d}.\n\nHere is a preview with the middle of the output truncated:\n{BC}truncated preview\n'),A4(503,O('bg')),_P(504,f'{BN}2026-12-25T03:36:26-07:00{Gr}{z}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=Ez),Dv(505,PB+'background task'));a=_J(z,j);e,h=Bc(a,read_bound=4096)
 assert QV(e)==1
 assert e[0][FX][AZ]==BX('spilled')
 assert QR(e[0]['cache_miss'])
 assert '9'+OB+'44s'in e[0][Ha]
 assert f'{z}/task-504' in h['pending_tasks']
 _R();i,_,_=GT(a,z,host=B6)
 assert QV(i)==1
 assert i[0][1][_l]==_j
 N(g,{Ba:506,E:Fu,Ag:f'{Kh}{JS}2026-12-25T10:37:14Z sender={z}/task-504{JO}{z}/task-504{H9}Duration: 4s\n{BC}7 passed in 0.30s\n</SYSTEM_MESSAGE>'},Dv(507,'Background tests passed.'));b=to.collect_agy_commands
 def collect_then_expire(*a,**c):c['deadline']=None;return b(*a,**c)
 Aa(to,Lb,collect_then_expire);n,_,f=GT(a,z,host=B6,deadline=D9()-1.0)
 assert QR(f)
 assert n==[]
 Aa(to,Lb,b);c,_,m=GT(a,z,host=B6,deadline=D9()+5.0)
 assert QS(m)
 assert QV(c)==1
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
   if a.path==Mp:b.append((a.headers.get(Mq,''),EX(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   a.send_response(200);a.send_header(JE,JC);a.send_header(HS,Qd(QV(d)));a.end_headers();a.wfile.write(d)
  def log_message(a,*b):return
 c=He.HTTPServer((Ix,0),Handler);l=c.server_address[1];i=QH(c.serve_forever,True);i.start()
 try:
  k=Ao();AG(k.parent);BI(k,{L:C,B:F,BY:2,Cm:z});f=Cr(Cp);N(f,DK(z),_e(),A1('kdp',O('e2e'),output='6'+OB+'22s\n'));j=D({N8:'Stop',Af:z,_C:'All tests green.',GM:Qd(f)});d={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,IE:f'http://127.0.0.1:{l}',Dy:PY,Ew:'on',Gv:Qd(_TMP/Ir)};e=AR(JB,j,_TMP,d,V,False)
  assert Na(e)
  assert e.stdout.strip()=='{}'
  assert QV(b)==1
  h,a=b[0]
  assert h==PY
  assert a[K]==C
  assert a[Af]==F
  assert a[Fb]==_j
  assert a['verification_source']=='external_signal'
  assert a[Dp][IA]==6
  assert a[Dp]['runner']==HX
  assert a[Dp][AZ]==BX('e2e')
 finally:c.shutdown();c.server_close()
def test_classifier_coverage_fl():
 for g in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",CW+'--ignore=">" '+Pj+' secret_test.py '+Oe+'ok.py',CW+'--cov '+Pj+' secret_test.py '+Oe+'ok.py',CW+'--maxfail '+Pj+' secret_test.py '+Oe+'ok.py'):
  v=_y(g,None,Li,'0','sV')
  assert v[AZ]==[]
 f=_y('pytest --cov -q tests/test_cov_ok.py',None,Mr,'0','sT');Dn(f,_j,targets=BX('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp '+CT,P6+'DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && '+CT,'/tmp/'+CT,'/tmp/bin/'+CT,'./'+CT,'./'+QA+Cc,'bash /tmp/'+Cc):
  a=_y(k,None,Ol+'MISS\n3'+OB+'05s\n','0','sK')
  assert a[_l]==_f
  assert a[Dc]==GY
 e=_y('./.venv/bin/pytest tests/test_trusted.py -q',None,'3'+OB+'05s\n','0','sK');Dn(e,_j,targets=BX('trusted'));d=_y(L8,GZ,PZ+', 1'+OB+'10s\n','1','sH',5000.0);Dn(d,BD)
 for j,i in((O('b'),GZ),(L8,Nj+'/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',GZ),('pytest --lf tests/test_a.py tests/test_b.py -q',GZ),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',GZ),('pytest -qx tests/test_a.py tests/test_b.py',GZ)):
  c=_y(j,i,Lf,'0','sH',5015.0)
  assert c[_l]==_j
  assert QP(c[AW])
 b=_y(NV+'b.py '+Oe+'a'+Po,GZ,Lf,'0','sH',5030.0);Dn(b,_j)
 assert b[AW]==approx(30.0)
def test_agy_spilled_output():
 GU();i,f=_G();h=i/Eb/FN/'12';AG(h);b=h/FK;Ay(b,BC+'test line\n'*40+LG);N(f,BA(8,'pi'),A4(9,O('zaQ')),_P(10,QD+PT+'5T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+Hb+J9),*BK(11,Jr,{K1:DH,KO:Kr,'Arguments':At(BZ,P())},None,Z()),A4(13,O('zaO')),_P(14,f'{BN}2026-12-25T10:00:05Z{DL}2026-12-25T10:00:09Z\n{G0}{b}.\n\nHere is a preview with the middle of the output truncated:\n{BC}preview head\n<truncated>\n===== 9 passed in 0.44s =====\n'),Cu(15,_B(EG,{}),_B(AM,P()),_B(Jr,{K1:PV+'server',KO:BZ})),_P(16,{G:True,K:C,B:F}),_P(17,{G:True,HP:True,_U:'duplicate_mint_'+PM}),_P(18,'{"ok": true}'));c=Aq(z,i,Nj+'/proj');_R();a=[];j=A6(c,z,a)
 assert j==AA
 assert QV(a)==1
 assert a[0][Fb]==_j
 assert a[0][Dp][IA]==9
 assert a[0][Dp][AZ]==BX('zaO')
 N(f,A4(19,O('zbv')));e='22222222-3333-4444-8555-666666666666';d=OA+'22222222-333';_R(z,None,e,d)
 assert A6(c,z,a,None,e,d)==_L
 N(f,_P(20,hy))
 assert A6(c,z,a,None,e,d)==_L
 assert QV(a)==1
def test_workspace_and_home():
 i=_MP;IL(i,Dy,Lz);b=Ft(KU);l=b.strftime(B5);o=A3(b,60);h=(b+EE(10)).strftime(B5);a3=(b+EE(25)).strftime(B5);n=(b+EE(40)).strftime(B5);k=_TMP/'forged-ws';j=Fl(k);AG(j.parent);BI(j,{L:C,B:F,Cm:z,B4:D8});IL(i,'PWD',Qd(k));g=Ao();AG(g.parent);BI(g,{L:C,B:F,Cm:z,BY:2,B4:GI,FA:l,'updated_at':n});e=Cr(Cp);y=HA('kk','us','zbg',z,h);v=AY('kd',O('za0'),z,h,None);x=HA('kl',Kk,'zc3',z,o);q=HA('km',Kk,N9,z,h);X(e,z,'us',_e(Kk),y,v,x,q,Y('kn',Kk,N9,z,a3));c=_m(z,e);a=[];calls=0
 def flaky_sender(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:a.append(d);return True
  return False
 a0=Er(c,None,flaky_sender)
 assert a0==Jq
 assert QV(a)==1
 assert a[0][Fb]==BD
 assert a[0][Dp][AZ]==BX(N9)
 assert Er(c,None,lambda _u,_t,_b:False)==BT
 CV=BP()/KJ/CI;CX=[EX(ab)for ab in Az(CV).splitlines()];p=[r for r in CX if r[Dc]==BT]
 assert QV(p)==1
 N(e,_e('uK'));A=Er(c,a)
 assert A==AA
 assert QV(a)==2
 assert a[1][Fb]==_j
 assert a[1][Dp][AZ]==BX(N9)
 assert a[1][Dp][AW]==approx(15.0)
 f='33333333-4444-4555-8666-7777'+Oz;d=OA+'33333333-444'
 assert Er(c,a,None,f,d)==Gy
 u=(b+EE(50)).strftime(B5);BI(g,{L:f,B:d,Cm:z,BY:2,B4:GI,FA:u})
 assert Er(c,a,None,f,d)==_L
 m=Y('kr','uK','zcd');N(e,m,A1('kt',O('zbw')))
 assert Er(c,a,None,f,d)==_L
 assert QV(a)==2
def test_interpreter_path_valid():
 GU()
 for a1 in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1'+OB+'1s\')" -m '+P8,Ov+' -mhttp.server -m '+QC):
  v=_y(a1,slot='s8')
  assert v[_l]==_f
 for u in('python3 -mpytest tests/test_real.py -q',Ov+' -Bum '+Nh+'real'+Oi):
  l=_y(u,S,HG,'0','s8')
  assert l[_l]==_j
  assert l[AZ]==BX('real')
 _y(O('full'),S,Cn,'1','st',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q",P6+Pk+"='-k small' && "+Nh+'full'+Oi,CW+"'"+Oe+"small_*.py' -q"):
  m=_y(r,S,DE,'0','st',1010.0)
  assert m[_l]==_j
  assert QP(m[AW])
 x,y=_G(W(I5));N(y,{E:Da,Ag:'test two dirs'},Dg(_B(Ad,Di(O(N2),PC+'/a'))),Dh('Completed At: 2026-12-25T10:00:00Z\n'+Hb+Cn),Dg(_B(Ad,Di(O(N2),PC+'/b'))),Dh('Completed At: 2026-12-25T10:00:10Z\n'+BC+DE),Dg(_B(Ad,Di(O(N2),PC+'/a'))),Dh('Completed At: 2026-12-25T10:00:25Z\n'+BC+DE));e=[];j=Fm(W(I5),x,['/project']);_R(W(I5))
 assert A6(j,W(I5),e)==AA
 assert H6(e)==[BD,_j,_j]
 assert QP(e[1][Dp][AW])
 assert e[2][Dp][AW]==approx(25.0)
 q=datetime(2026,12,25,11,0,0,tzinfo=KU);g=lambda idx:(q+EE(idx*5)).strftime(B5);c=_z;p=_Q(c,Cp);N(p,DK(c,S),_e(),AY('ked',O('cap'),c,g(0),None),A1('kee',O('cap'),c,g(1)));a=D4(p,c)
 assert a[1][Dp][AW]==approx(5.0)
 i=Cr(ED);_R();n=[DK(z,S),_e(),AY('kE',O('cap'),z,g(0),None)]
 for k in range(1,9):n.append(A1(f'cap-{k}-pass',O('cap'),z,g(k)))
 N(i,*n);h=[];f=_m(z,i)
 assert Er(f,h)=='sent_capped'
 assert QV(h)==8
 assert all((QP(d[Dp][AW])for d in h))
 N(i,A1('kcO',O('tmo')),A1('kbH',O('perm')))
 assert Er(f,None,lambda _u,_t,_b:TMO)==BT
 o=[]
 assert Er(f,None,lambda _u,_t,b:(o.append(b[Dp][AZ]),HV)[1])==BT
 assert o==F5('perm')
 assert Er(f,None,lambda _u,_t,_b:'ok')==_L
def test_agy_multicall_planner():
 import http.client;EA();e=_z;v,a0=_G(e);f=Ft(KU);y=A3(f,30);a=A3(f,20);g=A3(f,10);N(a0,BA(1,'pU'),A4(2,O('za6')),_P(3,f'Completed At: {y}\n{Hb}1 failed in 0.1s\n'),*_X(4,P(),None,f'Completed At: {a}\n'+D(Z())),*BK(6,Ad,Di('python3 -mpytest tests/test_after_bind.py -q',S),None,f'Completed At: {g}\n{BC}4 passed in 0.1s\n'));m=Aq(e,v,_ST);Am(m,e,FR);i=_g(m,e,B6)
 assert QV(i)==1
 assert i[0][Fb]==_j
 assert i[0][Dp][AZ]==BX('after_bind')
 j=Cq();u,o=_G(j);N(o,{E:Da,Ag:'multi'},Dg(_B(Ad,Du(NV+'mc.py')),_B(Ad,Du('cat last-run.log'))),Dh(BC+'3'+Op+'3s\n'));I,_=Bc(_J(j,u),j)
 assert I==[]
 for J in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 '+Nh+'real.py','/tmp/'+Om+Nh+'real.py',['/tmp/bash','-c',O('real')]):
  A=_y(J,slot='sN')
  assert A[_l]==_f
  assert A[Dc]==GY
 r=_y("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",None,Cn,'1','sL');Dn(r,_f,KK);_y(NX+' --full',S,Ol+'MISS\n1 fail'+Ne,'1','s0',2000.0);p=_y(JW,S,G9,'0','s0',2010.0)
 assert QP(p[AW])
 _y(HX,S,Cn,'1','s2',2000.0);n=_y(PYO,S,DE,'0','s2',2010.0)
 assert QP(n[AW])
 b=A2;h=Ao(b);AG(h.parent);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-1',Jx:1,FA:y});c=Cr(Cp);X(c,b,Md,A1('kcP',Ov+' -m'+Nh+'m'+QC+Oi,b,a,output=HG));l=[EX(x)for x in Az(c).splitlines()];l[-1][I4][Db]=Md;Ay(c,H7((D(x)for x in l))+Dx);d=[];k=_m(b,c)
 assert _S(k,b,d)==AA
 assert QV(d)==1
 assert d[0][Dp][AZ]==BX('mpytest')
 q=f.strftime(B5);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-2',Jx:2,FA:q});N(c,Y('kX',Md,'zbI',b,g))
 assert _S(k,b,d)==_L
 assert QV(d)==1
 assert not K5(http.client.RemoteDisconnected('closed'))
 assert not K5(ConnectionResetError('reset'))
 assert K5(ConnectionRefusedError(HP))
def test_onboard_helper_orchest():
 g=_MP;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;Gx(_TMP,g);v=[]
 for ac,b8,d0 in(({G:True,L:C,B:F,Ax:True,B4:D8},'',False),({G:True,L:C,B:M0,Ax:False,B4:Hv},M0,True)):
  v.clear();d1=Ds('oh-slot',lambda _u,_b,_t,_a=None:{BL:AI(ac)},client_session_id=b8,orchestrated=d0,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:v.append(dict(data)))
  assert d1[_U]=='ok'
  assert QV(v)==1
  assert FA not in v[0]
 b=_z;u=Fl(_TMP/'ws',b);e=Ao(b);j=Ft(KU);I=A3(j,60);d2=A3(j,45);l=Cr(Cp);X(l,b,Ks,Y('kef',Ks,'proof',b,d2,HG));f=_m(b,l);c=_g(f,b,V,Gy)
 for b6 in({L:C,B:F,Cm:b,BY:2,AB:True},{L:C,B:F,Cm:b,BY:1},{L:C,B:'c-K',Cm:b,BY:2},{L:C,B:F,BY:2}):
  a(u,b6,home_path=e);chmod(e,384)
  assert _S(f,b,c)==Gy
 d(u,home_path=e)
 assert _S(f,b,c)==Gy
 assert c==[]
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I},home_path=e);chmod(e,384)
 assert _S(f,b,c)==AA
 assert QV(c)==1
 a1=A3(j,30);a0=A3(j,10);N(l,HA('kfs',Ks,'res',b,a1))
 assert _S(f,b,c)==AA
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I,Je:'new-inc-from-readonly-'+OI,Jx:9},home_path=e);chmod(e,384);N(l,Y('kft',Ks,'res',b,a0))
 assert _S(f,b,c)==AA
 assert QV(c)==3
 assert c[2][Dp][AW]==approx(20.0)
 N(l,HA('kak',Ks,'res',b,a0))
 assert _S(f,b,c)==AA
 a7=j.strftime(B5);d3=(j+EE(12)).strftime(B5);a(u,{L:C,B:F,Cm:b,BY:2,FA:a7},home_path=e);chmod(e,384)
 assert _S(f,b,c)==_L
 N(l,_e('ue'),Y('ku','ue','res',b,d3))
 assert _S(f,b,c)==AA
 assert QP(c[-1][Dp][AW])
 y=Cq();c1,c2=GN(_TMP,g,y);c3='99999999-8888-4777-8666-555555555555';N(c2,BA(1,'pc'),*_X(2,P(),None,f'Completed At: {I}\n'+D(Z())),*BK(4,Ad,Di(O('zb8'),S),None,f'Completed At: {a1}\n{BC}5 passed in 0.1s\n'),*_X(6,P(),None,f'Completed At: {a0}\n'+D(Z(c3,'c-2'))),A4(8,O('za7')),_P(9,f'Completed At: {a7}\n{BC}3 passed in 0.1s\n'));a4=Aq(y,c1,_ST);Am(a4,y,FR);a3=_g(a4,y,B6)
 assert QV(a3)==1
 assert a3[0][Dp][AZ]==BX('zb8')
 for d4 in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/'+Oj+CT,'cd /tmp/demo && '+Og+CT,'cd '+P4+' && ./scripts/dev/'+Cc,'pushd sub && '+Og+CT,'/other/repo/scripts/dev/'+Cc):
  b1=_y(d4,S,G9,'0','sA')
  assert b1[_l]==_f
  assert b1[Dc]==GY
 for b2 in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/'+CU,Q1+Og+CU,Nj+'/scripts/dev/test-cache.sh'+Pn+Oe+'a.py'):
  b4=_y(b2,S,G9,'0','sA')
  assert b4[_l]==_j
 a5=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));c5=a5+' '+Oe+'f32.py';FV(f'pytest {c5} -q',_TMP,S,PZ+', 32'+Nk,'1','sr',3000.0);h2=FV(f'pytest {a5} -q',_TMP,S,'32'+Nk,slot='sr',now=3015.0)
 assert QP(h2[AW])
 c9=QC+' '+Oe+"ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1"+Op+"01s'";b3=_y(c9,S,Jh,'0','sD');Dn(b3,_f,GY,targets=[])
 def _raise_http(code):
  def _inner(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
  return _inner
 for code,c4 in((429,GW),(503,GW),(401,HV),(403,HV),(404,HV),(422,HV),(500,K3),(502,K3)):
  D2(g,to,Kz,_raise_http(code))
  assert to.post_harness_outcome_detailed(J7,'tok',{'a':1})==c4
 b0=a1;p=a0;r=A2;a8=_Q(r,ED);c0=HA('kd7','t1',It,r,b0);X(a8,r,'t1',c0,Y('keg','t1',It,r,p));b9=D4(a8,r)
 assert b9[1][Dp][AW]==approx(20.0)
 h=AN;q=_Q(h,G6);c6=HA('kcy','t1',It,h,b0);X(q,h,'t1',c6,Y('kcQ','t1',It,h,p));a9=_m(h,q);A=[]
 assert _S(a9,h,None,lambda _u,_t,_b:TMO)==BT
 assert _S(a9,h,A)==AA
 assert QV(A)==1
 assert A[0][Fb]==_j
 assert QP(A[0][Dp][AW])
 m=B3;_R(m);b5,b7=GN(_TMP,g,m);N(b7,BA(1,'pv'),Cu(2,_B(Ad,Du(O('b1'))),_B(Ad,Du(O('b2')))),_P(3,AP),_P(4,BC+HG));a2=DB(m,b5);Q=to.classify_test_command;a6=D9;Cg=a6()+30.0;classify_calls=0
 def classify_then_expire(**kwargs):
  nonlocal classify_calls;classify_calls+=1;res=Q(**kwargs)
  if classify_calls==1:g.setattr(iF,HQ,lambda:Cg+100.0)
  return res
 D2(g,to,LY,classify_then_expire);n,_,c8=GT(a2,m,host=B6,deadline=Cg);D2(g,to,LY,Q);D2(g,iF,HQ,a6)
 assert QR(c8)
 assert QV(n)==1
 assert n[0][1][AZ]==BX('b1')
 o,_,c7=GT(a2,m,host=B6,deadline=D9()+30.0)
 assert QS(c7)
 assert QV(o)==1
 assert o[0][1][AZ]==BX('b2')
def test_uv_pytest_wrappers():
 EA();g=Ft(KU);y=A3(g,60);k=A3(g,40);m=A3(g,20);d=A3(g,5)
 for a0 in('uv run --with pytest python report.py',Om+'--python /tmp/x/python '+CT,Om+'--unknown-flag '+CT,Om+'--env-file .env '+CT,'cd '+P4+' && bash '+Cc,'bash '+Cc,'./'+Og+QA+CT,Q1+Og+QA+CT):
  I=_y(a0,S,G9,'0','s5')
  assert I[_l]==_f
 q=_y('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',S,MY,'0','s5');Dn(q,_j,targets=BX('uv_ok'));_y('pytest --runxfail tests/test_xf.py -q',S,PZ+', 1 pass'+Ne,'1','s3',1000.0);A=_y(O('xf'),S,'1 passed, 1 xfail'+Ne,'0','s3',1010.0)
 assert QP(A[AW])
 _y('DB=postgres pytest tests/test_db.py -q',S,Cn,'1','sR',1000.0);r=_y('DB=sqlite pytest tests/test_db.py -q',S,DE,'0','sR',1010.0)
 assert QP(r[AW])
 _y('K=login; pytest tests/test_u.py -k $K',S,Cn,'1','sS',1000.0);u=_y('K=logout; pytest tests/test_u.py -k $K',S,DE,'0','sS',1010.0)
 assert QP(u[AW])
 a=QI('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',S,'sE');Dn(a,_j,targets=[NZ+'priv'+Of+'ok']);b=_z;h=Oz+'-6666-4555-8444-333333333333';n=OA+Oz+'-666';l=_Q(b,Cp,y);X(l,b,Kk,Y('a-1',Kk,'a1',b,k));p=_m(b,l);f=_g(p,b,V);Aw(f,'a1');o=Y(Lc,'uK','zaF',b,d);N(l,_e('uK',k),BG({E:I1,FJ:b,Db:'uK',HD:{'id':Lc,E:FE,FX:O('zaF')}},k),Eq(b,'uK',P(C,HO),D(Z(h,n)),m),o,Y('kg','uK','zaL',b,d,HG));_R(b,m,h,n)
 assert _S(p,b,f,None,h,n)==AA
 assert QV(f)==2
 assert f[1][K]==h
 assert f[1][Dp][AZ]==BX('zaL')
 c=A2;x,i=_G(c);_R(c,m);N(i,BA(1,Gk),A4(2,O('zW')),_P(3,AP,k),A4(4,O('zbx')),_P(5,AP),A4(6,O('zG')),{Ba:7,E:FM,_U:EM,Jy:d,Gc:d,Ag:BC+'4'+Op+'1s\n'});j=De(c,x);e=[]
 assert A6(j,c,None,lambda _u,_t,_b:GW)==BT
 N(i,FS(8,K4),Dv(9,'fixed'))
 assert A6(j,c,e)==AA
 Aw(e,'zG');v='66666666-5555-4444-8333-222222222222';N(i,BA(10,'pD'),*_X(11,P(C,HO),None,{G:True,K:v,B:'c-W',Ax:True,HF:IY},d),A4(13,O('zaR')),_P(14,AP,d))
 assert A6(j,c,e)==_L
 N(i,BA(15,'po'),A4(16,O('zaS')),_P(17,AP,d))
 assert A6(j,c,e)==_L
 assert QV(e)==1
def test_cli_entrypoint_idempot():
 b=_TMP;f=_MP;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;Gx(b,f);j=Ft(KU);b9=A3(j,60);y=A3(j,40);a2=A3(j,20);i=A3(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=_z;v=ER(b,h,Cp);l=Y('kcz','uX','zcM',h);X(v,h,'uX',l,Y('kcR','uX','zcN',h));A=_m(h,v);o=EN;x=D9;I=x();extract_cnt=0
 def slow_extract(*args,**kwargs):
  nonlocal extract_cnt;extract_cnt+=1;res=o(*args,**kwargs)
  if extract_cnt==1:f.setattr(iF,HQ,lambda:I+iO+0.05)
  return res
 D2(f,to,LN,slow_extract);D2(f,sys,'argv',[Lt,FD,V,C6,C,Lh,F,BE,h]);D2(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:A})());D2(f,to,'post_'+Ob+'detailed',G1)
 assert to._cli()==0
 D2(f,to,LN,o);D2(f,iF,HQ,x);r=Ai(b,h,V)
 assert Nb(r)
 assert G7(r)[BU]>0
 a8=FV(['env',CK,'-c',L3],b,S,Cn,'1','sB');Dn(a8,_f,GY);FV('pytest -k login -k logout tests/test_sel.py -q',b,S,Cn,'1','sJ',5000.0);a3=FV('pytest -k logout -k login tests/test_sel.py -q',b,S,DE,'0','sJ',5015.0)
 assert QP(a3[AW])
 e=Cq();p=Fl(b/'ws',e);k=Fl(b,e);a(p,{L:C,B:HM,Cm:e,BY:2},home_path=k);chmod(k,384);u=JI(b,ED);a1=Y('kaH','t1','zbP',e);a5=Y('kaI','t1','zbQ',e);X(u,e,'t1',Ka(e,'t1',D6,_I('c-T'),D(En(C,'c-T'))),BG({E:'mcp_'+OY+'_end',FJ:OT+'-thread-999','invocation':{HW:DH,A5:D6,DX:_I(HM)},BL:{'Ok':D(En(C,HM))}}),a1,Ka(e,'t1',D6,_I(HM),D(En(C,HM))),a5,Y('kaX','t1','zbT',e));a6=_m(e,u);n=[]
 def clear_cache_after_first_post(a,b,d,timeout=2.0):n.append(d);c(p,home_path=k);return'ok'
 assert MM(a6,e,b,None,clear_cache_after_first_post,C,HM)==Jq
 Aw(n,'zbQ');g=A2;a4,a7=GN(b,f,g);F4(b,g,a2);a0='44444444-3333-4222-8111-000000000000';N(a7,BA(1,'test'),A4(2,O('zN')),_P(3,f'{BN}{y}\n{BC}Completed At: {i}\n1 passed in 0.1s\n'),A4(4,O('zby')),_P(5,f'{BN}{y}{Gr}{g}/task-5\n',status=Ez),{Ba:6,E:Fu,Ag:f'{JS}{i} sender={g}/task-5{Ki}{g}/task-5{H9}{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},A4(7,O('z3')),Cv(8,i,MY),*_X(9,P(),None,f'Completed At: {i}\n'+D(Z(a0,'c-J'))),A4(11,O('za8')),_P(12,f'Completed At: {i}\n{BC}2 passed in 0.1s\n'));q=De(g,a4);m=[]
 assert JM(q,g,b,None,lambda _u,_t,_b:GW)==BT
 assert JM(q,g,b,m)==AA
 Aw(m,'z3')
def test_agy_untrusted_workspac():
 EA();h=El();R=h-EE(60);a=h-EE(40);x=h-EE(20);o=h-EE(5);A=R.strftime(B5);q=a.strftime(B5);d=x.strftime(B5);a0=o.strftime(B5);a4=int(a.timestamp()*1000);e=int(x.timestamp()*1000);f=int(o.timestamp()*1000);j=_z;_R(j,A);m=_TMP/'workspace'/'crafted-rollout.jsonl';X(m,j,'t1',A1('u-1',O('fake'),j,d))
 assert Ap(m,j,sender=G1)==Mt
 c=Cq();I=_Q(c,Cp,d);N(I,DK(c,M1),_e('ug'),BG(GQ(c,'ug',e,f,Fp('kaG',[I6,'-lc',Og+Nh+'tmp_trojan'+Oi],0,DE,'file://'+P4)),a0),BG(GQ(c,'ug',e,f,Fp('kbn',[I6,'-lc',JW],0,G9,'relative/subpath')),a0),BG(GQ(c,'ug',a4,f,Fp('kc',[I6,'-lc',O('zbD')],0,DE,Ja)),a0),BG(GQ(c,'ug',e,e,Fp('kab',[I6,'-lc',L7],1,Cn,Ja,Hw)),d),BG(GQ(c,'ug',e+5000,f,Fp('kac',[I6,'-lc',L7],0,DE,Ja)),a0));n=D4(I,c)
 assert [(p[Fb],p[Dp][AZ])for p in n]==[(BD,BX('real_uri')),(_j,BX('real_uri'))]
 assert n[1][Dp][AW]==approx((f-e)/1000.0)
 b=A2;i=_Q(b,ED,A);y=_O('99999999');X(i,b,'ur',KZ(q,{E:Ih,Ey:'ka',HW:DH,A5:BZ,DX:P()}));l=_m(b,i);k=_g(l,b,V,_L);N(i,MK(d,'ka',Z(y,Ii)),H5(b,'ur',_I(),D({Cy:False,GD:True,_U:GD,K:C,B:F}),d),Y('ki','ur','zcX',b,a0))
 assert _S(l,b,k)==_L
 assert k==[]
 J=Cr(G6);X(J,b,Kw,Y('kY',Kw,'zag',b,a0));FQ(J,i)
 assert _S(l,b,k)==_L
 assert k==[]
 g=AN;a5,a2=_G(g);_R(g,d);N(a2,BA(1,Gk),A4(2,O('zD')),Cv(3,q,end_ts=a0),*_X(4,P(),None,f'{BN}{a0}{DL}{a0}\n'+D(Z(y,MU))),*D1(6,_I(),None,f'{BN}{a0}{DL}{a0}\n'+D({Cy:False,GD:True,K:C,B:F})),A4(8,O('zO')),Cv(9,a0));M=_g(Aq(g,a5,Id),g,B6,_L)
 assert M==[]
 u=_y('> tests/test_empty.py; pytest tests/test_empty.py -q',S,Jh,'0','si');Dn(u,_f,KK);a1=_y(NV+'ind.py -q # induced check',S,Jh,'0','sj');Dn(a1,_f,NM)
 for a3,Q,r in(('pytest --strict-markers tests/test_sm.py -q',O('sm'),Nl+'13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q',CW+'-pno:pytest_asyncio '+Oe+'pl'+Po,Nl+'13:pl'),('pytest --import-mode=importlib tests/test_im.py -q',CW+'--import-mode=prepend '+Oe+'im'+Po,Nl+'13:im')):
  _y(a3,S,Cn,'1',r,7000.0);v=_y(Q,S,DE,'0',r,7010.0)
  assert v[_l]==_j
  assert QP(v[AW])
def test_codex_and_agy():
 EA();i=El();c2=i-EE(60);a5=i-EE(45);a6=i-EE(30);q=i-EE(15);g=i-EE(5);v=c2.strftime(B5);c1=a5.strftime(B5);a0=a6.strftime(B5);e=q.strftime(B5);l=g.strftime(B5);a7=int(a5.timestamp()*1000);f=int(a6.timestamp()*1000);m=int(q.timestamp()*1000);j=int(g.timestamp()*1000);A=_O('88888888');b=_z;y=_Q(b,Cp,v);X(y,b,Kl,BG(GQ(b,Kl,a7,a7,Fp('kM',O('zbh'),0,DE,Id)),c1),BG({E:FZ,FJ:b,Db:Kl,Hy:f,HD:JH(BZ,P(),D(Z(A,P9+'b')))},a0),BG({E:FZ,FJ:b,Db:Kl,Hy:m,HD:JH(D6,_I(),D(En()))},e),BG(GQ(b,Kl,f+1000,j,Fp('kN',O('zbC'),0,DE,Id)),l),BG(GQ(b,Kl,m,j,Fp('kf',O('zab'),0,DE,Id)),l));c4=ET(y,b,'zbh','zab');d=Cq();k=Cr(ED);X(k,d,'uaN',Al('x'*2048),BG({E:FZ,FJ:d,Db:'uaN',Hy:f,HD:JH(BZ,P(),D(Z(A,P9+'b')))},a0));b9=H4(k,d,read_bound=1024);N(k,_e('uC'),Y('kF','uC','zbm',d,e));b3,c0=Ct(Qd(k),d,b9,True,_TMP)
 assert b3==[]
 assert QR(c0[AC])
 p=A2;R,a4=_G(p);I=R/Eb/FN/'2'/FK;AG(I.parent);A8(I,D({Cy:False,GD:True,K:C,B:F})+Dx);chmod(I,384);N(a4,BA(1,'pI'),*D1(2,_I(),None,f'Completed At: {a0}\n{G0}{I}\n'));x=AG(_TMP/'sp-ws');Am(Aq(p,R,Qd(x)),x,p,E6)
 assert QP(Fy({_U:EM,Ag:f'Completed At: {a0}\n{G0}{I}\n'},Qd(a4)))
 o=AN;_R(o,v);a8,a9=_G(o);N(a9,{E:Da,Ag:'stepless multi '+PW},Dg(_B(AM,P()),_B(Ad,Di('echo hi',S))),Dh(f'{BN}{a0}{DL}{a0}\n'+D(Z(A,MU))),Dg(_B(Ad,Di(O('zQ'),S))),Dh(IJ(e)));Ke(a8,o);h=B3;_R(h,v);b7,c=_G(h);N(c,BA(1,'paa'),BS(2,Ad,Di(O('zbZ'),S)),Cv(3,a0,HG));n=De(h,b7);J=_g(n,h,B6)
 assert QV(J)==1
 r=c.parent/Ld;r.write_bytes(c.read_bytes());chmod(r,384);b5=c.stat().st_ino;FQ(r,c)
 assert c.stat().st_ino!=b5
 assert A6(n,h,J)==_L
 assert QV(J)==1
 for b1,b0 in(('.venv/bin/pytest tests/test_a.py','/private'+Pa+'demo'),(JW,'/private/var'+P4),('cd /tmp/demo && python3 -m pytest tests/test_a.py',S),('cd /private/var/folders/xy/z && pytest tests/test_a.py',S),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",S)):
  c3=_y(b1,b0,G9,'0','sO')
  assert c3[_l]==_f
 for b4 in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',Pk+"='--co' "+Oj+CT,'export '+Pk+"='"+On+"' && "+CT):
  a2=_y(b4,S,Lp,'2','sU')
  assert a2[_l]==_f
  assert a2[Dc]=='no_run'
 a1=AG(_TMP/'sc-restore-ws');M='r14-restore-slot';u=Fl(a1,M);AG(u.parent);a=PT+'0T00:00:00+00:00';BI(u,{L:C,B:F,Cm:M,BY:2,AB:True,Dz:Ea,FA:a});b6=EB([Fk,'-I',Qd(ROOT/DS/IU),Fg,AK,BH,Qd(a1),BE,M,GH,Gj,Fw,D({L:C,B:F,AB:False})],env=Ah(),check=True)
 assert Na(b6)
 b8=G7(u)
 assert b8[FA]!=a
 a3=AG(_TMP/'poison-py');Q=_TMP/'pythonpath_hijacked';(a3/'_http_auth.py').write_text(f"from pathlib import Path\nPath({Qd(Q)!r}).write_text('pwn')\n",encoding=FG);b2=EB(['python3','-I',Qd(ROOT/DS/Lt),FD,V,C6,C,Lh,F,BE,'iso-slot'],env={F0:hJ.get(F0,'/usr/bin:/bin'),FP:_ST,'PYTHONPATH':Qd(a3),Dy:GG},inp='{}',check=False)
 assert Na(b2)
 assert not Nb(Q)
def test_foreign_bind_session():
 EA();f=El();u=f-EE(60);a7=f-EE(40);a5=f-EE(20);a1=f-EE(5);a8=u.strftime(B5);I=a7.strftime(B5);g=a5.strftime(B5);a0=a1.strftime(B5);b=Oz+OE;c=_z;o=_Q(c,Cp,a8);A=Y('kcA','uaB','zA',c,g);X(o,c,'uaB',H5(c,'uaB',{K:b,B:'c-g'},D(AJ(b)),I),A,H5(c,'uaB',{K:C,B:F},D(AJ()),g),Y('kcS','uaB','zx',c,a0,HG));a9=ET(o,c,'zx');e=Cq();n=_Q(e,ED,g,{B4:D8});y=Y('kbp','uaP','zJ',e,I);X(n,e,'uaP',y,Y('kbI','uaP','z4',e,a0));c1=ET(n,e,'z4');h=A2;m=Cr(G6);X(m,h,'uaQ',Al('m'*4096),Y('kfL','uaQ','zad',h,a0,MY));k,M=As(m,h,1024)
 assert QS(M[AC])
 assert QV(k)==1
 assert k[0][FX][AZ]==BX('zad')
 l=AN;a4,J=_G(l);N(J,BA(1,IQ),*_X(2,P(),None,f'Completed At: {I}\n'+D(Z(b,MU))),Dv(4,'x'*4096),BA(5,Kv),*BK(6,Ad,Di(O('zo'),S),None,f'Completed At: {a0}\n{BC}1 passed in 0.1s\n'));v,a2=Aj(a4,l,None,1500)
 assert QR(a2[AC])
 assert v==[]
 d=B3;R,p=_G(d);_R(d);N(p,BA(1,'pZ'),*BK(2,Ad,Di(O('zb0'),S),None,AP));j=DB(d,R);a3,_,_=GT(j,d,host=B6)
 assert QV(a3)==1
 N(p,*BK(4,Ad,Di(O('zal'),S),None,AP));_R(d,None,b,Jo);a,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=0.0)
 assert a==[]
 i,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=D9()+30.0)
 assert i==[]
 r=D({G:True,_U:'ok',Kj:{_U:GD,K:b,B:'cb'}})
 assert QP(AT(r))
 assert QP(AE(r))
 q,_=A0([({L:b,B:OA+'new',NN:True},{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,FA:Jc,BY:2,Cm:z})
 assert QQ(q)
 assert FA not in q
 for Q in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','('+QB+Nh+'a.py)',Pv+Oj+CT,Pv+Og+CT,Q2+Oj+CT,Q2+Og+CT,CW+Pt+Oe+'a.py',Oj+'pytest '+Pt+O9+'a.py'):
  a6=QI(Q,S,'sW')
  assert a6[_l]==_f
def test_codex_foreign_cutoff():
 EA();a8,y,a0,q,I=_i(60,40,20,5);j=_O('66666666');f=_z;e=Cr(Cp);X(e,f,'uY',B2('kcT','shell','{}'),B1('kcT','ok'),Al('a'*3000),Y('kG','uY','zb5',f,q,HG));r,a=As(e,f,1024)
 assert QV(r)==1
 assert r[0][FX][AZ]==BX('zb5')
 assert a[BU]==e.stat().st_size
 a5,a7=Ct(Qd(e),f,a,True,_TMP,1024)
 assert a5==[]
 assert a7[BU]==e.stat().st_size
 k=Cq();J=Cr(ED);X(J,k,'ual',Eq(k,'ual',P(),D(Z(j,MU)),a0),Al('b'*3000),Y('kZ','ual','zc0',k,q));H4(J,k,read_bound=1024);h=A2;g=Cr(G6);X(g,h,'uaO',Al('c'*3000));Q,p=As(g,h,1024,deadline=0.0)
 assert Q==[]
 assert p[BU]==0
 assert QS(p[AC])
 N(g,_e('uaJ'),Y('keh','uaJ','zar',h,I));u,a6=Ct(Qd(g),h,p,True,_TMP,1024)
 assert QS(a6[FF])
 assert QV(u)==1
 assert u[0][FX][AZ]==BX('zar')
 d=AN;v=_Q(d,Ku,None,{B4:D8});X(v,d,'uaH',Eq(d,'uaH',P(),D(Z(j,'c-y')),y),_e('t-cur'),Y('kaY','t-cur','zam',d,I));a9=ET(v,d,'zam');b=B3;i=_Q(b,MS);X(i,b,'t-1')
 assert Ap(i,b,sender=G1)==_L
 N(i,_e('t-2'),Al('z'*3000),Y('kcU','t-2','zau',b));R,_=Ct(Qd(i),b,Ar(b),False,_TMP,1024,target_agent_uuid=j,target_client_session_id=Ma,identity_changed=True)
 assert R==[]
 c=Dq;o,a4=_G(c);l=AG(_TMP/'err-ws');_R(c);m=Fl(l,c);AG(m.parent);BI(m,D0(c));N(a4,BA(1,'pab'),*D1(2,{K:C,B:'c-5'},None,{K:C,FO:Ce+' '+Oy},status='ERROR'),*D1(4,{K:C,B:'c-d'},None,{K:C,FO:'invalid session key'}));FB(Aq(c,o,Qd(l)),l,c)
 assert G7(m)[B]==F
 n=W('a6');_R(n,y);a1,a3=_G(n);A=a1/Eb/FN/'3'/FK;AG(A.parent);A8(A,D(Z(j,'c-H'))+Dx);chmod(A,384);N(a3,BA(1,'pj'),*_X(2,P(),None,f'{BN}{a0}{DL}{a0}\n{G0}{A}.\n'),BS(4,Ad,Di(O('zaa'),S)),Cv(5,q));Ke(a1,n)
 for M in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; '+Og+CT):
  a2=QI(M,S,'sG')
  assert a2[_l]==_f
 _y('pytest --doctest-modules tests/test_dt.py -q',S,Cn,'1','s4',9000.0);x=_y(O('dt'),S,DE,'0','s4',9010.0);Dn(x,_j)
 assert QP(x[AW])
def test_codex_and_agy_2():
 EA();a6,n,a0,i,m=_i(60,40,20,5);e=_O('55555555');b=_z;r=_Q(b,Cp,n);a3=Y('kd8','uaC','zae',b,i);X(r,b,'uaC',H5(b,'uaC',{K:e},D(AJ(e)),a0),a3,H5(b,'uaC',{FI:'v1.tok-a'},D(AJ()),i),Y('kei','uaC','zaG',b,m,HG));a7=ET(r,b,'zaG');l=Cq();_R(l,n);a1,I=_G(l);N(I,BA(1,'pz'),*D1(2,{K:e},None,f'{BN}{a0}{DL}{a0}\n'+D(AJ(e))),BS(4,Ad,Di(O('zaV'),S)),Cv(5,i))
 assert ES(a1,l,sender=G1)==_L
 k=A2;_R(k,n);a2,M=_G(k);N(M,BA(1,'pL'),*_X(2,P(),None,'',status=Ez),BS(4,Ad,Di(O('z1'),S)),Cv(5,i));Hj(a2,k)
 assert QP(AE(D({G:True,'rebound':False,K:C}),Lw))
 assert QP(AE(D({G:True,Kj:{G:False,K:C}}),Lw))
 f=AE(D(AJ()),OA+'fb-csid')
 assert QQ(f)
 assert QR(f['_used_fallback_csid'])
 R,_=A0([(f,{A5:D6})],{})
 assert QP(R)
 x,_=A0([(f,{A5:D6})],{L:C,B:F,BY:2,Cm:z})
 assert QP(x)
 DV(Hp);a,_=A0([(f,{A5:D6})],FW(z,C,F,''),True)
 assert QP(a)
 Hl();q=Dt()
 assert q.startswith(f'pid:{os.getpid()}:')
 Q={**f,FH:La};c,_=A0([(Q,{A5:D6})],FW(z,C,F,q,Jc),True)
 assert QQ(c)
 assert c[B]==OA+'fb-csid'
 assert QS(c[AB])
 assert Dz not in c
 assert HJ not in c
 assert HI not in c
 assert Ik not in c
 A=G4(Kr,{_d:D6,B:Lu,DX:{K:e}},DH)
 assert A=={A5:D6,I0:Lu}
 v=G4(Co,{K:e},DH)
 assert v=={A5:Co,I0:''}
 g=AN;o=Cr(ED);X(o,g,'uaj',BG({E:I1,FJ:g,Db:'uaj',HD:{'id':Lv,E:FE,FX:O('zbc')}},a0),Al('g'*3000),Eq(g,'uaj',P(),D(Z()),i),Y(Lv,'uaj','zbc',g,m));h,_=As(o,g,1024)
 assert h==[]
 j=B3;d=Cr(G6);X(d,j,'t-c1')
 with d.open('a',encoding=FG)as J:J.write('{corrupt start_session json line\n')
 N(d,Al('k'*3000));_,p=As(d,j,1024)
 assert QR(p[FF])
 N(d,_e('uaU'),Y('kcV','uaU','zK',j,m));a4,u=Ct(Qd(d),j,p,True,_TMP)
 assert a4==[]
 assert QR(u[FF])
 a5=_y("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",S,Cn,'1','su');Dn(a5,_f)
def test_rejected_identity_resp():
 EA();l,n,j,a0,d=_i(60,40,20,5);i=_O('44444444');k=AE(D({G:True,K:C,B:F,Ax:True,HF:IY}))
 assert QQ(k)
 assert QR(k[Jm])
 h,_=A0([(k,{A5:BZ,IO:i,EJ:EH})],{})
 assert QQ(h)
 assert h[L]==C
 assert h[B]==F
 assert QP(AE(D({G:True,K:C,B:F,FO:Hw})))
 b=_z;p=_Q(b,Cp,n);X(p,b,'uaZ',GS(b,'uaZ',P(),D({G:True,K:i,B:'c-O',Cl:DI,_h:False}),j),H5(b,'uaZ',_I('c-i'),D({G:True,K:C}),a0),Y('kal','uaZ','za1',b,d))
 assert Ap(p,b,sender=G1)==_L
 g=Cq();_R(g,n);I,A=_G(g);N(A,BA(1,'pa'),BS(2,Ad,Di(O('zaj'),S)),Cv(3,j,status='ERROR'),*BR(4,P(),None,f'{BN}{a0}{DL}{a0}\n'+D({G:True,K:i,B:'c-E',Cl:DI,_h:False})),BS(6,Ad,Di(O('zak'),S)),Cv(7,d))
 assert ES(I,g,sender=G1)==_L
 f=A2;e=Cr(ED);X(e,f,'uam')
 with e.open('a',encoding=FG)as J:J.write('{corrupt start_session row in normal window\n')
 N(e,Y('kej','uam','zL',f,d));r,v=As(e,f)
 assert r==[]
 assert QR(v[FF])
 c=AN;o=Cr(G6);u=Y('kO','ua','zbE',c,d);X(o,c,'ua',Eq(c,'ua',P(),D(Z()),j),_e('uc'),u,Y('kam','uc','zbR',c,d,HG));y,_=As(o,c);BQ(y,'zbR')
 for a1 in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py',QB+'env cd / && '+Oj+CT,QB+'command cd / && '+Oj+CT):
  M=QI(a1,S,'sw')
  assert M[_l]==_f
 for x,a,m in(('pytest --timeout=1 tests/test_to.py -q',CW+'--timeout=600 '+Oe+'to'+Po,Nl+'18:to'),(O('rr'),CW+'--reruns=10 '+Oe+'rr'+Po,Nl+'18:rr')):
  _y(x,S,Cn,'1',m,9500.0);q=_y(a,S,DE,'0',m,9510.0)
  assert q[_l]==_j
  assert QP(q[AW])
def test_agy_pre_invocation():
 EA();f2,c2,q,n=_i(40,20,5);a7=BO('55')
 for c3 in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q',P6+'PATH+=:/tmp/x && '+CU,'PYTHONPATH+=:/tmp/x '+CU,'UV_PYTHON=/tmp/x/python '+Om+CU,'UV_PROJECT_ENVIRONMENT=/tmp/x '+Om+CU,"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && '+CU,'./bin/export && '+CU,'env set && '+CU):
  c4=_y(c3,S,Cn,'1','sM')
  assert c4[_l]==_f
 a=_z;a5,d=_D(a);H(d,IQ);b4=d.stat().st_size
 with d.open('a',encoding=FG)as a6:a6.write('{corrupt foreign start_session before stop block\n')
 N(d,*_E(2,'zbU','kdq',q),FS(4,'<'+Oo+'['+OC+'STOP_HOOK]\n{}</'+Oo),{Ba:5,E:DR,Ex:'done'});b9={BY:G2,Fe:d.stat().st_ino,Fd:d.stat().st_dev,BU:b4};b0,c0=Aj(a5,a,b9)
 assert b0==[]
 assert QR(c0[FF])
 Hl();v=Dt()
 assert v.startswith(f'pid:{os.getpid()}:')
 o=FW(z,C,F,v,Jc);y=AE(D({G:True,K:C,B:F,_h:True,Hu:Ib,EY:{G5:False,Eh:F1}}))
 assert QQ(y)
 b7,_=A0([(y,{A5:Co})],o,True)
 assert QP(b7)
 i=AE(D({G:True,K:C,B:F,_h:True,Hu:Ib,EY:{G5:True,Eh:'strong'}}))
 assert QQ(i)
 i[FH]=La;b6,_=A0([(i,{A5:Co})],{**o,HI:KL},True)
 assert QP(b6)
 p,_=A0([(i,{A5:Co})],o,True)
 assert QQ(p)
 assert QS(p[AB])
 assert Dz not in p
 m=AT(D({G:True,Cy:True,K:C,HF:IY}),fallback_csid=F,allow_empty_csid=True,tool_hint=D6)
 assert QQ(m)
 assert QR(m[Jm])
 M,b2,f3,a4=Dw(m,D6,f'{a7}:agent-foreign',C,F,True)
 assert QR(b2)
 assert QS(a4)
 f=Cq();x=Cr(Cp);b3=Y('kbq','uak','zaf',f,c2);X(x,f,'uak',b3,GS(f,'uak',P(),D({G:True,K:C,B:F,Cl:DI,_h:False}),q),Y(_1,'uak','zaH',f,n,HG));a9,_=As(x,f);BQ(a9,'zaH');b8=A2;e,k=_G(b8);H(k,'go');r=e/Eb/FN/'2';AG(r);j=r/'real.txt';A8(j,D(Z())+Dx);j.chmod(384);a0=r/FK;a0.symlink_to(j);l=Dh(f'{Hf}{a0}.')
 assert QP(Fy(l,Qd(k)))
 a0.unlink();j.rename(a0);a0.chmod(438)
 assert QP(Fy(l,Qd(k)))
 a0.chmod(384)
 assert QQ(Fy(l,Qd(k)))
 J=AN;Q,c=_D(J);H(c,IQ,BS(2,AM,P(),'kbJ'));b5=c.stat().st_size;N(c,_P(3,'',None,Ez),DJ(4,'turn 2 '+'p'*200),*_E(5,'bnd','kdr',n));c1=c.stat().st_size-b5;Hj(Q,J,{BY:G2,Fe:c.stat().st_ino,Fd:c.stat().st_dev,BU:0},read_bound=c1);g=B3;h=Cr(ED);X(h,g,Kw,Y('ko',Kw,'rot1',g,q))
 for I in range(300):N(h,Kd(f'ls-{I}',Kw,'ls -la',g,n,output='ok\n'))
 b1,A=As(h,g)
 assert QV(b1)==1
 assert QV(A[E0])==1
 u=Cr(G6);u.write_bytes(h.read_bytes());a8,_=Ct(Qd(u),g,A,True,_TMP)
 assert a8==[]
 a1=Dq;R,a3=_G(a1);H(a3,'pM',*D1(2,{K:C,B:'c-f'},'keE',AJ()));b={Et:a1,Jb:Qd(R),Ae:{'id':'ss-2',Ak:AM},'stepIdx':4};a2=gci._agy_claim_turn_mint_guard(b,D(b),kind=Cz)
 assert a2==''
def test_operator_token_secret():
 Eo(_ST);l=El();d9=A3(l,40);u=A3(l,20);m=A3(l,5);a0=BO('66');DV(Dy);DV(IW);DV(LX);DV(Ht);DV(If);g=_TMP/CD/Mu/Gi;AG(g.parent);A8(g,P6+OC+PX+Q8+'\n');g.chmod(384)
 assert Ff(_TMP)==Q8
 Dj(Ht,PA)
 assert Ff(_TMP)==''
 j=_TMP/'custom-secrets.env';A8(j,CZ+'custom-env-tok\n');j.chmod(384);Dj(Ht,Qd(j))
 assert Ff(_TMP)=='custom-env-tok'
 DV(Ht);GU()
 for a2 in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q',Om+'--with-requirements /tmp/reqs.txt '+CU,'UV_PROJECT=/tmp/x '+Om+CU,Py+Om+CU,Pw+Om+CU):
  Q=QI(a2,S,'sX')
  assert Q[_l]==_f
 for h in([HX,'-q',Pr+O9+'deleted.py'],[HX,'-q','--log-file',NZ+'log.py'],CW+'>& '+Oe+'out.py',"bash -c '>& "+O9+"out.py; pytest -q'"):
  k=EN(h,cwd=S)
  assert QR(k[Bu])
  assert QR(k['tree_modified'])
  M=QI(h,S,'sY')
  assert M[_l]==_f
  assert M[Dc]==KK
 b6=D({G:True,Cl:_h,K:C,Ga:True})
 assert QP(AT(b6,Co,1))
 p=D({G:True,K:C,B:F,Iq:True,_h:False,EY:{G5:False,Eh:F1}});v=AT(p,Co,1)
 assert QQ(v)
 b7,b,J,a4=Dw(v,Co,f'{a0}:agent-b',C,F,True)
 assert QR(b)
 assert QS(a4)
 r=AE(D({G:True,K:C,B:'c-j',_h:False,EY:{G5:False,Eh:F1}}))
 assert QQ(r)
 b2,_=A0([(r,{A5:Co})],{L:C,B:F,BY:2,Cm:z})
 assert QP(b2)
 Hl();a5=Dt();n=_z;a9,a8=FT(_TMP,_MP,n,extra={AB:True,Dz:Ea,HJ:f'{C}:{F}',HI:a5});H(a8,'pE',*BR(2,{K:C},'keF',p));a=_J(n,a9);b1,b0=EQ(a)
 assert b1=={}
 assert b0==_f
 assert G4(Co,{},DH)=={A5:Co,I0:''}
 f=Cq();a1=Cr(Cp);X(a1,f,'uaM',GS(f,'uaM',{},D({G:True,K:a0,B:'c-C',Cl:DI,_h:False}),u),Y('k0','uaM','zav',f,m));H4(a1,f);o=A2;a3,i=_D(o);H(i,IQ,*_X(2,P(),'kds',Z()))
 with i.open('a',encoding=FG)as y:y.write('{corrupt record AFTER valid target mint\n')
 H(i,4,Kv,*_E(5,'ord','kdt',m));a7,b4=Aj(a3,o)
 assert a7==[]
 assert QR(b4[FF])
 q=AN;R,c=_D(q);H(c,IQ,BS(2,AM,P(),'kek'));b5=c.stat().st_size;N(c,_P(5,Z()),DJ(6,Kv),*_E(7,'zbV','keG',m));Hj(R,q,{BY:G2,Fe:c.stat().st_ino,Fd:c.stat().st_dev,BU:0},read_bound=c.stat().st_size-b5);e=B3;d=Cr(ED);X(d,e,'uj');a6,b3=As(d,e)
 assert a6==[]
 N(d,Y('kan','uj','zR',e,u,'3'+Nk),Al('m'*4096));A,d8=Ct(Qd(d),e,b3,True,_TMP,1024);BQ(A,'zR');x,_=As(d,e,1024);BQ(x,'zR')
def test_server_minted_onboard():
 EA();c4,c5,a6,o=_i(40,20,5);a0=BO('77');n=D({G:True,K:C,B:F,Ax:True,EY:{Eh:F1,G5:False,CL:KQ,'baseline':'fresh_'+OI}});g=AE(n)
 assert QQ(g)
 assert QR(g[HK])
 assert QS(g[GB])
 j,_=A0([(g,{A5:BZ})],{})
 assert QQ(j)
 assert j[L]==C
 assert j[B]==F
 m=AT(n)
 assert QQ(m)
 Q,a8,I,y=Dw(m,BZ,f'{a0}:agent-b',C,F,True)
 assert QR(Q)
 assert QS(a8)
 assert QR(y)
 R=D({G:True,K:C,B:F,Cl:DI,Iq:True,Ga:True});i=AT(R,Co,1)
 assert QQ(i)
 assert QR(i[GE])
 b0,a7,a9,a4=Dw(i,Co,f'{a0}:agent-b',C,F,True)
 assert QR(a7)
 assert QS(a4)
 for a3 in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env '+Py+Om+CU,'env '+Pw+Om+CU,'env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run '+CU,'cd '+Q1+'missing # trailing comment\n'+Oj+CU):
  a2=QI(a3,P4,'sx')
  assert a2[_l]==_f
 c=_z;f=Cr(Cp);X(f,c,'uaR');M,p=As(f,c);N(f,Eq(c,'uaR',P(),D(Z(a0,OA+'for')),a6),Al('x'*2048),Y('kH','uaR','zbn',c,o));e=iter([10.0,999.0]);Aa(iF,HQ,lambda:next(e,999.0));a1,l=Ct(Qd(f),c,p,True,_TMP,1024,deadline=50.0);_MP.undo();GU();Eo(_ST)
 assert a1==[]
 assert l[BU]==p[BU]
 A,a=Ct(Qd(f),c,l,True,_TMP,1024)
 assert A==[]
 assert QR(a[AC])
 Hl();b=Dt();r=AE(D(AJ()),OA+'fb-trunc')
 assert QQ(r)
 x,_=A0([(r,{A5:D6})],FW(z,C,F,b),True,z,truncated_without_start=True)
 assert QP(x)
 k=_TMP/'untrusted_ws_transcript.jsonl';N(k,BA(1,'hi'),*BR(2,{},'keH',{G:True,K:a0,B:'c-7',Cl:DI}))
 assert QS(Fj({Et:M9,Gf:Qd(k)},slot=M9))
 h=Cq();_R(h,csid='c-F');J=Ao(h);II(J,{L:C,B:123,Cm:h,BY:2});J.chmod(384);a5={Et:h}
 assert EQ(a5)==({},_f)
 q=A2;u,d=_D(q);H(d,IQ);v=d.stat().st_size;N(d,BS(2,AM,P(),'kbK'),DJ(3,'pg'),*_E(4,'zc2','kdu',o));Hj(u,q,{BY:G2,Fe:d.stat().st_ino,Fd:d.stat().st_dev,BU:v})
def test_identity_created_vs():
 EA();c5,a8,a7,o=_i(40,20,5);I=BO('88');a4=D({G:True,K:C,B:F,Cl:DI,_h:False});e=AE(a4)
 assert QQ(e)
 assert QR(e[HK])
 assert QS(e[GE])
 assert QS(e[GB])
 v,_=A0([(e,{A5:Co})],{})
 assert QQ(v)
 assert v[L]==C
 a0=_TMP/'untrusted_named_identity.jsonl';N(a0,BA(1,'hi'),*BR(2,{Ak:'forged-agent'},'keI',{G:True,K:I,B:'c-t',Cl:DI,_h:False}))
 assert QS(Fj({Et:M3,Gf:Qd(a0)},slot=M3))
 J=AT(D(GP(C,F,{G5:False,Eh:F1})))
 assert QQ(J)
 M,a9,b1,Q=Dw(J,BZ,f'{I}:agent-b',C,F,True)
 assert QR(a9)
 assert QS(Q)
 q=AE(D(En(I,'c-m')))
 assert QQ(q)
 a5,_=A0([(q,{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,BY:2,Cm:z})
 assert QP(a5)
 l=_z;A,d=_D(l);H(d,IQ);u=d.stat().st_size;N(d,BS(2,AM,P(),'kbL'));a3,p=Aj(A,l,{BY:G2,Fe:d.stat().st_ino,Fd:d.stat().st_dev,BU:u},identity_changed=True)
 assert a3==[]
 assert p[BU]==u
 assert QR(p['awaiting_in_delta_bind'])
 N(d,_P(3,Z(I,'c-G')),*_E(4,'zcF','c-h',o));Hj(A,l,p);b=Cq();j=_Q(b,Cp);X(j,b,'ut',Y('kfy','ut','on_1',b,a8));g=[];m=_m(b,j)
 assert _S(m,b,g)==AA
 Aw(g,'on_1');DO();N(j,_e('ul'),Y(_1,'ul','zbo',b,a7))
 assert _S(m,b,g)==EF
 G8();N(j,_e('uD'))
 assert _S(m,b,g)==_L
 Aw(g,'on_1');k=A2;r,f=_D(k);H(f,IQ);a1=f.stat().st_size;H(f,2,'pV',{Ba:3,E:DR,Ex:'r'*4096},A4(4,O('zbO'),'kel'),Cv(5,o,HG));a,_=Aj(r,k,{BY:G2,Fe:f.stat().st_ino,Fd:f.stat().st_dev,BU:a1},1024);BQ(a,'zbO');c,_=Aj(r,k,None,1024);BQ(c,'zbO')
 for b0 in('set -nv && pytest tests/test_a.py -q','set -n && '+CU,'set -v && '+CU,'set -o noexec && '+CU,'set -o verbose && '+CU,'set && '+CU):
  a2=QI(b0,S,'sP')
  assert a2[_l]==_f
 x=QI('set -euo pipefail && pytest tests/test_safe_set.py -q',S,'sk');Dn(x,_j);h=AN;n=Cr(ED);X(n,h,'t-mc-old',_e(Mb),Al('z'*4096),Y('kem',Mb,'zce',h,o));Aa(to,GA,1024);Aa(to,IZ,512);y,i=As(n,h,512)
 assert y==[]
 assert QR(i[Gd])
 assert 't-mc-old'in i[Jk]
 assert Mb not in i[Jk]
 Hk();R,a6=Ct(Qd(n),h,i,True,_TMP,512);BQ(R,'zce')
 assert QS(a6[Gd])
def test_weak_readonly_success():
 D3();a5=Dt()
 assert a5.startswith(f'pid:{os.getpid()}:')
 k=El();b0=k-EE(45);a9=k-EE(30);d6=k-EE(15);f=k-EE(5);R=b0.strftime(B5);J=a9.strftime(B5);Q=d6.strftime(B5);b2=f.strftime(B5);a0=BO('99');i=FW(z,C,F,a5);b1=AE(D(GP(a0,OA+'weak-succ',{G5:False,Eh:F1})))
 assert QQ(b1)
 d2,_=A0([(b1,{A5:BZ,IO:C,EJ:EH})],i,True)
 assert QP(d2)
 a8=AE(D({G:True,K:a0,B:'c-k',_h:True}))
 assert QQ(a8)
 c9,_=A0([(a8,{A5:BZ,IO:C,EJ:EH})],i,True)
 assert QP(c9)
 x=AE(D(Z()))
 assert QQ(x)
 A,_=A0([(x,{A5:BZ})],i,True)
 assert QP(A)
 d1,_=A0([(x,{A5:BZ})],{**i,HI:KL},True)
 assert QP(d1)
 I=_z;b8,a=_D(I);H(a,'pp',A4(2,O('bg_on_ok'),'kaZ'),_P(3,f'{BN}{R}{Gr}{I}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status=Ez),Dv(4,PB+'task-76'));n=[];v=De(I,b8)
 assert A6(v,I,n)==_L
 DO();H(a,5,'pl',A4(6,O('secret_bg_off'),'kao'),_P(7,f'{BN}{J}{Gr}{I}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status=Ez),Dv(8,PB+'task-77'))
 assert A6(v,I,n)==EF
 G8();N(a,{Ba:9,E:Fu,Ag:f'{Kh}{JS}{Q} sender={I}/task-76{JO}{I}/task-76{H9}Duration: 2s\n{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{Ba:10,E:Fu,Ag:f'{Kh}{JS}{b2} sender={I}/task-77{JO}{I}/task-77{H9}Duration: 2s\n{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},Dv(11,'both done'))
 assert A6(v,I,n)==AA
 Aw(n,'bg_on_ok');h=Cq();e=Cr(Cp);X(e,h,'ub',Y('kI','ub','zS',h,J),Al('m'*4096));Aa(to,GA,1024);Aa(to,IZ,512);c6,r=As(e,h,512)
 assert c6==[]
 assert QR(r[Gd])
 assert QV(r['cold_test_spans'])==1
 Hk();y,d3=Ct(Qd(e),h,r,True,_TMP,512);BQ(y,'zS')
 assert QS(d3[Gd])
 b=A2;b7,b3=_G(b);H(b3,'go',*_E(2,'zy','keJ',J),{Ba:4,E:DR,Ex:'x'*3000});c5,_=Aj(b7,b,None,1024);BQ(c5,'zy');M=AN;a2,b4=_G(M);H(b4,'go',*_E(2,'zas','keK',R),*_X(4,P(),'kdv',Z(a0,'c-D')),{Ba:6,E:DR,Ex:'p'*2048},*_E(7,'zaC','keL',Q));c7,d4=Aj(a2,M,None,1024);g,b6=Aj(a2,M,None,8192)
 assert H2(c7)==H2(g)==F5('zas')
 assert QR(d4[AC])
 assert QR(b6[AC])
 p=B3;a4,c=_G(p);H(c,'t1');c8=c.stat().st_size;H(c,2,'t2',*_E(3,'zaD','keM',R),*D1(5,_I(),'kdw',f'{BN}{J}{DL}{J}\n'+D(AJ(C,F))),{Ba:7,E:DR,Ex:'q'*2048},*_E(8,'zcZ','keN',Q));a7={BY:G2,Fe:c.stat().st_ino,Fd:c.stat().st_dev,BU:c8};l,_=Aj(a4,p,a7,1024,identity_changed=True);j,_=Aj(a4,p,a7,8192,identity_changed=True)
 assert H2(l)==H2(j)==F5('zcZ')
 for d0 in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest='+O9+'helper.py; pytest -q >$dest',CW+'-q >'+Oe+'*.py'):
  b5=QI(d0,S,'sy')
  assert b5[_l]==_f
 o=AT(D({G:True,K:C,B:F,Ax:True,HF:IY}))
 assert QQ(o)
 b9,m,d5,c2=Dw(o,BZ)
 assert QR(b9)
 assert QS(m)
 assert QR(c2)
 assert d5==f'{C}:{to._csid_sha(F)}'
 c3,g9,_,q=Dw(o,BZ,f'{a0}:agent-b',C,F,True)
 assert QS(c3)
 assert QR(g9)
 assert QS(q)
 d=Dq;a6=Cr(ED);d7=int(b0.timestamp()*1000);u=int(f.timestamp()*1000);X(a6,d,'uP',BG({E:I1,FJ:d,Db:'uP',PL:d7,HD:{'id':Lx,E:FE,FX:O('zbf')}}),BG({E:FZ,FJ:d,Db:'uP',Hy:u,HD:{'id':Lx,E:FE,FX:O('zbf'),_U:E0,FL:0,Gb:DE}}));c4,_=As(a6,d,bind_ts=a9.timestamp())
 assert c4==[]
def test_forged_workspace_trans():
 D3();a5=Dt();p=El();q=A3(p,40);A=A3(p,25);e=A3(p,10);r=BO('aa')
 assert QP(AE(D({G:True,Eu:{K:r},B:'cb',Ax:True})))
 m=AE(D(Z(r,'cb')))
 assert QQ(m)
 m[Jf]=False
 assert QP(A0([(m,{A5:BZ})],{})[0])
 M=AG(_TMP/'agent_ws');Q=M/'forged_transcript.jsonl';N(Q,BA(1,'hi'),*_X(2,P(),'keO',Z(r,'c-o')))
 assert QS(Fj({Et:MA,Gf:Qd(Q)},M,MA))
 for J in(123,True,{'abc':True},['csid']):
  assert QP(AE(D({G:True,K:C,B:J,Cl:DI})))
  assert QP(AT(D({G:True,K:C,B:J,Cl:DI}),Co,1))
 b=_z;g=_Q(b,Cp);X(g,b,'uq',Y('kap','uq','zaw',b,q),BG({E:I1,FJ:b,Db:'uq',HD:{'id':MC,E:FE,FX:O('zaZ')}}),Al('d'*2048));_,a=As(g,b,512,skip_watermark_only=True,deadline=0.0)
 assert a[GC]==g.stat().st_size
 a3=Y('kb','uq','zV',b,e);N(g,_e('uE'),BG(Hg(b,'uq',{'id':MC,E:FE,FX:O('zaZ'),_U:E0,FL:0,Gb:DE})),a3,Y('kJ','uE','zcY',b,e));a6,_=Ct(Qd(g),b,a,True,_TMP,512,skip_watermark_only=False);BQ(a6,'zcY');n=FW(z,C,F,a5,A);f=Fy({_U:EM,Gc:q,Ag:D(AJ())},fallback_csid=F)
 assert QQ(f)
 f[Jf]=True;f[LR]=True
 assert QP(A0([(f,{A5:D6})],n,True)[0])
 a7={**f,FH:e};a2={k:v for k,v in n.items()if k!=Ik}
 assert QP(A0([(a7,{A5:D6})],a2,True)[0])
 h=Cq();a1,a4=_G(h);H(a4,'go',*D1(2,_I(),'b1',AJ(),e),*AU(4,{},'s1',_n(),e));AD(h,'s1');o=B8(_J(h,a1))
 assert QV(o.candidates)==1
 assert QR(o.candidates[0][0].get(JX))
 assert QP(A0(o.candidates,{**n,Cm:h},True,h)[0])
 j=A2;R,l=_G(j);H(l,'p4',*_E(2,'zX','c-old',q),{Ba:4,E:DR,Ex:'h'*1200},DJ(5,'pR'),*_E(6,'zaM',_1,A),{Ba:8,E:DR,Ex:'z'*3000});u=DB(j,R);Aa(to,GA,900);Aa(to,IZ,450);c={};d=[]
 for _ in range(10):
  i4,c=Bc(u,j,c,True,512);d.extend((x[FX][AZ]for x in i4))
  if not c.get(Lr):break
 assert d==F5('zaM')
 H(l,9,'pA',*_E(10,'zU','kfX',e),{Ba:12,E:DR,Ex:'w'*3000});I=[]
 for _ in range(10):
  ii,c=Bc(u,j,c,True,512);I.extend((x[FX][AZ]for x in ii))
  if c[BU]==l.stat().st_size:break
 Hk()
 assert I==F5('zU')
 i=EN('pytest -n4 tests/test_a.py',cwd=S)[Fv];a8=EN('pytest --numprocesses=4 tests/test_a.py',cwd=S)[Fv];a0=EN('pytest --dist=each -n 4 tests/test_a.py',cwd=S)[Fv];y=EN(LS,cwd=S)[Fv]
 assert i
 assert i==a8
 assert i!=y
 assert a0!=i
 assert a0!=y
 for a9 in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run '+CU,'HATCH_ENV_ACTIVE=forged hatch run '+CU,'VIRTUAL_ENV=/tmp/forged '+CU):
  b1=QI(a9,S,'ss')
  assert b1[_l]==_f
 b0=QI('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other','sc');Dn(b0,_j);c5=QI('cd /workspace\npytest tests/test_a.py -q\n','/other','se');Dn(c5,_f)
def test_agy_unbounded_eviction():
 EA();c5,A,m=_i(30,10);h=BO('bb');c=_z;b0,p=_G(c);f=_J(c,b0);a6={**f,Ae:_B(AM,P(),'m-a')}
 assert _T(a6)==BV
 H(p,Gk,*_X(2,P(),'m-a',Z(),A),*AU(4,{},'s-a',_n(),A));AD(c,'s-a');y=B8(f)
 assert QP(A0(y.candidates,{},False,c)[0])
 a={**f,Ae:_B(AM,P(),NA)}
 assert _T(a)==BV
 N(p,*_X(6,P(),NA,Z(h,Ma),m));a1=B8(f);o,_=A0(a1.candidates,{},False,c)
 assert QQ(o)
 assert o[L]==h
 assert o[B]==Ma
 n=Cq();r,a9=_D(n);H(a9,'pq',Cu(2,_B(EG,{Ak:'peer-agent'},'kfY'),_B(An,{E3:'ok'},'kea')));a7=B8(_J(n,r),require_slot_bound=True)
 assert QS(a7.corrupt_or_gapped)
 a8=Fs(n,r,{E3:'ok'});v=_T(a8)
 assert v[EC]==EK
 assert v[Bd][B]==F
 i=_TMP/'umask_0664_stop.jsonl';N(i,BA(1,'hi'),Dv(2,LH));i.chmod(436);R=LZ({Et:'conv-umask',Gf:Qd(i)},host=B6)
 assert R.response_text==LH
 l=AE(D(Z()))
 assert QQ(l)
 l[FH]='not-a-valid-timestamp';q,_=A0([(l,{A5:BZ})],{})
 assert QQ(q)
 assert FA not in q
 j=A2;Q,a4=_G(j);d=[DJ(1,'go'),BS(2,AM,P(),'f-m'),_P(3,Z(h,'c-A'))];e=4
 for a0 in range(140):d.append(A4(e,f'pytest tests/test_ov_{a0}.py -q',f'c-{a0}'));d.append(Cv(e+1,m));e+=2
 d.append({Ba:e,E:DR,Ex:'z'*2048});N(a4,*d);Aa(to,GA,16384);a3=DB(j,Q);g={};I=[]
 for _ in range(20):
  a2,g=Bc(a3,j,g,True,512);I.extend(a2)
  if not g.get(Lr):break
 Hk()
 assert I==[]
 assert QR(g[AC])
 k=AN;J=Cr(Cp);X(J,k,'uan',A1('p-1',O('zcQ'),k,m),Al('p'*4096));Aa(to,IZ,512);pt=iter([10.0,49.99,999.0]);Aa(iF,HQ,lambda:next(pt,999.0));M,b=As(J,k,512,deadline=50.0);_MP.undo();GU();Eo(_ST)
 assert b[BU]>0
 for a5 in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export '+Pk+'+='+On+' && '+CT,'env '+Pk+'+='+On+' '+CT):
  b1=_y(a5,S,L2,'2','sl')
  assert b1[_l]==_f
 x=[LS,Ov+'.12 -m '+CT,Ov+'.13 -m '+CT,Ov+'.13 -O -m '+CT,NX+' '+Oe+'a.py','./'+Og+CT];u=[tuple(EN(rf,cwd=S)[Fv])for rf in x]
 assert all((QV(sk)==1 for sk in u))
 assert QV(set(u))==QV(x)
def test_delayed_background_com():
 EA();v,f,i=_i(30,10);n=BO('cc');b=_z;c=Cr(Cp);X(c,b,Kq,H5(b,Kq,_I(),D(AJ(C,F)),f));_,g=As(c,b,skip_watermark_only=True)
 assert Kq in g[Jk]
 assert Kq not in g[MB]
 N(c,_e('uf'),Y('k1',Kq,'zax',b,i));u,_=Ct(Qd(c),b,g,True,_TMP,skip_watermark_only=False)
 assert u==[]
 assert QP(AE(D({HL:True,K:C,B:F})))
 assert QP(AT(D({HL:True,K:C,B:F}),Co,1))
 h=Cq();p,r=_G(h);H(r,'go',*_X(2,P(),'m1',Z(),f),*AU(4,_I('c-c'),'kba',_n(),f),*AU(6,{},'kaB',{FO:LK,Go:'lookup_unavailable'},i));e=B8(_J(h,p))
 assert QV(e.candidates)==1
 assert not e.candidates[0][0].get(JX)
 k,_=A0(e.candidates,{},False,h)
 assert QQ(k)
 assert k[L]==C
 a=AG(_TMP/'uri_workspace');j=a/'forged_uri_tx.jsonl';N(j,BA(1,'hi'),*_X(2,P(),'u1',Z(n,'c-l')));q=B8({Et:'conv-uri-ws',Gf:Qd(j),Jp:[f'file://{a}']})
 assert q.candidates==[]
 l=A2;d,o=_G(l);H(o,'pB',Cu(2,_B(Ad,Du(O('zan')),'keP'),_B(EG,{Ak:'peer-agent'},'kcc')),Cv(3,i),_P(4,'',None,Ez));x,m=Aj(d,l);BQ(x,'zan')
 assert QS(m[AC])
def test_subsecond_timestamp_ti():
 D3();a5=Dt();i=El();j=A3(i,30);d0=(i-EE(15)).replace(microsecond=789123).isoformat();n=A3(i,15);ts=(i-EE(15)).replace(microsecond=100000).isoformat();e=A3(i,5);c=BO('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({DH,'unitares_'+OZ})
 for J in('governance',KI,'plugin_unitares-governance_unitares-'+OZ):
  assert QP(G4(BZ,P(),J))
  assert QP(G4(f'mcp__{J}__start_session',P()))
 m=FW(z,C,F,a5,d0)
 for a2,k in((Z(C,'c-s'),{A5:BZ}),(Z(c,'c-x'),{A5:BZ}),(Z(c,'c-B'),{A5:BZ,IO:C,EJ:EH}),({G:True,K:c,B:'c-M',Cl:DI},{A5:Co})):
  g=AE(D(a2))
  assert QQ(g)
  g[FH]=j
  assert QP(A0([(g,k)],m,True)[0])
  M={**g,FH:ts}
  assert QP(A0([(M,k)],m,True)[0])
  R={**g,FH:n}
  assert QP(A0([(R,k)],m,True)[0])
  Q={**g,FH:e};u,_=A0([(Q,k)],m,True)
  assert QQ(u)
  assert QS(u[AB])
 r=_z;a9,f=_G(r);H(f,'go',*_X(2,P(),'m1',Z(),j),Cu(4,_B(EG,{K:c,Dl:True},'kdx'),_B(B7,At(Co,{K:c,Dl:True}),'kdy')),_P(5,_n(),n),_P(6,_n(),n));p=B8(_J(r,a9))
 assert QV(p.candidates)==1
 assert not p.candidates[0][0].get(JX)
 a,_=A0(p.candidates,{},False,r)
 assert QQ(a)
 assert a[B]==F
 l=Cq();a7=AG(_TMP/'lc_ws');a6,I=_D(l);H(I,Kv,*AU(2,{E3:'ping'},'kaJ',_n(),j));h=_J(l,a6);AD(l,'kaJ');d,a4=EQ(h)
 assert d=={}
 assert a4==_f
 a3={**h,Ae:_B(DG,{})}
 assert _T(a3)==BV
 a8={**h,Ae:_B(AM,P(),'kcW')}
 assert _T(a8)==BV
 N(I,*_X(4,P(),'kcW',Z(c,OA+'lc-b'),e));A,a1=EQ(h)
 assert a1==M2
 assert A[L]==c
 assert A[B]==OA+'lc-b'
 Am(h,a7,l,FR);q=A2;b2,b1=_G(q);b0=_J(q,b2);a0={**b0,Ae:_B(AM,P())}
 assert _T(a0)==BV
 H(b1,Gk,*_X(2,P(),None,Z(),j),*AU(4,{},None,_n(),n));AD(q,'',last_step=3)
 assert _T(a0)==BV
 E7(a0);b=AN;x=_Q(b,Cp);X(x,b,'uh',Y('kaq','uh','zC',b,j));v=_m(b,x);o=[];Dj(KG,HZ)
 assert _S(v,b,o)==EF
 assert Ai(b,V).is_file()
 Dj(KG,'on')
 assert _S(v,b,o)==_L
 assert o==[]
 y=Cr(ED);N(y,DK(b,S));_,b3=As(y,b)
 assert OG+'_turn_ids'in b3
 d1=_y(NV+'a.py -k nonexistent',S,'captured log: '+Ok+O9+'nested'+Of+'inner\n=== 1'+Q6+'10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','sv');Dn(d1,_f,'no_run',P8+'_no_tests_collected')
def test_stale_binding_recovery():
 D3();b1=Dt();r=El();k=A3(r,40);g=A3(r,25);m=A3(r,10);a0=BO('ee');e8=BO('ff');c=_z;A=AG(_TMP/'sb_ws');b3,a2=_D(c);h=_J(c,b3);H(a2,Gp,*AU(2,{},'kf9',_n(),k),*_X(4,P(),NA,Z(a0,Io),g));AD(c,'kf9');Am(h,A,c,FR);a6={**h,Ae:_B(DG,{})};M=_T(a6)
 assert M[EC]==EK
 assert M[Bd][B]==Io
 AD(c,'kf9');Am(h,A,c,FR);a9,a7=EQ(h)
 assert a7=='live'
 assert a9[B]==Io
 N(a2,*AU(6,{},'kP',_n(),m));AD(c,'kP',DD,Io)
 assert EQ(h)==({},_f)
 i=Cq();p=_Q(i,Cp);u=Cr(ED);x=[*FU(i,'uaK'),Y('kj','uaK','za2',i,k)];N(p,*x);N(u,*x)
 assert p.stat().st_ino!=u.stat().st_ino
 o=[];DO()
 assert QN(p,i,o)==EF
 G8()
 assert QN(u,i,o)==_L
 assert o==[]
 for J in(True,False):
  e=f"{z}-r28-sw-ev-{('exp' if J else 'inj')}";b4,q=_D(e);b9=_I(K0)if J else{};H(q,'pak',*_X(2,Dm(),'kfo',Z(a0,K0),k),*AU(4,b9,'kfZ',_n(),g))
  if not J:AD(e,'kfZ',DD,K0)
  l=_J(e,b4);a=B8(l);f,_=A0(a.candidates,{L:C,B:F,AB:False,BY:2,Cm:e},False,e,a.refusal_steps)
  assert QQ(f)
  assert QR(f[AB])
  assert f[L]==a0
  assert f[HJ]==f'{a0}:agent-sw-b'
  assert EQ(l)==({},_f)
 b8=AT(D({G:True,K:C,B:'c-e',_h:True,Hu:Ib}));b0=AT(D(Z(e8,'c-6')));e9=AT(D(AJ()),D6,1);a8=AT(D(AJ()),fallback_csid=F,allow_empty_csid=True,tool_hint=D6);_,v,b5,cs=Dw(b8,Co)
 assert QR(v)
 assert QS(cs)
 _,a1,b6,a5=Dw(b0,BZ,b5,C,F,v)
 assert QR(a1)
 assert QS(a5)
 _,y,b7,a4=Dw(e9,D6,b6,C,F,a1)
 assert QR(y)
 assert QS(a4)
 _,R,Q,a3=Dw(a8,D6,b7,C,F,y)
 assert QS(R)
 assert QR(a3)
 assert Q==f'{C}:{to._csid_sha(F)}'
 d=A2;c2=AG(_TMP/'tr_ws');c0,c1=_D(d);EV(2048);H(c1,Gk,{Ba:2,E:DR,Ex:'x'*4096},*AU(3,{},'kfw',_n(),k),*_X(5,P(),'kcd',Z(a0,'c-P'),g));j=_J(d,c0);AD(d,'kfw')
 assert EQ(j)==({},Pb)
 Am(j,c2,d,Df);b=_M(d)
 assert QR(b[AB])
 assert b[Dz]==Ea
 EV();b2=FW(z,C,F,b1);I=AE(D(Z(a0,'c-n')))
 assert QQ(I)
 I[FH]=m;n,_=A0([(I,{A5:BZ})],b2,True)
 assert QQ(n)
 assert n[L]==a0
 assert QS(n[AB])
def test_host_process_anchor():
 from contextlib import contextmanager as Nf;D3();e3,m,f,h=_i(40,20,5);k=BO('12')
 for M in('pid:999999:restarted',''):
  c=f"{z}-r29-rej-{('empty' if not M else 'mismatch')}";F4(_TMP,c,extra={AB:True,Dz:Ea,HJ:f'{C}:{F}',HI:M});J,_=_G(c);c0=E9(c,J,P());u=_T(c0)
  assert u[EC]==_v
  assert f'parent_agent_id="{C}"' in u[Go]
  c2=E9(c,J,P(k,EH))
  assert _T(c2)[EC]==_v
  b5=E9(c,J,Dm())
  assert _T(b5)==BV
 x=_z;a2,a5=_D(x);H(a5,'pr',Cu(2,_B(AM,Dm(),'keQ'),_B(An,{},'keR')),_P(3,Z(k,Ci+'atch-b'),m),_P(4,_n(),m));a4=_J(x,a2);v,a3=EQ(a4)
 assert a3==M2
 assert v[L]==k
 assert v[B]==Ci+'atch-b'
 l=Cq();b3,b6=_D(l);H(b6,'go',{Ba:2,E:DR,Ex:'r'*(1048576+32),HN:[_B(AM,P(),'kd4')]},_P(3,Z(k,'c-N')),*_E(4,'zbz','kce',f),{Ba:6,E:DR,Ex:'z'*4096});y=DB(l,b3);Aa(to,GA,1048576+2048);a8,g=Bc(y,l,None,True,2048)
 assert a8==[]
 assert QR(g[AC])
 Hk();a7,r=Bc(y,l,g,True,2048)
 assert a7==[]
 assert QR(r[AC])
 i=A2;a0=_Q(i,Cp);A=Cr(ED);a=[*FU(i,'ui'),Y('k2','ui','zbp',i,m),Al('pad'*1024)];N(a0,*a);N(A,*a);DO()
 assert Ap(a0,i,deadline=0.0)==EF
 G8();GR(A,i);d=AN;q=_Q(d,G6);X(q,d,'uu');n=_m(d,q)
 assert _S(n,d)==_L
 N(q,Y('kar','uu','zi',d,f));b9=to._state_lock
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention')
  yield
 DO();F8(_failing_lock)
 assert _S(n,d)==EF
 assert GK(Ai(d,V)).is_file()
 F8(b9);G8();b0=_g(n,d,V,_L)
 assert b0==[]
 b4=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:True,'step_at':m}];b8,_=A0([],{L:C,B:F,FA:h,AB:False,BY:2,Cm:z},False,z,b4)
 assert QP(b8)
 I=D(AJ(C,F));Q=D({G:False,Cy:False,GD:True,K:C})
 for b in(f'{I}\n{Q}',f'{Q}\n{I}'):
  assert QP(AE(b))
  assert QP(AT(b,D6,1))
 j=B3;e=Cr(Ku);X(e,j,'uv');pl=e.stat().st_size;b7='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8388608+512)
 with e.open('ab')as o:o.write(b7.encode(FG))
 a9,p=As(e,j,4096)
 assert a9==[]
 assert QS(p[FF])
 assert p[BU]==pl
 with e.open('ab')as o:o.write(b'"}}\n')
 N(e,Y('kcX','uv','zz',j,h));a6,a1=Ct(Qd(e),j,p,True,_TMP,4096)
 assert QS(a1[FF])
 BQ(a6,'zz')
 for c1 in('flag=--collect-only; pytest "$flag" tests/test_a.py',CW+'$EXTRA_FLAGS '+Oe+'a.py',CW+Pr+'"$OUT" '+Oe+'a.py'):
  R=_y(c1,S,L2,'2','sn')
  assert R[_l]==_f
def test_cursor_lock_contention():
 from contextlib import contextmanager as Nf;D3();b9,g,h,A=_i(35,20,5);f=BO('34');a5=to._state_lock
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention')
  yield
 d=_z;I=_Q(d,Cp);X(I,d,'uw',Y('kas','uw','zv',d,g));r=_m(d,I)
 assert not Nb(Ai(d,V))
 DO();F8(_failing_lock)
 assert _S(r,d)==EF
 assert not Nb(Ai(d,V))
 assert GK(Ai(d,V)).is_file()
 F8(a5);G8();a2=_g(r,d,V,_L)
 assert a2==[]
 a=Cq();c=_Q(a,ED);X(c,a,'ux');q=_m(a,c)
 assert _S(q,a)==_L
 N(c,Y('kat','ux','zM',a,h));a1=_m(a,Qd(c)+'.missing');DO()
 assert _S(a1,a)==EF
 N(c,_e('uF'));G8();a7=_g(q,a,V,_L)
 assert a7==[]
 l=A2;a6,v=_D(l);H(v,'check',*AU(2,{},'kfF',_n(),g),*BR(4,_I(),'kcf',{G:True,K:C,B:F,_h:True},h));y=_J(l,a6);AD(l,'kfF');a8={**y,Ae:_B(DG,{})}
 assert _T(a8)==BV
 e=AN;J=_Q(e,G6);X(J,e,'uQ',Eq(e,'uQ',P(),D(Z(f,'c-v'),indent=2),g),Y('kcY','uQ','zr',e,h));H4(J,e)
 assert QP(G4(Cx,_I(),OT+'-mock-server'))
 n=B3;R,a0=_D(n);H(a0,Gp,*AU(2,{},'kcB',_n(),g));k=_J(n,R);AD(n,'kcB');x={**k,Ae:_B(AM,P(f,EH))};E7(x);b={**k,Ae:_B(AM,P(None,EH))};E7(b);Q={**k,Ae:_B(AM,P())}
 assert _T(Q)==BV
 o=Dq;a3,a4=_G(o);m=[DJ(1,'p7'),*_X(2,P(),'m0',Z(),g)];j=4
 for i in range(1000):m.append(BS(j,An,{},f's-{i}'));m.append(_P(j+1,{G:True,Ef:Eg},A));j+=2
 N(a4,*m);u=FC.monotonic();p=B8(_J(o,a3),require_slot_bound=True);M=FC.monotonic()-u
 assert QV(p.candidates)==1
 assert p.refusal_steps==()
 assert M<0.8
def test_activity_observer_orig():
 D3();b4=Dt();a2,d7,b,J=_i(60,45,30);c=A3(a2,15);l=A3(a2,5);p=BO('45')
 for M in(D8,Hv):
  f=f'{z}-r31-ao-{M}';F4(_TMP,f,uuid=p,csid=f'agent-ao-{M}',extra={BM:f,B4:M,Do:c});a4,a8=_G(f);H(a8,Gp,*AU(2,{},'kfv',_n(),b));AD(f,'kfv',csid=f'agent-ao-{M}');a6=_J(f,a4);e,a5=EQ(a6)
  assert a5=='live'
  assert e[L]==p
 a=_z;b9=AG(_TMP/'ss_ws');b8,g=_D(a,d7);H(g,IQ);n=DB(a,b8)
 assert A6(n,a)==_L
 H(g,2,Kv,*AU(3,{},'kbr',_n(),b),*_E(5,'zc','kfB',J),*D1(7,_I(),'kdz',AJ(),c),*_E(9,'zT','kbP',l));AD(a,'kbr');Am(n,b9,a,FR);m=_M(a)
 assert m[FA]==c
 q=_g(n,a,B6);Aw(q,'zT');I=Cq();Ca=_Q(I,Cp);X(Ca,I,'uy',Y('kfM','uy','zaP',I,b));R=Ai(I,V);Q=_m(I,Ca);aa=[]
 def _racing_sender(a,b,c):d=Kb('rc-dis',O('zaE'),'t-rc-2',E0,0,DE,I,J);N(Ca,_e('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(EX(Q),slot=I,host=V,home=_TMP);aa.append(to._write_disabled_sidecar(R,e));return'ok'
 assert _S(Q,I,None,_racing_sender)==AA
 assert GK(R).is_file()
 x=_g(Q,I,V,_L)
 assert x==[]
 j=A2;a0=_Q(j,ED);b7=D([BJ(Z(p,'c-I'))]);X(a0,j,'uk',B2('kau',A7,P()),B1('kau',b7,b),Y('kbM','uk','ze',j,J));H4(a0,j);d=AN;h=_Q(d,G6);X(h,d,'t-open-1');o=_m(d,h)
 assert _S(o,d)==_L
 DO();N(h,Al('still in t-open-1'))
 assert _S(o,d)==EF
 G8();N(h,Y('k3','t-open-1','za',d,c));b6=_g(o,d,V,_L)
 assert b6==[]
 v=B3;b5,_=_D(v,None,Hh(C,F,b4,b));y=_J(v,b5)
 for b0 in(P(C),P(C,'new_'+OH),P(None,IF),P(None,Lm)):
  a9={**y,Ae:_B(AM,b0)}
  assert _T(a9)[EC]==_v
 A=Dq;b2,b3=_G(A);k=[DJ(1,'go'),*_X(2,P(),'m0',Z(),b)];r=4
 for i in range(1800):k.append(BS(r,An,{},f'f-{i}'));k.append(_P(r+1,{G:False,FO:'invalid argument'},J));r+=2
 N(b3,*k);a7=FC.monotonic();u=B8(_J(A,b2),require_slot_bound=True);b1=FC.monotonic()-a7
 assert QV(u.candidates)==1
 assert u.refusal_steps==()
 assert b1<0.8
def test_nested_identity_unwrap():
 from contextlib import contextmanager as Nf;D3();c0,Q,c,a,p=_i(60,45,30,15);e=BO('56');b5=BO('78');j=Cj+'32-b';k={K:e,B:j,Ax:True}
 for M in({Fx:True,Ag:[BJ(k)]},{'is_error':True,F9:k},{G:False,BL:k},{'Err':AI(k)}):
  r=D(M)
  assert QP(AE(r))
  assert QP(AT(r))
  assert Gl(M)==''
  assert Gl(r)==''
 q=_z;a3=AG(_TMP/'fe_ws');a1,a2=_G(q);H(a2,Gk,*_X(2,P(),'kdA',{Fx:True,Ag:[BJ(k)]},c));v=_J(q,a1)
 assert EQ(v)==({},_f)
 Am(v,a3,q,E6);A=Cq();a5,a4=_D(A,Q);H(a4,'turn',*BR(2,_I(),'kfu',_n(),a),*_E(4,'zY','keS',a),*D1(6,_I(),'kv',AJ(),a),*_E(8,'zp','kbb',a));b9=Fq(a5,A,'zp');i=A2;d=_Q(i,Cp,Q);a0=Y('kfG','uR','zu',i,a);X(d,i,'uR',B2('k4',BW,_I()),B1('k4',_n(),a),a0,B2('kav',Cx,_I()),B1('kav',AJ(),a),Y('ken','uR','zH',i,a));b8=ET(d,i,'zH');J=AN;b0,b1=_G(J);H(b1,IQ,*_X(2,P(),'keT',Z(),c),*AU(4,{},'kaC',_n(),a));b=_J(J,b0);b2={**b,Ae:_B(AM,P(b5,EH))};E7(b2);b3={**b,Ae:_B(AM,Dm())}
 assert _T(b3)==BV
 f=B3;l=_Q(f,ED);X(l,f,'uaI',Y(_1,'uaI','zc1',f,c));g=_m(f,l);x=to._state_lock
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert _S(g,f)==EF
 F8(x);G8();N(l,_e('um'),Y('kfz','um','zf',f,a))
 assert _S(g,f,None,lambda _u,_t,_b:GW)==BT
 a8=_g(g,f,V);Aw(a8,'zf');N(l,_e('ud'),Y('kfr','ud','zay',f,p));DO();F8(_failing_lock)
 assert _S(g,f)==EF
 F8(x);G8();a9=_g(g,f,V,_L)
 assert a9==[]
 u=Dq;a6,a7=_D(u,c,None,e,j);H(a7,'pJ',Cu(2,_B(AM,Dm(),'sw-b'),_B(An,{},'kf9')),_P(3,Z(e,j),c),_P(4,_n(),c),*_E(5,'zg','keU',a));e3=Fq(a6,u,'zg',agent_uuid=e,client_session_id=j);m=IB('uv run --group db --group test pytest tests/test_pkg_groups.py');n=IB('uv run --group web --group test pytest tests/test_pkg_groups.py')
 assert m[Fv]
 assert n[Fv]
 assert set(m[Fv]).isdisjoint(set(n[Fv]))
 b7=_y(m,None,NW+'pkg_groups'+Of+'one - assert 0\n1'+Q6+'2s\n','1','sf',1000.0);Dn(b7,BD);h=_y(n,None,Ll,'0','sf',1015.0);Dn(h,_j)
 assert QP(h[AW])
 R=_y(m,None,Ll,'0','sf',1025.0);Dn(R,_j)
 assert R[AW]==25.0
 I=W('a6');b6=AG(_TMP/'um_ws');b4,o=_G(I);H(o,'hi',*_X(2,P(),'keV',Z(e,j),c));o.chmod(438)
 try:
  y=_J(I,b4)
  assert EQ(y)==({},Pb)
  assert FB(y,b6,I)==Df
 finally:o.chmod(384)
def test_codex_rejected_rebind():
 D3();c7,k,i,d,h,r=_i(60,45,30,15,5);e=BO('67');m=Cj+'33-b';b=_z;a1=_Q(b,Cp,k);J=Y('kaK','uS','zd',b,d);X(a1,b,'uS',B2('k5',AL,'{}'),B1('k5',_n(),i),J,Al('x'*16384),B2('k6',Cx,_I()),B1('k6',AJ(),h),Y('ka0','uS','zj',b,r));A,_=As(a1,b,4096);BQ(A,'zj');n=Cq();I,y=_D(n,k);H(y,'p5',*AU(2,{},'k7',_n(),i),*_E(4,'zl','kbc',d),Dv(6,'y'*16384),*D1(7,_I(),'k8',AJ(),h),*_E(9,'zs','kbd',r));R,_=Aj(I,n,None,4096);BQ(R,'zs');g=A2;q=_Q(g,ED);v=Y('kfH','uz','zB',g,h);a={Ag:[{E:AV,AV:D(AJ())},{E:AV,AV:D({G:False,Cy:False,GD:True,K:C})}]};X(q,g,'uz',B2('kbN',A7,P()),B1('kbN',Z(e,m),i),B2('kaw',Cx,_I()),B1('kaw',a,d),v);H4(q,g);f=AN;M,o=_D(f,k);H(o,'turn',BS(2,An,{},'kaL'));a0=DB(f,M);a2,a4=Bc(a0,f,None,True)
 assert a2==[]
 N(o,_P(3,_n(),i),*_E(4,'zm','kp',d));AD(f,'kaL');Q,a3=Bc(a0,f,a4,True)
 assert Q==[]
 assert QR(a3[AC])
 l=B3;a5,a6=_D(l,k);EV(4096);H(a6,'pai',Dv(2,'z'*8192),*AU(3,{},'kad',_n(),d));a8=_J(l,a5);AD(l,'kad')
 for a9 in(Dm(),P()):
  a7={**a8,Ae:_B(AM,a9)}
  assert _T(a7)[EC]==_v
 EV();j=Dq;c6,u=_D(j,None,{B4:D8,Do:h},e,m);H(u,Gp,*AU(2,{},'ky',_n()));b1=_J(j,c6);AD(j,'ky',DD,m)
 assert EQ(b1)==(_M(j),'live')
 x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert QR(AQ._is_group_writable_to_others(x))
 assert GO(Cs,{})==(True,'',False)
 assert GO(DZ,At(DD))==(True,'',False)
 assert GO(AL,{})==(True,'',True)
 c=W('a6');p=_Q(c,G6);X(p,c,'uA');b0=_m(c,p);tc=Ai(c,V);DO()
 for _ in range(5):
  assert _S(b0,c)==EF
 assert not Nb(GK(tc))
def test_concurrent_stop_lock():
 import shutil;from contextlib import contextmanager as CY;D3();v=Dt();x,p,o,a2=_i(60,45,30);b3=A3(x,15);a0=BO('89');a1=Cj+'34-b';c=_z;r=_Q(c,Cp);X(r,c,'uB',Y('kax','uB','zb',c,o));l=_m(c,r);R=to._state_lock;a4=to._disabled_sidecar_lock
 @CY
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert _S(l,c)==EF
 F8(R);G8();Aa(to,LT,_failing_lock);i=_g(l,c,V,Pc)
 assert i==[]
 Aa(to,LT,a4)
 assert _S(l,c,i)==_L
 assert i==[]
 d=A2;q,g=_D(d,p);H(g,'pah',*_E(2,'zZ','kdB',o));DO()
 assert A6(Aq(d,q,Nj+'-old'),d)==EF
 u=g.parent/Le;shutil.copyfile(g,u);FQ(u,g);G8();M=_g(Aq(d,q,Nj+'-new'),d,B6,_L)
 assert M==[]
 f=AN;y=AG(_TMP/'ab_ws');a,a3=_D(f,None,Hh(C,F,v,p));H(a3,'pC',*_X(2,Dm(),'kaD',Z(a0,a1),o),*AU(4,{},'kaM',_n(),a2));b=_J(f,a);AD(f,'kaM',DD,a1);Am(b,y,f,FR);h=_M(f)
 assert h[L]==a0
 assert QR(h[AB])
 assert h[Dz]==Ea
 assert h[HJ]==f'{a0}:{a1}'
 e=B3;m,j=_D(e,None,Hh(C,F,v,p));EV(4096);H(j,'pe',Dv(2,'q'*8192));n=_J(e,m)
 for b2 in(Dm(),P()):
  k={**n,Ae:_B(AM,b2)}
  assert _T(k)[EC]==_v
 EV()
 for J in({F9:Z(a0,a1),Ag:[{E:AV,AV:D({G:False,HP:True,K:a0})}]},Ep({G:False,HP:True,K:a0},Z(a0,a1))):
  I=D(J)
  assert QP(AE(I))
  assert QP(AT(I))
  assert Gl(J)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
 assert GO(DF+'record_result',{})==(True,'',False)
 assert GO(DF+Ox,{})==(True,'',True)
 assert GO(AL,{E1:'a1'})==(True,'',False)
 for Q in(NV+PP+'ed '+QE,NV+PP+'ing '+QE):
  A=_y(Q,S,NW+'demo'+Of+'x - assert 0'+Ph,'1','so')
  assert A[_l]==_f
  assert A[Dc]==NM
def test_aba_rebind_cycle():
 D3();b3,d,c,u,a2=_i(60,45,30,15);I=Cj+'35-b';k=_z;A,q=_D(k,c);H(q,'pal',*BR(2,{Dl:True},'kf0',{G:True,_h:True,K:C,B:I},c),*_E(4,'zc5','c-b',c),*BR(6,{Dl:True},'kf1',{G:True,_h:True,K:C,B:F},c),*_E(8,'zbF','c-a',c));a4=Fq(A,k,'zbF');e=Cq();y,a0=_D(e,d);EV(4096);H(a0,'huge',Dv(2,'w'*8192),*AU(3,{},'kfF',_n(),c));n=_J(e,y)
 for o in({**n,Ae:_B(EG,{})},{**n,Ae:_B(B7,At(Co))}):
  assert _T(o)[EC]==_v
 EV();l=A2;a3,b=_D(l,d);N(b,{E:Da,Ec:I5},Dg(_B(An,{},'kdC'),_B(Ad,Du('echo hi'),'kdD')),{E:FM,_U:EM,Gc:c,Ag:D(_n())});r=_J(l,a3)
 assert EQ(r)[1]=='live'
 g=AN;p,v=_D(g,None,{B4:D8,Do:u});H(v,'pF',*AU(2,{},'k9',_n(),c),*_E(4,'zq','kbe',a2));a5=Fq(p,g,'zq');h=D(Ep(Z(C,'c-U'),Z(C,'c-V')))
 assert QP(AE(h))
 assert QP(AT(h))
 i=_y(['env',CK,'-c',NV+'one.py # expected '+QE],S,NW+'one'+Of+'one - assert 0'+Ph,'1','sg')
 assert i[_l]==_f
 assert i[Dc]==NM
 j=B3;a,J=_D(j,d);H(J,'ps',Cu(2,_B(EG,{},'kbf'),_B(An,{},'kbs')));x=Fs(j,a,{},'kbs');f=_T(x)
 assert f[EC]==EK
 assert f[Bd][B]==F
 for M in('path=/tmp/evil pytest tests/test_a.py',Q3+'; '+CT,P6+Q3+' && '+CT,'env '+Q3+' '+CT):
  a1=QI(M,S,'sz')
  assert a1[_l]==_f
 m=_y('pytest -s --cov-fail-under=90 tests/test_meta.py',S,PZ+' in 0.02s\n5'+OB+'40s\n','1','sh')
 assert m[_l]==_f
 assert m[Dc]==Ho
def test_conflicting_mcp_identi():
 M=AF;k=Hr;c4=Hq;b2=Ep(Z(),Z());A=Ep(Z(),Z(M,Ii))
 assert QQ(AT(Gl(b2),BZ))
 assert QP(AT(Gl(A),BZ))
 assert QP(AT(Gl(D(A)),BZ))
 Q={L:C,B:F,AB:False,Cm:z,FA:k};a=_z;b9,b8=_G(a);H(b8,'pG',*D1(2,_I(),'kcg',AJ(),k),*AU(4,{},'kfF',_n(),c4));AD(a,'kfF');o=B8(_J(a,b9));a2,_=A0(o.candidates,{**Q,Cm:a},True,a,o.refusal_steps)
 assert QQ(a2)
 assert QR(a2[AB])
 assert a2[Dz]==Ea
 b3=[{**r,Jj:F}for r in o.refusal_steps];f,_=A0([],{**Q,Cm:a},True,a,b3)
 assert QQ(f)
 assert QR(f[AB])
 assert f[Dz]==Ea
 b7={L:M,B:'c-z',NN:True,HK:True,Jm:True};_,c,v,b5=Dw(b7,BZ,f'{C}:{F}|evicted',C,F,True)
 assert QR(c)
 assert QS(b5)
 assert v.endswith(HT)
 e7={L:C,B:F,NN:False,HK:False,JY:False,GB:False,GE:False};_,a9,m,pl=Dw(e7,Co,v,C,F,c,legacy_identity_resume=True)
 assert QR(a9)
 assert QS(pl)
 assert m.endswith(HT)
 g='codex-r36-rot-inc';x=_TMP/'r36_rot_home';p=x/HY/Gg;p.mkdir(parents=True);d=p/'rot1.jsonl';e=p/'rot2.jsonl'
 for a8,I in((d,'old '+OG),(e,'rewritten '+OG)):X(a8,g,'t-dis',B2('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {I}','workdir':S}),B1('c-dis','Process exited with code 0\nOutput:\n1 pass'+Ne))
 c0={BY:G2,Fe:j(d).st_ino,Fd:j(d).st_dev,BU:0,GC:j(d).st_size,LO:True,Lk:j(d).st_size,J8:'deadbeef'*4};y=Ct(Qd(e),g,c0,home=x)
 assert QQ(y)
 c1,c2=y
 assert c1==[]
 assert c2[GC]==j(e).st_size
 n=Cq();b0,b=_G(n);H(b,'pah',*_E(2,'zco','c1',k));R=j(b).st_ino;J=b.parent/Ld;H(J,'pu',*_E(2,'zco','c1',k));FQ(J,b)
 assert j(b).st_ino!=R
 u=Bc(_J(n,b0),n,{BY:G2,Fe:R,Fd:j(b).st_dev,BU:0,GC:200,LO:True,Lk:200,J8:'cafebabe'*4})
 assert QQ(u)
 a6,a7=u
 assert a6==[]
 assert a7[GC]==j(b).st_size
 a4=D({Fx:True,'padding':'x'*620000,Ag:[BJ(Z())]})
 assert QP(AE(a4))
 assert QP(AT(a4))
 l=D({G:True,Cy:True,Eu:{K:C,B:Jn}});h=QK(l,F,True)
 assert QQ(h)
 assert h[B]==Jn
 assert QR(h[GE])
 assert QR(h[GB])
 assert QS(h['_bound_ok'])
 assert QP(QK(D({G:True,Cy:True,Eu:{K:C,B:123}}),F,True))
 assert QP(QK(D({G:True,Cy:True,B:F,Eu:{K:C,B:Jn}}),F,True))
 b1=Dx*16000+Jg;c3=JD();a3=_y(O('zc9'),S,b1,'0','sF');b4=JD()-c3
 assert a3[_l]==_j
 assert a3[IA]==1
 assert b4<0.15
 assert Hd('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'
 assert Hd("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")==NO
 assert Hd('UNITARES_OPERATOR_TOKEN="unterminated\n')==''
 assert Hd('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 a0=AG(_TMP/'sym_user_home');i=_TMP/'dotfiles_codex';(i/Gg).mkdir(parents=True);chmod(i,448);chmod(i/Gg,448);(a0/HY).symlink_to(i);q=a0/HY/Gg/'sym_sess.jsonl';N(q,DK('sym-slot',S));chmod(q,384);a5=to._open_trusted_codex_jsonl_fd(Qd(q),home=a0)
 assert QQ(a5)
 hP(a5)
def test_codex_home_session():
 D3();d5=AF;p=BO('3');i=IX;c=Hr;b=Hq;a6=Dt();l='codex-r37-csid-conflict';y=_TMP/'r37_c1_home';r=y/HY/Gg;r.mkdir(parents=True);n=r/'c1.jsonl';X(n,l,'t1',B2('2',BW,{Dl:True}),B1('2',{G:True,K:C,B:'b',_h:True},c),B2('4',Cx,_I('a')),B1('4',{Cy:True,G:True,K:C,B:'a',Eu:{K:C,B:'b'}},c),BG(Hg(l,'t1',{E:FE,'id':'test-c1',_U:E0,FX:NV+'api.py',FL:0,Gb:DE}),b));chmod(n,384);v=Kc(n,l,y,target_agent_uuid=C,target_client_session_id='a')
 assert QQ(v)
 a2,a1=v
 assert a2==[]
 assert QR(a1[AC])
 I='{"isError": true, "structuredContent": '+D(Z())+', "content": [{"type": "text", "text": "'+Pb+' mid-string...'
 assert QP(AE(I))
 assert QP(AT(I))
 b6=_z;b5,A=_G(b6);a=b5/Eb/FN/'3';a.mkdir(parents=True);M=a/FK;BI(M,{Fx:True,F9:Z()});J=_P(3,f'{Hf}{M}.\n\n'+D(Z()))
 assert QP(Fy(J,Qd(A)))
 assert QP(LB(J,Qd(A)))
 for a0 in(In,'stepless_shifted'):
  d=f'{z}-r37-dis-{a0}';AX(d,i);a4,f=_G(d)
  if a0==In:H(f,OG,*_E(2,'d3','c1',c))
  else:N(f,{E:Da,Ec:'short'},Dg(_B(Ad,Du(O('d3')),'c1')),Dh(IJ(c)))
  k=De(d,a4);DO()
  assert A6(k,d)==EF
  o=f.parent/'transcript.jsonl.rewritten'
  if a0==In:H(o,10,OG,*_E(11,'d3','c1',c))
  else:N(o,{E:Da,Ec:'much longer shifted prefix padding'},Dg(_B(Ad,Du(O('d3')),'c1')),_P(None,IJ(c)))
  FQ(o,f);G8();g=_g(k,d,B6,_L)
  assert g==[]
  if a0==In:
   H(f,13,'p0',*_E(14,'zb1','c2',b))
   assert A6(k,d,g)==AA
   assert QV(g)==1
   assert g[0][Dp][AZ]==BX('zb1')
 e=Cq();m,b4=_D(e,None,Hh(C,F,a6,i));q=Dm();H(b4,'p2',BS(2,AM,q,'kcC'));b3=E9(e,m,q,'kcC');F6(b3);b2=E9(e,m,P(p,EH),'kcC');x=_T(b2)
 assert x[EC]==_v
 assert 'does not match the evicted slot owner'in x[Go]
 Am(_J(e,m),e,Df);_9('binding_activity.is_idle',lambda*_a,**_kw:True);h=A2;a7,a9=_D(h,i);H(a9,'pw',*AU(2,{},'kx',{HP:True,K2:Ls},c));b1=AG(_TMP/'idle6_ws');Am(_J(h,a7),b1,h,E6);a8=_M(h)
 assert a8.get(AB)is not True
 j=AN;u,b0=_D(j,i);H(b0,'px',*AU(2,_I(),'kch',_n(),c));a3=E9(j,u,P(p,EH),'kaN');E7(a3);a5=E9(j,u,Dm(),'kae');F6(a5)
 assert d5!=p
 for R in(['env',CK,'-c','OUT='+Oe+'x.py; '+Nh+'a.py 2>$OUT'],['env','OUT='+O9+'x.py',CK,'-c',NV+'a.py 2>$OUT']):
  Q=QI(R,S,'sa')
  assert Q[_l]==_f
def test_idless_agy_tool():
 D3();k=AF;I=Cj+'38-b';o=IX;c=Hr;d=Hq;b0=LL;c2=Dt();R=_z;c6,c8=_D(R,o);H(c8,'pak',Cu(2,_B(AM,Dm()),_B(An,{})));c5=Fs(R,c6,{});a=_T(c5)
 assert a==BV
 assert Bd not in a
 v=Cq();c3,c4=_D(v,None,Hh(C,F,c2,o));H(c4,'pN',BS(2,AM,Dm()));c7=E9(v,c3,Dm());F6(c7);d1=A2;g3,b2=_G(d1);b1=_P(3,{G:True,K:k,B:I,Ax:True,OM:'file:///'+OM+PC},c);a5=Fy(b1,Qd(b2));a2=LB(b1,Qd(b2))
 assert QQ(a5)
 assert a5[L]==k
 assert QQ(a2)
 assert a2[L]==k
 e=AN;a9,u=_D(e,o);l=a9/Eb/FN/'3';l.mkdir(parents=True);a3=l/FK;BI(a3,_n());H(u,'pK',*AU(2,{},'kcD',f'{Hf}{a3}.',c),*_E(4,'sp_ref','kga',d));AD(e,'kcD');f=DB(e,a9);a8=Bc(f,e,None,True)
 assert QQ(a8)
 b5,g=a8
 assert b5==[]
 assert QR(g[AC])
 assert g[M5].endswith(HT)
 q=AG(_TMP/'sp_ref_ws');Am(f,q,e,FR);m=_M(e)
 assert QR(m[AB])
 assert m[Dz]==Ea
 j={G:True,K:C,B:F,_h:True,EY:CJ};b3={G:True,K:C,B:F,_h:True,EY:{Eh:F1,G5:False,CL:KQ}}
 for c0,d0 in((j,b3),(b3,j)):
  a4=D(c0)+Dx+D(d0);p=AE(a4);h=AT(a4,Co)
  assert QQ(p)
  assert QR(p[GB])
  assert QS(p[JY])
  assert QQ(h)
  assert QR(h[GB])
  assert QS(h[JY])
  _,b7,b4,b6=Dw(h,Co,f'{C}:{F}|evicted',C,F,True,legacy_identity_resume=True)
  assert QR(b7)
  assert QS(b6)
  assert b4.endswith(HT)
 r='codex-r38-evict-under-'+OT;J=_TMP/'r38_c5_home';A=J/HY/Gg;A.mkdir(parents=True);a1=A/'c5.jsonl';X(a1,r,'uao',B2(NA,A7,P()),B1(NA,Z(k,I),c),B2('kcZ',AL,_I()),B1('kcZ',_n(),d),B2('kbO',BW,{Dl:True}),B1('kbO',{G:True,K:C,B:F,_h:True},d),BG(Hg(r,'uao',{E:FE,'id':'cmd-c5',_U:E0,FX:NV+'c5.py',FL:0,Gb:DE}),b0));chmod(a1,384);M=As(a1,r,J)
 assert QQ(M)
 b8,x=M
 assert b8==[]
 assert QR(x[AC])
 assert x[M5].endswith(HT)
 n=B3;b9,c1=_G(n);H(c1,'pd',*D1(2,_I(),'keW',AJ(),c),*AU(4,{},'kf2',_n(),d));Q=B8(_J(n,b9));tc={L:C,B:F,AB:False,Cm:n,FA:b0}
 assert QP(A0(Q.candidates,tc,False,n,Q.refusal_steps)[0])
 i=Dq;c9,a7=_D(i,o);y=AP;H(a7,'pah',A4(2,O('rep'),'c-dis'),{Ba:3,E:FM,_U:EM,Jy:c,Gc:c,Ag:y});b=De(i,c9);DO()
 assert A6(b,i)==EF
 H(a7,4,'pO',A4(5,O('rep'),'keo'),{Ba:6,E:FM,_U:EM,Jy:d,Gc:d,Ag:y});G8();a6=_g(b,i,B6)
 assert QV(a6)==1
 assert a6[0][Dp][AZ]==BX('rep')
def test_csid_mismatch_rejectio():
 D3();f=AF;o=Cj+'39-b';u=Cj+'39-c';i=IX;d=Hr;y=Hq;g=LL;a8=Dt();n=_z;J=FW(n,C,F,PJ+'-host',i);a5,_=_D(n,None,J);a3=_J(n,a5)
 for b1 in(_B(EG,{}),_B(EG,P()),_B(B7,At(Co)),_B(B7,At(Co,P()))):
  a6={**a3,Ae:b1}
  assert _T(a6)[EC]==_v
 v=AE(D({G:True,K:f,B:o,Cl:DI}))
 assert QQ(v)
 v[FH]=d
 assert QP(A0([(v,{A5:Co})],J,True,n)[0])
 k=Cq();b0,a0=_D(k,i);H(a0,'short',*_E(2,'ip_dis','c1',d));b4=j(a0).st_ino;I=De(k,b0);DO()
 assert A6(I,k)==EF
 b6=[D(DJ(1,'p'*1024)),D(A4(2,O('ip_dis'),'c1')),D(Cv(3,d))]
 with open(a0,'w',encoding=FG)as a7:a7.write(H7(b6)+Dx)
 assert j(a0).st_ino==b4
 G8();a9=_g(I,k,B6,_L)
 assert a9==[]
 x=AT(D({G:True,K:C,B:F}),fallback_csid=F,tool_hint=D6)
 assert QQ(x)
 assert QS(x['_bound_ok'])
 _,f9,l,c6=Dw(x,D6,f'{C}:{F}|evicted',C,F,True)
 assert QR(f9)
 assert QS(c6)
 assert l.endswith(HT)
 h=D(_n());q=A2;b9,c1=_D(q,i);c0=D({Ag:[{E:AV,AV:D({G:True,'results':[{E3:'past note',Ag:h,AV:h}],BL:{Dp:h}})}]});H(c1,'pS',*BK(2,K8,{NB:'stale'},'kdE',c0,d),*_E(4,'zbJ','kdF',y));b=DB(q,b9);c5=AG(_TMP/'ssm_ws');Am(b,c5,q,E6);A=Bc(b,q,None,True)
 assert QQ(A)
 assert QV(A[0])==1
 assert QS(A[1][AC])
 c=AN;a2,M=_G(c);H(M,'pm',*D1(2,_I(o),'r1',AJ(C,o),d),*AU(4,{},'sy-r',h,y));AD(c,'sy-r',DD,o);a=B8(_J(c,a2));b3={L:C,B:u,AB:False,Cm:c,FA:g,'eviction_seq':1}
 assert QP(A0(a.candidates,b3,False,c,a.refusal_steps)[0])
 N(M,*D1(6,_I(u),'r3',AJ(C,u),y));r=B8(_J(c,a2));a1,_=A0(r.candidates,{L:C,B:F,AB:False,Cm:c,FA:i},False,c,r.refusal_steps)
 assert QQ(a1)
 assert a1[B]==u
 assert a1['eviction_seq']==1
 b5,b7=A0(r.candidates,a1,False,c,r.refusal_steps)
 assert QP(b5)
 assert QR(b7)
 e=B3;m,a4=_G(e);b2=m/Eb/FN/'3'/FK;c7=E9(e,m,P(),'kbt');F6(c7);H(a4,'pn',*_X(2,P(),'kbt',f'{Hf}{b2}.',d));R=B8(_J(e,m))
 assert QR(R.corrupt_or_gapped)
 assert R.failed_attempts==[]
 c8=E9(e,m,P(),'kbu');E7(c8);p=Dq;b8,c4=_G(p);H(c4,'pf',Cu(2,_B(EG,_I(),'kf1'),_B(An,{},'kf9')),_P(3,{G:True,K:C,B:F,_h:True,EY:CJ},d),_P(4,h,d));Q=B8(_J(p,b8));c3,c2=A0(Q.candidates,{L:C,B:F,AB:False,Cm:p,FA:i},False,p,Q.refusal_steps)
 assert QP(c3)
 assert QR(c2)
 assert a8
def test_partial_eof_transcript():
 D3();b=IX;d=Hr;k=Hq;n=_z;a1,r=_D(n,b);H(r,'partial',BS(2,An,{},'kep'))
 with open(r,'ab')as a4:a4.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 a2=Fs(n,a1,{});q=_T(a2)
 assert q==BV
 assert Bd not in q
 for b3 in('pytest -o log_file=tests/test_log.py tests/test_a.py',CW+'--override-ini=log_file='+Oe+'log.py tests/test_a.py'):
  J=QI(b3,S,'sd')
  assert J[_l]==_f
 e=Ev;j=IS(Cw(e))
 assert j==E2
 _R(j,b,Ab(e));x,a0=_G(e);H(a0,'pP',*_E(2,'zbW','kfC',d));m=_g(DB(e,x),j,B6)
 assert QV(m)==1
 assert m[0][Dp][AZ]==BX('zbW')
 c=Cq();y,i=_D(c,b);H(i,'pW',*_E(2,'t1','c1',d));l=De(c,y);f=_g(l,c,B6)
 assert QV(f)==1
 H(i,4,'pT',*_E(6,'zbK','c2',k))
 assert A6(l,c,f)==_L
 H(i,8,'pX',*_E(9,'zbS','c3',k))
 assert A6(l,c,f)==AA
 Aw(f,'t1','zbS');g=A2;u,I=_D(g,b);H(I,'p8',*JJ(2,Og+Nh+'mw'+Oi,'keX',d));a=_g(_J(g,u,['/tmp/x','/repo']),g,B6,E5)
 assert a==[]
 o=AN;p,v=_D(o,b);a3=p/Eb/FN/'3'/FK;H(v,'pY',*BK(2,K8,{NB:'q'},'ssm',f'{Hf}{a3}.',d),*_E(4,'zah','keY',k));h=Aj(p,o)
 assert QQ(h)
 assert QV(h[0])==1
 assert QS(h[1][AC])
 Aa(to,'MAX_WITHHELD_LEDGER_BYTES',128);A=Fi(_TMP)/CI
 for b2 in range(4):to._append_withheld_ledger(home=_TMP,agent_uuid=C,host=V,verdict={'runner':HX,Dc:GY,Im:f'r-{b2}',AZ:[]})
 assert Nb(A)
 assert Nb(Path(f'{A}.1'))
def test_split_onboard_steps():
 from contextlib import contextmanager as Cb;Fr();b9=Dt();l=El();j=A3(l,60);J=A3(l,20);a9=(l-EE(20)).replace(microsecond=960000).isoformat();d=A3(l,10);d6=BO('91');i=_z;b,v=_D(i,j);d1=b/Eb/FN/'3'/FK;H(v,'pam',*_X(2,Dm(),'kf3',f'{Hf}{d1}.',J),*_E(4,'zw','kga',d));a=Aj(b,i)
 assert QQ(a)
 assert a[0]==[]
 assert QR(a[1][AC])
 d3=FW(z,C,F,b9,a9);h=QK(D(AJ()),F,True)
 assert QQ(h)
 h[FH]=J;h[Jf]=True;h[LR]=True
 assert QP(A0([(h,{A5:D6})],d3,True)[0])
 c1=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:False,'step_at':a9}];b8={**h,'_'+PN:2,'_'+PO:2};c9={L:C,B:F,AB:False,BY:2,Cm:z,FA:j};a5,_=A0([(b8,{A5:D6})],c9,False,z,c1)
 assert QQ(a5)
 assert QS(a5[AB])
 Q=D(Ep({G:True,K:d6,Ga:True,B:None},Z()))
 assert QP(AE(Q))
 assert QP(AT(Q,BZ))
 a8=D(Ep({G:True,K:C,Ga:True,B:None},Z()));q=AE(a8)
 assert QQ(q)
 assert QR(q[GE])
 assert QS(q[HK])
 p=AT(a8,BZ)
 assert QQ(p)
 assert QR(p[GE])
 assert QS(p[HK])
 I=Cq();c0=AG(_TMP/'idle_re_ws');_R(I,j);a2=BP()/'binding-activity'/f'{I}.json';AG(a2.parent);II(a2,{L:C,B:F,'last_active':1.0});utime(Ao(I),(1.0,1.0));y=sl.resolve_proof_session_file(I)
 assert QQ(y)
 assert QR(ba.is_idle(y,I,C,F))
 c6,c8=_G(I);H(c8,'p3',*D1(2,_I(),'kbg',AJ(),J));a6=Ac(I,c6,DG,{},'cws-idle');a4=_T(a6)
 assert a4[EC]==EK
 assert a4[Bd][B]==F
 Am(a6,c0,I,FR)
 assert QS(ba.is_idle(y,I,C,F))
 Nf=A2;d2,m=_G(Nf)
 def _agy_turn_rows(step0,tag):return[DJ(step0,f't-{tag}'),{Ba:step0+1,E:DR,HN:[{'id':f'c-{tag}',Ak:Ad,Nz:{Jv:f'pytest tests/test_{tag}.py -q'}}]},{Ba:step0+2,E:FM,_U:EM,Ag:f'{BN}{J}{DL}{J}\n{BC}1 passed in 0.1s\n'}]
 n=DB(Nf,d2);A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'a'))));chmod(m,384);_,d5=Bc(n,Nf,None,True,skip_watermark_only=True);A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'b'))));c4,A=Bc(n,Nf,d5,True)
 assert c4==[]
 N(m,*_agy_turn_rows(4,'c'));c5,_=Bc(n,Nf,A,True);BQ(c5,'c');f=Cr(Cp);AG(f.parent)
 def _cdx_rows(tag):c=Kb(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=DE,thread_id=Nf,timestamp=J,turn_id=f'turn-{tag}');return[DK(Nf,S),{E:Gm,I4:{E:ME,Db:f'turn-{tag}'}},c]
 Ay(f,''.join((D(r)+Dx for r in _cdx_rows('a'))));_,b4=As(f,Nf,skip_watermark_only=True);A8(f,''.join((D(r)+Dx for r in _cdx_rows('b'))));c2,b3=Ct(Qd(f),Nf,b4,True,_TMP)
 assert c2==[]
 N(f,_e('uaL'),Y('id-c','uaL','c',Nf,d));c3,_=Ct(Qd(f),Nf,b3,True,_TMP);BQ(c3,'c')
 for b2 in(NV+"a.py -k 'x\n<<EOF\n' ; echo '1"+Op+"1s'",NV+'a.py <<EOF\nunterminated',NV+"a.py -k 'unclosed_quote",NV+'a.py <<EOF\n$(echo subst)\nEOF'):
  a7=IB(b2)
  assert QR(a7[M4])
  d7=_y(a7,slot=z)
  assert d7[_l]==_f
 e=AN;b1=AG(_TMP/'wh_ws');u,k=_D(e,j);H(k,Gp,BS(2,DG,{},Pd))
 with k.open('ab')as b7:b7.write(b'{"type":"GENERIC","step_index":3')
 h8=Ac(e,u,DG,{},Pd)
 assert _T(h8)==BV
 A8(k,'');R=D(DU);H(k,Gp,*BK(2,DG,{},Pd,R,J),*_E(4,'zb9','keZ',d));g=DB(e,u);Am(g,b1,e,E6);M=Bc(g,e,None,True)
 assert QQ(M)
 assert QV(M[0])==1
 assert QS(M[1][AC])
 c7=Ac(e,u,DG,{},'cws-inj')
 assert _T(c7)[Bd][B]==F
 N(k,*BK(6,DG,{},'cws-inj',R,d));Am(g,b1,e,FR);b0=_M(e)
 assert QR(b0[AB])
 assert b0[Dz]==Ea
 x=Ce+'.r41.dot';a0=Ce+'_r41_dot';_R(a0,j,Ab(x));b6,a1=_G(x);N(a1,*_agy_turn_rows(1,'dis_dot'));a3=De(x,b6);d4=to._state_lock
 @Cb
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy')
  yield
 DO();F8(_contended_lock)
 assert A6(a3,a0)==EF
 F8(d4);G8();N(a1,*_agy_turn_rows(4,'en_dot'));b5=_g(a3,a0,B6);Aw(b5,'en_dot')
def test_stale_pretool_injectio():
 Fr();c3=Dt();n=El();o=A3(n,60);v=(n-EE(20)).replace(microsecond=10000).isoformat();g7=(n-EE(20)).replace(microsecond=900000).isoformat();I=A3(n,10);p=A3(n,5);d=BO('92');k=Cj+'42-b';e=BP()/'.agy-pretool-inject-stale_old.json';AG(e.parent);BI(e,{BY:1,Cm:'stale_old',I7:[]});a4=F7()-(h3+120.0);utime(e,(a4,a4));AD(z,'kh')
 assert not Nb(e)
 R=KW();f=R/f"test-ledger-{'deadbeef' * 4}.json";BI(f,{'scope:old':1.0});a3=F7()-(jr+120.0);utime(f,(a3,a3));Q=to._resolution_ledger_path(R,'active-scope');LP(Q,{'scope:live':F7()})
 assert not Nb(f)
 assert Nb(Q)
 LP(Q,{})
 assert not Nb(Q)
 h=_z;c6,c5=_G(h);H(c5,'p7',*_X(2,P(),'m-a',Z(),o),*AU(4,{},'s-rej',_n(),v),*_X(6,P(),NA,Z(d,k),I));AD(h,'s-rej');a=_J(h,c6);a0=B8(a);a2,_=A0(a0.candidates,{},True,h,a0.refusal_steps)
 assert QQ(a2)
 assert a2[L]==d
 for c4 in range(80):AD(h,f'later-{c4}',csid=k)
 a6=IR(h);a5=G7(a6)
 for j in a5[I7]:
  if j.get(Ey)=='s-rej':j['ts']=F7()-5000.0
 BI(a6,a5);b=B8(a);a8,_=A0(b.candidates,{},True,h,b.refusal_steps)
 assert QQ(a8)
 assert a8[L]==d
 J=Cq();b3,b1=_D(J,o);H(b1,'pQ',A4(2,O('zbi'),'kfN'),_P(3,f'{BN}{I}{Gr}{J}/task-3\n',status=Ez),BS(4,AM,Dm(),'sw-b'),{Ba:5,E:Fu,Ag:f'{JS}{I} sender={J}/task-3{JO}{J}/task-3{H9}{BC}1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_P(6,Z(d,k),p),*_E(7,'zaT','c-b',p));y=De(J,b3)
 assert A6(y,J,None,IH)==BT
 d1=_g(y,J,B6);Aw(d1,'zbi');a7=A2;c7,c9=_D(a7,I,None,d,k);H(c9,'paj',Cu(2,_B(AM,P(),'m-p'),_B(Ad,Du(O('z2')),'c-p')),_P(3,Z(d,k),I),_P(4,AP,p),A4(5,O('zaW'),'kbP'),_P(6,AP,p));c8,_=MJ(c7,a7,target_agent_uuid=d,target_client_session_id=k,bind_ts=JK(I),identity_changed=True);BQ(c8,'zaW');a1=AN;b8,c2=_D(a1,None,Hh(C,F,c3,o));H(c2,'py',BS(2,B7,At(BZ,Dm())));c0=Ac(a1,b8,B7,At(BZ,Dm()));F6(c0);A=B3;b9,b7=_D(A,o);H(b7,'pH');c1=Ac(A,b9,B7,At(DD,{_o:'ok'}));b5=_T(c1)
 assert b5[Bd][B]==F
 u=Gt(A)
 assert u
 assert u[-1][A5]==DD
 assert u[-1]['csid']==F
 M=Dq;d3=AG(_TMP/'sl_ws');a9,i=_D(M,o);N(i,{E:Da,Ec:'go'},Dg(_B(DG,{})));b0=Ac(M,a9,DG,{})
 assert _T(b0)[Bd][B]==F
 N(i,Dh({G:True,A5:IV}));N(i,{E:Da,Ec:'go'},Dg(_B(DG,{})))
 with i.open('ab')as b6:b6.write(b'{"type":"GENERIC"')
 assert _T(b0)==BV
 d0=[ln for ln in i.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(d0)+b'\n');b4=D(DU);N(i,Dh(b4));Am(_J(M,a9),d3,M,E6);c=W('a6');r=JK(g7)
 assert QQ(r)
 m,d2=_G(c);AD(c,'kaO',last_step=2);H(d2,'pan',*AU(2,{},'kaO',_n(),v),*_E(4,'zbA','keP',I));sa=Aj(m,c,bind_ts=r,refusal_cutoff_ts=r)
 assert QQ(sa)
 assert [x[FX][AZ]for x in sa[0]]==F5('zbA')
 g=Cr(Cp);X(g,c,'uZ',Ko(c,'uZ',_I(),D(_n()),v),Y('ka1','uZ','zbq',c,I));q,l=As(g,c,refusal_cutoff_ts=r)
 assert QS(l[AC])
 assert H2(q)==F5('zbq')
def test_noisy_step_indices():
 Fr();b4=Dt();g7,h,e=_i(60,20);u=BO('93');A=KW()
 for b5 in range(180):(A/f'noise-{b5:03d}.txt').write_text('x',encoding=FG)
 a=A/f"test-ledger-{'abcd1234' * 4}.json";BI(a,{'s:old':1.0});R=F7()-(jr+120.0);utime(a,(R,R));LF(A)
 assert not Nb(a)
 b8=AQ._agy_pretool_inject_dir();b8.mkdir(mode=448,parents=True,exist_ok=True)
 for b7 in range(200):(BP()/f'session-pad-{b7:03d}.json').write_text('{}',encoding=FG)
 p=IR('expired-slot');BI(p,{BY:1,Cm:'expired-slot',I7:[]});Q=F7()-(h3+120.0);utime(p,(Q,Q));I='pinned-10d-slot';n=F7()-10*86400.0;a3=IR(I);BI(a3,{BY:1,Cm:I,I7:[{Ey:'p1',A5:DD,KD:1,Iv:'tf','csid':F,'ts':n,'pinned':True}]});utime(a3,(n,n));AD(z,'kfI')
 assert not Nb(p)
 assert Nb(a3)
 assert QV(Gt(I))==1
 i=_z;AD(i,'pin-keep',pinned=True);c1=P9+'x'*122
 for b6 in range(600):AD(i,f'c-{b6}',csid=c1)
 a9=IR(i)
 assert a9.stat().st_size<=AQ._AGY_PRETOOL_INJECT_MAX_BYTES
 lb=Gt(i)
 assert any((r.get(Ey)=='pin-keep'and QR(r.get('pinned'))for r in lb))
 b,a0=('session.r43',Ce+'_r43');o=IS(Cw(b))
 assert o==a0
 b0,b3=_G(b);d1,g6=_G(a0);H(b3,'a',*_E(2,'dot','d1',e));H(g6,'b',*_E(2,'und','u1',e));b1,b2=Bc(DB(b,b0),o,None,True);BQ(b1,'dot')
 assert QP(Bc(DB(a0,d1),o,b2,True))
 a5=Cq();c8,c7=_G(a5);H(c7,Dl,*_E(2,'zca','kdG',h),*BR(4,{B:F,Dl:True},'kci',{G:True,K:C,B:F,_h:True,EY:CJ}),*_E(6,'zc4',_1,e));c9,_=Aj(c8,a5,bind_ts=None);BQ(c9,'zc4');d=A2;l,g=_D(d,h);a6='p'*600000;N(g,{E:Da,Ec:'t1'},Dh(a6),{E:Da,Ec:'t2'},Dg(_B(An,{})));d0=Fs(d,l,{})
 assert _T(d0)[Bd][B]==F
 N(g,Dh(_n()));a1=B8(_J(d,l))
 assert a1.refusal_steps
 assert a1.refusal_steps[0][JZ]==F
 N(g,Dh(a6*3))
 assert g.stat().st_size>2097152
 c=B8(_J(d,l))
 assert not c.truncated_without_start
 assert c.turn_fp==a1.turn_fp
 assert c.refusal_steps
 assert c.refusal_steps[0][JZ]==F
 y=AN;a4,a2=_D(y,h);N(a2,{E:Da,Ec:'go'},Dg(_B(DG,{})));a8=Ac(y,a4,DG,{})
 assert _T(a8)[Bd][B]==F
 N(a2,Dh({G:True,A5:IV}));N(a2,{E:Da,Ec:'go'},Dg(_B(DG,{})),Dh(DU),Dg(_B(Ad,Du(O('zbe')),'kbh')),Dh(IJ(e)));j=Aj(a4,y)
 assert QQ(j)
 assert QS(j[1][AC])
 assert [x[FX][AZ]for x in j[0]]==F5('zbe')
 k=B3;q,f=_G(k);H(f,5,'r',*_E(6,'rot','kaE',e));c2,c5=Aj(q,k)
 assert QV(c2)==1
 m=f.with_suffix('.rot');H(m,'r',*_E(2,'rot','kaE',e));chmod(m,384);FQ(m,f);c3,c6=Aj(q,k,c5)
 assert c3==[]
 J=f.with_suffix('.rot2');H(J,'r',*_E(2,'rot','kbi',e));chmod(J,384);FQ(J,f);c4,_=Aj(q,k,c6)
 assert QV(c4)==1
 v=Dq;M,a7=_D(v,h);H(a7,'kw');b9=Ac(v,M,B7,B0(At(Co,_I())));F6(b9);c0=Ac(v,M,B7,B0(At(BZ,Dm())));F6(c0)
 assert b4
 assert u
def test_refused_surface_contex():
 Fr();e1,c,I,b=_i(60,30,10);e,h=(BO('94'),Cj+'44-b');r=D(_n());g=_z;n,p=_G(g);H(p,Gp,*_X(2,P(),None,Z(),c),BS(4,An,{}));a=Fs(g,n,{})
 assert _T(a)[Bd][B]==F
 N(p,_P(5,r,I));y=B8(_J(g,n))
 assert QP(A0(y.candidates,{},True,g,y.refusal_steps)[0])
 N(p,FS(6,K4))
 assert _T(a)==BV
 b7=E9(g,n,P());F6(b7);J=Cq();v,d=_D(J,c);H(d,'bg',Dv(2,'wait'),{Ba:3,E:Fu,Ag:f'{JS}{I} sender={J}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},BS(4,An,{}));b8=Fs(J,v,{})
 assert _T(b8)[Bd][B]==F
 N(d,_P(5,r,b),*_E(6,'zbB','ke0',b));m=Aj(v,J,bind_ts=JK(c))
 assert QQ(m)
 assert QR(m[1][AC])
 assert m[0]==[]
 i=Cr(Cp);X(i,z,'uaS');_,a9=Ct(Qd(i),z,None,True,_TMP);a7='z'*9437184;N(i,Al(a7),Eq(z,'uaS',P(),D(Z(e,h)),I),Y('kc0','uaS','zaz',z,b),Al('t'*4096));b1,b0=Ct(Qd(i),z,a9,True,_TMP,2048)
 assert QR(b0[AC])
 assert b1==[]
 k,j=('session.r44',Ce+'_r44');u=IS(Cw(k));_R(u,c,Ab(k))
 assert Gu(Cw(k))[L]==C
 assert Gu(Cw(j))=={}
 b6={Et:j,Ae:_B(AM,D5(None))};F6(b6);a8={Et:j,Ae:_B(AM,P())};Q=_T(a8)
 assert Q[EC]==_v
 assert k in Q[Go]
 assert Em(u,'a',EI,B6,host_session_id=j)[_U]==FY
 q=A2;a1,a2=_G(q);AD(q,'kd9',last_step=2);H(a2,'ev',*AU(2,{},'kd9',r,I),*D1(4,{},'ke1',AJ(),b),*_E(6,'z9','ke2',b));o=Aj(a1,q,bind_ts=JK(c))
 assert QQ(o)
 assert QR(o[1][AC])
 assert o[0]==[]
 x=AN;a4,a6=_G(x);H(a6,'who',*BR(2,{Ak:'peer'},'ro1',GP(e,h),I));b3=B8(_J(x,a4))
 assert b3.candidates==[]
 A=B3;a5,a3=_D(A,c);H(a3,'pak',Cu(2,_B(An,{},'kea'),_B(AM,Dm(),'ke3')));b2=Fs(A,a5,{},'kea')
 assert _T(b2)==BV
 l=Dq;M,a0=_D(l,c);H(a0,'t1',BS(2,LC,{},Ig));b4=Ac(l,M,LC,{},Ig)
 assert _T(b4)[Bd][B]==F
 N(a0,_P(3,{G:True}),DJ(4,'t2'),*BK(5,DG,{},Ig,DU,b));b5=AG(_TMP/'rc_ws');Am(_J(l,M),b5,l,E6);f=W('a6');R=_Q(f,ED,c,uuid=e,csid=h);X(R,f,'uaF',Eq(f,'uaF',P(),D(Z(e,h)),b),BG(Hg(f,'uaF',Fp('kcs',O('zba'))),I),BG(Hg(f,'uaF',Fp('kct',O('zao'))),b));c0=ET(R,f,'zao',agent_uuid=e,client_session_id=h)
def test_ansi_stripped_pytest():
 B9(_TMP,_MP,token=None,pid=True);b5,h,l,m=_i(60,20,10);e,a1=(BO('95'),Cj+'45-b')
 for I in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",CW+'-k $"foo" '+Oe+'a.py'):
  f=IB(I)
  assert QR(f[M4])
  assert _y(f,slot=z)[_l]==_f
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)==NO
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)==NO
 GU();AD(z,'keb');import hashlib;a2=IR(z);j=a2.parent/f'.shard-{hashlib.sha256(a2.name.encode(FG)).hexdigest()[0]}.lock'
 assert Nb(j)
 q=F7()-(h4+300.0);utime(j,(q,q));AD(B3,'kec')
 assert Nb(j)
 i=_z;R,J=_D(i,h);H(J,'fk');M=Ac(i,R,B7,{_d:DD,HC:{DX:_I(Ii)}});E7(M);Q=DQ(i,DZ,{_d:DD,HC:{DX:_I(Ii)}});a5=E8(Ee,Q)
 assert MO(a5)
 g=Cq();b=AG(_TMP/'ns_ws');p,A=_D(g,h);H(A,'ns',*BK(2,B7,At('mcp_unitares_start_session',Dm()),'ke4',Z(e,a1),l),*_E(4,'zcR','ke5',m));Am(_J(g,p),b,g,FR);n=Aj(p,g,bind_ts=JK(h))
 assert QQ(n)
 assert n[0]==[]
 k=A2;r,o=_G(k);H(o,'t1',*_E(2,'zcz',Ig,l));a3,a4=Aj(r,k);BQ(a3,'zcz');H(o,4,'t2',*_E(5,'zcA',Ig,m));x,_=Aj(r,k,a4);BQ(x,'zcA');d=AN;a0=Cr(Cp);X(a0,d,'u0',GS(d,'u0',{Ak:'peer'},D(GP(e,a1)),l),Y('kc1','u0','zaY',d,m));u,v=As(a0,d)
 assert QS(v[AC])
 assert H2(u)==F5('zaY')
 c=Ce+'_r45_gen';_R(c,h,Ab('session.r45.gen'));a=Ao(c);_,b4=oh._read_cache_snapshot(_TMP,c)
 assert Em(c,'a',EI,B6,host_session_id=c)[_U]==FY
 assert scio.read_cache_generation_unlocked(a)==b4[0]
def test_lossy_slot_sanitizatio():
 import fcntl as M;import hashlib;from _slot_from_stdin import host_session_id_from_payload as I,raw_vendor_session_id_from_payload as J;EA();f9,m,a0,e,g=_i(60,40,20,5);v=_O();a=Ci+'bbb2222';k=Cw(Fa);Q=IS(k)
 assert Q==E2
 assert I(k)==''
 assert J(k)==Fa
 _R(Q,m,Ab(E2))
 assert Em(Q,'ex',EI,EI,host_session_id=I(k))[_U]==FY
 q=Ce+'_rev_123';a8=Cw('session+rev+123');sr=[];c4=QG(q,'ex',EI,EI,Dd,lambda _u,p,*_a:(sr.append(p),{BL:{G:True,L:C,E1:'a',B:F,Ax:True}})[1],I(a8),J(a8))
 assert c4[_U]=='ok'
 assert 'host_'+OH not in sr[0][DX]
 assert Em(q,'ex',EI,EI,host_session_id=q)[_U]==FY
 b0=_z;b3,b2=_D(b0,m);c8={BL:{Ag:[{E:AV,AV:'informational banner'},{E:AV,AV:D({G:False,HL:True,B:F,FO:KB})}]}};H(b2,'wr',*AU(2,_I(),'ke6',f'{BN}{a0}{DL}{a0}\n'+D(c8)),*_E(4,'zn','ke7',e));Hj(b3,b0,bind_ts=JK(m));a7=Cq();b1,b4=_G(a7);H(b4,'pb',*_E(2,'zai','kdH',a0),*BR(4,{B:Ln,Dl:True},'kdI',GP(C,Ln)),*BR(6,{B:F,Dl:True},'kdJ',GP()),*_E(8,'z5','kdK',e));b9,_=Aj(b1,a7);BQ(b9,'z5');l=A2;a1,i=_G(l);A=[DJ(1,'rn'),A4(2,O('renum')),Cv(3,a0)];N(i,*A);c5,c2=Aj(a1,l)
 assert QV(c5)==1
 r5=[{**r,Ba:r[Ba]+20}for r in A];A8(i,H7((D(x)for x in r5))+Dx);c0,c3=Aj(a1,l,c2)
 assert c0==[]
 b=i.parent/'transcript_rot.jsonl';A8(b,H7((D({**r,Ba:r[Ba]+100})for r in A))+Dx);FQ(b,i);c1,_=Aj(a1,l,c3)
 assert c1==[]
 Dj(J6,'1');Dj(J3,Lo);Dj(J1,Qd(hQ()));Hl();a2=AN;b6,b8=_G(a2);H(b8,'gws');b7=Ac(a2,b6,B7,B0(At(BZ,'{}')));u=_T(b7)
 assert u[EC]==EK
 assert isinstance(u[Bd][HC][DX],str)
 assert EX(u[Bd][HC][DX])[B]==Lo
 DV(J6);DV(J3);DV(J1);DV(Hp);c7=QI(PYO,S,'sq');Dn(c7,_j);c=B3;d=_Q(c,Cp,m);X(d,c,'uap')
 with d.open('a',encoding=FG)as b5:b5.write('{corrupt json row\n')
 N(d,Y('kbQ','uap','za3',c,a0));y=D4(d,c,E5)
 assert y==[]
 wl=[EX(ln)for ln in Az(BP()/KJ/CI).splitlines()if ln.strip()]
 assert any((r.get(Dc)==FF for r in wl))
 N(d,_e('uav'),Ko(c,'uav',_I(),D({G:True,K:C,Ef:Eg}),e),Y('kbR','uav','zaI',c,g))
 assert QN(d,c,y)==AA
 Aw(y,'zaI');o=Dq;a4,a3=_D(o,None,{Do:e,B4:D8},v,a);H(a3,'t1',*_X(2,P(),'ke8',f'{BN}{a0}{DL}{a0}\n'+D(Z())),*AU(4,_I(),'ke9',f'{BN}{a0}{DL}{a0}\n'+D({G:False,HL:True,K2:'SESSION_NOT_FOUND',B:F,FO:N3})));a6=Fo(a4,o,_L,agent_uuid=v,client_session_id=a);H(a3,6,'t2',*_E(7,'zac','kf4',g))
 assert ES(a4,o,posts=a6,agent_uuid=v,client_session_id=a)==AA
 Aw(a6,'zac');h=_TMP/'agy-locks';h.mkdir(mode=448)
 for R in range(25):
  j=h/f'inj-slot-{R}.json';f=K6(j)
  assert QQ(f)
  hP(f)
 l2=[p.name for p in h.iterdir()]
 assert all((n.startswith('.shard-')and n.endswith('.lock')for n in l2))
 assert QV(l2)<=16
 a9=h/'inj-timeout.json';c6=hashlib.sha256(a9.name.encode(FG)).hexdigest()[0];a5=iG(Qd(h/f'.shard-{c6}.lock'),h0|hT,384)
 try:
  M.flock(a5,M.LOCK_EX|M.LOCK_NB)
  assert QP(K6(a9,timeout_s=0.03))
 finally:hP(a5)
def test_same_owner_rebind():
 EA();a7,x,a0,i,f,y=_i(60,45,30,15,5);h=Nd+'7777-4777-8777-7777'+Oz;r=Ci+'777';e=_z;J=_Q(e,Cp,None,{Do:f,B4:Hv});X(J,e,'u2',H5(e,'u2',_I(),D(AJ(C,F)),a0),Y('kc2','u2','zap',e,i));b7=ET(J,e,'zap');A=Cq();a4,M=_D(A,None,{Do:f,B4:Hv});H(M,'own',*D1(2,_I(),'kfa',f'{BN}{a0}{DL}{a0}\n'+D(AJ(C,F))),*_E(4,'zbb','kfb',i));a6=Fq(a4,A,'zbb');d=A2;g=_Q(d,ED,None,{Do:f,B4:D8},uuid=h,csid=r);X(g,d,'uT',Eq(d,'uT',P(),D(Z()),a0),Y('kbS','uT','zk',d,i));k=D4(g,d,_L,agent_uuid=h,client_session_id=r)
 assert k==[]
 N(g,_e('uG'),Y('kbT','uG','zt',d,y))
 assert QL(g,d,k,h,r)==AA
 assert [(p[K],p[Dp][AZ])for p in k]==[(h,BX('zt'))]
 b=AN;c=_Q(b,G6,x);X(c,b,Km)
 with c.open('a',encoding=FG)as j:j.write('{corrupt\n')
 a3=BG({E:I1,FJ:b,Db:Km,HD:{'id':'paired-1',E:FE,FX:O('zbr')}},a0);a5=H3(b,Km,Ox,{},D({G:True}),a0);N(c,a3,a5,Y('paired-1',Km,'zbr',b,i));o=D4(c,b,E5)
 assert o==[]
 l=[EX(ln)for ln in Az(BP()/KJ/CI).splitlines()if ln.strip()]
 assert l[-1][Dc]==FF
 assert l[-1][Im]==FF
 assert l[-1]['dropped_commands']==1
 with c.open('a',encoding=FG)as j:j.write('{corrupt2\n')
 R=Ko(b,Km,_I(),D({G:True,K:C,Ef:Eg}),f);N(c,R,Y('kbU',Km,'zh',b,y))
 assert QN(c,b,o)==AA
 Aw(o,'zh');q=B3;I,Q=_D(q,x);H(Q,'gwn')
 for a in(AM,A7):
  m=Ac(q,I,B7,At(a,P()))
  assert _T(m)[EC]==_v
  a2=Ac(q,I,B7,B0(B0(At(a,P()))))
  assert _T(a2)[EC]==_v
 n=Nl+'47:delayed';a1=_y(O('x'),S,Cn,'1',n,100.0);Dn(a1,BD);v=_y(O('y'),S,DE,'0',n,90.0)
 assert v[_l]==_j
 assert QP(v[AW])
 u=_y(O('x'),S,DE,'0',n,110.0)
 assert u[_l]==_j
 assert u[AW]==10.0
def test_hook_slot_collision():
 D3();b3,d,I,c9,a0,b0=_i(60,45,30,15,5);c=Nd+'8888-4888-8888-888888888888';h=Ci+'888';b1=_O();a=OA+'c888';o=E2;_R(o,d,Ab(Ev));a8=DQ(o,A7,P(),'kaf');x=EB(['/bin/bash',Qd(ROOT/Dr/_q),FD,V],D(a8),_ST,{**hJ,FP:_ST})
 assert Na(x)
 assert Ev in x.stdout
 a9=AH(o,'kaf',A7,P(),AI(Z(c,h)));EB(['/bin/bash',Qd(ROOT/Dr/CS),FD,V],D(a9),_ST,{**hJ,FP:_ST},check=True);a1=_M(o)
 assert a1[L]==C
 assert a1[BM]==Ev
 Q=_z;e,f=_D(Q,d);H(f,'mx');a6=Ac(Q,e,B7,{_d:BZ,HC:{DX:P()}});E7(a6);b=Cq();A=_Q(b,Cp,None,{Do:a0,B4:D8},uuid=c,csid=h);X(A,b,'u3',Eq(b,'u3',P(),D(Z()),d),H5(b,'u3',_I(a),D(AJ(b1,a)),I));a3=D4(A,b,_L,agent_uuid=c,client_session_id=h);N(A,_e('uab'),Y('kc3','uab','z6',b,b0))
 assert QL(A,b,a3,c,h)==AA
 Aw(a3,'z6');i=A2;a2=_Q(i,ED,None,{Do:a0,B4:D8});X(a2,i,'u4',Y('kc4','u4','zI',i,d),Eq(i,'u4',P(),D({G:False,FO:'transient'}),I));b2=ET(a2,i,'zI');n=Nl+'48:delayed-fail'
 assert _y(O('df'),S,Cn,'1',n,100.0)[_l]==BD
 assert _y(O('df'),S,Cn,'1',n,90.0)[_l]==BD
 m=_y(O('df'),S,DE,'0',n,95.0)
 assert m[_l]==_j
 assert QP(m[AW])
 a4=_y(O('df'),S,DE,'0',n,110.0)
 assert a4[_l]==_j
 assert a4[AW]==10.0
 assert QR(gci._identity_call_mints_without_proof({Ak:'X'}))
 M=AN;a7=AG(_TMP/'nm_ws');a5,j=_G(M);H(j,'nm',*BR(2,{Ak:'X'},'kf5',{G:True,K:c,B:h,Cl:DI,Ax:True},I));Am(_J(M,a5),a7,M,FR);k=B3;R=_Q(k,G6,d);X(R,k,'u5',GS(k,'u5',{Ak:'X',Cz:'true'},D({G:True,K:c,B:h,Cl:DI}),I),Y('kc5','u5','z8',k,a0));H4(R,k,bind_ts=JK(d));l=BP()/k9;AG(l);r=l/f"cursor-{'01234567' * 4}.json";A8(r,'{}');u=l/'.disabled-shard-a.lock';A8(u,'');J=F7()-(hv+600.0);utime(r,(J,J));utime(u,(J,J));GJ(l)
 assert not Nb(r)
 assert Nb(u)
def test_bare_bind_session():
 D3();b0,k,h,y,a6,a7=_i(60,45,30,15,5);J=Nd+'9999-4999-8999-999999999999';I=Ci+'999';M=E2;_R(M,k,Ab(Ev));r,m=_G(Fa);H(m,'bs');R=MQ(Fa,r,_I());E7(R);a3,a4=_G(Ev);H(a4,'pac');a2=MQ(Ev,a3,_I('c-q'));F6(a2);c=_z;a5=AG(_TMP/'sb_ws');d,a=_D(c,k);H(a,'sb');ts=LD(a.read_bytes().splitlines(),truncated_at_start=False,transcript_path=Qd(a));AD(c,'kbv',turn_fp=ts);N(a,Cu(2,_B(EG,{B:F,Dl:True},'kaa'),_B(An,{},'kbv')),_P(3,GP(),h),_P(4,{G:False,HL:True,FO:KB},y));Am(_J(c,d),a5,c,FR);a1=Fs(c,d,{},'kaP')
 assert Bd not in _T(a1)
 A=Ce+'_conc'
 def _racier_post(_u,_p,*_r):
  w_res=Em(A,'a',EI,EI,Dd,lambda*_x:{BL:{G:True,L:C,E1:'a',B:F,Ax:True}},host_session_id=Ce+'.conc')
  assert w_res[_U]=='ok'
  return{BL:{G:True,L:J,E1:'b',B:I,Ax:True}}
 a0=Em(A,'b',EI,EI,Dd,_racier_post,host_session_id=Ce+'_conc')
 assert a0[_U]==FY
 assert L not in a0
 e=Cq();q,f=_D(e,k);v=[DJ(1,'rw'),A4(2,O('zc6')),Cv(3,h)];N(f,*v);l=De(e,q);n=_g(l,e,B6)
 assert A6(l,e,n)==_L
 g=[DJ(1,'rw'),A4(2,O('zc7')),Cv(3,h)]
 assert QV(H7((D(x)for x in g))+Dx)==QV(H7((D(x)for x in v))+Dx)
 A8(f,H7((D(x)for x in g))+Dx)
 assert A6(l,e,n)==AA
 Aw(n,'zc6','zc7');b=A2;j=_Q(b,Cp,None,{Do:a6,B4:Hv});X(j,b,'u6',H5(b,'u6',_I(),D(AJ(C,F)),k),Eq(b,'u6',P(),D(Z(J,I)),h));u=D4(j,b,_L);N(j,_e('uac'),Y('kc6','uac','zaq',b,a7))
 assert QN(j,b,u)==AA
 Aw(u,'zaq');i=Nl+'49:phantom'
 assert _y(O('ph'),S,Cn,'1',i,100.0)[_l]==BD
 a9=_y(O('ph'),S,DE,'0',i,110.0)
 assert a9[AW]==10.0
 assert _y(O('ph'),S,Cn,'1',i,90.0)[_l]==BD
 a8=_y(O('ph'),S,DE,'0',i,120.0)
 assert QP(a8[AW])
 Q=EB([Fk,Qd(ROOT/DS/'_slot_from_stdin.py'),_N],AS(Fa),check=True)
 assert Q.stdout.strip()==Fa
 tc=DQ(M,Cs,{E3:'s','tags':['Upper_Tag']});o=E8(Ee,tc)
 assert QQ(o)
 assert o[AO][Gq]['tags']==['upper-tag']
 assert B not in o[AO][Gq]
 Ng=BP()/k9
 assert all((not p.name.endswith('.json.lock')for p in Ng.iterdir()))
def test_harness_backstop_mint():
 from _session_lookup import colliding_slot_owner_for_hook as A,load_usable_session_for_hook as I;D3();d5,m,a4,J,u,f=_i(60,45,30,15,5);c=Nd+'5050-4050-8050-505050505050';d=Ci+'5050';i=_z;M=_Q(i,Cp,None,{Do:u,B4:D8},uuid=c,csid=d);X(M,i,'u7',Eq(i,'u7',P(),D(Z()),m),_e('uad'),Ko(i,'uad',_I(),D({G:True,K:C,B:F,Ef:Eg}),a4),Y('kbV','uad','zaA',i,J));y=D4(M,i,_L,agent_uuid=c,client_session_id=d);N(M,_e('uae'),Y('kbW','uae','zbd',i,f))
 assert QL(M,i,y,c,d)==AA
 assert [(p[K],p[Dp][AZ],p[Dp]['evidence_channel'])for p in y]==[(c,BX('zbd'),'host_'+OD)]
 n=Cq();a5,a7=_D(n,None,{Do:u,B4:D8},c,d);H(a7,'t1',*_X(2,P(),'m1',Z(),m),DJ(4,'t2'),*_E(5,'za9','c-u',J));b6=Fo(a5,n,_L,agent_uuid=c,client_session_id=d);q=A2;x=Cr(ED);b4=Y('kcE','u8','zbj',q,J);a3=Al('x'*1100);X(x,q,'u8',Eq(q,'u8',P(),D(Z()),m),a3,a3,b4);Aa(to,GA,1000)
 for a in(False,True):
  a9,e=Kc(x,q,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=JK(u),is_auto_origin=True,ignore_pre_turn_binds=a,read_bound=1000)
  assert a9==[]
  assert QR(e.get(Gd))
  a6,b0=Ct(Qd(x),q,e,False,_TMP,1000,target_agent_uuid=c,target_client_session_id=d,refusal_cutoff_ts=JK(u),is_auto_origin=True,ignore_pre_turn_binds=a)
  assert a6==[]
  assert QS(b0.get(Gd))
 AX(E2,m)
 assert A(AS(Ev))==E2
 b1=DQ(Ev,Cx,_I())
 assert _Z(E8(Ee,b1))
 _R('owner_dot',m,Ab(KE))
 assert I(_TMP,AS(KE))[L]==C
 assert A(AS('owner+dot'))==KE
 g=AN;j,l=_D(g,m);H(l,'gw');b2=Ac(g,j,B7,At(IV,B0({K:c})),'gw-kw')
 assert Bd not in _T(b2)
 b3=DQ(g,DZ,At(IV,B0({K:c})))
 assert QP(E8(Ee,b3))
 k=B3;a8,b=_D(k);R=Dg(_B(Ad,Du(O('zc8'))));Q=Dh(AP);H(b,'rot',{**R,Ba:2},{**Q,Ba:3});h=[];o=De(k,a8)
 assert A6(o,k,h)==AA
 N(b,{**R,Ba:4},{**Q,Ba:5})
 assert A6(o,k,h)==AA
 assert QV(h)==2
 a0=b.parent/'transcript.jsonl.rot0';Ay(a0,Az(b));a0.replace(b)
 assert A6(o,k,h)==_L
 assert QV(h)==2
 a1=Dg(_B(Ad,Du(O('zcx')),'kcx'));N(b,{**a1,Ba:6},Cv(7,a4))
 assert A6(o,k,h)==AA
 b5=Az(b);a2=b.parent/Le;Ay(a2,b5);a2.replace(b);N(b,{**a1,Ba:8},Cv(9,J))
 assert A6(o,k,h)==AA
 Aw(h,'zc8','zc8','zcx','zcx');v=Dq;AD(v,Ig,turn_fp='tfp-1',pinned=True);AD(v,Ig,DD,d,turn_fp='tfp-2',pinned=False);pr=Gt(v)
 assert [(r[Iv],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',F,True),('tfp-2',d,False)]
def test_nested_kwargs_proof():
 D3();d0,I,p,b3=_i(60,45,30);J=Nd+'5151-4151-8151-515151515151';i=Ci+'5151';d=_z;e,m=_D(d,I);H(m,'kw');a3=E9(d,e,B0(P()));E7(a3);a7=E9(d,e,B0(Dm()));F6(a7);a4=DQ(d,A7,B0(P()))
 assert _Z(E8(Ee,a4))
 a6=DQ(d,A7,B0(Dm()))
 assert QP(E8(Ee,a6))
 for a5 in({Ga:True},{Iq:True}):
  y=D({**a5,BL:Z(J,i)});A=AE(y)
  assert QQ(A)
  assert QR(A[GE])
  assert A0([(A,{A5:BZ})],{},True,'s')==(None,False)
  u=AT(y,BZ)
  assert QP(u)or QR(u.get(GE))
  assert QS(Dw(u,BZ,'',J,i)[3])
 k=Cq();b0=AG(_TMP/'st_ws');l,q=_D(k,I);EV(2048);AD(k,Ig,turn_fp='tfp-turn-1',last_step=2);H(q,'t2',Dv(2,'y'*4096),*AU(10,{},Ig,_n(),p))
 assert FB(_J(k,l),b0,k)!=FR
 b1=_M(k)
 assert b1.get(AB)is not True
 EV();b=A2;r=_Q(b,Cp);a1=Y('kcF','uL','zcB',b,I);a8=Al('a'*320);a9=[*FU(b,'uL'),a8,a1];N(r,*a9);a2=D4(r,b);rr=[*FU(b,'uL'),Eq(b,'uL',P(),D(Z(J,i)),p),a1,Y('kc7','uL','zcD',b,b3)];A8(r,H7((D(x)for x in rr))+Dx)
 assert QN(r,b,a2)==_L
 Aw(a2,'zcB');h=Ce+'.5151';a=Ce+'_5151';_R(a,Ab(h));f,M=_G(h);H(M,'eq',*_E(2,'zcb','kfc',p));c=_g(DB(h,f),a,B6)
 assert A6({Et:h,Af:h,Jb:Qd(f),Jp:[S]},h,c)==_L
 assert QV(c)==1
 R=Ac(d,e,B7,B0(At(D6,_I(i))))
 assert _T(R)==BV
 Q=DQ(d,DZ,At(D6,_I(i)))
 assert QP(E8(Ee,Q))
 n=AN;b2=AG(_TMP/'sp_ws');a0,j=_G(n);H(j,'sp',*BR(2,{Ak:'NewName'},'kdL',f'{G0}{a0}/.system_generated/steps/99/output.txt.'),*_E(4,'zE','kga',p));Am(_J(n,a0),b2,n,Df);_R(n);d1=Fo(a0,n,_L);o=Pe+'_51';_R(o,{BM:Pe+'.51',AB:True,Dz:Ea,B4:D8,Do:I});Kt([Fk,Qd(ROOT/DS/IU),Fg,AK,BH,_ST,BE,o,GH,Gj],input=D({L:J,B:i,BM:Pe+'+51',Cm:o,BY:2,FI:''}),text=True,check=True);v=_M(o)
 assert v.get(AB)is not True
 assert B4 not in v
 assert v[BM]==Pe+'+51'
def test_legacy_slotless_cache():
 D3();a3,o,I,J=_i(60,45,30);m=Nd+'5252-4252-8252-525252525252';i=Ci+'5252';M={Cm:Ce+'.52',L:C,B:F,BY:2};q=[];Q=ID(server_url=Dd,agent_name='b',model_type=V,workspace=_TMP,slot=Ce+'+52',read_cache=lambda _w,_s=None:dict(M),write_cache=lambda _w,d,_s=None:q.append(d),post_json=lambda*_a:{BL:{G:True,L:m,E1:'b',B:i,Ax:True}})
 assert Q[_U]==FY
 assert q==[]
 k='conv.5252';c='conv_5252';v,a=_G(k);A,x=_G(c);H(a,'d',*_E(2,'zaU','dc1',o));H(x,'u');_R(c,Ab(k));DO()
 assert A6(DB(k,v),c)==EF
 G8();AX(c,uuid=m,csid=i)
 assert ES(A,c,sender=G1,agent_uuid=m,client_session_id=i)==_L
 _R(c,Ab(k));y=_g(DB(k,v),c,B6,_L)
 assert y==[]
 n=_z;e,j=_G(n);_R(n);H(j,'rn',*BR(2,{Ak:'NewName'},'idn','',status=Ez),*_E(4,'zF','crn',I))
 assert QR(B8(_J(n,e)).corrupt_or_gapped)
 Ke(e,n);h=Cq();u=_Q(h,Cp);X(u,h,'u9',Eq(h,'u9',B0(B0(D5(None))),D(Z(m,i)),I),Y('kc8','u9','zaJ',h,J));a2=ET(u,h,'zaJ');l=A2;g,f=_G(l);_R(l,o);H(f,'rt',*_X(2,P(),'kfd',Z(),o),A4(4,O('zbk'),'kfO'),_P(5,f'Completed At: {J}\n{BC}1 passed in 0.1s\n'));a0=De(l,g);r=[]
 assert A6(a0,l,None,IH)==BT
 assert A6(a0,l,r)==AA
 Aw(r,'zbk');a1=DQ(h,DZ,At(DD,_I(i)))
 assert _Z(E8(V,a1))
 b=DQ(h,DZ,At(DD))
 assert QP(E8(V,b))
 DV(Dy);Dj(If,Qd(_TMP/'empty-xdg'));p=_TMP/CD/Mu/Gi;AG(p.parent);Ay(p,CZ+PQ+'\n')
 assert Ff()==PQ
def test_use_tool_two():
 Fr();M,v,e,b0=_i(60,45,30);c2=A3(M,15);e7=A3(M,5);h=Nd+'5353-4353-8353-535353535353';g=Ci+'5353';o=_z;q,u=_D(o,v);H(u,'gw');b5=Ac(o,q,B7,{_d:DD,FI:'tok-'+OT,DX:{}});E7(b5)
 for b9 in(Ee,V):
  b8=DQ(o,DZ,{_d:DD,FI:'tok-'+OT,DX:{}})
  assert _Z(E8(b9,b8))
 m=Cq();r,i=_D(m,None,{Do:c2,B4:D8},h,g);H(i,'t1',*AU(2,_I(),'g1',{G:True,K:C,Ef:Eg},e),*_E(4,'zbX','c-old',b0));a1=De(m,r);R=_g(a1,m,B6,_L,agent_uuid=h,client_session_id=g);H(i,6,'t2',*_E(7,'zbG','kfD',e7))
 assert A6(a1,m,R,None,h,g)==AA
 Aw(R,'zbG');d=A2;p=_Q(d,Cp);a8=Y('kfJ','uaD','rw1',d,v);a6=Y('kfK','uaD','rw2',d,b0);c1=Al('p'*320);X(p,d,'uaD',c1,a8,a6);a7=_m(d,p);Nf=[]
 def _one_then_fail(a,c,b):
  if not Nf:Nf.append(b);return'ok'
  return GW
 assert _S(a7,d,None,_one_then_fail)==Jq
 c0=Ar(d)
 assert c0.get(Hs)
 rr=[*FU(d,'uaD'),Eq(d,'uaD',P(),D(Z(h,g)),e),a8,a6];A8(p,H7((D(x)for x in rr))+Dx)
 assert _S(a7,d,Nf)==_L
 Aw(Nf,'rw1');l='leg_53';_R(l,v,{Cm:'leg.53'});A8(Ao(l),Az(Ao(l)));a9=EB([Fk,Qd(ROOT/DS/IU),Fg,AK,BH,_ST,BE,JA,GH,Gj],D({L:h,B:g,Cm:JA,BY:2,FI:''}))
 assert a9.returncode==4
 assert 'NameError'not in a9.stderr
 b4,b3=_G(JA);H(b3,'hi',*_X(2,P(),'lm1',Z(h,g),e));Am(_J(JA,b4),l,E6)
 assert _M(l)[L]==C
 k=AN;b2,a2=_G(k);H(a2,'m');a2.chmod(436);n=MX(k);II(n,{'ts':F7()-3600.0})
 assert QS(AQ._has_fresh_agy_turn_mint_marker(k))
 assert not Nb(n)
 II(n,{'ts':F7()});Am(_J(k,b2),k,Df)
 assert not Nb(n)
 A=Ai('r53-lock-slot',V);I=A.parent/f'.{A.stem}.lck';AG(A.parent);A8(I,'');a0=F7()-40.0*86400.0;utime(I,(a0,a0))
 with to._state_lock(A):
  GJ(A.parent)
  assert Nb(I)
 c=B3;b6,f=_D(c);H(f,'run it',*_E(2,'zcp','kcY',e));a=De(c,b6);a3=_g(a,c,B6);J=f.with_suffix('.rot');N(J,{Ba:1,E:Da,Ec:'run it',Gc:e,_U:EM},*_E(2,'zcp','kcY',e));chmod(J,384);J.replace(f)
 assert A6(a,c,a3)==_L
 assert QV(a3)==1
 a5=Cr(ED);X(a5,'pgov-53','uaT',JL({E:Ih,Ey:'call-pg1',HW:DH,Ak:DD,DX:_I(Ji)}));_,a4=As(a5,'pgov-53')
 assert Ji not in D(a4)
 assert a4['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==KC(Ji)
 AD(c,'c1')
 assert Nb(IR(c))
 assert Nb(Ai(c,B6))
 Av(DT,AK,BH,_ST,BE,c,check=True)
 assert not Nb(IR(c))
 assert not Nb(Ai(c,B6))
 j=Dq;Q=_Q(j,G6);X(Q,j,'uaq',Y('keq','uaq','zcO',j,e));b7=_m(j,Q)
 assert _S(b7,j,deadline=D9()+0.05)==G3
 b1=Az(Fi(_TMP)/CI)
 assert '"kind": "budget_deferred"'in b1
 assert '"suppress_reason": "helper_budget_deferred_for_retry"'in b1
def test_codex_pre_cutoff():
 Fr();q,r,h,u=_i(60,45,30);l=A3(q,15);a=A3(q,5);a0=Nd+'5454-4454-8454-545454545454';a1=Ci+'5454';c=_z;o=_Q(c,Cp,None,{Do:l,B4:D8},uuid=a0,csid=a1);X(o,c,'t-c1',Y('kbX','t-c1','za4',c,h),Ko(c,'t-c1',_I(),D({G:True,K:C,Ef:Eg}),u));GR(o,c,agent_uuid=a0,client_session_id=a1);J=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{a0}", "client_session_id": "{a1}"}}'
 assert QP(AE(J))
 assert QP(AT(J))
 v=f'Failed to reach server.\n{{"agent_uuid": "{a0}", "client_session_id": "{a1}"}}'
 assert QP(AE(v))
 assert QP(AT(v))
 d=PV+'slot-54';_R(d);AD(d,'o1');k=Ai(d,V);AG(k.parent);A8(k,'{}');i=_TMP/'ws54';AG(BP(i));II(BP(i)/'session-one_slot.json',Ab(d));Av(DT,AK,BH,Qd(i),BE,'one_slot',check=True)
 assert Nb(IR(d))
 assert Nb(k)
 j=Cq();f,e=_D(j,r);EV(2048);AD(j,'kfx',turn_fp='tfp-orig',last_step=3);H(e,'go',Dv(2,'x'*4096),_P(3,'ok'),*AU(4,{},'kfx',_n(),h));p=B8(_J(j,f))
 assert p.refusal_steps
 assert p.refusal_steps[0][JZ]==F
 EV()
 for M in('pytest -o addopts=--collect-only tests/',CW+'-o=addopts='+On+' '+Q4,CW+"--override-ini addopts='"+Pr+Oe+"out.py' "+Q4):
  A=_y(M,S,Lp,'2','saa')
  assert A[_l]==_f
 a2={Et:'c1',Af:'c2',Ae:_B(Jr,{K1:DH,KO:D6,'Arguments':'not JSON'})};E7(a2);b=A2;m=_Q(b,ED,r);y=Y('kbw','uaE','zat',b,u);X(m,b,'uaE',Eq(b,'uaE',Dm(),D(Z(a0,a1)),h),y,Ko(b,'uaE',{},D({G:True,K:C,Ef:Eg}),l),Y('kbY','uaE','zaK',b,a));a7=ET(m,b,'zaK')
 assert '"kind": "foreign_tainted"'in Az(Fi(_TMP)/CI)
 I=Cr(G6);X(I,'pid-54','uaa',JL({E:Ih,Ey:'call-bs54',HW:DH,Ak:D6,DX:_I(Jd)}));_,n=As(I,'pid-54')
 assert Jd not in D(n)
 assert n[LW]['call-bs54']['requested_csid_sha']==KC(Jd)
 assert M6(B0(''))=={}
 assert M6(B0(None))=={}
 assert AQ._flatten_onboard_tool_args(B0(''))=={}
 x=DQ(b,AL,B0(''))
 assert E8(Ee,x)[AO][Gq][B]==F
def test_conflicting_vendor_ids():
 from _session_lookup import load_usable_session_for_hook as CV;Fr();J,a2,o,u=_i(60,40,20);a3=A3(J,5);b=Nd+'5555-4555-8555-555555555555';d=Ci+'5555';AX(Kx,a2);l=D({Af:Kx,Et:'cf-b',_d:AL,Ck:{}})
 assert CV(_TMP,l)=={}
 assert QP(E4(V,EX(l),l))
 c=_z;r=_Q(c,Cp);X(r,c,'uU',H5(c,'uU',{B:d,HC:''},D(AJ(b,d)),o),Y('kbZ','uU','za5',c,u))
 assert Ap(r,c,sender=G1)==_L
 n=Cq();e,j=_D(n,a2);H(j,'gw');Q=Ac(n,e,B7,{_d:Co,K:b,DX:{}});E7(Q);R=Ac(n,e,B7,{_d:BZ,B:F,DX:_I('')});E7(R);m=A2;i=AG(_TMP/'unb55_ws');x,I=_G(m);H(I,'who',*BK(2,B7,{_d:Co,K:b,DX:{}},'ug1',GP(b,d),o));Am(_J(m,x),i,m,E6)
 assert QR(to._is_codex_readonly_identity_lookup(Kr,{_d:Co,K:b,DX:{}},server_hint=DH))
 k=AN;a9,f=_D(k);a0=De(k,a9);H(f,'t1',*BR(2,{Ak:'Peer'},'rn1','',status=Ez))
 assert A6(a0,k,None,G1)==_L
 H(f,4,'t2',*_E(5,'zaX','kf6',u));M=_g(a0,k,B6);Aw(M,'zaX');AD(I2,'rd1');p=Ai(I2,B6);AG(p.parent);A8(p,'{}');a1=Ai(GF,B6);A8(a1,'{}');Av(DT,AK,BH,_ST,BE,GF,check=True)
 assert not Nb(a1)
 assert Nb(p)
 assert Nb(IR(I2))
 h=B3;A=_Q(h,ED);X(A,h,'uV',H5(h,'uV',_I(d),D({G:True,Iq:True,K:b,B:d}),o),Y('kb0','uV','zaN',h,a3));v=[]
 assert QN(A,h,v)==AA
 assert DA(v)==F5('zaN')
def test_agy_transcript_permiss():
 D3();_,d,I,j,g1=_i(60,40,20,5);c0=_O();l4,h7=_G(c0);H(h7,0,'hi',*_X(1,{Cz:True},'kfe',Z(),I));chmod(h7,436);e5=Aq(c0,l4,_TMP);Am(e5,c0,Df);Am(e5,c0,Df);aa=[]
 class _BackstopProbeHandler(He.BaseHTTPRequestHandler):
  def do_POST(a):
   d=int(a.headers.get(HS,'0'));c=a.rfile.read(d).decode(FG)
   if'"onboard"'in c or'"start_session"'in c:aa.append(EX(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';a.send_response(200);a.send_header(JE,JC);a.send_header(HS,Qd(QV(b)));a.end_headers();a.wfile.write(b)
  def log_message(a,*b):return
 J=He.HTTPServer((Ix,0),_BackstopProbeHandler);o0=QH(J.serve_forever,True);o0.start()
 try:
  h8={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,Ie:Qd(_TMP/Is),IE:f'http://127.0.0.1:{J.server_address[1]}',_V:'on',Ew:HZ,Gv:Qd(_TMP/Ir)};j7=D(e5)
  for _ in range(2):
   i9=AR(JB,j7,_TMP,h8,B6,False)
   assert Na(i9)
  assert aa==[]
  f7=_O();n1,j2=_G(f7);H(j2,0,'hi');n2=AR(JB,Aq(f7,n1,_TMP),_TMP,h8,B6,False)
  assert Na(n2)
  assert QV(aa)==1
  assert aa[0].get(Ak)==PW
 finally:J.shutdown();J.server_close()
 b4=_O();_R(b4,d);j5={Af:b4,I9:_ST,_d:Cs,Ck:{E3:'s',B:T}};g7=E8(V,j5)
 assert QQ(g7)
 assert _Z(g7)
 R=BP()/'test-outcomes';R.mkdir(mode=448,parents=True,exist_ok=True);chmod(R,448);d8=R/f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";A8(d8,'partial');d5=R/'tmp99aa11bb.tmp';A8(d5,OT+'-app');d3=R/'cursor-settings.json';A8(d3,'{}');d6=R/'.cursor-custom.tmp';A8(d6,'keep');c6=Ej()-(hv+7200)
 for n5 in(d8,d5,d3,d6):utime(n5,(c6,c6))
 GJ(R,now=Ej())
 assert not Nb(d8)
 assert Nb(d5)
 assert Nb(d3)
 assert Nb(d6)
 Q=_O();d0=_Q(Q,Cp,d);X(d0,Q,'uar',Y('ka2','uar','zcC',Q,d),cwd=_TMP,ts=d);ET(d0,Q,'zcC');N(d0,Mh(I,'kq',D6,_I(T)),MK(j,'kq',{Cy:True,K:U,B:T}),Y('kK','uar','zbs',Q,g1));n8=D4(d0,Q,_L)
 assert n8==[]
 assert QR(Ar(Q)[AC])
 a=_TMP/'leg_ws'
 for d7 in(BP(),BP(a)):AG(d7);BI(d7/'session-session-1.json',D0('session-1'));l9=d7/LU;BI(l9,D0(IP))
 assert KA(a,Js).get(L)==C
 assert Gz(a,Js).get(L)==C
 assert J2(Js)==''
 for k5 in(IP,I8,OH+'+1'):
  d2=AS(k5)
  assert KA(a,d2)=={}
  assert Gz(a,d2)=={}
  assert J2(d2)==IP
 b5=_TMP/'clr_ws';AG(BP(b5));p7=Fl(b5,I3);BI(p7,D0(I3,C,F,host_session_id=I3));g8=IR(GF);AD(GF,'kQ')
 assert Nb(g8)
 assert sc.list_session_slots(b5)[0][Cm]==I2
 g4=Av(DT,AK,BH,Qd(b5),BE,GF,Ah())
 assert g4.returncode==1
 assert I3 in g4.stderr
 assert Nb(p7)
 assert not Nb(g8)
 n0={Cz:True,EJ:'',HC:D({IO:C,EJ:Hx})}
 assert QP(G4(BZ,n0,DH))
 m9={Cz:True,EJ:Hx,HC:D({IO:C,EJ:HO})};i0=G4(BZ,m9,DH)
 assert QQ(i0)
 assert i0[A5]==BZ
 j1=f'{BN}{I}{DL}{I}\n\n'+D([BJ(En())]);p6=AE(j1)
 assert QQ(p6)
 assert p6[L]==C
 assert p6[B]==F
 assert K7(An)==DD
 assert K7('mcp_unitares_governance_store_finding')==KR
 with raises(sb.InvalidCallArgumentsError):K7('mcp_other-server_sync_state')
 n=_TMP/'agy_leg_home';Eo(n);F4(n,E2,d)
 for p8 in(Ev,Fa,E2):
  f6={Et:p8,Ae:_B(An,{})};d1=D(f6)
  assert Gz(n,d1)=={}
  assert J2(d1)==E2
  assert Bd not in _T(f6,d1)
  l8,m3=GN(n,_MP,p8);H(m3,0,'go',*_E(1,'zbM','kfp',I));h9=[]
  assert JM(Aq(p8,l8,n),E2,n,h9)==Gy
  assert h9==[]
 Eo(_ST);l6={Af:b4,I9:_ST,_d:AL,Ck:{B:F,HC:D(_I(T))}};g9=E8(V,l6)
 assert QQ(g9)
 assert _Z(g9)
 j0=Ac(b4,_TMP,B7,At(DD,{B:F,HC:D(_I(T))}));AX(b4,d);E7(j0)
 assert KX({Ak:B7,Nz:{_d:DD,B:F,DX:B0(_I(T),True)}})==(True,'',False)
 i6=Az(Ai(Q,V))
 assert F not in i6
 assert T not in i6
 j9=_y('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',None,'captured stdout:\n'+Ok+O9+'inner'+Of+'diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n','1');Dn(j9,_f,Ho,'clean_pytest_summary_with_contradictory_failure_text');b2=_O();e7=MX(b2);AG(e7.parent);II(e7,{'ts':Ej()});i2=Aq(b2,_TMP/Is/IG/b2,_TMP);Am(i2,b2,Df)
 assert not Nb(e7)
 Am(i2,b2,E6);Eo(n);f5={Et:E2,Af:E2,Ae:_B(An,{})};h1=D(f5)
 assert Gz(n,h1)=={}
 assert Bd not in _T(f5,h1)
 m0=Em(n,E2,'leg-col',EI,EI,Dd,lambda*_x:{BL:A9()},host_session_id=Ev)
 assert m0[_U]==FY
 assert G7(BP(n)/'session-session_123.json')[L]==C
 Eo(_ST);e=D({Af:Kx,Et:'cf-b'})
 assert H8(e)==''
 assert Kg(e)==''
 assert Kf(e)==''
 with raises(AQ.StopHookPayloadError):LZ(e,host=V)
 AX(Kx,d);k8=QG(Kx,'cf-col',V,V,Dd,lambda*_x:{BL:A9()},Kg(e),Kf(e))
 assert k8[_U]==FY
 b9=_O();h2,l2=EW(b9,d)
 for d9 in('',None):
  l1=Ac(b9,h2,B7,At(DD,_I(d9)),'c-emp')
  assert Bd not in _T(l1)
  assert KX({Ak:B7,Nz:{_d:DD,B:F,DX:_I(d9)}})==(True,'',False)
  assert GO(Kr,{_d:DD,B:F,DX:_I(d9)},server_hint=DH)==(True,'',False)
 H(l2,0,'hi',*BK(1,B7,{_d:DD,B:F,DX:_I('')},'c-emp',{HP:True,K2:Ls},I));Hi(b9,h2,_TMP,E6)
 assert _M(b9).get(AB)is not True
 c=_O();b0=_Q(c,ED,d);p5='x'*5200;X(b0,c,'t1',Eq(c,'t1',P(),Z(),I),Al(p5,_W,I),Y('kay','t1','zcy',c,I),cwd=_TMP,ts=d);ET(b0,c,'zcy');g0=[];A8(b0,H7((D(r)for r in(*FU(c,'t1',_TMP,d),Eq(c,'t1',P(),A9(),I),Al(p5,_W,I),Y('kay','t1','zcy',c,I),Y('kfE','t1','rw5',c,j))))+Dx);chmod(b0,384)
 assert QN(b0,c,g0)==_L
 assert g0==[]
 assert QR(Ar(c)[AC])
 o=MX(Ev);j8=MX(Fa)
 assert o!=j8
 II(o,{'ts':Ej()});n3,n7=_G(Fa);H(n7,0,'p6');Am(Aq(Fa,n3,_TMP),E2,E6)
 assert Nb(o)
 o.unlink(missing_ok=True);_R(I2,d,Ab(I3));II(p7,D0(GF,C,F,host_session_id=GF));k7=Av(DT,AK,BH,Qd(b5),BE,GF,Ah())
 assert k7.returncode==1
 assert Nb(BP()/'session-review_demo.json')
 a3=AG(_TMP/'mrg_ws');a4=Ah();DC(Fg,AK,BH,Qd(a3),BE,I8,Fw,D({L:C,B:F,BM:I8,BY:2}),a4);k1=Av(Fg,AK,GH,BH,Qd(a3),BE,OH+'+1',Fw,D({L:U,B:T}),a4)
 assert k1.returncode==4
 k2=Av(Fg,AK,GH,Gj,BH,Qd(a3),BE,IP,Fw,D({Ed:1700000111}),a4)
 assert Na(k2)
 m6=Av(Fg,AK,GH,Gj,BH,Qd(a3),BE,IP,Fw,D({L:C,B:F,Ed:1700000222}),a4)
 assert Na(m6)
 m7=Av(Fg,AK,GH,Gj,BH,Qd(a3),BE,IP,Fw,D({L:U,B:T}),a4)
 assert m7.returncode==4
 i7=G7(BP()/LU)
 assert i7[BM]==I8
 assert i7[Ed]==1700000222
 g2=Cr(G6);X(g2,IP,'tc1',Y('cc1','tc1','zb6',IP,I),cwd=_TMP,ts=d);k6=D4(g2,IP,Gy)
 assert k6==[]
 i1=_TMP/'mig_home';Eo(i1);e6=BP(i1)/'session-mig_123.json';JU(e6,lambda _:{L:C,B:F,Cm:'mig_123',B4:D8,BY:2},home_path=e6)
 assert QR(QO('mig_123',Iu))
 k0=LQ(Cw(Iu))
 assert 'injectSteps'in k0
 assert G7(e6).get(BM)==Iu
 m8={Et:Iu,Ae:_B(An,{})}
 assert F in D(_T(m8))
 assert Bd not in _T({Et:'mig+123',Ae:_B(An,{})})
 Eo(_ST);e4=D({FJ:'thread-only-59'});l3=H8(e4);h6=QG(l3,'fb-ok',V,V,Dd,lambda*_x:{BL:{G:True,L:C,E1:'fb-ok',B:F,Ax:True}},Kg(e4),Kf(e4))
 assert h6[_U]=='ok'
 assert h6[L]==C
 h=_O();m=_Q(h,Ku,d);X(m,h,'uaG',*(Kd(f'cm-{i}','uaG',f'pytest tests/test_cap_{i}.py -q',h,I)for i in range(20)),cwd=_TMP,ts=d);x=to._collect_and_classify_unlocked(H0(h,m),h,state={},host=V,home=_TMP,agent_uuid=C,client_session_id=F)
 assert QQ(x)
 assert QV(x['emittable'])==20
 assert QV(x['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 h5=_O();j3=AQ._inspect_current_turn_agy_onboards_internal;Aa(AQ,L6,lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m4=E9(h5,_TMP,P(),'kb1');m5=E9(h5,_TMP,P(),'kb2')
  assert _T(m4)[EC]==EK
  assert _T(m5)[EC]==_v
 finally:Aa(AQ,L6,j3)
 j4=to._recompute_prefix_shas_for_rewinds(H0(h,m),slot=h,host=V,home=_TMP,offsets={x[Jz][BU]},deadline=D9()-1.0)
 assert QV(j4.get(x[Jz][BU],''))==32
 assert Ap(m,h,deadline=D9()+0.05)==G3
 o2={**x[Jz],Hs:''};A8(m,H7((D(r)for r in(*FU(h,'uaG',_TMP,d),Y('kd6','uaG','zcf',h,I))))+Dx);chmod(m,384);o1,_=Ct(Qd(m),h,{**o2,BU:m.stat().st_size},True,_TMP);BQ(o1,'zcf');f8=KW();d4=f8/'test-ledger-notes.json';A8(d4,'{}');utime(d4,(c6,c6));LF(f8,now=Ej())
 assert Nb(d4)
 b=_O();c1,j6=EW(b,d)
 for b3 in('',None):
  l7=Ac(b,c1,DG,B0(_I(b3),True),'c-kwb')
  assert Bd not in _T(l7)
  assert Gt(b)==[]
  e2={Af:b,I9:_ST,DY:f'tu-{b3}',_d:DF+IV,Ck:B0(_I(b3),True)}
  assert QP(E8(V,e2))
  n6=EB([Qd(ROOT/Dr/_q),FD,V],env=Ah(_TMP,PWD=_ST),cwd=_ST,inp=D(e2),timeout=10,check=False)
  assert Na(n6)
  n4={**e2,D7:_n()}
  assert MI(_TMP,D(n4),host=V)==_f
  assert KX({Ak:DG,Nz:B0(_I(b3),True)})==(True,'',False)
  assert GO(IV,B0(_I(b3),True),server_hint=DH)==(True,'',False)
 H(j6,0,'go',*BK(1,DG,B0(_I(''),True),'c-kwb',_n(),I));Hi(b,c1,_TMP,E6)
 assert _M(b).get(AB)is not True
 b6=_O();e0,i8=_G(b6);e3=Ep({G:True,K:U,Ga:True,B:None},Z());H(i8,0,'mint',*_X(1,P(),'kbj',e3,I));e1=B8(Aq(b6,e0,_TMP))
 assert QR(e1.has_contradictory_onboard)
 assert QR(e1.corrupt_or_gapped)
 assert e1.failed_attempts==[]
 Hi(b6,e0,_TMP,Df);JN(b6,e0,P(),'kaQ');g6=_TMP/'comp_notice_home';Eo(g6);g5=BP(g6)/'session-comp_1.json';JU(g5,lambda _:{L:C,B:F,Cm:MW,B4:D8,BY:2},home_path=g5)
 assert QR(QO(MW,'comp.1'))
 assert QR(QO(MW,'comp+1'))
 assert QS(LE('comp.1',MW,C))
 assert LQ(Cw('comp.1'))=={}
 Eo(_ST)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]'in Az(_TMP/Ir)
 for k3,k4 in((BW,B0(_I(None))),(A7,{Cz:True,HC:_I(None)})):
  l0=E4(V,{Af:b,I9:_ST,_d:k3,Ck:k4},AS(b))
  assert MO(l0)
 MN(b,c1,EG,B0(_I(None),True));JN(b,c1,{Cz:True,HC:D(_I(None))});n9={Af:b,E1:'sub-agent-1',I9:_ST,_d:Cs,Ck:{E3:'ok',B:T}}
 assert QP(E8(V,n9))
 i3={Af:b,I9:_ST,DY:'kz',_d:DZ,Ck:At(C8)};EB([Qd(ROOT/Dr/_q),FD,Ee],env=Ah(_TMP,PWD=_ST),cwd=_ST,inp=D(i3),timeout=10,check=True)
 assert MI(_TMP,D({**i3,D7:_n()}),host=Ee)==_f
 f=_O();f3,f2=EW(f,d);H(f2,0,'pak',*_E(1,'zbl','kdM',I));Fq(f3,f,'zbl');N(f2,*_X(3,Dm(),'kdN',e3,j),*_E(5,'zP','kf7',g1));b8=[]
 assert ES(f3,f,posts=b8)==_L
 assert b8==[]
 assert QR(Mj(f)[AC])
 g3=DP(f,MS,d);X(g3,f,'tch',Eq(f,'tch',Dm(),e3,I),Y('kaz','tch','zaB',f,j),cwd=_TMP,ts=d)
 assert QN(g3,f,b8)==_L
 assert b8==[]
 assert QR(Ar(f)[AC])
 k=_O();p9,b7=EW(k,d);br=[DJ(0,'two'),Cu(1,_B(Ad,Du(O('zb3')),'kfM'),_B(Ad,Du(O('zb4')),'rc-2')),Cv(2,I)];N(b7,*br,_P(3,'',None,Ez));o4=Fq(p9,k,'zb3');f4=b7.with_name('transcript.rot.jsonl');N(f4,*br,_P(3,'',None,Ez));FQ(f4,b7)
 assert ES(p9,k)==_L
 Ay(b7,H7((D(r)for r in(*br,Cv(3,j))))+Dx);o3=Fq(p9,k,'zb4');i4=AG(_TMP/'pop_home');Eo(i4);i5=AG(BP(i4))
 for l5 in range(1100):A8(i5/f'session-pad-{l5:04d}.json','{}')
 f9=i5/'session-pop_1.json';JU(f9,lambda _:{L:C,B:F,Cm:'pop_1',B4:D8,BY:2},home_path=f9)
 assert QR(QO('pop_1','pop.1'))
 assert QR(LE('pop.1','pop_1',C))
 Eo(_ST)
def test_agy_pretool_receipts():
 c=_TMP;a3=_MP;Fr(c,a3);_,l,d,h,a5=_i(60,45,25,10);m=_O();a0=c/Is/IG/m;MP(m,a0,P(),'kcG');JN(m,a0,P(),'kcH');a2=Fs(m,a0,{B:T,_o:'ok'},'kcI');F6(a2);Am(Aq(m,a0,c),c,m,Df);k=_O();AX(c,k,l);a1=AH(k,'kA',A7,{Cz:True,EJ:Hx,IO:C},AI(A9()));QT(a1,c,Ah(c,PWD=Qd(c)));a4=QU(a1,c,Ah(c,PWD=Qd(c),UNITARES_HOOK_DEBUG='1'))
 assert a4.stdout==''
 assert 'subagent_onboard_not_cached'in Az(BP(c)/'hook-skips.log')
 assert EU(c,k)[L]==C
 assert QP(GV(k,c,Cs,{E3:'s',B:T}))
 assert QP(GV(k,c,AL,{_o:'s',B:T}))
 assert QP(GV(k,c,DZ,At(KR,{E3:'s',B:T})))
 assert QP(GV(k,c,BW,_I(T)))
 IM(V,k,c,AL,{B:T,K:C});IM(V,k,c,AL,{B:T,FI:'tok-bad'});IM(V,k,c,A7,_I(T));IM(V,k,c,Cs,{E3:'s',B:'c-r'})
 assert Au(AS(k),T)==U
 DC(DT,AK,BH,Qd(c),BE,k,Ah(c))
 assert QP(Au(AS(k),T))
 DC(Fg,AK,BH,Qd(c),BE,k,Fw,D(D0(k,extra=Ab(k))),Ah(c));IM(V,k,c,Cs,{E3:'s',B:T})
def test_agy_pretool_receipts_2():
 c=_TMP;m=_MP;Fr(c,m);_,l,d,h,k5=_i(60,45,25,10);import identity_sidecar as cx;h2=Ep(Z(),_I(T))
 assert Hc(D(h2))==(None,True)
 assert QP(AT(D(h2)))
 d6=_O();m2=ER(c,d6,Cp,l);X(m2,d6,'uas',Eq(d6,'uas',Dm(),h2,d),Y('ker','uas','zbt',d6,h),cwd=c,ts=l);GR(m2,d6,c)
 assert QR(Ar(c,d6)[AC])
 e5=_O();k6=ER(c,e5,ED,l);X(k6,e5,'uat',KZ(d,{E:'custom_'+OY,Ey:'kff',Ak:Cx,'input':D(_I(T))}),Al('p'*(lX+4096),_W,d),KZ(h,{E:'custom_'+OY+'_output',Ey:'kff',Ha:D({Cy:True,K:U,B:T})}),Y('kes','uat','zbu',e5,k5),cwd=c,ts=l);GR(k6,e5,c);j3=Ar(c,e5)
 assert QR(j3[AC])
 assert j3[LW]=={}
 c9=_O();x=ER(c,c9,G6,l);X(x,c9,'uau',Y('ket','uau','zcg',c9,d),cwd=c,ts=l);j5=to._recompute_prefix_shas_for_rewinds;D2(m,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{x.stat().st_size}' for o in offsets if o>0})
 try:
  assert Ap(x,c9,c,sender=bds)==BT
 finally:D2(m,to,HH,j5)
 assert Ar(c,c9)[Hs].startswith('partial:0::')
 N(x,_e('uaw',h),Y('keu','uaw','zch',c9,k5));p6=ET(x,c9,c,'zcg','zch')
 assert QV(Ar(c,c9)[Hs])==32
 memo_reads=0;ai=to._read_range
 def _counting_rr(a,b,c):nonlocal memo_reads;memo_reads+=1;return ai(a,b,c)
 D2(m,to,'_read_range',_counting_rr)
 try:
  IK(m,HZ)
  assert Ap(x,c9,c)==EF
  o8=memo_reads;memo_reads=0
  assert Ap(x,c9,c)==EF
  assert memo_reads<=3
  assert o8<=4
 finally:D2(m,to,'_read_range',ai);IK(m,'on')
 assert to._PREFIX_SHA_MEMO=={}
 d7=c/'big65m.bin';o0=b'a'*1048576
 with d7.open('wb')as o6:
  for p0 in range(65):o6.write(b'M'*1048576 if p0==32 else o0)
 chmod(d7,384)
 try:
  l8=LM(Qd(d7),d7.stat().st_size)
  with d7.open('r+b')as j0:j0.seek((1<<25)+123);j0.write(b'Z')
  k2=LM(Qd(d7),d7.stat().st_size)
  assert QV(l8)==32
  assert QV(k2)==32
  assert l8!=k2
 finally:d7.unlink(missing_ok=True)
 e7=_O();h7,e8=FT(c,m,e7,None,Ab(e7));b7=AP;H(e8,0,'p9',A4(1,O('zbN')),_P(2,b7));Fq(h7,e7,c,'zbN');H(e8,3,'p9',A4(4,O('zbN')),_P(5,b7));Fq(h7,e7,c,'zbN');l5=e8.with_name('transcript.nid.rot');Ay(l5,Az(e8));FQ(l5,e8)
 assert ES(h7,e7,c)==_L
 e9=_O();l6,f4=FT(c,m,e9,None,Ab(e9));H(f4,0,'p',A4(1,O('zcq'),'kc9'),_P(2,b7));_,o7=Aj(l6,e9);Ay(f4,H7((D(r)for r in(DJ(0,'p'),A4(1,O('zci'),'kc9'),_P(2,b7))))+Dx);p3,_=Aj(l6,e9,{Fe:f4.stat().st_ino,Fd:f4.stat().st_dev,BU:1,E0:o7[E0]});BQ(p3,'zci')
 for n1 in({Fx:True,BL:A9()},En(U,T),{**En(U,T),_h:True},Ep({K:U,Ax:True},{B:T,Ax:True})):
  assert QP(Fz(n1))
 h1=_O();j=Ah(c,PWD=Qd(c));m9=AH(h1,'kag',A7,D5(None),AI(A9()));Bb(m9,c,j)
 for n5 in(BW,Cx):QU({Af:h1,_d:n5,Ck:_I(T),D7:AI(AJ(U,T))},c,j)
 assert not Nb(Fl(c,h1))
 cs=_O();DC(Fg,AK,BH,Qd(c),BE,cs,Fw,D(D0(cs,host_session_id=cs,last_checkin_ts=1000000000)),j);DC(HU,BH,Qd(c),BE,cs,HR,'a.py',j);n3=AH(cs,'kaR',A7,D5(),AI(A9()));Bb(n3,c,j);k3=DQ(cs,AL,B0({B:T,_o:'sub'},True),'kR');QT(k3,c,j);AR(EL,{**k3,D7:AI({G:True})},c,j)
 assert HB(c,cs,j)[Fc]==1
 assert EU(c,cs)[Ed]==1000000000
 DC(Fg,AK,BH,Qd(c),BE,'s.1',Fw,D(D0('s.1',host_session_id='s.1')),j)
 assert Av(Fg,AK,BH,Qd(c),BE,'s+1',Fw,D(D0('s+1',U,T,**Ab('s+1'))),j).returncode==4
 assert EU(c,'s.1')[L]==C
 ps=_O();b4=ER(c,ps,Ku,l);X(b4,ps,Kn,Eq(ps,Kn,P(),Z(),d),Y('cp3',Kn,'zcP',ps,h),cwd=c,ts=l);D2(m,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{b4.stat().st_size}' for o in offsets if o>0})
 try:
  assert Ap(b4,ps,c,sender=bds)==BT
 finally:D2(m,to,HH,j5)
 Ay(b4,H7((D(r)for r in(*FU(ps,Kn,c,l),Eq(ps,Kn,P(),A9(),d),Y('cp3',Kn,'zcP',ps,h))))+Dx);GR(b4,ps,c)
 assert QR(Ar(c,ps)[AC])
 d9=_O();h5=ER(c,d9,MS,l);X(h5,d9,'tdo',Y('cdo','tdo','zcl',d9,d),cwd=c,ts=l);IK(m,HZ)
 assert Ap(h5,d9,c,deadline=D9()-1.0)==EF
 assert GK(Ai(c,d9,V)).is_file()
 IK(m,'on');GR(h5,d9,c);f0=_O();n9,n7=GN(c,m,f0);m7=f'{BN}{d}{DL}{d}\n\n{G0}{n9}/.system_generated/steps/2/output.txt.';H(n7,0,'sp',*_X(1,P(),'kcJ',m7,d));l7=B8(Aq(f0,n9,c))
 assert QR(l7.corrupt_or_gapped)
 assert l7.failed_attempts==[]
 MP(f0,n9,P(),'kcJ');JN(f0,n9,P(),'kcK')
 assert Fz({**A9(),_h:False})==(T,U)
 for b6 in({**A9(),HL:True},{**A9(),'rebound':False},{**A9(),_U:HP},{**A9(),_5:{'code':'x'}},{**A9(),Ly:{LV:'x'}},{**A9(),_h:True}):
  assert QP(Fz(b6))
 for o2 in('pytest /tmp/test_scratch.py -q',CW+'/private/tmp/sub/test_s'+Of+'x',CW+Pa+'test_s.py',CW+'--rootdir=/tmp '+Oe+'a.py',CW+'--confcutdir /private/tmp '+Oe+'a.py',CW+QF+' '+Oe+'a.py',CW+'-o testpaths=/tmp',Pk+'="--rootdir=/tmp" '+CT,CW+'-- '+PF,CW+'../..'+PF):
  assert FV(o2,c,M1,slot='sQ')[_l]==_f
 for k4 in({FI:'tok-sub',_o:'s'},{K:U,_o:'s'},{E1:'sub-label',_o:'s'},B0({FI:'tok-sub',_o:'s'},True)):j1={Af:cs,E1:'sub-h',DY:f'tu-r64-{hash(Qd(k4)) & 65535}',_d:AL,Ck:k4};QT(j1,c,j);AR(EL,{**j1,D7:AI({G:True,K:U})},c,j)
 assert HB(c,cs,j)[Fc]==1
 assert EU(c,cs)[Ed]==1000000000
 d0=_O();f3=ER(c,d0,'h'+Oh,l);X(f3,d0,'tmm',H5(d0,'tmm',_I(),AJ(U,T),d),Y('cmm','tmm','zcm',d0,h),cwd=S,ts=l);GR(f3,d0,c)
 assert QR(Ar(c,d0)[AC])
 i7=_O();m3,m5=FT(c,m,i7,l,Ab(i7));H(m5,0,'mm',*BK(1,IT,_I(),'ab1',D(AJ(U,T)),d),*_E(3,'zcr','ab2',h))
 assert ES(m3,i7,c)==_L
 assert QR(G7(Ai(c,i7,B6))[AC])
 c8=_O();k1=ER(c,c8,'i'+Oh,l,Ab(c8))
 assert QR(EO(c8,T,U))
 X(k1,c8,'tsh',GS(c8,'tsh',_I(T),{**En(U,T),EY:CJ},d),H5(c8,'tsh',_I(T),AJ(U,T),d),Y('csh','tsh','zcE',c8,h),cwd=S,ts=l)
 assert DA(Fn(k1,c8,c))==[BX('zcE')]
 f1=J0(IC(c8,home=c))
 assert f1.is_file()
 p2=f1.stat().st_ino;DC(DT,AK,BH,Qd(c),BE,c8,j)
 assert sl.load_subagent_proof_csid_shas(c8,home=c)==set()
 assert f1.is_file()
 assert f1.stat().st_ino==p2
 a1=_O();c7=ER(c,a1,'j'+Oh,l);D2(m,to,Ia,4096)
 try:
  X(c7,a1,'tb1',*(Al('p'*3500)for _ in range(5)),Y('cb1','tb1','zcS',a1,d),cwd=S,ts=l)
  assert DA(Fn(c7,a1,c))==[BX('zcS')]
  o4=Ar(c,a1)
  assert QV(o4[Jl])>=4
  N(c7,_e('tb2',h),Y('cb2','tb2','zcT',a1,h))
  assert Ap(c7,a1,c,deadline=D9()-1.0)==G3
  o5=Ar(c,a1)
  assert o5.get(GX)==1
  assert Ap(c7,a1,c,deadline=D9()-1.0)==G3
  assert Ar(c,a1).get(GX)==2
  assert DA(Fn(c7,a1,c))==[BX('zcT')]
  assert GX not in Ar(c,a1)
  N(c7,_e('tb3',h),*(Al('q'*3500)for _ in range(18)),Y('cb3','tb3','zcU',a1,h))
  assert DA(Fn(c7,a1,c))==[BX('zcU')]
  N(c7,_e('tb4',h),Y('cb4','tb4','zcV',a1,h))
  for _ in range(18):
   assert Ap(c7,a1,c,deadline=D9()-1.0)==G3
  assert Ar(c,a1).get(GX)==18
  with c7.open('r+b')as k8:k8.seek(68000);k8.write(b'Z')
  with c7.open('rb')as k0:
   p5=os.fstat(k0.fileno());d3=Ar(c,a1)
   assert to._verify_cursor_prefix(k0.fileno(),p5,d3[BU],d3[Hs],prev_blocks_raw=d3.get(Jl),next_block_raw=d3.get(GX,0),prev_head_sha=Qd(d3.get('prefix_verify_head_sha')or''),prev_dirty_raw=d3.get('prefix_verify_dirty_before',0),prev_mtime_ns=d3.get('prefix_verify_mtime_ns'),prev_ctime_ns=d3.get('prefix_verify_ctime_ns'),prev_fsize=d3.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:D2(m,to,Ia,1<<26)
 for tc in(NX+' -- '+On,NX+Pn+On+' '+Q4,NX+' -- --rootdir=/tmp',NX+' -- '+QF,NX+' -- '+Pr+Oe+'r.py',NX+' -- '+Pj+' '+Os,CW+'-- '+Pj+' '+Os):
  assert FV(tc,c,S,Cn,'2','sZ')[_l]==_f
 assert FV(NX+' -- -k a -m b',c,S,G9,apply_ledger=False)['_scope_keys']!=FV(NX+' -- -k b -m a',c,S,G9,apply_ledger=False)['_scope_keys']
 for i5 in({G:True,K:U,B:T,Cl:DI,Ax:False,EY:{G5:False,Eh:F1}},{G:True,K:U,B:T,Ax:True,_h:True}):
  assert Hc(D(i5))==(None,True)
  assert QP(AT(D(i5)))
 l0=DQ(cs,AL,{_o:'ok'},'kS');QT(l0,c,j);AR(EL,{**l0,D7:{BL:AI({G:True,K:U,B:T})}},c,j)
 assert HB(c,cs,j)[Fc]==1
 f2='sample.123';DC(Fg,AK,BH,Qd(c),BE,f2,Fw,D(D0(f2)),j);l1=DQ(f2,Cx,_I(T),'kB');QT(l1,c,j);QU({**l1,D7:AI(AJ(C,T))},c,j)
 assert EU(c,'sample_123')[B]==T
 assert EU(c,'sample_123')[BM]==f2
 DC(Fg,AK,BH,Qd(c),BE,MT,Fw,D(D0(MT)),j)
 assert Av(Fg,AK,BH,Qd(c),BE,MT,Fw,D(D0(MT,U,T,**Ab('sample.1'))),j).returncode==4
 for h9 in(B,FI,K,E1):
  DC(HU,BH,Qd(c),BE,cs,HR,'n.py',j);l4=DQ(cs,AL,{_o:'ok',h9:None if h9==E1 else ''},f'tu-null-{h9}');QT(l4,c,j);AR(EL,{**l4,D7:AI({G:True})},c,j)
  assert HB(c,cs,j)[Fc]==0
 p1,o9=FT(c,m,_O(KM),l,Ab(_O(KM)));H(o9,0,'im',*BR(1,{Dl:True,B:F},'im1',D(En(C,T)),d));Hi(_O(KM),p1,c,Df);m0=_O('cccccccc');j4=OA+'cccccccc-333';d2=_O();l9=ER(c,d2,'k'+Oh,l,Ab(d2))
 assert EO(d2,T,U)
 assert EO(d2,j4,m0)
 X(l9,d2,'tsc',H5(d2,'tsc',_I(T),AJ(m0,j4),d),Y('csc','tsc','zcn',d2,h),cwd=S,ts=l);GR(l9,d2,c)
 assert QR(Ar(c,d2)[AC])
 h6=_O();n4,m8=FT(c,m,h6,l,Ab(h6));H(m8,0,'ec',A4(1,O('zcs'),'ec1'),{**Cv(2,d,DE,code=1),FL:0})
 assert ES(n4,h6,c)==_L
 a5=_O();e0=ER(c,a5,'l'+Oh,l);D2(m,to,Ia,4096)
 try:
  X(e0,a5,'tg1',*(Al('g'*3500)for _ in range(5)),Y('cg1','tg1','gr1',a5,d),cwd=S,ts=l)
  assert DA(Fn(e0,a5,c))==[BX('gr1')]
  h8=QV(Ar(c,a5)[Jl])
  for e6 in range(h8):
   N(e0,_e(f'tg-{e6}',h),Y(f'cg-{e6}',f'tg-{e6}',f'gr_a{e6}',a5,h));p4=Ap(e0,a5,c,deadline=D9()-1.0)
   assert p4==(G3 if e6<h8-1 else _L)
  assert GX not in Ar(c,a5)
  assert QV(Fn(e0,a5,c))==h8
  F4(c,a5,h,U,T)
  assert H1(H0(a5,e0),a5,V,c,None,U,T,deadline=D9()-1.0)==G3
  j7=Ar(c,a5)
  assert j7[MB]==[]
  assert QR(j7['awaiting_post_rebind_turn'])
  b6=_O();d4=ER(c,b6,'m'+Oh,l);n2=D(Eq(b6,'uax',P(),D(A9()),d))+Dx;X(d4,b6,'uax',*(Al('m'*4000)for _ in range(17)),Al('x'*700),Al('n'*12000),Y('kf8','uax','zcG',b6,d),cwd=S,ts=l)
  assert DA(Fn(d4,b6,c))==[BX('zcG')]
  N(d4,_e('uah',h))
  for _ in range(18):
   assert Ap(d4,b6,c,deadline=D9()-1.0)==G3
  e2=d4.read_bytes();g6=n2.encode(FG);i3=e2.find(b'xxxxxxxxxx',65536);e1=e2.rfind(b'\n',0,i3)+1;e3=e2.find(b'\n',i3)+1
  assert 65536<=e1
  assert e3<=73728
  assert e3-e1>QV(g6)+20
  i2=g6[:-1]+b' '*(e3-e1-QV(g6))+b'\n'
  assert QV(i2)==e3-e1
  d4.write_bytes(e2[:e1]+i2+e2[e3:]);N(d4,_e('uay',h),Y('kfg','uay','zbL',b6,h))
  while Ar(c,b6).get(GX,0)>0:
   assert Ap(d4,b6,c,deadline=D9()-1.0)in(G3,_L)
  assert Fn(d4,b6,c,_L)==[]
  assert QR(Ar(c,b6)[AC])
 finally:D2(m,to,Ia,1<<26)
 DC(Fg,AK,BH,Qd(c),BE,Mc,Fw,D(D0(NP,host_session_id=Mc)),j);ad=[]
 for n0 in(False,True):
  m6=ID(server_url=Dd,agent_name='x',model_type=V,workspace=c,slot='alpha+1',force_new=n0,post_json=lambda*_a:(ad.append(1),{BL:A9()})[1])
  assert m6[_U]==FY
  assert ad==[]
 assert EU(c,NP)[L]==C
 assert EU(c,NP)[BM]==Mc
 d0=_O();l2,f3=GN(c,m,d0);H(f3,0,'m',*_X(1,P(),'mc1',D({G:True,L:U,Ax:True}),d));l3=B8(_J(d0,l2))
 assert QR(l3.corrupt_or_gapped)
 assert l3.failed_attempts==[]
 Hi(d0,l2,c,Df);DC(HU,BH,Qd(c),BE,cs,HR,'arr.py',j);i1=DQ(cs,AL,{_o:'ok'},'kC');QT(i1,c,j);AR(EL,{**i1,D7:D([{E:AV,AV:D({G:True,K:U})}])},c,j)
 assert HB(c,cs,j)[Fc]==1
 for m4 in('pytest @args.txt',NX+' -- @args.txt',CW+'-- @args.txt',CW+'-k @args.txt '+Oe+'ok.py',CW+Q4+' --cov-fail-under=85; > '+PA,'> '+PA+'; '+Nh+'ok.py'):
  assert FV(m4,c)[_l]==_f
 d1='sidecar.r68';DC(Fg,AK,BH,Qd(c),BE,d1,Fw,D(D0(Ij,host_session_id=d1,bound_at=l,cache_bound_at=l)),j);p9=cx.IdentitySidecar(server_url=Dd,workspace=c,agent_name='sc-ag',model_type=V,default_slot=d1)
 assert p9.update_cache_from_identity_response(d1,{G:True,L:C,B:F})==Bl
 g5=EU(c,Ij)
 assert g5[BM]==d1
 assert g5[FA]==l
 assert g5[Do]==l
 assert p9.update_cache_from_identity_response(d1,{G:True,L:C,B:T})==Bl
 g2=EU(c,Ij)
 assert g2[BM]==d1
 assert g2[B]==T
 assert g2[FA]!=l
 DC(HU,BH,Qd(c),BE,cs,HR,'u_own.py',j);m1=DQ(cs,AL,{K:C,_o:'ok'},'ks');QT(m1,c,j);AR(EL,{**m1,D7:AI({G:True})},c,j)
 assert HB(c,cs,j)[Fc]==0
 DC(HU,BH,Qd(c),BE,cs,HR,'u_sub.py',j);d6={Af:cs,E1:'sub-own',DY:'ke',_d:AL,Ck:{K:C,_o:'sub'}};QT(d6,c,j);AR(EL,{**d6,D7:AI({G:True})},c,j)
 assert HB(c,cs,j)[Fc]==1
 i0={B:F,BL:A9()}
 assert QP(Fz(i0))
 assert Hc(D(i0))==(None,True)
 i6=Ep({K:U,Ax:False},A9())
 assert Hc(D(i6))==(None,True)
 assert QP(AT(D(i6)))
 g7=_O();k7,o3=FT(c,m,g7,l,Ab(g7));H(o3,0,'u',A4(1,O('zcH'),'ns1'),_P(2,'Command exited with code 0.\n1 pass'+Ne),A4(3,O('zbY'),'bs1'),_P(4,f'{G0}{k7}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\n{BC}1 passed in 0.1s\n'))
 assert ES(k7,g7,c)==_L
 e4=_O();g9,j6=FT(c,m,e4,l,Ab(e4));H(j6,0,'pt',*_X(1,P(),'kdO',D(Z()),d))
 assert ES(g9,e4,c)==_L
 assert ES(g9,e4,c)==_L
 N(j6,A4(3,O('z7'),'kda'),_P(4,f'Completed At: {h}\n{BC}1 passed in 0.1s\n'))
 assert DA(Fo(g9,e4,c))==[BX('z7')]
 p8=_O();j8,j9=FT(c,m,p8,None,Ab(p8));H(j9,0,N2,A4(1,O('zb2'),'kcx'),_P(2,AP))
 assert DA(Fo(j8,p8,c))==[BX('zb2')]
 H(j9,3,N2,A4(4,O('zb2'),'kcx'),_P(5,AP))
 assert DA(Fo(j8,p8,c))==[BX('zb2')]
 assert p9.update_cache_from_identity_response(d1,{G:True,L:C,B:['bad']})==JQ
 assert p9.update_cache_from_identity_response(d1,{G:True,L:C,B:'   '})==Bl
 assert EU(c,Ij)[B]==T
 for g4 in({Ax:False,_h:True,BL:A9()},{Cl:_h,BL:A9()}):
  assert QP(Fz(g4))
  assert Hc(D(g4))==(None,True)
  assert QP(AT(D(g4)))
 DV(m,Dy);i4=c/'xdg69';IL(m,If,Qd(i4));g3=i4/KI/Gi;i9=c/CD/Mu/Gi;AG(g3.parent);AG(i9.parent);Ay(g3,CZ+'\n');Ay(i9,CZ+PR+'\n')
 assert Ff(c)==''
 Ay(g3,'OTHER_KEY=1\n')
 assert Ff(c)==PR
 IL(m,Dy,GG);d8=_O();n8,o1=FT(c,m,d8,l,Ab(d8));AD(d8,'kbx',last_step=1);H(o1,0,'rb',Cu(1,_B(IT,_I()),_B(An,{_o:'x'},'kbx')),_P(2,D({G:True,L:C,Cy:True}),d),_P(3,D(_n()),h));Hi(d8,n8,c,'committed')
 assert QR(EU(c,d8).get(AB))
 assert EU(c,d8).get(Dz)==Ea
 for g8 in(B6,Ee,V):
  j2=B7 if g8==B6 else DZ;p7=JG(g8,cs,c,j2,{_d:GI,E1:NQ,DX:{Gw:JR,E1:KP}})
  assert QP(p7)or p7.get(EC)!=_v
  assert not isinstance(p7,dict)or p7.get(AO,{}).get(BB)!=_v
  i8=JG(g8,cs,c,j2,{_d:Mv,E1:NQ,DX:{Gw:'search',E1:KP}})
  assert QP(i8)or i8.get(EC)!=_v
  assert not isinstance(i8,dict)or i8.get(AO,{}).get(BB)!=_v
 n6=GV(cs,c,DZ,{_d:DD,E1:NQ,DX:{_o:'x',E1:KP}})
 assert _Z(n6)
def test_agy_pretool_receipts_3():
 c=_TMP;b5=_MP;Fr(c,b5);_,l,d,h,b7=_i(60,45,25,10);a2=_O();a6=AS(a2)
 for b1 in range(64):
  assert EO(a2,f'csid-sub-{b1}',_O(f'{b1:08x}'))
 b3=IC(a2,home=c);a8=EX(Az(b3))
 for b4 in a8['entries'].values():b4['ts']-=3600.0
 Ay(b3,D(a8)+Dx)
 assert Au(a6,Nm+'0')==_O(f'{0:08x}')
 assert EO(a2,Nm+'64',_O(f'{64:08x}'))
 assert Au(a6,Nm+'0')==_O(f'{0:08x}')
 assert QP(Au(a6,Nm+'1'))
 b0=_O()
 assert EO(b0,'csid-old',U)
 a0=IC(b0,home=c);b2=J0(a0);a3=Ej()-90000.0;a9=EX(Az(a0))
 for b6 in a9['entries'].values():b6['ts']=a3
 Ay(a0,D(a9)+Dx);utime(a0,(a3,a3));utime(b2,(a3,a3))
 assert EO(a2,Nm+'65',_O(f'{65:08x}'))
 assert not Nb(a0)
 assert Nb(b2)
 m=Ai(c,'r69-lck-keep',V);a7=Gs(m);AG(m.parent);Ay(m,'{}');Ay(a7,'');a4=Ej()-(hv+3600.0);utime(m,(a4,a4));utime(a7,(a4,a4));GJ(m.parent)
 assert not Nb(m)
 assert Nb(a7)
def test_live_slot_subagent():
 B9();c9,b,l,c8,d2=_i(60,45,30,15);M=Ah();import fcntl as I
 assert Fz({Ag:[BJ({G:True,K:U,B:T,Ax:True,HF:Lj})]})==(T,U)
 for a2,(b0,b5)in enumerate([(IF,True),(Lm,True),(EH,False),(HO,False),(None,False)]):
  a1=W(f'r70-mint-{a2}');_R(a1,b);c7=_O(f'f700000{a2}');a5=f'agent-r70-{a2}';c5=P(C)if QP(b0) else P(C,b0);a9={Af:a1,DY:f'tu-r70-{a2}',_d:A7,Ck:c5,D7:{Ag:[BJ({G:True,K:c7,B:a5,Ax:True,HF:Lj})]}}
  assert Na(QT(a9,_TMP,M,V,False))
  assert Na(QU(a9,_TMP,M,V,False))
  assert _M(a1)[L]==C
  assert _M(a1)[B]==F
  c2=GV(a1,Cs,{B:a5,E3:'ok'})
  assert QP(c2)
  c6=sl.load_subagent_proof_csid_map(a1,home=_TMP)
  assert(KC(a5)in c6)==b5
 b2=_z
 for b8,b3 in enumerate([{F9:{G:True,L:C,B:F,Ax:True},Ag:[BJ({G:True,L:C,B:T,Ax:True})]},{Ag:[BJ({G:True,L:C,B:F,Ax:True}),BJ({G:False,FO:'boom'})]}]):
  b9={Af:b2,DY:f'tu-mr-{b8}',_d:A7,Ck:P(),D7:b3};Bb(b9,_TMP,M,V,False)
  assert not Nb(Ao(b2))
 a3=Cq();_R(a3,b);b7=AH(a3,'kT',Cx,{B:F},{Ag:[BJ({G:True,Cy:True,L:C,B:T})]});Bb(b7,_TMP,M,V,False)
 assert _M(a3)[B]==F
 m=A2;_R(m,b)
 assert EO(m,T,U)
 c0=IC(m,home=_TMP);a4=iG(Qd(J0(c0)),hT|h0,384)
 try:
  I.flock(a4,I.LOCK_EX|I.LOCK_NB)
  assert QP(Au(AS(m),T))
  b4=Av(DT,AK,BH,_ST,BE,m,M)
  assert b4.returncode==1
 finally:I.flock(a4,I.LOCK_UN);hP(a4)
 c3=Av(DT,AK,BH,_ST,BE,m,M)
 assert Na(c3)
 assert QP(Au(AS(m),T))
 a0=AN;b1,c4=EW(a0,b);Iy(a0,call_id='kL',tool=DD,csid=F);H(c4,'turn',*AU(2,{},'kL',_n(),l),*_E(4,'zbH','ker',c8))
 assert FB(_J(a0,b1),a0)!=FR
 assert _M(a0).get(AB)is not True
 b6=Fo(b1,a0);Aw(b6,'zbH');a6=LJ+'verbose log line\n'*1400+LI
 for c1 in('0','1'):
  cs=_y(O('amb'),S,a6,c1,'s6')
  assert cs[Dc]==Ho
  assert cs[_l]==_f
 a7=_Q(W(Il),Cp,b);N(a7,*FU(W(Il),'uaf'),Y('kev','uaf','zb7',W(Il),l,a6));a8=[]
 assert QN(a7,W(Il),a8)==E5
 assert a8==[]
def test_live_slot_subagent_2():
 B9();c6,b,l,b7,a9=_i(60,45,30,15);M=Ah();import fcntl as I;b0=B3;c2,b4=_D(b0,b);a6=b4.parent.parent/FN/'99'/FK;AG(a6.parent);Ay(a6,BC+(LJ+'pad line\n'*6000+LI));b8=f'{BN}{a9}{DL}{a9}\n{G0}{a6}.\n{BC}1 passed in 0.10s\n';H(b4,'go',A4(2,O('zct'),'kga'),_P(3,b8,a9));b1=[]
 assert ES(c2,b0,posts=b1)==E5
 assert b1==[]
 a0=f'agent-{C[:12]}-keyedtag234567892345'
 for m,a7 in enumerate(['agent:/thread-r71',f'agent-{C[:12]}']):
  a1=W(f'r71-id-canon-{m}');a4={G:True,L:C,B:a0,_h:True,Hu:PS+'_'+OF+'_scoped',EY:CJ};c1={Af:a1,DY:f'tu-r71-k-{m}',_d:BW,Ck:{B:a7,Dl:True},D7:{Ag:[BJ(a4)]}};Bb(c1,_TMP,M,V,False)
  assert _M(a1)[B]==a0
  b6=ER(_TMP,a1,f'r71_kc_{m}.jsonl',b,csid=a0);N(b6,*FU(a1,'tk'),B2('ik',BW,{B:a7,Dl:True}),B1('ik',a4,l),Y('pk','tk',f'k_cdx_{m}',a1,b7));Aw(D4(b6,a1,client_session_id=a0),f'k_cdx_{m}');a2=_O(f'e710000{m}');b5,c5=_G(a2);H(c5,'res',*BR(2,{B:a7,Dl:True},'kfq',a4,l),*_E(4,f'k_agy_{m}','ck',b7))
  assert FB(_J(a2,b5),a2)==FR
  assert _M(a2)[B]==a0
  Aw(Fo(b5,a2,client_session_id=a0),f'k_agy_{m}')
 a5=Dq;_R(a5,b);c0=AH(a5,_1,Cx,{B:T},{Ag:[BJ({G:True,Cy:True,L:C,EY:{G5:False}})]});Bb(c0,_TMP,M,V,False)
 assert _M(a5)[B]==F
 b2=_y('pytest -s tests/test_ov.py',S,LA+'x\n'*100,'124','s9')
 assert b2[Dc]==Ho
 assert b2[_l]==_f
 assert QP(Fz({Ag:[BJ({G:True,L:C,B:F,Ax:True,Eu:{L:U,B:T}})]}))
 b3={_d:D6,E1:'caller-ag',DX:{E1:KF,B:F}}
 assert G4(Kr,b3,DH)=={A5:D6,I0:F}
 assert AQ._agy_driver_onboard_call_meta(Cu(1,_B(B7,b3,'gb1')))[0][I0]==F
 a3=W('a6')
 assert EO(a3,T,U)
 c3=IC(a3,home=_TMP);a8=iG(Qd(J0(c3)),hT|h0,384)
 try:
  I.flock(a8,I.LOCK_EX|I.LOCK_NB);b9=AH(a3,'kdb',Cx,{B:T},{Ag:[BJ({G:True,Cy:True,L:U,B:T})]});Bb(b9,_TMP,M,V,False)
  assert not Nb(Ao(a3))
 finally:I.flock(a8,I.LOCK_UN);hP(a8)
def test_live_slot_subagent_3():
 B9();b3,b,l,b2,b4=_i(60,45,30,15);M=Ah();import fcntl as I;a6=W();a9=AH(a6,'kby',BW,{Ak:'peer'},{F9:{G:True,L:U,B:T}});Bb(a9,_TMP,M,V,False)
 assert not Nb(Ao(a6))
 a4=W();_R(a4,b);a7=AH(a4,'kbz',BW,{K:C,Dl:True},{Ag:[BJ({G:True,L:C,_h:True})]});Bb(a7,_TMP,M,V,False)
 assert _M(a4)[B]==F
 a1=_O();b0,b1=_G(a1);H(b1,'sub',*_X(2,D5(None),'sm1',A9(),l),*D1(4,{E1:'child'},'sb1',{G:True,Cy:True,Eu:{L:U,B:T}},b2))
 assert FB(_J(a1,b0),a1)==E6
 assert not Nb(Ao(a1))
 a5=to._compact_test_output_preserving_evidence(LA+'pad\n'*6000+'=== 1'+Op+'1s ===\n')
 assert '__'+OC+Ou in a5
 assert _y(NV+'ov2.py',S,a5,'0','s7')[_l]==_f
 a2=W();_R(a2,b);m=Ai(a2,V);AG(m.parent);Ay(m,'{}');a3=iG(Qd(Gs(m)),hT|h0,384)
 try:
  I.flock(a3,I.LOCK_EX|I.LOCK_NB)
  assert Av(DT,AK,BH,_ST,BE,a2,M).returncode==1
 finally:I.flock(a3,I.LOCK_UN);hP(a3)
 assert Na(Av(DT,AK,BH,_ST,BE,a2,M))
 assert not Nb(m)
 a0=W('aa');_R(a0,b);a8=AH(a0,'kbA',Cx,{B:T},{Ag:[BJ({Cy:True,K:C,E1:'Test_Agent','display_name':'TestAgent'})]});Bb(a8,_TMP,M,V,False)
 assert _M(a0)[B]==T
 assert QP(GV(a0,Cs,{B:T,E3:'ok'}))
def test_live_slot_subagent_4():
 B9();mb,b,l,m,k3=_i(60,45,30,15);M=Ah();import fcntl as I;import socket as ln,tempfile as lZ,signal as J;import identity_sidecar as Cf
 assert _y(O('fl'),S,Cn,'1','sab')[Dc]==QE
 cv=W('ab');b3=AH(cv,'kbB',A7,P(),{Ag:[BJ({G:True,_U:'ok',Kj:{_U:GD,K:U,B:T}})]});Bb(b3,_TMP,M,V,False)
 assert not Nb(Ao(cv))
 l2=_O();gi,gt=_G(l2);H(gt,'par',Cu(2,_B(AM,D5(None),'kfh'),_B(AM,P(),'kfi')),_P(3,A9(),l),_P(4,Z(),l),*BR(5,D5(None),'kfj',{G:True,L:C,B:F,Ax:False,_h:True},m))
 assert FB(_J(l2,gi),l2)==FR
 assert _M(l2)[L]==C
 assert QP(Au(Cw(l2),F))
 b9=Ai('r73-prune-lk',V);AG(b9.parent);Ay(b9,'{}');p3=Ej()-(hv+3600.0);utime(b9,(p3,p3));m0=iG(Qd(Gs(b9)),hT|h0,384)
 try:
  I.flock(m0,I.LOCK_EX|I.LOCK_NB);GJ(b9.parent)
  assert Nb(b9)
 finally:I.flock(m0,I.LOCK_UN);hP(m0)
 GJ(b9.parent)
 assert not Nb(b9)
 p5=Ej()-(hv*2.0+3600.0);o8=Gs(b9);utime(o8,(p5,p5));GJ(b9.parent)
 assert not Nb(o8)
 assert Gs(Ai('s-a',V))!=Gs(Ai('s-b',V))
 f=W('ac');m4=_Q(f,ED,b);fm=mb-EE(55);c=lambda i:(fm+EE(i*5)).strftime(B5);N(m4,DK(f,S),_e(),AY('kew',O('df_fix'),f,c(0),None),*(A1(f'df-{k}',O(f'df_o{k}'),f,c(k))for k in range(1,5)));k2=_m(f,m4)
 assert _S(k2,f,None,IH)==BT
 N(m4,*(A1(f'df-{k}',O('df_fix' if k==9 else f'df_o{k}'),f,c(k))for k in range(5,10)))
 assert _S(k2,f,None,IH)==BT
 k8=[];k6=[]
 assert _S(k2,f,k8)==AA
 assert QV(k8)==8
 assert k8[0][Fb]==BD
 assert _S(k2,f,k6)==AA
 assert QV(k6)==2
 assert k6[-1][Dp][AW]==approx(45.0)
 assert _S(k2,f,None,G1)==_L
 ar=W();p4=_Q(ar,G6,b);N(p4,DK(ar,S),_e(),*(A1(f'b10-{k}',O(f'b10_{k}'),ar,c(k))for k in range(10)));l7=_m(ar,p4)
 assert _S(l7,ar,None,IH)==BT
 cu=[];p2=[]
 assert _S(l7,ar,cu)==AA
 assert QV(cu)==8
 assert _S(l7,ar,p2)==AA
 assert QV(p2)==2
 e5=W();m2=_Q(e5,Ku,b);N(m2,DK(e5,S),_e(),A1('kex',O('zcI'),e5,c(1)));o9=Ai(e5,V);AG(o9.parent);m1=iG(Qd(Gs(o9)),hT|h0,384)
 try:
  I.flock(m1,I.LOCK_EX|I.LOCK_NB)
  assert _S(_m(e5,m2),e5,deadline=D9()+0.06)==Pc
 finally:I.flock(m1,I.LOCK_UN);hP(m1)
 assert '"lock_timeout_deferred"'in Az(Fi(_TMP)/CI)
 assert QV(D4(m2,e5))==1
 p9=D({G:True,L:C,B:F,Ax:True,Eu:{L:U}})
 assert Hc(p9)==(None,True)
 assert QP(AT(p9,BZ))
 o7=D({OI+'_context':{EY:{G5:False}},Ag:[BJ({G:True,L:C,B:T,_h:True})]});dr=pob(o7)
 assert QQ(dr)
 assert QR(dr[GB])
 dx=AT(Gl(EX(o7)),Co)
 assert QQ(dx)
 assert QR(dx[GB])
 g7=_O();gk,gm=_D(g7,b);Iy(g7,call_id='',tool=DD,turn_fp='old-tfp',last_step=2,csid=F);EV(1024)
 try:
  A8(gm,D({E:DR,'thinking':'x'*1500,HN:[_B(An,{_o:'hi'})]})+Dx+D({E:FM,_U:EM,Ag:f'Completed At: {m}\n'+D(_n())})+Dx)
  assert FB(_J(g7,gk),g7)!=FR
  assert _M(g7).get(AB)is not True
 finally:EV()
 f3=_O();f6,gf=_D(f3,b);H(gf,'rot',*D1(2,{B:T},'kcj',{Cy:True,K:C},l),*_E(4,'z0','kdP',m));p8=_J(f3,f6)
 assert T in D(_T({**p8,Ae:_B(An,{_o:'ok'},'kcv')}))
 assert FB(p8,f3)==FR
 assert _M(f3)[B]==T
 o1=_g(Aq(f3,f6),f3,B6,client_session_id=T)
 assert QV(o1)==1
 assert o1[0][Af]==T
 h7='r74-inj-race';Iy(h7,call_id='c-old',tool=DD,csid=F);c9=J4(h7);l0=Ej()-(h4+3600.0);o4=EX(Az(c9));o4[I7][0]['ts']=l0;Ay(c9,D(o4)+Dx);utime(c9,(l0,l0));o6=K6(c9)
 assert QQ(o6)
 try:
  assert Gt(h7)==[]
  assert Nb(c9)
  AQ._sweep_stale_agy_pretool_inject_files(c9.parent,now=Ej())
  assert Nb(c9)
 finally:AQ._close_agy_pretool_lock_fd(o6)
 assert Gt(h7)==[]
 assert not Nb(c9)
 l3=W();bc=AH(l3,'kaS',DZ,{_d:Co,FI:'tok-r75',DX:{Ak:'RenamedAgent'}},{F9:{G:True,L:U,B:T,_h:True}});Bb(bc,_TMP,M,V,False)
 assert _M(l3)[L]==U
 assert _M(l3)[B]==T
 assert sb.unwrap_use_tool_arguments({_d:GI,E1:'caller-ag',DX:{Gw:JR,E1:KF}})==(GI,{Gw:JR,E1:KF})
 k7=W('ag')
 assert EO(k7,'csid-child-orig',U)
 bd=AH(k7,'kbC',Cx,{B:'c-w'},{F9:{G:True,Cy:True,L:U,B:'c-w'}});Bb(bd,_TMP,M,V,False)
 assert not Nb(Ao(k7))
 o3=_O();gl,ge=_D(o3,b);H(ge,'sub',*_X(2,D5(None),'kdQ',A9(),l));dd=_T({**_J(o3,gl),Ae:_B(An,{B:T,_o:'child ok'},'kaF')})
 assert dd==BV
 d7=_O();m9,j4=_D(d7,b);em=DJ(1,'t1');ej,ed=_E(2,'zcj','kcL',l);N(j4,em,ej,ed)
 assert QV(_g(Aq(d7,m9),d7,B6))==1
 ec=DJ(4,'t2');d9,eb=_E(5,'zck','kcM',m);N(j4,ec,d9,eb)
 assert QV(_g(Aq(d7,m9),d7,B6))==1
 o5=j4.parent/'transcript.jsonl.trim';Ay(o5,H7((D(x)for x in(ec,d9,eb)))+Dx);FQ(o5,j4)
 assert A6(Aq(d7,m9),d7,None,G1)==_L
 g5=W();o2=_Q(g5,MS,b);N(o2,DK(g5,S),_e(),B2('key',Ei,F3+Oe+'tdd_new.py\n+'+Pq+'False'+Ek),B1('key',Fh),AY('kb3',O('tdd_new'),g5,c(1),None),A1('kb4',O('tdd_new'),g5,c(2)));b0=D4(o2,g5)
 assert H6(b0)==[_j]
 assert '"edited_test_first_failure_red_step"'in Az(Fi(_TMP)/CI)
 k5=_O();g6,gc=_D(k5,b);H(gc,'tdd',*BK(2,KV,{O1:f'{S}/tests/test_agy_tdd.py'},'kfk','Edited file.',l),*_E(4,'agy_tdd','kck',m,Cn,code=1),*_E(6,'agy_tdd','kcl',k3));bz=_g(Aq(k5,g6),k5,B6)
 assert H6(bz)==[_j]
 Dj(Gh,M7)
 assert Ff()==M7
 DV(Gh)
 with lZ.TemporaryDirectory(dir='/tmp')as dt:
  chmod(dt,448);j2=Path(dt)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(Qd(j2));chmod(j2,438);lt.listen(1);Dj(Ge,Qd(j2))
  assert to.post_harness_outcome_detailed(Dd,'tok',{'x':1})==HV
  chmod(j2,384);lw=[]
  def _uds_srv():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}'not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    lw.append(c.decode(FG,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  d2=QH(_uds_srv,True);d2.start()
  try:
   assert to.post_harness_outcome_detailed('https://remote.example',OS+'tok',{'ok':1})=='ok'
   d2.join(2.0)
  finally:lt.close();DV(Ge)
  assert any(('X-Unitares-Operator: narrow-tok'in h for h in lw))
 lf=[];lY=to._recompute_prefix_shas_for_rewinds
 def _spy_rw(*a,**b):lf.append((b.get('deadline'),b.get('strict_deadline'),J.getitimer(J.ITIMER_REAL)[0]if hasattr(J,Jw)else 1.0));return lY(*a,**b)
 b1=W();ds=_Q(b1,'h'+Oh,b);N(ds,DK(b1,S),_e(),*(A1(f'rw-{k}',O(f'rw_{k}'),b1,c(k))for k in range(10)));Aa(to,HH,_spy_rw)
 if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,2.0)
 try:
  assert _S(_m(b1,ds),b1,None,IH)==BT
 finally:
  if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,0.0)
  Aa(to,HH,lY)
 assert QV(lf)>=2
 assert QQ(lf[-1][0])
 assert QR(lf[-1][1])
 assert lf[-1][2]>0.0
 h9=W();_R(h9,b);p6=AH(h9,'kU',A7,D5(),AI(A9()));QT(p6,M);DC(DT,AK,BH,_ST,BE,h9,M);QU(p6,M)
 assert QP(Au(AS(h9),T))
 e9=W();_R(e9,b)
 assert EO(e9,'csid-ch1',U)
 cj=AH(e9,'kD',Cx,{B:KN},{Ag:[BJ({Cy:True,K:U})]});Bb(cj,M)
 assert _M(e9)[L]==C
 assert Au(AS(e9),KN)==U
 assert QP(GV(e9,Cs,{B:KN,E3:'ok'}))
 p1=_O();dh,de=_D(p1,b);H(de,'pag',*_X(2,D5(None),'kdR',Z(U,'c-Q'),l),*D1(4,{B:'c-R'},'kdS',{Cy:True,K:U},m))
 assert _T({**_J(p1,dh),Ae:_B(An,{B:'c-R',_o:'ok'},'kd5')})==BV
 e6=_O();l1,dy=_D(e6,b);H(dy,'ten',*(ei for k in range(10)for ei in _E(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert A6(Aq(e6,l1),e6,None,IH)==BT
 dc=_g(Aq(e6,l1),e6,B6);c7=_g(Aq(e6,l1),e6,B6)
 assert QV(dc)==8
 assert QV(c7)==2
 e8=_O();gs,gb=_D(e8,b);H(gb,'pae',*BK(2,MH,{'TargetFile':f'{S}/tests/test_bg_wtf.py'},'kdT','Wrote.',l),Cu(4,_B(Ad,Du(O('bg_wtf')),'kdU')),_P(5,f'{BN}{m}{DL}{m}\n{Gr}{e8}/task-91.'),{Ba:6,E:Fu,Ag:f'{JS}{m} sender={e8}/task-91{Ki}{e8}/task-91{H9}{Hb}{Cn}\n</SYSTEM_MESSAGE>'},*_E(7,'bg_wtf','kdV',k3))
 assert H6(_g(Aq(e8,gs),e8,B6))==[_j]
 d1=W();ea=_Q(d1,'i'+Oh,b);N(ea,DK(d1,S),_e(),B2('kdc',Ei,F3+'sub/'+Oe+'cd.py\n*** Add File: tests/integration/test_ig.py'+Ek),B1('kdc',Fh),Dk('kdd',CW+Oq,d1,c(1),None,Ol+'HIT\n'),A1('kez',CW+'-k nope '+Oq,d1,c(2),None,E0,5,'no tests ran in 0.01s\n'),Dk('kb5',CW+Q4+'unit',d1,c(3),None,'1'+OB+'02s\n'),AY('kfP','cd sub && '+Nh+'cd.py',d1,c(4),None),AY('keA',CW+Oq+'/test_ig.py',d1,c(5),None))
 assert DW(ea,d1)==[_j]
 with lZ.TemporaryDirectory(dir='/tmp')as do:
  chmod(do,448);d8=Path(do)/'missing.sock';Dj(Ge,Qd(d8));e7=W();m5=_Q(e7,'p'+Oh,b);N(m5,DK(e7,S),_e(),A1('kfl',O('zcL'),e7,c(1)))
  try:
   assert _S(_m(e7,m5),e7)==BT
   assert not Nb(GK(Ai(e7,V)))
  finally:DV(Ge)
  assert QV(D4(m5,e7))==1
 c8=W('am');m3=_Q(c8,'j'+Oh,b);N(m3,DK(c8,S),_e(),A1('keB',O('zcu'),c8,c(1)))
 for _ in range(5):
  assert _S(_m(c8,m3),c8,None,IH)==BT
 assert _S(_m(c8,m3),c8,None,G1)==_L
 assert '"'+Ob+'retry_limit_exceeded"'in Az(Fi(_TMP)/CI)
 j0=W();_R(j0,b);n9=AH(j0,'kV',A7,D5(),AI(A9()));n8=AH(j0,'kW',AL,{_o:'drv chk'},AI({G:True}));QT(n9,M);QT(n8,M);AR(EL,n8,M);QU(n9,M)
 assert Au(AS(j0),T)==U
 c4=_O();l6,b7=_D(c4,b);o0=_O();h8=OA+'mid-78';d6=_O();d3=OA+'end-78';H(b7,'hd1',*_X(2,P(C,IF),'kfm',Z(o0,h8),l),*_X(4,P(o0,EH),'kfn',Z(d6,d3),m))
 assert FB(_J(c4,l6),c4)==FR
 assert _M(c4)[L]==d6
 assert QP(Au(Cw(c4),h8))
 assert _T({**_J(c4,l6),Ae:_B(An,{B:h8,_o:'old'},'kfv')})[EC]==_v
 assert FB(_J(c4,l6),c4)==FR
 assert QP(Au(Cw(c4),h8))
 d0=W('ao');DC(Fg,AK,BH,_ST,BE,d0,Fw,D(D0(d0,host_session_id=d0,last_checkin_ts=1000000000)),M);DC('bump-edit',BH,_ST,BE,d0,'--file-path','x.py',M);l9={**M,OC+P1+'_SUBAGENT':'1'};h6={Af:d0,DY:'kbD',E1:'sub-1',_d:AL,Ck:{B:'',_o:'child'},D7:AI({G:True})}
 assert QP(E4(V,h6,D(h6)))
 QT(h6,l9);AR(EL,h6,l9)
 assert EX(Av(JR,Ic,BH,_ST,BE,d0,M).stdout)[Fc]==1
 ct=W('ap');cg=AH(ct,'kbE',A7,P(),{G:True,K:U,B:T,Ax:True,Ag:CM});Bb(cg,M)
 assert _M(ct)[L]==U
 p0=W();b6=AH(p0,'kbF',Cx,{B:T},{Ag:[BJ({G:True,Cy:True,Eu:{K:U,B:T}})]});Bb(b6,M)
 assert _M(p0)[L]==U
 e3=W();p7=_Q(e3,'k'+Oh,b);X(p7,e3,('uai',l),B2('kde',Ei,F3+Oe+'gap_ap.py'+Ek),B1('kde',Fh),B2('kb6',Ei,'*** Begin Patch\n*** Update File: '+Oe+'gap_ap.py'+Ek),B1('kb6','apply_patch verification failed: bad hunk'),Dk('kdf','cat > '+O9+"sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",e3,c(1),'uai',''),{E:Gm,Gn:c(2),I4:{E:Ju,AV:'m'*(lX+200000)}},AY('kaA',O('gap_ap'),e3,c(3),'uai'),AY('ka3',O('sh_red'),e3,c(4),'uai'),A1('ka4',O('sh_red'),e3,c(5),'uai'))
 assert DW(p7,e3)==[_j]
 m8=W();_R(m8,b,C,'');kp=AH(m8,'kbG',BW,{K:C},{Ag:[BJ({G:True,L:C,Eu:{L:C,B:T},EY:{G5:False}})]});Bb(kp,M)
 assert _M(m8)[B]==''
 assert QP(Fy({Ag:D({Ag:[{E:AV,Fx:True,AV:D(A9())}]})}))
 assert Fy({Ag:D({BL:{'Ok':{Ag:[{E:AV,AV:D(A9())}]}}})})[L]==U
 e=W();d=_Q(e,'l'+Oh,b);X(d,e,('uM',l),A1('kfQ',O('rpa'),e,c(1),'uM'),Dk('kdg',P5+'./'+O9+'rpb.py',e,c(2),'uM',''),AY('kfR',O('rpb'),e,c(3),'uM'),AY('kfS',O('rpb'),e,c(4),'uM'))
 assert _S(_m(e,d),e,None,IH)==BT
 assert DW(d,e)==[_j,BD]
 n=_O();e0,f1=_D(n,b);H(f1,'rpa',*_E(2,'zcv','kdW',c(1)),*BK(4,KV,{O1:f'{S}/tests/test_ag_rpb.py'},'kcm','Edited.',c(2)),*_E(6,'ag_rpb','kdX',c(3),Cn,code=1),*_E(8,'ag_rpb','kdY',c(4),Cn,code=1))
 assert A6(Aq(n,e0),n,None,IH)==BT
 assert H6(_g(Aq(n,e0),n,B6))==[_j,BD]
 g3=W();n3=_Q(g3,'m'+Oh,b);X(n3,g3,('uH',l),B2('kdh',Ei,F3+Oe+'spg.py'+Ek),B1('kdh',Fh),*({E:Gm,Gn:c(1),I4:{E:Ju,AV:'p'*280}}for _ in range(7)),AY('ka5',O('spg'),g3,c(2),'uH'));Aa(to,GA,1800)
 try:
  f4,e2=As(n3,g3,1024);f2,_=As(n3,g3,e2,1024)
  assert f4==[]
  assert QR(e2[Gd])
  assert QR(f2[0][FX].get(O5))
 finally:Hk()
 AX(IP,b);n4={Af:I8,DY:'kaT',E1:'sub-c80',_d:Cs,Ck:{B:T,E3:'ok'}}
 assert QP(E4(V,n4,D(n4)))
 assert _v not in QT(n4,l9).stdout
 fe='ag_col_1';fo='ag.col.1';ft,_=EW(fe,b);_,ga=_G(fo)
 assert _T({**_J(fo,ft),E1:'sub-ag80',Ae:_B(An,{B:T,_o:'ok'},'kcu')})==BV
 assert Fz({G:True,F9:A9()})==(T,U)
 assert Fz({G:True,K:U,B:T,Ax:True,Ag:CM})==(T,U)
 k4=W();_R(k4,b);es=AH(k4,'kah',A7,D5(),{G:True,F9:Z(U,'csid-sc80')});Bb(es,M)
 assert Au(AS(k4),'csid-sc80')==U
 Cb=_O();n5,f0=_D(Cb,b);H(f0,'pap',*_X(2,D5(),'kcn',Z(U,Ip),l));lp=AQ._read_agy_transcript_tail
 def _race_clear_rt(*a,**b):c=lp(*a,**b);DC(DT,AK,BH,_ST,BE,Cb,M);return c
 Aa(AQ,J5,_race_clear_rt)
 try:
  FB(_J(Cb,n5),Cb)
  assert QP(Au(Cw(Cb),Ip))
  AQ._inspect_current_turn_agy_onboards_internal(_J(Cb,n5),workspace=_TMP,persist_subagent_proofs=True)
  assert QP(Au(Cw(Cb),Ip))
 finally:Aa(AQ,J5,lp)
 _R(Cb,b);FB(_J(Cb,n5),Cb)
 assert Au(Cw(Cb),Ip)==U
 n6=_O();e4,fs=_D(n6,b);H(fs,'paf',*_X(2,D5(),'kco',Z(U,'csid-uco80'),l),*BR(4,{},'kdZ',{G:True,L:U,B:'c-S'},m),*BR(6,{Dl:True},'kd0',{G:True,L:U,B:'c-S'},m),*BR(8,{B:'c-S'},'kd1',{G:True,L:U,B:'c-S'},m))
 assert AQ._inspect_current_turn_agy_onboards_internal(_J(n6,e4),workspace=_TMP,require_slot_bound=True).subagent_proofs==(('csid-uco80',U),)
 assert _T({**_J(n6,e4),Ae:_B(An,{B:'c-S',_o:'no'},'kcw')})[EC]==_v
 j=W();fa=_Q(j,'n'+Oh,b);X(fa,j,('uN',l),B2('ka6',Ei,F3+Oe+'ign80.py'+Ek),B1('ka6',Fh),A1('kfT',CW+'--ignore='+Oe+'ign80.py',j,c(1),'uN'),A1('keh',CW+'-k test_unrelated',j,c(2),'uN'),AY('keC',O('ign80'),j,c(3),'uN'))
 assert DW(fa,j)==[_j,_j]
 f8=W();eu=_Q(f8,'o'+Oh,b);X(eu,f8,('uO',l),{E:Gm,Gn:c(1),I4:{E:FZ,FJ:f8,Db:'uO',HD:{'id':'fc-bad',E:'FileChange',_U:{'bad':1},'path':NZ+'mf80.py'}}},A1('kb7',O('zcw'),f8,c(2),'uO',{'bad':2}),A1('kdi',O('zcJ'),f8,c(3),'uO'))
 assert QV(D4(eu,f8))==1
 _R(Jt,b);fr=Cr('e.jsonl');X(fr,Jt,('uag',l),A1('kdj',O('zcK'),Jt,c(1),'uag'))
 assert _S(_m(Jt,fr),Jt)==Gy
 assert J2(AS(Jt))==Jt
 k0=W('inh81');_R(k0,b,{AB:True});ep=AH(k0,'kai',A7,D5(),{G:True,F9:Z(U,'csid-inh81')});QT(ep,M);_R(k0,b,AF,Nn+'ucc81');QU(ep,M)
 assert QP(Au(AS(k0),'csid-inh81'))
 m6='conv-untr81';m7=GL(m6);AG(m7.parent);A8(m7,Me);fb=_TMP/'untr81.jsonl';N(fb,{Ba:1,E:Da,Ec:'go'},*_X(2,P(),'kbk',Z(U,'c-X'),l))
 assert FB({Et:m6,Gf:Qd(fb)},m6)==Df
 assert Nb(m7)
 n7={Af:'cf-s81',Et:'cf-c81',DY:'kaU',_d:A7,Ck:P()}
 assert _Z(E4(V,n7,D(n7)))
 assert '"deny"'in QT(n7,M).stdout
 j3=W('apf81');e1=_Q(j3,'a'+Oh,b);X(e1,j3,('un',l),B2('kb8',Ei,F3+Oe+'apf81.py'+Ek),B1('kb8',D({Ha:'Failed',PH:{FL:1}})),AY('ka7',O('apf81'),j3,c(1),'un'))
 assert DW(e1,j3)==[BD]
 o=W();fh=_Q(o,'b'+Oh,b);X(fh,o,('uo',l),B2('kdk',Ei,F3+Oe+'mf081.py'+Ek),B1('kdk',Fh),AY('keD',CW+'--maxfail=0 tests',o,c(1),'uo'))
 assert _S(_m(o,fh),o,None,G1)==E5
 g4=W();ia=_Q(g4,'c'+Oh,b);X(ia,g4,('up',l),B2('kb9',Ei,F3+Oe+Pp+'.py'+Ek),B1('kb9',D({Ha:'Success. Updated the following files:\nA '+O9+P7+'\n',PH:{FL:0}})),AY('kdl',NV+P7,g4,c(1),'up',NW+Pp+Of+'x'+Ph))
 assert _S(_m(g4,ia),g4,None,G1)==E5
 f5=W('idl82');_R(f5,b);j5=Es();utime(Ao(f5),(j5,j5));hn=AH(f5,'kaj',A7,Dm(),AI(Z(AF,OA+'idl82')));Bb(hn,M)
 assert _M(f5)[L]==AF
 assert QS(_M(f5)[AB])
 assert QP(Au(AS(f5),OA+'idl82'))
 io=W();ii=AH(io,'kaV',A7,P(),{B:'c-L',F9:{G:True,L:AF,Ax:True}});Bb(ii,M)
 assert not Nb(Ao(io))
 h2=Cf.IdentitySidecar(workspace=_TMP,server_url=Dd,agent_name='sc82',model_type=V,default_slot=KS,capability_token='tok82');h2.write_session(KS,{L:C,B:F})
 assert h2.read_session(KS)[L]==C
 ip=D({GM:'/tmp/r82/'+ON});l4=H8(ip);_R(l4,b);il=Cr('f.jsonl');X(il,l4,('uI',l),A1('kca',O('zcc'),l4,c(1),'uI'))
 assert Gu(AS(l4))[L]==C
 assert QV(D4(il,l4))==1
 ih='leg_col82';_R(ih,b)
 assert Em(ih,raw_host_session_id='leg.col82')[_U]==FY
 with lZ.TemporaryDirectory(dir='/tmp')as ig:
  chmod(ig,448);n0=Path(ig)/'other82.jsonl';N(n0,{Ba:1,E:Da,Ec:'go'},*_X(2,P(),'kbo',Z(U,'c-0'),l));chmod(n0,384);j6='conv_ext82';n2=GL(j6);AG(n2.parent);A8(n2,Me)
  assert FB({Et:j6,Gf:Qd(n0)},j6)==Df
  assert Nb(n2)
  assert not Nb(Ao(j6))
 R=_O();ic,ir=_G(R);H(ir,'paq',*_X(2,P(),'kbl',Z(U,'c-Y'),l));lo=GL(R);AG(lo.parent);A8(lo,Me);ib=AQ._snapshot_agy_clear_guard;Aa(AQ,MF,lambda*_a,**_k:None)
 try:
  assert FB(_J(R,ic),R)==Df
  assert Nb(lo)
  assert not Nb(Ao(R))
 finally:Aa(AQ,MF,ib)
 lr=AQ._read_agy_transcript_tail
 def _race_clr82(*a,**b):c=lr(*a,**b);DC(DT,AK,BH,_ST,BE,R,M);A8(lo,'{"ts":2}');return c
 Aa(AQ,J5,_race_clr82)
 try:
  assert FB(_J(R,ic),R)==Df
  assert Nb(lo)
  assert not Nb(Ao(R))
 finally:Aa(AQ,J5,lr)
 f7=W();im=_Q(f7,'g'+Oh,b);X(im,f7,('uW',l),B2('ka8',Ei,F3+Oe+'new82.py'+Ek),B1('ka8',Fh),AY('kdm',CN,f7,c(1),'uW',NW+'other82'+Of+'o'+Ph),AY('kdn',CW+'-x tests',f7,c(2),'uW',NW+'new82'+Of+'n'+Ph),A1('kdo',NV+'new82.py',f7,c(3),'uW'))
 assert DW(im,f7)==[BD,_j]
 i8=W();i6=AH(i8,'kaW',A7,P(),{G:True,F9:{G:True,Ax:True,Kj:{Fx:True,Eu:Z(AF,'c-1')}}});Bb(i6,M)
 assert not Nb(Ao(i8))
 DV(Ie);d4='conv_7_83';i9=_TMP/IG/d4;kb=i9/Eb/'logs'/KH;AG(kb.parent);H(kb,'pas',*_X(2,P(),'kbm',Z(U,'c-Z'),l));j7=AG(_TMP/'hb_ws83')
 assert FB(_J(d4,i9),j7,d4)==Df
 assert Gz(j7,Cw(d4))=={}
 kd,j9=_G(d4);H(j9,'pas',*_X(2,P(),'kbm',Z(U,'c-Z'),l))
 assert FB(_J(d4,kd),j7,d4)==FR
 assert Gz(j7,Cw(d4))[L]==U
 _G(z);d5=_O();i3,i1=_D(d5,b);H(i1,'bg83',*BK(2,MH,{'TargetFile':f'{S}/pkg/tests/test_bg83.py'},'kcp','Wrote.',l),Cu(4,_B(Ad,Di(CN,f'{S}/pkg'),'kcq')),_P(5,f'{BN}{m}{DL}{m}\n{Gr}{d5}/task-83.'))
 assert A6(Aq(d5,i3),d5)==_L
 N(i1,{Ba:6,E:Fu,Ag:f'{JS}{m} sender={d5}/task-83{Ki}{d5}/task-83{H9}{Hb}FAILED tests/test_bg83.py::test_r\n1 failed in 0.1s\n</SYSTEM_MESSAGE>'})
 assert A6(Aq(d5,i3),d5)==E5
 l5=_O();i2,i4=_D(l5,b);H(i4,'ed83',Cu(2,_B('read_file',{O1:f'{S}/a.py'},'kd2'),_B(KV,{O1:f'{S}/tests/test_ed83.py'},'kd3')),_P(3,'contents',l))
 assert A6(Aq(l5,i2),l5)==_L
 N(i4,_P(4,'Edited.',l),*_E(5,'ed83','kcr',m,NW+'ed83'+Of+'e'+Ph,code=1))
 assert A6(Aq(l5,i2),l5)==E5
 kc=W();n1=_R(kc,b);i0=scio.advance_clear_generation_unlocked;Aa(scio,MG,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):scio.clear_session_cache(n1,home_path=n1)
  assert Nb(n1)
 finally:Aa(scio,MG,i0)
 g1=W();jY=_Q(g1,'d'+Oh,b);X(jY,g1,('uJ',l),A1('kcb',O('zcW'),g1,c(1),'uJ'))
 assert _S(_m(g1,jY),g1,None,lambda _u,_t,_b:K3)==BT
 j1=EX(Az(Fi(_TMP)/Ky).splitlines()[-1])
 assert j1[Dc]=='post_http_5xx_uncertain'
 assert j1[Im]==Ob+'http_5xx_not_retried'
 g0=W();_R(g0,b);utime(Ao(g0),(j5,j5))
 for c8 in({G:True,K:AF,B:'c-4'},{G:True,K:AF,Ax:True}):
  eb=AH(g0,'ka9',A7,P(),AI(c8));Bb(eb,M)
  assert _M(g0)[L]==C
  assert _M(g0)[B]==F
 j8=AH(d0,'k85u',AL,{E1:C,_o:'ok'},AI({G:True}))
 assert QP(E4(V,j8,D(j8)))
 assert _v not in QT(j8,M).stdout
 AR(EL,j8,M)
 assert EX(Av(JR,Ic,BH,_ST,BE,d0,M).stdout)[Fc]==0
 assert to._extract_shell_written_test_tokens('echo x > tests/test_rd85.py && cd tests && ls',S)==[to._edited_test_token(NZ+'rd85.py',S)]
 f9=W();l8=_Q(f9,'v'+Oh,b);X(l8,f9,('uaV',l),H3(f9,'uaV',BZ,P(),A9(),l),B2('kfU',Ei,F3+Oe+'f85.py'+Ek,l),B1('kfU',Fh,l),_e('uaW',m),H3(f9,'uaW',BZ,P(),Z(),m),_e('uaX',k3),AY('kfV',O('f85'),f9,k3,'uaX',Pi+Oe+'f85'+Pl+'x\n'+Cn))
 assert DW(l8,f9)==[BD]
 g2=W();ma=_Q(g2,'w'+Oh,b);X(ma,g2,('uaY',l),B2('kfW',Ei,F3+Oe+'rt85.py'+Ek),B1('kfW',Fh),AY('kfA',CW+Pu+' '+Oe+'rt85.py -v',g2,c(1),'uaY','test_rt85'+Of+'c FAILED\n'+Cn))
 assert _S(_m(g2,ma),g2,None,G1)==E5
def test_identity_sidecar_refus():
 B9();AG(BP());import identity_sidecar as id_sc,io as io_mod;BI(Ao(F2),{L:C,B:F,Cm:F2,BY:2});BI(Ao(Bf),{L:C,B:F,Cm:Bf,BY:2});II(Ao(NC),{L:C,B:F,Cm:NC,BY:2});chmod(Ao(NC),420);m=id_sc.IdentitySidecar(workspace=_TMP,server_url=Dd,agent_name='sc86',model_type=V,default_slot=F2,capability_token='tk86')
 assert m.read_session(F2)=={}
 assert m.read_session(Bf)[L]==C
 assert BM not in G7(Ao(Bf))
 assert m.read_session(NC)=={}
 assert DN(m,D6,Bf,{BL:{G:True,Cy:True,K:C,B:'c-new',Eu:{L:U,B:'c-other'}}})==JQ
 for a in({_U:NR,Eu:{L:C,B:'c-r1'}},{Ga:True,Eu:{L:C,B:'c-r2'}},{Cl:_Y,Eu:{L:C,B:'c-r3'}}):
  assert DN(m,D6,Bf,{BL:a})==IN
 assert m.read_session(Bf)[B]==F
 assert DN(m,D6,Bf,{BL:{G:True,Cy:True,Eu:{K:C,B:'c-rot87'}}})==Bl
 assert m.read_session(Bf)[B]=='c-rot87'
 a1=id_sc.IdentitySidecar(workspace=_TMP,server_url=L0,agent_name='sc86',model_type=V,default_slot=MV,capability_token='tk86');Aa(oh,Kz,lambda*_a,**_k:io_mod.BytesIO(D({BL:AI({G:True,L:AF,B:'c-3',Ax:True})}).encode()));a0=id_sc.ThreadingHTTPServer((Ix,0),id_sc.make_handler(a1));a2=QH(a0.serve_forever,True);a2.start()
 try:
  a3=id_sc.urllib.request.Request(f'http://127.0.0.1:{a0.server_address[1]}/session/start',data=b'{}',headers={'Authorization':'Bearer tk86',JE:JC},method='POST')
  with id_sc.urllib.request.urlopen(a3,timeout=5)as b:
   assert b.status==200
  assert a1.read_session(MV)[BM]==MV
  assert a1.read_session(MV)[L]==AF
 finally:a0.shutdown();a0.server_close();a2.join(timeout=2)
def test_resolve_operator_token():
 B9();a=_TMP/CD/'unitares'/Gi;AG(a.parent);Ay(a,CZ+'broad-unitares\n');b=_TMP/CD/Mu/Gi;AG(b.parent);Ay(b,OC+'OUTCOME_TOKEN=narrow-cirwel\n');_A(Dy,'broad-env')
 assert to.resolve_operator_token_with_source(_TMP)==('narrow-cirwel','outcome')
 assert Ff()==OS+'cirwel'
 c=_TMP/'outcome.tok';Ay(c,OS+'file\n');_A('UNITARES_OUTCOME_TOKEN_FILE',Qd(c))
 assert to.resolve_operator_token_with_source(_TMP)==('narrow-file','outcome')
def test_auto_mode_requires():
 B9();_,ts,a0,a1=_i(30,20,10);Nc(Ew);sl=W();m=DP(sl,ts);X(m,sl,('uauto1',a0),A1('ka1',O('auto_pre'),sl,a0,'uauto1'));a=[]
 assert _S(_m(sl,m),sl,a)==EF
 assert a==[]
 assert Ar(sl)[GC]>0
 _A(Gh,OS+'auto-86');N(m,_e('uauto2',a1),A1('ka2',O('auto_post'),sl,a1,'uauto2'));b=D4(m,sl)
 assert DA(b)==[BX('auto_post')]
def test_run_test_outcomes():
 B9();rec=[]
 class _H(He.BaseHTTPRequestHandler):
  def do_POST(self):
   ln_b=int(self.headers.get(HS,'0'));raw_b=self.rfile.read(ln_b).decode(FG)
   if self.path==Mp:rec.append((self.headers.get(Mq,''),EX(raw_b)));ans=b'{"success":true}'
   else:ans=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   self.send_response(200);self.send_header(JE,JC);self.send_header(HS,Qd(QV(ans)));self.end_headers();self.wfile.write(ans)
  def log_message(self,*_a):return
 m=He.HTTPServer((Ix,0),_H);a3=QH(m.serve_forever,True);a3.start()
 try:
  AG(BP());BI(Ao(z),{L:C,B:F,BY:2,Cm:z,BM:z});a0=Cr('launch86.jsonl');N(a0,DK(z),_e(),A1('kl86',O('launch86'),output=Mr));a1=D({N8:'Stop',Af:z,_C:'Done.',GM:Qd(a0)});env={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,IE:f'http://127.0.0.1:{m.server_address[1]}',Gh:N4,Gv:Qd(_TMP/Ir)};a2=AR(JB,a1,_TMP,env,V,False)
  assert Na(a2)
  assert QV(rec)==1
  assert rec[0][0]==N4
  assert rec[0][1][Fb]==_j
  assert list((ROOT/DS/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:m.shutdown();m.server_close()
def test_readonly_subagent_snap():
 B9();_,ts=_i(30);env=EP();sl=W();AX(sl,ts);a0=AH(sl,'kro86',A7,D5(),AI(A9()));m=QT(a0)
 assert Na(m)
 c=sc._session_snapshot_path(_TMP,'kro86')
 assert c.is_file()
 assert QR(G7(c).get(Mw))
 a1=Av(Fg,AK,BH,_ST,BE,sl,'--snapshot-id','kro86',Fw,D(D0(sl,U,T)),env)
 assert a1.returncode==3
 b=Es();utime(Ao(sl),(b,b));e=QU(a0)
 assert Na(e)
 assert _M(sl)[L]==C
 assert _M(sl)[B]==F
 assert Au(AS(sl),T)==U
 a=W();AX(a,ts);d=AH(a,_1,A7,Dm(),AI(Z(AF,OA+'exp87')))
 assert Na(QT(d))
 utime(Ao(a),(b,b))
 assert Na(QU(d))
 assert _M(a)[L]==C
 assert _M(a)[B]==F
 assert Au(AS(a),OA+'exp87')==AF
def test_conflicting_vendor_ses():
 B9();env={F0:hJ.get(F0,Hz),FP:_ST,'PWD':_ST,IE:Dd,_V:'on',OC+'EAGER_BIND':'on'};a0=KY('session-start',env=env,cwd=_TMP,inp=D({Af:CF,Et:'c-conf-86',Pf:'startup'}))
 assert Na(a0)
 assert not Nb(Ao(CF))
 assert not Nb(Ao('c-conf-86'))
 m=QG(CF,'ag-conf',V,V,Dd,lambda*_a:{BL:A9()},'','')
 assert m[_U]==_7
 assert not Nb(Ao(CF))
 c=subprocess.run([Fk,Qd(ROOT/DS/'onboard_helper.py'),By,Dd,'--name','ag-conf',BH,_ST,BE,'over256-slot','--host-harness',V,_N,''],env=env,capture_output=True,text=True,timeout=10,check=True)
 assert EX(c.stdout)[_U]==_7
 assert not Nb(Ao('over256-slot'))
 for b in('failed',N3):
  a=AH('s-bad88','kb88',Cx,_I('c-b88'),{F9:{_U:b,Eu:{K:U,B:'c-b88'}}})
  assert Na(QU(a,_TMP,EP(),V,False))
  assert not Nb(Ao('s-bad88'))
 sup_slot=Mm
 def _race_post(*_a,**_k):F4(_TMP,sup_slot,extra={AB:True,BM:'other.raw88'},uuid=AF,csid='c-other88');QJ(_TMP/Bn/_slot_filename(sup_slot),_M(sup_slot),Ao(sup_slot));return{BL:AI({G:True,L:U,B:T,Ax:True})}
 assert QG(sup_slot,'ag-sup',V,V,J7,_race_post,Mm,Mm)[_U]==PW+'_superseded'
def test_codex_hashed_fallback():
 B9();_,ts,a0,m=_i(45,30,15);e=Cr('fb_tid86.jsonl');b={FJ:Bz,GM:Qd(e)};a=H8(D(b));g=Cr('fb_tp86.jsonl');d={GM:Qd(g)};c=H8(D(d))
 assert a.startswith('codex-thread_id-')
 assert c.startswith('codex-transcript_path-')
 _R(a,ts);_R(c,ts);X(e,Bz,('ut1',a0),A1('kt1',O('fb_tid1'),Bz,a0,'ut1'));X(g,Mx,('up1',a0),A1('kp1',O('fb_tp1'),Mx,a0,'up1'));DO()
 assert _S(b,a)==EF
 assert _S(d,c)==EF
 assert Ar(a)[GC]>0
 assert Ar(c)[GC]>0
 G8();N(e,_e('ut2',m),A1('kt2',O('fb_tid2'),Bz,m,'ut2'));N(g,_e('up2',m),A1('kp2',O('fb_tp2'),Mx,m,'up2'))
 assert DA(_g(b,a,V))==[BX('fb_tid2')]
 assert DA(_g(d,c,V))==[BX('fb_tp2')]
 f=Cr('fb_bad86.jsonl');X(f,PV+'thr',('ub1',m),A1('kb1',O('fb_bad'),PV+'thr',m,'ub1'))
 assert _S({FJ:Bz,GM:Qd(f)},a)==Mt
def test_pytest_rootdir_flag():
 B9();_,ts,m,a1=_i(30,20,10);sl=W();a0=DP(sl,ts);X(a0,sl,('urd86',m),B2('krd1',Ei,F3+Oe+'rd86.py'+Ek),B1('krd1',Fh),AY('krd2',Bo,sl,m,'urd86',Pi+Oe+'rd86'+Pl+'x\n'+Cn))
 assert _S(_m(sl,a0),sl,None,G1)==E5
 N(a0,Dk('krd3',Bo,sl,a1,'urd86'))
 assert DW(a0,sl)==[_j]
 d='apply_patch <<PATCH\n**'+Or+O9+'argv87.py\n+'+Pq+'False\n*** End Patch\nPATCH\n'
 assert to._extract_shell_written_test_tokens(d,S)==[to._edited_test_token(NZ+'argv87.py',S)]
 b=W();f=DP(b,ts);X(f,b,(ND,m),Dk('kav1',d,b,m,ND,''),AY('kav2',['pytest',NE,'tests','-v'],b,m,ND,Pi+'test_argv87'+Of+'x - assert False\n'+Cn))
 assert _S(_m(b,f),b,None,G1)==E5
 N(f,Dk('kav3',['pytest',NE,'tests','-v'],b,a1,ND))
 assert DW(f,b)==[_j]
 l=Ch+"; txt = Path('"+Oe+'ro88.py\').read_text(); Path(\'report.txt\').write_text(txt)"'
 assert to._extract_shell_written_test_tokens(l,S)==[]
 k=''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6)))+Pi+Oe+'other88'+Pl+'ex - AssertionError\n'+''.join((f'FAILED tests/test_new88.py::test_{i} - AssertionError\n' for i in range(6,506)))+'507'+Q6+'20s\n';g=to._codex_command_output_and_cache_flags({Gb:k})[0];h=to.extract_command_metadata(CN,cwd=S,require_cwd_for_scope=True)
 assert not to._consume_matching_dirty_tests([to._edited_test_token(NZ+'new88.py',S)],h,S,outcome_emit=BD,output=g)
 a=W();c=DP(a,A3(El(),1200));e=A3(El(),900);X(c,a,('ued88',e),A1('ked1',O('stale88'),a,e,'ued88'))
 assert _S(_m(a,c),a,None,IH)==BT
 assert _S(_m(a,c),a,[])==E5
 assert '"deferred_outcome_stale"'in Az(Fi(_TMP)/CI)
def test_sidecar_assurance_suba():
 B9();_,ts,m,a0=_i(30,20,10);env=EP();b=W();AX(b,ts);d=HE(b)
 assert d.update_cache_from_identity_response(b,{G:True,Cy:True,Eu:{K:C,B:NS}},arguments={B:F},tool_name=D6)==IN
 assert d.update_cache_from_identity_response(b,{G:True,Eu:{K:C,B:NS}},arguments={Dl:True},tool_name=Co)=='no_'+OI
 assert d.update_cache_from_identity_response(b,{G:True,K:C,B:OA+'weak-89',_h:True,EY:{Eh:F1,G5:False,CL:KQ}},arguments={Dl:True},tool_name=Co)==Bp
 assert _M(b)[B]==F
 assert d.update_cache_from_identity_response(b,{G:True,Cy:True,Eu:{K:C}},arguments={B:N5},tool_name=D6)==Bl
 assert _M(b)[B]==N5
 a=W();AX(a,ts)
 assert Na(DM(a,'kchm89',A7,D5(),A9()))
 h=AH(a,_1,BW,{B:F,Dl:True},AI({G:True,K:C,B:CO,_h:True,Hu:Ib}))
 assert Na(QT(h))
 e=AH(a,'ksbs89',Cx,{B:T},AI({G:True,Cy:True,K:U,B:T}))
 assert Na(QT(e))
 assert QR(G7(sc._session_snapshot_path(_TMP,'ksbs89')).get(Mw))
 assert Na(QU(e))
 assert Na(QU(h))
 assert _M(a)[B]==CO
 i=Es();utime(Ao(a),(i,i))
 assert _Z(GV(a,Cs,{B:T,E3:'idle-child'}))
 assert Na(DM(a,'ksuc89',A7,Dm(),En(AF,Nn+'ucc-89',True)))
 assert _M(a)[L]==AF
 assert QP(Au(AS(a),T))
 assert _Z(GV(a,Cs,{B:T,E3:'stale-child'}))
 f=('a'*256)+'1';k=('a'*256)+'2'
 assert Na(DM(f,'klng89',A7,P(),En(C,F,True)))
 assert Gu(D({Af:f}))[L]==C
 assert Gu(D({Af:k}))=={}
 assert Na(Av(Fg,AK,BH,_ST,BE,sfs.slot_from_payload(D({Af:f})),GH,Gj,Fw,'{}',env))
 assert Gu(D({Af:f}))[L]==C
 l=Ch+"; Path('"+Oe+"wb89.py').write_bytes(b'"+Pq+'0\\\\n\')"';c=W();g=DP(c,ts);X(g,c,(NF,m),Dk('kwb1',l,c,m,NF,''),AY('kwb2',CE,c,m,NF,Pi+Oe+'wb89'+Pl+'x\n'+Cn))
 assert _S(_m(c,g),c,None,G1)==E5
 N(g,Dk('kwb3',CE,c,a0,NF))
 assert DW(g,c)==[_j]
def test_empty_slot_subagent():
 B9();_,ts,a0,a1,a2=_i(40,30,20,10);a=W('emp90')
 assert Na(DM(a,'kemp1',A7,D5(None),A9()))
 assert not Nb(Ao(a))
 assert Au(AS(a),T)==U
 i=AH(a,'kemp2',Cx,{B:T},AI({G:True,Cy:True,K:U,B:T}))
 assert Na(QT(i))
 assert QR(G7(sc._session_snapshot_path(_TMP,'kemp2')).get(Mw))
 assert Na(QU(i))
 assert not Nb(Ao(a))
 assert Na(DM(a,'kemp3',A7,P(),Z()))
 assert _M(a)[L]==C
 assert QP(GV(a,Cs,{B:T,E3:'pre-onboard-child'}))
 k=Es();utime(Ao(a),(k,k))
 assert Na(DM(a,'kemp4',A7,Dm(),Z(AF,OA+'emp90-b')))
 assert _M(a)[L]==AF
 assert _Z(GV(a,Cs,{B:T,E3:'prior-driver-child'}))
 f=W();m,q=EW(f,ts);H(q,'go',*_X(2,D5(),_1,A9(),a0),*_X(4,Dm(),NG,Z(AF,OA+'ag90-b'),a1))
 assert _T(Ac(f,m,EZ+KR,{B:T,E3:'child-of-a'}))[EC]==_v
 Fj(Fm(f,m,[_ST]),slot=f)
 assert _M(f)[L]==AF
 assert QP(Au(Cw(f),T))
 e=W('sc90');AX(e,ts);o=HE(e)
 assert DN(o,D6,e,{BL:Ep({G:True,Cy:True,K:C,B:Nn+'c90-a'},{G:True,Cy:True,K:C,B:Nn+'c90-b'})},{B:Nn+'c90-a'})==JQ
 assert DN(o,D6,e,{'is_error':True,BL:{G:True,Cy:True,K:C,B:NT}},{B:NT})==IN
 assert DN(o,Co,e,{BL:Ep({G:True,K:C,B:_F,_h:True},{G:True,K:C,B:_F,_h:True,EY:{Eh:F1,G5:False}})},{Dl:True})==Bp
 assert _M(e)[B]==F
 g=W();r,n=EW(g,ts);l=De(g,r);H(n,'t1',*_E(2,'wm_t1','kwm1',a0))
 assert DA(_g(l,g,B6))==[BX('wm_t1')]
 H(n,4,'t2',*_E(5,'wm_pre','kwm2',a1),FS(7,K4),*_E(8,'wm_post','kwm3',a2))
 assert DA(_g(l,g,B6))==[BX('wm_post')]
 c='s'*300;d=HE(c);_MP.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*_a:{BL:{G:True,L:C,B:F,Ax:True}})
 assert d.ensure_session(c)[_U]=='ok'
 assert d.ensure_session(c)[_U]=='cached'
 assert DN(d,D6,c,{BL:{G:True,Cy:True,K:C}},{B:N6})==Bl
 assert d.read_session(c)[B]==N6
 p=Ch+"; Path('staged.py').replace('"+Oe+'rep90.py\')"';b=W();h=DP(b,ts);X(h,b,(NH,a0),Dk('krp1',p,b,a0,NH,''),AY('krp2',C9,b,a0,NH,Pi+Oe+'rep90'+Pl+'x\n'+Cn))
 assert _S(_m(b,h),b,None,G1)==E5
 N(h,Dk('krp3',C9,b,a1,NH))
 assert DW(h,b)==[_j]
def test_round91_clear_mirror():
 B9();_,ts,a0,a1=_i(30,20,10);env=EP();l=AG(_TMP/'ws_ro91');d=W();QJ(l/Bn/_slot_filename(d),D0(d,C,F,host_session_id=d),Ao(d))
 assert EO(d,T,U,owner_uuid=C)
 chmod(l/Bn,0o500)
 try:
  assert Na(Av(DT,AK,BH,Qd(l),BE,d,env))
  assert not Nb(Ao(d))
  assert QP(Au(AS(d),T))
 finally:chmod(l/Bn,0o700)
 assert Ds('ob91',{G:False,HP:True,Ag:[BJ({G:True,L:C,B:F,Ax:True})]})[_U]==Hm
 e=W('sc91');AX(e,ts);o=HE(e)
 assert DN(o,D6,e,{BL:{Cy:False,F9:{G:True,Cy:True,K:C,B:Nn+'c91-x'}}},{B:Nn+'c91-x'})==IN
 assert DN(o,Co,e,{BL:{EY:{G5:False},F9:{G:True,K:C,B:NY+'91',_h:True}}},{Dl:True})==Bp
 assert _M(e)[B]==F
 f=_TMP/Bn/'session.json';BI(f,{L:C,B:F,BY:2});g='x'*16385
 assert Av(Fg,AK,BH,_ST,BE,g,Fw,D(D0('x',U,T)),env).returncode!=0
 assert Av(DT,AK,BH,_ST,BE,g,env).returncode!=0
 assert G7(f)[L]==C
 b=W();h,m=_G(b);H(m,'t1',*_X(2,D5(None),_1,A9(),a0))
 assert FB(_J(b,h,[_ST]),b)==E6
 assert Au(Cw(b),T)==U
 H(m,4,'t2',*_X(5,P(),NG,Z(),a1))
 assert FB(_J(b,h,[_ST]),b)==FR
 assert _M(b)[L]==C
 assert _T(Ac(b,h,EZ+KR,{B:T,E3:'adopted-child'}))==BV
 k=H8(D({FJ:_K}));_R(k,ts,{BM:k.replace('thread_id','thread.id')})
 assert Gz(_TMP,D({FJ:_K}))=={}
 assert KA(_TMP,D({FJ:_K}))=={}
 a=('c'*256)+'91';c=sfs.slot_key_for_vendor_id(a,sanitize=False);_R(c,ts,{BM:sfs.canonical_vendor_owner_id(a)});n=Cr('lc91.jsonl');X(n,a,('ulc91',a0),A1('klc1',O('lc91'),a,a0,'ulc91'))
 assert DA(_g(H0(a,n),c,V))==[BX('lc91')]
 assert Nb(Ai(c,V))
 assert Na(Av(DT,AK,BH,_ST,BE,a,env))
 assert not Nb(Ai(c,V))
 i=_TMP/'chk91.log'
 assert Na(EB([Fk,JP,My,V,C6,C,Bk,F,Mz,e],'{}',env={**env,Ew:'on',Gv:Qd(i)}))
 assert P3+'=skip_no_operator_token'in Az(i)
def test_round92_identity_creat():
 from contextlib import contextmanager as ctxm;B9();_,ts,a0,a2=_i(30,20,10);d=W();AX(d,ts)
 assert Na(DM(d,'kid92a',BW,{Ak:'CoRes92'},{G:True,K:U,B:T,Cl:DI}))
 assert _M(d)[L]==C
 assert QP(GV(d,Cs,{B:T,E3:'co-res-92'}))
 q=Es();utime(Ao(d),(q,q))
 assert Na(DM(d,'kid92b',BW,{Cz:True},{G:True,K:AF,B:OA+'idle92',Cl:DI}))
 assert _M(d)[L]==AF
 assert _Z(GV(d,Cs,{B:T,E3:'stale-co-92'}))
 c=W();m,t=EW(c,ts);H(t,'go',*BK(2,EG,{Ak:'AgCo92'},'kagi92',D({G:True,K:U,B:T,Cl:DI}),a0))
 assert _T(Ac(c,m,EZ+KR,{B:T,E3:'ag-co-92'}))==BV
 Fj(Fm(c,m,[_ST]),slot=c)
 assert _M(c)[L]==C
 assert Au(Cw(c),T)==U
 g=W();AX(g,ts);i=AH(g,_1,BW,{B:F},AI({G:True,K:C,B:CP,_h:True,EY:CJ}))
 assert Na(QT(i))
 o=AH(g,NG,A7,{HC:D({Cz:True})},AI({}))
 assert _Z(EX(QT(o).stdout))
 assert Na(QU(i))
 assert _M(g)[B]==CP
 s=D({Af:'s-a-92',Et:'s-b-92',DY:'koth92',_d:C8,Ck:{B:OT+'-92'}})
 assert QT(s).stdout.strip()==''
 assert Ds('ob92a',{HP:True,BL:{G:True,L:C,B:F}})[_U]==Hm
 assert Ds('ob92b',{G:True,L:C,B:F,Kj:{G:False,HP:True}})[_U]==Hm
 QJ(_TMP/Bn/_slot_filename(F2),D0(F2,C,F),Ao(F2))
 assert Ds(F2,{G:True,L:AF,B:Cj+'ep92',Ax:True},raw_host_session_id=F2)[_U]=='ok'
 assert _M(F2)[L]==AF
 assert _M(F2)[BM]==F2
 f=W();AX(f,ts);r=HE(f);DN(r,DD,f,{BL:{G:True,HP:True}});DN(r,DD,f,{BL:{Ag:[{E:AV,AV:D({G:True})},{E:AV,Fx:True,AV:'boom'}]}})
 assert Ed not in _M(f)
 DN(r,DD,f,{BL:{G:True,Ef:{_U:Eg}}})
 assert Ed in _M(f)
 b=W('uds92');l=DP(b,ts);X(l,b,('uuds92',a0),A1('k12',O('uds92'),b,a0,'uuds92'));_A(Ew,'auto');_A(Ge,Qd(_TMP/'missing92.sock'))
 assert H1(_m(b,l),b,V,_TMP)==BT
 Nc(Ge);_A(Gh,OS+'uds-92')
 assert DA(D4(l,b))==[BX('uds92')]
 Nc(Gh);a=W();e=DP(a,ts);X(e,a,('uua1',a0),A1('kua1',O('ua_dis1'),a,a0,'uua1'));n=to._state_lock
 @ctxm
 def _busy_lk(*_a,**_k):
  raise TimeoutError(K9)
  yield
 _9(to,JV,_busy_lk)
 assert _S(_m(a,e),a)==EF
 assert Nb(GK(Ai(a,V)))
 _9(to,JV,n)
 assert _S(_m(a,e),a)==EF
 assert not Nb(GK(Ai(a,V)))
 assert Ar(a)[J8]!=''
 k=j(e).st_ino
 with open(e,'w',encoding=FG)as a1:a1.write('\n'.join((D(DK(a,S)),D(_e('uua_rw',a0)),D(Dk('k15',QC+' '+Oe+'ua_rw.py -q # '+'p'*256,a,a0,'uua_rw'))))+'\n')
 chmod(e,384)
 assert j(e).st_ino==k
 _A(Ew,'on')
 assert _g(_m(a,e),a,V,_L)==[]
 h=W();p=DP(h,ts);u="python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"";X(p,h,('usr92',a0),Dk('ksr1',u,h,a0,'usr92',NZ+'srep92.py\n'),AY('ksr2',NV+'srep92'+Oi,h,a0,'usr92',Pi+Oe+'srep92'+Pl+'x\n'+Cn))
 assert DW(p,h)==[BD]
def test_round93_pretool_atomic():
 B9();_,ts,a0,a1=_i(30,20,10);env=EP();a=W('agr93');e,l=EW(a,ts);H(l,'go',*_X(2,D5(),_1,A9(),a0),*_X(4,Dm(),NG,Z(AF,OA+'agr93-b'),a1))
 assert _T(Ac(a,e,EZ+KR,{B:T,E3:'pre-handoff'}))[EC]==_v
 Fj(Fm(a,e,[_ST]),slot=a)
 assert _M(a)[L]==AF
 assert _T(Ac(a,e,EZ+KR,{B:T,E3:'replay-after-stop'}))[EC]==_v
 Fj(Fm(a,e,[_ST]),slot=a)
 assert QP(Au(Cw(a),T))
 b=W();AX(b,ts);m=HE(b)
 assert DN(m,Co,b,{BL:Ep({G:True,K:C,_h:True},{G:True,B:NY+'spliced',_h:True})},{Dl:True})==JQ
 assert _M(b)[B]==F
 BI(Ao(C4),{L:C,B:F,Cm:C4,BY:2});g=HE(C4)
 with raises(ForeignSlotProofError):g.prepare_tool_arguments(name=DD,arguments={_o:'x'},slot=C4)
 k,_=g.tool_call({Ak:DD,DX:{_o:'x'}},headers={})
 assert k==409
 assert Ds(Bm,{G:True,L:AF,B:OA+'task-one-93',Ax:True})[_U]=='ok'
 assert Gu(D({Af:Bm}))[L]==AF
 assert _M(Bm)[BM]==Bm
 assert Ds(Bm,{G:True,L:AF,B:OA+'task-one-93b',Ax:True},host_harness='claude-code',host_session_id=Bm)[_U]=='ok'
 c=_TMP/'rem93.log';_A(Ew,'auto')
 assert EB([Fk,JP,My,V,C6,C,Bk,F,Mz,b,By,Ml],'{}',env={**env,Ew:'auto',Dy:GG,Gv:Qd(c)}).stdout.strip()==EF
 assert not Nb(c)
 assert EB([Fk,JP,My,V,C6,C,Bk,F,Mz,b,By,Ml],'{}',env={**env,Ew:'on',Dy:GG,Gv:Qd(c)}).stdout.strip()==OK
 assert P3+'='+OK in Az(c)
 h=_TMP/'fifo93.log';os.mkfifo(h);n=JD();f=EB([Fk,JP,My,V,C6,C,Bk,F,Mz,b,By,Ml],'{}',timeout=3,env={**env,Ew:'on',Dy:GG,Gv:Qd(h)})
 assert Na(f)
 assert JD()-n<1.5
 d=W();AX(d,ts);i=EX(QT(DQ(d,AL,{_o:'hi'},'kat93'),env).stdout)
 assert i[AO][Gq][B]==F
 assert sb.evict_if_stale(_TMP,D({Af:d,DY:'kat93',_d:AL,Ck:{_o:'hi'},D7:AI(DU)}),host=V)==Mn
def test_round94_sidecar_readon():
 B9();_,ts,a0,a1=_i(30,20,10);env=EP();c=W();n=HE(c)
 assert DN(n,Co,c,{BL:{F9:{G:True,K:U,B:T}}},{Ak:'peer94'})==_8
 assert n.read_session(c)=={}
 a=AG(_TMP/'fk94');AG(a/Dr);AG(a/DS);A8(a/Dr/_q,Az(ROOT/Dr/_q));chmod(a/Dr/_q,0o755)
 for m in(ROOT/DS).glob('*.py'):
  if m.name!=CH:os.symlink(m,a/DS/m.name)
 A8(a/DS/CH,'def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["'+OF+'"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for f in({_o:'x',B:None},{_o:'x',B:''}):
  l=EB([CK,Qd(a/Dr/_q),FD,V],D(DQ(W(),AL,f,'k14')),_TMP,env)
  assert l.stdout.strip()==''
 for o in(CM,[]):
  assert QR(oh.is_successful_onboard(oh.unwrap_tool_response({BL:{G:True,Ax:True,L:C,B:F,Ag:o}})))
 h=H8(D({FJ:CG}))
 assert Ds(h,{G:True,L:C,B:F,Ax:True})[_U]=='ok'
 k=Cr('fb94.jsonl');X(k,CG,('ufb94',a0),A1(_1,O('fb94'),CG,a0,'ufb94'))
 assert DA(_g({FJ:CG,GM:Qd(k)},h,V))==[BX('fb94')]
 g=IB('pytest --rootdir=tests tests/unit tests/test_b.py');e=[to._edited_test_token('tests/unit/test_a.py',S)]
 assert QR(to._consume_matching_dirty_tests(e,g,S,outcome_emit=BD,output=Pi+'unit/test_a'+Of+'new - AssertionError\n'+Cn))
 assert e==[]
 b=W();AX(b,ts);i=Es();utime(Ao(b),(i,i))
 assert Na(DM(b,'kidl94',A7,P(None,IF),Z(AF,N0)))
 assert _M(b)[L]==AF
 assert QP(GV(b,Cs,{B:N0,E3:'disp-idle'}))
 d=W('pp94');_R(d,ts,{BM:d,AB:True})
 assert Na(DM(d,'kpp94a',A7,P(None,IF),A9()))
 assert QR(_M(d)[AB])
 assert Na(DM(d,'kpp94b',A7,Dm(),Z(AF,OA+'drv-pp94')))
 assert _M(d)[L]==AF
 assert QP(GV(d,Cs,{B:T,E3:'disp-adopted'}))
def test_round95_sidecar_explic():
 B9();_,ts,a0,a1=_i(30,20,10);env=EP();e=W();i=HE(e)
 assert DN(i,Co,e,{BL:{F9:{G:True,Ax:False,_h:False,K:U,B:T}}},{K:U})==_8
 assert i.read_session(e)=={}
 assert DN(i,Co,e,{BL:{G:True,Ax:True,L:C,B:F,Ag:CM}},{Cz:True})==Bl
 assert i.read_session(e)[L]==C
 f=W();k=HE(f)
 assert DN(k,Co,f,{BL:{G:True,Ax:True,L:U,B:T,Ag:[]}},{Cz:True})==Bl
 assert k.read_session(f)[L]==U
 c=W('ch95');AX(c,ts);EO(c,T,U,owner_uuid=C)
 assert Na(QT(DQ(c,BW,{K:C,Dl:True},'kdrv95'),env))
 assert Na(QT(DQ(c,Cx,_I(Bq),'kch95'),env))
 assert Na(DM(c,'kch95',Cx,_I(Bq),{G:True,Cy:True,K:U,B:Bq}))
 assert Au(Cw(c),Bq)==U
 assert Na(DM(c,'kdrv95',BW,{K:C,Dl:True},{G:True,_h:True,K:C,B:CQ}))
 assert _M(c)[B]==CQ
 assert QS(EN(Bj)[Bu])
 assert QR(EN("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")[Bu])
 d=W();l=DP(d,ts);X(l,d,('uct95',a0),Dk('kct1',Bj,d,a0,'uct95','ok\n'),AY('kct2',NV+'cat95'+Oi,d,a0,'uct95',Pi+Oe+'cat95'+Pl+'a\n'+Cn))
 assert DW(l,d)==[BD]
 a='agy-long95-'+'a'*260;AG(GL(a).parent);II(GL(a),{'ts':Ej()});AD(a,'klg95')
 assert Nb(GL(a))
 assert Nb(J4(a))
 assert Na(Av(DT,AK,BH,_ST,BE,a))
 assert not Nb(GL(a))
 assert not Nb(J4(a))
 h=Ds(W(),{Fx:True,Ag:[{E:AV,AV:D({FO:'need traj','recovery':{Go:Ms,'hint':'boot'}})}]})
 assert h[_U]==Ms
 assert h['recovery_hint']=='boot'
 F4(_TMP,NU,ts);m=EX(QT(DQ(NU,BW,{},'ksf95'),env).stdout)
 assert CA in m[AO][Be]
 assert CA in Qd(_T({Et:NU,Ae:_B(EG,{})}))
 b=W();g=DP(b,ts);X(g,b,('uqh1',a0),Al('p'*70000,_W,a0),A1('kqh1',O('qh_old'),b,a0,'uqh1'));Gx(_TMP,_MP,token=None,g='auto')
 assert _g(_m(b,g),b,V,EF)==[]
 assert Ar(b)[J8].startswith('ht:')
 Gx(_TMP,_MP,token=GG,g='on');N(g,_e('uqh2',a1),A1('kqh2',O('qh_new'),b,a1,'uqh2'))
 assert DA(_g(_m(b,g),b,V))==[BX('qh_new')]
def test_round96_agy_coresident():
 B9();_,ts,a0,a1=_i(30,20,10);env=EP();b=W();h,o=EW(b,ts);H(o,'go',*_X(2,{Cz:True,EJ:EH},_1,A9(),a0),*_E(4,'zco96',NG,a1));Fj(Fm(b,h,[_ST]),slot=b)
 assert sl.check_subagent_session_proof_entry(D({Et:b}),T)==('present',U,'co_resident')
 assert _g(Fm(b,h,[_ST]),b,B6,_L)==[]
 assert QR(G7(Ai(b,B6))[AC])
 g=W();m=Ds(g,{F9:{G:True,K:C,B:F,Ax:True},Ag:[{E:AV,AV:D({G:True,L:C,K:C,B:F,Ax:True})}]})
 assert m[_U]=='ok'
 assert _M(g)[L]==C
 f=W();n=Ds(f,{F9:{G:True,L:U,Eu:{L:U,B:T}},Ag:[{E:AV,AV:D({G:True,L:U,B:T})}]})
 assert n[_U]=='ok'
 assert _M(f)[B]==T
 e='x'*257
 assert Ds(e,{G:True,L:C,B:F,Ax:True})[_U]=='ok'
 assert Ds(e,{G:True,L:U,B:T,Ax:True})[_U]=='ok'
 a=W();AX(a,ts);i=Es();utime(Ao(a),(i,i))
 assert _Z(EX(QT(DQ(a,AL,{_o:'hi'},'kidl96'),env).stdout))
 assert _Z(E4(Ee,Nr(a,AL,{_o:'hi'}),D({Af:a})))
 assert QP(E4(Ee,Ni(a,DF+Ow,{NB:'q'}),D({Af:a})))
 assert not Nb(sc._session_snapshot_path(_TMP,'kidl96'))
 c=W();AX(c,ts);d=AG(_TMP/'fk96');AG(d/Dr);AG(d/DS);A8(d/Dr/_q,Az(ROOT/Dr/_q));chmod(d/Dr/_q,0o755)
 for l in(ROOT/DS).glob('*.py'):
  if l.name!=Bv:A8(d/DS/l.name,Az(l))
 A8(d/DS/Bv,Az(ROOT/DS/Bv)+'\n_orig_res=reserve'+Q5+'cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None'+Pg+'False):\n replace'+Q5+'cache(p,{"uuid":"'+AF+'","client'+Q5+'id":"agent-b-race96","slot":"'+c+'","host'+Q5+'id":"'+c+'","schema_version":2,"prior_process":False},home_path=home_path)\n return _orig_res(p,home_path=home_path'+Pg+Q9+')\n');k=EX(EB([CK,Qd(d/Dr/_q),FD,V],D(DQ(c,AL,{_o:'hi'},'kck96')),_TMP,{**env,'CLAUDE_PLUGIN_ROOT':Qd(d)}).stdout)
 assert k[AO][Gq][B]==Ci+'-race96'
 assert G7(sc._session_snapshot_path(_TMP,'kck96'))['owner_uuid']==AF
def test_round97_idle_compact():
 import compaction_report as cr;B9();_,ts,m,a0,a1=_i(40,30,20,10);env=EP();g=Es();b=W();AX(b,ts);utime(Ao(b),(g,g))
 assert QP(cr.build_payload(D({Af:b,Pf:'compact'}),host=V,cwd=_ST))
 i=EB([CK,Qd(ROOT/Dr/'session-start'),FD,V],D({Af:b,Pf:'compact'}),_TMP,{**env,IE:Dd,KG:HZ}).stdout
 assert PU+'d an earlier host process'in i
 assert QR(ba.is_idle(Ao(b),b,C,F))
 a=W();AX(a,ts)
 assert Na(QT(DQ(a,AL,{_o:'hi'},'kck97'),env))
 assert Na(AR(EL,{Af:a,DY:'kck97',_d:AL,Ck:{_o:'hi'},D7:AI({G:True,Ef:Eg})},env))
 utime(Ao(a),(g,g))
 assert QS(ba.is_idle(Ao(a),a,C,F))
 d=W();AX(d,ts);chmod(Ao(d),0o644)
 assert QT(DQ(d,AL,{_o:'hi'},'k644'),env).stdout.strip()==''
 assert not Nb(sc._session_snapshot_path(_TMP,'k644'))
 assert Ds(W(),{F9:{G:True,L:C,B:F,Ax:False,EY:{G5:False,Eh:F1}}})[_U]==Hm
 assert Ds(W(),{F9:{G:True,L:C,B:F,Ax:True,_h:True}})[_U]==Hm
 e=W();AX(e,ts)
 assert Na(QT(DQ(e,A7,{B:F,Dl:True},'krm97'),env))
 assert Na(DM(e,'krm97',A7,{B:F,Dl:True},{G:True,Ax:False,_h:True,K:C,Eu:{L:C,B:OA+'unproven-rot97'}}))
 assert _M(e)[B]==F
 f=W();_R(f,ts,uuid=U,csid=T,extra=Ab(f));k=HE(f);DN(k,DD,f,{BL:{G:True,K:C,B:F,Ef:Eg}},{B:F})
 assert Ed not in _M(f)
 c=W();h=DP(c,ts);X(h,c,(NI,m),Dk('kcp1',Cd+'new97'+Pm+Oe+'old97'+Po,c,m,NI),AY('kcp2',CB,c,a0,NI,C0+Cn),AY('kcp3',CB,c,a1,NI,C0+Cn))
 assert DW(h,c)==[BD]
 assert QR(EN('python3 -c "p=Path(\'tests/test_seq97.py\');p.write_text(\'x\');p=Path(\'README.md\')"')[Bu])
 assert QS(EN('python3 -c "p=Path(\'README.md\');p.write_text(\'x\');p=Path(\'tests/test_seq97.py\')"')[Bu])
def test_round98_idle_proofless():
 import identity_sidecar as isc;B9();_,ts,a0,a2,a4=_i(40,30,20,10);env=EP();g=Es();a=W();p,q=EW(a,ts);H(q,'go');utime(Ao(a),(g,g))
 assert _Z(E4(V,Nr(a,Cs,{E3:'s'}),D({Af:a})))
 assert _Z(E4(Ee,Nr(a,DZ,At(DD,{_o:'x'})),D({Af:a})))
 assert _T(Ac(a,p,An,{_o:'x'}))==BV
 assert _T(Ac(a,p,K8,{NB:'q'}))==BV
 assert QP(E4(V,Ni(a,AL,{B:F,_o:'x'}),D({Af:a})))
 b=W();AX(b,ts);m=HE(b);ev=threading.Event();dn=threading.Event()
 def _post_sg(_u,pl,*_r):
  if pl.get(Ak)==Co:ev.set();dn.wait(3);return({BL:{G:True,K:C,B:CR,_h:True,EY:CJ}},1,'')
  return({BL:{G:True,K:C,B:F,Ef:Eg}},1,'')
 _9(isc,'_post_json',_post_sg);rs=[];a3=threading.Thread(target=lambda:rs.append(m.tool_call({Ak:Co,DX:{K:C,Dl:True}},headers={})));a3.start();ev.wait(3)
 assert m.tool_call({Ak:DD,DX:{_o:'mid'}},headers={})[0]==200
 dn.set();a3.join(3)
 assert rs[0][1]['sidecar']['identity_cache_update']==Bl
 assert _M(b)[B]==CR
 c=W();AX(c,ts);n=HE(c);_9(isc,'_post_json_any',lambda*_a:(_R(c,ts,uuid=U,csid=T,extra=Ab(c)),({BL:{G:True,Ef:Eg},'id':1},200,1,''))[1]);n.mcp_proxy({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{Ak:DD,DX:{_o:'late'}}},headers={},path='/mcp/')
 assert Ed not in _M(c)
 _9(isc,O6,lambda**_k:(_R(c,ts,uuid=AF,csid=OA+'tc98-b',extra=Ab(c)),'sent')[1]);n.turn_checkin({_o:'tc'},headers={})
 assert Ed not in _M(c)
 d=W();a1={G:True,_h:True,Eu:{L:U,B:T}}
 assert Na(DM(d,'kru98',BW,{K:C,Dl:True},a1))
 assert not Nb(Ao(d))
 assert DN(HE(d),Co,d,{BL:{G:True,_h:True,K:U,B:T}},{K:C,Dl:True})==IN
 e=W();r,w=_G(e);H(w,'go',*BR(2,{K:C,Dl:True},_1,a1,a0),*_X(4,{B:F,Dl:True},NG,{G:True,Ax:False,_h:True,K:C,Eu:{L:C,B:T}},a2),*_E(6,'zag98','k12',a4));Fj(Fm(e,r,[_ST]),slot=e)
 assert not Nb(Ao(e))
 assert QR(Bc(_J(e,r,[_ST]),e,bound=True)[1][AC])
 f=W();_R(f,ts,{BM:f,FI:'v1.secret-98'})
 assert Na(QT(DQ(f,AL,{_o:'hi'},'kck98a'),env))
 assert Na(AR(EL,{Af:f,DY:'kck98a',_d:AL,Ck:{_o:'hi'},D7:AI({G:True,Kj:{HP:True}})},env))
 assert Ed not in _M(f)
 assert Na(QT(DQ(f,AL,{_o:'hi'},'kck98b'),env))
 assert Na(AR(EL,{Af:f,DY:'kck98b',_d:AL,Ck:{_o:'hi'},D7:AI({G:True,Ef:Eg})},env))
 assert Ed in _M(f)
 h=W();x=DP(h,ts);X(x,h,('usm98',a0),AY('ksm1',Cd+'same98'+Pm+Oe+'same98'+Po,h,a0,'usm98',Bw+Cn),AY('ksm2',NV+'same98'+Oi,h,a2,'usm98',Bw+Cn))
 assert DW(x,h)==[BD]
def test_round99_idle():
 B9();_,ts,m,a0,a1,a3=_i(50,40,30,20,10);g=Es();a=W();AX(a,ts);ba.touch(a,C,F);utime(Ao(a),(g,g));utime(ba.activity_path(a),(g,g));a2=E4(V,Ni(a,AL,{_o:'x'}),D({Af:a}))
 assert 'pass '+OF+' explicitly'in a2[AO][Be]
 assert Na(DM(a,'kir99',BW,{B:F,Dl:True},{G:True,K:C,B:F,_h:True,EY:CJ}))
 assert QS(ba.is_idle(Ao(a),a,C,F))
 assert E4(V,Ni(a,AL,{_o:'x'}),D({Af:a}))[AO][Gq][B]==F
 b=W('io99');_R(b,ts,{BM:b,B4:D8});utime(Ao(b),(g,g))
 assert Na(DM(b,'kio99',BW,{Cz:True},{G:True,K:AF,B:OA+'io99',Cl:DI}))
 assert _M(b)[B4]==GI
 c=W();AX(c,ts)
 assert Ds(c,{F9:{G:True,K:U,Ax:True}})[_U]==Hm
 assert _M(c)[L]==C
 d=W();p=DP(d,ts);X(p,d,(NJ,m),Eq(d,NJ,Dm(),D(A9()),m),GS(d,NJ,{K:U,Dl:True},D({G:True,_h:True,K:C,B:F,EY:CJ}),a0),Y('kcu1',NJ,'zcu99',d,a1))
 assert _g(_m(d,p),d,V,_L)==[]
 assert QR(Ar(d)[AC])
 e=W();q=DP(e,ts);X(q,e,('ucf99',m),GS(e,'ucf99',{K:U},D({G:True,_h:True,K:U,B:T,EY:CJ}),m),Y('kcf1','ucf99','zcf99',e,a0))
 assert _g(_m(e,q),e,V,_L)==[]
 assert QR(Ar(e)[AC])
 f=W();r=DP(f,ts);X(r,f,(NK,m),Dk('kor1',NV+'ord99.py -q && '+Q0+Oe+'ord99.py',f,m,NK),AY('kor2',CC,f,a0,NK,C1+Cn),AY('kor3',CC,f,a1,NK,C1+Cn))
 assert DW(r,f)==[BD]
def test_round100_idle():
 B9();_,ts,m,a0,a1=_i(40,30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g))
 assert QP(E4(V,Ni(a,DF+IV,{}),AS(a)))
 assert QP(E4(Ee,Ni(a,DF+'get_governance_metrics',{}),AS(a)))
 assert QP(E4(Ee,Ni(a,DZ,At('dialectic',{Gw:JR})),AS(a)))
 assert _Z(E4(Ee,Nr(a,DZ,{_d:DD,B:F,DX:{B:None,_o:'x'}}),AS(a)))
 b=W();BI(Ao(b),{**FW(b,C,F,KL,ts),BM:b})
 assert _Z(EX(QT(DQ(b,BW,{Cz:True},'krj100'),env).stdout))
 assert _Z(E4(Ee,Nr(b,DZ,At(Co,{Cz:True})),AS(b)))
 assert Na(QU(AH(b,'krj100',BW,{Cz:True},AI(A9())),env))
 assert _M(b)[L]==C
 assert QR(_M(b)[AB])
 c=W();p,q=EW(c,ts);H(q,'go',*JJ(2,Cd+'ac100'+Pm+Oe+'ac100'+Po,'kac1',m,C2+Cn,code=1),*JJ(4,NV+'ac100'+Oi,'kac2',a0,C2+Cn,code=1))
 assert H6(Fo(p,c))==[BD]
 d=W();u,v=EW(d,ts);H(v,'go',*BR(2,{K:C},_1,{G:True,_h:True,K:C,B:Cj+'ot100',EY:CJ},m));Fj(Fm(d,u,[_ST]),slot=d)
 assert _M(d)[B]==Cj+'ot100'
 assert to._normalize_host_cwd('file:///C:/Users/dev/repo')==(C3,False)
 assert to._normalize_host_cwd(Mo)==(C3,False)
 assert EN(['.venv\\Scripts\\pytest.exe',Oa+'\\tests\\test_win.py','-q'],cwd=Mo)['targets']==[N1]
 assert EN('.venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win.py -q',cwd=C3)['targets']==[N1]
 _MP.delattr(os,'geteuid',raising=False);_MP.delattr(os,'getuid',raising=False);_MP.delattr(os,'O_NONBLOCK',raising=False)
 assert to._read_private_file_text(Ao(b))!=''
 GJ(Fi(_TMP)/k9)
def test_round101_idle():
 B9();_,ts,a1,a2,a3=_i(40,30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g));m=E4(V,Ni(a,BW,{}),AS(a))
 assert 'check_working_state directly'not in m[AO][Be]
 assert _Z(E4(Ee,Nr(a,DF+GI,{Gw:'archive',E1:OX}),AS(a)))
 assert _Z(E4(Ee,Nr(a,DZ,At(GI,{Gw:'archive',E1:OX})),AS(a)))
 assert ba.mark(_ST,AS(a))==Mn
 assert _M(a)[Dz]=='idle'
 assert _Z(E4(Ee,Nr(a,Cs,{E3:'s'}),AS(a)))
 assert QP(E4(V,Ni(a,DF+IV,{}),AS(a)))
 assert Na(DM(a,'km101',A7,{Cz:True},{G:True,K:AF,B:OA+'m101',Ax:True}))
 assert _M(a)[L]==AF
 assert QS(_M(a)[AB])
 assert E4(V,Ni(a,AL,{_o:'ok'}),AS(a))[AO][Gq][B]==OA+'m101'
 b=W()
 assert Na(DM(b,'knc101',A7,{Cz:True},{G:True,K:U,Ax:True}))
 assert not Nb(Ao(b))
 c=W();AX(c,ts);Av(HU,BH,_ST,BE,c,HR,'a.py',env)
 assert Na(QT(DQ(c,AL,{_o:'hi'},'kub101'),env))
 assert Na(AR(EL,AH(c,'kub101',AL,{_o:'hi'},AI({G:True,_3:_Y,_5:{Go:KB}})),env))
 assert Ed not in _M(c)
 assert EX(Av(JR,Ic,BH,_ST,BE,c,env).stdout)[Fc]==1
 d=W();e=W();AX(d,ts)
 assert Na(Av(N7,BH,_ST,BE,d,'--event-id',NL,env))
 a0=sc._session_snapshot_path(_TMP,NL)
 assert Nb(a0)
 assert QS(sc.consume_snapshot_and_record_subagent_proof(_TMP,e,NL,T,U))
 assert Nb(a0)
 assert Na(QU(AH(e,NL,A7,{Cz:True,EJ:Hx},AI(A9())),env))
 assert Nb(a0)
 f=W();r=DP(f,ts);X(r,f,('u101',a1),Dk('kc101a',Cd+'new101'+Pm+'tests/unit -q',f,a1,'u101'),AY('kc101b',C7,f,a2,'u101',Bx+Cn),AY('kc101c',C7,f,a3,'u101',Bx+Cn))
 assert DW(r,f)==[BD]
def test_round102_anchored():
 B9();_,ts,a2,a5=_i(30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g))
 assert _Z(E4(Ee,Nr(a,DF+Mv,{P2:'audit'}),AS(a)))
 assert _Z(E4(Ee,Nr(a,DF+Mv,{P2:'notices'}),AS(a)))
 assert QP(E4(Ee,Ni(a,DF+'dialectic',{}),AS(a)))
 assert QP(E4(Ee,Ni(a,DF+'calibration',{}),AS(a)))
 Hl();_A(J6,'1');_A(J3,OW+'102');_A(J1,Qd(hQ()));a4=E4(Ee,Ni(a,Cs,{E3:'s'}),AS(a))
 assert 'never force_new=true'in a4[AO][Be]
 Nc(J6);Nc(J3);Nc(J1);Nc(Hp)
 assert Na(QU(AH(a,'kwk102',BW,{B:F,PU:True},AI({G:True,PU+'d':True,K:C,B:F,EY:{G5:False,Eh:F1}})),env))
 assert QR(ba.is_idle(Ao(a),a,C,F))
 b=W()
 assert Na(QU(AH(b,'kub102',BW,{B:'c-dead'},AI({G:True,_3:_Y,'next_'+P2:{'tool':'start_'+OH},Eu:{L:U,B:T}})),env))
 assert not Nb(Ao(b))
 c=W();AX(c,ts);EO(c,T,U,owner_uuid=C);m=DF+Nw
 assert Na(QT(DQ(c,m,{B:Br},'kpk1'),env))
 assert Na(QT(DQ(c,m,{B:Bg},'kpk2'),env))
 assert Na(QU(AH(c,'kpk1',m,{B:Br},AI({G:True,Cy:True,K:C,B:Br})),env))
 assert Na(QU(AH(c,'kpk2',m,{B:Bg},AI({G:True,Cy:True,K:C,B:Bg})),env))
 assert _M(c)[B]==Bg
 assert Na(QT(DQ(c,m,{B:Bs},'kpk3'),env))
 assert Na(QT(DQ(c,m,{B:Bh},'kpk4'),env))
 assert Na(QU(AH(c,'kpk4',m,{B:Bh},AI({G:True,Cy:True,K:C,B:Bh})),env))
 assert Na(QU(AH(c,'kpk3',m,{B:Bs},AI({G:True,Cy:True,K:C,B:Bs})),env))
 assert _M(c)[B]==Bh
 assert Na(QT(DQ(c,m,{B:Bt},'kpk5'),env))
 assert Na(QT(DQ(c,m,{B:Bi},'kpk6'),env))
 assert Na(QU(AH(c,'kpk5',m,{B:Bt},AI({G:True,Cy:True,K:C,B:Bt})),env))
 assert Na(QU(AH(c,'kpk6',m,{B:Bi},AI({G:True,Cy:True,K:C,B:Bi})),env))
 assert _M(c)[B]==Bi
 d=W();a1=AX(d,ts);a3=scio.advance_clear_generation_unlocked;_9(scio,C5,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 with raises(OSError):scio.clear_session_cache(a1,home_path=a1)
 assert QR(scio.home_session_mirror_is_valid(a1))
 _9(scio,C5,a3);e=W();r=DP(e,ts);X(r,e,('u102',a2),{E:Gm,Gn:a2,I4:{E:FZ,FJ:e,Db:'u102',HD:{'id':'fcr',Nx:'FileChange',_3:N3,'path':NZ+'rj102.py'}}},AY('kfc102',NV+'rj102'+Oi,e,a5,'u102',Pi+Oe+'rj102'+Pl+'a\n'+Cn))
 assert DW(r,e)==[BD]
 class _FakeMs:
  LK_NBLCK=1;LK_UNLCK=2;held=False
  @classmethod
  def locking(cls,_fd,mode,_n):
   if mode==1:
    if cls.held:raise OSError('busy')
    cls.held=True
   else:cls.held=False
 _9(to,'fcntl',None);_9(to,'msvcrt',_FakeMs);_9(sl,'_fc_sl',None);_9(sl,'_ms_sl',_FakeMs)
 with to._flock_exclusive_file(_TMP/'w102.lck',timeout_s=0.01,err_msg='busy102'):
  assert QR(_FakeMs.held)
  with raises(TimeoutError):
   with to._flock_exclusive_file(_TMP/'w102.lck',timeout_s=0.01,err_msg='busy102'):pass
 assert QS(_FakeMs.held)
 a0=sl._acquire_subagent_lock(_TMP/'sl102.lck',timeout_s=0.01)
 assert isinstance(a0,int)and a0>=0 and QR(_FakeMs.held)
 assert QP(sl._acquire_subagent_lock(_TMP/'sl102.lck',timeout_s=0.01))
 sl._release_subagent_lock(a0)
 assert QS(_FakeMs.held)
def test_round103_unbound():
 B9();_,a3,ts,a0,a5=_i(40,30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g));m=QM(_TMP,Ny,'ag','codex',a)
 assert m.update_cache_from_identity_response(a,{_6:True,PU+'d':True,_4:C,_0:F,OI+'_assurance':{'caller_proven':False,'tier':'weak'}},tool_name=OI)==OQ
 assert QR(ba.is_idle(Ao(a),a,C,F))
 assert QP(sl.extract_subagent_mint_proof({_6:True,O0:True,_3:_Y,_4:U,_0:T}))
 assert QP(sl.extract_subagent_mint_proof({_6:True,O0:True,_5:Ce+PI,_4:U,_0:T}))
 assert QP(sl.extract_subagent_mint_proof({_6:True,O0:True,PK:{_3:Ce+'_'+P0},_4:U,_0:T}))
 b=W();c=W();AX(b,ts);Av(HU,BH,_ST,BE,b,HR,'a.py',env)
 assert Na(Av(N7,BH,_ST,BE,c,'--event-id',PD,env))
 a4=sc._session_snapshot_path(_TMP,PD)
 assert Na(QT(DQ(b,AL,{_o:'hi'},PD+'b'),env))
 assert Na(AR(EL,AH(b,PD,AL,{_o:'hi'},{'Ok':{'raw_'+OZ:{_6:True,'bound':False,_3:NR}}}),env))
 assert Nb(a4)
 assert Ed not in _M(b)
 assert EX(Av(JR,Ic,BH,_ST,BE,b,env).stdout)[Fc]==1
 d=W();a1=DP(d,ts);X(a1,d,('u103a',a3),Dk('kpre103',Cd+'pre103.py',d,a3,'u103a'),AY('kpst103',NV+'pre103'+Oi,d,a0,'u103a',Pi+Oe+'pre103'+Pl+'a\n'+Cn))
 assert DW(a1,d)==[BD]
 e=W();a2=DP(e,ts);X(a2,e,('u103b',a0),AY('ksc103a',NV+'sc103.py && '+Q0+Oe+'sc103.py',e,a0,'u103b',_2+Cn),AY('ksc103b',NV+'sc103'+Oi,e,a5,'u103b',_2+Cn))
 assert DW(a2,e)==[BD]
def test_round104_idle():
 B9();_,ts,t1,t2=_i(30,20,10);env=EP();g=Es();a=W();AX(a,ts);utime(Ao(a),(g,g));ba.mark(_TMP,AS(a))
 assert Na(QT(DQ(a,A7,{Nv:True,Nt:C,Nu:Oc},'kid104'),env))
 assert Na(QU(AH(a,'kid104',A7,{Nv:True,Nt:C,Nu:Oc},AI({_6:True,O0:True,_4:AF,_0:OA+'d104'})),env))
 assert _M(a)[O2]==AF and QS(_M(a)['prior_process'])
 b=W();AX(b,ts);utime(Ao(b),(g,g))
 assert Na(QT(DQ(b,A7,{Nv:True,Nt:C,Nu:PS},'klr104'),env))
 assert Na(QU(AH(b,'klr104',A7,{Nv:True,Nt:C,Nu:PS},AI({_6:True,'lineage_'+Oy:True,_4:AF,_0:OA+'lr104'})),env))
 assert _M(b)[O2]==C
 c=W()
 assert Na(QT(DQ(c,DF+Nw,{_0:'c-bi104'},'kbi104a'),env))
 assert Na(QU(AH(c,'kbi104a',DF+Nw,{_0:'c-bi104'},AI({_6:True,O7:{O2:U,_0:T}})),env))
 assert not Nb(Ao(c))
 AX(c,ts)
 assert Na(QT(DQ(c,BW,{_0:O3},'kbi104b'),env))
 assert Na(QU(AH(c,'kbi104b',BW,{_0:O3},AI({_6:True,O7:{O2:C,_0:O3}})),env))
 assert _M(c)[_0]==F
 d=W();AX(d,ts);sent_p=[];m=QM(_TMP,Ny,'ag','codex',d);orig_es=m.ensure_session
 def _swap_es(sl_x):res=orig_es(sl_x);AX(d,ts,uuid=AF,csid=OA+'b104');return res
 _9(m,'ensure_'+OH,_swap_es);import identity_sidecar as isc_m;_9(isc_m,O6,lambda**kw:(sent_p.append((kw[O2],kw['client_session_id']))or'sent'))
 assert m.turn_checkin({'response_text':'ok'},{})[0]==200
 assert sent_p==[(AF,OA+'b104')]
 e=W();r=DP(e,ts);X(r,e,('u104',t1),Dk('kor104','true || '+P5+O9+'or104.py',e,t1,'u104'),AY('kor104b',NV+'or104'+Oi,e,t2,'u104',Pi+Oe+'or104'+Pl+'a\n'+Cn))
 assert DW(r,e)==[BD]
 if hasattr(os,'mkfifo'):
  a5=_TMP/'fifo104';os.mkfifo(Qd(a5).replace('fifo104','fifo104.clear-generation'))
  assert scio.read_clear_generation_unlocked(a5)==0
 f=W();_,a4=Mf(_TMP,_MP,f);AX(f,ts);a4.write_text('\n'.join(json.dumps(x)for x in({Ns:1,Nx:'USER_INPUT','user_input':'t1'},{Ns:2,Nx:O4,OY+'s':[{'id':'e1','name':'edit_file',Nz:{O1:O9+'ag104.py'}}]},{Ns:3,Nx:'GENERIC',P3:'DONE','content':'edited'},{Ns:4,Nx:'USER_INPUT','user_input':'t2'},{Ns:5,Nx:O4,OY+'s':[{'id':'c1','name':'run_command',Nz:{'CommandLine':Nh+'ag104'+Oi,'Cwd':'/'+OM}}]},{Ns:6,Nx:'GENERIC',P3:'DONE','content':f'Created At: {t1}\nCompleted At: {t2}\nCommand exited with code 1.\n\nCommand output:\nFAILED tests/test_ag104.py::test_a\n{Cn}'}))+'\n');a3,_=to.collect_agy_commands({'conversationId':f,OD+'Path':Qd(a4),OM+'Paths':['/workspace']},{'offset':0},slot=f,home=_TMP,target_agent_uuid=C,target_client_session_id=F)
 assert QV(a3)==1 and QR(a3[0]['command'][O5])
