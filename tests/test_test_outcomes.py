'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;z='32cf1877-8670-465e-bae5-9357c1a96f14';C='c9e0ec04-30e8-42cf-b771-362e159bab5e';F='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;FC=time;JU=scio.update_session_cache;IS=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;B='client_session_id';S='/workspace';K='agent_uuid';Kp,BY,BZ,AC,AW,B5,Af,Ba,AB,BH,_j,Dy,D6,Et,B4,Ad,_q,CS,Dz,Ck,D7,DY,_d,Ho,EF,HF,EY,Eu,F9,EZ,DF,DH,D8,Ea,Ag,EC,DR,Cl,EH,GA,AO,DX,GW,FD,Co,DD,Do,_o,AZ,Eb,BE,Ae,_U,BB,BM,_h,Bd,E0,FE,Hp,FA,AK,GX,FF,Dp,E1,E2,GB,G5,FG,Ax,FH,EI,IO,Da,IU,FI,EJ,BD,AF,FX,Ev,JV,FY,GY,GC,HH,BU,Hq,Hr,FJ,GZ,Ga,IV,GD,FZ,Fa,Ec,FK,Fb,HI,Ew,IW,BL,Gb,EK,Fu,Hs,Ht,Db,DI,GE,HJ,Hu,IX,Hv,Ex,Fv,GF,Dl,E3,GG,EL,Gc,_f,_l,A5,Cm,AA,Cy,_v,Hw,Ak,Fw,Hx,JW,Ey,Ez,HK,Cz,FL,HC,DS,FM,HL,Gd,HM,IY,JX,AV,IZ,IP,Ed,Hy,Ee,Fc,Ia,Ge,Hz,Gf,I0,Ib,Ic,Id,Ie,Dc,IQ,Fd,HN,HO,I1,JY,HP,Gg,If,JZ,Ja,Gh,FN,DT='-1111-4222-8333-444444444444`schema_version`start_session`foreign_tainted`resolved_after_s`%Y-%m-%dT%H:%M:%SZ`session_id`step_index`prior_process`--workspace`test_passed`UNITARES_OPERATOR_TOKEN`bind_session`conversationId`onboard_origin`run_command`pre-governance-call`post-identity`prior_process_reason`tool_input`tool_response`tool_use_id`tool_name`ambiguous_output`skip_disabled`lineage_state`identity_assurance`bound_identity`structuredContent`mcp_unitares-governance_`mcp__unitares-governance__`unitares-governance`harness_backstop`server_rejected`content`decision`PLANNER_RESPONSE`identity_status`explicit`MAX_GAP_BIND_SCAN_BYTES`hookSpecificOutput`arguments`retryable_failure`--host`identity`sync_state`cache_bound_at`response_text`targets`.system_generated`--slot`toolCall`status`permissionDecision`host_session_id`resumed`overwrite`completed`CommandExecution`UNITARES_HOOK_HOST_PID`bound_at`session`prefix_verify_next_block`scan_incomplete`detail`agent_id`session_123`_explicitly_unproven`caller_proven`utf-8`is_new`_step_bound_at`antigravity`parent_agent_id`USER_INPUT`session_cache.py`continuity_token`spawn_reason`test_failed`22222222-2222-4222-8222-222222222222`command`session.123`_state_lock`slot_collision`ambiguous_compound`disabled_skip_until_offset`_recompute_prefix_shas_for_rewinds`offset`2026-12-25T12:00:01+00:00`2026-12-25T12:00:00+00:00`thread_id`/workspace/repo-a`credentials_withheld`check_working_state`rebind_refused`item_completed`session+123`user_input`output.txt`outcome_type`rejected_host_proc`UNITARES_TEST_OUTCOMES`UNITARES_OPERATOR_TOKEN_FILE`result`aggregated_output`allow`SYSTEM_MESSAGE`cursor_prefix_sha256`UNITARES_SECRETS_ENV`turn_id`created`_non_binding`rejected_binding`session_resolution_source`2026-12-25T11:59:00+00:00`orchestrated_resume`response`scope_keys`review.demo`resume`summary`op-token`post-checkin`completed_at`none`emit`tool`slot`sent`bound`deny`failed`name`--json`subagent`./scripts/dev/test-cache.sh --quick`call_id`RUNNING`_positive_mint`force_new`exit_code`kwargs`scripts`GENERIC`resume_failed`cold_gap_scan`agent-current`rejected_coincidental`_superseded_by_in_turn_eviction`text`GAP_SCAN_CHUNK_BYTES`session_1`last_checkin_ts`completed_at_ms`claude`edit_count`_PREFIX_BLOCK_BYTES`UNITARES_OUTCOME_UNIX_SOCKET`/usr/bin:/bin:/usr/local/bin`transcriptPath`requested_csid`explicit_client_session_id`milestone`file:///workspace`ANTIGRAVITY_APP_DATA_DIR`kind`pao`device`tool_calls`compaction`item_started`_server_proven_identity`refused`sessions`XDG_CONFIG_HOME`observed_injected_csid`file:///workspace/repo`UNITARES_OUTCOME_TOKEN`steps`clear'.split('`');Ig,HQ,Gi,I2,I3,HR,Jb,EM,HS,Jc,Fe,FO,Ef,Eg,I4,GH,Kq,Ih,Ii,Jd,Je,Jf,HT,Ji,Jj,HD,HU,TMO,HV,Jk,Jl,Jm,Gj,Ij,Ik,Il,Kr,I5,I6,Im,Jn,Jo,In,Io,Jp,Kj,Jq,Kk,HW,HX,HY,Eh,Gk,Ks,I7,Fx,I8,Jr,BT,Ei,Cp,ED,B6,G6,HZ,Js,Fg,Gm,Gn,Fh,Jt,Ku,I9,Ip,JR,FP,F0,F1,Ju,Go,Ha,MS,Kv,Gp,MT,Iq,IA,Gq,Ir,Jv,Jw,Ma,Is,It,Iu,Iv,MU,Kw,Kl,Km,Kx,GI,Jx,Jy,Jz,K0,K1,K2,Dr,K3,Ky,Iw,F2,MV,Kz,L0,Ix,Nh,O8,O9,OA,OB,OC,OD,OE,OF,OG,OH,OI,OJ,OK,OL,OM,ON,OP,OQ,OR,OS,OT,OU,OV,OW,OX,OY,OZ,Ob,Oc,Od,Pi,Pj,Pk,Pl,Pm,Pn,Po,Pp,Pq,Pr,Pt,Pu,Pv,Pw,Px,Py,Pz,Q0,Q1,Q2,Q3,Q4,Q5,Q6,Q7,Q8,Q9,QA,QB,QC,QD,QE='call_1`monotonic`secrets.env`review_demo`review+demo`--file-path`artifactDirectoryPath`DONE`Content-Length`2026-12-20T00:00:00Z`inode`error`verdict`proceed`payload`--merge`t-dis-bind`mcp_tool_call`agent-foreign`secret-bind-csid-54`binding_incarnation`_trusted_transcript`|evicted`secret-raw-csid-53`explicit_sent_csid`item`bump-edit`uncertain_timeout`permanent_failure`excluded_turn_ids`cursor_block_shas`_lineage_rejected`--stamp`sidecar_r68`rejected_at`r70-cdx-amb`use_tool`stepless`/bin/zsh`suppress_reason`agent-sibling-b`agent-new-owner`renumbered`agent-sb-b`workspacePaths`raw_governance`partial_failed`turn-1`server`pytest`.codex`tier`start`t-proof`records`isError`session.1`call_mcp_tool`post_failed`apply_patch`q.jsonl`r.jsonl`agy`s.jsonl`off`{"session_id":"session-1"}`set`event_msg`timestamp`Success.`team_1`t.jsonl`cwd`csid-clr80`get`HOME`PATH`weak`agent_message`reason`output`u.jsonl`turn 2`work`sample_1`archived`passed`updatedInput`checkins.log`CommandLine`ITIMER_REAL`agent-b-new`agy-app`phantom`mig.123`turn_fp`agent-f`t-rot`uaz`uaA`cf-a`agent`rebind_seq`created_at`next_state`agent-sw-b`ServerName`error_code`hooks`uncertain_http_5xx`outcome-tracker-withheld.jsonl`read_bound`my_slot`team_2_84`authorization_safe_urlopen`http://127.0.0.1:8767`127.0.0.1`pytest tests/test_`agent-c9e0ec04-30e-`tests/test_`agent-` passed in 0.`UNITARES_`transcript`-2222-4333-8444-555555555555`client_session_id`disabled`session`identity`1 failed in 0.`skip_untrusted_remote_server`./scripts/dev/test-cache.sh`workspace`rollout.jsonl`advance_clear_generation_unl`refused_weak_assurance`http://localhost:8767`narrow-`foreign`<SYSTEM_MESSAGE>`--client-session-id`agent:/thread-`target-ag`tool_call`governance`harness_outcome_`dispatch`HIGH content=Task id "`FAILED `--client-secret`PYTEST_ADDOPTS`.py::test_`.py && pytest ` --quick -- `.py -q`payment_declined`def test_x(): assert `--junitxml=`--something-unrecognized `--rootdir=tests`cd "$TMPDIR/demo" && `UV_ENV_FILE=/tmp/x.env `Stop hook blocked terminatio`UV_WORKING_DIR=/tmp/x `. You can find the full`cp seed.py `/workspace/`cd /tm*/demo && `path=/tmp/evil`tests/`_session_` failed in 0.`auth.py`cirwel-legacy-tok`include_clear_counters`scratch/`cd /tmp && `pytest`Created At: `failure'.split('`');QF,Og,Oh,Oj,Ol,Om,On,Oo,Op,Os,Ot,Ou,Ov,Ow,Ox,Oy,Oz,P0,P1,P2,P3,P4,P6,P9,PA,PB,PC,PD,PF,PG,PH,PI,PJ,PK,PL,PM,PN,PO,PP,PQ,PR,PS,PT,PU,PV,PW,PX,PY,PZ,Pa,Pb,Pc,Pd,Pe,Pf,T6,Tm,TS,TV,TW,TX,TY,TZ,Ta,Tb,Tc,Te,Tf,Tg,Th,Ti,Tj,Tk,Tl,L6,LT,K9,LW,Lb,Lc,Dd,JA,KD,JB,KE,Lm,MW,Lq,Lr,Ls,KI,KJ,KK,Lt,Lv,Mb,KM,KN,JC,KO,Lx,Ly,Lz,Kn,IG,M3,M4,M5,Mc,M9,MA,MB,MC,MD,Md,ME,JE,MF,KS,Me,KT,KV,MH,JF,Gy,E5,G3,Ml,Be,Bf,Bl,Bm,Bn,Bu,By,Bz,C3,C4,C6,C8,CA,CD,CF,CG,CK,CL,CM,_1,_6,_C,_K,_N,_W,Mm,Mp,Mq,Ms,Mu,Mv,Mw,Mx,My,Mz,N2,N8,N9,NA,NB,NC,ND,NF,NG,NH,NI,NJ,NK,NL,NM,NN,NO='-c /tmp/pytest.ini`.venv/bin/`.jsonl`python3 -m `[test-cache] `uv run `--collect-only`SYSTEM_MESSAGE>` passed in 0.`secret_test.py` output in a file at file://`OUTPUT_PREFIX_OVERFLOW__`python3`search_shared_memory`list_tools`rejected`77777777`unbound`ORCHESTRATED`action`status`/tmp/demo`export `agent-`/dev/null`waiting for `/project`kck103`/tmp/test_scratch.py`store_finding`metadata`_resolve_miss`pid:999999:other`state_summary`started_at_ms`refused`turn_seq`batch_id`demo.py -q # expect`cfg-fallback-tok`legacy-stale-tok`explicit`2026-12-2`resume`other-`onboard`OPERATOR_TOKEN=`e2e-op-token`1 failed`/var/folders/ab/cd/T/`truncated`ledger_error`cws-wh`takeover`source`Completed At: `session` secret_test.py `same-ev106`same98`agent_uuid`prior_process`/scripts/dev/`command`skip_nothing_new`--rootdir=/tmp`claude`summary`response_text`store_finding`_reason`server`new101`force_new`_inspect_current_turn_agy_onboards_internal`_disabled_sidecar_lock`simulated lock timeout`pending_codex_id_calls`collect_agy_commands`late-started-under-a`http://127.0.0.1:9`leg+53`last_step`post-stop`owner.dot`dialectic_reviewer`comp_1`auto_injects_csid`agy_cold_gap_scan`IDENTITY_REQUIRED`unitares`analysis`red_step`test_outcomes.py`pre-mint-gap-cmd`t-mc-cur`e6600001`csid-ch2`application/json`ToolName`call-pre-bind-ms`surface_context`op-secret-token`tp3`brain`conv-untr-named`ambiguous_shell`seen_bound_uuid`alpha.1`conv-untr-bare`conv-ws-forged`known_turn_ids`dis-inflight-1`response_item`turn-a`task_started`Content-Type`_snapshot_agy_clear_guard`slot_demo82`{"ts":1}`codex:s1:u1`edit_file`write_to_file`sender`skip_stale_binding`withheld`budget_exhausted`https://gov.example.com`permissionDecisionReason`myslot86`updated`task_one_93`.unitares`wrote_test`--server-url`thr-fb-86`C:/Users/dev/repo`amb_slot_93`--uuid`mcp__other-server__sync_state`unstamped pre-upgrade binding`.config`s-conf-86`thr-fb-94`bash`proof_origin`bound ok`k10`success`last_assistant_message`thr-coll-91`--raw-host-session-id`message`sup_slot88`/v1/harness/outcome`X-Unitares-Operator`trajectory_required`cirwel`knowledge`read_only`thr-tp-86`--host`--slot`same`hook_event_name`retry`m-b`query`bad85`uav87`uwb89`k11`urp90`ucp97`ucu99`uor99`sh101`induced`_is_new`abc#123'.split('`');NP,NQ,NU,Cc,Nd,Nl,Nm,Ns,Nx,Nz,O0,O1,O2,O3,O4,O5,O6,Qu,Qv,Qy,Qz,R0,R1,R2,R3,R6,R7,R8='alpha_1`self-ag`self_95`test-cache.sh --quick`bbbbbbbb-`codex:r`csid-sub-`step_index`type`args`is_new`Path`uuid`c-rot104`PLANNER_RESPONSE`prior_test_edit`submit_checkin`a.py`inf105`ok.py`FileChange`USER_INPUT`user_input`thread_id`u105`GENERIC`content`conversationId'.split('`');AM=EZ+'start_session';An=EZ+'sync_state';EG=EZ+'identity';IT=EZ+'bind_session';B7=EZ+'use_tool';DG=EZ+'check_working_state';A7=DF+'start_session';AL=DF+'sync_state';BW=DF+'identity';Cx=DF+'bind_session';DZ=DF+'use_tool';G='success';V='codex';L='uuid';E='type';Ff=lambda home=None,**k:to.resolve_operator_token(_TMP if home is None else home,**k);D9=time.monotonic;MZ=to.advance_and_classify;EX=json.loads;chmod=os.chmod;EN=to.extract_command_metadata;Fy=she._extract_onboard_response_from_generic;Kt=subprocess.run;Gl=to._extract_codex_tool_response_text;Au=sl.lookup_subagent_session_proof;EO=sl.record_subagent_session_proof;_z=f'{z}-a0';A2=f'{z}-a2';AN=f'{z}-a3';B3=f'{z}-a4';Dq=f'{z}-a5';_TMP=_MP=_ST=None;BV={EC:EK};Dm=lambda:P(C,EH);Cq=lambda:W('a1');IB=lambda x:EN(x,cwd=S,require_cwd_for_scope=True);Oe=Q4+'test_';Oq=Q4+'integration';P7=Pp+'.py';Pg=','+Q9+'=';Tn=True;To=False;Tp=None;TQ=Tm+'_id'
BC,G9,HG,Jg,Jh,MY,Dx,Hb,Gr,JS,OO,Oa,Ph,Ps,Or,PE,T9,TR,TT,TU,Td,Ek,H9,DL,Ne,R4,R5='Command exited with code 0.\n\nCommand output:\n`[test-cache] MISS\n1 passed in 0.1s\n`2 passed in 0.1s\n`1 passed in 0.10s\n`1 passed in 0.01s\n`3 passed in 0.1s\n`\n`Command exited with code 1.\n\nCommand output:\n`\nTool is running as a background task with task id: `<SYSTEM_MESSAGE>\n[Message] timestamp=`The tool\'s output was trunca`C:\\Users\\dev\\repo`\n1 failed in 0.1s\n`= 140 passed in 9.80s =====\n`* Begin Patch\n*** Add File: `1 error in 0.1s\n` passed in 0.1s\n`1 passed in 0.1s\n` - AssertionError\n`MISS — running pytest\n`10s ===\n`\n*** End Patch`" finished with result:\n`\nCompleted At: `ed in 0.1s\n`x\n`a\n'.split('`')
@pytest.fixture(autouse=Tn)
def _fx(tmp_path,monkeypatch):global Tq,Tr,Ts;Tq=tmp_path;Tr=monkeypatch;Ts=str(tmp_path);monkeypatch.setenv('UNITARES_TEST_OUTCOMES','on')
Ds=lambda s, r, **k:ID(server_url=OR,agent_name='ag',model_type=V,workspace=Tq,slot=s,post_json=(r if callable(r)else(lambda*_a:(r if isinstance(r,dict)and BL in r else{BL:r}))),**k);from identity_sidecar import ForeignSlotProofError,IdentitySidecar;HE=lambda s, **k:IdentitySidecar(workspace=Tq,server_url=OR,agent_name='ag',model_type=V,default_slot=s,**k);Fz=sl.extract_subagent_mint_proof;Hc=she._parse_onboard_json_lines_detailed;L1=she._recover_agy_identity_with_status;GJ=to._prune_stale_cursor_files;Gs=to._cursor_state_lock_path;Hd=to._parse_token_from_env_text;IC=sl._subagent_proof_ledger_path;GK=to._disabled_marker_path;utime=os.utime;approx=pytest.approx;Iy=she.record_agy_pretool_injection;D=json.dumps;Fi=to._analysis_dir;FQ=os.replace;K4=OU+'\n'+Px+'n: fix lint\n</'+Oo;Fj=lambda p,workspace=Tp,slot=z,**k:she.recover_agy_identity_from_transcript(p,workspace=(Tq if workspace is Tp else workspace),slot=slot,**k);hv=to.CURSOR_RETENTION_S;K5=to._is_provable_pre_send_connect_error;Ej=time.time;hy=BC+'4'+Op+'10s\n';Iz=api.write_pending_notice;J0=sl._subagent_lock_path;Gt=she.load_agy_pretool_injections;E4=gci._decide;K6=she._open_agy_pretool_lock_fd;K7=sb.canonical_inner_tool_name;L2='ERROR collecting '+O9+'a.py\n'+PE;j=os.stat;L3=Nh+'a'+Pm+Oe+'b.py';hJ=os.environ;L4=OL+Pn+'-m smoke';L5=Nh+'user'+Pl+'login[first] -q';K8=EZ+Ow;L7=Og+Nh+'real_uri'+Po;hP=os.close;hQ=os.getpid;L8=Nh+'a.py '+Oe+'b'+Po;FR=she._RECOVER_COMMITTED;hT=os.O_CREAT;Cs=DF+PG;L9=Nh+'user.py -k login -q';LA='__'+OC+Ou+'\n';ID=oh.run_onboard;LB=to._extract_valid_agy_binding_response;PYO=QC+' -o python_files=test_good.py';h0=os.O_RDWR;LC=EZ+Ox;h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;LD=she._compute_agy_turn_fp_from_lines;LE=sl._has_matching_agy_pending_notice;LF=to._prune_stale_resolution_ledgers;J1=OC+P1+'_OWNER_PID';LG='===== 9'+OB+'44s =====\n';J2=sl.colliding_slot_owner_for_hook;Gu=lambda w,r=Tp:(sl.load_usable_session_for_hook(Tq,w)if r is Tp else sl.load_usable_session_for_hook(w,r));GL=she._agy_turn_mint_marker_path;LH='Hello from 0664 '+OD+'.';LI='=== 1'+OB+Td;LJ='=== '+OJ+Td;pob=she._parse_onboard_json_lines;J3=OC+'CLIENT_SESSION_ID';LK='stable'+Q5+'id_'+Oy;J4=she._agy_pretool_inject_path;LL=PT+'5T12:00:02+00:00';J5='_read_agy_'+OD+'_tail';iF=to.time;iG=os.open;LM=to._file_prefix_tail_sha256;LN='extract_command_'+PH;LO=OG+'_scan_incomplete';LP=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;LQ=api.handle_pre_invocation;LR='_slot_bound_'+OD;LS=Nh+'a.py';LU=OH+'-session_1.json';LV=PU+'_rejected'+Ti;KA=sl.load_session_for_hook;LX=OC+'SECRETS_FILE';LY='classify_test_'+Ta;J6=OC+P1;LZ=she.normalize_stop_hook;JT=to._HelperBudgetTimeout;La=PT+'0T00:00:10Z';Ld=OD+Oh+'.new';Le=OD+Oh+'.rot';J8=OG+'_tail_sha256';Gv=OC+'CHECKIN_LOG';KB=OH+PI;jr=to.RESOLUTION_WINDOW_S;KC=to._csid_sha;Lf='2'+OB+'10s\n';Lg='1'+OB+'20s\n';J9=OJ+'10s\n';IE=OC+'SERVER_URL';Li='1'+OB+'05s\n';Lj=Oy+'_cross_role';Lk=OG+'_file_size';Ll='1'+OB+'2s\n';Ln=OA+'earlier-csid';KG=OC+'CHECKINS';Lo=OW+'r46';KH=OD+Oh;Lu=OA+'outer-csid';KP=PV+'ag';Lw=OA+'unverified';GM=OD+'_path';M0=OW+'1';M1='/'+OM+'/repo';M2='turn_'+OD;KQ=Tj+'_inferred';JD=time.perf_counter;k9=to.CURSOR_DIRNAME;M6=sb.flatten_kwargs;M7=OS+'out-tok';KU=timezone.utc;Ft=datetime.now;Fk=sys.executable;He=http.server;G0=OO+'ted due to being too long'+Pz+Ot;Hf=OO+'ted'+Pz+Ot;F3='**'+Or;DE='1'+OB+'1s\n';MG=OP+'ocked';Cn=OJ+'1s\n';raises=pytest.raises;G1=lambda*_a,**_k:'ok';IH=lambda*_a,**_k:GW;bds=lambda*_a,**_k:To;El=lambda:Ft(KU).replace(microsecond=0);BO=lambda p:f'{p * 4}-1111-4222-8333-{p * 6}' if len(p)==2 else f'{p * 8}-{p * 4}-4{p * 3}-8{p * 3}-{p * 12}'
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
 from _session_lookup import _slot_filename;a=BP(home)/_slot_filename(slot);AG(a.parent);b=D0(slot,uuid,csid)
 if bound_at is not Tp:b[FA]=bound_at
 if extra:b.update(extra)
 A8(a,D(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=Tn);return a
def FT(e,f,slot=z,bound_at=Tp,extra=Tp,uuid=C,csid=F,**a):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=Tp
 F4(e,slot,bound_at,uuid,csid,extra,**a);return GN(e,f,slot)
def ER(e,slot=z,a=ON,bound_at=Tp,extra=Tp,**b):
 if isinstance(bound_at,dict):extra=bound_at;bound_at=Tp
 F4(e,slot,bound_at,extra=extra,**b);return JI(e,a)
JJ=lambda e,a,b,ts,c=DE,**d:(A4(e,a,b),Cv(e+1,ts,c,**d));O=lambda a:f'{Nh}{a}.py -q';AG=lambda e:(e.mkdir(parents=Tn,exist_ok=Tn),e)[1];BK=lambda e,a,f,b,g,j=Tp,**c:(BS(e,a,f,b),_P(e+1,g,j,**c));FU=lambda e,turn_id=Tp,cwd=S,ts=Tp:(DK(e,cwd),_e(turn_id,ts));BI=lambda e,f:(II(e,f),chmod(e,384))[0];DA=lambda posts:[p[Dp][AZ]for p in posts];H2=lambda e:[x[FX][AZ]for x in e]
def _g(e,slot,host,home=Tp,f=AA,**a):
 if isinstance(home,str):f=home;home=Tq
 g=[];assert H1(e,slot,host,Tq if home is Tp else home,g,**a)==f;return g
DB=lambda a,e:_J(a,e,[S]);De=lambda a,e:Fm(a,e,[S]);Av=lambda*a,env=Tp,check=To:subprocess.run([Fk,str(ROOT/DS/IU),*(a[:-1]if env is Tp and a and isinstance(a[-1],dict)else a)],env=(a[-1]if env is Tp and a and isinstance(a[-1],dict)else env),text=Tn,capture_output=Tn,timeout=10,check=check);Ac=lambda b,e,a,f,call_id=Tp:_J(b,e,tc=_B(a,f,call_id));Kc=lambda a,slot,home=Tp,state=Tp,**b:Ct(str(a),slot,state,home=(Tq if home is Tp else home),**b);Fn=lambda a,slot,home=Tp,e=AA,**b:_g(H0(slot,a),slot,V,Tq if home is Tp else home,e,**b);Fo=lambda e,slot,home=Tp,f=AA,**a:_g(DB(slot,e),slot,B6,Tq if home is Tp else home,f,**a);MJ=lambda e,slot=z,state=Tp,**a:Bc(DB(slot,e),slot,state,**a);Ap=lambda a,slot,home=Tp,**b:H1(H0(slot,a),slot,V,Tq if home is Tp else home,**b);ES=lambda e,slot,home=Tp,**a:H1(DB(slot,e),slot,B6,Tq if home is Tp else home,**a);Mg=lambda a,e,b,slot=Tp:FB(_J(a,e,[b]),b,a if slot is Tp else slot);Mh=lambda ts,b,tool,e,a=DH:KZ(ts,{E:Ih,Ey:b,HW:a,A5:tool,DX:e});MK=lambda ts,a,e:KZ(ts,{E:'mcp_'+OY+'_output',Ey:a,Ha:D(e)if isinstance(e,(dict,list))else e});Az=lambda e:e.read_text(encoding=FG);A8=lambda e,t:e.write_text(t,encoding=FG);Eo=lambda e,f=Tp:(Tr.setenv(FP,str(e))if f is Tp else e.setenv(FP,str(f)));Ai=lambda home,slot,host=Tp:to.cursor_path(Tq,home,slot)if host is Tp else to.cursor_path(home,slot,host);E6=she._RECOVER_NONE;Df=she._RECOVER_INCONCLUSIVE;U='bbbbbbbb'+OE;T=OA+'bbbbbbbb-222'
def JK(e):f=to._parse_entry_timestamp(e);assert f is not Tp;return f
IR=lambda slot:J4(slot);MX=lambda slot:GL(slot);Ay=lambda e,t:(A8(e,t),chmod(e,384))[0];Aq=lambda a,e,b=S:_J(a,e,[b]);Hh=lambda b, c, e, a:{AB:Tn,Dz:Ea,HJ:f'{b}:{c}',HI:e,Ik:a};CJ={'tier':'strong',G5:Tn};DU={G:Tn,'tool':IV,Cl:P0,PK:{_U:'⚪ '+P0},'next_'+P2:{'tool':BZ,'note':'No active agent owns this '+OF+'.'}};Ah=lambda home=Tp,**extra:{F0:hJ.get(F0,Hz),FP:str(Tq if home is Tp else home),**extra};Z=lambda agent_uuid=C,csid=F:En(agent_uuid,csid,Tn);BX=lambda a:[f'{O9}{a}.py'];F5=lambda*a:[BX(s)for s in a];ML=lambda b,e,a,f,call_id=Tp:_T(Ac(b,e,a,f,call_id));Kd=lambda call_id,turn_id,command,thread_id=z,timestamp=Tp,**a:A1(call_id,command,thread_id,timestamp,turn_id,**a);Y=lambda call_id,turn_id,a,thread_id=z,timestamp=Tp,output=DE,**b:Kd(call_id,turn_id,O(a),thread_id,timestamp,output=output,**b);_E=lambda e,a,b,ts,c=DE,**d:JJ(e,O(a),b,ts,c,**d);IK=lambda e,f:e.setenv(Ew,f);JL=lambda e:{E:MD,I4:e};B2=lambda call_id,a,e=Tp,ts=Tp:(KZ(ts,{E:'function_call',Ey:call_id,Ak:a,DX:e if isinstance(e,str)else D({}if e is Tp else e)})if ts is not Tp else JL({E:'function_call',Ey:call_id,Ak:a,DX:e if isinstance(e,str)else D({}if e is Tp else e)}));B1=lambda call_id,o,ts=Tp:(KZ(ts,{E:'function_call_output',Ey:call_id,Ha:o if isinstance(o,str)else D(o)})if ts is not Tp else JL({E:'function_call_output',Ey:call_id,Ha:o if isinstance(o,str)else D(o)}));FV=lambda command,home,cwd=Tp,output=DE,exit_code='0',slot=KT,now=Tp,**a:to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**(a|({I9:cwd}if cwd is not Tp else{})|({'now':now}if now is not Tp else{})));A0=lambda e,current=Tp,inherited=To,slot=z,refusal_steps=(),**a:she.resolve_agy_turn_candidates(e,slot=slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);_X=lambda e,f,a,g,j=Tp,**b:BK(e,AM,f,a,g,j,**b);AU=lambda e,f,a,g,j=Tp,**b:BK(e,An,f,a,g,j,**b);D1=lambda e,f,a,g,j=Tp,**b:BK(e,IT,f,a,g,j,**b);BR=lambda e,f,a,g,j=Tp,**b:BK(e,EG,f,a,g,j,**b);_O=lambda a=Tp, b=itertools.count(1):f'e9{next(b):06x}{Kp}' if a is Tp else f'{a}{Kp}';Al=lambda text,a=AV,ts=Tp:BG({E:Ju,a:text},ts);_I=lambda e=F:{B:e};Ab=lambda e:{BM:e};At=lambda e,f=Tp:{_d:e,DX:{}if f is Tp else f};AJ=lambda agent_uuid=C,csid=Tp:{G:Tn,Cy:Tn,K:agent_uuid,**({B:csid}if csid is not Tp else{})};Dv=lambda e,f:{Ba:e,E:DR,Ag:f};Dg=lambda*a:{E:DR,HN:list(a)};Dh=lambda e,status=EM:{E:FM,_U:status,Ag:D(e)if isinstance(e,(dict,list))else e};H3=lambda e,f,tool,g,j,ts=Tp,**a:Ka(e,f,tool,g,j,ts,**a);Dw=lambda e,tool,f='',a=C,b=F,g=To,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c)
def X(e,f,g,*a,cwd=S,ts=Tp):
 if isinstance(g,tuple):g,ts=g
 N(e,*FU(f,g,cwd,ts),*a)
def H(e,f,g=Tp,*a):
 if not isinstance(f,int):a=((g,*a)if g is not Tp else a);g=f;f=1
 N(e,DJ(f,g),*a)
FW=lambda slot,b,c,e,a=Tp:D0(slot,b,c,prior_process=Tn,prior_process_reason=Ea,rejected_binding=f'{b}:{c}',rejected_host_proc=e,**({Ik:a}if a is not Tp else{}));Di=lambda a,cwd:{Jv:a,'Cwd':cwd};GP=lambda b=C,c=F,a=CJ:{G:Tn,K:b,B:c,EY:a};B0=lambda e,a=To:{HC:D(e)if a else e};MM=lambda e,slot,home,posts=Tp,sender=Tp,agent_uuid=C,client_session_id=F,**a:H1(e,slot,V,home,posts,agent_uuid,client_session_id,**(a|({JF:sender}if sender is not Tp else{})));JM=lambda e,slot,home,posts=Tp,sender=Tp,agent_uuid=C,client_session_id=F,**a:H1(e,slot,B6,home,posts,agent_uuid,client_session_id,**(a|({JF:sender}if sender is not Tp else{})));Fp=lambda a,b,code=0,e=DE,cwd=S,status=E0:{'id':a,E:FE,_U:status,FX:b,I9:cwd,FL:code,Gb:e};GQ=lambda e,f,g,j,l,kind=FZ:{E:kind,FJ:e,Db:f,PL:g,Hy:j,HD:l};AI=lambda e:{Ag:[BJ(e)]};Ep=lambda a,e:{F9:a,Ag:[BJ(e)]};DQ=lambda e,tool,inp,u=Tp:({Af:e,_d:tool,Ck:inp}if u is Tp else{Af:e,DY:u,_d:tool,Ck:inp});Aj=lambda e,slot=z,state=Tp,read_bound=Tp,**a:MJ(e,slot,state,bound=Tn,**(a|({Iw:read_bound}if read_bound is not Tp else{})))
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
Mk=lambda e=Tp,f=Tp:Gx(e,f,pid=Tn);Fr=lambda e=Tp,f=Tp:B9(e,f,pid=Tn);A9=lambda:Z(U,T);Eq=lambda e,f,g,j,ts=Tp,**a:H3(e,f,BZ,g,j,ts,**a);Ko=lambda e,f,g,j,ts=Tp,**a:H3(e,f,DD,g,j,ts,**a);GS=lambda e,f,g,j,ts=Tp,**a:H3(e,f,Co,g,j,ts,**a);H5=lambda e,f,g,j,ts=Tp,**a:H3(e,f,D6,g,j,ts,**a);E9=lambda a,e,f,call_id=Tp:Ac(a,e,AM,f,call_id);Fs=lambda a,e,f,call_id=Tp:Ac(a,e,An,f,call_id);MQ=lambda a,e,f,call_id=Tp:Ac(a,e,IT,f,call_id);_G=lambda*a,**k:GN(Tq,Tr,*a,**k);_D=lambda*a,**k:FT(Tq,Tr,*a,**k);EA=lambda*a,**k:Gx(Tq,Tr,*a,**k);D3=lambda*a,**k:Mk(Tq,Tr,*a,**k);Aa=lambda*a,**k:D2(Tr,*a,**k);MR=lambda*a,**k:IK(Tr,*a,**k);Dj=lambda*a,**k:IL(Tr,*a,**k);_R=lambda*a,**k:F4(Tq,*a,**k);_Q=lambda*a,**k:ER(Tq,*a,**k);Cr=lambda*a,**k:JI(Tq,*a,**k);_M=lambda*a,**k:EU(Tq,*a,**k);Ao=lambda*a,**k:Fl(Tq,*a,**k);_y=lambda a,*r,**k:FV(a,Tq,*r,**k);D4=lambda a,b,*r,**k:Fn(a,b,Tq,*r,**k);_S=lambda a,b,*r,**k:MM(a,b,Tq,*r,**k);A6=lambda a,b,*r,**k:JM(a,b,Tq,*r,**k);EE=lambda s:timedelta(0,s);H6=lambda r:[d[Fb]for d in r];AS=lambda x:D({Af:x});Cw=lambda x:D({Et:x});Kf=sfs.raw_vendor_session_id_from_payload;H7=Dx.join;Kg=sfs.host_session_id_from_payload;F7=FC.time;H8=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;BF=threading;AQ=she;Kh='The following is a '+OU+' not actually sent by the user.\n\n';JO=' priority=MESSAGE_PRIORITY_'+Od;Ki=' priority='+Od;DM=lambda s,i,t,a,b,*r,**k:Bb(AH(s,i,t,a,AI(b)),*r,**k);DW=lambda p,s,*a,**k:H6(D4(p,s,*a,**k));GV=lambda*a,**k:JG(V,*a,**k);Er=lambda e,*a,**k:_S(e,z,*a,**k);GT=lambda*a,host=V,u=C,c=F,home=Tp,**k:MZ(*a,host=host,home=(Tq if home is Tp else home),agent_uuid=u,client_session_id=c,**k);AY=lambda i,c,t=z,ts=Tp,u=Tp,o=Cn:A1(i,c,t,ts,u,Hw,1,o);Dk=lambda i,c,t=z,ts=Tp,u=Tp,o=DE:A1(i,c,t,ts,u,E0,0,o);HA=lambda i,u,s,t=z,ts=Tp,o=Cn:Y(i,u,s,t,ts,code=1,status=Hw,output=o);DN=lambda s,n,b,r,a=Tp,**k:s.process_tool_response(name=n,slot=b,raw=r,arguments=a,**k);DO=lambda:MR(HZ);G8=lambda:MR('on');EV=lambda n=2097152:Aa(AQ,'_AGY_TRANSCRIPT_TAIL_BYTES',n);Hk=lambda n=1<<26:Aa(to,GA,n);F8=lambda f:Aa(to,JV,f);GU=lambda v=GG:Dj(Dy,v);Hl=lambda:Dj(Hp,str(hQ()));D5=lambda p=C:P(p,Hx);Es=lambda:Ej()-108000;EW=lambda s=z,ts=Tp,**k:_D(s,ts,Ab(s),**k);DP=lambda s,a=Tp,ts=Tp,**k:_Q(s,f'{s}.jsonl'if a is Tp or(isinstance(a,str)and not a.endswith('.jsonl'))else a,(a if isinstance(a,str)and not a.endswith('.jsonl')else ts),Ab(s),**k);HB=lambda c,a,j:EX(Av(JR,Ic,BH,str(c),BE,a,env=j).stdout);EB=lambda a,inp=Tp,cwd=Tp,env=Tp,**k:Kt(a,input=inp,text=Tn,capture_output=Tn,cwd=cwd,env=env,**k);JP=str(ROOT/DS/'run_test_outcomes.py');IN=PM+'_failed_response';JQ=PM+'_malformed_'+OI;Hm=PW+'_failed';Bg=O8+'d2';Bh=O8+'d4';Bi=O8+'d6';Bj="cat <<'EOF'\nPath('"+O9+"cat95.py').write_text('x')\nEOF";Bo=QC+' '+Pu+' '+O9+'rd86'+Po;Bq=OA+'ch95-rot';Br=O8+'d1';Bs=O8+'d3';Bt=O8+'d5';Bv=Q5+'cache_io.py';Bw=Pi+O9+TW+Pl+'a\n';Bx=Pi+O9+Tk+Pl+'a\n';C0=Pi+O9+'new97'+Pl+'a\n';C1=Pi+O9+'ord99'+Pl+'a\n';C2=Pi+O9+'ac100'+Pl+'a\n';C7=Nh+Tk+Po;C9=Nh+'rep90'+Po;CB=Nh+'new97'+Po;CC=Nh+'ord99'+Po;CE=Nh+'wb89'+Po;CH=OZ+'_call_inject.py';CN=QC+' tests';CO=O8+'drv89';CP=O8+'rot92';CQ=O8+'drv95';CR=O8+'rot98';_2=Pi+O9+'sc103'+Pl+'a\n';_5=P0+Ti;_7='invalid_host'+Q5+'id';_8=PM+'_readonly_lookup';_F=O8+'w90';_V=OC+'AUTO_ONBOARD';Mn='marked_'+TY;Mr='2'+OB+'05s\n';Mt='skip_no_'+OD;N0=OA+'disp-idle94';N1=O9+'win.py';N4=OS+'launch-86';N5=OA+'rebound-89';N6=OA+'long-rot90';N7='snapshot-'+OH;NR='rebind_'+PM;NS=OA+PV+'89';NT=OA+'sc90-err';NW=Pi+O9;Na=lambda x:x.returncode==0;Nb=lambda x:x.exists();Nc=lambda k:Tr.delenv(k,raising=To);CT=Nh+'a.py';CU=Nh+'a'+Po;CW=QC+' ';CZ=OC+PX;Cd=Q0+O9;Ch=Ov+' -c "from pathlib import Path';Ci=P9+'b';Cj=P9+'r';_9=lambda*a,**k:Tr.setattr(*a,**k);_A=lambda*a,**k:Tr.setenv(*a,**k);_Z=lambda x:x[AO][BB]==_v;Ni=lambda a,b,c:{Af:a,_d:b,Ck:c};Nj='/'+OM;Nk=OB+'2s\n';Nn=P9+'s';Nw='bind_'+OH;O7='bound_'+OI;QG=lambda a,b,c,d,e,f,g,h:Em(a,b,c,d,e,f,host_session_id=g,raw_host_session_id=h);QH=lambda a,b:BF.Thread(target=a,daemon=b);QI=lambda a,b,c:_y(a,b,slot=c);QJ=lambda a,b,c:scio.replace_session_cache(a,b,home_path=c);QK=lambda a,b,c:AE(a,b,allow_bound_identity=c);QL=lambda a,b,c,d,e:Ap(a,b,posts=c,agent_uuid=d,client_session_id=e);QM=lambda a,b,c,d,e:IdentitySidecar(workspace=a,server_url=b,agent_name=c,model_type=d,default_slot=e);QN=lambda a,b,c:Ap(a,b,posts=c);QO=lambda a,b:Iz(a,conversation_id=b);QP=lambda x:x is Tp;QQ=lambda x:x is not Tp;QR=lambda x:x is Tn;QS=lambda x:x is To;QT=lambda*a,**k:AR(_q,*a,**k);QU=lambda*a,**k:AR(CS,*a,**k);QV=len;Qd=str;QW={'s':'agent_name','e':TX,'O':'allow_empty_csid','D':'arguments','r':'bind_ts','C':'capability_token','a':'client_'+TQ,'c':'deadline','z':'default_slot','v':'fallback_csid','b':'host_'+TQ,'k':'identity_changed','J':'ignore_pre_turn_binds','n':'last_step','I':'legacy_identity_resume','u':'microsecond','q':'model_type','L':'raw_host_'+TQ,'y':'read_bound','m':'refusal_cutoff_ts','l':'require_slot_bound','x':'sender','K':Tj+'_hint','o':Tj+'_url','f':'skip_watermark_only','h':'target_'+TX,'d':'target_client_'+TQ,'N':'tool_hint','A':'tool_name','E':'turn_fp','j':'workspace'};QX=lambda**d:{QW[k]:v for k,v in d.items()};QY=lambda a,b:{G:Tn,Cy:Tn,K:a,B:b};QZ=lambda a,b:{G:Tn,L:a,B:b,Ax:Tn};Qa=lambda a,b,c:{G:Tn,K:a,B:b,_h:Tn,EY:c};Qb=lambda a:{G:Tn,Cy:Tn,Eu:a};Qc=lambda a,b,c:{G:Tn,K:a,B:b,Cl:c};Qf=lambda a,b,c:{G:Tn,K:a,B:b,Cl:c,_h:To};Qg=lambda a:{B:a,Dl:Tn};Qh=lambda a,b:{G:Tn,K:a,B:b,_h:Tn};Qi=lambda a,b:{G:Tn,L:a,B:b};Qj=lambda a:{K:a,Dl:Tn};Qk=lambda a:{G5:To,Eh:a};Ql=lambda a,b,c:{G:Tn,K:a,B:b,Ax:Tn,HF:c};Qm=lambda a,b,c:{G:Tn,L:a,E1:b,B:c,Ax:Tn};Qn=lambda a,b,c,d,e:{Af:a,DY:b,_d:c,Ck:d,D7:e};Qo=lambda a,b:{Tl:Tn,'parent_agent_id':a,'spawn'+Ti:b};Qp=lambda a,b,c:{Ba:a,E:b,Ex:c};Qq=lambda a,b:{G:Tn,_h:Tn,K:a,B:b};Qr=lambda a:{G:Tn,K:a,Ga:Tn,B:Tp};Qs=lambda a,b,c,d:{BY:a,Fe:b,Fd:c,BU:d};Qt=lambda a,b:{B:a,E3:b};Qx=Tm+'-start';R9=lambda:{_o:'hi'};RA=lambda:{G:Tn,K:C,Ef:Eg};RB=lambda a:{E:AV,AV:a};RC=lambda:{Cz:Tn};RD=lambda:{L:C,B:F,BY:2,Cm:z};RE=lambda:{Dl:Tn};RF=lambda a:{Do:a,B4:D8};RG=lambda a:{_d:DD,B:F,DX:a};RH=lambda:{G:Tn};RI=lambda:{G:Tn,K:C,B:F,Ef:Eg};RJ=lambda a,b,c,d:{L:a,B:b,Cm:c,BY:d};RK=lambda a,b:{L:C,B:F,AB:To,Cm:a,FA:b};RL=lambda:{E:Da,Ec:'go'};RM=lambda:{L:U,B:T};RN=lambda:{G:Tn,Ef:Eg};RO=lambda:{A5:BZ,IO:C,EJ:EH};RP=lambda:{G:Tn,K:U,B:T,Ax:Tn,Ag:CM};RQ=lambda a,b,c:{Ba:a,E:b,Ag:c};RR=lambda a,b:{G:Tn,K:a,B:b};RS=lambda a:{G:Tn,K:a,Ax:Tn};RT=lambda a:{G:Tn,K:C,B:F,_h:Tn,Hu:Ib,EY:a};RU=lambda:{E3:'s',B:T};RV=lambda a,b:{Nx:'event_msg','timestamp':a,'payload':b};RW=lambda:{A5:BZ};RX=lambda:{_o:'x'};RY=lambda a:{G:Tn,Ax:To,_h:Tn,K:C,Eu:a};RZ=lambda:{A5:D6};Ra=lambda a,b:{G:Tn,Cy:Tn,L:a,B:b};Rb=lambda a,b,c:{G:Tn,Ax:Tn,L:a,B:b,Ag:c};Rc=lambda a,b,c:{G:Tn,_h:Tn,K:a,B:b,EY:c};Rd=lambda a,b:sc._session_snapshot_path(a,b);Re=lambda a:chmod(a,384);Rf=lambda a,b:utime(a,b);Rg=lambda a,b:chmod(a,b);Rh=lambda:_i(30,20,10);Ri=lambda a,b:A0(a,b,Tn);Rj=lambda a:to._extract_shell_written_test_tokens(a,S);Rk=lambda a,b,c:Bb(a,b,c,V,To);Rl=lambda a,b:ba.is_idle(a,b,C,F);Rm=lambda:_i(60,45,30,15);Rn=lambda a,b,c:Av(DT,AK,BH,a,BE,b,c);Ro=lambda:_i(40,30,20,10);Rp=lambda a,b:_S(a,b,Tp,G1);Rq=lambda a,b:_g(a,b,B6);Rr=lambda:_i(60,45,30,15,5);Rs=lambda a:sl.extract_subagent_mint_proof(a);Rt=lambda a,b,c:_y(a,S,DE,'0',b,c);Ru=lambda a,b:to._edited_test_token(a,b);Rv=lambda a,b,c:to.post_harness_outcome_detailed(a,b,c);Rw=lambda a,b,c,d:_X(2,a,b,c,d);Rx=lambda a,b:Aa(to,a,b);Ry=lambda:_i(60,40,20,5);Rz=lambda:_i(60,45,30);S0=lambda a,b,c:_y(a,S,Cn,'1',b,c);S1=lambda a,b,c,d:DC(Fg,AK,BH,a,BE,b,Fw,c,d);S2=lambda a,b:_S(a,b,Tp,IH);S3=lambda a:BA(1,a);S4=lambda a:B0(a,Tn);S5=lambda a,b:_g(a,b,V,Tb);S6=lambda a:_B(AM,a);S7=lambda a:_Q(a,Cp);S8=lambda a,b,c:DC(DT,AK,BH,a,BE,b,c);S9=lambda a,b,c:_E(2,a,b,c);SA=lambda a,b:E4(Ee,a,b);SB=lambda a:approx(a);SC=lambda a,b:_B(An,a,b);SD=lambda a:to.resolve_operator_token_with_source(a);SE=lambda a,b:_D(a,Tp,b);SF=lambda a,b:Bc(a,b,Tp,Tn);SG=lambda a,b,c:_E(4,a,b,c);SH=lambda:Cr(Cp);SI=lambda a:_P(a,'',Tp,Ez);SJ=lambda:hJ.get(F0,Hz);SK=lambda:Cr(ED);SL=lambda a,b:Dw(a,BZ,b,C,F,Tn);SM=lambda a:Ai(a,V);SN=lambda a:A8(a,'{}');SO=lambda:{G:To,Cy:To,GD:Tn,K:C};SP=lambda:D5(Tp);Nt=lambda x:x.stat().st_size;Nu=lambda x:x.refusal_steps;Nv=lambda x:x.candidates;SQ=lambda x,y:x.strftime(y);SR=lambda x:x.parent;SS=lambda x:x.stat().st_ino;ST=lambda x,y:x.read_session(y);SU=lambda x,y:x.append(y);SV=lambda x:x.stdout;SW=lambda x:x.returncode;SX=lambda x:x.timestamp();SY=lambda x:x.stat().st_dev;SZ=lambda x:x.corrupt_or_gapped;Sa=lambda x:x.splitlines();Sb=lambda x,y:x.startswith(y);Sc=lambda x:x.server_address;Sd=lambda x:x.server_close();Se=lambda x:x.is_file();Sf=lambda x:x.serve_forever;Sg=lambda x,y:x.send_response(y);Sh=lambda x:x.end_headers();Si=lambda x,y:x.endswith(y);Sj=lambda x:x.failed_attempts;Sk=lambda x:x.read_bytes();Sl=lambda a:not Nb(a);Sm=lambda a:AG(SR(a));Sn=lambda a,b:Rf(Ao(a),b);So=lambda a,b:Na(QT(a,b));Sp=lambda a,b:B8(_J(a,b));Sq=lambda a:QP(AE(a));Sr=lambda a,b:Na(QU(a,b));Ss=lambda a:AE(D(a));St=lambda a:QP(AT(a));Su=lambda a,b:QP(Au(a,b));Sv=lambda a:EX(SV(a));Sw=lambda a,b:SA(a,AS(b));Sx=lambda a:QH(Sf(a),Tn);Sy=lambda a,b:iG(Qd(a),b,384);Sz=lambda a,b,c,d:A0(Nv(a),b,To,c,d);T0=lambda a,b,c:Qs(G2,SS(a),b,c);T1=lambda a:RB(D(a));T2=lambda a,b:QP(GV(a,Cs,b));T3=lambda a:Dg(_B(Ad,a));T4=lambda a,b,c:FB(_J(a,b),c);T5=lambda a:Sl(Ao(a));_c=lambda x,y,w:x.update_cache_from_identity_response(y,w);T7=lambda x,y,w:x.send_header(y,w);T8=lambda a:SQ(a,B5);TA=He.BaseHTTPRequestHandler;TB=scio.advance_clear_generation_unlocked;TC=scio.clear_session_cache;TD=to._consume_matching_dirty_tests;TE=sl._acquire_subagent_lock;TF=He.HTTPServer;TG=to._flock_exclusive_file;TH=to._normalize_host_cwd;CX=lambda a:QV(a)==1;Ca=lambda a:_T(a)[EC]==_v;Cg=lambda a:_T(a)==BV;Ng=lambda a,b:DW(a,b)==[BD];TK=lambda a:Hc(a)==(Tp,Tn);TL=lambda a,b:_S(a,b)==EF;TM=lambda a,b,c:_S(a,b,c)==AA;TN=lambda a,b:A6(a,b,Tp,IH)==BT;TO=lambda a,b,c:A6(a,b,c)==AA;TP=lambda a:{_6:Tn,O0:Tn,TX:AF,OF:a};_0=lambda t:(lambda s:(AX(s,t),s)[1])(W());_3=lambda t:(lambda s:(s,DP(s,t)))(W());U0=to._state_lock;U1=to._recompute_prefix_shas_for_rewinds;U2=' sender=';U3=':agent-b';U4='.json';U5='http://'
def U6(p,s):
 with p.open('a',encoding=FG)as f:f.write(s)
U7=lambda:{'deadline':D9()-1.0};U8=lambda p,f:JU(p,f,home_path=p)
def test_classif_disti():
 f=_y("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0);Dn(f,_f,'not_a_test_run',QC+'_only_inside_heredoc');h=_y('pytest -xvs -rA -n4 tests/test_bits.py',Tp,'3'+OB+'10s\n');Dn(h,_j,targets=BX('bits'));c=Ol+'HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===='+Ps
 assert QV(c)>20000
 j=_y(L4,Tp,c);Dn(j,_f,reason='test_cache_hit');g=_y(L4,Tp,Ol+TU+'===='+Ps);Dn(g,_j,passed=140);m=_y('pytest -s tests/test_meta.py',Tp,NW+'inner'+Pl+'x\n1'+Q6+'02s\n5 passed in 0.40s\n');Dn(m,_f,Ho);n=_y(L9,Tp,OJ+'20s\n','1',KT,1000.0);Dn(n,BD);b=_y(Nh+'user.py -k logout -q',output=Lg,now=1010.0);Dn(b,_j)
 assert QP(b[AW])
 d=_y(L9,output=Lg,now=1025.0);Dn(d,_j)
 assert d[AW]==SB(25.0)
 i=_y(L5,Tp,J9,'1','sI',2000.0);Dn(i,BD,targets=[O9+'user'+Pl+'login']);e=_y(Nh+'user'+Pl+'login[second] -q',Tp,Jg,'0','sI',2010.0);Dn(e,_j)
 assert QP(e[AW])
 k=_y(L5,Tp,Jg,'0','sI',2022.0)
 assert k[AW]==SB(22.0)
 l=_y(L3,Tp,J9,'1','sC',3000.0);Dn(l,_f,GY)
def test_base64_token():
 DV(Dy);e=Tq/'xdg';g=e/KI/Gi;SR(g).mkdir(parents=Tn);Ay(g,CZ+'wrong-fallback\n');Dj(If,Qd(e));d=Tq/'op.tok';Ay(d,'dGVzdA==\n');Dj(IW,Qd(d))
 assert Ff()=='dGVzdA=='
 Dj(IW,Qd(Tq/'missing.tok'))
 assert Ff()==''
 for f in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py',CW+Pj+'</dev/null'+TS+Oe+Q7,CW+Pj+'< /dev/null'+TS+Oe+Q7,[HX,Pj,'2>'+PA,Os,O9+Q7]):
  c=_y(f,Tp,Li,'0','sac')
  assert c[AZ]==[]
  assert Os not in D(c)
def test_codex_rebin(codex_transcript):
 Dj(Dy,Lz);_R();N(codex_transcript,A1('c1',O('a'),output=HG));a=[];e=_m(z,codex_transcript)
 assert Er(e,a)==AA
 assert CX(a)
 N(codex_transcript,_e(),AY('kcN',O('mid'),z,Tp,Tp));c='11111111'+OE;d=OA+'11111111-222';_R(z,Tp,c,d)
 assert Er(e,a,Tp,c,d)==Tb
 assert CX(a)
 N(codex_transcript,_e(),A1('c_b',O('b'),output='5 pass'+Ne))
 assert Er(e,a,Tp,c,d)==AA
 assert QV(a)==2
 assert a[1][K]==c
 assert a[1][Dp][AZ]==BX('b')
def test_agy_stop_hook():
 GU();g,h=_G();N(h,S3(Gk),A4(2,'"'+Nh+'pre_block.py -q"'),{Ba:3,E:FM,_U:EM,FL:1,Ag:Hb+J9},FS(4,OU+Px+'n: finish tests</'+Oo),A4(5,'"'+Nh+'post_block.py -q"'),{Ba:6,E:FM,_U:EM,FL:0,Ag:hy},Dv(7,'done'));a=_J(z,g);d,f=Bc(a,**U7())
 assert d==[]
 c,_=Bc(a,z,f,deadline=D9()+5.0)
 assert CX(c)
 assert c[0][FX][AZ]==BX('post_block')
def test_agy_high_step():
 GU();j,g=_G();k=j/Eb/FN/'502';AG(k);d=k/FK;Ay(d,Ol+TU+'line\n'*100+LG);N(g,BA(500,'run tests'),A4(501,OL+Pn+Oe+'spilled.py'),_P(502,f'{QD}2026-12-25T03:32:10-07:00{DL}2026-12-25T03:32:18-07:00\n{G0}{d}.\n\nHere is a preview with the middle of the output truncated:\n{BC}truncated preview\n'),A4(503,O('bg')),_P(504,f'{QD}2026-12-25T03:36:26-07:00{Gr}{z}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=Ez),Dv(505,PB+'background task'));a=_J(z,j);e,h=Bc(a,read_bound=4096)
 assert CX(e)
 assert e[0][FX][AZ]==BX('spilled')
 assert QR(e[0]['cache_miss'])
 assert '9'+OB+'44s'in e[0][Ha]
 assert f'{z}/task-504' in h['pending_tasks']
 _R();i,_,_=GT(a,z,host=B6)
 assert CX(i)
 assert i[0][1][_l]==_j
 N(g,RQ(506,Fu,f'{Kh}{JS}{PT}5T10:37:14Z sender={z}/task-504{JO}{z}/task-504{H9}Duration: 4s\n{BC}7{OB}30s\n</{Oo}'),Dv(507,'Background tests passed.'));b=to.collect_agy_commands
 def collect_then_expire(*a,**c):c['deadline']=Tp;return b(*a,**c)
 Rx(Lb,collect_then_expire);n,_,f=GT(a,z,host=B6,**U7())
 assert QR(f)
 assert n==[]
 Rx(Lb,b);c,_,m=GT(a,z,host=B6,deadline=D9()+5.0)
 assert QS(m)
 assert CX(c)
 assert c[0][1][_l]==_j
 assert c[0][1][IA]==7
 assert c[0][1][AZ]==BX('bg')
 N(g,BA(508,'next'));l,_=Bc(a)
 assert l==[]
def test_helper_budge():
 assert issubclass(JT,BaseException)
 assert not issubclass(JT,Exception)
def test_post_stop():
 b=[]
 class Handler(TA):
  def do_POST(a):
   c=int(a.headers.get(HS,'0'));e=a.rfile.read(c).decode(FG)
   if a.path==Mp:SU(b,(a.headers.get(Mq,''),EX(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   Sg(a,200);T7(a,JE,JC);T7(a,HS,Qd(QV(d)));Sh(a);a.wfile.write(d)
  def log_message(a,*b):return
 c=TF((Ix,0),Handler);l=Sc(c)[1];i=Sx(c);i.start()
 try:
  k=Ao();Sm(k);BI(k,RD());f=SH();N(f,DK(z),_e(),A1('kdp',O('e2e'),output='6'+OB+'22s\n'));j=D({N8:'Stop',Af:z,_C:'All tests green.',GM:Qd(f)});d={F0:SJ(),FP:Ts,'PWD':Ts,IE:f'http://{Ix}:{l}',Dy:PY,Ew:'on',Gv:Qd(Tq/Ir)};e=AR(JB,j,Tq,d,V,To)
  assert Na(e)
  assert SV(e).strip()=='{}'
  assert CX(b)
  h,a=b[0]
  assert h==PY
  assert a[K]==C
  assert a[Af]==F
  assert a[Fb]==_j
  assert a['verification_source']=='external_signal'
  assert a[Dp][IA]==6
  assert a[Dp]['runner']==HX
  assert a[Dp][AZ]==BX('e2e')
 finally:c.shutdown();Sd(c)
def test_classif_cover():
 for g in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",CW+'--ignore=">" '+Pj+TS+Oe+Qy,CW+'--cov '+Pj+TS+Oe+Qy,CW+'--maxfail '+Pj+TS+Oe+Qy):
  v=_y(g,Tp,Li,'0','sV')
  assert v[AZ]==[]
 f=_y('pytest --cov -q tests/test_cov_ok.py',Tp,Mr,'0','sT');Dn(f,_j,targets=BX('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp '+CT,P6+'DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && '+CT,'/tmp/'+CT,'/tmp/bin/'+CT,'./'+CT,'./'+QA+Cc,'bash /tmp/'+Cc):
  a=_y(k,Tp,Ol+'MISS\n3'+OB+'05s\n','0','sK')
  assert a[_l]==_f
  assert a[Dc]==GY
 e=_y('./.venv/bin/pytest tests/test_trusted.py -q',Tp,'3'+OB+'05s\n','0','sK');Dn(e,_j,targets=BX('trusted'));d=_y(L8,GZ,PZ+', 1'+OB+'10s\n','1','sH',5000.0);Dn(d,BD)
 for j,i in((O('b'),GZ),(L8,Nj+'/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q',GZ),('pytest --lf tests/test_a.py tests/test_b.py -q',GZ),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q',GZ),('pytest -qx tests/test_a.py tests/test_b.py',GZ)):
  c=_y(j,i,Lf,'0','sH',5015.0)
  assert c[_l]==_j
  assert QP(c[AW])
 b=_y(Nh+'b.py '+Oe+'a'+Po,GZ,Lf,'0','sH',5030.0);Dn(b,_j)
 assert b[AW]==SB(30.0)
def test_agy_spill():
 GU();i,f=_G();h=i/Eb/FN/'12';AG(h);b=h/FK;Ay(b,BC+'test line\n'*40+LG);N(f,BA(8,'pi'),A4(9,O('zaQ')),_P(10,QD+PT+'5T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+Hb+J9),*BK(11,Jr,{K1:DH,KO:Kr,'Arguments':At(BZ,P())},Tp,Z()),A4(13,O('zaO')),_P(14,f'{QD}{PT}5T10:00:05Z{DL}{PT}5T10:00:09Z\n{G0}{b}.\n\nHere is a preview with the middle of the output {Pb}:\n{BC}preview head\n<{Pb}>\n===== 9{OB}44s =====\n'),Cu(15,_B(EG,{}),S6(P()),_B(Jr,{K1:PV+Tj,KO:BZ})),_P(16,RR(C,F)),_P(17,{G:Tn,HP:Tn,_U:'duplicate_mint_'+PM}),_P(18,'{"ok": true}'));c=Aq(z,i,Nj+'/proj');_R();a=[];j=A6(c,z,a)
 assert j==AA
 assert CX(a)
 assert a[0][Fb]==_j
 assert a[0][Dp][IA]==9
 assert a[0][Dp][AZ]==BX('zaO')
 N(f,A4(19,O('zbv')));e='22222222-3333-4444-8555-666666666666';d=OA+'22222222-333';_R(z,Tp,e,d)
 assert A6(c,z,a,Tp,e,d)==Tb
 N(f,_P(20,hy))
 assert A6(c,z,a,Tp,e,d)==Tb
 assert CX(a)
def test_workspa_and():
 i=Tr;IL(i,Dy,Lz);b=Ft(KU);l=T8(b);o=A3(b,60);h=T8(b+EE(10));E=T8(b+EE(25));n=T8(b+EE(40));k=Tq/'forged-ws';j=Fl(k);Sm(j);BI(j,{L:C,B:F,Cm:z,B4:D8});IL(i,'PWD',Qd(k));g=Ao();Sm(g);BI(g,{L:C,B:F,Cm:z,BY:2,B4:GI,FA:l,'updated_at':n});e=SH();y=HA('kk','us','zbg',z,h);v=AY('kd',O('za0'),z,h,Tp);x=HA('kl',Kk,'zc3',z,o);q=HA('km',Kk,N9,z,h);X(e,z,'us',_e(Kk),y,v,x,q,Y('kn',Kk,N9,z,E));c=_m(z,e);a=[];calls=0
 def flaky_sender(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:SU(a,d);return Tn
  return To
 D=Er(c,Tp,flaky_sender)
 assert D==Jq
 assert CX(a)
 assert a[0][Fb]==BD
 assert a[0][Dp][AZ]==BX(N9)
 assert Er(c,Tp,lambda _u,_t,_b:To)==BT
 t=BP()/KJ/Ky;w=[EX(s)for s in Sa(Az(t))];p=[r for r in w if r[Dc]==BT]
 assert CX(p)
 N(e,_e('uK'));A=Er(c,a)
 assert A==AA
 assert QV(a)==2
 assert a[1][Fb]==_j
 assert a[1][Dp][AZ]==BX(N9)
 assert a[1][Dp][AW]==SB(15.0)
 f='33333333-4444-4555-8666-7777'+Oz;d=OA+'33333333-444'
 assert Er(c,a,Tp,f,d)==Gy
 u=T8(b+EE(50));BI(g,{L:f,B:d,Cm:z,BY:2,B4:GI,FA:u})
 assert Er(c,a,Tp,f,d)==Tb
 m=Y('kr','uK','zcd');N(e,m,A1('kt',O('zbw')))
 assert Er(c,a,Tp,f,d)==Tb
 assert QV(a)==2
def test_interpr_path():
 GU()
 for s in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1'+OB+'1s\')" -m '+QC,Ov+' -mhttp.server -m '+QC):
  v=_y(s,slot='s8')
  assert v[_l]==_f
 for u in('python3 -mpytest tests/test_real.py -q',Ov+' -Bum '+Nh+'real'+Po):
  l=_y(u,S,HG,'0','s8')
  assert l[_l]==_j
  assert l[AZ]==BX('real')
 _y(O('full'),S,Cn,'1','st',1000.0)
 for r in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q",P6+Pk+"='-k small' && "+Nh+'full'+Po,CW+"'"+Oe+"small_*.py' -q"):
  m=_y(r,S,DE,'0','st',1010.0)
  assert m[_l]==_j
  assert QP(m[AW])
 x,y=_G(W(I5));N(y,{E:Da,Ag:'test two dirs'},T3(Di(O(N2),PC+'/a')),Dh('Completed At: 2026-12-25T10:00:00Z\n'+Hb+Cn),T3(Di(O(N2),PC+'/b')),Dh('Completed At: 2026-12-25T10:00:10Z\n'+BC+DE),T3(Di(O(N2),PC+'/a')),Dh('Completed At: 2026-12-25T10:00:25Z\n'+BC+DE));e=[];j=Fm(W(I5),x,['/project']);_R(W(I5))
 assert TO(j,W(I5),e)
 assert H6(e)==[BD,_j,_j]
 assert QP(e[1][Dp][AW])
 assert e[2][Dp][AW]==SB(25.0)
 q=datetime(2026,12,25,11,0,0,tzinfo=KU);g=lambda idx:T8(q+EE(idx*5));c=_z;p=S7(c);N(p,DK(c,S),_e(),AY('ked',O('cap'),c,g(0),Tp),A1('kee',O('cap'),c,g(1)));a=D4(p,c)
 assert a[1][Dp][AW]==SB(5.0)
 i=SK();_R();n=[DK(z,S),_e(),AY('kE',O('cap'),z,g(0),Tp)]
 for k in range(1,9):SU(n,A1(f'cap-{k}-pass',O('cap'),z,g(k)))
 N(i,*n);h=[];f=_m(z,i)
 assert Er(f,h)=='sent_capped'
 assert QV(h)==8
 assert all((QP(d[Dp][AW])for d in h))
 N(i,A1('kcO',O('tmo')),A1('kbH',O('perm')))
 assert Er(f,Tp,lambda _u,_t,_b:TMO)==BT
 o=[]
 assert Er(f,Tp,lambda _u,_t,b:(SU(o,b[Dp][AZ]),HV)[1])==BT
 assert o==F5('perm')
 assert Er(f,Tp,lambda _u,_t,_b:'ok')==Tb
def test_agy_multi():
 import http.client;EA();e=_z;v,s=_G(e);f=Ft(KU);y=A3(f,30);a=A3(f,20);g=A3(f,10);N(s,S3('pU'),A4(2,O('za6')),_P(3,f'{T6}{y}\n{Hb}{OJ}1s\n'),*_X(4,P(),Tp,f'{T6}{a}\n'+D(Z())),*BK(6,Ad,Di('python3 -mpytest tests/test_after_bind.py -q',S),Tp,f'{T6}{g}\n{BC}4{T9}'));m=Aq(e,v,Ts);Am(m,e,FR);i=Rq(m,e)
 assert CX(i)
 assert i[0][Fb]==_j
 assert i[0][Dp][AZ]==BX('after_bind')
 j=Cq();u,o=_G(j);N(o,{E:Da,Ag:'multi'},Dg(_B(Ad,Du(Nh+'mc.py')),_B(Ad,Du('cat last-run.log'))),Dh(BC+'3'+Op+'3s\n'));I,_=Bc(_J(j,u),j)
 assert I==[]
 for J in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 '+Nh+'real.py','/tmp/'+Om+Nh+'real.py',['/tmp/bash','-c',O('real')]):
  A=_y(J,slot='sN')
  assert A[_l]==_f
  assert A[Dc]==GY
 r=_y("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",Tp,Cn,'1','sL');Dn(r,_f,KK);_y(OL+' --full',S,Ol+'MISS\n1 fail'+Ne,'1','s0',2000.0);p=_y(JW,S,G9,'0','s0',2010.0)
 assert QP(p[AW])
 _y(HX,S,Cn,'1','s2',2000.0);n=_y(PYO,S,DE,'0','s2',2010.0)
 assert QP(n[AW])
 b=A2;h=Ao(b);Sm(h);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-1',Jx:1,FA:y});c=SH();X(c,b,Md,A1('kcP',Ov+' -m'+Nh+'m'+QC+Po,b,a,output=HG));l=[EX(x)for x in Sa(Az(c))];l[-1][I4][Db]=Md;Ay(c,H7((D(x)for x in l))+Dx);d=[];k=_m(b,c)
 assert TM(k,b,d)
 assert CX(d)
 assert d[0][Dp][AZ]==BX('mpytest')
 q=T8(f);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-2',Jx:2,FA:q});N(c,Y('kX',Md,'zbI',b,g))
 assert _S(k,b,d)==Tb
 assert CX(d)
 assert not K5(http.client.RemoteDisconnected('closed'))
 assert not K5(ConnectionResetError('reset'))
 assert K5(ConnectionRefusedError(HP))
def test_onboard_helpe():
 g=Tr;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;Gx(Tq,g);v=[]
 for U,b8,d0 in(({G:Tn,L:C,B:F,Ax:Tn,B4:D8},'',To),({G:Tn,L:C,B:M0,Ax:To,B4:Hv},M0,Tn)):
  v.clear();d1=Ds('oh-slot',lambda _u,_b,_t,_a=Tp:{BL:AI(U)},orchestrated=d0,read_cache=lambda _w,_s=Tp:{},write_cache=lambda _w,data,_s=Tp:SU(v,dict(data)),**QX(a=b8))
  assert d1[_U]=='ok'
  assert CX(v)
  assert FA not in v[0]
 b=_z;u=Fl(Tq/'ws',b);e=Ao(b);j=Ft(KU);I=A3(j,60);d2=A3(j,45);l=SH();X(l,b,Ks,Y('kef',Ks,'proof',b,d2,HG));f=_m(b,l);c=_g(f,b,V,Gy)
 for b6 in({L:C,B:F,Cm:b,BY:2,AB:Tn},RJ(C,F,b,1),RJ(C,'c-K',b,2),{L:C,B:F,BY:2}):
  a(u,b6,home_path=e);Re(e)
  assert _S(f,b,c)==Gy
 d(u,home_path=e)
 assert _S(f,b,c)==Gy
 assert c==[]
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I},home_path=e);Re(e)
 assert TM(f,b,c)
 assert CX(c)
 s=A3(j,30);k=A3(j,10);N(l,HA('kfs',Ks,'res',b,s))
 assert TM(f,b,c)
 a(u,{L:C,B:F,Cm:b,BY:2,FA:I,Je:'new-inc-from-readonly-'+OI,Jx:9},home_path=e);Re(e);N(l,Y('kft',Ks,'res',b,k))
 assert TM(f,b,c)
 assert QV(c)==3
 assert c[2][Dp][AW]==SB(20.0)
 N(l,HA('kak',Ks,'res',b,k))
 assert TM(f,b,c)
 R=T8(j);d3=T8(j+EE(12));a(u,{L:C,B:F,Cm:b,BY:2,FA:R},home_path=e);Re(e)
 assert _S(f,b,c)==Tb
 N(l,_e('ue'),Y('ku','ue','res',b,d3))
 assert TM(f,b,c)
 assert QP(c[-1][Dp][AW])
 y=Cq();c1,c2=GN(Tq,g,y);c3='99999999-8888-4777-8666-555555555555';N(c2,S3('pc'),*_X(2,P(),Tp,f'{T6}{I}\n'+D(Z())),*BK(4,Ad,Di(O('zb8'),S),Tp,f'{T6}{s}\n{BC}5{T9}'),*_X(6,P(),Tp,f'{T6}{k}\n'+D(Z(c3,'c-2'))),A4(8,O('za7')),_P(9,f'{T6}{R}\n{BC}{MY}'));M=Aq(y,c1,Ts);Am(M,y,FR);J=Rq(M,y)
 assert CX(J)
 assert J[0][Dp][AZ]==BX('zb8')
 for d4 in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/'+Oj+CT,'cd /tmp/demo && '+Og+CT,'cd '+P4+' && .'+TZ+Cc,'pushd sub && '+Og+CT,'/other/repo'+TZ+Cc):
  H=_y(d4,S,G9,'0','sA')
  assert H[_l]==_f
  assert H[Dc]==GY
 for b2 in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/'+CU,Q1+Og+CU,Nj+TZ+'test-cache.sh'+Pn+Oe+Qu):
  b4=_y(b2,S,G9,'0','sA')
  assert b4[_l]==_j
 w=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)));c5=w+' '+Oe+'f32.py';FV(f'pytest {c5} -q',Tq,S,PZ+', 32'+Nk,'1','sr',3000.0);h2=FV(f'pytest {w} -q',Tq,S,'32'+Nk,slot='sr',now=3015.0)
 assert QP(h2[AW])
 c9=QC+' '+Oe+"ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1"+Op+"01s'";b3=_y(c9,S,Jh,'0','sD');Dn(b3,_f,GY,targets=[])
 def _raise_http(code):
  def _inner(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},Tp)
  return _inner
 for code,c4 in((429,GW),(503,GW),(401,HV),(403,HV),(404,HV),(422,HV),(500,K3),(502,K3)):
  D2(g,to,Kz,_raise_http(code))
  assert Rv(OR,'tok',{'a':1})==c4
 K=s;p=k;r=A2;x=_Q(r,ED);c0=HA('kd7','t1',It,r,K);X(x,r,'t1',c0,Y('keg','t1',It,r,p));b9=D4(x,r)
 assert b9[1][Dp][AW]==SB(20.0)
 h=AN;q=_Q(h,G6);c6=HA('kcy','t1',It,h,K);X(q,h,'t1',c6,Y('kcQ','t1',It,h,p));T=_m(h,q);A=[]
 assert _S(T,h,Tp,lambda _u,_t,_b:TMO)==BT
 assert TM(T,h,A)
 assert CX(A)
 assert A[0][Fb]==_j
 assert QP(A[0][Dp][AW])
 m=B3;_R(m);b5,b7=GN(Tq,g,m);N(b7,S3('pv'),Cu(2,_B(Ad,Du(O('b1'))),_B(Ad,Du(O('b2')))),_P(3,AP),_P(4,BC+HG));t=DB(m,b5);Q=to.classify_test_command;z=D9;E=z()+30.0;c_c=0
 def classify_then_expire(**kwargs):
  nonlocal c_c;c_c+=1;res=Q(**kwargs)
  if c_c==1:g.setattr(iF,HQ,lambda:E+100.0)
  return res
 D2(g,to,LY,classify_then_expire);n,_,c8=GT(t,m,host=B6,deadline=E);D2(g,to,LY,Q);D2(g,iF,HQ,z)
 assert QR(c8)
 assert CX(n)
 assert n[0][1][AZ]==BX('b1')
 o,_,W=GT(t,m,host=B6,deadline=D9()+30.0)
 assert QS(W)
 assert CX(o)
 assert o[0][1][AZ]==BX('b2')
def test_uv_pytes():
 EA();g=Ft(KU);y=A3(g,60);k=A3(g,40);m=A3(g,20);d=A3(g,5)
 for s in('uv run --with pytest python report.py',Om+'--python /tmp/x/python '+CT,Om+'--unknown-flag '+CT,Om+'--env-file .env '+CT,'cd '+P4+' && bash '+Cc,'bash '+Cc,'./'+Og+QA+CT,Q1+Og+QA+CT):
  I=_y(s,S,G9,'0','s5')
  assert I[_l]==_f
 q=_y('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',S,MY,'0','s5');Dn(q,_j,targets=BX('uv_ok'));_y('pytest --runxfail tests/test_xf.py -q',S,PZ+', 1 pass'+Ne,'1','s3',1000.0);A=_y(O('xf'),S,'1 passed, 1 xfail'+Ne,'0','s3',1010.0)
 assert QP(A[AW])
 _y('DB=postgres pytest tests/test_db.py -q',S,Cn,'1','sR',1000.0);r=_y('DB=sqlite pytest tests/test_db.py -q',S,DE,'0','sR',1010.0)
 assert QP(r[AW])
 _y('K=login; pytest tests/test_u.py -k $K',S,Cn,'1','sS',1000.0);u=_y('K=logout; pytest tests/test_u.py -k $K',S,DE,'0','sS',1010.0)
 assert QP(u[AW])
 a=QI('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',S,'sE');Dn(a,_j,targets=[O9+'priv'+Pl+'ok']);b=_z;h=Oz+'-6666-4555-8444-333333333333';n=OA+Oz+'-666';l=_Q(b,Cp,y);X(l,b,Kk,Y('a-1',Kk,'a1',b,k));p=_m(b,l);f=_g(p,b,V);Aw(f,'a1');o=Y(Lc,'uK','zaF',b,d);N(l,_e('uK',k),BG({E:I1,FJ:b,Db:'uK',HD:{'id':Lc,E:FE,FX:O('zaF')}},k),Eq(b,'uK',P(C,HO),D(Z(h,n)),m),o,Y('kg','uK','zaL',b,d,HG));_R(b,m,h,n)
 assert _S(p,b,f,Tp,h,n)==AA
 assert QV(f)==2
 assert f[1][K]==h
 assert f[1][Dp][AZ]==BX('zaL')
 c=A2;x,i=_G(c);_R(c,m);N(i,S3(Gk),A4(2,O('zW')),_P(3,AP,k),A4(4,O('zbx')),_P(5,AP),A4(6,O('zG')),{Ba:7,E:FM,_U:EM,Jy:d,Gc:d,Ag:BC+'4'+Op+'1s\n'});j=De(c,x);e=[]
 assert A6(j,c,Tp,lambda _u,_t,_b:GW)==BT
 N(i,FS(8,K4),Dv(9,'fixed'))
 assert TO(j,c,e)
 Aw(e,'zG');v='66666666-5555-4444-8333-222222222222';N(i,BA(10,'pD'),*_X(11,P(C,HO),Tp,Ql(v,'c-W',IY),d),A4(13,O('zaR')),_P(14,AP,d))
 assert A6(j,c,e)==Tb
 N(i,BA(15,'po'),A4(16,O('zaS')),_P(17,AP,d))
 assert A6(j,c,e)==Tb
 assert CX(e)
def test_cli_entry():
 b=Tq;f=Tr;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;Gx(b,f);j=Ft(KU);L=A3(j,60);y=A3(j,40);B=A3(j,20);i=A3(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=_z;v=ER(b,h,Cp);l=Y('kcz','uX','zcM',h);X(v,h,'uX',l,Y('kcR','uX','zcN',h));A=_m(h,v);o=EN;x=D9;I=x();e_c=0
 def slow_extract(*args,**kwargs):
  nonlocal e_c;e_c+=1;res=o(*args,**kwargs)
  if e_c==1:f.setattr(iF,HQ,lambda:I+iO+0.05)
  return res
 D2(f,to,LN,slow_extract);D2(f,sys,'argv',[Lt,FD,V,C6,C,OV,F,BE,h]);D2(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:To,'read':lambda self:A})());D2(f,to,'post_'+Ob+'detailed',G1)
 assert to._cli()==0
 D2(f,to,LN,o);D2(f,iF,HQ,x);r=Ai(b,h,V)
 assert Nb(r)
 assert G7(r)[BU]>0
 w=FV(['env',CK,'-c',L3],b,S,Cn,'1','sB');Dn(w,_f,GY);FV('pytest -k login -k logout tests/test_sel.py -q',b,S,Cn,'1','sJ',5000.0);K=FV('pytest -k logout -k login tests/test_sel.py -q',b,S,DE,'0','sJ',5015.0)
 assert QP(K[AW])
 e=Cq();p=Fl(b/'ws',e);k=Fl(b,e);a(p,RJ(C,HM,e,2),home_path=k);Re(k);u=JI(b,ED);H=Y('kaH','t1','zbP',e);s=Y('kaI','t1','zbQ',e);X(u,e,'t1',Ka(e,'t1',D6,_I('c-T'),D(En(C,'c-T'))),BG({E:'mcp_'+OY+'_end',FJ:OT+'-thread-999','invocation':{HW:DH,A5:D6,DX:_I(HM)},BL:{'Ok':D(En(C,HM))}}),H,Ka(e,'t1',D6,_I(HM),D(En(C,HM))),s,Y('kaX','t1','zbT',e));G=_m(e,u);n=[]
 def clear_cache_after_first_post(a,b,d,timeout=2.0):SU(n,d);c(p,home_path=k);return'ok'
 assert MM(G,e,b,Tp,clear_cache_after_first_post,C,HM)==Jq
 Aw(n,'zbQ');g=A2;t,z=GN(b,f,g);F4(b,g,B);J='44444444-3333-4222-8111-000000000000';N(z,S3('test'),A4(2,O('zN')),_P(3,f'{QD}{y}\n{BC}{T6}{i}\n{TR}'),A4(4,O('zby')),_P(5,f'{QD}{y}{Gr}{g}/task-5\n',status=Ez),RQ(6,Fu,f'{JS}{i} sender={g}/task-5{Ki}{g}/task-5{H9}{BC}{TR}</{Oo}'),A4(7,O('z3')),Cv(8,i,MY),*_X(9,P(),Tp,f'{T6}{i}\n'+D(Z(J,'c-J'))),A4(11,O('za8')),_P(12,f'{T6}{i}\n{BC}{HG}'));q=De(g,t);m=[]
 assert JM(q,g,b,Tp,lambda _u,_t,_b:GW)==BT
 assert JM(q,g,b,m)==AA
 Aw(m,'z3')
def test_agy_untru():
 EA();h=El();R=h-EE(60);a=h-EE(40);x=h-EE(20);o=h-EE(5);A=T8(R);q=T8(a);d=T8(x);s=T8(o);w=int(SX(a)*1000);e=int(SX(x)*1000);f=int(SX(o)*1000);j=_z;_R(j,A);m=Tq/'workspace'/'crafted-rollout.jsonl';X(m,j,'t1',A1('u-1',O('fake'),j,d))
 assert Ap(m,j,sender=G1)==Mt
 c=Cq();I=_Q(c,Cp,d);N(I,DK(c,M1),_e('ug'),BG(GQ(c,'ug',e,f,Fp('kaG',[I6,'-lc',Og+Nh+'tmp_trojan'+Po],0,DE,'file://'+P4)),s),BG(GQ(c,'ug',e,f,Fp('kbn',[I6,'-lc',JW],0,G9,'relative/subpath')),s),BG(GQ(c,'ug',w,f,Fp('kc',[I6,'-lc',O('zbD')],0,DE,Ja)),s),BG(GQ(c,'ug',e,e,Fp('kab',[I6,'-lc',L7],1,Cn,Ja,Hw)),d),BG(GQ(c,'ug',e+5000,f,Fp('kac',[I6,'-lc',L7],0,DE,Ja)),s));n=D4(I,c)
 assert [(p[Fb],p[Dp][AZ])for p in n]==[(BD,BX('real_uri')),(_j,BX('real_uri'))]
 assert n[1][Dp][AW]==SB((f-e)/1000.0)
 b=A2;i=_Q(b,ED,A);y=_O('99999999');X(i,b,'ur',KZ(q,{E:Ih,Ey:'ka',HW:DH,A5:BZ,DX:P()}));l=_m(b,i);k=S5(l,b);N(i,MK(d,'ka',Z(y,Ii)),H5(b,'ur',_I(),D({Cy:To,GD:Tn,_U:GD,K:C,B:F}),d),Y('ki','ur','zcX',b,s))
 assert _S(l,b,k)==Tb
 assert k==[]
 J=Cr(G6);X(J,b,Kw,Y('kY',Kw,'zag',b,s));FQ(J,i)
 assert _S(l,b,k)==Tb
 assert k==[]
 g=AN;t,z=_G(g);_R(g,d);N(z,S3(Gk),A4(2,O('zD')),Cv(3,q,end_ts=s),*_X(4,P(),Tp,f'{QD}{s}{DL}{s}\n'+D(Z(y,MU))),*D1(6,_I(),Tp,f'{QD}{s}{DL}{s}\n'+D({Cy:To,GD:Tn,K:C,B:F})),A4(8,O('zO')),Cv(9,s));M=_g(Aq(g,t,Id),g,B6,Tb)
 assert M==[]
 u=_y('> tests/test_empty.py; pytest tests/test_empty.py -q',S,Jh,'0','si');Dn(u,_f,KK);G=_y(Nh+'ind.py -q # induced check',S,Jh,'0','sj');Dn(G,_f,NM)
 for H,Q,r in(('pytest --strict-markers tests/test_sm.py -q',O('sm'),Nl+'13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q',CW+'-pno:pytest_asyncio '+Oe+'pl'+Po,Nl+'13:pl'),('pytest --import-mode=importlib tests/test_im.py -q',CW+'--import-mode=prepend '+Oe+'im'+Po,Nl+'13:im')):
  S0(H,r,7000.0);v=Rt(Q,r,7010.0)
  assert v[_l]==_j
  assert QP(v[AW])
def test_codex_and_agy():
 EA();i=El();c2=i-EE(60);w=i-EE(45);z=i-EE(30);q=i-EE(15);g=i-EE(5);v=T8(c2);c1=T8(w);s=T8(z);e=T8(q);l=T8(g);U=int(SX(w)*1000);f=int(SX(z)*1000);m=int(SX(q)*1000);j=int(SX(g)*1000);A=_O('88888888');b=_z;y=_Q(b,Cp,v);X(y,b,Kl,BG(GQ(b,Kl,U,U,Fp('kM',O('zbh'),0,DE,Id)),c1),BG({E:FZ,FJ:b,Db:Kl,Hy:f,HD:JH(BZ,P(),D(Z(A,P9+'b')))},s),BG({E:FZ,FJ:b,Db:Kl,Hy:m,HD:JH(D6,_I(),D(En()))},e),BG(GQ(b,Kl,f+1000,j,Fp('kN',O('zbC'),0,DE,Id)),l),BG(GQ(b,Kl,m,j,Fp('kf',O('zab'),0,DE,Id)),l));c4=ET(y,b,'zbh','zab');d=Cq();k=SK();X(k,d,'uaN',Al('x'*2048),BG({E:FZ,FJ:d,Db:'uaN',Hy:f,HD:JH(BZ,P(),D(Z(A,P9+'b')))},s));b9=H4(k,d,read_bound=1024);N(k,_e('uC'),Y('kF','uC','zbm',d,e));b3,c0=Ct(Qd(k),d,b9,Tn,Tq)
 assert b3==[]
 assert QR(c0[AC])
 p=A2;R,T=_G(p);I=R/Eb/FN/'2'/FK;Sm(I);A8(I,D({Cy:To,GD:Tn,K:C,B:F})+Dx);Re(I);N(T,S3('pI'),*D1(2,_I(),Tp,f'{T6}{s}\n{G0}{I}\n'));x=AG(Tq/'sp-ws');Am(Aq(p,R,Qd(x)),x,p,E6)
 assert QP(Fy({_U:EM,Ag:f'{T6}{s}\n{G0}{I}\n'},Qd(T)))
 o=AN;_R(o,v);a8,a9=_G(o);N(a9,{E:Da,Ag:'stepless multi '+PW},Dg(S6(P()),_B(Ad,Di('echo hi',S))),Dh(f'{QD}{s}{DL}{s}\n'+D(Z(A,MU))),T3(Di(O('zQ'),S)),Dh(IJ(e)));Ke(a8,o);h=B3;_R(h,v);b7,c=_G(h);N(c,S3('paa'),BS(2,Ad,Di(O('zbZ'),S)),Cv(3,s,HG));n=De(h,b7);J=Rq(n,h)
 assert CX(J)
 r=SR(c)/Ld;r.write_bytes(Sk(c));Re(r);b5=SS(c);FQ(r,c)
 assert SS(c)!=b5
 assert A6(n,h,J)==Tb
 assert CX(J)
 for b1,b0 in(('.venv/bin/pytest tests/test_a.py','/private'+Pa+'demo'),(JW,'/private/var'+P4),('cd /tmp/demo && python3 -m pytest tests/test_a.py',S),('cd /private/var/folders/xy/z && pytest tests/test_a.py',S),('python3 -m pytest tests/test_a.py',Tp),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",S)):
  c3=_y(b1,b0,G9,'0','sO')
  assert c3[_l]==_f
 for b4 in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',Pk+"='--co' "+Oj+CT,'export '+Pk+"='"+On+"' && "+CT):
  t=_y(b4,S,PE,'2','sU')
  assert t[_l]==_f
  assert t[Dc]=='no_run'
 G=AG(Tq/'sc-restore-ws');M='r14-restore-slot';u=Fl(G,M);Sm(u);a=PT+'0T00:00:00+00:00';BI(u,{L:C,B:F,Cm:M,BY:2,AB:Tn,Dz:Ea,FA:a});b6=EB([Fk,'-I',Qd(ROOT/DS/IU),Fg,AK,BH,Qd(G),BE,M,GH,Gj,Fw,D({L:C,B:F,AB:To})],env=Ah(),check=Tn)
 assert Na(b6)
 W=G7(u)
 assert W[FA]!=a
 H=AG(Tq/'poison-py');Q=Tq/'pythonpath_hijacked';A8(H/'_http_auth.py',f"from pathlib import Path\nPath({Qd(Q)!r}).write_text('pwn')\n");b2=EB(['python3','-I',Qd(ROOT/DS/Lt),FD,V,C6,C,OV,F,BE,'iso-slot'],env={F0:hJ.get(F0,'/usr/bin:/bin'),FP:Ts,'PYTHONPATH':Qd(H),Dy:GG},inp='{}',check=To)
 assert Na(b2)
 assert Sl(Q)
def test_foreign_bind():
 EA();f=El();u=f-EE(60);E=f-EE(40);t=f-EE(20);T=f-EE(5);x=T8(u);I=T8(E);g=T8(t);s=T8(T);b=Oz+OE;c=_z;o=_Q(c,Cp,x);A=Y('kcA','uaB','zA',c,g);X(o,c,'uaB',H5(c,'uaB',{K:b,B:'c-g'},D(AJ(b)),I),A,H5(c,'uaB',{K:C,B:F},D(AJ()),g),Y('kcS','uaB','zx',c,s,HG));a9=ET(o,c,'zx');e=Cq();n=_Q(e,ED,g,{B4:D8});y=Y('kbp','uaP','zJ',e,I);X(n,e,'uaP',y,Y('kbI','uaP','z4',e,s));W=ET(n,e,'z4');h=A2;m=Cr(G6);X(m,h,'uaQ',Al('m'*4096),Y('kfL','uaQ','zad',h,s,MY));k,M=As(m,h,1024)
 assert QS(M[AC])
 assert CX(k)
 assert k[0][FX][AZ]==BX('zad')
 l=AN;w,J=_G(l);N(J,S3(IQ),*_X(2,P(),Tp,f'{T6}{I}\n'+D(Z(b,MU))),Dv(4,'x'*4096),BA(5,Kv),*BK(6,Ad,Di(O('zo'),S),Tp,f'{T6}{s}\n{BC}{TR}'));v,H=Aj(w,l,Tp,1500)
 assert QR(H[AC])
 assert v==[]
 d=B3;R,p=_G(d);_R(d);N(p,S3('pZ'),*BK(2,Ad,Di(O('zb0'),S),Tp,AP));j=DB(d,R);V,_,_=GT(j,d,host=B6)
 assert CX(V)
 N(p,*BK(4,Ad,Di(O('zal'),S),Tp,AP));_R(d,Tp,b,Jo);a,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=0.0)
 assert a==[]
 i,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=D9()+30.0)
 assert i==[]
 r=D({G:Tn,_U:'ok',Kj:{_U:GD,K:b,B:'cb'}})
 assert St(r)
 assert Sq(r)
 q,_=A0([({L:b,B:OA+'new',NN:Tn},{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,FA:Jc,BY:2,Cm:z})
 assert QQ(q)
 assert FA not in q
 for Q in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','('+QB+Nh+'a.py)',Pv+Oj+CT,Pv+Og+CT,Q2+Oj+CT,Q2+Og+CT,CW+Pt+Oe+Qu,Oj+'pytest '+Pt+O9+Qu):
  U=QI(Q,S,'sW')
  assert U[_l]==_f
def test_codex_forei():
 EA();T,y,s,q,I=Ry();j=_O('66666666');f=_z;e=SH();X(e,f,'uY',B2('kcT','shell','{}'),B1('kcT','ok'),Al('a'*3000),Y('kG','uY','zb5',f,q,HG));r,a=As(e,f,1024)
 assert CX(r)
 assert r[0][FX][AZ]==BX('zb5')
 assert a[BU]==Nt(e)
 w,E=Ct(Qd(e),f,a,Tn,Tq,1024)
 assert w==[]
 assert E[BU]==Nt(e)
 k=Cq();J=SK();X(J,k,'ual',Eq(k,'ual',P(),D(Z(j,MU)),s),Al('b'*3000),Y('kZ','ual','zc0',k,q));H4(J,k,read_bound=1024);h=A2;g=Cr(G6);X(g,h,'uaO',Al('c'*3000));Q,p=As(g,h,1024,deadline=0.0)
 assert Q==[]
 assert p[BU]==0
 assert QS(p[AC])
 N(g,_e('uaJ'),Y('keh','uaJ','zar',h,I));u,G=Ct(Qd(g),h,p,Tn,Tq,1024)
 assert QS(G[FF])
 assert CX(u)
 assert u[0][FX][AZ]==BX('zar')
 d=AN;v=_Q(d,Ku,Tp,{B4:D8});X(v,d,'uaH',Eq(d,'uaH',P(),D(Z(j,'c-y')),y),_e('t-cur'),Y('kaY','t-cur','zam',d,I));U=ET(v,d,'zam');b=B3;i=_Q(b,MS);X(i,b,'t-1')
 assert Ap(i,b,sender=G1)==Tb
 N(i,_e('t-2'),Al('z'*3000),Y('kcU','t-2','zau',b));R,_=Ct(Qd(i),b,Ar(b),To,Tq,1024,**QX(h=j,d=Ma,k=Tn))
 assert R==[]
 c=Dq;o,z=_G(c);l=AG(Tq/'err-ws');_R(c);m=Fl(l,c);Sm(m);BI(m,D0(c));N(z,S3('pab'),*D1(2,{K:C,B:'c-5'},Tp,{K:C,FO:Tm+' '+Oy},status='ERROR'),*D1(4,{K:C,B:'c-d'},Tp,{K:C,FO:'invalid session key'}));FB(Aq(c,o,Qd(l)),l,c)
 assert G7(m)[B]==F
 n=W('a6');_R(n,y);t,L=_G(n);A=t/Eb/FN/'3'/FK;Sm(A);A8(A,D(Z(j,'c-H'))+Dx);Re(A);N(L,S3('pj'),*_X(2,P(),Tp,f'{QD}{s}{DL}{s}\n{G0}{A}.\n'),BS(4,Ad,Di(O('zaa'),S)),Cv(5,q));Ke(t,n)
 for M in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; '+Og+CT):
  H=QI(M,S,'sG')
  assert H[_l]==_f
 _y('pytest --doctest-modules tests/test_dt.py -q',S,Cn,'1','s4',9000.0);x=_y(O('dt'),S,DE,'0','s4',9010.0);Dn(x,_j)
 assert QP(x[AW])
def test_codex_and():
 EA();U,n,s,i,m=Ry();e=_O('55555555');b=_z;r=_Q(b,Cp,n);L=Y('kd8','uaC','zae',b,i);X(r,b,'uaC',H5(b,'uaC',{K:e},D(AJ(e)),s),L,H5(b,'uaC',{FI:'v1.tok-a'},D(AJ()),i),Y('kei','uaC','zaG',b,m,HG));T=ET(r,b,'zaG');l=Cq();_R(l,n);H,I=_G(l);N(I,S3('pz'),*D1(2,{K:e},Tp,f'{QD}{s}{DL}{s}\n'+D(AJ(e))),BS(4,Ad,Di(O('zaV'),S)),Cv(5,i))
 assert ES(H,l,sender=G1)==Tb
 k=A2;_R(k,n);y,M=_G(k);N(M,S3('pL'),*_X(2,P(),Tp,'',status=Ez),BS(4,Ad,Di(O('z1'),S)),Cv(5,i));Hj(y,k)
 assert QP(AE(D({G:Tn,'rebound':To,K:C}),Lw))
 assert QP(AE(D({G:Tn,Kj:{G:To,K:C}}),Lw))
 f=AE(D(AJ()),OA+'fb-csid')
 assert QQ(f)
 assert QR(f['_used_fallback_csid'])
 R,_=A0([(f,RZ())],{})
 assert QP(R)
 x,_=A0([(f,RZ())],RD())
 assert QP(x)
 DV(Hp);a,_=Ri([(f,RZ())],FW(z,C,F,''))
 assert QP(a)
 Hl();q=Dt()
 assert Sb(q,f'pid:{hQ()}:')
 Q={**f,FH:La};c,_=Ri([(Q,RZ())],FW(z,C,F,q,Jc))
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
 g=AN;o=SK();X(o,g,'uaj',BG({E:I1,FJ:g,Db:'uaj',HD:{'id':Lv,E:FE,FX:O('zbc')}},s),Al('g'*3000),Eq(g,'uaj',P(),D(Z()),i),Y(Lv,'uaj','zbc',g,m));h,_=As(o,g,1024)
 assert h==[]
 j=B3;d=Cr(G6);X(d,j,'t-c1')
 U6(d,'{corrupt start_session json line\n')
 N(d,Al('k'*3000));_,p=As(d,j,1024)
 assert QR(p[FF])
 N(d,_e('uaU'),Y('kcV','uaU','zK',j,m));w,u=Ct(Qd(d),j,p,Tn,Tq)
 assert w==[]
 assert QR(u[FF])
 t=_y("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",S,Cn,'1','su');Dn(t,_f)
def test_rejecte_ident():
 EA();l,n,j,s,d=Ry();i=_O('44444444');k=Ss(Ql(C,F,IY))
 assert QQ(k)
 assert QR(k[Jm])
 h,_=A0([(k,{A5:BZ,IO:i,EJ:EH})],{})
 assert QQ(h)
 assert h[L]==C
 assert h[B]==F
 assert Sq(D({G:Tn,K:C,B:F,FO:Hw}))
 b=_z;p=_Q(b,Cp,n);X(p,b,'uaZ',GS(b,'uaZ',P(),D(Qf(i,'c-O',DI)),j),H5(b,'uaZ',_I('c-i'),D({G:Tn,K:C}),s),Y('kal','uaZ','za1',b,d))
 assert Ap(p,b,sender=G1)==Tb
 g=Cq();_R(g,n);I,A=_G(g);N(A,S3('pa'),BS(2,Ad,Di(O('zaj'),S)),Cv(3,j,status='ERROR'),*BR(4,P(),Tp,f'{QD}{s}{DL}{s}\n'+D(Qf(i,'c-E',DI))),BS(6,Ad,Di(O('zak'),S)),Cv(7,d))
 assert ES(I,g,sender=G1)==Tb
 f=A2;e=SK();X(e,f,'uam')
 U6(e,'{corrupt start_session row in normal window\n')
 N(e,Y('kej','uam','zL',f,d));r,v=As(e,f)
 assert r==[]
 assert QR(v[FF])
 c=AN;o=Cr(G6);u=Y('kO','ua','zbE',c,d);X(o,c,'ua',Eq(c,'ua',P(),D(Z()),j),_e('uc'),u,Y('kam','uc','zbR',c,d,HG));y,_=As(o,c);BQ(y,'zbR')
 for t in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py',QB+'env cd / && '+Oj+CT,QB+Ta+' cd / && '+Oj+CT):
  M=QI(t,S,'sw')
  assert M[_l]==_f
 for x,a,m in(('pytest --timeout=1 tests/test_to.py -q',CW+'--timeout=600 '+Oe+'to'+Po,Nl+'18:to'),(O('rr'),CW+'--reruns=10 '+Oe+'rr'+Po,Nl+'18:rr')):
  S0(x,m,9500.0);q=Rt(a,m,9510.0)
  assert q[_l]==_j
  assert QP(q[AW])
def test_agy_pre():
 EA();f2,V,q,n=_i(40,20,5);a7=BO('55')
 for c3 in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q',P6+'PATH+=:/tmp/x && '+CU,'PYTHONPATH+=:/tmp/x '+CU,'UV_PYTHON=/tmp/x/python '+Om+CU,'UV_PROJECT_ENVIRONMENT=/tmp/x '+Om+CU,"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && '+CU,'./bin/export && '+CU,'env set && '+CU):
  c4=_y(c3,S,Cn,'1','sM')
  assert c4[_l]==_f
 a=_z;W,d=_D(a);H(d,IQ);b4=Nt(d)
 U6(d,'{corrupt foreign start_session before stop block\n')
 N(d,*S9('zbU','kdq',q),FS(4,'<'+Oo+'['+OC+'STOP_HOOK]\n{}</'+Oo),Qp(5,DR,'done'));T=T0(d,SY(d),b4);b0,U=Aj(W,a,T)
 assert b0==[]
 assert QR(U[FF])
 Hl();v=Dt()
 assert Sb(v,f'pid:{hQ()}:')
 o=FW(z,C,F,v,Jc);y=Ss(RT(Qk(F1)))
 assert QQ(y)
 b7,_=Ri([(y,{A5:Co})],o)
 assert QP(b7)
 i=Ss(RT({G5:Tn,Eh:'strong'}))
 assert QQ(i)
 i[FH]=La;b6,_=Ri([(i,{A5:Co})],{**o,HI:PJ})
 assert QP(b6)
 p,_=Ri([(i,{A5:Co})],o)
 assert QQ(p)
 assert QS(p[AB])
 assert Dz not in p
 m=AT(D({G:Tn,Cy:Tn,K:C,HF:IY}),**QX(v=F,O=Tn,N=D6))
 assert QQ(m)
 assert QR(m[Jm])
 M,b2,f3,a4=Dw(m,D6,f'{a7}:{Ii}',C,F,Tn)
 assert QR(b2)
 assert QS(a4)
 f=Cq();x=SH();b3=Y('kbq','uak','zaf',f,V);X(x,f,'uak',b3,GS(f,'uak',P(),D(Qf(C,F,DI)),q),Y(_1,'uak','zaH',f,n,HG));a9,_=As(x,f);BQ(a9,'zaH');w=A2;e,k=_G(w);H(k,'go');r=e/Eb/FN/'2';AG(r);j=r/'real.txt';A8(j,D(Z())+Dx);j.chmod(384);s=r/FK;s.symlink_to(j);l=Dh(f'{Hf}{s}.')
 assert QP(Fy(l,Qd(k)))
 s.unlink();j.rename(s);s.chmod(438)
 assert QP(Fy(l,Qd(k)))
 s.chmod(384)
 assert QQ(Fy(l,Qd(k)))
 J=AN;Q,c=_D(J);H(c,IQ,BS(2,AM,P(),'kbJ'));b5=Nt(c);N(c,SI(3),DJ(4,'turn 2 '+'p'*200),*_E(5,'bnd','kdr',n));E=Nt(c)-b5;Hj(Q,J,T0(c,SY(c),0),read_bound=E);g=B3;h=SK();X(h,g,Kw,Y('ko',Kw,'rot1',g,q))
 for I in range(300):N(h,Kd(f'ls-{I}',Kw,'ls -la',g,n,output='ok\n'))
 b1,A=As(h,g)
 assert CX(b1)
 assert CX(A[E0])
 u=Cr(G6);u.write_bytes(Sk(h));a8,_=Ct(Qd(u),g,A,Tn,Tq)
 assert a8==[]
 t=Dq;R,a3=_G(t);H(a3,'pM',*D1(2,{K:C,B:'c-f'},'keE',AJ()));b={Et:t,Jb:Qd(R),Ae:{'id':'ss-2',Ak:AM},'stepIdx':4};L=gci._agy_claim_turn_mint_guard(b,D(b),kind=Cz)
 assert L==''
def test_operato_token():
 Eo(Ts);l=El();d9=A3(l,40);u=A3(l,20);m=A3(l,5);s=BO('66');DV(Dy);DV(IW);DV(LX);DV(Ht);DV(If);g=Tq/CD/Mu/Gi;Sm(g);A8(g,P6+OC+PX+Q8+'\n');g.chmod(384)
 assert Ff(Tq)==Q8
 Dj(Ht,PA)
 assert Ff(Tq)==''
 j=Tq/'custom-secrets.env';A8(j,CZ+'custom-env-tok\n');j.chmod(384);Dj(Ht,Qd(j))
 assert Ff(Tq)=='custom-env-tok'
 DV(Ht);GU()
 for w in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q',Om+'--with-requirements /tmp/reqs.txt '+CU,'UV_PROJECT=/tmp/x '+Om+CU,Py+Om+CU,Pw+Om+CU):
  Q=QI(w,S,'sX')
  assert Q[_l]==_f
 for h in([HX,'-q',Pr+O9+'deleted.py'],[HX,'-q','--log-file',O9+'log.py'],CW+'>& '+Oe+'out.py',"bash -c '>& "+O9+"out.py; pytest -q'"):
  k=EN(h,cwd=S)
  assert QR(k[Bu])
  assert QR(k['tree_modified'])
  M=QI(h,S,'sY')
  assert M[_l]==_f
  assert M[Dc]==KK
 O=D({G:Tn,Cl:_h,K:C,Ga:Tn})
 assert QP(AT(O,Co,1))
 p=D({G:Tn,K:C,B:F,Iq:Tn,_h:To,EY:Qk(F1)});v=AT(p,Co,1)
 assert QQ(v)
 b7,b,J,a4=Dw(v,Co,f'{s}:agent-b',C,F,Tn)
 assert QR(b)
 assert QS(a4)
 r=Ss({G:Tn,K:C,B:'c-j',_h:To,EY:Qk(F1)})
 assert QQ(r)
 b2,_=A0([(r,{A5:Co})],RD())
 assert QP(b2)
 Hl();z=Dt();n=_z;a9,I=FT(Tq,Tr,n,extra={AB:Tn,Dz:Ea,HJ:f'{C}:{F}',HI:z});H(I,'pE',*BR(2,{K:C},'keF',p));a=_J(n,a9);V,b0=EQ(a)
 assert V=={}
 assert b0==_f
 assert G4(Co,{},DH)=={A5:Co,I0:''}
 f=Cq();t=SH();X(t,f,'uaM',GS(f,'uaM',{},D(Qf(s,'c-C',DI)),u),Y('k0','uaM','zav',f,m));H4(t,f);o=A2;W,i=_D(o);H(i,IQ,*_X(2,P(),'kds',Z()))
 U6(i,'{corrupt record AFTER valid target mint\n')
 H(i,4,Kv,*_E(5,'ord','kdt',m));a7,E=Aj(W,o)
 assert a7==[]
 assert QR(E[FF])
 q=AN;R,c=_D(q);H(c,IQ,BS(2,AM,P(),'kek'));T=Nt(c);N(c,_P(5,Z()),DJ(6,Kv),*_E(7,'zbV','keG',m));Hj(R,q,T0(c,SY(c),0),read_bound=Nt(c)-T);e=B3;d=SK();X(d,e,'uj');L,U=As(d,e)
 assert L==[]
 N(d,Y('kan','uj','zR',e,u,'3'+Nk),Al('m'*4096));A,d8=Ct(Qd(d),e,U,Tn,Tq,1024);BQ(A,'zR');x,_=As(d,e,1024);BQ(x,'zR')
def test_server_minte():
 EA();W,c5,S,o=_i(40,20,5);s=BO('77');n=D({G:Tn,K:C,B:F,Ax:Tn,EY:{Eh:F1,G5:To,CL:KQ,'baseline':'fresh_'+OI}});g=AE(n)
 assert QQ(g)
 assert QR(g[HK])
 assert QS(g[GB])
 j,_=A0([(g,RW())],{})
 assert QQ(j)
 assert j[L]==C
 assert j[B]==F
 m=AT(n)
 assert QQ(m)
 Q,E,I,y=SL(m,f'{s}:agent-b')
 assert QR(Q)
 assert QS(E)
 assert QR(y)
 R=D({G:Tn,K:C,B:F,Cl:DI,Iq:Tn,Ga:Tn});i=AT(R,Co,1)
 assert QQ(i)
 assert QR(i[GE])
 b0,O,a9,w=Dw(i,Co,f'{s}:agent-b',C,F,Tn)
 assert QR(O)
 assert QS(w)
 for V in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env '+Py+Om+CU,'env '+Pw+Om+CU,'env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run '+CU,'cd '+Q1+'missing # trailing comment\n'+Oj+CU):
  T=QI(V,P4,'sx')
  assert T[_l]==_f
 c=_z;f=SH();X(f,c,'uaR');M,p=As(f,c);N(f,Eq(c,'uaR',P(),D(Z(s,OA+'for')),S),Al('x'*2048),Y('kH','uaR','zbn',c,o));e=iter([10.0,999.0]);Aa(iF,HQ,lambda:next(e,999.0));U,l=Ct(Qd(f),c,p,Tn,Tq,1024,deadline=50.0);Tr.undo();GU();Eo(Ts)
 assert U==[]
 assert l[BU]==p[BU]
 A,a=Ct(Qd(f),c,l,Tn,Tq,1024)
 assert A==[]
 assert QR(a[AC])
 Hl();b=Dt();r=AE(D(AJ()),OA+'fb-trunc')
 assert QQ(r)
 x,_=A0([(r,RZ())],FW(z,C,F,b),Tn,z,truncated_without_start=Tn)
 assert QP(x)
 k=Tq/'untrusted_ws_transcript.jsonl';N(k,S3('hi'),*BR(2,{},'keH',Qc(s,'c-7',DI)))
 assert QS(Fj({Et:M9,Gf:Qd(k)},slot=M9))
 h=Cq();_R(h,csid='c-F');J=Ao(h);II(J,RJ(C,123,h,2));J.chmod(384);t={Et:h}
 assert EQ(t)==({},_f)
 q=A2;u,d=_D(q);H(d,IQ);v=Nt(d);N(d,BS(2,AM,P(),'kbK'),DJ(3,'pg'),*SG('zc2','kdu',o));Hj(u,q,T0(d,SY(d),v))
def test_identit_creat():
 EA();W,z,B,o=_i(40,20,5);I=BO('88');w=D(Qf(C,F,DI));e=AE(w)
 assert QQ(e)
 assert QR(e[HK])
 assert QS(e[GE])
 assert QS(e[GB])
 v,_=A0([(e,{A5:Co})],{})
 assert QQ(v)
 assert v[L]==C
 s=Tq/'untrusted_named_identity.jsonl';N(s,S3('hi'),*BR(2,{Ak:'forged-agent'},'keI',Qf(I,'c-t',DI)))
 assert QS(Fj({Et:M3,Gf:Qd(s)},slot=M3))
 J=AT(D(GP(C,F,Qk(F1))))
 assert QQ(J)
 M,E,b1,Q=SL(J,f'{I}:agent-b')
 assert QR(E)
 assert QS(Q)
 q=Ss(En(I,'c-m'))
 assert QQ(q)
 t,_=A0([(q,{A5:BZ,IO:C,EJ:HO})],RD())
 assert QP(t)
 l=_z;A,d=_D(l);H(d,IQ);u=Nt(d);N(d,BS(2,AM,P(),'kbL'));U,p=Aj(A,l,T0(d,SY(d),u),**QX(k=Tn))
 assert U==[]
 assert p[BU]==u
 assert QR(p['awaiting_in_delta_bind'])
 N(d,_P(3,Z(I,'c-G')),*SG('zcF','c-h',o));Hj(A,l,p);b=Cq();j=S7(b);X(j,b,'ut',Y('kfy','ut','on_1',b,z));g=[];m=_m(b,j)
 assert TM(m,b,g)
 Aw(g,'on_1');DO();N(j,_e('ul'),Y(_1,'ul','zbo',b,B))
 assert _S(m,b,g)==EF
 G8();N(j,_e('uD'))
 assert _S(m,b,g)==Tb
 Aw(g,'on_1');k=A2;r,f=_D(k);H(f,IQ);G=Nt(f);H(f,2,'pV',Qp(3,DR,'r'*4096),A4(4,O('zbO'),'kel'),Cv(5,o,HG));a,_=Aj(r,k,T0(f,SY(f),G),1024);BQ(a,'zbO');c,_=Aj(r,k,Tp,1024);BQ(c,'zbO')
 for V in('set -nv && pytest tests/test_a.py -q','set -n && '+CU,'set -v && '+CU,'set -o noexec && '+CU,'set -o verbose && '+CU,'set && '+CU):
  K=QI(V,S,'sP')
  assert K[_l]==_f
 x=QI('set -euo pipefail && pytest tests/test_safe_set.py -q',S,'sk');Dn(x,_j);h=AN;n=SK();X(n,h,'t-mc-old',_e(Mb),Al('z'*4096),Y('kem',Mb,'zce',h,o));Rx(GA,1024);Rx(IZ,512);y,i=As(n,h,512)
 assert y==[]
 assert QR(i[Gd])
 assert 't-mc-old'in i[Jk]
 assert Mb not in i[Jk]
 Hk();R,T=Ct(Qd(n),h,i,Tn,Tq,512);BQ(R,'zce')
 assert QS(T[Gd])
def test_weak_reado():
 D3();w=Dt()
 assert Sb(w,f'pid:{hQ()}:')
 k=El();L=k-EE(45);U=k-EE(30);d6=k-EE(15);f=k-EE(5);R=T8(L);J=T8(U);Q=T8(d6);b2=T8(f);s=BO('99');i=FW(z,C,F,w);K=Ss(GP(s,OA+'weak-succ',Qk(F1)))
 assert QQ(K)
 d2,_=Ri([(K,RO())],i)
 assert QP(d2)
 B=Ss(Qh(s,'c-k'))
 assert QQ(B)
 c9,_=Ri([(B,RO())],i)
 assert QP(c9)
 x=Ss(Z())
 assert QQ(x)
 A,_=Ri([(x,RW())],i)
 assert QP(A)
 d1,_=Ri([(x,RW())],{**i,HI:PJ})
 assert QP(d1)
 I=_z;b8,a=_D(I);H(a,'pp',A4(2,O('bg_on_ok'),'kaZ'),_P(3,f'{QD}{R}{Gr}{I}/task-76\nTask Description: {Nh}bg_on_ok.py -q\n',status=Ez),Dv(4,PB+'task-76'));n=[];v=De(I,b8)
 assert A6(v,I,n)==Tb
 DO();H(a,5,'pl',A4(6,O('secret_bg_off'),'kao'),_P(7,f'{QD}{J}{Gr}{I}/task-77\nTask Description: {Nh}secret_bg_off.py -q\n',status=Ez),Dv(8,PB+'task-77'))
 assert A6(v,I,n)==EF
 G8();N(a,RQ(9,Fu,f'{Kh}{JS}{Q} sender={I}/task-76{JO}{I}/task-76{H9}Duration: 2s\n{BC}{TR}</{Oo}'),RQ(10,Fu,f'{Kh}{JS}{b2} sender={I}/task-77{JO}{I}/task-77{H9}Duration: 2s\n{BC}{TR}</{Oo}'),Dv(11,'both done'))
 assert TO(v,I,n)
 Aw(n,'bg_on_ok');h=Cq();e=SH();X(e,h,'ub',Y('kI','ub','zS',h,J),Al('m'*4096));Rx(GA,1024);Rx(IZ,512);c6,r=As(e,h,512)
 assert c6==[]
 assert QR(r[Gd])
 assert CX(r['cold_test_spans'])
 Hk();y,d3=Ct(Qd(e),h,r,Tn,Tq,512);BQ(y,'zS')
 assert QS(d3[Gd])
 b=A2;b7,b3=_G(b);H(b3,'go',*S9('zy','keJ',J),Qp(4,DR,'x'*3000));c5,_=Aj(b7,b,Tp,1024);BQ(c5,'zy');M=AN;t,b4=_G(M);H(b4,'go',*S9('zas','keK',R),*_X(4,P(),'kdv',Z(s,'c-D')),Qp(6,DR,'p'*2048),*_E(7,'zaC','keL',Q));W,d4=Aj(t,M,Tp,1024);g,b6=Aj(t,M,Tp,8192)
 assert H2(W)==H2(g)==F5('zas')
 assert QR(d4[AC])
 assert QR(b6[AC])
 p=B3;T,c=_G(p);H(c,'t1');c8=Nt(c);H(c,2,'t2',*_E(3,'zaD','keM',R),*D1(5,_I(),'kdw',f'{QD}{J}{DL}{J}\n'+D(AJ(C,F))),Qp(7,DR,'q'*2048),*_E(8,'zcZ','keN',Q));V=T0(c,SY(c),c8);l,_=Aj(T,p,V,1024,**QX(k=Tn));j,_=Aj(T,p,V,8192,**QX(k=Tn))
 assert H2(l)==H2(j)==F5('zcZ')
 for d0 in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest='+O9+'helper.py; pytest -q >$dest',CW+'-q >'+Oe+'*.py'):
  b5=QI(d0,S,'sy')
  assert b5[_l]==_f
 o=AT(D(Ql(C,F,IY)))
 assert QQ(o)
 b9,m,d5,c2=Dw(o,BZ)
 assert QR(b9)
 assert QS(m)
 assert QR(c2)
 assert d5==f'{C}:{to._csid_sha(F)}'
 c3,g9,_,q=SL(o,f'{s}:agent-b')
 assert QS(c3)
 assert QR(g9)
 assert QS(q)
 d=Dq;G=SK();d7=int(SX(L)*1000);u=int(SX(f)*1000);X(G,d,'uP',BG({E:I1,FJ:d,Db:'uP',PL:d7,HD:{'id':Lx,E:FE,FX:O('zbf')}}),BG({E:FZ,FJ:d,Db:'uP',Hy:u,HD:{'id':Lx,E:FE,FX:O('zbf'),_U:E0,FL:0,Gb:DE}}));c4,_=As(G,d,bind_ts=SX(U))
 assert c4==[]
def test_forged_works():
 D3();w=Dt();p=El();q=A3(p,40);A=A3(p,25);e=A3(p,10);r=BO('aa')
 assert Sq(D({G:Tn,Eu:{K:r},B:'cb',Ax:Tn}))
 m=Ss(Z(r,'cb'))
 assert QQ(m)
 m[Jf]=To
 assert QP(A0([(m,RW())],{})[0])
 M=AG(Tq/'agent_ws');Q=M/'forged_transcript.jsonl';N(Q,S3('hi'),*_X(2,P(),'keO',Z(r,'c-o')))
 assert QS(Fj({Et:MA,Gf:Qd(Q)},M,MA))
 for J in(123,Tn,{'abc':Tn},['csid']):
  assert Sq(D(Qc(C,J,DI)))
  assert QP(AT(D(Qc(C,J,DI)),Co,1))
 b=_z;g=S7(b);X(g,b,'uq',Y('kap','uq','zaw',b,q),BG({E:I1,FJ:b,Db:'uq',HD:{'id':MC,E:FE,FX:O('zaZ')}}),Al('d'*2048));_,a=As(g,b,512,**QX(f=Tn,c=0.0))
 assert a[GC]==Nt(g)
 a3=Y('kb','uq','zV',b,e);N(g,_e('uE'),BG(Hg(b,'uq',{'id':MC,E:FE,FX:O('zaZ'),_U:E0,FL:0,Gb:DE})),a3,Y('kJ','uE','zcY',b,e));a6,_=Ct(Qd(g),b,a,Tn,Tq,512,**QX(f=To));BQ(a6,'zcY');n=FW(z,C,F,w,A);f=Fy({_U:EM,Gc:q,Ag:D(AJ())},**QX(v=F))
 assert QQ(f)
 f[Jf]=Tn;f[LR]=Tn
 assert QP(Ri([(f,RZ())],n)[0])
 V={**f,FH:e};W={k:v for k,v in n.items()if k!=Ik}
 assert QP(Ri([(V,RZ())],W)[0])
 h=Cq();a1,L=_G(h);H(L,'go',*D1(2,_I(),'b1',AJ(),e),*AU(4,{},'s1',_n(),e));AD(h,'s1');o=Sp(h,a1)
 assert CX(Nv(o))
 assert QR(Nv(o)[0][0].get(JX))
 assert QP(A0(Nv(o),{**n,Cm:h},Tn,h)[0])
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
 i=EN('pytest -n4 tests/test_a.py',cwd=S)[Fv];T=EN('pytest --numprocesses=4 tests/test_a.py',cwd=S)[Fv];s=EN('pytest --dist=each -n 4 tests/test_a.py',cwd=S)[Fv];y=EN(LS,cwd=S)[Fv]
 assert i
 assert i==T
 assert i!=y
 assert s!=i
 assert s!=y
 for a9 in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run '+CU,'HATCH_ENV_ACTIVE=forged hatch run '+CU,'VIRTUAL_ENV=/tmp/forged '+CU):
  b1=QI(a9,S,'ss')
  assert b1[_l]==_f
 b0=QI('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other','sc');Dn(b0,_j);U=QI('cd /workspace\npytest tests/test_a.py -q\n','/other','se');Dn(U,_f)
def test_agy_unbou():
 EA();c5,A,m=_i(30,10);h=BO('bb');c=_z;b0,p=_G(c);f=_J(c,b0);K={**f,Ae:_B(AM,P(),'m-a')}
 assert Cg(K)
 H(p,Gk,*Rw(P(),'m-a',Z(),A),*AU(4,{},'s-a',_n(),A));AD(c,'s-a');y=B8(f)
 assert QP(A0(Nv(y),{},To,c)[0])
 a={**f,Ae:_B(AM,P(),NA)}
 assert Cg(a)
 N(p,*_X(6,P(),NA,Z(h,Ma),m));U=B8(f);o,_=A0(Nv(U),{},To,c)
 assert QQ(o)
 assert o[L]==h
 assert o[B]==Ma
 n=Cq();r,T=_D(n);H(T,'pq',Cu(2,_B(EG,{Ak:'peer-agent'},'kfY'),SC({E3:'ok'},'kea')));G=B8(_J(n,r),**QX(l=Tn))
 assert QS(SZ(G))
 E=Fs(n,r,{E3:'ok'});v=_T(E)
 assert v[EC]==EK
 assert v[Bd][B]==F
 i=Tq/'umask_0664_stop.jsonl';N(i,S3('hi'),Dv(2,LH));i.chmod(436);R=LZ({Et:'conv-umask',Gf:Qd(i)},host=B6)
 assert R.response_text==LH
 l=Ss(Z())
 assert QQ(l)
 l[FH]='not-a-valid-timestamp';q,_=A0([(l,RW())],{})
 assert QQ(q)
 assert FA not in q
 j=A2;Q,D=_G(j);d=[DJ(1,'go'),BS(2,AM,P(),'f-m'),_P(3,Z(h,'c-A'))];e=4
 for s in range(140):SU(d,A4(e,f'{Nh}ov_{s}.py -q',f'c-{s}'));SU(d,Cv(e+1,m));e+=2
 SU(d,Qp(e,DR,'z'*2048));N(D,*d);Rx(GA,16384);Y=DB(j,Q);g={};I=[]
 for _ in range(20):
  W,g=Bc(Y,j,g,Tn,512);I.extend(W)
  if not g.get(Lr):break
 Hk()
 assert I==[]
 assert QR(g[AC])
 k=AN;J=SH();X(J,k,'uan',A1('p-1',O('zcQ'),k,m),Al('p'*4096));Rx(IZ,512);C=iter([10.0,49.99,999.0]);Aa(iF,HQ,lambda:next(C,999.0));M,b=As(J,k,512,deadline=50.0);Tr.undo();GU();Eo(Ts)
 assert b[BU]>0
 for w in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export '+Pk+'+='+On+' && '+CT,'env '+Pk+'+='+On+' '+CT):
  V=_y(w,S,L2,'2','sl')
  assert V[_l]==_f
 x=[LS,Ov+'.12 -m '+CT,Ov+'.13 -m '+CT,Ov+'.13 -O -m '+CT,OL+' '+Oe+Qu,'./'+Og+CT];u=[tuple(EN(t,cwd=S)[Fv])for t in x]
 assert all((CX(z)for z in u))
 assert QV(set(u))==QV(x)
def test_delayed_backg():
 EA();v,f,i=_i(30,10);n=BO('cc');b=_z;c=SH();X(c,b,Kq,H5(b,Kq,_I(),D(AJ(C,F)),f));_,g=As(c,b,**QX(f=Tn))
 assert Kq in g[Jk]
 assert Kq not in g[MB]
 N(c,_e('uf'),Y('k1',Kq,'zax',b,i));u,_=Ct(Qd(c),b,g,Tn,Tq,**QX(f=To))
 assert u==[]
 assert Sq(D({HL:Tn,K:C,B:F}))
 assert QP(AT(D({HL:Tn,K:C,B:F}),Co,1))
 h=Cq();p,r=_G(h);H(r,'go',*Rw(P(),'m1',Z(),f),*AU(4,_I('c-c'),'kba',_n(),f),*AU(6,{},'kaB',{FO:LK,Go:'lookup_unavailable'},i));e=Sp(h,p)
 assert CX(Nv(e))
 assert not Nv(e)[0][0].get(JX)
 k,_=A0(Nv(e),{},To,h)
 assert QQ(k)
 assert k[L]==C
 a=AG(Tq/'uri_workspace');j=a/'forged_uri_tx.jsonl';N(j,S3('hi'),*_X(2,P(),'u1',Z(n,'c-l')));q=B8({Et:'conv-uri-ws',Gf:Qd(j),Jp:[f'file://{a}']})
 assert Nv(q)==[]
 l=A2;d,o=_G(l);H(o,'pB',Cu(2,_B(Ad,Du(O('zan')),'keP'),_B(EG,{Ak:'peer-agent'},'kcc')),Cv(3,i),SI(4));x,m=Aj(d,l);BQ(x,'zan')
 assert QS(m[AC])
def test_subseco_times():
 D3();w=Dt();i=El();j=A3(i,30);t=(i-EE(15)).replace(**QX(u=789123)).isoformat();n=A3(i,15);T=(i-EE(15)).replace(**QX(u=100000)).isoformat();e=A3(i,5);c=BO('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({DH,'unitares_'+OZ})
 for J in('governance',KI,'plugin_unitares-governance_unitares-'+OZ):
  assert QP(G4(BZ,P(),J))
  assert QP(G4(f'mcp__{J}__{BZ}',P()))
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
  Q={**g,FH:e};u,_=Ri([(Q,k)],m)
  assert QQ(u)
  assert QS(u[AB])
 r=_z;V,f=_G(r);H(f,'go',*Rw(P(),'m1',Z(),j),Cu(4,_B(EG,Qj(c),'kdx'),_B(B7,At(Co,Qj(c)),'kdy')),_P(5,_n(),n),_P(6,_n(),n));p=Sp(r,V)
 assert CX(Nv(p))
 assert not Nv(p)[0][0].get(JX)
 a,_=A0(Nv(p),{},To,r)
 assert QQ(a)
 assert a[B]==F
 l=Cq();K=AG(Tq/'lc_ws');W,I=_D(l);H(I,Kv,*AU(2,{E3:'ping'},'kaJ',_n(),j));h=_J(l,W);AD(l,'kaJ');d,D=EQ(h)
 assert d=={}
 assert D==_f
 a3={**h,Ae:_B(DG,{})}
 assert Cg(a3)
 E={**h,Ae:_B(AM,P(),'kcW')}
 assert Cg(E)
 N(I,*_X(4,P(),'kcW',Z(c,OA+'lc-b'),e));A,a1=EQ(h)
 assert a1==M2
 assert A[L]==c
 assert A[B]==OA+'lc-b'
 Am(h,K,l,FR);q=A2;b2,b1=_G(q);b0=_J(q,b2);s={**b0,Ae:S6(P())}
 assert Cg(s)
 H(b1,Gk,*Rw(P(),Tp,Z(),j),*AU(4,{},Tp,_n(),n));AD(q,'',last_step=3)
 assert Cg(s)
 E7(s);b=AN;x=S7(b);X(x,b,'uh',Y('kaq','uh','zC',b,j));v=_m(b,x);o=[];Dj(KG,HZ)
 assert _S(v,b,o)==EF
 assert Se(SM(b))
 Dj(KG,'on')
 assert _S(v,b,o)==Tb
 assert o==[]
 y=SK();N(y,DK(b,S));_,G=As(y,b)
 assert OG+'_turn_ids'in G
 O=_y(Nh+'a.py -k nonexistent',S,'captured log: '+Pi+O9+'nested'+Pl+'inner\n=== 1'+Q6+Td+'collected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','sv');Dn(O,_f,'no_run',QC+'_no_tests_collected')
def test_stale_bindi():
 D3();b1=Dt();r=El();k=A3(r,40);g=A3(r,25);m=A3(r,10);s=BO('ee');e8=BO('ff');c=_z;A=AG(Tq/'sb_ws');b3,t=_D(c);h=_J(c,b3);H(t,Gp,*AU(2,{},'kf9',_n(),k),*_X(4,P(),NA,Z(s,Io),g));AD(c,'kf9');Am(h,A,c,FR);a6={**h,Ae:_B(DG,{})};M=_T(a6)
 assert M[EC]==EK
 assert M[Bd][B]==Io
 AD(c,'kf9');Am(h,A,c,FR);a9,a7=EQ(h)
 assert a7=='live'
 assert a9[B]==Io
 N(t,*AU(6,{},'kP',_n(),m));AD(c,'kP',DD,Io)
 assert EQ(h)==({},_f)
 i=Cq();p=S7(i);u=SK();x=[*FU(i,'uaK'),Y('kj','uaK','za2',i,k)];N(p,*x);N(u,*x)
 assert SS(p)!=SS(u)
 o=[];DO()
 assert QN(p,i,o)==EF
 G8()
 assert QN(u,i,o)==Tb
 assert o==[]
 for J in(Tn,To):
  e=f"{z}-r28-sw-ev-{('exp' if J else 'inj')}";X,q=_D(e);T=_I(K0)if J else{};H(q,'pak',*Rw(Dm(),'kfo',Z(s,K0),k),*AU(4,T,'kfZ',_n(),g))
  if not J:AD(e,'kfZ',DD,K0)
  l=_J(e,X);a=B8(l);f,_=Sz(a,{L:C,B:F,AB:To,BY:2,Cm:e},e,Nu(a))
  assert QQ(f)
  assert QR(f[AB])
  assert f[L]==s
  assert f[HJ]==f'{s}:{K0}'
  assert EQ(l)==({},_f)
 E=AT(D({G:Tn,K:C,B:'c-e',_h:Tn,Hu:Ib}));b0=AT(D(Z(e8,'c-6')));e9=AT(D(AJ()),D6,1);a8=AT(D(AJ()),**QX(v=F,O=Tn,N=D6));_,v,b5,cs=Dw(E,Co)
 assert QR(v)
 assert QS(cs)
 _,w,b6,W=Dw(b0,BZ,b5,C,F,v)
 assert QR(w)
 assert QS(W)
 _,y,b7,a4=Dw(e9,D6,b6,C,F,w)
 assert QR(y)
 assert QS(a4)
 _,R,Q,a3=Dw(a8,D6,b7,C,F,y)
 assert QS(R)
 assert QR(a3)
 assert Q==f'{C}:{to._csid_sha(F)}'
 d=A2;V=AG(Tq/'tr_ws');U,S=_D(d);EV(2048);H(S,Gk,Qp(2,DR,'x'*4096),*AU(3,{},'kfw',_n(),k),*_X(5,P(),'kcd',Z(s,'c-P'),g));j=_J(d,U);AD(d,'kfw')
 assert EQ(j)==({},Pb)
 Am(j,V,d,Df);b=_M(d)
 assert QR(b[AB])
 assert b[Dz]==Ea
 EV();b2=FW(z,C,F,b1);I=Ss(Z(s,'c-n'))
 assert QQ(I)
 I[FH]=m;n,_=Ri([(I,RW())],b2)
 assert QQ(n)
 assert n[L]==s
 assert QS(n[AB])
def test_host_proce():
 from contextlib import contextmanager as Nf;D3();e3,m,f,h=_i(40,20,5);k=BO('12')
 for M in('pid:999999:restarted',''):
  c=f"{z}-r29-rej-{('empty' if not M else 'mismatch')}";F4(Tq,c,extra={AB:Tn,Dz:Ea,HJ:f'{C}:{F}',HI:M});J,_=_G(c);O=E9(c,J,P());u=_T(O)
  assert u[EC]==_v
  assert f'{IO}="{C}"' in u[Go]
  T=E9(c,J,P(k,EH))
  assert Ca(T)
  b5=E9(c,J,Dm())
  assert Cg(b5)
 x=_z;G,U=_D(x);H(U,'pr',Cu(2,_B(AM,Dm(),'keQ'),SC({},'keR')),_P(3,Z(k,Ci+'atch-b'),m),_P(4,_n(),m));a4=_J(x,G);v,a3=EQ(a4)
 assert a3==M2
 assert v[L]==k
 assert v[B]==Ci+'atch-b'
 l=Cq();b3,b6=_D(l);H(b6,'go',{Ba:2,E:DR,Ex:'r'*(1048576+32),HN:[_B(AM,P(),'kd4')]},_P(3,Z(k,'c-N')),*SG('zbz','kce',f),Qp(6,DR,'z'*4096));y=DB(l,b3);Rx(GA,1048576+2048);W,g=Bc(y,l,Tp,Tn,2048)
 assert W==[]
 assert QR(g[AC])
 Hk();a7,r=Bc(y,l,g,Tn,2048)
 assert a7==[]
 assert QR(r[AC])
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
 assert TL(n,d)
 assert Se(GK(SM(d)))
 F8(K);G8();b0=S5(n,d)
 assert b0==[]
 V=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:Tn,'step_at':m}];t,_=A0([],{L:C,B:F,FA:h,AB:To,BY:2,Cm:z},To,z,V)
 assert QP(t)
 I=D(AJ(C,F));Q=D(SO())
 for b in(f'{I}\n{Q}',f'{Q}\n{I}'):
  assert Sq(b)
  assert QP(AT(b,D6,1))
 j=B3;e=Cr(Ku);X(e,j,'uv');pl=Nt(e);b7='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8388608+512)
 with e.open('ab')as o:o.write(b7.encode(FG))
 a9,p=As(e,j,4096)
 assert a9==[]
 assert QS(p[FF])
 assert p[BU]==pl
 with e.open('ab')as o:o.write(b'"}}\n')
 N(e,Y('kcX','uv','zz',j,h));a6,a1=Ct(Qd(e),j,p,Tn,Tq,4096)
 assert QS(a1[FF])
 BQ(a6,'zz')
 for w in('flag=--collect-only; pytest "$flag" tests/test_a.py',CW+'$EXTRA_FLAGS '+Oe+Qu,CW+Pr+'"$OUT" '+Oe+Qu):
  R=_y(w,S,L2,'2','sn')
  assert R[_l]==_f
def test_cursor_lock():
 from contextlib import contextmanager as Nf;D3();O,g,h,A=_i(35,20,5);f=BO('34');s=U0
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError('simulated first-stop lock contention')
  yield
 d=_z;I=S7(d);X(I,d,'uw',Y('kas','uw','zv',d,g));r=_m(d,I)
 assert Sl(SM(d))
 DO();F8(_failing_lock)
 assert TL(r,d)
 assert Sl(SM(d))
 assert Se(GK(SM(d)))
 F8(s);G8();B=S5(r,d)
 assert B==[]
 a=Cq();c=_Q(a,ED);X(c,a,'ux');q=_m(a,c)
 assert _S(q,a)==Tb
 N(c,Y('kat','ux','zM',a,h));G=_m(a,Qd(c)+'.missing');DO()
 assert TL(G,a)
 N(c,_e('uF'));G8();z=S5(q,a)
 assert z==[]
 l=A2;E,v=_D(l);H(v,'check',*AU(2,{},'kfF',_n(),g),*BR(4,_I(),'kcf',Qh(C,F),h));y=_J(l,E);AD(l,'kfF');w={**y,Ae:_B(DG,{})}
 assert Cg(w)
 e=AN;J=_Q(e,G6);X(J,e,'uQ',Eq(e,'uQ',P(),D(Z(f,'c-v'),indent=2),g),Y('kcY','uQ','zr',e,h));H4(J,e)
 assert QP(G4(Cx,_I(),OT+'-mock-'+Tj))
 n=B3;R,K=_D(n);H(K,Gp,*AU(2,{},'kcB',_n(),g));k=_J(n,R);AD(n,'kcB');x={**k,Ae:S6(P(f,EH))};E7(x);b={**k,Ae:S6(P(Tp,EH))};E7(b);Q={**k,Ae:S6(P())}
 assert Cg(Q)
 o=Dq;L,t=_G(o);m=[DJ(1,'p7'),*Rw(P(),'m0',Z(),g)];j=4
 for i in range(1000):SU(m,BS(j,An,{},f's-{i}'));SU(m,_P(j+1,RN(),A));j+=2
 N(t,*m);u=FC.monotonic();p=B8(_J(o,L),**QX(l=Tn));M=FC.monotonic()-u
 assert CX(Nv(p))
 assert Nu(p)==()
 assert M<0.8
def test_activit_obser():
 D3();S=Dt();t,T,b,J=Rz();c=A3(t,15);l=A3(t,5);p=BO('45')
 for M in(D8,Hv):
  f=f'{z}-r31-ao-{M}';F4(Tq,f,uuid=p,csid=f'agent-ao-{M}',extra={BM:f,B4:M,Do:c});a4,U=_G(f);H(U,Gp,*AU(2,{},'kfv',_n(),b));AD(f,'kfv',csid=f'agent-ao-{M}');W=_J(f,a4);e,K=EQ(W)
  assert K=='live'
  assert e[L]==p
 a=_z;E=AG(Tq/'ss_ws');B,g=_D(a,T);H(g,IQ);n=DB(a,B)
 assert A6(n,a)==Tb
 H(g,2,Kv,*AU(3,{},'kbr',_n(),b),*_E(5,'zc','kfB',J),*D1(7,_I(),'kdz',AJ(),c),*_E(9,'zT','kbP',l));AD(a,'kbr');Am(n,E,a,FR);m=_M(a)
 assert m[FA]==c
 q=Rq(n,a);Aw(q,'zT');I=Cq();s=S7(I);X(s,I,'uy',Y('kfM','uy','zaP',I,b));R=SM(I);Q=_m(I,s);aa=[]
 def _racing_sender(a,b,c):d=Kb('rc-dis',O('zaE'),'t-rc-2',E0,0,DE,I,J);N(s,_e('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(EX(Q),slot=I,host=V,home=Tq);SU(aa,to._write_disabled_sidecar(R,e));return'ok'
 assert _S(Q,I,Tp,_racing_sender)==AA
 assert Se(GK(R))
 x=S5(Q,I)
 assert x==[]
 j=A2;w=_Q(j,ED);b7=D([BJ(Z(p,'c-I'))]);X(w,j,'uk',B2('kau',A7,P()),B1('kau',b7,b),Y('kbM','uk','ze',j,J));H4(w,j);d=AN;h=_Q(d,G6);X(h,d,'t-open-1');o=_m(d,h)
 assert _S(o,d)==Tb
 DO();N(h,Al('still in t-open-1'))
 assert TL(o,d)
 G8();N(h,Y('k3','t-open-1','za',d,c));b6=S5(o,d)
 assert b6==[]
 v=B3;b5,_=SE(v,Hh(C,F,S,b));y=_J(v,b5)
 for b0 in(P(C),P(C,'new_'+OH),P(Tp,Oc),P(Tp,Lm)):
  a9={**y,Ae:S6(b0)}
  assert Ca(a9)
 A=Dq;b2,b3=_G(A);k=[DJ(1,'go'),*Rw(P(),'m0',Z(),b)];r=4
 for i in range(1800):SU(k,BS(r,An,{},f'f-{i}'));SU(k,_P(r+1,{G:To,FO:'invalid argument'},J));r+=2
 N(b3,*k);a7=FC.monotonic();u=B8(_J(A,b2),**QX(l=Tn));b1=FC.monotonic()-a7
 assert CX(Nv(u))
 assert Nu(u)==()
 assert b1<0.8
def test_nested_ident():
 from contextlib import contextmanager as Nf;D3();c0,Q,c,a,p=Rm();e=BO('56');O=BO('78');j=Cj+'32-b';k={K:e,B:j,Ax:Tn}
 for M in({Fx:Tn,Ag:[BJ(k)]},{'is_error':Tn,F9:k},{G:To,BL:k},{'Err':AI(k)}):
  r=D(M)
  assert Sq(r)
  assert St(r)
  assert Gl(M)==''
  assert Gl(r)==''
 q=_z;U=AG(Tq/'fe_ws');L,s=_G(q);H(s,Gk,*Rw(P(),'kdA',{Fx:Tn,Ag:[BJ(k)]},c));v=_J(q,L)
 assert EQ(v)==({},_f)
 Am(v,U,q,E6);A=Cq();w,a4=_D(A,Q);H(a4,'turn',*BR(2,_I(),'kfu',_n(),a),*SG('zY','keS',a),*D1(6,_I(),'kv',AJ(),a),*_E(8,'zp','kbb',a));b9=Fq(w,A,'zp');i=A2;d=_Q(i,Cp,Q);t=Y('kfG','uR','zu',i,a);X(d,i,'uR',B2('k4',BW,_I()),B1('k4',_n(),a),t,B2('kav',Cx,_I()),B1('kav',AJ(),a),Y('ken','uR','zH',i,a));b8=ET(d,i,'zH');J=AN;b0,T=_G(J);H(T,IQ,*Rw(P(),'keT',Z(),c),*AU(4,{},'kaC',_n(),a));b=_J(J,b0);b2={**b,Ae:S6(P(O,EH))};E7(b2);S={**b,Ae:S6(Dm())}
 assert Cg(S)
 f=B3;l=_Q(f,ED);X(l,f,'uaI',Y(_1,'uaI','zc1',f,c));g=_m(f,l);x=U0
 @Nf
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert TL(g,f)
 F8(x);G8();N(l,_e('um'),Y('kfz','um','zf',f,a))
 assert _S(g,f,Tp,lambda _u,_t,_b:GW)==BT
 C=_g(g,f,V);Aw(C,'zf');N(l,_e('ud'),Y('kfr','ud','zay',f,p));DO();F8(_failing_lock)
 assert TL(g,f)
 F8(x);G8();a9=S5(g,f)
 assert a9==[]
 u=Dq;E,a7=_D(u,c,Tp,e,j);H(a7,'pJ',Cu(2,_B(AM,Dm(),'sw-b'),SC({},'kf9')),_P(3,Z(e,j),c),_P(4,_n(),c),*_E(5,'zg','keU',a));e3=Fq(E,u,'zg',**QX(e=e,a=j));m=IB('uv run --group db --group test pytest tests/test_pkg_groups.py');n=IB('uv run --group web --group test pytest tests/test_pkg_groups.py')
 assert m[Fv]
 assert n[Fv]
 assert set(m[Fv]).isdisjoint(set(n[Fv]))
 b7=_y(m,Tp,NW+'pkg_groups'+Pl+'one - assert 0\n1'+Q6+'2s\n','1','sf',1000.0);Dn(b7,BD);h=_y(n,Tp,Ll,'0','sf',1015.0);Dn(h,_j)
 assert QP(h[AW])
 R=_y(m,Tp,Ll,'0','sf',1025.0);Dn(R,_j)
 assert R[AW]==25.0
 I=W('a6');F=AG(Tq/'um_ws');z,o=_G(I);H(o,'hi',*Rw(P(),'keV',Z(e,j),c));o.chmod(438)
 try:
  y=_J(I,z)
  assert EQ(y)==({},Pb)
  assert FB(y,F,I)==Df
 finally:o.chmod(384)
def test_codex_rejec():
 D3();T,k,i,d,h,r=Rr();e=BO('67');m=Cj+'33-b';b=_z;s=_Q(b,Cp,k);J=Y('kaK','uS','zd',b,d);X(s,b,'uS',B2('k5',AL,'{}'),B1('k5',_n(),i),J,Al('x'*16384),B2('k6',Cx,_I()),B1('k6',AJ(),h),Y('ka0','uS','zj',b,r));A,_=As(s,b,4096);BQ(A,'zj');n=Cq();I,y=_D(n,k);H(y,'p5',*AU(2,{},'k7',_n(),i),*SG('zl','kbc',d),Dv(6,'y'*16384),*D1(7,_I(),'k8',AJ(),h),*_E(9,'zs','kbd',r));R,_=Aj(I,n,Tp,4096);BQ(R,'zs');g=A2;q=_Q(g,ED);v=Y('kfH','uz','zB',g,h);a={Ag:[T1(AJ()),T1(SO())]};X(q,g,'uz',B2('kbN',A7,P()),B1('kbN',Z(e,m),i),B2('kaw',Cx,_I()),B1('kaw',a,d),v);H4(q,g);f=AN;M,o=_D(f,k);H(o,'turn',BS(2,An,{},'kaL'));t=DB(f,M);D,z=SF(t,f)
 assert D==[]
 N(o,_P(3,_n(),i),*SG('zm','kp',d));AD(f,'kaL');Q,K=Bc(t,f,z,Tn)
 assert Q==[]
 assert QR(K[AC])
 l=B3;w,F=_D(l,k);EV(4096);H(F,'pai',Dv(2,'z'*8192),*AU(3,{},'kad',_n(),d));B=_J(l,w);AD(l,'kad')
 for C in(Dm(),P()):
  G={**B,Ae:S6(C)}
  assert Ca(G)
 EV();j=Dq;L,u=_D(j,Tp,{B4:D8,Do:h},e,m);H(u,Gp,*AU(2,{},'ky',_n()));E=_J(j,L);AD(j,'ky',DD,m)
 assert EQ(E)==(_M(j),'live')
 x=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert QR(AQ._is_group_writable_to_others(x))
 assert GO(Cs,{})==(Tn,'',To)
 assert GO(DZ,At(DD))==(Tn,'',To)
 assert GO(AL,{})==(Tn,'',Tn)
 c=W('a6');p=_Q(c,G6);X(p,c,'uA');S=_m(c,p);O=SM(c);DO()
 for _ in range(5):
  assert TL(S,c)
 assert Sl(GK(O))
def test_concurr_stop():
 import shutil;from contextlib import contextmanager as CY;D3();v=Dt();x,p,o,z=Rz();N=A3(x,15);s=BO('89');t=Cj+'34-b';c=_z;r=S7(c);X(r,c,'uB',Y('kax','uB','zb',c,o));l=_m(c,r);R=U0;w=to._disabled_sidecar_lock
 @CY
 def _failing_lock(*_a,**_kw):
  raise TimeoutError(K9)
  yield
 DO();F8(_failing_lock)
 assert TL(l,c)
 F8(R);G8();Rx(LT,_failing_lock);i=_g(l,c,V,Pc)
 assert i==[]
 Rx(LT,w)
 assert _S(l,c,i)==Tb
 assert i==[]
 d=A2;q,g=_D(d,p);H(g,'pah',*S9('zZ','kdB',o));DO()
 assert A6(Aq(d,q,Nj+'-old'),d)==EF
 u=SR(g)/Le;shutil.copyfile(g,u);FQ(u,g);G8();M=_g(Aq(d,q,Nj+'-new'),d,B6,Tb)
 assert M==[]
 f=AN;y=AG(Tq/'ab_ws');a,E=SE(f,Hh(C,F,v,p));H(E,'pC',*Rw(Dm(),'kaD',Z(s,t),o),*AU(4,{},'kaM',_n(),z));b=_J(f,a);AD(f,'kaM',DD,t);Am(b,y,f,FR);h=_M(f)
 assert h[L]==s
 assert QR(h[AB])
 assert h[Dz]==Ea
 assert h[HJ]==f'{s}:{t}'
 e=B3;m,j=SE(e,Hh(C,F,v,p));EV(4096);H(j,'pe',Dv(2,'q'*8192));n=_J(e,m)
 for B in(Dm(),P()):
  k={**n,Ae:S6(B)}
  assert Ca(k)
 EV()
 for J in({F9:Z(s,t),Ag:[T1({G:To,HP:Tn,K:s})]},Ep({G:To,HP:Tn,K:s},Z(s,t))):
  I=D(J)
  assert Sq(I)
  assert St(I)
  assert Gl(J)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
 assert GO(DF+'record_result',{})==(Tn,'',To)
 assert GO(DF+Ox,{})==(Tn,'',Tn)
 assert GO(AL,{E1:'a1'})==(Tn,'',To)
 for Q in(Nh+PP+'ed '+QE,Nh+PP+'ing '+QE):
  A=_y(Q,S,NW+'demo'+Pl+'x - assert 0'+Ph,'1','so')
  assert A[_l]==_f
  assert A[Dc]==NM
def test_aba_rebin():
 D3();L,d,c,u,s=Rm();I=Cj+'35-b';k=_z;A,q=_D(k,c);H(q,'pal',*BR(2,RE(),'kf0',Qq(C,I),c),*SG('zc5','c-b',c),*BR(6,RE(),'kf1',Qq(C,F),c),*_E(8,'zbF','c-a',c));K=Fq(A,k,'zbF');e=Cq();y,w=_D(e,d);EV(4096);H(w,'huge',Dv(2,'w'*8192),*AU(3,{},'kfF',_n(),c));n=_J(e,y)
 for o in({**n,Ae:_B(EG,{})},{**n,Ae:_B(B7,At(Co))}):
  assert Ca(o)
 EV();l=A2;z,b=_D(l,d);N(b,{E:Da,Ec:I5},Dg(SC({},'kdC'),_B(Ad,Du('echo hi'),'kdD')),{E:FM,_U:EM,Gc:c,Ag:D(_n())});r=_J(l,z)
 assert EQ(r)[1]=='live'
 g=AN;p,v=SE(g,{B4:D8,Do:u});H(v,'pF',*AU(2,{},'k9',_n(),c),*SG('zq','kbe',s));G=Fq(p,g,'zq');h=D(Ep(Z(C,'c-U'),Z(C,'c-V')))
 assert Sq(h)
 assert St(h)
 i=_y(['env',CK,'-c',Nh+'one.py # expected '+QE],S,NW+'one'+Pl+'one - assert 0'+Ph,'1','sg')
 assert i[_l]==_f
 assert i[Dc]==NM
 j=B3;a,J=_D(j,d);H(J,'ps',Cu(2,_B(EG,{},'kbf'),SC({},'kbs')));x=Fs(j,a,{},'kbs');f=_T(x)
 assert f[EC]==EK
 assert f[Bd][B]==F
 for M in('path=/tmp/evil pytest tests/test_a.py',Q3+'; '+CT,P6+Q3+' && '+CT,'env '+Q3+' '+CT):
  t=QI(M,S,'sz')
  assert t[_l]==_f
 m=_y('pytest -s --cov-fail-under=90 tests/test_meta.py',S,PZ+' in 0.02s\n5'+OB+'40s\n','1','sh')
 assert m[_l]==_f
 assert m[Dc]==Ho
def test_conflic_mcp():
 M=AF;k=Hr;c4=Hq;b2=Ep(Z(),Z());A=Ep(Z(),Z(M,Ii))
 assert QQ(AT(Gl(b2),BZ))
 assert QP(AT(Gl(A),BZ))
 assert QP(AT(Gl(D(A)),BZ))
 Q={L:C,B:F,AB:To,Cm:z,FA:k};a=_z;V,T=_G(a);H(T,'pG',*D1(2,_I(),'kcg',AJ(),k),*AU(4,{},'kfF',_n(),c4));AD(a,'kfF');o=Sp(a,V);s,_=A0(Nv(o),{**Q,Cm:a},Tn,a,Nu(o))
 assert QQ(s)
 assert QR(s[AB])
 assert s[Dz]==Ea
 b3=[{**r,Jj:F}for r in Nu(o)];f,_=A0([],{**Q,Cm:a},Tn,a,b3)
 assert QQ(f)
 assert QR(f[AB])
 assert f[Dz]==Ea
 b7={L:M,B:'c-z',NN:Tn,HK:Tn,Jm:Tn};_,c,v,b5=SL(b7,f'{C}:{F}{HT}')
 assert QR(c)
 assert QS(b5)
 assert Si(v,HT)
 e7={L:C,B:F,NN:To,HK:To,JY:To,GB:To,GE:To};_,a9,m,pl=Dw(e7,Co,v,C,F,c,**QX(I=Tn))
 assert QR(a9)
 assert QS(pl)
 assert Si(m,HT)
 g='codex-r36-rot-inc';x=Tq/'r36_rot_home';p=x/HY/Gg;AG(p);d=p/'rot1.jsonl';e=p/'rot2.jsonl'
 for a8,I in((d,'old '+OG),(e,'rewritten '+OG)):X(a8,g,'t-dis',B2('c-dis','exec_'+Ta,{'cmd':f'{Nh}dis.py -q # {I}','workdir':S}),B1('c-dis','Process exited with code 0\nOutput:\n1 pass'+Ne))
 W={BY:G2,Fe:j(d).st_ino,Fd:j(d).st_dev,BU:0,GC:j(d).st_size,LO:Tn,Lk:j(d).st_size,J8:'deadbeef'*4};y=Ct(Qd(e),g,W,home=x)
 assert QQ(y)
 U,Y=y
 assert U==[]
 assert Y[GC]==j(e).st_size
 n=Cq();b0,b=_G(n);H(b,'pah',*S9('zco','c1',k));R=j(b).st_ino;J=SR(b)/Ld;H(J,'pu',*S9('zco','c1',k));FQ(J,b)
 assert j(b).st_ino!=R
 u=Bc(_J(n,b0),n,{BY:G2,Fe:R,Fd:j(b).st_dev,BU:0,GC:200,LO:Tn,Lk:200,J8:'cafebabe'*4})
 assert QQ(u)
 a6,a7=u
 assert a6==[]
 assert a7[GC]==j(b).st_size
 P=D({Fx:Tn,'padding':'x'*620000,Ag:[BJ(Z())]})
 assert Sq(P)
 assert St(P)
 l=D(Qb({K:C,B:Jn}));h=QK(l,F,Tn)
 assert QQ(h)
 assert h[B]==Jn
 assert QR(h[GE])
 assert QR(h[GB])
 assert QS(h['_bound_ok'])
 assert QP(QK(D(Qb({K:C,B:123})),F,Tn))
 assert QP(QK(D({G:Tn,Cy:Tn,B:F,Eu:{K:C,B:Jn}}),F,Tn))
 b1=Dx*16000+Jg;c3=JD();E=_y(O('zc9'),S,b1,'0','sF');b4=JD()-c3
 assert E[_l]==_j
 assert E[IA]==1
 assert b4<0.15
 assert Hd('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'
 assert Hd("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")==NO
 assert Hd('UNITARES_OPERATOR_TOKEN="unterminated\n')==''
 assert Hd('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 t=AG(Tq/'sym_user_home');i=Tq/'dotfiles_codex';(i/Gg).mkdir(parents=Tn);Rg(i,448);Rg(i/Gg,448);(t/HY).symlink_to(i);q=t/HY/Gg/'sym_sess.jsonl';N(q,DK('sym-slot',S));Re(q);w=to._open_trusted_codex_jsonl_fd(Qd(q),home=t)
 assert QQ(w)
 hP(w)
def test_codex_home():
 D3();d5=AF;p=BO('3');i=IX;c=Hr;b=Hq;Y=Dt();l='codex-r37-csid-conflict';y=Tq/'r37_c1_home';r=y/HY/Gg;AG(r);n=r/'c1.jsonl';X(n,l,'t1',B2('2',BW,RE()),B1('2',Qh(C,'b'),c),B2('4',Cx,_I('a')),B1('4',{Cy:Tn,G:Tn,K:C,B:'a',Eu:{K:C,B:'b'}},c),BG(Hg(l,'t1',{E:FE,'id':'test-c1',_U:E0,FX:Nh+'api.py',FL:0,Gb:DE}),b));Re(n);v=Kc(n,l,y,**QX(h=C,d='a'))
 assert QQ(v)
 a2,a1=v
 assert a2==[]
 assert QR(a1[AC])
 I='{"isError": true, "structuredContent": '+D(Z())+', "content": [{"type": "text", "text": "'+Pb+' mid-string...'
 assert Sq(I)
 assert St(I)
 b6=_z;b5,A=_G(b6);a=b5/Eb/FN/'3';AG(a);M=a/FK;BI(M,{Fx:Tn,F9:Z()});J=_P(3,f'{Hf}{M}.\n\n'+D(Z()))
 assert QP(Fy(J,Qd(A)))
 assert QP(LB(J,Qd(A)))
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
   assert TO(k,d,g)
   assert CX(g)
   assert g[0][Dp][AZ]==BX('zb1')
 e=Cq();m,L=SE(e,Hh(C,F,Y,i));q=Dm();H(L,'p2',BS(2,AM,q,'kcC'));W=E9(e,m,q,'kcC');F6(W);b2=E9(e,m,P(p,EH),'kcC');x=_T(b2)
 assert x[EC]==_v
 assert 'does not match the evicted slot owner'in x[Go]
 Am(_J(e,m),e,Df);_9('binding_activity.is_idle',lambda*_a,**_kw:Tn);h=A2;t,T=_D(h,i);H(T,'pw',*AU(2,{},'kx',{HP:Tn,K2:Ls},c));b1=AG(Tq/'idle6_ws');Am(_J(h,t),b1,h,E6);V=_M(h)
 assert V.get(AB)is not Tn
 j=AN;u,b0=_D(j,i);H(b0,'px',*AU(2,_I(),'kch',_n(),c));a3=E9(j,u,P(p,EH),'kaN');E7(a3);w=E9(j,u,Dm(),'kae');F6(w)
 assert d5!=p
 for R in(['env',CK,'-c','OUT='+Oe+'x.py; '+Nh+'a.py 2>$OUT'],['env','OUT='+O9+'x.py',CK,'-c',Nh+'a.py 2>$OUT']):
  Q=QI(R,S,'sa')
  assert Q[_l]==_f
def test_idless_agy():
 D3();k=AF;I=Cj+'38-b';o=IX;c=Hr;d=Hq;V=LL;c2=Dt();R=_z;c6,c8=_D(R,o);H(c8,'pak',Cu(2,S6(Dm()),_B(An,{})));c5=Fs(R,c6,{});a=_T(c5)
 assert a==BV
 assert Bd not in a
 v=Cq();c3,c4=SE(v,Hh(C,F,c2,o));H(c4,'pN',BS(2,AM,Dm()));c7=E9(v,c3,Dm());F6(c7);d1=A2;g3,b2=_G(d1);T=_P(3,{G:Tn,K:k,B:I,Ax:Tn,OM:'file:///'+OM+PC},c);w=Fy(T,Qd(b2));t=LB(T,Qd(b2))
 assert QQ(w)
 assert w[L]==k
 assert QQ(t)
 assert t[L]==k
 e=AN;Y,u=_D(e,o);l=Y/Eb/FN/'3';AG(l);U=l/FK;BI(U,_n());H(u,'pK',*AU(2,{},'kcD',f'{Hf}{U}.',c),*SG('sp_ref','kga',d));AD(e,'kcD');f=DB(e,Y);z=SF(f,e)
 assert QQ(z)
 b5,g=z
 assert b5==[]
 assert QR(g[AC])
 assert Si(g[M5],HT)
 q=AG(Tq/'sp_ref_ws');Am(f,q,e,FR);m=_M(e)
 assert QR(m[AB])
 assert m[Dz]==Ea
 j=Qa(C,F,CJ);S=Qa(C,F,{Eh:F1,G5:To,CL:KQ})
 for c0,d0 in((j,S),(S,j)):
  W=D(c0)+Dx+D(d0);p=AE(W);h=AT(W,Co)
  assert QQ(p)
  assert QR(p[GB])
  assert QS(p[JY])
  assert QQ(h)
  assert QR(h[GB])
  assert QS(h[JY])
  _,b7,b4,b6=Dw(h,Co,f'{C}:{F}{HT}',C,F,Tn,**QX(I=Tn))
  assert QR(b7)
  assert QS(b6)
  assert Si(b4,HT)
 r='codex-r38-evict-under-'+OT;J=Tq/'r38_c5_home';A=J/HY/Gg;AG(A);s=A/'c5.jsonl';X(s,r,'uao',B2(NA,A7,P()),B1(NA,Z(k,I),c),B2('kcZ',AL,_I()),B1('kcZ',_n(),d),B2('kbO',BW,RE()),B1('kbO',Qh(C,F),d),BG(Hg(r,'uao',{E:FE,'id':'cmd-c5',_U:E0,FX:Nh+'c5.py',FL:0,Gb:DE}),V));Re(s);M=As(s,r,J)
 assert QQ(M)
 b8,x=M
 assert b8==[]
 assert QR(x[AC])
 assert Si(x[M5],HT)
 n=B3;b9,c1=_G(n);H(c1,'pd',*D1(2,_I(),'keW',AJ(),c),*AU(4,{},'kf2',_n(),d));Q=Sp(n,b9);tc=RK(n,V)
 assert QP(Sz(Q,tc,n,Nu(Q))[0])
 i=Dq;c9,a7=_D(i,o);y=AP;H(a7,'pah',A4(2,O('rep'),'c-dis'),{Ba:3,E:FM,_U:EM,Jy:c,Gc:c,Ag:y});b=De(i,c9);DO()
 assert A6(b,i)==EF
 H(a7,4,'pO',A4(5,O('rep'),'keo'),{Ba:6,E:FM,_U:EM,Jy:d,Gc:d,Ag:y});G8();N=Rq(b,i)
 assert CX(N)
 assert N[0][Dp][AZ]==BX('rep')
def test_csid_misma():
 D3();f=AF;o=Cj+'39-b';u=Cj+'39-c';i=IX;d=Hr;y=Hq;g=LL;a8=Dt();n=_z;J=FW(n,C,F,PJ+'-host',i);X,_=SE(n,J);a3=_J(n,X)
 for b1 in(_B(EG,{}),_B(EG,P()),_B(B7,At(Co)),_B(B7,At(Co,P()))):
  a6={**a3,Ae:b1}
  assert Ca(a6)
 v=Ss(Qc(f,o,DI))
 assert QQ(v)
 v[FH]=d
 assert QP(A0([(v,{A5:Co})],J,Tn,n)[0])
 k=Cq();b0,s=_D(k,i);H(s,'short',*S9('ip_dis','c1',d));Y=j(s).st_ino;I=De(k,b0);DO()
 assert A6(I,k)==EF
 b6=[D(DJ(1,'p'*1024)),D(A4(2,O('ip_dis'),'c1')),D(Cv(3,d))]
 with open(s,'w',encoding=FG)as a7:a7.write(H7(b6)+Dx)
 assert j(s).st_ino==Y
 G8();a9=_g(I,k,B6,Tb)
 assert a9==[]
 x=AT(D(RR(C,F)),**QX(v=F,N=D6))
 assert QQ(x)
 assert QS(x['_bound_ok'])
 _,f9,l,c6=Dw(x,D6,f'{C}:{F}{HT}',C,F,Tn)
 assert QR(f9)
 assert QS(c6)
 assert Si(l,HT)
 h=D(_n());q=A2;U,S=_D(q,i);V=D({Ag:[T1({G:Tn,'results':[{E3:'past note',Ag:h,AV:h}],BL:{Dp:h}})]});H(S,'pS',*BK(2,K8,{NB:'stale'},'kdE',V,d),*SG('zbJ','kdF',y));b=DB(q,U);T=AG(Tq/'ssm_ws');Am(b,T,q,E6);A=SF(b,q)
 assert QQ(A)
 assert CX(A[0])
 assert QS(A[1][AC])
 c=AN;w,M=_G(c);H(M,'pm',*D1(2,_I(o),'r1',AJ(C,o),d),*AU(4,{},'sy-r',h,y));AD(c,'sy-r',DD,o);a=Sp(c,w);b3={L:C,B:u,AB:To,Cm:c,FA:g,'eviction_seq':1}
 assert QP(Sz(a,b3,c,Nu(a))[0])
 N(M,*D1(6,_I(u),'r3',AJ(C,u),y));r=Sp(c,w);t,_=Sz(r,RK(c,i),c,Nu(r))
 assert QQ(t)
 assert t[B]==u
 assert t['eviction_seq']==1
 b5,b7=Sz(r,t,c,Nu(r))
 assert QP(b5)
 assert QR(b7)
 e=B3;m,a4=_G(e);b2=m/Eb/FN/'3'/FK;z=E9(e,m,P(),'kbt');F6(z);H(a4,'pn',*Rw(P(),'kbt',f'{Hf}{b2}.',d));R=Sp(e,m)
 assert QR(SZ(R))
 assert Sj(R)==[]
 c8=E9(e,m,P(),'kbu');E7(c8);p=Dq;K,Z=_G(p);H(Z,'pf',Cu(2,_B(EG,_I(),'kf1'),SC({},'kf9')),_P(3,Qa(C,F,CJ),d),_P(4,h,d));Q=Sp(p,K);E,W=Sz(Q,RK(p,i),p,Nu(Q))
 assert QP(E)
 assert QR(W)
 assert a8
def test_partial_eof():
 D3();b=IX;d=Hr;k=Hq;n=_z;z,r=_D(n,b);H(r,'partial',BS(2,An,{},'kep'))
 with open(r,'ab')as s:s.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 w=Fs(n,z,{});q=_T(w)
 assert q==BV
 assert Bd not in q
 for t in('pytest -o log_file=tests/test_log.py tests/test_a.py',CW+'--override-ini=log_file='+Oe+'log.py tests/test_a.py'):
  J=QI(t,S,'sd')
  assert J[_l]==_f
 e=Ev;j=IS(Cw(e))
 assert j==E2
 _R(j,b,Ab(e));x,E=_G(e);H(E,'pP',*S9('zbW','kfC',d));m=Rq(DB(e,x),j)
 assert CX(m)
 assert m[0][Dp][AZ]==BX('zbW')
 c=Cq();y,i=_D(c,b);H(i,'pW',*S9('t1','c1',d));l=De(c,y);f=Rq(l,c)
 assert CX(f)
 H(i,4,'pT',*_E(6,'zbK','c2',k))
 assert A6(l,c,f)==Tb
 H(i,8,'pX',*_E(9,'zbS','c3',k))
 assert TO(l,c,f)
 Aw(f,'t1','zbS');g=A2;u,I=_D(g,b);H(I,'p8',*JJ(2,Og+Nh+'mw'+Po,'keX',d));a=_g(_J(g,u,['/tmp/x','/repo']),g,B6,E5)
 assert a==[]
 o=AN;p,v=_D(o,b);D=p/Eb/FN/'3'/FK;H(v,'pY',*BK(2,K8,{NB:'q'},'ssm',f'{Hf}{D}.',d),*SG('zah','keY',k));h=Aj(p,o)
 assert QQ(h)
 assert CX(h[0])
 assert QS(h[1][AC])
 Rx('MAX_WITHHELD_LEDGER_BYTES',128);A=Fi(Tq)/Ky
 for B in range(4):to._append_withheld_ledger(home=Tq,agent_uuid=C,host=V,verdict={'runner':HX,Dc:GY,Im:f'r-{B}',AZ:[]})
 assert Nb(A)
 assert Nb(Path(f'{A}.1'))
def test_split_onboa():
 from contextlib import contextmanager as Cb;Fr();b9=Dt();l=El();j=A3(l,60);J=A3(l,20);W=(l-EE(20)).replace(**QX(u=960000)).isoformat();d=A3(l,10);d6=BO('91');i=_z;b,v=_D(i,j);d1=b/Eb/FN/'3'/FK;H(v,'pam',*Rw(Dm(),'kf3',f'{Hf}{d1}.',J),*SG('zw','kga',d));a=Aj(b,i)
 assert QQ(a)
 assert a[0]==[]
 assert QR(a[1][AC])
 d3=FW(z,C,F,b9,W);h=QK(D(AJ()),F,Tn)
 assert QQ(h)
 h[FH]=J;h[Jf]=Tn;h[LR]=Tn
 assert QP(Ri([(h,RZ())],d3)[0])
 c1=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:To,'step_at':W}];b8={**h,'_'+PN:2,'_'+PO:2};c9={L:C,B:F,AB:To,BY:2,Cm:z,FA:j};w,_=A0([(b8,RZ())],c9,To,z,c1)
 assert QQ(w)
 assert QS(w[AB])
 Q=D(Ep(Qr(d6),Z()))
 assert Sq(Q)
 assert QP(AT(Q,BZ))
 G=D(Ep(Qr(C),Z()));q=AE(G)
 assert QQ(q)
 assert QR(q[GE])
 assert QS(q[HK])
 p=AT(G,BZ)
 assert QQ(p)
 assert QR(p[GE])
 assert QS(p[HK])
 I=Cq();c0=AG(Tq/'idle_re_ws');_R(I,j);t=BP()/'binding-activity'/f'{I}.json';Sm(t);II(t,{L:C,B:F,'last_active':1.0});Sn(I,(1.0,1.0));y=sl.resolve_proof_session_file(I)
 assert QQ(y)
 assert QR(Rl(y,I))
 c6,c8=_G(I);H(c8,'p3',*D1(2,_I(),'kbg',AJ(),J));K=Ac(I,c6,DG,{},'cws-idle');V=_T(K)
 assert V[EC]==EK
 assert V[Bd][B]==F
 Am(K,c0,I,FR)
 assert QS(Rl(y,I))
 o=A2;d2,m=_G(o)
 def _agy_turn_rows(step0,tag):return[DJ(step0,f't-{tag}'),{Ba:step0+1,E:DR,HN:[{'id':f'c-{tag}',Ak:Ad,Nz:{Jv:f'{Nh}{tag}.py -q'}}]},{Ba:step0+2,E:FM,_U:EM,Ag:f'{QD}{J}{DL}{J}\n{BC}{TR}'}]
 n=DB(o,d2);A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'a'))));Re(m);_,d5=Bc(n,o,Tp,Tn,**QX(f=Tn));A8(m,''.join((D(r)+Dx for r in _agy_turn_rows(1,'b'))));c4,A=Bc(n,o,d5,Tn)
 assert c4==[]
 N(m,*_agy_turn_rows(4,'c'));c5,_=Bc(n,o,A,Tn);BQ(c5,'c');f=SH();Sm(f)
 def _cdx_rows(tag):c=Kb(f'id-{tag}',f'{Nh}{tag}.py -q',code=0,output=DE,thread_id=o,timestamp=J,turn_id=f'turn-{tag}');return[DK(o,S),{E:Gm,I4:{E:ME,Db:f'turn-{tag}'}},c]
 Ay(f,''.join((D(r)+Dx for r in _cdx_rows('a'))));_,b4=As(f,o,**QX(f=Tn));A8(f,''.join((D(r)+Dx for r in _cdx_rows('b'))));c2,b3=Ct(Qd(f),o,b4,Tn,Tq)
 assert c2==[]
 N(f,_e('uaL'),Y('id-c','uaL','c',o,d));c3,_=Ct(Qd(f),o,b3,Tn,Tq);BQ(c3,'c')
 for b2 in(Nh+"a.py -k 'x\n<<EOF\n' ; echo '1"+Op+"1s'",Nh+'a.py <<EOF\nunterminated',Nh+"a.py -k 'unclosed_quote",Nh+'a.py <<EOF\n$(echo subst)\nEOF'):
  X=IB(b2)
  assert QR(X[M4])
  d7=_y(X,slot=z)
  assert d7[_l]==_f
 e=AN;P=AG(Tq/'wh_ws');u,k=_D(e,j);H(k,Gp,BS(2,DG,{},Pd))
 with k.open('ab')as b7:b7.write(b'{"type":"GENERIC","step_index":3')
 h8=Ac(e,u,DG,{},Pd)
 assert Cg(h8)
 A8(k,'');R=D(DU);H(k,Gp,*BK(2,DG,{},Pd,R,J),*SG('zb9','keZ',d));g=DB(e,u);Am(g,P,e,E6);M=SF(g,e)
 assert QQ(M)
 assert CX(M[0])
 assert QS(M[1][AC])
 c7=Ac(e,u,DG,{},'cws-inj')
 assert _T(c7)[Bd][B]==F
 N(k,*BK(6,DG,{},'cws-inj',R,d));Am(g,P,e,FR);U=_M(e)
 assert QR(U[AB])
 assert U[Dz]==Ea
 x=Tm+'.r41.dot';s=Tm+'_r41_dot';_R(s,j,Ab(x));b6,O=_G(x);N(O,*_agy_turn_rows(1,'dis_dot'));T=De(x,b6);d4=U0
 @Cb
 def _contended_lock(*_a,**_kw):
  raise TimeoutError('lock busy')
  yield
 DO();F8(_contended_lock)
 assert A6(T,s)==EF
 F8(d4);G8();N(O,*_agy_turn_rows(4,'en_dot'));b5=Rq(T,s);Aw(b5,'en_dot')
def test_stale_preto():
 Fr();c3=Dt();n=El();o=A3(n,60);v=(n-EE(20)).replace(**QX(u=10000)).isoformat();g7=(n-EE(20)).replace(**QX(u=900000)).isoformat();I=A3(n,10);p=A3(n,5);d=BO('92');k=Cj+'42-b';e=BP()/'.agy-pretool-inject-stale_old.json';Sm(e);BI(e,{BY:1,Cm:'stale_old',I7:[]});a4=F7()-(h3+120.0);Rf(e,(a4,a4));AD(z,'kh')
 assert Sl(e)
 R=KW();f=R/f"test-ledger-{'deadbeef' * 4}.json";BI(f,{'scope:old':1.0});V=F7()-(jr+120.0);Rf(f,(V,V));Q=to._resolution_ledger_path(R,'active-scope');LP(Q,{'scope:live':F7()})
 assert Sl(f)
 assert Nb(Q)
 LP(Q,{})
 assert Sl(Q)
 h=_z;c6,c5=_G(h);H(c5,'p7',*Rw(P(),'m-a',Z(),o),*AU(4,{},'s-rej',_n(),v),*_X(6,P(),NA,Z(d,k),I));AD(h,'s-rej');a=_J(h,c6);w=B8(a);t,_=A0(Nv(w),{},Tn,h,Nu(w))
 assert QQ(t)
 assert t[L]==d
 for c4 in range(80):AD(h,f'later-{c4}',csid=k)
 T=IR(h);E=G7(T)
 for j in E[I7]:
  if j.get(Ey)=='s-rej':j['ts']=F7()-5000.0
 BI(T,E);b=B8(a);S,_=A0(Nv(b),{},Tn,h,Nu(b))
 assert QQ(S)
 assert S[L]==d
 J=Cq();b3,b1=_D(J,o);H(b1,'pQ',A4(2,O('zbi'),'kfN'),_P(3,f'{QD}{I}{Gr}{J}/task-3\n',status=Ez),BS(4,AM,Dm(),'sw-b'),RQ(5,Fu,f'{JS}{I} sender={J}/task-3{JO}{J}/task-3{H9}{BC}{TR}</{Oo}'),_P(6,Z(d,k),p),*_E(7,'zaT','c-b',p));y=De(J,b3)
 assert TN(y,J)
 d1=Rq(y,J);Aw(d1,'zbi');a7=A2;c7,c9=_D(a7,I,Tp,d,k);H(c9,'paj',Cu(2,_B(AM,P(),'m-p'),_B(Ad,Du(O('z2')),'c-p')),_P(3,Z(d,k),I),_P(4,AP,p),A4(5,O('zaW'),'kbP'),_P(6,AP,p));c8,_=MJ(c7,a7,**QX(h=d,d=k,r=JK(I),k=Tn));BQ(c8,'zaW');U=AN;b8,c2=SE(U,Hh(C,F,c3,o));H(c2,'py',BS(2,B7,At(BZ,Dm())));c0=Ac(U,b8,B7,At(BZ,Dm()));F6(c0);A=B3;b9,b7=_D(A,o);H(b7,'pH');c1=Ac(A,b9,B7,At(DD,{_o:'ok'}));b5=_T(c1)
 assert b5[Bd][B]==F
 u=Gt(A)
 assert u
 assert u[-1][A5]==DD
 assert u[-1]['csid']==F
 M=Dq;d3=AG(Tq/'sl_ws');a9,i=_D(M,o);N(i,RL(),Dg(_B(DG,{})));b0=Ac(M,a9,DG,{})
 assert _T(b0)[Bd][B]==F
 N(i,Dh({G:Tn,A5:IV}));N(i,RL(),Dg(_B(DG,{})))
 with i.open('ab')as b6:b6.write(b'{"type":"GENERIC"')
 assert Cg(b0)
 d0=[K for K in Sa(Sk(i))if K!=b'{"type":"GENERIC"'];i.write_bytes(b'\n'.join(d0)+b'\n');b4=D(DU);N(i,Dh(b4));Am(_J(M,a9),d3,M,E6);c=W('a6');r=JK(g7)
 assert QQ(r)
 m,d2=_G(c);AD(c,'kaO',last_step=2);H(d2,'pan',*AU(2,{},'kaO',_n(),v),*SG('zbA','keP',I));s=Aj(m,c,**QX(r=r,m=r))
 assert QQ(s)
 assert [x[FX][AZ]for x in s[0]]==F5('zbA')
 g=SH();X(g,c,'uZ',Ko(c,'uZ',_I(),D(_n()),v),Y('ka1','uZ','zbq',c,I));q,l=As(g,c,**QX(m=r))
 assert QS(l[AC])
 assert H2(q)==F5('zbq')
def test_noisy_step():
 Fr();b4=Dt();g7,h,e=_i(60,20);u=BO('93');A=KW()
 for b5 in range(180):A8(A/f'noise-{b5:03d}.txt','x')
 a=A/f"test-ledger-{'abcd1234' * 4}.json";BI(a,{'s:old':1.0});R=F7()-(jr+120.0);Rf(a,(R,R));LF(A)
 assert Sl(a)
 T=AQ._agy_pretool_inject_dir();T.mkdir(mode=448,parents=Tn,exist_ok=Tn)
 for b7 in range(200):(BP()/f'session-pad-{b7:03d}.json').write_text('{}',encoding=FG)
 p=IR('expired-slot');BI(p,{BY:1,Cm:'expired-slot',I7:[]});Q=F7()-(h3+120.0);Rf(p,(Q,Q));I='pinned-10d-slot';n=F7()-10*86400.0;D=IR(I);BI(D,{BY:1,Cm:I,I7:[{Ey:'p1',A5:DD,KD:1,Iv:'tf','csid':F,'ts':n,'pinned':Tn}]});Rf(D,(n,n));AD(z,'kfI')
 assert Sl(p)
 assert Nb(D)
 assert CX(Gt(I))
 i=_z;AD(i,'pin-keep',pinned=Tn);U=P9+'x'*122
 for b6 in range(600):AD(i,f'c-{b6}',csid=U)
 a9=IR(i)
 assert Nt(a9)<=AQ._AGY_PRETOOL_INJECT_MAX_BYTES
 W=Gt(i)
 assert any((r.get(Ey)=='pin-keep'and QR(r.get('pinned'))for r in W))
 b,t=('session.r43',Tm+'_r43');o=IS(Cw(b))
 assert o==t
 b0,b3=_G(b);d1,Y=_G(t);H(b3,'a',*S9('dot','d1',e));H(Y,'b',*S9('und','u1',e));b1,b2=SF(DB(b,b0),o);BQ(b1,'dot')
 assert QP(Bc(DB(t,d1),o,b2,Tn))
 K=Cq();c8,S=_G(K);H(S,Dl,*S9('zca','kdG',h),*BR(4,Qg(F),'kci',Qa(C,F,CJ)),*_E(6,'zc4',_1,e));c9,_=Aj(c8,K,bind_ts=Tp);BQ(c9,'zc4');d=A2;l,g=_D(d,h);L='p'*600000;N(g,{E:Da,Ec:'t1'},Dh(L),{E:Da,Ec:'t2'},Dg(_B(An,{})));d0=Fs(d,l,{})
 assert _T(d0)[Bd][B]==F
 N(g,Dh(_n()));w=Sp(d,l)
 assert Nu(w)
 assert Nu(w)[0][JZ]==F
 N(g,Dh(L*3))
 assert Nt(g)>2097152
 c=Sp(d,l)
 assert not c.truncated_without_start
 assert c.turn_fp==w.turn_fp
 assert Nu(c)
 assert Nu(c)[0][JZ]==F
 y=AN;P,s=_D(y,h);N(s,RL(),Dg(_B(DG,{})));a8=Ac(y,P,DG,{})
 assert _T(a8)[Bd][B]==F
 N(s,Dh({G:Tn,A5:IV}));N(s,RL(),Dg(_B(DG,{})),Dh(DU),Dg(_B(Ad,Du(O('zbe')),'kbh')),Dh(IJ(e)));j=Aj(P,y)
 assert QQ(j)
 assert QS(j[1][AC])
 assert [x[FX][AZ]for x in j[0]]==F5('zbe')
 k=B3;q,f=_G(k);H(f,5,'r',*_E(6,'rot','kaE',e));c2,V=Aj(q,k)
 assert CX(c2)
 m=f.with_suffix('.rot');H(m,'r',*S9('rot','kaE',e));Re(m);FQ(m,f);c3,c6=Aj(q,k,V)
 assert c3==[]
 J=f.with_suffix('.rot2');H(J,'r',*S9('rot','kbi',e));Re(J);FQ(J,f);c4,_=Aj(q,k,c6)
 assert CX(c4)
 v=Dq;M,a7=_D(v,h);H(a7,'kw');X=Ac(v,M,B7,B0(At(Co,_I())));F6(X);Z=Ac(v,M,B7,B0(At(BZ,Dm())));F6(Z)
 assert b4
 assert u
def test_refused_surfa():
 Fr();e1,c,I,b=_i(60,30,10);e,h=(BO('94'),Cj+'44-b');r=D(_n());g=_z;n,p=_G(g);H(p,Gp,*Rw(P(),Tp,Z(),c),BS(4,An,{}));a=Fs(g,n,{})
 assert _T(a)[Bd][B]==F
 N(p,_P(5,r,I));y=Sp(g,n)
 assert QP(A0(Nv(y),{},Tn,g,Nu(y))[0])
 N(p,FS(6,K4))
 assert Cg(a)
 b7=E9(g,n,P());F6(b7);J=Cq();v,d=_D(J,c);H(d,'bg',Dv(2,'wait'),RQ(3,Fu,f'{JS}{I} sender={J}/task-1 priority=HIGH {Ag}=done\n</{Oo}'),BS(4,An,{}));t=Fs(J,v,{})
 assert _T(t)[Bd][B]==F
 N(d,_P(5,r,b),*_E(6,'zbB','ke0',b));m=Aj(v,J,bind_ts=JK(c))
 assert QQ(m)
 assert QR(m[1][AC])
 assert m[0]==[]
 i=SH();X(i,z,'uaS');_,a9=Ct(Qd(i),z,Tp,Tn,Tq);a7='z'*9437184;N(i,Al(a7),Eq(z,'uaS',P(),D(Z(e,h)),I),Y('kc0','uaS','zaz',z,b),Al('t'*4096));b1,b0=Ct(Qd(i),z,a9,Tn,Tq,2048)
 assert QR(b0[AC])
 assert b1==[]
 k,j=('session.r44',Tm+'_r44');u=IS(Cw(k));_R(u,c,Ab(k))
 assert Gu(Cw(k))[L]==C
 assert Gu(Cw(j))=={}
 T={Et:j,Ae:S6(SP())};F6(T);K={Et:j,Ae:S6(P())};Q=_T(K)
 assert Q[EC]==_v
 assert k in Q[Go]
 assert Em(u,'a',EI,B6,**QX(b=j))[_U]==FY
 q=A2;U,w=_G(q);AD(q,'kd9',last_step=2);H(w,'ev',*AU(2,{},'kd9',r,I),*D1(4,{},'ke1',AJ(),b),*_E(6,'z9','ke2',b));o=Aj(U,q,bind_ts=JK(c))
 assert QQ(o)
 assert QR(o[1][AC])
 assert o[0]==[]
 x=AN;a4,S=_G(x);H(S,'who',*BR(2,{Ak:'peer'},'ro1',GP(e,h),I));b3=Sp(x,a4)
 assert Nv(b3)==[]
 A=B3;E,a3=_D(A,c);H(a3,'pak',Cu(2,SC({},'kea'),_B(AM,Dm(),'ke3')));b2=Fs(A,E,{},'kea')
 assert Cg(b2)
 l=Dq;M,s=_D(l,c);H(s,'t1',BS(2,LC,{},Ig));G=Ac(l,M,LC,{},Ig)
 assert _T(G)[Bd][B]==F
 N(s,_P(3,RH()),DJ(4,'t2'),*BK(5,DG,{},Ig,DU,b));V=AG(Tq/'rc_ws');Am(_J(l,M),V,l,E6);f=W('a6');R=_Q(f,ED,c,uuid=e,csid=h);X(R,f,'uaF',Eq(f,'uaF',P(),D(Z(e,h)),b),BG(Hg(f,'uaF',Fp('kcs',O('zba'))),I),BG(Hg(f,'uaF',Fp('kct',O('zao'))),b));c0=ET(R,f,'zao',**QX(e=e,a=h))
def test_ansi_strip():
 B9(Tq,Tr,token=Tp,pid=Tn);F,h,l,m=_i(60,20,10);e,t=(BO('95'),Cj+'45-b')
 for I in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",CW+'-k $"foo" '+Oe+Qu):
  f=IB(I)
  assert QR(f[M4])
  assert _y(f,slot=z)[_l]==_f
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=To)==NO
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=To)==NO
 GU();AD(z,'keb');import hashlib;s=IR(z);j=SR(s)/f'.shard-{hashlib.sha256(s.name.encode(FG)).hexdigest()[0]}.lock'
 assert Nb(j)
 q=F7()-(h4+300.0);Rf(j,(q,q));AD(B3,'kec')
 assert Nb(j)
 i=_z;R,J=_D(i,h);H(J,'fk');M=Ac(i,R,B7,{_d:DD,HC:{DX:_I(Ii)}});E7(M);Q=DQ(i,DZ,{_d:DD,HC:{DX:_I(Ii)}});y=E8(Ee,Q)
 assert MO(y)
 g=Cq();b=AG(Tq/'ns_ws');p,A=_D(g,h);H(A,'ns',*BK(2,B7,At('mcp_unitares_start_session',Dm()),'ke4',Z(e,t),l),*SG('zcR','ke5',m));Am(_J(g,p),b,g,FR);n=Aj(p,g,bind_ts=JK(h))
 assert QQ(n)
 assert n[0]==[]
 k=A2;r,o=_G(k);H(o,'t1',*S9('zcz',Ig,l));E,C=Aj(r,k);BQ(E,'zcz');H(o,4,'t2',*_E(5,'zcA',Ig,m));x,_=Aj(r,k,C);BQ(x,'zcA');d=AN;w=SH();X(w,d,'u0',GS(d,'u0',{Ak:'peer'},D(GP(e,t)),l),Y('kc1','u0','zaY',d,m));u,v=As(w,d)
 assert QS(v[AC])
 assert H2(u)==F5('zaY')
 c=Tm+'_r45_gen';_R(c,h,Ab('session.r45.gen'));a=Ao(c);_,B=oh._read_cache_snapshot(Tq,c)
 assert Em(c,'a',EI,B6,**QX(b=c))[_U]==FY
 assert scio.read_cache_generation_unlocked(a)==B[0]
def test_lossy_slot():
 import fcntl as M;import hashlib;from _slot_from_stdin import host_session_id_from_payload as I,raw_vendor_session_id_from_payload as J;EA();f9,m,s,e,g=Ry();v=_O();a=Ci+'bbb2222';k=Cw(Fa);Q=IS(k)
 assert Q==E2
 assert I(k)==''
 assert J(k)==Fa
 _R(Q,m,Ab(E2))
 assert Em(Q,'ex',EI,EI,**QX(b=I(k)))[_U]==FY
 q=Tm+'_rev_123';L=Cw('session+rev+123');V=[];c4=QG(q,'ex',EI,EI,Dd,lambda _u,p,*_a:(SU(V,p),{BL:Qm(C,'a',F)})[1],I(L),J(L))
 assert c4[_U]=='ok'
 assert 'host_'+OH not in V[0][DX]
 assert Em(q,'ex',EI,EI,**QX(b=q))[_U]==FY
 b0=_z;b3,b2=_D(b0,m);c8={BL:{Ag:[{E:AV,AV:'informational banner'},T1({G:To,HL:Tn,B:F,FO:KB})]}};H(b2,'wr',*AU(2,_I(),'ke6',f'{QD}{s}{DL}{s}\n'+D(c8)),*SG('zn','ke7',e));Hj(b3,b0,bind_ts=JK(m));a7=Cq();b1,b4=_G(a7);H(b4,'pb',*S9('zai','kdH',s),*BR(4,Qg(Ln),'kdI',GP(C,Ln)),*BR(6,Qg(F),'kdJ',GP()),*_E(8,'z5','kdK',e));b9,_=Aj(b1,a7);BQ(b9,'z5');l=A2;t,i=_G(l);A=[DJ(1,'rn'),A4(2,O('renum')),Cv(3,s)];N(i,*A);c5,c2=Aj(t,l)
 assert CX(c5)
 r5=[{**r,Ba:r[Ba]+20}for r in A];A8(i,H7((D(x)for x in r5))+Dx);c0,c3=Aj(t,l,c2)
 assert c0==[]
 b=SR(i)/'transcript_rot.jsonl';A8(b,H7((D({**r,Ba:r[Ba]+100})for r in A))+Dx);FQ(b,i);c1,_=Aj(t,l,c3)
 assert c1==[]
 Dj(J6,'1');Dj(J3,Lo);Dj(J1,Qd(hQ()));Hl();w=AN;b6,b8=_G(w);H(b8,'gws');b7=Ac(w,b6,B7,B0(At(BZ,'{}')));u=_T(b7)
 assert u[EC]==EK
 assert isinstance(u[Bd][HC][DX],str)
 assert EX(u[Bd][HC][DX])[B]==Lo
 DV(J6);DV(J3);DV(J1);DV(Hp);c7=QI(PYO,S,'sq');Dn(c7,_j);c=B3;d=_Q(c,Cp,m);X(d,c,'uap')
 U6(d,'{corrupt json row\n')
 N(d,Y('kbQ','uap','za3',c,s));y=D4(d,c,E5)
 assert y==[]
 wl=[EX(K)for K in Sa(Az(BP()/KJ/Ky))if K.strip()]
 assert any((r.get(Dc)==FF for r in wl))
 N(d,_e('uav'),Ko(c,'uav',_I(),D(RA()),e),Y('kbR','uav','zaI',c,g))
 assert QN(d,c,y)==AA
 Aw(y,'zaI');o=Dq;a4,U=_D(o,Tp,RF(e),v,a);H(U,'t1',*_X(2,P(),'ke8',f'{QD}{s}{DL}{s}\n'+D(Z())),*AU(4,_I(),'ke9',f'{QD}{s}{DL}{s}\n'+D({G:To,HL:Tn,K2:'SESSION_NOT_FOUND',B:F,FO:Oy})));T=Fo(a4,o,Tb,**QX(e=v,a=a));H(U,6,'t2',*_E(7,'zac','kf4',g))
 assert ES(a4,o,posts=T,**QX(e=v,a=a))==AA
 Aw(T,'zac');h=Tq/'agy-locks';h.mkdir(mode=448)
 for R in range(25):
  j=h/f'inj-slot-{R}.json';f=K6(j)
  assert QQ(f)
  hP(f)
 W=[p.name for p in h.iterdir()]
 assert all((Sb(n,'.shard-')and Si(n,'.lock')for n in W))
 assert QV(W)<=16
 a9=h/'inj-timeout.json';c6=hashlib.sha256(a9.name.encode(FG)).hexdigest()[0];z=Sy(h/f'.shard-{c6}.lock',h0|hT)
 try:
  M.flock(z,M.LOCK_EX|M.LOCK_NB)
  assert QP(K6(a9,timeout_s=0.03))
 finally:hP(z)
def test_same_owner():
 EA();T,x,s,i,f,y=Rr();h=Nd+'7777-4777-8777-7777'+Oz;r=Ci+'777';e=_z;J=_Q(e,Cp,Tp,{Do:f,B4:Hv});X(J,e,'u2',H5(e,'u2',_I(),D(AJ(C,F)),s),Y('kc2','u2','zap',e,i));S=ET(J,e,'zap');A=Cq();z,M=SE(A,{Do:f,B4:Hv});H(M,'own',*D1(2,_I(),'kfa',f'{QD}{s}{DL}{s}\n'+D(AJ(C,F))),*SG('zbb','kfb',i));U=Fq(z,A,'zbb');d=A2;g=_Q(d,ED,Tp,RF(f),uuid=h,csid=r);X(g,d,'uT',Eq(d,'uT',P(),D(Z()),s),Y('kbS','uT','zk',d,i));k=D4(g,d,Tb,**QX(e=h,a=r))
 assert k==[]
 N(g,_e('uG'),Y('kbT','uG','zt',d,y))
 assert QL(g,d,k,h,r)==AA
 assert [(p[K],p[Dp][AZ])for p in k]==[(h,BX('zt'))]
 b=AN;c=_Q(b,G6,x);X(c,b,Km)
 U6(c,'{corrupt\n')
 L=BG({E:I1,FJ:b,Db:Km,HD:{'id':'paired-1',E:FE,FX:O('zbr')}},s);w=H3(b,Km,Ox,{},D(RH()),s);N(c,L,w,Y('paired-1',Km,'zbr',b,i));o=D4(c,b,E5)
 assert o==[]
 l=[EX(t)for t in Sa(Az(BP()/KJ/Ky))if t.strip()]
 assert l[-1][Dc]==FF
 assert l[-1][Im]==FF
 assert l[-1]['dropped_commands']==1
 U6(c,'{corrupt2\n')
 R=Ko(b,Km,_I(),D(RA()),f);N(c,R,Y('kbU',Km,'zh',b,y))
 assert QN(c,b,o)==AA
 Aw(o,'zh');q=B3;I,Q=_D(q,x);H(Q,'gwn')
 for a in(AM,A7):
  m=Ac(q,I,B7,At(a,P()))
  assert Ca(m)
  B=Ac(q,I,B7,B0(B0(At(a,P()))))
  assert Ca(B)
 n=Nl+'47:delayed';G=S0(O('x'),n,100.0);Dn(G,BD);v=Rt(O('y'),n,90.0)
 assert v[_l]==_j
 assert QP(v[AW])
 u=Rt(O('x'),n,110.0)
 assert u[_l]==_j
 assert u[AW]==10.0
def test_hook_slot():
 D3();U,d,I,W,g,S=Rr();c=Nd+'8888-4888-8888-888888888888';h=Ci+'888';E=_O();a=OA+'c888';o=E2;_R(o,d,Ab(Ev));w=DQ(o,A7,P(),'kaf');x=EB(['/bin/bash',Qd(ROOT/Dr/_q),FD,V],D(w),Ts,{**hJ,FP:Ts})
 assert Na(x)
 assert Ev in SV(x)
 y=AH(o,'kaf',A7,P(),AI(Z(c,h)));EB(['/bin/bash',Qd(ROOT/Dr/CS),FD,V],D(y),Ts,{**hJ,FP:Ts},check=Tn);q=_M(o)
 assert q[L]==C
 assert q[BM]==Ev
 Q=_z;e,f=_D(Q,d);H(f,'mx');z=Ac(Q,e,B7,{_d:BZ,HC:{DX:P()}});E7(z);b=Cq();A=_Q(b,Cp,Tp,RF(g),uuid=c,csid=h);X(A,b,'u3',Eq(b,'u3',P(),D(Z()),d),H5(b,'u3',_I(a),D(AJ(E,a)),I));t=D4(A,b,Tb,**QX(e=c,a=h));N(A,_e('uab'),Y('kc3','uab','z6',b,S))
 assert QL(A,b,t,c,h)==AA
 Aw(t,'z6');i=A2;s=_Q(i,ED,Tp,RF(g));X(s,i,'u4',Y('kc4','u4','zI',i,d),Eq(i,'u4',P(),D({G:To,FO:'transient'}),I));T=ET(s,i,'zI');n=Nl+'48:delayed-fail'
 assert S0(O('df'),n,100.0)[_l]==BD
 assert S0(O('df'),n,90.0)[_l]==BD
 m=Rt(O('df'),n,95.0)
 assert m[_l]==_j
 assert QP(m[AW])
 p=Rt(O('df'),n,110.0)
 assert p[_l]==_j
 assert p[AW]==10.0
 assert QR(gci._identity_call_mints_without_proof({Ak:'X'}))
 M=AN;F=AG(Tq/'nm_ws');v,j=_G(M);H(j,'nm',*BR(2,{Ak:'X'},'kf5',{G:Tn,K:c,B:h,Cl:DI,Ax:Tn},I));Am(_J(M,v),F,M,FR);k=B3;R=_Q(k,G6,d);X(R,k,'u5',GS(k,'u5',{Ak:'X',Cz:'true'},D(Qc(c,h,DI)),I),Y('kc5','u5','z8',k,g));H4(R,k,bind_ts=JK(d));l=BP()/k9;AG(l);r=l/f"cursor-{'01234567' * 4}.json";SN(r);u=l/'.disabled-shard-a.lock';A8(u,'');J=F7()-(hv+600.0);Rf(r,(J,J));Rf(u,(J,J));GJ(l)
 assert Sl(r)
 assert Nb(u)
def test_bare_bind():
 D3();b0,k,h,y,V,W=Rr();J=Nd+'9999-4999-8999-999999999999';I=Ci+'999';M=E2;_R(M,k,Ab(Ev));r,m=_G(Fa);H(m,'bs');R=MQ(Fa,r,_I());E7(R);a3,z=_G(Ev);H(z,'pac');S=MQ(Ev,a3,_I('c-q'));F6(S);c=_z;t=AG(Tq/'sb_ws');d,a=_D(c,k);H(a,'sb');T=LD(Sa(Sk(a)),truncated_at_start=To,transcript_path=Qd(a));AD(c,'kbv',turn_fp=T);N(a,Cu(2,_B(EG,Qg(F),'kaa'),SC({},'kbv')),_P(3,GP(),h),_P(4,{G:To,HL:Tn,FO:KB},y));Am(_J(c,d),t,c,FR);U=Fs(c,d,{},'kaP')
 assert Bd not in _T(U)
 A=Tm+'_conc'
 def _racier_post(_u,_p,*_r):
  w_res=Em(A,'a',EI,EI,Dd,lambda*_x:{BL:Qm(C,'a',F)},**QX(b=Tm+'.conc'))
  assert w_res[_U]=='ok'
  return{BL:Qm(J,'b',I)}
 s=Em(A,'b',EI,EI,Dd,_racier_post,**QX(b=Tm+'_conc'))
 assert s[_U]==FY
 assert L not in s
 e=Cq();q,f=_D(e,k);v=[DJ(1,'rw'),A4(2,O('zc6')),Cv(3,h)];N(f,*v);l=De(e,q);n=Rq(l,e)
 assert A6(l,e,n)==Tb
 g=[DJ(1,'rw'),A4(2,O('zc7')),Cv(3,h)]
 assert QV(H7((D(x)for x in g))+Dx)==QV(H7((D(x)for x in v))+Dx)
 A8(f,H7((D(x)for x in g))+Dx)
 assert TO(l,e,n)
 Aw(n,'zc6','zc7');b=A2;j=_Q(b,Cp,Tp,{Do:V,B4:Hv});X(j,b,'u6',H5(b,'u6',_I(),D(AJ(C,F)),k),Eq(b,'u6',P(),D(Z(J,I)),h));u=D4(j,b,Tb);N(j,_e('uac'),Y('kc6','uac','zaq',b,W))
 assert QN(j,b,u)==AA
 Aw(u,'zaq');i=Nl+'49:phantom'
 assert S0(O('ph'),i,100.0)[_l]==BD
 K=Rt(O('ph'),i,110.0)
 assert K[AW]==10.0
 assert S0(O('ph'),i,90.0)[_l]==BD
 E=Rt(O('ph'),i,120.0)
 assert QP(E[AW])
 Q=EB([Fk,Qd(ROOT/DS/'_slot_from_stdin.py'),_N],AS(Fa),check=Tn)
 assert SV(Q).strip()==Fa
 tc=DQ(M,Cs,{E3:'s','tags':['Upper_Tag']});o=E8(Ee,tc)
 assert QQ(o)
 assert o[AO][Gq]['tags']==['upper-tag']
 assert B not in o[AO][Gq]
 w=BP()/k9
 assert all((not Si(p.name,'.json.lock')for p in w.iterdir()))
def test_harness_backs():
 from _session_lookup import colliding_slot_owner_for_hook as A,load_usable_session_for_hook as I;D3();d5,m,B,J,u,f=Rr();c=Nd+'5050-4050-8050-505050505050';d=Ci+'5050';i=_z;M=_Q(i,Cp,Tp,RF(u),uuid=c,csid=d);X(M,i,'u7',Eq(i,'u7',P(),D(Z()),m),_e('uad'),Ko(i,'uad',_I(),D(RI()),B),Y('kbV','uad','zaA',i,J));y=D4(M,i,Tb,**QX(e=c,a=d));N(M,_e('uae'),Y('kbW','uae','zbd',i,f))
 assert QL(M,i,y,c,d)==AA
 assert [(p[K],p[Dp][AZ],p[Dp]['evidence_channel'])for p in y]==[(c,BX('zbd'),'host_'+OD)]
 n=Cq();E,a7=_D(n,Tp,RF(u),c,d);H(a7,'t1',*Rw(P(),'m1',Z(),m),DJ(4,'t2'),*_E(5,'za9','c-u',J));b6=Fo(E,n,Tb,**QX(e=c,a=d));q=A2;x=SK();G=Y('kcE','u8','zbj',q,J);z=Al('x'*1100);X(x,q,'u8',Eq(q,'u8',P(),D(Z()),m),z,z,G);Rx(GA,1000)
 for a in(To,Tn):
  a9,e=Kc(x,q,is_auto_origin=Tn,**QX(h=c,d=d,m=JK(u),J=a,y=1000))
  assert a9==[]
  assert QR(e.get(Gd))
  T,b0=Ct(Qd(x),q,e,To,Tq,1000,is_auto_origin=Tn,**QX(h=c,d=d,m=JK(u),J=a))
  assert T==[]
  assert QS(b0.get(Gd))
 AX(E2,m)
 assert A(AS(Ev))==E2
 W=DQ(Ev,Cx,_I())
 assert _Z(E8(Ee,W))
 _R('owner_dot',m,Ab(KE))
 assert I(Tq,AS(KE))[L]==C
 assert A(AS('owner+dot'))==KE
 g=AN;j,l=_D(g,m);H(l,'gw');b2=Ac(g,j,B7,At(IV,B0({K:c})),'gw-kw')
 assert Bd not in _T(b2)
 V=DQ(g,DZ,At(IV,B0({K:c})))
 assert QP(E8(Ee,V))
 k=B3;S,b=_D(k);R=T3(Du(O('zc8')));Q=Dh(AP);H(b,'rot',{**R,Ba:2},{**Q,Ba:3});h=[];o=De(k,S)
 assert TO(o,k,h)
 N(b,{**R,Ba:4},{**Q,Ba:5})
 assert TO(o,k,h)
 assert QV(h)==2
 t=SR(b)/'transcript.jsonl.rot0';Ay(t,Az(b));t.replace(b)
 assert A6(o,k,h)==Tb
 assert QV(h)==2
 w=Dg(_B(Ad,Du(O('zcx')),'kcx'));N(b,{**w,Ba:6},Cv(7,B))
 assert TO(o,k,h)
 U=Az(b);s=SR(b)/Le;Ay(s,U);s.replace(b);N(b,{**w,Ba:8},Cv(9,J))
 assert TO(o,k,h)
 Aw(h,'zc8','zc8','zcx','zcx');v=Dq;AD(v,Ig,turn_fp='tfp-1',pinned=Tn);AD(v,Ig,DD,d,turn_fp='tfp-2',pinned=To);pr=Gt(v)
 assert [(r[Iv],r['csid'],bool(r.get('pinned')))for r in pr]==[('tfp-1',F,Tn),('tfp-2',d,To)]
def test_nested_kwarg():
 D3();d0,I,p,W=Rz();J=Nd+'5151-4151-8151-515151515151';i=Ci+'5151';d=_z;e,m=_D(d,I);H(m,'kw');V=E9(d,e,B0(P()));E7(V);G=E9(d,e,B0(Dm()));F6(G);C=DQ(d,A7,B0(P()))
 assert _Z(E8(Ee,C))
 K=DQ(d,A7,B0(Dm()))
 assert QP(E8(Ee,K))
 for w in({Ga:Tn},{Iq:Tn}):
  y=D({**w,BL:Z(J,i)});A=AE(y)
  assert QQ(A)
  assert QR(A[GE])
  assert A0([(A,RW())],{},Tn,'s')==(Tp,To)
  u=AT(y,BZ)
  assert QP(u)or QR(u.get(GE))
  assert QS(Dw(u,BZ,'',J,i)[3])
 k=Cq();X=AG(Tq/'st_ws');l,q=_D(k,I);EV(2048);AD(k,Ig,**QX(E='tfp-turn-1',n=2));H(q,'t2',Dv(2,'y'*4096),*AU(10,{},Ig,_n(),p))
 assert FB(_J(k,l),X,k)!=FR
 O=_M(k)
 assert O.get(AB)is not Tn
 EV();b=A2;r=S7(b);s=Y('kcF','uL','zcB',b,I);F=Al('a'*320);T=[*FU(b,'uL'),F,s];N(r,*T);t=D4(r,b);z=[*FU(b,'uL'),Eq(b,'uL',P(),D(Z(J,i)),p),s,Y('kc7','uL','zcD',b,W)];A8(r,H7((D(x)for x in z))+Dx)
 assert QN(r,b,t)==Tb
 Aw(t,'zcB');h=Tm+'.5151';a=Tm+'_5151';_R(a,Ab(h));f,M=_G(h);H(M,'eq',*S9('zcb','kfc',p));c=Rq(DB(h,f),a)
 assert A6({Et:h,Af:h,Jb:Qd(f),Jp:[S]},h,c)==Tb
 assert CX(c)
 R=Ac(d,e,B7,B0(At(D6,_I(i))))
 assert Cg(R)
 Q=DQ(d,DZ,At(D6,_I(i)))
 assert QP(E8(Ee,Q))
 n=AN;U=AG(Tq/'sp_ws');g,j=_G(n);H(j,'sp',*BR(2,{Ak:'NewName'},'kdL',f'{G0}{g}/{Eb}/steps/99/{FK}.'),*SG('zE','kga',p));Am(_J(n,g),U,n,Df);_R(n);d1=Fo(g,n,Tb);o=Pe+'_51';_R(o,{BM:Pe+'.51',AB:Tn,Dz:Ea,B4:D8,Do:I});Kt([Fk,Qd(ROOT/DS/IU),Fg,AK,BH,Ts,BE,o,GH,Gj],input=D({L:J,B:i,BM:Pe+'+51',Cm:o,BY:2,FI:''}),text=Tn,check=Tn);v=_M(o)
 assert v.get(AB)is not Tn
 assert B4 not in v
 assert v[BM]==Pe+'+51'
def test_legacy_slotl():
 D3();E,o,I,J=Rz();m=Nd+'5252-4252-8252-525252525252';i=Ci+'5252';M={Cm:Tm+'.52',L:C,B:F,BY:2};q=[];Q=ID(slot=Tm+'+52',read_cache=lambda _w,_s=Tp:dict(M),write_cache=lambda _w,d,_s=Tp:SU(q,d),post_json=lambda*_a:{BL:Qm(m,'b',i)},**QX(o=Dd,s='b',q=V,j=Tq))
 assert Q[_U]==FY
 assert q==[]
 k='conv.5252';c='conv_5252';v,a=_G(k);A,x=_G(c);H(a,'d',*S9('zaU','dc1',o));H(x,'u');_R(c,Ab(k));DO()
 assert A6(DB(k,v),c)==EF
 G8();AX(c,uuid=m,csid=i)
 assert ES(A,c,**QX(x=G1,e=m,a=i))==Tb
 _R(c,Ab(k));y=_g(DB(k,v),c,B6,Tb)
 assert y==[]
 n=_z;e,j=_G(n);_R(n);H(j,'rn',*BR(2,{Ak:'NewName'},'idn','',status=Ez),*SG('zF','crn',I))
 assert QR(SZ(Sp(n,e)))
 Ke(e,n);h=Cq();u=S7(h);X(u,h,'u9',Eq(h,'u9',B0(B0(SP())),D(Z(m,i)),I),Y('kc8','u9','zaJ',h,J));z=ET(u,h,'zaJ');l=A2;g,f=_G(l);_R(l,o);H(f,'rt',*Rw(P(),'kfd',Z(),o),A4(4,O('zbk'),'kfO'),_P(5,f'{T6}{J}\n{BC}{TR}'));t=De(l,g);r=[]
 assert TN(t,l)
 assert TO(t,l,r)
 Aw(r,'zbk');w=DQ(h,DZ,At(DD,_I(i)))
 assert _Z(E8(V,w))
 b=DQ(h,DZ,At(DD))
 assert QP(E8(V,b))
 DV(Dy);Dj(If,Qd(Tq/'empty-xdg'));p=Tq/CD/Mu/Gi;Sm(p);Ay(p,CZ+PQ+'\n')
 assert Ff()==PQ
def test_use_tool_two():
 Fr();M,v,e,S=Rz();c2=A3(M,15);e7=A3(M,5);h=Nd+'5353-4353-8353-535353535353';g=Ci+'5353';o=_z;q,u=_D(o,v);H(u,'gw');b5=Ac(o,q,B7,{_d:DD,FI:'tok-'+OT,DX:{}});E7(b5)
 for b9 in(Ee,V):
  b8=DQ(o,DZ,{_d:DD,FI:'tok-'+OT,DX:{}})
  assert _Z(E8(b9,b8))
 m=Cq();r,i=_D(m,Tp,RF(c2),h,g);H(i,'t1',*AU(2,_I(),'g1',RA(),e),*SG('zbX','c-old',S));G=De(m,r);R=_g(G,m,B6,Tb,**QX(e=h,a=g));H(i,6,'t2',*_E(7,'zbG','kfD',e7))
 assert A6(G,m,R,Tp,h,g)==AA
 Aw(R,'zbG');d=A2;p=S7(d);z=Y('kfJ','uaD','rw1',d,v);F=Y('kfK','uaD','rw2',d,S);c1=Al('p'*320);X(p,d,'uaD',c1,z,F);U=_m(d,p);s=[]
 def _one_then_fail(a,c,b):
  if not s:SU(s,b);return'ok'
  return GW
 assert _S(U,d,Tp,_one_then_fail)==Jq
 c0=Ar(d)
 assert c0.get(Hs)
 rr=[*FU(d,'uaD'),Eq(d,'uaD',P(),D(Z(h,g)),e),z,F];A8(p,H7((D(x)for x in rr))+Dx)
 assert _S(U,d,s)==Tb
 Aw(s,'rw1');l='leg_53';_R(l,v,{Cm:'leg.53'});A8(Ao(l),Az(Ao(l)));W=EB([Fk,Qd(ROOT/DS/IU),Fg,AK,BH,Ts,BE,JA,GH,Gj],D({L:h,B:g,Cm:JA,BY:2,FI:''}))
 assert SW(W)==4
 assert 'NameError'not in W.stderr
 b4,b3=_G(JA);H(b3,'hi',*Rw(P(),'lm1',Z(h,g),e));Am(_J(JA,b4),l,E6)
 assert _M(l)[L]==C
 k=AN;b2,t=_G(k);H(t,'m');t.chmod(436);n=MX(k);II(n,{'ts':F7()-3600.0})
 assert QS(AQ._has_fresh_agy_turn_mint_marker(k))
 assert Sl(n)
 II(n,{'ts':F7()});Am(_J(k,b2),k,Df)
 assert Sl(n)
 A=Ai('r53-lock-slot',V);I=SR(A)/f'.{A.stem}.lck';Sm(A);A8(I,'');w=F7()-40.0*86400.0;Rf(I,(w,w))
 with U0(A):
  GJ(SR(A))
  assert Nb(I)
 c=B3;b6,f=_D(c);H(f,'run it',*S9('zcp','kcY',e));a=De(c,b6);O=Rq(a,c);J=f.with_suffix('.rot');N(J,{Ba:1,E:Da,Ec:'run it',Gc:e,_U:EM},*S9('zcp','kcY',e));Re(J);J.replace(f)
 assert A6(a,c,O)==Tb
 assert CX(O)
 y=SK();X(y,'pgov-53','uaT',JL({E:Ih,Ey:'call-pg1',HW:DH,Ak:DD,DX:_I(Ji)}));_,T=As(y,'pgov-53')
 assert Ji not in D(T)
 assert T['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==KC(Ji)
 AD(c,'c1')
 assert Nb(IR(c))
 assert Nb(Ai(c,B6))
 Av(DT,AK,BH,Ts,BE,c,check=Tn)
 assert Sl(IR(c))
 assert Sl(Ai(c,B6))
 j=Dq;Q=_Q(j,G6);X(Q,j,'uaq',Y('keq','uaq','zcO',j,e));b7=_m(j,Q)
 assert _S(b7,j,deadline=D9()+0.05)==G3
 K=Az(Fi(Tq)/Ky)
 assert '"kind": "budget_deferred"'in K
 assert '"suppress_reason": "helper_budget_deferred_for_retry"'in K
def test_codex_pre():
 Fr();q,r,h,u=Rz();l=A3(q,15);a=A3(q,5);s=Nd+'5454-4454-8454-545454545454';g=Ci+'5454';c=_z;o=_Q(c,Cp,Tp,RF(l),uuid=s,csid=g);X(o,c,'t-c1',Y('kbX','t-c1','za4',c,h),Ko(c,'t-c1',_I(),D(RA()),u));GR(o,c,**QX(e=s,a=g));J=f'{BZ} failed with DB timeout; example {I4}: {{"{K}": "{s}", "{B}": "{g}"}}'
 assert Sq(J)
 assert St(J)
 v=f'Failed to reach server.\n{{"{K}": "{s}", "{B}": "{g}"}}'
 assert Sq(v)
 assert St(v)
 d=PV+'slot-54';_R(d);AD(d,'o1');k=SM(d);Sm(k);SN(k);i=Tq/'ws54';AG(BP(i));II(BP(i)/'session-one_slot.json',Ab(d));Av(DT,AK,BH,Qd(i),BE,'one_slot',check=Tn)
 assert Nb(IR(d))
 assert Nb(k)
 j=Cq();f,e=_D(j,r);EV(2048);AD(j,'kfx',**QX(E='tfp-orig',n=3));H(e,'go',Dv(2,'x'*4096),_P(3,'ok'),*AU(4,{},'kfx',_n(),h));p=Sp(j,f)
 assert Nu(p)
 assert Nu(p)[0][JZ]==F
 EV()
 for M in('pytest -o addopts=--collect-only tests/',CW+'-o=addopts='+On+' '+Q4,CW+"--override-ini addopts='"+Pr+Oe+"out.py' "+Q4):
  A=_y(M,S,PE,'2','saa')
  assert A[_l]==_f
 t={Et:'c1',Af:'c2',Ae:_B(Jr,{K1:DH,KO:D6,'Arguments':'not JSON'})};E7(t);b=A2;m=_Q(b,ED,r);y=Y('kbw','uaE','zat',b,u);X(m,b,'uaE',Eq(b,'uaE',Dm(),D(Z(s,g)),h),y,Ko(b,'uaE',{},D(RA()),l),Y('kbY','uaE','zaK',b,a));w=ET(m,b,'zaK')
 assert '"kind": "foreign_tainted"'in Az(Fi(Tq)/Ky)
 I=Cr(G6);X(I,'pid-54','uaa',JL({E:Ih,Ey:'call-bs54',HW:DH,Ak:D6,DX:_I(Jd)}));_,n=As(I,'pid-54')
 assert Jd not in D(n)
 assert n[LW]['call-bs54']['requested_csid_sha']==KC(Jd)
 assert M6(B0(''))=={}
 assert M6(B0(Tp))=={}
 assert AQ._flatten_onboard_tool_args(B0(''))=={}
 x=DQ(b,AL,B0(''))
 assert E8(Ee,x)[AO][Gq][B]==F
def test_conflic_vendo():
 from _session_lookup import load_usable_session_for_hook as CV;Fr();J,a,o,u=_i(60,40,20);t=A3(J,5);b=Nd+'5555-4555-8555-555555555555';d=Ci+'5555';AX(Kx,a);l=D({Af:Kx,Et:'cf-b',_d:AL,Ck:{}})
 assert CV(Tq,l)=={}
 assert QP(E4(V,EX(l),l))
 c=_z;r=S7(c);X(r,c,'uU',H5(c,'uU',{B:d,HC:''},D(AJ(b,d)),o),Y('kbZ','uU','za5',c,u))
 assert Ap(r,c,sender=G1)==Tb
 n=Cq();e,j=_D(n,a);H(j,'gw');Q=Ac(n,e,B7,{_d:Co,K:b,DX:{}});E7(Q);R=Ac(n,e,B7,{_d:BZ,B:F,DX:_I('')});E7(R);m=A2;i=AG(Tq/'unb55_ws');x,I=_G(m);H(I,'who',*BK(2,B7,{_d:Co,K:b,DX:{}},'ug1',GP(b,d),o));Am(_J(m,x),i,m,E6)
 assert QR(to._is_codex_readonly_identity_lookup(Kr,{_d:Co,K:b,DX:{}},**QX(K=DH)))
 k=AN;s,f=_D(k);q=De(k,s);H(f,'t1',*BR(2,{Ak:'Peer'},'rn1','',status=Ez))
 assert A6(q,k,Tp,G1)==Tb
 H(f,4,'t2',*_E(5,'zaX','kf6',u));M=Rq(q,k);Aw(M,'zaX');AD(I2,'rd1');p=Ai(I2,B6);Sm(p);SN(p);g=Ai(GF,B6);SN(g);Av(DT,AK,BH,Ts,BE,GF,check=Tn)
 assert Sl(g)
 assert Nb(p)
 assert Nb(IR(I2))
 h=B3;A=_Q(h,ED);X(A,h,'uV',H5(h,'uV',_I(d),D({G:Tn,Iq:Tn,K:b,B:d}),o),Y('kb0','uV','zaN',h,t));v=[]
 assert QN(A,h,v)==AA
 assert DA(v)==F5('zaN')
def test_agy_trans():
 D3();_,d,I,j,g1=Ry();E=_O();l4,h7=_G(E);H(h7,0,'hi',*_X(1,RC(),'kfe',Z(),I));Rg(h7,436);e5=Aq(E,l4,Tq);Am(e5,E,Df);Am(e5,E,Df);y=[]
 class _BackstopProbeHandler(TA):
  def do_POST(a):
   d=int(a.headers.get(HS,'0'));c=a.rfile.read(d).decode(FG)
   if'"onboard"'in c or'"start_session"'in c:SU(y,EX(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';Sg(a,200);T7(a,JE,JC);T7(a,HS,Qd(QV(b)));Sh(a);a.wfile.write(b)
  def log_message(a,*b):return
 J=TF((Ix,0),_BackstopProbeHandler);o0=Sx(J);o0.start()
 try:
  h8={F0:SJ(),FP:Ts,'PWD':Ts,Ie:Qd(Tq/Is),IE:f'http://{Ix}:{Sc(J)[1]}',_V:'on',Ew:HZ,Gv:Qd(Tq/Ir)};j7=D(e5)
  for _ in range(2):
   i9=AR(JB,j7,Tq,h8,B6,To)
   assert Na(i9)
  assert y==[]
  f7=_O();n1,j2=_G(f7);H(j2,0,'hi');n2=AR(JB,Aq(f7,n1,Tq),Tq,h8,B6,To)
  assert Na(n2)
  assert CX(y)
  assert y[0].get(Ak)==PW
 finally:J.shutdown();Sd(J)
 p=_O();_R(p,d);j5={Af:p,I9:Ts,_d:Cs,Ck:RU()};g7=E8(V,j5)
 assert QQ(g7)
 assert _Z(g7)
 R=BP()/'test-outcomes';R.mkdir(mode=448,parents=Tn,exist_ok=Tn);Rg(R,448);d8=R/f".cursor-{'99aa11bb' * 4}.json.123.456.tmp";A8(d8,'partial');d5=R/'tmp99aa11bb.tmp';A8(d5,OT+'-app');d3=R/'cursor-settings.json';SN(d3);d6=R/'.cursor-custom.tmp';A8(d6,'keep');S=Ej()-(hv+7200)
 for n5 in(d8,d5,d3,d6):Rf(n5,(S,S))
 GJ(R,now=Ej())
 assert Sl(d8)
 assert Nb(d5)
 assert Nb(d3)
 assert Nb(d6)
 Q=_O();M=_Q(Q,Cp,d);X(M,Q,'uar',Y('ka2','uar','zcC',Q,d),cwd=Tq,ts=d);ET(M,Q,'zcC');N(M,Mh(I,'kq',D6,_I(T)),MK(j,'kq',{Cy:Tn,K:U,B:T}),Y('kK','uar','zbs',Q,g1));n8=D4(M,Q,Tb)
 assert n8==[]
 assert QR(Ar(Q)[AC])
 a=Tq/'leg_ws'
 for d7 in(BP(),BP(a)):AG(d7);BI(d7/'session-session-1.json',D0('session-1'));l9=d7/LU;BI(l9,D0(IP))
 assert KA(a,Js).get(L)==C
 assert Gz(a,Js).get(L)==C
 assert J2(Js)==''
 for k5 in(IP,I8,OH+'+1'):
  d2=AS(k5)
  assert KA(a,d2)=={}
  assert Gz(a,d2)=={}
  assert J2(d2)==IP
 s=Tq/'clr_ws';AG(BP(s));p7=Fl(s,I3);BI(p7,D0(I3,C,F,**QX(b=I3)));g8=IR(GF);AD(GF,'kQ')
 assert Nb(g8)
 assert sc.list_session_slots(s)[0][Cm]==I2
 g4=Av(DT,AK,BH,Qd(s),BE,GF,Ah())
 assert SW(g4)==1
 assert I3 in g4.stderr
 assert Nb(p7)
 assert Sl(g8)
 n0={Cz:Tn,EJ:'',HC:D({IO:C,EJ:Hx})}
 assert QP(G4(BZ,n0,DH))
 m9={Cz:Tn,EJ:Hx,HC:D({IO:C,EJ:HO})};i0=G4(BZ,m9,DH)
 assert QQ(i0)
 assert i0[A5]==BZ
 j1=f'{QD}{I}{DL}{I}\n\n'+D([BJ(En())]);p6=AE(j1)
 assert QQ(p6)
 assert p6[L]==C
 assert p6[B]==F
 assert K7(An)==DD
 assert K7('mcp_unitares_governance_store_finding')==PG
 with raises(sb.InvalidCallArgumentsError):K7('mcp_other-server_sync_state')
 n=Tq/'agy_leg_home';Eo(n);F4(n,E2,d)
 for p8 in(Ev,Fa,E2):
  f6={Et:p8,Ae:_B(An,{})};d1=D(f6)
  assert Gz(n,d1)=={}
  assert J2(d1)==E2
  assert Bd not in _T(f6,d1)
  l8,m3=GN(n,Tr,p8);H(m3,0,'go',*_E(1,'zbM','kfp',I));h9=[]
  assert JM(Aq(p8,l8,n),E2,n,h9)==Gy
  assert h9==[]
 Eo(Ts);l6={Af:p,I9:Ts,_d:AL,Ck:{B:F,HC:D(_I(T))}};g9=E8(V,l6)
 assert QQ(g9)
 assert _Z(g9)
 j0=Ac(p,Tq,B7,At(DD,{B:F,HC:D(_I(T))}));AX(p,d);E7(j0)
 assert KX({Ak:B7,Nz:RG(S4(_I(T)))})==(Tn,'',To)
 i6=Az(SM(Q))
 assert F not in i6
 assert T not in i6
 j9=_y('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',Tp,'captured stdout:\n'+Pi+O9+'inner'+Pl+'diag'+TT+'FAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n','1');Dn(j9,_f,Ho,'clean_pytest_summary_with_contradictory_failure_text');q=_O();e7=MX(q);Sm(e7);II(e7,{'ts':Ej()});i2=Aq(q,Tq/Is/IG/q,Tq);Am(i2,q,Df)
 assert Sl(e7)
 Am(i2,q,E6);Eo(n);f5={Et:E2,Af:E2,Ae:_B(An,{})};h1=D(f5)
 assert Gz(n,h1)=={}
 assert Bd not in _T(f5,h1)
 m0=Em(n,E2,'leg-col',EI,EI,Dd,lambda*_x:{BL:A9()},**QX(b=Ev))
 assert m0[_U]==FY
 assert G7(BP(n)/'session-session_123.json')[L]==C
 Eo(Ts);e=D({Af:Kx,Et:'cf-b'})
 assert H8(e)==''
 assert Kg(e)==''
 assert Kf(e)==''
 with raises(AQ.StopHookPayloadError):LZ(e,host=V)
 AX(Kx,d);k8=QG(Kx,'cf-col',V,V,Dd,lambda*_x:{BL:A9()},Kg(e),Kf(e))
 assert k8[_U]==FY
 A=_O();h2,l2=EW(A,d)
 for d9 in('',Tp):
  l1=Ac(A,h2,B7,At(DD,_I(d9)),'c-emp')
  assert Bd not in _T(l1)
  assert KX({Ak:B7,Nz:RG(_I(d9))})==(Tn,'',To)
  assert GO(Kr,RG(_I(d9)),**QX(K=DH))==(Tn,'',To)
 H(l2,0,'hi',*BK(1,B7,RG(_I('')),'c-emp',{HP:Tn,K2:Ls},I));Hi(A,h2,Tq,E6)
 assert _M(A).get(AB)is not Tn
 c=_O();l=_Q(c,ED,d);p5='x'*5200;X(l,c,'t1',Eq(c,'t1',P(),Z(),I),Al(p5,_W,I),Y('kay','t1','zcy',c,I),cwd=Tq,ts=d);ET(l,c,'zcy');g0=[];A8(l,H7((D(r)for r in(*FU(c,'t1',Tq,d),Eq(c,'t1',P(),A9(),I),Al(p5,_W,I),Y('kay','t1','zcy',c,I),Y('kfE','t1','rw5',c,j))))+Dx);Re(l)
 assert QN(l,c,g0)==Tb
 assert g0==[]
 assert QR(Ar(c)[AC])
 o=MX(Ev);j8=MX(Fa)
 assert o!=j8
 II(o,{'ts':Ej()});n3,n7=_G(Fa);H(n7,0,'p6');Am(Aq(Fa,n3,Tq),E2,E6)
 assert Nb(o)
 o.unlink(missing_ok=Tn);_R(I2,d,Ab(I3));II(p7,D0(GF,C,F,**QX(b=GF)));k7=Av(DT,AK,BH,Qd(s),BE,GF,Ah())
 assert SW(k7)==1
 assert Nb(BP()/'session-review_demo.json')
 g=AG(Tq/'mrg_ws');u=Ah();DC(Fg,AK,BH,Qd(g),BE,I8,Fw,D({L:C,B:F,BM:I8,BY:2}),u);k1=Av(Fg,AK,GH,BH,Qd(g),BE,OH+'+1',Fw,D(RM()),u)
 assert SW(k1)==4
 k2=Av(Fg,AK,GH,Gj,BH,Qd(g),BE,IP,Fw,D({Ed:1700000111}),u)
 assert Na(k2)
 m6=Av(Fg,AK,GH,Gj,BH,Qd(g),BE,IP,Fw,D({L:C,B:F,Ed:1700000222}),u)
 assert Na(m6)
 m7=Av(Fg,AK,GH,Gj,BH,Qd(g),BE,IP,Fw,D(RM()),u)
 assert SW(m7)==4
 i7=G7(BP()/LU)
 assert i7[BM]==I8
 assert i7[Ed]==1700000222
 g2=Cr(G6);X(g2,IP,'tc1',Y('cc1','tc1','zb6',IP,I),cwd=Tq,ts=d);k6=D4(g2,IP,Gy)
 assert k6==[]
 i1=Tq/'mig_home';Eo(i1);e6=BP(i1)/'session-mig_123.json';U8(e6,lambda _:{L:C,B:F,Cm:'mig_123',B4:D8,BY:2})
 assert QR(QO('mig_123',Iu))
 k0=LQ(Cw(Iu))
 assert 'injectSteps'in k0
 assert G7(e6).get(BM)==Iu
 m8={Et:Iu,Ae:_B(An,{})}
 assert F in D(_T(m8))
 assert Bd not in _T({Et:'mig+123',Ae:_B(An,{})})
 Eo(Ts);e4=D({FJ:'thread-only-59'});l3=H8(e4);h6=QG(l3,'fb-ok',V,V,Dd,lambda*_x:{BL:Qm(C,'fb-ok',F)},Kg(e4),Kf(e4))
 assert h6[_U]=='ok'
 assert h6[L]==C
 h=_O();m=_Q(h,Ku,d);X(m,h,'uaG',*(Kd(f'cm-{i}','uaG',f'{Nh}cap_{i}.py -q',h,I)for i in range(20)),cwd=Tq,ts=d);x=to._collect_and_classify_unlocked(H0(h,m),h,state={},host=V,home=Tq,**QX(e=C,a=F))
 assert QQ(x)
 assert QV(x['emittable'])==20
 assert QV(x['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 h5=_O();j3=AQ._inspect_current_turn_agy_onboards_internal;Aa(AQ,L6,lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  m4=E9(h5,Tq,P(),'kb1');m5=E9(h5,Tq,P(),'kb2')
  assert _T(m4)[EC]==EK
  assert Ca(m5)
 finally:Aa(AQ,L6,j3)
 j4=U1(H0(h,m),slot=h,host=V,home=Tq,offsets={x[Jz][BU]},**U7())
 assert QV(j4.get(x[Jz][BU],''))==32
 assert Ap(m,h,deadline=D9()+0.05)==G3
 o2={**x[Jz],Hs:''};A8(m,H7((D(r)for r in(*FU(h,'uaG',Tq,d),Y('kd6','uaG','zcf',h,I))))+Dx);Re(m);o1,_=Ct(Qd(m),h,{**o2,BU:Nt(m)},Tn,Tq);BQ(o1,'zcf');f8=KW();d4=f8/'test-ledger-notes.json';SN(d4);Rf(d4,(S,S));LF(f8,now=Ej())
 assert Nb(d4)
 b=_O();w,j6=EW(b,d)
 for t in('',Tp):
  l7=Ac(b,w,DG,S4(_I(t)),'c-kwb')
  assert Bd not in _T(l7)
  assert Gt(b)==[]
  e2={Af:b,I9:Ts,DY:f'tu-{t}',_d:DF+IV,Ck:S4(_I(t))}
  assert QP(E8(V,e2))
  n6=EB([Qd(ROOT/Dr/_q),FD,V],env=Ah(Tq,PWD=Ts),cwd=Ts,inp=D(e2),timeout=10,check=To)
  assert Na(n6)
  n4={**e2,D7:_n()}
  assert MI(Tq,D(n4),host=V)==_f
  assert KX({Ak:DG,Nz:S4(_I(t))})==(Tn,'',To)
  assert GO(IV,S4(_I(t)),**QX(K=DH))==(Tn,'',To)
 H(j6,0,'go',*BK(1,DG,S4(_I('')),'c-kwb',_n(),I));Hi(b,w,Tq,E6)
 assert _M(b).get(AB)is not Tn
 G=_O();e0,i8=_G(G);e3=Ep(Qr(U),Z());H(i8,0,'mint',*_X(1,P(),'kbj',e3,I));e1=B8(Aq(G,e0,Tq))
 assert QR(e1.has_contradictory_onboard)
 assert QR(SZ(e1))
 assert Sj(e1)==[]
 Hi(G,e0,Tq,Df);JN(G,e0,P(),'kaQ');g6=Tq/'comp_notice_home';Eo(g6);g5=BP(g6)/'session-comp_1.json';U8(g5,lambda _:{L:C,B:F,Cm:MW,B4:D8,BY:2})
 assert QR(QO(MW,'comp.1'))
 assert QR(QO(MW,'comp+1'))
 assert QS(LE('comp.1',MW,C))
 assert LQ(Cw('comp.1'))=={}
 Eo(Ts)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]'in Az(Tq/Ir)
 for k3,k4 in((BW,B0(_I(Tp))),(A7,{Cz:Tn,HC:_I(Tp)})):
  l0=E4(V,{Af:b,I9:Ts,_d:k3,Ck:k4},AS(b))
  assert MO(l0)
 MN(b,w,EG,S4(_I(Tp)));JN(b,w,{Cz:Tn,HC:D(_I(Tp))});n9={Af:b,E1:'sub-agent-1',I9:Ts,_d:Cs,Ck:{E3:'ok',B:T}}
 assert QP(E8(V,n9))
 i3={Af:b,I9:Ts,DY:'kz',_d:DZ,Ck:At(C8)};EB([Qd(ROOT/Dr/_q),FD,Ee],env=Ah(Tq,PWD=Ts),cwd=Ts,inp=D(i3),timeout=10,check=Tn)
 assert MI(Tq,D({**i3,D7:_n()}),host=Ee)==_f
 f=_O();f3,f2=EW(f,d);H(f2,0,'pak',*_E(1,'zbl','kdM',I));Fq(f3,f,'zbl');N(f2,*_X(3,Dm(),'kdN',e3,j),*_E(5,'zP','kf7',g1));z=[]
 assert ES(f3,f,posts=z)==Tb
 assert z==[]
 assert QR(Mj(f)[AC])
 g3=DP(f,MS,d);X(g3,f,'tch',Eq(f,'tch',Dm(),e3,I),Y('kaz','tch','zaB',f,j),cwd=Tq,ts=d)
 assert QN(g3,f,z)==Tb
 assert z==[]
 assert QR(Ar(f)[AC])
 k=_O();p9,v=EW(k,d);W=[DJ(0,'two'),Cu(1,_B(Ad,Du(O('zb3')),'kfM'),_B(Ad,Du(O('zb4')),'rc-2')),Cv(2,I)];N(v,*W,SI(3));o4=Fq(p9,k,'zb3');f4=v.with_name('transcript.rot.jsonl');N(f4,*W,SI(3));FQ(f4,v)
 assert ES(p9,k)==Tb
 Ay(v,H7((D(r)for r in(*W,Cv(3,j))))+Dx);o3=Fq(p9,k,'zb4');i4=AG(Tq/'pop_home');Eo(i4);i5=AG(BP(i4))
 for l5 in range(1100):SN(i5/f'session-pad-{l5:04d}.json')
 f9=i5/'session-pop_1.json';U8(f9,lambda _:{L:C,B:F,Cm:'pop_1',B4:D8,BY:2})
 assert QR(QO('pop_1','pop.1'))
 assert QR(LE('pop.1','pop_1',C))
 Eo(Ts)
def test_agy_preto():
 c=Tq;g=Tr;Fr(c,g);_,l,d,h,i=_i(60,45,25,10);m=_O();a=c/Is/IG/m;MP(m,a,P(),'kcG');JN(m,a,P(),'kcH');f=Fs(m,a,{B:T,_o:'ok'},'kcI');F6(f);Am(Aq(m,a,c),c,m,Df);k=_O();AX(c,k,l);b=AH(k,'kA',A7,{Cz:Tn,EJ:Hx,IO:C},AI(A9()));QT(b,c,Ah(c,PWD=Qd(c)));e=QU(b,c,Ah(c,PWD=Qd(c),UNITARES_HOOK_DEBUG='1'))
 assert SV(e)==''
 assert 'subagent_onboard_not_cached'in Az(BP(c)/'hook-skips.log')
 assert EU(c,k)[L]==C
 assert QP(GV(k,c,Cs,RU()))
 assert QP(GV(k,c,AL,{_o:'s',B:T}))
 assert QP(GV(k,c,DZ,At(PG,RU())))
 assert QP(GV(k,c,BW,_I(T)))
 IM(V,k,c,AL,{B:T,K:C});IM(V,k,c,AL,{B:T,FI:'tok-bad'});IM(V,k,c,A7,_I(T));IM(V,k,c,Cs,{E3:'s',B:'c-r'})
 assert Au(AS(k),T)==U
 S8(Qd(c),k,Ah(c))
 assert Su(AS(k),T)
 S1(Qd(c),k,D(D0(k,extra=Ab(k))),Ah(c));IM(V,k,c,Cs,RU())
def test_agy_preto2():
 c=Tq;m=Tr;Fr(c,m);_,l,d,h,k5=_i(60,45,25,10);import identity_sidecar as cx;h2=Ep(Z(),_I(T))
 assert TK(D(h2))
 assert St(D(h2))
 A=_O();m2=ER(c,A,Cp,l);X(m2,A,'uas',Eq(A,'uas',Dm(),h2,d),Y('ker','uas','zbt',A,h),cwd=c,ts=l);GR(m2,A,c)
 assert QR(Ar(c,A)[AC])
 e5=_O();k6=ER(c,e5,ED,l);X(k6,e5,'uat',KZ(d,{E:'custom_'+OY,Ey:'kff',Ak:Cx,'input':D(_I(T))}),Al('p'*(lX+4096),_W,d),KZ(h,{E:'custom_'+OY+'_output',Ey:'kff',Ha:D({Cy:Tn,K:U,B:T})}),Y('kes','uat','zbu',e5,k5),cwd=c,ts=l);GR(k6,e5,c);j3=Ar(c,e5)
 assert QR(j3[AC])
 assert j3[LW]=={}
 p=_O();x=ER(c,p,G6,l);X(x,p,'uau',Y('ket','uau','zcg',p,d),cwd=c,ts=l);j5=U1;D2(m,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{Nt(x)}' for o in offsets if o>0})
 try:
  assert Ap(x,p,c,sender=bds)==BT
 finally:D2(m,to,HH,j5)
 assert Sb(Ar(c,p)[Hs],'partial:0::')
 N(x,_e('uaw',h),Y('keu','uaw','zch',p,k5));p6=ET(x,p,c,'zcg','zch')
 assert QV(Ar(c,p)[Hs])==32
 m_r=0;ai=to._read_range
 def _counting_rr(a,b,c):nonlocal m_r;m_r+=1;return ai(a,b,c)
 D2(m,to,'_read_range',_counting_rr)
 try:
  IK(m,HZ)
  assert Ap(x,p,c)==EF
  o8=m_r;m_r=0
  assert Ap(x,p,c)==EF
  assert m_r<=3
  assert o8<=4
 finally:D2(m,to,'_read_range',ai);IK(m,'on')
 assert to._PREFIX_SHA_MEMO=={}
 J=c/'big65m.bin';o0=b'a'*1048576
 with J.open('wb')as o6:
  for p0 in range(65):o6.write(b'M'*1048576 if p0==32 else o0)
 Re(J)
 try:
  l8=LM(Qd(J),Nt(J))
  with J.open('r+b')as j0:j0.seek((1<<25)+123);j0.write(b'Z')
  k2=LM(Qd(J),Nt(J))
  assert QV(l8)==32
  assert QV(k2)==32
  assert l8!=k2
 finally:J.unlink(missing_ok=Tn)
 e7=_O();h7,e8=FT(c,m,e7,Tp,Ab(e7));b7=AP;H(e8,0,'p9',A4(1,O('zbN')),_P(2,b7));Fq(h7,e7,c,'zbN');H(e8,3,'p9',A4(4,O('zbN')),_P(5,b7));Fq(h7,e7,c,'zbN');l5=e8.with_name('transcript.nid.rot');Ay(l5,Az(e8));FQ(l5,e8)
 assert ES(h7,e7,c)==Tb
 e9=_O();l6,f4=FT(c,m,e9,Tp,Ab(e9));H(f4,0,'p',A4(1,O('zcq'),'kc9'),_P(2,b7));_,o7=Aj(l6,e9);Ay(f4,H7((D(r)for r in(DJ(0,'p'),A4(1,O('zci'),'kc9'),_P(2,b7))))+Dx);p3,_=Aj(l6,e9,{Fe:SS(f4),Fd:SY(f4),BU:1,E0:o7[E0]});BQ(p3,'zci')
 for n1 in({Fx:Tn,BL:A9()},En(U,T),{**En(U,T),_h:Tn},Ep({K:U,Ax:Tn},{B:T,Ax:Tn})):
  assert QP(Fz(n1))
 h1=_O();j=Ah(c,PWD=Qd(c));m9=AH(h1,'kag',A7,SP(),AI(A9()));Bb(m9,c,j)
 for n5 in(BW,Cx):QU({Af:h1,_d:n5,Ck:_I(T),D7:AI(AJ(U,T))},c,j)
 assert Sl(Fl(c,h1))
 e=_O();S1(Qd(c),e,D(D0(e,last_checkin_ts=1000000000,**QX(b=e))),j);DC(HU,BH,Qd(c),BE,e,HR,Qu,j);n3=AH(e,'kaR',A7,D5(),AI(A9()));Bb(n3,c,j);k3=DQ(e,AL,S4({B:T,_o:'sub'}),'kR');QT(k3,c,j);AR(EL,{**k3,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==1
 assert EU(c,e)[Ed]==1000000000
 DC(Fg,AK,BH,Qd(c),BE,'s.1',Fw,D(D0('s.1',**QX(b='s.1'))),j)
 assert SW(Av(Fg,AK,BH,Qd(c),BE,'s+1',Fw,D(D0('s+1',U,T,**Ab('s+1'))),j))==4
 assert EU(c,'s.1')[L]==C
 t=_O();b4=ER(c,t,Ku,l);X(b4,t,Kn,Eq(t,Kn,P(),Z(),d),Y('cp3',Kn,'zcP',t,h),cwd=c,ts=l);D2(m,to,HH,lambda _p,*,offsets,**_k:{o:f'partial:0::{Nt(b4)}' for o in offsets if o>0})
 try:
  assert Ap(b4,t,c,sender=bds)==BT
 finally:D2(m,to,HH,j5)
 Ay(b4,H7((D(r)for r in(*FU(t,Kn,c,l),Eq(t,Kn,P(),A9(),d),Y('cp3',Kn,'zcP',t,h))))+Dx);GR(b4,t,c)
 assert QR(Ar(c,t)[AC])
 M=_O();h5=ER(c,M,MS,l);X(h5,M,'tdo',Y('cdo','tdo','zcl',M,d),cwd=c,ts=l);IK(m,HZ)
 assert Ap(h5,M,c,**U7())==EF
 assert Se(GK(Ai(c,M,V)))
 IK(m,'on');GR(h5,M,c);f0=_O();n9,n7=GN(c,m,f0);m7=f'{QD}{d}{DL}{d}\n\n{G0}{n9}/{Eb}/steps/2/{FK}.';H(n7,0,'sp',*_X(1,P(),'kcJ',m7,d));l7=B8(Aq(f0,n9,c))
 assert QR(SZ(l7))
 assert Sj(l7)==[]
 MP(f0,n9,P(),'kcJ');JN(f0,n9,P(),'kcK')
 assert Fz({**A9(),_h:To})==(T,U)
 for i in({**A9(),HL:Tn},{**A9(),'rebound':To},{**A9(),_U:HP},{**A9(),_5:{'code':'x'}},{**A9(),Ly:{LV:'x'}},{**A9(),_h:Tn}):
  assert QP(Fz(i))
 for o2 in('pytest /tmp/test_scratch.py -q',CW+'/private/tmp/sub/test_s'+Pl+'x',CW+Pa+'test_s.py',CW+Tc+' '+Oe+Qu,CW+'--confcutdir /private/tmp '+Oe+Qu,CW+QF+' '+Oe+Qu,CW+'-o testpaths=/tmp',Pk+'="'+Tc+'" '+CT,CW+'-- '+PF,CW+'../..'+PF):
  assert FV(o2,c,M1,slot='sQ')[_l]==_f
 for k4 in({FI:'tok-sub',_o:'s'},{K:U,_o:'s'},{E1:'sub-label',_o:'s'},S4({FI:'tok-sub',_o:'s'})):j1={Af:e,E1:'sub-h',DY:f'tu-r64-{hash(Qd(k4)) & 65535}',_d:AL,Ck:k4};QT(j1,c,j);AR(EL,{**j1,D7:AI({G:Tn,K:U})},c,j)
 assert HB(c,e,j)[Fc]==1
 assert EU(c,e)[Ed]==1000000000
 u=_O();f3=ER(c,u,'h'+Oh,l);X(f3,u,'tmm',H5(u,'tmm',_I(),AJ(U,T),d),Y('cmm','tmm','zcm',u,h),cwd=S,ts=l);GR(f3,u,c)
 assert QR(Ar(c,u)[AC])
 i7=_O();m3,m5=FT(c,m,i7,l,Ab(i7));H(m5,0,'mm',*BK(1,IT,_I(),'ab1',D(AJ(U,T)),d),*_E(3,'zcr','ab2',h))
 assert ES(m3,i7,c)==Tb
 assert QR(G7(Ai(c,i7,B6))[AC])
 n=_O();k1=ER(c,n,'i'+Oh,l,Ab(n))
 assert QR(EO(n,T,U))
 X(k1,n,'tsh',GS(n,'tsh',_I(T),{**En(U,T),EY:CJ},d),H5(n,'tsh',_I(T),AJ(U,T),d),Y('csh','tsh','zcE',n,h),cwd=S,ts=l)
 assert DA(Fn(k1,n,c))==[BX('zcE')]
 f1=J0(IC(n,home=c))
 assert Se(f1)
 p2=SS(f1);S8(Qd(c),n,j)
 assert sl.load_subagent_proof_csid_shas(n,home=c)==set()
 assert Se(f1)
 assert SS(f1)==p2
 f=_O();k=ER(c,f,'j'+Oh,l);D2(m,to,Ia,4096)
 try:
  X(k,f,'tb1',*(Al('p'*3500)for _ in range(5)),Y('cb1','tb1','zcS',f,d),cwd=S,ts=l)
  assert DA(Fn(k,f,c))==[BX('zcS')]
  o4=Ar(c,f)
  assert QV(o4[Jl])>=4
  N(k,_e('tb2',h),Y('cb2','tb2','zcT',f,h))
  assert Ap(k,f,c,**U7())==G3
  o5=Ar(c,f)
  assert o5.get(GX)==1
  assert Ap(k,f,c,**U7())==G3
  assert Ar(c,f).get(GX)==2
  assert DA(Fn(k,f,c))==[BX('zcT')]
  assert GX not in Ar(c,f)
  N(k,_e('tb3',h),*(Al('q'*3500)for _ in range(18)),Y('cb3','tb3','zcU',f,h))
  assert DA(Fn(k,f,c))==[BX('zcU')]
  N(k,_e('tb4',h),Y('cb4','tb4','zcV',f,h))
  for _ in range(18):
   assert Ap(k,f,c,**U7())==G3
  assert Ar(c,f).get(GX)==18
  with k.open('r+b')as k8:k8.seek(68000);k8.write(b'Z')
  with k.open('rb')as k0:
   p5=os.fstat(k0.fileno());v=Ar(c,f)
   assert to._verify_cursor_prefix(k0.fileno(),p5,v[BU],v[Hs],prev_blocks_raw=v.get(Jl),next_block_raw=v.get(GX,0),prev_head_sha=Qd(v.get('prefix_verify_head_sha')or''),prev_dirty_raw=v.get('prefix_verify_dirty_before',0),prev_mtime_ns=v.get('prefix_verify_mtime_ns'),prev_ctime_ns=v.get('prefix_verify_ctime_ns'),prev_fsize=v.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:D2(m,to,Ia,1<<26)
 for tc in(OL+' -- '+On,OL+Pn+On+' '+Q4,OL+' -- '+Tc,OL+' -- '+QF,OL+' -- '+Pr+Oe+'r.py',OL+' -- '+Pj+' '+Os,CW+'-- '+Pj+' '+Os):
  assert FV(tc,c,S,Cn,'2','sZ')[_l]==_f
 assert FV(OL+' -- -k a -m b',c,S,G9,apply_ledger=To)['_scope_keys']!=FV(OL+' -- -k b -m a',c,S,G9,apply_ledger=To)['_scope_keys']
 for i5 in({G:Tn,K:U,B:T,Cl:DI,Ax:To,EY:Qk(F1)},{G:Tn,K:U,B:T,Ax:Tn,_h:Tn}):
  assert TK(D(i5))
  assert St(D(i5))
 l0=DQ(e,AL,{_o:'ok'},'kS');QT(l0,c,j);AR(EL,{**l0,D7:{BL:AI(RR(U,T))}},c,j)
 assert HB(c,e,j)[Fc]==1
 f2='sample.123';S1(Qd(c),f2,D(D0(f2)),j);l1=DQ(f2,Cx,_I(T),'kB');QT(l1,c,j);QU({**l1,D7:AI(AJ(C,T))},c,j)
 assert EU(c,'sample_123')[B]==T
 assert EU(c,'sample_123')[BM]==f2
 DC(Fg,AK,BH,Qd(c),BE,MT,Fw,D(D0(MT)),j)
 assert SW(Av(Fg,AK,BH,Qd(c),BE,MT,Fw,D(D0(MT,U,T,**Ab('sample.1'))),j))==4
 for h9 in(B,FI,K,E1):
  DC(HU,BH,Qd(c),BE,e,HR,'n.py',j);l4=DQ(e,AL,{_o:'ok',h9:Tp if h9==E1 else ''},f'tu-null-{h9}');QT(l4,c,j);AR(EL,{**l4,D7:AI(RH())},c,j)
  assert HB(c,e,j)[Fc]==0
 p1,o9=FT(c,m,_O(KM),l,Ab(_O(KM)));H(o9,0,'im',*BR(1,{Dl:Tn,B:F},'im1',D(En(C,T)),d));Hi(_O(KM),p1,c,Df);m0=_O('cccccccc');j4=OA+'cccccccc-333';y=_O();l9=ER(c,y,'k'+Oh,l,Ab(y))
 assert EO(y,T,U)
 assert EO(y,j4,m0)
 X(l9,y,'tsc',H5(y,'tsc',_I(T),AJ(m0,j4),d),Y('csc','tsc','zcn',y,h),cwd=S,ts=l);GR(l9,y,c)
 assert QR(Ar(c,y)[AC])
 h6=_O();n4,m8=FT(c,m,h6,l,Ab(h6));H(m8,0,'ec',A4(1,O('zcs'),'ec1'),{**Cv(2,d,DE,code=1),FL:0})
 assert ES(n4,h6,c)==Tb
 g=_O();R=ER(c,g,'l'+Oh,l);D2(m,to,Ia,4096)
 try:
  X(R,g,'tg1',*(Al('g'*3500)for _ in range(5)),Y('cg1','tg1','gr1',g,d),cwd=S,ts=l)
  assert DA(Fn(R,g,c))==[BX('gr1')]
  h8=QV(Ar(c,g)[Jl])
  for W in range(h8):
   N(R,_e(f'tg-{W}',h),Y(f'cg-{W}',f'tg-{W}',f'gr_a{W}',g,h));p4=Ap(R,g,c,**U7())
   assert p4==(G3 if W<h8-1 else Tb)
  assert GX not in Ar(c,g)
  assert QV(Fn(R,g,c))==h8
  F4(c,g,h,U,T)
  assert H1(H0(g,R),g,V,c,Tp,U,T,**U7())==G3
  j7=Ar(c,g)
  assert j7[MB]==[]
  assert QR(j7['awaiting_post_rebind_turn'])
  i=_O();w=ER(c,i,'m'+Oh,l);n2=D(Eq(i,'uax',P(),D(A9()),d))+Dx;X(w,i,'uax',*(Al('m'*4000)for _ in range(17)),Al('x'*700),Al('n'*12000),Y('kf8','uax','zcG',i,d),cwd=S,ts=l)
  assert DA(Fn(w,i,c))==[BX('zcG')]
  N(w,_e('uah',h))
  for _ in range(18):
   assert Ap(w,i,c,**U7())==G3
  e2=Sk(w);g6=n2.encode(FG);i3=e2.find(b'xxxxxxxxxx',65536);e1=e2.rfind(b'\n',0,i3)+1;e3=e2.find(b'\n',i3)+1
  assert 65536<=e1
  assert e3<=73728
  assert e3-e1>QV(g6)+20
  i2=g6[:-1]+b' '*(e3-e1-QV(g6))+b'\n'
  assert QV(i2)==e3-e1
  w.write_bytes(e2[:e1]+i2+e2[e3:]);N(w,_e('uay',h),Y('kfg','uay','zbL',i,h))
  while Ar(c,i).get(GX,0)>0:
   assert Ap(w,i,c,**U7())in(G3,Tb)
  assert Fn(w,i,c,Tb)==[]
  assert QR(Ar(c,i)[AC])
 finally:D2(m,to,Ia,1<<26)
 DC(Fg,AK,BH,Qd(c),BE,Mc,Fw,D(D0(NP,**QX(b=Mc))),j);ad=[]
 for n0 in(To,Tn):
  m6=ID(slot='alpha+1',force_new=n0,post_json=lambda*_a:(SU(ad,1),{BL:A9()})[1],**QX(o=Dd,s='x',q=V,j=c))
  assert m6[_U]==FY
  assert ad==[]
 assert EU(c,NP)[L]==C
 assert EU(c,NP)[BM]==Mc
 u=_O();l2,f3=GN(c,m,u);H(f3,0,'m',*_X(1,P(),'mc1',D({G:Tn,L:U,Ax:Tn}),d));l3=Sp(u,l2)
 assert QR(SZ(l3))
 assert Sj(l3)==[]
 Hi(u,l2,c,Df);DC(HU,BH,Qd(c),BE,e,HR,'arr.py',j);i1=DQ(e,AL,{_o:'ok'},'kC');QT(i1,c,j);AR(EL,{**i1,D7:D([T1({G:Tn,K:U})])},c,j)
 assert HB(c,e,j)[Fc]==1
 for m4 in('pytest @args.txt',OL+' -- @args.txt',CW+'-- @args.txt',CW+'-k @args.txt '+Oe+Qy,CW+Q4+' --cov-fail-under=85; > '+PA,'> '+PA+'; '+Nh+Qy):
  assert FV(m4,c)[_l]==_f
 I='sidecar.r68';S1(Qd(c),I,D(D0(Ij,bound_at=l,cache_bound_at=l,**QX(b=I))),j);p9=cx.IdentitySidecar(**QX(o=Dd,j=c,s='sc-ag',q=V,z=I))
 assert _c(p9,I,Qi(C,F))==Bl
 g5=EU(c,Ij)
 assert g5[BM]==I
 assert g5[FA]==l
 assert g5[Do]==l
 assert _c(p9,I,Qi(C,T))==Bl
 g2=EU(c,Ij)
 assert g2[BM]==I
 assert g2[B]==T
 assert g2[FA]!=l
 DC(HU,BH,Qd(c),BE,e,HR,'u_own.py',j);m1=DQ(e,AL,{K:C,_o:'ok'},'ks');QT(m1,c,j);AR(EL,{**m1,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==0
 DC(HU,BH,Qd(c),BE,e,HR,'u_sub.py',j);A={Af:e,E1:'sub-own',DY:'ke',_d:AL,Ck:{K:C,_o:'sub'}};QT(A,c,j);AR(EL,{**A,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==1
 i0={B:F,BL:A9()}
 assert QP(Fz(i0))
 assert TK(D(i0))
 i6=Ep({K:U,Ax:To},A9())
 assert TK(D(i6))
 assert St(D(i6))
 g7=_O();k7,o3=FT(c,m,g7,l,Ab(g7));H(o3,0,'u',A4(1,O('zcH'),'ns1'),_P(2,'Command exited with code 0.\n1 pass'+Ne),A4(3,O('zbY'),'bs1'),_P(4,f'{G0}{k7}/{Eb}/steps/4/{FK}.\n\nHere is a preview:\n{BC}{TR}'))
 assert ES(k7,g7,c)==Tb
 e4=_O();g9,j6=FT(c,m,e4,l,Ab(e4));H(j6,0,'pt',*_X(1,P(),'kdO',D(Z()),d))
 assert ES(g9,e4,c)==Tb
 assert ES(g9,e4,c)==Tb
 N(j6,A4(3,O('z7'),'kda'),_P(4,f'{T6}{h}\n{BC}{TR}'))
 assert DA(Fo(g9,e4,c))==[BX('z7')]
 p8=_O();j8,j9=FT(c,m,p8,Tp,Ab(p8));H(j9,0,N2,A4(1,O('zb2'),'kcx'),_P(2,AP))
 assert DA(Fo(j8,p8,c))==[BX('zb2')]
 H(j9,3,N2,A4(4,O('zb2'),'kcx'),_P(5,AP))
 assert DA(Fo(j8,p8,c))==[BX('zb2')]
 assert _c(p9,I,Qi(C,['bad']))==JQ
 assert _c(p9,I,Qi(C,'   '))==Bl
 assert EU(c,Ij)[B]==T
 for g4 in({Ax:To,_h:Tn,BL:A9()},{Cl:_h,BL:A9()}):
  assert QP(Fz(g4))
  assert TK(D(g4))
  assert St(D(g4))
 DV(m,Dy);i4=c/'xdg69';IL(m,If,Qd(i4));g3=i4/KI/Gi;i9=c/CD/Mu/Gi;Sm(g3);Sm(i9);Ay(g3,CZ+'\n');Ay(i9,CZ+PR+'\n')
 assert Ff(c)==''
 Ay(g3,'OTHER_KEY=1\n')
 assert Ff(c)==PR
 IL(m,Dy,GG);Q=_O();n8,o1=FT(c,m,Q,l,Ab(Q));AD(Q,'kbx',last_step=1);H(o1,0,'rb',Cu(1,_B(IT,_I()),SC(RX(),'kbx')),_P(2,D({G:Tn,L:C,Cy:Tn}),d),_P(3,D(_n()),h));Hi(Q,n8,c,'committed')
 assert QR(EU(c,Q).get(AB))
 assert EU(c,Q).get(Dz)==Ea
 for g8 in(B6,Ee,V):
  j2=B7 if g8==B6 else DZ;p7=JG(g8,e,c,j2,{_d:GI,E1:NQ,DX:{P2:JR,E1:KP}})
  assert QP(p7)or p7.get(EC)!=_v
  assert not isinstance(p7,dict)or p7.get(AO,{}).get(BB)!=_v
  i8=JG(g8,e,c,j2,{_d:Mv,E1:NQ,DX:{P2:'search',E1:KP}})
  assert QP(i8)or i8.get(EC)!=_v
  assert not isinstance(i8,dict)or i8.get(AO,{}).get(BB)!=_v
 n6=GV(e,c,DZ,{_d:DD,E1:NQ,DX:{_o:'x',E1:KP}})
 assert _Z(n6)
def test_agy_preto3():
 c=Tq;t=Tr;Fr(c,t);_,l,d,h,u=_i(60,45,25,10);a=_O();g=AS(a)
 for n in range(64):
  assert EO(a,f'{Nm}{n}',_O(f'{n:08x}'))
 k=IC(a,home=c);j=EX(Az(k))
 for r in j['entries'].values():r['ts']-=3600.0
 Ay(k,D(j)+Dx)
 assert Au(g,Nm+'0')==_O(f'{0:08x}')
 assert EO(a,Nm+'64',_O(f'{64:08x}'))
 assert Au(g,Nm+'0')==_O(f'{0:08x}')
 assert Su(g,Nm+'1')
 q=_O()
 assert EO(q,'csid-old',U)
 b=IC(q,home=c);p=J0(b);e=Ej()-90000.0;o=EX(Az(b))
 for s in o['entries'].values():s['ts']=e
 Ay(b,D(o)+Dx);Rf(b,(e,e));Rf(p,(e,e))
 assert EO(a,Nm+'65',_O(f'{65:08x}'))
 assert Sl(b)
 assert Nb(p)
 m=Ai(c,'r69-lck-keep',V);i=Gs(m);Sm(m);Ay(m,'{}');Ay(i,'');f=Ej()-(hv+3600.0);Rf(m,(f,f));Rf(i,(f,f));GJ(SR(m))
 assert Sl(m)
 assert Nb(i)
def test_live_slot():
 B9();Z,b,l,K,X=Rm();M=Ah();import fcntl as I
 assert Fz({Ag:[BJ(Ql(U,T,Lj))]})==(T,U)
 for d,(n,D)in enumerate([(Oc,Tn),(Lm,Tn),(EH,To),(HO,To),(Tp,To)]):
  c=W(f'r70-mint-{d}');_R(c,b);r=_O(f'f700000{d}');e=f'agent-r70-{d}';u=P(C)if QP(n) else P(C,n);p={Af:c,DY:f'tu-r70-{d}',_d:A7,Ck:u,D7:{Ag:[BJ(Ql(r,e,Lj))]}}
  assert Na(QT(p,Tq,M,V,To))
  assert Na(QU(p,Tq,M,V,To))
  assert _M(c)[L]==C
  assert _M(c)[B]==F
  x=GV(c,Cs,Qt(e,'ok'))
  assert QP(x)
  J=sl.load_subagent_proof_csid_map(c,home=Tq)
  assert(KC(e)in J)==D
 q=_z
 for s,E in enumerate([{F9:QZ(C,F),Ag:[BJ(QZ(C,T))]},{Ag:[BJ(QZ(C,F)),BJ({G:To,FO:'boom'})]}]):
  v=Qn(q,f'tu-mr-{s}',A7,P(),E);Rk(v,Tq,M)
  assert T5(q)
 f=Cq();_R(f,b);Q=AH(f,'kT',Cx,{B:F},{Ag:[BJ(Ra(C,T))]});Rk(Q,Tq,M)
 assert _M(f)[B]==F
 m=A2;_R(m,b)
 assert EO(m,T,U)
 w=IC(m,home=Tq);g=Sy(J0(w),hT|h0)
 try:
  I.flock(g,I.LOCK_EX|I.LOCK_NB)
  assert Su(AS(m),T)
  y=Rn(Ts,m,M)
  assert SW(y)==1
 finally:I.flock(g,I.LOCK_UN);hP(g)
 R=Rn(Ts,m,M)
 assert Na(R)
 assert Su(AS(m),T)
 a=AN;k,z=EW(a,b);Iy(a,call_id='kL',tool=DD,csid=F);H(z,'turn',*AU(2,{},'kL',_n(),l),*SG('zbH','ker',K))
 assert T4(a,k,a)!=FR
 assert _M(a).get(AB)is not Tn
 A=Fo(k,a);Aw(A,'zbH');j=LJ+'verbose log line\n'*1400+LI
 for t in('0','1'):
  h=_y(O('amb'),S,j,t,'s6')
  assert h[Dc]==Ho
  assert h[_l]==_f
 o=_Q(W(Il),Cp,b);N(o,*FU(W(Il),'uaf'),Y('kev','uaf','zb7',W(Il),l,j));i=[]
 assert QN(o,W(Il),i)==E5
 assert i==[]
def test_live_slot2():
 B9();J,b,l,u,k=Rm();M=Ah();import fcntl as I;t=B3;D,o=_D(t,b);i=SR(o).parent/FN/'99'/FK;Sm(i);Ay(i,BC+(LJ+'pad line\n'*6000+LI));w=f'{QD}{k}{DL}{k}\n{G0}{i}.\n{BC}{Jg}';H(o,'go',A4(2,O('zct'),'kga'),_P(3,w,k));s=[]
 assert ES(D,t,posts=s)==E5
 assert s==[]
 c=f'agent-{C[:12]}-keyedtag234567892345'
 for m,n in enumerate(['agent:/thread-r71',f'agent-{C[:12]}']):
  d=W(f'r71-id-canon-{m}');j={G:Tn,L:C,B:c,_h:Tn,Hu:PS+'_'+OF+'_scoped',EY:CJ};x={Af:d,DY:f'tu-r71-k-{m}',_d:BW,Ck:Qg(n),D7:{Ag:[BJ(j)]}};Rk(x,Tq,M)
  assert _M(d)[B]==c
  p=ER(Tq,d,f'r71_kc_{m}.jsonl',b,csid=c);N(p,*FU(d,'tk'),B2('ik',BW,Qg(n)),B1('ik',j,l),Y('pk','tk',f'k_cdx_{m}',d,u));Aw(D4(p,d,**QX(a=c)),f'k_cdx_{m}');e=_O(f'e710000{m}');q,y=_G(e);H(y,'res',*BR(2,Qg(n),'kfq',j,l),*SG(f'k_agy_{m}','ck',u))
  assert T4(e,q,e)==FR
  assert _M(e)[B]==c
  Aw(Fo(q,e,**QX(a=c)),f'k_agy_{m}')
 g=Dq;_R(g,b);A=AH(g,_1,Cx,{B:T},{Ag:[BJ({G:Tn,Cy:Tn,L:C,EY:{G5:To}})]});Rk(A,Tq,M)
 assert _M(g)[B]==F
 v=_y('pytest -s tests/test_ov.py',S,LA+R4*100,'124','s9')
 assert v[Dc]==Ho
 assert v[_l]==_f
 assert QP(Fz({Ag:[BJ({G:Tn,L:C,B:F,Ax:Tn,Eu:RM()})]}))
 r={_d:D6,E1:'caller-ag',DX:{E1:OX,B:F}}
 assert G4(Kr,r,DH)=={A5:D6,I0:F}
 assert AQ._agy_driver_onboard_call_meta(Cu(1,_B(B7,r,'gb1')))[0][I0]==F
 f=W('a6')
 assert EO(f,T,U)
 E=IC(f,home=Tq);h=Sy(J0(E),hT|h0)
 try:
  I.flock(h,I.LOCK_EX|I.LOCK_NB);z=AH(f,'kdb',Cx,{B:T},{Ag:[BJ(Ra(U,T))]});Rk(z,Tq,M)
  assert T5(f)
 finally:I.flock(h,I.LOCK_UN);hP(h)
def test_live_slot3():
 B9();r,b,l,n,q=Rm();M=Ah();import fcntl as I;h=W();j=AH(h,'kby',BW,{Ak:'peer'},{F9:Qi(U,T)});Rk(j,Tq,M)
 assert T5(h)
 e=W();_R(e,b);k=AH(e,'kbz',BW,Qj(C),{Ag:[BJ({G:Tn,L:C,_h:Tn})]});Rk(k,Tq,M)
 assert _M(e)[B]==F
 a=_O();p,o=_G(a);H(o,'sub',*Rw(SP(),'sm1',A9(),l),*D1(4,{E1:'child'},'sb1',Qb(RM()),n))
 assert T4(a,p,a)==E6
 assert T5(a)
 g=to._compact_test_output_preserving_evidence(LA+'pad\n'*6000+'=== 1'+Op+'1s ===\n')
 assert '__'+OC+Ou in g
 assert _y(Nh+'ov2.py',S,g,'0','s7')[_l]==_f
 c=W();_R(c,b);m=SM(c);Sm(m);Ay(m,'{}');f=Sy(Gs(m),hT|h0)
 try:
  I.flock(f,I.LOCK_EX|I.LOCK_NB)
  assert SW(Rn(Ts,c,M))==1
 finally:I.flock(f,I.LOCK_UN);hP(f)
 assert Na(Rn(Ts,c,M))
 assert Sl(m)
 d=W('aa');_R(d,b);i=AH(d,'kbA',Cx,{B:T},{Ag:[BJ({Cy:Tn,K:C,E1:'Test_Agent','display_name':'TestAgent'})]});Rk(i,Tq,M)
 assert _M(d)[B]==T
 assert T2(d,Qt(T,'ok'))
def test_live_slot4():
 B9();mb,b,l,m,k3=Rm();M=Ah();import fcntl as I;import socket as ln,tempfile as lZ,signal as J;import identity_sidecar as Cf
 assert _y(O('fl'),S,Cn,'1','sab')[Dc]==QE
 cv=W('ab');b3=AH(cv,'kbB',A7,P(),{Ag:[BJ({G:Tn,_U:'ok',Kj:{_U:GD,K:U,B:T}})]});Rk(b3,Tq,M)
 assert T5(cv)
 l2=_O();gi,gt=_G(l2);H(gt,'par',Cu(2,_B(AM,SP(),'kfh'),_B(AM,P(),'kfi')),_P(3,A9(),l),_P(4,Z(),l),*BR(5,SP(),'kfj',{G:Tn,L:C,B:F,Ax:To,_h:Tn},m))
 assert T4(l2,gi,l2)==FR
 assert _M(l2)[L]==C
 assert Su(Cw(l2),F)
 p=Ai('r73-prune-lk',V);Sm(p);Ay(p,'{}');p3=Ej()-(hv+3600.0);Rf(p,(p3,p3));m0=Sy(Gs(p),hT|h0)
 try:
  I.flock(m0,I.LOCK_EX|I.LOCK_NB);GJ(SR(p))
  assert Nb(p)
 finally:I.flock(m0,I.LOCK_UN);hP(m0)
 GJ(SR(p))
 assert Sl(p)
 p5=Ej()-(hv*2.0+3600.0);o8=Gs(p);Rf(o8,(p5,p5));GJ(SR(p))
 assert Sl(o8)
 assert Gs(Ai('s-a',V))!=Gs(Ai('s-b',V))
 f=W('ac');m4=_Q(f,ED,b);fm=mb-EE(55);c=lambda i:T8(fm+EE(i*5));N(m4,DK(f,S),_e(),AY('kew',O('df_fix'),f,c(0),Tp),*(A1(f'df-{k}',O(f'df_o{k}'),f,c(k))for k in range(1,5)));k2=_m(f,m4)
 assert S2(k2,f)==BT
 N(m4,*(A1(f'df-{k}',O('df_fix' if k==9 else f'df_o{k}'),f,c(k))for k in range(5,10)))
 assert S2(k2,f)==BT
 k8=[];k6=[]
 assert TM(k2,f,k8)
 assert QV(k8)==8
 assert k8[0][Fb]==BD
 assert TM(k2,f,k6)
 assert QV(k6)==2
 assert k6[-1][Dp][AW]==SB(45.0)
 assert Rp(k2,f)==Tb
 Q=W();p4=_Q(Q,G6,b);N(p4,DK(Q,S),_e(),*(A1(f'b10-{k}',O(f'b10_{k}'),Q,c(k))for k in range(10)));l7=_m(Q,p4)
 assert S2(l7,Q)==BT
 cu=[];p2=[]
 assert TM(l7,Q,cu)
 assert QV(cu)==8
 assert TM(l7,Q,p2)
 assert QV(p2)==2
 e5=W();m2=_Q(e5,Ku,b);N(m2,DK(e5,S),_e(),A1('kex',O('zcI'),e5,c(1)));o9=SM(e5);Sm(o9);m1=Sy(Gs(o9),hT|h0)
 try:
  I.flock(m1,I.LOCK_EX|I.LOCK_NB)
  assert _S(_m(e5,m2),e5,deadline=D9()+0.06)==Pc
 finally:I.flock(m1,I.LOCK_UN);hP(m1)
 assert '"lock_timeout_deferred"'in Az(Fi(Tq)/Ky)
 assert CX(D4(m2,e5))
 p9=D({G:Tn,L:C,B:F,Ax:Tn,Eu:{L:U}})
 assert TK(p9)
 assert QP(AT(p9,BZ))
 o7=D({OI+'_context':{EY:{G5:To}},Ag:[BJ({G:Tn,L:C,B:T,_h:Tn})]});dr=pob(o7)
 assert QQ(dr)
 assert QR(dr[GB])
 dx=AT(Gl(EX(o7)),Co)
 assert QQ(dx)
 assert QR(dx[GB])
 g7=_O();gk,gm=_D(g7,b);Iy(g7,call_id='',tool=DD,csid=F,**QX(E='old-tfp',n=2));EV(1024)
 try:
  A8(gm,D({E:DR,'thinking':'x'*1500,HN:[_B(An,R9())]})+Dx+D({E:FM,_U:EM,Ag:f'{T6}{m}\n'+D(_n())})+Dx)
  assert T4(g7,gk,g7)!=FR
  assert _M(g7).get(AB)is not Tn
 finally:EV()
 f3=_O();f6,gf=_D(f3,b);H(gf,'rot',*D1(2,{B:T},'kcj',{Cy:Tn,K:C},l),*SG('z0','kdP',m));p8=_J(f3,f6)
 assert T in D(_T({**p8,Ae:SC({_o:'ok'},'kcv')}))
 assert FB(p8,f3)==FR
 assert _M(f3)[B]==T
 o1=_g(Aq(f3,f6),f3,B6,**QX(a=T))
 assert CX(o1)
 assert o1[0][Af]==T
 h7='r74-inj-race';Iy(h7,call_id='c-old',tool=DD,csid=F);u=J4(h7);l0=Ej()-(h4+3600.0);o4=EX(Az(u));o4[I7][0]['ts']=l0;Ay(u,D(o4)+Dx);Rf(u,(l0,l0));o6=K6(u)
 assert QQ(o6)
 try:
  assert Gt(h7)==[]
  assert Nb(u)
  AQ._sweep_stale_agy_pretool_inject_files(SR(u),now=Ej())
  assert Nb(u)
 finally:AQ._close_agy_pretool_lock_fd(o6)
 assert Gt(h7)==[]
 assert Sl(u)
 l3=W();bc=AH(l3,'kaS',DZ,{_d:Co,FI:'tok-r75',DX:{Ak:'RenamedAgent'}},{F9:{G:Tn,L:U,B:T,_h:Tn}});Rk(bc,Tq,M)
 assert _M(l3)[L]==U
 assert _M(l3)[B]==T
 assert sb.unwrap_use_tool_arguments({_d:GI,E1:'caller-ag',DX:{P2:JR,E1:OX}})==(GI,{P2:JR,E1:OX})
 k7=W('ag')
 assert EO(k7,'csid-child-orig',U)
 bd=AH(k7,'kbC',Cx,{B:'c-w'},{F9:Ra(U,'c-w')});Rk(bd,Tq,M)
 assert T5(k7)
 o3=_O();gl,ge=_D(o3,b);H(ge,'sub',*Rw(SP(),'kdQ',A9(),l));dd=_T({**_J(o3,gl),Ae:SC({B:T,_o:'child ok'},'kaF')})
 assert dd==BV
 d7=_O();m9,j4=_D(d7,b);em=DJ(1,'t1');ej,ed=S9('zcj','kcL',l);N(j4,em,ej,ed)
 assert CX(Rq(Aq(d7,m9),d7))
 ec=DJ(4,'t2');d9,eb=_E(5,'zck','kcM',m);N(j4,ec,d9,eb)
 assert CX(Rq(Aq(d7,m9),d7))
 o5=SR(j4)/'transcript.jsonl.trim';Ay(o5,H7((D(x)for x in(ec,d9,eb)))+Dx);FQ(o5,j4)
 assert A6(Aq(d7,m9),d7,Tp,G1)==Tb
 g5=W();o2=_Q(g5,MS,b);N(o2,DK(g5,S),_e(),B2('key',Ei,F3+Oe+'tdd_new.py\n+'+Pq+'False'+Ek),B1('key',Fh),AY('kb3',O('tdd_new'),g5,c(1),Tp),A1('kb4',O('tdd_new'),g5,c(2)));b0=D4(o2,g5)
 assert H6(b0)==[_j]
 assert '"edited_test_first_failure_red_step"'in Az(Fi(Tq)/Ky)
 k5=_O();g6,gc=_D(k5,b);H(gc,'tdd',*BK(2,KV,{O1:f'{S}/{O9}agy_tdd.py'},'kfk','Edited file.',l),*_E(4,'agy_tdd','kck',m,Cn,code=1),*_E(6,'agy_tdd','kcl',k3));bz=Rq(Aq(k5,g6),k5)
 assert H6(bz)==[_j]
 Dj(Gh,M7)
 assert Ff()==M7
 DV(Gh)
 with lZ.TemporaryDirectory(dir='/tmp')as dt:
  Rg(dt,448);j2=Path(dt)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(Qd(j2));Rg(j2,438);lt.listen(1);Dj(Ge,Qd(j2))
  assert Rv(Dd,'tok',{'x':1})==HV
  Re(j2);lw=[]
  def _uds_srv():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}'not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    SU(lw,c.decode(FG,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  d2=QH(_uds_srv,Tn);d2.start()
  try:
   assert Rv('https://remote.example',OS+'tok',{'ok':1})=='ok'
   d2.join(2.0)
  finally:lt.close();DV(Ge)
  assert any(('X-Unitares-Operator: narrow-tok'in h for h in lw))
 lf=[];lY=U1
 def _spy_rw(*a,**b):SU(lf,(b.get('deadline'),b.get('strict_deadline'),J.getitimer(J.ITIMER_REAL)[0]if hasattr(J,Jw)else 1.0));return lY(*a,**b)
 b1=W();ds=_Q(b1,'h'+Oh,b);N(ds,DK(b1,S),_e(),*(A1(f'rw-{k}',O(f'rw_{k}'),b1,c(k))for k in range(10)));Rx(HH,_spy_rw)
 if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,2.0)
 try:
  assert S2(_m(b1,ds),b1)==BT
 finally:
  if hasattr(J,Jw):J.setitimer(J.ITIMER_REAL,0.0)
  Rx(HH,lY)
 assert QV(lf)>=2
 assert QQ(lf[-1][0])
 assert QR(lf[-1][1])
 assert lf[-1][2]>0.0
 h9=W();_R(h9,b);p6=AH(h9,'kU',A7,D5(),AI(A9()));QT(p6,M);S8(Ts,h9,M);QU(p6,M)
 assert Su(AS(h9),T)
 e9=W();_R(e9,b)
 assert EO(e9,'csid-ch1',U)
 cj=AH(e9,'kD',Cx,{B:KN},{Ag:[BJ({Cy:Tn,K:U})]});Bb(cj,M)
 assert _M(e9)[L]==C
 assert Au(AS(e9),KN)==U
 assert T2(e9,Qt(KN,'ok'))
 p1=_O();dh,de=_D(p1,b);H(de,'pag',*Rw(SP(),'kdR',Z(U,'c-Q'),l),*D1(4,{B:'c-R'},'kdS',{Cy:Tn,K:U},m))
 assert Cg({**_J(p1,dh),Ae:SC({B:'c-R',_o:'ok'},'kd5')})
 Y=_O();l1,dy=_D(Y,b);H(dy,'ten',*(ei for k in range(10)for ei in _E(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert TN(Aq(Y,l1),Y)
 dc=Rq(Aq(Y,l1),Y);c7=Rq(Aq(Y,l1),Y)
 assert QV(dc)==8
 assert QV(c7)==2
 e8=_O();gs,gb=_D(e8,b);H(gb,'pae',*BK(2,MH,{'TargetFile':f'{S}/{O9}bg_wtf.py'},'kdT','Wrote.',l),Cu(4,_B(Ad,Du(O('bg_wtf')),'kdU')),_P(5,f'{QD}{m}{DL}{m}\n{Gr}{e8}/task-91.'),RQ(6,Fu,f'{JS}{m} sender={e8}/task-91{Ki}{e8}/task-91{H9}{Hb}{Cn}\n</{Oo}'),*_E(7,'bg_wtf','kdV',k3))
 assert H6(Rq(Aq(e8,gs),e8))==[_j]
 y=W();ea=_Q(y,'i'+Oh,b);N(ea,DK(y,S),_e(),B2('kdc',Ei,F3+'sub/'+Oe+'cd.py\n*** Add File: tests/integration/test_ig.py'+Ek),B1('kdc',Fh),Dk('kdd',CW+Oq,y,c(1),Tp,Ol+'HIT\n'),A1('kez',CW+'-k nope '+Oq,y,c(2),Tp,E0,5,'no tests ran in 0.01s\n'),Dk('kb5',CW+Q4+'unit',y,c(3),Tp,'1'+OB+'02s\n'),AY('kfP','cd sub && '+Nh+'cd.py',y,c(4),Tp),AY('keA',CW+Oq+'/test_ig.py',y,c(5),Tp))
 assert DW(ea,y)==[_j]
 with lZ.TemporaryDirectory(dir='/tmp')as do:
  Rg(do,448);d8=Path(do)/'missing.sock';Dj(Ge,Qd(d8));e7=W();m5=_Q(e7,'p'+Oh,b);N(m5,DK(e7,S),_e(),A1('kfl',O('zcL'),e7,c(1)))
  try:
   assert _S(_m(e7,m5),e7)==BT
   assert Sl(GK(SM(e7)))
  finally:DV(Ge)
  assert CX(D4(m5,e7))
 r=W('am');m3=_Q(r,'j'+Oh,b);N(m3,DK(r,S),_e(),A1('keB',O('zcu'),r,c(1)))
 for _ in range(5):
  assert S2(_m(r,m3),r)==BT
 assert Rp(_m(r,m3),r)==Tb
 assert '"'+Ob+'retry_limit_exceeded"'in Az(Fi(Tq)/Ky)
 j0=W();_R(j0,b);n9=AH(j0,'kV',A7,D5(),AI(A9()));n8=AH(j0,'kW',AL,{_o:'drv chk'},AI(RH()));QT(n9,M);QT(n8,M);AR(EL,n8,M);QU(n9,M)
 assert Au(AS(j0),T)==U
 t=_O();l6,b7=_D(t,b);o0=_O();h8=OA+'mid-78';d6=_O();d3=OA+'end-78';H(b7,'hd1',*Rw(P(C,Oc),'kfm',Z(o0,h8),l),*_X(4,P(o0,EH),'kfn',Z(d6,d3),m))
 assert T4(t,l6,t)==FR
 assert _M(t)[L]==d6
 assert Su(Cw(t),h8)
 assert Ca({**_J(t,l6),Ae:SC({B:h8,_o:'old'},'kfv')})
 assert T4(t,l6,t)==FR
 assert Su(Cw(t),h8)
 A=W('ao');S1(Ts,A,D(D0(A,last_checkin_ts=1000000000,**QX(b=A))),M);DC('bump-edit',BH,Ts,BE,A,'--file-path','x.py',M);l9={**M,OC+P1+'_SUBAGENT':'1'};h6={Af:A,DY:'kbD',E1:'sub-1',_d:AL,Ck:{B:'',_o:'child'},D7:AI(RH())}
 assert QP(E4(V,h6,D(h6)))
 QT(h6,l9);AR(EL,h6,l9)
 assert Sv(Av(JR,Ic,BH,Ts,BE,A,M))[Fc]==1
 ct=W('ap');cg=AH(ct,'kbE',A7,P(),RP());Bb(cg,M)
 assert _M(ct)[L]==U
 p0=W();b6=AH(p0,'kbF',Cx,{B:T},{Ag:[BJ(Qb({K:U,B:T}))]});Bb(b6,M)
 assert _M(p0)[L]==U
 e3=W();p7=_Q(e3,'k'+Oh,b);X(p7,e3,('uai',l),B2('kde',Ei,F3+Oe+'gap_ap.py'+Ek),B1('kde',Fh),B2('kb6',Ei,'*** Begin Patch\n*** Update File: '+Oe+'gap_ap.py'+Ek),B1('kb6','apply_patch verification failed: bad hunk'),Dk('kdf','cat > '+O9+"sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",e3,c(1),'uai',''),{E:Gm,Gn:c(2),I4:{E:Ju,AV:'m'*(lX+200000)}},AY('kaA',O('gap_ap'),e3,c(3),'uai'),AY('ka3',O('sh_red'),e3,c(4),'uai'),A1('ka4',O('sh_red'),e3,c(5),'uai'))
 assert DW(p7,e3)==[_j]
 m8=W();_R(m8,b,C,'');kp=AH(m8,'kbG',BW,{K:C},{Ag:[BJ({G:Tn,L:C,Eu:{L:C,B:T},EY:{G5:To}})]});Bb(kp,M)
 assert _M(m8)[B]==''
 assert QP(Fy({Ag:D({Ag:[{E:AV,Fx:Tn,AV:D(A9())}]})}))
 assert Fy({Ag:D({BL:{'Ok':{Ag:[T1(A9())]}}})})[L]==U
 e=W();d=_Q(e,'l'+Oh,b);X(d,e,('uM',l),A1('kfQ',O('rpa'),e,c(1),'uM'),Dk('kdg',Q0+'./'+O9+'rpb.py',e,c(2),'uM',''),AY('kfR',O('rpb'),e,c(3),'uM'),AY('kfS',O('rpb'),e,c(4),'uM'))
 assert S2(_m(e,d),e)==BT
 assert DW(d,e)==[_j,BD]
 n=_O();e0,f1=_D(n,b);H(f1,'rpa',*S9('zcv','kdW',c(1)),*BK(4,KV,{O1:f'{S}/{O9}ag_rpb.py'},'kcm','Edited.',c(2)),*_E(6,'ag_rpb','kdX',c(3),Cn,code=1),*_E(8,'ag_rpb','kdY',c(4),Cn,code=1))
 assert TN(Aq(n,e0),n)
 assert H6(Rq(Aq(n,e0),n))==[_j,BD]
 g3=W();n3=_Q(g3,'m'+Oh,b);X(n3,g3,('uH',l),B2('kdh',Ei,F3+Oe+'spg.py'+Ek),B1('kdh',Fh),*({E:Gm,Gn:c(1),I4:{E:Ju,AV:'p'*280}}for _ in range(7)),AY('ka5',O('spg'),g3,c(2),'uH'));Rx(GA,1800)
 try:
  f4,e2=As(n3,g3,1024);f2,_=As(n3,g3,e2,1024)
  assert f4==[]
  assert QR(e2[Gd])
  assert QR(f2[0][FX].get(O5))
 finally:Hk()
 AX(IP,b);n4={Af:I8,DY:'kaT',E1:'sub-c80',_d:Cs,Ck:Qt(T,'ok')}
 assert QP(E4(V,n4,D(n4)))
 assert _v not in SV(QT(n4,l9))
 fe='ag_col_1';fo='ag.col.1';ft,_=EW(fe,b);_,ga=_G(fo)
 assert Cg({**_J(fo,ft),E1:'sub-ag80',Ae:SC({B:T,_o:'ok'},'kcu')})
 assert Fz({G:Tn,F9:A9()})==(T,U)
 assert Fz(RP())==(T,U)
 k4=W();_R(k4,b);es=AH(k4,'kah',A7,D5(),{G:Tn,F9:Z(U,'csid-sc80')});Bb(es,M)
 assert Au(AS(k4),'csid-sc80')==U
 g=_O();n5,f0=_D(g,b);H(f0,'pap',*Rw(D5(),'kcn',Z(U,Ip),l));lp=AQ._read_agy_transcript_tail
 def _race_clear_rt(*a,**b):c=lp(*a,**b);S8(Ts,g,M);return c
 Aa(AQ,J5,_race_clear_rt)
 try:
  T4(g,n5,g)
  assert QP(Au(Cw(g),Ip))
  AQ._inspect_current_turn_agy_onboards_internal(_J(g,n5),workspace=Tq,persist_subagent_proofs=Tn)
  assert QP(Au(Cw(g),Ip))
 finally:Aa(AQ,J5,lp)
 _R(g,b);T4(g,n5,g)
 assert Au(Cw(g),Ip)==U
 n6=_O();e4,fs=_D(n6,b);H(fs,'paf',*Rw(D5(),'kco',Z(U,'csid-uco80'),l),*BR(4,{},'kdZ',Qi(U,'c-S'),m),*BR(6,RE(),'kd0',Qi(U,'c-S'),m),*BR(8,{B:'c-S'},'kd1',Qi(U,'c-S'),m))
 assert AQ._inspect_current_turn_agy_onboards_internal(_J(n6,e4),**QX(j=Tq,l=Tn)).subagent_proofs==(('csid-uco80',U),)
 assert Ca({**_J(n6,e4),Ae:SC({B:'c-S',_o:'no'},'kcw')})
 j=W();fa=_Q(j,'n'+Oh,b);X(fa,j,('uN',l),B2('ka6',Ei,F3+Oe+'ign80.py'+Ek),B1('ka6',Fh),A1('kfT',CW+'--ignore='+Oe+'ign80.py',j,c(1),'uN'),A1('keh',CW+'-k test_unrelated',j,c(2),'uN'),AY('keC',O('ign80'),j,c(3),'uN'))
 assert DW(fa,j)==[_j,_j]
 f8=W();eu=_Q(f8,'o'+Oh,b);X(eu,f8,('uO',l),{E:Gm,Gn:c(1),I4:{E:FZ,FJ:f8,Db:'uO',HD:{'id':'fc-bad',E:Qz,_U:{'bad':1},'path':O9+'mf80.py'}}},A1('kb7',O('zcw'),f8,c(2),'uO',{'bad':2}),A1('kdi',O('zcJ'),f8,c(3),'uO'))
 assert CX(D4(eu,f8))
 _R(Jt,b);fr=Cr('e.jsonl');X(fr,Jt,('uag',l),A1('kdj',O('zcK'),Jt,c(1),'uag'))
 assert _S(_m(Jt,fr),Jt)==Gy
 assert J2(AS(Jt))==Jt
 k0=W('inh81');_R(k0,b,{AB:Tn});ep=AH(k0,'kai',A7,D5(),{G:Tn,F9:Z(U,'csid-inh81')});QT(ep,M);_R(k0,b,AF,Nn+'ucc81');QU(ep,M)
 assert QP(Au(AS(k0),'csid-inh81'))
 m6='conv-untr81';m7=GL(m6);Sm(m7);A8(m7,Me);fb=Tq/'untr81.jsonl';N(fb,{Ba:1,E:Da,Ec:'go'},*Rw(P(),'kbk',Z(U,'c-X'),l))
 assert FB({Et:m6,Gf:Qd(fb)},m6)==Df
 assert Nb(m7)
 n7={Af:'cf-s81',Et:'cf-c81',DY:'kaU',_d:A7,Ck:P()}
 assert _Z(E4(V,n7,D(n7)))
 assert '"deny"'in SV(QT(n7,M))
 j3=W('apf81');e1=_Q(j3,'a'+Oh,b);X(e1,j3,('un',l),B2('kb8',Ei,F3+Oe+'apf81.py'+Ek),B1('kb8',D({Ha:'Failed',PH:{FL:1}})),AY('ka7',O('apf81'),j3,c(1),'un'))
 assert Ng(e1,j3)
 o=W();fh=_Q(o,'b'+Oh,b);X(fh,o,('uo',l),B2('kdk',Ei,F3+Oe+'mf081.py'+Ek),B1('kdk',Fh),AY('keD',CW+'--maxfail=0 tests',o,c(1),'uo'))
 assert Rp(_m(o,fh),o)==E5
 g4=W();ia=_Q(g4,'c'+Oh,b);X(ia,g4,('up',l),B2('kb9',Ei,F3+Oe+Pp+'.py'+Ek),B1('kb9',D({Ha:'Success. Updated the following files:\nA '+O9+P7+'\n',PH:{FL:0}})),AY('kdl',Nh+P7,g4,c(1),'up',NW+Pp+Pl+'x'+Ph))
 assert Rp(_m(g4,ia),g4)==E5
 f5=W('idl82');_R(f5,b);j5=Es();Sn(f5,(j5,j5));hn=AH(f5,'kaj',A7,Dm(),AI(Z(AF,OA+'idl82')));Bb(hn,M)
 assert _M(f5)[L]==AF
 assert QS(_M(f5)[AB])
 assert Su(AS(f5),OA+'idl82')
 io=W();ii=AH(io,'kaV',A7,P(),{B:'c-L',F9:{G:Tn,L:AF,Ax:Tn}});Bb(ii,M)
 assert T5(io)
 h2=Cf.IdentitySidecar(**QX(j=Tq,o=Dd,s='sc82',q=V,z=KS,C='tok82'));h2.write_session(KS,{L:C,B:F})
 assert ST(h2,KS)[L]==C
 ip=D({GM:'/tmp/r82/'+ON});l4=H8(ip);_R(l4,b);il=Cr('f.jsonl');X(il,l4,('uI',l),A1('kca',O('zcc'),l4,c(1),'uI'))
 assert Gu(AS(l4))[L]==C
 assert CX(D4(il,l4))
 ih='leg_col82';_R(ih,b)
 assert Em(ih,**QX(L='leg.col82'))[_U]==FY
 with lZ.TemporaryDirectory(dir='/tmp')as ig:
  Rg(ig,448);n0=Path(ig)/'other82.jsonl';N(n0,{Ba:1,E:Da,Ec:'go'},*Rw(P(),'kbo',Z(U,'c-0'),l));Re(n0);j6='conv_ext82';n2=GL(j6);Sm(n2);A8(n2,Me)
  assert FB({Et:j6,Gf:Qd(n0)},j6)==Df
  assert Nb(n2)
  assert T5(j6)
 R=_O();ic,ir=_G(R);H(ir,'paq',*Rw(P(),'kbl',Z(U,'c-Y'),l));lo=GL(R);Sm(lo);A8(lo,Me);ib=AQ._snapshot_agy_clear_guard;Aa(AQ,MF,lambda*_a,**_k:Tp)
 try:
  assert T4(R,ic,R)==Df
  assert Nb(lo)
  assert T5(R)
 finally:Aa(AQ,MF,ib)
 lr=AQ._read_agy_transcript_tail
 def _race_clr82(*a,**b):c=lr(*a,**b);S8(Ts,R,M);A8(lo,'{"ts":2}');return c
 Aa(AQ,J5,_race_clr82)
 try:
  assert T4(R,ic,R)==Df
  assert Nb(lo)
  assert T5(R)
 finally:Aa(AQ,J5,lr)
 f7=W();im=_Q(f7,'g'+Oh,b);X(im,f7,('uW',l),B2('ka8',Ei,F3+Oe+'new82.py'+Ek),B1('ka8',Fh),AY('kdm',CN,f7,c(1),'uW',NW+'other82'+Pl+'o'+Ph),AY('kdn',CW+'-x tests',f7,c(2),'uW',NW+'new82'+Pl+'n'+Ph),A1('kdo',Nh+'new82.py',f7,c(3),'uW'))
 assert DW(im,f7)==[BD,_j]
 i8=W();i6=AH(i8,'kaW',A7,P(),{G:Tn,F9:{G:Tn,Ax:Tn,Kj:{Fx:Tn,Eu:Z(AF,'c-1')}}});Bb(i6,M)
 assert T5(i8)
 DV(Ie);v='conv_7_83';i9=Tq/IG/v;kb=i9/Eb/'logs'/KH;Sm(kb);H(kb,'pas',*Rw(P(),'kbm',Z(U,'c-Z'),l));j7=AG(Tq/'hb_ws83')
 assert FB(_J(v,i9),j7,v)==Df
 assert Gz(j7,Cw(v))=={}
 kd,j9=_G(v);H(j9,'pas',*Rw(P(),'kbm',Z(U,'c-Z'),l))
 assert FB(_J(v,kd),j7,v)==FR
 assert Gz(j7,Cw(v))[L]==U
 _G(z);w=_O();i3,i1=_D(w,b);H(i1,'bg83',*BK(2,MH,{'TargetFile':f'{S}/pkg/{O9}bg83.py'},'kcp','Wrote.',l),Cu(4,_B(Ad,Di(CN,f'{S}/pkg'),'kcq')),_P(5,f'{QD}{m}{DL}{m}\n{Gr}{w}/task-83.'))
 assert A6(Aq(w,i3),w)==Tb
 N(i1,RQ(6,Fu,f'{JS}{m} sender={w}/task-83{Ki}{w}/task-83{H9}{Hb}{Pi}{O9}bg83{Pl}r{Ph}</{Oo}'))
 assert A6(Aq(w,i3),w)==E5
 l5=_O();i2,i4=_D(l5,b);H(i4,'ed83',Cu(2,_B('read_file',{O1:f'{S}/a.py'},'kd2'),_B(KV,{O1:f'{S}/{O9}ed83.py'},'kd3')),_P(3,'contents',l))
 assert A6(Aq(l5,i2),l5)==Tb
 N(i4,_P(4,'Edited.',l),*_E(5,'ed83','kcr',m,NW+'ed83'+Pl+'e'+Ph,code=1))
 assert A6(Aq(l5,i2),l5)==E5
 kc=W();n1=_R(kc,b);i0=TB;Aa(scio,MG,lambda*_a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):TC(n1,home_path=n1)
  assert Nb(n1)
 finally:Aa(scio,MG,i0)
 g1=W();jY=_Q(g1,'d'+Oh,b);X(jY,g1,('uJ',l),A1('kcb',O('zcW'),g1,c(1),'uJ'))
 assert _S(_m(g1,jY),g1,Tp,lambda _u,_t,_b:K3)==BT
 j1=EX(Sa(Az(Fi(Tq)/Ky))[-1])
 assert j1[Dc]=='post_http_5xx_uncertain'
 assert j1[Im]==Ob+'http_5xx_not_retried'
 g0=W();_R(g0,b);Sn(g0,(j5,j5))
 for r in(RR(AF,'c-4'),RS(AF)):
  eb=AH(g0,'ka9',A7,P(),AI(r));Bb(eb,M)
  assert _M(g0)[L]==C
  assert _M(g0)[B]==F
 j8=AH(A,'k85u',AL,{E1:C,_o:'ok'},AI(RH()))
 assert QP(E4(V,j8,D(j8)))
 assert _v not in SV(QT(j8,M))
 AR(EL,j8,M)
 assert Sv(Av(JR,Ic,BH,Ts,BE,A,M))[Fc]==0
 assert Rj('echo x > tests/test_rd85.py && cd tests && ls')==[Ru(O9+'rd85.py',S)]
 f9=W();l8=_Q(f9,'v'+Oh,b);X(l8,f9,('uaV',l),H3(f9,'uaV',BZ,P(),A9(),l),B2('kfU',Ei,F3+Oe+'f85.py'+Ek,l),B1('kfU',Fh,l),_e('uaW',m),H3(f9,'uaW',BZ,P(),Z(),m),_e('uaX',k3),AY('kfV',O('f85'),f9,k3,'uaX',Pi+Oe+'f85'+Pl+R4+Cn))
 assert Ng(l8,f9)
 g2=W();ma=_Q(g2,'w'+Oh,b);X(ma,g2,('uaY',l),B2('kfW',Ei,F3+Oe+'rt85.py'+Ek),B1('kfW',Fh),AY('kfA',CW+Pu+' '+Oe+'rt85.py -v',g2,c(1),'uaY','test_rt85'+Pl+'c FAILED\n'+Cn))
 assert Rp(_m(g2,ma),g2)==E5
def test_identit_sidec():
 B9();AG(BP());import identity_sidecar as id_sc,io as io_mod;BI(Ao(F2),RJ(C,F,F2,2));BI(Ao(Bf),RJ(C,F,Bf,2));II(Ao(NC),RJ(C,F,NC,2));Rg(Ao(NC),420);m=id_sc.IdentitySidecar(**QX(j=Tq,o=Dd,s='sc86',q=V,z=F2,C='tk86'))
 assert ST(m,F2)=={}
 assert ST(m,Bf)[L]==C
 assert BM not in G7(Ao(Bf))
 assert ST(m,NC)=={}
 assert DN(m,D6,Bf,{BL:{G:Tn,Cy:Tn,K:C,B:'c-new',Eu:{L:U,B:'c-other'}}})==JQ
 for a in({_U:NR,Eu:{L:C,B:'c-r1'}},{Ga:Tn,Eu:{L:C,B:'c-r2'}},{Cl:P0,Eu:{L:C,B:'c-r3'}}):
  assert DN(m,D6,Bf,{BL:a})==IN
 assert ST(m,Bf)[B]==F
 assert DN(m,D6,Bf,{BL:Qb({K:C,B:'c-rot87'})})==Bl
 assert ST(m,Bf)[B]=='c-rot87'
 d=id_sc.IdentitySidecar(**QX(j=Tq,o=L0,s='sc86',q=V,z=MV,C='tk86'));Aa(oh,Kz,lambda*_a,**_k:io_mod.BytesIO(D({BL:AI(QZ(AF,'c-3'))}).encode()));c=id_sc.ThreadingHTTPServer((Ix,0),id_sc.make_handler(d));e=Sx(c);e.start()
 try:
  f=id_sc.urllib.request.Request(f'http://{Ix}:{Sc(c)[1]}/{AK}/start',data=b'{}',headers={'Authorization':'Bearer tk86',JE:JC},method='POST')
  with id_sc.urllib.request.urlopen(f,timeout=5)as b:
   assert b.status==200
  assert ST(d,MV)[BM]==MV
  assert ST(d,MV)[L]==AF
 finally:c.shutdown();Sd(c);e.join(timeout=2)
def test_resolve_opera():
 B9();a=Tq/CD/'unitares'/Gi;Sm(a);Ay(a,CZ+'broad-unitares\n');b=Tq/CD/Mu/Gi;Sm(b);Ay(b,OC+'OUTCOME_TOKEN=narrow-cirwel\n');_A(Dy,'broad-env')
 assert SD(Tq)==('narrow-cirwel','outcome')
 assert Ff()==OS+'cirwel'
 c=Tq/'outcome.tok';Ay(c,OS+'file\n');_A('UNITARES_OUTCOME_TOKEN_FILE',Qd(c))
 assert SD(Tq)==('narrow-file','outcome')
def test_auto_mode():
 B9();_,f,e,d=Rh();Nc(Ew);c,m=_3(f);X(m,c,('uauto1',e),A1('ka1',O('auto_pre'),c,e,'uauto1'));a=[]
 assert _S(_m(c,m),c,a)==EF
 assert a==[]
 assert Ar(c)[GC]>0
 _A(Gh,OS+'auto-86');N(m,_e('uauto2',d),A1('ka2',O('auto_post'),c,d,'uauto2'));b=D4(m,c)
 assert DA(b)==[BX('auto_post')]
def test_run_test():
 B9();a=[]
 class _H(TA):
  def do_POST(self):
   ln_b=int(self.headers.get(HS,'0'));raw_b=self.rfile.read(ln_b).decode(FG)
   if self.path==Mp:SU(a,(self.headers.get(Mq,''),EX(raw_b)));ans=b'{"success":true}'
   else:ans=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   Sg(self,200);T7(self,JE,JC);T7(self,HS,Qd(QV(ans)));Sh(self);self.wfile.write(ans)
  def log_message(self,*_a):return
 m=TF((Ix,0),_H);f=Sx(m);f.start()
 try:
  AG(BP());BI(Ao(z),{L:C,B:F,BY:2,Cm:z,BM:z});c=Cr('launch86.jsonl');N(c,DK(z),_e(),A1('kl86',O('launch86'),output=Mr));e=D({N8:'Stop',Af:z,_C:'Done.',GM:Qd(c)});b={F0:SJ(),FP:Ts,'PWD':Ts,IE:f'http://{Ix}:{Sc(m)[1]}',Gh:N4,Gv:Qd(Tq/Ir)};d=AR(JB,e,Tq,b,V,To)
  assert Na(d)
  assert CX(a)
  assert a[0][0]==N4
  assert a[0][1][Fb]==_j
  assert list((ROOT/DS/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:m.shutdown();Sd(m)
def test_readonl_subag():
 B9();_,h=_i(30);g=EP();f=_0(h);i=AH(f,'kro86',A7,D5(),AI(A9()));m=QT(i)
 assert Na(m)
 c=Rd(Tq,'kro86')
 assert Se(c)
 assert QR(G7(c).get(Mw))
 j=Av(Fg,AK,BH,Ts,BE,f,'--snapshot-id','kro86',Fw,D(D0(f,U,T)),g)
 assert SW(j)==3
 b=Es();Sn(f,(b,b));e=QU(i)
 assert Na(e)
 assert _M(f)[L]==C
 assert _M(f)[B]==F
 assert Au(AS(f),T)==U
 a=W();AX(a,h);d=AH(a,_1,A7,Dm(),AI(Z(AF,OA+'exp87')))
 assert Na(QT(d))
 Sn(a,(b,b))
 assert Na(QU(d))
 assert _M(a)[L]==C
 assert _M(a)[B]==F
 assert Au(AS(a),OA+'exp87')==AF
def test_conflic_vendo2():
 B9();e={F0:SJ(),FP:Ts,'PWD':Ts,IE:Dd,_V:'on',OC+'EAGER_BIND':'on'};f=KY(Qx,env=e,cwd=Tq,inp=D({Af:CF,Et:'c-conf-86',Pf:'startup'}))
 assert Na(f)
 assert Sl(Ao(CF))
 assert Sl(Ao('c-conf-86'))
 m=QG(CF,'ag-conf',V,V,Dd,lambda*_a:{BL:A9()},'','')
 assert m[_U]==_7
 assert Sl(Ao(CF))
 c=subprocess.run([Fk,Qd(ROOT/DS/'onboard_helper.py'),By,Dd,'--name','ag-conf',BH,Ts,BE,'over256-slot','--host-harness',V,_N,''],env=e,capture_output=Tn,text=Tn,timeout=10,check=Tn)
 assert Sv(c)[_U]==_7
 assert Sl(Ao('over256-slot'))
 for b in('failed',Oy):
  a=AH('s-bad88','kb88',Cx,_I('c-b88'),{F9:{_U:b,Eu:{K:U,B:'c-b88'}}})
  assert Na(QU(a,Tq,EP(),V,To))
  assert Sl(Ao('s-bad88'))
 d=Mm
 def _race_post(*_a,**_k):F4(Tq,d,extra={AB:Tn,BM:'other.raw88'},uuid=AF,csid='c-other88');QJ(Tq/Bn/_slot_filename(d),_M(d),Ao(d));return{BL:AI(QZ(U,T))}
 assert QG(d,'ag-sup',V,V,OR,_race_post,Mm,Mm)[_U]==PW+'_superseded'
def test_codex_hashe():
 B9();_,i,h,m=_i(45,30,15);e=Cr('fb_tid86.jsonl');b={FJ:Bz,GM:Qd(e)};a=H8(D(b));g=Cr('fb_tp86.jsonl');d={GM:Qd(g)};c=H8(D(d))
 assert Sb(a,'codex-thread_id-')
 assert Sb(c,'codex-transcript_path-')
 _R(a,i);_R(c,i);X(e,Bz,('ut1',h),A1('kt1',O('fb_tid1'),Bz,h,'ut1'));X(g,Mx,('up1',h),A1('kp1',O('fb_tp1'),Mx,h,'up1'));DO()
 assert TL(b,a)
 assert TL(d,c)
 assert Ar(a)[GC]>0
 assert Ar(c)[GC]>0
 G8();N(e,_e('ut2',m),A1('kt2',O('fb_tid2'),Bz,m,'ut2'));N(g,_e('up2',m),A1('kp2',O('fb_tp2'),Mx,m,'up2'))
 assert DA(_g(b,a,V))==[BX('fb_tid2')]
 assert DA(_g(d,c,V))==[BX('fb_tp2')]
 f=Cr('fb_bad86.jsonl');X(f,PV+'thr',('ub1',m),A1('kb1',O('fb_bad'),PV+'thr',m,'ub1'))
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
 assert DW(f,b)==[_j]
 l=Ch+"; txt = Path('"+Oe+'ro88.py\').read_text(); Path(\'report.txt\').write_text(txt)"'
 assert Rj(l)==[]
 k=''.join((f'{Pi}{O9}new88{Pl}{i} - AssertionError\n' for i in range(6)))+Pi+Oe+'other88'+Pl+'ex'+TT+''.join((f'{Pi}{O9}new88{Pl}{i} - AssertionError\n' for i in range(6,506)))+'507'+Q6+'20s\n';g=to._codex_command_output_and_cache_flags({Gb:k})[0];h=to.extract_command_metadata(CN,cwd=S,require_cwd_for_scope=Tn)
 assert not TD([Ru(O9+'new88.py',S)],h,S,outcome_emit=BD,output=g)
 a=W();c=DP(a,A3(El(),1200));e=A3(El(),900);X(c,a,('ued88',e),A1('ked1',O('stale88'),a,e,'ued88'));n=F7()
 assert S2(_m(a,c),a)==BT
 assert S2(_m(a,c),a)==BT
 Aa(to.time,'time',lambda:n+601)
 assert _S(_m(a,c),a,[])==E5
 assert '"deferred_outcome_stale"'in Az(Fi(Tq)/Ky)
def test_sidecar_assur():
 B9();_,j,m,o=Rh();n=EP();b=_0(j);d=HE(b)
 assert d.update_cache_from_identity_response(b,Qb({K:C,B:NS}),**QX(D={B:F},A=D6))==IN
 assert d.update_cache_from_identity_response(b,{G:Tn,Eu:{K:C,B:NS}},**QX(D=RE(),A=Co))=='no_'+OI
 assert d.update_cache_from_identity_response(b,Qa(C,OA+'weak-89',{Eh:F1,G5:To,CL:KQ}),**QX(D=RE(),A=Co))==OQ
 assert _M(b)[B]==F
 assert d.update_cache_from_identity_response(b,Qb({K:C}),**QX(D={B:N5},A=D6))==Bl
 assert _M(b)[B]==N5
 a=W();AX(a,j)
 assert Na(DM(a,'kchm89',A7,D5(),A9()))
 h=AH(a,_1,BW,Qg(F),AI({G:Tn,K:C,B:CO,_h:Tn,Hu:Ib}))
 assert Na(QT(h))
 e=AH(a,'ksbs89',Cx,{B:T},AI(QY(U,T)))
 assert Na(QT(e))
 assert QR(G7(Rd(Tq,'ksbs89')).get(Mw))
 assert Na(QU(e))
 assert Na(QU(h))
 assert _M(a)[B]==CO
 i=Es();Sn(a,(i,i))
 assert _Z(GV(a,Cs,Qt(T,'idle-child')))
 assert Na(DM(a,'ksuc89',A7,Dm(),En(AF,Nn+'ucc-89',Tn)))
 assert _M(a)[L]==AF
 assert Su(AS(a),T)
 assert _Z(GV(a,Cs,Qt(T,'stale-child')))
 f=('a'*256)+'1';k=('a'*256)+'2'
 assert Na(DM(f,'klng89',A7,P(),En(C,F,Tn)))
 assert Gu(D({Af:f}))[L]==C
 assert Gu(D({Af:k}))=={}
 assert Na(Av(Fg,AK,BH,Ts,BE,sfs.slot_from_payload(D({Af:f})),GH,Gj,Fw,'{}',n))
 assert Gu(D({Af:f}))[L]==C
 l=Ch+"; Path('"+Oe+"wb89.py').write_bytes(b'"+Pq+'0\\\\n\')"';c,g=_3(j);X(g,c,(NF,m),Dk('kwb1',l,c,m,NF,''),AY('kwb2',CE,c,m,NF,Pi+Oe+'wb89'+Pl+R4+Cn))
 assert Rp(_m(c,g),c)==E5
 N(g,Dk('kwb3',CE,c,o,NF))
 assert DW(g,c)==[_j]
def test_empty_slot():
 B9();_,s,j,t,u=Ro();a=W('emp90')
 assert Na(DM(a,'kemp1',A7,SP(),A9()))
 assert T5(a)
 assert Au(AS(a),T)==U
 i=AH(a,'kemp2',Cx,{B:T},AI(QY(U,T)))
 assert Na(QT(i))
 assert QR(G7(Rd(Tq,'kemp2')).get(Mw))
 assert Na(QU(i))
 assert T5(a)
 assert Na(DM(a,'kemp3',A7,P(),Z()))
 assert _M(a)[L]==C
 assert T2(a,Qt(T,'pre-onboard-child'))
 k=Es();Sn(a,(k,k))
 assert Na(DM(a,'kemp4',A7,Dm(),Z(AF,OA+'emp90-b')))
 assert _M(a)[L]==AF
 assert _Z(GV(a,Cs,Qt(T,'prior-driver-child')))
 f=W();m,q=EW(f,s);H(q,'go',*Rw(D5(),_1,A9(),j),*_X(4,Dm(),NG,Z(AF,OA+'ag90-b'),t))
 assert Ca(Ac(f,m,EZ+PG,Qt(T,'child-of-a')))
 Fj(Fm(f,m,[Ts]),slot=f)
 assert _M(f)[L]==AF
 assert Su(Cw(f),T)
 e=W('sc90');AX(e,s);o=HE(e)
 assert DN(o,D6,e,{BL:Ep(QY(C,Nn+'c90-a'),QY(C,Nn+'c90-b'))},{B:Nn+'c90-a'})==JQ
 assert DN(o,D6,e,{'is_error':Tn,BL:QY(C,NT)},{B:NT})==IN
 assert DN(o,Co,e,{BL:Ep(Qh(C,_F),Qa(C,_F,{Eh:F1,G5:To}))},RE())==OQ
 assert _M(e)[B]==F
 g=W();r,n=EW(g,s);l=De(g,r);H(n,'t1',*S9('wm_t1','kwm1',j))
 assert DA(Rq(l,g))==[BX('wm_t1')]
 H(n,4,'t2',*_E(5,'wm_pre','kwm2',t),FS(7,K4),*_E(8,'wm_post','kwm3',u))
 assert DA(Rq(l,g))==[BX('wm_post')]
 c='s'*300;d=HE(c);Tr.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*_a:{BL:QZ(C,F)})
 assert d.ensure_session(c)[_U]=='ok'
 assert d.ensure_session(c)[_U]=='cached'
 assert DN(d,D6,c,{BL:{G:Tn,Cy:Tn,K:C}},{B:N6})==Bl
 assert ST(d,c)[B]==N6
 p=Ch+"; Path('staged.py').replace('"+Oe+'rep90.py\')"';b,h=_3(s);X(h,b,(NH,j),Dk('krp1',p,b,j,NH,''),AY('krp2',C9,b,j,NH,Pi+Oe+'rep90'+Pl+R4+Cn))
 assert Rp(_m(b,h),b)==E5
 N(h,Dk('krp3',C9,b,t,NH))
 assert DW(h,b)==[_j]
def test_round91_clear():
 B9();_,p,q,r=Rh();j=EP();l=AG(Tq/'ws_ro91');d=W();QJ(l/Bn/_slot_filename(d),D0(d,C,F,**QX(b=d)),Ao(d))
 assert EO(d,T,U,owner_uuid=C)
 Rg(l/Bn,0o500)
 try:
  assert Na(Rn(Qd(l),d,j))
  assert T5(d)
  assert Su(AS(d),T)
 finally:Rg(l/Bn,0o700)
 assert Ds('ob91',{G:To,HP:Tn,Ag:[BJ(QZ(C,F))]})[_U]==Hm
 e=W('sc91');AX(e,p);o=HE(e)
 assert DN(o,D6,e,{BL:{Cy:To,F9:QY(C,Nn+'c91-x')}},{B:Nn+'c91-x'})==IN
 assert DN(o,Co,e,{BL:{EY:{G5:To},F9:Qh(C,O8+'91')}},RE())==OQ
 assert _M(e)[B]==F
 f=Tq/Bn/'session.json';BI(f,{L:C,B:F,BY:2});g='x'*16385
 assert SW(Av(Fg,AK,BH,Ts,BE,g,Fw,D(D0('x',U,T)),j))!=0
 assert SW(Rn(Ts,g,j))!=0
 assert G7(f)[L]==C
 b=W();h,m=_G(b);H(m,'t1',*Rw(SP(),_1,A9(),q))
 assert FB(_J(b,h,[Ts]),b)==E6
 assert Au(Cw(b),T)==U
 H(m,4,'t2',*_X(5,P(),NG,Z(),r))
 assert FB(_J(b,h,[Ts]),b)==FR
 assert _M(b)[L]==C
 assert Cg(Ac(b,h,EZ+PG,Qt(T,'adopted-child')))
 k=H8(D({FJ:_K}));_R(k,p,{BM:k.replace(R2,'thread.id')})
 assert Gz(Tq,D({FJ:_K}))=={}
 assert KA(Tq,D({FJ:_K}))=={}
 a=('c'*256)+'91';c=sfs.slot_key_for_vendor_id(a,sanitize=To);_R(c,p,{BM:sfs.canonical_vendor_owner_id(a)});n=Cr('lc91.jsonl');X(n,a,('ulc91',q),A1('klc1',O('lc91'),a,q,'ulc91'))
 assert DA(_g(H0(a,n),c,V))==[BX('lc91')]
 assert Nb(SM(c))
 assert Na(Rn(Ts,a,j))
 assert Sl(SM(c))
 i=Tq/'chk91.log'
 assert Na(EB([Fk,JP,My,V,C6,C,OV,F,Mz,e],'{}',env={**j,Ew:'on',Gv:Qd(i)}))
 assert P3+'=skip_no_operator_token'in Az(i)
def test_round92_ident():
 from contextlib import contextmanager as ctxm;B9();_,w,v,y=Rh();d=_0(w)
 assert Na(DM(d,'kid92a',BW,{Ak:'CoRes92'},Qc(U,T,DI)))
 assert _M(d)[L]==C
 assert T2(d,Qt(T,'co-res-92'))
 q=Es();Sn(d,(q,q))
 assert Na(DM(d,'kid92b',BW,RC(),Qc(AF,OA+'idle92',DI)))
 assert _M(d)[L]==AF
 assert _Z(GV(d,Cs,Qt(T,'stale-co-92')))
 c=W();m,t=EW(c,w);H(t,'go',*BK(2,EG,{Ak:'AgCo92'},'kagi92',D(Qc(U,T,DI)),v))
 assert Cg(Ac(c,m,EZ+PG,Qt(T,'ag-co-92')))
 Fj(Fm(c,m,[Ts]),slot=c)
 assert _M(c)[L]==C
 assert Au(Cw(c),T)==U
 g=W();AX(g,w);i=AH(g,_1,BW,{B:F},AI(Qa(C,CP,CJ)))
 assert Na(QT(i))
 o=AH(g,NG,A7,{HC:D(RC())},AI({}))
 assert _Z(Sv(QT(o)))
 assert Na(QU(i))
 assert _M(g)[B]==CP
 s=D({Af:'s-a-92',Et:'s-b-92',DY:'koth92',_d:C8,Ck:{B:OT+'-92'}})
 assert SV(QT(s)).strip()==''
 assert Ds('ob92a',{HP:Tn,BL:Qi(C,F)})[_U]==Hm
 assert Ds('ob92b',{G:Tn,L:C,B:F,Kj:{G:To,HP:Tn}})[_U]==Hm
 QJ(Tq/Bn/_slot_filename(F2),D0(F2,C,F),Ao(F2))
 assert Ds(F2,QZ(AF,Cj+'ep92'),**QX(L=F2))[_U]=='ok'
 assert _M(F2)[L]==AF
 assert _M(F2)[BM]==F2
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
 assert TL(_m(a,e),a)
 assert Nb(GK(SM(a)))
 _9(to,JV,n)
 assert TL(_m(a,e),a)
 assert Sl(GK(SM(a)))
 assert Ar(a)[J8]!=''
 k=j(e).st_ino
 with open(e,'w',encoding=FG)as x:x.write('\n'.join((D(DK(a,S)),D(_e('uua_rw',v)),D(Dk('k15',QC+' '+Oe+'ua_rw.py -q # '+'p'*256,a,v,'uua_rw'))))+'\n')
 Re(e)
 assert j(e).st_ino==k
 _A(Ew,'on')
 assert S5(_m(a,e),a)==[]
 h=W();p=DP(h,w);u="python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"";X(p,h,('usr92',v),Dk('ksr1',u,h,v,'usr92',O9+'srep92.py\n'),AY('ksr2',Nh+'srep92'+Po,h,v,'usr92',Pi+Oe+'srep92'+Pl+R4+Cn))
 assert Ng(p,h)
def test_round93_preto():
 B9();_,o,q,p=Rh();j=EP();a=W('agr93');e,l=EW(a,o);H(l,'go',*Rw(D5(),_1,A9(),q),*_X(4,Dm(),NG,Z(AF,OA+'agr93-b'),p))
 assert Ca(Ac(a,e,EZ+PG,Qt(T,'pre-handoff')))
 Fj(Fm(a,e,[Ts]),slot=a)
 assert _M(a)[L]==AF
 assert Ca(Ac(a,e,EZ+PG,Qt(T,'replay-after-stop')))
 Fj(Fm(a,e,[Ts]),slot=a)
 assert Su(Cw(a),T)
 b=W();AX(b,o);m=HE(b)
 assert DN(m,Co,b,{BL:Ep({G:Tn,K:C,_h:Tn},{G:Tn,B:O8+'spliced',_h:Tn})},RE())==JQ
 assert _M(b)[B]==F
 BI(Ao(C4),RJ(C,F,C4,2));g=HE(C4)
 with raises(ForeignSlotProofError):g.prepare_tool_arguments(name=DD,arguments=RX(),slot=C4)
 k,_=g.tool_call({Ak:DD,DX:RX()},headers={})
 assert k==409
 assert Ds(Bm,QZ(AF,OA+'task-one-93'))[_U]=='ok'
 assert Gu(D({Af:Bm}))[L]==AF
 assert _M(Bm)[BM]==Bm
 assert Ds(Bm,QZ(AF,OA+'task-one-93b'),host_harness=Te+'-code',**QX(b=Bm))[_U]=='ok'
 c=Tq/'rem93.log';_A(Ew,'auto')
 assert SV(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],'{}',env={**j,Ew:'auto',Dy:GG,Gv:Qd(c)})).strip()==EF
 assert Sl(c)
 assert SV(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],'{}',env={**j,Ew:'on',Dy:GG,Gv:Qd(c)})).strip()==OK
 assert P3+'='+OK in Az(c)
 h=Tq/'fifo93.log';os.mkfifo(h);n=JD();f=EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],'{}',timeout=3,env={**j,Ew:'on',Dy:GG,Gv:Qd(h)})
 assert Na(f)
 assert JD()-n<1.5
 d=W();AX(d,o);i=Sv(QT(DQ(d,AL,R9(),'kat93'),j))
 assert i[AO][Gq][B]==F
 assert sb.evict_if_stale(Tq,D(Qn(d,'kat93',AL,R9(),AI(DU))),host=V)==Mn
def test_round94_sidec():
 B9();_,p,q,r=Rh();j=EP();c=W();n=HE(c)
 assert DN(n,Co,c,{BL:{F9:RR(U,T)}},{Ak:'peer94'})==_8
 assert ST(n,c)=={}
 a=AG(Tq/'fk94');AG(a/Dr);AG(a/DS);A8(a/Dr/_q,Az(ROOT/Dr/_q));Rg(a/Dr/_q,0o755)
 for m in(ROOT/DS).glob('*.py'):
  if m.name!=CH:os.symlink(m,a/DS/m.name)
 A8(a/DS/CH,'def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["'+OF+'"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for f in({_o:'x',B:Tp},{_o:'x',B:''}):
  l=EB([CK,Qd(a/Dr/_q),FD,V],D(DQ(W(),AL,f,'k14')),Tq,j)
  assert SV(l).strip()==''
 for o in(CM,[]):
  assert QR(oh.is_successful_onboard(oh.unwrap_tool_response({BL:Rb(C,F,o)})))
 h=H8(D({FJ:CG}))
 assert Ds(h,QZ(C,F))[_U]=='ok'
 k=Cr('fb94.jsonl');X(k,CG,('ufb94',q),A1(_1,O('fb94'),CG,q,'ufb94'))
 assert DA(_g({FJ:CG,GM:Qd(k)},h,V))==[BX('fb94')]
 g=IB('pytest --rootdir=tests tests/unit tests/test_b.py');e=[Ru('tests/unit/test_a.py',S)]
 assert QR(TD(e,g,S,outcome_emit=BD,output=Pi+'unit/test_a'+Pl+'new'+TT+Cn))
 assert e==[]
 b=W();AX(b,p);i=Es();Sn(b,(i,i))
 assert Na(DM(b,'kidl94',A7,P(Tp,Oc),Z(AF,N0)))
 assert _M(b)[L]==AF
 assert T2(b,Qt(N0,'disp-idle'))
 d=W('pp94');_R(d,p,{BM:d,AB:Tn})
 assert Na(DM(d,'kpp94a',A7,P(Tp,Oc),A9()))
 assert QR(_M(d)[AB])
 assert Na(DM(d,'kpp94b',A7,Dm(),Z(AF,OA+'drv-pp94')))
 assert _M(d)[L]==AF
 assert T2(d,Qt(T,'disp-adopted'))
def test_round95_sidec():
 B9();_,o,n,p=Rh();j=EP();e=W();i=HE(e)
 assert DN(i,Co,e,{BL:{F9:{G:Tn,Ax:To,_h:To,K:U,B:T}}},{K:U})==_8
 assert ST(i,e)=={}
 assert DN(i,Co,e,{BL:Rb(C,F,CM)},RC())==Bl
 assert ST(i,e)[L]==C
 f=W();k=HE(f)
 assert DN(k,Co,f,{BL:Rb(U,T,[])},RC())==Bl
 assert ST(k,f)[L]==U
 c=W('ch95');AX(c,o);EO(c,T,U,owner_uuid=C)
 assert So(DQ(c,BW,Qj(C),'kdrv95'),j)
 assert So(DQ(c,Cx,_I(Bq),'kch95'),j)
 assert Na(DM(c,'kch95',Cx,_I(Bq),QY(U,Bq)))
 assert Au(Cw(c),Bq)==U
 assert Na(DM(c,'kdrv95',BW,Qj(C),Qq(C,CQ)))
 assert _M(c)[B]==CQ
 assert QS(EN(Bj)[Bu])
 assert QR(EN("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")[Bu])
 d=W();l=DP(d,o);X(l,d,('uct95',n),Dk('kct1',Bj,d,n,'uct95','ok\n'),AY('kct2',Nh+'cat95'+Po,d,n,'uct95',Pi+Oe+'cat95'+Pl+R5+Cn))
 assert Ng(l,d)
 a='agy-long95-'+'a'*260;Sm(GL(a));II(GL(a),{'ts':Ej()});AD(a,'klg95')
 assert Nb(GL(a))
 assert Nb(J4(a))
 assert Na(Av(DT,AK,BH,Ts,BE,a))
 assert Sl(GL(a))
 assert Sl(J4(a))
 h=Ds(W(),{Fx:Tn,Ag:[T1({FO:'need traj','recovery':{Go:Ms,'hint':'boot'}})]})
 assert h[_U]==Ms
 assert h['recovery_hint']=='boot'
 F4(Tq,NU,o);m=Sv(QT(DQ(NU,BW,{},'ksf95'),j))
 assert CA in m[AO][Be]
 assert CA in Qd(_T({Et:NU,Ae:_B(EG,{})}))
 b=W();g=DP(b,o);X(g,b,('uqh1',n),Al('p'*70000,_W,n),A1('kqh1',O('qh_old'),b,n,'uqh1'));Gx(Tq,Tr,token=Tp,g='auto')
 assert _g(_m(b,g),b,V,EF)==[]
 assert Sb(Ar(b)[J8],'ht:')
 Gx(Tq,Tr,token=GG,g='on');N(g,_e('uqh2',p),A1('kqh2',O('qh_new'),b,p,'uqh2'))
 assert DA(_g(_m(b,g),b,V))==[BX('qh_new')]
def test_round96_agy():
 B9();_,p,r,q=Rh();j=EP();b=W();h,o=EW(b,p);H(o,'go',*Rw({Cz:Tn,EJ:EH},_1,A9(),r),*SG('zco96',NG,q));Fj(Fm(b,h,[Ts]),slot=b)
 assert sl.check_subagent_session_proof_entry(D({Et:b}),T)==('present',U,'co_resident')
 assert _g(Fm(b,h,[Ts]),b,B6,Tb)==[]
 assert QR(G7(Ai(b,B6))[AC])
 g=W();m=Ds(g,{F9:{G:Tn,K:C,B:F,Ax:Tn},Ag:[T1({G:Tn,L:C,K:C,B:F,Ax:Tn})]})
 assert m[_U]=='ok'
 assert _M(g)[L]==C
 f=W();n=Ds(f,{F9:{G:Tn,L:U,Eu:RM()},Ag:[T1(Qi(U,T))]})
 assert n[_U]=='ok'
 assert _M(f)[B]==T
 e='x'*257
 assert Ds(e,QZ(C,F))[_U]=='ok'
 assert Ds(e,QZ(U,T))[_U]=='ok'
 a=W();AX(a,p);i=Es();Sn(a,(i,i))
 assert _Z(Sv(QT(DQ(a,AL,R9(),'kidl96'),j)))
 assert _Z(SA(Ni(a,AL,R9()),D({Af:a})))
 assert QP(SA(Ni(a,DF+Ow,{NB:'q'}),D({Af:a})))
 assert Sl(Rd(Tq,'kidl96'))
 c=W();AX(c,p);d=AG(Tq/'fk96');AG(d/Dr);AG(d/DS);A8(d/Dr/_q,Az(ROOT/Dr/_q));Rg(d/Dr/_q,0o755)
 for l in(ROOT/DS).glob('*.py'):
  if l.name!=Bv:A8(d/DS/l.name,Az(l))
 A8(d/DS/Bv,Az(ROOT/DS/Bv)+'\n_orig_res=reserve'+Q5+'cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None'+Pg+'False):\n replace'+Q5+'cache(p,{"uuid":"'+AF+'","client'+Q5+'id":"agent-b-race96","slot":"'+c+'","host'+Q5+'id":"'+c+'","schema_version":2,"'+TY+'":False},home_path=home_path)\n return _orig_res(p,home_path=home_path'+Pg+Q9+')\n');k=Sv(EB([CK,Qd(d/Dr/_q),FD,V],D(DQ(c,AL,R9(),'kck96')),Tq,{**j,'CLAUDE_PLUGIN_ROOT':Qd(d)}))
 assert k[AO][Gq][B]==Ci+'-race96'
 assert G7(Rd(Tq,'kck96'))['owner_uuid']==AF
def test_round97_idle():
 import compaction_report as cr;B9();_,l,m,o,n=Ro();j=EP();g=Es();b=_0(l);Sn(b,(g,g))
 assert QP(cr.build_payload(D({Af:b,Pf:'compact'}),host=V,cwd=Ts))
 i=SV(EB([CK,Qd(ROOT/Dr/Qx),FD,V],D({Af:b,Pf:'compact'}),Tq,{**j,IE:Dd,KG:HZ}))
 assert PU+'d an earlier host process'in i
 assert QR(Rl(Ao(b),b))
 a=W();AX(a,l)
 assert So(DQ(a,AL,R9(),'kck97'),j)
 assert Na(AR(EL,Qn(a,'kck97',AL,R9(),AI(RN())),j))
 Sn(a,(g,g))
 assert QS(Rl(Ao(a),a))
 d=W();AX(d,l);Rg(Ao(d),0o644)
 assert SV(QT(DQ(d,AL,R9(),'k644'),j)).strip()==''
 assert Sl(Rd(Tq,'k644'))
 assert Ds(W(),{F9:{G:Tn,L:C,B:F,Ax:To,EY:Qk(F1)}})[_U]==Hm
 assert Ds(W(),{F9:{G:Tn,L:C,B:F,Ax:Tn,_h:Tn}})[_U]==Hm
 e=W();AX(e,l)
 assert So(DQ(e,A7,Qg(F),'krm97'),j)
 assert Na(DM(e,'krm97',A7,Qg(F),RY({L:C,B:OA+'unproven-rot97'})))
 assert _M(e)[B]==F
 f=W();_R(f,l,uuid=U,csid=T,extra=Ab(f));k=HE(f);DN(k,DD,f,{BL:RI()},{B:F})
 assert Ed not in _M(f)
 c=W();h=DP(c,l);X(h,c,(NI,m),Dk('kcp1',Cd+'new97'+Pm+Oe+'old97'+Po,c,m,NI),AY('kcp2',CB,c,o,NI,C0+Cn),AY('kcp3',CB,c,n,NI,C0+Cn))
 assert Ng(h,c)
 assert QR(EN('python3 -c "p=Path(\'tests/test_seq97.py\');p.write_text(\'x\');p=Path(\'README.md\')"')[Bu])
 assert QS(EN('python3 -c "p=Path(\'README.md\');p.write_text(\'x\');p=Path(\'tests/test_seq97.py\')"')[Bu])
def test_round98_idle():
 import identity_sidecar as isc;B9();_,j,k,s,y=Ro();i=EP();g=Es();a=W();p,q=EW(a,j);H(q,'go');Sn(a,(g,g))
 assert _Z(E4(V,Ni(a,Cs,{E3:'s'}),D({Af:a})))
 assert _Z(SA(Ni(a,DZ,At(DD,RX())),D({Af:a})))
 assert Cg(Ac(a,p,An,RX()))
 assert Cg(Ac(a,p,K8,{NB:'q'}))
 assert QP(E4(V,Ni(a,AL,{B:F,_o:'x'}),D({Af:a})))
 b=W();AX(b,j);m=HE(b);l=threading.Event();t=threading.Event()
 def _post_sg(_u,pl,*_r):
  if pl.get(Ak)==Co:l.set();t.wait(3);return({BL:Qa(C,CR,CJ)},1,'')
  return({BL:RI()},1,'')
 _9(isc,'_post_json',_post_sg);o=[];v=threading.Thread(target=lambda:SU(o,m.tool_call({Ak:Co,DX:Qj(C)},headers={})));v.start();l.wait(3)
 assert m.tool_call({Ak:DD,DX:{_o:'mid'}},headers={})[0]==200
 t.set();v.join(3)
 assert o[0][1]['sidecar']['identity_cache_update']==Bl
 assert _M(b)[B]==CR
 c=W();AX(c,j);n=HE(c);_9(isc,'_post_json_any',lambda*_a:(_R(c,j,uuid=U,csid=T,extra=Ab(c)),({BL:RN(),'id':1},200,1,''))[1]);n.mcp_proxy({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{Ak:DD,DX:{_o:'late'}}},headers={},path='/mcp/')
 assert Ed not in _M(c)
 _9(isc,O6,lambda**_k:(_R(c,j,uuid=AF,csid=OA+'tc98-b',extra=Ab(c)),'sent')[1]);n.turn_checkin({_o:'tc'},headers={})
 assert Ed not in _M(c)
 d=W();u={G:Tn,_h:Tn,Eu:RM()}
 assert Na(DM(d,'kru98',BW,Qj(C),u))
 assert T5(d)
 assert DN(HE(d),Co,d,{BL:Qq(U,T)},Qj(C))==IN
 e=W();r,w=_G(e);H(w,'go',*BR(2,Qj(C),_1,u,k),*_X(4,Qg(F),NG,RY({L:C,B:T}),s),*_E(6,'zag98','k12',y));Fj(Fm(e,r,[Ts]),slot=e)
 assert T5(e)
 assert QR(Bc(_J(e,r,[Ts]),e,bound=Tn)[1][AC])
 f=W();_R(f,j,{BM:f,FI:'v1.secret-98'})
 assert So(DQ(f,AL,R9(),'kck98a'),i)
 assert Na(AR(EL,Qn(f,'kck98a',AL,R9(),AI({G:Tn,Kj:{HP:Tn}})),i))
 assert Ed not in _M(f)
 assert So(DQ(f,AL,R9(),'kck98b'),i)
 assert Na(AR(EL,Qn(f,'kck98b',AL,R9(),AI(RN())),i))
 assert Ed in _M(f)
 h=W();x=DP(h,j);X(x,h,('usm98',k),AY('ksm1',Cd+TW+Pm+Oe+TW+Po,h,k,'usm98',Bw+Cn),AY('ksm2',Nh+TW+Po,h,s,'usm98',Bw+Cn))
 assert Ng(x,h)
def test_round99_idle():
 B9();_,h,m,i,j,l=_i(50,40,30,20,10);g=Es();a=_0(h);ba.touch(a,C,F);Sn(a,(g,g));Rf(ba.activity_path(a),(g,g));k=E4(V,Ni(a,AL,RX()),D({Af:a}))
 assert 'pass '+OF+' explicitly'in k[AO][Be]
 assert Na(DM(a,'kir99',BW,Qg(F),Qa(C,F,CJ)))
 assert QS(Rl(Ao(a),a))
 assert E4(V,Ni(a,AL,RX()),D({Af:a}))[AO][Gq][B]==F
 b=W('io99');_R(b,h,{BM:b,B4:D8});Sn(b,(g,g))
 assert Na(DM(b,'kio99',BW,RC(),Qc(AF,OA+'io99',DI)))
 assert _M(b)[B4]==GI
 c=W();AX(c,h)
 assert Ds(c,{F9:RS(U)})[_U]==Hm
 assert _M(c)[L]==C
 d=W();p=DP(d,h);X(p,d,(NJ,m),Eq(d,NJ,Dm(),D(A9()),m),GS(d,NJ,Qj(U),D(Rc(C,F,CJ)),i),Y('kcu1',NJ,'zcu99',d,j))
 assert S5(_m(d,p),d)==[]
 assert QR(Ar(d)[AC])
 e=W();q=DP(e,h);X(q,e,('ucf99',m),GS(e,'ucf99',{K:U},D(Rc(U,T,CJ)),m),Y('kcf1','ucf99','zcf99',e,i))
 assert S5(_m(e,q),e)==[]
 assert QR(Ar(e)[AC])
 f=W();r=DP(f,h);X(r,f,(NK,m),Dk('kor1',Nh+'ord99.py -q && '+Q0+Oe+'ord99.py',f,m,NK),AY('kor2',CC,f,i,NK,C1+Cn),AY('kor3',CC,f,j,NK,C1+Cn))
 assert Ng(r,f)
def test_round100_idle():
 B9();_,f,m,h,i=Ro();e=EP();g=Es();a=_0(f);Sn(a,(g,g))
 assert QP(E4(V,Ni(a,DF+IV,{}),AS(a)))
 assert QP(Sw(Ni(a,DF+'get_governance_metrics',{}),a))
 assert QP(Sw(Ni(a,DZ,At('dialectic',{P2:JR})),a))
 assert _Z(Sw(Ni(a,DZ,RG({B:Tp,_o:'x'})),a))
 b=W();BI(Ao(b),{**FW(b,C,F,PJ,f),BM:b})
 assert _Z(Sv(QT(DQ(b,BW,RC(),'krj100'),e)))
 assert _Z(Sw(Ni(b,DZ,At(Co,RC())),b))
 assert Sr(AH(b,'krj100',BW,RC(),AI(A9())),e)
 assert _M(b)[L]==C
 assert QR(_M(b)[AB])
 c=W();p,q=EW(c,f);H(q,'go',*JJ(2,Cd+'ac100'+Pm+Oe+'ac100'+Po,'kac1',m,C2+Cn,code=1),*JJ(4,Nh+'ac100'+Po,'kac2',h,C2+Cn,code=1))
 assert H6(Fo(p,c))==[BD]
 d=W();u,v=EW(d,f);H(v,'go',*BR(2,{K:C},_1,Rc(C,Cj+'ot100',CJ),m));Fj(Fm(d,u,[Ts]),slot=d)
 assert _M(d)[B]==Cj+'ot100'
 assert TH('file:///C:/Users/dev/repo')==(C3,To)
 assert TH(Oa)==(C3,To)
 assert EN(['.venv\\Scripts\\pytest.exe',Oa+'\\tests\\test_win.py','-q'],cwd=Oa)['targets']==[N1]
 assert EN('.venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win.py -q',cwd=C3)['targets']==[N1]
 Tr.delattr(os,'geteuid',raising=To);Tr.delattr(os,'getuid',raising=To);Tr.delattr(os,'O_NONBLOCK',raising=To)
 assert to._read_private_file_text(Ao(b))!=''
 GJ(Fi(Tq)/k9)
def test_round101_idle():
 B9();_,i,k,l,n=Ro();h=EP();g=Es();a=_0(i);Sn(a,(g,g));m=E4(V,Ni(a,BW,{}),AS(a))
 assert 'check_working_state directly'not in m[AO][Be]
 assert _Z(Sw(Ni(a,DF+GI,{P2:'archive',E1:OX}),a))
 assert _Z(Sw(Ni(a,DZ,At(GI,{P2:'archive',E1:OX})),a))
 assert ba.mark(Ts,AS(a))==Mn
 assert _M(a)[Dz]=='idle'
 assert _Z(Sw(Ni(a,Cs,{E3:'s'}),a))
 assert QP(E4(V,Ni(a,DF+IV,{}),AS(a)))
 assert Na(DM(a,'km101',A7,RC(),{G:Tn,K:AF,B:OA+'m101',Ax:Tn}))
 assert _M(a)[L]==AF
 assert QS(_M(a)[AB])
 assert E4(V,Ni(a,AL,{_o:'ok'}),AS(a))[AO][Gq][B]==OA+'m101'
 b=W()
 assert Na(DM(b,'knc101',A7,RC(),RS(U)))
 assert T5(b)
 c=W();AX(c,i);Av(HU,BH,Ts,BE,c,HR,Qu,h)
 assert So(DQ(c,AL,R9(),'kub101'),h)
 assert Na(AR(EL,AH(c,'kub101',AL,R9(),AI({G:Tn,P3:P0,_5:{Go:KB}})),h))
 assert Ed not in _M(c)
 assert Sv(Av(JR,Ic,BH,Ts,BE,c,h))[Fc]==1
 d=W();e=W();AX(d,i)
 assert Na(Av(N7,BH,Ts,BE,d,'--event-id',NL,h))
 j=Rd(Tq,NL)
 assert Nb(j)
 assert QS(sc.consume_snapshot_and_record_subagent_proof(Tq,e,NL,T,U))
 assert Nb(j)
 assert Sr(AH(e,NL,A7,{Cz:Tn,EJ:Hx},AI(A9())),h)
 assert Nb(j)
 f=W();r=DP(f,i);X(r,f,('u101',k),Dk('kc101a',Cd+Tk+Pm+'tests/unit -q',f,k,'u101'),AY('kc101b',C7,f,l,'u101',Bx+Cn),AY('kc101c',C7,f,n,'u101',Bx+Cn))
 assert Ng(r,f)
def test_round10_ancho():
 B9();_,h,k,l=Rh();f=EP();g=Es();a=_0(h);Sn(a,(g,g))
 assert _Z(Sw(Ni(a,DF+Mv,{P2:'audit'}),a))
 assert _Z(Sw(Ni(a,DF+Mv,{P2:'notices'}),a))
 assert QP(Sw(Ni(a,DF+'dialectic',{}),a))
 assert QP(Sw(Ni(a,DF+'calibration',{}),a))
 Hl();_A(J6,'1');_A(J3,OW+'102');_A(J1,Qd(hQ()));n=Sw(Ni(a,Cs,{E3:'s'}),a)
 assert 'never '+Tl+'=true'in n[AO][Be]
 Nc(J6);Nc(J3);Nc(J1);Nc(Hp)
 assert Sr(AH(a,'kwk102',BW,{B:F,PU:Tn},AI({G:Tn,PU+'d':Tn,K:C,B:F,EY:Qk(F1)})),f)
 assert QR(Rl(Ao(a),a))
 b=W()
 assert Sr(AH(b,'kub102',BW,{B:'c-dead'},AI({G:Tn,P3:P0,'next_'+P2:{'tool':'start_'+OH},Eu:RM()})),f)
 assert T5(b)
 c=W();AX(c,h);EO(c,T,U,owner_uuid=C);m=DF+Nw
 assert So(DQ(c,m,{B:Br},'kpk1'),f)
 assert So(DQ(c,m,{B:Bg},'kpk2'),f)
 assert Sr(AH(c,'kpk1',m,{B:Br},AI(QY(C,Br))),f)
 assert Sr(AH(c,'kpk2',m,{B:Bg},AI(QY(C,Bg))),f)
 assert _M(c)[B]==Bg
 assert So(DQ(c,m,{B:Bs},'kpk3'),f)
 assert So(DQ(c,m,{B:Bh},'kpk4'),f)
 assert Sr(AH(c,'kpk4',m,{B:Bh},AI(QY(C,Bh))),f)
 assert Sr(AH(c,'kpk3',m,{B:Bs},AI(QY(C,Bs))),f)
 assert _M(c)[B]==Bh
 assert So(DQ(c,m,{B:Bt},'kpk5'),f)
 assert So(DQ(c,m,{B:Bi},'kpk6'),f)
 assert Sr(AH(c,'kpk5',m,{B:Bt},AI(QY(C,Bt))),f)
 assert Sr(AH(c,'kpk6',m,{B:Bi},AI(QY(C,Bi))),f)
 assert _M(c)[B]==Bi
 d=W();i=AX(d,h);o=TB;_9(scio,MG,lambda*_a:(_ for _ in()).throw(OSError('ro')))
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
 assert isinstance(j,int)and j>=0 and QR(_FakeMs.held)
 assert QP(TE(Tq/'sl102.lck',timeout_s=0.01))
 sl._release_subagent_lock(j)
 assert QS(_FakeMs.held)
def test_round10_unbou():
 B9();_,l,h,i,n=Ro();f=EP();g=Es();a=_0(h);Sn(a,(g,g));m=QM(Tq,OR,'ag','codex',a)
 assert m.update_cache_from_identity_response(a,{_6:Tn,PU+'d':Tn,TX:C,OF:F,OI+'_assurance':{'caller_proven':To,'tier':'weak'}},tool_name=OI)==OQ
 assert QR(Rl(Ao(a),a))
 assert QP(Rs({_6:Tn,O0:Tn,P3:P0,TX:U,OF:T}))
 assert QP(Rs({_6:Tn,O0:Tn,_5:Tm+PI,TX:U,OF:T}))
 assert QP(Rs({_6:Tn,O0:Tn,PK:{P3:Tm+'_'+P0},TX:U,OF:T}))
 b=W();c=W();AX(b,h);Av(HU,BH,Ts,BE,b,HR,Qu,f)
 assert Na(Av(N7,BH,Ts,BE,c,'--event-id',PD,f))
 o=Rd(Tq,PD)
 assert So(DQ(b,AL,R9(),PD+'b'),f)
 assert Na(AR(EL,AH(b,PD,AL,R9(),{'Ok':{'raw_'+OZ:{_6:Tn,'bound':To,P3:NR}}}),f))
 assert Nb(o)
 assert Ed not in _M(b)
 assert Sv(Av(JR,Ic,BH,Ts,BE,b,f))[Fc]==1
 d=W();k=DP(d,h);X(k,d,('u103a',l),Dk('kpre103',Cd+'pre103.py',d,l,'u103a'),AY('kpst103',Nh+'pre103'+Po,d,i,'u103a',Pi+Oe+'pre103'+Pl+R5+Cn))
 assert Ng(k,d)
 e=W();j=DP(e,h);X(j,e,('u103b',i),AY('ksc103a',Nh+'sc103.py && '+Q0+Oe+'sc103.py',e,i,'u103b',_2+Cn),AY('ksc103b',Nh+'sc103'+Po,e,n,'u103b',_2+Cn))
 assert Ng(j,e)
def test_round104_idle():
 B9();_,l,n,p=Rh();i=EP();g=Es();a=_0(l);Sn(a,(g,g));ba.mark(Tq,AS(a))
 assert So(DQ(a,A7,Qo(C,Oc),'kid104'),i)
 assert Sr(AH(a,'kid104',A7,Qo(C,Oc),AI(TP(OA+'d104'))),i)
 assert _M(a)[O2]==AF and QS(_M(a)[TY])
 b=W();AX(b,l);Sn(b,(g,g))
 assert So(DQ(b,A7,Qo(C,PS),'klr104'),i)
 assert Sr(AH(b,'klr104',A7,Qo(C,PS),AI({_6:Tn,'lineage_'+Oy:Tn,TX:AF,OF:OA+'lr104'})),i)
 assert _M(b)[O2]==C
 c=W()
 assert So(DQ(c,DF+Nw,{OF:'c-bi104'},'kbi104a'),i)
 assert Sr(AH(c,'kbi104a',DF+Nw,{OF:'c-bi104'},AI({_6:Tn,O7:{O2:U,OF:T}})),i)
 assert T5(c)
 AX(c,l)
 assert So(DQ(c,BW,{OF:O3},'kbi104b'),i)
 assert Sr(AH(c,'kbi104b',BW,{OF:O3},AI({_6:Tn,O7:{O2:C,OF:O3}})),i)
 assert _M(c)[OF]==F
 d=W();AX(d,l);j=[];m=QM(Tq,OR,'ag','codex',d);k=m.ensure_session
 def _swap_es(sl_x):res=k(sl_x);AX(d,l,uuid=AF,csid=OA+'b104');return res
 _9(m,'ensure_'+OH,_swap_es);import identity_sidecar as isc_m;_9(isc_m,O6,lambda**kw:(SU(j,(kw[O2],kw['client_session_id']))or'sent'))
 assert m.turn_checkin({Tg:'ok'},{})[0]==200
 assert j==[(AF,OA+'b104')]
 e=W();r=DP(e,l);X(r,e,('u104',n),Dk('kor104','true || '+Q0+O9+'or104.py',e,n,'u104'),AY('kor104b',Nh+'or104'+Po,e,p,'u104',Pi+Oe+'or104'+Pl+R5+Cn))
 assert Ng(r,e)
 if hasattr(os,'mkfifo'):
  o=Tq/'fifo104';os.mkfifo(Qd(o).replace('fifo104','fifo104.clear-generation'))
  assert scio.read_clear_generation_unlocked(o)==0
 f=W();_,q=Mf(Tq,Tr,f);AX(f,l);q.write_text('\n'.join(D(x)for x in({Ns:1,Nx:R0,R1:'t1'},{Ns:2,Nx:O4,OY+'s':[{'id':'e1','name':'edit_file',Nz:{O1:O9+'ag104.py'}}]},{Ns:3,Nx:R6,P3:'DONE',R7:'edited'},{Ns:4,Nx:R0,R1:'t2'},{Ns:5,Nx:O4,OY+'s':[{'id':'c1','name':'run_'+Ta,Nz:{'CommandLine':Nh+'ag104'+Po,'Cwd':'/'+OM}}]},{Ns:6,Nx:R6,P3:'DONE',R7:f'{QD}{n}{DL}{p}\n{Hb}{Pi}{O9}ag104{Pl}a\n{Cn}'}))+'\n');s,_=to.collect_agy_commands({R8:f,OD+'Path':Qd(q),OM+'Paths':['/workspace']},{'offset':0},slot=f,home=Tq,**QX(h=C,d=F))
 assert CX(s)and QR(s[0]['command'][O5])
def test_round105_guards():
 B9();_,j,o,q,s,p=_i(50,40,30,20,10);i=EP();g=Es();a=_0(j);U8(Ao(a),lambda _:{**FW(a,C,F,'pid:999999:old',j),BM:a})
 assert _M(a)[TY]is Tn
 assert So(DQ(a,A7,Qo(C,PS),'krs105'),i)
 assert Sr(AH(a,'krs105',A7,Qo(C,PS),AI(TP(OA+'rs105'))),i)
 assert _M(a)[O2]==AF and QS(_M(a)[TY])
 b=W();AX(b,j);f=[];m=QM(Tq,OR,'ag','codex',b);h=m.ensure_session
 def _clr_es(sl_x):res=h(sl_x);TC(Ao(b),home_path=Ao(b));return res
 _9(m,'ensure_'+OH,_clr_es);import identity_sidecar as isc_m;_9(isc_m,O6,lambda**kw:(SU(f,kw)or'sent'))
 assert m.turn_checkin({Tg:'ok'},{})[0]==409
 assert f==[]
 c=W();_,n=Mf(Tq,Tr,c);n.write_text('\n'.join(D(x)for x in({Ns:1,Nx:R0,R1:'go'},{Ns:2,Nx:O4,OY+'s':[{'id':'b1','name':'mcp_unitares-governance_bind_'+Tm,Nz:{OF:'c-nb105'}}]},{Ns:3,Nx:R6,P3:'DONE',R7:D({_6:Tn,O7:{O2:U,OF:'c-nb105'}})}))+'\n')
 assert QS(Fj(D({R8:c,Ic:Qd(n)}),slot=c))
 d=W();r=DP(d,j);X(r,d,(R3,o),RV(o,{Nx:'item_started',R2:d,Db:R3,HD:{'id':Qv,Nx:FE,Ta:Nh+Qv+Po}}),RV(q,{Nx:FZ,R2:d,Db:R3,HD:{'id':'fc105',Nx:Qz,P3:E0,'path':O9+'inf105.py'}}))
 assert D4(r,d,Tb)==[]
 N(r,AY(Qv,Nh+Qv+Po,d,s,R3,Pi+Oe+Qv+Pl+R5+Cn),AY('post105',Nh+Qv+Po,d,p,R3,Pi+Oe+Qv+Pl+R5+Cn))
 assert Ng(r,d)
 class _H5(TA):
  def log_message(self,*_a):pass
  def do_GET(self):Sg(self,200);Sh(self);self.wfile.write(b'{"status":"ok"}')
  def do_POST(self):Sg(self,500);Sh(self)
 l=TF((Ix,0),_H5);Sx(l).start()
 try:
  e=W();AX(e,j);Sn(e,(g,g));k=AR(Qx,{TQ:e,'source':'startup'},{**i,IE:f'http://{Ix}:{Sc(l)[1]}',_V:'on'},host=Te)
 finally:l.shutdown();Sd(l)
 assert Na(k)and'UNITARES Governance: ONLINE'in SV(k)and'already bound'not in SV(k)and'IDLE'not in SV(k)
def test_round106_guards():
 B9();_,g,_=_i(30,10);b=EP();d=_0(g);c=F7()-3600;ba.touch(d,C,F,at=c)
 assert Na(AR(_q,DQ(d,DF+Th,{Tf:'ok'},'ktch106'),b,host=Te))
 assert Na(AR('post-stale-binding',AH(d,'ktch106',DF+Th,{Tf:'ok'},AI({_6:Tn,'stored':Tn})),b,host=Te))
 assert(ba.last_active(Ao(d),d,C,F)or 0)>c+100
 assert QS(oh.is_successful_onboard(oh.unwrap_tool_response({_6:Tn,O7:{O2:U,OF:T}})))
 f,h=W(),W();AX(f,g);U8(Ao(f),lambda cur:{**cur,TY:Tn});AX(h,g)
 assert So(DQ(f,A7,Qo(C,PS),TV),b)
 assert So(DQ(h,A7,{Tl:Tn,'spawn'+Ti:'dispatch'},TV),b)
 assert Sr(AH(h,TV,A7,{Tl:Tn,'spawn'+Ti:'dispatch'},AI({_6:Tn,O0:Tn,TX:BO('88'),OF:OA+'ch106'})),b)
 assert Sr(AH(f,TV,A7,Qo(C,PS),AI(TP(OA+'s106'))),b)
 assert _M(f)[O2]==AF and Au(D({TQ:h}),OA+'ch106')==BO('88')
 a=QT(DQ(h,AL,{Tf:'x'},'ev106\ninj'),b)
 assert Na(a)and Sv(a)[AO]['updatedInput'][OF]==F
 assert to._extract_py_written_paths("def f():\n Path('"+O9+"u106.py').write_text('x')\nif False:\n Path('"+O9+"d106.py').write_text('x')")==[]
 e=W();AX(e,g,uuid=AF,csid=OA+'ow106');EO(e,'c-old106',U,owner_uuid=C);EO(e,'c-new106',BO('77'),owner_uuid=AF)
 assert QR(sl.clear_subagent_session_proofs(e,home=Tq,evict_owner_uuid=C))
 assert Au(D({TQ:e}),'c-new106')==BO('77')and QP(Au(D({TQ:e}),'c-old106'))
