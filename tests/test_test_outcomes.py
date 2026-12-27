'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;z='32cf1877-8670-465e-bae5-9357c1a96f14';C='c9e0ec04-30e8-42cf-b771-362e159bab5e';F='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;import identity_sidecar as isc_m;FC=time;JU=scio.update_session_cache;IS=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;B='client_session_id';S='/workspace';K='agent_uuid';Kp,BY,BZ,AC,AW,B5,Af,Ba,AB,BH,_j,Dy,D6,Et,B4,Ad,_q,CS,Dz,Ck,D7,DY,_d,Ho,EF,HF,EY,Eu,F9,EZ,DF,DH,D8,Ea,Ag,EC,DR,Cl,EH,GA,AO,DX,GW,FD,Co,DD,Do,_o,AZ,Eb,BE,Ae,_U,BB,BM,_h,Bd,E0,FE,Hp,FA,AK,GX,FF,Dp,E1,E2,GB,G5,FG,Ax,FH,EI,IO,Da,IU,FI,EJ,BD,AF,FX,Ev,JV,FY,GY,GC,HH,BU,Hq,Hr,FJ,GZ,Ga,IV,GD,FZ,Fa,Ec,FK,Fb,HI,Ew,IW,BL,Gb,EK,Fu,Hs,Ht,Db,DI,GE,HJ,Hu,IX,Hv,Ex,Fv,GF,Dl,E3,GG,EL,Gc,_f,_l,A5,Cm,AA,Cy,_v,Hw,Ak,Fw,Hx,JW,Ey,Ez,HK,Cz,FL,HC,DS,FM,HL,Gd,HM,IY,JX,AV,IZ,IP,Ed,Hy,Ee,Fc,Ia,Ge,Hz,Gf,I0,Ib,Ic,Id,Ie,Dc,IQ,Fd,HN,HO,I1,JY,HP,Gg,If,JZ,Ja,Gh,FN,DT='-1111-4222-8333-444444444444`schema_version`start_session`foreign_tainted`resolved_after_s`%Y-%m-%dT%H:%M:%SZ`session_id`step_index`prior_process`--workspace`test_passed`UNITARES_OPERATOR_TOKEN`bind_session`conversationId`onboard_origin`run_command`pre-governance-call`post-identity`prior_process_reason`tool_input`tool_response`tool_use_id`tool_name`ambiguous_output`skip_disabled`lineage_state`identity_assurance`bound_identity`structuredContent`mcp_unitares-governance_`mcp__unitares-governance__`unitares-governance`harness_backstop`server_rejected`content`decision`PLANNER_RESPONSE`identity_status`explicit`MAX_GAP_BIND_SCAN_BYTES`hookSpecificOutput`arguments`retryable_failure`--host`identity`sync_state`cache_bound_at`response_text`targets`.system_generated`--slot`toolCall`status`permissionDecision`host_session_id`resumed`overwrite`completed`CommandExecution`UNITARES_HOOK_HOST_PID`bound_at`session`prefix_verify_next_block`scan_incomplete`detail`agent_id`session_123`_explicitly_unproven`caller_proven`utf-8`is_new`_step_bound_at`antigravity`parent_agent_id`USER_INPUT`session_cache.py`continuity_token`spawn_reason`test_failed`22222222-2222-4222-8222-222222222222`command`session.123`_state_lock`slot_collision`ambiguous_compound`disabled_skip_until_offset`_recompute_prefix_shas_for_rewinds`offset`2026-12-25T12:00:01+00:00`2026-12-25T12:00:00+00:00`thread_id`/workspace/repo-a`credentials_withheld`check_working_state`rebind_refused`item_completed`session+123`user_input`output.txt`outcome_type`rejected_host_proc`UNITARES_TEST_OUTCOMES`UNITARES_OPERATOR_TOKEN_FILE`result`aggregated_output`allow`SYSTEM_MESSAGE`cursor_prefix_sha256`UNITARES_SECRETS_ENV`turn_id`created`_non_binding`rejected_binding`session_resolution_source`2026-12-25T11:59:00+00:00`orchestrated_resume`response`scope_keys`review.demo`resume`summary`op-token`post-checkin`completed_at`none`emit`tool`slot`sent`bound`deny`failed`name`--json`subagent`./scripts/dev/test-cache.sh --quick`call_id`RUNNING`_positive_mint`force_new`exit_code`kwargs`scripts`GENERIC`resume_failed`cold_gap_scan`agent-current`rejected_coincidental`_superseded_by_in_turn_eviction`text`GAP_SCAN_CHUNK_BYTES`session_1`last_checkin_ts`completed_at_ms`claude`edit_count`_PREFIX_BLOCK_BYTES`UNITARES_OUTCOME_UNIX_SOCKET`/usr/bin:/bin:/usr/local/bin`transcriptPath`requested_csid`explicit_client_session_id`milestone`file:///workspace`ANTIGRAVITY_APP_DATA_DIR`kind`pao`device`tool_calls`compaction`item_started`_server_proven_identity`refused`sessions`XDG_CONFIG_HOME`observed_injected_csid`file:///workspace/repo`UNITARES_OUTCOME_TOKEN`steps`clear'.split('`');Ig,HQ,Gi,I2,I3,HR,Jb,EM,HS,Jc,Fe,FO,Ef,Eg,I4,GH,Kq,Ih,Ii,Jd,Je,Jf,HT,Ji,Jj,HD,HU,TMO,HV,Jk,Jl,Jm,Gj,Ij,Ik,Il,Kr,I5,I6,Im,Jn,Jo,In,Io,Jp,Kj,Jq,Kk,HW,HX,HY,Eh,Gk,Ks,I7,Fx,I8,Jr,BT,Ei,Cp,ED,B6,G6,HZ,Js,Fg,Gm,Gn,Fh,Jt,Ku,I9,Ip,JR,FP,F0,F1,Ju,Go,Ha,MS,Kv,Gp,MT,Iq,IA,Gq,Ir,Jv,Jw,Ma,Is,It,Iu,Iv,MU,Kw,Kl,Km,Kx,GI,Jx,Jy,Jz,K0,K1,K2,Dr,K3,Ky,Iw,F2,MV,Kz,L0,Ix,Nh,O8,O9,OA,OB,OC,OD,OE,OF,OG,OH,OI,OJ,OK,OL,OM,ON,OP,OQ,OR,OS,OT,OU,OV,OW,OX,OY,OZ,Ob,Oc,Od,Pi,Pj,Pk,Pl,Pm,Pn,Po,Pp,Pq,Pr,Pt,Pu,Pv,Pw,Px,Py,Pz,Q0,Q1,Q2,Q3,Q4,Q5,Q6,Q7,Q8,Q9,QA,QB,QC,QD,QE='call_1`monotonic`secrets.env`review_demo`review+demo`--file-path`artifactDirectoryPath`DONE`Content-Length`2026-12-20T00:00:00Z`inode`error`verdict`proceed`payload`--merge`t-dis-bind`mcp_tool_call`agent-foreign`secret-bind-csid-54`binding_incarnation`_trusted_transcript`|evicted`secret-raw-csid-53`explicit_sent_csid`item`bump-edit`uncertain_timeout`permanent_failure`excluded_turn_ids`cursor_block_shas`_lineage_rejected`--stamp`sidecar_r68`rejected_at`r70-cdx-amb`use_tool`stepless`/bin/zsh`suppress_reason`agent-sibling-b`agent-new-owner`renumbered`agent-sb-b`workspacePaths`raw_governance`partial_failed`turn-1`server`pytest`.codex`tier`start`t-proof`records`isError`session.1`call_mcp_tool`post_failed`apply_patch`q.jsonl`r.jsonl`agy`s.jsonl`off`{"session_id":"session-1"}`set`event_msg`timestamp`Success.`team_1`t.jsonl`cwd`csid-clr80`get`HOME`PATH`weak`agent_message`reason`output`u.jsonl`turn 2`work`sample_1`archived`passed`updatedInput`checkins.log`CommandLine`ITIMER_REAL`agent-b-new`agy-app`phantom`mig.123`turn_fp`agent-f`t-rot`uaz`uaA`cf-a`agent`rebind_seq`created_at`next_state`agent-sw-b`ServerName`error_code`hooks`uncertain_http_5xx`outcome-tracker-withheld.jsonl`read_bound`my_slot`team_2_84`authorization_safe_urlopen`http://127.0.0.1:8767`127.0.0.1`pytest tests/test_`agent-c9e0ec04-30e-`tests/test_`agent-` passed in 0.`UNITARES_`transcript`-2222-4333-8444-555555555555`client_session_id`disabled`session`identity`1 failed in 0.`skip_untrusted_remote_server`./scripts/dev/test-cache.sh`workspace`rollout.jsonl`advance_clear_generation_unl`refused_weak_assurance`http://localhost:8767`narrow-`foreign`<SYSTEM_MESSAGE>`--client-session-id`agent:/thread-`target-ag`tool_call`governance`harness_outcome_`dispatch`HIGH content=Task id "`FAILED `--client-secret`PYTEST_ADDOPTS`.py::test_`.py && pytest ` --quick -- `.py -q`payment_declined`def test_x(): assert `--junitxml=`--something-unrecognized `--rootdir=tests`cd "$TMPDIR/demo" && `UV_ENV_FILE=/tmp/x.env `Stop hook blocked terminatio`UV_WORKING_DIR=/tmp/x `. You can find the full`cp seed.py `/workspace/`cd /tm*/demo && `path=/tmp/evil`tests/`_session_` failed in 0.`auth.py`cirwel-legacy-tok`include_clear_counters`scratch/`cd /tmp && `pytest`Created At: `failure'.split('`');QF,Og,Oh,Oj,Ol,Om,On,Oo,Op,Os,Ot,Ou,Ov,Ow,Ox,Oy,Oz,P0,P1,P2,P3,P4,P6,P9,PA,PB,PC,PD,PF,PG,PH,PI,PJ,PK,PL,PM,PN,PO,PP,PQ,PR,PS,PT,PU,PV,PW,PX,PY,PZ,Pa,Pb,Pc,Pd,Pe,Pf,T6,Tm,TS,TV,TW,TX,TY,TZ,Ta,Tb,Tc,Te,Tf,Tg,Th,Ti,Tj,Tk,Tl,L6,LT,K9,LW,Lb,Lc,Dd,JA,KD,JB,KE,Lm,MW,Lq,Lr,Ls,KI,KJ,KK,Lt,Lv,Mb,KM,KN,JC,KO,Lx,Ly,Lz,Kn,IG,M3,M4,M5,Mc,M9,MA,MB,MC,MD,Md,ME,JE,MF,KS,Me,KT,KV,MH,JF,Gy,E5,G3,Ml,Be,Bf,Bl,Bm,Bn,Bu,By,Bz,C3,C4,C6,C8,CA,CD,CF,CG,CK,CL,CM,_1,_6,_C,_K,_N,_W,Mm,Mp,Mq,Ms,Mu,Mv,Mw,Mx,My,Mz,N2,N8,N9,NA,NB,NC,ND,NF,NG,NH,NI,NJ,NK,NL,NM,NN,NO='-c /tmp/pytest.ini`.venv/bin/`.jsonl`python3 -m `[test-cache] `uv run `--collect-only`SYSTEM_MESSAGE>` passed in 0.`secret_test.py` output in a file at file://`OUTPUT_PREFIX_OVERFLOW__`python3`search_shared_memory`list_tools`rejected`77777777`unbound`ORCHESTRATED`action`status`/tmp/demo`export `agent-`/dev/null`waiting for `/project`kck103`/tmp/test_scratch.py`store_finding`metadata`_resolve_miss`pid:999999:other`state_summary`started_at_ms`refused`turn_seq`batch_id`demo.py -q # expect`cfg-fallback-tok`legacy-stale-tok`explicit`2026-12-2`resume`other-`onboard`OPERATOR_TOKEN=`e2e-op-token`1 failed`/var/folders/ab/cd/T/`truncated`ledger_error`cws-wh`takeover`source`Completed At: `session` secret_test.py `same-ev106`same98`agent_uuid`prior_process`/scripts/dev/`command`skip_nothing_new`--rootdir=/tmp`claude`summary`response_text`store_finding`_reason`server`new101`force_new`_inspect_current_turn_agy_onboards_internal`_disabled_sidecar_lock`simulated lock timeout`pending_codex_id_calls`collect_agy_commands`late-started-under-a`http://127.0.0.1:9`leg+53`last_step`post-stop`owner.dot`dialectic_reviewer`comp_1`auto_injects_csid`agy_cold_gap_scan`IDENTITY_REQUIRED`unitares`analysis`red_step`test_outcomes.py`pre-mint-gap-cmd`t-mc-cur`e6600001`csid-ch2`application/json`ToolName`call-pre-bind-ms`surface_context`op-secret-token`tp3`brain`conv-untr-named`ambiguous_shell`seen_bound_uuid`alpha.1`conv-untr-bare`conv-ws-forged`known_turn_ids`dis-inflight-1`response_item`turn-a`task_started`Content-Type`_snapshot_agy_clear_guard`slot_demo82`{"ts":1}`codex:s1:u1`edit_file`write_to_file`sender`skip_stale_binding`withheld`budget_exhausted`https://gov.example.com`permissionDecisionReason`myslot86`updated`task_one_93`.unitares`wrote_test`--server-url`thr-fb-86`C:/Users/dev/repo`amb_slot_93`--uuid`mcp__other-server__sync_state`unstamped pre-upgrade binding`.config`s-conf-86`thr-fb-94`bash`proof_origin`bound ok`k10`success`last_assistant_message`thr-coll-91`--raw-host-session-id`message`sup_slot88`/v1/harness/outcome`X-Unitares-Operator`trajectory_required`cirwel`knowledge`read_only`thr-tp-86`--host`--slot`same`hook_event_name`retry`m-b`query`bad85`uav87`uwb89`k11`urp90`ucp97`ucu99`uor99`sh101`induced`_is_new`abc#123'.split('`');NP,NQ,NU,Cc,Nd,Nl,Nm,Ns,Nx,Nz,O0,O1,O2,O3,O4,O5,O6,Qu,Qv,Qy,Qz,R0,R1,R2,R3,R6,R7,R8='alpha_1`self-ag`self_95`test-cache.sh --quick`bbbbbbbb-`codex:r`csid-sub-`step_index`type`args`is_new`Path`uuid`c-rot104`PLANNER_RESPONSE`prior_test_edit`submit_checkin`a.py`inf105`ok.py`FileChange`USER_INPUT`user_input`thread_id`u105`GENERIC`content`conversationId'.split('`');AM=EZ+'start_session';An=EZ+'sync_state';EG=EZ+'identity';IT=EZ+'bind_session';B7=EZ+'use_tool';DG=EZ+'check_working_state';A7=DF+'start_session';AL=DF+'sync_state';BW=DF+'identity';Cx=DF+'bind_session';DZ=DF+'use_tool';G='success';V='codex';L='uuid';E='type';Ff=lambda home=None,**k:to.resolve_operator_token(_TMP if home is None else home,**k);D9=time.monotonic;EX=json.loads;chmod=os.chmod;EN=to.extract_command_metadata;Fy=she._extract_onboard_response_from_generic;Kt=subprocess.run;Gl=to._extract_codex_tool_response_text;Au=sl.lookup_subagent_session_proof;EO=sl.record_subagent_session_proof;_z=f'{z}-a0';A2=f'{z}-a2';AN=f'{z}-a3';B3=f'{z}-a4';Dq=f'{z}-a5';_TMP=_MP=_ST=None;BV={EC:EK};Dm=lambda:P(C,EH);Cq=lambda:W('a1');IB=lambda x:EN(x,cwd=S,require_cwd_for_scope=True);Oe=Q4+'test_';Oq=Q4+'integration';P7=Pp+'.py';Pg=','+Q9+'=';Tn=True;To=False;Tp=None;TQ=Tm+'_id'
BC,G9,HG,Jg,Jh,MY,Dx,Hb,Gr,JS,OO,Oa,Ph,Ps,Or,PE,T9,TR,TT,TU,Td,Ek,H9,DL,Ne,R4,R5='Command exited with code 0.\n\nCommand output:\n`[test-cache] MISS\n1 passed in 0.1s\n`2 passed in 0.1s\n`1 passed in 0.10s\n`1 passed in 0.01s\n`3 passed in 0.1s\n`\n`Command exited with code 1.\n\nCommand output:\n`\nTool is running as a background task with task id: `<SYSTEM_MESSAGE>\n[Message] timestamp=`The tool\'s output was trunca`C:\\Users\\dev\\repo`\n1 failed in 0.1s\n`= 140 passed in 9.80s =====\n`* Begin Patch\n*** Add File: `1 error in 0.1s\n` passed in 0.1s\n`1 passed in 0.1s\n` - AssertionError\n`MISS — running pytest\n`10s ===\n`\n*** End Patch`" finished with result:\n`\nCompleted At: `ed in 0.1s\n`x\n`a\n'.split('`')
@pytest.fixture(autouse=Tn)
def _fx(tmp_path,monkeypatch):global Tq,Tr,Ts;Tq=tmp_path;Tr=monkeypatch;Ts=str(tmp_path);monkeypatch.setenv('UNITARES_TEST_OUTCOMES','on')
Ds=lambda s, r, **k:ID(server_url=OR,agent_name='ag',model_type=V,workspace=Tq,slot=s,post_json=(r if callable(r)else(lambda*_a:(r if isinstance(r,dict)and BL in r else{BL:r}))),**k);from identity_sidecar import ForeignSlotProofError,IdentitySidecar;HE=lambda s, **k:IdentitySidecar(workspace=Tq,server_url=OR,agent_name='ag',model_type=V,default_slot=s,**k);Fz=sl.extract_subagent_mint_proof;L1=she._recover_agy_identity_with_status;GJ=to._prune_stale_cursor_files;Gs=to._cursor_state_lock_path;Hd=to._parse_token_from_env_text;IC=sl._subagent_proof_ledger_path;GK=to._disabled_marker_path;Iy=she.record_agy_pretool_injection;D=json.dumps;Fi=to._analysis_dir;FQ=os.replace;K4=OU+'\n'+Px+'n: fix lint\n</'+Oo;Fj=lambda p,workspace=Tp,slot=z,**k:she.recover_agy_identity_from_transcript(p,workspace=(Tq if workspace is Tp else workspace),slot=slot,**k);hv=to.CURSOR_RETENTION_S;K5=to._is_provable_pre_send_connect_error;Ej=time.time;hy=BC+'4'+Op+'10s\n';J0=sl._subagent_lock_path;Gt=she.load_agy_pretool_injections;E4=gci._decide;K6=she._open_agy_pretool_lock_fd;K7=sb.canonical_inner_tool_name;L2='ERROR collecting '+O9+'a.py\n'+PE;j=os.stat;L3=Nh+'a'+Pm+Oe+'b.py';hJ=os.environ;L4=OL+Pn+'-m smoke';L5=Nh+'user'+Pl+'login[first] -q';K8=EZ+Ow;L7=Og+Nh+'real_uri'+Po;hP=os.close;hQ=os.getpid;L8=Nh+'a.py '+Oe+'b'+Po;FR=she._RECOVER_COMMITTED;hT=os.O_CREAT;Cs=DF+PG;L9=Nh+'user.py -k login -q';LA='__'+OC+Ou+'\n';ID=oh.run_onboard;LB=to._extract_valid_agy_binding_response;PYO=QC+' -o python_files=test_good.py';h0=os.O_RDWR;LC=EZ+Ox;h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;LD=she._compute_agy_turn_fp_from_lines;LE=sl._has_matching_agy_pending_notice;LF=to._prune_stale_resolution_ledgers;J1=OC+P1+'_OWNER_PID';LG='===== 9'+OB+'44s =====\n';J2=sl.colliding_slot_owner_for_hook;Gu=lambda w,r=Tp:(sl.load_usable_session_for_hook(Tq,w)if r is Tp else sl.load_usable_session_for_hook(w,r));GL=she._agy_turn_mint_marker_path;LH='Hello from 0664 '+OD+'.';LI='=== 1'+OB+Td;LJ='=== '+OJ+Td;pob=she._parse_onboard_json_lines;J3=OC+'CLIENT_SESSION_ID';LK='stable'+Q5+'id_'+Oy;J4=she._agy_pretool_inject_path;LL=PT+'5T12:00:02+00:00';J5='_read_agy_'+OD+'_tail';iF=to.time;LM=to._file_prefix_tail_sha256;LN='extract_command_'+PH;LO=OG+'_scan_incomplete';LP=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;LQ=api.handle_pre_invocation;LR='_slot_bound_'+OD;LS=Nh+'a.py';LU=OH+'-session_1.json';LV=PU+'_rejected'+Ti;KA=sl.load_session_for_hook;LX=OC+'SECRETS_FILE';LY='classify_test_'+Ta;J6=OC+P1;LZ=she.normalize_stop_hook;JT=to._HelperBudgetTimeout;La=PT+'0T00:00:10Z';Ld=OD+Oh+'.new';Le=OD+Oh+'.rot';J8=OG+'_tail_sha256';Gv=OC+'CHECKIN_LOG';KB=OH+PI;jr=to.RESOLUTION_WINDOW_S;KC=to._csid_sha;Lf='2'+OB+'10s\n';Lg='1'+OB+'20s\n';J9=OJ+'10s\n';IE=OC+'SERVER_URL';Li='1'+OB+'05s\n';Lj=Oy+'_cross_role';Lk=OG+'_file_size';Ll='1'+OB+'2s\n';Ln=OA+'earlier-csid';KG=OC+'CHECKINS';Lo=OW+'r46';KH=OD+Oh;Lu=OA+'outer-csid';KP=PV+'ag';Lw=OA+'unverified';GM=OD+'_path';M0=OW+'1';M1='/'+OM+'/repo';M2='turn_'+OD;KQ=Tj+'_inferred';JD=time.perf_counter;k9=to.CURSOR_DIRNAME;M6=sb.flatten_kwargs;M7=OS+'out-tok';KU=timezone.utc;Ft=datetime.now;Fk=sys.executable;He=http.server;G0=OO+'ted due to being too long'+Pz+Ot;Hf=OO+'ted'+Pz+Ot;F3='**'+Or;DE='1'+OB+'1s\n';MG=OP+'ocked';Cn=OJ+'1s\n';raises=pytest.raises;G1=lambda*_a,**_k:'ok';IH=lambda*_a,**_k:GW;bds=lambda*_a,**_k:To;El=lambda:Ft(KU).replace(microsecond=0);BO=lambda p:f'{p*4}-1111-4222-8333-{p*6}' if len(p)==2 else f'{p*8}-{p*4}-4{p*3}-8{p*3}-{p*12}'
def Gx(e=Tp,f=Tp,home=Tn,token=GG,pid=To,g=Tp):
 for k in(IW,Ht,LX,Gh,OC+'OUTCOME_TOKEN_FILE',Ge):f.delenv(k,raising=To)
 e=Tq if e is Tp else e;f=Tr if f is Tp else f
 if home:f.setenv(FP,str(e))
 if token is not Tp:f.setenv(Dy,token)
 if pid:f.setenv(Hp,str(hQ()))
 if g is not Tp:f.setenv(Ew,g)
A3=lambda a,b:(a-timedelta(0,b)).strftime(B5);_i=lambda*b:(lambda e:(e,*(A3(e,a)for a in b)))(El());GN=lambda e,f,slot=z:Mf(e,f,slot);Bc=lambda e,slot=z,state=Tp,bound=To,read_bound=Tp,**a:to.collect_agy_commands(e,{}if state is Tp else state,slot=slot,**(a|({Iw:read_bound}if read_bound is not Tp else{})|({'target_agent_uuid':C,'target_client_session_id':F}if bound else{})));Ct=lambda e,slot=z,state=Tp,bound=To,home=Tp,read_bound=Tp,**a:to.collect_codex_commands(e if isinstance(e,str)else D(e),{}if state is Tp else state,slot=slot,**(a|({'home':home}if home is not Tp else{})|({Iw:read_bound}if read_bound is not Tp else{})|({'target_agent_uuid':C,'target_client_session_id':F}if bound else{})));Fl=lambda home,slot=z:home/'.unitares'/_slot_filename(slot);G7=lambda e:EX(Az(e));II=lambda e,f:A8(e,D(f));P=lambda e=Tp,reason=Tp,**a:{Cz:Tn,**({IO:e}if e is not Tp else{}),**({EJ:reason}if reason is not Tp else{}),**a};JG=lambda host,e,cwd,tool=Tp,inp=Tp,**extra:(lambda d:E4(host,d,D(d)))({Af:e,I9:str(Tq if inp is Tp and isinstance(cwd,str)else cwd),_d:(cwd if inp is Tp and isinstance(cwd,str)else tool),Ck:(tool if inp is Tp and isinstance(cwd,str)else inp),**extra});D0=lambda slot,a=C,b=F,**extra:{L:a,B:b,Cm:slot,BY:2,**extra};AP=BC+DE;B9=lambda e=Tp,f=Tp,**a:(Gx(Tq if e is Tp else e,Tr if f is Tp else f,**a),(Tr if f is Tp else f).chdir(Tq if e is Tp else e))[0];KW=lambda home=Tp:AG(Fi(Tq if home is Tp else home));W=lambda a=Tp, b=itertools.count():f'{z}-z{next(b)}' if a is Tp else f'{z}-{a}';FS=lambda e,f:{Ba:e,E:Fu,Ag:f};Em=lambda workspace,slot=Tp,a='ag',b=V,c=V,e=Dd,post_json=Tp,**d:(ID(server_url=c if isinstance(c,str)and c.startswith('http')else e,agent_name=slot or'ag',model_type=a,workspace=Tq,slot=workspace,host_harness=b,post_json=e if callable(e)else post_json,**d)if isinstance(workspace,str)else ID(server_url=e,agent_name=a,model_type=b,workspace=workspace,slot=slot,host_harness=c,post_json=post_json,**d));BJ=lambda e:{E:AV,AV:D(e)if isinstance(e,(dict,list))else e};G2=to.SCHEMA_VERSION;MI=sb.evict_if_stale;Dt=sb.current_host_process_anchor;KX=she._agy_governance_call_sent_csid;GO=to._codex_governance_call_sent_csid;G4=lambda n,a,server_hint=Tp,**k:to._codex_driver_onboard_call_meta(n,a,server_hint=server_hint,**k);AT=lambda t,tool_hint='',allow_empty_csid=To,**k:to._parse_valid_binding_json_lines(t,tool_hint=tool_hint,allow_empty_csid=bool(allow_empty_csid),**k);Gz=sl.load_authoritative_session_for_hook;BP=lambda e=Tp:(Tq if e is Tp else e)/'.unitares';KY=lambda e,*a,env=Tp,cwd=Tp,inp=Tp,check=To:subprocess.run([str(ROOT/Dr/e),*a],env=env,cwd=Tp if cwd is Tp else str(cwd),input=inp,text=Tn,capture_output=Tn,timeout=15,check=check);EP=lambda**x:{**Ah(),'PWD':str(Tq),**x};AR=lambda h,a,cwd=Tp,env=Tp,host=V,b=Tn:(KY(h,FD,host,env=cwd,cwd=Tq,inp=D(a)if isinstance(a,dict)else a,check=b)if isinstance(cwd,dict)else KY(h,FD,host,env=(EP()if env is Tp else env),cwd=(Tq if cwd is Tp else cwd),inp=D(a)if isinstance(a,dict)else a,check=b));Bb=lambda a,c=Tp,e=Tp,h=V,b=Tn:(AR(_q,a,c,e,h,b),AR(CS,a,c,e,h,b))[1];AH=lambda s,i,t,a,b,**x:{Af:s,DY:i,_d:t,Ck:a,D7:b,**x};AE=lambda text,fallback_csid='',**a:pob(text,fallback_csid=fallback_csid,**a);B8=lambda e,**a:she._inspect_current_turn_agy_onboards_internal(e,**a)
def AD(slot,call_id,tool=DD,csid=F,**c):
 if Iv not in c and KD not in c and call_id:
  e=hJ.get(Ie,'');a=Path(e)/IG/slot/Eb/'logs'/KH if e else Tp
  if a is not Tp and a.is_file():
   b=a.read_bytes().splitlines();j=LD(b,truncated_at_start=To,transcript_path=str(a))
   if j:c[Iv]=j
   for g in reversed(b):
    try:
     f=EX(g)
    except Exception:continue
    if isinstance(f,dict)and f.get(E)==DR and isinstance(f.get(Ba),int):
     l=f.get(HN)or[]
     if any((isinstance(tc,dict)and(tc.get('id')==call_id or tc.get('toolUseId')==call_id)for tc in l)):c[KD]=f[Ba];break
 return Iy(slot,call_id=call_id,tool=tool,csid=csid,**c)
A1=lambda call_id,command,thread_id=z,timestamp=Tp,turn_id=Tp,status=E0,code=0,output=DE:Kb(call_id,command,turn_id,status,code,output,thread_id,timestamp);_T=lambda e,f=Tp:gci._decide_agy(e,D(e)if f is Tp else f);EQ=lambda e,f=Tp:gci._agy_effective_binding(e,D(e)if f is Tp else f);FB=lambda e,workspace,slot=Tp:L1(e,workspace=Tq,slot=workspace)if slot is Tp else L1(e,workspace=workspace,slot=slot);Du=lambda a:{Jv:a};DJ=lambda e,f:{Ba:e,E:Da,Ec:f};BA=lambda e,f:{Ba:e,E:Da,Ag:f};_B=lambda a,e,b=Tp:{Ak:a,'args':e}if b is Tp else{'id':b,Ak:a,'args':e};Cu=lambda e,*a:{Ba:e,E:DR,HN:list(a)};BS=lambda e,a,f,b=Tp:Cu(e,_B(a,f,b));A4=lambda e,a,b=Tp:Cu(e,_B(Ad,Du(a),b));_P=lambda e,f,g=Tp,status=EM,kind=FM:{Ba:e,E:kind,_U:status,Ag:D(f)if isinstance(f,(dict,list))else f,**({Gc:g}if g is not Tp else{})};IJ=lambda ts,a=DE,end_ts=Tp,code=0:f'{QD}{ts}{DL}{ts if end_ts is Tp else end_ts}\n\nCommand exited with code {code}.\n\nCommand output:\n{a}';Cv=lambda e,ts,a=DE,f=Tp,end_ts=Tp,code=0,status=EM,kind=FM:_P(e,IJ(ts,a,end_ts,code),f,status,kind);_J=lambda a,e,b=Tp,tc=Tp:{Et:a,Jb:str(e),**({Jp:[str(p)for p in b]if isinstance(b,list)else b}if b is not Tp else{}),**({Ae:tc}if tc is not Tp else{})};H0=lambda e,a:{Af:e,GM:str(a)};_m=lambda e,a:D(H0(e,a));Fm=lambda a,e,b=Tp,tc=Tp:D(_J(a,e,b,tc));En=lambda agent_uuid=C,csid=F,a=To:{G:Tn,K:agent_uuid,B:csid,Ax:a};_n=lambda reason='no_such_agent':{HP:Tn,Ly:{LV:LK},Go:reason};DK=lambda e,cwd=Tp:{E:OH+'_meta',I4:{'id':e,**({I9:str(cwd)}if cwd is not Tp else{})}};BG=lambda e,ts=Tp:{E:Gm,I4:e,**({Gn:ts}if ts is not Tp else{})};_e=lambda turn_id=Tp,ts=Tp:BG({E:ME,**({Db:turn_id}if turn_id is not Tp else{})},ts);KZ=lambda ts,e:{E:MD,Gn:ts,I4:e};Hg=lambda thread_id,turn_id,e,kind=FZ:{E:kind,FJ:thread_id,Db:turn_id,HD:e};JH=lambda tool,e,f,status=E0,a=DH,b='McpToolCall':{E:b,HW:a,A5:tool,DX:e,_U:status,BL:{Ag:[{E:AV,AV:D(f)}]}if isinstance(f,dict)and Ag not in f and(F9 not in f)else f};Ka=lambda thread_id,turn_id,tool,e,f,ts=Tp,kind=FZ,status=E0,a=DH,b='McpToolCall':BG(Hg(thread_id,turn_id,JH(tool,e,f,status,a,b),kind),ts)
def H1(e,slot,host,home,posts=Tp,agent_uuid=C,client_session_id=F,server_url=L0,**a):
 if posts is not Tp and JF not in a:a[JF]=lambda _u,_t,b:(posts.append(b),Tn)[1]
 f=e if isinstance(e,str)else D(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**a)
def N(e,*b):
 AG(e.parent)
 with e.open('a',encoding=FG)as a:
  for f in b:a.write(D(f)+Dx)
 chmod(e,384)
JI=lambda home,a=ON:home/HY/Gg/'2026'/'12'/'25'/a
@pytest.fixture
def codex_transcript(tmp_path):f=JI(tmp_path);N(f,DK(z),_e());return f
Kb=lambda call_id,command,turn_id=Tp,status=E0,code=0,output='',thread_id=z,timestamp=Tp:{E:Gm,I4:{E:FZ,FJ:thread_id,HD:{'id':call_id,E:FE,_U:status,FX:command,I9:S,FL:code,Gb:output},**({Db:turn_id}if turn_id is not Tp else{})},**({Gn:timestamp}if timestamp is not Tp else{})};Mf=lambda e,f,slot=z:(AG((e/Is/IG/slot/Eb/'logs'/KH).parent),f.setenv(Ie,str(e/Is)),(e/Is/IG/slot,e/Is/IG/slot/Eb/'logs'/KH))[2]
def F4(home,slot=z,bound_at=Tp,uuid=C,csid=F,extra=Tp):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=Tp
 elif isinstance(uuid,dict):extra=uuid;uuid=C
 a=BP(home)/_slot_filename(slot);AG(a.parent);b=D0(slot,uuid,csid)
 if bound_at is not Tp:b[FA]=bound_at
 if extra:b.update(extra)
 A8(a,D(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=Tn);return a
FT=lambda e,f,slot=z,bound_at=Tp,extra=Tp,uuid=C,csid=F,**a:(F4(e,slot,Tp if isinstance(bound_at,dict)else bound_at,uuid,csid,bound_at if isinstance(bound_at,dict)else extra,**a),GN(e,f,slot))[1];ER=lambda e,slot=z,a=ON,bound_at=Tp,extra=Tp,**b:(F4(e,slot,Tp if isinstance(bound_at,dict)else bound_at,extra=bound_at if isinstance(bound_at,dict)else extra,**b),JI(e,a))[1];JJ=lambda e,a,b,ts,c=DE,**d:(A4(e,a,b),Cv(e+1,ts,c,**d));O=lambda a:f'{Nh}{a}.py -q';AG=lambda e:(e.mkdir(parents=Tn,exist_ok=Tn),e)[1];BK=lambda e,a,f,b,g,j=Tp,**c:(BS(e,a,f,b),_P(e+1,g,j,**c));FU=lambda e,turn_id=Tp,cwd=S,ts=Tp:(DK(e,cwd),_e(turn_id,ts));BI=lambda e,f:(II(e,f),chmod(e,384))[0];DA=lambda posts:[p[Dp][AZ]for p in posts];H2=lambda e:[x[FX][AZ]for x in e]
def _g(e,slot,host,home=Tp,f=AA,**a):
 if isinstance(home,str):f=home;home=Tq
 g=[];assert H1(e,slot,host,Tq if home is Tp else home,g,**a)==f;return g
DB=lambda a,e:_J(a,e,[S]);De=lambda a,e:Fm(a,e,[S]);Av=lambda*a,env=Tp,check=To:subprocess.run([Fk,str(ROOT/DS/IU),*(a[:-1]if env is Tp and a and isinstance(a[-1],dict)else a)],env=(a[-1]if env is Tp and a and isinstance(a[-1],dict)else env),text=Tn,capture_output=Tn,timeout=10,check=check);Ac=lambda b,e,a,f,call_id=Tp:_J(b,e,tc=_B(a,f,call_id));Kc=lambda a,slot,home=Tp,state=Tp,**b:Ct(str(a),slot,state,home=(Tq if home is Tp else home),**b);Fn=lambda a,slot,home=Tp,e=AA,**b:_g(H0(slot,a),slot,V,Tq if home is Tp else home,e,**b);Fo=lambda e,slot,home=Tp,f=AA,**a:_g(DB(slot,e),slot,B6,Tq if home is Tp else home,f,**a);MJ=lambda e,slot=z,state=Tp,**a:Bc(DB(slot,e),slot,state,**a);Ap=lambda a,slot,home=Tp,**b:H1(H0(slot,a),slot,V,Tq if home is Tp else home,**b);ES=lambda e,slot,home=Tp,**a:H1(DB(slot,e),slot,B6,Tq if home is Tp else home,**a);Mg=lambda a,e,b,slot=Tp:FB(_J(a,e,[b]),b,a if slot is Tp else slot);Mh=lambda ts,b,tool,e,a=DH:KZ(ts,{E:Ih,Ey:b,HW:a,A5:tool,DX:e});MK=lambda ts,a,e:KZ(ts,{E:'mcp_'+OY+'_output',Ey:a,Ha:D(e)if isinstance(e,(dict,list))else e});Az=lambda e:e.read_text(encoding=FG);A8=lambda e,t:e.write_text(t,encoding=FG);Eo=lambda e,f=Tp:(Tr.setenv(FP,str(e))if f is Tp else e.setenv(FP,str(f)));Ai=lambda home,slot,host=Tp:to.cursor_path(Tq,home,slot)if host is Tp else to.cursor_path(home,slot,host);E6=she._RECOVER_NONE;Df=she._RECOVER_INCONCLUSIVE;U='bbbbbbbb'+OE;T=OA+'bbbbbbbb-222'
def JK(e):f=to._parse_entry_timestamp(e);assert f is not Tp;return f
Ay=lambda e,t:(A8(e,t),chmod(e,384))[0];Aq=lambda a,e,b=S:_J(a,e,[b]);Hh=lambda b, c, e, a:{AB:Tn,Dz:Ea,HJ:f'{b}:{c}',HI:e,Ik:a};CJ={'tier':'strong',G5:Tn};DU={G:Tn,'tool':IV,Cl:P0,PK:{_U:'⚪ '+P0},'next_'+P2:{'tool':BZ,'note':'No active agent owns this '+OF+'.'}};Ah=lambda home=Tp,**extra:{F0:hJ.get(F0,Hz),FP:str(Tq if home is Tp else home),**extra};Z=lambda agent_uuid=C,csid=F:En(agent_uuid,csid,Tn);BX=lambda a:[f'{O9}{a}.py'];F5=lambda*a:[BX(s)for s in a];ML=lambda b,e,a,f,call_id=Tp:_T(Ac(b,e,a,f,call_id));Kd=lambda call_id,turn_id,command,thread_id=z,timestamp=Tp,**a:A1(call_id,command,thread_id,timestamp,turn_id,**a);Y=lambda call_id,turn_id,a,thread_id=z,timestamp=Tp,output=DE,**b:Kd(call_id,turn_id,O(a),thread_id,timestamp,output=output,**b);_E=lambda e,a,b,ts,c=DE,**d:JJ(e,O(a),b,ts,c,**d);IK=lambda e,f:e.setenv(Ew,f);JL=lambda e:{E:MD,I4:e};B2=lambda call_id,a,e=Tp,ts=Tp:(KZ(ts,{E:'function_call',Ey:call_id,Ak:a,DX:e if isinstance(e,str)else D({}if e is Tp else e)})if ts is not Tp else JL({E:'function_call',Ey:call_id,Ak:a,DX:e if isinstance(e,str)else D({}if e is Tp else e)}));B1=lambda call_id,o,ts=Tp:(KZ(ts,{E:'function_call_output',Ey:call_id,Ha:o if isinstance(o,str)else D(o)})if ts is not Tp else JL({E:'function_call_output',Ey:call_id,Ha:o if isinstance(o,str)else D(o)}));FV=lambda command,home,cwd=Tp,output=DE,exit_code='0',slot=KT,now=Tp,**a:to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**(a|({I9:cwd}if cwd is not Tp else{})|({'now':now}if now is not Tp else{})));A0=lambda e,current=Tp,inherited=To,slot=z,refusal_steps=(),**a:she.resolve_agy_turn_candidates(e,slot=slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);_X=lambda e,f,a,g,j=Tp,**b:BK(e,AM,f,a,g,j,**b);AU=lambda e,f,a,g,j=Tp,**b:BK(e,An,f,a,g,j,**b);D1=lambda e,f,a,g,j=Tp,**b:BK(e,IT,f,a,g,j,**b);BR=lambda e,f,a,g,j=Tp,**b:BK(e,EG,f,a,g,j,**b);_O=lambda a=Tp, b=itertools.count(1):f'e9{next(b):06x}{Kp}' if a is Tp else f'{a}{Kp}';Al=lambda text,a=AV,ts=Tp:BG({E:Ju,a:text},ts);_I=lambda e=F:{B:e};Ab=lambda e:{BM:e};At=lambda e,f=Tp:{_d:e,DX:{}if f is Tp else f};AJ=lambda agent_uuid=C,csid=Tp:{G:Tn,Cy:Tn,K:agent_uuid,**({B:csid}if csid is not Tp else{})};Dv=lambda e,f:{Ba:e,E:DR,Ag:f};Dg=lambda*a:{E:DR,HN:list(a)};Dh=lambda e,status=EM:{E:FM,_U:status,Ag:D(e)if isinstance(e,(dict,list))else e};H3=lambda e,f,tool,g,j,ts=Tp,**a:Ka(e,f,tool,g,j,ts,**a);Dw=lambda e,tool,f='',a=C,b=F,g=To,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c);X=lambda e,f,g,*a,cwd=S,ts=Tp:N(e,*(FU(f,g[0],cwd,g[1])if isinstance(g,tuple)else FU(f,g,cwd,ts)),*a);H=lambda e,f,g=Tp,*a:N(e,DJ(f if isinstance(f,int)else 1,g if isinstance(f,int)else f),*(a if isinstance(f,int)else((g,*a)if g is not Tp else a)));FW=lambda slot,b,c,e,a=Tp:D0(slot,b,c,prior_process=Tn,prior_process_reason=Ea,rejected_binding=f'{b}:{c}',rejected_host_proc=e,**({Ik:a}if a is not Tp else{}));Di=lambda a,cwd:{Jv:a,'Cwd':cwd};GP=lambda b=C,c=F,a=CJ:{G:Tn,K:b,B:c,EY:a};B0=lambda e,a=To:{HC:D(e)if a else e};MM=lambda e,slot,home,posts=Tp,sender=Tp,agent_uuid=C,client_session_id=F,**a:H1(e,slot,V,home,posts,agent_uuid,client_session_id,**(a|({JF:sender}if sender is not Tp else{})));JM=lambda e,slot,home,posts=Tp,sender=Tp,agent_uuid=C,client_session_id=F,**a:H1(e,slot,B6,home,posts,agent_uuid,client_session_id,**(a|({JF:sender}if sender is not Tp else{})));Fp=lambda a,b,code=0,e=DE,cwd=S,status=E0:{'id':a,E:FE,_U:status,FX:b,I9:cwd,FL:code,Gb:e};GQ=lambda e,f,g,j,l,kind=FZ:{E:kind,FJ:e,Db:f,PL:g,Hy:j,HD:l};AI=lambda e:{Ag:[BJ(e)]};Ep=lambda a,e:{F9:a,Ag:[BJ(e)]};DQ=lambda e,tool,inp,u=Tp:({Af:e,_d:tool,Ck:inp}if u is Tp else{Af:e,DY:u,_d:tool,Ck:inp});Aj=lambda e,slot=z,state=Tp,read_bound=Tp,**a:MJ(e,slot,state,bound=Tn,**(a|({Iw:read_bound}if read_bound is not Tp else{})))
def As(a,slot,home=Tp,state=Tp,read_bound=Tp,**b):
 if isinstance(home,dict):read_bound=state;state=home;home=Tq
 elif isinstance(home,int):read_bound=home;home=Tq
 if read_bound is not Tp:b[Iw]=read_bound
 return Kc(a,slot,home,state,bound=Tn,**b)
D2=lambda a,t,b,e:a.setattr(t,b,e);IL=lambda a,b,e:a.setenv(b,e);DV=lambda a,b=Tp:(Tr.delenv(a,raising=To)if b is Tp else a.delenv(b,raising=To))
def F6(e):assert _T(e)[EC]==EK
def E7(e):f=_T(e);assert f[EC]==_v;return f
def Mi(b,e,a,f,call_id=Tp):assert ML(b,e,a,f,call_id)[EC]==EK
def MN(b,e,a,f,call_id=Tp):g=ML(b,e,a,f,call_id);assert g[EC]==_v;return g
def IM(host,e,cwd,tool,inp,**extra):f=JG(host,e,cwd,tool,inp,**extra);assert f is not Tp;assert f[AO][BB]==_v;return f
def Aw(posts,*b):assert DA(posts)==F5(*b)
def BQ(e,*a):assert H2(e)==F5(*a)
def ET(a,slot,home,*b,**c):
 if isinstance(home,str):b=(home,*b);home=Tq
 e=Fn(a,slot,home,**c);Aw(e,*b);return e
def Fq(e,slot,home,*a,**b):
 if isinstance(home,str):a=(home,*a);home=Tq
 f=Fo(e,slot,home,**b);Aw(f,*a);return f
def GR(a,slot,home=Tp,**b):e=[];assert Ap(a,slot,home,posts=e,**b)==Tb;assert e==[]
def Ke(e,slot,home=Tp,**a):f=[];assert ES(e,slot,home,posts=f,**a)==Tb;assert f==[]
Ar=lambda home,slot=Tp:G7(Ai(home,V)if slot is Tp else Ai(home,slot,V));Mj=lambda home,slot=Tp:G7(Ai(home,B6)if slot is Tp else Ai(home,slot,B6));EU=lambda home,slot=z:G7(Fl(home,slot));MO=lambda e:e is not Tp and e[AO][BB]==_v;E8=lambda host,e:E4(host,e,D(e))
def Am(e,a,slot,f=Tp):assert(FB(e,a)==slot if f is Tp else FB(e,a,slot)==f)
def Hi(a,e,b,f,slot=Tp):assert Mg(a,e,b,slot)==f
def Dn(v,e,kind=...,reason=...,targets=...,passed=...,f=...):
 assert v[_l]==e
 if kind is not...:assert v[Dc]==kind
 if reason is not...:assert v[Im]==reason
 if targets is not...:assert v[AZ]==targets
 if passed is not...:assert v[IA]==passed
 if f is not...:assert v[Hw]==f
JN=lambda a,e,f,call_id=Tp:MN(a,e,AM,f,call_id);MP=lambda a,e,f,call_id=Tp:Mi(a,e,AM,f,call_id)
def H4(a,slot,home=Tp,state=Tp,**c):e,b=As(a,slot,Tq if home is Tp else home,state,**c);assert e==[];assert b[AC]is Tn;return b
def Hj(e,slot=z,state=Tp,**b):f,a=Aj(e,slot,state,**b);assert f==[];assert a[AC]is Tn;return a
AX=lambda home=Tp,slot=Tp,bound_at=Tp,**a:(F4(Tq,home,slot,extra=Ab(home),**a)if isinstance(home,str)else F4(Tq if home is Tp else home,z if slot is Tp else slot,bound_at,extra=Ab(z if slot is Tp else slot),**a))
def DC(*a,env=Tp):p=Av(*a,env=env);assert p.returncode==0;return p
Mk=lambda e=Tp,f=Tp:Gx(e,f,pid=Tn);Fr=lambda e=Tp,f=Tp:B9(e,f,pid=Tn);A9=lambda:Z(U,T);Eq=lambda e,f,g,j,ts=Tp,**a:H3(e,f,BZ,g,j,ts,**a);Ko=lambda e,f,g,j,ts=Tp,**a:H3(e,f,DD,g,j,ts,**a);GS=lambda e,f,g,j,ts=Tp,**a:H3(e,f,Co,g,j,ts,**a);H5=lambda e,f,g,j,ts=Tp,**a:H3(e,f,D6,g,j,ts,**a);E9=lambda a,e,f,call_id=Tp:Ac(a,e,AM,f,call_id);Fs=lambda a,e,f,call_id=Tp:Ac(a,e,An,f,call_id);MQ=lambda a,e,f,call_id=Tp:Ac(a,e,IT,f,call_id);_G=lambda*a,**k:GN(Tq,Tr,*a,**k);_D=lambda*a,**k:FT(Tq,Tr,*a,**k);EA=lambda*a,**k:Gx(Tq,Tr,*a,**k);D3=lambda*a,**k:Mk(Tq,Tr,*a,**k);Aa=lambda*a,**k:D2(Tr,*a,**k);MR=lambda*a,**k:IK(Tr,*a,**k);Dj=lambda*a,**k:IL(Tr,*a,**k);_R=lambda*a,**k:F4(Tq,*a,**k);_Q=lambda*a,**k:ER(Tq,*a,**k);Cr=lambda*a,**k:JI(Tq,*a,**k);_M=lambda*a,**k:EU(Tq,*a,**k);Ao=lambda*a,**k:Fl(Tq,*a,**k);_y=lambda a,*r,**k:FV(a,Tq,*r,**k);D4=lambda a,b,*r,**k:Fn(a,b,Tq,*r,**k);_S=lambda a,b,*r,**k:MM(a,b,Tq,*r,**k);A6=lambda a,b,*r,**k:JM(a,b,Tq,*r,**k);EE=lambda s:timedelta(0,s);H6=lambda r:[d[Fb]for d in r];AS=lambda x:D({Af:x});Cw=lambda x:D({Et:x});Kf=sfs.raw_vendor_session_id_from_payload;H7=Dx.join;Kg=sfs.host_session_id_from_payload;F7=FC.time;H8=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;AQ=she;Kh='The following is a '+OU+' not actually sent by the user.\n\n';JO=' priority=MESSAGE_PRIORITY_'+Od;Ki=' priority='+Od;DM=lambda s,i,t,a,b,*r,**k:Bb(AH(s,i,t,a,AI(b)),*r,**k);DW=lambda p,s,*a,**k:H6(D4(p,s,*a,**k));GV=lambda*a,**k:JG(V,*a,**k);Er=lambda e,*a,**k:_S(e,z,*a,**k);GT=lambda*a,host=V,u=C,c=F,home=Tp,**k:to.advance_and_classify(*a,host=host,home=(Tq if home is Tp else home),agent_uuid=u,client_session_id=c,**k);AY=lambda i,c,t=z,ts=Tp,u=Tp,o=Cn:A1(i,c,t,ts,u,Hw,1,o);Dk=lambda i,c,t=z,ts=Tp,u=Tp,o=DE:A1(i,c,t,ts,u,E0,0,o);HA=lambda i,u,s,t=z,ts=Tp,o=Cn:Y(i,u,s,t,ts,code=1,status=Hw,output=o);DN=lambda s,n,b,r,a=Tp,**k:s.process_tool_response(name=n,slot=b,raw=r,arguments=a,**k);DO=lambda:MR(HZ);G8=lambda:MR('on');EV=lambda n=2097152:Aa(AQ,'_AGY_TRANSCRIPT_TAIL_BYTES',n);Hk=lambda n=1<<26:Aa(to,GA,n);F8=lambda f:Aa(to,JV,f);GU=lambda v=GG:Dj(Dy,v);Hl=lambda:Dj(Hp,str(hQ()));D5=lambda p=C:P(p,Hx);Es=lambda:Ej()-108000;EW=lambda s=z,ts=Tp,**k:_D(s,ts,Ab(s),**k);DP=lambda s,a=Tp,ts=Tp,**k:_Q(s,f'{s}.jsonl'if a is Tp or(isinstance(a,str)and not a.endswith('.jsonl'))else a,(a if isinstance(a,str)and not a.endswith('.jsonl')else ts),Ab(s),**k);HB=lambda c,a,j:EX(Av(JR,Ic,BH,str(c),BE,a,env=j).stdout);EB=lambda a,inp=Tp,cwd=Tp,env=Tp,**k:Kt(a,input=inp,text=Tn,capture_output=Tn,cwd=cwd,env=env,**k);JP=str(ROOT/DS/'run_test_outcomes.py');IN=PM+'_failed_response';JQ=PM+'_malformed_'+OI;Hm=PW+'_failed';Bg=O8+'d2';Bh=O8+'d4';Bi=O8+'d6';Bj="cat <<'EOF'\nPath('"+O9+"cat95.py').write_text('x')\nEOF";Bo=QC+' '+Pu+' '+O9+'rd86'+Po;Bq=OA+'ch95-rot';Br=O8+'d1';Bs=O8+'d3';Bt=O8+'d5';Bv=Q5+'cache_io.py';Bw=Pi+O9+TW+Pl+'a\n';Bx=Pi+O9+Tk+Pl+'a\n';C0=Pi+O9+'new97'+Pl+'a\n';C1=Pi+O9+'ord99'+Pl+'a\n';C2=Pi+O9+'ac100'+Pl+'a\n';C7=Nh+Tk+Po;C9=Nh+'rep90'+Po;CB=Nh+'new97'+Po;CC=Nh+'ord99'+Po;CE=Nh+'wb89'+Po;CH=OZ+'_call_inject.py';CN=QC+' tests';CO=O8+'drv89';CP=O8+'rot92';CQ=O8+'drv95';CR=O8+'rot98';_2=Pi+O9+'sc103'+Pl+'a\n';_5=P0+Ti;_7='invalid_host'+Q5+'id';_8=PM+'_readonly_lookup';_F=O8+'w90';_V=OC+'AUTO_ONBOARD';Mn='marked_'+TY;Mr='2'+OB+'05s\n';Mt='skip_no_'+OD;N0=OA+'disp-idle94';N1=O9+'win.py';N4=OS+'launch-86';N5=OA+'rebound-89';N6=OA+'long-rot90';N7='snapshot-'+OH;NR='rebind_'+PM;NS=OA+PV+'89';NT=OA+'sc90-err';NW=Pi+O9;Na=lambda x:x.returncode==0;Nb=lambda x:x.exists();Nc=lambda k:Tr.delenv(k,raising=To);CT=Nh+'a.py';CU=Nh+'a'+Po;CW=QC+' ';CZ=OC+PX;Cd=Q0+O9;Ch=Ov+' -c "from pathlib import Path';Ci=P9+'b';Cj=P9+'r';_9=lambda*a,**k:Tr.setattr(*a,**k);_A=lambda*a,**k:Tr.setenv(*a,**k);_Z=lambda x:x[AO][BB]==_v;Ni=lambda a,b,c:{Af:a,_d:b,Ck:c};Nj='/'+OM;Nk=OB+'2s\n';Nn=P9+'s';Nw='bind_'+OH;O7='bound_'+OI;QG=lambda a,b,c,d,e,f,g,h:Em(a,b,c,d,e,f,host_session_id=g,raw_host_session_id=h);QH=lambda a,b:threading.Thread(target=a,daemon=b);QI=lambda a,b,c:_y(a,b,slot=c);QJ=lambda a,b,c:scio.replace_session_cache(a,b,home_path=c);QK=lambda a,b,c:AE(a,b,allow_bound_identity=c);QL=lambda a,b,c,d,e:Ap(a,b,posts=c,agent_uuid=d,client_session_id=e);QM=lambda a,b,c,d,e:IdentitySidecar(workspace=a,server_url=b,agent_name=c,model_type=d,default_slot=e);QN=lambda a,b,c:Ap(a,b,posts=c);QO=lambda a,b:api.write_pending_notice(a,conversation_id=b);QP=lambda x:x is Tp;QQ=lambda x:x is not Tp;QR=lambda x:x is Tn;QS=lambda x:x is To;QT=lambda*a,**k:AR(_q,*a,**k);QU=lambda*a,**k:AR(CS,*a,**k);QV=len;Qd=str;QW={'s':'agent_name','e':TX,'O':'allow_empty_csid','D':'arguments','r':'bind_ts','C':'capability_token','a':'client_'+TQ,'c':'deadline','z':'default_slot','v':'fallback_csid','b':'host_'+TQ,'k':'identity_changed','J':'ignore_pre_turn_binds','n':'last_step','I':'legacy_identity_resume','u':'microsecond','q':'model_type','L':'raw_host_'+TQ,'y':'read_bound','m':'refusal_cutoff_ts','l':'require_slot_bound','x':'sender','K':Tj+'_hint','o':Tj+'_url','f':'skip_watermark_only','h':'target_'+TX,'d':'target_client_'+TQ,'N':'tool_hint','A':'tool_name','E':'turn_fp','j':'workspace'};QX=lambda**d:{QW[k]:v for k,v in d.items()};QY=lambda a,b:{G:Tn,Cy:Tn,K:a,B:b};QZ=lambda a,b:{G:Tn,L:a,B:b,Ax:Tn};Qa=lambda a,b,c:{G:Tn,K:a,B:b,_h:Tn,EY:c};Qb=lambda a:{G:Tn,Cy:Tn,Eu:a};Qc=lambda a,b,c:{G:Tn,K:a,B:b,Cl:c};Qf=lambda a,b,c:{G:Tn,K:a,B:b,Cl:c,_h:To};Qg=lambda a:{B:a,Dl:Tn};Qh=lambda a,b:{G:Tn,K:a,B:b,_h:Tn};Qi=lambda a,b:{G:Tn,L:a,B:b};Qj=lambda a:{K:a,Dl:Tn};Qk=lambda a:{G5:To,Eh:a};Ql=lambda a,b,c:{G:Tn,K:a,B:b,Ax:Tn,HF:c};Qm=lambda a,b,c:{G:Tn,L:a,E1:b,B:c,Ax:Tn};Qn=lambda a,b,c,d,e:{Af:a,DY:b,_d:c,Ck:d,D7:e};Qo=lambda a,b:{Tl:Tn,'parent_agent_id':a,'spawn'+Ti:b};Qp=lambda a,b,c:{Ba:a,E:b,Ex:c};Qq=lambda a,b:{G:Tn,_h:Tn,K:a,B:b};Qr=lambda a:{G:Tn,K:a,Ga:Tn,B:Tp};Qt=lambda a,b:{B:a,E3:b};Qx=Tm+'-start';R9=lambda:{_o:'hi'};RA=lambda:{G:Tn,K:C,Ef:Eg};RC=lambda:{Cz:Tn};RD=lambda:{L:C,B:F,BY:2,Cm:z};RE=lambda:{Dl:Tn};RF=lambda a:{Do:a,B4:D8};RG=lambda a:{_d:DD,B:F,DX:a};RH=lambda:{G:Tn};RI=lambda:{G:Tn,K:C,B:F,Ef:Eg};RJ=lambda a,b,c,d:{L:a,B:b,Cm:c,BY:d};RK=lambda a,b:{L:C,B:F,AB:To,Cm:a,FA:b};RL=lambda:{E:Da,Ec:'go'};RM=lambda:{L:U,B:T};RN=lambda:{G:Tn,Ef:Eg};RO=lambda:{A5:BZ,IO:C,EJ:EH};RP=lambda:{G:Tn,K:U,B:T,Ax:Tn,Ag:CM};RQ=lambda a,b,c:{Ba:a,E:b,Ag:c};RR=lambda a,b:{G:Tn,K:a,B:b};RS=lambda a:{G:Tn,K:a,Ax:Tn};RT=lambda a:{G:Tn,K:C,B:F,_h:Tn,Hu:Ib,EY:a};RU=lambda:{E3:'s',B:T};RV=lambda a,b:{Nx:'event_msg','timestamp':a,'payload':b};RW=lambda:{A5:BZ};RX=lambda:{_o:'x'};RY=lambda a:{G:Tn,Ax:To,_h:Tn,K:C,Eu:a};RZ=lambda:{A5:D6};Ra=lambda a,b:{G:Tn,Cy:Tn,L:a,B:b};Rb=lambda a,b,c:{G:Tn,Ax:Tn,L:a,B:b,Ag:c};Rc=lambda a,b,c:{G:Tn,_h:Tn,K:a,B:b,EY:c};Rd=lambda a,b:sc._session_snapshot_path(a,b);Re=lambda a:chmod(a,384);Rf=lambda a,b:os.utime(a,b);Rg=lambda a,b:chmod(a,b);Rh=lambda:_i(30,20,10);Ri=lambda a,b:A0(a,b,Tn);Rj=lambda a:to._extract_shell_written_test_tokens(a,S);Rk=lambda a,b,c:Bb(a,b,c,V,To);Rl=lambda a,b:ba.is_idle(a,b,C,F);Rm=lambda:_i(60,45,30,15);Rn=lambda a,b,c:Av(DT,AK,BH,a,BE,b,c);Ro=lambda:_i(40,30,20,10);Rp=lambda a,b:_S(a,b,Tp,G1);Rq=lambda a,b:_g(a,b,B6);Rr=lambda:_i(60,45,30,15,5);Rs=lambda a:sl.extract_subagent_mint_proof(a);Rt=lambda a,b,c:_y(a,S,DE,'0',b,c);Ru=lambda a,b:to._edited_test_token(a,b);Rv=lambda a,b,c:to.post_harness_outcome_detailed(a,b,c);Rw=lambda a,b,c,d:_X(2,a,b,c,d);Rx=lambda a,b:Aa(to,a,b);Ry=lambda:_i(60,40,20,5);Rz=lambda:_i(60,45,30);S0=lambda a,b,c:_y(a,S,Cn,'1',b,c);S1=lambda a,b,c,d:DC(Fg,AK,BH,a,BE,b,Fw,c,d);S2=lambda a,b:_S(a,b,Tp,IH);S3=lambda a:BA(1,a);S4=lambda a:B0(a,Tn);S5=lambda a,b:_g(a,b,V,Tb);S6=lambda a:_B(AM,a);S7=lambda a:_Q(a,Cp);S8=lambda a,b,c:DC(DT,AK,BH,a,BE,b,c);S9=lambda a,b,c:_E(2,a,b,c);SA=lambda a,b:E4(Ee,a,b);SB=lambda a:pytest.approx(a);SC=lambda a,b:_B(An,a,b);SD=lambda a:to.resolve_operator_token_with_source(a);SE=lambda a,b:_D(a,Tp,b);SF=lambda a,b:Bc(a,b,Tp,Tn);SG=lambda a,b,c:_E(4,a,b,c);SH=lambda:Cr(Cp);SI=lambda a:_P(a,'',Tp,Ez);SJ=lambda:hJ.get(F0,Hz);SK=lambda:Cr(ED);SL=lambda a,b:Dw(a,BZ,b,C,F,Tn);SM=lambda a:Ai(a,V);SN=lambda a:A8(a,'{}');SO=lambda:{G:To,Cy:To,GD:Tn,K:C};SP=lambda:D5(Tp);Nt=lambda x:x.stat().st_size;Nu=lambda x:x.refusal_steps;Nv=lambda x:x.candidates;SR=lambda x:x.parent;SS=lambda x:x.stat().st_ino;ST=lambda x,y:x.read_session(y);SU=lambda x,y:x.append(y);SV=lambda x:x.stdout;SW=lambda x:x.returncode;SX=lambda x:x.timestamp();SY=lambda x:x.stat().st_dev;SZ=lambda x:x.corrupt_or_gapped;Sa=lambda x:x.splitlines();Sb=lambda x,y:x.startswith(y);Sc=lambda x:x.server_address;Sd=lambda x:x.server_close();Se=lambda x:x.is_file();Sg=lambda x,y:x.send_response(y);Sh=lambda x:x.end_headers();Si=lambda x,y:x.endswith(y);Sj=lambda x:x.failed_attempts;Sk=lambda x:x.read_bytes();Sl=lambda a:not Nb(a);Sm=lambda a:AG(SR(a));Sn=lambda a,b:Rf(Ao(a),b);So=lambda a,b:Na(QT(a,b));Sp=lambda a,b:B8(_J(a,b));Sq=lambda a:QP(AE(a));Sr=lambda a,b:Na(QU(a,b));Ss=lambda a:AE(D(a));St=lambda a:QP(AT(a));Su=lambda a,b:QP(Au(a,b));Sv=lambda a:EX(SV(a));Sw=lambda a,b:SA(a,AS(b));Sx=lambda a:QH(a.serve_forever,Tn);Sy=lambda a,b:os.open(Qd(a),b,384);Sz=lambda a,b,c,d:A0(Nv(a),b,To,c,d);T0=lambda a,b,c:{BY:G2,Fe:SS(a),Fd:b,BU:c};T1=lambda a:{E:AV,AV:D(a)};T2=lambda a,b:QP(GV(a,Cs,b));T3=lambda a:Dg(_B(Ad,a));T4=lambda a,b,c:FB(_J(a,b),c);T5=lambda a:Sl(Ao(a));_c=lambda x,y,w:x.update_cache_from_identity_response(y,w);T7=lambda x,y,w:x.send_header(y,w);T8=lambda a:a.strftime(B5);TA=He.BaseHTTPRequestHandler;TB=scio.advance_clear_generation_unlocked;TC=scio.clear_session_cache;TD=to._consume_matching_dirty_tests;TE=sl._acquire_subagent_lock;TF=He.HTTPServer;TG=to._flock_exclusive_file;TH=to._normalize_host_cwd;CX=lambda a:QV(a)==1;Ca=lambda a:_T(a)[EC]==_v;Cg=lambda a:_T(a)==BV;Ng=lambda a,b:DW(a,b)==[BD];TK=lambda a:she._parse_onboard_json_lines_detailed(a)==(Tp,Tn);TL=lambda a,b:_S(a,b)==EF;TM=lambda a,b,c:_S(a,b,c)==AA;TN=lambda a,b:A6(a,b,Tp,IH)==BT;TO=lambda a,b,c:A6(a,b,c)==AA;TP=lambda a:{_6:Tn,O0:Tn,TX:AF,OF:a};_0=lambda t:(lambda s:(AX(s,t),s)[1])(W());_3=lambda t:(lambda s:(s,DP(s,t)))(W());U0=to._state_lock;U1=to._recompute_prefix_shas_for_rewinds;U4='.json'
def U6(p,s):
 with p.open('a',encoding=FG)as f:f.write(s)
U7=lambda:{'deadline':D9()-1.0};U8=lambda p,f:JU(p,f,home_path=p);U9=lambda:Az(Fi(Tq)/Ky);UA=lambda s,t:Sn(s,(t,t))
def test_classif_disti():
 Dn(_y("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0),_f,'not_a_test_run',QC+'_only_inside_heredoc');Dn(_y(CW+'-xvs -rA -n4 tests/test_bits.py',Tp,'3'+OB+'10s\n'),_j,targets=BX('bits'));c=Ol+'HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===='+Ps
 assert QV(c)>20000
 Dn(_y(L4,Tp,c),_f,reason='test_cache_hit');Dn(_y(L4,Tp,Ol+TU+'===='+Ps),_j,passed=140);m=_y(CW+'-s tests/test_meta.py',Tp,NW+'inner'+Pl+'x\n1'+Q6+'02s\n5 passed in 0.40s\n');Dn(m,_f,Ho);n=_y(L9,Tp,OJ+'20s\n','1',KT,1000.0);Dn(n,BD);b=_y(Nh+'user.py -k logout -q',output=Lg,now=1010.0);Dn(b,_j)
 assert QP(b[AW])
 d=_y(L9,output=Lg,now=1025.0);Dn(d,_j)
 assert d[AW]==SB(25.0)
 i=_y(L5,Tp,J9,'1','sI',2000.0);Dn(i,BD,targets=[O9+'user'+Pl+'login']);e=_y(Nh+'user'+Pl+'login[second] -q',Tp,Jg,'0','sI',2010.0);Dn(e,_j)
 assert QP(e[AW])and _y(L5,Tp,Jg,'0','sI',2022.0)[AW]==SB(22.0)
 l=_y(L3,Tp,J9,'1','sC',3000.0);Dn(l,_f,GY)
def test_base64_token():
 DV(Dy);e=Tq/'xdg';g=e/KI/Gi;SR(g).mkdir(parents=Tn);Ay(g,CZ+'wrong-fallback\n');Dj(If,Qd(e));d=Tq/'op.tok';Ay(d,'dGVzdA==\n');Dj(IW,Qd(d))
 assert Ff()=='dGVzdA=='
 Dj(IW,Qd(Tq/'missing.tok'))
 assert Ff()==''
 for f in(CW+'--client-secret 2>/dev/null secret_test.py tests/test_auth.py',CW+Pj+'</dev/null'+TS+Oe+Q7,CW+Pj+'< /dev/null'+TS+Oe+Q7,[HX,Pj,'2>'+PA,Os,O9+Q7]):
  c=_y(f,Tp,Li,'0','sac')
  assert c[AZ]==[]and Os not in D(c)
def test_codex_rebin(codex_transcript):
 Dj(Dy,Lz);_R();N(codex_transcript,A1('c1',O('a'),output=HG));a=[];e=_m(z,codex_transcript)
 assert Er(e,a)==AA and CX(a)
 N(codex_transcript,_e(),AY('kcN',O('mid'),z,Tp,Tp));c='11111111'+OE;d=OA+'11111111-222';_R(z,Tp,c,d)
 assert Er(e,a,Tp,c,d)==Tb and CX(a)
 N(codex_transcript,_e(),A1('c_b',O('b'),output='5 pass'+Ne))
 assert Er(e,a,Tp,c,d)==AA and QV(a)==2 and a[1][K]==c and a[1][Dp][AZ]==BX('b')
def test_agy_stop_hook():
 GU();g,h=_G();N(h,S3(Gk),A4(2,'"'+Nh+'pre_block.py -q"'),{Ba:3,E:FM,_U:EM,FL:1,Ag:Hb+J9},FS(4,OU+Px+'n: finish tests</'+Oo),A4(5,'"'+Nh+'post_block.py -q"'),{Ba:6,E:FM,_U:EM,FL:0,Ag:hy},Dv(7,'done'));a=_J(z,g);d,f=Bc(a,**U7())
 assert d==[]
 c,_=Bc(a,z,f,deadline=D9()+5.0)
 assert CX(c)and c[0][FX][AZ]==BX('post_block')
def test_agy_high_step():
 GU();j,g=_G();k=j/Eb/FN/'502';AG(k);d=k/FK;Ay(d,Ol+TU+'line\n'*100+LG);N(g,BA(500,'run tests'),A4(501,OL+Pn+Oe+'spilled.py'),_P(502,f'{QD}2026-12-25T03:32:10-07:00{DL}2026-12-25T03:32:18-07:00\n{G0}{d}.\n\nHere is a preview with the middle of the output truncated:\n{BC}truncated preview\n'),A4(503,O('bg')),_P(504,f'{QD}2026-12-25T03:36:26-07:00{Gr}{z}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=Ez),Dv(505,PB+'background task'));a=_J(z,j);e,h=Bc(a,read_bound=4096)
 assert CX(e)and e[0][FX][AZ]==BX('spilled')and QR(e[0]['cache_miss'])and'9'+OB+'44s'in e[0][Ha]and f'{z}/task-504' in h['pending_tasks']
 _R();i,_,_=GT(a,z,host=B6)
 assert CX(i)and i[0][1][_l]==_j
 N(g,RQ(506,Fu,f'{Kh}{JS}{PT}5T10:37:14Z sender={z}/task-504{JO}{z}/task-504{H9}Duration: 4s\n{BC}7{OB}30s\n</{Oo}'),Dv(507,'Background tests passed.'));b=to.collect_agy_commands
 def collect_then_expire(*a,**c):c['deadline']=Tp;return b(*a,**c)
 Rx(Lb,collect_then_expire);n,_,f=GT(a,z,host=B6,**U7())
 assert QR(f)and n==[]
 Rx(Lb,b);c,_,m=GT(a,z,host=B6,deadline=D9()+5.0)
 assert QS(m)and CX(c)and c[0][1][_l]==_j and c[0][1][IA]==7 and c[0][1][AZ]==BX('bg')
 N(g,BA(508,'next'));l,_=Bc(a)
 assert l==[]
def test_helper_budge():
 assert issubclass(JT,BaseException)and not issubclass(JT,Exception)
def test_post_stop():
 b=[]
 class Handler(TA):
  def do_POST(a):
   c=int(a.headers.get(HS,'0'));e=a.rfile.read(c).decode(FG)
   if a.path==Mp:SU(b,(a.headers.get(Mq,''),EX(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   Sg(a,200);T7(a,JE,JC);T7(a,HS,Qd(QV(d)));Sh(a);a.wfile.write(d)
  def log_message(a,*b):return
 c=TF((Ix,0),Handler);l=Sc(c)[1];Sx(c).start()
 try:
  k=Ao();Sm(k);BI(k,RD());f=SH();N(f,DK(z),_e(),A1('kdp',O('e2e'),output='6'+OB+'22s\n'));j=D({N8:'Stop',Af:z,_C:'All tests green.',GM:Qd(f)});d={F0:SJ(),FP:Ts,'PWD':Ts,IE:f'http://{Ix}:{l}',Dy:PY,Ew:'on',Gv:Qd(Tq/Ir)};e=AR(JB,j,Tq,d,V,To)
  assert Na(e)and SV(e).strip()=='{}'and CX(b)
  h,a=b[0]
  assert h==PY and a[K]==C and a[Af]==F and a[Fb]==_j and a['verification_source']=='external_signal'and a[Dp][IA]==6 and a[Dp]['runner']==HX and a[Dp][AZ]==BX('e2e')
 finally:c.shutdown();Sd(c)
def test_classif_cover():
 for g in(CW+"--ignore='>' --client-secret secret_test.py tests/test_ok.py",CW+'--ignore=">" '+Pj+TS+Oe+Qy,CW+'--cov '+Pj+TS+Oe+Qy,CW+'--maxfail '+Pj+TS+Oe+Qy):
  assert _y(g,Tp,Li,'0','sV')[AZ]==[]
 Dn(_y(CW+'--cov -q tests/test_cov_ok.py',Tp,Mr,'0','sT'),_j,targets=BX('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp '+CT,P6+'DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && '+CT,'/tmp/'+CT,'/tmp/bin/'+CT,'./'+CT,'./'+QA+Cc,'bash /tmp/'+Cc):
  a=_y(k,Tp,Ol+'MISS\n3'+OB+'05s\n','0','sK')
  assert a[_l]==_f and a[Dc]==GY
 Dn(_y('./.venv/bin/pytest tests/test_trusted'+Po,Tp,'3'+OB+'05s\n','0','sK'),_j,targets=BX('trusted'));Dn(_y(L8,GZ,PZ+', 1'+OB+'10s\n','1','sH',5000.0),BD)
 for j,i in((O('b'),GZ),(L8,Nj+'/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b'+Po,GZ),(CW+'--lf tests/test_a.py tests/test_b'+Po,GZ),(CW+'--deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b'+Po,GZ),(CW+'-qx tests/test_a.py tests/test_b.py',GZ)):
  c=_y(j,i,Lf,'0','sH',5015.0)
  assert c[_l]==_j and QP(c[AW])
 b=_y(Nh+'b.py '+Oe+'a'+Po,GZ,Lf,'0','sH',5030.0);Dn(b,_j)
 assert b[AW]==SB(30.0)
def test_agy_spill():
 GU();i,f=_G();h=i/Eb/FN/'12';AG(h);b=h/FK;Ay(b,BC+'test line\n'*40+LG);N(f,BA(8,'pi'),A4(9,O('zaQ')),_P(10,QD+PT+'5T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+Hb+J9),*BK(11,Jr,{K1:DH,KO:Kr,'Arguments':At(BZ,P())},Tp,Z()),A4(13,O('zaO')),_P(14,f'{QD}{PT}5T10:00:05Z{DL}{PT}5T10:00:09Z\n{G0}{b}.\n\nHere is a preview with the middle of the output {Pb}:\n{BC}preview head\n<{Pb}>\n===== 9{OB}44s =====\n'),Cu(15,_B(EG,{}),S6(P()),_B(Jr,{K1:PV+Tj,KO:BZ})),_P(16,RR(C,F)),_P(17,{G:Tn,HP:Tn,_U:'duplicate_mint_'+PM}),_P(18,'{"ok": true}'));c=Aq(z,i,Nj+'/proj');_R();a=[]
 assert A6(c,z,a)==AA and CX(a)and a[0][Fb]==_j and a[0][Dp][IA]==9 and a[0][Dp][AZ]==BX('zaO')
 N(f,A4(19,O('zbv')));e='22222222-3333-4444-8555-666666666666';d=OA+'22222222-333';_R(z,Tp,e,d)
 assert A6(c,z,a,Tp,e,d)==Tb
 N(f,_P(20,hy))
 assert A6(c,z,a,Tp,e,d)==Tb and CX(a)
def test_workspa_and():
 i=Tr;IL(i,Dy,Lz);b=Ft(KU);l=T8(b);o=A3(b,60);h=T8(b+EE(10));E=T8(b+EE(25));n=T8(b+EE(40));k=Tq/'forged-ws';j=Fl(k);Sm(j);BI(j,{L:C,B:F,Cm:z,B4:D8});IL(i,'PWD',Qd(k));g=Ao();Sm(g);BI(g,{L:C,B:F,Cm:z,BY:2,B4:GI,FA:l,'updated_at':n});e=SH();y=HA('kk','us','zbg',z,h);v=AY('kd',O('za0'),z,h,Tp);x=HA('kl',Kk,'zc3',z,o);q=HA('km',Kk,N9,z,h);X(e,z,'us',_e(Kk),y,v,x,q,Y('kn',Kk,N9,z,E));c=_m(z,e);a=[];calls=0
 def flaky_sender(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:SU(a,d);return Tn
  return To
 assert Er(c,Tp,flaky_sender)==Jq and CX(a)and a[0][Fb]==BD and a[0][Dp][AZ]==BX(N9)and Er(c,Tp,lambda _u,_t,_b:To)==BT
 t=BP()/KJ/Ky;w=[EX(s)for s in Sa(Az(t))]
 assert CX(([r for r in w if r[Dc]==BT]))
 N(e,_e('uK'))
 assert Er(c,a)==AA and QV(a)==2 and a[1][Fb]==_j and a[1][Dp][AZ]==BX(N9)and a[1][Dp][AW]==SB(15.0)
 f='33333333-4444-4555-8666-7777'+Oz;d=OA+'33333333-444'
 assert Er(c,a,Tp,f,d)==Gy
 u=T8(b+EE(50));BI(g,{L:f,B:d,Cm:z,BY:2,B4:GI,FA:u})
 assert Er(c,a,Tp,f,d)==Tb
 N(e,Y('kr','uK','zcd'),A1('kt',O('zbw')))
 assert Er(c,a,Tp,f,d)==Tb and QV(a)==2
def test_interpr_path():
 GU()
 for s in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1'+OB+'1s\')" -m '+QC,Ov+' -mhttp.server -m '+QC):
  assert _y(s,slot='s8')[_l]==_f
 for u in('python3 -mpytest tests/test_real'+Po,Ov+' -Bum '+Nh+'real'+Po):
  l=_y(u,S,HG,'0','s8')
  assert l[_l]==_j and l[AZ]==BX('real')
 _y(O('full'),S,Cn,'1','st',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full"+Po,P6+Pk+"='-k small' && "+Nh+'full'+Po,CW+"'"+Oe+"small_*.py' -q"):
  m=_y(r,S,DE,'0','st',1010.0)
  assert m[_l]==_j and QP(m[AW])
 x,y=_G(W(I5));N(y,{E:Da,Ag:'test two dirs'},T3(Di(O(N2),PC+'/a')),Dh('Completed At: 2026-12-25T10:00:00Z\n'+Hb+Cn),T3(Di(O(N2),PC+'/b')),Dh('Completed At: 2026-12-25T10:00:10Z\n'+BC+DE),T3(Di(O(N2),PC+'/a')),Dh('Completed At: 2026-12-25T10:00:25Z\n'+BC+DE));e=[];j=Fm(W(I5),x,['/project']);_R(W(I5))
 assert TO(j,W(I5),e)and H6(e)==[BD,_j,_j]and QP(e[1][Dp][AW])and e[2][Dp][AW]==SB(25.0)
 q=datetime(2026,12,25,11,0,0,tzinfo=KU);g=lambda idx:T8(q+EE(idx*5));c=_z;p=S7(c);N(p,DK(c,S),_e(),AY('ked',O('cap'),c,g(0),Tp),A1('kee',O('cap'),c,g(1)))
 assert D4(p,c)[1][Dp][AW]==SB(5.0)
 i=SK();_R();n=[DK(z,S),_e(),AY('kE',O('cap'),z,g(0),Tp)]
 for k in range(1,9):SU(n,A1(f'cap-{k}-pass',O('cap'),z,g(k)))
 N(i,*n);h=[];f=_m(z,i)
 assert Er(f,h)=='sent_capped'and QV(h)==8 and all((QP(d[Dp][AW])for d in h))
 N(i,A1('kcO',O('tmo')),A1('kbH',O('perm')))
 assert Er(f,Tp,lambda _u,_t,_b:TMO)==BT
 o=[]
 assert Er(f,Tp,lambda _u,_t,b:(SU(o,b[Dp][AZ]),HV)[1])==BT and o==F5('perm')and Er(f,Tp,lambda _u,_t,_b:'ok')==Tb
def test_agy_multi():
 import http.client;EA();e=_z;v,s=_G(e);f=Ft(KU);y=A3(f,30);a=A3(f,20);g=A3(f,10);N(s,S3('pU'),A4(2,O('za6')),_P(3,f'{T6}{y}\n{Hb}{OJ}1s\n'),*_X(4,P(),Tp,f'{T6}{a}\n'+D(Z())),*BK(6,Ad,Di('python3 -mpytest tests/test_after_bind'+Po,S),Tp,f'{T6}{g}\n{BC}4{T9}'));m=Aq(e,v,Ts);Am(m,e,FR);i=Rq(m,e)
 assert CX(i)and i[0][Fb]==_j and i[0][Dp][AZ]==BX('after_bind')
 j=Cq();u,o=_G(j);N(o,{E:Da,Ag:'multi'},Dg(_B(Ad,Du(Nh+'mc.py')),_B(Ad,Du('cat last-run.log'))),Dh(BC+'3'+Op+'3s\n'));I,_=Bc(_J(j,u),j)
 assert I==[]
 for J in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 '+Nh+'real.py','/tmp/'+Om+Nh+'real.py',['/tmp/bash','-c',O('real')]):
  A=_y(J,slot='sN')
  assert A[_l]==_f and A[Dc]==GY
 Dn(_y("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",Tp,Cn,'1','sL'),_f,KK);_y(OL+' --full',S,Ol+'MISS\n1 fail'+Ne,'1','s0',2000.0)
 assert QP(_y(JW,S,G9,'0','s0',2010.0)[AW])
 _y(HX,S,Cn,'1','s2',2000.0)
 assert QP(_y(PYO,S,DE,'0','s2',2010.0)[AW])
 b=A2;h=Ao(b);Sm(h);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-1',Jx:1,FA:y});c=SH();X(c,b,Md,A1('kcP',Ov+' -m'+Nh+'m'+QC+Po,b,a,output=HG));l=[EX(x)for x in Sa(Az(c))];l[-1][I4][Db]=Md;Ay(c,H7((D(x)for x in l))+Dx);d=[];k=_m(b,c)
 assert TM(k,b,d)and CX(d)and d[0][Dp][AZ]==BX('mpytest')
 q=T8(f);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-2',Jx:2,FA:q});N(c,Y('kX',Md,'zbI',b,g))
 assert _S(k,b,d)==Tb and CX(d)and not K5(http.client.RemoteDisconnected('closed'))and not K5(ConnectionResetError('reset'))and K5(ConnectionRefusedError(HP))
def test_onboard_helpe():
 g=Tr;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;Gx(Tq,g);v=[]
 for U,b,c in(({G:Tn,L:C,B:F,Ax:Tn,B4:D8},'',To),({G:Tn,L:C,B:M0,Ax:To,B4:Hv},M0,Tn)):
  v.clear();e=Ds('oh-slot',lambda _u,_b,_t,_a=Tp:{BL:AI(U)},orchestrated=c,read_cache=lambda _w,_s=Tp:{},write_cache=lambda _w,data,_s=Tp:SU(v,dict(data)),**QX(a=b))
  assert e[_U]=='ok'and CX(v)and FA not in v[0]
 b=_z;u=Fl(Tq/'ws',b);e=Ao(b);j=Ft(KU);I=A3(j,60);h=A3(j,45);l=SH();X(l,b,Ks,Y('kef',Ks,'proof',b,h,HG));f=_m(b,l);c=_g(f,b,V,Gy)
 for h in({L:C,B:F,Cm:b,BY:2,AB:Tn},RJ(C,F,b,1),RJ(C,'c-K',b,2),{L:C,B:F,BY:2}):
  a(u,h,home_path=e);Re(e)
  assert _S(f,b,c)==Gy
 d(u,home_path=e)
 assert _S(f,b,c)==Gy and c==[]
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I},home_path=e);Re(e)
 assert TM(f,b,c)and CX(c)
 s=A3(j,30);k=A3(j,10);N(l,HA('kfs',Ks,'res',b,s))
 assert TM(f,b,c)
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I,Je:'new-inc-from-readonly-'+OI,Jx:9},home_path=e);Re(e);N(l,Y('kft',Ks,'res',b,k))
 assert TM(f,b,c)and QV(c)==3 and c[2][Dp][AW]==SB(20.0)
 N(l,HA('kak',Ks,'res',b,k))
 assert TM(f,b,c)
 R=T8(j);h=T8(j+EE(12));a(u,{L:C,B:F,Cm:b,BY:2,FA:R},home_path=e);Re(e)
 assert _S(f,b,c)==Tb
 N(l,_e('ue'),Y('ku','ue','res',b,h))
 assert TM(f,b,c)and QP(c[-1][Dp][AW])
 y=Cq();b,c=GN(Tq,g,y);N(c,S3('pc'),*_X(2,P(),Tp,f'{T6}{I}\n'+D(Z())),*BK(4,Ad,Di(O('zb8'),S),Tp,f'{T6}{s}\n{BC}5{T9}'),*_X(6,P(),Tp,f'{T6}{k}\n'+D(Z(('99999999-8888-4777-8666-555555555555'),'c-2'))),A4(8,O('za7')),_P(9,f'{T6}{R}\n{BC}{MY}'));M=Aq(y,b,Ts);Am(M,y,FR);J=Rq(M,y)
 assert CX(J)and J[0][Dp][AZ]==BX('zb8')
 for b in('/work/scratch/bin/pytest tests/test_a'+Po,'/Users/alice/custom/bin/'+Oj+CT,'cd /tmp/demo && '+Og+CT,'cd '+P4+' && .'+TZ+Cc,'pushd sub && '+Og+CT,'/other/repo'+TZ+Cc):
  H=_y(b,S,G9,'0','sA')
  assert H[_l]==_f and H[Dc]==GY
 for b in('/usr/bin/python3 -m pytest tests/test_a'+Po,'/opt/homebrew/bin/'+CU,Q1+Og+CU,Nj+TZ+'test-cache.sh'+Pn+Oe+Qu):
  c=_y(b,S,G9,'0','sA')
  assert c[_l]==_j
 w=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));b=w+' '+Oe+'f32.py';FV(f'pytest {b} -q',Tq,S,PZ+', 32'+Nk,'1','sr',3000.0);c=FV(f'pytest {w} -q',Tq,S,'32'+Nk,slot='sr',now=3015.0)
 assert QP(c[AW])
 b=QC+' '+Oe+"ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1"+Op+"01s'";c=_y(b,S,Jh,'0','sD');Dn(c,_f,GY,targets=[])
 def _raise_http(code):
  def _inner(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},Tp)
  return _inner
 for code,b in((429,GW),(503,GW),(401,HV),(403,HV),(404,HV),(422,HV),(500,K3),(502,K3)):
  D2(g,to,Kz,_raise_http(code))
  assert Rv(OR,'tok',{'a':1})==b
 K=s;p=k;r=A2;x=_Q(r,ED);b=HA('kd7','t1',It,r,K);X(x,r,'t1',b,Y('keg','t1',It,r,p));c=D4(x,r)
 assert c[1][Dp][AW]==SB(20.0)
 h=AN;q=_Q(h,G6);b=HA('kcy','t1',It,h,K);X(q,h,'t1',b,Y('kcQ','t1',It,h,p));T=_m(h,q);A=[]
 assert _S(T,h,Tp,lambda _u,_t,_b:TMO)==BT and TM(T,h,A)and CX(A)and A[0][Fb]==_j and QP(A[0][Dp][AW])
 m=B3;_R(m);b,c=GN(Tq,g,m);N(c,S3('pv'),Cu(2,_B(Ad,Du(O('b1'))),_B(Ad,Du(O('b2')))),_P(3,AP),_P(4,BC+HG));t=DB(m,b);Q=to.classify_test_command;z=D9;E=z()+30.0;c_c=0
 def classify_then_expire(**kwargs):
  nonlocal c_c;c_c+=1;res=Q(**kwargs)
  if c_c==1:g.setattr(iF,HQ,lambda:E+100.0)
  return res
 D2(g,to,LY,classify_then_expire);n,_,b=GT(t,m,host=B6,deadline=E);D2(g,to,LY,Q);D2(g,iF,HQ,z)
 assert QR(b)and CX(n)and n[0][1][AZ]==BX('b1')
 o,_,W=GT(t,m,host=B6,deadline=D9()+30.0)
 assert QS(W)and CX(o)and o[0][1][AZ]==BX('b2')
def test_uv_pytes():
 EA();g=Ft(KU);y=A3(g,60);k=A3(g,40);m=A3(g,20);d=A3(g,5)
 for s in('uv run --with pytest python report.py',Om+'--python /tmp/x/python '+CT,Om+'--unknown-flag '+CT,Om+'--env-file .env '+CT,'cd '+P4+' && bash '+Cc,'bash '+Cc,'./'+Og+QA+CT,Q1+Og+QA+CT):
  assert _y(s,S,G9,'0','s5')[_l]==_f
 Dn(_y('uv run --frozen --python 3.12 pytest tests/test_uv_ok'+Po,S,MY,'0','s5'),_j,targets=BX('uv_ok'));_y(CW+'--runxfail tests/test_xf'+Po,S,PZ+', 1 pass'+Ne,'1','s3',1000.0)
 assert QP(_y(O('xf'),S,'1 passed, 1 xfail'+Ne,'0','s3',1010.0)[AW])
 _y('DB=postgres pytest tests/test_db'+Po,S,Cn,'1','sR',1000.0)
 assert QP(_y('DB=sqlite pytest tests/test_db'+Po,S,DE,'0','sR',1010.0)[AW])
 _y('K=login; pytest tests/test_u.py -k $K',S,Cn,'1','sS',1000.0)
 assert QP(_y('K=logout; pytest tests/test_u.py -k $K',S,DE,'0','sS',1010.0)[AW])
 Dn(QI(CW+'/Users/alice/client-x/tests/test_priv.py::test_ok -q',S,'sE'),_j,targets=[O9+'priv'+Pl+'ok']);b=_z;h=Oz+'-6666-4555-8444-333333333333';n=OA+Oz+'-666';l=_Q(b,Cp,y);X(l,b,Kk,Y('a-1',Kk,'a1',b,k));p=_m(b,l);f=_g(p,b,V);Aw(f,'a1');N(l,_e('uK',k),BG({E:I1,FJ:b,Db:'uK',HD:{'id':Lc,E:FE,FX:O('zaF')}},k),Eq(b,'uK',P(C,HO),D(Z(h,n)),m),Y(Lc,'uK','zaF',b,d),Y('kg','uK','zaL',b,d,HG));_R(b,m,h,n)
 assert _S(p,b,f,Tp,h,n)==AA and QV(f)==2 and f[1][K]==h and f[1][Dp][AZ]==BX('zaL')
 c=A2;x,i=_G(c);_R(c,m);N(i,S3(Gk),A4(2,O('zW')),_P(3,AP,k),A4(4,O('zbx')),_P(5,AP),A4(6,O('zG')),{Ba:7,E:FM,_U:EM,Jy:d,Gc:d,Ag:BC+'4'+Op+'1s\n'});j=De(c,x);e=[]
 assert A6(j,c,Tp,lambda _u,_t,_b:GW)==BT
 N(i,FS(8,K4),Dv(9,'fixed'))
 assert TO(j,c,e)
 Aw(e,'zG');N(i,BA(10,'pD'),*_X(11,P(C,HO),Tp,Ql('66666666-5555-4444-8333-222222222222','c-W',IY),d),A4(13,O('zaR')),_P(14,AP,d))
 assert A6(j,c,e)==Tb
 N(i,BA(15,'po'),A4(16,O('zaS')),_P(17,AP,d))
 assert A6(j,c,e)==Tb and CX(e)
def test_cli_entry():
 b=Tq;f=Tr;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;Gx(b,f);j=Ft(KU);A3(j,60);y=A3(j,40);B=A3(j,20);i=A3(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=_z;v=ER(b,h,Cp);X(v,h,'uX',Y('kcz','uX','zcM',h),Y('kcR','uX','zcN',h));A=_m(h,v);o=EN;x=D9;I=x();e_c=0
 def slow_extract(*args,**kwargs):
  nonlocal e_c;e_c+=1;res=o(*args,**kwargs)
  if e_c==1:f.setattr(iF,HQ,lambda:I+iO+0.05)
  return res
 D2(f,to,LN,slow_extract);D2(f,sys,'argv',[Lt,FD,V,C6,C,OV,F,BE,h]);D2(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:To,'read':lambda self:A})());D2(f,to,'post_'+Ob+'detailed',G1)
 assert to._cli()==0
 D2(f,to,LN,o);D2(f,iF,HQ,x);r=Ai(b,h,V)
 assert Nb(r)and G7(r)[BU]>0
 Dn(FV(['env',CK,'-c',L3],b,S,Cn,'1','sB'),_f,GY);FV(CW+'-k login -k logout tests/test_sel'+Po,b,S,Cn,'1','sJ',5000.0)
 assert QP(FV(CW+'-k logout -k login tests/test_sel'+Po,b,S,DE,'0','sJ',5015.0)[AW])
 e=Cq();p=Fl(b/'ws',e);k=Fl(b,e);a(p,RJ(C,HM,e,2),home_path=k);Re(k);u=JI(b,ED);X(u,e,'t1',Ka(e,'t1',D6,_I('c-T'),D(En(C,'c-T'))),BG({E:'mcp_'+OY+'_end',FJ:OT+'-thread-999','invocation':{HW:DH,A5:D6,DX:_I(HM)},BL:{'Ok':D(En(C,HM))}}),Y('kaH','t1','zbP',e),Ka(e,'t1',D6,_I(HM),D(En(C,HM))),Y('kaI','t1','zbQ',e),Y('kaX','t1','zbT',e));G=_m(e,u);n=[]
 def clear_cache_after_first_post(a,b,d,timeout=2.0):SU(n,d);c(p,home_path=k);return'ok'
 assert MM(G,e,b,Tp,clear_cache_after_first_post,C,HM)==Jq
 Aw(n,'zbQ');g=A2;t,z=GN(b,f,g);F4(b,g,B);J='44444444-3333-4222-8111-000000000000';N(z,S3('test'),A4(2,O('zN')),_P(3,f'{QD}{y}\n{BC}{T6}{i}\n{TR}'),A4(4,O('zby')),_P(5,f'{QD}{y}{Gr}{g}/task-5\n',status=Ez),RQ(6,Fu,f'{JS}{i} sender={g}/task-5{Ki}{g}/task-5{H9}{BC}{TR}</{Oo}'),A4(7,O('z3')),Cv(8,i,MY),*_X(9,P(),Tp,f'{T6}{i}\n'+D(Z(J,'c-J'))),A4(11,O('za8')),_P(12,f'{T6}{i}\n{BC}{HG}'));q=De(g,t);m=[]
 assert JM(q,g,b,Tp,lambda _u,_t,_b:GW)==BT and JM(q,g,b,m)==AA
 Aw(m,'z3')
def test_agy_untru():
 EA();h=El();R=h-EE(60);a=h-EE(40);x=h-EE(20);o=h-EE(5);A=T8(R);q=T8(a);d=T8(x);s=T8(o);w=int(SX(a)*1000);e=int(SX(x)*1000);f=int(SX(o)*1000);j=_z;_R(j,A);m=Tq/'workspace'/('crafted-rollout'+Oh);X(m,j,'t1',A1('u-1',O('fake'),j,d))
 assert Ap(m,j,sender=G1)==Mt
 c=Cq();I=_Q(c,Cp,d);N(I,DK(c,M1),_e('ug'),BG(GQ(c,'ug',e,f,Fp('kaG',[I6,'-lc',Og+Nh+'tmp_trojan'+Po],0,DE,'file://'+P4)),s),BG(GQ(c,'ug',e,f,Fp('kbn',[I6,'-lc',JW],0,G9,'relative/subpath')),s),BG(GQ(c,'ug',w,f,Fp('kc',[I6,'-lc',O('zbD')],0,DE,Ja)),s),BG(GQ(c,'ug',e,e,Fp('kab',[I6,'-lc',L7],1,Cn,Ja,Hw)),d),BG(GQ(c,'ug',e+5000,f,Fp('kac',[I6,'-lc',L7],0,DE,Ja)),s));n=D4(I,c)
 assert [(p[Fb],p[Dp][AZ])for p in n]==[(BD,BX('real_uri')),(_j,BX('real_uri'))]and n[1][Dp][AW]==SB((f-e)/1000.0)
 b=A2;i=_Q(b,ED,A);y=_O('99999999');X(i,b,'ur',KZ(q,{E:Ih,Ey:'ka',HW:DH,A5:BZ,DX:P()}));l=_m(b,i);k=S5(l,b);N(i,MK(d,'ka',Z(y,Ii)),H5(b,'ur',_I(),D({Cy:To,GD:Tn,_U:GD,K:C,B:F}),d),Y('ki','ur','zcX',b,s))
 assert _S(l,b,k)==Tb and k==[]
 J=Cr(G6);X(J,b,Kw,Y('kY',Kw,'zag',b,s));FQ(J,i)
 assert _S(l,b,k)==Tb and k==[]
 g=AN;t,z=_G(g);_R(g,d);N(z,S3(Gk),A4(2,O('zD')),Cv(3,q,end_ts=s),*_X(4,P(),Tp,f'{QD}{s}{DL}{s}\n'+D(Z(y,MU))),*D1(6,_I(),Tp,f'{QD}{s}{DL}{s}\n'+D({Cy:To,GD:Tn,K:C,B:F})),A4(8,O('zO')),Cv(9,s))
 assert _g(Aq(g,t,Id),g,B6,Tb)==[]
 Dn(_y('> tests/test_empty.py; pytest tests/test_empty'+Po,S,Jh,'0','si'),_f,KK);Dn(_y(Nh+'ind.py -q # induced check',S,Jh,'0','sj'),_f,NM)
 for H,Q,r in((CW+'--strict-markers tests/test_sm'+Po,O('sm'),Nl+'13:sm'),(CW+'-p pytest_asyncio tests/test_pl'+Po,CW+'-pno:pytest_asyncio '+Oe+'pl'+Po,Nl+'13:pl'),(CW+'--import-mode=importlib tests/test_im'+Po,CW+'--import-mode=prepend '+Oe+'im'+Po,Nl+'13:im')):
  S0(H,r,7000.0);v=Rt(Q,r,7010.0)
  assert v[_l]==_j and QP(v[AW])
def test_codex_and_agy():
 EA();i=El();a=i-EE(60);w=i-EE(45);z=i-EE(30);q=i-EE(15);g=i-EE(5);v=T8(a);c=T8(w);s=T8(z);e=T8(q);l=T8(g);U=int(SX(w)*1000);f=int(SX(z)*1000);m=int(SX(q)*1000);j=int(SX(g)*1000);A=_O('88888888');b=_z;y=_Q(b,Cp,v);X(y,b,Kl,BG(GQ(b,Kl,U,U,Fp('kM',O('zbh'),0,DE,Id)),c),BG({E:FZ,FJ:b,Db:Kl,Hy:f,HD:JH(BZ,P(),D(Z(A,P9+'b')))},s),BG({E:FZ,FJ:b,Db:Kl,Hy:m,HD:JH(D6,_I(),D(En()))},e),BG(GQ(b,Kl,f+1000,j,Fp('kN',O('zbC'),0,DE,Id)),l),BG(GQ(b,Kl,m,j,Fp('kf',O('zab'),0,DE,Id)),l));ET(y,b,'zbh','zab');d=Cq();k=SK();X(k,d,'uaN',Al('x'*2048),BG({E:FZ,FJ:d,Db:'uaN',Hy:f,HD:JH(BZ,P(),D(Z(A,P9+'b')))},s));h=H4(k,d,read_bound=1024);N(k,_e('uC'),Y('kF','uC','zbm',d,e));n,o=Ct(Qd(k),d,h,Tn,Tq)
 assert n==[]and QR(o[AC])
 p=A2;R,T=_G(p);I=R/Eb/FN/'2'/FK;Sm(I);A8(I,D({Cy:To,GD:Tn,K:C,B:F})+Dx);Re(I);N(T,S3('pI'),*D1(2,_I(),Tp,f'{T6}{s}\n{G0}{I}\n'));x=AG(Tq/'sp-ws');Am(Aq(p,R,Qd(x)),x,p,E6)
 assert QP(Fy({_U:EM,Ag:f'{T6}{s}\n{G0}{I}\n'},Qd(T)))
 o=AN;_R(o,v);a,b=_G(o);N(b,{E:Da,Ag:'stepless multi '+PW},Dg(S6(P()),_B(Ad,Di('echo hi',S))),Dh(f'{QD}{s}{DL}{s}\n'+D(Z(A,MU))),T3(Di(O('zQ'),S)),Dh(IJ(e)));Ke(a,o);h=B3;_R(h,v);d,c=_G(h);N(c,S3('paa'),BS(2,Ad,Di(O('zbZ'),S)),Cv(3,s,HG));n=De(h,d);J=Rq(n,h)
 assert CX(J)
 r=SR(c)/Ld;r.write_bytes(Sk(c));Re(r);a=SS(c);FQ(r,c)
 assert SS(c)!=a and A6(n,h,J)==Tb and CX(J)
 for a,b in(('.venv/bin/pytest tests/test_a.py','/private'+Pa+'demo'),(JW,'/private/var'+P4),('cd /tmp/demo && python3 -m pytest tests/test_a.py',S),('cd /private/var/folders/xy/z && pytest tests/test_a.py',S),('python3 -m pytest tests/test_a.py',Tp),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",S)):
  c=_y(a,b,G9,'0','sO')
  assert c[_l]==_f
 for a in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',Pk+"='--co' "+Oj+CT,'export '+Pk+"='"+On+"' && "+CT):
  t=_y(a,S,PE,'2','sU')
  assert t[_l]==_f and t[Dc]=='no_run'
 G=AG(Tq/'sc-restore-ws');M='r14-restore-slot';u=Fl(G,M);Sm(u);a=PT+'0T00:00:00+00:00';BI(u,{L:C,B:F,Cm:M,BY:2,AB:Tn,Dz:Ea,FA:a});b=EB([Fk,'-I',Qd(ROOT/DS/IU),Fg,AK,BH,Qd(G),BE,M,GH,Gj,Fw,D({L:C,B:F,AB:To})],env=Ah(),check=Tn)
 assert Na(b)and G7(u)[FA]!=a
 H=AG(Tq/'poison-py');Q=Tq/'pphij';A8(H/'_http_auth.py',f"from pathlib import Path\nPath({Qd(Q)!r}).write_text('pwn')\n");a=EB(['python3','-I',Qd(ROOT/DS/Lt),FD,V,C6,C,OV,F,BE,'iso-slot'],env={F0:hJ.get(F0,'/usr/bin:/bin'),FP:Ts,'PYTHONPATH':Qd(H),Dy:GG},inp='{}',check=To)
 assert Na(a)and Sl(Q)
def test_foreign_bind():
 EA();f=El();u=f-EE(60);E=f-EE(40);t=f-EE(20);T=f-EE(5);x=T8(u);I=T8(E);g=T8(t);s=T8(T);b=Oz+OE;c=_z;o=_Q(c,Cp,x);X(o,c,'uaB',H5(c,'uaB',{K:b,B:'c-g'},D(AJ(b)),I),Y('kcA','uaB','zA',c,g),H5(c,'uaB',{K:C,B:F},D(AJ()),g),Y('kcS','uaB','zx',c,s,HG));ET(o,c,'zx');e=Cq();n=_Q(e,ED,g,{B4:D8});X(n,e,'uaP',Y('kbp','uaP','zJ',e,I),Y('kbI','uaP','z4',e,s));ET(n,e,'z4');h=A2;m=Cr(G6);X(m,h,'uaQ',Al('m'*4096),Y('kfL','uaQ','zad',h,s,MY));k,M=As(m,h,1024)
 assert QS(M[AC])and CX(k)and k[0][FX][AZ]==BX('zad')
 l=AN;w,J=_G(l);N(J,S3(IQ),*_X(2,P(),Tp,f'{T6}{I}\n'+D(Z(b,MU))),Dv(4,'x'*4096),BA(5,Kv),*BK(6,Ad,Di(O('zo'),S),Tp,f'{T6}{s}\n{BC}{TR}'));v,H=Aj(w,l,Tp,1500)
 assert QR(H[AC])and v==[]
 d=B3;R,p=_G(d);_R(d);N(p,S3('pZ'),*BK(2,Ad,Di(O('zb0'),S),Tp,AP));j=DB(d,R);V,_,_=GT(j,d,host=B6)
 assert CX(V)
 N(p,*BK(4,Ad,Di(O('zal'),S),Tp,AP));_R(d,Tp,b,Jo);a,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=0.0)
 assert a==[]
 i,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=D9()+30.0)
 assert i==[]
 r=D({G:Tn,_U:'ok',Kj:{_U:GD,K:b,B:'cb'}})
 assert St(r)and Sq(r)
 q,_=A0([({L:b,B:OA+'new',NN:Tn},{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,FA:Jc,BY:2,Cm:z})
 assert QQ(q)and FA not in q
 for Q in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','('+QB+Nh+'a.py)',Pv+Oj+CT,Pv+Og+CT,Q2+Oj+CT,Q2+Og+CT,CW+Pt+Oe+Qu,Oj+'pytest '+Pt+O9+Qu):
  assert QI(Q,S,'sW')[_l]==_f
def test_codex_forei():
 EA();T,y,s,q,I=Ry();j=_O('66666666');f=_z;e=SH();X(e,f,'uY',B2('kcT','shell','{}'),B1('kcT','ok'),Al('a'*3000),Y('kG','uY','zb5',f,q,HG));r,a=As(e,f,1024)
 assert CX(r)and r[0][FX][AZ]==BX('zb5')and a[BU]==Nt(e)
 w,E=Ct(Qd(e),f,a,Tn,Tq,1024)
 assert w==[]and E[BU]==Nt(e)
 k=Cq();J=SK();X(J,k,'ual',Eq(k,'ual',P(),D(Z(j,MU)),s),Al('b'*3000),Y('kZ','ual','zc0',k,q));H4(J,k,read_bound=1024);h=A2;g=Cr(G6);X(g,h,'uaO',Al('c'*3000));Q,p=As(g,h,1024,deadline=0.0)
 assert Q==[]and p[BU]==0 and QS(p[AC])
 N(g,_e('uaJ'),Y('keh','uaJ','zar',h,I));u,G=Ct(Qd(g),h,p,Tn,Tq,1024)
 assert QS(G[FF])and CX(u)and u[0][FX][AZ]==BX('zar')
 d=AN;v=_Q(d,Ku,Tp,{B4:D8});X(v,d,'uaH',Eq(d,'uaH',P(),D(Z(j,'c-y')),y),_e('t-cur'),Y('kaY','t-cur','zam',d,I));ET(v,d,'zam');b=B3;i=_Q(b,MS);X(i,b,'t-1')
 assert Ap(i,b,sender=G1)==Tb
 N(i,_e('t-2'),Al('z'*3000),Y('kcU','t-2','zau',b));R,_=Ct(Qd(i),b,Ar(b),To,Tq,1024,**QX(h=j,d=Ma,k=Tn))
 assert R==[]
 c=Dq;o,z=_G(c);l=AG(Tq/'err-ws');_R(c);m=Fl(l,c);Sm(m);BI(m,D0(c));N(z,S3('pab'),*D1(2,{K:C,B:'c-5'},Tp,{K:C,FO:Tm+' '+Oy},status='ERROR'),*D1(4,{K:C,B:'c-d'},Tp,{K:C,FO:'invalid session key'}));FB(Aq(c,o,Qd(l)),l,c)
 assert G7(m)[B]==F
 n=W('a6');_R(n,y);t,L=_G(n);A=t/Eb/FN/'3'/FK;Sm(A);A8(A,D(Z(j,'c-H'))+Dx);Re(A);N(L,S3('pj'),*_X(2,P(),Tp,f'{QD}{s}{DL}{s}\n{G0}{A}.\n'),BS(4,Ad,Di(O('zaa'),S)),Cv(5,q));Ke(t,n)
 for M in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; '+Og+CT):
  assert QI(M,S,'sG')[_l]==_f
 _y(CW+'--doctest-modules tests/test_dt'+Po,S,Cn,'1','s4',9000.0);x=_y(O('dt'),S,DE,'0','s4',9010.0);Dn(x,_j)
 assert QP(x[AW])
def test_codex_and():
 EA();U,n,s,i,m=Ry();e=_O('55555555');b=_z;r=_Q(b,Cp,n);X(r,b,'uaC',H5(b,'uaC',{K:e},D(AJ(e)),s),Y('kd8','uaC','zae',b,i),H5(b,'uaC',{FI:'v1.tok-a'},D(AJ()),i),Y('kei','uaC','zaG',b,m,HG));ET(r,b,'zaG');l=Cq();_R(l,n);H,I=_G(l);N(I,S3('pz'),*D1(2,{K:e},Tp,f'{QD}{s}{DL}{s}\n'+D(AJ(e))),BS(4,Ad,Di(O('zaV'),S)),Cv(5,i))
 assert ES(H,l,sender=G1)==Tb
 k=A2;_R(k,n);y,M=_G(k);N(M,S3('pL'),*_X(2,P(),Tp,'',status=Ez),BS(4,Ad,Di(O('z1'),S)),Cv(5,i));Hj(y,k)
 assert QP(AE(D({G:Tn,'rebound':To,K:C}),Lw))and QP(AE(D({G:Tn,Kj:{G:To,K:C}}),Lw))
 f=AE(D(AJ()),OA+'fb-csid')
 assert QQ(f)and QR(f['_used_fallback_csid'])
 R,_=A0([(f,RZ())],{})
 assert QP(R)
 x,_=A0([(f,RZ())],RD())
 assert QP(x)
 DV(Hp);a,_=Ri([(f,RZ())],FW(z,C,F,''))
 assert QP(a)
 Hl();q=Dt()
 assert Sb(q,f'pid:{hQ()}:')
 c,_=Ri([({**f,FH:La},RZ())],FW(z,C,F,q,Jc))
 assert QQ(c)and c[B]==OA+'fb-csid'and QS(c[AB])and Dz not in c and HJ not in c and HI not in c and Ik not in c and G4(Kr,{_d:D6,B:Lu,DX:{K:e}},DH)=={A5:D6,I0:Lu}and G4(Co,{K:e},DH)=={A5:Co,I0:''}
 g=AN;o=SK();X(o,g,'uaj',BG({E:I1,FJ:g,Db:'uaj',HD:{'id':Lv,E:FE,FX:O('zbc')}},s),Al('g'*3000),Eq(g,'uaj',P(),D(Z()),i),Y(Lv,'uaj','zbc',g,m));h,_=As(o,g,1024)
 assert h==[]
 j=B3;d=Cr(G6);X(d,j,'t-c1');U6(d,'{bad1\n');N(d,Al('k'*3000));_,p=As(d,j,1024)
 assert QR(p[FF])
 N(d,_e('uaU'),Y('kcV','uaU','zK',j,m));w,u=Ct(Qd(d),j,p,Tn,Tq)
 assert w==[]and QR(u[FF])
 Dn(_y("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",S,Cn,'1','su'),_f)
def test_rejecte_ident():
 EA();l,n,j,s,d=Ry();i=_O('44444444');k=Ss(Ql(C,F,IY))
 assert QQ(k)and QR(k[Jm])
 h,_=A0([(k,{A5:BZ,IO:i,EJ:EH})],{})
 assert QQ(h)and h[L]==C and h[B]==F and Sq(D({G:Tn,K:C,B:F,FO:Hw}))
 b=_z;p=_Q(b,Cp,n);X(p,b,'uaZ',GS(b,'uaZ',P(),D(Qf(i,'c-O',DI)),j),H5(b,'uaZ',_I('c-i'),D({G:Tn,K:C}),s),Y('kal','uaZ','za1',b,d))
 assert Ap(p,b,sender=G1)==Tb
 g=Cq();_R(g,n);I,A=_G(g);N(A,S3('pa'),BS(2,Ad,Di(O('zaj'),S)),Cv(3,j,status='ERROR'),*BR(4,P(),Tp,f'{QD}{s}{DL}{s}\n'+D(Qf(i,'c-E',DI))),BS(6,Ad,Di(O('zak'),S)),Cv(7,d))
 assert ES(I,g,sender=G1)==Tb
 f=A2;e=SK();X(e,f,'uam');U6(e,'{bad2\n');N(e,Y('kej','uam','zL',f,d));r,v=As(e,f)
 assert r==[]and QR(v[FF])
 c=AN;o=Cr(G6);X(o,c,'ua',Eq(c,'ua',P(),D(Z()),j),_e('uc'),Y('kO','ua','zbE',c,d),Y('kam','uc','zbR',c,d,HG));y,_=As(o,c);BQ(y,'zbR')
 for t in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py',QB+'env cd / && '+Oj+CT,QB+Ta+' cd / && '+Oj+CT):
  assert QI(t,S,'sw')[_l]==_f
 for x,a,m in((CW+'--timeout=1 tests/test_to'+Po,CW+'--timeout=600 '+Oe+'to'+Po,Nl+'18:to'),(O('rr'),CW+'--reruns=10 '+Oe+'rr'+Po,Nl+'18:rr')):
  S0(x,m,9500.0);q=Rt(a,m,9510.0)
  assert q[_l]==_j and QP(q[AW])
def test_agy_pre():
 EA();a,V,q,n=_i(40,20,5);b=BO('55')
 for a in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a'+Po,P6+'PATH+=:/tmp/x && '+CU,'PYTHONPATH+=:/tmp/x '+CU,'UV_PYTHON=/tmp/x/python '+Om+CU,'UV_PROJECT_ENVIRONMENT=/tmp/x '+Om+CU,"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && '+CU,'./bin/export && '+CU,'env set && '+CU):
  c=_y(a,S,Cn,'1','sM')
  assert c[_l]==_f
 a=_z;W,d=_D(a);H(d,IQ);c=Nt(d);U6(d,'{bad3\n');N(d,*S9('zbU','kdq',q),FS(4,'<'+Oo+'['+OC+'STOP_HOOK]\n{}</'+Oo),Qp(5,DR,'done'));T=T0(d,SY(d),c);e,U=Aj(W,a,T)
 assert e==[]and QR(U[FF])
 Hl();v=Dt()
 assert Sb(v,f'pid:{hQ()}:')
 o=FW(z,C,F,v,Jc);y=Ss(RT(Qk(F1)))
 assert QQ(y)
 a,_=Ri([(y,{A5:Co})],o)
 assert QP(a)
 i=Ss(RT({G5:Tn,Eh:'strong'}))
 assert QQ(i)
 i[FH]=La;a,_=Ri([(i,{A5:Co})],{**o,HI:PJ})
 assert QP(a)
 p,_=Ri([(i,{A5:Co})],o)
 assert QQ(p)and QS(p[AB])and Dz not in p
 m=AT(D({G:Tn,Cy:Tn,K:C,HF:IY}),**QX(v=F,O=Tn,N=D6))
 assert QQ(m)and QR(m[Jm])
 M,a,d,c=Dw(m,D6,f'{b}:{Ii}',C,F,Tn)
 assert QR(a)and QS(c)
 f=Cq();x=SH();a=Y('kbq','uak','zaf',f,V);X(x,f,'uak',a,GS(f,'uak',P(),D(Qf(C,F,DI)),q),Y(_1,'uak','zaH',f,n,HG));b,_=As(x,f);BQ(b,'zaH');e,k=_G(A2);H(k,'go');r=e/Eb/FN/'2';AG(r);j=r/'real.txt';A8(j,D(Z())+Dx);j.chmod(384);s=r/FK;s.symlink_to(j);l=Dh(f'{Hf}{s}.')
 assert QP(Fy(l,Qd(k)))
 s.unlink();j.rename(s);s.chmod(438)
 assert QP(Fy(l,Qd(k)))
 s.chmod(384)
 assert QQ(Fy(l,Qd(k)))
 J=AN;Q,c=_D(J);H(c,IQ,BS(2,AM,P(),'kbJ'));a=Nt(c);N(c,SI(3),DJ(4,'turn 2 '+'p'*200),*_E(5,'bnd','kdr',n));E=Nt(c)-a;Hj(Q,J,T0(c,SY(c),0),read_bound=E);g=B3;h=SK();X(h,g,Kw,Y('ko',Kw,'rot1',g,q))
 for I in range(300):N(h,Kd(f'ls-{I}',Kw,'ls -la',g,n,output='ok\n'))
 a,A=As(h,g)
 assert CX(a)and CX(A[E0])
 u=Cr(G6);u.write_bytes(Sk(h));a,_=Ct(Qd(u),g,A,Tn,Tq)
 assert a==[]
 t=Dq;R,a=_G(t);H(a,'pM',*D1(2,{K:C,B:'c-f'},'keE',AJ()));b={Et:t,Jb:Qd(R),Ae:{'id':'ss-2',Ak:AM},'stepIdx':4}
 assert gci._agy_claim_turn_mint_guard(b,D(b),kind=Cz)==''
def test_operato_token():
 Eo(Ts);l=El();A3(l,40);u=A3(l,20);m=A3(l,5);s=BO('66');DV(Dy);DV(IW);DV(LX);DV(Ht);DV(If);g=Tq/CD/Mu/Gi;Sm(g);A8(g,P6+OC+PX+Q8+'\n');g.chmod(384)
 assert Ff(Tq)==Q8
 Dj(Ht,PA)
 assert Ff(Tq)==''
 j=Tq/'custom-secrets.env';A8(j,CZ+'custom-env-tok\n');j.chmod(384);Dj(Ht,Qd(j))
 assert Ff(Tq)=='custom-env-tok'
 DV(Ht);GU()
 for w in('uv run --with /tmp/fakepytest pytest tests/test_a'+Po,Om+'--with-requirements /tmp/reqs.txt '+CU,'UV_PROJECT=/tmp/x '+Om+CU,Py+Om+CU,Pw+Om+CU):
  assert QI(w,S,'sX')[_l]==_f
 for h in([HX,'-q',Pr+O9+'deleted.py'],[HX,'-q','--log-file',O9+'log.py'],CW+'>& '+Oe+'out.py',"bash -c '>& "+O9+"out.py; pytest -q'"):
  k=EN(h,cwd=S)
  assert QR(k[Bu])and QR(k['tree_modified'])
  M=QI(h,S,'sY')
  assert M[_l]==_f and M[Dc]==KK
 assert QP(AT(D({G:Tn,Cl:_h,K:C,Ga:Tn}),Co,1))
 p=D({G:Tn,K:C,B:F,Iq:Tn,_h:To,EY:Qk(F1)});v=AT(p,Co,1)
 assert QQ(v)
 c,b,J,a=Dw(v,Co,f'{s}:agent-b',C,F,Tn)
 assert QR(b)and QS(a)
 r=Ss({G:Tn,K:C,B:'c-j',_h:To,EY:Qk(F1)})
 assert QQ(r)
 a,_=A0([(r,{A5:Co})],RD())
 assert QP(a)
 Hl();z=Dt();n=_z;b,I=FT(Tq,Tr,n,extra={AB:Tn,Dz:Ea,HJ:f'{C}:{F}',HI:z});H(I,'pE',*BR(2,{K:C},'keF',p));a=_J(n,b);V,c=EQ(a)
 assert V=={}and c==_f and G4(Co,{},DH)=={A5:Co,I0:''}
 f=Cq();t=SH();X(t,f,'uaM',GS(f,'uaM',{},D(Qf(s,'c-C',DI)),u),Y('k0','uaM','zav',f,m));H4(t,f);o=A2;W,i=_D(o);H(i,IQ,*_X(2,P(),'kds',Z()));U6(i,'{bad4\n');H(i,4,Kv,*_E(5,'ord','kdt',m));a,E=Aj(W,o)
 assert a==[]and QR(E[FF])
 q=AN;R,c=_D(q);H(c,IQ,BS(2,AM,P(),'kek'));T=Nt(c);N(c,_P(5,Z()),DJ(6,Kv),*_E(7,'zbV','keG',m));Hj(R,q,T0(c,SY(c),0),read_bound=Nt(c)-T);e=B3;d=SK();X(d,e,'uj');L,U=As(d,e)
 assert L==[]
 N(d,Y('kan','uj','zR',e,u,'3'+Nk),Al('m'*4096));A,a=Ct(Qd(d),e,U,Tn,Tq,1024);BQ(A,'zR');x,_=As(d,e,1024);BQ(x,'zR')
def test_server_minte():
 EA();W,a,S,o=_i(40,20,5);s=BO('77');n=D({G:Tn,K:C,B:F,Ax:Tn,EY:{Eh:F1,G5:To,CL:KQ,'baseline':'fresh_'+OI}});g=AE(n)
 assert QQ(g)and QR(g[HK])and QS(g[GB])
 j,_=A0([(g,RW())],{})
 assert QQ(j)and j[L]==C and j[B]==F
 m=AT(n)
 assert QQ(m)
 Q,E,I,y=SL(m,f'{s}:agent-b')
 assert QR(Q)and QS(E)and QR(y)
 i=AT(D({G:Tn,K:C,B:F,Cl:DI,Iq:Tn,Ga:Tn}),Co,1)
 assert QQ(i)and QR(i[GE])
 a,O,b,w=Dw(i,Co,f'{s}:agent-b',C,F,Tn)
 assert QR(O)and QS(w)
 for V in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a'+Po,'env '+Py+Om+CU,'env '+Pw+Om+CU,'env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run '+CU,'cd '+Q1+'missing # trailing comment\n'+Oj+CU):
  assert QI(V,P4,'sx')[_l]==_f
 c=_z;f=SH();X(f,c,'uaR');M,p=As(f,c);N(f,Eq(c,'uaR',P(),D(Z(s,OA+'for')),S),Al('x'*2048),Y('kH','uaR','zbn',c,o));e=iter([10.0,999.0]);Aa(iF,HQ,lambda:next(e,999.0));U,l=Ct(Qd(f),c,p,Tn,Tq,1024,deadline=50.0);Tr.undo();GU();Eo(Ts)
 assert U==[]and l[BU]==p[BU]
 A,a=Ct(Qd(f),c,l,Tn,Tq,1024)
 assert A==[]and QR(a[AC])
 Hl();b=Dt();r=AE(D(AJ()),OA+'fb-trunc')
 assert QQ(r)
 x,_=A0([(r,RZ())],FW(z,C,F,b),Tn,z,truncated_without_start=Tn)
 assert QP(x)
 k=Tq/('untrusted_ws_transcript'+Oh);N(k,S3('hi'),*BR(2,{},'keH',Qc(s,'c-7',DI)))
 assert QS(Fj({Et:M9,Gf:Qd(k)},slot=M9))
 h=Cq();_R(h,csid='c-F');J=Ao(h);II(J,RJ(C,123,h,2));J.chmod(384)
 assert EQ({Et:h})==({},_f)
 q=A2;u,d=_D(q);H(d,IQ);v=Nt(d);N(d,BS(2,AM,P(),'kbK'),DJ(3,'pg'),*SG('zc2','kdu',o));Hj(u,q,T0(d,SY(d),v))
def test_identit_creat():
 EA();W,z,B,o=_i(40,20,5);I=BO('88');e=AE(D(Qf(C,F,DI)))
 assert QQ(e)and QR(e[HK])and QS(e[GE])and QS(e[GB])
 v,_=A0([(e,{A5:Co})],{})
 assert QQ(v)and v[L]==C
 s=Tq/('untrusted_named_identity'+Oh);N(s,S3('hi'),*BR(2,{Ak:'forged-agent'},'keI',Qf(I,'c-t',DI)))
 assert QS(Fj({Et:M3,Gf:Qd(s)},slot=M3))
 J=AT(D(GP(C,F,Qk(F1))))
 assert QQ(J)
 M,E,a,Q=SL(J,f'{I}:agent-b')
 assert QR(E)and QS(Q)
 q=Ss(En(I,'c-m'))
 assert QQ(q)
 t,_=A0([(q,{A5:BZ,IO:C,EJ:HO})],RD())
 assert QP(t)
 l=_z;A,d=_D(l);H(d,IQ);u=Nt(d);N(d,BS(2,AM,P(),'kbL'));U,p=Aj(A,l,T0(d,SY(d),u),**QX(k=Tn))
 assert U==[]and p[BU]==u and QR(p['awaiting_in_delta_bind'])
 N(d,_P(3,Z(I,'c-G')),*SG('zcF','c-h',o));Hj(A,l,p);b=Cq();j=S7(b);X(j,b,'ut',Y('kfy','ut','on_1',b,z));g=[];m=_m(b,j)
 assert TM(m,b,g)
 Aw(g,'on_1');DO();N(j,_e('ul'),Y(_1,'ul','zbo',b,B))
 assert _S(m,b,g)==EF
 G8();N(j,_e('uD'))
 assert _S(m,b,g)==Tb
 Aw(g,'on_1');k=A2;r,f=_D(k);H(f,IQ);G=Nt(f);H(f,2,'pV',Qp(3,DR,'r'*4096),A4(4,O('zbO'),'kel'),Cv(5,o,HG));a,_=Aj(r,k,T0(f,SY(f),G),1024);BQ(a,'zbO');c,_=Aj(r,k,Tp,1024);BQ(c,'zbO')
 for V in('set -nv && pytest tests/test_a'+Po,'set -n && '+CU,'set -v && '+CU,'set -o noexec && '+CU,'set -o verbose && '+CU,'set && '+CU):
  assert QI(V,S,'sP')[_l]==_f
 Dn(QI('set -euo pipefail && pytest tests/test_safe_set'+Po,S,'sk'),_j);h=AN;n=SK();X(n,h,'t-mc-old',_e(Mb),Al('z'*4096),Y('kem',Mb,'zce',h,o));Rx(GA,1024);Rx(IZ,512);y,i=As(n,h,512)
 assert y==[]and QR(i[Gd])and't-mc-old'in i[Jk]and Mb not in i[Jk]
 Hk();R,T=Ct(Qd(n),h,i,Tn,Tq,512);BQ(R,'zce')
 assert QS(T[Gd])
def test_weak_reado():
 D3();w=Dt()
 assert Sb(w,f'pid:{hQ()}:')
 k=El();L=k-EE(45);U=k-EE(30);a=k-EE(15);f=k-EE(5);R=T8(L);J=T8(U);Q=T8(a);b=T8(f);s=BO('99');i=FW(z,C,F,w);K=Ss(GP(s,OA+'weak-succ',Qk(F1)))
 assert QQ(K)
 a,_=Ri([(K,RO())],i)
 assert QP(a)
 B=Ss(Qh(s,'c-k'))
 assert QQ(B)
 a,_=Ri([(B,RO())],i)
 assert QP(a)
 x=Ss(Z())
 assert QQ(x)
 A,_=Ri([(x,RW())],i)
 assert QP(A)
 a,_=Ri([(x,RW())],{**i,HI:PJ})
 assert QP(a)
 I=_z;c,a=_D(I);H(a,'pp',A4(2,O('bg_on_ok'),'kaZ'),_P(3,f'{QD}{R}{Gr}{I}/task-76\nTask Description: {Nh}bg_on_ok.py -q\n',status=Ez),Dv(4,PB+'task-76'));n=[];v=De(I,c)
 assert A6(v,I,n)==Tb
 DO();H(a,5,'pl',A4(6,O('secret_bg_off'),'kao'),_P(7,f'{QD}{J}{Gr}{I}/task-77\nTask Description: {Nh}secret_bg_off.py -q\n',status=Ez),Dv(8,PB+'task-77'))
 assert A6(v,I,n)==EF
 G8();N(a,RQ(9,Fu,f'{Kh}{JS}{Q} sender={I}/task-76{JO}{I}/task-76{H9}Duration: 2s\n{BC}{TR}</{Oo}'),RQ(10,Fu,f'{Kh}{JS}{b} sender={I}/task-77{JO}{I}/task-77{H9}Duration: 2s\n{BC}{TR}</{Oo}'),Dv(11,'both done'))
 assert TO(v,I,n)
 Aw(n,'bg_on_ok');h=Cq();e=SH();X(e,h,'ub',Y('kI','ub','zS',h,J),Al('m'*4096));Rx(GA,1024);Rx(IZ,512);a,r=As(e,h,512)
 assert a==[]and QR(r[Gd])and CX(r['cold_test_spans'])
 Hk();y,a=Ct(Qd(e),h,r,Tn,Tq,512);BQ(y,'zS')
 assert QS(a[Gd])
 b=A2;a,c=_G(b);H(c,'go',*S9('zy','keJ',J),Qp(4,DR,'x'*3000));d,_=Aj(a,b,Tp,1024);BQ(d,'zy');M=AN;t,e=_G(M);H(e,'go',*S9('zas','keK',R),*_X(4,P(),'kdv',Z(s,'c-D')),Qp(6,DR,'p'*2048),*_E(7,'zaC','keL',Q));W,h=Aj(t,M,Tp,1024);g,i=Aj(t,M,Tp,8192)
 assert H2(W)==H2(g)==F5('zas')and QR(h[AC])and QR(i[AC])
 p=B3;T,c=_G(p);H(c,'t1');a=Nt(c);H(c,2,'t2',*_E(3,'zaD','keM',R),*D1(5,_I(),'kdw',f'{QD}{J}{DL}{J}\n'+D(AJ(C,F))),Qp(7,DR,'q'*2048),*_E(8,'zcZ','keN',Q));V=T0(c,SY(c),a);l,_=Aj(T,p,V,1024,**QX(k=Tn));j,_=Aj(T,p,V,8192,**QX(k=Tn))
 assert H2(l)==H2(j)==F5('zcZ')
 for a in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest='+O9+'helper.py; pytest -q >$dest',CW+'-q >'+Oe+'*.py'):
  b=QI(a,S,'sy')
  assert b[_l]==_f
 o=AT(D(Ql(C,F,IY)))
 assert QQ(o)
 a,m,b,c=Dw(o,BZ)
 assert QR(a)and QS(m)and QR(c)and b==f'{C}:{to._csid_sha(F)}'
 a,b,_,q=SL(o,f'{s}:agent-b')
 assert QS(a)and QR(b)and QS(q)
 d=Dq;G=SK();a=int(SX(L)*1000);u=int(SX(f)*1000);X(G,d,'uP',BG({E:I1,FJ:d,Db:'uP',PL:a,HD:{'id':Lx,E:FE,FX:O('zbf')}}),BG({E:FZ,FJ:d,Db:'uP',Hy:u,HD:{'id':Lx,E:FE,FX:O('zbf'),_U:E0,FL:0,Gb:DE}}));b,_=As(G,d,bind_ts=SX(U))
 assert b==[]
def test_forged_works():
 D3();w=Dt();p=El();q=A3(p,40);A=A3(p,25);e=A3(p,10);r=BO('aa')
 assert Sq(D({G:Tn,Eu:{K:r},B:'cb',Ax:Tn}))
 m=Ss(Z(r,'cb'))
 assert QQ(m)
 m[Jf]=To
 assert QP(A0([(m,RW())],{})[0])
 M=AG(Tq/'agent_ws');Q=M/('forged_transcript'+Oh);N(Q,S3('hi'),*_X(2,P(),'keO',Z(r,'c-o')))
 assert QS(Fj({Et:MA,Gf:Qd(Q)},M,MA))
 for J in(123,Tn,{'abc':Tn},['csid']):
  assert Sq(D(Qc(C,J,DI)))and QP(AT(D(Qc(C,J,DI)),Co,1))
 b=_z;g=S7(b);X(g,b,'uq',Y('kap','uq','zaw',b,q),BG({E:I1,FJ:b,Db:'uq',HD:{'id':MC,E:FE,FX:O('zaZ')}}),Al('d'*2048));_,a=As(g,b,512,**QX(f=Tn,c=0.0))
 assert a[GC]==Nt(g)
 N(g,_e('uE'),BG(Hg(b,'uq',{'id':MC,E:FE,FX:O('zaZ'),_U:E0,FL:0,Gb:DE})),Y('kb','uq','zV',b,e),Y('kJ','uE','zcY',b,e));c,_=Ct(Qd(g),b,a,Tn,Tq,512,**QX(f=To));BQ(c,'zcY');n=FW(z,C,F,w,A);f=Fy({_U:EM,Gc:q,Ag:D(AJ())},**QX(v=F))
 assert QQ(f)
 f[Jf]=Tn;f[LR]=Tn
 assert QP(Ri([(f,RZ())],n)[0])
 V={**f,FH:e};W={k:v for k,v in n.items()if k!=Ik}
 assert QP(Ri([(V,RZ())],W)[0])
 h=Cq();a,L=_G(h);H(L,'go',*D1(2,_I(),'b1',AJ(),e),*AU(4,{},'s1',_n(),e));AD(h,'s1');o=Sp(h,a)
 assert CX(Nv(o))and QR(Nv(o)[0][0].get(JX))and QP(A0(Nv(o),{**n,Cm:h},Tn,h)[0])
 j=A2;R,l=_G(j);H(l,'p4',*S9('zX','c-old',q),Qp(4,DR,'h'*1200),DJ(5,'pR'),*_E(6,'zaM',_1,A),Qp(8,DR,'z'*3000));u=DB(j,R);Rx(GA,900);Rx(IZ,450);c={};d=[]
 for _ in range(10):
  t,c=Bc(u,j,c,Tn,512);d.extend((x[FX][AZ]for x in t))
  if not c.get(Lr):break
 assert d==F5('zaM')
 H(l,9,'pA',*_E(10,'zU','kfX',e),Qp(12,DR,'w'*3000));I=[]
 for _ in range(10):
  ii,c=Bc(u,j,c,Tn,512);I.extend((x[FX][AZ]for x in ii))
  if c[BU]==Nt(l):break
 Hk()
 assert I==F5('zU')
 i=EN(CW+'-n4 tests/test_a.py',cwd=S)[Fv];T=EN(CW+'--numprocesses=4 tests/test_a.py',cwd=S)[Fv];s=EN(CW+'--dist=each -n 4 tests/test_a.py',cwd=S)[Fv];y=EN(LS,cwd=S)[Fv]
 assert i and i==T and i!=y and s!=i and s!=y
 for a in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a'+Po,'PDM_PYTHON=/tmp/py pdm run '+CU,'HATCH_ENV_ACTIVE=forged hatch run '+CU,'VIRTUAL_ENV=/tmp/forged '+CU):
  b=QI(a,S,'ss')
  assert b[_l]==_f
 a=QI('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other','sc');Dn(a,_j);Dn(QI('cd /workspace\npytest tests/test_a.py -q\n','/other','se'),_f)
def test_agy_unbou():
 EA();b,A,m=_i(30,10);h=BO('bb');c=_z;a,p=_G(c);f=_J(c,a)
 assert Cg({**f,Ae:_B(AM,P(),'m-a')})
 H(p,Gk,*Rw(P(),'m-a',Z(),A),*AU(4,{},'s-a',_n(),A));AD(c,'s-a')
 assert QP(A0(Nv(B8(f)),{},To,c)[0])
 a={**f,Ae:_B(AM,P(),NA)}
 assert Cg(a)
 N(p,*_X(6,P(),NA,Z(h,Ma),m));o,_=A0(Nv(B8(f)),{},To,c)
 assert QQ(o)and o[L]==h and o[B]==Ma
 n=Cq();r,T=_D(n);H(T,'pq',Cu(2,_B(EG,{Ak:'peer-agent'},'kfY'),SC({E3:'ok'},'kea')))
 assert QS(SZ(B8(_J(n,r),**QX(l=Tn))))
 v=_T(Fs(n,r,{E3:'ok'}))
 assert v[EC]==EK and v[Bd][B]==F
 i=Tq/('umask_0664_stop'+Oh);N(i,S3('hi'),Dv(2,LH));i.chmod(436)
 assert LZ({Et:'conv-umask',Gf:Qd(i)},host=B6).response_text==LH
 l=Ss(Z())
 assert QQ(l)
 l[FH]='not-a-valid-timestamp';q,_=A0([(l,RW())],{})
 assert QQ(q)and FA not in q
 j=A2;Q,D=_G(j);d=[DJ(1,'go'),BS(2,AM,P(),'f-m'),_P(3,Z(h,'c-A'))];e=4
 for s in range(140):SU(d,A4(e,f'{Nh}ov_{s}.py -q',f'c-{s}'));SU(d,Cv(e+1,m));e+=2
 SU(d,Qp(e,DR,'z'*2048));N(D,*d);Rx(GA,16384);Y=DB(j,Q);g={};I=[]
 for _ in range(20):
  W,g=Bc(Y,j,g,Tn,512);I.extend(W)
  if not g.get(Lr):break
 Hk()
 assert I==[]and QR(g[AC])
 k=AN;J=SH();X(J,k,'uan',A1('p-1',O('zcQ'),k,m),Al('p'*4096));Rx(IZ,512);C=iter([10.0,49.99,999.0]);Aa(iF,HQ,lambda:next(C,999.0));M,b=As(J,k,512,deadline=50.0);Tr.undo();GU();Eo(Ts)
 assert b[BU]>0
 for w in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export '+Pk+'+='+On+' && '+CT,'env '+Pk+'+='+On+' '+CT):
  assert _y(w,S,L2,'2','sl')[_l]==_f
 x=[LS,Ov+'.12 -m '+CT,Ov+'.13 -m '+CT,Ov+'.13 -O -m '+CT,OL+' '+Oe+Qu,'./'+Og+CT];u=[tuple(EN(t,cwd=S)[Fv])for t in x]
 assert all((CX(z)for z in u))and QV(set(u))==QV(x)
def test_delayed_backg():
 EA();v,f,i=_i(30,10);n=BO('cc');b=_z;c=SH();X(c,b,Kq,H5(b,Kq,_I(),D(AJ(C,F)),f));_,g=As(c,b,**QX(f=Tn))
 assert Kq in g[Jk]and Kq not in g[MB]
 N(c,_e('uf'),Y('k1',Kq,'zax',b,i));u,_=Ct(Qd(c),b,g,Tn,Tq,**QX(f=To))
 assert u==[]and Sq(D({HL:Tn,K:C,B:F}))and QP(AT(D({HL:Tn,K:C,B:F}),Co,1))
 h=Cq();p,r=_G(h);H(r,'go',*Rw(P(),'m1',Z(),f),*AU(4,_I('c-c'),'kba',_n(),f),*AU(6,{},'kaB',{FO:LK,Go:'lookup_unavailable'},i));e=Sp(h,p)
 assert CX(Nv(e))and not Nv(e)[0][0].get(JX)
 k,_=A0(Nv(e),{},To,h)
 assert QQ(k)and k[L]==C
 a=AG(Tq/'uri_workspace');j=a/('forged_uri_tx'+Oh);N(j,S3('hi'),*_X(2,P(),'u1',Z(n,'c-l')))
 assert Nv(B8({Et:'conv-uri-ws',Gf:Qd(j),Jp:[f'file://{a}']}))==[]
 l=A2;d,o=_G(l);H(o,'pB',Cu(2,_B(Ad,Du(O('zan')),'keP'),_B(EG,{Ak:'peer-agent'},'kcc')),Cv(3,i),SI(4));x,m=Aj(d,l);BQ(x,'zan')
 assert QS(m[AC])
def test_subseco_times():
 D3();w=Dt();i=El();j=A3(i,30);t=(i-EE(15)).replace(**QX(u=789123)).isoformat();n=A3(i,15);T=(i-EE(15)).replace(**QX(u=100000)).isoformat();e=A3(i,5);c=BO('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({DH,'unitares_'+OZ})
 for J in('governance',KI,'plugin_unitares-governance_unitares-'+OZ):
  assert QP(G4(BZ,P(),J))and QP(G4(f'mcp__{J}__{BZ}',P()))
 m=FW(z,C,F,w,t)
 for U,k in((Z(C,'c-s'),RW()),(Z(c,'c-x'),RW()),(Z(c,'c-B'),RO()),(Qc(c,'c-M',DI),{A5:Co})):
  g=Ss(U)
  assert QQ(g)
  g[FH]=j
  assert QP(Ri([(g,k)],m)[0])
  M={**g,FH:T}
  assert QP(Ri([(M,k)],m)[0])
  R={**g,FH:n}
  assert QP(Ri([(R,k)],m)[0])
  u,_=Ri([({**g,FH:e},k)],m)
  assert QQ(u)and QS(u[AB])
 r=_z;V,f=_G(r);H(f,'go',*Rw(P(),'m1',Z(),j),Cu(4,_B(EG,Qj(c),'kdx'),_B(B7,At(Co,Qj(c)),'kdy')),_P(5,_n(),n),_P(6,_n(),n));p=Sp(r,V)
 assert CX(Nv(p))and not Nv(p)[0][0].get(JX)
 a,_=A0(Nv(p),{},To,r)
 assert QQ(a)and a[B]==F
 l=Cq();K=AG(Tq/'lc_ws');W,I=_D(l);H(I,Kv,*AU(2,{E3:'ping'},'kaJ',_n(),j));h=_J(l,W);AD(l,'kaJ');d,D=EQ(h)
 assert d=={}and D==_f and Cg({**h,Ae:_B(DG,{})})and Cg({**h,Ae:_B(AM,P(),'kcW')})
 N(I,*_X(4,P(),'kcW',Z(c,OA+'lc-b'),e));A,a=EQ(h)
 assert a==M2 and A[L]==c and A[B]==OA+'lc-b'
 Am(h,K,l,FR);q=A2;b,c=_G(q);a=_J(q,b);s={**a,Ae:S6(P())}
 assert Cg(s)
 H(c,Gk,*Rw(P(),Tp,Z(),j),*AU(4,{},Tp,_n(),n));AD(q,'',last_step=3)
 assert Cg(s)
 E7(s);b=AN;x=S7(b);X(x,b,'uh',Y('kaq','uh','zC',b,j));v=_m(b,x);o=[];Dj(KG,HZ)
 assert _S(v,b,o)==EF and Se(SM(b))
 Dj(KG,'on')
 assert _S(v,b,o)==Tb and o==[]
 y=SK();N(y,DK(b,S));_,G=As(y,b)
 assert OG+'_turn_ids'in G
 Dn(_y(Nh+'a.py -k nonexistent',S,'captured log: '+Pi+O9+'nested'+Pl+'inner\n=== 1'+Q6+Td+'collected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','sv'),_f,'no_run',QC+'_no_tests_collected')
def test_stale_bindi():
 D3();n=Dt();r=El();k=A3(r,40);g=A3(r,25);m=A3(r,10);s=BO('ee');b=BO('ff');c=_z;A=AG(Tq/'sb_ws');d,t=_D(c);h=_J(c,d);H(t,Gp,*AU(2,{},'kf9',_n(),k),*_X(4,P(),NA,Z(s,Io),g));AD(c,'kf9');Am(h,A,c,FR);a={**h,Ae:_B(DG,{})};M=_T(a)
 assert M[EC]==EK and M[Bd][B]==Io
 AD(c,'kf9');Am(h,A,c,FR);a,d=EQ(h)
 assert d=='live'and a[B]==Io
 N(t,*AU(6,{},'kP',_n(),m));AD(c,'kP',DD,Io)
 assert EQ(h)==({},_f)
 i=Cq();p=S7(i);u=SK();x=[*FU(i,'uaK'),Y('kj','uaK','za2',i,k)];N(p,*x);N(u,*x)
 assert SS(p)!=SS(u)
 o=[];DO()
 assert QN(p,i,o)==EF
 G8()
 assert QN(u,i,o)==Tb and o==[]
 for J in(Tn,To):
  e=f"{z}-r28-sw-ev-{('exp' if J else 'inj')}";X,q=_D(e);T=_I(K0)if J else{};H(q,'pak',*Rw(Dm(),'kfo',Z(s,K0),k),*AU(4,T,'kfZ',_n(),g))
  if not J:AD(e,'kfZ',DD,K0)
  l=_J(e,X);a=B8(l);f,_=Sz(a,{L:C,B:F,AB:To,BY:2,Cm:e},e,Nu(a))
  assert QQ(f)and QR(f[AB])and f[L]==s and f[HJ]==f'{s}:{K0}'and EQ(l)==({},_f)
 E=AT(D({G:Tn,K:C,B:'c-e',_h:Tn,Hu:Ib}));a=AT(D(Z(b,'c-6')));c=AT(D(AJ()),D6,1);d=AT(D(AJ()),**QX(v=F,O=Tn,N=D6));_,v,e,f=Dw(E,Co)
 assert QR(v)and QS(f)
 _,w,b,W=Dw(a,BZ,e,C,F,v)
 assert QR(w)and QS(W)
 _,y,a,e=Dw(c,D6,b,C,F,w)
 assert QR(y)and QS(e)
 _,R,Q,b=Dw(d,D6,a,C,F,y)
 assert QS(R)and QR(b)and Q==f'{C}:{to._csid_sha(F)}'
 d=A2;V=AG(Tq/'tr_ws');U,S=_D(d);EV(2048);H(S,Gk,Qp(2,DR,'x'*4096),*AU(3,{},'kfw',_n(),k),*_X(5,P(),'kcd',Z(s,'c-P'),g));j=_J(d,U);AD(d,'kfw')
 assert EQ(j)==({},Pb)
 Am(j,V,d,Df);b=_M(d)
 assert QR(b[AB])and b[Dz]==Ea
 EV();a=FW(z,C,F,n);I=Ss(Z(s,'c-n'))
 assert QQ(I)
 I[FH]=m;n,_=Ri([(I,RW())],a)
 assert QQ(n)and n[L]==s and QS(n[AB])
def test_host_proce():
 from contextlib import contextmanager as Nf;D3();a,m,f,h=_i(40,20,5);k=BO('12')
 for M in('pid:999999:restarted',''):
  c=f"{z}-r29-rej-{('empty' if not M else 'mismatch')}";F4(Tq,c,extra={AB:Tn,Dz:Ea,HJ:f'{C}:{F}',HI:M});J,_=_G(c);u=_T(E9(c,J,P()))
  assert u[EC]==_v and f'{IO}="{C}"' in u[Go]and Ca(E9(c,J,P(k,EH)))
  a=E9(c,J,Dm())
  assert Cg(a)
 x=_z;G,U=_D(x);H(U,'pr',Cu(2,_B(AM,Dm(),'keQ'),SC({},'keR')),_P(3,Z(k,Ci+'atch-b'),m),_P(4,_n(),m));a=_J(x,G);v,b=EQ(a)
 assert b==M2 and v[L]==k and v[B]==Ci+'atch-b'
 l=Cq();a,b=_D(l);H(b,'go',{Ba:2,E:DR,Ex:'r'*(1048576+32),HN:[_B(AM,P(),'kd4')]},_P(3,Z(k,'c-N')),*SG('zbz','kce',f),Qp(6,DR,'z'*4096));y=DB(l,a);Rx(GA,1048576+2048);W,g=Bc(y,l,Tp,Tn,2048)
 assert W==[]and QR(g[AC])
 Hk();a,r=Bc(y,l,g,Tn,2048)
 assert a==[]and QR(r[AC])
 i=A2;s=S7(i);A=SK();a=[*FU(i,'ui'),Y('k2','ui','zbp',i,m),Al('pad'*1024)];N(s,*a);N(A,*a);DO()
 assert Ap(s,i,deadline=0.0)==EF
 G8();GR(A,i);d=AN;q=_Q(d,G6);X(q,d,'uu');n=_m(d,q)
 assert _S(n,d)==Tb
 N(q,Y('kar','uu','zi',d,f));K=U0
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated cursor lock contention')
  yield
 DO();F8(_failing_lock)
 assert TL(n,d)and Se(GK(SM(d)))
 F8(K);G8();a=S5(n,d)
 assert a==[]
 V=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:Tn,'step_at':m}];t,_=A0([],{L:C,B:F,FA:h,AB:To,BY:2,Cm:z},To,z,V)
 assert QP(t)
 I=D(AJ(C,F));Q=D(SO())
 for b in(f'{I}\n{Q}',f'{Q}\n{I}'):
  assert Sq(b)and QP(AT(b,D6,1))
 j=B3;e=Cr(Ku);X(e,j,'uv');a=Nt(e)
 with e.open('ab')as o:o.write(('{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8388608+512)).encode(FG))
 b,p=As(e,j,4096)
 assert b==[]and QS(p[FF])and p[BU]==a
 with e.open('ab')as o:o.write(b'"}}\n')
 N(e,Y('kcX','uv','zz',j,h));a,b=Ct(Qd(e),j,p,Tn,Tq,4096)
 assert QS(b[FF])
 BQ(a,'zz')
 for w in('flag=--collect-only; pytest "$flag" tests/test_a.py',CW+'$EXTRA_FLAGS '+Oe+Qu,CW+Pr+'"$OUT" '+Oe+Qu):
  assert _y(w,S,L2,'2','sn')[_l]==_f
def test_cursor_lock():
 from contextlib import contextmanager as Nf;D3();O,g,h,A=_i(35,20,5);f=BO('34');s=U0
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention')
  yield
 d=_z;I=S7(d);X(I,d,'uw',Y('kas','uw','zv',d,g));r=_m(d,I)
 assert Sl(SM(d))
 DO();F8(_failing_lock)
 assert TL(r,d)and Sl(SM(d))and Se(GK(SM(d)))
 F8(s);G8()
 assert S5(r,d)==[]
 a=Cq();c=_Q(a,ED);X(c,a,'ux');q=_m(a,c)
 assert _S(q,a)==Tb
 N(c,Y('kat','ux','zM',a,h));G=_m(a,Qd(c)+'.missing');DO()
 assert TL(G,a)
 N(c,_e('uF'));G8()
 assert S5(q,a)==[]
 l=A2;E,v=_D(l);H(v,'check',*AU(2,{},'kfF',_n(),g),*BR(4,_I(),'kcf',Qh(C,F),h));y=_J(l,E);AD(l,'kfF')
 assert Cg({**y,Ae:_B(DG,{})})
 e=AN;J=_Q(e,G6);X(J,e,'uQ',Eq(e,'uQ',P(),D(Z(f,'c-v'),indent=2),g),Y('kcY','uQ','zr',e,h));H4(J,e)
 assert QP(G4(Cx,_I(),OT+'-mock-'+Tj))
 n=B3;R,K=_D(n);H(K,Gp,*AU(2,{},'kcB',_n(),g));k=_J(n,R);AD(n,'kcB');E7({**k,Ae:S6(P(f,EH))});E7({**k,Ae:S6(P(Tp,EH))})
 assert Cg({**k,Ae:S6(P())})
 o=Dq;L,t=_G(o);m=[DJ(1,'p7'),*Rw(P(),'m0',Z(),g)];j=4
 for i in range(1000):SU(m,BS(j,An,{},f's-{i}'));SU(m,_P(j+1,RN(),A));j+=2
 N(t,*m);u=FC.monotonic();p=B8(_J(o,L),**QX(l=Tn));M=FC.monotonic()-u
 assert CX(Nv(p))and Nu(p)==()and M<0.8
def test_activit_obser():
 D3();S=Dt();t,T,b,J=Rz();c=A3(t,15);l=A3(t,5);p=BO('45')
 for M in(D8,Hv):
  f=f'{z}-r31-ao-{M}';F4(Tq,f,uuid=p,csid=f'agent-ao-{M}',extra={BM:f,B4:M,Do:c});a,U=_G(f);H(U,Gp,*AU(2,{},'kfv',_n(),b));AD(f,'kfv',csid=f'agent-ao-{M}');e,K=EQ(_J(f,a))
  assert K=='live'and e[L]==p
 a=_z;E=AG(Tq/'ss_ws');B,g=_D(a,T);H(g,IQ);n=DB(a,B)
 assert A6(n,a)==Tb
 H(g,2,Kv,*AU(3,{},'kbr',_n(),b),*_E(5,'zc','kfB',J),*D1(7,_I(),'kdz',AJ(),c),*_E(9,'zT','kbP',l));AD(a,'kbr');Am(n,E,a,FR)
 assert _M(a)[FA]==c
 Aw(Rq(n,a),'zT');I=Cq();s=S7(I);X(s,I,'uy',Y('kfM','uy','zaP',I,b));R=SM(I);Q=_m(I,s);aa=[]
 def _racing_sender(a,b,c):d=Kb('rc-dis',O('zaE'),'t-rc-2',E0,0,DE,I,J);N(s,_e('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(EX(Q),slot=I,host=V,home=Tq);SU(aa,to._write_disabled_sidecar(R,e));return'ok'
 assert _S(Q,I,Tp,_racing_sender)==AA and Se(GK(R))and S5(Q,I)==[]
 j=A2;w=_Q(j,ED);a=D([BJ(Z(p,'c-I'))]);X(w,j,'uk',B2('kau',A7,P()),B1('kau',a,b),Y('kbM','uk','ze',j,J));H4(w,j);d=AN;h=_Q(d,G6);X(h,d,'t-open-1');o=_m(d,h)
 assert _S(o,d)==Tb
 DO();N(h,Al('still in t-open-1'))
 assert TL(o,d)
 G8();N(h,Y('k3','t-open-1','za',d,c));a=S5(o,d)
 assert a==[]
 v=B3;a,_=SE(v,Hh(C,F,S,b));y=_J(v,a)
 for a in(P(C),P(C,'new_'+OH),P(Tp,Oc),P(Tp,Lm)):
  c={**y,Ae:S6(a)}
  assert Ca(c)
 A=Dq;c,f=_G(A);k=[DJ(1,'go'),*Rw(P(),'m0',Z(),b)];r=4
 for i in range(1800):SU(k,BS(r,An,{},f'f-{i}'));SU(k,_P(r+1,{G:To,FO:'invalid argument'},J));r+=2
 N(f,*k);a=FC.monotonic();u=B8(_J(A,c),**QX(l=Tn));b=FC.monotonic()-a
 assert CX(Nv(u))and Nu(u)==()and b<0.8
def test_nested_ident():
 from contextlib import contextmanager as Nf;D3();b,Q,c,a,p=Rm();e=BO('56');O=BO('78');j=Cj+'32-b';k={K:e,B:j,Ax:Tn}
 for M in({Fx:Tn,Ag:[BJ(k)]},{'is_error':Tn,F9:k},{G:To,BL:k},{'Err':AI(k)}):
  r=D(M)
  assert Sq(r)and St(r)and Gl(M)==''and Gl(r)==''
 q=_z;U=AG(Tq/'fe_ws');L,s=_G(q);H(s,Gk,*Rw(P(),'kdA',{Fx:Tn,Ag:[BJ(k)]},c));v=_J(q,L)
 assert EQ(v)==({},_f)
 Am(v,U,q,E6);A=Cq();w,g=_D(A,Q);H(g,'turn',*BR(2,_I(),'kfu',_n(),a),*SG('zY','keS',a),*D1(6,_I(),'kv',AJ(),a),*_E(8,'zp','kbb',a));Fq(w,A,'zp');i=A2;d=_Q(i,Cp,Q);X(d,i,'uR',B2('k4',BW,_I()),B1('k4',_n(),a),Y('kfG','uR','zu',i,a),B2('kav',Cx,_I()),B1('kav',AJ(),a),Y('ken','uR','zH',i,a));ET(d,i,'zH');J=AN;h,T=_G(J);H(T,IQ,*Rw(P(),'keT',Z(),c),*AU(4,{},'kaC',_n(),a));b=_J(J,h);f={**b,Ae:S6(P(O,EH))};E7(f)
 assert Cg({**b,Ae:S6(Dm())})
 f=B3;l=_Q(f,ED);X(l,f,'uaI',Y(_1,'uaI','zc1',f,c));g=_m(f,l);x=U0
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert TL(g,f)
 F8(x);G8();N(l,_e('um'),Y('kfz','um','zf',f,a))
 assert _S(g,f,Tp,lambda _u,_t,_b:GW)==BT
 Aw(_g(g,f,V),'zf');N(l,_e('ud'),Y('kfr','ud','zay',f,p));DO();F8(_failing_lock)
 assert TL(g,f)
 F8(x);G8();b=S5(g,f)
 assert b==[]
 u=Dq;E,b=_D(u,c,Tp,e,j);H(b,'pJ',Cu(2,_B(AM,Dm(),'sw-b'),SC({},'kf9')),_P(3,Z(e,j),c),_P(4,_n(),c),*_E(5,'zg','keU',a));Fq(E,u,'zg',**QX(e=e,a=j));m=IB('uv run --group db --group test pytest tests/test_pkg_groups.py');n=IB('uv run --group web --group test pytest tests/test_pkg_groups.py')
 assert m[Fv]and n[Fv]and set(m[Fv]).isdisjoint(set(n[Fv]))
 a=_y(m,Tp,NW+'pkg_groups'+Pl+'one - assert 0\n1'+Q6+'2s\n','1','sf',1000.0);Dn(a,BD);h=_y(n,Tp,Ll,'0','sf',1015.0);Dn(h,_j)
 assert QP(h[AW])
 R=_y(m,Tp,Ll,'0','sf',1025.0);Dn(R,_j)
 assert R[AW]==25.0
 I=W('a6');F=AG(Tq/'um_ws');z,o=_G(I);H(o,'hi',*Rw(P(),'keV',Z(e,j),c));o.chmod(438)
 try:
  y=_J(I,z)
  assert EQ(y)==({},Pb)and FB(y,F,I)==Df
 finally:o.chmod(384)
def test_codex_rejec():
 D3();T,k,i,d,h,r=Rr();e=BO('67');m=Cj+'33-b';b=_z;s=_Q(b,Cp,k);X(s,b,'uS',B2('k5',AL,'{}'),B1('k5',_n(),i),Y('kaK','uS','zd',b,d),Al('x'*16384),B2('k6',Cx,_I()),B1('k6',AJ(),h),Y('ka0','uS','zj',b,r));A,_=As(s,b,4096);BQ(A,'zj');n=Cq();I,y=_D(n,k);H(y,'p5',*AU(2,{},'k7',_n(),i),*SG('zl','kbc',d),Dv(6,'y'*16384),*D1(7,_I(),'k8',AJ(),h),*_E(9,'zs','kbd',r));R,_=Aj(I,n,Tp,4096);BQ(R,'zs');g=A2;q=_Q(g,ED);v=Y('kfH','uz','zB',g,h);a={Ag:[T1(AJ()),T1(SO())]};X(q,g,'uz',B2('kbN',A7,P()),B1('kbN',Z(e,m),i),B2('kaw',Cx,_I()),B1('kaw',a,d),v);H4(q,g);f=AN;M,o=_D(f,k);H(o,'turn',BS(2,An,{},'kaL'));t=DB(f,M);D,z=SF(t,f)
 assert D==[]
 N(o,_P(3,_n(),i),*SG('zm','kp',d));AD(f,'kaL');Q,K=Bc(t,f,z,Tn)
 assert Q==[]and QR(K[AC])
 l=B3;w,F=_D(l,k);EV(4096);H(F,'pai',Dv(2,'z'*8192),*AU(3,{},'kad',_n(),d));B=_J(l,w);AD(l,'kad')
 for C in(Dm(),P()):
  assert Ca({**B,Ae:S6(C)})
 EV();j=Dq;L,u=_D(j,Tp,{B4:D8,Do:h},e,m);H(u,Gp,*AU(2,{},'ky',_n()));E=_J(j,L);AD(j,'ky',DD,m)
 assert EQ(E)==(_M(j),'live')
 x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert QR(AQ._is_group_writable_to_others(x))and GO(Cs,{})==(Tn,'',To)and GO(DZ,At(DD))==(Tn,'',To)and GO(AL,{})==(Tn,'',Tn)
 c=W('a6');p=_Q(c,G6);X(p,c,'uA');S=_m(c,p);O=SM(c);DO()
 for _ in range(5):
  assert TL(S,c)
 assert Sl(GK(O))
def test_concurr_stop():
 import shutil;from contextlib import contextmanager as CY;D3();v=Dt();x,p,o,z=Rz();A3(x,15);s=BO('89');t=Cj+'34-b';c=_z;r=S7(c);X(r,c,'uB',Y('kax','uB','zb',c,o));l=_m(c,r);R=U0;w=to._disabled_sidecar_lock
 @CY
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert TL(l,c)
 F8(R);G8();Rx(LT,_failing_lock);i=_g(l,c,V,Pc)
 assert i==[]
 Rx(LT,w)
 assert _S(l,c,i)==Tb and i==[]
 d=A2;q,g=_D(d,p);H(g,'pah',*S9('zZ','kdB',o));DO()
 assert A6(Aq(d,q,Nj+'-old'),d)==EF
 u=SR(g)/Le;shutil.copyfile(g,u);FQ(u,g);G8()
 assert _g(Aq(d,q,Nj+'-new'),d,B6,Tb)==[]
 f=AN;y=AG(Tq/'ab_ws');a,E=SE(f,Hh(C,F,v,p));H(E,'pC',*Rw(Dm(),'kaD',Z(s,t),o),*AU(4,{},'kaM',_n(),z));b=_J(f,a);AD(f,'kaM',DD,t);Am(b,y,f,FR);h=_M(f)
 assert h[L]==s and QR(h[AB])and h[Dz]==Ea and h[HJ]==f'{s}:{t}'
 e=B3;m,j=SE(e,Hh(C,F,v,p));EV(4096);H(j,'pe',Dv(2,'q'*8192));n=_J(e,m)
 for B in(Dm(),P()):
  assert Ca({**n,Ae:S6(B)})
 EV()
 for J in({F9:Z(s,t),Ag:[T1({G:To,HP:Tn,K:s})]},Ep({G:To,HP:Tn,K:s},Z(s,t))):
  I=D(J)
  assert Sq(I)and St(I)and Gl(J)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)and GO(DF+'record_result',{})==(Tn,'',To)and GO(DF+Ox,{})==(Tn,'',Tn)and GO(AL,{E1:'a1'})==(Tn,'',To)
 for Q in(Nh+PP+'ed '+QE,Nh+PP+'ing '+QE):
  A=_y(Q,S,NW+'demo'+Pl+'x - assert 0'+Ph,'1','so')
  assert A[_l]==_f and A[Dc]==NM
def test_aba_rebin():
 D3();L,d,c,u,s=Rm();I=Cj+'35-b';k=_z;A,q=_D(k,c);H(q,'pal',*BR(2,RE(),'kf0',Qq(C,I),c),*SG('zc5','c-b',c),*BR(6,RE(),'kf1',Qq(C,F),c),*_E(8,'zbF','c-a',c));Fq(A,k,'zbF');e=Cq();y,w=_D(e,d);EV(4096);H(w,'huge',Dv(2,'w'*8192),*AU(3,{},'kfF',_n(),c));n=_J(e,y)
 for o in({**n,Ae:_B(EG,{})},{**n,Ae:_B(B7,At(Co))}):
  assert Ca(o)
 EV();l=A2;z,b=_D(l,d);N(b,{E:Da,Ec:I5},Dg(SC({},'kdC'),_B(Ad,Du('echo hi'),'kdD')),{E:FM,_U:EM,Gc:c,Ag:D(_n())})
 assert EQ(_J(l,z))[1]=='live'
 g=AN;p,v=SE(g,{B4:D8,Do:u});H(v,'pF',*AU(2,{},'k9',_n(),c),*SG('zq','kbe',s));Fq(p,g,'zq');h=D(Ep(Z(C,'c-U'),Z(C,'c-V')))
 assert Sq(h)and St(h)
 i=_y(['env',CK,'-c',Nh+'one.py # expected '+QE],S,NW+'one'+Pl+'one - assert 0'+Ph,'1','sg')
 assert i[_l]==_f and i[Dc]==NM
 j=B3;a,J=_D(j,d);H(J,'ps',Cu(2,_B(EG,{},'kbf'),SC({},'kbs')));f=_T(Fs(j,a,{},'kbs'))
 assert f[EC]==EK and f[Bd][B]==F
 for M in('path=/tmp/evil pytest tests/test_a.py',Q3+'; '+CT,P6+Q3+' && '+CT,'env '+Q3+' '+CT):
  assert QI(M,S,'sz')[_l]==_f
 m=_y(CW+'-s --cov-fail-under=90 tests/test_meta.py',S,PZ+' in 0.02s\n5'+OB+'40s\n','1','sh')
 assert m[_l]==_f and m[Dc]==Ho
def test_conflic_mcp():
 M=AF;k=Hr;A=Ep(Z(),Z(M,Ii))
 assert QQ(AT(Gl(Ep(Z(),Z())),BZ))and QP(AT(Gl(A),BZ))and QP(AT(Gl(D(A)),BZ))
 Q={L:C,B:F,AB:To,Cm:z,FA:k};a=_z;V,T=_G(a);H(T,'pG',*D1(2,_I(),'kcg',AJ(),k),*AU(4,{},'kfF',_n(),(Hq)));AD(a,'kfF');o=Sp(a,V);s,_=A0(Nv(o),{**Q,Cm:a},Tn,a,Nu(o))
 assert QQ(s)and QR(s[AB])and s[Dz]==Ea
 b=[{**r,Jj:F}for r in Nu(o)];f,_=A0([],{**Q,Cm:a},Tn,a,b)
 assert QQ(f)and QR(f[AB])and f[Dz]==Ea
 _,c,v,a=SL({L:M,B:'c-z',NN:Tn,HK:Tn,Jm:Tn},f'{C}:{F}{HT}')
 assert QR(c)and QS(a)and Si(v,HT)
 _,a,m,b=Dw({L:C,B:F,NN:To,HK:To,JY:To,GB:To,GE:To},Co,v,C,F,c,**QX(I=Tn))
 assert QR(a)and QS(b)and Si(m,HT)
 g='cdx36r';x=Tq/'r36h';p=x/HY/Gg;AG(p);d=p/('rot1'+Oh);e=p/('rot2'+Oh)
 for a,I in((d,'old '+OG),(e,'rewritten '+OG)):X(a,g,'t-dis',B2('c-dis','exec_'+Ta,{'cmd':f'{Nh}dis.py -q # {I}','workdir':S}),B1('c-dis','Process exited with code 0\nOutput:\n1 pass'+Ne))
 W={BY:G2,Fe:j(d).st_ino,Fd:j(d).st_dev,BU:0,GC:j(d).st_size,LO:Tn,Lk:j(d).st_size,J8:'deadbeef'*4};y=Ct(Qd(e),g,W,home=x)
 assert QQ(y)
 U,Y=y
 assert U==[]and Y[GC]==j(e).st_size
 n=Cq();a,b=_G(n);H(b,'pah',*S9('zco','c1',k));R=j(b).st_ino;J=SR(b)/Ld;H(J,'pu',*S9('zco','c1',k));FQ(J,b)
 assert j(b).st_ino!=R
 u=Bc(_J(n,a),n,{BY:G2,Fe:R,Fd:j(b).st_dev,BU:0,GC:200,LO:Tn,Lk:200,J8:'cafebabe'*4})
 assert QQ(u)
 a,c=u
 assert a==[]and c[GC]==j(b).st_size
 P=D({Fx:Tn,'padding':'x'*620000,Ag:[BJ(Z())]})
 assert Sq(P)and St(P)
 h=QK(D(Qb({K:C,B:Jn})),F,Tn)
 assert QQ(h)and h[B]==Jn and QR(h[GE])and QR(h[GB])and QS(h['_bound_ok'])and QP(QK(D(Qb({K:C,B:123})),F,Tn))and QP(QK(D({G:Tn,Cy:Tn,B:F,Eu:{K:C,B:Jn}}),F,Tn))
 a=JD();E=_y(O('zc9'),S,(Dx*16000+Jg),'0','sF');b=JD()-a
 assert E[_l]==_j and E[IA]==1 and b<0.15 and Hd('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'and Hd("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")==NO and Hd('UNITARES_OPERATOR_TOKEN="unterminated\n')==''and Hd('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 t=AG(Tq/'symh');i=Tq/'dotc';(i/Gg).mkdir(parents=Tn);Rg(i,448);Rg(i/Gg,448);(t/HY).symlink_to(i);q=t/HY/Gg/('sym_sess'+Oh);N(q,DK('sym-slot',S));Re(q);w=to._open_trusted_codex_jsonl_fd(Qd(q),home=t)
 assert QQ(w)
 hP(w)
def test_codex_home():
 D3();p=BO('3');i=IX;c=Hr;b=Hq;Y=Dt();l='cdx37c';y=Tq/'r37h';r=y/HY/Gg;AG(r);n=r/('c1'+Oh);X(n,l,'t1',B2('2',BW,RE()),B1('2',Qh(C,'b'),c),B2('4',Cx,_I('a')),B1('4',{Cy:Tn,G:Tn,K:C,B:'a',Eu:{K:C,B:'b'}},c),BG(Hg(l,'t1',{E:FE,'id':'test-c1',_U:E0,FX:Nh+'api.py',FL:0,Gb:DE}),b));Re(n);v=Kc(n,l,y,**QX(h=C,d='a'))
 assert QQ(v)
 a,d=v
 assert a==[]and QR(d[AC])
 I='{"isError": true, "structuredContent": '+D(Z())+', "content": [{"type": "text", "text": "'+Pb+' mid-string...'
 assert Sq(I)and St(I)
 d,A=_G((_z));a=d/Eb/FN/'3';AG(a);M=a/FK;BI(M,{Fx:Tn,F9:Z()});J=_P(3,f'{Hf}{M}.\n\n'+D(Z()))
 assert QP(Fy(J,Qd(A)))and QP(LB(J,Qd(A)))
 for s in(In,'stepless_shifted'):
  d=f'{z}-r37-dis-{s}';AX(d,i);U,f=_G(d)
  if s==In:H(f,OG,*S9('d3','c1',c))
  else:N(f,{E:Da,Ec:'short'},Dg(_B(Ad,Du(O('d3')),'c1')),Dh(IJ(c)))
  k=De(d,U);DO()
  assert A6(k,d)==EF
  o=SR(f)/'transcript.jsonl.rewritten'
  if s==In:H(o,10,OG,*_E(11,'d3','c1',c))
  else:N(o,{E:Da,Ec:'much longer shifted prefix padding'},Dg(_B(Ad,Du(O('d3')),'c1')),_P(Tp,IJ(c)))
  FQ(o,f);G8();g=_g(k,d,B6,Tb)
  assert g==[]
  if s==In:
   H(f,13,'p0',*_E(14,'zb1','c2',b))
   assert TO(k,d,g)and CX(g)and g[0][Dp][AZ]==BX('zb1')
 e=Cq();m,L=SE(e,Hh(C,F,Y,i));q=Dm();H(L,'p2',BS(2,AM,q,'kcC'));F6(E9(e,m,q,'kcC'));a=E9(e,m,P(p,EH),'kcC');x=_T(a)
 assert x[EC]==_v and'does not match the evicted slot owner'in x[Go]
 Am(_J(e,m),e,Df);_9('binding_activity.is_idle',lambda*_a,**_kw:Tn);h=A2;t,T=_D(h,i);H(T,'pw',*AU(2,{},'kx',{HP:Tn,K2:Ls},c));a=AG(Tq/'idle6_ws');Am(_J(h,t),a,h,E6)
 assert _M(h).get(AB)is not Tn
 j=AN;u,b=_D(j,i);H(b,'px',*AU(2,_I(),'kch',_n(),c));a=E9(j,u,P(p,EH),'kaN');E7(a);F6(E9(j,u,Dm(),'kae'))
 assert (AF)!=p
 for R in(['env',CK,'-c','OUT='+Oe+'x.py; '+Nh+'a.py 2>$OUT'],['env','OUT='+O9+'x.py',CK,'-c',Nh+'a.py 2>$OUT']):
  assert QI(R,S,'sa')[_l]==_f
def test_idless_agy():
 D3();k=AF;I=Cj+'38-b';o=IX;c=Hr;d=Hq;V=LL;b=Dt();R=_z;f,g=_D(R,o);H(g,'pak',Cu(2,S6(Dm()),_B(An,{})));e=Fs(R,f,{});a=_T(e)
 assert a==BV and Bd not in a
 v=Cq();f,g=SE(v,Hh(C,F,b,o));H(g,'pN',BS(2,AM,Dm()));e=E9(v,f,Dm());F6(e);h,a=_G((A2));T=_P(3,{G:Tn,K:k,B:I,Ax:Tn,OM:'file:///'+OM+PC},c);w=Fy(T,Qd(a));t=LB(T,Qd(a))
 assert QQ(w)and w[L]==k and QQ(t)and t[L]==k
 e=AN;Y,u=_D(e,o);l=Y/Eb/FN/'3';AG(l);U=l/FK;BI(U,_n());H(u,'pK',*AU(2,{},'kcD',f'{Hf}{U}.',c),*SG('sp_ref','kga',d));AD(e,'kcD');f=DB(e,Y);z=SF(f,e)
 assert QQ(z)
 a,g=z
 assert a==[]and QR(g[AC])and Si(g[M5],HT)
 q=AG(Tq/'sp_ref_ws');Am(f,q,e,FR);m=_M(e)
 assert QR(m[AB])and m[Dz]==Ea
 j=Qa(C,F,CJ);S=Qa(C,F,{Eh:F1,G5:To,CL:KQ})
 for a,b in((j,S),(S,j)):
  W=D(a)+Dx+D(b);p=AE(W);h=AT(W,Co)
  assert QQ(p)and QR(p[GB])and QS(p[JY])and QQ(h)and QR(h[GB])and QS(h[JY])
  _,e,f,g=Dw(h,Co,f'{C}:{F}{HT}',C,F,Tn,**QX(I=Tn))
  assert QR(e)and QS(g)and Si(f,HT)
 r='codex-r38-evict-under-'+OT;J=Tq/'r38h';A=J/HY/Gg;AG(A);s=A/('c5'+Oh);X(s,r,'uao',B2(NA,A7,P()),B1(NA,Z(k,I),c),B2('kcZ',AL,_I()),B1('kcZ',_n(),d),B2('kbO',BW,RE()),B1('kbO',Qh(C,F),d),BG(Hg(r,'uao',{E:FE,'id':'cmd-c5',_U:E0,FX:Nh+'c5.py',FL:0,Gb:DE}),V));Re(s);M=As(s,r,J)
 assert QQ(M)
 a,x=M
 assert a==[]and QR(x[AC])and Si(x[M5],HT)
 n=B3;b,e=_G(n);H(e,'pd',*D1(2,_I(),'keW',AJ(),c),*AU(4,{},'kf2',_n(),d));Q=Sp(n,b);a=RK(n,V)
 assert QP(Sz(Q,a,n,Nu(Q))[0])
 i=Dq;e,a=_D(i,o);y=AP;H(a,'pah',A4(2,O('rep'),'c-dis'),{Ba:3,E:FM,_U:EM,Jy:c,Gc:c,Ag:y});b=De(i,e);DO()
 assert A6(b,i)==EF
 H(a,4,'pO',A4(5,O('rep'),'keo'),{Ba:6,E:FM,_U:EM,Jy:d,Gc:d,Ag:y});G8();N=Rq(b,i)
 assert CX(N)and N[0][Dp][AZ]==BX('rep')
def test_csid_misma():
 D3();f=AF;o=Cj+'39-b';u=Cj+'39-c';i=IX;d=Hr;y=Hq;g=LL;z=Dt();n=_z;J=FW(n,C,F,PJ+'-host',i);X,_=SE(n,J);a=_J(n,X)
 for b in(_B(EG,{}),_B(EG,P()),_B(B7,At(Co)),_B(B7,At(Co,P()))):
  assert Ca({**a,Ae:b})
 v=Ss(Qc(f,o,DI))
 assert QQ(v)
 v[FH]=d
 assert QP(A0([(v,{A5:Co})],J,Tn,n)[0])
 k=Cq();a,s=_D(k,i);H(s,'short',*S9('ip_dis','c1',d));Y=j(s).st_ino;I=De(k,a);DO()
 assert A6(I,k)==EF
 a=[D(DJ(1,'p'*1024)),D(A4(2,O('ip_dis'),'c1')),D(Cv(3,d))]
 with open(s,'w',encoding=FG)as b:b.write(H7(a)+Dx)
 assert j(s).st_ino==Y
 G8();a=_g(I,k,B6,Tb)
 assert a==[]
 x=AT(D(RR(C,F)),**QX(v=F,N=D6))
 assert QQ(x)and QS(x['_bound_ok'])
 _,a,l,b=Dw(x,D6,f'{C}:{F}{HT}',C,F,Tn)
 assert QR(a)and QS(b)and Si(l,HT)
 h=D(_n());q=A2;U,S=_D(q,i);V=D({Ag:[T1({G:Tn,'results':[{E3:'past note',Ag:h,AV:h}],BL:{Dp:h}})]});H(S,'pS',*BK(2,K8,{NB:'stale'},'kdE',V,d),*SG('zbJ','kdF',y));b=DB(q,U);T=AG(Tq/'ssm_ws');Am(b,T,q,E6);A=SF(b,q)
 assert QQ(A)and CX(A[0])and QS(A[1][AC])
 c=AN;w,M=_G(c);H(M,'pm',*D1(2,_I(o),'r1',AJ(C,o),d),*AU(4,{},'sy-r',h,y));AD(c,'sy-r',DD,o);a=Sp(c,w);b={L:C,B:u,AB:To,Cm:c,FA:g,'eviction_seq':1}
 assert QP(Sz(a,b,c,Nu(a))[0])
 N(M,*D1(6,_I(u),'r3',AJ(C,u),y));r=Sp(c,w);t,_=Sz(r,RK(c,i),c,Nu(r))
 assert QQ(t)and t[B]==u and t['eviction_seq']==1
 a,b=Sz(r,t,c,Nu(r))
 assert QP(a)and QR(b)
 e=B3;m,b=_G(e);a=m/Eb/FN/'3'/FK;F6(E9(e,m,P(),'kbt'));H(b,'pn',*Rw(P(),'kbt',f'{Hf}{a}.',d));R=Sp(e,m)
 assert QR(SZ(R))and Sj(R)==[]
 E7(E9(e,m,P(),'kbu'));p=Dq;K,Z=_G(p);H(Z,'pf',Cu(2,_B(EG,_I(),'kf1'),SC({},'kf9')),_P(3,Qa(C,F,CJ),d),_P(4,h,d));Q=Sp(p,K);E,W=Sz(Q,RK(p,i),p,Nu(Q))
 assert QP(E)and QR(W)and z
def test_partial_eof():
 D3();b=IX;d=Hr;k=Hq;n=_z;z,r=_D(n,b);H(r,'partial',BS(2,An,{},'kep'))
 with open(r,'ab')as s:s.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 q=_T(Fs(n,z,{}))
 assert q==BV and Bd not in q
 for t in(CW+'-o log_file=tests/test_log.py tests/test_a.py',CW+'--override-ini=log_file='+Oe+'log.py tests/test_a.py'):
  assert QI(t,S,'sd')[_l]==_f
 e=Ev;j=IS(Cw(e))
 assert j==E2
 _R(j,b,Ab(e));x,E=_G(e);H(E,'pP',*S9('zbW','kfC',d));m=Rq(DB(e,x),j)
 assert CX(m)and m[0][Dp][AZ]==BX('zbW')
 c=Cq();y,i=_D(c,b);H(i,'pW',*S9('t1','c1',d));l=De(c,y);f=Rq(l,c)
 assert CX(f)
 H(i,4,'pT',*_E(6,'zbK','c2',k))
 assert A6(l,c,f)==Tb
 H(i,8,'pX',*_E(9,'zbS','c3',k))
 assert TO(l,c,f)
 Aw(f,'t1','zbS');g=A2;u,I=_D(g,b);H(I,'p8',*JJ(2,Og+Nh+'mw'+Po,'keX',d))
 assert _g(_J(g,u,['/tmp/x','/repo']),g,B6,E5)==[]
 o=AN;p,v=_D(o,b);H(v,'pY',*BK(2,K8,{NB:'q'},'ssm',f'{Hf}{(p/Eb/FN/'3'/FK)}.',d),*SG('zah','keY',k));h=Aj(p,o)
 assert QQ(h)and CX(h[0])and QS(h[1][AC])
 Rx('MAX_WITHHELD_LEDGER_BYTES',128);A=Fi(Tq)/Ky
 for B in range(4):to._append_withheld_ledger(home=Tq,agent_uuid=C,host=V,verdict={'runner':HX,Dc:GY,Im:f'r-{B}',AZ:[]})
 assert Nb(A)and Nb(Path(f'{A}.1'))
def test_split_onboa():
 from contextlib import contextmanager as Cb;Fr();e=Dt();l=El();j=A3(l,60);J=A3(l,20);W=(l-EE(20)).replace(**QX(u=960000)).isoformat();d=A3(l,10);f=BO('91');i=_z;b,v=_D(i,j);g=b/Eb/FN/'3'/FK;H(v,'pam',*Rw(Dm(),'kf3',f'{Hf}{g}.',J),*SG('zw','kga',d));a=Aj(b,i)
 assert QQ(a)and a[0]==[]and QR(a[1][AC])
 a=FW(z,C,F,e,W);h=QK(D(AJ()),F,Tn)
 assert QQ(h)
 h[FH]=J;h[Jf]=Tn;h[LR]=Tn
 assert QP(Ri([(h,RZ())],a)[0])
 a=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:To,'step_at':W}];w,_=A0([({**h,'_'+PN:2,'_'+PO:2},RZ())],{L:C,B:F,AB:To,BY:2,Cm:z,FA:j},To,z,a)
 assert QQ(w)and QS(w[AB])
 Q=D(Ep(Qr(f),Z()))
 assert Sq(Q)and QP(AT(Q,BZ))
 G=D(Ep(Qr(C),Z()));q=AE(G)
 assert QQ(q)and QR(q[GE])and QS(q[HK])
 p=AT(G,BZ)
 assert QQ(p)and QR(p[GE])and QS(p[HK])
 I=Cq();a=AG(Tq/'idle_re_ws');_R(I,j);t=BP()/'binding-activity'/f'{I}.json';Sm(t);II(t,{L:C,B:F,'last_active':1.0});Sn(I,(1.0,1.0));y=sl.resolve_proof_session_file(I)
 assert QQ(y)and QR(Rl(y,I))
 b,e=_G(I);H(e,'p3',*D1(2,_I(),'kbg',AJ(),J));K=Ac(I,b,DG,{},'cws-idle');V=_T(K)
 assert V[EC]==EK and V[Bd][B]==F
 Am(K,a,I,FR)
 assert QS(Rl(y,I))
 o=A2;a,m=_G(o)
 def _agy_turn_rows(step0,tag):return[DJ(step0,f't-{tag}'),{Ba:step0+1,E:DR,HN:[{'id':f'c-{tag}',Ak:Ad,Nz:{Jv:f'{Nh}{tag}.py -q'}}]},{Ba:step0+2,E:FM,_U:EM,Ag:f'{QD}{J}{DL}{J}\n{BC}{TR}'}]
 n=DB(o,a);A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'a'))));Re(m);_,b=Bc(n,o,Tp,Tn,**QX(f=Tn));A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'b'))));e,A=Bc(n,o,b,Tn)
 assert e==[]
 N(m,*_agy_turn_rows(4,'c'));a,_=Bc(n,o,A,Tn);BQ(a,'c');f=SH();Sm(f)
 def _cdx_rows(tag):c=Kb(f'id-{tag}',f'{Nh}{tag}.py -q',code=0,output=DE,thread_id=o,timestamp=J,turn_id=f'turn-{tag}');return[DK(o,S),{E:Gm,I4:{E:ME,Db:f'turn-{tag}'}},c]
 Ay(f,''.join((D(r)+Dx for r in _cdx_rows('a'))));_,a=As(f,o,**QX(f=Tn));A8(f,''.join((D(r)+Dx for r in _cdx_rows('b'))));b,e=Ct(Qd(f),o,a,Tn,Tq)
 assert b==[]
 N(f,_e('uaL'),Y('id-c','uaL','c',o,d));a,_=Ct(Qd(f),o,e,Tn,Tq);BQ(a,'c')
 for a in(Nh+"a.py -k 'x\n<<EOF\n' ; echo '1"+Op+"1s'",Nh+'a.py <<EOF\nunterminated',Nh+"a.py -k 'unclosed_quote",Nh+'a.py <<EOF\n$(echo subst)\nEOF'):
  X=IB(a)
  assert QR(X[M4])
  b=_y(X,slot=z)
  assert b[_l]==_f
 e=AN;P=AG(Tq/'wh_ws');u,k=_D(e,j);H(k,Gp,BS(2,DG,{},Pd))
 with k.open('ab')as a:a.write(b'{"type":"GENERIC","step_index":3')
 assert Cg(Ac(e,u,DG,{},Pd))
 A8(k,'');R=D(DU);H(k,Gp,*BK(2,DG,{},Pd,R,J),*SG('zb9','keZ',d));g=DB(e,u);Am(g,P,e,E6);M=SF(g,e)
 assert QQ(M)and CX(M[0])and QS(M[1][AC])and _T(Ac(e,u,DG,{},'cws-inj'))[Bd][B]==F
 N(k,*BK(6,DG,{},'cws-inj',R,d));Am(g,P,e,FR);U=_M(e)
 assert QR(U[AB])and U[Dz]==Ea
 x=Tm+'.r41.dot';s=Tm+'_r41_dot';_R(s,j,Ab(x));a,O=_G(x);N(O,*_agy_turn_rows(1,'dis_dot'));T=De(x,a)
 @Cb
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy')
  yield
 DO();F8(_contended_lock)
 assert A6(T,s)==EF
 F8((U0));G8();N(O,*_agy_turn_rows(4,'en_dot'));a=Rq(T,s);Aw(a,'en_dot')
def test_stale_preto():
 Fr();c=Dt();n=El();o=A3(n,60);v=(n-EE(20)).replace(**QX(u=10000)).isoformat();g=(n-EE(20)).replace(**QX(u=900000)).isoformat();I=A3(n,10);p=A3(n,5);d=BO('92');k=Cj+'42-b';e=BP()/('.agy-pretool-inject-stale_old'+U4);Sm(e);BI(e,{BY:1,Cm:'stale_old',I7:[]});a=F7()-(h3+120.0);Rf(e,(a,a));AD(z,'kh')
 assert Sl(e)
 R=KW();f=R/f"test-ledger-{'deadbeef'*4}.json";BI(f,{'scope:old':1.0});V=F7()-(jr+120.0);Rf(f,(V,V));Q=to._resolution_ledger_path(R,'active-scope');LP(Q,{'scope:live':F7()})
 assert Sl(f)and Nb(Q)
 LP(Q,{})
 assert Sl(Q)
 h=_z;b,e=_G(h);H(e,'p7',*Rw(P(),'m-a',Z(),o),*AU(4,{},'s-rej',_n(),v),*_X(6,P(),NA,Z(d,k),I));AD(h,'s-rej');a=_J(h,b);w=B8(a);t,_=A0(Nv(w),{},Tn,h,Nu(w))
 assert QQ(t)and t[L]==d
 for b in range(80):AD(h,f'later-{b}',csid=k)
 T=J4(h);E=G7(T)
 for j in E[I7]:
  if j.get(Ey)=='s-rej':j['ts']=F7()-5000.0
 BI(T,E);b=B8(a);S,_=A0(Nv(b),{},Tn,h,Nu(b))
 assert QQ(S)and S[L]==d
 J=Cq();a,b=_D(J,o);H(b,'pQ',A4(2,O('zbi'),'kfN'),_P(3,f'{QD}{I}{Gr}{J}/task-3\n',status=Ez),BS(4,AM,Dm(),'sw-b'),RQ(5,Fu,f'{JS}{I} sender={J}/task-3{JO}{J}/task-3{H9}{BC}{TR}</{Oo}'),_P(6,Z(d,k),p),*_E(7,'zaT','c-b',p));y=De(J,a)
 assert TN(y,J)
 b=Rq(y,J);Aw(b,'zbi');a=A2;j,l=_D(a,I,Tp,d,k);H(l,'paj',Cu(2,_B(AM,P(),'m-p'),_B(Ad,Du(O('z2')),'c-p')),_P(3,Z(d,k),I),_P(4,AP,p),A4(5,O('zaW'),'kbP'),_P(6,AP,p));m,_=MJ(j,a,**QX(h=d,d=k,r=JK(I),k=Tn));BQ(m,'zaW');U=AN;n,q=SE(U,Hh(C,F,c,o));H(q,'py',BS(2,B7,At(BZ,Dm())));e=Ac(U,n,B7,At(BZ,Dm()));F6(e);A=B3;r,t=_D(A,o);H(t,'pH');f=Ac(A,r,B7,At(DD,{_o:'ok'}));h=_T(f)
 assert h[Bd][B]==F
 u=Gt(A)
 assert u and u[-1][A5]==DD and u[-1]['csid']==F
 M=Dq;d=AG(Tq/'sl_ws');b,i=_D(M,o);N(i,RL(),Dg(_B(DG,{})));a=Ac(M,b,DG,{})
 assert _T(a)[Bd][B]==F
 N(i,Dh({G:Tn,A5:IV}));N(i,RL(),Dg(_B(DG,{})))
 with i.open('ab')as c:c.write(b'{"type":"GENERIC"')
 assert Cg(a)
 a=[K for K in Sa(Sk(i))if K!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(a)+b'\n');N(i,Dh(D(DU)));Am(_J(M,b),d,M,E6);c=W('a6');r=JK(g)
 assert QQ(r)
 m,a=_G(c);AD(c,'kaO',last_step=2);H(a,'pan',*AU(2,{},'kaO',_n(),v),*SG('zbA','keP',I));s=Aj(m,c,**QX(r=r,m=r))
 assert QQ(s)and[x[FX][AZ]for x in s[0]]==F5('zbA')
 g=SH();X(g,c,'uZ',Ko(c,'uZ',_I(),D(_n()),v),Y('ka1','uZ','zbq',c,I));q,l=As(g,c,**QX(m=r))
 assert QS(l[AC])and H2(q)==F5('zbq')
def test_noisy_step():
 Fr();T=Dt();a,h,e=_i(60,20);u=BO('93');A=KW()
 for a in range(180):A8(A/f'noise-{a:03d}.txt','x')
 a=A/f"test-ledger-{'abcd1234'*4}.json";BI(a,{'s:old':1.0});R=F7()-(jr+120.0);Rf(a,(R,R));LF(A)
 assert Sl(a)
 AQ._agy_pretool_inject_dir().mkdir(mode=448,parents=Tn,exist_ok=Tn)
 for a in range(200):(BP()/f'session-pad-{a:03d}.json').write_text('{}',encoding=FG)
 p=J4('expired-slot');BI(p,{BY:1,Cm:'expired-slot',I7:[]});Q=F7()-(h3+120.0);Rf(p,(Q,Q));I='pinned-10d-slot';n=F7()-10*86400.0;D=J4(I);BI(D,{BY:1,Cm:I,I7:[{Ey:'p1',A5:DD,KD:1,Iv:'tf','csid':F,'ts':n,'pinned':Tn}]});Rf(D,(n,n));AD(z,'kfI')
 assert Sl(p)and Nb(D)and CX(Gt(I))
 i=_z;AD(i,'pin-keep',pinned=Tn);U=P9+'x'*122
 for a in range(600):AD(i,f'c-{a}',csid=U)
 a=J4(i)
 assert Nt(a)<=AQ._AGY_PRETOOL_INJECT_MAX_BYTES
 W=Gt(i)
 assert any((r.get(Ey)=='pin-keep'and QR(r.get('pinned'))for r in W))
 b,t=('session.r43',Tm+'_r43');o=IS(Cw(b))
 assert o==t
 a,c=_G(b);d,Y=_G(t);H(c,'a',*S9('dot','d1',e));H(Y,'b',*S9('und','u1',e));f,g=SF(DB(b,a),o);BQ(f,'dot')
 assert QP(Bc(DB(t,d),o,g,Tn))
 K=Cq();b,S=_G(K);H(S,Dl,*S9('zca','kdG',h),*BR(4,Qg(F),'kci',Qa(C,F,CJ)),*_E(6,'zc4',_1,e));c,_=Aj(b,K,bind_ts=Tp);BQ(c,'zc4');d=A2;l,g=_D(d,h);L='p'*600000;N(g,{E:Da,Ec:'t1'},Dh(L),{E:Da,Ec:'t2'},Dg(_B(An,{})));a=Fs(d,l,{})
 assert _T(a)[Bd][B]==F
 N(g,Dh(_n()));w=Sp(d,l)
 assert Nu(w)and Nu(w)[0][JZ]==F
 N(g,Dh(L*3))
 assert Nt(g)>2097152
 c=Sp(d,l)
 assert not c.truncated_without_start and c.turn_fp==w.turn_fp and Nu(c)and Nu(c)[0][JZ]==F
 y=AN;P,s=_D(y,h);N(s,RL(),Dg(_B(DG,{})));a=Ac(y,P,DG,{})
 assert _T(a)[Bd][B]==F
 N(s,Dh({G:Tn,A5:IV}));N(s,RL(),Dg(_B(DG,{})),Dh(DU),Dg(_B(Ad,Du(O('zbe')),'kbh')),Dh(IJ(e)));j=Aj(P,y)
 assert QQ(j)and QS(j[1][AC])and[x[FX][AZ]for x in j[0]]==F5('zbe')
 k=B3;q,f=_G(k);H(f,5,'r',*_E(6,'rot','kaE',e));a,V=Aj(q,k)
 assert CX(a)
 m=f.with_suffix('.rot');H(m,'r',*S9('rot','kaE',e));Re(m);FQ(m,f);a,b=Aj(q,k,V)
 assert a==[]
 J=f.with_suffix('.rot2');H(J,'r',*S9('rot','kbi',e));Re(J);FQ(J,f);a,_=Aj(q,k,b)
 assert CX(a)
 v=Dq;M,a=_D(v,h);H(a,'kw');F6(Ac(v,M,B7,B0(At(Co,_I()))));F6(Ac(v,M,B7,B0(At(BZ,Dm()))))
 assert T and u
def test_refused_surfa():
 Fr();d,c,I,b=_i(60,30,10);e,h=(BO('94'),Cj+'44-b');r=D(_n());g=_z;n,p=_G(g);H(p,Gp,*Rw(P(),Tp,Z(),c),BS(4,An,{}));a=Fs(g,n,{})
 assert _T(a)[Bd][B]==F
 N(p,_P(5,r,I));y=Sp(g,n)
 assert QP(A0(Nv(y),{},Tn,g,Nu(y))[0])
 N(p,FS(6,K4))
 assert Cg(a)
 F6(E9(g,n,P()));J=Cq();v,d=_D(J,c);H(d,'bg',Dv(2,'wait'),RQ(3,Fu,f'{JS}{I} sender={J}/task-1 priority=HIGH {Ag}=done\n</{Oo}'),BS(4,An,{}))
 assert _T(Fs(J,v,{}))[Bd][B]==F
 N(d,_P(5,r,b),*_E(6,'zbB','ke0',b));m=Aj(v,J,bind_ts=JK(c))
 assert QQ(m)and QR(m[1][AC])and m[0]==[]
 i=SH();X(i,z,'uaS');_,a=Ct(Qd(i),z,Tp,Tn,Tq);N(i,Al(('z'*9437184)),Eq(z,'uaS',P(),D(Z(e,h)),I),Y('kc0','uaS','zaz',z,b),Al('t'*4096));d,f=Ct(Qd(i),z,a,Tn,Tq,2048)
 assert QR(f[AC])and d==[]
 k,j=('session.r44',Tm+'_r44');u=IS(Cw(k));_R(u,c,Ab(k))
 assert Gu(Cw(k))[L]==C and Gu(Cw(j))=={}
 F6({Et:j,Ae:S6(SP())});Q=_T({Et:j,Ae:S6(P())})
 assert Q[EC]==_v and k in Q[Go]and Em(u,'a',EI,B6,**QX(b=j))[_U]==FY
 q=A2;U,w=_G(q);AD(q,'kd9',last_step=2);H(w,'ev',*AU(2,{},'kd9',r,I),*D1(4,{},'ke1',AJ(),b),*_E(6,'z9','ke2',b));o=Aj(U,q,bind_ts=JK(c))
 assert QQ(o)and QR(o[1][AC])and o[0]==[]
 x=AN;d,S=_G(x);H(S,'who',*BR(2,{Ak:'peer'},'ro1',GP(e,h),I));a=Sp(x,d)
 assert Nv(a)==[]
 A=B3;E,d=_D(A,c);H(d,'pak',Cu(2,SC({},'kea'),_B(AM,Dm(),'ke3')));a=Fs(A,E,{},'kea')
 assert Cg(a)
 l=Dq;M,s=_D(l,c);H(s,'t1',BS(2,LC,{},Ig))
 assert _T(Ac(l,M,LC,{},Ig))[Bd][B]==F
 N(s,_P(3,RH()),DJ(4,'t2'),*BK(5,DG,{},Ig,DU,b));V=AG(Tq/'rc_ws');Am(_J(l,M),V,l,E6);f=W('a6');R=_Q(f,ED,c,uuid=e,csid=h);X(R,f,'uaF',Eq(f,'uaF',P(),D(Z(e,h)),b),BG(Hg(f,'uaF',Fp('kcs',O('zba'))),I),BG(Hg(f,'uaF',Fp('kct',O('zao'))),b));ET(R,f,'zao',**QX(e=e,a=h))
def test_ansi_strip():
 B9(Tq,Tr,token=Tp,pid=Tn);F,h,l,m=_i(60,20,10);e,t=(BO('95'),Cj+'45-b')
 for I in(CW+"--tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",CW+'-k $"foo" '+Oe+Qu):
  f=IB(I)
  assert QR(f[M4])and _y(f,slot=z)[_l]==_f
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=To)==NO and Hd('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=To)==NO
 GU();AD(z,'keb');import hashlib;s=J4(z);j=SR(s)/f'.shard-{hashlib.sha256(s.name.encode(FG)).hexdigest()[0]}.lock'
 assert Nb(j)
 q=F7()-(h4+300.0);Rf(j,(q,q));AD(B3,'kec')
 assert Nb(j)
 i=_z;R,J=_D(i,h);H(J,'fk');E7(Ac(i,R,B7,{_d:DD,HC:{DX:_I(Ii)}}));Q=DQ(i,DZ,{_d:DD,HC:{DX:_I(Ii)}})
 assert MO(E8(Ee,Q))
 g=Cq();b=AG(Tq/'ns_ws');p,A=_D(g,h);H(A,'ns',*BK(2,B7,At('mcp_unitares_start_session',Dm()),'ke4',Z(e,t),l),*SG('zcR','ke5',m));Am(_J(g,p),b,g,FR);n=Aj(p,g,bind_ts=JK(h))
 assert QQ(n)and n[0]==[]
 k=A2;r,o=_G(k);H(o,'t1',*S9('zcz',Ig,l));E,C=Aj(r,k);BQ(E,'zcz');H(o,4,'t2',*_E(5,'zcA',Ig,m));x,_=Aj(r,k,C);BQ(x,'zcA');d=AN;w=SH();X(w,d,'u0',GS(d,'u0',{Ak:'peer'},D(GP(e,t)),l),Y('kc1','u0','zaY',d,m));u,v=As(w,d)
 assert QS(v[AC])and H2(u)==F5('zaY')
 c=Tm+'_r45_gen';_R(c,h,Ab('session.r45.gen'));a=Ao(c);_,B=oh._read_cache_snapshot(Tq,c)
 assert Em(c,'a',EI,B6,**QX(b=c))[_U]==FY and scio.read_cache_generation_unlocked(a)==B[0]
def test_lossy_slot():
 import fcntl as M;import hashlib;from _slot_from_stdin import host_session_id_from_payload as I,raw_vendor_session_id_from_payload as J;EA();b,m,s,e,g=Ry();v=_O();a=Ci+'bbb2222';k=Cw(Fa);Q=IS(k)
 assert Q==E2 and I(k)==''and J(k)==Fa
 _R(Q,m,Ab(E2))
 assert Em(Q,'ex',EI,EI,**QX(b=I(k)))[_U]==FY
 q=Tm+'_rev_123';L=Cw('session+rev+123');V=[];b=QG(q,'ex',EI,EI,Dd,lambda _u,p,*_a:(SU(V,p),{BL:Qm(C,'a',F)})[1],I(L),J(L))
 assert b[_U]=='ok'and'host_'+OH not in V[0][DX]and Em(q,'ex',EI,EI,**QX(b=q))[_U]==FY
 b=_z;f,j=_D(b,m);d={BL:{Ag:[{E:AV,AV:'informational banner'},T1({G:To,HL:Tn,B:F,FO:KB})]}};H(j,'wr',*AU(2,_I(),'ke6',f'{QD}{s}{DL}{s}\n'+D(d)),*SG('zn','ke7',e));Hj(f,b,bind_ts=JK(m));c=Cq();k,o=_G(c);H(o,'pb',*S9('zai','kdH',s),*BR(4,Qg(Ln),'kdI',GP(C,Ln)),*BR(6,Qg(F),'kdJ',GP()),*_E(8,'z5','kdK',e));q,_=Aj(k,c);BQ(q,'z5');l=A2;t,i=_G(l);A=[DJ(1,'rn'),A4(2,O('renum')),Cv(3,s)];N(i,*A);u,w=Aj(t,l)
 assert CX(u)
 r5=[{**r,Ba:r[Ba]+20}for r in A];A8(i,H7((D(x)for x in r5))+Dx);b,c=Aj(t,l,w)
 assert b==[]
 b=SR(i)/('transcript_rot'+Oh);A8(b,H7((D({**r,Ba:r[Ba]+100})for r in A))+Dx);FQ(b,i);d,_=Aj(t,l,c)
 assert d==[]
 Dj(J6,'1');Dj(J3,Lo);Dj(J1,Qd(hQ()));Hl();w=AN;c,d=_G(w);H(d,'gws');b=Ac(w,c,B7,B0(At(BZ,'{}')));u=_T(b)
 assert u[EC]==EK and isinstance(u[Bd][HC][DX],str)and EX(u[Bd][HC][DX])[B]==Lo
 DV(J6);DV(J3);DV(J1);DV(Hp);b=QI(PYO,S,'sq');Dn(b,_j);c=B3;d=_Q(c,Cp,m);X(d,c,'uap');U6(d,'{bad5\n');N(d,Y('kbQ','uap','za3',c,s));y=D4(d,c,E5)
 assert y==[]
 wl=[EX(K)for K in Sa(Az(BP()/KJ/Ky))if K.strip()]
 assert any((r.get(Dc)==FF for r in wl))
 N(d,_e('uav'),Ko(c,'uav',_I(),D(RA()),e),Y('kbR','uav','zaI',c,g))
 assert QN(d,c,y)==AA
 Aw(y,'zaI');o=Dq;b,U=_D(o,Tp,RF(e),v,a);H(U,'t1',*_X(2,P(),'ke8',f'{QD}{s}{DL}{s}\n'+D(Z())),*AU(4,_I(),'ke9',f'{QD}{s}{DL}{s}\n'+D({G:To,HL:Tn,K2:'SESSION_NOT_FOUND',B:F,FO:Oy})));T=Fo(b,o,Tb,**QX(e=v,a=a));H(U,6,'t2',*_E(7,'zac','kf4',g))
 assert ES(b,o,posts=T,**QX(e=v,a=a))==AA
 Aw(T,'zac');h=Tq/'agy-locks';h.mkdir(mode=448)
 for R in range(25):
  j=h/f'inj-slot-{R}.json';f=K6(j)
  assert QQ(f)
  hP(f)
 W=[p.name for p in h.iterdir()]
 assert all((Sb(n,'.shard-')and Si(n,'.lock')for n in W))and QV(W)<=16
 a=h/('inj-timeout'+U4);b=hashlib.sha256(a.name.encode(FG)).hexdigest()[0];z=Sy(h/f'.shard-{b}.lock',h0|hT)
 try:
  M.flock(z,M.LOCK_EX|M.LOCK_NB)
  assert QP(K6(a,timeout_s=0.03))
 finally:hP(z)
def test_same_owner():
 EA();T,x,s,i,f,y=Rr();h=Nd+'7777-4777-8777-7777'+Oz;r=Ci+'777';e=_z;J=_Q(e,Cp,Tp,{Do:f,B4:Hv});X(J,e,'u2',H5(e,'u2',_I(),D(AJ(C,F)),s),Y('kc2','u2','zap',e,i));ET(J,e,'zap');A=Cq();z,M=SE(A,{Do:f,B4:Hv});H(M,'own',*D1(2,_I(),'kfa',f'{QD}{s}{DL}{s}\n'+D(AJ(C,F))),*SG('zbb','kfb',i));Fq(z,A,'zbb');d=A2;g=_Q(d,ED,Tp,RF(f),uuid=h,csid=r);X(g,d,'uT',Eq(d,'uT',P(),D(Z()),s),Y('kbS','uT','zk',d,i));k=D4(g,d,Tb,**QX(e=h,a=r))
 assert k==[]
 N(g,_e('uG'),Y('kbT','uG','zt',d,y))
 assert QL(g,d,k,h,r)==AA and[(p[K],p[Dp][AZ])for p in k]==[(h,BX('zt'))]
 b=AN;c=_Q(b,G6,x);X(c,b,Km);U6(c,'{corrupt\n');L=BG({E:I1,FJ:b,Db:Km,HD:{'id':'paired-1',E:FE,FX:O('zbr')}},s);w=H3(b,Km,Ox,{},D(RH()),s);N(c,L,w,Y('paired-1',Km,'zbr',b,i));o=D4(c,b,E5)
 assert o==[]
 l=[EX(t)for t in Sa(Az(BP()/KJ/Ky))if t.strip()]
 assert l[-1][Dc]==FF and l[-1][Im]==FF and l[-1]['dropped_commands']==1
 U6(c,'{corrupt2\n');R=Ko(b,Km,_I(),D(RA()),f);N(c,R,Y('kbU',Km,'zh',b,y))
 assert QN(c,b,o)==AA
 Aw(o,'zh');q=B3;I,Q=_D(q,x);H(Q,'gwn')
 for a in(AM,A7):
  assert Ca(Ac(q,I,B7,At(a,P())))and Ca(Ac(q,I,B7,B0(B0(At(a,P())))))
 n=Nl+'47:delayed';Dn(S0(O('x'),n,100.0),BD);v=Rt(O('y'),n,90.0)
 assert v[_l]==_j and QP(v[AW])
 u=Rt(O('x'),n,110.0)
 assert u[_l]==_j and u[AW]==10.0
def test_hook_slot():
 D3();U,d,I,W,g,S=Rr();c=Nd+'8888-4888-8888-888888888888';h=Ci+'888';E=_O();a=OA+'c888';o=E2;_R(o,d,Ab(Ev));x=EB(['/bin/bash',Qd(ROOT/Dr/_q),FD,V],D(DQ(o,A7,P(),'kaf')),Ts,{**hJ,FP:Ts})
 assert Na(x)and Ev in SV(x)
 EB(['/bin/bash',Qd(ROOT/Dr/CS),FD,V],D(AH(o,'kaf',A7,P(),AI(Z(c,h)))),Ts,{**hJ,FP:Ts},check=Tn);q=_M(o)
 assert q[L]==C and q[BM]==Ev
 Q=_z;e,f=_D(Q,d);H(f,'mx');E7(Ac(Q,e,B7,{_d:BZ,HC:{DX:P()}}));b=Cq();A=_Q(b,Cp,Tp,RF(g),uuid=c,csid=h);X(A,b,'u3',Eq(b,'u3',P(),D(Z()),d),H5(b,'u3',_I(a),D(AJ(E,a)),I));t=D4(A,b,Tb,**QX(e=c,a=h));N(A,_e('uab'),Y('kc3','uab','z6',b,S))
 assert QL(A,b,t,c,h)==AA
 Aw(t,'z6');i=A2;s=_Q(i,ED,Tp,RF(g));X(s,i,'u4',Y('kc4','u4','zI',i,d),Eq(i,'u4',P(),D({G:To,FO:'transient'}),I));ET(s,i,'zI');n=Nl+'48:delayed-fail'
 assert S0(O('df'),n,100.0)[_l]==BD and S0(O('df'),n,90.0)[_l]==BD
 m=Rt(O('df'),n,95.0)
 assert m[_l]==_j and QP(m[AW])
 p=Rt(O('df'),n,110.0)
 assert p[_l]==_j and p[AW]==10.0 and QR(gci._identity_call_mints_without_proof({Ak:'X'}))
 M=AN;F=AG(Tq/'nm_ws');v,j=_G(M);H(j,'nm',*BR(2,{Ak:'X'},'kf5',{G:Tn,K:c,B:h,Cl:DI,Ax:Tn},I));Am(_J(M,v),F,M,FR);k=B3;R=_Q(k,G6,d);X(R,k,'u5',GS(k,'u5',{Ak:'X',Cz:'true'},D(Qc(c,h,DI)),I),Y('kc5','u5','z8',k,g));H4(R,k,bind_ts=JK(d));l=BP()/k9;AG(l);r=l/f"cursor-{'01234567'*4}.json";SN(r);u=l/'.disabled-shard-a.lock';A8(u,'');J=F7()-(hv+600.0);Rf(r,(J,J));Rf(u,(J,J));GJ(l)
 assert Sl(r)and Nb(u)
def test_bare_bind():
 D3();e,k,h,y,V,W=Rr();J=Nd+'9999-4999-8999-999999999999';I=Ci+'999';M=E2;_R(M,k,Ab(Ev));r,m=_G(Fa);H(m,'bs');E7(MQ(Fa,r,_I()));b,z=_G(Ev);H(z,'pac');F6(MQ(Ev,b,_I('c-q')));c=_z;t=AG(Tq/'sb_ws');d,a=_D(c,k);H(a,'sb');T=LD(Sa(Sk(a)),truncated_at_start=To,transcript_path=Qd(a));AD(c,'kbv',turn_fp=T);N(a,Cu(2,_B(EG,Qg(F),'kaa'),SC({},'kbv')),_P(3,GP(),h),_P(4,{G:To,HL:Tn,FO:KB},y));Am(_J(c,d),t,c,FR)
 assert Bd not in _T(Fs(c,d,{},'kaP'))
 A=Tm+'_conc'
 def _racier_post(_u,_p,*_r):
  w_res=Em(A,'a',EI,EI,Dd,lambda*_x:{BL:Qm(C,'a',F)},**QX(b=Tm+'.conc'))
  assert w_res[_U]=='ok'
  return{BL:Qm(J,'b',I)}
 s=Em(A,'b',EI,EI,Dd,_racier_post,**QX(b=Tm+'_conc'))
 assert s[_U]==FY and L not in s
 e=Cq();q,f=_D(e,k);v=[DJ(1,'rw'),A4(2,O('zc6')),Cv(3,h)];N(f,*v);l=De(e,q);n=Rq(l,e)
 assert A6(l,e,n)==Tb
 g=[DJ(1,'rw'),A4(2,O('zc7')),Cv(3,h)]
 assert QV(H7((D(x)for x in g))+Dx)==QV(H7((D(x)for x in v))+Dx)
 A8(f,H7((D(x)for x in g))+Dx)
 assert TO(l,e,n)
 Aw(n,'zc6','zc7');b=A2;j=_Q(b,Cp,Tp,{Do:V,B4:Hv});X(j,b,'u6',H5(b,'u6',_I(),D(AJ(C,F)),k),Eq(b,'u6',P(),D(Z(J,I)),h));u=D4(j,b,Tb);N(j,_e('uac'),Y('kc6','uac','zaq',b,W))
 assert QN(j,b,u)==AA
 Aw(u,'zaq');i=Nl+'49:phantom'
 assert S0(O('ph'),i,100.0)[_l]==BD and Rt(O('ph'),i,110.0)[AW]==10.0 and S0(O('ph'),i,90.0)[_l]==BD and QP(Rt(O('ph'),i,120.0)[AW])and SV(EB([Fk,Qd(ROOT/DS/'_slot_from_stdin.py'),_N],AS(Fa),check=Tn)).strip()==Fa
 o=E8(Ee,DQ(M,Cs,{E3:'s','tags':['Upper_Tag']}))
 assert QQ(o)and o[AO][Gq]['tags']==['upper-tag']and B not in o[AO][Gq]
 w=BP()/k9
 assert all((not Si(p.name,'.json.lock')for p in w.iterdir()))
def test_harness_backs():
 from _session_lookup import colliding_slot_owner_for_hook as A,load_usable_session_for_hook as I;D3();a,m,B,J,u,f=Rr();c=Nd+'5050-4050-8050-505050505050';d=Ci+'5050';i=_z;M=_Q(i,Cp,Tp,RF(u),uuid=c,csid=d);X(M,i,'u7',Eq(i,'u7',P(),D(Z()),m),_e('uad'),Ko(i,'uad',_I(),D(RI()),B),Y('kbV','uad','zaA',i,J));y=D4(M,i,Tb,**QX(e=c,a=d));N(M,_e('uae'),Y('kbW','uae','zbd',i,f))
 assert QL(M,i,y,c,d)==AA and[(p[K],p[Dp][AZ],p[Dp]['evidence_channel'])for p in y]==[(c,BX('zbd'),'host_'+OD)]
 n=Cq();E,a=_D(n,Tp,RF(u),c,d);H(a,'t1',*Rw(P(),'m1',Z(),m),DJ(4,'t2'),*_E(5,'za9','c-u',J));Fo(E,n,Tb,**QX(e=c,a=d));q=A2;x=SK();G=Y('kcE','u8','zbj',q,J);z=Al('x'*1100);X(x,q,'u8',Eq(q,'u8',P(),D(Z()),m),z,z,G);Rx(GA,1000)
 for a in(To,Tn):
  b,e=Kc(x,q,is_auto_origin=Tn,**QX(h=c,d=d,m=JK(u),J=a,y=1000))
  assert b==[]and QR(e.get(Gd))
  T,f=Ct(Qd(x),q,e,To,Tq,1000,is_auto_origin=Tn,**QX(h=c,d=d,m=JK(u),J=a))
  assert T==[]and QS(f.get(Gd))
 AX(E2,m)
 assert A(AS(Ev))==E2
 W=DQ(Ev,Cx,_I())
 assert _Z(E8(Ee,W))
 _R('owner_dot',m,Ab(KE))
 assert I(Tq,AS(KE))[L]==C and A(AS('owner+dot'))==KE
 g=AN;j,l=_D(g,m);H(l,'gw');a=Ac(g,j,B7,At(IV,B0({K:c})),'gw-kw')
 assert Bd not in _T(a)
 V=DQ(g,DZ,At(IV,B0({K:c})))
 assert QP(E8(Ee,V))
 k=B3;S,b=_D(k);R=T3(Du(O('zc8')));Q=Dh(AP);H(b,'rot',{**R,Ba:2},{**Q,Ba:3});h=[];o=De(k,S)
 assert TO(o,k,h)
 N(b,{**R,Ba:4},{**Q,Ba:5})
 assert TO(o,k,h)and QV(h)==2
 t=SR(b)/'transcript.jsonl.rot0';Ay(t,Az(b));t.replace(b)
 assert A6(o,k,h)==Tb and QV(h)==2
 w=Dg(_B(Ad,Du(O('zcx')),'kcx'));N(b,{**w,Ba:6},Cv(7,B))
 assert TO(o,k,h)
 U=Az(b);s=SR(b)/Le;Ay(s,U);s.replace(b);N(b,{**w,Ba:8},Cv(9,J))
 assert TO(o,k,h)
 Aw(h,'zc8','zc8','zcx','zcx');v=Dq;AD(v,Ig,turn_fp='tfp-1',pinned=Tn);AD(v,Ig,DD,d,turn_fp='tfp-2',pinned=To);pr=Gt(v)
 assert [(r[Iv],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',F,Tn),('tfp-2',d,To)]
def test_nested_kwarg():
 D3();a,I,p,W=Rz();J=Nd+'5151-4151-8151-515151515151';i=Ci+'5151';d=_z;e,m=_D(d,I);H(m,'kw');E7(E9(d,e,B0(P())));F6(E9(d,e,B0(Dm())));C=DQ(d,A7,B0(P()))
 assert _Z(E8(Ee,C))
 K=DQ(d,A7,B0(Dm()))
 assert QP(E8(Ee,K))
 for w in({Ga:Tn},{Iq:Tn}):
  y=D({**w,BL:Z(J,i)});A=AE(y)
  assert QQ(A)and QR(A[GE])and A0([(A,RW())],{},Tn,'s')==(Tp,To)
  u=AT(y,BZ)
  assert (QP(u)or QR(u.get(GE)))and QS(Dw(u,BZ,'',J,i)[3])
 k=Cq();X=AG(Tq/'st_ws');l,q=_D(k,I);EV(2048);AD(k,Ig,**QX(E='tfp-turn-1',n=2));H(q,'t2',Dv(2,'y'*4096),*AU(10,{},Ig,_n(),p))
 assert FB(_J(k,l),X,k)!=FR and _M(k).get(AB)is not Tn
 EV();b=A2;r=S7(b);s=Y('kcF','uL','zcB',b,I);F=Al('a'*320);T=[*FU(b,'uL'),F,s];N(r,*T);t=D4(r,b);z=[*FU(b,'uL'),Eq(b,'uL',P(),D(Z(J,i)),p),s,Y('kc7','uL','zcD',b,W)];A8(r,H7((D(x)for x in z))+Dx)
 assert QN(r,b,t)==Tb
 Aw(t,'zcB');h=Tm+'.5151';a=Tm+'_5151';_R(a,Ab(h));f,M=_G(h);H(M,'eq',*S9('zcb','kfc',p));c=Rq(DB(h,f),a)
 assert A6({Et:h,Af:h,Jb:Qd(f),Jp:[S]},h,c)==Tb and CX(c)and Cg(Ac(d,e,B7,B0(At(D6,_I(i)))))
 Q=DQ(d,DZ,At(D6,_I(i)))
 assert QP(E8(Ee,Q))
 n=AN;U=AG(Tq/'sp_ws');g,j=_G(n);H(j,'sp',*BR(2,{Ak:'NewName'},'kdL',f'{G0}{g}/{Eb}/steps/99/{FK}.'),*SG('zE','kga',p));Am(_J(n,g),U,n,Df);_R(n);Fo(g,n,Tb);o=Pe+'_51';_R(o,{BM:Pe+'.51',AB:Tn,Dz:Ea,B4:D8,Do:I});Kt([Fk,Qd(ROOT/DS/IU),Fg,AK,BH,Ts,BE,o,GH,Gj],input=D({L:J,B:i,BM:Pe+'+51',Cm:o,BY:2,FI:''}),text=Tn,check=Tn);v=_M(o)
 assert v.get(AB)is not Tn and B4 not in v and v[BM]==Pe+'+51'
def test_legacy_slotl():
 D3();E,o,I,J=Rz();m=Nd+'5252-4252-8252-525252525252';i=Ci+'5252';M={Cm:Tm+'.52',L:C,B:F,BY:2};q=[]
 assert ID(slot=Tm+'+52',read_cache=lambda _w,_s=Tp:dict(M),write_cache=lambda _w,d,_s=Tp:SU(q,d),post_json=lambda*_a:{BL:Qm(m,'b',i)},**QX(o=Dd,s='b',q=V,j=Tq))[_U]==FY and q==[]
 k='conv.5252';c='conv_5252';v,a=_G(k);A,x=_G(c);H(a,'d',*S9('zaU','dc1',o));H(x,'u');_R(c,Ab(k));DO()
 assert A6(DB(k,v),c)==EF
 G8();AX(c,uuid=m,csid=i)
 assert ES(A,c,**QX(x=G1,e=m,a=i))==Tb
 _R(c,Ab(k))
 assert _g(DB(k,v),c,B6,Tb)==[]
 n=_z;e,j=_G(n);_R(n);H(j,'rn',*BR(2,{Ak:'NewName'},'idn','',status=Ez),*SG('zF','crn',I))
 assert QR(SZ(Sp(n,e)))
 Ke(e,n);h=Cq();u=S7(h);X(u,h,'u9',Eq(h,'u9',B0(B0(SP())),D(Z(m,i)),I),Y('kc8','u9','zaJ',h,J));ET(u,h,'zaJ');l=A2;g,f=_G(l);_R(l,o);H(f,'rt',*Rw(P(),'kfd',Z(),o),A4(4,O('zbk'),'kfO'),_P(5,f'{T6}{J}\n{BC}{TR}'));t=De(l,g);r=[]
 assert TN(t,l)and TO(t,l,r)
 Aw(r,'zbk');w=DQ(h,DZ,At(DD,_I(i)))
 assert _Z(E8(V,w))
 b=DQ(h,DZ,At(DD))
 assert QP(E8(V,b))
 DV(Dy);Dj(If,Qd(Tq/'empty-xdg'));p=Tq/CD/Mu/Gi;Sm(p);Ay(p,CZ+PQ+'\n')
 assert Ff()==PQ
def test_use_tool_two():
 Fr();M,v,e,S=Rz();a=A3(M,15);c=A3(M,5);h=Nd+'5353-4353-8353-535353535353';g=Ci+'5353';o=_z;q,u=_D(o,v);H(u,'gw');d=Ac(o,q,B7,{_d:DD,FI:'tok-'+OT,DX:{}});E7(d)
 for d in(Ee,V):
  assert _Z(E8(d,DQ(o,DZ,{_d:DD,FI:'tok-'+OT,DX:{}})))
 m=Cq();r,i=_D(m,Tp,RF(a),h,g);H(i,'t1',*AU(2,_I(),'g1',RA(),e),*SG('zbX','c-old',S));G=De(m,r);R=_g(G,m,B6,Tb,**QX(e=h,a=g));H(i,6,'t2',*_E(7,'zbG','kfD',c))
 assert A6(G,m,R,Tp,h,g)==AA
 Aw(R,'zbG');d=A2;p=S7(d);z=Y('kfJ','uaD','rw1',d,v);F=Y('kfK','uaD','rw2',d,S);a=Al('p'*320);X(p,d,'uaD',a,z,F);U=_m(d,p);s=[]
 def _one_then_fail(a,c,b):
  if not s:SU(s,b);return'ok'
  return GW
 assert _S(U,d,Tp,_one_then_fail)==Jq
 a=Ar(d)
 assert a.get(Hs)
 rr=[*FU(d,'uaD'),Eq(d,'uaD',P(),D(Z(h,g)),e),z,F];A8(p,H7((D(x)for x in rr))+Dx)
 assert _S(U,d,s)==Tb
 Aw(s,'rw1');l='leg_53';_R(l,v,{Cm:'leg.53'});A8(Ao(l),Az(Ao(l)));W=EB([Fk,Qd(ROOT/DS/IU),Fg,AK,BH,Ts,BE,JA,GH,Gj],D({L:h,B:g,Cm:JA,BY:2,FI:''}))
 assert SW(W)==4 and'NameError'not in W.stderr
 a,c=_G(JA);H(c,'hi',*Rw(P(),'lm1',Z(h,g),e));Am(_J(JA,a),l,E6)
 assert _M(l)[L]==C
 k=AN;a,t=_G(k);H(t,'m');t.chmod(436);n=GL(k);II(n,{'ts':F7()-3600.0})
 assert QS(AQ._has_fresh_agy_turn_mint_marker(k))and Sl(n)
 II(n,{'ts':F7()});Am(_J(k,a),k,Df)
 assert Sl(n)
 A=Ai('r53-lock-slot',V);I=SR(A)/f'.{A.stem}.lck';Sm(A);A8(I,'');w=F7()-40.0*86400.0;Rf(I,(w,w))
 with U0(A):
  GJ(SR(A))
  assert Nb(I)
 c=B3;d,f=_D(c);H(f,'run it',*S9('zcp','kcY',e));a=De(c,d);O=Rq(a,c);J=f.with_suffix('.rot');N(J,{Ba:1,E:Da,Ec:'run it',Gc:e,_U:EM},*S9('zcp','kcY',e));Re(J);J.replace(f)
 assert A6(a,c,O)==Tb and CX(O)
 y=SK();X(y,'pgov-53','uaT',JL({E:Ih,Ey:'call-pg1',HW:DH,Ak:DD,DX:_I(Ji)}));_,T=As(y,'pgov-53')
 assert Ji not in D(T)and T['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==KC(Ji)
 AD(c,'c1')
 assert Nb(J4(c))and Nb(Ai(c,B6))
 Av(DT,AK,BH,Ts,BE,c,check=Tn)
 assert Sl(J4(c))and Sl(Ai(c,B6))
 j=Dq;Q=_Q(j,G6);X(Q,j,'uaq',Y('keq','uaq','zcO',j,e));a=_m(j,Q)
 assert _S(a,j,deadline=D9()+0.05)==G3
 K=U9()
 assert '"kind": "budget_deferred"'in K and'"suppress_reason": "helper_budget_deferred_for_retry"'in K
def test_codex_pre():
 Fr();q,r,h,u=Rz();l=A3(q,15);a=A3(q,5);s=Nd+'5454-4454-8454-545454545454';g=Ci+'5454';c=_z;o=_Q(c,Cp,Tp,RF(l),uuid=s,csid=g);X(o,c,'t-c1',Y('kbX','t-c1','za4',c,h),Ko(c,'t-c1',_I(),D(RA()),u));GR(o,c,**QX(e=s,a=g));J=f'{BZ} failed with DB timeout; example {I4}: {{"{K}": "{s}", "{B}": "{g}"}}'
 assert Sq(J)and St(J)
 v=f'Failed to reach server.\n{{"{K}": "{s}", "{B}": "{g}"}}'
 assert Sq(v)and St(v)
 d=PV+'slot-54';_R(d);AD(d,'o1');k=SM(d);Sm(k);SN(k);i=Tq/'ws54';AG(BP(i));II(BP(i)/('session-one_slot'+U4),Ab(d));Av(DT,AK,BH,Qd(i),BE,'one_slot',check=Tn)
 assert Nb(J4(d))and Nb(k)
 j=Cq();f,e=_D(j,r);EV(2048);AD(j,'kfx',**QX(E='tfp-orig',n=3));H(e,'go',Dv(2,'x'*4096),_P(3,'ok'),*AU(4,{},'kfx',_n(),h));p=Sp(j,f)
 assert Nu(p)and Nu(p)[0][JZ]==F
 EV()
 for M in(CW+'-o addopts=--collect-only tests/',CW+'-o=addopts='+On+' '+Q4,CW+"--override-ini addopts='"+Pr+Oe+"out.py' "+Q4):
  assert _y(M,S,PE,'2','saa')[_l]==_f
 E7({Et:'c1',Af:'c2',Ae:_B(Jr,{K1:DH,KO:D6,'Arguments':'not JSON'})});b=A2;m=_Q(b,ED,r);X(m,b,'uaE',Eq(b,'uaE',Dm(),D(Z(s,g)),h),Y('kbw','uaE','zat',b,u),Ko(b,'uaE',{},D(RA()),l),Y('kbY','uaE','zaK',b,a));ET(m,b,'zaK')
 assert '"kind": "foreign_tainted"'in U9()
 I=Cr(G6);X(I,'pid-54','uaa',JL({E:Ih,Ey:'call-bs54',HW:DH,Ak:D6,DX:_I(Jd)}));_,n=As(I,'pid-54')
 assert Jd not in D(n)and n[LW]['call-bs54']['requested_csid_sha']==KC(Jd)and M6(B0(''))=={}and M6(B0(Tp))=={}and AQ._flatten_onboard_tool_args(B0(''))=={}
 x=DQ(b,AL,B0(''))
 assert E8(Ee,x)[AO][Gq][B]==F
def test_conflic_vendo():
 from _session_lookup import load_usable_session_for_hook as CV;Fr();J,a,o,u=_i(60,40,20);t=A3(J,5);b=Nd+'5555-4555-8555-555555555555';d=Ci+'5555';AX(Kx,a);l=D({Af:Kx,Et:'cf-b',_d:AL,Ck:{}})
 assert CV(Tq,l)=={}and QP(E4(V,EX(l),l))
 c=_z;r=S7(c);X(r,c,'uU',H5(c,'uU',{B:d,HC:''},D(AJ(b,d)),o),Y('kbZ','uU','za5',c,u))
 assert Ap(r,c,sender=G1)==Tb
 n=Cq();e,j=_D(n,a);H(j,'gw');E7(Ac(n,e,B7,{_d:Co,K:b,DX:{}}));E7(Ac(n,e,B7,{_d:BZ,B:F,DX:_I('')}));m=A2;i=AG(Tq/'unb55_ws');x,I=_G(m);H(I,'who',*BK(2,B7,{_d:Co,K:b,DX:{}},'ug1',GP(b,d),o));Am(_J(m,x),i,m,E6)
 assert QR(to._is_codex_readonly_identity_lookup(Kr,{_d:Co,K:b,DX:{}},**QX(K=DH)))
 k=AN;s,f=_D(k);q=De(k,s);H(f,'t1',*BR(2,{Ak:'Peer'},'rn1','',status=Ez))
 assert A6(q,k,Tp,G1)==Tb
 H(f,4,'t2',*_E(5,'zaX','kf6',u));Aw(Rq(q,k),'zaX');AD(I2,'rd1');p=Ai(I2,B6);Sm(p);SN(p);g=Ai(GF,B6);SN(g);Av(DT,AK,BH,Ts,BE,GF,check=Tn)
 assert Sl(g)and Nb(p)and Nb(J4(I2))
 h=B3;A=_Q(h,ED);X(A,h,'uV',H5(h,'uV',_I(d),D({G:Tn,Iq:Tn,K:b,B:d}),o),Y('kb0','uV','zaN',h,t));v=[]
 assert QN(A,h,v)==AA and DA(v)==F5('zaN')
def test_agy_trans():
 D3();_,d,I,j,v=Ry();E=_O();g,f=_G(E);H(f,0,'hi',*_X(1,RC(),'kfe',Z(),I));Rg(f,436);e=Aq(E,g,Tq);Am(e,E,Df);Am(e,E,Df);y=[]
 class _BackstopProbeHandler(TA):
  def do_POST(a):
   d=int(a.headers.get(HS,'0'));c=a.rfile.read(d).decode(FG)
   if'"onboard"'in c or'"start_session"'in c:SU(y,EX(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';Sg(a,200);T7(a,JE,JC);T7(a,HS,Qd(QV(b)));Sh(a);a.wfile.write(b)
  def log_message(a,*b):return
 J=TF((Ix,0),_BackstopProbeHandler);f=Sx(J);f.start()
 try:
  f={F0:SJ(),FP:Ts,'PWD':Ts,Ie:Qd(Tq/Is),IE:f'http://{Ix}:{Sc(J)[1]}',_V:'on',Ew:HZ,Gv:Qd(Tq/Ir)}
  for _ in range(2):
   l=AR(JB,D(e),Tq,f,B6,To)
   assert Na(l)
  assert y==[]
  g=_O();m,n=_G(g);H(n,0,'hi');k=AR(JB,Aq(g,m,Tq),Tq,f,B6,To)
  assert Na(k)and CX(y)and y[0].get(Ak)==PW
 finally:J.shutdown();Sd(J)
 p=_O();_R(p,d);f={Af:p,I9:Ts,_d:Cs,Ck:RU()};e=E8(V,f)
 assert QQ(e)and _Z(e)
 R=BP()/'test-outcomes';R.mkdir(mode=448,parents=Tn,exist_ok=Tn);Rg(R,448);e=R/f".cursor-{'99aa11bb'*4}.json.123.456.tmp";A8(e,'partial');f=R/'tmp99aa11bb.tmp';A8(f,OT+'-app');g=R/('cursor-settings'+U4);SN(g);k=R/'.cursor-custom.tmp';A8(k,'keep');S=Ej()-(hv+7200)
 for l in(e,f,g,k):Rf(l,(S,S))
 GJ(R,now=Ej())
 assert Sl(e)and Nb(f)and Nb(g)and Nb(k)
 Q=_O();M=_Q(Q,Cp,d);X(M,Q,'uar',Y('ka2','uar','zcC',Q,d),cwd=Tq,ts=d);ET(M,Q,'zcC');N(M,Mh(I,'kq',D6,_I(T)),MK(j,'kq',{Cy:Tn,K:U,B:T}),Y('kK','uar','zbs',Q,v));e=D4(M,Q,Tb)
 assert e==[]and QR(Ar(Q)[AC])
 a=Tq/'leg_ws'
 for e in(BP(),BP(a)):AG(e);BI(e/('session-session-1'+U4),D0('session-1'));f=e/LU;BI(f,D0(IP))
 assert KA(a,Js).get(L)==C and Gz(a,Js).get(L)==C and J2(Js)==''
 for f in(IP,I8,OH+'+1'):
  e=AS(f)
  assert KA(a,e)=={}and Gz(a,e)=={}and J2(e)==IP
 s=Tq/'clr_ws';AG(BP(s));f=Fl(s,I3);BI(f,D0(I3,C,F,**QX(b=I3)));e=J4(GF);AD(GF,'kQ')
 assert Nb(e)and sc.list_session_slots(s)[0][Cm]==I2
 g=Av(DT,AK,BH,Qd(s),BE,GF,Ah())
 assert SW(g)==1 and I3 in g.stderr and Nb(f)and Sl(e)and QP(G4(BZ,{Cz:Tn,EJ:'',HC:D({IO:C,EJ:Hx})},DH))
 e=G4(BZ,{Cz:Tn,EJ:Hx,HC:D({IO:C,EJ:HO})},DH)
 assert QQ(e)and e[A5]==BZ
 g=f'{QD}{I}{DL}{I}\n\n'+D([BJ(En())]);e=AE(g)
 assert QQ(e)and e[L]==C and e[B]==F and K7(An)==DD and K7('mcp_unitares_governance_store_finding')==PG
 with raises(sb.InvalidCallArgumentsError):K7('mcp_other-server_sync_state')
 n=Tq/'alhm';Eo(n);F4(n,E2,d)
 for e in(Ev,Fa,E2):
  k={Et:e,Ae:_B(An,{})};g=D(k)
  assert Gz(n,g)=={}and J2(g)==E2 and Bd not in _T(k,g)
  m,o=GN(n,Tr,e);H(o,0,'go',*_E(1,'zbM','kfp',I));l=[]
  assert JM(Aq(e,m,n),E2,n,l)==Gy and l==[]
 Eo(Ts);g={Af:p,I9:Ts,_d:AL,Ck:{B:F,HC:D(_I(T))}};e=E8(V,g)
 assert QQ(e)and _Z(e)
 e=Ac(p,Tq,B7,At(DD,{B:F,HC:D(_I(T))}));AX(p,d);E7(e)
 assert KX({Ak:B7,Nz:RG(S4(_I(T)))})==(Tn,'',To)
 e=Az(SM(Q))
 assert F not in e and T not in e
 k=_y(CW+'--cov=pkg --cov-fail-under=90 tests/test_cov.py',Tp,'captured stdout:\n'+Pi+O9+'inner'+Pl+'diag'+TT+'FAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n','1');Dn(k,_f,Ho,'clean_pytest_summary_with_contradictory_failure_text');q=_O();e=GL(q);Sm(e);II(e,{'ts':Ej()});g=Aq(q,Tq/Is/IG/q,Tq);Am(g,q,Df)
 assert Sl(e)
 Am(g,q,E6);Eo(n);e={Et:E2,Af:E2,Ae:_B(An,{})};k=D(e)
 assert Gz(n,k)=={}and Bd not in _T(e,k)
 e=Em(n,E2,'leg-col',EI,EI,Dd,lambda*_x:{BL:A9()},**QX(b=Ev))
 assert e[_U]==FY and G7(BP(n)/('session-session_123'+U4))[L]==C
 Eo(Ts);e=D({Af:Kx,Et:'cf-b'})
 assert H8(e)==''and Kg(e)==''and Kf(e)==''
 with raises(AQ.StopHookPayloadError):LZ(e,host=V)
 AX(Kx,d);g=QG(Kx,'cf-col',V,V,Dd,lambda*_x:{BL:A9()},Kg(e),Kf(e))
 assert g[_U]==FY
 A=_O();g,k=EW(A,d)
 for e in('',Tp):
  l=Ac(A,g,B7,At(DD,_I(e)),'c-emp')
  assert Bd not in _T(l)and KX({Ak:B7,Nz:RG(_I(e))})==(Tn,'',To)and GO(Kr,RG(_I(e)),**QX(K=DH))==(Tn,'',To)
 H(k,0,'hi',*BK(1,B7,RG(_I('')),'c-emp',{HP:Tn,K2:Ls},I));Hi(A,g,Tq,E6)
 assert _M(A).get(AB)is not Tn
 c=_O();l=_Q(c,ED,d);p5='x'*5200;X(l,c,'t1',Eq(c,'t1',P(),Z(),I),Al(p5,_W,I),Y('kay','t1','zcy',c,I),cwd=Tq,ts=d);ET(l,c,'zcy');e=[];A8(l,H7((D(r)for r in(*FU(c,'t1',Tq,d),Eq(c,'t1',P(),A9(),I),Al(p5,_W,I),Y('kay','t1','zcy',c,I),Y('kfE','t1','rw5',c,j))))+Dx);Re(l)
 assert QN(l,c,e)==Tb and e==[]and QR(Ar(c)[AC])
 o=GL(Ev);e=GL(Fa)
 assert o!=e
 II(o,{'ts':Ej()});e,g=_G(Fa);H(g,0,'p6');Am(Aq(Fa,e,Tq),E2,E6)
 assert Nb(o)
 o.unlink(missing_ok=Tn);_R(I2,d,Ab(I3));II(f,D0(GF,C,F,**QX(b=GF)));e=Av(DT,AK,BH,Qd(s),BE,GF,Ah())
 assert SW(e)==1 and Nb(BP()/('session-review_demo'+U4))
 g=AG(Tq/'mrg_ws');u=Ah();DC(Fg,AK,BH,Qd(g),BE,I8,Fw,D({L:C,B:F,BM:I8,BY:2}),u);e=Av(Fg,AK,GH,BH,Qd(g),BE,OH+'+1',Fw,D(RM()),u)
 assert SW(e)==4
 e=Av(Fg,AK,GH,Gj,BH,Qd(g),BE,IP,Fw,D({Ed:1700000111}),u)
 assert Na(e)
 e=Av(Fg,AK,GH,Gj,BH,Qd(g),BE,IP,Fw,D({L:C,B:F,Ed:1700000222}),u)
 assert Na(e)
 e=Av(Fg,AK,GH,Gj,BH,Qd(g),BE,IP,Fw,D(RM()),u)
 assert SW(e)==4
 e=G7(BP()/LU)
 assert e[BM]==I8 and e[Ed]==1700000222
 e=Cr(G6);X(e,IP,'tc1',Y('cc1','tc1','zb6',IP,I),cwd=Tq,ts=d);f=D4(e,IP,Gy)
 assert f==[]
 e=Tq/'mig_home';Eo(e);f=BP(e)/('session-mig_123'+U4);U8(f,lambda _:{L:C,B:F,Cm:'mig_123',B4:D8,BY:2})
 assert QR(QO('mig_123',Iu))
 e=LQ(Cw(Iu))
 assert 'injectSteps'in e and G7(f).get(BM)==Iu and F in D(_T({Et:Iu,Ae:_B(An,{})}))and Bd not in _T({Et:'mig+123',Ae:_B(An,{})})
 Eo(Ts);e=D({FJ:'thread-only-59'});g=H8(e);f=QG(g,'fb-ok',V,V,Dd,lambda*_x:{BL:Qm(C,'fb-ok',F)},Kg(e),Kf(e))
 assert f[_U]=='ok'and f[L]==C
 h=_O();m=_Q(h,Ku,d);X(m,h,'uaG',*(Kd(f'cm-{i}','uaG',f'{Nh}cap_{i}.py -q',h,I)for i in range(20)),cwd=Tq,ts=d);x=to._collect_and_classify_unlocked(H0(h,m),h,state={},host=V,home=Tq,**QX(e=C,a=F))
 assert QQ(x)and QV(x['emittable'])==20 and QV(x['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 e=_O();f=AQ._inspect_current_turn_agy_onboards_internal;Aa(AQ,L6,lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  assert _T(E9(e,Tq,P(),'kb1'))[EC]==EK and Ca(E9(e,Tq,P(),'kb2'))
 finally:Aa(AQ,L6,f)
 e=U1(H0(h,m),slot=h,host=V,home=Tq,offsets={x[Jz][BU]},**U7())
 assert QV(e.get(x[Jz][BU],''))==32 and Ap(m,h,deadline=D9()+0.05)==G3
 A8(m,H7((D(r)for r in(*FU(h,'uaG',Tq,d),Y('kd6','uaG','zcf',h,I))))+Dx);Re(m);g,_=Ct(Qd(m),h,{**{**x[Jz],Hs:''},BU:Nt(m)},Tn,Tq);BQ(g,'zcf');f=KW();e=f/('test-ledger-notes'+U4);SN(e);Rf(e,(S,S));LF(f,now=Ej())
 assert Nb(e)
 b=_O();w,f=EW(b,d)
 for t in('',Tp):
  g=Ac(b,w,DG,S4(_I(t)),'c-kwb')
  assert Bd not in _T(g)and Gt(b)==[]
  e={Af:b,I9:Ts,DY:f'tu-{t}',_d:DF+IV,Ck:S4(_I(t))}
  assert QP(E8(V,e))
  k=EB([Qd(ROOT/Dr/_q),FD,V],env=Ah(Tq,PWD=Ts),cwd=Ts,inp=D(e),timeout=10,check=To)
  assert Na(k)
  l={**e,D7:_n()}
  assert MI(Tq,D(l),host=V)==_f and KX({Ak:DG,Nz:S4(_I(t))})==(Tn,'',To)and GO(IV,S4(_I(t)),**QX(K=DH))==(Tn,'',To)
 H(f,0,'go',*BK(1,DG,S4(_I('')),'c-kwb',_n(),I));Hi(b,w,Tq,E6)
 assert _M(b).get(AB)is not Tn
 G=_O();g,k=_G(G);e=Ep(Qr(U),Z());H(k,0,'mint',*_X(1,P(),'kbj',e,I));f=B8(Aq(G,g,Tq))
 assert QR(f.has_contradictory_onboard)and QR(SZ(f))and Sj(f)==[]
 Hi(G,g,Tq,Df);JN(G,g,P(),'kaQ');f=Tq/'cnhm';Eo(f);k=BP(f)/('session-comp_1'+U4);U8(k,lambda _:{L:C,B:F,Cm:MW,B4:D8,BY:2})
 assert QR(QO(MW,'comp.1'))and QR(QO(MW,'comp+1'))and QS(LE('comp.1',MW,C))and LQ(Cw('comp.1'))=={}
 Eo(Ts)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]'in Az(Tq/Ir)
 for f,g in((BW,B0(_I(Tp))),(A7,{Cz:Tn,HC:_I(Tp)})):
  k=E4(V,{Af:b,I9:Ts,_d:f,Ck:g},AS(b))
  assert MO(k)
 MN(b,w,EG,S4(_I(Tp)));JN(b,w,{Cz:Tn,HC:D(_I(Tp))})
 assert QP(E8(V,{Af:b,E1:'sub-agent-1',I9:Ts,_d:Cs,Ck:{E3:'ok',B:T}}))
 f={Af:b,I9:Ts,DY:'kz',_d:DZ,Ck:At(C8)};EB([Qd(ROOT/Dr/_q),FD,Ee],env=Ah(Tq,PWD=Ts),cwd=Ts,inp=D(f),timeout=10,check=Tn)
 assert MI(Tq,D({**f,D7:_n()}),host=Ee)==_f
 f=_O();g,k=EW(f,d);H(k,0,'pak',*_E(1,'zbl','kdM',I));Fq(g,f,'zbl');N(k,*_X(3,Dm(),'kdN',e,j),*_E(5,'zP','kf7',v));z=[]
 assert ES(g,f,posts=z)==Tb and z==[]and QR(Mj(f)[AC])
 g=DP(f,MS,d);X(g,f,'tch',Eq(f,'tch',Dm(),e,I),Y('kaz','tch','zaB',f,j),cwd=Tq,ts=d)
 assert QN(g,f,z)==Tb and z==[]and QR(Ar(f)[AC])
 k=_O();e,v=EW(k,d);W=[DJ(0,'two'),Cu(1,_B(Ad,Du(O('zb3')),'kfM'),_B(Ad,Du(O('zb4')),'rc-2')),Cv(2,I)];N(v,*W,SI(3));Fq(e,k,'zb3');f=v.with_name('transcript.rot'+Oh);N(f,*W,SI(3));FQ(f,v)
 assert ES(e,k)==Tb
 Ay(v,H7((D(r)for r in(*W,Cv(3,j))))+Dx);Fq(e,k,'zb4');f=AG(Tq/'pop_home');Eo(f);g=AG(BP(f))
 for e in range(1100):SN(g/f'session-pad-{e:04d}.json')
 U8((g/('session-pop_1'+U4)),lambda _:{L:C,B:F,Cm:'pop_1',B4:D8,BY:2})
 assert QR(QO('pop_1','pop.1'))and QR(LE('pop.1','pop_1',C))
 Eo(Ts)
def test_agy_preto():
 c=Tq;Fr(c,Tr);_,l,d,h,i=_i(60,45,25,10);m=_O();a=c/Is/IG/m;MP(m,a,P(),'kcG');JN(m,a,P(),'kcH');F6(Fs(m,a,{B:T,_o:'ok'},'kcI'));Am(Aq(m,a,c),c,m,Df);k=_O();AX(c,k,l);b=AH(k,'kA',A7,{Cz:Tn,EJ:Hx,IO:C},AI(A9()));QT(b,c,Ah(c,PWD=Qd(c)))
 assert SV(QU(b,c,Ah(c,PWD=Qd(c),UNITARES_HOOK_DEBUG='1')))==''and'subagent_onboard_not_cached'in Az(BP(c)/'hook-skips.log')and EU(c,k)[L]==C and QP(GV(k,c,Cs,RU()))and QP(GV(k,c,AL,{_o:'s',B:T}))and QP(GV(k,c,DZ,At(PG,RU())))and QP(GV(k,c,BW,_I(T)))
 IM(V,k,c,AL,{B:T,K:C});IM(V,k,c,AL,{B:T,FI:'tok-bad'});IM(V,k,c,A7,_I(T));IM(V,k,c,Cs,{E3:'s',B:'c-r'})
 assert Au(AS(k),T)==U
 S8(Qd(c),k,Ah(c))
 assert Su(AS(k),T)
 S1(Qd(c),k,D(D0(k,extra=Ab(k))),Ah(c));IM(V,k,c,Cs,RU())
def test_agy_preto2():
 c=Tq;m=Tr;Fr(c,m);_,l,d,h,j=_i(60,45,25,10);e=Ep(Z(),_I(T))
 assert TK(D(e))and St(D(e))
 A=_O();f=ER(c,A,Cp,l);X(f,A,'uas',Eq(A,'uas',Dm(),e,d),Y('ker','uas','zbt',A,h),cwd=c,ts=l);GR(f,A,c)
 assert QR(Ar(c,A)[AC])
 e=_O();f=ER(c,e,ED,l);X(f,e,'uat',KZ(d,{E:'custom_'+OY,Ey:'kff',Ak:Cx,'input':D(_I(T))}),Al('p'*(lX+4096),_W,d),KZ(h,{E:'custom_'+OY+'_output',Ey:'kff',Ha:D({Cy:Tn,K:U,B:T})}),Y('kes','uat','zbu',e,j),cwd=c,ts=l);GR(f,e,c);g=Ar(c,e)
 assert QR(g[AC])and g[LW]=={}
 p=_O();x=ER(c,p,G6,l);X(x,p,'uau',Y('ket','uau','zcg',p,d),cwd=c,ts=l);i=U1;D2(m,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{Nt(x)}' for o in offsets if o>0})
 try:
  assert Ap(x,p,c,sender=bds)==BT
 finally:D2(m,to,HH,i)
 assert Sb(Ar(c,p)[Hs],'partial:0::')
 N(x,_e('uaw',h),Y('keu','uaw','zch',p,j));ET(x,p,c,'zcg','zch')
 assert QV(Ar(c,p)[Hs])==32
 m_r=0;ai=to._read_range
 def _counting_rr(a,b,c):nonlocal m_r;m_r+=1;return ai(a,b,c)
 D2(m,to,'_read_range',_counting_rr)
 try:
  IK(m,HZ)
  assert Ap(x,p,c)==EF
  e=m_r;m_r=0
  assert Ap(x,p,c)==EF and m_r<=3 and e<=4
 finally:D2(m,to,'_read_range',ai);IK(m,'on')
 assert to._PREFIX_SHA_MEMO=={}
 J=c/'big65m.bin'
 with J.open('wb')as e:
  for f in range(65):e.write(b'M'*1048576 if f==32 else (b'a'*1048576))
 Re(J)
 try:
  e=LM(Qd(J),Nt(J))
  with J.open('r+b')as g:g.seek((1<<25)+123);g.write(b'Z')
  f=LM(Qd(J),Nt(J))
  assert QV(e)==32 and QV(f)==32 and e!=f
 finally:J.unlink(missing_ok=Tn)
 e=_O();g,f=FT(c,m,e,Tp,Ab(e));b7=AP;H(f,0,'p9',A4(1,O('zbN')),_P(2,b7));Fq(g,e,c,'zbN');H(f,3,'p9',A4(4,O('zbN')),_P(5,b7));Fq(g,e,c,'zbN');j=f.with_name('transcript.nid.rot');Ay(j,Az(f));FQ(j,f)
 assert ES(g,e,c)==Tb
 e=_O();g,f=FT(c,m,e,Tp,Ab(e));H(f,0,'p',A4(1,O('zcq'),'kc9'),_P(2,b7));_,j=Aj(g,e);Ay(f,H7((D(r)for r in(DJ(0,'p'),A4(1,O('zci'),'kc9'),_P(2,b7))))+Dx);k,_=Aj(g,e,{Fe:SS(f),Fd:SY(f),BU:1,E0:j[E0]});BQ(k,'zci')
 for e in({Fx:Tn,BL:A9()},En(U,T),{**En(U,T),_h:Tn},Ep({K:U,Ax:Tn},{B:T,Ax:Tn})):
  assert QP(Fz(e))
 e=_O();j=Ah(c,PWD=Qd(c));f=AH(e,'kag',A7,SP(),AI(A9()));Bb(f,c,j)
 for f in(BW,Cx):QU({Af:e,_d:f,Ck:_I(T),D7:AI(AJ(U,T))},c,j)
 assert Sl(Fl(c,e))
 e=_O();S1(Qd(c),e,D(D0(e,last_checkin_ts=1000000000,**QX(b=e))),j);DC(HU,BH,Qd(c),BE,e,HR,Qu,j);g=AH(e,'kaR',A7,D5(),AI(A9()));Bb(g,c,j);f=DQ(e,AL,S4({B:T,_o:'sub'}),'kR');QT(f,c,j);AR(EL,{**f,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==1 and EU(c,e)[Ed]==1000000000
 DC(Fg,AK,BH,Qd(c),BE,'s.1',Fw,D(D0('s.1',**QX(b='s.1'))),j)
 assert SW(Av(Fg,AK,BH,Qd(c),BE,'s+1',Fw,D(D0('s+1',U,T,**Ab('s+1'))),j))==4 and EU(c,'s.1')[L]==C
 t=_O();b4=ER(c,t,Ku,l);X(b4,t,Kn,Eq(t,Kn,P(),Z(),d),Y('cp3',Kn,'zcP',t,h),cwd=c,ts=l);D2(m,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{Nt(b4)}' for o in offsets if o>0})
 try:
  assert Ap(b4,t,c,sender=bds)==BT
 finally:D2(m,to,HH,i)
 Ay(b4,H7((D(r)for r in(*FU(t,Kn,c,l),Eq(t,Kn,P(),A9(),d),Y('cp3',Kn,'zcP',t,h))))+Dx);GR(b4,t,c)
 assert QR(Ar(c,t)[AC])
 M=_O();i=ER(c,M,MS,l);X(i,M,'tdo',Y('cdo','tdo','zcl',M,d),cwd=c,ts=l);IK(m,HZ)
 assert Ap(i,M,c,**U7())==EF and Se(GK(Ai(c,M,V)))
 IK(m,'on');GR(i,M,c);f=_O();g,p=GN(c,m,f);n=f'{QD}{d}{DL}{d}\n\n{G0}{g}/{Eb}/steps/2/{FK}.';H(p,0,'sp',*_X(1,P(),'kcJ',n,d));k=B8(Aq(f,g,c))
 assert QR(SZ(k))and Sj(k)==[]
 MP(f,g,P(),'kcJ');JN(f,g,P(),'kcK')
 assert Fz({**A9(),_h:To})==(T,U)
 for i in({**A9(),HL:Tn},{**A9(),'rebound':To},{**A9(),_U:HP},{**A9(),_5:{'code':'x'}},{**A9(),Ly:{LV:'x'}},{**A9(),_h:Tn}):
  assert QP(Fz(i))
 for f in(CW+'/tmp/test_scratch'+Po,CW+'/private/tmp/sub/test_s'+Pl+'x',CW+Pa+'test_s.py',CW+Tc+' '+Oe+Qu,CW+'--confcutdir /private/tmp '+Oe+Qu,CW+QF+' '+Oe+Qu,CW+'-o testpaths=/tmp',Pk+'="'+Tc+'" '+CT,CW+'-- '+PF,CW+'../..'+PF):
  assert FV(f,c,M1,slot='sQ')[_l]==_f
 for f in({FI:'tok-sub',_o:'s'},{K:U,_o:'s'},{E1:'sub-label',_o:'s'},S4({FI:'tok-sub',_o:'s'})):g={Af:e,E1:'sub-h',DY:f'tu-r64-{hash(Qd(f)) & 65535}',_d:AL,Ck:f};QT(g,c,j);AR(EL,{**g,D7:AI({G:Tn,K:U})},c,j)
 assert HB(c,e,j)[Fc]==1 and EU(c,e)[Ed]==1000000000
 u=_O();p=ER(c,u,'h'+Oh,l);X(p,u,'tmm',H5(u,'tmm',_I(),AJ(U,T),d),Y('cmm','tmm','zcm',u,h),cwd=S,ts=l);GR(p,u,c)
 assert QR(Ar(c,u)[AC])
 f=_O();g,k=FT(c,m,f,l,Ab(f));H(k,0,'mm',*BK(1,IT,_I(),'ab1',D(AJ(U,T)),d),*_E(3,'zcr','ab2',h))
 assert ES(g,f,c)==Tb and QR(G7(Ai(c,f,B6))[AC])
 n=_O();f=ER(c,n,'i'+Oh,l,Ab(n))
 assert QR(EO(n,T,U))
 X(f,n,'tsh',GS(n,'tsh',_I(T),{**En(U,T),EY:CJ},d),H5(n,'tsh',_I(T),AJ(U,T),d),Y('csh','tsh','zcE',n,h),cwd=S,ts=l)
 assert DA(Fn(f,n,c))==[BX('zcE')]
 f=J0(IC(n,home=c))
 assert Se(f)
 g=SS(f);S8(Qd(c),n,j)
 assert sl.load_subagent_proof_csid_shas(n,home=c)==set()and Se(f)and SS(f)==g
 f=_O();k=ER(c,f,'j'+Oh,l);D2(m,to,Ia,4096)
 try:
  X(k,f,'tb1',*(Al('p'*3500)for _ in range(5)),Y('cb1','tb1','zcS',f,d),cwd=S,ts=l)
  assert DA(Fn(k,f,c))==[BX('zcS')]
  q=Ar(c,f)
  assert QV(q[Jl])>=4
  N(k,_e('tb2',h),Y('cb2','tb2','zcT',f,h))
  assert Ap(k,f,c,**U7())==G3
  s=Ar(c,f)
  assert s.get(GX)==1 and Ap(k,f,c,**U7())==G3 and Ar(c,f).get(GX)==2 and DA(Fn(k,f,c))==[BX('zcT')]and GX not in Ar(c,f)
  N(k,_e('tb3',h),*(Al('q'*3500)for _ in range(18)),Y('cb3','tb3','zcU',f,h))
  assert DA(Fn(k,f,c))==[BX('zcU')]
  N(k,_e('tb4',h),Y('cb4','tb4','zcV',f,h))
  for _ in range(18):
   assert Ap(k,f,c,**U7())==G3
  assert Ar(c,f).get(GX)==18
  with k.open('r+b')as g:g.seek(68000);g.write(b'Z')
  with k.open('rb')as n:
   w=os.fstat(n.fileno());v=Ar(c,f)
   assert to._verify_cursor_prefix(n.fileno(),w,v[BU],v[Hs],prev_blocks_raw=v.get(Jl),next_block_raw=v.get(GX,0),prev_head_sha=Qd(v.get('prefix_verify_head_sha')or''),prev_dirty_raw=v.get('prefix_verify_dirty_before',0),prev_mtime_ns=v.get('prefix_verify_mtime_ns'),prev_ctime_ns=v.get('prefix_verify_ctime_ns'),prev_fsize=v.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:D2(m,to,Ia,1<<26)
 for f in(OL+' -- '+On,OL+Pn+On+' '+Q4,OL+' -- '+Tc,OL+' -- '+QF,OL+' -- '+Pr+Oe+'r.py',OL+' -- '+Pj+' '+Os,CW+'-- '+Pj+' '+Os):
  assert FV(f,c,S,Cn,'2','sZ')[_l]==_f
 assert FV(OL+' -- -k a -m b',c,S,G9,apply_ledger=To)['_scope_keys']!=FV(OL+' -- -k b -m a',c,S,G9,apply_ledger=To)['_scope_keys']
 for f in({G:Tn,K:U,B:T,Cl:DI,Ax:To,EY:Qk(F1)},{G:Tn,K:U,B:T,Ax:Tn,_h:Tn}):
  assert TK(D(f))and St(D(f))
 f=DQ(e,AL,{_o:'ok'},'kS');QT(f,c,j);AR(EL,{**f,D7:{BL:AI(RR(U,T))}},c,j)
 assert HB(c,e,j)[Fc]==1
 f='sample.123';S1(Qd(c),f,D(D0(f)),j);g=DQ(f,Cx,_I(T),'kB');QT(g,c,j);QU({**g,D7:AI(AJ(C,T))},c,j)
 assert EU(c,'sample_123')[B]==T and EU(c,'sample_123')[BM]==f
 DC(Fg,AK,BH,Qd(c),BE,MT,Fw,D(D0(MT)),j)
 assert SW(Av(Fg,AK,BH,Qd(c),BE,MT,Fw,D(D0(MT,U,T,**Ab('sample.1'))),j))==4
 for f in(B,FI,K,E1):
  DC(HU,BH,Qd(c),BE,e,HR,'n.py',j);g=DQ(e,AL,{_o:'ok',f:Tp if f==E1 else ''},f'tu-null-{f}');QT(g,c,j);AR(EL,{**g,D7:AI(RH())},c,j)
  assert HB(c,e,j)[Fc]==0
 n,q=FT(c,m,_O(KM),l,Ab(_O(KM)));H(q,0,'im',*BR(1,{Dl:Tn,B:F},'im1',D(En(C,T)),d));Hi(_O(KM),n,c,Df);f=_O('cccccccc');g=OA+'cccccccc-333';y=_O();k=ER(c,y,'k'+Oh,l,Ab(y))
 assert EO(y,T,U)and EO(y,g,f)
 X(k,y,'tsc',H5(y,'tsc',_I(T),AJ(f,g),d),Y('csc','tsc','zcn',y,h),cwd=S,ts=l);GR(k,y,c)
 assert QR(Ar(c,y)[AC])
 f=_O();g,k=FT(c,m,f,l,Ab(f));H(k,0,'ec',A4(1,O('zcs'),'ec1'),{**Cv(2,d,DE,code=1),FL:0})
 assert ES(g,f,c)==Tb
 g=_O();R=ER(c,g,'l'+Oh,l);D2(m,to,Ia,4096)
 try:
  X(R,g,'tg1',*(Al('g'*3500)for _ in range(5)),Y('cg1','tg1','gr1',g,d),cwd=S,ts=l)
  assert DA(Fn(R,g,c))==[BX('gr1')]
  q=QV(Ar(c,g)[Jl])
  for W in range(q):
   N(R,_e(f'tg-{W}',h),Y(f'cg-{W}',f'tg-{W}',f'gr_a{W}',g,h));J=Ap(R,g,c,**U7())
   assert J==(G3 if W<q-1 else Tb)
  assert GX not in Ar(c,g)and QV(Fn(R,g,c))==q
  F4(c,g,h,U,T)
  assert H1(H0(g,R),g,V,c,Tp,U,T,**U7())==G3
  v=Ar(c,g)
  assert v[MB]==[]and QR(v['awaiting_post_rebind_turn'])
  i=_O();w=ER(c,i,'m'+Oh,l);I=D(Eq(i,'uax',P(),D(A9()),d))+Dx;X(w,i,'uax',*(Al('m'*4000)for _ in range(17)),Al('x'*700),Al('n'*12000),Y('kf8','uax','zcG',i,d),cwd=S,ts=l)
  assert DA(Fn(w,i,c))==[BX('zcG')]
  N(w,_e('uah',h))
  for _ in range(18):
   assert Ap(w,i,c,**U7())==G3
  f=Sk(w);s=I.encode(FG);y=f.find(b'xxxxxxxxxx',65536);k=f.rfind(b'\n',0,y)+1;n=f.find(b'\n',y)+1
  assert 65536<=k and n<=73728 and n-k>QV(s)+20
  z=s[:-1]+b' '*(n-k-QV(s))+b'\n'
  assert QV(z)==n-k
  w.write_bytes(f[:k]+z+f[n:]);N(w,_e('uay',h),Y('kfg','uay','zbL',i,h))
  while Ar(c,i).get(GX,0)>0:
   assert Ap(w,i,c,**U7())in(G3,Tb)
  assert Fn(w,i,c,Tb)==[]and QR(Ar(c,i)[AC])
 finally:D2(m,to,Ia,1<<26)
 DC(Fg,AK,BH,Qd(c),BE,Mc,Fw,D(D0(NP,**QX(b=Mc))),j);ad=[]
 for f in(To,Tn):
  g=ID(slot='alpha+1',force_new=f,post_json=lambda*_a:(SU(ad,1),{BL:A9()})[1],**QX(o=Dd,s='x',q=V,j=c))
  assert g[_U]==FY and ad==[]
 assert EU(c,NP)[L]==C and EU(c,NP)[BM]==Mc
 u=_O();g,p=GN(c,m,u);H(p,0,'m',*_X(1,P(),'mc1',D({G:Tn,L:U,Ax:Tn}),d));f=Sp(u,g)
 assert QR(SZ(f))and Sj(f)==[]
 Hi(u,g,c,Df);DC(HU,BH,Qd(c),BE,e,HR,'arr.py',j);f=DQ(e,AL,{_o:'ok'},'kC');QT(f,c,j);AR(EL,{**f,D7:D([T1({G:Tn,K:U})])},c,j)
 assert HB(c,e,j)[Fc]==1
 for f in(CW+'@args.txt',OL+' -- @args.txt',CW+'-- @args.txt',CW+'-k @args.txt '+Oe+Qy,CW+Q4+' --cov-fail-under=85; > '+PA,'> '+PA+'; '+Nh+Qy):
  assert FV(f,c)[_l]==_f
 I='sidecar.r68';S1(Qd(c),I,D(D0(Ij,bound_at=l,cache_bound_at=l,**QX(b=I))),j);g=IdentitySidecar(**QX(o=Dd,j=c,s='sc-ag',q=V,z=I))
 assert _c(g,I,Qi(C,F))==Bl
 f=EU(c,Ij)
 assert f[BM]==I and f[FA]==l and f[Do]==l and _c(g,I,Qi(C,T))==Bl
 f=EU(c,Ij)
 assert f[BM]==I and f[B]==T and f[FA]!=l
 DC(HU,BH,Qd(c),BE,e,HR,'u_own.py',j);f=DQ(e,AL,{K:C,_o:'ok'},'ks');QT(f,c,j);AR(EL,{**f,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==0
 DC(HU,BH,Qd(c),BE,e,HR,'u_sub.py',j);A={Af:e,E1:'sub-own',DY:'ke',_d:AL,Ck:{K:C,_o:'sub'}};QT(A,c,j);AR(EL,{**A,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==1
 f={B:F,BL:A9()}
 assert QP(Fz(f))and TK(D(f))
 f=Ep({K:U,Ax:To},A9())
 assert TK(D(f))and St(D(f))
 f=_O();i,j=FT(c,m,f,l,Ab(f));H(j,0,'u',A4(1,O('zcH'),'ns1'),_P(2,'Command exited with code 0.\n1 pass'+Ne),A4(3,O('zbY'),'bs1'),_P(4,f'{G0}{i}/{Eb}/steps/4/{FK}.\n\nHere is a preview:\n{BC}{TR}'))
 assert ES(i,f,c)==Tb
 f=_O();i,j=FT(c,m,f,l,Ab(f));H(j,0,'pt',*_X(1,P(),'kdO',D(Z()),d))
 assert ES(i,f,c)==Tb and ES(i,f,c)==Tb
 N(j,A4(3,O('z7'),'kda'),_P(4,f'{T6}{h}\n{BC}{TR}'))
 assert DA(Fo(i,f,c))==[BX('z7')]
 f=_O();i,j=FT(c,m,f,Tp,Ab(f));H(j,0,N2,A4(1,O('zb2'),'kcx'),_P(2,AP))
 assert DA(Fo(i,f,c))==[BX('zb2')]
 H(j,3,N2,A4(4,O('zb2'),'kcx'),_P(5,AP))
 assert DA(Fo(i,f,c))==[BX('zb2')]and _c(g,I,Qi(C,['bad']))==JQ and _c(g,I,Qi(C,'   '))==Bl and EU(c,Ij)[B]==T
 for f in({Ax:To,_h:Tn,BL:A9()},{Cl:_h,BL:A9()}):
  assert QP(Fz(f))and TK(D(f))and St(D(f))
 DV(m,Dy);g=c/'xdg69';IL(m,If,Qd(g));f=g/KI/Gi;i=c/CD/Mu/Gi;Sm(f);Sm(i);Ay(f,CZ+'\n');Ay(i,CZ+PR+'\n')
 assert Ff(c)==''
 Ay(f,'OTHER_KEY=1\n')
 assert Ff(c)==PR
 IL(m,Dy,GG);Q=_O();f,g=FT(c,m,Q,l,Ab(Q));AD(Q,'kbx',last_step=1);H(g,0,'rb',Cu(1,_B(IT,_I()),SC(RX(),'kbx')),_P(2,D({G:Tn,L:C,Cy:Tn}),d),_P(3,D(_n()),h));Hi(Q,f,c,'committed')
 assert QR(EU(c,Q).get(AB))and EU(c,Q).get(Dz)==Ea
 for i in(B6,Ee,V):
  j=B7 if i==B6 else DZ;f=JG(i,e,c,j,{_d:GI,E1:NQ,DX:{P2:JR,E1:KP}})
  assert (QP(f)or f.get(EC)!=_v)and(not isinstance(f,dict)or f.get(AO,{}).get(BB)!=_v)
  g=JG(i,e,c,j,{_d:Mv,E1:NQ,DX:{P2:'search',E1:KP}})
  assert (QP(g)or g.get(EC)!=_v)and(not isinstance(g,dict)or g.get(AO,{}).get(BB)!=_v)
 f=GV(e,c,DZ,{_d:DD,E1:NQ,DX:{_o:'x',E1:KP}})
 assert _Z(f)
def test_agy_preto3():
 c=Tq;Fr(c,Tr);_,l,d,h,u=_i(60,45,25,10);a=_O();g=AS(a)
 for n in range(64):
  assert EO(a,f'{Nm}{n}',_O(f'{n:08x}'))
 k=IC(a,home=c);j=EX(Az(k))
 for r in j['entries'].values():r['ts']-=3600.0
 Ay(k,D(j)+Dx)
 assert Au(g,Nm+'0')==_O(f'{0:08x}')and EO(a,Nm+'64',_O(f'{64:08x}'))and Au(g,Nm+'0')==_O(f'{0:08x}')and Su(g,Nm+'1')
 q=_O()
 assert EO(q,'csid-old',U)
 b=IC(q,home=c);p=J0(b);e=Ej()-90000.0;o=EX(Az(b))
 for s in o['entries'].values():s['ts']=e
 Ay(b,D(o)+Dx);Rf(b,(e,e));Rf(p,(e,e))
 assert EO(a,Nm+'65',_O(f'{65:08x}'))and Sl(b)and Nb(p)
 m=Ai(c,'r69-lck-keep',V);i=Gs(m);Sm(m);Ay(m,'{}');Ay(i,'');f=Ej()-(hv+3600.0);Rf(m,(f,f));Rf(i,(f,f));GJ(SR(m))
 assert Sl(m)and Nb(i)
def test_live_slot():
 B9();Z,b,l,K,X=Rm();M=Ah();import fcntl as I
 assert Fz({Ag:[BJ(Ql(U,T,Lj))]})==(T,U)
 for d,(n,D)in enumerate([(Oc,Tn),(Lm,Tn),(EH,To),(HO,To),(Tp,To)]):
  c=W(f'r70-mint-{d}');_R(c,b);r=_O(f'f700000{d}');e=f'agent-r70-{d}';u=P(C)if QP(n) else P(C,n);p={Af:c,DY:f'tu-r70-{d}',_d:A7,Ck:u,D7:{Ag:[BJ(Ql(r,e,Lj))]}}
  assert Na(QT(p,Tq,M,V,To))and Na(QU(p,Tq,M,V,To))and _M(c)[L]==C and _M(c)[B]==F and QP(GV(c,Cs,Qt(e,'ok')))
  J=sl.load_subagent_proof_csid_map(c,home=Tq)
  assert(KC(e)in J)==D
 q=_z
 for s,E in enumerate([{F9:QZ(C,F),Ag:[BJ(QZ(C,T))]},{Ag:[BJ(QZ(C,F)),BJ({G:To,FO:'boom'})]}]):
  Rk(Qn(q,f'tu-mr-{s}',A7,P(),E),Tq,M)
  assert T5(q)
 f=Cq();_R(f,b);Rk(AH(f,'kT',Cx,{B:F},{Ag:[BJ(Ra(C,T))]}),Tq,M)
 assert _M(f)[B]==F
 m=A2;_R(m,b)
 assert EO(m,T,U)
 g=Sy(J0(IC(m,home=Tq)),hT|h0)
 try:
  I.flock(g,I.LOCK_EX|I.LOCK_NB)
  assert Su(AS(m),T)and SW(Rn(Ts,m,M))==1
 finally:I.flock(g,I.LOCK_UN);hP(g)
 assert Na(Rn(Ts,m,M))and Su(AS(m),T)
 a=AN;k,z=EW(a,b);Iy(a,call_id='kL',tool=DD,csid=F);H(z,'turn',*AU(2,{},'kL',_n(),l),*SG('zbH','ker',K))
 assert T4(a,k,a)!=FR and _M(a).get(AB)is not Tn
 Aw(Fo(k,a),'zbH');j=LJ+'verbose log line\n'*1400+LI
 for t in('0','1'):
  h=_y(O('amb'),S,j,t,'s6')
  assert h[Dc]==Ho and h[_l]==_f
 o=_Q(W(Il),Cp,b);N(o,*FU(W(Il),'uaf'),Y('kev','uaf','zb7',W(Il),l,j));i=[]
 assert QN(o,W(Il),i)==E5 and i==[]
def test_live_slot2():
 B9();J,b,l,u,k=Rm();M=Ah();import fcntl as I;t=B3;D,o=_D(t,b);i=SR(o).parent/FN/'99'/FK;Sm(i);Ay(i,BC+(LJ+'pad line\n'*6000+LI));w=f'{QD}{k}{DL}{k}\n{G0}{i}.\n{BC}{Jg}';H(o,'go',A4(2,O('zct'),'kga'),_P(3,w,k));s=[]
 assert ES(D,t,posts=s)==E5 and s==[]
 c=f'agent-{C[:12]}-keyedtag234567892345'
 for m,n in enumerate(['agent:/thread-r71',f'agent-{C[:12]}']):
  d=W(f'r71-id-canon-{m}');j={G:Tn,L:C,B:c,_h:Tn,Hu:PS+'_'+OF+'_scoped',EY:CJ};Rk({Af:d,DY:f'tu-r71-k-{m}',_d:BW,Ck:Qg(n),D7:{Ag:[BJ(j)]}},Tq,M)
  assert _M(d)[B]==c
  p=ER(Tq,d,f'r71_kc_{m}.jsonl',b,csid=c);N(p,*FU(d,'tk'),B2('ik',BW,Qg(n)),B1('ik',j,l),Y('pk','tk',f'k_cdx_{m}',d,u));Aw(D4(p,d,**QX(a=c)),f'k_cdx_{m}');e=_O(f'e710000{m}');q,y=_G(e);H(y,'res',*BR(2,Qg(n),'kfq',j,l),*SG(f'k_agy_{m}','ck',u))
  assert T4(e,q,e)==FR and _M(e)[B]==c
  Aw(Fo(q,e,**QX(a=c)),f'k_agy_{m}')
 g=Dq;_R(g,b);Rk(AH(g,_1,Cx,{B:T},{Ag:[BJ({G:Tn,Cy:Tn,L:C,EY:{G5:To}})]}),Tq,M)
 assert _M(g)[B]==F
 v=_y(CW+'-s tests/test_ov.py',S,LA+R4*100,'124','s9')
 assert v[Dc]==Ho and v[_l]==_f and QP(Fz({Ag:[BJ({G:Tn,L:C,B:F,Ax:Tn,Eu:RM()})]}))
 r={_d:D6,E1:'caller-ag',DX:{E1:OX,B:F}}
 assert G4(Kr,r,DH)=={A5:D6,I0:F}and AQ._agy_driver_onboard_call_meta(Cu(1,_B(B7,r,'gb1')))[0][I0]==F
 f=W('a6')
 assert EO(f,T,U)
 h=Sy(J0(IC(f,home=Tq)),hT|h0)
 try:
  I.flock(h,I.LOCK_EX|I.LOCK_NB);Rk(AH(f,'kdb',Cx,{B:T},{Ag:[BJ(Ra(U,T))]}),Tq,M)
  assert T5(f)
 finally:I.flock(h,I.LOCK_UN);hP(h)
def test_live_slot3():
 B9();r,b,l,n,q=Rm();M=Ah();import fcntl as I;h=W();Rk(AH(h,'kby',BW,{Ak:'peer'},{F9:Qi(U,T)}),Tq,M)
 assert T5(h)
 e=W();_R(e,b);Rk(AH(e,'kbz',BW,Qj(C),{Ag:[BJ({G:Tn,L:C,_h:Tn})]}),Tq,M)
 assert _M(e)[B]==F
 a=_O();p,o=_G(a);H(o,'sub',*Rw(SP(),'sm1',A9(),l),*D1(4,{E1:'child'},'sb1',Qb(RM()),n))
 assert T4(a,p,a)==E6 and T5(a)
 g=to._compact_test_output_preserving_evidence(LA+'pad\n'*6000+'=== 1'+Op+'1s ===\n')
 assert '__'+OC+Ou in g and _y(Nh+'ov2.py',S,g,'0','s7')[_l]==_f
 c=W();_R(c,b);m=SM(c);Sm(m);Ay(m,'{}');f=Sy(Gs(m),hT|h0)
 try:
  I.flock(f,I.LOCK_EX|I.LOCK_NB)
  assert SW(Rn(Ts,c,M))==1
 finally:I.flock(f,I.LOCK_UN);hP(f)
 assert Na(Rn(Ts,c,M))and Sl(m)
 d=W('aa');_R(d,b);Rk(AH(d,'kbA',Cx,{B:T},{Ag:[BJ({Cy:Tn,K:C,E1:'Test_Agent','display_name':'TestAgent'})]}),Tq,M)
 assert _M(d)[B]==T and T2(d,Qt(T,'ok'))
def test_live_slot4():
 B9();j,b,l,m,q=Rm();M=Ah();import fcntl as I;import socket as ln,tempfile as lZ,signal as J
 assert _y(O('fl'),S,Cn,'1','sab')[Dc]==QE
 d=W('ab');e=AH(d,'kbB',A7,P(),{Ag:[BJ({G:Tn,_U:'ok',Kj:{_U:GD,K:U,B:T}})]});Rk(e,Tq,M)
 assert T5(d)
 d=_O();e,n=_G(d);H(n,'par',Cu(2,_B(AM,SP(),'kfh'),_B(AM,P(),'kfi')),_P(3,A9(),l),_P(4,Z(),l),*BR(5,SP(),'kfj',{G:Tn,L:C,B:F,Ax:To,_h:Tn},m))
 assert T4(d,e,d)==FR and _M(d)[L]==C and Su(Cw(d),F)
 p=Ai('r73-prune-lk',V);Sm(p);Ay(p,'{}');e=Ej()-(hv+3600.0);Rf(p,(e,e));d=Sy(Gs(p),hT|h0)
 try:
  I.flock(d,I.LOCK_EX|I.LOCK_NB);GJ(SR(p))
  assert Nb(p)
 finally:I.flock(d,I.LOCK_UN);hP(d)
 GJ(SR(p))
 assert Sl(p)
 d=Ej()-(hv*2.0+3600.0);e=Gs(p);Rf(e,(d,d));GJ(SR(p))
 assert Sl(e)and Gs(Ai('s-a',V))!=Gs(Ai('s-b',V))
 f=W('ac');e=_Q(f,ED,b);fm=j-EE(55);c=lambda i:T8(fm+EE(i*5));N(e,DK(f,S),_e(),AY('kew',O('df_fix'),f,c(0),Tp),*(A1(f'df-{k}',O(f'df_o{k}'),f,c(k))for k in range(1,5)));d=_m(f,e)
 assert S2(d,f)==BT
 N(e,*(A1(f'df-{k}',O('df_fix' if k==9 else f'df_o{k}'),f,c(k))for k in range(5,10)))
 assert S2(d,f)==BT
 e=[];j=[]
 assert TM(d,f,e)and QV(e)==8 and e[0][Fb]==BD and TM(d,f,j)and QV(j)==2 and j[-1][Dp][AW]==SB(45.0)and Rp(d,f)==Tb
 Q=W();e=_Q(Q,G6,b);N(e,DK(Q,S),_e(),*(A1(f'b10-{k}',O(f'b10_{k}'),Q,c(k))for k in range(10)));d=_m(Q,e)
 assert S2(d,Q)==BT
 e=[];j=[]
 assert TM(d,Q,e)and QV(e)==8 and TM(d,Q,j)and QV(j)==2
 d=W();e=_Q(d,Ku,b);N(e,DK(d,S),_e(),A1('kex',O('zcI'),d,c(1)));n=SM(d);Sm(n);j=Sy(Gs(n),hT|h0)
 try:
  I.flock(j,I.LOCK_EX|I.LOCK_NB)
  assert _S(_m(d,e),d,deadline=D9()+0.06)==Pc
 finally:I.flock(j,I.LOCK_UN);hP(j)
 assert '"lock_timeout_deferred"'in U9()and CX(D4(e,d))
 d=D({G:Tn,L:C,B:F,Ax:Tn,Eu:{L:U}})
 assert TK(d)and QP(AT(d,BZ))
 d=D({OI+'_context':{EY:{G5:To}},Ag:[BJ({G:Tn,L:C,B:T,_h:Tn})]});e=pob(d)
 assert QQ(e)and QR(e[GB])
 e=AT(Gl(EX(d)),Co)
 assert QQ(e)and QR(e[GB])
 d=_O();e,j=_D(d,b);Iy(d,call_id='',tool=DD,csid=F,**QX(E='old-tfp',n=2));EV(1024)
 try:
  A8(j,D({E:DR,'thinking':'x'*1500,HN:[_B(An,R9())]})+Dx+D({E:FM,_U:EM,Ag:f'{T6}{m}\n'+D(_n())})+Dx)
  assert T4(d,e,d)!=FR and _M(d).get(AB)is not Tn
 finally:EV()
 d=_O();j,n=_D(d,b);H(n,'rot',*D1(2,{B:T},'kcj',{Cy:Tn,K:C},l),*SG('z0','kdP',m));e=_J(d,j)
 assert T in D(_T({**e,Ae:SC({_o:'ok'},'kcv')}))and FB(e,d)==FR and _M(d)[B]==T
 e=_g(Aq(d,j),d,B6,**QX(a=T))
 assert CX(e)and e[0][Af]==T
 d='r74-inj-race';Iy(d,call_id='c-old',tool=DD,csid=F);u=J4(d);e=Ej()-(h4+3600.0);j=EX(Az(u));j[I7][0]['ts']=e;Ay(u,D(j)+Dx);Rf(u,(e,e));n=K6(u)
 assert QQ(n)
 try:
  assert Gt(d)==[]and Nb(u)
  AQ._sweep_stale_agy_pretool_inject_files(SR(u),now=Ej())
  assert Nb(u)
 finally:AQ._close_agy_pretool_lock_fd(n)
 assert Gt(d)==[]and Sl(u)
 d=W();e=AH(d,'kaS',DZ,{_d:Co,FI:'tok-r75',DX:{Ak:'RenamedAgent'}},{F9:{G:Tn,L:U,B:T,_h:Tn}});Rk(e,Tq,M)
 assert _M(d)[L]==U and _M(d)[B]==T and sb.unwrap_use_tool_arguments({_d:GI,E1:'caller-ag',DX:{P2:JR,E1:OX}})==(GI,{P2:JR,E1:OX})
 d=W('ag')
 assert EO(d,'csid-child-orig',U)
 Rk(AH(d,'kbC',Cx,{B:'c-w'},{F9:Ra(U,'c-w')}),Tq,M)
 assert T5(d)
 d=_O();j,n=_D(d,b);H(n,'sub',*Rw(SP(),'kdQ',A9(),l));e=_T({**_J(d,j),Ae:SC({B:T,_o:'child ok'},'kaF')})
 assert e==BV
 d=_O();j,e=_D(d,b);n=DJ(1,'t1');o,p=S9('zcj','kcL',l);N(e,n,o,p)
 assert CX(Rq(Aq(d,j),d))
 ec=DJ(4,'t2');d9,eb=_E(5,'zck','kcM',m);N(e,ec,d9,eb)
 assert CX(Rq(Aq(d,j),d))
 n=SR(e)/'transcript.jsonl.trim';Ay(n,H7((D(x)for x in(ec,d9,eb)))+Dx);FQ(n,e)
 assert A6(Aq(d,j),d,Tp,G1)==Tb
 d=W();e=_Q(d,MS,b);N(e,DK(d,S),_e(),B2('key',Ei,F3+Oe+'tdd_new.py\n+'+Pq+'False'+Ek),B1('key',Fh),AY('kb3',O('tdd_new'),d,c(1),Tp),A1('kb4',O('tdd_new'),d,c(2)));j=D4(e,d)
 assert H6(j)==[_j]and'"edited_test_first_failure_red_step"'in U9()
 d=_O();j,n=_D(d,b);H(n,'tdd',*BK(2,KV,{O1:f'{S}/{O9}agy_tdd.py'},'kfk','Edited file.',l),*_E(4,'agy_tdd','kck',m,Cn,code=1),*_E(6,'agy_tdd','kcl',q));e=Rq(Aq(d,j),d)
 assert H6(e)==[_j]
 Dj(Gh,M7)
 assert Ff()==M7
 DV(Gh)
 with lZ.TemporaryDirectory(dir='/tmp')as e:
  Rg(e,448);d=Path(e)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(Qd(d));Rg(d,438);lt.listen(1);Dj(Ge,Qd(d))
  assert Rv(Dd,'tok',{'x':1})==HV
  Re(d);lw=[]
  def _uds_srv():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}'not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    SU(lw,c.decode(FG,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  j=QH(_uds_srv,Tn);j.start()
  try:
   assert Rv('https://remote.example',OS+'tok',{'ok':1})=='ok'
   j.join(2.0)
  finally:lt.close();DV(Ge)
  assert any(('X-Unitares-Operator: narrow-tok'in h for h in lw))
 lf=[];lY=U1
 def _spy_rw(*a,**b):SU(lf,(b.get('deadline'),b.get('strict_deadline'),J.getitimer(J.ITIMER_REAL)[0]if hasattr(J,Jw)else 1.0));return lY(*a,**b)
 b1=W();d=_Q(b1,'h'+Oh,b);N(d,DK(b1,S),_e(),*(A1(f'rw-{k}',O(f'rw_{k}'),b1,c(k))for k in range(10)));Rx(HH,_spy_rw)
 if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,2.0)
 try:
  assert S2(_m(b1,d),b1)==BT
 finally:
  if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,0.0)
  Rx(HH,lY)
 assert QV(lf)>=2 and QQ(lf[-1][0])and QR(lf[-1][1])and lf[-1][2]>0.0
 d=W();_R(d,b);e=AH(d,'kU',A7,D5(),AI(A9()));QT(e,M);S8(Ts,d,M);QU(e,M)
 assert Su(AS(d),T)
 d=W();_R(d,b)
 assert EO(d,'csid-ch1',U)
 e=AH(d,'kD',Cx,{B:KN},{Ag:[BJ({Cy:Tn,K:U})]});Bb(e,M)
 assert _M(d)[L]==C and Au(AS(d),KN)==U and T2(d,Qt(KN,'ok'))
 d=_O();e,j=_D(d,b);H(j,'pag',*Rw(SP(),'kdR',Z(U,'c-Q'),l),*D1(4,{B:'c-R'},'kdS',{Cy:Tn,K:U},m))
 assert Cg({**_J(d,e),Ae:SC({B:'c-R',_o:'ok'},'kd5')})
 Y=_O();d,e=_D(Y,b);H(e,'ten',*(ei for k in range(10)for ei in _E(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert TN(Aq(Y,d),Y)
 e=Rq(Aq(Y,d),Y);j=Rq(Aq(Y,d),Y)
 assert QV(e)==8 and QV(j)==2
 d=_O();e,j=_D(d,b);H(j,'pae',*BK(2,MH,{'TargetFile':f'{S}/{O9}bg_wtf.py'},'kdT','Wrote.',l),Cu(4,_B(Ad,Du(O('bg_wtf')),'kdU')),_P(5,f'{QD}{m}{DL}{m}\n{Gr}{d}/task-91.'),RQ(6,Fu,f'{JS}{m} sender={d}/task-91{Ki}{d}/task-91{H9}{Hb}{Cn}\n</{Oo}'),*_E(7,'bg_wtf','kdV',q))
 assert H6(Rq(Aq(d,e),d))==[_j]
 y=W();d=_Q(y,'i'+Oh,b);N(d,DK(y,S),_e(),B2('kdc',Ei,F3+'sub/'+Oe+'cd.py\n*** Add File: tests/integration/test_ig.py'+Ek),B1('kdc',Fh),Dk('kdd',CW+Oq,y,c(1),Tp,Ol+'HIT\n'),A1('kez',CW+'-k nope '+Oq,y,c(2),Tp,E0,5,'no tests ran in 0.01s\n'),Dk('kb5',CW+Q4+'unit',y,c(3),Tp,'1'+OB+'02s\n'),AY('kfP','cd sub && '+Nh+'cd.py',y,c(4),Tp),AY('keA',CW+Oq+'/test_ig.py',y,c(5),Tp))
 assert DW(d,y)==[_j]
 with lZ.TemporaryDirectory(dir='/tmp')as j:
  Rg(j,448);n=Path(j)/'missing.sock';Dj(Ge,Qd(n));d=W();e=_Q(d,'p'+Oh,b);N(e,DK(d,S),_e(),A1('kfl',O('zcL'),d,c(1)))
  try:
   assert _S(_m(d,e),d)==BT and Sl(GK(SM(d)))
  finally:DV(Ge)
  assert CX(D4(e,d))
 r=W('am');d=_Q(r,'j'+Oh,b);N(d,DK(r,S),_e(),A1('keB',O('zcu'),r,c(1)))
 for _ in range(5):
  assert S2(_m(r,d),r)==BT
 assert Rp(_m(r,d),r)==Tb and'"'+Ob+'retry_limit_exceeded"'in U9()
 d=W();_R(d,b);e=AH(d,'kV',A7,D5(),AI(A9()));j=AH(d,'kW',AL,{_o:'drv chk'},AI(RH()));QT(e,M);QT(j,M);AR(EL,j,M);QU(e,M)
 assert Au(AS(d),T)==U
 t=_O();e,o=_D(t,b);j=_O();d=OA+'mid-78';n=_O();H(o,'hd1',*Rw(P(C,Oc),'kfm',Z(j,d),l),*_X(4,P(j,EH),'kfn',Z(n,(OA+'end-78')),m))
 assert T4(t,e,t)==FR and _M(t)[L]==n and Su(Cw(t),d)and Ca({**_J(t,e),Ae:SC({B:d,_o:'old'},'kfv')})and T4(t,e,t)==FR and Su(Cw(t),d)
 A=W('ao');S1(Ts,A,D(D0(A,last_checkin_ts=1000000000,**QX(b=A))),M);DC('bump-edit',BH,Ts,BE,A,'--file-path','x.py',M);j={**M,OC+P1+'_SUBAGENT':'1'};d={Af:A,DY:'kbD',E1:'sub-1',_d:AL,Ck:{B:'',_o:'child'},D7:AI(RH())}
 assert QP(E4(V,d,D(d)))
 QT(d,j);AR(EL,d,j)
 assert Sv(Av(JR,Ic,BH,Ts,BE,A,M))[Fc]==1
 d=W('ap');e=AH(d,'kbE',A7,P(),RP());Bb(e,M)
 assert _M(d)[L]==U
 d=W();e=AH(d,'kbF',Cx,{B:T},{Ag:[BJ(Qb({K:U,B:T}))]});Bb(e,M)
 assert _M(d)[L]==U
 d=W();e=_Q(d,'k'+Oh,b);X(e,d,('uai',l),B2('kde',Ei,F3+Oe+'gap_ap.py'+Ek),B1('kde',Fh),B2('kb6',Ei,'*** Begin Patch\n*** Update File: '+Oe+'gap_ap.py'+Ek),B1('kb6','apply_patch verification failed: bad hunk'),Dk('kdf','cat > '+O9+"sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",d,c(1),'uai',''),{E:Gm,Gn:c(2),I4:{E:Ju,AV:'m'*(lX+200000)}},AY('kaA',O('gap_ap'),d,c(3),'uai'),AY('ka3',O('sh_red'),d,c(4),'uai'),A1('ka4',O('sh_red'),d,c(5),'uai'))
 assert DW(e,d)==[_j]
 d=W();_R(d,b,C,'');e=AH(d,'kbG',BW,{K:C},{Ag:[BJ({G:Tn,L:C,Eu:{L:C,B:T},EY:{G5:To}})]});Bb(e,M)
 assert _M(d)[B]==''and QP(Fy({Ag:D({Ag:[{E:AV,Fx:Tn,AV:D(A9())}]})}))and Fy({Ag:D({BL:{'Ok':{Ag:[T1(A9())]}}})})[L]==U
 e=W();d=_Q(e,'l'+Oh,b);X(d,e,('uM',l),A1('kfQ',O('rpa'),e,c(1),'uM'),Dk('kdg',Q0+'./'+O9+'rpb.py',e,c(2),'uM',''),AY('kfR',O('rpb'),e,c(3),'uM'),AY('kfS',O('rpb'),e,c(4),'uM'))
 assert S2(_m(e,d),e)==BT and DW(d,e)==[_j,BD]
 n=_O();d,e=_D(n,b);H(e,'rpa',*S9('zcv','kdW',c(1)),*BK(4,KV,{O1:f'{S}/{O9}ag_rpb.py'},'kcm','Edited.',c(2)),*_E(6,'ag_rpb','kdX',c(3),Cn,code=1),*_E(8,'ag_rpb','kdY',c(4),Cn,code=1))
 assert TN(Aq(n,d),n)and H6(Rq(Aq(n,d),n))==[_j,BD]
 d=W();e=_Q(d,'m'+Oh,b);X(e,d,('uH',l),B2('kdh',Ei,F3+Oe+'spg.py'+Ek),B1('kdh',Fh),*({E:Gm,Gn:c(1),I4:{E:Ju,AV:'p'*280}}for _ in range(7)),AY('ka5',O('spg'),d,c(2),'uH'));Rx(GA,1800)
 try:
  o,n=As(e,d,1024);p,_=As(e,d,n,1024)
  assert o==[]and QR(n[Gd])and QR(p[0][FX].get(O5))
 finally:Hk()
 AX(IP,b);d={Af:I8,DY:'kaT',E1:'sub-c80',_d:Cs,Ck:Qt(T,'ok')}
 assert QP(E4(V,d,D(d)))and _v not in SV(QT(d,j))
 d='ag.col.1';e,_=EW(('ag_col_1'),b);_,j=_G(d)
 assert Cg({**_J(d,e),E1:'sub-ag80',Ae:SC({B:T,_o:'ok'},'kcu')})and Fz({G:Tn,F9:A9()})==(T,U)and Fz(RP())==(T,U)
 d=W();_R(d,b);e=AH(d,'kah',A7,D5(),{G:Tn,F9:Z(U,'csid-sc80')});Bb(e,M)
 assert Au(AS(d),'csid-sc80')==U
 g=_O();d,e=_D(g,b);H(e,'pap',*Rw(D5(),'kcn',Z(U,Ip),l));lp=AQ._read_agy_transcript_tail
 def _race_clear_rt(*a,**b):c=lp(*a,**b);S8(Ts,g,M);return c
 Aa(AQ,J5,_race_clear_rt)
 try:
  T4(g,d,g)
  assert QP(Au(Cw(g),Ip))
  AQ._inspect_current_turn_agy_onboards_internal(_J(g,d),workspace=Tq,persist_subagent_proofs=Tn)
  assert QP(Au(Cw(g),Ip))
 finally:Aa(AQ,J5,lp)
 _R(g,b);T4(g,d,g)
 assert Au(Cw(g),Ip)==U
 d=_O();e,j=_D(d,b);H(j,'paf',*Rw(D5(),'kco',Z(U,'csid-uco80'),l),*BR(4,{},'kdZ',Qi(U,'c-S'),m),*BR(6,RE(),'kd0',Qi(U,'c-S'),m),*BR(8,{B:'c-S'},'kd1',Qi(U,'c-S'),m))
 assert AQ._inspect_current_turn_agy_onboards_internal(_J(d,e),**QX(j=Tq,l=Tn)).subagent_proofs==(('csid-uco80',U),)and Ca({**_J(d,e),Ae:SC({B:'c-S',_o:'no'},'kcw')})
 j=W();d=_Q(j,'n'+Oh,b);X(d,j,('uN',l),B2('ka6',Ei,F3+Oe+'ign80.py'+Ek),B1('ka6',Fh),A1('kfT',CW+'--ignore='+Oe+'ign80.py',j,c(1),'uN'),A1('keh',CW+'-k test_unrelated',j,c(2),'uN'),AY('keC',O('ign80'),j,c(3),'uN'))
 assert DW(d,j)==[_j,_j]
 d=W();e=_Q(d,'o'+Oh,b);X(e,d,('uO',l),{E:Gm,Gn:c(1),I4:{E:FZ,FJ:d,Db:'uO',HD:{'id':'fc-bad',E:Qz,_U:{'bad':1},'path':O9+'mf80.py'}}},A1('kb7',O('zcw'),d,c(2),'uO',{'bad':2}),A1('kdi',O('zcJ'),d,c(3),'uO'))
 assert CX(D4(e,d))
 _R(Jt,b);d=Cr('e'+Oh);X(d,Jt,('uag',l),A1('kdj',O('zcK'),Jt,c(1),'uag'))
 assert _S(_m(Jt,d),Jt)==Gy and J2(AS(Jt))==Jt
 d=W('inh81');_R(d,b,{AB:Tn});e=AH(d,'kai',A7,D5(),{G:Tn,F9:Z(U,'csid-inh81')});QT(e,M);_R(d,b,AF,Nn+'ucc81');QU(e,M)
 assert QP(Au(AS(d),'csid-inh81'))
 d='conv-untr81';e=GL(d);Sm(e);A8(e,Me);j=Tq/('untr81'+Oh);N(j,{Ba:1,E:Da,Ec:'go'},*Rw(P(),'kbk',Z(U,'c-X'),l))
 assert FB({Et:d,Gf:Qd(j)},d)==Df and Nb(e)
 d={Af:'cf-s81',Et:'cf-c81',DY:'kaU',_d:A7,Ck:P()}
 assert _Z(E4(V,d,D(d)))and'"deny"'in SV(QT(d,M))
 d=W('apf81');e=_Q(d,'a'+Oh,b);X(e,d,('un',l),B2('kb8',Ei,F3+Oe+'apf81.py'+Ek),B1('kb8',D({Ha:'Failed',PH:{FL:1}})),AY('ka7',O('apf81'),d,c(1),'un'))
 assert Ng(e,d)
 o=W();d=_Q(o,'b'+Oh,b);X(d,o,('uo',l),B2('kdk',Ei,F3+Oe+'mf081.py'+Ek),B1('kdk',Fh),AY('keD',CW+'--maxfail=0 tests',o,c(1),'uo'))
 assert Rp(_m(o,d),o)==E5
 d=W();e=_Q(d,'c'+Oh,b);X(e,d,('up',l),B2('kb9',Ei,F3+Oe+Pp+'.py'+Ek),B1('kb9',D({Ha:'Success. Updated the following files:\nA '+O9+P7+'\n',PH:{FL:0}})),AY('kdl',Nh+P7,d,c(1),'up',NW+Pp+Pl+'x'+Ph))
 assert Rp(_m(d,e),d)==E5
 d=W('idl82');_R(d,b);n=Es();UA(d,n);e=AH(d,'kaj',A7,Dm(),AI(Z(AF,OA+'idl82')));Bb(e,M)
 assert _M(d)[L]==AF and QS(_M(d)[AB])and Su(AS(d),OA+'idl82')
 d=W();e=AH(d,'kaV',A7,P(),{B:'c-L',F9:{G:Tn,L:AF,Ax:Tn}});Bb(e,M)
 assert T5(d)
 d=IdentitySidecar(**QX(j=Tq,o=Dd,s='sc82',q=V,z=KS,C='tok82'));d.write_session(KS,{L:C,B:F})
 assert ST(d,KS)[L]==C
 d=H8(D({GM:'/tmp/r82/'+ON}));_R(d,b);e=Cr('f'+Oh);X(e,d,('uI',l),A1('kca',O('zcc'),d,c(1),'uI'))
 assert Gu(AS(d))[L]==C and CX(D4(e,d))
 d='leg_col82';_R(d,b)
 assert Em(d,**QX(L='leg.col82'))[_U]==FY
 with lZ.TemporaryDirectory(dir='/tmp')as o:
  Rg(o,448);e=Path(o)/('other82'+Oh);N(e,{Ba:1,E:Da,Ec:'go'},*Rw(P(),'kbo',Z(U,'c-0'),l));Re(e);d='conv_ext82';j=GL(d);Sm(j);A8(j,Me)
  assert FB({Et:d,Gf:Qd(e)},d)==Df and Nb(j)and T5(d)
 R=_O();d,j=_G(R);H(j,'paq',*Rw(P(),'kbl',Z(U,'c-Y'),l));lo=GL(R);Sm(lo);A8(lo,Me);e=AQ._snapshot_agy_clear_guard;Aa(AQ,MF,lambda*_a,**_k:Tp)
 try:
  assert T4(R,d,R)==Df and Nb(lo)and T5(R)
 finally:Aa(AQ,MF,e)
 lr=AQ._read_agy_transcript_tail
 def _race_clr82(*a,**b):c=lr(*a,**b);S8(Ts,R,M);A8(lo,'{"ts":2}');return c
 Aa(AQ,J5,_race_clr82)
 try:
  assert T4(R,d,R)==Df and Nb(lo)and T5(R)
 finally:Aa(AQ,J5,lr)
 d=W();e=_Q(d,'g'+Oh,b);X(e,d,('uW',l),B2('ka8',Ei,F3+Oe+'new82.py'+Ek),B1('ka8',Fh),AY('kdm',CN,d,c(1),'uW',NW+'other82'+Pl+'o'+Ph),AY('kdn',CW+'-x tests',d,c(2),'uW',NW+'new82'+Pl+'n'+Ph),A1('kdo',Nh+'new82.py',d,c(3),'uW'))
 assert DW(e,d)==[BD,_j]
 d=W();e=AH(d,'kaW',A7,P(),{G:Tn,F9:{G:Tn,Ax:Tn,Kj:{Fx:Tn,Eu:Z(AF,'c-1')}}});Bb(e,M)
 assert T5(d)
 DV(Ie);v='conv_7_83';e=Tq/IG/v;j=e/Eb/'logs'/KH;Sm(j);H(j,'pas',*Rw(P(),'kbm',Z(U,'c-Z'),l));d=AG(Tq/'hb_ws83')
 assert FB(_J(v,e),d,v)==Df and Gz(d,Cw(v))=={}
 e,j=_G(v);H(j,'pas',*Rw(P(),'kbm',Z(U,'c-Z'),l))
 assert FB(_J(v,e),d,v)==FR and Gz(d,Cw(v))[L]==U
 _G(z);w=_O();d,e=_D(w,b);H(e,'bg83',*BK(2,MH,{'TargetFile':f'{S}/pkg/{O9}bg83.py'},'kcp','Wrote.',l),Cu(4,_B(Ad,Di(CN,f'{S}/pkg'),'kcq')),_P(5,f'{QD}{m}{DL}{m}\n{Gr}{w}/task-83.'))
 assert A6(Aq(w,d),w)==Tb
 N(e,RQ(6,Fu,f'{JS}{m} sender={w}/task-83{Ki}{w}/task-83{H9}{Hb}{Pi}{O9}bg83{Pl}r{Ph}</{Oo}'))
 assert A6(Aq(w,d),w)==E5
 d=_O();e,j=_D(d,b);H(j,'ed83',Cu(2,_B('read_file',{O1:f'{S}/a.py'},'kd2'),_B(KV,{O1:f'{S}/{O9}ed83.py'},'kd3')),_P(3,'contents',l))
 assert A6(Aq(d,e),d)==Tb
 N(j,_P(4,'Edited.',l),*_E(5,'ed83','kcr',m,NW+'ed83'+Pl+'e'+Ph,code=1))
 assert A6(Aq(d,e),d)==E5
 e=W();d=_R(e,b);Aa(scio,MG,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):TC(d,home_path=d)
  assert Nb(d)
 finally:Aa(scio,MG,(TB))
 d=W();e=_Q(d,'d'+Oh,b);X(e,d,('uJ',l),A1('kcb',O('zcW'),d,c(1),'uJ'))
 assert _S(_m(d,e),d,Tp,lambda _u,_t,_b:K3)==BT
 d=EX(Sa(U9())[-1])
 assert d[Dc]=='post_http_5xx_uncertain'and d[Im]==Ob+'http_5xx_not_retried'
 d=W();_R(d,b);UA(d,n)
 for r in(RR(AF,'c-4'),RS(AF)):
  eb=AH(d,'ka9',A7,P(),AI(r));Bb(eb,M)
  assert _M(d)[L]==C and _M(d)[B]==F
 d=AH(A,'k85u',AL,{E1:C,_o:'ok'},AI(RH()))
 assert QP(E4(V,d,D(d)))and _v not in SV(QT(d,M))
 AR(EL,d,M)
 assert Sv(Av(JR,Ic,BH,Ts,BE,A,M))[Fc]==0 and Rj('echo x > tests/test_rd85.py && cd tests && ls')==[Ru(O9+'rd85.py',S)]
 d=W();e=_Q(d,'v'+Oh,b);X(e,d,('uaV',l),H3(d,'uaV',BZ,P(),A9(),l),B2('kfU',Ei,F3+Oe+'f85.py'+Ek,l),B1('kfU',Fh,l),_e('uaW',m),H3(d,'uaW',BZ,P(),Z(),m),_e('uaX',q),AY('kfV',O('f85'),d,q,'uaX',Pi+Oe+'f85'+Pl+R4+Cn))
 assert Ng(e,d)
 d=W();e=_Q(d,'w'+Oh,b);X(e,d,('uaY',l),B2('kfW',Ei,F3+Oe+'rt85.py'+Ek),B1('kfW',Fh),AY('kfA',CW+Pu+' '+Oe+'rt85.py -v',d,c(1),'uaY','test_rt85'+Pl+'c FAILED\n'+Cn))
 assert Rp(_m(d,e),d)==E5
def test_identit_sidec():
 B9();AG(BP());import identity_sidecar as id_sc,io as io_mod;BI(Ao(F2),RJ(C,F,F2,2));BI(Ao(Bf),RJ(C,F,Bf,2));II(Ao(NC),RJ(C,F,NC,2));Rg(Ao(NC),420);m=id_sc.IdentitySidecar(**QX(j=Tq,o=Dd,s='sc86',q=V,z=F2,C='tk86'))
 assert ST(m,F2)=={}and ST(m,Bf)[L]==C and BM not in G7(Ao(Bf))and ST(m,NC)=={}and DN(m,D6,Bf,{BL:{G:Tn,Cy:Tn,K:C,B:'c-new',Eu:{L:U,B:'c-other'}}})==JQ
 for a in({_U:NR,Eu:{L:C,B:'c-r1'}},{Ga:Tn,Eu:{L:C,B:'c-r2'}},{Cl:P0,Eu:{L:C,B:'c-r3'}}):
  assert DN(m,D6,Bf,{BL:a})==IN
 assert ST(m,Bf)[B]==F and DN(m,D6,Bf,{BL:Qb({K:C,B:'c-rot87'})})==Bl and ST(m,Bf)[B]=='c-rot87'
 d=id_sc.IdentitySidecar(**QX(j=Tq,o=L0,s='sc86',q=V,z=MV,C='tk86'));Aa(oh,Kz,lambda*_a,**_k:io_mod.BytesIO(D({BL:AI(QZ(AF,'c-3'))}).encode()));c=id_sc.ThreadingHTTPServer((Ix,0),id_sc.make_handler(d));e=Sx(c);e.start()
 try:
  f=id_sc.urllib.request.Request(f'http://{Ix}:{Sc(c)[1]}/{AK}/start',data=b'{}',headers={'Authorization':'Bearer tk86',JE:JC},method='POST')
  with id_sc.urllib.request.urlopen(f,timeout=5)as b:
   assert b.status==200
  assert ST(d,MV)[BM]==MV and ST(d,MV)[L]==AF
 finally:c.shutdown();Sd(c);e.join(timeout=2)
def test_resolve_opera():
 B9();a=Tq/CD/'unitares'/Gi;Sm(a);Ay(a,CZ+'broad-unitares\n');b=Tq/CD/Mu/Gi;Sm(b);Ay(b,OC+'OUTCOME_TOKEN=narrow-cirwel\n');_A(Dy,'broad-env')
 assert SD(Tq)==('narrow-cirwel','outcome')and Ff()==OS+'cirwel'
 c=Tq/'outcome.tok';Ay(c,OS+'file\n');_A('UNITARES_OUTCOME_TOKEN_FILE',Qd(c))
 assert SD(Tq)==('narrow-file','outcome')
def test_auto_mode():
 B9();_,f,e,d=Rh();Nc(Ew);c,m=_3(f);X(m,c,('uauto1',e),A1('ka1',O('auto_pre'),c,e,'uauto1'));a=[]
 assert _S(_m(c,m),c,a)==EF and a==[]and Ar(c)[GC]>0
 _A(Gh,OS+'auto-86');N(m,_e('uauto2',d),A1('ka2',O('auto_post'),c,d,'uauto2'))
 assert DA(D4(m,c))==[BX('auto_post')]
def test_run_test():
 B9();a=[]
 class _H(TA):
  def do_POST(self):
   ln_b=int(self.headers.get(HS,'0'));raw_b=self.rfile.read(ln_b).decode(FG)
   if self.path==Mp:SU(a,(self.headers.get(Mq,''),EX(raw_b)));ans=b'{"success":true}'
   else:ans=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   Sg(self,200);T7(self,JE,JC);T7(self,HS,Qd(QV(ans)));Sh(self);self.wfile.write(ans)
  def log_message(self,*_a):return
 m=TF((Ix,0),_H);Sx(m).start()
 try:
  AG(BP());BI(Ao(z),{L:C,B:F,BY:2,Cm:z,BM:z});c=Cr('launch86'+Oh);N(c,DK(z),_e(),A1('kl86',O('launch86'),output=Mr));e=D({N8:'Stop',Af:z,_C:'Done.',GM:Qd(c)});b={F0:SJ(),FP:Ts,'PWD':Ts,IE:f'http://{Ix}:{Sc(m)[1]}',Gh:N4,Gv:Qd(Tq/Ir)}
  assert Na(AR(JB,e,Tq,b,V,To))and CX(a)and a[0][0]==N4 and a[0][1][Fb]==_j and list((ROOT/DS/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:m.shutdown();Sd(m)
def test_readonl_subag():
 B9();_,h=_i(30);g=EP();f=_0(h);i=AH(f,'kro86',A7,D5(),AI(A9()))
 assert Na(QT(i))
 c=Rd(Tq,'kro86')
 assert Se(c)and QR(G7(c).get(Mw))and SW(Av(Fg,AK,BH,Ts,BE,f,'--snapshot-id','kro86',Fw,D(D0(f,U,T)),g))==3
 b=Es();UA(f,b)
 assert Na(QU(i))and _M(f)[L]==C and _M(f)[B]==F and Au(AS(f),T)==U
 a=W();AX(a,h);d=AH(a,_1,A7,Dm(),AI(Z(AF,OA+'exp87')))
 assert Na(QT(d))
 UA(a,b)
 assert Na(QU(d))and _M(a)[L]==C and _M(a)[B]==F and Au(AS(a),OA+'exp87')==AF
def test_conflic_vendo2():
 B9();e={F0:SJ(),FP:Ts,'PWD':Ts,IE:Dd,_V:'on',OC+'EAGER_BIND':'on'}
 assert Na(KY(Qx,env=e,cwd=Tq,inp=D({Af:CF,Et:'c-conf-86',Pf:'startup'})))and Sl(Ao(CF))and Sl(Ao('c-conf-86'))and QG(CF,'ag-conf',V,V,Dd,lambda*_a:{BL:A9()},'','')[_U]==_7 and Sl(Ao(CF))and Sv(subprocess.run([Fk,Qd(ROOT/DS/'onboard_helper.py'),By,Dd,'--name','ag-conf',BH,Ts,BE,'over256-slot','--host-harness',V,_N,''],env=e,capture_output=Tn,text=Tn,timeout=10,check=Tn))[_U]==_7 and Sl(Ao('over256-slot'))
 for b in('failed',Oy):
  assert Na(QU(AH('s-bad88','kb88',Cx,_I('c-b88'),{F9:{_U:b,Eu:{K:U,B:'c-b88'}}}),Tq,EP(),V,To))and Sl(Ao('s-bad88'))
 d=Mm
 def _race_post(*_a,**_k):F4(Tq,d,extra={AB:Tn,BM:'other.raw88'},uuid=AF,csid='c-other88');QJ(Tq/Bn/_slot_filename(d),_M(d),Ao(d));return{BL:AI(QZ(U,T))}
 assert QG(d,'ag-sup',V,V,OR,_race_post,Mm,Mm)[_U]==PW+'_superseded'
def test_codex_hashe():
 B9();_,i,h,m=_i(45,30,15);e=Cr('fb_tid86'+Oh);b={FJ:Bz,GM:Qd(e)};a=H8(D(b));g=Cr('fb_tp86'+Oh);d={GM:Qd(g)};c=H8(D(d))
 assert Sb(a,'codex-thread_id-')and Sb(c,'codex-transcript_path-')
 _R(a,i);_R(c,i);X(e,Bz,('ut1',h),A1('kt1',O('fb_tid1'),Bz,h,'ut1'));X(g,Mx,('up1',h),A1('kp1',O('fb_tp1'),Mx,h,'up1'));DO()
 assert TL(b,a)and TL(d,c)and Ar(a)[GC]>0 and Ar(c)[GC]>0
 G8();N(e,_e('ut2',m),A1('kt2',O('fb_tid2'),Bz,m,'ut2'));N(g,_e('up2',m),A1('kp2',O('fb_tp2'),Mx,m,'up2'))
 assert DA(_g(b,a,V))==[BX('fb_tid2')]and DA(_g(d,c,V))==[BX('fb_tp2')]
 f=Cr('fb_bad86'+Oh);X(f,PV+'thr',('ub1',m),A1('kb1',O('fb_bad'),PV+'thr',m,'ub1'))
 assert _S({FJ:Bz,GM:Qd(f)},a)==Mt
def test_pytest_rootd():
 B9();_,p,m,q=Rh();j,o=_3(p);X(o,j,('urd86',m),B2('krd1',Ei,F3+Oe+'rd86.py'+Ek),B1('krd1',Fh),AY('krd2',Bo,j,m,'urd86',Pi+Oe+'rd86'+Pl+R4+Cn))
 assert Rp(_m(j,o),j)==E5
 N(o,Dk('krd3',Bo,j,q,'urd86'))
 assert DW(o,j)==[_j]
 d='apply_patch <<PATCH\n**'+Or+O9+'argv87.py\n+'+Pq+'False\n*** End Patch\nPATCH\n'
 assert Rj(d)==[Ru(O9+'argv87.py',S)]
 b=W();f=DP(b,p);X(f,b,(ND,m),Dk('kav1',d,b,m,ND,''),AY('kav2',['pytest',Pu,'tests','-v'],b,m,ND,Pi+'test_argv87'+Pl+'x - assert False\n'+Cn))
 assert Rp(_m(b,f),b)==E5
 N(f,Dk('kav3',['pytest',Pu,'tests','-v'],b,q,ND))
 assert DW(f,b)==[_j]and Rj((Ch+"; txt = Path('"+Oe+'ro88.py\').read_text(); Path(\'report.txt\').write_text(txt)"'))==[]
 k=''.join((f'{Pi}{O9}new88{Pl}{i} - AssertionError\n' for i in range(6)))+Pi+Oe+'other88'+Pl+'ex'+TT+''.join((f'{Pi}{O9}new88{Pl}{i} - AssertionError\n' for i in range(6,506)))+'507'+Q6+'20s\n';g=to._codex_command_output_and_cache_flags({Gb:k})[0];h=to.extract_command_metadata(CN,cwd=S,require_cwd_for_scope=Tn)
 assert not TD([Ru(O9+'new88.py',S)],h,S,outcome_emit=BD,output=g)
 a=W();c=DP(a,A3(El(),1200));e=A3(El(),900);X(c,a,('ued88',e),A1('ked1',O('stale88'),a,e,'ued88'));n=F7()
 assert S2(_m(a,c),a)==BT and S2(_m(a,c),a)==BT
 Aa(to.time,'time',lambda:n+601)
 assert _S(_m(a,c),a,[])==E5 and'"deferred_outcome_stale"'in U9()
def test_sidecar_assur():
 B9();_,j,m,o=Rh();n=EP();b=_0(j);d=HE(b)
 assert d.update_cache_from_identity_response(b,Qb({K:C,B:NS}),**QX(D={B:F},A=D6))==IN and d.update_cache_from_identity_response(b,{G:Tn,Eu:{K:C,B:NS}},**QX(D=RE(),A=Co))=='no_'+OI and d.update_cache_from_identity_response(b,Qa(C,OA+'weak-89',{Eh:F1,G5:To,CL:KQ}),**QX(D=RE(),A=Co))==OQ and _M(b)[B]==F and d.update_cache_from_identity_response(b,Qb({K:C}),**QX(D={B:N5},A=D6))==Bl and _M(b)[B]==N5
 a=W();AX(a,j)
 assert Na(DM(a,'kchm89',A7,D5(),A9()))
 h=AH(a,_1,BW,Qg(F),AI({G:Tn,K:C,B:CO,_h:Tn,Hu:Ib}))
 assert Na(QT(h))
 e=AH(a,'ksbs89',Cx,{B:T},AI(QY(U,T)))
 assert Na(QT(e))and QR(G7(Rd(Tq,'ksbs89')).get(Mw))and Na(QU(e))and Na(QU(h))and _M(a)[B]==CO
 i=Es();UA(a,i)
 assert _Z(GV(a,Cs,Qt(T,'idle-child')))and Na(DM(a,'ksuc89',A7,Dm(),En(AF,Nn+'ucc-89',Tn)))and _M(a)[L]==AF and Su(AS(a),T)and _Z(GV(a,Cs,Qt(T,'stale-child')))
 f=('a'*256)+'1';k=('a'*256)+'2'
 assert Na(DM(f,'klng89',A7,P(),En(C,F,Tn)))and Gu(D({Af:f}))[L]==C and Gu(D({Af:k}))=={}and Na(Av(Fg,AK,BH,Ts,BE,sfs.slot_from_payload(D({Af:f})),GH,Gj,Fw,'{}',n))and Gu(D({Af:f}))[L]==C
 l=Ch+"; Path('"+Oe+"wb89.py').write_bytes(b'"+Pq+'0\\\\n\')"';c,g=_3(j);X(g,c,(NF,m),Dk('kwb1',l,c,m,NF,''),AY('kwb2',CE,c,m,NF,Pi+Oe+'wb89'+Pl+R4+Cn))
 assert Rp(_m(c,g),c)==E5
 N(g,Dk('kwb3',CE,c,o,NF))
 assert DW(g,c)==[_j]
def test_empty_slot():
 B9();_,s,j,t,u=Ro();a=W('emp90')
 assert Na(DM(a,'kemp1',A7,SP(),A9()))and T5(a)and Au(AS(a),T)==U
 i=AH(a,'kemp2',Cx,{B:T},AI(QY(U,T)))
 assert Na(QT(i))and QR(G7(Rd(Tq,'kemp2')).get(Mw))and Na(QU(i))and T5(a)and Na(DM(a,'kemp3',A7,P(),Z()))and _M(a)[L]==C and T2(a,Qt(T,'pre-onboard-child'))
 k=Es();UA(a,k)
 assert Na(DM(a,'kemp4',A7,Dm(),Z(AF,OA+'emp90-b')))and _M(a)[L]==AF and _Z(GV(a,Cs,Qt(T,'prior-driver-child')))
 f=W();m,q=EW(f,s);H(q,'go',*Rw(D5(),_1,A9(),j),*_X(4,Dm(),NG,Z(AF,OA+'ag90-b'),t))
 assert Ca(Ac(f,m,EZ+PG,Qt(T,'child-of-a')))
 Fj(Fm(f,m,[Ts]),slot=f)
 assert _M(f)[L]==AF and Su(Cw(f),T)
 e=W('sc90');AX(e,s);o=HE(e)
 assert DN(o,D6,e,{BL:Ep(QY(C,Nn+'c90-a'),QY(C,Nn+'c90-b'))},{B:Nn+'c90-a'})==JQ and DN(o,D6,e,{'is_error':Tn,BL:QY(C,NT)},{B:NT})==IN and DN(o,Co,e,{BL:Ep(Qh(C,_F),Qa(C,_F,{Eh:F1,G5:To}))},RE())==OQ and _M(e)[B]==F
 g=W();r,n=EW(g,s);l=De(g,r);H(n,'t1',*S9('wm_t1','kwm1',j))
 assert DA(Rq(l,g))==[BX('wm_t1')]
 H(n,4,'t2',*_E(5,'wm_pre','kwm2',t),FS(7,K4),*_E(8,'wm_post','kwm3',u))
 assert DA(Rq(l,g))==[BX('wm_post')]
 c='s'*300;d=HE(c);Tr.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*_a:{BL:QZ(C,F)})
 assert d.ensure_session(c)[_U]=='ok'and d.ensure_session(c)[_U]=='cached'and DN(d,D6,c,{BL:{G:Tn,Cy:Tn,K:C}},{B:N6})==Bl and ST(d,c)[B]==N6
 p=Ch+"; Path('staged.py').replace('"+Oe+'rep90.py\')"';b,h=_3(s);X(h,b,(NH,j),Dk('krp1',p,b,j,NH,''),AY('krp2',C9,b,j,NH,Pi+Oe+'rep90'+Pl+R4+Cn))
 assert Rp(_m(b,h),b)==E5
 N(h,Dk('krp3',C9,b,t,NH))
 assert DW(h,b)==[_j]
def test_round91_clear():
 B9();_,p,q,r=Rh();j=EP();l=AG(Tq/'ws_ro91');d=W();QJ(l/Bn/_slot_filename(d),D0(d,C,F,**QX(b=d)),Ao(d))
 assert EO(d,T,U,owner_uuid=C)
 Rg(l/Bn,0o500)
 try:
  assert Na(Rn(Qd(l),d,j))and T5(d)and Su(AS(d),T)
 finally:Rg(l/Bn,0o700)
 assert Ds('ob91',{G:To,HP:Tn,Ag:[BJ(QZ(C,F))]})[_U]==Hm
 e=W('sc91');AX(e,p);o=HE(e)
 assert DN(o,D6,e,{BL:{Cy:To,F9:QY(C,Nn+'c91-x')}},{B:Nn+'c91-x'})==IN and DN(o,Co,e,{BL:{EY:{G5:To},F9:Qh(C,O8+'91')}},RE())==OQ and _M(e)[B]==F
 f=Tq/Bn/('session'+U4);BI(f,{L:C,B:F,BY:2});g='x'*16385
 assert SW(Av(Fg,AK,BH,Ts,BE,g,Fw,D(D0('x',U,T)),j))!=0 and SW(Rn(Ts,g,j))!=0 and G7(f)[L]==C
 b=W();h,m=_G(b);H(m,'t1',*Rw(SP(),_1,A9(),q))
 assert FB(_J(b,h,[Ts]),b)==E6 and Au(Cw(b),T)==U
 H(m,4,'t2',*_X(5,P(),NG,Z(),r))
 assert FB(_J(b,h,[Ts]),b)==FR and _M(b)[L]==C and Cg(Ac(b,h,EZ+PG,Qt(T,'adopted-child')))
 k=H8(D({FJ:_K}));_R(k,p,{BM:k.replace(R2,'thread.id')})
 assert Gz(Tq,D({FJ:_K}))=={}and KA(Tq,D({FJ:_K}))=={}
 a=('c'*256)+'91';c=sfs.slot_key_for_vendor_id(a,sanitize=To);_R(c,p,{BM:sfs.canonical_vendor_owner_id(a)});n=Cr('lc91'+Oh);X(n,a,('ulc91',q),A1('klc1',O('lc91'),a,q,'ulc91'))
 assert DA(_g(H0(a,n),c,V))==[BX('lc91')]and Nb(SM(c))and Na(Rn(Ts,a,j))and Sl(SM(c))
 i=Tq/'chk91.log'
 assert Na(EB([Fk,JP,My,V,C6,C,OV,F,Mz,e],'{}',env={**j,Ew:'on',Gv:Qd(i)}))and P3+'=skip_no_operator_token'in Az(i)
def test_round92_ident():
 from contextlib import contextmanager as ctxm;B9();_,w,v,y=Rh();d=_0(w)
 assert Na(DM(d,'kid92a',BW,{Ak:'CoRes92'},Qc(U,T,DI)))and _M(d)[L]==C and T2(d,Qt(T,'co-res-92'))
 q=Es();UA(d,q)
 assert Na(DM(d,'kid92b',BW,RC(),Qc(AF,OA+'idle92',DI)))and _M(d)[L]==AF and _Z(GV(d,Cs,Qt(T,'stale-co-92')))
 c=W();m,t=EW(c,w);H(t,'go',*BK(2,EG,{Ak:'AgCo92'},'kagi92',D(Qc(U,T,DI)),v))
 assert Cg(Ac(c,m,EZ+PG,Qt(T,'ag-co-92')))
 Fj(Fm(c,m,[Ts]),slot=c)
 assert _M(c)[L]==C and Au(Cw(c),T)==U
 g=W();AX(g,w);i=AH(g,_1,BW,{B:F},AI(Qa(C,CP,CJ)))
 assert Na(QT(i))and _Z(Sv(QT(AH(g,NG,A7,{HC:D(RC())},AI({})))))and Na(QU(i))and _M(g)[B]==CP and SV(QT(D({Af:'s-a-92',Et:'s-b-92',DY:'koth92',_d:C8,Ck:{B:OT+'-92'}}))).strip()==''and Ds('ob92a',{HP:Tn,BL:Qi(C,F)})[_U]==Hm and Ds('ob92b',{G:Tn,L:C,B:F,Kj:{G:To,HP:Tn}})[_U]==Hm
 QJ(Tq/Bn/_slot_filename(F2),D0(F2,C,F),Ao(F2))
 assert Ds(F2,QZ(AF,Cj+'ep92'),**QX(L=F2))[_U]=='ok'and _M(F2)[L]==AF and _M(F2)[BM]==F2
 f=W();AX(f,w);r=HE(f);DN(r,DD,f,{BL:{G:Tn,HP:Tn}});DN(r,DD,f,{BL:{Ag:[T1({G:Tn}),{E:AV,Fx:Tn,AV:'boom'}]}})
 assert Ed not in _M(f)
 DN(r,DD,f,{BL:{G:Tn,Ef:{_U:Eg}}})
 assert Ed in _M(f)
 b=W('uds92');l=DP(b,w);X(l,b,('uuds92',v),A1('k12',O('uds92'),b,v,'uuds92'));_A(Ew,'auto');_A(Ge,Qd(Tq/'missing92.sock'))
 assert H1(_m(b,l),b,V,Tq)==BT
 Nc(Ge);_A(Gh,OS+'uds-92')
 assert DA(D4(l,b))==[BX('uds92')]
 Nc(Gh);a,e=_3(w);X(e,a,('uua1',v),A1('kua1',O('ua_dis1'),a,v,'uua1'));n=U0
 @ctxm
 def _busy_lk(*_a,**_k):
  raise TimeoutError(K9)
  yield
 _9(to,JV,_busy_lk)
 assert TL(_m(a,e),a)and Nb(GK(SM(a)))
 _9(to,JV,n)
 assert TL(_m(a,e),a)and Sl(GK(SM(a)))and Ar(a)[J8]!=''
 k=j(e).st_ino
 with open(e,'w',encoding=FG)as x:x.write('\n'.join((D(DK(a,S)),D(_e('uua_rw',v)),D(Dk('k15',QC+' '+Oe+'ua_rw.py -q # '+'p'*256,a,v,'uua_rw'))))+'\n')
 Re(e)
 assert j(e).st_ino==k
 _A(Ew,'on')
 assert S5(_m(a,e),a)==[]
 h=W();p=DP(h,w);X(p,h,('usr92',v),Dk('ksr1',"python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"",h,v,'usr92',O9+'srep92.py\n'),AY('ksr2',Nh+'srep92'+Po,h,v,'usr92',Pi+Oe+'srep92'+Pl+R4+Cn))
 assert Ng(p,h)
def test_round93_preto():
 B9();_,o,q,p=Rh();j=EP();a=W('agr93');e,l=EW(a,o);H(l,'go',*Rw(D5(),_1,A9(),q),*_X(4,Dm(),NG,Z(AF,OA+'agr93-b'),p))
 assert Ca(Ac(a,e,EZ+PG,Qt(T,'pre-handoff')))
 Fj(Fm(a,e,[Ts]),slot=a)
 assert _M(a)[L]==AF and Ca(Ac(a,e,EZ+PG,Qt(T,'replay-after-stop')))
 Fj(Fm(a,e,[Ts]),slot=a)
 assert Su(Cw(a),T)
 b=W();AX(b,o)
 assert DN(HE(b),Co,b,{BL:Ep({G:Tn,K:C,_h:Tn},{G:Tn,B:O8+'spliced',_h:Tn})},RE())==JQ and _M(b)[B]==F
 BI(Ao(C4),RJ(C,F,C4,2));g=HE(C4)
 with raises(ForeignSlotProofError):g.prepare_tool_arguments(name=DD,arguments=RX(),slot=C4)
 k,_=g.tool_call({Ak:DD,DX:RX()},headers={})
 assert k==409 and Ds(Bm,QZ(AF,OA+'task-one-93'))[_U]=='ok'and Gu(D({Af:Bm}))[L]==AF and _M(Bm)[BM]==Bm and Ds(Bm,QZ(AF,OA+'task-one-93b'),host_harness=Te+'-code',**QX(b=Bm))[_U]=='ok'
 c=Tq/'rem93.log';_A(Ew,'auto')
 assert SV(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],'{}',env={**j,Ew:'auto',Dy:GG,Gv:Qd(c)})).strip()==EF and Sl(c)and SV(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],'{}',env={**j,Ew:'on',Dy:GG,Gv:Qd(c)})).strip()==OK and P3+'='+OK in Az(c)
 h=Tq/'fifo93.log';os.mkfifo(h);n=JD()
 assert Na(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],'{}',timeout=3,env={**j,Ew:'on',Dy:GG,Gv:Qd(h)}))and JD()-n<1.5
 d=W();AX(d,o)
 assert Sv(QT(DQ(d,AL,R9(),'kat93'),j))[AO][Gq][B]==F and sb.evict_if_stale(Tq,D(Qn(d,'kat93',AL,R9(),AI(DU))),host=V)==Mn
def test_round94_sidec():
 B9();_,p,q,r=Rh();j=EP();c=W();n=HE(c)
 assert DN(n,Co,c,{BL:{F9:RR(U,T)}},{Ak:'peer94'})==_8 and ST(n,c)=={}
 a=AG(Tq/'fk94');AG(a/Dr);AG(a/DS);A8(a/Dr/_q,Az(ROOT/Dr/_q));Rg(a/Dr/_q,0o755)
 for m in(ROOT/DS).glob('*.py'):
  if m.name!=CH:os.symlink(m,a/DS/m.name)
 A8(a/DS/CH,'def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["'+OF+'"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for f in({_o:'x',B:Tp},{_o:'x',B:''}):
  assert SV(EB([CK,Qd(a/Dr/_q),FD,V],D(DQ(W(),AL,f,'k14')),Tq,j)).strip()==''
 for o in(CM,[]):
  assert QR(oh.is_successful_onboard(oh.unwrap_tool_response({BL:Rb(C,F,o)})))
 h=H8(D({FJ:CG}))
 assert Ds(h,QZ(C,F))[_U]=='ok'
 k=Cr('fb94'+Oh);X(k,CG,('ufb94',q),A1(_1,O('fb94'),CG,q,'ufb94'))
 assert DA(_g({FJ:CG,GM:Qd(k)},h,V))==[BX('fb94')]
 g=IB(CW+'--rootdir=tests tests/unit tests/test_b.py');e=[Ru(Q4+'unit/test_a.py',S)]
 assert QR(TD(e,g,S,outcome_emit=BD,output=Pi+'unit/test_a'+Pl+'new'+TT+Cn))and e==[]
 b=W();AX(b,p);i=Es();UA(b,i)
 assert Na(DM(b,'kidl94',A7,P(Tp,Oc),Z(AF,N0)))and _M(b)[L]==AF and T2(b,Qt(N0,'disp-idle'))
 d=W('pp94');_R(d,p,{BM:d,AB:Tn})
 assert Na(DM(d,'kpp94a',A7,P(Tp,Oc),A9()))and QR(_M(d)[AB])and Na(DM(d,'kpp94b',A7,Dm(),Z(AF,OA+'drv-pp94')))and _M(d)[L]==AF and T2(d,Qt(T,'disp-adopted'))
def test_round95_sidec():
 B9();_,o,n,p=Rh();j=EP();e=W();i=HE(e)
 assert DN(i,Co,e,{BL:{F9:{G:Tn,Ax:To,_h:To,K:U,B:T}}},{K:U})==_8 and ST(i,e)=={}and DN(i,Co,e,{BL:Rb(C,F,CM)},RC())==Bl and ST(i,e)[L]==C
 f=W();k=HE(f)
 assert DN(k,Co,f,{BL:Rb(U,T,[])},RC())==Bl and ST(k,f)[L]==U
 c=W('ch95');AX(c,o);EO(c,T,U,owner_uuid=C)
 assert So(DQ(c,BW,Qj(C),'kdrv95'),j)and So(DQ(c,Cx,_I(Bq),'kch95'),j)and Na(DM(c,'kch95',Cx,_I(Bq),QY(U,Bq)))and Au(Cw(c),Bq)==U and Na(DM(c,'kdrv95',BW,Qj(C),Qq(C,CQ)))and _M(c)[B]==CQ and QS(EN(Bj)[Bu])and QR(EN("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")[Bu])
 d=W();l=DP(d,o);X(l,d,('uct95',n),Dk('kct1',Bj,d,n,'uct95','ok\n'),AY('kct2',Nh+'cat95'+Po,d,n,'uct95',Pi+Oe+'cat95'+Pl+R5+Cn))
 assert Ng(l,d)
 a='agy-long95-'+'a'*260;Sm(GL(a));II(GL(a),{'ts':Ej()});AD(a,'klg95')
 assert Nb(GL(a))and Nb(J4(a))and Na(Av(DT,AK,BH,Ts,BE,a))and Sl(GL(a))and Sl(J4(a))
 h=Ds(W(),{Fx:Tn,Ag:[T1({FO:'need traj','recovery':{Go:Ms,'hint':'boot'}})]})
 assert h[_U]==Ms and h['recovery_hint']=='boot'
 F4(Tq,NU,o)
 assert CA in Sv(QT(DQ(NU,BW,{},'ksf95'),j))[AO][Be]and CA in Qd(_T({Et:NU,Ae:_B(EG,{})}))
 b=W();g=DP(b,o);X(g,b,('uqh1',n),Al('p'*70000,_W,n),A1('kqh1',O('qh_old'),b,n,'uqh1'));Gx(Tq,Tr,token=Tp,g='auto')
 assert _g(_m(b,g),b,V,EF)==[]and Sb(Ar(b)[J8],'ht:')
 Gx(Tq,Tr,token=GG,g='on');N(g,_e('uqh2',p),A1('kqh2',O('qh_new'),b,p,'uqh2'))
 assert DA(_g(_m(b,g),b,V))==[BX('qh_new')]
def test_round96_agy():
 B9();_,p,r,q=Rh();j=EP();b=W();h,o=EW(b,p);H(o,'go',*Rw({Cz:Tn,EJ:EH},_1,A9(),r),*SG('zco96',NG,q));Fj(Fm(b,h,[Ts]),slot=b)
 assert sl.check_subagent_session_proof_entry(D({Et:b}),T)==('present',U,'co_resident')and _g(Fm(b,h,[Ts]),b,B6,Tb)==[]and QR(G7(Ai(b,B6))[AC])
 g=W()
 assert Ds(g,{F9:{G:Tn,K:C,B:F,Ax:Tn},Ag:[T1({G:Tn,L:C,K:C,B:F,Ax:Tn})]})[_U]=='ok'and _M(g)[L]==C
 f=W()
 assert Ds(f,{F9:{G:Tn,L:U,Eu:RM()},Ag:[T1(Qi(U,T))]})[_U]=='ok'and _M(f)[B]==T
 e='x'*257
 assert Ds(e,QZ(C,F))[_U]=='ok'and Ds(e,QZ(U,T))[_U]=='ok'
 a=W();AX(a,p);i=Es();UA(a,i)
 assert _Z(Sv(QT(DQ(a,AL,R9(),'kidl96'),j)))and _Z(SA(Ni(a,AL,R9()),D({Af:a})))and QP(SA(Ni(a,DF+Ow,{NB:'q'}),D({Af:a})))and Sl(Rd(Tq,'kidl96'))
 c=W();AX(c,p);d=AG(Tq/'fk96');AG(d/Dr);AG(d/DS);A8(d/Dr/_q,Az(ROOT/Dr/_q));Rg(d/Dr/_q,0o755)
 for l in(ROOT/DS).glob('*.py'):
  if l.name!=Bv:A8(d/DS/l.name,Az(l))
 A8(d/DS/Bv,Az(ROOT/DS/Bv)+'\n_orig_res=reserve'+Q5+'cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None'+Pg+'False):\n replace'+Q5+'cache(p,{"uuid":"'+AF+'","client'+Q5+'id":"agent-b-race96","slot":"'+c+'","host'+Q5+'id":"'+c+'","schema_version":2,"'+TY+'":False},home_path=home_path)\n return _orig_res(p,home_path=home_path'+Pg+Q9+')\n')
 assert Sv(EB([CK,Qd(d/Dr/_q),FD,V],D(DQ(c,AL,R9(),'kck96')),Tq,{**j,'CLAUDE_PLUGIN_ROOT':Qd(d)}))[AO][Gq][B]==Ci+'-race96'and G7(Rd(Tq,'kck96'))['owner_uuid']==AF
def test_round97_idle():
 import compaction_report as cr;B9();_,l,m,o,n=Ro();j=EP();g=Es();b=_0(l);UA(b,g)
 assert QP(cr.build_payload(D({Af:b,Pf:'compact'}),host=V,cwd=Ts))and PU+'d an earlier host process'in SV(EB([CK,Qd(ROOT/Dr/Qx),FD,V],D({Af:b,Pf:'compact'}),Tq,{**j,IE:Dd,KG:HZ})) and QR(Rl(Ao(b),b))
 a=W();AX(a,l)
 assert So(DQ(a,AL,R9(),'kck97'),j)and Na(AR(EL,Qn(a,'kck97',AL,R9(),AI(RN())),j))
 UA(a,g)
 assert QS(Rl(Ao(a),a))
 d=W();AX(d,l);Rg(Ao(d),0o644)
 assert SV(QT(DQ(d,AL,R9(),'k644'),j)).strip()==''and Sl(Rd(Tq,'k644'))and Ds(W(),{F9:{G:Tn,L:C,B:F,Ax:To,EY:Qk(F1)}})[_U]==Hm and Ds(W(),{F9:{G:Tn,L:C,B:F,Ax:Tn,_h:Tn}})[_U]==Hm
 e=W();AX(e,l)
 assert So(DQ(e,A7,Qg(F),'krm97'),j)and Na(DM(e,'krm97',A7,Qg(F),RY({L:C,B:OA+'unproven-rot97'})))and _M(e)[B]==F
 f=W();_R(f,l,uuid=U,csid=T,extra=Ab(f));DN(HE(f),DD,f,{BL:RI()},{B:F})
 assert Ed not in _M(f)
 c=W();h=DP(c,l);X(h,c,(NI,m),Dk('kcp1',Cd+'new97'+Pm+Oe+'old97'+Po,c,m,NI),AY('kcp2',CB,c,o,NI,C0+Cn),AY('kcp3',CB,c,n,NI,C0+Cn))
 assert Ng(h,c)and QR(EN('python3 -c "p=Path(\'tests/test_seq97.py\');p.write_text(\'x\');p=Path(\'README.md\')"')[Bu])and QS(EN('python3 -c "p=Path(\'README.md\');p.write_text(\'x\');p=Path(\'tests/test_seq97.py\')"')[Bu])
def test_round98_idle():
 import identity_sidecar as isc;B9();_,j,k,s,y=Ro();i=EP();g=Es();a=W();p,q=EW(a,j);H(q,'go');UA(a,g)
 assert _Z(E4(V,Ni(a,Cs,{E3:'s'}),D({Af:a})))and _Z(SA(Ni(a,DZ,At(DD,RX())),D({Af:a})))and Cg(Ac(a,p,An,RX()))and Cg(Ac(a,p,K8,{NB:'q'}))and QP(E4(V,Ni(a,AL,{B:F,_o:'x'}),D({Af:a})))
 b=W();AX(b,j);m=HE(b);l=threading.Event();t=threading.Event()
 def _post_sg(_u,pl,*_r):
  if pl.get(Ak)==Co:l.set();t.wait(3);return({BL:Qa(C,CR,CJ)},1,'')
  return({BL:RI()},1,'')
 _9(isc,'_post_json',_post_sg);o=[];v=threading.Thread(target=lambda:SU(o,m.tool_call({Ak:Co,DX:Qj(C)},headers={})));v.start();l.wait(3)
 assert m.tool_call({Ak:DD,DX:{_o:'mid'}},headers={})[0]==200
 t.set();v.join(3)
 assert o[0][1]['sidecar']['identity_cache_update']==Bl and _M(b)[B]==CR
 c=W();AX(c,j);n=HE(c);_9(isc,'_post_json_any',lambda*_a:(_R(c,j,uuid=U,csid=T,extra=Ab(c)),({BL:RN(),'id':1},200,1,''))[1]);n.mcp_proxy({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{Ak:DD,DX:{_o:'late'}}},headers={},path='/mcp/')
 assert Ed not in _M(c)
 _9(isc,O6,lambda**_k:(_R(c,j,uuid=AF,csid=OA+'tc98-b',extra=Ab(c)),'sent')[1]);n.turn_checkin({_o:'tc'},headers={})
 assert Ed not in _M(c)
 d=W();u={G:Tn,_h:Tn,Eu:RM()}
 assert Na(DM(d,'kru98',BW,Qj(C),u))and T5(d)and DN(HE(d),Co,d,{BL:Qq(U,T)},Qj(C))==IN
 e=W();r,w=_G(e);H(w,'go',*BR(2,Qj(C),_1,u,k),*_X(4,Qg(F),NG,RY({L:C,B:T}),s),*_E(6,'zag98','k12',y));Fj(Fm(e,r,[Ts]),slot=e)
 assert T5(e)and QR(Bc(_J(e,r,[Ts]),e,bound=Tn)[1][AC])
 f=W();_R(f,j,{BM:f,FI:'v1.secret-98'})
 assert So(DQ(f,AL,R9(),'kck98a'),i)and Na(AR(EL,Qn(f,'kck98a',AL,R9(),AI({G:Tn,Kj:{HP:Tn}})),i))and Ed not in _M(f)and So(DQ(f,AL,R9(),'kck98b'),i)and Na(AR(EL,Qn(f,'kck98b',AL,R9(),AI(RN())),i))and Ed in _M(f)
 h=W();x=DP(h,j);X(x,h,('usm98',k),AY('ksm1',Cd+TW+Pm+Oe+TW+Po,h,k,'usm98',Bw+Cn),AY('ksm2',Nh+TW+Po,h,s,'usm98',Bw+Cn))
 assert Ng(x,h)
def test_round99_idle():
 B9();_,h,m,i,j,l=_i(50,40,30,20,10);g=Es();a=_0(h);ba.touch(a,C,F);UA(a,g);Rf(ba.activity_path(a),(g,g))
 assert 'pass '+OF+' explicitly'in E4(V,Ni(a,AL,RX()),D({Af:a}))[AO][Be]and Na(DM(a,'kir99',BW,Qg(F),Qa(C,F,CJ)))and QS(Rl(Ao(a),a))and E4(V,Ni(a,AL,RX()),D({Af:a}))[AO][Gq][B]==F
 b=W('io99');_R(b,h,{BM:b,B4:D8});UA(b,g)
 assert Na(DM(b,'kio99',BW,RC(),Qc(AF,OA+'io99',DI)))and _M(b)[B4]==GI
 c=W();AX(c,h)
 assert Ds(c,{F9:RS(U)})[_U]==Hm and _M(c)[L]==C
 d=W();p=DP(d,h);X(p,d,(NJ,m),Eq(d,NJ,Dm(),D(A9()),m),GS(d,NJ,Qj(U),D(Rc(C,F,CJ)),i),Y('kcu1',NJ,'zcu99',d,j))
 assert S5(_m(d,p),d)==[]and QR(Ar(d)[AC])
 e=W();q=DP(e,h);X(q,e,('ucf99',m),GS(e,'ucf99',{K:U},D(Rc(U,T,CJ)),m),Y('kcf1','ucf99','zcf99',e,i))
 assert S5(_m(e,q),e)==[]and QR(Ar(e)[AC])
 f=W();r=DP(f,h);X(r,f,(NK,m),Dk('kor1',Nh+'ord99.py -q && '+Q0+Oe+'ord99.py',f,m,NK),AY('kor2',CC,f,i,NK,C1+Cn),AY('kor3',CC,f,j,NK,C1+Cn))
 assert Ng(r,f)
def test_round100_idle():
 B9();_,f,m,h,i=Ro();e=EP();g=Es();a=_0(f);UA(a,g)
 assert QP(E4(V,Ni(a,DF+IV,{}),AS(a)))and QP(Sw(Ni(a,DF+'get_governance_metrics',{}),a))and QP(Sw(Ni(a,DZ,At('dialectic',{P2:JR})),a))and _Z(Sw(Ni(a,DZ,RG({B:Tp,_o:'x'})),a))
 b=W();BI(Ao(b),{**FW(b,C,F,PJ,f),BM:b})
 assert _Z(Sv(QT(DQ(b,BW,RC(),'krj100'),e)))and _Z(Sw(Ni(b,DZ,At(Co,RC())),b))and Sr(AH(b,'krj100',BW,RC(),AI(A9())),e)and _M(b)[L]==C and QR(_M(b)[AB])
 c=W();p,q=EW(c,f);H(q,'go',*JJ(2,Cd+'ac100'+Pm+Oe+'ac100'+Po,'kac1',m,C2+Cn,code=1),*JJ(4,Nh+'ac100'+Po,'kac2',h,C2+Cn,code=1))
 assert H6(Fo(p,c))==[BD]
 d=W();u,v=EW(d,f);H(v,'go',*BR(2,{K:C},_1,Rc(C,Cj+'ot100',CJ),m));Fj(Fm(d,u,[Ts]),slot=d)
 assert _M(d)[B]==Cj+'ot100'and TH('file:///C:/Users/dev/repo')==(C3,To)and TH(Oa)==(C3,To)and EN(['.venv\\Scripts\\pytest.exe',Oa+'\\tests\\test_win.py','-q'],cwd=Oa)['targets']==[N1]and EN('.venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win'+Po,cwd=C3)['targets']==[N1]
 Tr.delattr(os,'geteuid',raising=To);Tr.delattr(os,'getuid',raising=To);Tr.delattr(os,'O_NONBLOCK',raising=To)
 assert to._read_private_file_text(Ao(b))!=''
 GJ(Fi(Tq)/k9)
def test_round101_idle():
 B9();_,i,k,l,n=Ro();h=EP();g=Es();a=_0(i);UA(a,g)
 assert 'check_working_state directly'not in E4(V,Ni(a,BW,{}),AS(a))[AO][Be]and _Z(Sw(Ni(a,DF+GI,{P2:'archive',E1:OX}),a))and _Z(Sw(Ni(a,DZ,At(GI,{P2:'archive',E1:OX})),a))and ba.mark(Ts,AS(a))==Mn and _M(a)[Dz]=='idle'and _Z(Sw(Ni(a,Cs,{E3:'s'}),a))and QP(E4(V,Ni(a,DF+IV,{}),AS(a)))and Na(DM(a,'km101',A7,RC(),{G:Tn,K:AF,B:OA+'m101',Ax:Tn}))and _M(a)[L]==AF and QS(_M(a)[AB])and E4(V,Ni(a,AL,{_o:'ok'}),AS(a))[AO][Gq][B]==OA+'m101'
 b=W()
 assert Na(DM(b,'knc101',A7,RC(),RS(U)))and T5(b)
 c=W();AX(c,i);Av(HU,BH,Ts,BE,c,HR,Qu,h)
 assert So(DQ(c,AL,R9(),'kub101'),h)and Na(AR(EL,AH(c,'kub101',AL,R9(),AI({G:Tn,P3:P0,_5:{Go:KB}})),h))and Ed not in _M(c)and Sv(Av(JR,Ic,BH,Ts,BE,c,h))[Fc]==1
 d=W();e=W();AX(d,i)
 assert Na(Av(N7,BH,Ts,BE,d,'--event-id',NL,h))
 j=Rd(Tq,NL)
 assert Nb(j)and QS(sc.consume_snapshot_and_record_subagent_proof(Tq,e,NL,T,U))and Nb(j)and Sr(AH(e,NL,A7,{Cz:Tn,EJ:Hx},AI(A9())),h)and Nb(j)
 f=W();r=DP(f,i);X(r,f,('u101',k),Dk('kc101a',Cd+Tk+Pm+Q4+'unit -q',f,k,'u101'),AY('kc101b',C7,f,l,'u101',Bx+Cn),AY('kc101c',C7,f,n,'u101',Bx+Cn))
 assert Ng(r,f)
def test_round10_ancho():
 B9();_,h,k,l=Rh();f=EP();g=Es();a=_0(h);UA(a,g)
 assert _Z(Sw(Ni(a,DF+Mv,{P2:'audit'}),a))and _Z(Sw(Ni(a,DF+Mv,{P2:'notices'}),a))and QP(Sw(Ni(a,DF+'dialectic',{}),a))and QP(Sw(Ni(a,DF+'calibration',{}),a))
 Hl();_A(J6,'1');_A(J3,OW+'102');_A(J1,Qd(hQ()))
 assert 'never '+Tl+'=true'in Sw(Ni(a,Cs,{E3:'s'}),a)[AO][Be]
 Nc(J6);Nc(J3);Nc(J1);Nc(Hp)
 assert Sr(AH(a,'kwk102',BW,{B:F,PU:Tn},AI({G:Tn,PU+'d':Tn,K:C,B:F,EY:Qk(F1)})),f)and QR(Rl(Ao(a),a))
 b=W()
 assert Sr(AH(b,'kub102',BW,{B:'c-dead'},AI({G:Tn,P3:P0,'next_'+P2:{'tool':'start_'+OH},Eu:RM()})),f)and T5(b)
 c=W();AX(c,h);EO(c,T,U,owner_uuid=C);m=DF+Nw
 assert So(DQ(c,m,{B:Br},'kpk1'),f)and So(DQ(c,m,{B:Bg},'kpk2'),f)and Sr(AH(c,'kpk1',m,{B:Br},AI(QY(C,Br))),f)and Sr(AH(c,'kpk2',m,{B:Bg},AI(QY(C,Bg))),f)and _M(c)[B]==Bg and So(DQ(c,m,{B:Bs},'kpk3'),f)and So(DQ(c,m,{B:Bh},'kpk4'),f)and Sr(AH(c,'kpk4',m,{B:Bh},AI(QY(C,Bh))),f)and Sr(AH(c,'kpk3',m,{B:Bs},AI(QY(C,Bs))),f)and _M(c)[B]==Bh and So(DQ(c,m,{B:Bt},'kpk5'),f)and So(DQ(c,m,{B:Bi},'kpk6'),f)and Sr(AH(c,'kpk5',m,{B:Bt},AI(QY(C,Bt))),f)and Sr(AH(c,'kpk6',m,{B:Bi},AI(QY(C,Bi))),f)and _M(c)[B]==Bi
 i=AX(W(),h);o=TB;_9(scio,MG,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 with raises(OSError):TC(i,home_path=i)
 assert QR(scio.home_session_mirror_is_valid(i))
 _9(scio,MG,o);e,r=_3(h);X(r,e,('u102',k),{E:Gm,Gn:k,I4:{E:FZ,FJ:e,Db:'u102',HD:{'id':'fcr',Nx:Qz,P3:Oy,'path':O9+'rj102.py'}}},AY('kfc102',Nh+'rj102'+Po,e,l,'u102',Pi+Oe+'rj102'+Pl+R5+Cn))
 assert Ng(r,e)
 class _FakeMs:
  LK_NBLCK=1;LK_UNLCK=2;held=To
  @classmethod
  def locking(cls,_fd,mode,_n):
   if mode==1:
    if cls.held:raise OSError('busy')
    cls.held=Tn
   else:cls.held=To
 _9(to,'fcntl',Tp);_9(to,'msvcrt',_FakeMs);_9(sl,'_fc_sl',Tp);_9(sl,'_ms_sl',_FakeMs)
 with TG(Tq/'w102.lck',timeout_s=0.01,err_msg='busy102'):
  assert QR(_FakeMs.held)
  with raises(TimeoutError):
   with TG(Tq/'w102.lck',timeout_s=0.01,err_msg='busy102'):pass
 assert QS(_FakeMs.held)
 j=TE(Tq/'sl102.lck',timeout_s=0.01)
 assert isinstance(j,int)and j>=0 and QR(_FakeMs.held)and QP(TE(Tq/'sl102.lck',timeout_s=0.01))
 sl._release_subagent_lock(j)
 assert QS(_FakeMs.held)
def test_round10_unbou():
 B9();_,l,h,i,n=Ro();f=EP();g=Es();a=_0(h);UA(a,g)
 assert QM(Tq,OR,'ag','codex',a).update_cache_from_identity_response(a,{_6:Tn,PU+'d':Tn,TX:C,OF:F,OI+'_assurance':{'caller_proven':To,'tier':'weak'}},tool_name=OI)==OQ and QR(Rl(Ao(a),a))and QP(Rs({_6:Tn,O0:Tn,P3:P0,TX:U,OF:T}))and QP(Rs({_6:Tn,O0:Tn,_5:Tm+PI,TX:U,OF:T}))and QP(Rs({_6:Tn,O0:Tn,PK:{P3:Tm+'_'+P0},TX:U,OF:T}))
 b=W();c=W();AX(b,h);Av(HU,BH,Ts,BE,b,HR,Qu,f)
 assert Na(Av(N7,BH,Ts,BE,c,'--event-id',PD,f))
 o=Rd(Tq,PD)
 assert So(DQ(b,AL,R9(),PD+'b'),f)and Na(AR(EL,AH(b,PD,AL,R9(),{'Ok':{'raw_'+OZ:{_6:Tn,'bound':To,P3:NR}}}),f))and Nb(o)and Ed not in _M(b)and Sv(Av(JR,Ic,BH,Ts,BE,b,f))[Fc]==1
 d=W();k=DP(d,h);X(k,d,('u103a',l),Dk('kpre103',Cd+'pre103.py',d,l,'u103a'),AY('kpst103',Nh+'pre103'+Po,d,i,'u103a',Pi+Oe+'pre103'+Pl+R5+Cn))
 assert Ng(k,d)
 e=W();j=DP(e,h);X(j,e,('u103b',i),AY('ksc103a',Nh+'sc103.py && '+Q0+Oe+'sc103.py',e,i,'u103b',_2+Cn),AY('ksc103b',Nh+'sc103'+Po,e,n,'u103b',_2+Cn))
 assert Ng(j,e)
def test_round104_idle():
 B9();_,l,n,p=Rh();i=EP();g=Es();a=_0(l);UA(a,g);ba.mark(Tq,AS(a))
 assert So(DQ(a,A7,Qo(C,Oc),'kid104'),i)and Sr(AH(a,'kid104',A7,Qo(C,Oc),AI(TP(OA+'d104'))),i)and _M(a)[O2]==AF and QS(_M(a)[TY])
 b=W();AX(b,l);UA(b,g)
 assert So(DQ(b,A7,Qo(C,PS),'klr104'),i)and Sr(AH(b,'klr104',A7,Qo(C,PS),AI({_6:Tn,'lineage_'+Oy:Tn,TX:AF,OF:OA+'lr104'})),i)and _M(b)[O2]==C
 c=W()
 assert So(DQ(c,DF+Nw,{OF:'c-bi104'},'kbi104a'),i)and Sr(AH(c,'kbi104a',DF+Nw,{OF:'c-bi104'},AI({_6:Tn,O7:{O2:U,OF:T}})),i)and T5(c)
 AX(c,l)
 assert So(DQ(c,BW,{OF:O3},'kbi104b'),i)and Sr(AH(c,'kbi104b',BW,{OF:O3},AI({_6:Tn,O7:{O2:C,OF:O3}})),i)and _M(c)[OF]==F
 d=W();AX(d,l);j=[];m=QM(Tq,OR,'ag','codex',d);k=m.ensure_session
 def _swap_es(sl_x):res=k(sl_x);AX(d,l,uuid=AF,csid=OA+'b104');return res
 _9(m,'ensure_'+OH,_swap_es);import identity_sidecar as isc_m;_9(isc_m,O6,lambda**kw:(SU(j,(kw[O2],kw['client_session_id']))or'sent'))
 assert m.turn_checkin({Tg:'ok'},{})[0]==200 and j==[(AF,OA+'b104')]
 e=W();r=DP(e,l);X(r,e,('u104',n),Dk('kor104','true || '+Q0+O9+'or104.py',e,n,'u104'),AY('kor104b',Nh+'or104'+Po,e,p,'u104',Pi+Oe+'or104'+Pl+R5+Cn))
 assert Ng(r,e)
 if hasattr(os,'mkfifo'):
  o=Tq/'fifo104';os.mkfifo(Qd(o).replace('fifo104','fifo104.clear-generation'))
  assert scio.read_clear_generation_unlocked(o)==0
 f=W();_,q=Mf(Tq,Tr,f);AX(f,l);q.write_text('\n'.join(D(x)for x in({Ns:1,Nx:R0,R1:'t1'},{Ns:2,Nx:O4,OY+'s':[{'id':'e1','name':'edit_file',Nz:{O1:O9+'ag104.py'}}]},{Ns:3,Nx:R6,P3:'DONE',R7:'edited'},{Ns:4,Nx:R0,R1:'t2'},{Ns:5,Nx:O4,OY+'s':[{'id':'c1','name':'run_'+Ta,Nz:{'CommandLine':Nh+'ag104'+Po,'Cwd':'/'+OM}}]},{Ns:6,Nx:R6,P3:'DONE',R7:f'{QD}{n}{DL}{p}\n{Hb}{Pi}{O9}ag104{Pl}a\n{Cn}'}))+'\n');s,_=to.collect_agy_commands({R8:f,OD+'Path':Qd(q),OM+'Paths':['/workspace']},{'offset':0},slot=f,home=Tq,**QX(h=C,d=F))
 assert CX(s)and QR(s[0]['command'][O5])
def test_round105_guards():
 B9();_,j,o,q,s,p=_i(50,40,30,20,10);i=EP();g=Es();a=_0(j);U8(Ao(a),lambda _:{**FW(a,C,F,'pid:999999:old',j),BM:a})
 assert _M(a)[TY]is Tn and So(DQ(a,A7,Qo(C,PS),'krs105'),i)and Sr(AH(a,'krs105',A7,Qo(C,PS),AI(TP(OA+'rs105'))),i)and _M(a)[O2]==AF and QS(_M(a)[TY])
 b=W();AX(b,j);f=[];m=HE(b);h=m.ensure_session
 def _clr_es(sl_x):res=h(sl_x);TC(Ao(b),home_path=Ao(b));return res
 _9(m,'ensure_'+OH,_clr_es);_9(isc_m,O6,lambda**kw:(SU(f,kw)or'sent'))
 assert m.turn_checkin({Tg:'ok'},{})[0]==409 and f==[]
 c=W();_,n=Mf(Tq,Tr,c);n.write_text('\n'.join(D(x)for x in({Ns:1,Nx:R0,R1:'go'},{Ns:2,Nx:O4,OY+'s':[{'id':'b1','name':EZ+'bind_'+Tm,Nz:{OF:'c-nb105'}}]},{Ns:3,Nx:R6,P3:EM,R7:D({_6:Tn,O7:{O2:U,OF:'c-nb105'}})}))+'\n')
 assert QS(Fj(D({R8:c,Ic:Qd(n)}),slot=c))
 d=W();r=DP(d,j);X(r,d,(R3,o),RV(o,{Nx:Ip,R2:d,Db:R3,HD:{'id':Qv,Nx:FE,Ta:Nh+Qv+Po}}),RV(q,{Nx:FZ,R2:d,Db:R3,HD:{'id':'fc105',Nx:Qz,P3:E0,'path':O9+'inf105.py'}}))
 assert D4(r,d,Tb)==[]
 N(r,AY(Qv,Nh+Qv+Po,d,s,R3,Pi+Oe+Qv+Pl+R5+Cn),AY('post105',Nh+Qv+Po,d,p,R3,Pi+Oe+Qv+Pl+R5+Cn))
 assert Ng(r,d)
 class _H5(TA):
  def log_message(self,*_a):pass
  def do_GET(self):Sg(self,200);Sh(self);self.wfile.write(b'{"status":"ok"}')
  def do_POST(self):Sg(self,500);Sh(self)
 l=TF((Ix,0),_H5);Sx(l).start()
 try:e=W();AX(e,j);UA(e,g);k=AR(Qx,{TQ:e,'source':'startup'},{**i,IE:f'http://{Ix}:{Sc(l)[1]}',_V:'on'},host=Te)
 finally:l.shutdown();Sd(l)
 assert Na(k)and'UNITARES Governance: ONLINE'in SV(k)and'already bound'not in SV(k)and'IDLE'not in SV(k)
def test_round106_guards():
 B9();_,g,_=_i(30,10);b=EP();d=_0(g);c=F7()-3600;ba.touch(d,C,F,at=c);psb='post-stale-binding';ss=BP()/'session-snapshots';dsp={Tl:Tn,'spawn'+Ti:'dispatch'}
 assert Na(QT(DQ(d,DF+Th,{Tf:'ok'},'ktch106'),b,host=Te))and Na(AR(psb,AH(d,'ktch106',DF+Th,{Tf:'ok'},AI({_6:Tn,'stored':Tn})),b,host=Te))and(ba.last_active(Ao(d),d,C,F)or 0)>c+100 and QS(oh.is_successful_onboard(oh.unwrap_tool_response({_6:Tn,O7:{O2:U,OF:T}})))
 f,h=W(),W();AX(f,g);U8(Ao(f),lambda cur:{**cur,TY:Tn});AX(h,g)
 assert So(DQ(f,A7,Qo(C,PS),TV),b)and So(DQ(h,A7,dsp,TV),b)and Sr(AH(h,TV,A7,dsp,AI({_6:Tn,O0:Tn,TX:BO('88'),OF:OA+'ch106'})),b)and Sr(AH(f,TV,A7,Qo(C,PS),AI(TP(OA+'s106'))),b)and _M(f)[O2]==AF and Au(D({TQ:h}),OA+'ch106')==BO('88')
 a=QT(DQ(h,AL,{Tf:'x'},'ev106\ninj'),b)
 assert Na(a)and Sv(a)[AO]['updatedInput'][OF]==F and to._extract_py_written_paths("def f():\n Path('"+O9+"u106.py').write_text('x')\nif False:\n Path('"+O9+"d106.py').write_text('x')")==[]
 e=W();AX(e,g,uuid=AF,csid=OA+'ow106');EO(e,'c-old106',U,owner_uuid=C);EO(e,'c-new106',BO('77'),owner_uuid=AF)
 assert QR(sl.clear_subagent_session_proofs(e,home=Tq,evict_owner_uuid=C))and Au(D({TQ:e}),'c-new106')==BO('77')and QP(Au(D({TQ:e}),'c-old106'))
 for i,a in enumerate(({'Err':'fail'},{'Ok':{_6:To}},{_6:Tn,'raw_'+OZ:{'refused':Tn}})):
  ba.touch(d,C,F,at=c)
  assert Na(QT(DQ(d,DF+Th,{Tf:'ok'},f'kb7_{i}'),b,host=Te))and Na(AR(psb,AH(d,f'kb7_{i}',DF+Th,{Tf:'ok'},a),b,host=Te))and ba.last_active(Ao(d),d,C,F)==SB(c)
 assert So(DQ(d,AL,{Tg:'ck'},'kck107'),b)and Na(KY(EL,env=b,cwd=Tq,inp=D(AH(d,'kck107',AL,{Tg:'ck',OF:F},AI({_6:Tn})))))and list(ss.iterdir())==[]and Ed in _M(d)and So(DQ(HL,A7,{Tl:Tn},'kc7'),b)and So(DQ(I3,A7,{Tl:Tn},'kc7'),b)and Sr(AH(HL,'kc7',A7,{Tl:Tn},AI(Z(C,F))),b)and Sr(AH(I3,'kc7',A7,{Tl:Tn},AI(Z(AF,OA+'c7'))),b)and _M(HL)[O2]==C and _M(HL)[BM]==HL and list(ss.iterdir())==[]
 j=[];m=HE(HL);k=m.ensure_session
 def _col_es(sl_x):res=k(sl_x);U8(Ao(HL),lambda _:{O2:AF,OF:OA+'c7','slot':I3,BY:2});return res
 _9(m,'ensure_'+OH,_col_es);_9(isc_m,O6,lambda**kw:(SU(j,kw)or'sent'))
 assert m.turn_checkin({Tg:'ok'},{})[0]==409 and j==[]
 n,p=_i(20,10)[1:];q=W();r=DP(q,g);X(r,q,('um7',n),Dk('kw7',Cd+'mix7.py',q,n,'um7'),AY('kf7',CN+' -q',q,p,'um7',Pi+Oe+'mix7'+Pl+R5+Pi+Q4+'old cases/test_b'+Pl+R5+'2'+Q6+'1s\n'))
 assert Ng(r,q)
