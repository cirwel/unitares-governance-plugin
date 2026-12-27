'Cross-harness verified test outcome extraction and red-step suppression.';from __future__ import annotations;import itertools;import http.server;import json;import os;import subprocess;import sys;import threading;import time;from pathlib import Path;import pytest;ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));import test_outcomes as to;z='32cf1877-8670-465e-bae5-9357c1a96f14';C='c9e0ec04-30e8-42cf-b771-362e159bab5e';F='agent-c9e0ec04-30e';import governance_call_inject as gci;import stale_binding as sb;import stop_hook_event as she;import _session_cache_io as scio;import _session_lookup as sl;import _slot_from_stdin as sfs;import agy_pre_invocation as api;import binding_activity as ba;import onboard_helper as oh;import session_cache as sc;import identity_sidecar as isc_m;FC=time;IS=sl._extract_slot;from _session_lookup import _slot_filename;from datetime import datetime,timedelta,timezone;B='client_session_id';S='/workspace';K='agent_uuid';Kp,BY,BZ,AC,AW,B5,Af,Ba,AB,BH,_j,Dy,D6,Et,B4,Ad,_q,CS,Dz,Ck,D7,DY,_d,Ho,EF,HF,EY,Eu,F9,EZ,DF,DH,D8,Ea,Ag,EC,DR,Cl,EH,GA,AO,DX,GW,FD,Co,DD,Do,_o,AZ,Eb,BE,Ae,_U,BB,BM,_h,Bd,E0,FE,Hp,FA,AK,GX,FF,Dp,E1,E2,GB,G5,FG,Ax,FH,EI,IO,Da,IU,FI,EJ,BD,AF,FX,Ev,JV,FY,GY,GC,HH,BU,Hq,Hr,FJ,GZ,Ga,IV,GD,FZ,Fa,Ec,FK,Fb,HI,Ew,IW,BL,Gb,EK,Fu,Hs,Ht,Db,DI,GE,HJ,Hu,IX,Hv,Ex,Fv,GF,Dl,E3,GG,EL,Gc,_f,_l,A5,Cm,AA,Cy,_v,Hw,Ak,Fw,Hx,JW,Ey,Ez,HK,Cz,FL,HC,DS,FM,HL,Gd,HM,IY,JX,AV,IZ,IP,Ed,Hy,Ee,Fc,Ia,Ge,Hz,Gf,I0,Ib,Ic,Id,Ie,Dc,IQ,Fd,HN,HO,I1,JY,HP,Gg,If,JZ,Ja,Gh,FN,DT='-1111-4222-8333-444444444444`schema_version`start_session`foreign_tainted`resolved_after_s`%Y-%m-%dT%H:%M:%SZ`session_id`step_index`prior_process`--workspace`test_passed`UNITARES_OPERATOR_TOKEN`bind_session`conversationId`onboard_origin`run_command`pre-governance-call`post-identity`prior_process_reason`tool_input`tool_response`tool_use_id`tool_name`ambiguous_output`skip_disabled`lineage_state`identity_assurance`bound_identity`structuredContent`mcp_unitares-governance_`mcp__unitares-governance__`unitares-governance`harness_backstop`server_rejected`content`decision`PLANNER_RESPONSE`identity_status`explicit`MAX_GAP_BIND_SCAN_BYTES`hookSpecificOutput`arguments`retryable_failure`--host`identity`sync_state`cache_bound_at`response_text`targets`.system_generated`--slot`toolCall`status`permissionDecision`host_session_id`resumed`overwrite`completed`CommandExecution`UNITARES_HOOK_HOST_PID`bound_at`session`prefix_verify_next_block`scan_incomplete`detail`agent_id`session_123`_explicitly_unproven`caller_proven`utf-8`is_new`_step_bound_at`antigravity`parent_agent_id`USER_INPUT`session_cache.py`continuity_token`spawn_reason`test_failed`22222222-2222-4222-8222-222222222222`command`session.123`_state_lock`slot_collision`ambiguous_compound`disabled_skip_until_offset`_recompute_prefix_shas_for_rewinds`offset`2026-12-25T12:00:01+00:00`2026-12-25T12:00:00+00:00`thread_id`/workspace/repo-a`credentials_withheld`check_working_state`rebind_refused`item_completed`session+123`user_input`output.txt`outcome_type`rejected_host_proc`UNITARES_TEST_OUTCOMES`UNITARES_OPERATOR_TOKEN_FILE`result`aggregated_output`allow`SYSTEM_MESSAGE`cursor_prefix_sha256`UNITARES_SECRETS_ENV`turn_id`created`_non_binding`rejected_binding`session_resolution_source`2026-12-25T11:59:00+00:00`orchestrated_resume`response`scope_keys`review.demo`resume`summary`op-token`post-checkin`completed_at`none`emit`tool`slot`sent`bound`deny`failed`name`--json`subagent`./scripts/dev/test-cache.sh --quick`call_id`RUNNING`_positive_mint`force_new`exit_code`kwargs`scripts`GENERIC`resume_failed`cold_gap_scan`agent-current`rejected_coincidental`_superseded_by_in_turn_eviction`text`GAP_SCAN_CHUNK_BYTES`session_1`last_checkin_ts`completed_at_ms`claude`edit_count`_PREFIX_BLOCK_BYTES`UNITARES_OUTCOME_UNIX_SOCKET`/usr/bin:/bin:/usr/local/bin`transcriptPath`requested_csid`explicit_client_session_id`milestone`file:///workspace`ANTIGRAVITY_APP_DATA_DIR`kind`pao`device`tool_calls`compaction`item_started`_server_proven_identity`refused`sessions`XDG_CONFIG_HOME`observed_injected_csid`file:///workspace/repo`UNITARES_OUTCOME_TOKEN`steps`clear'.split('`');Ig,HQ,Gi,I2,I3,HR,Jb,EM,HS,Jc,Fe,FO,Ef,Eg,I4,GH,Kq,Ih,Ii,Jd,Je,Jf,HT,Ji,Jj,HD,HU,TMO,HV,Jk,Jl,Jm,Gj,Ij,Ik,Il,Kr,I5,I6,Im,Jn,Jo,In,Io,Jp,Kj,Jq,Kk,HW,HX,HY,Eh,Gk,Ks,I7,Fx,I8,Jr,BT,Ei,Cp,ED,B6,G6,HZ,Js,Fg,Gm,Gn,Fh,Jt,Ku,I9,Ip,JR,FP,F0,F1,Ju,Go,Ha,MS,Kv,Gp,MT,Iq,IA,Gq,Ir,Jv,Jw,Ma,Is,It,Iu,Iv,MU,Kw,Kl,Km,Kx,GI,Jx,Jy,Jz,K0,K1,K2,Dr,K3,Ky,Iw,F2,MV,Kz,L0,Ix,Nh,O8,O9,OA,OB,OC,OD,OE,OF,OG,OH,OI,OJ,OK,OL,OM,ON,OP,OQ,OR,OS,OT,OU,OV,OW,OX,OY,OZ,Ob,Oc,Od,Pi,Pj,Pk,Pl,Pm,Pn,Po,Pp,Pq,Pr,Pt,Pu,Pv,Pw,Px,Py,Pz,Q0,Q1,Q2,Q3,Q4,Q5,Q6,Q7,Q8,Q9,QA,QB,QC,QD,QE='call_1`monotonic`secrets.env`review_demo`review+demo`--file-path`artifactDirectoryPath`DONE`Content-Length`2026-12-20T00:00:00Z`inode`error`verdict`proceed`payload`--merge`t-dis-bind`mcp_tool_call`agent-foreign`secret-bind-csid-54`binding_incarnation`_trusted_transcript`|evicted`secret-raw-csid-53`explicit_sent_csid`item`bump-edit`uncertain_timeout`permanent_failure`excluded_turn_ids`cursor_block_shas`_lineage_rejected`--stamp`sidecar_r68`rejected_at`r70-cdx-amb`use_tool`stepless`/bin/zsh`suppress_reason`agent-sibling-b`agent-new-owner`renumbered`agent-sb-b`workspacePaths`raw_governance`partial_failed`turn-1`server`pytest`.codex`tier`start`t-proof`records`isError`session.1`call_mcp_tool`post_failed`apply_patch`q.jsonl`r.jsonl`agy`s.jsonl`off`{"session_id":"session-1"}`set`event_msg`timestamp`Success.`team_1`t.jsonl`cwd`csid-clr80`get`HOME`PATH`weak`agent_message`reason`output`u.jsonl`turn 2`work`sample_1`archived`passed`updatedInput`checkins.log`CommandLine`ITIMER_REAL`agent-b-new`agy-app`phantom`mig.123`turn_fp`agent-f`t-rot`uaz`uaA`cf-a`agent`rebind_seq`created_at`next_state`agent-sw-b`ServerName`error_code`hooks`uncertain_http_5xx`outcome-tracker-withheld.jsonl`read_bound`my_slot`team_2_84`authorization_safe_urlopen`http://127.0.0.1:8767`127.0.0.1`pytest tests/test_`agent-c9e0ec04-30e-`tests/test_`agent-` passed in 0.`UNITARES_`transcript`-2222-4333-8444-555555555555`client_session_id`disabled`session`identity`1 failed in 0.`skip_untrusted_remote_server`./scripts/dev/test-cache.sh`workspace`rollout.jsonl`advance_clear_generation_unl`refused_weak_assurance`http://localhost:8767`narrow-`foreign`<SYSTEM_MESSAGE>`--client-session-id`agent:/thread-`target-ag`tool_call`governance`harness_outcome_`dispatch`HIGH content=Task id "`FAILED `--client-secret`PYTEST_ADDOPTS`.py::test_`.py && pytest ` --quick -- `.py -q`payment_declined`def test_x(): assert `--junitxml=`--something-unrecognized `--rootdir=tests`cd "$TMPDIR/demo" && `UV_ENV_FILE=/tmp/x.env `Stop hook blocked terminatio`UV_WORKING_DIR=/tmp/x `. You can find the full`cp seed.py `/workspace/`cd /tm*/demo && `path=/tmp/evil`tests/`_session_` failed in 0.`auth.py`cirwel-legacy-tok`include_clear_counters`scratch/`cd /tmp && `pytest`Created At: `failure'.split('`');QF,Og,Oh,Oj,Ol,Om,On,Oo,Op,Os,Ot,Ou,Ov,Ow,Ox,Oy,Oz,P0,P1,P2,P3,P4,P6,P9,PA,PB,PC,PD,PF,PG,PH,PI,PJ,PK,PL,PM,PN,PO,PP,PQ,PR,PS,PT,PU,PV,PW,PX,PY,PZ,Pa,Pb,Pc,Pd,Pe,Pf,T6,Tm,TS,TV,TW,TX,TY,TZ,Ta,Tb,Tc,Te,Tf,Tg,Th,Ti,Tj,Tk,Tl,L6,LT,K9,LW,Lb,Lc,Dd,JA,KD,JB,KE,Lm,MW,Lq,Lr,Ls,KI,KJ,KK,Lt,Lv,Mb,KM,KN,JC,KO,Lx,Ly,Lz,Kn,IG,M3,M4,M5,Mc,M9,MA,MB,MC,MD,Md,ME,JE,MF,KS,Me,KT,KV,MH,JF,Gy,E5,G3,Ml,Be,Bf,Bl,Bm,Bn,Bu,By,Bz,C3,C4,C6,C8,CA,CD,CF,CG,CK,CL,CM,_1,_6,_C,_K,_N,_W,Mm,Mp,Mq,Ms,Mu,Mv,Mw,Mx,My,Mz,N2,N8,N9,NA,NB,NC,ND,NF,NG,NH,NI,NJ,NK,NL,NM,NN,NO='-c /tmp/pytest.ini`.venv/bin/`.jsonl`python3 -m `[test-cache] `uv run `--collect-only`SYSTEM_MESSAGE>` passed in 0.`secret_test.py` output in a file at file://`OUTPUT_PREFIX_OVERFLOW__`python3`search_shared_memory`list_tools`rejected`77777777`unbound`ORCHESTRATED`action`status`/tmp/demo`export `agent-`/dev/null`waiting for `/project`kck103`/tmp/test_scratch.py`store_finding`metadata`_resolve_miss`pid:999999:other`state_summary`started_at_ms`refused`turn_seq`batch_id`demo.py -q # expect`cfg-fallback-tok`legacy-stale-tok`explicit`2026-12-2`resume`other-`onboard`OPERATOR_TOKEN=`e2e-op-token`1 failed`/var/folders/ab/cd/T/`truncated`ledger_error`cws-wh`takeover`source`Completed At: `session` secret_test.py `same-ev106`same98`agent_uuid`prior_process`/scripts/dev/`command`skip_nothing_new`--rootdir=/tmp`claude`summary`response_text`store_finding`_reason`server`new101`force_new`_inspect_current_turn_agy_onboards_internal`_disabled_sidecar_lock`simulated lock timeout`pending_codex_id_calls`collect_agy_commands`late-started-under-a`http://127.0.0.1:9`leg+53`last_step`post-stop`owner.dot`dialectic_reviewer`comp_1`auto_injects_csid`agy_cold_gap_scan`IDENTITY_REQUIRED`unitares`analysis`red_step`test_outcomes.py`pre-mint-gap-cmd`t-mc-cur`e6600001`csid-ch2`application/json`ToolName`call-pre-bind-ms`surface_context`op-secret-token`tp3`brain`conv-untr-named`ambiguous_shell`seen_bound_uuid`alpha.1`conv-untr-bare`conv-ws-forged`known_turn_ids`dis-inflight-1`response_item`turn-a`task_started`Content-Type`_snapshot_agy_clear_guard`slot_demo82`{"ts":1}`codex:s1:u1`edit_file`write_to_file`sender`skip_stale_binding`withheld`budget_exhausted`https://gov.example.com`permissionDecisionReason`myslot86`updated`task_one_93`.unitares`wrote_test`--server-url`thr-fb-86`C:/Users/dev/repo`amb_slot_93`--uuid`mcp__other-server__sync_state`unstamped pre-upgrade binding`.config`s-conf-86`thr-fb-94`bash`proof_origin`bound ok`k10`success`last_assistant_message`thr-coll-91`--raw-host-session-id`message`sup_slot88`/v1/harness/outcome`X-Unitares-Operator`trajectory_required`cirwel`knowledge`read_only`thr-tp-86`--host`--slot`same`hook_event_name`retry`m-b`query`bad85`uav87`uwb89`k11`urp90`ucp97`ucu99`uor99`sh101`induced`_is_new`abc#123'.split('`');NP,NQ,NU,Cc,Nd,Nl,Nm,Ns,Nx,Nz,O0,O1,O2,O3,O4,O5,O6,Qu,Qv,Qy,Qz,R0,R1,R2,R3,R6,R7,R8,BF,BN,Bk,Bp,C5,CI,Ce,Cf,Gw,Hc,Hn,IF,IR,Iz,J7,JU,KF,KL,KR,Lh,Lp,M8,MX,MZ,Mo,N3,NE,NV,NX,NY,NZ,No,Np,Nq,Nr,Ny,Of,Oi,Ok,P5,P8,QM,QP,QR,Qd,Qe,Qs,Qw,RB,SQ,QQ,QX,Tn,To,Tp,Tq,Ts,Tt,Tu,Tv,Tw,Tx,Ty,Tz,U2,U3,U5,UB,UC,UD,UE,UF,UG,UH,UI,UJ,UK,UL,UM,UN,UO,UP,UQ,UR,US,UT,UU,UV='alpha_1`self-ag`self_95`test-cache.sh --quick`bbbbbbbb-`codex:r`csid-sub-`step_index`type`args`is_new`Path`uuid`c-rot104`PLANNER_RESPONSE`prior_test_edit`submit_checkin`a.py`inf105`ok.py`FileChange`USER_INPUT`user_input`thread_id`u105`GENERIC`content`conversationId`ok`0`t1`x`1`go`id`a`b` `s`c1`{}`p`on`t2`hi`ts`uK`kc8`PWD`res`-lc`uaB`uaC`kf9`kfF`rot`kc7`uaD`uaE` -- `uai`c-S`tm.8`t-c1`env `csid`live`path`auto`u101`tm_8`pinned`comp.1`ensure_`eviction_seq`expired-slot`over256-slot`_post_json_any`2`jsonrpc`2.0`method`params`tools/call`ug`a6`ab`ksl9`/mcp`c-old`c-dis`s-rej`pop_1`idl82`kro86`urd86`uds92`usr92`uct95`usm98`ucf99`ac100`u103a`u103b`session_key`peer-agent`a.py 2>$OUT`_read_range`_scope_keys`sample_123`csid-inh81`TargetFile`csid-uco80`_post_json`--event-id`sk9.py; true'.split('`');AM=EZ+'start_session';An=EZ+'sync_state';EG=EZ+'identity';IT=EZ+'bind_session';B7=EZ+'use_tool';DG=EZ+'check_working_state';A7=DF+'start_session';AL=DF+'sync_state';BW=DF+'identity';Cx=DF+'bind_session';DZ=DF+'use_tool';G='success';V='codex';L='uuid';E='type';Ff=lambda home=None,**k:to.resolve_operator_token(_TMP if home is None else home,**k);D9=time.monotonic;EX=json.loads;chmod=os.chmod;EN=to.extract_command_metadata;Fy=she._extract_onboard_response_from_generic;Kt=subprocess.run;Gl=to._extract_codex_tool_response_text;Au=sl.lookup_subagent_session_proof;EO=sl.record_subagent_session_proof;_z=f'{z}-a0';A2=f'{z}-a2';AN=f'{z}-a3';B3=f'{z}-a4';Dq=f'{z}-a5';_TMP=_MP=_ST=None;BV={EC:EK};Dm=lambda:P(C,EH);Cq=lambda:W('a1');IB=lambda a:EN(a,cwd=S,require_cwd_for_scope=True);Oe=Q4+'test_';Oq=Q4+'integration';P7=Pp+'.py';Pg=','+Q9+'=';A=True;M=False;I=None;TQ=Tm+'_id';Sf=isinstance;TI=range;TJ=TimeoutError;BC,G9,HG,Jg,Jh,MY,Dx,Hb,Gr,JS,OO,Oa,Ph,Ps,Or,PE,T9,TR,TT,TU,Td,Ek,H9,DL,Ne,R4,R5='Command exited with code 0.\n\nCommand output:\n`[test-cache] MISS\n1 passed in 0.1s\n`2 passed in 0.1s\n`1 passed in 0.10s\n`1 passed in 0.01s\n`3 passed in 0.1s\n`\n`Command exited with code 1.\n\nCommand output:\n`\nTool is running as a background task with task id: `<SYSTEM_MESSAGE>\n[Message] timestamp=`The tool\'s output was trunca`C:\\Users\\dev\\repo`\n1 failed in 0.1s\n`= 140 passed in 9.80s =====\n`* Begin Patch\n*** Add File: `1 error in 0.1s\n` passed in 0.1s\n`1 passed in 0.1s\n` - AssertionError\n`MISS — running pytest\n`10s ===\n`\n*** End Patch`" finished with result:\n`\nCompleted At: `ed in 0.1s\n`x\n`a\n'.split('`')
@pytest.fixture(autouse=A)
def _fx(tmp_path,monkeypatch):global J,Tr,x;J=tmp_path;Tr=monkeypatch;x=str(tmp_path);monkeypatch.setenv(Ew,J7)
Ds=lambda c,b,**k:ID(server_url=OR,agent_name='ag',model_type=V,workspace=J,slot=c,post_json=(b if callable(b)else(lambda*a:(b if Sf(b,dict)and BL in b else{BL:b}))),**k);from identity_sidecar import ForeignSlotProofError,IdentitySidecar;HE=lambda a,**k:IdentitySidecar(workspace=J,server_url=OR,agent_name='ag',model_type=V,default_slot=a,**k);Fz=sl.extract_subagent_mint_proof;L1=she._recover_agy_identity_with_status;GJ=to._prune_stale_cursor_files;Gs=to._cursor_state_lock_path;Hd=to._parse_token_from_env_text;IC=sl._subagent_proof_ledger_path;GK=to._disabled_marker_path;Iy=she.record_agy_pretool_injection;D=json.dumps;Fi=to._analysis_dir;FQ=os.replace;K4=OU+Dx+Px+'n: fix lint\n</'+Oo;Fj=lambda a,workspace=I,slot=z,**k:she.recover_agy_identity_from_transcript(a,workspace=(J if workspace is I else workspace),slot=slot,**k);hv=to.CURSOR_RETENTION_S;K5=to._is_provable_pre_send_connect_error;Ej=time.time;hy=BC+'4'+Op+'10s\n';J0=sl._subagent_lock_path;Gt=she.load_agy_pretool_injections;E4=gci._decide;K6=she._open_agy_pretool_lock_fd;K7=sb.canonical_inner_tool_name;L2='ERROR collecting '+O9+'a.py\n'+PE;j=os.stat;L3=Nh+Cf+Pm+Oe+'b.py';hJ=os.environ;L4=OL+Pn+'-m smoke';L5=Nh+'user'+Pl+'login[first] -q';K8=EZ+Ow;L7=Og+Nh+'real_uri'+Po;hP=os.close;hQ=os.getpid;L8=Nh+'a.py '+Oe+Gw+Po;FR=she._RECOVER_COMMITTED;hT=os.O_CREAT;Cs=DF+PG;L9=Nh+'user.py -k login -q';LA='__'+OC+Ou+Dx;ID=oh.run_onboard;LB=to._extract_valid_agy_binding_response;PYO=QC+' -o python_files=test_good.py';h0=os.O_RDWR;LC=EZ+Ox;h3=she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S;h4=she._AGY_PRETOOL_INJECT_PINNED_TTL_S;LD=she._compute_agy_turn_fp_from_lines;LE=sl._has_matching_agy_pending_notice;LF=to._prune_stale_resolution_ledgers;J1=OC+P1+'_OWNER_PID';LG='===== 9'+OB+'44s =====\n';J2=sl.colliding_slot_owner_for_hook;Gu=lambda a,b=I:(sl.load_usable_session_for_hook(J,a)if b is I else sl.load_usable_session_for_hook(a,b));GL=she._agy_turn_mint_marker_path;LH='Hello from 0664 '+OD+'.';LI='=== 1'+OB+Td;LJ='=== '+OJ+Td;pob=she._parse_onboard_json_lines;J3=OC+'CLIENT_SESSION_ID';LK='stable'+Q5+'id_'+Oy;J4=she._agy_pretool_inject_path;LL=PT+'5T12:00:02+00:00';J5='_read_agy_'+OD+'_tail';iF=to.time;LM=to._file_prefix_tail_sha256;LN='extract_command_'+PH;LO=OG+'_scan_incomplete';LP=to._save_resolution_ledger;iO=to.COOPERATIVE_DEADLINE_S;LQ=api.handle_pre_invocation;LR='_slot_bound_'+OD;LS=Nh+Qu;LU=OH+'-session_1.json';LV=PU+'_rejected'+Ti;KA=sl.load_session_for_hook;LX=OC+'SECRETS_FILE';LY='classify_test_'+Ta;J6=OC+P1;LZ=she.normalize_stop_hook;JT=to._HelperBudgetTimeout;La=PT+'0T00:00:10Z';Ld=OD+Oh+'.new';Le=OD+Oh+'.rot';J8=OG+'_tail_sha256';Gv=OC+'CHECKIN_LOG';KB=OH+PI;jr=to.RESOLUTION_WINDOW_S;KC=to._csid_sha;Lf='2'+OB+'10s\n';Lg=C5+OB+'20s\n';J9=OJ+'10s\n';IE=OC+'SERVER_URL';Li=C5+OB+'05s\n';Lj=Oy+'_cross_role';Lk=OG+'_file_size';Ll=C5+OB+'2s\n';Ln=OA+'earlier-csid';KG=OC+'CHECKINS';Lo=OW+'r46';KH=OD+Oh;Lu=OA+'outer-csid';KP=PV+'ag';Lw=OA+'unverified';GM=OD+'_path';M0=OW+C5;M1='/'+OM+'/repo';M2='turn_'+OD;KQ=Tj+'_inferred';JD=time.perf_counter;k9=to.CURSOR_DIRNAME;M6=sb.flatten_kwargs;M7=OS+'out-tok';KU=timezone.utc;Ft=datetime.now;Fk=sys.executable;He=http.server;G0=OO+'ted due to being too long'+Pz+Ot;Hf=OO+'ted'+Pz+Ot;F3='**'+Or;DE=C5+OB+'1s\n';MG=OP+'ocked';Cn=OJ+'1s\n';raises=pytest.raises;G1=lambda*a,**b:BF;IH=lambda*a,**b:GW;bds=lambda*a,**b:M;El=lambda:Ft(KU).replace(microsecond=0);BO=lambda a:f'{a*4}-1111-4222-8333-{a*6}'if len(a)==2 else f'{a*8}-{a*4}-4{a*3}-8{a*3}-{a*12}'
def Gx(e=I,f=I,home=A,token=GG,pid=M,g=I):
 for k in(IW,Ht,LX,Gh,OC+'OUTCOME_TOKEN_FILE',Ge):f.delenv(k,raising=M)
 e=J if e is I else e;f=Tr if f is I else f
 if home:f.setenv(FP,str(e))
 if token is not I:f.setenv(Dy,token)
 if pid:f.setenv(Hp,str(hQ()))
 if g is not I:f.setenv(Ew,g)
A3=lambda a,b:(a-timedelta(0,b)).strftime(B5);_i=lambda*b:(lambda e:(e,*(A3(e,a)for a in b)))(El());GN=lambda e,f,slot=z:Mf(e,f,slot);Bc=lambda e,slot=z,state=I,bound=M,read_bound=I,**a:to.collect_agy_commands(e,{}if state is I else state,slot=slot,**(a|({Iw:read_bound}if read_bound is not I else{})|({'target_agent_uuid':C,'target_client_session_id':F}if bound else{})));Ct=lambda e,slot=z,state=I,bound=M,home=I,read_bound=I,**a:to.collect_codex_commands(e if Sf(e,str)else D(e),{}if state is I else state,slot=slot,**(a|({'home':home}if home is not I else{})|({Iw:read_bound}if read_bound is not I else{})|({'target_agent_uuid':C,'target_client_session_id':F}if bound else{})));Fl=lambda home,slot=z:home/Bn/_slot_filename(slot);G7=lambda e:EX(Az(e));II=lambda e,f:A8(e,D(f));P=lambda e=I,reason=I,**a:{Cz:A,**({IO:e}if e is not I else{}),**({EJ:reason}if reason is not I else{}),**a};JG=lambda host,e,cwd,tool=I,inp=I,**extra:(lambda d:E4(host,d,D(d)))({Af:e,I9:str(J if inp is I and Sf(cwd,str)else cwd),_d:(cwd if inp is I and Sf(cwd,str)else tool),Ck:(tool if inp is I and Sf(cwd,str)else inp),**extra});D0=lambda slot,a=C,b=F,**extra:{L:a,B:b,Cm:slot,BY:2,**extra};AP=BC+DE;B9=lambda e=I,f=I,**a:(Gx(J if e is I else e,Tr if f is I else f,**a),(Tr if f is I else f).chdir(J if e is I else e))[0];KW=lambda home=I:AG(Fi(J if home is I else home));W=lambda a=I,b=itertools.count():f'{z}-z{next(b)}'if a is I else f'{z}-{a}';FS=lambda e,f:{Ba:e,E:Fu,Ag:f};Em=lambda workspace,slot=I,a='ag',b=V,c=V,e=Dd,post_json=I,**d:(ID(server_url=c if Sf(c,str)and c.startswith('http')else e,agent_name=slot or'ag',model_type=a,workspace=J,slot=workspace,host_harness=b,post_json=e if callable(e)else post_json,**d)if Sf(workspace,str)else ID(server_url=e,agent_name=a,model_type=b,workspace=workspace,slot=slot,host_harness=c,post_json=post_json,**d));BJ=lambda e:{E:AV,AV:D(e)if Sf(e,(dict,list))else e};G2=to.SCHEMA_VERSION;MI=sb.evict_if_stale;Dt=sb.current_host_process_anchor;KX=she._agy_governance_call_sent_csid;GO=to._codex_governance_call_sent_csid;G4=lambda b,a,server_hint=I,**k:to._codex_driver_onboard_call_meta(b,a,server_hint=server_hint,**k);AT=lambda a,tool_hint='',allow_empty_csid=M,**k:to._parse_valid_binding_json_lines(a,tool_hint=tool_hint,allow_empty_csid=bool(allow_empty_csid),**k);Gz=sl.load_authoritative_session_for_hook;BP=lambda e=I:(J if e is I else e)/Bn;KY=lambda e,*a,env=I,cwd=I,inp=I,check=M:subprocess.run([str(ROOT/Dr/e),*a],env=env,cwd=I if cwd is I else str(cwd),input=inp,text=A,capture_output=A,timeout=15,check=check);EP=lambda**a:{**Ah(),Lp:str(J),**a};AR=lambda h,a,cwd=I,env=I,host=V,b=A:(KY(h,FD,host,env=cwd,cwd=J,inp=D(a)if Sf(a,dict)else a,check=b)if Sf(cwd,dict)else KY(h,FD,host,env=(EP()if env is I else env),cwd=(J if cwd is I else cwd),inp=D(a)if Sf(a,dict)else a,check=b));Bb=lambda a,c=I,e=I,h=V,b=A:(AR(_q,a,c,e,h,b),AR(CS,a,c,e,h,b))[1];AH=lambda e,c,d,a,b,**f:{Af:e,DY:c,_d:d,Ck:a,D7:b,**f};AE=lambda text,fallback_csid='',**a:pob(text,fallback_csid=fallback_csid,**a);B8=lambda e,**a:she._inspect_current_turn_agy_onboards_internal(e,**a)
def AD(slot,call_id,tool=DD,csid=F,**c):
 if Iv not in c and KD not in c and call_id:
  e=hJ.get(Ie,'');a=Path(e)/IG/slot/Eb/'logs'/KH if e else I
  if a is not I and a.is_file():
   b=a.read_bytes().splitlines();j=LD(b,truncated_at_start=M,transcript_path=str(a))
   if j:c[Iv]=j
   for g in reversed(b):
    try:
     f=EX(g)
    except Exception:continue
    if Sf(f,dict)and f.get(E)==DR and Sf(f.get(Ba),int):
     d=f.get(HN)or[]
     if any((Sf(tc,dict)and(tc.get(Ce)==call_id or tc.get('toolUseId')==call_id)for tc in d)):c[KD]=f[Ba];break
 return Iy(slot,call_id=call_id,tool=tool,csid=csid,**c)
A1=lambda call_id,command,thread_id=z,timestamp=I,turn_id=I,status=E0,code=0,output=DE:Kb(call_id,command,turn_id,status,code,output,thread_id,timestamp);_T=lambda e,f=I:gci._decide_agy(e,D(e)if f is I else f);EQ=lambda e,f=I:gci._agy_effective_binding(e,D(e)if f is I else f);FB=lambda e,workspace,slot=I:L1(e,workspace=J,slot=workspace)if slot is I else L1(e,workspace=workspace,slot=slot);Du=lambda a:{Jv:a};DJ=lambda e,f:{Ba:e,E:Da,Ec:f};BA=lambda e,f:{Ba:e,E:Da,Ag:f};_B=lambda a,e,b=I:{Ak:a,Nz:e}if b is I else{Ce:b,Ak:a,Nz:e};Cu=lambda e,*a:{Ba:e,E:DR,HN:list(a)};BS=lambda e,a,f,b=I:Cu(e,_B(a,f,b));A4=lambda e,a,b=I:Cu(e,_B(Ad,Du(a),b));_P=lambda e,f,g=I,status=EM,kind=FM:{Ba:e,E:kind,_U:status,Ag:D(f)if Sf(f,(dict,list))else f,**({Gc:g}if g is not I else{})};IJ=lambda ts,a=DE,end_ts=I,code=0:f'{QD}{ts}{DL}{ts if end_ts is I else end_ts}\n\nCommand exited with code {code}.\n\nCommand output:\n{a}';Cv=lambda e,ts,a=DE,f=I,end_ts=I,code=0,status=EM,kind=FM:_P(e,IJ(ts,a,end_ts,code),f,status,kind);_J=lambda a,e,b=I,tc=I:{Et:a,Jb:str(e),**({Jp:[str(c)for c in b]if Sf(b,list)else b}if b is not I else{}),**({Ae:tc}if tc is not I else{})};H0=lambda e,a:{Af:e,GM:str(a)};_m=lambda e,a:D(H0(e,a));Fm=lambda a,e,b=I,tc=I:D(_J(a,e,b,tc));En=lambda agent_uuid=C,csid=F,a=M:{G:A,K:agent_uuid,B:csid,Ax:a};_n=lambda reason='no_such_agent':{HP:A,Ly:{LV:LK},Go:reason};DK=lambda e,cwd=I:{E:OH+'_meta',I4:{Ce:e,**({I9:str(cwd)}if cwd is not I else{})}};BG=lambda e,ts=I:{E:Gm,I4:e,**({Gn:ts}if ts is not I else{})};_e=lambda turn_id=I,ts=I:BG({E:ME,**({Db:turn_id}if turn_id is not I else{})},ts);KZ=lambda ts,e:{E:MD,Gn:ts,I4:e};Hg=lambda thread_id,turn_id,e,kind=FZ:{E:kind,FJ:thread_id,Db:turn_id,HD:e};JH=lambda tool,e,f,status=E0,a=DH,b='McpToolCall':{E:b,HW:a,A5:tool,DX:e,_U:status,BL:{Ag:[{E:AV,AV:D(f)}]}if Sf(f,dict)and Ag not in f and(F9 not in f)else f};Ka=lambda thread_id,turn_id,tool,e,f,ts=I,kind=FZ,status=E0,a=DH,b='McpToolCall':BG(Hg(thread_id,turn_id,JH(tool,e,f,status,a,b),kind),ts)
def H1(e,slot,host,home,posts=I,agent_uuid=C,client_session_id=F,server_url=L0,**a):
 if posts is not I and JF not in a:a[JF]=lambda a,d,b:(posts.append(b),A)[1]
 f=e if Sf(e,str)else D(e);return to.run(f,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**a)
def N(e,*b):
 AG(e.parent)
 with e.open(Cf,encoding=FG)as a:
  for f in b:a.write(D(f)+Dx)
 chmod(e,384)
JI=lambda home,a=ON:home/HY/Gg/'2026'/'12'/'25'/a
@pytest.fixture
def codex_transcript(tmp_path):f=JI(tmp_path);N(f,DK(z),_e());return f
Kb=lambda call_id,command,turn_id=I,status=E0,code=0,output='',thread_id=z,timestamp=I:{E:Gm,I4:{E:FZ,FJ:thread_id,HD:{Ce:call_id,E:FE,_U:status,FX:command,I9:S,FL:code,Gb:output},**({Db:turn_id}if turn_id is not I else{})},**({Gn:timestamp}if timestamp is not I else{})};Mf=lambda e,f,slot=z:(AG((e/Is/IG/slot/Eb/'logs'/KH).parent),f.setenv(Ie,str(e/Is)),(e/Is/IG/slot,e/Is/IG/slot/Eb/'logs'/KH))[2]
def F4(home,slot=z,bound_at=I,uuid=C,csid=F,extra=I):
 if Sf(bound_at,dict):extra=bound_at;bound_at=I
 elif Sf(uuid,dict):extra=uuid;uuid=C
 a=BP(home)/_slot_filename(slot);AG(a.parent);b=D0(slot,uuid,csid)
 if bound_at is not I:b[FA]=bound_at
 if extra:b.update(extra)
 A8(a,D(b));chmod(a,384);scio.cache_authority_path(a).unlink(missing_ok=A);return a
FT=lambda e,f,slot=z,bound_at=I,extra=I,uuid=C,csid=F,**a:(F4(e,slot,I if Sf(bound_at,dict)else bound_at,uuid,csid,bound_at if Sf(bound_at,dict)else extra,**a),GN(e,f,slot))[1];ER=lambda e,slot=z,a=ON,bound_at=I,extra=I,**b:(F4(e,slot,I if Sf(bound_at,dict)else bound_at,extra=bound_at if Sf(bound_at,dict)else extra,**b),JI(e,a))[1];JJ=lambda e,a,b,ts,c=DE,**d:(A4(e,a,b),Cv(e+1,ts,c,**d));O=lambda a:f'{Nh}{a}.py -q';AG=lambda e:(e.mkdir(parents=A,exist_ok=A),e)[1];BK=lambda e,a,f,b,g,j=I,**c:(BS(e,a,f,b),_P(e+1,g,j,**c));FU=lambda e,turn_id=I,cwd=S,ts=I:(DK(e,cwd),_e(turn_id,ts));BI=lambda e,f:(II(e,f),chmod(e,384))[0];DA=lambda posts:[a[Dp][AZ]for a in posts];H2=lambda e:[a[FX][AZ]for a in e]
def _g(e,slot,host,home=I,f=AA,**a):
 if Sf(home,str):f=home;home=J
 g=[];assert H1(e,slot,host,J if home is I else home,g,**a)==f;return g
DB=lambda a,e:_J(a,e,[S]);De=lambda a,e:Fm(a,e,[S]);Av=lambda*a,env=I,check=M:subprocess.run([Fk,str(ROOT/DS/IU),*(a[:-1]if env is I and a and Sf(a[-1],dict)else a)],env=(a[-1]if env is I and a and Sf(a[-1],dict)else env),text=A,capture_output=A,timeout=10,check=check);Ac=lambda b,e,a,f,call_id=I:_J(b,e,tc=_B(a,f,call_id));Kc=lambda a,slot,home=I,state=I,**b:Ct(str(a),slot,state,home=(J if home is I else home),**b);Fn=lambda a,slot,home=I,e=AA,**b:_g(H0(slot,a),slot,V,J if home is I else home,e,**b);Fo=lambda e,slot,home=I,f=AA,**a:_g(DB(slot,e),slot,B6,J if home is I else home,f,**a);MJ=lambda e,slot=z,state=I,**a:Bc(DB(slot,e),slot,state,**a);Ap=lambda a,slot,home=I,**b:H1(H0(slot,a),slot,V,J if home is I else home,**b);ES=lambda e,slot,home=I,**a:H1(DB(slot,e),slot,B6,J if home is I else home,**a);Mg=lambda a,e,b,slot=I:FB(_J(a,e,[b]),b,a if slot is I else slot);Mh=lambda ts,b,tool,e,a=DH:KZ(ts,{E:Ih,Ey:b,HW:a,A5:tool,DX:e});MK=lambda ts,a,e:KZ(ts,{E:'mcp_'+OY+'_output',Ey:a,Ha:D(e)if Sf(e,(dict,list))else e});Az=lambda e:e.read_text(encoding=FG);A8=lambda e,a:e.write_text(a,encoding=FG);Eo=lambda e,f=I:(Tr.setenv(FP,str(e))if f is I else e.setenv(FP,str(f)));Ai=lambda home,slot,host=I:to.cursor_path(J,home,slot)if host is I else to.cursor_path(home,slot,host);E6=she._RECOVER_NONE;Df=she._RECOVER_INCONCLUSIVE;U='bbbbbbbb'+OE;T=OA+'bbbbbbbb-222'
def JK(e):f=to._parse_entry_timestamp(e);assert f is not I;return f
Ay=lambda e,a:(A8(e,a),chmod(e,384))[0];Aq=lambda a,e,b=S:_J(a,e,[b]);Hh=lambda b,c,e,a:{AB:A,Dz:Ea,HJ:f'{b}:{c}',HI:e,Ik:a};CJ={Eh:'strong',G5:A};DU={G:A,A5:IV,Cl:P0,PK:{_U:'⚪ '+P0},'next_'+P2:{A5:BZ,'note':'No active agent owns this '+OF+'.'}};Ah=lambda home=I,**extra:{F0:hJ.get(F0,Hz),FP:str(J if home is I else home),**extra};Z=lambda agent_uuid=C,csid=F:En(agent_uuid,csid,A);BX=lambda a:[f'{O9}{a}.py'];F5=lambda*a:[BX(b)for b in a];ML=lambda b,e,a,f,call_id=I:_T(Ac(b,e,a,f,call_id));Kd=lambda call_id,turn_id,command,thread_id=z,timestamp=I,**a:A1(call_id,command,thread_id,timestamp,turn_id,**a);Y=lambda call_id,turn_id,a,thread_id=z,timestamp=I,output=DE,**b:Kd(call_id,turn_id,O(a),thread_id,timestamp,output=output,**b);_E=lambda e,a,b,ts,c=DE,**d:JJ(e,O(a),b,ts,c,**d);IK=lambda e,f:e.setenv(Ew,f);JL=lambda e:{E:MD,I4:e};B2=lambda call_id,a,e=I,ts=I:(KZ(ts,{E:'function_call',Ey:call_id,Ak:a,DX:e if Sf(e,str)else D({}if e is I else e)})if ts is not I else JL({E:'function_call',Ey:call_id,Ak:a,DX:e if Sf(e,str)else D({}if e is I else e)}));B1=lambda call_id,a,ts=I:(KZ(ts,{E:'function_call_output',Ey:call_id,Ha:a if Sf(a,str)else D(a)})if ts is not I else JL({E:'function_call_output',Ey:call_id,Ha:a if Sf(a,str)else D(a)}));FV=lambda command,home,cwd=I,output=DE,exit_code=BN,slot=KT,now=I,**a:to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**(a|({I9:cwd}if cwd is not I else{})|({'now':now}if now is not I else{})));A0=lambda e,current=I,inherited=M,slot=z,refusal_steps=(),**a:she.resolve_agy_turn_candidates(e,slot=slot,current=current,inherited=inherited,refusal_steps=refusal_steps,**a);_X=lambda e,f,a,g,j=I,**b:BK(e,AM,f,a,g,j,**b);AU=lambda e,f,a,g,j=I,**b:BK(e,An,f,a,g,j,**b);D1=lambda e,f,a,g,j=I,**b:BK(e,IT,f,a,g,j,**b);BR=lambda e,f,a,g,j=I,**b:BK(e,EG,f,a,g,j,**b);v=lambda a=I,b=itertools.count(1):f'e9{next(b):06x}{Kp}'if a is I else f'{a}{Kp}';Al=lambda text,a=AV,ts=I:BG({E:Ju,a:text},ts);m=lambda e=F:{B:e};Ab=lambda e:{BM:e};At=lambda e,f=I:{_d:e,DX:{}if f is I else f};AJ=lambda agent_uuid=C,csid=I:{G:A,Cy:A,K:agent_uuid,**({B:csid}if csid is not I else{})};Dv=lambda e,f:{Ba:e,E:DR,Ag:f};Dg=lambda*a:{E:DR,HN:list(a)};Dh=lambda e,status=EM:{E:FM,_U:status,Ag:D(e)if Sf(e,(dict,list))else e};H3=lambda e,f,tool,g,j,ts=I,**a:Ka(e,f,tool,g,j,ts,**a);Dw=lambda e,tool,f='',a=C,b=F,g=M,**c:to._apply_slot_binding_event(e,tool=tool,prior_seen_uuid=f,target_agent_uuid=a,target_client_session_id=b,prior_tainted=g,**c);X=lambda e,f,g,*a,cwd=S,ts=I:N(e,*(FU(f,g[0],cwd,g[1])if Sf(g,tuple)else FU(f,g,cwd,ts)),*a);H=lambda e,f,g=I,*a:N(e,DJ(f if Sf(f,int)else 1,g if Sf(f,int)else f),*(a if Sf(f,int)else((g,*a)if g is not I else a)));FW=lambda slot,b,c,e,a=I:D0(slot,b,c,prior_process=A,prior_process_reason=Ea,rejected_binding=f'{b}:{c}',rejected_host_proc=e,**({Ik:a}if a is not I else{}));Di=lambda a,cwd:{Jv:a,'Cwd':cwd};GP=lambda b=C,c=F,a=CJ:{G:A,K:b,B:c,EY:a};B0=lambda e,a=M:{HC:D(e)if a else e};MM=lambda e,slot,home,posts=I,sender=I,agent_uuid=C,client_session_id=F,**a:H1(e,slot,V,home,posts,agent_uuid,client_session_id,**(a|({JF:sender}if sender is not I else{})));JM=lambda e,slot,home,posts=I,sender=I,agent_uuid=C,client_session_id=F,**a:H1(e,slot,B6,home,posts,agent_uuid,client_session_id,**(a|({JF:sender}if sender is not I else{})));Fp=lambda a,b,code=0,e=DE,cwd=S,status=E0:{Ce:a,E:FE,_U:status,FX:b,I9:cwd,FL:code,Gb:e};GQ=lambda e,f,g,j,a,kind=FZ:{E:kind,FJ:e,Db:f,PL:g,Hy:j,HD:a};AI=lambda e:{Ag:[BJ(e)]};Ep=lambda a,e:{F9:a,Ag:[BJ(e)]};DQ=lambda e,tool,inp,u=I:({Af:e,_d:tool,Ck:inp}if u is I else{Af:e,DY:u,_d:tool,Ck:inp});Aj=lambda e,slot=z,state=I,read_bound=I,**a:MJ(e,slot,state,bound=A,**(a|({Iw:read_bound}if read_bound is not I else{})))
def As(a,slot,home=I,state=I,read_bound=I,**b):
 if Sf(home,dict):read_bound=state;state=home;home=J
 elif Sf(home,int):read_bound=home;home=J
 if read_bound is not I:b[Iw]=read_bound
 return Kc(a,slot,home,state,bound=A,**b)
D2=lambda a,c,b,e:a.setattr(c,b,e);IL=lambda a,b,e:a.setenv(b,e);DV=lambda a,b=I:(Tr.delenv(a,raising=M)if b is I else a.delenv(b,raising=M))
def F6(e):assert _T(e)[EC]==EK
def E7(e):f=_T(e);assert f[EC]==_v;return f
def Mi(b,e,a,f,call_id=I):assert ML(b,e,a,f,call_id)[EC]==EK
def MN(b,e,a,f,call_id=I):g=ML(b,e,a,f,call_id);assert g[EC]==_v;return g
def IM(host,e,cwd,tool,inp,**extra):f=JG(host,e,cwd,tool,inp,**extra);assert f is not I;assert f[AO][BB]==_v;return f
def Aw(posts,*b):assert DA(posts)==F5(*b)
def BQ(e,*a):assert H2(e)==F5(*a)
def ET(a,slot,home,*b,**c):
 if Sf(home,str):b=(home,*b);home=J
 e=Fn(a,slot,home,**c);Aw(e,*b);return e
def Fq(e,slot,home,*a,**b):
 if Sf(home,str):a=(home,*a);home=J
 f=Fo(e,slot,home,**b);Aw(f,*a);return f
def GR(a,slot,home=I,**b):e=[];assert Ap(a,slot,home,posts=e,**b)==Tb;assert e==[]
def Ke(e,slot,home=I,**a):f=[];assert ES(e,slot,home,posts=f,**a)==Tb;assert f==[]
Ar=lambda home,slot=I:G7(Ai(home,V)if slot is I else Ai(home,slot,V));Mj=lambda home,slot=I:G7(Ai(home,B6)if slot is I else Ai(home,slot,B6));EU=lambda home,slot=z:G7(Fl(home,slot));MO=lambda e:e is not I and e[AO][BB]==_v;E8=lambda host,e:E4(host,e,D(e))
def Am(e,a,slot,f=I):assert (FB(e,a)==slot if f is I else FB(e,a,slot)==f)
def Hi(a,e,b,f,slot=I):assert Mg(a,e,b,slot)==f
def Dn(a,e,kind=...,reason=...,targets=...,passed=...,f=...):
 assert a[_l]==e
 if kind is not...:assert a[Dc]==kind
 if reason is not...:assert a[Im]==reason
 if targets is not...:assert a[AZ]==targets
 if passed is not...:assert a[IA]==passed
 if f is not...:assert a[Hw]==f
JN=lambda a,e,f,call_id=I:MN(a,e,AM,f,call_id);MP=lambda a,e,f,call_id=I:Mi(a,e,AM,f,call_id)
def H4(a,slot,home=I,state=I,**c):e,b=As(a,slot,J if home is I else home,state,**c);assert e==[];assert b[AC]is A;return b
def Hj(e,slot=z,state=I,**b):f,a=Aj(e,slot,state,**b);assert f==[];assert a[AC]is A;return a
AX=lambda home=I,slot=I,bound_at=I,**a:(F4(J,home,slot,extra=Ab(home),**a)if Sf(home,str)else F4(J if home is I else home,z if slot is I else slot,bound_at,extra=Ab(z if slot is I else slot),**a))
def DC(*a,env=I):b=Av(*a,env=env);assert b.returncode==0;return b
Mk=lambda e=I,f=I:Gx(e,f,pid=A);Fr=lambda e=I,f=I:B9(e,f,pid=A);A9=lambda:Z(U,T);Eq=lambda e,f,g,j,ts=I,**a:H3(e,f,BZ,g,j,ts,**a);Ko=lambda e,f,g,j,ts=I,**a:H3(e,f,DD,g,j,ts,**a);GS=lambda e,f,g,j,ts=I,**a:H3(e,f,Co,g,j,ts,**a);H5=lambda e,f,g,j,ts=I,**a:H3(e,f,D6,g,j,ts,**a);E9=lambda a,e,f,call_id=I:Ac(a,e,AM,f,call_id);Fs=lambda a,e,f,call_id=I:Ac(a,e,An,f,call_id);MQ=lambda a,e,f,call_id=I:Ac(a,e,IT,f,call_id);q=lambda*a,**k:GN(J,Tr,*a,**k);p=lambda*a,**k:FT(J,Tr,*a,**k);EA=lambda*a,**k:Gx(J,Tr,*a,**k);D3=lambda*a,**k:Mk(J,Tr,*a,**k);Aa=lambda*a,**k:D2(Tr,*a,**k);MR=lambda*a,**k:IK(Tr,*a,**k);Dj=lambda*a,**k:IL(Tr,*a,**k);_R=lambda*a,**k:F4(J,*a,**k);_Q=lambda*a,**k:ER(J,*a,**k);Cr=lambda*a,**k:JI(J,*a,**k);i=lambda*a,**k:EU(J,*a,**k);Ao=lambda*a,**k:Fl(J,*a,**k);_y=lambda a,*b,**k:FV(a,J,*b,**k);D4=lambda a,b,*c,**k:Fn(a,b,J,*c,**k);_S=lambda a,b,*c,**k:MM(a,b,J,*c,**k);A6=lambda a,b,*c,**k:JM(a,b,J,*c,**k);EE=lambda a:timedelta(0,a);H6=lambda a:[d[Fb]for d in a];AS=lambda a:D({Af:a});Cw=lambda a:D({Et:a});Kf=sfs.raw_vendor_session_id_from_payload;H7=Dx.join;Kg=sfs.host_session_id_from_payload;F7=FC.time;H8=sfs.slot_from_payload;lX=to.READ_BOUND_BYTES;AQ=she;Kh='The following is a '+OU+' not actually sent by the user.\n\n';JO=' priority=MESSAGE_PRIORITY_'+Od;Ki=' priority='+Od;DM=lambda f,c,d,a,b,*e,**k:Bb(AH(f,c,d,a,AI(b)),*e,**k);DW=lambda b,c,*a,**k:H6(D4(b,c,*a,**k));GV=lambda*a,**k:JG(V,*a,**k);Er=lambda e,*a,**k:_S(e,z,*a,**k);GT=lambda*a,host=V,u=C,c=F,home=I,**k:to.advance_and_classify(*a,host=host,home=(J if home is I else home),agent_uuid=u,client_session_id=c,**k);AY=lambda a,c,b=z,ts=I,u=I,d=Cn:A1(a,c,b,ts,u,Hw,1,d);Dk=lambda a,c,b=z,ts=I,u=I,d=DE:A1(a,c,b,ts,u,E0,0,d);HA=lambda a,u,d,b=z,ts=I,c=Cn:Y(a,u,d,b,ts,code=1,status=Hw,output=c);DN=lambda e,c,b,d,a=I,**k:e.process_tool_response(name=c,slot=b,raw=d,arguments=a,**k);DO=lambda:MR(HZ);G8=lambda:MR(J7);EV=lambda a=2097152:Aa(AQ,'_AGY_TRANSCRIPT_TAIL_BYTES',a);Hk=lambda a=1<<26:Aa(to,GA,a);F8=lambda f:Aa(to,JV,f);GU=lambda a=GG:Dj(Dy,a);Hl=lambda:Dj(Hp,str(hQ()));D5=lambda a=C:P(a,Hx);Es=lambda:Ej()-108000;EW=lambda a=z,ts=I,**k:p(a,ts,Ab(a),**k);DP=lambda b,a=I,ts=I,**k:_Q(b,f'{b}.jsonl'if a is I or(Sf(a,str)and not a.endswith(Oh))else a,(a if Sf(a,str)and not a.endswith(Oh)else ts),Ab(b),**k);HB=lambda c,a,j:EX(Av(JR,Ic,BH,str(c),BE,a,env=j).stdout);EB=lambda a,inp=I,cwd=I,env=I,**k:Kt(a,input=inp,text=A,capture_output=A,cwd=cwd,env=env,**k);JP=str(ROOT/DS/'run_test_outcomes.py');IN=PM+'_failed_response';JQ=PM+'_malformed_'+OI;Hm=PW+'_failed';Bg=O8+'d2';Bh=O8+'d4';Bi=O8+'d6';Bj="cat <<'EOF'\nPath('"+O9+"cat95.py').write_text('x')\nEOF";Bo=QC+Hc+Pu+Hc+O9+'rd86'+Po;Bq=OA+'ch95-rot';Br=O8+'d1';Bs=O8+'d3';Bt=O8+'d5';Bv=Q5+'cache_io.py';Bw=Pi+O9+TW+Pl+R5;Bx=Pi+O9+Tk+Pl+R5;C0=Pi+O9+'new97'+Pl+R5;C1=Pi+O9+'ord99'+Pl+R5;C2=Pi+O9+'ac100'+Pl+R5;C7=Nh+Tk+Po;C9=Nh+'rep90'+Po;CB=Nh+'new97'+Po;CC=Nh+'ord99'+Po;CE=Nh+'wb89'+Po;CH=OZ+'_call_inject.py';CN=QC+' tests';CO=O8+'drv89';CP=O8+'rot92';CQ=O8+'drv95';CR=O8+'rot98';_2=Pi+O9+'sc103'+Pl+R5;_5=P0+Ti;_7='invalid_host'+Q5+Ce;_8=PM+'_readonly_lookup';_F=O8+'w90';_V=OC+'AUTO_ONBOARD';Mn='marked_'+TY;Mr='2'+OB+'05s\n';Mt='skip_no_'+OD;N0=OA+'disp-idle94';N1=O9+'win.py';N4=OS+'launch-86';N5=OA+'rebound-89';N6=OA+'long-rot90';N7='snapshot-'+OH;NR='rebind_'+PM;NS=OA+PV+'89';NT=OA+'sc90-err';NW=Pi+O9;Na=lambda a:a.returncode==0;Nb=lambda a:a.exists();Nc=lambda k:Tr.delenv(k,raising=M);CT=Nh+Qu;CU=Nh+Cf+Po;CW=QC+Hc;CZ=OC+PX;Cd=Q0+O9;Ch=Ov+' -c "from pathlib import Path';Ci=P9+Gw;Cj=P9+'r';_9=lambda*a,**k:Tr.setattr(*a,**k);_A=lambda*a,**k:Tr.setenv(*a,**k);_Z=lambda a:a[AO][BB]==_v;Ni=lambda a,b,c:{Af:a,_d:b,Ck:c};Nj='/'+OM;Nk=OB+'2s\n';Nn=P9+Hn;Nw='bind_'+OH;O7='bound_'+OI;QG=lambda a,b,c,d,e,f,g,h:Em(a,b,c,d,e,f,host_session_id=g,raw_host_session_id=h);QH=lambda a,b:threading.Thread(target=a,daemon=b);QI=lambda a,b,c:_y(a,b,slot=c);QJ=lambda a,b,c:scio.replace_session_cache(a,b,home_path=c);QK=lambda a,b,c:AE(a,b,allow_bound_identity=c);QL=lambda a,b,c,d,e:Ap(a,b,posts=c,agent_uuid=d,client_session_id=e);QN=lambda a,b,c:Ap(a,b,posts=c);QO=lambda a,b:api.write_pending_notice(a,conversation_id=b);w=lambda a:a is I;t=lambda a:a is not I;Q=lambda a:a is A;QS=lambda a:a is M;QT=lambda*a,**k:AR(_q,*a,**k);QU=lambda*a,**k:AR(CS,*a,**k);QV=len;R=str;QW={Hn:'agent_name','e':TX,'O':'allow_empty_csid','D':DX,'r':'bind_ts','C':'capability_token',Cf:'client_'+TQ,'c':'deadline','z':'default_slot','v':'fallback_csid',Gw:'host_'+TQ,'k':'identity_changed','J':'ignore_pre_turn_binds','n':KD,'I':'legacy_identity_resume','u':'microsecond','q':'model_type','L':'raw_host_'+TQ,'y':Iw,'m':'refusal_cutoff_ts','l':'require_slot_bound',Bp:JF,'K':Tj+'_hint','o':Tj+'_url','f':'skip_watermark_only','h':'target_'+TX,'d':'target_client_'+TQ,'N':'tool_hint','A':_d,'E':Iv,'j':OM};y=lambda**d:{QW[k]:a for k,a in d.items()};QY=lambda a,b:{G:A,Cy:A,K:a,B:b};QZ=lambda a,b:{G:A,L:a,B:b,Ax:A};Qa=lambda a,b,c:{G:A,K:a,B:b,_h:A,EY:c};Qb=lambda a:{G:A,Cy:A,Eu:a};Qc=lambda a,b,c:{G:A,K:a,B:b,Cl:c};Qf=lambda a,b,c:{G:A,K:a,B:b,Cl:c,_h:M};Qg=lambda a:{B:a,Dl:A};Qh=lambda a,b:{G:A,K:a,B:b,_h:A};Qi=lambda a,b:{G:A,L:a,B:b};Qj=lambda a:{K:a,Dl:A};Qk=lambda a:{G5:M,Eh:a};Ql=lambda a,b,c:{G:A,K:a,B:b,Ax:A,HF:c};Qm=lambda a,b,c:{G:A,L:a,E1:b,B:c,Ax:A};Qn=lambda a,b,c,d,e:{Af:a,DY:b,_d:c,Ck:d,D7:e};Qo=lambda a,b:{Tl:A,IO:a,'spawn'+Ti:b};Qp=lambda a,b,c:{Ba:a,E:b,Ex:c};Qq=lambda a,b:{G:A,_h:A,K:a,B:b};Qr=lambda a:{G:A,K:a,Ga:A,B:I};Qt=lambda a,b:{B:a,E3:b};Qx=Tm+'-start';R9=lambda:{_o:KF};RA=lambda:{G:A,K:C,Ef:Eg};RC=lambda:{Cz:A};RD=lambda:{L:C,B:F,BY:2,Cm:z};RE=lambda:{Dl:A};RF=lambda a:{Do:a,B4:D8};RG=lambda a:{_d:DD,B:F,DX:a};RH=lambda:{G:A};RI=lambda:{G:A,K:C,B:F,Ef:Eg};RJ=lambda a,b,c,d:{L:a,B:b,Cm:c,BY:d};RK=lambda a,b:{L:C,B:F,AB:M,Cm:a,FA:b};RL=lambda:{E:Da,Ec:CI};RM=lambda:{L:U,B:T};RN=lambda:{G:A,Ef:Eg};RO=lambda:{A5:BZ,IO:C,EJ:EH};RP=lambda:{G:A,K:U,B:T,Ax:A,Ag:CM};RQ=lambda a,b,c:{Ba:a,E:b,Ag:c};RR=lambda a,b:{G:A,K:a,B:b};RS=lambda a:{G:A,K:a,Ax:A};RT=lambda a:{G:A,K:C,B:F,_h:A,Hu:Ib,EY:a};RU=lambda:{E3:Hn,B:T};RV=lambda a,b:{Nx:Gm,Gn:a,I4:b};RW=lambda:{A5:BZ};RX=lambda:{_o:Bp};RY=lambda a:{G:A,Ax:M,_h:A,K:C,Eu:a};RZ=lambda:{A5:D6};Ra=lambda a,b:{G:A,Cy:A,L:a,B:b};Rb=lambda a,b,c:{G:A,Ax:A,L:a,B:b,Ag:c};Rc=lambda a,b,c:{G:A,_h:A,K:a,B:b,EY:c};Rd=lambda a,b:sc._session_snapshot_path(a,b);Re=lambda a:chmod(a,384);Rf=lambda a,b:os.utime(a,b);Rg=lambda a,b:chmod(a,b);Rh=lambda:_i(30,20,10);Ri=lambda a,b:A0(a,b,A);Rj=lambda a:to._extract_shell_written_test_tokens(a,S);Rk=lambda a,b,c:Bb(a,b,c,V,M);Rl=lambda a,b:ba.is_idle(a,b,C,F);Rm=lambda:_i(60,45,30,15);Rn=lambda a,b,c:Av(DT,AK,BH,a,BE,b,c);Ro=lambda:_i(40,30,20,10);Rp=lambda a,b:_S(a,b,I,G1);Rq=lambda a,b:_g(a,b,B6);Rr=lambda:_i(60,45,30,15,5);Rs=lambda a:sl.extract_subagent_mint_proof(a);Rt=lambda a,b,c:_y(a,S,DE,BN,b,c);Ru=lambda a,b:to._edited_test_token(a,b);Rv=lambda a,b,c:to.post_harness_outcome_detailed(a,b,c);Rw=lambda a,b,c,d:_X(2,a,b,c,d);Rx=lambda a,b:Aa(to,a,b);Ry=lambda:_i(60,40,20,5);Rz=lambda:_i(60,45,30);S0=lambda a,b,c:_y(a,S,Cn,C5,b,c);S1=lambda a,b,c,d:DC(Fg,AK,BH,a,BE,b,Fw,c,d);S2=lambda a,b:_S(a,b,I,IH);S3=lambda a:BA(1,a);S4=lambda a:B0(a,A);S5=lambda a,b:_g(a,b,V,Tb);S6=lambda a:_B(AM,a);S7=lambda a:_Q(a,Cp);S8=lambda a,b,c:DC(DT,AK,BH,a,BE,b,c);S9=lambda a,b,c:_E(2,a,b,c);SA=lambda a,b:E4(Ee,a,b);SB=lambda a:pytest.approx(a);SC=lambda a,b:_B(An,a,b);SD=lambda a:to.resolve_operator_token_with_source(a);SE=lambda a,b:p(a,I,b);SF=lambda a,b:Bc(a,b,I,A);SG=lambda a,b,c:_E(4,a,b,c);SH=lambda:Cr(Cp);SI=lambda a:_P(a,'',I,Ez);SJ=lambda:hJ.get(F0,Hz);SK=lambda:Cr(ED);SL=lambda a,b:Dw(a,BZ,b,C,F,A);SM=lambda a:Ai(a,V);SN=lambda a:A8(a,IR);SO=lambda:{G:M,Cy:M,GD:A,K:C};SP=lambda:D5(I);Nt=lambda a:a.stat().st_size;Nu=lambda a:a.refusal_steps;Nv=lambda a:a.candidates;SR=lambda a:a.parent;SS=lambda a:a.stat().st_ino;ST=lambda a,b:a.read_session(b);SU=lambda a,b:a.append(b);SV=lambda a:a.stdout;SW=lambda a:a.returncode;SX=lambda a:a.timestamp();SY=lambda a:a.stat().st_dev;SZ=lambda a:a.corrupt_or_gapped;Sa=lambda a:a.splitlines();Sb=lambda a,b:a.startswith(b);Sc=lambda a:a.server_address;Sd=lambda a:a.server_close();Se=lambda a:a.is_file();Sg=lambda a,b:a.send_response(b);Sh=lambda a:a.end_headers();Si=lambda a,b:a.endswith(b);Sj=lambda a:a.failed_attempts;Sk=lambda a:a.read_bytes();Sl=lambda a:not Nb(a);Sm=lambda a:AG(SR(a));Sn=lambda a,b:Rf(Ao(a),b);So=lambda a,b:Na(QT(a,b));Sp=lambda a,b:B8(_J(a,b));Sq=lambda a:w(AE(a));Sr=lambda a,b:Na(QU(a,b));Ss=lambda a:AE(D(a));St=lambda a:w(AT(a));Su=lambda a,b:w(Au(a,b));Sv=lambda a:EX(SV(a));Sw=lambda a,b:SA(a,AS(b));Sx=lambda a:QH(a.serve_forever,A);Sy=lambda a,b:os.open(R(a),b,384);Sz=lambda a,b,c,d:A0(Nv(a),b,M,c,d);T0=lambda a,b,c:{BY:G2,Fe:SS(a),Fd:b,BU:c};T1=lambda a:{E:AV,AV:D(a)};T2=lambda a,b:w(GV(a,Cs,b));T3=lambda a:Dg(_B(Ad,a));T4=lambda a,b,c:FB(_J(a,b),c);T5=lambda a:Sl(Ao(a));_c=lambda b,c,a:b.update_cache_from_identity_response(c,a);T7=lambda b,c,a:b.send_header(c,a);T8=lambda a:a.strftime(B5);TA=He.BaseHTTPRequestHandler;TB=scio.advance_clear_generation_unlocked;TC=scio.clear_session_cache;TD=to._consume_matching_dirty_tests;TE=sl._acquire_subagent_lock;TF=He.HTTPServer;TG=to._flock_exclusive_file;TH=to._normalize_host_cwd;CX=lambda a:QV(a)==1;Ca=lambda a:_T(a)[EC]==_v;Cg=lambda a:_T(a)==BV;Ng=lambda a,b:DW(a,b)==[BD];TK=lambda a:she._parse_onboard_json_lines_detailed(a)==(I,A);TL=lambda a,b:_S(a,b)==EF;TM=lambda a,b,c:_S(a,b,c)==AA;TN=lambda a,b:A6(a,b,I,IH)==BT;TO=lambda a,b,c:A6(a,b,c)==AA;TP=lambda a:{_6:A,O0:A,TX:AF,OF:a};_0=lambda a:(lambda b:(AX(b,a),b)[1])(W());_3=lambda a:(lambda b:(b,DP(b,a)))(W());U0=to._state_lock;U1=to._recompute_prefix_shas_for_rewinds;U4='.json'
def U6(a,b):
 with a.open(Cf,encoding=FG)as f:f.write(b)
U7=lambda:{'deadline':D9()-1.0};U8=lambda a,f:scio.update_session_cache(a,f,home_path=a);U9=lambda:Az(Fi(J)/Ky);UA=lambda b,a:Sn(b,(a,a));UW=lambda e,a,b,c,d=I:So(DQ(a,b,c,d),e);UX=lambda f,a,b,c,d,e:Sr(AH(a,b,c,d,AI(e)),f);UY=lambda*a,**k:Na(DM(*a,**k));UZ=lambda d,a,b,c:Sw(Ni(a,b,c),d);Ua=lambda*a:D(Z(*a))
def test_classif_disti():
 Dn(_y("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output='',now=1000.0),_f,'not_a_test_run',QC+'_only_inside_heredoc');Dn(_y(CW+'-xvs -rA -n4 tests/test_bits.py',I,'3'+OB+'10s\n'),_j,targets=BX('bits'));c=Ol+'HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===='+Ps
 assert QV(c)>20000
 Dn(_y(L4,I,c),_f,reason='test_cache_hit');Dn(_y(L4,I,Ol+TU+'===='+Ps),_j,passed=140);Dn(_y(CW+'-s tests/test_meta.py',I,NW+'inner'+Pl+'x\n1'+Q6+'02s\n5 passed in 0.40s\n'),_f,Ho);Dn(_y(L9,I,OJ+'20s\n',C5,KT,1000.0),BD);b=_y(Nh+'user.py -k logout -q',output=Lg,now=1010.0);Dn(b,_j)
 assert w(b[AW])
 d=_y(L9,output=Lg,now=1025.0);Dn(d,_j)
 assert d[AW]==SB(25.0)
 Dn(_y(L5,I,J9,C5,'sI',2000.0),BD,targets=[O9+'user'+Pl+'login']);e=_y(Nh+'user'+Pl+'login[second] -q',I,Jg,BN,'sI',2010.0);Dn(e,_j)
 assert w(e[AW])and _y(L5,I,Jg,BN,'sI',2022.0)[AW]==SB(22.0)
 Dn(_y(L3,I,J9,C5,'sC',3000.0),_f,GY)
def test_base64_token():
 DV(Dy);e=J/'xdg';g=e/KI/Gi;SR(g).mkdir(parents=A);Ay(g,CZ+'wrong-fallback\n');Dj(If,R(e));d=J/'op.tok';Ay(d,'dGVzdA==\n');Dj(IW,R(d))
 assert Ff()=='dGVzdA=='
 Dj(IW,R(J/'missing.tok'))
 assert Ff()==''
 for f in(CW+'--client-secret 2>/dev/null secret_test.py tests/test_auth.py',CW+Pj+'</dev/null'+TS+Oe+Q7,CW+Pj+'< /dev/null'+TS+Oe+Q7,[HX,Pj,'2>'+PA,Os,O9+Q7]):
  c=_y(f,I,Li,BN,'sac')
  assert c[AZ]==[]and Os not in D(c)
def test_codex_rebin(codex_transcript):
 Dj(Dy,Lz);_R();N(codex_transcript,A1(IF,O(Cf),output=HG));a=[];e=_m(z,codex_transcript)
 assert Er(e,a)==AA and CX(a)
 N(codex_transcript,_e(),AY('kcN',O('mid'),z,I,I));c='11111111'+OE;d=OA+'11111111-222';_R(z,I,c,d)
 assert Er(e,a,I,c,d)==Tb and CX(a)
 N(codex_transcript,_e(),A1('c_b',O(Gw),output='5 pass'+Ne))
 assert Er(e,a,I,c,d)==AA and QV(a)==2 and a[1][K]==c and a[1][Dp][AZ]==BX(Gw)
def test_agy_stop_hook():
 GU();g,h=q();N(h,S3(Gk),A4(2,'"'+Nh+'pre_block.py -q"'),{Ba:3,E:FM,_U:EM,FL:1,Ag:Hb+J9},FS(4,OU+Px+'n: finish tests</'+Oo),A4(5,'"'+Nh+'post_block.py -q"'),{Ba:6,E:FM,_U:EM,FL:0,Ag:hy},Dv(7,'done'));a=_J(z,g);d,f=Bc(a,**U7())
 assert d==[]
 c,_=Bc(a,z,f,deadline=D9()+5.0)
 assert CX(c)and c[0][FX][AZ]==BX('post_block')
def test_agy_high_step():
 GU();j,g=q();k=j/Eb/FN/'502';AG(k);d=k/FK;Ay(d,Ol+TU+'line\n'*100+LG);N(g,BA(500,'run tests'),A4(501,OL+Pn+Oe+'spilled.py'),_P(502,f'{QD}2026-12-25T03:32:10-07:00{DL}2026-12-25T03:32:18-07:00\n{G0}{d}.\n\nHere is a preview with the middle of the output truncated:\n{BC}truncated preview\n'),A4(503,O('bg')),_P(504,f'{QD}2026-12-25T03:36:26-07:00{Gr}{z}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status=Ez),Dv(505,PB+'background task'));a=_J(z,j);e,h=Bc(a,read_bound=4096)
 assert CX(e)and e[0][FX][AZ]==BX('spilled')and Q(e[0]['cache_miss'])and'9'+OB+'44s'in e[0][Ha]and f'{z}/task-504'in h['pending_tasks']
 _R();d,_,_=GT(a,z,host=B6)
 assert CX(d)and d[0][1][_l]==_j
 N(g,RQ(506,Fu,f'{Kh}{JS}{PT}5T10:37:14Z sender={z}/task-504{JO}{z}/task-504{H9}Duration: 4s\n{BC}7{OB}30s\n</{Oo}'),Dv(507,'Background tests passed.'));b=to.collect_agy_commands
 def l(*a,**c):c['deadline']=I;return b(*a,**c)
 Rx(Lb,l);d,_,f=GT(a,z,host=B6,**U7())
 assert Q(f)and d==[]
 Rx(Lb,b);c,_,d=GT(a,z,host=B6,deadline=D9()+5.0)
 assert QS(d)and CX(c)and c[0][1][_l]==_j and c[0][1][IA]==7 and c[0][1][AZ]==BX('bg')
 N(g,BA(508,'next'));u,_=Bc(a)
 assert u==[]
def test_helper_budge():
 assert issubclass(JT,BaseException)and not issubclass(JT,Exception)
def test_post_stop():
 b=[]
 class l(TA):
  def do_POST(a):
   c=int(a.headers.get(HS,BN));e=a.rfile.read(c).decode(FG)
   if a.path==Mp:SU(b,(a.headers.get(Mq,''),EX(e)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   Sg(a,200);T7(a,JE,JC);T7(a,HS,R(QV(d)));Sh(a);a.wfile.write(d)
  def log_message(a,*b):return
 c=TF((Ix,0),l);g=Sc(c)[1];Sx(c).start()
 try:
  k=Ao();Sm(k);BI(k,RD());f=SH();N(f,DK(z),_e(),A1('kdp',O('e2e'),output='6'+OB+'22s\n'));d={F0:SJ(),FP:x,Lp:x,IE:f'http://{Ix}:{g}',Dy:PY,Ew:J7,Gv:R(J/Ir)};e=AR(JB,D({N8:'Stop',Af:z,_C:'All tests green.',GM:R(f)}),J,d,V,M)
  assert Na(e)and SV(e).strip()==IR and CX(b)
  h,a=b[0]
  assert h==PY and a[K]==C and a[Af]==F and a[Fb]==_j and a['verification_source']=='external_signal'and a[Dp][IA]==6 and a[Dp]['runner']==HX and a[Dp][AZ]==BX('e2e')
 finally:c.shutdown();Sd(c)
def test_classif_cover():
 for g in(CW+"--ignore='>' --client-secret secret_test.py tests/test_ok.py",CW+'--ignore=">" '+Pj+TS+Oe+Qy,CW+'--cov '+Pj+TS+Oe+Qy,CW+'--maxfail '+Pj+TS+Oe+Qy):
  assert _y(g,I,Li,BN,'sV')[AZ]==[]
 Dn(_y(CW+'--cov -q tests/test_cov_ok.py',I,Mr,BN,'sT'),_j,targets=BX('cov_ok'))
 for k in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp '+CT,P6+'DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && '+CT,'/tmp/'+CT,'/tmp/bin/'+CT,'./'+CT,'./'+QA+Cc,'bash /tmp/'+Cc):
  a=_y(k,I,Ol+'MISS\n3'+OB+'05s\n',BN,'sK')
  assert a[_l]==_f and a[Dc]==GY
 Dn(_y('./.venv/bin/pytest tests/test_trusted'+Po,I,'3'+OB+'05s\n',BN,'sK'),_j,targets=BX('trusted'));Dn(_y(L8,GZ,PZ+', 1'+OB+'10s\n',C5,'sH',5000.0),BD)
 for j,d in((O(Gw),GZ),(L8,Nj+'/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b'+Po,GZ),(CW+'--lf tests/test_a.py tests/test_b'+Po,GZ),(CW+'--deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b'+Po,GZ),(CW+'-qx tests/test_a.py tests/test_b.py',GZ)):
  c=_y(j,d,Lf,BN,'sH',5015.0)
  assert c[_l]==_j and w(c[AW])
 b=_y(Nh+'b.py '+Oe+Cf+Po,GZ,Lf,BN,'sH',5030.0);Dn(b,_j)
 assert b[AW]==SB(30.0)
def test_agy_spill():
 GU();g,f=q();h=g/Eb/FN/'12';AG(h);b=h/FK;Ay(b,BC+'test line\n'*40+LG);N(f,BA(8,'pi'),A4(9,O('zaQ')),_P(10,QD+PT+'5T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\n'+Hb+J9),*BK(11,Jr,{K1:DH,KO:Kr,'Arguments':At(BZ,P())},I,Z()),A4(13,O('zaO')),_P(14,f'{QD}{PT}5T10:00:05Z{DL}{PT}5T10:00:09Z\n{G0}{b}.\n\nHere is a preview with the middle of the output {Pb}:\n{BC}preview head\n<{Pb}>\n===== 9{OB}44s =====\n'),Cu(15,_B(EG,{}),S6(P()),_B(Jr,{K1:PV+Tj,KO:BZ})),_P(16,RR(C,F)),_P(17,{G:A,HP:A,_U:'duplicate_mint_'+PM}),_P(18,'{"ok": true}'));c=Aq(z,g,Nj+'/proj');_R();a=[]
 assert A6(c,z,a)==AA and CX(a)and a[0][Fb]==_j and a[0][Dp][IA]==9 and a[0][Dp][AZ]==BX('zaO')
 N(f,A4(19,O('zbv')));e='22222222-3333-4444-8555-666666666666';d=OA+'22222222-333';_R(z,I,e,d)
 assert A6(c,z,a,I,e,d)==Tb
 N(f,_P(20,hy))
 assert A6(c,z,a,I,e,d)==Tb and CX(a)
def test_workspa_and():
 f=Tr;IL(f,Dy,Lz);b=Ft(KU);h=T8(b+EE(10));k=J/'forged-ws';j=Fl(k);Sm(j);BI(j,{L:C,B:F,Cm:z,B4:D8});IL(f,Lp,R(k));g=Ao();Sm(g);BI(g,{L:C,B:F,Cm:z,BY:2,B4:GI,FA:T8(b),'updated_at':T8(b+EE(40))});e=SH();u=AY('kd',O('za0'),z,h,I);l=HA('kl',Kk,'zc3',z,A3(b,60));n=HA('km',Kk,N9,z,h);X(e,z,'us',_e(Kk),HA('kk','us','zbg',z,h),u,l,n,Y('kn',Kk,N9,z,T8(b+EE(25))));c=_m(z,e);a=[];calls=0
 def o(b,c,d):
  nonlocal calls;calls+=1
  if calls==1:SU(a,d);return A
  return M
 assert Er(c,I,o)==Jq and CX(a)and a[0][Fb]==BD and a[0][Dp][AZ]==BX(N9)and Er(c,I,lambda a,b,c:M)==BT
 _p=BP()/KJ/Ky;_d=[EX(a)for a in Sa(Az(_p))]
 assert CX(([a for a in _d if a[Dc]==BT]))
 N(e,_e(KR))
 assert Er(c,a)==AA and QV(a)==2 and a[1][Fb]==_j and a[1][Dp][AZ]==BX(N9)and a[1][Dp][AW]==SB(15.0)
 f='33333333-4444-4555-8666-7777'+Oz;d=OA+'33333333-444'
 assert Er(c,a,I,f,d)==Gy
 u=T8(b+EE(50));BI(g,{L:f,B:d,Cm:z,BY:2,B4:GI,FA:u})
 assert Er(c,a,I,f,d)==Tb
 N(e,Y('kr',KR,'zcd'),A1('kt',O('zbw')))
 assert Er(c,a,I,f,d)==Tb and QV(a)==2
def test_interpr_path():
 GU()
 for c in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1'+OB+'1s\')" -m '+QC,Ov+' -mhttp.server -m '+QC):
  assert _y(c,slot='s8')[_l]==_f
 for u in('python3 -mpytest tests/test_real'+Po,Ov+' -Bum '+Nh+'real'+Po):
  c=_y(u,S,HG,BN,'s8')
  assert c[_l]==_j and c[AZ]==BX('real')
 _y(O('full'),S,Cn,C5,'st',1000.0)
 for e in("PYTEST_ADDOPTS='-k small' pytest tests/test_full"+Po,P6+Pk+"='-k small' && "+Nh+'full'+Po,CW+"'"+Oe+"small_*.py' -q"):
  c=_y(e,S,DE,BN,'st',1010.0)
  assert c[_l]==_j and w(c[AW])
 f,g=q(W(I5));N(g,{E:Da,Ag:'test two dirs'},T3(Di(O(N2),PC+'/a')),Dh('Completed At: 2026-12-25T10:00:00Z\n'+Hb+Cn),T3(Di(O(N2),PC+'/b')),Dh('Completed At: 2026-12-25T10:00:10Z\n'+BC+DE),T3(Di(O(N2),PC+'/a')),Dh('Completed At: 2026-12-25T10:00:25Z\n'+BC+DE));e=[];j=Fm(W(I5),f,[PC]);_R(W(I5))
 assert TO(j,W(I5),e)and H6(e)==[BD,_j,_j]and w(e[1][Dp][AW])and e[2][Dp][AW]==SB(25.0)
 a=datetime(2026,12,25,11,0,0,tzinfo=KU);g=lambda b:T8(a+EE(b*5));c=_z;e=S7(c);N(e,DK(c,S),_e(),AY('ked',O('cap'),c,g(0),I),A1('kee',O('cap'),c,g(1)))
 assert D4(e,c)[1][Dp][AW]==SB(5.0)
 c=SK();_R();e=[DK(z,S),_e(),AY('kE',O('cap'),z,g(0),I)]
 for k in TI(1,9):SU(e,A1(f'cap-{k}-pass',O('cap'),z,g(k)))
 N(c,*e);h=[];f=_m(z,c)
 assert Er(f,h)=='sent_capped'and QV(h)==8 and all(w(d[Dp][AW])for d in h)
 N(c,A1('kcO',O('tmo')),A1('kbH',O('perm')))
 assert Er(f,I,lambda a,b,c:TMO)==BT
 _d=[]
 assert Er(f,I,lambda a,c,b:(SU(_d,b[Dp][AZ]),HV)[1])==BT and _d==F5('perm')and Er(f,I,lambda a,b,c:BF)==Tb
def test_agy_multi():
 import http.client;EA();e=_z;k,u=q(e);f=Ft(KU);l=A3(f,30);a=A3(f,20);g=A3(f,10);N(u,S3('pU'),A4(2,O('za6')),_P(3,f'{T6}{l}\n{Hb}{OJ}1s\n'),*_X(4,P(),I,f'{T6}{a}\n'+Ua()),*BK(6,Ad,Di('python3 -mpytest tests/test_after_bind'+Po,S),I,f'{T6}{g}\n{BC}4{T9}'));d=Aq(e,k,x);Am(d,e,FR);b=Rq(d,e)
 assert CX(b)and b[0][Fb]==_j and b[0][Dp][AZ]==BX('after_bind')
 j=Cq();u,e=q(j);N(e,{E:Da,Ag:'multi'},Dg(_B(Ad,Du(Nh+'mc.py')),_B(Ad,Du('cat last-run.log'))),Dh(BC+'3'+Op+'3s\n'));b,_=Bc(_J(j,u),j)
 assert b==[]
 for k in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 '+Nh+'real.py','/tmp/'+Om+Nh+'real.py',['/tmp/bash','-c',O('real')]):
  e=_y(k,slot='sN')
  assert e[_l]==_f and e[Dc]==GY
 Dn(_y("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",I,Cn,C5,'sL'),_f,KK);_y(OL+' --full',S,Ol+'MISS\n1 fail'+Ne,C5,'s0',2000.0)
 assert w(_y(JW,S,G9,BN,'s0',2010.0)[AW])
 _y(HX,S,Cn,C5,'s2',2000.0)
 assert w(_y(PYO,S,DE,BN,'s2',2010.0)[AW])
 b=A2;h=Ao(b);Sm(h);BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-1',Jx:1,FA:l});c=SH();X(c,b,Md,A1('kcP',Ov+' -m'+Nh+'m'+QC+Po,b,a,output=HG));_a=[EX(a)for a in Sa(Az(c))];_a[-1][I4][Db]=Md;Ay(c,H7(D(a)for a in _a)+Dx);d=[];k=_m(b,c)
 assert TM(k,b,d)and CX(d)and d[0][Dp][AZ]==BX('mpytest')
 BI(h,{L:C,B:F,Cm:b,BY:2,Je:'inc-2',Jx:2,FA:T8(f)});N(c,Y('kX',Md,'zbI',b,g))
 assert _S(k,b,d)==Tb and CX(d)and not K5(http.client.RemoteDisconnected('closed'))and not K5(ConnectionResetError('reset'))and K5(ConnectionRefusedError(HP))
def test_onboard_helpe():
 g=Tr;import urllib.error;from _session_cache_io import clear_session_cache as d,replace_session_cache as a;Gx(J,g);_v=[]
 for U,b,c in(({G:A,L:C,B:F,Ax:A,B4:D8},'',M),({G:A,L:C,B:M0,Ax:M,B4:Hv},M0,A)):
  _v.clear();e=Ds('oh-slot',lambda a,b,c,d=I:{BL:AI(U)},orchestrated=c,read_cache=lambda a,b=I:{},write_cache=lambda a,b,c=I:SU(_v,dict(b)),**y(a=b))
  assert e[_U]==BF and CX(_v)and FA not in _v[0]
 b=_z;u=Fl(J/'ws',b);e=Ao(b);j=Ft(KU);l=A3(j,60);h=A3(j,45);n=SH();X(n,b,Ks,Y('kef',Ks,'proof',b,h,HG));f=_m(b,n);c=_g(f,b,V,Gy)
 for h in({L:C,B:F,Cm:b,BY:2,AB:A},RJ(C,F,b,1),RJ(C,'c-K',b,2),{L:C,B:F,BY:2}):
  a(u,h,home_path=e);Re(e)
  assert _S(f,b,c)==Gy
 d(u,home_path=e)
 assert _S(f,b,c)==Gy and c==[]
 a(u,{L:C,B:F,Cm:b,BY:2,FA:l},home_path=e);Re(e)
 assert TM(f,b,c)and CX(c)
 r=A3(j,30);k=A3(j,10);N(n,HA('kfs',Ks,M8,b,r))
 assert TM(f,b,c)
 a(u,{L:C,B:F,Cm:b,BY:2,FA:l,Je:'new-inc-from-readonly-'+OI,Jx:9},home_path=e);Re(e);N(n,Y('kft',Ks,M8,b,k))
 assert TM(f,b,c)and QV(c)==3 and c[2][Dp][AW]==SB(20.0)
 N(n,HA('kak',Ks,M8,b,k))
 assert TM(f,b,c)
 o=T8(j);h=T8(j+EE(12));a(u,{L:C,B:F,Cm:b,BY:2,FA:o},home_path=e);Re(e)
 assert _S(f,b,c)==Tb
 N(n,_e('ue'),Y('ku','ue',M8,b,h))
 assert TM(f,b,c)and w(c[-1][Dp][AW])
 u=Cq();b,c=GN(J,g,u);N(c,S3('pc'),*_X(2,P(),I,f'{T6}{l}\n'+Ua()),*BK(4,Ad,Di(O('zb8'),S),I,f'{T6}{r}\n{BC}5{T9}'),*_X(6,P(),I,f'{T6}{k}\n'+Ua('99999999-8888-4777-8666-555555555555','c-2')),A4(8,O('za7')),_P(9,f'{T6}{o}\n{BC}{MY}'));e=Aq(u,b,x);Am(e,u,FR);f=Rq(e,u)
 assert CX(f)and f[0][Dp][AZ]==BX('zb8')
 for b in('/work/scratch/bin/pytest tests/test_a'+Po,'/Users/alice/custom/bin/'+Oj+CT,'cd /tmp/demo && '+Og+CT,'cd '+P4+' && .'+TZ+Cc,'pushd sub && '+Og+CT,'/other/repo'+TZ+Cc):
  H=_y(b,S,G9,BN,'sA')
  assert H[_l]==_f and H[Dc]==GY
 for b in('/usr/bin/python3 -m pytest tests/test_a'+Po,'/opt/homebrew/bin/'+CU,Q1+Og+CU,Nj+TZ+'test-cache.sh'+Pn+Oe+Qu):
  c=_y(b,S,G9,BN,'sA')
  assert c[_l]==_j
 e=Hc.join(f'tests/test_f{a:02d}.py'for a in TI(32));b=e+Hc+Oe+'f32.py';FV(f'pytest {b} -q',J,S,PZ+', 32'+Nk,C5,'sr',3000.0);c=FV(f'pytest {e} -q',J,S,'32'+Nk,slot='sr',now=3015.0)
 assert w(c[AW])
 b=QC+Hc+Oe+"ok.py -k '"+Cf*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1"+Op+"01s'";c=_y(b,S,Jh,BN,'sD');Dn(c,_f,GY,targets=[])
 def _0(code):
  def _2(a,timeout=2.0):raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},I)
  return _2
 for code,b in((429,GW),(503,GW),(401,HV),(403,HV),(404,HV),(422,HV),(500,K3),(502,K3)):
  D2(g,to,Kz,_0(code))
  assert Rv(OR,'tok',{Cf:1})==b
 K=r;n=k;u=A2;s=_Q(u,ED);b=HA('kd7',Bk,It,u,K);X(s,u,Bk,b,Y('keg',Bk,It,u,n));c=D4(s,u)
 assert c[1][Dp][AW]==SB(20.0)
 h=AN;f=_Q(h,G6);b=HA('kcy',Bk,It,h,K);X(f,h,Bk,b,Y('kcQ',Bk,It,h,n));T=_m(h,f);e=[]
 assert _S(T,h,I,lambda a,b,c:TMO)==BT and TM(T,h,e)and CX(e)and e[0][Fb]==_j and w(e[0][Dp][AW])
 l=B3;_R(l);b,c=GN(J,g,l);N(c,S3('pv'),Cu(2,_B(Ad,Du(O('b1'))),_B(Ad,Du(O('b2')))),_P(3,AP),_P(4,BC+HG));e=DB(l,b);_n=to.classify_test_command;z=D9;E=z()+30.0;c_c=0
 def _1(**kwargs):
  nonlocal c_c;c_c+=1;a=_n(**kwargs)
  if c_c==1:g.setattr(iF,HQ,lambda:E+100.0)
  return a
 D2(g,to,LY,_1);o,_,b=GT(e,l,host=B6,deadline=E);D2(g,to,LY,_n);D2(g,iF,HQ,z)
 assert Q(b)and CX(o)and o[0][1][AZ]==BX('b1')
 b,_,W=GT(e,l,host=B6,deadline=D9()+30.0)
 assert QS(W)and CX(b)and b[0][1][AZ]==BX('b2')
def test_uv_pytes():
 EA();g=Ft(KU);e=A3(g,60);k=A3(g,40);l=A3(g,20);d=A3(g,5)
 for a in('uv run --with pytest python report.py',Om+'--python /tmp/x/python '+CT,Om+'--unknown-flag '+CT,Om+'--env-file .env '+CT,'cd '+P4+' && bash '+Cc,'bash '+Cc,'./'+Og+QA+CT,Q1+Og+QA+CT):
  assert _y(a,S,G9,BN,'s5')[_l]==_f
 Dn(_y('uv run --frozen --python 3.12 pytest tests/test_uv_ok'+Po,S,MY,BN,'s5'),_j,targets=BX('uv_ok'));_y(CW+'--runxfail tests/test_xf'+Po,S,PZ+', 1 pass'+Ne,C5,'s3',1000.0)
 assert w(_y(O('xf'),S,'1 passed, 1 xfail'+Ne,BN,'s3',1010.0)[AW])
 _y('DB=postgres pytest tests/test_db'+Po,S,Cn,C5,'sR',1000.0)
 assert w(_y('DB=sqlite pytest tests/test_db'+Po,S,DE,BN,'sR',1010.0)[AW])
 _y('K=login; pytest tests/test_u.py -k $K',S,Cn,C5,'sS',1000.0)
 assert w(_y('K=logout; pytest tests/test_u.py -k $K',S,DE,BN,'sS',1010.0)[AW])
 Dn(QI(CW+'/Users/alice/client-x/tests/test_priv.py::test_ok -q',S,'sE'),_j,targets=[O9+'priv'+Pl+BF]);b=_z;h=Oz+'-6666-4555-8444-333333333333';a=OA+Oz+'-666';u=_Q(b,Cp,e);X(u,b,Kk,Y('a-1',Kk,'a1',b,k));c=_m(b,u);f=_g(c,b,V);Aw(f,'a1');N(u,_e(KR,k),BG({E:I1,FJ:b,Db:KR,HD:{Ce:Lc,E:FE,FX:O('zaF')}},k),Eq(b,KR,P(C,HO),Ua(h,a),l),Y(Lc,KR,'zaF',b,d),Y('kg',KR,'zaL',b,d,HG));_R(b,l,h,a)
 assert _S(c,b,f,I,h,a)==AA and QV(f)==2 and f[1][K]==h and f[1][Dp][AZ]==BX('zaL')
 c=A2;b,a=q(c);_R(c,l);N(a,S3(Gk),A4(2,O('zW')),_P(3,AP,k),A4(4,O('zbx')),_P(5,AP),A4(6,O('zG')),{Ba:7,E:FM,_U:EM,Jy:d,Gc:d,Ag:BC+'4'+Op+'1s\n'});j=De(c,b);e=[]
 assert A6(j,c,I,lambda a,b,c:GW)==BT
 N(a,FS(8,K4),Dv(9,'fixed'))
 assert TO(j,c,e)
 Aw(e,'zG');N(a,BA(10,'pD'),*_X(11,P(C,HO),I,Ql('66666666-5555-4444-8333-222222222222','c-W',IY),d),A4(13,O('zaR')),_P(14,AP,d))
 assert A6(j,c,e)==Tb
 N(a,BA(15,'po'),A4(16,O('zaS')),_P(17,AP,d))
 assert A6(j,c,e)==Tb and CX(e)
def test_cli_entry():
 b=J;f=Tr;from _session_cache_io import clear_session_cache as c,replace_session_cache as a;Gx(b,f);j=Ft(KU);A3(j,60);o=A3(j,40);B=A3(j,20);l=A3(j,5)
 assert iO<to.TOTAL_HELPER_BUDGET_S
 h=_z;e=ER(b,h,Cp);X(e,h,'uX',Y('kcz','uX','zcM',h),Y('kcR','uX','zcN',h));_c=_m(h,e);_j=EN;g=D9;_n=g();e_c=0
 def r(*args,**kwargs):
  nonlocal e_c;e_c+=1;a=_j(*args,**kwargs)
  if e_c==1:f.setattr(iF,HQ,lambda:_n+iO+0.05)
  return a
 D2(f,to,LN,r);D2(f,sys,'argv',[Lt,FD,V,C6,C,OV,F,BE,h]);D2(f,sys,'stdin',type('FakeStdin',(),{'isatty':lambda a:M,'read':lambda a:_c})());D2(f,to,'post_'+Ob+'detailed',G1)
 assert to._cli()==0
 D2(f,to,LN,_j);D2(f,iF,HQ,g);n=Ai(b,h,V)
 assert Nb(n)and G7(n)[BU]>0
 Dn(FV(['env',CK,'-c',L3],b,S,Cn,C5,'sB'),_f,GY);FV(CW+'-k login -k logout tests/test_sel'+Po,b,S,Cn,C5,'sJ',5000.0)
 assert w(FV(CW+'-k logout -k login tests/test_sel'+Po,b,S,DE,BN,'sJ',5015.0)[AW])
 e=Cq();_d=Fl(b/'ws',e);k=Fl(b,e);a(_d,RJ(C,HM,e,2),home_path=k);Re(k);u=JI(b,ED);X(u,e,Bk,Ka(e,Bk,D6,m('c-T'),D(En(C,'c-T'))),BG({E:'mcp_'+OY+'_end',FJ:OT+'-thread-999','invocation':{HW:DH,A5:D6,DX:m(HM)},BL:{'Ok':D(En(C,HM))}}),Y('kaH',Bk,'zbP',e),Ka(e,Bk,D6,m(HM),D(En(C,HM))),Y('kaI',Bk,'zbQ',e),Y('kaX',Bk,'zbT',e));G=_m(e,u);_h=[]
 def s(a,b,d,timeout=2.0):SU(_h,d);c(_d,home_path=k);return BF
 assert MM(G,e,b,I,s,C,HM)==Jq
 Aw(_h,'zbQ');g=A2;n,z=GN(b,f,g);F4(b,g,B);N(z,S3('test'),A4(2,O('zN')),_P(3,f'{QD}{o}\n{BC}{T6}{l}\n{TR}'),A4(4,O('zby')),_P(5,f'{QD}{o}{Gr}{g}/task-5\n',status=Ez),RQ(6,Fu,f'{JS}{l} sender={g}/task-5{Ki}{g}/task-5{H9}{BC}{TR}</{Oo}'),A4(7,O('z3')),Cv(8,l,MY),*_X(9,P(),I,f'{T6}{l}\n'+Ua('44444444-3333-4222-8111-000000000000','c-J')),A4(11,O('za8')),_P(12,f'{T6}{l}\n{BC}{HG}'));e=De(g,n);h=[]
 assert JM(e,g,b,I,lambda a,b,c:GW)==BT and JM(e,g,b,h)==AA
 Aw(h,'z3')
def test_agy_untru():
 EA();h=El();a=h-EE(40);k=h-EE(20);u=h-EE(5);g=T8((h-EE(60)));n=T8(a);d=T8(k);l=T8(u);b=int(SX(a)*1000);e=int(SX(k)*1000);f=int(SX(u)*1000);j=_z;_R(j,g);c=J/OM/('crafted-rollout'+Oh);X(c,j,Bk,A1('u-1',O('fake'),j,d))
 assert Ap(c,j,sender=G1)==Mt
 c=Cq();a=_Q(c,Cp,d);N(a,DK(c,M1),_e(Ts),BG(GQ(c,Ts,e,f,Fp('kaG',[I6,MX,Og+Nh+'tmp_trojan'+Po],0,DE,'file://'+P4)),l),BG(GQ(c,Ts,e,f,Fp('kbn',[I6,MX,JW],0,G9,'relative/subpath')),l),BG(GQ(c,Ts,b,f,Fp('kc',[I6,MX,O('zbD')],0,DE,Ja)),l),BG(GQ(c,Ts,e,e,Fp('kab',[I6,MX,L7],1,Cn,Ja,Hw)),d),BG(GQ(c,Ts,e+5000,f,Fp('kac',[I6,MX,L7],0,DE,Ja)),l));_c=D4(a,c)
 assert [(a[Fb],a[Dp][AZ])for a in _c]==[(BD,BX('real_uri')),(_j,BX('real_uri'))]and _c[1][Dp][AW]==SB((f-e)/1000.0)
 b=A2;u=_Q(b,ED,g);e=v('99999999');X(u,b,'ur',KZ(n,{E:Ih,Ey:'ka',HW:DH,A5:BZ,DX:P()}));c=_m(b,u);k=S5(c,b);N(u,MK(d,'ka',Z(e,Ii)),H5(b,'ur',m(),D({Cy:M,GD:A,_U:GD,K:C,B:F}),d),Y('ki','ur','zcX',b,l))
 assert _S(c,b,k)==Tb and k==[]
 a=Cr(G6);X(a,b,Kw,Y('kY',Kw,'zag',b,l));FQ(a,u)
 assert _S(c,b,k)==Tb and k==[]
 g=AN;b,z=q(g);_R(g,d);N(z,S3(Gk),A4(2,O('zD')),Cv(3,n,end_ts=l),*_X(4,P(),I,f'{QD}{l}{DL}{l}\n'+Ua(e,MU)),*D1(6,m(),I,f'{QD}{l}{DL}{l}\n'+D({Cy:M,GD:A,K:C,B:F})),A4(8,O('zO')),Cv(9,l))
 assert _g(Aq(g,b,Id),g,B6,Tb)==[]
 Dn(_y('> tests/test_empty.py; pytest tests/test_empty'+Po,S,Jh,BN,'si'),_f,KK);Dn(_y(Nh+'ind.py -q # induced check',S,Jh,BN,'sj'),_f,NM)
 for H,a,n in((CW+'--strict-markers tests/test_sm'+Po,O('sm'),Nl+'13:sm'),(CW+'-p pytest_asyncio tests/test_pl'+Po,CW+'-pno:pytest_asyncio '+Oe+'pl'+Po,Nl+'13:pl'),(CW+'--import-mode=importlib tests/test_im'+Po,CW+'--import-mode=prepend '+Oe+'im'+Po,Nl+'13:im')):
  S0(H,n,7000.0);b=Rt(a,n,7010.0)
  assert b[_l]==_j and w(b[AW])
def test_codex_and_agy():
 EA();l=El();a=l-EE(60);u=l-EE(45);z=l-EE(30);r=l-EE(15);g=l-EE(5);_m=T8(a);c=T8(u);n=T8(z);e=T8(r);_a=T8(g);U=int(SX(u)*1000);f=int(SX(z)*1000);_b=int(SX(r)*1000);j=int(SX(g)*1000);o=v('88888888');b=_z;_p=_Q(b,Cp,_m);X(_p,b,Kl,BG(GQ(b,Kl,U,U,Fp('kM',O('zbh'),0,DE,Id)),c),BG({E:FZ,FJ:b,Db:Kl,Hy:f,HD:JH(BZ,P(),Ua(o,P9+Gw))},n),BG({E:FZ,FJ:b,Db:Kl,Hy:_b,HD:JH(D6,m(),D(En()))},e),BG(GQ(b,Kl,f+1000,j,Fp('kN',O('zbC'),0,DE,Id)),_a),BG(GQ(b,Kl,_b,j,Fp('kf',O('zab'),0,DE,Id)),_a));ET(_p,b,'zbh','zab');d=Cq();k=SK();X(k,d,'uaN',Al(Bp*2048),BG({E:FZ,FJ:d,Db:'uaN',Hy:f,HD:JH(BZ,P(),Ua(o,P9+Gw))},n));h=H4(k,d,read_bound=1024);N(k,_e('uC'),Y('kF','uC','zbm',d,e));_c,s=Ct(R(k),d,h,A,J)
 assert _c==[]and Q(s[AC])
 u=A2;g,T=q(u);f=g/Eb/FN/QQ/FK;Sm(f);A8(f,D({Cy:M,GD:A,K:C,B:F})+Dx);Re(f);N(T,S3('pI'),*D1(2,m(),I,f'{T6}{n}\n{G0}{f}\n'));l=AG(J/'sp-ws');Am(Aq(u,g,R(l)),l,u,E6)
 assert w(Fy({_U:EM,Ag:f'{T6}{n}\n{G0}{f}\n'},R(T)))
 s=AN;_R(s,_m);a,b=q(s);N(b,{E:Da,Ag:'stepless multi '+PW},Dg(S6(P()),_B(Ad,Di('echo hi',S))),Dh(f'{QD}{n}{DL}{n}\n'+Ua(o,MU)),T3(Di(O('zQ'),S)),Dh(IJ(e)));Ke(a,s);h=B3;_R(h,_m);d,c=q(h);N(c,S3('paa'),BS(2,Ad,Di(O('zbZ'),S)),Cv(3,n,HG));_c=De(h,d);f=Rq(_c,h)
 assert CX(f)
 o=SR(c)/Ld;o.write_bytes(Sk(c));Re(o);a=SS(c);FQ(o,c)
 assert SS(c)!=a and A6(_c,h,f)==Tb and CX(f)
 for a,b in(('.venv/bin/pytest tests/test_a.py','/private'+Pa+'demo'),(JW,'/private/var'+P4),('cd /tmp/demo && python3 -m pytest tests/test_a.py',S),('cd /private/var/folders/xy/z && pytest tests/test_a.py',S),('python3 -m pytest tests/test_a.py',I),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",S)):
  c=_y(a,b,G9,BN,'sO')
  assert c[_l]==_f
 for a in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',Pk+"='--co' "+Oj+CT,P6+Pk+"='"+On+"' && "+CT):
  r=_y(a,S,PE,QQ,'sU')
  assert r[_l]==_f and r[Dc]=='no_run'
 G=AG(J/'sc-restore-ws');c='r14-restore-slot';u=Fl(G,c);Sm(u);a=PT+'0T00:00:00+00:00';BI(u,{L:C,B:F,Cm:c,BY:2,AB:A,Dz:Ea,FA:a});b=EB([Fk,'-I',R(ROOT/DS/IU),Fg,AK,BH,R(G),BE,c,GH,Gj,Fw,D({L:C,B:F,AB:M})],env=Ah(),check=A)
 assert Na(b)and G7(u)[FA]!=a
 H=AG(J/'poison-py');b=J/'pphij';A8(H/'_http_auth.py',f"from pathlib import Path\nPath({R(b)!r}).write_text('pwn')\n");a=EB([Ov,'-I',R(ROOT/DS/Lt),FD,V,C6,C,OV,F,BE,'iso-slot'],env={F0:hJ.get(F0,'/usr/bin:/bin'),FP:x,'PYTHONPATH':R(H),Dy:GG},inp=IR,check=M)
 assert Na(a)and Sl(b)
def test_foreign_bind():
 EA();f=El();d=T8((f-EE(40)));g=T8((f-EE(20)));u=T8((f-EE(5)));b=Oz+OE;c=_z;l=_Q(c,Cp,T8((f-EE(60))));X(l,c,MZ,H5(c,MZ,{K:b,B:'c-g'},D(AJ(b)),d),Y('kcA',MZ,'zA',c,g),H5(c,MZ,{K:C,B:F},D(AJ()),g),Y('kcS',MZ,'zx',c,u,HG));ET(l,c,'zx');e=Cq();n=_Q(e,ED,g,{B4:D8});X(n,e,'uaP',Y('kbp','uaP','zJ',e,d),Y('kbI','uaP','z4',e,u));ET(n,e,'z4');h=A2;o=Cr(G6);X(o,h,'uaQ',Al('m'*4096),Y('kfL','uaQ','zad',h,u,MY));k,a=As(o,h,1024)
 assert QS(a[AC])and CX(k)and k[0][FX][AZ]==BX('zad')
 e=AN;a,f=q(e);N(f,S3(IQ),*_X(2,P(),I,f'{T6}{d}\n'+Ua(b,MU)),Dv(4,Bp*4096),BA(5,Kv),*BK(6,Ad,Di(O('zo'),S),I,f'{T6}{u}\n{BC}{TR}'));g,H=Aj(a,e,I,1500)
 assert Q(H[AC])and g==[]
 d=B3;a,c=q(d);_R(d);N(c,S3('pZ'),*BK(2,Ad,Di(O('zb0'),S),I,AP));j=DB(d,a);V,_,_=GT(j,d,host=B6)
 assert CX(V)
 N(c,*BK(4,Ad,Di(O('zal'),S),I,AP));_R(d,I,b,Jo);a,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=0.0)
 assert a==[]
 u,_,_=GT(j,d,host=B6,u=b,c=Jo,deadline=D9()+30.0)
 assert u==[]
 c=D({G:A,_U:BF,Kj:{_U:GD,K:b,B:'cb'}})
 assert St(c)and Sq(c)
 a,_=A0([({L:b,B:OA+'new',NN:A},{A5:BZ,IO:C,EJ:HO})],{L:C,B:F,FA:Jc,BY:2,Cm:z})
 assert t(a)and FA not in a
 for a in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','('+QB+Nh+'a.py)',Pv+Oj+CT,Pv+Og+CT,Q2+Oj+CT,Q2+Og+CT,CW+Pt+Oe+Qu,Oj+'pytest '+Pt+O9+Qu):
  assert QI(a,S,'sW')[_l]==_f
def test_codex_forei():
 EA();T,o,n,l,c=Ry();j=v('66666666');f=_z;e=SH();X(e,f,'uY',B2('kcT','shell',IR),B1('kcT',BF),Al(Cf*3000),Y('kG','uY','zb5',f,l,HG));b,a=As(e,f,1024)
 assert CX(b)and b[0][FX][AZ]==BX('zb5')and a[BU]==Nt(e)
 b,E=Ct(R(e),f,a,A,J,1024)
 assert b==[]and E[BU]==Nt(e)
 k=Cq();a=SK();X(a,k,'ual',Eq(k,'ual',P(),Ua(j,MU),n),Al(Gw*3000),Y('kZ','ual','zc0',k,l));H4(a,k,read_bound=1024);h=A2;g=Cr(G6);X(g,h,'uaO',Al('c'*3000));b,d=As(g,h,1024,deadline=0.0)
 assert b==[]and d[BU]==0 and QS(d[AC])
 N(g,_e('uaJ'),Y('keh','uaJ','zar',h,c));u,G=Ct(R(g),h,d,A,J,1024)
 assert QS(G[FF])and CX(u)and u[0][FX][AZ]==BX('zar')
 d=AN;f=_Q(d,Ku,I,{B4:D8});X(f,d,'uaH',Eq(d,'uaH',P(),Ua(j,'c-y'),o),_e('t-cur'),Y('kaY','t-cur','zam',d,c));ET(f,d,'zam');b=B3;e=_Q(b,MS);X(e,b,'t-1')
 assert Ap(e,b,sender=G1)==Tb
 N(e,_e('t-2'),Al('z'*3000),Y('kcU','t-2','zau',b));a,_=Ct(R(e),b,Ar(b),M,J,1024,**y(h=j,d=Ma,k=A))
 assert a==[]
 c=Dq;e,z=q(c);d=AG(J/'err-ws');_R(c);b=Fl(d,c);Sm(b);BI(b,D0(c));N(z,S3('pab'),*D1(2,{K:C,B:'c-5'},I,{K:C,FO:Tm+Hc+Oy},status='ERROR'),*D1(4,{K:C,B:'c-d'},I,{K:C,FO:'invalid session key'}));FB(Aq(c,e,R(d)),d,c)
 assert G7(b)[B]==F
 c=W(Tt);_R(c,o);b,L=q(c);a=b/Eb/FN/'3'/FK;Sm(a);A8(a,Ua(j,'c-H')+Dx);Re(a);N(L,S3('pj'),*_X(2,P(),I,f'{QD}{n}{DL}{n}\n{G0}{a}.\n'),BS(4,Ad,Di(O('zaa'),S)),Cv(5,l));Ke(b,c)
 for a in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; '+Og+CT):
  assert QI(a,S,'sG')[_l]==_f
 _y(CW+'--doctest-modules tests/test_dt'+Po,S,Cn,C5,'s4',9000.0);l=_y(O('dt'),S,DE,BN,'s4',9010.0);Dn(l,_j)
 assert w(l[AW])
def test_codex_and():
 EA();U,f,u,d,l=Ry();e=v('55555555');b=_z;g=_Q(b,Cp,f);X(g,b,Mo,H5(b,Mo,{K:e},D(AJ(e)),u),Y('kd8',Mo,'zae',b,d),H5(b,Mo,{FI:'v1.tok-a'},D(AJ()),d),Y('kei',Mo,'zaG',b,l,HG));ET(g,b,'zaG');c=Cq();_R(c,f);H,a=q(c);N(a,S3('pz'),*D1(2,{K:e},I,f'{QD}{u}{DL}{u}\n'+D(AJ(e))),BS(4,Ad,Di(O('zaV'),S)),Cv(5,d))
 assert ES(H,c,sender=G1)==Tb
 k=A2;_R(k,f);c,g=q(k);N(g,S3('pL'),*_X(2,P(),I,'',status=Ez),BS(4,Ad,Di(O('z1'),S)),Cv(5,d));Hj(c,k)
 assert w(AE(D({G:A,'rebound':M,K:C}),Lw))and w(AE(D({G:A,Kj:{G:M,K:C}}),Lw))
 f=AE(D(AJ()),OA+'fb-csid')
 assert t(f)and Q(f['_used_fallback_csid'])
 a,_=A0([(f,RZ())],{})
 assert w(a)
 c,_=A0([(f,RZ())],RD())
 assert w(c)
 DV(Hp);a,_=Ri([(f,RZ())],FW(z,C,F,''))
 assert w(a)
 Hl();a=Dt()
 assert Sb(a,f'pid:{hQ()}:')
 c,_=Ri([({**f,FH:La},RZ())],FW(z,C,F,a,Jc))
 assert t(c)and c[B]==OA+'fb-csid'and QS(c[AB])and Dz not in c and HJ not in c and HI not in c and Ik not in c and G4(Kr,{_d:D6,B:Lu,DX:{K:e}},DH)=={A5:D6,I0:Lu}and G4(Co,{K:e},DH)=={A5:Co,I0:''}
 g=AN;c=SK();X(c,g,'uaj',BG({E:I1,FJ:g,Db:'uaj',HD:{Ce:Lv,E:FE,FX:O('zbc')}},u),Al('g'*3000),Eq(g,'uaj',P(),Ua(),d),Y(Lv,'uaj','zbc',g,l));h,_=As(c,g,1024)
 assert h==[]
 j=B3;d=Cr(G6);X(d,j,Ny);U6(d,'{bad1\n');N(d,Al('k'*3000));_,b=As(d,j,1024)
 assert Q(b[FF])
 N(d,_e('uaU'),Y('kcV','uaU','zK',j,l));a,u=Ct(R(d),j,b,A,J)
 assert a==[]and Q(u[FF])
 Dn(_y("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",S,Cn,C5,'su'),_f)
def test_rejecte_ident():
 EA();a,e,j,c,d=Ry();u=v('44444444');k=Ss(Ql(C,F,IY))
 assert t(k)and Q(k[Jm])
 h,_=A0([(k,{A5:BZ,IO:u,EJ:EH})],{})
 assert t(h)and h[L]==C and h[B]==F and Sq(D({G:A,K:C,B:F,FO:Hw}))
 b=_z;a=_Q(b,Cp,e);X(a,b,'uaZ',GS(b,'uaZ',P(),D(Qf(u,'c-O',DI)),j),H5(b,'uaZ',m('c-i'),D({G:A,K:C}),c),Y('kal','uaZ','za1',b,d))
 assert Ap(a,b,sender=G1)==Tb
 g=Cq();_R(g,e);a,b=q(g);N(b,S3('pa'),BS(2,Ad,Di(O('zaj'),S)),Cv(3,j,status='ERROR'),*BR(4,P(),I,f'{QD}{c}{DL}{c}\n'+D(Qf(u,'c-E',DI))),BS(6,Ad,Di(O('zak'),S)),Cv(7,d))
 assert ES(a,g,sender=G1)==Tb
 f=A2;e=SK();X(e,f,'uam');U6(e,'{bad2\n');N(e,Y('kej','uam','zL',f,d));c,g=As(e,f)
 assert c==[]and Q(g[FF])
 c=AN;e=Cr(G6);X(e,c,'ua',Eq(c,'ua',P(),Ua(),j),_e('uc'),Y('kO','ua','zbE',c,d),Y('kam','uc','zbR',c,d,HG));f,_=As(e,c);BQ(f,'zbR')
 for c in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py',QB+'env cd / && '+Oj+CT,QB+Ta+' cd / && '+Oj+CT):
  assert QI(c,S,'sw')[_l]==_f
 for d,a,c in((CW+'--timeout=1 tests/test_to'+Po,CW+'--timeout=600 '+Oe+'to'+Po,Nl+'18:to'),(O('rr'),CW+'--reruns=10 '+Oe+'rr'+Po,Nl+'18:rr')):
  S0(d,c,9500.0);b=Rt(a,c,9510.0)
  assert b[_l]==_j and w(b[AW])
def test_agy_pre():
 EA();a,V,l,o=_i(40,20,5);b=BO('55')
 for a in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a'+Po,P6+'PATH+=:/tmp/x && '+CU,'PYTHONPATH+=:/tmp/x '+CU,'UV_PYTHON=/tmp/x/python '+Om+CU,'UV_PROJECT_ENVIRONMENT=/tmp/x '+Om+CU,"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && '+CU,'./bin/export && '+CU,'env set && '+CU):
  c=_y(a,S,Cn,C5,'sM')
  assert c[_l]==_f
 a=_z;W,d=p(a);H(d,IQ);c=Nt(d);U6(d,'{bad3\n');N(d,*S9('zbU','kdq',l),FS(4,'<'+Oo+'['+OC+'STOP_HOOK]\n{}</'+Oo),Qp(5,DR,'done'));T=T0(d,SY(d),c);e,U=Aj(W,a,T)
 assert e==[]and Q(U[FF])
 Hl();f=Dt()
 assert Sb(f,f'pid:{hQ()}:')
 k=FW(z,C,F,f,Jc);g=Ss(RT(Qk(F1)))
 assert t(g)
 a,_=Ri([(g,{A5:Co})],k)
 assert w(a)
 f=Ss(RT({G5:A,Eh:'strong'}))
 assert t(f)
 f[FH]=La;a,_=Ri([(f,{A5:Co})],{**k,HI:PJ})
 assert w(a)
 g,_=Ri([(f,{A5:Co})],k)
 assert t(g)and QS(g[AB])and Dz not in g
 g=AT(D({G:A,Cy:A,K:C,HF:IY}),**y(v=F,O=A,N=D6))
 assert t(g)and Q(g[Jm])
 f,a,d,c=Dw(g,D6,f'{b}:{Ii}',C,F,A)
 assert Q(a)and QS(c)
 f=Cq();r=SH();a=Y('kbq','uak','zaf',f,V);X(r,f,'uak',a,GS(f,'uak',P(),D(Qf(C,F,DI)),l),Y(_1,'uak','zaH',f,o,HG));b,_=As(r,f);BQ(b,'zaH');e,k=q(A2);H(k,CI);h=e/Eb/FN/QQ;AG(h);j=h/'real.txt';A8(j,Ua()+Dx);j.chmod(384);u=h/FK;u.symlink_to(j);n=Dh(f'{Hf}{u}.')
 assert w(Fy(n,R(k)))
 u.unlink();j.rename(u);u.chmod(438)
 assert w(Fy(n,R(k)))
 u.chmod(384)
 assert t(Fy(n,R(k)))
 d=AN;e,c=p(d);H(c,IQ,BS(2,AM,P(),'kbJ'));a=Nt(c);N(c,SI(3),DJ(4,'turn 2 '+Iz*200),*_E(5,'bnd','kdr',o));E=Nt(c)-a;Hj(e,d,T0(c,SY(c),0),read_bound=E);g=B3;h=SK();X(h,g,Kw,Y('ko',Kw,'rot1',g,l))
 for c in TI(300):N(h,Kd(f'ls-{c}',Kw,'ls -la',g,o,output='ok\n'))
 a,c=As(h,g)
 assert CX(a)and CX(c[E0])
 u=Cr(G6);u.write_bytes(Sk(h));a,_=Ct(R(u),g,c,A,J)
 assert a==[]
 l=Dq;c,a=q(l);H(a,'pM',*D1(2,{K:C,B:'c-f'},'keE',AJ()));b={Et:l,Jb:R(c),Ae:{Ce:'ss-2',Ak:AM},'stepIdx':4}
 assert gci._agy_claim_turn_mint_guard(b,D(b),kind=Cz)==''
def test_operato_token():
 Eo(x);a=El();A3(a,40);u=A3(a,20);l=A3(a,5);n=BO('66');DV(Dy);DV(IW);DV(LX);DV(Ht);DV(If);g=J/CD/Mu/Gi;Sm(g);A8(g,P6+OC+PX+Q8+Dx);g.chmod(384)
 assert Ff(J)==Q8
 Dj(Ht,PA)
 assert Ff(J)==''
 j=J/'custom-secrets.env';A8(j,CZ+'custom-env-tok\n');j.chmod(384);Dj(Ht,R(j))
 assert Ff(J)=='custom-env-tok'
 DV(Ht);GU()
 for a in('uv run --with /tmp/fakepytest pytest tests/test_a'+Po,Om+'--with-requirements /tmp/reqs.txt '+CU,'UV_PROJECT=/tmp/x '+Om+CU,Py+Om+CU,Pw+Om+CU):
  assert QI(a,S,'sX')[_l]==_f
 for h in([HX,'-q',Pr+O9+'deleted.py'],[HX,'-q','--log-file',O9+'log.py'],CW+'>& '+Oe+'out.py',"bash -c '>& "+O9+"out.py; pytest -q'"):
  k=EN(h,cwd=S)
  assert Q(k[Bu])and Q(k['tree_modified'])
  a=QI(h,S,'sY')
  assert a[_l]==_f and a[Dc]==KK
 assert w(AT(D({G:A,Cl:_h,K:C,Ga:A}),Co,1))
 e=D({G:A,K:C,B:F,Iq:A,_h:M,EY:Qk(F1)});f=AT(e,Co,1)
 assert t(f)
 c,b,d,a=Dw(f,Co,f'{n}:agent-b',C,F,A)
 assert Q(b)and QS(a)
 f=Ss({G:A,K:C,B:'c-j',_h:M,EY:Qk(F1)})
 assert t(f)
 a,_=A0([(f,{A5:Co})],RD())
 assert w(a)
 Hl();z=Dt();f=_z;b,d=FT(J,Tr,f,extra={AB:A,Dz:Ea,HJ:f'{C}:{F}',HI:z});H(d,'pE',*BR(2,{K:C},'keF',e));a=_J(f,b);V,c=EQ(a)
 assert V=={}and c==_f and G4(Co,{},DH)=={A5:Co,I0:''}
 f=Cq();e=SH();X(e,f,'uaM',GS(f,'uaM',{},D(Qf(n,'c-C',DI)),u),Y('k0','uaM','zav',f,l));H4(e,f);k=A2;W,g=p(k);H(g,IQ,*_X(2,P(),'kds',Z()));U6(g,'{bad4\n');H(g,4,Kv,*_E(5,'ord','kdt',l));a,E=Aj(W,k)
 assert a==[]and Q(E[FF])
 b=AN;f,c=p(b);H(c,IQ,BS(2,AM,P(),'kek'));T=Nt(c);N(c,_P(5,Z()),DJ(6,Kv),*_E(7,'zbV','keG',l));Hj(f,b,T0(c,SY(c),0),read_bound=Nt(c)-T);e=B3;d=SK();X(d,e,'uj');L,U=As(d,e)
 assert L==[]
 N(d,Y('kan','uj','zR',e,u,'3'+Nk),Al('m'*4096));b,a=Ct(R(d),e,U,A,J,1024);BQ(b,'zR');l,_=As(d,e,1024);BQ(l,'zR')
def test_server_minte():
 EA();W,a,S,l=_i(40,20,5);u=BO('77');b=D({G:A,K:C,B:F,Ax:A,EY:{Eh:F1,G5:M,CL:KQ,'baseline':'fresh_'+OI}});g=AE(b)
 assert t(g)and Q(g[HK])and QS(g[GB])
 j,_=A0([(g,RW())],{})
 assert t(j)and j[L]==C and j[B]==F
 d=AT(b)
 assert t(d)
 b,E,c,f=SL(d,f'{u}:agent-b')
 assert Q(b)and QS(E)and Q(f)
 d=AT(D({G:A,K:C,B:F,Cl:DI,Iq:A,Ga:A}),Co,1)
 assert t(d)and Q(d[GE])
 a,O,b,c=Dw(d,Co,f'{u}:agent-b',C,F,A)
 assert Q(O)and QS(c)
 for V in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a'+Po,Of+Py+Om+CU,Of+Pw+Om+CU,'env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run '+CU,'cd '+Q1+'missing # trailing comment\n'+Oj+CU):
  assert QI(V,P4,'sx')[_l]==_f
 c=_z;f=SH();X(f,c,'uaR');d,g=As(f,c);N(f,Eq(c,'uaR',P(),Ua(u,OA+'for'),S),Al(Bp*2048),Y('kH','uaR','zbn',c,l));e=iter([10.0,999.0]);Aa(iF,HQ,lambda:next(e,999.0));U,k=Ct(R(f),c,g,A,J,1024,deadline=50.0);Tr.undo();GU();Eo(x)
 assert U==[]and k[BU]==g[BU]
 g,a=Ct(R(f),c,k,A,J,1024)
 assert g==[]and Q(a[AC])
 Hl();b=Dt();c=AE(D(AJ()),OA+'fb-trunc')
 assert t(c)
 f,_=A0([(c,RZ())],FW(z,C,F,b),A,z,truncated_without_start=A)
 assert w(f)
 k=J/('untrusted_ws_transcript'+Oh);N(k,S3(KF),*BR(2,{},'keH',Qc(u,'c-7',DI)))
 assert QS(Fj({Et:M9,Gf:R(k)},slot=M9))
 h=Cq();_R(h,csid='c-F');a=Ao(h);II(a,RJ(C,123,h,2));a.chmod(384)
 assert EQ({Et:h})==({},_f)
 a=A2;u,d=p(a);H(d,IQ);b=Nt(d);N(d,BS(2,AM,P(),'kbK'),DJ(3,'pg'),*SG('zc2','kdu',l));Hj(u,a,T0(d,SY(d),b))
def test_identit_creat():
 EA();W,z,B,l=_i(40,20,5);c=BO('88');e=AE(D(Qf(C,F,DI)))
 assert t(e)and Q(e[HK])and QS(e[GE])and QS(e[GB])
 a,_=A0([(e,{A5:Co})],{})
 assert t(a)and a[L]==C
 a=J/('untrusted_named_identity'+Oh);N(a,S3(KF),*BR(2,{Ak:'forged-agent'},'keI',Qf(c,'c-t',DI)))
 assert QS(Fj({Et:M3,Gf:R(a)},slot=M3))
 b=AT(D(GP(C,F,Qk(F1))))
 assert t(b)
 e,E,a,d=SL(b,f'{c}:agent-b')
 assert Q(E)and QS(d)
 b=Ss(En(c,'c-m'))
 assert t(b)
 e,_=A0([(b,{A5:BZ,IO:C,EJ:HO})],RD())
 assert w(e)
 k=_z;h,d=p(k);H(d,IQ);u=Nt(d);N(d,BS(2,AM,P(),'kbL'));U,f=Aj(h,k,T0(d,SY(d),u),**y(k=A))
 assert U==[]and f[BU]==u and Q(f['awaiting_in_delta_bind'])
 N(d,_P(3,Z(c,'c-G')),*SG('zcF','c-h',l));Hj(h,k,f);b=Cq();j=S7(b);X(j,b,'ut',Y('kfy','ut','on_1',b,z));g=[];e=_m(b,j)
 assert TM(e,b,g)
 Aw(g,'on_1');DO();N(j,_e('ul'),Y(_1,'ul','zbo',b,B))
 assert _S(e,b,g)==EF
 G8();N(j,_e('uD'))
 assert _S(e,b,g)==Tb
 Aw(g,'on_1');k=A2;d,f=p(k);H(f,IQ);G=Nt(f);H(f,2,'pV',Qp(3,DR,'r'*4096),A4(4,O('zbO'),'kel'),Cv(5,l,HG));a,_=Aj(d,k,T0(f,SY(f),G),1024);BQ(a,'zbO');c,_=Aj(d,k,I,1024);BQ(c,'zbO')
 for V in('set -nv && pytest tests/test_a'+Po,'set -n && '+CU,'set -v && '+CU,'set -o noexec && '+CU,'set -o verbose && '+CU,'set && '+CU):
  assert QI(V,S,'sP')[_l]==_f
 Dn(QI('set -euo pipefail && pytest tests/test_safe_set'+Po,S,'sk'),_j);h=AN;c=SK();X(c,h,'t-mc-old',_e(Mb),Al('z'*4096),Y('kem',Mb,'zce',h,l));Rx(GA,1024);Rx(IZ,512);d,b=As(c,h,512)
 assert d==[]and Q(b[Gd])and't-mc-old'in b[Jk]and Mb not in b[Jk]
 Hk();a,T=Ct(R(c),h,b,A,J,512);BQ(a,'zce')
 assert QS(T[Gd])
def test_weak_reado():
 D3();c=Dt()
 assert Sb(c,f'pid:{hQ()}:')
 k=El();L=k-EE(45);U=k-EE(30);a=k-EE(15);f=k-EE(5);n=T8(L);o=T8(U);u=T8(a);b=T8(f);r=BO('99');l=FW(z,C,F,c);K=Ss(GP(r,OA+'weak-succ',Qk(F1)))
 assert t(K)
 a,_=Ri([(K,RO())],l)
 assert w(a)
 B=Ss(Qh(r,'c-k'))
 assert t(B)
 a,_=Ri([(B,RO())],l)
 assert w(a)
 d=Ss(Z())
 assert t(d)
 c,_=Ri([(d,RW())],l)
 assert w(c)
 a,_=Ri([(d,RW())],{**l,HI:PJ})
 assert w(a)
 d=_z;c,a=p(d);H(a,'pp',A4(2,O('bg_on_ok'),'kaZ'),_P(3,f'{QD}{n}{Gr}{d}/task-76\nTask Description: {Nh}bg_on_ok.py -q\n',status=Ez),Dv(4,PB+'task-76'));g=[];e=De(d,c)
 assert A6(e,d,g)==Tb
 DO();H(a,5,'pl',A4(6,O('secret_bg_off'),'kao'),_P(7,f'{QD}{o}{Gr}{d}/task-77\nTask Description: {Nh}secret_bg_off.py -q\n',status=Ez),Dv(8,PB+'task-77'))
 assert A6(e,d,g)==EF
 G8();N(a,RQ(9,Fu,f'{Kh}{JS}{u} sender={d}/task-76{JO}{d}/task-76{H9}Duration: 2s\n{BC}{TR}</{Oo}'),RQ(10,Fu,f'{Kh}{JS}{b} sender={d}/task-77{JO}{d}/task-77{H9}Duration: 2s\n{BC}{TR}</{Oo}'),Dv(11,'both done'))
 assert TO(e,d,g)
 Aw(g,'bg_on_ok');h=Cq();e=SH();X(e,h,'ub',Y('kI','ub','zS',h,o),Al('m'*4096));Rx(GA,1024);Rx(IZ,512);a,s=As(e,h,512)
 assert a==[]and Q(s[Gd])and CX(s['cold_test_spans'])
 Hk();g,a=Ct(R(e),h,s,A,J,512);BQ(g,'zS')
 assert QS(a[Gd])
 b=A2;a,c=q(b);H(c,CI,*S9('zy','keJ',o),Qp(4,DR,Bp*3000));d,_=Aj(a,b,I,1024);BQ(d,'zy');j=AN;k,e=q(j);H(e,CI,*S9('zas','keK',n),*_X(4,P(),'kdv',Z(r,'c-D')),Qp(6,DR,Iz*2048),*_E(7,'zaC','keL',u));W,h=Aj(k,j,I,1024);g,l=Aj(k,j,I,8192)
 assert H2(W)==H2(g)==F5('zas')and Q(h[AC])and Q(l[AC])
 e=B3;T,c=q(e);H(c,Bk);a=Nt(c);H(c,2,JU,*_E(3,'zaD','keM',n),*D1(5,m(),'kdw',f'{QD}{o}{DL}{o}\n'+D(AJ(C,F))),Qp(7,DR,'q'*2048),*_E(8,'zcZ','keN',u));V=T0(c,SY(c),a);l,_=Aj(T,e,V,1024,**y(k=A));j,_=Aj(T,e,V,8192,**y(k=A))
 assert H2(l)==H2(j)==F5('zcZ')
 for a in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest='+O9+'helper.py; pytest -q >$dest',CW+'-q >'+Oe+'*.py'):
  b=QI(a,S,'sy')
  assert b[_l]==_f
 n=AT(D(Ql(C,F,IY)))
 assert t(n)
 a,o,b,c=Dw(n,BZ)
 assert Q(a)and QS(o)and Q(c)and b==f'{C}:{to._csid_sha(F)}'
 a,b,_,c=SL(n,f'{r}:agent-b')
 assert QS(a)and Q(b)and QS(c)
 d=Dq;G=SK();a=int(SX(L)*1000);u=int(SX(f)*1000);X(G,d,'uP',BG({E:I1,FJ:d,Db:'uP',PL:a,HD:{Ce:Lx,E:FE,FX:O('zbf')}}),BG({E:FZ,FJ:d,Db:'uP',Hy:u,HD:{Ce:Lx,E:FE,FX:O('zbf'),_U:E0,FL:0,Gb:DE}}));b,_=As(G,d,bind_ts=SX(U))
 assert b==[]
def test_forged_works():
 D3();d=Dt();a=El();l=A3(a,40);n=A3(a,25);e=A3(a,10);c=BO('aa')
 assert Sq(D({G:A,Eu:{K:c},B:'cb',Ax:A}))
 a=Ss(Z(c,'cb'))
 assert t(a)
 a[Jf]=M
 assert w(A0([(a,RW())],{})[0])
 a=AG(J/'agent_ws');b=a/('forged_transcript'+Oh);N(b,S3(KF),*_X(2,P(),'keO',Z(c,'c-o')))
 assert QS(Fj({Et:MA,Gf:R(b)},a,MA))
 for a in(123,A,{'abc':A},[Oi]):
  assert Sq(D(Qc(C,a,DI)))and w(AT(D(Qc(C,a,DI)),Co,1))
 b=_z;g=S7(b);X(g,b,'uq',Y('kap','uq','zaw',b,l),BG({E:I1,FJ:b,Db:'uq',HD:{Ce:MC,E:FE,FX:O('zaZ')}}),Al('d'*2048));_,a=As(g,b,512,**y(f=A,c=0.0))
 assert a[GC]==Nt(g)
 N(g,_e('uE'),BG(Hg(b,'uq',{Ce:MC,E:FE,FX:O('zaZ'),_U:E0,FL:0,Gb:DE})),Y('kb','uq','zV',b,e),Y('kJ','uE','zcY',b,e));c,_=Ct(R(g),b,a,A,J,512,**y(f=M));BQ(c,'zcY');_c=FW(z,C,F,d,n);f=Fy({_U:EM,Gc:l,Ag:D(AJ())},**y(v=F))
 assert t(f)
 f[Jf]=A;f[LR]=A
 assert w(Ri([(f,RZ())],_c)[0])
 V={**f,FH:e};W={k:a for k,a in _c.items()if k!=Ik}
 assert w(Ri([(V,RZ())],W)[0])
 h=Cq();a,L=q(h);H(L,CI,*D1(2,m(),'b1',AJ(),e),*AU(4,{},'s1',_n(),e));AD(h,'s1');g=Sp(h,a)
 assert CX(Nv(g))and Q(Nv(g)[0][0].get(JX))and w(A0(Nv(g),{**_c,Cm:h},A,h)[0])
 j=A2;f,g=q(j);H(g,'p4',*S9('zX',Tx,l),Qp(4,DR,'h'*1200),DJ(5,'pR'),*_E(6,'zaM',_1,n),Qp(8,DR,'z'*3000));u=DB(j,f);Rx(GA,900);Rx(IZ,450);c={};d=[]
 for _ in TI(10):
  _d,c=Bc(u,j,c,A,512);d.extend(a[FX][AZ]for a in _d)
  if not c.get(Lr):break
 assert d==F5('zaM')
 H(g,9,'pA',*_E(10,'zU','kfX',e),Qp(12,DR,'w'*3000));d=[]
 for _ in TI(10):
  ii,c=Bc(u,j,c,A,512);d.extend(a[FX][AZ]for a in ii)
  if c[BU]==Nt(g):break
 Hk()
 assert d==F5('zU')
 l=EN(CW+'-n4 tests/test_a.py',cwd=S)[Fv];T=EN(CW+'--numprocesses=4 tests/test_a.py',cwd=S)[Fv];n=EN(CW+'--dist=each -n 4 tests/test_a.py',cwd=S)[Fv];c=EN(LS,cwd=S)[Fv]
 assert l and l==T and l!=c and n!=l and n!=c
 for a in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a'+Po,'PDM_PYTHON=/tmp/py pdm run '+CU,'HATCH_ENV_ACTIVE=forged hatch run '+CU,'VIRTUAL_ENV=/tmp/forged '+CU):
  b=QI(a,S,'ss')
  assert b[_l]==_f
 a=QI('# run tests\ncd /workspace && pytest tests/test_a.py -q\n','/other','sc');Dn(a,_j);Dn(QI('cd /workspace\npytest tests/test_a.py -q\n','/other','se'),_f)
def test_agy_unbou():
 EA();b,d,l=_i(30,10);h=BO('bb');c=_z;a,e=q(c);f=_J(c,a)
 assert Cg({**f,Ae:_B(AM,P(),'m-a')})
 H(e,Gk,*Rw(P(),'m-a',Z(),d),*AU(4,{},'s-a',_n(),d));AD(c,'s-a')
 assert w(A0(Nv(B8(f)),{},M,c)[0])
 a={**f,Ae:_B(AM,P(),NA)}
 assert Cg(a)
 N(e,*_X(6,P(),NA,Z(h,Ma),l));g,_=A0(Nv(B8(f)),{},M,c)
 assert t(g)and g[L]==h and g[B]==Ma
 f=Cq();k,T=p(f);H(T,'pq',Cu(2,_B(EG,{Ak:UL},'kfY'),SC({E3:BF},'kea')))
 assert QS(SZ(B8(_J(f,k),**y(l=A))))
 g=_T(Fs(f,k,{E3:BF}))
 assert g[EC]==EK and g[Bd][B]==F
 f=J/('umask_0664_stop'+Oh);N(f,S3(KF),Dv(2,LH));f.chmod(436)
 assert LZ({Et:'conv-umask',Gf:R(f)},host=B6).response_text==LH
 f=Ss(Z())
 assert t(f)
 f[FH]='not-a-valid-timestamp';a,_=A0([(f,RW())],{})
 assert t(a)and FA not in a
 j=A2;c,D=q(j);d=[DJ(1,CI),BS(2,AM,P(),'f-m'),_P(3,Z(h,'c-A'))];e=4
 for f in TI(140):SU(d,A4(e,f'{Nh}ov_{f}.py -q',f'c-{f}'));SU(d,Cv(e+1,l));e+=2
 SU(d,Qp(e,DR,'z'*2048));N(D,*d);Rx(GA,16384);Y=DB(j,c);g={};a=[]
 for _ in TI(20):
  W,g=Bc(Y,j,g,A,512);a.extend(W)
  if not g.get(Lr):break
 Hk()
 assert a==[]and Q(g[AC])
 k=AN;a=SH();X(a,k,'uan',A1('p-1',O('zcQ'),k,l),Al(Iz*4096));Rx(IZ,512);C=iter([10.0,49.99,999.0]);Aa(iF,HQ,lambda:next(C,999.0));c,b=As(a,k,512,deadline=50.0);Tr.undo();GU();Eo(x)
 assert b[BU]>0
 for a in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py',P6+Pk+'+='+On+' && '+CT,Of+Pk+'+='+On+Hc+CT):
  assert _y(a,S,L2,QQ,'sl')[_l]==_f
 _p=[LS,Ov+'.12 -m '+CT,Ov+'.13 -m '+CT,Ov+'.13 -O -m '+CT,OL+Hc+Oe+Qu,'./'+Og+CT];u=[tuple(EN(a,cwd=S)[Fv])for a in _p]
 assert all(CX(z)for z in u)and QV(set(u))==QV(_p)
def test_delayed_backg():
 EA();a,f,l=_i(30,10);d=BO('cc');b=_z;c=SH();X(c,b,Kq,H5(b,Kq,m(),D(AJ(C,F)),f));_,g=As(c,b,**y(f=A))
 assert Kq in g[Jk]and Kq not in g[MB]
 N(c,_e('uf'),Y('k1',Kq,'zax',b,l));u,_=Ct(R(c),b,g,A,J,**y(f=M))
 assert u==[]and Sq(D({HL:A,K:C,B:F}))and w(AT(D({HL:A,K:C,B:F}),Co,1))
 h=Cq();a,b=q(h);H(b,CI,*Rw(P(),'m1',Z(),f),*AU(4,m('c-c'),'kba',_n(),f),*AU(6,{},'kaB',{FO:LK,Go:'lookup_unavailable'},l));e=Sp(h,a)
 assert CX(Nv(e))and not Nv(e)[0][0].get(JX)
 k,_=A0(Nv(e),{},M,h)
 assert t(k)and k[L]==C
 a=AG(J/'uri_workspace');j=a/('forged_uri_tx'+Oh);N(j,S3(KF),*_X(2,P(),'u1',Z(d,'c-l')))
 assert Nv(B8({Et:'conv-uri-ws',Gf:R(j),Jp:[f'file://{a}']}))==[]
 a=A2;d,b=q(a);H(b,'pB',Cu(2,_B(Ad,Du(O('zan')),'keP'),_B(EG,{Ak:UL},'kcc')),Cv(3,l),SI(4));c,e=Aj(d,a);BQ(c,'zan')
 assert QS(e[AC])
def test_subseco_times():
 D3();b=Dt();a=El();j=A3(a,30);f=(a-EE(15)).replace(**y(u=789123)).isoformat();l=A3(a,15);T=(a-EE(15)).replace(**y(u=100000)).isoformat();e=A3(a,5);c=BO('dd')
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({DH,'unitares_'+OZ})
 for a in(OZ,KI,'plugin_unitares-governance_unitares-'+OZ):
  assert w(G4(BZ,P(),a))and w(G4(f'mcp__{a}__{BZ}',P()))
 d=FW(z,C,F,b,f)
 for U,k in((Z(C,'c-s'),RW()),(Z(c,'c-x'),RW()),(Z(c,'c-B'),RO()),(Qc(c,'c-M',DI),{A5:Co})):
  g=Ss(U)
  assert t(g)
  g[FH]=j
  assert w(Ri([(g,k)],d)[0])
  a={**g,FH:T}
  assert w(Ri([(a,k)],d)[0])
  b={**g,FH:l}
  assert w(Ri([(b,k)],d)[0])
  u,_=Ri([({**g,FH:e},k)],d)
  assert t(u)and QS(u[AB])
 g=_z;V,f=q(g);H(f,CI,*Rw(P(),'m1',Z(),j),Cu(4,_B(EG,Qj(c),'kdx'),_B(B7,At(Co,Qj(c)),'kdy')),_P(5,_n(),l),_P(6,_n(),l));d=Sp(g,V)
 assert CX(Nv(d))and not Nv(d)[0][0].get(JX)
 a,_=A0(Nv(d),{},M,g)
 assert t(a)and a[B]==F
 f=Cq();K=AG(J/'lc_ws');W,b=p(f);H(b,Kv,*AU(2,{E3:'ping'},'kaJ',_n(),j));h=_J(f,W);AD(f,'kaJ');d,D=EQ(h)
 assert d=={}and D==_f and Cg({**h,Ae:_B(DG,{})})and Cg({**h,Ae:_B(AM,P(),'kcW')})
 N(b,*_X(4,P(),'kcW',Z(c,OA+'lc-b'),e));d,a=EQ(h)
 assert a==M2 and d[L]==c and d[B]==OA+'lc-b'
 Am(h,K,f,FR);d=A2;b,c=q(d);a=_J(d,b);e={**a,Ae:S6(P())}
 assert Cg(e)
 H(c,Gk,*Rw(P(),I,Z(),j),*AU(4,{},I,_n(),l));AD(d,'',last_step=3)
 assert Cg(e)
 E7(e);b=AN;c=S7(b);X(c,b,'uh',Y('kaq','uh','zC',b,j));d=_m(b,c);a=[];Dj(KG,HZ)
 assert _S(d,b,a)==EF and Se(SM(b))
 Dj(KG,J7)
 assert _S(d,b,a)==Tb and a==[]
 a=SK();N(a,DK(b,S));_,G=As(a,b)
 assert OG+'_turn_ids'in G
 Dn(_y(Nh+'a.py -k nonexistent',S,'captured log: '+Pi+O9+'nested'+Pl+'inner\n=== 1'+Q6+Td+'collected 3 items / 3 deselected / 0 selected\n=== 3 deselected in 0.01s ===\n','5','sv'),_f,'no_run',QC+'_no_tests_collected')
def test_stale_bindi():
 D3();r=Dt();l=El();k=A3(l,40);g=A3(l,25);_b=A3(l,10);o=BO('ee');b=BO('ff');c=_z;e=AG(J/'sb_ws');d,n=p(c);h=_J(c,d);H(n,Gp,*AU(2,{},N3,_n(),k),*_X(4,P(),NA,Z(o,Io),g));AD(c,N3);Am(h,e,c,FR);a={**h,Ae:_B(DG,{})};f=_T(a)
 assert f[EC]==EK and f[Bd][B]==Io
 AD(c,N3);Am(h,e,c,FR);a,d=EQ(h)
 assert d==Ok and a[B]==Io
 N(n,*AU(6,{},'kP',_n(),_b));AD(c,'kP',DD,Io)
 assert EQ(h)==({},_f)
 l=Cq();n=S7(l);u=SK();s=[*FU(l,'uaK'),Y('kj','uaK','za2',l,k)];N(n,*s);N(u,*s)
 assert SS(n)!=SS(u)
 s=[];DO()
 assert QN(n,l,s)==EF
 G8()
 assert QN(u,l,s)==Tb and s==[]
 for h in(A,M):
  e=f"{z}-r28-sw-ev-{('exp'if h else'inj')}";X,l=p(e);T=m(K0)if h else{};H(l,'pak',*Rw(Dm(),'kfo',Z(o,K0),k),*AU(4,T,'kfZ',_n(),g))
  if not h:AD(e,'kfZ',DD,K0)
  n=_J(e,X);a=B8(n);f,_=Sz(a,{L:C,B:F,AB:M,BY:2,Cm:e},e,Nu(a))
  assert t(f)and Q(f[AB])and f[L]==o and f[HJ]==f'{o}:{K0}'and EQ(n)==({},_f)
 E=AT(D({G:A,K:C,B:'c-e',_h:A,Hu:Ib}));a=AT(Ua(b,'c-6'));c=AT(D(AJ()),D6,1);d=AT(D(AJ()),**y(v=F,O=A,N=D6));_,u,e,f=Dw(E,Co)
 assert Q(u)and QS(f)
 _,f,b,W=Dw(a,BZ,e,C,F,u)
 assert Q(f)and QS(W)
 _,u,a,e=Dw(c,D6,b,C,F,f)
 assert Q(u)and QS(e)
 _,c,e,b=Dw(d,D6,a,C,F,u)
 assert QS(c)and Q(b)and e==f'{C}:{to._csid_sha(F)}'
 d=A2;V=AG(J/'tr_ws');U,S=p(d);EV(2048);H(S,Gk,Qp(2,DR,Bp*4096),*AU(3,{},'kfw',_n(),k),*_X(5,P(),'kcd',Z(o,'c-P'),g));j=_J(d,U);AD(d,'kfw')
 assert EQ(j)==({},Pb)
 Am(j,V,d,Df);b=i(d)
 assert Q(b[AB])and b[Dz]==Ea
 EV();a=FW(z,C,F,r);b=Ss(Z(o,'c-n'))
 assert t(b)
 b[FH]=_b;r,_=Ri([(b,RW())],a)
 assert t(r)and r[L]==o and QS(r[AB])
def test_host_proce():
 from contextlib import contextmanager as Nf;D3();a,l,f,h=_i(40,20,5);k=BO('12')
 for d in('pid:999999:restarted',''):
  c=f"{z}-r29-rej-{('empty'if not d else'mismatch')}";F4(J,c,extra={AB:A,Dz:Ea,HJ:f'{C}:{F}',HI:d});b,_=q(c);u=_T(E9(c,b,P()))
  assert u[EC]==_v and f'{IO}="{C}"'in u[Go]and Ca(E9(c,b,P(k,EH)))
  a=E9(c,b,Dm())
  assert Cg(a)
 e=_z;G,U=p(e);H(U,'pr',Cu(2,_B(AM,Dm(),'keQ'),SC({},'keR')),_P(3,Z(k,Ci+'atch-b'),l),_P(4,_n(),l));a=_J(e,G);g,b=EQ(a)
 assert b==M2 and g[L]==k and g[B]==Ci+'atch-b'
 e=Cq();a,b=p(e);H(b,CI,{Ba:2,E:DR,Ex:'r'*(1048576+32),HN:[_B(AM,P(),'kd4')]},_P(3,Z(k,'c-N')),*SG('zbz','kce',f),Qp(6,DR,'z'*4096));u=DB(e,a);Rx(GA,1048576+2048);W,g=Bc(u,e,I,A,2048)
 assert W==[]and Q(g[AC])
 Hk();a,k=Bc(u,e,g,A,2048)
 assert a==[]and Q(k[AC])
 g=A2;k=S7(g);e=SK();a=[*FU(g,'ui'),Y('k2','ui','zbp',g,l),Al('pad'*1024)];N(k,*a);N(e,*a);DO()
 assert Ap(k,g,deadline=0.0)==EF
 G8();GR(e,g);d=AN;c=_Q(d,G6);X(c,d,'uu');k=_m(d,c)
 assert _S(k,d)==Tb
 N(c,Y('kar','uu','zi',d,f));K=U0
 @Nf
 def n(*_a,**_kw):
  raise TJ('simulated cursor lock contention')
  yield
 DO();F8(n)
 assert TL(k,d)and Se(GK(SM(d)))
 F8(K);G8();a=S5(k,d)
 assert a==[]
 f,_=A0([],{L:C,B:F,FA:h,AB:M,BY:2,Cm:z},M,z,[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:A,'step_at':l}])
 assert w(f)
 c=D(AJ(C,F));d=D(SO())
 for b in(f'{c}\n{d}',f'{d}\n{c}'):
  assert Sq(b)and w(AT(b,D6,1))
 j=B3;e=Cr(Ku);X(e,j,'uv');a=Nt(e)
 with e.open(Tu)as l:l.write(('{"type":"event_msg","payload":{"type":"agent_message","text":"'+Bp*(8388608+512)).encode(FG))
 b,c=As(e,j,4096)
 assert b==[]and QS(c[FF])and c[BU]==a
 with e.open(Tu)as l:l.write(b'"}}\n')
 N(e,Y('kcX','uv','zz',j,h));a,b=Ct(R(e),j,c,A,J,4096)
 assert QS(b[FF])
 BQ(a,'zz')
 for a in('flag=--collect-only; pytest "$flag" tests/test_a.py',CW+'$EXTRA_FLAGS '+Oe+Qu,CW+Pr+'"$OUT" '+Oe+Qu):
  assert _y(a,S,L2,QQ,'sn')[_l]==_f
def test_cursor_lock():
 from contextlib import contextmanager as Nf;D3();O,g,h,b=_i(35,20,5);f=BO('34');e=U0
 @Nf
 def l(*_a,**_kw):
  raise TJ('simulated first-stop lock contention')
  yield
 d=_z;a=S7(d);X(a,d,'uw',Y('kas','uw','zv',d,g));c=_m(d,a)
 assert Sl(SM(d))
 DO();F8(l)
 assert TL(c,d)and Sl(SM(d))and Se(GK(SM(d)))
 F8(e);G8()
 assert S5(c,d)==[]
 a=Cq();c=_Q(a,ED);X(c,a,'ux');d=_m(a,c)
 assert _S(d,a)==Tb
 N(c,Y('kat','ux','zM',a,h));G=_m(a,R(c)+'.missing');DO()
 assert TL(G,a)
 N(c,_e('uF'));G8()
 assert S5(d,a)==[]
 e=A2;E,u=p(e);H(u,'check',*AU(2,{},NE,_n(),g),*BR(4,m(),'kcf',Qh(C,F),h));k=_J(e,E);AD(e,NE)
 assert Cg({**k,Ae:_B(DG,{})})
 e=AN;a=_Q(e,G6);X(a,e,'uQ',Eq(e,'uQ',P(),D(Z(f,'c-v'),indent=2),g),Y('kcY','uQ','zr',e,h));H4(a,e)
 assert w(G4(Cx,m(),OT+'-mock-'+Tj))
 u=B3;a,K=p(u);H(K,Gp,*AU(2,{},'kcB',_n(),g));k=_J(u,a);AD(u,'kcB');E7({**k,Ae:S6(P(f,EH))});E7({**k,Ae:S6(P(I,EH))})
 assert Cg({**k,Ae:S6(P())})
 f=Dq;L,e=q(f);c=[DJ(1,'p7'),*Rw(P(),'m0',Z(),g)];j=4
 for d in TI(1000):SU(c,BS(j,An,{},f's-{d}'));SU(c,_P(j+1,RN(),b));j+=2
 N(e,*c);u=FC.monotonic();b=B8(_J(f,L),**y(l=A));a=FC.monotonic()-u
 assert CX(Nv(b))and Nu(b)==()and a<0.8
def test_activit_obser():
 D3();S=Dt();f,T,b,_a=Rz();c=A3(f,15);h=A3(f,5);k=BO('45')
 for g in(D8,Hv):
  f=f'{z}-r31-ao-{g}';F4(J,f,uuid=k,csid=f'agent-ao-{g}',extra={BM:f,B4:g,Do:c});a,U=q(f);H(U,Gp,*AU(2,{},'kfv',_n(),b));AD(f,'kfv',csid=f'agent-ao-{g}');e,K=EQ(_J(f,a))
  assert K==Ok and e[L]==k
 a=_z;E=AG(J/'ss_ws');B,g=p(a,T);H(g,IQ);u=DB(a,B)
 assert A6(u,a)==Tb
 H(g,2,Kv,*AU(3,{},'kbr',_n(),b),*_E(5,'zc','kfB',_a),*D1(7,m(),'kdz',AJ(),c),*_E(9,'zT','kbP',h));AD(a,'kbr');Am(u,E,a,FR)
 assert i(a)[FA]==c
 Aw(Rq(u,a),'zT');_q=Cq();_k=S7(_q);X(_k,_q,'uy',Y('kfM','uy','zaP',_q,b));_d=SM(_q);_c=_m(_q,_k);aa=[]
 def n(a,b,c):d=Kb('rc-dis',O('zaE'),'t-rc-2',E0,0,DE,_q,_a);N(_k,_e('t-rc-2'),d);e=to._probe_disabled_transcript_fingerprint(EX(_c),slot=_q,host=V,home=J);SU(aa,to._write_disabled_sidecar(_d,e));return BF
 assert _S(_c,_q,I,n)==AA and Se(GK(_d))and S5(_c,_q)==[]
 j=A2;g=_Q(j,ED);a=D([BJ(Z(k,'c-I'))]);X(g,j,'uk',B2('kau',A7,P()),B1('kau',a,b),Y('kbM','uk','ze',j,_a));H4(g,j);d=AN;h=_Q(d,G6);X(h,d,'t-open-1');u=_m(d,h)
 assert _S(u,d)==Tb
 DO();N(h,Al('still in t-open-1'))
 assert TL(u,d)
 G8();N(h,Y('k3','t-open-1','za',d,c));a=S5(u,d)
 assert a==[]
 u=B3;a,_=SE(u,Hh(C,F,S,b));l=_J(u,a)
 for a in(P(C),P(C,'new_'+OH),P(I,Oc),P(I,Lm)):
  c={**l,Ae:S6(a)}
  assert Ca(c)
 g=Dq;c,f=q(g);k=[DJ(1,CI),*Rw(P(),'m0',Z(),b)];u=4
 for h in TI(1800):SU(k,BS(u,An,{},f'f-{h}'));SU(k,_P(u+1,{G:M,FO:'invalid argument'},_a));u+=2
 N(f,*k);a=FC.monotonic();u=B8(_J(g,c),**y(l=A));b=FC.monotonic()-a
 assert CX(Nv(u))and Nu(u)==()and b<0.8
def test_nested_ident():
 from contextlib import contextmanager as Nf;D3();b,l,c,a,u=Rm();e=BO('56');O=BO('78');j=Cj+'32-b';k={K:e,B:j,Ax:A}
 for d in({Fx:A,Ag:[BJ(k)]},{'is_error':A,F9:k},{G:M,BL:k},{'Err':AI(k)}):
  n=D(d)
  assert Sq(n)and St(n)and Gl(d)==''and Gl(n)==''
 o=_z;U=AG(J/'fe_ws');L,s=q(o);H(s,Gk,*Rw(P(),'kdA',{Fx:A,Ag:[BJ(k)]},c));_q=_J(o,L)
 assert EQ(_q)==({},_f)
 Am(_q,U,o,E6);s=Cq();r,g=p(s,l);H(g,'turn',*BR(2,m(),'kfu',_n(),a),*SG('zY','keS',a),*D1(6,m(),'kv',AJ(),a),*_E(8,'zp','kbb',a));Fq(r,s,'zp');n=A2;d=_Q(n,Cp,l);X(d,n,'uR',B2('k4',BW,m()),B1('k4',_n(),a),Y('kfG','uR','zu',n,a),B2('kav',Cx,m()),B1('kav',AJ(),a),Y('ken','uR','zH',n,a));ET(d,n,'zH');k=AN;h,T=q(k);H(T,IQ,*Rw(P(),'keT',Z(),c),*AU(4,{},'kaC',_n(),a));b=_J(k,h);f={**b,Ae:S6(P(O,EH))};E7(f)
 assert Cg({**b,Ae:S6(Dm())})
 f=B3;o=_Q(f,ED);X(o,f,'uaI',Y(_1,'uaI','zc1',f,c));g=_m(f,o);d=U0
 @Nf
 def _0(*_a,**_kw):
  raise TJ(K9)
  yield
 DO();F8(_0)
 assert TL(g,f)
 F8(d);G8();N(o,_e('um'),Y('kfz','um','zf',f,a))
 assert _S(g,f,I,lambda a,b,c:GW)==BT
 Aw(_g(g,f,V),'zf');N(o,_e('ud'),Y('kfr','ud','zay',f,u));DO();F8(_0)
 assert TL(g,f)
 F8(d);G8();b=S5(g,f)
 assert b==[]
 u=Dq;E,b=p(u,c,I,e,j);H(b,'pJ',Cu(2,_B(AM,Dm(),'sw-b'),SC({},N3)),_P(3,Z(e,j),c),_P(4,_n(),c),*_E(5,'zg','keU',a));Fq(E,u,'zg',**y(e=e,a=j));l=IB('uv run --group db --group test pytest tests/test_pkg_groups.py');r=IB('uv run --group web --group test pytest tests/test_pkg_groups.py')
 assert l[Fv]and r[Fv]and set(l[Fv]).isdisjoint(set(r[Fv]))
 a=_y(l,I,NW+'pkg_groups'+Pl+'one - assert 0\n1'+Q6+'2s\n',C5,'sf',1000.0);Dn(a,BD);h=_y(r,I,Ll,BN,'sf',1015.0);Dn(h,_j)
 assert w(h[AW])
 a=_y(l,I,Ll,BN,'sf',1025.0);Dn(a,_j)
 assert a[AW]==25.0
 a=W(Tt);F=AG(J/'um_ws');z,l=q(a);H(l,KF,*Rw(P(),'keV',Z(e,j),c));l.chmod(438)
 try:
  b=_J(a,z)
  assert EQ(b)==({},Pb)and FB(b,F,a)==Df
 finally:l.chmod(384)
def test_codex_rejec():
 D3();T,k,u,d,h,_h=Rr();e=BO('67');l=Cj+'33-b';b=_z;r=_Q(b,Cp,k);X(r,b,'uS',B2('k5',AL,IR),B1('k5',_n(),u),Y('kaK','uS','zd',b,d),Al(Bp*16384),B2('k6',Cx,m()),B1('k6',AJ(),h),Y('ka0','uS','zj',b,_h));_k,_=As(r,b,4096);BQ(_k,'zj');s=Cq();j,_q=p(s,k);H(_q,'p5',*AU(2,{},'k7',_n(),u),*SG('zl','kbc',d),Dv(6,'y'*16384),*D1(7,m(),'k8',AJ(),h),*_E(9,'zs','kbd',_h));n,_=Aj(j,s,I,4096);BQ(n,'zs');g=A2;c=_Q(g,ED);a={Ag:[T1(AJ()),T1(SO())]};X(c,g,'uz',B2('kbN',A7,P()),B1('kbN',Z(e,l),u),B2('kaw',Cx,m()),B1('kaw',a,d),Y('kfH','uz','zB',g,h));H4(c,g);f=AN;o,_f=p(f,k);H(_f,'turn',BS(2,An,{},'kaL'));_d=DB(f,o);D,z=SF(_d,f)
 assert D==[]
 N(_f,_P(3,_n(),u),*SG('zm','kp',d));AD(f,'kaL');a,K=Bc(_d,f,z,A)
 assert a==[]and Q(K[AC])
 n=B3;a,F=p(n,k);EV(4096);H(F,'pai',Dv(2,'z'*8192),*AU(3,{},'kad',_n(),d));B=_J(n,a);AD(n,'kad')
 for C in(Dm(),P()):
  assert Ca({**B,Ae:S6(C)})
 EV();j=Dq;L,u=p(j,I,{B4:D8,Do:h},e,l);H(u,Gp,*AU(2,{},'ky',_n()));E=_J(j,L);AD(j,'ky',DD,l)
 assert EQ(E)==(i(j),Ok)
 l=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert Q(AQ._is_group_writable_to_others(l))and GO(Cs,{})==(A,'',M)and GO(DZ,At(DD))==(A,'',M)and GO(AL,{})==(A,'',A)
 c=W(Tt);o=_Q(c,G6);X(o,c,'uA');S=_m(c,o);O=SM(c);DO()
 for _ in TI(5):
  assert TL(S,c)
 assert Sl(GK(O))
def test_concurr_stop():
 import shutil;from contextlib import contextmanager as CY;D3();r=Dt();f,k,o,z=Rz();A3(f,15);l=BO('89');n=Cj+'34-b';c=_z;d=S7(c);X(d,c,'uB',Y('kax','uB','zb',c,o));e=_m(c,d);a=U0;b=to._disabled_sidecar_lock
 @CY
 def s(*_a,**_kw):
  raise TJ(K9)
  yield
 DO();F8(s)
 assert TL(e,c)
 F8(a);G8();Rx(LT,s);d=_g(e,c,V,Pc)
 assert d==[]
 Rx(LT,b)
 assert _S(e,c,d)==Tb and d==[]
 d=A2;a,g=p(d,k);H(g,'pah',*S9('zZ','kdB',o));DO()
 assert A6(Aq(d,a,Nj+'-old'),d)==EF
 u=SR(g)/Le;shutil.copyfile(g,u);FQ(u,g);G8()
 assert _g(Aq(d,a,Nj+'-new'),d,B6,Tb)==[]
 f=AN;d=AG(J/'ab_ws');a,E=SE(f,Hh(C,F,r,k));H(E,'pC',*Rw(Dm(),'kaD',Z(l,n),o),*AU(4,{},'kaM',_n(),z));AD(f,'kaM',DD,n);Am(_J(f,a),d,f,FR);h=i(f)
 assert h[L]==l and Q(h[AB])and h[Dz]==Ea and h[HJ]==f'{l}:{n}'
 e=B3;c,j=SE(e,Hh(C,F,r,k));EV(4096);H(j,'pe',Dv(2,'q'*8192));d=_J(e,c)
 for B in(Dm(),P()):
  assert Ca({**d,Ae:S6(B)})
 EV()
 for a in({F9:Z(l,n),Ag:[T1({G:M,HP:A,K:l})]},Ep({G:M,HP:A,K:l},Z(l,n))):
  k=D(a)
  assert Sq(k)and St(k)and Gl(a)==''
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)and GO(DF+'record_result',{})==(A,'',M)and GO(DF+Ox,{})==(A,'',A)and GO(AL,{E1:'a1'})==(A,'',M)
 for a in(Nh+PP+'ed '+QE,Nh+PP+'ing '+QE):
  b=_y(a,S,NW+'demo'+Pl+'x - assert 0'+Ph,C5,'so')
  assert b[_l]==_f and b[Dc]==NM
def test_aba_rebin():
 D3();L,d,c,u,l=Rm();k=_z;g,a=p(k,c);H(a,'pal',*BR(2,RE(),'kf0',Qq(C,(Cj+'35-b')),c),*SG('zc5','c-b',c),*BR(6,RE(),'kf1',Qq(C,F),c),*_E(8,'zbF','c-a',c));Fq(g,k,'zbF');e=Cq();h,b=p(e,d);EV(4096);H(b,'huge',Dv(2,'w'*8192),*AU(3,{},NE,_n(),c));f=_J(e,h)
 for e in({**f,Ae:_B(EG,{})},{**f,Ae:_B(B7,At(Co))}):
  assert Ca(e)
 EV();e=A2;z,b=p(e,d);N(b,{E:Da,Ec:I5},Dg(SC({},'kdC'),_B(Ad,Du('echo hi'),'kdD')),{E:FM,_U:EM,Gc:c,Ag:D(_n())})
 assert EQ(_J(e,z))[1]==Ok
 g=AN;b,e=SE(g,{B4:D8,Do:u});H(e,'pF',*AU(2,{},'k9',_n(),c),*SG('zq','kbe',l));Fq(b,g,'zq');h=D(Ep(Z(C,'c-U'),Z(C,'c-V')))
 assert Sq(h)and St(h)
 b=_y(['env',CK,'-c',Nh+'one.py # expected '+QE],S,NW+'one'+Pl+'one - assert 0'+Ph,C5,'sg')
 assert b[_l]==_f and b[Dc]==NM
 j=B3;a,b=p(j,d);H(b,'ps',Cu(2,_B(EG,{},'kbf'),SC({},'kbs')));f=_T(Fs(j,a,{},'kbs'))
 assert f[EC]==EK and f[Bd][B]==F
 for b in('path=/tmp/evil pytest tests/test_a.py',Q3+'; '+CT,P6+Q3+' && '+CT,Of+Q3+Hc+CT):
  assert QI(b,S,'sz')[_l]==_f
 a=_y(CW+'-s --cov-fail-under=90 tests/test_meta.py',S,PZ+' in 0.02s\n5'+OB+'40s\n',C5,'sh')
 assert a[_l]==_f and a[Dc]==Ho
def test_conflic_mcp():
 d=AF;k=Hr;a=Ep(Z(),Z(d,Ii))
 assert t(AT(Gl(Ep(Z(),Z())),BZ))and w(AT(Gl(a),BZ))and w(AT(Gl(D(a)),BZ))
 c={L:C,B:F,AB:M,Cm:z,FA:k};a=_z;V,T=q(a);H(T,'pG',*D1(2,m(),'kcg',AJ(),k),*AU(4,{},NE,_n(),(Hq)));AD(a,NE);_c=Sp(a,V);b,_=A0(Nv(_c),{**c,Cm:a},A,a,Nu(_c))
 assert t(b)and Q(b[AB])and b[Dz]==Ea
 b=[{**a,Jj:F}for a in Nu(_c)];f,_=A0([],{**c,Cm:a},A,a,b)
 assert t(f)and Q(f[AB])and f[Dz]==Ea
 _,c,g,a=SL({L:d,B:'c-z',NN:A,HK:A,Jm:A},f'{C}:{F}{HT}')
 assert Q(c)and QS(a)and Si(g,HT)
 _,a,e,b=Dw({L:C,B:F,NN:M,HK:M,JY:M,GB:M,GE:M},Co,g,C,F,c,**y(I=A))
 assert Q(a)and QS(b)and Si(e,HT)
 g='cdx36r';u=J/'r36h';h=u/HY/Gg;AG(h);d=h/('rot1'+Oh);e=h/('rot2'+Oh)
 for a,f in((d,'old '+OG),(e,'rewritten '+OG)):X(a,g,'t-dis',B2(Ty,'exec_'+Ta,{'cmd':f'{Nh}dis.py -q # {f}','workdir':S}),B1(Ty,'Process exited with code 0\nOutput:\n1 pass'+Ne))
 W={BY:G2,Fe:j(d).st_ino,Fd:j(d).st_dev,BU:0,GC:j(d).st_size,LO:A,Lk:j(d).st_size,J8:'deadbeef'*4};f=Ct(R(e),g,W,home=u)
 assert t(f)
 U,Y=f
 assert U==[]and Y[GC]==j(e).st_size
 f=Cq();a,b=q(f);H(b,'pah',*S9('zco',IF,k));d=j(b).st_ino;e=SR(b)/Ld;H(e,'pu',*S9('zco',IF,k));FQ(e,b)
 assert j(b).st_ino!=d
 u=Bc(_J(f,a),f,{BY:G2,Fe:d,Fd:j(b).st_dev,BU:0,GC:200,LO:A,Lk:200,J8:'cafebabe'*4})
 assert t(u)
 a,c=u
 assert a==[]and c[GC]==j(b).st_size
 P=D({Fx:A,'padding':Bp*620000,Ag:[BJ(Z())]})
 assert Sq(P)and St(P)
 h=QK(D(Qb({K:C,B:Jn})),F,A)
 assert t(h)and h[B]==Jn and Q(h[GE])and Q(h[GB])and QS(h['_bound_ok'])and w(QK(D(Qb({K:C,B:123})),F,A))and w(QK(D({G:A,Cy:A,B:F,Eu:{K:C,B:Jn}}),F,A))
 a=JD();E=_y(O('zc9'),S,(Dx*16000+Jg),BN,'sF');b=JD()-a
 assert E[_l]==_j and E[IA]==1 and b<0.15 and Hd('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'and Hd("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")==NO and Hd('UNITARES_OPERATOR_TOKEN="unterminated\n')==''and Hd('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
 d=AG(J/'symh');c=J/'dotc';(c/Gg).mkdir(parents=A);Rg(c,448);Rg(c/Gg,448);(d/HY).symlink_to(c);a=d/HY/Gg/('sym_sess'+Oh);N(a,DK('sym-slot',S));Re(a);b=to._open_trusted_codex_jsonl_fd(R(a),home=d)
 assert t(b)
 hP(b)
def test_codex_home():
 D3();n=BO('3');l=IX;c=Hr;b=Hq;Y=Dt();a='cdx37c';e=J/'r37h';f=e/HY/Gg;AG(f);d=f/(IF+Oh);X(d,a,Bk,B2(QQ,BW,RE()),B1(QQ,Qh(C,Gw),c),B2('4',Cx,m(Cf)),B1('4',{Cy:A,G:A,K:C,B:Cf,Eu:{K:C,B:Gw}},c),BG(Hg(a,Bk,{E:FE,Ce:'test-c1',_U:E0,FX:Nh+'api.py',FL:0,Gb:DE}),b));Re(d);g=Kc(d,a,e,**y(h=C,d=Cf))
 assert t(g)
 a,d=g
 assert a==[]and Q(d[AC])
 e='{"isError": true, "structuredContent": '+Ua()+', "content": [{"type": "text", "text": "'+Pb+' mid-string...'
 assert Sq(e)and St(e)
 d,g=q((_z));a=d/Eb/FN/'3';AG(a);e=a/FK;BI(e,{Fx:A,F9:Z()});f=_P(3,f'{Hf}{e}.\n\n'+Ua())
 assert w(Fy(f,R(g)))and w(LB(f,R(g)))
 for u in(In,'stepless_shifted'):
  d=f'{z}-r37-dis-{u}';AX(d,l);U,f=q(d)
  if u==In:H(f,OG,*S9('d3',IF,c))
  else:N(f,{E:Da,Ec:'short'},Dg(_B(Ad,Du(O('d3')),IF)),Dh(IJ(c)))
  k=De(d,U);DO()
  assert A6(k,d)==EF
  h=SR(f)/'transcript.jsonl.rewritten'
  if u==In:H(h,10,OG,*_E(11,'d3',IF,c))
  else:N(h,{E:Da,Ec:'much longer shifted prefix padding'},Dg(_B(Ad,Du(O('d3')),IF)),_P(I,IJ(c)))
  FQ(h,f);G8();g=_g(k,d,B6,Tb)
  assert g==[]
  if u==In:
   H(f,13,'p0',*_E(14,'zb1','c2',b))
   assert TO(k,d,g)and CX(g)and g[0][Dp][AZ]==BX('zb1')
 e=Cq();f,L=SE(e,Hh(C,F,Y,l));d=Dm();H(L,'p2',BS(2,AM,d,'kcC'));F6(E9(e,f,d,'kcC'));a=E9(e,f,P(n,EH),'kcC');g=_T(a)
 assert g[EC]==_v and'does not match the evicted slot owner'in g[Go]
 Am(_J(e,f),e,Df);_9('binding_activity.is_idle',lambda*a,**b:A);h=A2;d,T=p(h,l);H(T,'pw',*AU(2,{},'kx',{HP:A,K2:Ls},c));a=AG(J/'idle6_ws');Am(_J(h,d),a,h,E6)
 assert i(h).get(AB)is not A
 j=AN;u,b=p(j,l);H(b,'px',*AU(2,m(),'kch',_n(),c));a=E9(j,u,P(n,EH),'kaN');E7(a);F6(E9(j,u,Dm(),'kae'))
 assert (AF)!=n
 for a in(['env',CK,'-c','OUT='+Oe+'x.py; '+Nh+UM],['env','OUT='+O9+'x.py',CK,'-c',Nh+UM]):
  assert QI(a,S,'sa')[_l]==_f
def test_idless_agy():
 D3();k=AF;n=Cj+'38-b';o=IX;c=Hr;d=Hq;V=LL;b=Dt();h=_z;f,g=p(h,o);H(g,'pak',Cu(2,S6(Dm()),_B(An,{})));e=Fs(h,f,{});a=_T(e)
 assert a==BV and Bd not in a
 u=Cq();f,g=SE(u,Hh(C,F,b,o));H(g,'pN',BS(2,AM,Dm()));e=E9(u,f,Dm());F6(e);h,a=q((A2));T=_P(3,{G:A,K:k,B:n,Ax:A,OM:'file:///'+OM+PC},c);j=Fy(T,R(a));l=LB(T,R(a))
 assert t(j)and j[L]==k and t(l)and l[L]==k
 e=AN;Y,u=p(e,o);l=Y/Eb/FN/'3';AG(l);U=l/FK;BI(U,_n());H(u,'pK',*AU(2,{},'kcD',f'{Hf}{U}.',c),*SG('sp_ref','kga',d));AD(e,'kcD');f=DB(e,Y);z=SF(f,e)
 assert t(z)
 a,g=z
 assert a==[]and Q(g[AC])and Si(g[M5],HT)
 j=AG(J/'sp_ref_ws');Am(f,j,e,FR);l=i(e)
 assert Q(l[AB])and l[Dz]==Ea
 j=Qa(C,F,CJ);S=Qa(C,F,{Eh:F1,G5:M,CL:KQ})
 for a,b in((j,S),(S,j)):
  W=D(a)+Dx+D(b);l=AE(W);h=AT(W,Co)
  assert t(l)and Q(l[GB])and QS(l[JY])and t(h)and Q(h[GB])and QS(h[JY])
  _,e,f,g=Dw(h,Co,f'{C}:{F}{HT}',C,F,A,**y(I=A))
  assert Q(e)and QS(g)and Si(f,HT)
 u='codex-r38-evict-under-'+OT;f=J/'r38h';g=f/HY/Gg;AG(g);l=g/('c5'+Oh);X(l,u,'uao',B2(NA,A7,P()),B1(NA,Z(k,n),c),B2('kcZ',AL,m()),B1('kcZ',_n(),d),B2('kbO',BW,RE()),B1('kbO',Qh(C,F),d),BG(Hg(u,'uao',{E:FE,Ce:'cmd-c5',_U:E0,FX:Nh+'c5.py',FL:0,Gb:DE}),V));Re(l);h=As(l,u,f)
 assert t(h)
 a,g=h
 assert a==[]and Q(g[AC])and Si(g[M5],HT)
 g=B3;b,e=q(g);H(e,'pd',*D1(2,m(),'keW',AJ(),c),*AU(4,{},'kf2',_n(),d));f=Sp(g,b);a=RK(g,V)
 assert w(Sz(f,a,g,Nu(f))[0])
 n=Dq;e,a=p(n,o);f=AP;H(a,'pah',A4(2,O('rep'),Ty),{Ba:3,E:FM,_U:EM,Jy:c,Gc:c,Ag:f});b=De(n,e);DO()
 assert A6(b,n)==EF
 H(a,4,'pO',A4(5,O('rep'),'keo'),{Ba:6,E:FM,_U:EM,Jy:d,Gc:d,Ag:f});G8();N=Rq(b,n)
 assert CX(N)and N[0][Dp][AZ]==BX('rep')
def test_csid_misma():
 D3();f=AF;n=Cj+'39-b';u=Cj+'39-c';l=IX;d=Hr;o=Hq;g=LL;z=Dt();e=_z;c=FW(e,C,F,PJ+'-host',l);X,_=SE(e,c);a=_J(e,X)
 for b in(_B(EG,{}),_B(EG,P()),_B(B7,At(Co)),_B(B7,At(Co,P()))):
  assert Ca({**a,Ae:b})
 k=Ss(Qc(f,n,DI))
 assert t(k)
 k[FH]=d
 assert w(A0([(k,{A5:Co})],c,A,e)[0])
 k=Cq();a,e=p(k,l);H(e,'short',*S9('ip_dis',IF,d));Y=j(e).st_ino;c=De(k,a);DO()
 assert A6(c,k)==EF
 a=[D(DJ(1,Iz*1024)),D(A4(2,O('ip_dis'),IF)),D(Cv(3,d))]
 with open(e,'w',encoding=FG)as b:b.write(H7(a)+Dx)
 assert j(e).st_ino==Y
 G8();a=_g(c,k,B6,Tb)
 assert a==[]
 e=AT(D(RR(C,F)),**y(v=F,N=D6))
 assert t(e)and QS(e['_bound_ok'])
 _,a,k,b=Dw(e,D6,f'{C}:{F}{HT}',C,F,A)
 assert Q(a)and QS(b)and Si(k,HT)
 h=D(_n());c=A2;U,S=p(c,l);H(S,'pS',*BK(2,K8,{NB:'stale'},'kdE',D({Ag:[T1({G:A,'results':[{E3:'past note',Ag:h,AV:h}],BL:{Dp:h}})]}),d),*SG('zbJ','kdF',o));b=DB(c,U);T=AG(J/'ssm_ws');Am(b,T,c,E6);e=SF(b,c)
 assert t(e)and CX(e[0])and QS(e[1][AC])
 c=AN;e,f=q(c);H(f,'pm',*D1(2,m(n),'r1',AJ(C,n),d),*AU(4,{},'sy-r',h,o));AD(c,'sy-r',DD,n);a=Sp(c,e);b={L:C,B:u,AB:M,Cm:c,FA:g,Qs:1}
 assert w(Sz(a,b,c,Nu(a))[0])
 N(f,*D1(6,m(u),'r3',AJ(C,u),o));k=Sp(c,e);g,_=Sz(k,RK(c,l),c,Nu(k))
 assert t(g)and g[B]==u and g[Qs]==1
 a,b=Sz(k,g,c,Nu(k))
 assert w(a)and Q(b)
 e=B3;f,b=q(e);a=f/Eb/FN/'3'/FK;F6(E9(e,f,P(),'kbt'));H(b,'pn',*Rw(P(),'kbt',f'{Hf}{a}.',d));c=Sp(e,f)
 assert Q(SZ(c))and Sj(c)==[]
 E7(E9(e,f,P(),'kbu'));b=Dq;K,Z=q(b);H(Z,'pf',Cu(2,_B(EG,m(),'kf1'),SC({},N3)),_P(3,Qa(C,F,CJ),d),_P(4,h,d));a=Sp(b,K);E,W=Sz(a,RK(b,l),b,Nu(a))
 assert w(E)and Q(W)and z
def test_partial_eof():
 D3();b=IX;d=Hr;k=Hq;c=_z;z,a=p(c,b);H(a,'partial',BS(2,An,{},'kep'))
 with open(a,Tu)as e:e.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 a=_T(Fs(c,z,{}))
 assert a==BV and Bd not in a
 for c in(CW+'-o log_file=tests/test_log.py tests/test_a.py',CW+'--override-ini=log_file='+Oe+'log.py tests/test_a.py'):
  assert QI(c,S,'sd')[_l]==_f
 e=Ev;j=IS(Cw(e))
 assert j==E2
 _R(j,b,Ab(e));f,E=q(e);H(E,'pP',*S9('zbW','kfC',d));c=Rq(DB(e,f),j)
 assert CX(c)and c[0][Dp][AZ]==BX('zbW')
 c=Cq();u,e=p(c,b);H(e,'pW',*S9(Bk,IF,d));g=De(c,u);f=Rq(g,c)
 assert CX(f)
 H(e,4,'pT',*_E(6,'zbK','c2',k))
 assert A6(g,c,f)==Tb
 H(e,8,'pX',*_E(9,'zbS','c3',k))
 assert TO(g,c,f)
 Aw(f,Bk,'zbS');g=A2;u,a=p(g,b);H(a,'p8',*JJ(2,Og+Nh+'mw'+Po,'keX',d))
 assert _g(_J(g,u,['/tmp/x','/repo']),g,B6,E5)==[]
 e=AN;c,f=p(e,b);H(f,'pY',*BK(2,K8,{NB:'q'},'ssm',f'{Hf}{(c/Eb/FN/'3'/FK)}.',d),*SG('zah','keY',k));h=Aj(c,e)
 assert t(h)and CX(h[0])and QS(h[1][AC])
 Rx('MAX_WITHHELD_LEDGER_BYTES',128);a=Fi(J)/Ky
 for B in TI(4):to._append_withheld_ledger(home=J,agent_uuid=C,host=V,verdict={'runner':HX,Dc:GY,Im:f'r-{B}',AZ:[]})
 assert Nb(a)and Nb(Path(f'{a}.1'))
def test_split_onboa():
 from contextlib import contextmanager as Cb;Fr();e=Dt();u=El();j=A3(u,60);_d=A3(u,20);W=(u-EE(20)).replace(**y(u=960000)).isoformat();d=A3(u,10);f=BO('91');k=_z;b,h=p(k,j);g=b/Eb/FN/'3'/FK;H(h,'pam',*Rw(Dm(),'kf3',f'{Hf}{g}.',_d),*SG('zw','kga',d));a=Aj(b,k)
 assert t(a)and a[0]==[]and Q(a[1][AC])
 a=FW(z,C,F,e,W);h=QK(D(AJ()),F,A)
 assert t(h)
 h[FH]=_d;h[Jf]=A;h[LR]=A
 assert w(Ri([(h,RZ())],a)[0])
 a=[{PN:1,PO:1,'objs':[_n()],Jj:F,Lq:M,'step_at':W}];k,_=A0([({**h,'_'+PN:2,'_'+PO:2},RZ())],{L:C,B:F,AB:M,BY:2,Cm:z,FA:j},M,z,a)
 assert t(k)and QS(k[AB])
 h=D(Ep(Qr(f),Z()))
 assert Sq(h)and w(AT(h,BZ))
 G=D(Ep(Qr(C),Z()));h=AE(G)
 assert t(h)and Q(h[GE])and QS(h[HK])
 k=AT(G,BZ)
 assert t(k)and Q(k[GE])and QS(k[HK])
 h=Cq();a=AG(J/'idle_re_ws');_R(h,j);k=BP()/'binding-activity'/f'{h}.json';Sm(k);II(k,{L:C,B:F,'last_active':1.0});Sn(h,(1.0,1.0));u=sl.resolve_proof_session_file(h)
 assert t(u)and Q(Rl(u,h))
 b,e=q(h);H(e,'p3',*D1(2,m(),'kbg',AJ(),_d));K=Ac(h,b,DG,{},'cws-idle');V=_T(K)
 assert V[EC]==EK and V[Bd][B]==F
 Am(K,a,h,FR)
 assert QS(Rl(u,h))
 _h=A2;a,k=q(_h)
 def l(step0,tag):return[DJ(step0,f't-{tag}'),{Ba:step0+1,E:DR,HN:[{Ce:f'c-{tag}',Ak:Ad,Nz:{Jv:f'{Nh}{tag}.py -q'}}]},{Ba:step0+2,E:FM,_U:EM,Ag:f'{QD}{_d}{DL}{_d}\n{BC}{TR}'}]
 u=DB(_h,a);A8(k,''.join(D(a)+Dx for a in l(1,Cf)));Re(k);_,b=Bc(u,_h,I,A,**y(f=A));A8(k,''.join(D(a)+Dx for a in l(1,Gw)));e,h=Bc(u,_h,b,A)
 assert e==[]
 N(k,*l(4,'c'));a,_=Bc(u,_h,h,A);BQ(a,'c');f=SH();Sm(f)
 def n(tag):c=Kb(f'id-{tag}',f'{Nh}{tag}.py -q',code=0,output=DE,thread_id=_h,timestamp=_d,turn_id=f'turn-{tag}');return[DK(_h,S),{E:Gm,I4:{E:ME,Db:f'turn-{tag}'}},c]
 Ay(f,''.join(D(a)+Dx for a in n(Cf)));_,a=As(f,_h,**y(f=A));A8(f,''.join(D(a)+Dx for a in n(Gw)));b,e=Ct(R(f),_h,a,A,J)
 assert b==[]
 N(f,_e('uaL'),Y('id-c','uaL','c',_h,d));a,_=Ct(R(f),_h,e,A,J);BQ(a,'c')
 for a in(Nh+"a.py -k 'x\n<<EOF\n' ; echo '1"+Op+"1s'",Nh+'a.py <<EOF\nunterminated',Nh+"a.py -k 'unclosed_quote",Nh+'a.py <<EOF\n$(echo subst)\nEOF'):
  X=IB(a)
  assert Q(X[M4])
  b=_y(X,slot=z)
  assert b[_l]==_f
 e=AN;P=AG(J/'wh_ws');u,k=p(e,j);H(k,Gp,BS(2,DG,{},Pd))
 with k.open(Tu)as a:a.write(b'{"type":"GENERIC","step_index":3')
 assert Cg(Ac(e,u,DG,{},Pd))
 A8(k,'');f=D(DU);H(k,Gp,*BK(2,DG,{},Pd,f,_d),*SG('zb9','keZ',d));g=DB(e,u);Am(g,P,e,E6);b=SF(g,e)
 assert t(b)and CX(b[0])and QS(b[1][AC])and _T(Ac(e,u,DG,{},'cws-inj'))[Bd][B]==F
 N(k,*BK(6,DG,{},'cws-inj',f,d));Am(g,P,e,FR);U=i(e)
 assert Q(U[AB])and U[Dz]==Ea
 b=Tm+'.r41.dot';d=Tm+'_r41_dot';_R(d,j,Ab(b));a,O=q(b);N(O,*l(1,'dis_dot'));T=De(b,a)
 @Cb
 def o(*_a,**_kw):
  raise TJ('lock busy')
  yield
 DO();F8(o)
 assert A6(T,d)==EF
 F8((U0));G8();N(O,*l(4,'en_dot'));a=Rq(T,d);Aw(a,'en_dot')
def test_stale_preto():
 Fr();c=Dt();n=El();r=A3(n,60);_q=(n-EE(20)).replace(**y(u=10000)).isoformat();g=(n-EE(20)).replace(**y(u=900000)).isoformat();l=A3(n,10);s=A3(n,5);d=BO('92');k=Cj+'42-b';e=BP()/('.agy-pretool-inject-stale_old'+U4);Sm(e);BI(e,{BY:1,Cm:'stale_old',I7:[]});a=F7()-(h3+120.0);Rf(e,(a,a));AD(z,'kh')
 assert Sl(e)
 h=KW();f=h/f"test-ledger-{'deadbeef'*4}.json";BI(f,{'scope:old':1.0});V=F7()-(jr+120.0);Rf(f,(V,V));b=to._resolution_ledger_path(h,'active-scope');LP(b,{'scope:live':F7()})
 assert Sl(f)and Nb(b)
 LP(b,{})
 assert Sl(b)
 h=_z;b,e=q(h);H(e,'p7',*Rw(P(),'m-a',Z(),r),*AU(4,{},Tz,_n(),_q),*_X(6,P(),NA,Z(d,k),l));AD(h,Tz);a=_J(h,b);j=B8(a);_f,_=A0(Nv(j),{},A,h,Nu(j))
 assert t(_f)and _f[L]==d
 for b in TI(80):AD(h,f'later-{b}',csid=k)
 T=J4(h);E=G7(T)
 for j in E[I7]:
  if j.get(Ey)==Tz:j[KL]=F7()-5000.0
 BI(T,E);b=B8(a);S,_=A0(Nv(b),{},A,h,Nu(b))
 assert t(S)and S[L]==d
 u=Cq();a,b=p(u,r);H(b,'pQ',A4(2,O('zbi'),'kfN'),_P(3,f'{QD}{l}{Gr}{u}/task-3\n',status=Ez),BS(4,AM,Dm(),'sw-b'),RQ(5,Fu,f'{JS}{l} sender={u}/task-3{JO}{u}/task-3{H9}{BC}{TR}</{Oo}'),_P(6,Z(d,k),s),*_E(7,'zaT','c-b',s));_s=De(u,a)
 assert TN(_s,u)
 b=Rq(_s,u);Aw(b,'zbi');a=A2;j,_h=p(a,l,I,d,k);H(_h,'paj',Cu(2,_B(AM,P(),'m-p'),_B(Ad,Du(O('z2')),'c-p')),_P(3,Z(d,k),l),_P(4,AP,s),A4(5,O('zaW'),'kbP'),_P(6,AP,s));_c,_=MJ(j,a,**y(h=d,d=k,r=JK(l),k=A));BQ(_c,'zaW');U=AN;n,S=SE(U,Hh(C,F,c,r));H(S,'py',BS(2,B7,At(BZ,Dm())));e=Ac(U,n,B7,At(BZ,Dm()));F6(e);E=B3;o,_f=p(E,r);H(_f,'pH');f=Ac(E,o,B7,At(DD,{_o:BF}));h=_T(f)
 assert h[Bd][B]==F
 u=Gt(E)
 assert u and u[-1][A5]==DD and u[-1][Oi]==F
 e=Dq;d=AG(J/'sl_ws');b,_a=p(e,r);N(_a,RL(),Dg(_B(DG,{})));a=Ac(e,b,DG,{})
 assert _T(a)[Bd][B]==F
 N(_a,Dh({G:A,A5:IV}));N(_a,RL(),Dg(_B(DG,{})))
 with _a.open(Tu)as c:c.write(b'{"type":"GENERIC"')
 assert Cg(a)
 a=[K for K in Sa(Sk(_a))if K!=b'{"type":"GENERIC"'];_a.write_bytes(b'\n'.join(a)+b'\n');N(_a,Dh(D(DU)));Am(_J(e,b),d,e,E6);c=W(Tt);o=JK(g)
 assert t(o)
 _c,a=q(c);AD(c,'kaO',last_step=2);H(a,'pan',*AU(2,{},'kaO',_n(),_q),*SG('zbA','keP',l));_p=Aj(_c,c,**y(r=o,m=o))
 assert t(_p)and[a[FX][AZ]for a in _p[0]]==F5('zbA')
 g=SH();X(g,c,'uZ',Ko(c,'uZ',m(),D(_n()),_q),Y('ka1','uZ','zbq',c,l));S,_h=As(g,c,**y(m=o))
 assert QS(_h[AC])and H2(S)==F5('zbq')
def test_noisy_step():
 Fr();T=Dt();a,h,e=_i(60,20);u=BO('93');b=KW()
 for a in TI(180):A8(b/f'noise-{a:03d}.txt',Bp)
 a=b/f"test-ledger-{'abcd1234'*4}.json";BI(a,{'s:old':1.0});c=F7()-(jr+120.0);Rf(a,(c,c));LF(b)
 assert Sl(a)
 AQ._agy_pretool_inject_dir().mkdir(mode=448,parents=A,exist_ok=A)
 for a in TI(200):(BP()/f'session-pad-{a:03d}.json').write_text(IR,encoding=FG)
 d=J4(Qw);BI(d,{BY:1,Cm:Qw,I7:[]});c=F7()-(h3+120.0);Rf(d,(c,c));b='pinned-10d-slot';f=F7()-10*86400.0;D=J4(b);BI(D,{BY:1,Cm:b,I7:[{Ey:'p1',A5:DD,KD:1,Iv:'tf',Oi:F,KL:f,QR:A}]});Rf(D,(f,f));AD(z,'kfI')
 assert Sl(d)and Nb(D)and CX(Gt(b))
 k=_z;AD(k,'pin-keep',pinned=A);U=P9+Bp*122
 for a in TI(600):AD(k,f'c-{a}',csid=U)
 a=J4(k)
 assert Nt(a)<=AQ._AGY_PRETOOL_INJECT_MAX_BYTES
 W=Gt(k)
 assert any(a.get(Ey)=='pin-keep'and Q(a.get(QR))for a in W)
 b,l=('session.r43',Tm+'_r43');n=IS(Cw(b))
 assert n==l
 a,c=q(b);d,Y=q(l);H(c,Cf,*S9('dot','d1',e));H(Y,Gw,*S9('und','u1',e));f,g=SF(DB(b,a),n);BQ(f,'dot')
 assert w(Bc(DB(l,d),n,g,A))
 K=Cq();b,S=q(K);H(S,Dl,*S9('zca','kdG',h),*BR(4,Qg(F),'kci',Qa(C,F,CJ)),*_E(6,'zc4',_1,e));c,_=Aj(b,K,bind_ts=I);BQ(c,'zc4');d=A2;l,g=p(d,h);L=Iz*600000;N(g,{E:Da,Ec:Bk},Dh(L),{E:Da,Ec:JU},Dg(_B(An,{})));a=Fs(d,l,{})
 assert _T(a)[Bd][B]==F
 N(g,Dh(_n()));k=Sp(d,l)
 assert Nu(k)and Nu(k)[0][JZ]==F
 N(g,Dh(L*3))
 assert Nt(g)>2097152
 c=Sp(d,l)
 assert not c.truncated_without_start and c.turn_fp==k.turn_fp and Nu(c)and Nu(c)[0][JZ]==F
 l=AN;P,n=p(l,h);N(n,RL(),Dg(_B(DG,{})));a=Ac(l,P,DG,{})
 assert _T(a)[Bd][B]==F
 N(n,Dh({G:A,A5:IV}));N(n,RL(),Dg(_B(DG,{})),Dh(DU),Dg(_B(Ad,Du(O('zbe')),'kbh')),Dh(IJ(e)));j=Aj(P,l)
 assert t(j)and QS(j[1][AC])and[a[FX][AZ]for a in j[0]]==F5('zbe')
 k=B3;d,f=q(k);H(f,5,'r',*_E(6,NV,'kaE',e));a,V=Aj(d,k)
 assert CX(a)
 g=f.with_suffix('.rot');H(g,'r',*S9(NV,'kaE',e));Re(g);FQ(g,f);a,b=Aj(d,k,V)
 assert a==[]
 c=f.with_suffix('.rot2');H(c,'r',*S9(NV,'kbi',e));Re(c);FQ(c,f);a,_=Aj(d,k,b)
 assert CX(a)
 c=Dq;b,a=p(c,h);H(a,'kw');F6(Ac(c,b,B7,B0(At(Co,m()))));F6(Ac(c,b,B7,B0(At(BZ,Dm()))))
 assert T and u
def test_refused_surfa():
 Fr();d,c,G,b=_i(60,30,10);e,h=(BO('94'),Cj+'44-b');n=D(_n());g=_z;k,f=q(g);H(f,Gp,*Rw(P(),I,Z(),c),BS(4,An,{}));a=Fs(g,k,{})
 assert _T(a)[Bd][B]==F
 N(f,_P(5,n,G));u=Sp(g,k)
 assert w(A0(Nv(u),{},A,g,Nu(u))[0])
 N(f,FS(6,K4))
 assert Cg(a)
 F6(E9(g,k,P()));f=Cq();u,d=p(f,c);H(d,'bg',Dv(2,'wait'),RQ(3,Fu,f'{JS}{G} sender={f}/task-1 priority=HIGH {Ag}=done\n</{Oo}'),BS(4,An,{}))
 assert _T(Fs(f,u,{}))[Bd][B]==F
 N(d,_P(5,n,b),*_E(6,'zbB','ke0',b));k=Aj(u,f,bind_ts=JK(c))
 assert t(k)and Q(k[1][AC])and k[0]==[]
 l=SH();X(l,z,'uaS');_,a=Ct(R(l),z,I,A,J);N(l,Al(('z'*9437184)),Eq(z,'uaS',P(),Ua(e,h),G),Y('kc0','uaS','zaz',z,b),Al('t'*4096));d,f=Ct(R(l),z,a,A,J,2048)
 assert Q(f[AC])and d==[]
 k,j=('session.r44',Tm+'_r44');u=IS(Cw(k));_R(u,c,Ab(k))
 assert Gu(Cw(k))[L]==C and Gu(Cw(j))=={}
 F6({Et:j,Ae:S6(SP())});g=_T({Et:j,Ae:S6(P())})
 assert g[EC]==_v and k in g[Go]and Em(u,Cf,EI,B6,**y(b=j))[_U]==FY
 g=A2;U,l=q(g);AD(g,'kd9',last_step=2);H(l,'ev',*AU(2,{},'kd9',n,G),*D1(4,{},'ke1',AJ(),b),*_E(6,'z9','ke2',b));k=Aj(U,g,bind_ts=JK(c))
 assert t(k)and Q(k[1][AC])and k[0]==[]
 k=AN;d,S=q(k);H(S,'who',*BR(2,{Ak:'peer'},'ro1',GP(e,h),G));a=Sp(k,d)
 assert Nv(a)==[]
 g=B3;E,d=p(g,c);H(d,'pak',Cu(2,SC({},'kea'),_B(AM,Dm(),'ke3')));a=Fs(g,E,{},'kea')
 assert Cg(a)
 l=Dq;d,g=p(l,c);H(g,Bk,BS(2,LC,{},Ig))
 assert _T(Ac(l,d,LC,{},Ig))[Bd][B]==F
 N(g,_P(3,RH()),DJ(4,JU),*BK(5,DG,{},Ig,DU,b));V=AG(J/'rc_ws');Am(_J(l,d),V,l,E6);f=W(Tt);a=_Q(f,ED,c,uuid=e,csid=h);X(a,f,'uaF',Eq(f,'uaF',P(),Ua(e,h),b),BG(Hg(f,'uaF',Fp('kcs',O('zba'))),G),BG(Hg(f,'uaF',Fp('kct',O('zao'))),b));ET(a,f,'zao',**y(e=e,a=h))
def test_ansi_strip():
 B9(J,Tr,token=I,pid=A);F,h,l,c=_i(60,20,10);e,n=(BO('95'),Cj+'45-b')
 for a in(CW+"--tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",CW+'-k $"foo" '+Oe+Qu):
  f=IB(a)
  assert Q(f[M4])and _y(f,slot=z)[_l]==_f
 assert Hd('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=M)==NO and Hd('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=M)==NO
 GU();AD(z,'keb');import hashlib;b=J4(z);j=SR(b)/f'.shard-{hashlib.sha256(b.name.encode(FG)).hexdigest()[0]}.lock'
 assert Nb(j)
 a=F7()-(h4+300.0);Rf(j,(a,a));AD(B3,'kec')
 assert Nb(j)
 d=_z;a,b=p(d,h);H(b,'fk');E7(Ac(d,a,B7,{_d:DD,HC:{DX:m(Ii)}}))
 assert MO(E8(Ee,DQ(d,DZ,{_d:DD,HC:{DX:m(Ii)}})))
 g=Cq();b=AG(J/'ns_ws');d,a=p(g,h);H(a,'ns',*BK(2,B7,At('mcp_unitares_start_session',Dm()),'ke4',Z(e,n),l),*SG('zcR','ke5',c));Am(_J(g,d),b,g,FR);f=Aj(d,g,bind_ts=JK(h))
 assert t(f)and f[0]==[]
 k=A2;b,f=q(k);H(f,Bk,*S9('zcz',Ig,l));E,C=Aj(b,k);BQ(E,'zcz');H(f,4,JU,*_E(5,'zcA',Ig,c));g,_=Aj(b,k,C);BQ(g,'zcA');d=AN;a=SH();X(a,d,'u0',GS(d,'u0',{Ak:'peer'},D(GP(e,n)),l),Y('kc1','u0','zaY',d,c));u,o=As(a,d)
 assert QS(o[AC])and H2(u)==F5('zaY')
 c=Tm+'_r45_gen';_R(c,h,Ab('session.r45.gen'));a=Ao(c);_,B=oh._read_cache_snapshot(J,c)
 assert Em(c,Cf,EI,B6,**y(b=c))[_U]==FY and scio.read_cache_generation_unlocked(a)==B[0]
def test_lossy_slot():
 import fcntl as _f;import hashlib;from _slot_from_stdin import host_session_id_from_payload as _c,raw_vendor_session_id_from_payload as _d;EA();b,s,n,e,g=Ry();_v=v();a=Ci+'bbb2222';k=Cw(Fa);c=IS(k)
 assert c==E2 and _c(k)==''and _d(k)==Fa
 _R(c,s,Ab(E2))
 assert Em(c,'ex',EI,EI,**y(b=_c(k)))[_U]==FY
 l=Tm+'_rev_123';L=Cw('session+rev+123');V=[];b=QG(l,'ex',EI,EI,Dd,lambda a,b,*c:(SU(V,b),{BL:Qm(C,Cf,F)})[1],_c(L),_d(L))
 assert b[_U]==BF and'host_'+OH not in V[0][DX]and Em(l,'ex',EI,EI,**y(b=l))[_U]==FY
 b=_z;f,j=p(b,s);d={BL:{Ag:[{E:AV,AV:'informational banner'},T1({G:M,HL:A,B:F,FO:KB})]}};H(j,'wr',*AU(2,m(),'ke6',f'{QD}{n}{DL}{n}\n'+D(d)),*SG('zn','ke7',e));Hj(f,b,bind_ts=JK(s));c=Cq();k,o=q(c);H(o,'pb',*S9('zai','kdH',n),*BR(4,Qg(Ln),'kdI',GP(C,Ln)),*BR(6,Qg(F),'kdJ',GP()),*_E(8,'z5','kdK',e));l,_=Aj(k,c);BQ(l,'z5');r=A2;_n,_h=q(r);_b=[DJ(1,'rn'),A4(2,O('renum')),Cv(3,n)];N(_h,*_b);u,z=Aj(_n,r)
 assert CX(u)
 r5=[{**a,Ba:a[Ba]+20}for a in _b];A8(_h,H7(D(a)for a in r5)+Dx);b,c=Aj(_n,r,z)
 assert b==[]
 b=SR(_h)/('transcript_rot'+Oh);A8(b,H7(D({**a,Ba:a[Ba]+100})for a in _b)+Dx);FQ(b,_h);d,_=Aj(_n,r,c)
 assert d==[]
 Dj(J6,C5);Dj(J3,Lo);Dj(J1,R(hQ()));Hl();z=AN;c,d=q(z);H(d,'gws');b=Ac(z,c,B7,B0(At(BZ,IR)));u=_T(b)
 assert u[EC]==EK and Sf(u[Bd][HC][DX],R)and EX(u[Bd][HC][DX])[B]==Lo
 DV(J6);DV(J3);DV(J1);DV(Hp);b=QI(PYO,S,'sq');Dn(b,_j);c=B3;d=_Q(c,Cp,s);X(d,c,'uap');U6(d,'{bad5\n');N(d,Y('kbQ','uap','za3',c,n));l=D4(d,c,E5)
 assert l==[]
 wl=[EX(K)for K in Sa(Az(BP()/KJ/Ky))if K.strip()]
 assert any(a.get(Dc)==FF for a in wl)
 N(d,_e('uav'),Ko(c,'uav',m(),D(RA()),e),Y('kbR','uav','zaI',c,g))
 assert QN(d,c,l)==AA
 Aw(l,'zaI');o=Dq;b,U=p(o,I,RF(e),_v,a);H(U,Bk,*_X(2,P(),'ke8',f'{QD}{n}{DL}{n}\n'+Ua()),*AU(4,m(),'ke9',f'{QD}{n}{DL}{n}\n'+D({G:M,HL:A,K2:'SESSION_NOT_FOUND',B:F,FO:Oy})));T=Fo(b,o,Tb,**y(e=_v,a=a));H(U,6,JU,*_E(7,'zac','kf4',g))
 assert ES(b,o,posts=T,**y(e=_v,a=a))==AA
 Aw(T,'zac');h=J/'agy-locks';h.mkdir(mode=448)
 for c in TI(25):
  j=h/f'inj-slot-{c}.json';f=K6(j)
  assert t(f)
  hP(f)
 W=[a.name for a in h.iterdir()]
 assert all(Sb(a,'.shard-')and Si(a,'.lock')for a in W)and QV(W)<=16
 a=h/('inj-timeout'+U4);b=hashlib.sha256(a.name.encode(FG)).hexdigest()[0];z=Sy(h/f'.shard-{b}.lock',h0|hT)
 try:
  _f.flock(z,_f.LOCK_EX|_f.LOCK_NB)
  assert w(K6(a,timeout_s=0.03))
 finally:hP(z)
def test_same_owner():
 EA();T,o,l,u,f,r=Rr();h=Nd+'7777-4777-8777-7777'+Oz;n=Ci+'777';e=_z;a=_Q(e,Cp,I,{Do:f,B4:Hv});X(a,e,'u2',H5(e,'u2',m(),D(AJ(C,F)),l),Y('kc2','u2','zap',e,u));ET(a,e,'zap');c=Cq();z,b=SE(c,{Do:f,B4:Hv});H(b,'own',*D1(2,m(),'kfa',f'{QD}{l}{DL}{l}\n'+D(AJ(C,F))),*SG('zbb','kfb',u));Fq(z,c,'zbb');d=A2;g=_Q(d,ED,I,RF(f),uuid=h,csid=n);X(g,d,'uT',Eq(d,'uT',P(),Ua(),l),Y('kbS','uT','zk',d,u));k=D4(g,d,Tb,**y(e=h,a=n))
 assert k==[]
 N(g,_e('uG'),Y('kbT','uG','zt',d,r))
 assert QL(g,d,k,h,n)==AA and[(a[K],a[Dp][AZ])for a in k]==[(h,BX('zt'))]
 b=AN;c=_Q(b,G6,o);X(c,b,Km);U6(c,'{corrupt\n');a=H3(b,Km,Ox,{},D(RH()),l);N(c,BG({E:I1,FJ:b,Db:Km,HD:{Ce:'paired-1',E:FE,FX:O('zbr')}},l),a,Y('paired-1',Km,'zbr',b,u));d=D4(c,b,E5)
 assert d==[]
 u=[EX(a)for a in Sa(Az(BP()/KJ/Ky))if a.strip()]
 assert u[-1][Dc]==FF and u[-1][Im]==FF and u[-1]['dropped_commands']==1
 U6(c,'{corrupt2\n');a=Ko(b,Km,m(),D(RA()),f);N(c,a,Y('kbU',Km,'zh',b,r))
 assert QN(c,b,d)==AA
 Aw(d,'zh');b=B3;c,a=p(b,o);H(a,'gwn')
 for a in(AM,A7):
  assert Ca(Ac(b,c,B7,At(a,P())))and Ca(Ac(b,c,B7,B0(B0(At(a,P())))))
 a=Nl+'47:delayed';Dn(S0(O(Bp),a,100.0),BD);b=Rt(O('y'),a,90.0)
 assert b[_l]==_j and w(b[AW])
 u=Rt(O(Bp),a,110.0)
 assert u[_l]==_j and u[AW]==10.0
def test_hook_slot():
 D3();U,d,n,W,g,S=Rr();c=Nd+'8888-4888-8888-888888888888';h=Ci+'888';E=v();a=OA+'c888';e=E2;_R(e,d,Ab(Ev));b=EB(['/bin/bash',R(ROOT/Dr/_q),FD,V],D(DQ(e,A7,P(),'kaf')),x,{**hJ,FP:x})
 assert Na(b)and Ev in SV(b)
 EB(['/bin/bash',R(ROOT/Dr/CS),FD,V],D(AH(e,'kaf',A7,P(),AI(Z(c,h)))),x,{**hJ,FP:x},check=A);b=i(e)
 assert b[L]==C and b[BM]==Ev
 j=_z;e,f=p(j,d);H(f,'mx');E7(Ac(j,e,B7,{_d:BZ,HC:{DX:P()}}));b=Cq();k=_Q(b,Cp,I,RF(g),uuid=c,csid=h);X(k,b,'u3',Eq(b,'u3',P(),Ua(),d),H5(b,'u3',m(a),D(AJ(E,a)),n));l=D4(k,b,Tb,**y(e=c,a=h));N(k,_e('uab'),Y('kc3','uab','z6',b,S))
 assert QL(k,b,l,c,h)==AA
 Aw(l,'z6');k=A2;o=_Q(k,ED,I,RF(g));X(o,k,'u4',Y('kc4','u4','zI',k,d),Eq(k,'u4',P(),D({G:M,FO:'transient'}),n));ET(o,k,'zI');u=Nl+'48:delayed-fail'
 assert S0(O('df'),u,100.0)[_l]==BD and S0(O('df'),u,90.0)[_l]==BD
 f=Rt(O('df'),u,95.0)
 assert f[_l]==_j and w(f[AW])
 f=Rt(O('df'),u,110.0)
 assert f[_l]==_j and f[AW]==10.0 and Q(gci._identity_call_mints_without_proof({Ak:'X'}))
 b=AN;F=AG(J/'nm_ws');o,j=q(b);H(j,'nm',*BR(2,{Ak:'X'},'kf5',{G:A,K:c,B:h,Cl:DI,Ax:A},n));Am(_J(b,o),F,b,FR);k=B3;e=_Q(k,G6,d);X(e,k,'u5',GS(k,'u5',{Ak:'X',Cz:'true'},D(Qc(c,h,DI)),n),Y('kc5','u5','z8',k,g));H4(e,k,bind_ts=JK(d));l=BP()/k9;AG(l);f=l/f"cursor-{'01234567'*4}.json";SN(f);u=l/'.disabled-shard-a.lock';A8(u,'');a=F7()-(hv+600.0);Rf(f,(a,a));Rf(u,(a,a));GJ(l)
 assert Sl(f)and Nb(u)
def test_bare_bind():
 D3();e,k,h,l,V,W=Rr();_c=Nd+'9999-4999-8999-999999999999';_b=Ci+'999';E=E2;_R(E,k,Ab(Ev));n,u=q(Fa);H(u,'bs');E7(MQ(Fa,n,m()));b,z=q(Ev);H(z,'pac');F6(MQ(Ev,b,m('c-q')));c=_z;f=AG(J/'sb_ws');d,a=p(c,k);H(a,'sb');T=LD(Sa(Sk(a)),truncated_at_start=M,transcript_path=R(a));AD(c,'kbv',turn_fp=T);N(a,Cu(2,_B(EG,Qg(F),'kaa'),SC({},'kbv')),_P(3,GP(),h),_P(4,{G:M,HL:A,FO:KB},l));Am(_J(c,d),f,c,FR)
 assert Bd not in _T(Fs(c,d,{},'kaP'))
 _a=Tm+'_conc'
 def o(_u,_p,*_r):
  a=Em(_a,Cf,EI,EI,Dd,lambda*a:{BL:Qm(C,Cf,F)},**y(b=Tm+'.conc'))
  assert a[_U]==BF
  return{BL:Qm(_c,Gw,_b)}
 c=Em(_a,Gw,EI,EI,Dd,o,**y(b=Tm+'_conc'))
 assert c[_U]==FY and L not in c
 e=Cq();a,f=p(e,k);_q=[DJ(1,'rw'),A4(2,O('zc6')),Cv(3,h)];N(f,*_q);u=De(e,a);c=Rq(u,e)
 assert A6(u,e,c)==Tb
 g=[DJ(1,'rw'),A4(2,O('zc7')),Cv(3,h)]
 assert QV(H7(D(a)for a in g)+Dx)==QV(H7(D(a)for a in _q)+Dx)
 A8(f,H7(D(a)for a in g)+Dx)
 assert TO(u,e,c)
 Aw(c,'zc6','zc7');b=A2;j=_Q(b,Cp,I,{Do:V,B4:Hv});X(j,b,'u6',H5(b,'u6',m(),D(AJ(C,F)),k),Eq(b,'u6',P(),Ua(_c,_b),h));u=D4(j,b,Tb);N(j,_e('uac'),Y('kc6','uac','zaq',b,W))
 assert QN(j,b,u)==AA
 Aw(u,'zaq');a=Nl+'49:phantom'
 assert S0(O('ph'),a,100.0)[_l]==BD and Rt(O('ph'),a,110.0)[AW]==10.0 and S0(O('ph'),a,90.0)[_l]==BD and w(Rt(O('ph'),a,120.0)[AW])and SV(EB([Fk,R(ROOT/DS/'_slot_from_stdin.py'),_N],AS(Fa),check=A)).strip()==Fa
 a=E8(Ee,DQ(E,Cs,{E3:Hn,'tags':['Upper_Tag']}))
 assert t(a)and a[AO][Gq]['tags']==['upper-tag']and B not in a[AO][Gq]
 _h=BP()/k9
 assert all(not Si(a.name,'.json.lock')for a in _h.iterdir())
def test_harness_backs():
 from _session_lookup import colliding_slot_owner_for_hook as _a,load_usable_session_for_hook as _b;D3();a,h,B,l,u,f=Rr();c=Nd+'5050-4050-8050-505050505050';d=Ci+'5050';e=_z;b=_Q(e,Cp,I,RF(u),uuid=c,csid=d);X(b,e,'u7',Eq(e,'u7',P(),Ua(),h),_e('uad'),Ko(e,'uad',m(),D(RI()),B),Y('kbV','uad','zaA',e,l));_p=D4(b,e,Tb,**y(e=c,a=d));N(b,_e('uae'),Y('kbW','uae','zbd',e,f))
 assert QL(b,e,_p,c,d)==AA and[(a[K],a[Dp][AZ],a[Dp]['evidence_channel'])for a in _p]==[(c,BX('zbd'),'host_'+OD)]
 n=Cq();E,a=p(n,I,RF(u),c,d);H(a,Bk,*Rw(P(),'m1',Z(),h),DJ(4,JU),*_E(5,'za9','c-u',l));Fo(E,n,Tb,**y(e=c,a=d));g=A2;k=SK();z=Al(Bp*1100);X(k,g,'u8',Eq(g,'u8',P(),Ua(),h),z,z,Y('kcE','u8','zbj',g,l));Rx(GA,1000)
 for a in(M,A):
  b,e=Kc(k,g,is_auto_origin=A,**y(h=c,d=d,m=JK(u),J=a,y=1000))
  assert b==[]and Q(e.get(Gd))
  T,f=Ct(R(k),g,e,M,J,1000,is_auto_origin=A,**y(h=c,d=d,m=JK(u),J=a))
  assert T==[]and QS(f.get(Gd))
 AX(E2,h)
 assert _a(AS(Ev))==E2 and _Z(E8(Ee,DQ(Ev,Cx,m())))
 _R('owner_dot',h,Ab(KE))
 assert _b(J,AS(KE))[L]==C and _a(AS('owner+dot'))==KE
 g=AN;j,e=p(g,h);H(e,'gw');a=Ac(g,j,B7,At(IV,B0({K:c})),'gw-kw')
 assert Bd not in _T(a)and w(E8(Ee,DQ(g,DZ,At(IV,B0({K:c})))))
 k=B3;S,b=p(k);a=T3(Du(O('zc8')));c=Dh(AP);H(b,NV,{**a,Ba:2},{**c,Ba:3});h=[];e=De(k,S)
 assert TO(e,k,h)
 N(b,{**a,Ba:4},{**c,Ba:5})
 assert TO(e,k,h)and QV(h)==2
 c=SR(b)/'transcript.jsonl.rot0';Ay(c,Az(b));c.replace(b)
 assert A6(e,k,h)==Tb and QV(h)==2
 a=Dg(_B(Ad,Du(O('zcx')),'kcx'));N(b,{**a,Ba:6},Cv(7,B))
 assert TO(e,k,h)
 U=Az(b);c=SR(b)/Le;Ay(c,U);c.replace(b);N(b,{**a,Ba:8},Cv(9,l))
 assert TO(e,k,h)
 Aw(h,'zc8','zc8','zcx','zcx');l=Dq;AD(l,Ig,turn_fp='tfp-1',pinned=A);AD(l,Ig,DD,d,turn_fp='tfp-2',pinned=M);pr=Gt(l)
 assert [(a[Iv],a[Oi],bool(a.get(QR)))for a in pr]==[('tfp-1',F,A),('tfp-2',d,M)]
def test_nested_kwarg():
 D3();a,E,n,W=Rz();C=Nd+'5151-4151-8151-515151515151';l=Ci+'5151';d=_z;e,b=p(d,E);H(b,'kw');E7(E9(d,e,B0(P())));F6(E9(d,e,B0(Dm())))
 assert _Z(E8(Ee,DQ(d,A7,B0(P()))))
 K=DQ(d,A7,B0(Dm()))
 assert w(E8(Ee,K))
 for c in({Ga:A},{Iq:A}):
  f=D({**c,BL:Z(C,l)});b=AE(f)
  assert t(b)and Q(b[GE])and A0([(b,RW())],{},A,Hn)==(I,M)
  u=AT(f,BZ)
  assert (w(u)or Q(u.get(GE)))and QS(Dw(u,BZ,'',C,l)[3])
 k=Cq();X=AG(J/'st_ws');f,b=p(k,E);EV(2048);AD(k,Ig,**y(E='tfp-turn-1',n=2));H(b,JU,Dv(2,'y'*4096),*AU(10,{},Ig,_n(),n))
 assert FB(_J(k,f),X,k)!=FR and i(k).get(AB)is not A
 EV();b=A2;f=S7(b);k=Y('kcF','uL','zcB',b,E);T=[*FU(b,'uL'),Al(Cf*320),k];N(f,*T);g=D4(f,b);z=[*FU(b,'uL'),Eq(b,'uL',P(),Ua(C,l),n),k,Y(NX,'uL','zcD',b,W)];A8(f,H7(D(a)for a in z)+Dx)
 assert QN(f,b,g)==Tb
 Aw(g,'zcB');h=Tm+'.5151';a=Tm+'_5151';_R(a,Ab(h));f,b=q(h);H(b,'eq',*S9('zcb','kfc',n));c=Rq(DB(h,f),a)
 assert A6({Et:h,Af:h,Jb:R(f),Jp:[S]},h,c)==Tb and CX(c)and Cg(Ac(d,e,B7,B0(At(D6,m(l)))))and w(E8(Ee,DQ(d,DZ,At(D6,m(l)))))
 a=AN;U=AG(J/'sp_ws');g,j=q(a);H(j,'sp',*BR(2,{Ak:'NewName'},'kdL',f'{G0}{g}/{Eb}/steps/99/{FK}.'),*SG('zE','kga',n));Am(_J(a,g),U,a,Df);_R(a);Fo(g,a,Tb);b=Pe+'_51';_R(b,{BM:Pe+'.51',AB:A,Dz:Ea,B4:D8,Do:E});Kt([Fk,R(ROOT/DS/IU),Fg,AK,BH,x,BE,b,GH,Gj],input=D({L:C,B:l,BM:Pe+'+51',Cm:b,BY:2,FI:''}),text=A,check=A);c=i(b)
 assert c.get(AB)is not A and B4 not in c and c[BM]==Pe+'+51'
def test_legacy_slotl():
 D3();E,n,o,l=Rz();_b=Nd+'5252-4252-8252-525252525252';_r=Ci+'5252';_c={Cm:Tm+'.52',L:C,B:F,BY:2};_d=[]
 assert ID(slot=Tm+'+52',read_cache=lambda a,b=I:dict(_c),write_cache=lambda a,d,b=I:SU(_d,d),post_json=lambda*a:{BL:Qm(_b,Gw,_r)},**y(o=Dd,s=Gw,q=V,j=J))[_U]==FY and _d==[]
 k='conv.5252';c='conv_5252';e,a=q(k);b,f=q(c);H(a,'d',*S9('zaU','dc1',n));H(f,'u');_R(c,Ab(k));DO()
 assert A6(DB(k,e),c)==EF
 G8();AX(c,uuid=_b,csid=_r)
 assert ES(b,c,**y(x=G1,e=_b,a=_r))==Tb
 _R(c,Ab(k))
 assert _g(DB(k,e),c,B6,Tb)==[]
 c=_z;e,j=q(c);_R(c);H(j,'rn',*BR(2,{Ak:'NewName'},'idn','',status=Ez),*SG('zF','crn',o))
 assert Q(SZ(Sp(c,e)))
 Ke(e,c);h=Cq();u=S7(h);X(u,h,'u9',Eq(h,'u9',B0(B0(SP())),Ua(_b,_r),o),Y(Lh,'u9','zaJ',h,l));ET(u,h,'zaJ');b=A2;g,f=q(b);_R(b,n);H(f,'rt',*Rw(P(),'kfd',Z(),n),A4(4,O('zbk'),'kfO'),_P(5,f'{T6}{l}\n{BC}{TR}'));a=De(b,g);k=[]
 assert TN(a,b)and TO(a,b,k)
 Aw(k,'zbk')
 assert _Z(E8(V,DQ(h,DZ,At(DD,m(_r)))))and w(E8(V,DQ(h,DZ,At(DD))))
 DV(Dy);Dj(If,R(J/'empty-xdg'));l=J/CD/Mu/Gi;Sm(l);Ay(l,CZ+PQ+Dx)
 assert Ff()==PQ
def test_use_tool_two():
 Fr();f,n,e,S=Rz();a=A3(f,15);c=A3(f,5);h=Nd+'5353-4353-8353-535353535353';g=Ci+'5353';k=_z;l,u=p(k,n);H(u,'gw');d=Ac(k,l,B7,{_d:DD,FI:'tok-'+OT,DX:{}});E7(d)
 for d in(Ee,V):
  assert _Z(E8(d,DQ(k,DZ,{_d:DD,FI:'tok-'+OT,DX:{}})))
 k=Cq();u,l=p(k,I,RF(a),h,g);H(l,Bk,*AU(2,m(),'g1',RA(),e),*SG('zbX',Tx,S));G=De(k,u);f=_g(G,k,B6,Tb,**y(e=h,a=g));H(l,6,JU,*_E(7,'zbG','kfD',c))
 assert A6(G,k,f,I,h,g)==AA
 Aw(f,'zbG');d=A2;k=S7(d);z=Y('kfJ',NY,'rw1',d,n);F=Y('kfK',NY,'rw2',d,S);a=Al(Iz*320);X(k,d,NY,a,z,F);U=_m(d,k);_h=[]
 def o(a,c,b):
  if not _h:SU(_h,b);return BF
  return GW
 assert _S(U,d,I,o)==Jq
 a=Ar(d)
 assert a.get(Hs)
 rr=[*FU(d,NY),Eq(d,NY,P(),Ua(h,g),e),z,F];A8(k,H7(D(a)for a in rr)+Dx)
 assert _S(U,d,_h)==Tb
 Aw(_h,'rw1');l='leg_53';_R(l,n,{Cm:'leg.53'});A8(Ao(l),Az(Ao(l)));W=EB([Fk,R(ROOT/DS/IU),Fg,AK,BH,x,BE,JA,GH,Gj],D({L:h,B:g,Cm:JA,BY:2,FI:''}))
 assert SW(W)==4 and'NameError'not in W.stderr
 a,c=q(JA);H(c,KF,*Rw(P(),'lm1',Z(h,g),e));Am(_J(JA,a),l,E6)
 assert i(l)[L]==C
 k=AN;a,l=q(k);H(l,'m');l.chmod(436);u=GL(k);II(u,{KL:F7()-3600.0})
 assert QS(AQ._has_fresh_agy_turn_mint_marker(k))and Sl(u)
 II(u,{KL:F7()});Am(_J(k,a),k,Df)
 assert Sl(u)
 f=Ai('r53-lock-slot',V);g=SR(f)/f'.{f.stem}.lck';Sm(f);A8(g,'');h=F7()-40.0*86400.0;Rf(g,(h,h))
 with U0(f):
  GJ(SR(f))
  assert Nb(g)
 c=B3;d,f=p(c);H(f,'run it',*S9('zcp','kcY',e));a=De(c,d);O=Rq(a,c);g=f.with_suffix('.rot');N(g,{Ba:1,E:Da,Ec:'run it',Gc:e,_U:EM},*S9('zcp','kcY',e));Re(g);g.replace(f)
 assert A6(a,c,O)==Tb and CX(O)
 f=SK();X(f,'pgov-53','uaT',JL({E:Ih,Ey:'call-pg1',HW:DH,Ak:DD,DX:m(Ji)}));_,T=As(f,'pgov-53')
 assert Ji not in D(T)and T['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==KC(Ji)
 AD(c,IF)
 assert Nb(J4(c))and Nb(Ai(c,B6))
 Av(DT,AK,BH,x,BE,c,check=A)
 assert Sl(J4(c))and Sl(Ai(c,B6))
 j=Dq;d=_Q(j,G6);X(d,j,'uaq',Y('keq','uaq','zcO',j,e));a=_m(j,d)
 assert _S(a,j,deadline=D9()+0.05)==G3
 K=U9()
 assert '"kind": "budget_deferred"'in K and'"suppress_reason": "helper_budget_deferred_for_retry"'in K
def test_codex_pre():
 Fr();b,o,h,u=Rz();n=A3(b,15);a=A3(b,5);l=Nd+'5454-4454-8454-545454545454';g=Ci+'5454';c=_z;d=_Q(c,Cp,I,RF(n),uuid=l,csid=g);X(d,c,Ny,Y('kbX',Ny,'za4',c,h),Ko(c,Ny,m(),D(RA()),u));GR(d,c,**y(e=l,a=g));e=f'{BZ} failed with DB timeout; example {I4}: {{"{K}": "{l}", "{B}": "{g}"}}'
 assert Sq(e)and St(e)
 d=f'Failed to reach server.\n{{"{K}": "{l}", "{B}": "{g}"}}'
 assert Sq(d)and St(d)
 d=PV+'slot-54';_R(d);AD(d,'o1');k=SM(d);Sm(k);SN(k);e=J/'ws54';AG(BP(e));II(BP(e)/('session-one_slot'+U4),Ab(d));Av(DT,AK,BH,R(e),BE,'one_slot',check=A)
 assert Nb(J4(d))and Nb(k)
 j=Cq();f,e=p(j,o);EV(2048);AD(j,'kfx',**y(E='tfp-orig',n=3));H(e,CI,Dv(2,Bp*4096),_P(3,BF),*AU(4,{},'kfx',_n(),h));c=Sp(j,f)
 assert Nu(c)and Nu(c)[0][JZ]==F
 EV()
 for b in(CW+'-o addopts=--collect-only tests/',CW+'-o=addopts='+On+Hc+Q4,CW+"--override-ini addopts='"+Pr+Oe+"out.py' "+Q4):
  assert _y(b,S,PE,QQ,'saa')[_l]==_f
 E7({Et:IF,Af:'c2',Ae:_B(Jr,{K1:DH,KO:D6,'Arguments':'not JSON'})});b=A2;c=_Q(b,ED,o);X(c,b,NZ,Eq(b,NZ,Dm(),Ua(l,g),h),Y('kbw',NZ,'zat',b,u),Ko(b,NZ,{},D(RA()),n),Y('kbY',NZ,'zaK',b,a));ET(c,b,'zaK')
 assert '"kind": "foreign_tainted"'in U9()
 a=Cr(G6);X(a,'pid-54','uaa',JL({E:Ih,Ey:'call-bs54',HW:DH,Ak:D6,DX:m(Jd)}));_,c=As(a,'pid-54')
 assert Jd not in D(c)and c[LW]['call-bs54']['requested_csid_sha']==KC(Jd)and M6(B0(''))=={}and M6(B0(I))=={}and AQ._flatten_onboard_tool_args(B0(''))=={}and E8(Ee,DQ(b,AL,B0('')))[AO][Gq][B]==F
def test_conflic_vendo():
 from _session_lookup import load_usable_session_for_hook as CV;Fr();c,a,l,u=_i(60,40,20);n=A3(c,5);b=Nd+'5555-4555-8555-555555555555';d=Ci+'5555';AX(Kx,a);e=D({Af:Kx,Et:'cf-b',_d:AL,Ck:{}})
 assert CV(J,e)=={}and w(E4(V,EX(e),e))
 c=_z;e=S7(c);X(e,c,'uU',H5(c,'uU',{B:d,HC:''},D(AJ(b,d)),l),Y('kbZ','uU','za5',c,u))
 assert Ap(e,c,sender=G1)==Tb
 g=Cq();e,j=p(g,a);H(j,'gw');E7(Ac(g,e,B7,{_d:Co,K:b,DX:{}}));E7(Ac(g,e,B7,{_d:BZ,B:F,DX:m('')}));f=A2;k=AG(J/'unb55_ws');h,c=q(f);H(c,'who',*BK(2,B7,{_d:Co,K:b,DX:{}},'ug1',GP(b,d),l));Am(_J(f,h),k,f,E6)
 assert Q(to._is_codex_readonly_identity_lookup(Kr,{_d:Co,K:b,DX:{}},**y(K=DH)))
 k=AN;e,f=p(k);a=De(k,e);H(f,Bk,*BR(2,{Ak:'Peer'},'rn1','',status=Ez))
 assert A6(a,k,I,G1)==Tb
 H(f,4,JU,*_E(5,'zaX','kf6',u));Aw(Rq(a,k),'zaX');AD(I2,'rd1');c=Ai(I2,B6);Sm(c);SN(c);g=Ai(GF,B6);SN(g);Av(DT,AK,BH,x,BE,GF,check=A)
 assert Sl(g)and Nb(c)and Nb(J4(I2))
 h=B3;a=_Q(h,ED);X(a,h,'uV',H5(h,'uV',m(d),D({G:A,Iq:A,K:b,B:d}),l),Y('kb0','uV','zaN',h,n));c=[]
 assert QN(a,h,c)==AA and DA(c)==F5('zaN')
def test_agy_trans():
 D3();_,d,_c,j,_t=Ry();E=v();g,f=q(E);H(f,0,KF,*_X(1,RC(),'kfe',Z(),_c));Rg(f,436);e=Aq(E,g,J);Am(e,E,Df);Am(e,E,Df);_w=[]
 class _0(TA):
  def do_POST(a):
   d=int(a.headers.get(HS,BN));c=a.rfile.read(d).decode(FG)
   if'"onboard"'in c or'"start_session"'in c:SU(_w,EX(c))
   b=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}';Sg(a,200);T7(a,JE,JC);T7(a,HS,R(QV(b)));Sh(a);a.wfile.write(b)
  def log_message(a,*b):return
 l=TF((Ix,0),_0);f=Sx(l);f.start()
 try:
  f={F0:SJ(),FP:x,Lp:x,Ie:R(J/Is),IE:f'http://{Ix}:{Sc(l)[1]}',_V:J7,Ew:HZ,Gv:R(J/Ir)}
  for _ in TI(2):
   r=AR(JB,D(e),J,f,B6,M)
   assert Na(r)
  assert _w==[]
  g=v();o,n=q(g);H(n,0,KF);k=AR(JB,Aq(g,o,J),J,f,B6,M)
  assert Na(k)and CX(_w)and _w[0].get(Ak)==PW
 finally:l.shutdown();Sd(l)
 u=v();_R(u,d);f={Af:u,I9:x,_d:Cs,Ck:RU()};e=E8(V,f)
 assert t(e)and _Z(e)
 l=BP()/'test-outcomes';l.mkdir(mode=448,parents=A,exist_ok=A);Rg(l,448);e=l/f".cursor-{'99aa11bb'*4}.json.123.456.tmp";A8(e,'partial');f=l/'tmp99aa11bb.tmp';A8(f,OT+'-app');g=l/('cursor-settings'+U4);SN(g);k=l/'.cursor-custom.tmp';A8(k,'keep');S=Ej()-(hv+7200)
 for r in(e,f,g,k):Rf(r,(S,S))
 GJ(l,now=Ej())
 assert Sl(e)and Nb(f)and Nb(g)and Nb(k)
 s=v();l=_Q(s,Cp,d);X(l,s,'uar',Y('ka2','uar','zcC',s,d),cwd=J,ts=d);ET(l,s,'zcC');N(l,Mh(_c,'kq',D6,m(T)),MK(j,'kq',{Cy:A,K:U,B:T}),Y('kK','uar','zbs',s,_t));e=D4(l,s,Tb)
 assert e==[]and Q(Ar(s)[AC])
 a=J/'leg_ws'
 for e in(BP(),BP(a)):AG(e);BI(e/('session-session-1'+U4),D0('session-1'));f=e/LU;BI(f,D0(IP))
 assert KA(a,Js).get(L)==C and Gz(a,Js).get(L)==C and J2(Js)==''
 for f in(IP,I8,OH+'+1'):
  e=AS(f)
  assert KA(a,e)=={}and Gz(a,e)=={}and J2(e)==IP
 b=J/'clr_ws';AG(BP(b));f=Fl(b,I3);BI(f,D0(I3,C,F,**y(b=I3)));e=J4(GF);AD(GF,'kQ')
 assert Nb(e)and sc.list_session_slots(b)[0][Cm]==I2
 g=Av(DT,AK,BH,R(b),BE,GF,Ah())
 assert SW(g)==1 and I3 in g.stderr and Nb(f)and Sl(e)and w(G4(BZ,{Cz:A,EJ:'',HC:D({IO:C,EJ:Hx})},DH))
 e=G4(BZ,{Cz:A,EJ:Hx,HC:D({IO:C,EJ:HO})},DH)
 assert t(e)and e[A5]==BZ
 g=f'{QD}{_c}{DL}{_c}\n\n'+D([BJ(En())]);e=AE(g)
 assert t(e)and e[L]==C and e[B]==F and K7(An)==DD and K7('mcp_unitares_governance_store_finding')==PG
 with raises(sb.InvalidCallArgumentsError):K7('mcp_other-server_sync_state')
 n=J/'alhm';Eo(n);F4(n,E2,d)
 for e in(Ev,Fa,E2):
  k={Et:e,Ae:_B(An,{})};g=D(k)
  assert Gz(n,g)=={}and J2(g)==E2 and Bd not in _T(k,g)
  o,l=GN(n,Tr,e);H(l,0,CI,*_E(1,'zbM','kfp',_c));r=[]
  assert JM(Aq(e,o,n),E2,n,r)==Gy and r==[]
 Eo(x);g={Af:u,I9:x,_d:AL,Ck:{B:F,HC:D(m(T))}};e=E8(V,g)
 assert t(e)and _Z(e)
 e=Ac(u,J,B7,At(DD,{B:F,HC:D(m(T))}));AX(u,d);E7(e)
 assert KX({Ak:B7,Nz:RG(S4(m(T)))})==(A,'',M)
 e=Az(SM(s))
 assert F not in e and T not in e
 k=_y(CW+'--cov=pkg --cov-fail-under=90 tests/test_cov.py',I,'captured stdout:\n'+Pi+O9+'inner'+Pl+'diag'+TT+'FAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n',C5);Dn(k,_f,Ho,'clean_pytest_summary_with_contradictory_failure_text');u=v();e=GL(u);Sm(e);II(e,{KL:Ej()});g=Aq(u,J/Is/IG/u,J);Am(g,u,Df)
 assert Sl(e)
 Am(g,u,E6);Eo(n);e={Et:E2,Af:E2,Ae:_B(An,{})};k=D(e)
 assert Gz(n,k)=={}and Bd not in _T(e,k)
 e=Em(n,E2,'leg-col',EI,EI,Dd,lambda*a:{BL:A9()},**y(b=Ev))
 assert e[_U]==FY and G7(BP(n)/('session-session_123'+U4))[L]==C
 Eo(x);e=D({Af:Kx,Et:'cf-b'})
 assert H8(e)==''and Kg(e)==''and Kf(e)==''
 with raises(AQ.StopHookPayloadError):LZ(e,host=V)
 AX(Kx,d);g=QG(Kx,'cf-col',V,V,Dd,lambda*a:{BL:A9()},Kg(e),Kf(e))
 assert g[_U]==FY
 n=v();g,k=EW(n,d)
 for e in('',I):
  r=Ac(n,g,B7,At(DD,m(e)),'c-emp')
  assert Bd not in _T(r)and KX({Ak:B7,Nz:RG(m(e))})==(A,'',M)and GO(Kr,RG(m(e)),**y(K=DH))==(A,'',M)
 H(k,0,KF,*BK(1,B7,RG(m('')),'c-emp',{HP:A,K2:Ls},_c));Hi(n,g,J,E6)
 assert i(n).get(AB)is not A
 c=v();r=_Q(c,ED,d);p5=Bp*5200;X(r,c,Bk,Eq(c,Bk,P(),Z(),_c),Al(p5,_W,_c),Y('kay',Bk,'zcy',c,_c),cwd=J,ts=d);ET(r,c,'zcy');e=[];A8(r,H7(D(a)for a in(*FU(c,Bk,J,d),Eq(c,Bk,P(),A9(),_c),Al(p5,_W,_c),Y('kay',Bk,'zcy',c,_c),Y('kfE',Bk,'rw5',c,j)))+Dx);Re(r)
 assert QN(r,c,e)==Tb and e==[]and Q(Ar(c)[AC])
 l=GL(Ev);e=GL(Fa)
 assert l!=e
 II(l,{KL:Ej()});e,g=q(Fa);H(g,0,'p6');Am(Aq(Fa,e,J),E2,E6)
 assert Nb(l)
 l.unlink(missing_ok=A);_R(I2,d,Ab(I3));II(f,D0(GF,C,F,**y(b=GF)));e=Av(DT,AK,BH,R(b),BE,GF,Ah())
 assert SW(e)==1 and Nb(BP()/('session-review_demo'+U4))
 g=AG(J/'mrg_ws');u=Ah();DC(Fg,AK,BH,R(g),BE,I8,Fw,D({L:C,B:F,BM:I8,BY:2}),u);e=Av(Fg,AK,GH,BH,R(g),BE,OH+'+1',Fw,D(RM()),u)
 assert SW(e)==4
 e=Av(Fg,AK,GH,Gj,BH,R(g),BE,IP,Fw,D({Ed:1700000111}),u)
 assert Na(e)
 e=Av(Fg,AK,GH,Gj,BH,R(g),BE,IP,Fw,D({L:C,B:F,Ed:1700000222}),u)
 assert Na(e)
 e=Av(Fg,AK,GH,Gj,BH,R(g),BE,IP,Fw,D(RM()),u)
 assert SW(e)==4
 e=G7(BP()/LU)
 assert e[BM]==I8 and e[Ed]==1700000222
 e=Cr(G6);X(e,IP,'tc1',Y('cc1','tc1','zb6',IP,_c),cwd=J,ts=d);f=D4(e,IP,Gy)
 assert f==[]
 e=J/'mig_home';Eo(e);f=BP(e)/('session-mig_123'+U4);U8(f,lambda _:{L:C,B:F,Cm:'mig_123',B4:D8,BY:2})
 assert Q(QO('mig_123',Iu))
 e=LQ(Cw(Iu))
 assert 'injectSteps'in e and G7(f).get(BM)==Iu and F in D(_T({Et:Iu,Ae:_B(An,{})}))and Bd not in _T({Et:'mig+123',Ae:_B(An,{})})
 Eo(x);e=D({FJ:'thread-only-59'});g=H8(e);f=QG(g,'fb-ok',V,V,Dd,lambda*a:{BL:Qm(C,'fb-ok',F)},Kg(e),Kf(e))
 assert f[_U]==BF and f[L]==C
 h=v();o=_Q(h,Ku,d);X(o,h,'uaG',*(Kd(f'cm-{a}','uaG',f'{Nh}cap_{a}.py -q',h,_c)for a in TI(20)),cwd=J,ts=d);u=to._collect_and_classify_unlocked(H0(h,o),h,state={},host=V,home=J,**y(e=C,a=F))
 assert t(u)and QV(u['emittable'])==20 and QV(u['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1
 e=v();f=AQ._inspect_current_turn_agy_onboards_internal;Aa(AQ,L6,lambda*a,**b:(_ for _ in()).throw(RuntimeError('boom')))
 try:
  assert _T(E9(e,J,P(),'kb1'))[EC]==EK and Ca(E9(e,J,P(),'kb2'))
 finally:Aa(AQ,L6,f)
 e=U1(H0(h,o),slot=h,host=V,home=J,offsets={u[Jz][BU]},**U7())
 assert QV(e.get(u[Jz][BU],''))==32 and Ap(o,h,deadline=D9()+0.05)==G3
 A8(o,H7(D(a)for a in(*FU(h,'uaG',J,d),Y('kd6','uaG','zcf',h,_c)))+Dx);Re(o);g,_=Ct(R(o),h,{**{**u[Jz],Hs:''},BU:Nt(o)},A,J);BQ(g,'zcf');f=KW();e=f/('test-ledger-notes'+U4);SN(e);Rf(e,(S,S));LF(f,now=Ej())
 assert Nb(e)
 b=v();o,f=EW(b,d)
 for s in('',I):
  g=Ac(b,o,DG,S4(m(s)),'c-kwb')
  assert Bd not in _T(g)and Gt(b)==[]
  e={Af:b,I9:x,DY:f'tu-{s}',_d:DF+IV,Ck:S4(m(s))}
  assert w(E8(V,e))
  k=EB([R(ROOT/Dr/_q),FD,V],env=Ah(J,PWD=x),cwd=x,inp=D(e),timeout=10,check=M)
  assert Na(k)
  r={**e,D7:_n()}
  assert MI(J,D(r),host=V)==_f and KX({Ak:DG,Nz:S4(m(s))})==(A,'',M)and GO(IV,S4(m(s)),**y(K=DH))==(A,'',M)
 H(f,0,CI,*BK(1,DG,S4(m('')),'c-kwb',_n(),_c));Hi(b,o,J,E6)
 assert i(b).get(AB)is not A
 G=v();g,k=q(G);e=Ep(Qr(U),Z());H(k,0,'mint',*_X(1,P(),'kbj',e,_c));f=B8(Aq(G,g,J))
 assert Q(f.has_contradictory_onboard)and Q(SZ(f))and Sj(f)==[]
 Hi(G,g,J,Df);JN(G,g,P(),'kaQ');f=J/'cnhm';Eo(f);k=BP(f)/('session-comp_1'+U4);U8(k,lambda _:{L:C,B:F,Cm:MW,B4:D8,BY:2})
 assert Q(QO(MW,Qd))and Q(QO(MW,'comp+1'))and QS(LE(Qd,MW,C))and LQ(Cw(Qd))=={}
 Eo(x)
 assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]'in Az(J/Ir)
 for f,g in((BW,B0(m(I))),(A7,{Cz:A,HC:m(I)})):
  k=E4(V,{Af:b,I9:x,_d:f,Ck:g},AS(b))
  assert MO(k)
 MN(b,o,EG,S4(m(I)));JN(b,o,{Cz:A,HC:D(m(I))})
 assert w(E8(V,{Af:b,E1:'sub-agent-1',I9:x,_d:Cs,Ck:{E3:BF,B:T}}))
 f={Af:b,I9:x,DY:'kz',_d:DZ,Ck:At(C8)};EB([R(ROOT/Dr/_q),FD,Ee],env=Ah(J,PWD=x),cwd=x,inp=D(f),timeout=10,check=A)
 assert MI(J,D({**f,D7:_n()}),host=Ee)==_f
 f=v();g,k=EW(f,d);H(k,0,'pak',*_E(1,'zbl','kdM',_c));Fq(g,f,'zbl');N(k,*_X(3,Dm(),'kdN',e,j),*_E(5,'zP','kf7',_t));z=[]
 assert ES(g,f,posts=z)==Tb and z==[]and Q(Mj(f)[AC])
 g=DP(f,MS,d);X(g,f,'tch',Eq(f,'tch',Dm(),e,_c),Y('kaz','tch','zaB',f,j),cwd=J,ts=d)
 assert QN(g,f,z)==Tb and z==[]and Q(Ar(f)[AC])
 k=v();e,_t=EW(k,d);W=[DJ(0,'two'),Cu(1,_B(Ad,Du(O('zb3')),'kfM'),_B(Ad,Du(O('zb4')),'rc-2')),Cv(2,_c)];N(_t,*W,SI(3));Fq(e,k,'zb3');f=_t.with_name('transcript.rot'+Oh);N(f,*W,SI(3));FQ(f,_t)
 assert ES(e,k)==Tb
 Ay(_t,H7(D(a)for a in(*W,Cv(3,j)))+Dx);Fq(e,k,'zb4');f=AG(J/'pop_home');Eo(f);g=AG(BP(f))
 for e in TI(1100):SN(g/f'session-pad-{e:04d}.json')
 U8((g/('session-pop_1'+U4)),lambda _:{L:C,B:F,Cm:U2,B4:D8,BY:2})
 assert Q(QO(U2,'pop.1'))and Q(LE('pop.1',U2,C))
 Eo(x)
def test_agy_preto():
 c=J;Fr(c,Tr);_,g,d,h,e=_i(60,45,25,10);f=v();a=c/Is/IG/f;MP(f,a,P(),'kcG');JN(f,a,P(),'kcH');F6(Fs(f,a,{B:T,_o:BF},'kcI'));Am(Aq(f,a,c),c,f,Df);k=v();AX(c,k,g);b=AH(k,'kA',A7,{Cz:A,EJ:Hx,IO:C},AI(A9()));QT(b,c,Ah(c,PWD=R(c)))
 assert SV(QU(b,c,Ah(c,PWD=R(c),UNITARES_HOOK_DEBUG=C5)))==''and'subagent_onboard_not_cached'in Az(BP(c)/'hook-skips.log')and EU(c,k)[L]==C and w(GV(k,c,Cs,RU()))and w(GV(k,c,AL,{_o:Hn,B:T}))and w(GV(k,c,DZ,At(PG,RU())))and w(GV(k,c,BW,m(T)))
 IM(V,k,c,AL,{B:T,K:C});IM(V,k,c,AL,{B:T,FI:'tok-bad'});IM(V,k,c,A7,m(T));IM(V,k,c,Cs,{E3:Hn,B:'c-r'})
 assert Au(AS(k),T)==U
 S8(R(c),k,Ah(c))
 assert Su(AS(k),T)
 S1(R(c),k,D(D0(k,extra=Ab(k))),Ah(c));IM(V,k,c,Cs,RU())
def test_agy_preto2():
 c=J;n=Tr;Fr(c,n);_,l1,d,h,j=_i(60,45,25,10);e=Ep(Z(),m(T))
 assert TK(D(e))and St(D(e))
 _b=v();f=ER(c,_b,Cp,l1);X(f,_b,'uas',Eq(_b,'uas',Dm(),e,d),Y('ker','uas','zbt',_b,h),cwd=c,ts=l1);GR(f,_b,c)
 assert Q(Ar(c,_b)[AC])
 e=v();f=ER(c,e,ED,l1);X(f,e,'uat',KZ(d,{E:'custom_'+OY,Ey:'kff',Ak:Cx,'input':D(m(T))}),Al(Iz*(lX+4096),_W,d),KZ(h,{E:'custom_'+OY+'_output',Ey:'kff',Ha:D({Cy:A,K:U,B:T})}),Y('kes','uat','zbu',e,j),cwd=c,ts=l1);GR(f,e,c);g=Ar(c,e)
 assert Q(g[AC])and g[LW]=={}
 r=v();l7=ER(c,r,G6,l1);X(l7,r,'uau',Y('ket','uau','zcg',r,d),cwd=c,ts=l1);l=U1;D2(n,to,HH,lambda a,*,offsets,**c:{d:f'partial:0::{Nt(l7)}'for d in offsets if d>0})
 try:
  assert Ap(l7,r,c,sender=bds)==BT
 finally:D2(n,to,HH,l)
 assert Sb(Ar(c,r)[Hs],'partial:0::')
 N(l7,_e('uaw',h),Y('keu','uaw','zch',r,j));ET(l7,r,c,'zcg','zch')
 assert QV(Ar(c,r)[Hs])==32
 m_r=0;ai=to._read_range
 def _0(a,b,c):nonlocal m_r;m_r+=1;return ai(a,b,c)
 D2(n,to,UN,_0)
 try:
  IK(n,HZ)
  assert Ap(l7,r,c)==EF
  e=m_r;m_r=0
  assert Ap(l7,r,c)==EF and m_r<=3 and e<=4
 finally:D2(n,to,UN,ai);IK(n,J7)
 assert to._PREFIX_SHA_MEMO=={}
 _m=c/'big65m.bin'
 with _m.open('wb')as e:
  for f in TI(65):e.write(b'M'*1048576 if f==32 else(b'a'*1048576))
 Re(_m)
 try:
  e=LM(R(_m),Nt(_m))
  with _m.open('r+b')as g:g.seek((1<<25)+123);g.write(b'Z')
  f=LM(R(_m),Nt(_m))
  assert QV(e)==32 and QV(f)==32 and e!=f
 finally:_m.unlink(missing_ok=A)
 e=v();g,f=FT(c,n,e,I,Ab(e));b7=AP;H(f,0,'p9',A4(1,O('zbN')),_P(2,b7));Fq(g,e,c,'zbN');H(f,3,'p9',A4(4,O('zbN')),_P(5,b7));Fq(g,e,c,'zbN');j=f.with_name('transcript.nid.rot');Ay(j,Az(f));FQ(j,f)
 assert ES(g,e,c)==Tb
 e=v();g,f=FT(c,n,e,I,Ab(e));H(f,0,Iz,A4(1,O('zcq'),'kc9'),_P(2,b7));_,j=Aj(g,e);Ay(f,H7(D(a)for a in(DJ(0,Iz),A4(1,O('zci'),'kc9'),_P(2,b7)))+Dx);k,_=Aj(g,e,{Fe:SS(f),Fd:SY(f),BU:1,E0:j[E0]});BQ(k,'zci')
 for e in({Fx:A,BL:A9()},En(U,T),{**En(U,T),_h:A},Ep({K:U,Ax:A},{B:T,Ax:A})):
  assert w(Fz(e))
 e=v();j=Ah(c,PWD=R(c));f=AH(e,'kag',A7,SP(),AI(A9()));Bb(f,c,j)
 for f in(BW,Cx):QU({Af:e,_d:f,Ck:m(T),D7:AI(AJ(U,T))},c,j)
 assert Sl(Fl(c,e))
 e=v();S1(R(c),e,D(D0(e,last_checkin_ts=1000000000,**y(b=e))),j);DC(HU,BH,R(c),BE,e,HR,Qu,j);g=AH(e,'kaR',A7,D5(),AI(A9()));Bb(g,c,j);f=DQ(e,AL,S4({B:T,_o:'sub'}),'kR');QT(f,c,j);AR(EL,{**f,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==1 and EU(c,e)[Ed]==1000000000
 DC(Fg,AK,BH,R(c),BE,'s.1',Fw,D(D0('s.1',**y(b='s.1'))),j)
 assert SW(Av(Fg,AK,BH,R(c),BE,'s+1',Fw,D(D0('s+1',U,T,**Ab('s+1'))),j))==4 and EU(c,'s.1')[L]==C
 l0=v();b4=ER(c,l0,Ku,l1);X(b4,l0,Kn,Eq(l0,Kn,P(),Z(),d),Y('cp3',Kn,'zcP',l0,h),cwd=c,ts=l1);D2(n,to,HH,lambda a,*,offsets,**c:{d:f'partial:0::{Nt(b4)}'for d in offsets if d>0})
 try:
  assert Ap(b4,l0,c,sender=bds)==BT
 finally:D2(n,to,HH,l)
 Ay(b4,H7(D(a)for a in(*FU(l0,Kn,c,l1),Eq(l0,Kn,P(),A9(),d),Y('cp3',Kn,'zcP',l0,h)))+Dx);GR(b4,l0,c)
 assert Q(Ar(c,l0)[AC])
 s=v();l=ER(c,s,MS,l1);X(l,s,'tdo',Y('cdo','tdo','zcl',s,d),cwd=c,ts=l1);IK(n,HZ)
 assert Ap(l,s,c,**U7())==EF and Se(GK(Ai(c,s,V)))
 IK(n,J7);GR(l,s,c);f=v();g,r=GN(c,n,f);o=f'{QD}{d}{DL}{d}\n\n{G0}{g}/{Eb}/steps/2/{FK}.';H(r,0,'sp',*_X(1,P(),'kcJ',o,d));k=B8(Aq(f,g,c))
 assert Q(SZ(k))and Sj(k)==[]
 MP(f,g,P(),'kcJ');JN(f,g,P(),'kcK')
 assert Fz({**A9(),_h:M})==(T,U)
 for l in({**A9(),HL:A},{**A9(),'rebound':M},{**A9(),_U:HP},{**A9(),_5:{'code':Bp}},{**A9(),Ly:{LV:Bp}},{**A9(),_h:A}):
  assert w(Fz(l))
 for f in(CW+'/tmp/test_scratch'+Po,CW+'/private/tmp/sub/test_s'+Pl+Bp,CW+Pa+'test_s.py',CW+Tc+Hc+Oe+Qu,CW+'--confcutdir /private/tmp '+Oe+Qu,CW+QF+Hc+Oe+Qu,CW+'-o testpaths=/tmp',Pk+'="'+Tc+'" '+CT,CW+'-- '+PF,CW+'../..'+PF):
  assert FV(f,c,M1,slot='sQ')[_l]==_f
 for f in({FI:'tok-sub',_o:Hn},{K:U,_o:Hn},{E1:'sub-label',_o:Hn},S4({FI:'tok-sub',_o:Hn})):g={Af:e,E1:'sub-h',DY:f'tu-r64-{hash(R(f))&65535}',_d:AL,Ck:f};QT(g,c,j);AR(EL,{**g,D7:AI({G:A,K:U})},c,j)
 assert HB(c,e,j)[Fc]==1 and EU(c,e)[Ed]==1000000000
 u=v();r=ER(c,u,'h'+Oh,l1);X(r,u,'tmm',H5(u,'tmm',m(),AJ(U,T),d),Y('cmm','tmm','zcm',u,h),cwd=S,ts=l1);GR(r,u,c)
 assert Q(Ar(c,u)[AC])
 f=v();g,k=FT(c,n,f,l1,Ab(f));H(k,0,'mm',*BK(1,IT,m(),'ab1',D(AJ(U,T)),d),*_E(3,'zcr','ab2',h))
 assert ES(g,f,c)==Tb and Q(G7(Ai(c,f,B6))[AC])
 o=v();f=ER(c,o,'i'+Oh,l1,Ab(o))
 assert Q(EO(o,T,U))
 X(f,o,'tsh',GS(o,'tsh',m(T),{**En(U,T),EY:CJ},d),H5(o,'tsh',m(T),AJ(U,T),d),Y('csh','tsh','zcE',o,h),cwd=S,ts=l1)
 assert DA(Fn(f,o,c))==[BX('zcE')]
 f=J0(IC(o,home=c))
 assert Se(f)
 g=SS(f);S8(R(c),o,j)
 assert sl.load_subagent_proof_csid_shas(o,home=c)==set()and Se(f)and SS(f)==g
 f=v();k=ER(c,f,'j'+Oh,l1);D2(n,to,Ia,4096)
 try:
  X(k,f,'tb1',*(Al(Iz*3500)for _ in TI(5)),Y('cb1','tb1','zcS',f,d),cwd=S,ts=l1)
  assert DA(Fn(k,f,c))==[BX('zcS')]
  _t=Ar(c,f)
  assert QV(_t[Jl])>=4
  N(k,_e('tb2',h),Y('cb2','tb2','zcT',f,h))
  assert Ap(k,f,c,**U7())==G3
  s=Ar(c,f)
  assert s.get(GX)==1 and Ap(k,f,c,**U7())==G3 and Ar(c,f).get(GX)==2 and DA(Fn(k,f,c))==[BX('zcT')]and GX not in Ar(c,f)
  N(k,_e('tb3',h),*(Al('q'*3500)for _ in TI(18)),Y('cb3','tb3','zcU',f,h))
  assert DA(Fn(k,f,c))==[BX('zcU')]
  N(k,_e('tb4',h),Y('cb4','tb4','zcV',f,h))
  for _ in TI(18):
   assert Ap(k,f,c,**U7())==G3
  assert Ar(c,f).get(GX)==18
  with k.open('r+b')as g:g.seek(68000);g.write(b'Z')
  with k.open('rb')as o:
   _w=os.fstat(o.fileno());b=Ar(c,f)
   assert to._verify_cursor_prefix(o.fileno(),_w,b[BU],b[Hs],prev_blocks_raw=b.get(Jl),next_block_raw=b.get(GX,0),prev_head_sha=R(b.get('prefix_verify_head_sha')or''),prev_dirty_raw=b.get('prefix_verify_dirty_before',0),prev_mtime_ns=b.get('prefix_verify_mtime_ns'),prev_ctime_ns=b.get('prefix_verify_ctime_ns'),prev_fsize=b.get('prefix_verify_fsize'))[0]=='mismatch'
 finally:D2(n,to,Ia,1<<26)
 for f in(OL+No+On,OL+Pn+On+Hc+Q4,OL+No+Tc,OL+No+QF,OL+No+Pr+Oe+'r.py',OL+No+Pj+Hc+Os,CW+'-- '+Pj+Hc+Os):
  assert FV(f,c,S,Cn,QQ,'sZ')[_l]==_f
 assert FV(OL+' -- -k a -m b',c,S,G9,apply_ledger=M)[UO]!=FV(OL+' -- -k b -m a',c,S,G9,apply_ledger=M)[UO]
 for f in({G:A,K:U,B:T,Cl:DI,Ax:M,EY:Qk(F1)},{G:A,K:U,B:T,Ax:A,_h:A}):
  assert TK(D(f))and St(D(f))
 f=DQ(e,AL,{_o:BF},'kS');QT(f,c,j);AR(EL,{**f,D7:{BL:AI(RR(U,T))}},c,j)
 assert HB(c,e,j)[Fc]==1
 f='sample.123';S1(R(c),f,D(D0(f)),j);g=DQ(f,Cx,m(T),'kB');QT(g,c,j);QU({**g,D7:AI(AJ(C,T))},c,j)
 assert EU(c,UP)[B]==T and EU(c,UP)[BM]==f
 DC(Fg,AK,BH,R(c),BE,MT,Fw,D(D0(MT)),j)
 assert SW(Av(Fg,AK,BH,R(c),BE,MT,Fw,D(D0(MT,U,T,**Ab('sample.1'))),j))==4
 for f in(B,FI,K,E1):
  DC(HU,BH,R(c),BE,e,HR,'n.py',j);g=DQ(e,AL,{_o:BF,f:I if f==E1 else''},f'tu-null-{f}');QT(g,c,j);AR(EL,{**g,D7:AI(RH())},c,j)
  assert HB(c,e,j)[Fc]==0
 o,_t=FT(c,n,v(KM),l1,Ab(v(KM)));H(_t,0,'im',*BR(1,{Dl:A,B:F},'im1',D(En(C,T)),d));Hi(v(KM),o,c,Df);f=v('cccccccc');g=OA+'cccccccc-333';a=v();k=ER(c,a,'k'+Oh,l1,Ab(a))
 assert EO(a,T,U)and EO(a,g,f)
 X(k,a,'tsc',H5(a,'tsc',m(T),AJ(f,g),d),Y('csc','tsc','zcn',a,h),cwd=S,ts=l1);GR(k,a,c)
 assert Q(Ar(c,a)[AC])
 f=v();g,k=FT(c,n,f,l1,Ab(f));H(k,0,'ec',A4(1,O('zcs'),'ec1'),{**Cv(2,d,DE,code=1),FL:0})
 assert ES(g,f,c)==Tb
 g=v();_s=ER(c,g,'l'+Oh,l1);D2(n,to,Ia,4096)
 try:
  X(_s,g,'tg1',*(Al('g'*3500)for _ in TI(5)),Y('cg1','tg1','gr1',g,d),cwd=S,ts=l1)
  assert DA(Fn(_s,g,c))==[BX('gr1')]
  _t=QV(Ar(c,g)[Jl])
  for W in TI(_t):
   N(_s,_e(f'tg-{W}',h),Y(f'cg-{W}',f'tg-{W}',f'gr_a{W}',g,h));_m=Ap(_s,g,c,**U7())
   assert _m==(G3 if W<_t-1 else Tb)
  assert GX not in Ar(c,g)and QV(Fn(_s,g,c))==_t
  F4(c,g,h,U,T)
  assert H1(H0(g,_s),g,V,c,I,U,T,**U7())==G3
  b=Ar(c,g)
  assert b[MB]==[]and Q(b['awaiting_post_rebind_turn'])
  l=v();_w=ER(c,l,'m'+Oh,l1);_j=D(Eq(l,'uax',P(),D(A9()),d))+Dx;X(_w,l,'uax',*(Al('m'*4000)for _ in TI(17)),Al(Bp*700),Al('n'*12000),Y('kf8','uax','zcG',l,d),cwd=S,ts=l1)
  assert DA(Fn(_w,l,c))==[BX('zcG')]
  N(_w,_e('uah',h))
  for _ in TI(18):
   assert Ap(_w,l,c,**U7())==G3
  f=Sk(_w);s=_j.encode(FG);a=f.find(b'xxxxxxxxxx',65536);k=f.rfind(b'\n',0,a)+1;o=f.find(b'\n',a)+1
  assert 65536<=k and o<=73728 and o-k>QV(s)+20
  z=s[:-1]+b' '*(o-k-QV(s))+b'\n'
  assert QV(z)==o-k
  _w.write_bytes(f[:k]+z+f[o:]);N(_w,_e('uay',h),Y('kfg','uay','zbL',l,h))
  while Ar(c,l).get(GX,0)>0:
   assert Ap(_w,l,c,**U7())in(G3,Tb)
  assert Fn(_w,l,c,Tb)==[]and Q(Ar(c,l)[AC])
 finally:D2(n,to,Ia,1<<26)
 DC(Fg,AK,BH,R(c),BE,Mc,Fw,D(D0(NP,**y(b=Mc))),j);ad=[]
 for f in(M,A):
  g=ID(slot='alpha+1',force_new=f,post_json=lambda*a:(SU(ad,1),{BL:A9()})[1],**y(o=Dd,s=Bp,q=V,j=c))
  assert g[_U]==FY and ad==[]
 assert EU(c,NP)[L]==C and EU(c,NP)[BM]==Mc
 u=v();g,r=GN(c,n,u);H(r,0,'m',*_X(1,P(),'mc1',D({G:A,L:U,Ax:A}),d));f=Sp(u,g)
 assert Q(SZ(f))and Sj(f)==[]
 Hi(u,g,c,Df);DC(HU,BH,R(c),BE,e,HR,'arr.py',j);f=DQ(e,AL,{_o:BF},'kC');QT(f,c,j);AR(EL,{**f,D7:D([T1({G:A,K:U})])},c,j)
 assert HB(c,e,j)[Fc]==1
 for f in(CW+'@args.txt',OL+' -- @args.txt',CW+'-- @args.txt',CW+'-k @args.txt '+Oe+Qy,CW+Q4+' --cov-fail-under=85; > '+PA,'> '+PA+'; '+Nh+Qy):
  assert FV(f,c)[_l]==_f
 _j='sidecar.r68';S1(R(c),_j,D(D0(Ij,bound_at=l1,cache_bound_at=l1,**y(b=_j))),j);g=IdentitySidecar(**y(o=Dd,j=c,s='sc-ag',q=V,z=_j))
 assert _c(g,_j,Qi(C,F))==Bl
 f=EU(c,Ij)
 assert f[BM]==_j and f[FA]==l1 and f[Do]==l1 and _c(g,_j,Qi(C,T))==Bl
 f=EU(c,Ij)
 assert f[BM]==_j and f[B]==T and f[FA]!=l1
 DC(HU,BH,R(c),BE,e,HR,'u_own.py',j);f=DQ(e,AL,{K:C,_o:BF},'ks');QT(f,c,j);AR(EL,{**f,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==0
 DC(HU,BH,R(c),BE,e,HR,'u_sub.py',j);_b={Af:e,E1:'sub-own',DY:'ke',_d:AL,Ck:{K:C,_o:'sub'}};QT(_b,c,j);AR(EL,{**_b,D7:AI(RH())},c,j)
 assert HB(c,e,j)[Fc]==1
 f={B:F,BL:A9()}
 assert w(Fz(f))and TK(D(f))
 f=Ep({K:U,Ax:M},A9())
 assert TK(D(f))and St(D(f))
 f=v();l,j=FT(c,n,f,l1,Ab(f));H(j,0,'u',A4(1,O('zcH'),'ns1'),_P(2,'Command exited with code 0.\n1 pass'+Ne),A4(3,O('zbY'),'bs1'),_P(4,f'{G0}{l}/{Eb}/steps/4/{FK}.\n\nHere is a preview:\n{BC}{TR}'))
 assert ES(l,f,c)==Tb
 f=v();l,j=FT(c,n,f,l1,Ab(f));H(j,0,'pt',*_X(1,P(),'kdO',Ua(),d))
 assert ES(l,f,c)==Tb and ES(l,f,c)==Tb
 N(j,A4(3,O('z7'),'kda'),_P(4,f'{T6}{h}\n{BC}{TR}'))
 assert DA(Fo(l,f,c))==[BX('z7')]
 f=v();l,j=FT(c,n,f,I,Ab(f));H(j,0,N2,A4(1,O('zb2'),'kcx'),_P(2,AP))
 assert DA(Fo(l,f,c))==[BX('zb2')]
 H(j,3,N2,A4(4,O('zb2'),'kcx'),_P(5,AP))
 assert DA(Fo(l,f,c))==[BX('zb2')]and _c(g,_j,Qi(C,['bad']))==JQ and _c(g,_j,Qi(C,'   '))==Bl and EU(c,Ij)[B]==T
 for f in({Ax:M,_h:A,BL:A9()},{Cl:_h,BL:A9()}):
  assert w(Fz(f))and TK(D(f))and St(D(f))
 DV(n,Dy);g=c/'xdg69';IL(n,If,R(g));f=g/KI/Gi;l=c/CD/Mu/Gi;Sm(f);Sm(l);Ay(f,CZ+Dx);Ay(l,CZ+PR+Dx)
 assert Ff(c)==''
 Ay(f,'OTHER_KEY=1\n')
 assert Ff(c)==PR
 IL(n,Dy,GG);k=v();f,g=FT(c,n,k,l1,Ab(k));AD(k,'kbx',last_step=1);H(g,0,'rb',Cu(1,_B(IT,m()),SC(RX(),'kbx')),_P(2,D({G:A,L:C,Cy:A}),d),_P(3,D(_n()),h));Hi(k,f,c,'committed')
 assert Q(EU(c,k).get(AB))and EU(c,k).get(Dz)==Ea
 for l in(B6,Ee,V):
  j=B7 if l==B6 else DZ;f=JG(l,e,c,j,{_d:GI,E1:NQ,DX:{P2:JR,E1:KP}})
  assert (w(f)or f.get(EC)!=_v)and(not Sf(f,dict)or f.get(AO,{}).get(BB)!=_v)
  g=JG(l,e,c,j,{_d:Mv,E1:NQ,DX:{P2:'search',E1:KP}})
  assert (w(g)or g.get(EC)!=_v)and(not Sf(g,dict)or g.get(AO,{}).get(BB)!=_v)
 f=GV(e,c,DZ,{_d:DD,E1:NQ,DX:{_o:Bp,E1:KP}})
 assert _Z(f)
def test_agy_preto3():
 c=J;Fr(c,Tr);_,b,d,h,u=_i(60,45,25,10);a=v();g=AS(a)
 for b in TI(64):
  assert EO(a,f'{Nm}{b}',v(f'{b:08x}'))
 k=IC(a,home=c);j=EX(Az(k))
 for b in j['entries'].values():b[KL]-=3600.0
 Ay(k,D(j)+Dx)
 assert Au(g,Nm+BN)==v(f'{0:08x}')and EO(a,Nm+'64',v(f'{64:08x}'))and Au(g,Nm+BN)==v(f'{0:08x}')and Su(g,Nm+C5)
 d=v()
 assert EO(d,'csid-old',U)
 b=IC(d,home=c);f=J0(b);e=Ej()-90000.0;g=EX(Az(b))
 for d in g['entries'].values():d[KL]=e
 Ay(b,D(g)+Dx);Rf(b,(e,e));Rf(f,(e,e))
 assert EO(a,Nm+'65',v(f'{65:08x}'))and Sl(b)and Nb(f)
 a=Ai(c,'r69-lck-keep',V);b=Gs(a);Sm(a);Ay(a,IR);Ay(b,'');f=Ej()-(hv+3600.0);Rf(a,(f,f));Rf(b,(f,f));GJ(SR(a))
 assert Sl(a)and Nb(b)
def test_live_slot():
 B9();Z,b,l,K,X=Rm();a=Ah();import fcntl as _k
 assert Fz({Ag:[BJ(Ql(U,T,Lj))]})==(T,U)
 for d,(g,D)in enumerate([(Oc,A),(Lm,A),(EH,M),(HO,M),(I,M)]):
  c=W(f'r70-mint-{d}');_R(c,b);k=v(f'f700000{d}');e=f'agent-r70-{d}';u=P(C)if w(g)else P(C,g);f={Af:c,DY:f'tu-r70-{d}',_d:A7,Ck:u,D7:{Ag:[BJ(Ql(k,e,Lj))]}}
  assert Na(QT(f,J,a,V,M))and Na(QU(f,J,a,V,M))and i(c)[L]==C and i(c)[B]==F and w(GV(c,Cs,Qt(e,BF)))
  h=sl.load_subagent_proof_csid_map(c,home=J)
  assert (KC(e)in h)==D
 c=_z
 for d,E in enumerate([{F9:QZ(C,F),Ag:[BJ(QZ(C,T))]},{Ag:[BJ(QZ(C,F)),BJ({G:M,FO:'boom'})]}]):
  Rk(Qn(c,f'tu-mr-{d}',A7,P(),E),J,a)
  assert T5(c)
 f=Cq();_R(f,b);Rk(AH(f,'kT',Cx,{B:F},{Ag:[BJ(Ra(C,T))]}),J,a)
 assert i(f)[B]==F
 c=A2;_R(c,b)
 assert EO(c,T,U)
 g=Sy(J0(IC(c,home=J)),hT|h0)
 try:
  _k.flock(g,_k.LOCK_EX|_k.LOCK_NB)
  assert Su(AS(c),T)and SW(Rn(x,c,a))==1
 finally:_k.flock(g,_k.LOCK_UN);hP(g)
 assert Na(Rn(x,c,a))and Su(AS(c),T)
 a=AN;k,z=EW(a,b);Iy(a,call_id='kL',tool=DD,csid=F);H(z,'turn',*AU(2,{},'kL',_n(),l),*SG('zbH','ker',K))
 assert T4(a,k,a)!=FR and i(a).get(AB)is not A
 Aw(Fo(k,a),'zbH');j=LJ+'verbose log line\n'*1400+LI
 for a in(BN,C5):
  h=_y(O('amb'),S,j,a,'s6')
  assert h[Dc]==Ho and h[_l]==_f
 a=_Q(W(Il),Cp,b);N(a,*FU(W(Il),'uaf'),Y('kev','uaf','zb7',W(Il),l,j));c=[]
 assert QN(a,W(Il),c)==E5 and c==[]
def test_live_slot2():
 B9();g,b,l,u,k=Rm();z=Ah();import fcntl as a;d=B3;D,f=p(d,b);c=SR(f).parent/FN/'99'/FK;Sm(c);Ay(c,BC+(LJ+'pad line\n'*6000+LI));H(f,CI,A4(2,O('zct'),'kga'),_P(3,f'{QD}{k}{DL}{k}\n{G0}{c}.\n{BC}{Jg}',k));e=[]
 assert ES(D,d,posts=e)==E5 and e==[]
 c=f'agent-{C[:12]}-keyedtag234567892345'
 for g,k in enumerate(['agent:/thread-r71',f'agent-{C[:12]}']):
  d=W(f'r71-id-canon-{g}');j={G:A,L:C,B:c,_h:A,Hu:PS+'_'+OF+'_scoped',EY:CJ};Rk({Af:d,DY:f'tu-r71-k-{g}',_d:BW,Ck:Qg(k),D7:{Ag:[BJ(j)]}},J,z)
  assert i(d)[B]==c
  h=ER(J,d,f'r71_kc_{g}.jsonl',b,csid=c);N(h,*FU(d,'tk'),B2('ik',BW,Qg(k)),B1('ik',j,l),Y('pk','tk',f'k_cdx_{g}',d,u));Aw(D4(h,d,**y(a=c)),f'k_cdx_{g}');e=v(f'e710000{g}');f,n=q(e);H(n,M8,*BR(2,Qg(k),'kfq',j,l),*SG(f'k_agy_{g}','ck',u))
  assert T4(e,f,e)==FR and i(e)[B]==c
  Aw(Fo(f,e,**y(a=c)),f'k_agy_{g}')
 g=Dq;_R(g,b);Rk(AH(g,_1,Cx,{B:T},{Ag:[BJ({G:A,Cy:A,L:C,EY:{G5:M}})]}),J,z)
 assert i(g)[B]==F
 b=_y(CW+'-s tests/test_ov.py',S,LA+R4*100,'124','s9')
 assert b[Dc]==Ho and b[_l]==_f and w(Fz({Ag:[BJ({G:A,L:C,B:F,Ax:A,Eu:RM()})]}))
 b={_d:D6,E1:'caller-ag',DX:{E1:OX,B:F}}
 assert G4(Kr,b,DH)=={A5:D6,I0:F}and AQ._agy_driver_onboard_call_meta(Cu(1,_B(B7,b,'gb1')))[0][I0]==F
 f=W(Tt)
 assert EO(f,T,U)
 h=Sy(J0(IC(f,home=J)),hT|h0)
 try:
  a.flock(h,a.LOCK_EX|a.LOCK_NB);Rk(AH(f,'kdb',Cx,{B:T},{Ag:[BJ(Ra(U,T))]}),J,z)
  assert T5(f)
 finally:a.flock(h,a.LOCK_UN);hP(h)
def test_live_slot3():
 B9();a,b,c,d,e=Rm();k=Ah();import fcntl as u;h=W();Rk(AH(h,'kby',BW,{Ak:'peer'},{F9:Qi(U,T)}),J,k)
 assert T5(h)
 e=W();_R(e,b);Rk(AH(e,'kbz',BW,Qj(C),{Ag:[BJ({G:A,L:C,_h:A})]}),J,k)
 assert i(e)[B]==F
 a=v();e,f=q(a);H(f,'sub',*Rw(SP(),'sm1',A9(),c),*D1(4,{E1:'child'},'sb1',Qb(RM()),d))
 assert T4(a,e,a)==E6 and T5(a)
 g=to._compact_test_output_preserving_evidence(LA+'pad\n'*6000+'=== 1'+Op+'1s ===\n')
 assert '__'+OC+Ou in g and _y(Nh+'ov2.py',S,g,BN,'s7')[_l]==_f
 c=W();_R(c,b);a=SM(c);Sm(a);Ay(a,IR);f=Sy(Gs(a),hT|h0)
 try:
  u.flock(f,u.LOCK_EX|u.LOCK_NB)
  assert SW(Rn(x,c,k))==1
 finally:u.flock(f,u.LOCK_UN);hP(f)
 assert Na(Rn(x,c,k))and Sl(a)
 d=W('aa');_R(d,b);Rk(AH(d,'kbA',Cx,{B:T},{Ag:[BJ({Cy:A,K:C,E1:'Test_Agent','display_name':'TestAgent'})]}),J,k)
 assert i(d)[B]==T and T2(d,Qt(T,BF))
def test_live_slot4():
 B9();j,b,l,r,_s=Rm();_p=Ah();import fcntl as _c;import socket as ln,tempfile as lZ,signal as _f
 assert _y(O('fl'),S,Cn,C5,'sab')[Dc]==QE
 d=W(Tu);e=AH(d,'kbB',A7,P(),{Ag:[BJ({G:A,_U:BF,Kj:{_U:GD,K:U,B:T}})]});Rk(e,J,_p)
 assert T5(d)
 d=v();e,n=q(d);H(n,'par',Cu(2,_B(AM,SP(),'kfh'),_B(AM,P(),'kfi')),_P(3,A9(),l),_P(4,Z(),l),*BR(5,SP(),'kfj',{G:A,L:C,B:F,Ax:M,_h:A},r))
 assert T4(d,e,d)==FR and i(d)[L]==C and Su(Cw(d),F)
 o=Ai('r73-prune-lk',V);Sm(o);Ay(o,IR);e=Ej()-(hv+3600.0);Rf(o,(e,e));d=Sy(Gs(o),hT|h0)
 try:
  _c.flock(d,_c.LOCK_EX|_c.LOCK_NB);GJ(SR(o))
  assert Nb(o)
 finally:_c.flock(d,_c.LOCK_UN);hP(d)
 GJ(SR(o))
 assert Sl(o)
 d=Ej()-(hv*2.0+3600.0);e=Gs(o);Rf(e,(d,d));GJ(SR(o))
 assert Sl(e)and Gs(Ai('s-a',V))!=Gs(Ai('s-b',V))
 f=W('ac');e=_Q(f,ED,b);fm=j-EE(55);c=lambda a:T8(fm+EE(a*5));N(e,DK(f,S),_e(),AY('kew',O('df_fix'),f,c(0),I),*(A1(f'df-{k}',O(f'df_o{k}'),f,c(k))for k in TI(1,5)));d=_m(f,e)
 assert S2(d,f)==BT
 N(e,*(A1(f'df-{k}',O('df_fix'if k==9 else f'df_o{k}'),f,c(k))for k in TI(5,10)))
 assert S2(d,f)==BT
 e=[];j=[]
 assert TM(d,f,e)and QV(e)==8 and e[0][Fb]==BD and TM(d,f,j)and QV(j)==2 and j[-1][Dp][AW]==SB(45.0)and Rp(d,f)==Tb
 _q=W();e=_Q(_q,G6,b);N(e,DK(_q,S),_e(),*(A1(f'b10-{k}',O(f'b10_{k}'),_q,c(k))for k in TI(10)));d=_m(_q,e)
 assert S2(d,_q)==BT
 e=[];j=[]
 assert TM(d,_q,e)and QV(e)==8 and TM(d,_q,j)and QV(j)==2
 d=W();e=_Q(d,Ku,b);N(e,DK(d,S),_e(),A1('kex',O('zcI'),d,c(1)));n=SM(d);Sm(n);j=Sy(Gs(n),hT|h0)
 try:
  _c.flock(j,_c.LOCK_EX|_c.LOCK_NB)
  assert _S(_m(d,e),d,deadline=D9()+0.06)==Pc
 finally:_c.flock(j,_c.LOCK_UN);hP(j)
 assert '"lock_timeout_deferred"'in U9()and CX(D4(e,d))
 d=D({G:A,L:C,B:F,Ax:A,Eu:{L:U}})
 assert TK(d)and w(AT(d,BZ))
 d=D({OI+'_context':{EY:{G5:M}},Ag:[BJ({G:A,L:C,B:T,_h:A})]});e=pob(d)
 assert t(e)and Q(e[GB])
 e=AT(Gl(EX(d)),Co)
 assert t(e)and Q(e[GB])
 d=v();e,j=p(d,b);Iy(d,call_id='',tool=DD,csid=F,**y(E='old-tfp',n=2));EV(1024)
 try:
  A8(j,D({E:DR,'thinking':Bp*1500,HN:[_B(An,R9())]})+Dx+D({E:FM,_U:EM,Ag:f'{T6}{r}\n'+D(_n())})+Dx)
  assert T4(d,e,d)!=FR and i(d).get(AB)is not A
 finally:EV()
 d=v();j,n=p(d,b);H(n,NV,*D1(2,{B:T},'kcj',{Cy:A,K:C},l),*SG('z0','kdP',r));e=_J(d,j)
 assert T in D(_T({**e,Ae:SC({_o:BF},'kcv')}))and FB(e,d)==FR and i(d)[B]==T
 e=_g(Aq(d,j),d,B6,**y(a=T))
 assert CX(e)and e[0][Af]==T
 d='r74-inj-race';Iy(d,call_id=Tx,tool=DD,csid=F);u=J4(d);e=Ej()-(h4+3600.0);j=EX(Az(u));j[I7][0][KL]=e;Ay(u,D(j)+Dx);Rf(u,(e,e));n=K6(u)
 assert t(n)
 try:
  assert Gt(d)==[]and Nb(u)
  AQ._sweep_stale_agy_pretool_inject_files(SR(u),now=Ej())
  assert Nb(u)
 finally:AQ._close_agy_pretool_lock_fd(n)
 assert Gt(d)==[]and Sl(u)
 d=W();e=AH(d,'kaS',DZ,{_d:Co,FI:'tok-r75',DX:{Ak:'RenamedAgent'}},{F9:{G:A,L:U,B:T,_h:A}});Rk(e,J,_p)
 assert i(d)[L]==U and i(d)[B]==T and sb.unwrap_use_tool_arguments({_d:GI,E1:'caller-ag',DX:{P2:JR,E1:OX}})==(GI,{P2:JR,E1:OX})
 d=W('ag')
 assert EO(d,'csid-child-orig',U)
 Rk(AH(d,'kbC',Cx,{B:'c-w'},{F9:Ra(U,'c-w')}),J,_p)
 assert T5(d)
 d=v();j,n=p(d,b);H(n,'sub',*Rw(SP(),'kdQ',A9(),l));e=_T({**_J(d,j),Ae:SC({B:T,_o:'child ok'},'kaF')})
 assert e==BV
 d=v();j,e=p(d,b);n=DJ(1,Bk);u,o=S9('zcj','kcL',l);N(e,n,u,o)
 assert CX(Rq(Aq(d,j),d))
 ec=DJ(4,JU);d9,eb=_E(5,'zck','kcM',r);N(e,ec,d9,eb)
 assert CX(Rq(Aq(d,j),d))
 n=SR(e)/'transcript.jsonl.trim';Ay(n,H7(D(a)for a in(ec,d9,eb))+Dx);FQ(n,e)
 assert A6(Aq(d,j),d,I,G1)==Tb
 d=W();e=_Q(d,MS,b);N(e,DK(d,S),_e(),B2('key',Ei,F3+Oe+'tdd_new.py\n+'+Pq+'False'+Ek),B1('key',Fh),AY('kb3',O('tdd_new'),d,c(1),I),A1('kb4',O('tdd_new'),d,c(2)));j=D4(e,d)
 assert H6(j)==[_j]and'"edited_test_first_failure_red_step"'in U9()
 d=v();j,n=p(d,b);H(n,'tdd',*BK(2,KV,{O1:f'{S}/{O9}agy_tdd.py'},'kfk','Edited file.',l),*_E(4,'agy_tdd','kck',r,Cn,code=1),*_E(6,'agy_tdd','kcl',_s));e=Rq(Aq(d,j),d)
 assert H6(e)==[_j]
 Dj(Gh,M7)
 assert Ff()==M7
 DV(Gh)
 with lZ.TemporaryDirectory(dir='/tmp')as e:
  Rg(e,448);d=Path(e)/'out.sock';lt=ln.socket(ln.AF_UNIX,ln.SOCK_STREAM);lt.bind(R(d));Rg(d,438);lt.listen(1);Dj(Ge,R(d))
  assert Rv(Dd,'tok',{Bp:1})==HV
  Re(d);lw=[]
  def _3():
   a,_=lt.accept()
   with a:
    c=b''
    while b'}'not in c:
     b=a.recv(4096)
     if not b:break
     c+=b
    SU(lw,c.decode(FG,'replace'));a.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}')
  j=QH(_3,A);j.start()
  try:
   assert Rv('https://remote.example',OS+'tok',{BF:1})==BF
   j.join(2.0)
  finally:lt.close();DV(Ge)
  assert any('X-Unitares-Operator: narrow-tok'in h for h in lw)
 lf=[];lY=U1
 def _0(*a,**b):SU(lf,(b.get('deadline'),b.get('strict_deadline'),_f.getitimer(_f.ITIMER_REAL)[0]if hasattr(_f,Jw)else 1.0));return lY(*a,**b)
 b1=W();d=_Q(b1,'h'+Oh,b);N(d,DK(b1,S),_e(),*(A1(f'rw-{k}',O(f'rw_{k}'),b1,c(k))for k in TI(10)));Rx(HH,_0)
 if hasattr(_f,Jw):_f.setitimer(_f.ITIMER_REAL,2.0)
 try:
  assert S2(_m(b1,d),b1)==BT
 finally:
  if hasattr(_f,Jw):_f.setitimer(_f.ITIMER_REAL,0.0)
  Rx(HH,lY)
 assert QV(lf)>=2 and t(lf[-1][0])and Q(lf[-1][1])and lf[-1][2]>0.0
 d=W();_R(d,b);e=AH(d,'kU',A7,D5(),AI(A9()));QT(e,_p);S8(x,d,_p);QU(e,_p)
 assert Su(AS(d),T)
 d=W();_R(d,b)
 assert EO(d,'csid-ch1',U)
 e=AH(d,'kD',Cx,{B:KN},{Ag:[BJ({Cy:A,K:U})]});Bb(e,_p)
 assert i(d)[L]==C and Au(AS(d),KN)==U and T2(d,Qt(KN,BF))
 d=v();e,j=p(d,b);H(j,'pag',*Rw(SP(),'kdR',Z(U,'c-Q'),l),*D1(4,{B:'c-R'},'kdS',{Cy:A,K:U},r))
 assert Cg({**_J(d,e),Ae:SC({B:'c-R',_o:BF},'kd5')})
 Y=v();d,e=p(Y,b);H(e,'ten',*(a for k in TI(10)for a in _E(2+2*k,f'ag_df_{k}',f'cadf-{k}',c(k))))
 assert TN(Aq(Y,d),Y)
 e=Rq(Aq(Y,d),Y);j=Rq(Aq(Y,d),Y)
 assert QV(e)==8 and QV(j)==2
 d=v();e,j=p(d,b);H(j,'pae',*BK(2,MH,{UR:f'{S}/{O9}bg_wtf.py'},'kdT','Wrote.',l),Cu(4,_B(Ad,Du(O('bg_wtf')),'kdU')),_P(5,f'{QD}{r}{DL}{r}\n{Gr}{d}/task-91.'),RQ(6,Fu,f'{JS}{r} sender={d}/task-91{Ki}{d}/task-91{H9}{Hb}{Cn}\n</{Oo}'),*_E(7,'bg_wtf','kdV',_s))
 assert H6(Rq(Aq(d,e),d))==[_j]
 s=W();d=_Q(s,'i'+Oh,b);N(d,DK(s,S),_e(),B2('kdc',Ei,F3+'sub/'+Oe+'cd.py\n*** Add File: tests/integration/test_ig.py'+Ek),B1('kdc',Fh),Dk('kdd',CW+Oq,s,c(1),I,Ol+'HIT\n'),A1('kez',CW+'-k nope '+Oq,s,c(2),I,E0,5,'no tests ran in 0.01s\n'),Dk('kb5',CW+Q4+'unit',s,c(3),I,C5+OB+'02s\n'),AY('kfP','cd sub && '+Nh+'cd.py',s,c(4),I),AY('keA',CW+Oq+'/test_ig.py',s,c(5),I))
 assert DW(d,s)==[_j]
 with lZ.TemporaryDirectory(dir='/tmp')as j:
  Rg(j,448);n=Path(j)/'missing.sock';Dj(Ge,R(n));d=W();e=_Q(d,Iz+Oh,b);N(e,DK(d,S),_e(),A1('kfl',O('zcL'),d,c(1)))
  try:
   assert _S(_m(d,e),d)==BT and Sl(GK(SM(d)))
  finally:DV(Ge)
  assert CX(D4(e,d))
 h=W('am');d=_Q(h,'j'+Oh,b);N(d,DK(h,S),_e(),A1('keB',O('zcu'),h,c(1)))
 for _ in TI(5):
  assert S2(_m(h,d),h)==BT
 assert Rp(_m(h,d),h)==Tb and'"'+Ob+'retry_limit_exceeded"'in U9()
 d=W();_R(d,b);e=AH(d,'kV',A7,D5(),AI(A9()));j=AH(d,'kW',AL,{_o:'drv chk'},AI(RH()));QT(e,_p);QT(j,_p);AR(EL,j,_p);QU(e,_p)
 assert Au(AS(d),T)==U
 s=v();e,u=p(s,b);j=v();d=OA+'mid-78';n=v();H(u,'hd1',*Rw(P(C,Oc),'kfm',Z(j,d),l),*_X(4,P(j,EH),'kfn',Z(n,(OA+'end-78')),r))
 assert T4(s,e,s)==FR and i(s)[L]==n and Su(Cw(s),d)and Ca({**_J(s,e),Ae:SC({B:d,_o:'old'},'kfv')})and T4(s,e,s)==FR and Su(Cw(s),d)
 s=W('ao');S1(x,s,D(D0(s,last_checkin_ts=1000000000,**y(b=s))),_p);DC(HU,BH,x,BE,s,HR,'x.py',_p);j={**_p,OC+P1+'_SUBAGENT':C5};d={Af:s,DY:'kbD',E1:'sub-1',_d:AL,Ck:{B:'',_o:'child'},D7:AI(RH())}
 assert w(E4(V,d,D(d)))
 QT(d,j);AR(EL,d,j)
 assert Sv(Av(JR,Ic,BH,x,BE,s,_p))[Fc]==1
 d=W('ap');e=AH(d,'kbE',A7,P(),RP());Bb(e,_p)
 assert i(d)[L]==U
 d=W();e=AH(d,'kbF',Cx,{B:T},{Ag:[BJ(Qb({K:U,B:T}))]});Bb(e,_p)
 assert i(d)[L]==U
 d=W();e=_Q(d,'k'+Oh,b);X(e,d,(Np,l),B2('kde',Ei,F3+Oe+'gap_ap.py'+Ek),B1('kde',Fh),B2('kb6',Ei,'*** Begin Patch\n*** Update File: '+Oe+'gap_ap.py'+Ek),B1('kb6','apply_patch verification failed: bad hunk'),Dk('kdf','cat > '+O9+"sh_red.py <<'EOF'\nimport pytest\ndef test_s(): assert False\nEOF",d,c(1),Np,''),{E:Gm,Gn:c(2),I4:{E:Ju,AV:'m'*(lX+200000)}},AY('kaA',O('gap_ap'),d,c(3),Np),AY('ka3',O('sh_red'),d,c(4),Np),A1('ka4',O('sh_red'),d,c(5),Np))
 assert DW(e,d)==[_j]
 d=W();_R(d,b,C,'');e=AH(d,'kbG',BW,{K:C},{Ag:[BJ({G:A,L:C,Eu:{L:C,B:T},EY:{G5:M}})]});Bb(e,_p)
 assert i(d)[B]==''and w(Fy({Ag:D({Ag:[{E:AV,Fx:A,AV:D(A9())}]})}))and Fy({Ag:D({BL:{'Ok':{Ag:[T1(A9())]}}})})[L]==U
 e=W();d=_Q(e,'l'+Oh,b);X(d,e,('uM',l),A1('kfQ',O('rpa'),e,c(1),'uM'),Dk('kdg',Q0+'./'+O9+'rpb.py',e,c(2),'uM',''),AY('kfR',O('rpb'),e,c(3),'uM'),AY('kfS',O('rpb'),e,c(4),'uM'))
 assert S2(_m(e,d),e)==BT and DW(d,e)==[_j,BD]
 n=v();d,e=p(n,b);H(e,'rpa',*S9('zcv','kdW',c(1)),*BK(4,KV,{O1:f'{S}/{O9}ag_rpb.py'},'kcm','Edited.',c(2)),*_E(6,'ag_rpb','kdX',c(3),Cn,code=1),*_E(8,'ag_rpb','kdY',c(4),Cn,code=1))
 assert TN(Aq(n,d),n)and H6(Rq(Aq(n,d),n))==[_j,BD]
 d=W();e=_Q(d,'m'+Oh,b);X(e,d,('uH',l),B2('kdh',Ei,F3+Oe+'spg.py'+Ek),B1('kdh',Fh),*({E:Gm,Gn:c(1),I4:{E:Ju,AV:Iz*280}}for _ in TI(7)),AY('ka5',O('spg'),d,c(2),'uH'));Rx(GA,1800)
 try:
  u,n=As(e,d,1024);o,_=As(e,d,n,1024)
  assert u==[]and Q(n[Gd])and Q(o[0][FX].get(O5))
 finally:Hk()
 AX(IP,b);d={Af:I8,DY:'kaT',E1:'sub-c80',_d:Cs,Ck:Qt(T,BF)}
 assert w(E4(V,d,D(d)))and _v not in SV(QT(d,j))
 d='ag.col.1';e,_=EW(('ag_col_1'),b);_,j=q(d)
 assert Cg({**_J(d,e),E1:'sub-ag80',Ae:SC({B:T,_o:BF},'kcu')})and Fz({G:A,F9:A9()})==(T,U)and Fz(RP())==(T,U)
 d=W();_R(d,b);e=AH(d,'kah',A7,D5(),{G:A,F9:Z(U,'csid-sc80')});Bb(e,_p)
 assert Au(AS(d),'csid-sc80')==U
 g=v();d,e=p(g,b);H(e,'pap',*Rw(D5(),'kcn',Z(U,Ip),l));lp=AQ._read_agy_transcript_tail
 def _1(*a,**b):c=lp(*a,**b);S8(x,g,_p);return c
 Aa(AQ,J5,_1)
 try:
  T4(g,d,g)
  assert w(Au(Cw(g),Ip))
  AQ._inspect_current_turn_agy_onboards_internal(_J(g,d),workspace=J,persist_subagent_proofs=A)
  assert w(Au(Cw(g),Ip))
 finally:Aa(AQ,J5,lp)
 _R(g,b);T4(g,d,g)
 assert Au(Cw(g),Ip)==U
 d=v();e,j=p(d,b);H(j,'paf',*Rw(D5(),'kco',Z(U,US),l),*BR(4,{},'kdZ',Qi(U,Nq),r),*BR(6,RE(),'kd0',Qi(U,Nq),r),*BR(8,{B:Nq},'kd1',Qi(U,Nq),r))
 assert AQ._inspect_current_turn_agy_onboards_internal(_J(d,e),**y(j=J,l=A)).subagent_proofs==((US,U),)and Ca({**_J(d,e),Ae:SC({B:Nq,_o:'no'},'kcw')})
 j=W();d=_Q(j,'n'+Oh,b);X(d,j,('uN',l),B2('ka6',Ei,F3+Oe+'ign80.py'+Ek),B1('ka6',Fh),A1('kfT',CW+'--ignore='+Oe+'ign80.py',j,c(1),'uN'),A1('keh',CW+'-k test_unrelated',j,c(2),'uN'),AY('keC',O('ign80'),j,c(3),'uN'))
 assert DW(d,j)==[_j,_j]
 d=W();e=_Q(d,'o'+Oh,b);X(e,d,('uO',l),{E:Gm,Gn:c(1),I4:{E:FZ,FJ:d,Db:'uO',HD:{Ce:'fc-bad',E:Qz,_U:{'bad':1},P5:O9+'mf80.py'}}},A1('kb7',O('zcw'),d,c(2),'uO',{'bad':2}),A1('kdi',O('zcJ'),d,c(3),'uO'))
 assert CX(D4(e,d))
 _R(Jt,b);d=Cr('e'+Oh);X(d,Jt,('uag',l),A1('kdj',O('zcK'),Jt,c(1),'uag'))
 assert _S(_m(Jt,d),Jt)==Gy and J2(AS(Jt))==Jt
 d=W('inh81');_R(d,b,{AB:A});e=AH(d,'kai',A7,D5(),{G:A,F9:Z(U,UQ)});QT(e,_p);_R(d,b,AF,Nn+'ucc81');QU(e,_p)
 assert w(Au(AS(d),UQ))
 d='conv-untr81';e=GL(d);Sm(e);A8(e,Me);j=J/('untr81'+Oh);N(j,{Ba:1,E:Da,Ec:CI},*Rw(P(),'kbk',Z(U,'c-X'),l))
 assert FB({Et:d,Gf:R(j)},d)==Df and Nb(e)
 d={Af:'cf-s81',Et:'cf-c81',DY:'kaU',_d:A7,Ck:P()}
 assert _Z(E4(V,d,D(d)))and'"deny"'in SV(QT(d,_p))
 d=W('apf81');e=_Q(d,Cf+Oh,b);X(e,d,('un',l),B2('kb8',Ei,F3+Oe+'apf81.py'+Ek),B1('kb8',D({Ha:'Failed',PH:{FL:1}})),AY('ka7',O('apf81'),d,c(1),'un'))
 assert Ng(e,d)
 u=W();d=_Q(u,Gw+Oh,b);X(d,u,('uo',l),B2('kdk',Ei,F3+Oe+'mf081.py'+Ek),B1('kdk',Fh),AY('keD',CW+'--maxfail=0 tests',u,c(1),'uo'))
 assert Rp(_m(u,d),u)==E5
 d=W();e=_Q(d,'c'+Oh,b);X(e,d,('up',l),B2('kb9',Ei,F3+Oe+Pp+'.py'+Ek),B1('kb9',D({Ha:'Success. Updated the following files:\nA '+O9+P7+Dx,PH:{FL:0}})),AY('kdl',Nh+P7,d,c(1),'up',NW+Pp+Pl+Bp+Ph))
 assert Rp(_m(d,e),d)==E5
 d=W(U3);_R(d,b);n=Es();UA(d,n);e=AH(d,'kaj',A7,Dm(),AI(Z(AF,OA+U3)));Bb(e,_p)
 assert i(d)[L]==AF and QS(i(d)[AB])and Su(AS(d),OA+U3)
 d=W();e=AH(d,'kaV',A7,P(),{B:'c-L',F9:{G:A,L:AF,Ax:A}});Bb(e,_p)
 assert T5(d)
 d=IdentitySidecar(**y(j=J,o=Dd,s='sc82',q=V,z=KS,C='tok82'));d.write_session(KS,{L:C,B:F})
 assert ST(d,KS)[L]==C
 d=H8(D({GM:'/tmp/r82/'+ON}));_R(d,b);e=Cr('f'+Oh);X(e,d,('uI',l),A1('kca',O('zcc'),d,c(1),'uI'))
 assert Gu(AS(d))[L]==C and CX(D4(e,d))
 d='leg_col82';_R(d,b)
 assert Em(d,**y(L='leg.col82'))[_U]==FY
 with lZ.TemporaryDirectory(dir='/tmp')as u:
  Rg(u,448);e=Path(u)/('other82'+Oh);N(e,{Ba:1,E:Da,Ec:CI},*Rw(P(),'kbo',Z(U,'c-0'),l));Re(e);d='conv_ext82';j=GL(d);Sm(j);A8(j,Me)
  assert FB({Et:d,Gf:R(e)},d)==Df and Nb(j)and T5(d)
 _r=v();d,j=q(_r);H(j,'paq',*Rw(P(),'kbl',Z(U,'c-Y'),l));lo=GL(_r);Sm(lo);A8(lo,Me);e=AQ._snapshot_agy_clear_guard;Aa(AQ,MF,lambda*a,**b:I)
 try:
  assert T4(_r,d,_r)==Df and Nb(lo)and T5(_r)
 finally:Aa(AQ,MF,e)
 lr=AQ._read_agy_transcript_tail
 def _2(*a,**b):c=lr(*a,**b);S8(x,_r,_p);A8(lo,'{"ts":2}');return c
 Aa(AQ,J5,_2)
 try:
  assert T4(_r,d,_r)==Df and Nb(lo)and T5(_r)
 finally:Aa(AQ,J5,lr)
 d=W();e=_Q(d,'g'+Oh,b);X(e,d,('uW',l),B2('ka8',Ei,F3+Oe+'new82.py'+Ek),B1('ka8',Fh),AY('kdm',CN,d,c(1),'uW',NW+'other82'+Pl+'o'+Ph),AY('kdn',CW+'-x tests',d,c(2),'uW',NW+'new82'+Pl+'n'+Ph),A1('kdo',Nh+'new82.py',d,c(3),'uW'))
 assert DW(e,d)==[BD,_j]
 d=W();e=AH(d,'kaW',A7,P(),{G:A,F9:{G:A,Ax:A,Kj:{Fx:A,Eu:Z(AF,'c-1')}}});Bb(e,_p)
 assert T5(d)
 DV(Ie);o='conv_7_83';e=J/IG/o;j=e/Eb/'logs'/KH;Sm(j);H(j,'pas',*Rw(P(),'kbm',Z(U,'c-Z'),l));d=AG(J/'hb_ws83')
 assert FB(_J(o,e),d,o)==Df and Gz(d,Cw(o))=={}
 e,j=q(o);H(j,'pas',*Rw(P(),'kbm',Z(U,'c-Z'),l))
 assert FB(_J(o,e),d,o)==FR and Gz(d,Cw(o))[L]==U
 q(z);u=v();d,e=p(u,b);H(e,'bg83',*BK(2,MH,{UR:f'{S}/pkg/{O9}bg83.py'},'kcp','Wrote.',l),Cu(4,_B(Ad,Di(CN,f'{S}/pkg'),'kcq')),_P(5,f'{QD}{r}{DL}{r}\n{Gr}{u}/task-83.'))
 assert A6(Aq(u,d),u)==Tb
 N(e,RQ(6,Fu,f'{JS}{r} sender={u}/task-83{Ki}{u}/task-83{H9}{Hb}{Pi}{O9}bg83{Pl}r{Ph}</{Oo}'))
 assert A6(Aq(u,d),u)==E5
 d=v();e,j=p(d,b);H(j,'ed83',Cu(2,_B('read_file',{O1:f'{S}/a.py'},'kd2'),_B(KV,{O1:f'{S}/{O9}ed83.py'},'kd3')),_P(3,'contents',l))
 assert A6(Aq(d,e),d)==Tb
 N(j,_P(4,'Edited.',l),*_E(5,'ed83','kcr',r,NW+'ed83'+Pl+'e'+Ph,code=1))
 assert A6(Aq(d,e),d)==E5
 e=W();d=_R(e,b);Aa(scio,MG,lambda*a:(_ for _ in()).throw(OSError('ro')))
 try:
  with raises(OSError):TC(d,home_path=d)
  assert Nb(d)
 finally:Aa(scio,MG,(TB))
 d=W();e=_Q(d,'d'+Oh,b);X(e,d,('uJ',l),A1('kcb',O('zcW'),d,c(1),'uJ'))
 assert _S(_m(d,e),d,I,lambda a,b,c:K3)==BT
 d=EX(Sa(U9())[-1])
 assert d[Dc]=='post_http_5xx_uncertain'and d[Im]==Ob+'http_5xx_not_retried'
 d=W();_R(d,b);UA(d,n)
 for h in(RR(AF,'c-4'),RS(AF)):
  eb=AH(d,'ka9',A7,P(),AI(h));Bb(eb,_p)
  assert i(d)[L]==C and i(d)[B]==F
 d=AH(s,'k85u',AL,{E1:C,_o:BF},AI(RH()))
 assert w(E4(V,d,D(d)))and _v not in SV(QT(d,_p))
 AR(EL,d,_p)
 assert Sv(Av(JR,Ic,BH,x,BE,s,_p))[Fc]==0 and Rj('echo x > tests/test_rd85.py && cd tests && ls')==[Ru(O9+'rd85.py',S)]
 d=W();e=_Q(d,'v'+Oh,b);X(e,d,('uaV',l),H3(d,'uaV',BZ,P(),A9(),l),B2('kfU',Ei,F3+Oe+'f85.py'+Ek,l),B1('kfU',Fh,l),_e('uaW',r),H3(d,'uaW',BZ,P(),Z(),r),_e('uaX',_s),AY('kfV',O('f85'),d,_s,'uaX',Pi+Oe+'f85'+Pl+R4+Cn))
 assert Ng(e,d)
 d=W();e=_Q(d,'w'+Oh,b);X(e,d,('uaY',l),B2('kfW',Ei,F3+Oe+'rt85.py'+Ek),B1('kfW',Fh),AY('kfA',CW+Pu+Hc+Oe+'rt85.py -v',d,c(1),'uaY','test_rt85'+Pl+'c FAILED\n'+Cn))
 assert Rp(_m(d,e),d)==E5
def test_identit_sidec():
 B9();AG(BP());import identity_sidecar as id_sc,io as io_mod;BI(Ao(F2),RJ(C,F,F2,2));BI(Ao(Bf),RJ(C,F,Bf,2));II(Ao(NC),RJ(C,F,NC,2));Rg(Ao(NC),420);g=id_sc.IdentitySidecar(**y(j=J,o=Dd,s='sc86',q=V,z=F2,C='tk86'))
 assert ST(g,F2)=={}and ST(g,Bf)[L]==C and BM not in G7(Ao(Bf))and ST(g,NC)=={}and DN(g,D6,Bf,{BL:{G:A,Cy:A,K:C,B:'c-new',Eu:{L:U,B:'c-other'}}})==JQ
 for a in({_U:NR,Eu:{L:C,B:'c-r1'}},{Ga:A,Eu:{L:C,B:'c-r2'}},{Cl:P0,Eu:{L:C,B:'c-r3'}}):
  assert DN(g,D6,Bf,{BL:a})==IN
 assert ST(g,Bf)[B]==F and DN(g,D6,Bf,{BL:Qb({K:C,B:'c-rot87'})})==Bl and ST(g,Bf)[B]=='c-rot87'
 d=id_sc.IdentitySidecar(**y(j=J,o=L0,s='sc86',q=V,z=MV,C='tk86'));Aa(oh,Kz,lambda*a,**b:io_mod.BytesIO(D({BL:AI(QZ(AF,'c-3'))}).encode()));c=id_sc.ThreadingHTTPServer((Ix,0),id_sc.make_handler(d));e=Sx(c);e.start()
 try:
  f=id_sc.urllib.request.Request(f'http://{Ix}:{Sc(c)[1]}/{AK}/start',data=b'{}',headers={'Authorization':'Bearer tk86',JE:JC},method='POST')
  with id_sc.urllib.request.urlopen(f,timeout=5)as b:
   assert b.status==200
  assert ST(d,MV)[BM]==MV and ST(d,MV)[L]==AF
 finally:c.shutdown();Sd(c);e.join(timeout=2)
def test_resolve_opera():
 B9();a=J/CD/KI/Gi;Sm(a);Ay(a,CZ+'broad-unitares\n');b=J/CD/Mu/Gi;Sm(b);Ay(b,OC+'OUTCOME_TOKEN=narrow-cirwel\n');_A(Dy,'broad-env')
 assert SD(J)==('narrow-cirwel','outcome')and Ff()==OS+Mu
 c=J/'outcome.tok';Ay(c,OS+'file\n');_A('UNITARES_OUTCOME_TOKEN_FILE',R(c))
 assert SD(J)==('narrow-file','outcome')
def test_auto_mode():
 B9();_,f,e,d=Rh();Nc(Ew);c,b=_3(f);X(b,c,('uauto1',e),A1('ka1',O('auto_pre'),c,e,'uauto1'));a=[]
 assert _S(_m(c,b),c,a)==EF and a==[]and Ar(c)[GC]>0
 _A(Gh,OS+'auto-86');N(b,_e('uauto2',d),A1('ka2',O('auto_post'),c,d,'uauto2'))
 assert DA(D4(b,c))==[BX('auto_post')]
def test_run_test():
 B9();a=[]
 class _H(TA):
  def do_POST(self):
   b=int(self.headers.get(HS,BN));c=self.rfile.read(b).decode(FG)
   if self.path==Mp:SU(a,(self.headers.get(Mq,''),EX(c)));d=b'{"success":true}'
   else:d=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   Sg(self,200);T7(self,JE,JC);T7(self,HS,R(QV(d)));Sh(self);self.wfile.write(d)
  def log_message(self,*_a):return
 d=TF((Ix,0),_H);Sx(d).start()
 try:
  AG(BP());BI(Ao(z),{L:C,B:F,BY:2,Cm:z,BM:z});c=Cr('launch86'+Oh);N(c,DK(z),_e(),A1('kl86',O('launch86'),output=Mr));e=D({N8:'Stop',Af:z,_C:'Done.',GM:R(c)});b={F0:SJ(),FP:x,Lp:x,IE:f'http://{Ix}:{Sc(d)[1]}',Gh:N4,Gv:R(J/Ir)}
  assert Na(AR(JB,e,J,b,V,M))and CX(a)and a[0][0]==N4 and a[0][1][Fb]==_j and list((ROOT/DS/'__pycache__').glob('test_outcomes.*.pyc'))!=[]
 finally:d.shutdown();Sd(d)
def test_readonl_subag():
 B9();_,h=_i(30);g=EP();f=_0(h);e=AH(f,U5,A7,D5(),AI(A9()))
 assert Na(QT(e))
 c=Rd(J,U5)
 assert Se(c)and Q(G7(c).get(Mw))and SW(Av(Fg,AK,BH,x,BE,f,'--snapshot-id',U5,Fw,D(D0(f,U,T)),g))==3
 b=Es();UA(f,b)
 assert Na(QU(e))and i(f)[L]==C and i(f)[B]==F and Au(AS(f),T)==U
 a=_0(h);d=AH(a,_1,A7,Dm(),AI(Z(AF,OA+'exp87')))
 assert Na(QT(d))
 UA(a,b)
 assert Na(QU(d))and i(a)[L]==C and i(a)[B]==F and Au(AS(a),OA+'exp87')==AF
def test_conflic_vendo2():
 B9();e={F0:SJ(),FP:x,Lp:x,IE:Dd,_V:J7,OC+'EAGER_BIND':J7}
 assert Na(KY(Qx,env=e,cwd=J,inp=D({Af:CF,Et:'c-conf-86',Pf:'startup'})))and Sl(Ao(CF))and Sl(Ao('c-conf-86'))and QG(CF,'ag-conf',V,V,Dd,lambda*a:{BL:A9()},'','')[_U]==_7 and Sl(Ao(CF))and Sv(subprocess.run([Fk,R(ROOT/DS/'onboard_helper.py'),By,Dd,'--name','ag-conf',BH,x,BE,RB,'--host-harness',V,_N,''],env=e,capture_output=A,text=A,timeout=10,check=A))[_U]==_7 and Sl(Ao(RB))
 for b in(Hw,Oy):
  assert Na(QU(AH('s-bad88','kb88',Cx,m('c-b88'),{F9:{_U:b,Eu:{K:U,B:'c-b88'}}}),J,EP(),V,M))and Sl(Ao('s-bad88'))
 d=Mm
 def c(*_a,**_k):F4(J,d,extra={AB:A,BM:'other.raw88'},uuid=AF,csid='c-other88');QJ(J/Bn/_slot_filename(d),i(d),Ao(d));return{BL:AI(QZ(U,T))}
 assert QG(d,'ag-sup',V,V,OR,c,Mm,Mm)[_U]==PW+'_superseded'
def test_codex_hashe():
 B9();_,k,h,u=_i(45,30,15);e=Cr('fb_tid86'+Oh);b={FJ:Bz,GM:R(e)};a=H8(D(b));g=Cr('fb_tp86'+Oh);d={GM:R(g)};c=H8(D(d))
 assert Sb(a,'codex-thread_id-')and Sb(c,'codex-transcript_path-')
 _R(a,k);_R(c,k);X(e,Bz,('ut1',h),A1('kt1',O('fb_tid1'),Bz,h,'ut1'));X(g,Mx,('up1',h),A1('kp1',O('fb_tp1'),Mx,h,'up1'));DO()
 assert TL(b,a)and TL(d,c)and Ar(a)[GC]>0 and Ar(c)[GC]>0
 G8();N(e,_e('ut2',u),A1('kt2',O('fb_tid2'),Bz,u,'ut2'));N(g,_e('up2',u),A1('kp2',O('fb_tp2'),Mx,u,'up2'))
 assert DA(_g(b,a,V))==[BX('fb_tid2')]and DA(_g(d,c,V))==[BX('fb_tp2')]
 f=Cr('fb_bad86'+Oh);X(f,PV+'thr',('ub1',u),A1('kb1',O('fb_bad'),PV+'thr',u,'ub1'))
 assert _S({FJ:Bz,GM:R(f)},a)==Mt
def test_pytest_rootd():
 B9();_,u,a,c=Rh();j,b=_3(u);X(b,j,(UB,a),B2('krd1',Ei,F3+Oe+'rd86.py'+Ek),B1('krd1',Fh),AY('krd2',Bo,j,a,UB,Pi+Oe+'rd86'+Pl+R4+Cn))
 assert Rp(_m(j,b),j)==E5
 N(b,Dk('krd3',Bo,j,c,UB))
 assert DW(b,j)==[_j]
 d='apply_patch <<PATCH\n**'+Or+O9+'argv87.py\n+'+Pq+'False\n*** End Patch\nPATCH\n'
 assert Rj(d)==[Ru(O9+'argv87.py',S)]
 b,f=_3(u);X(f,b,(ND,a),Dk('kav1',d,b,a,ND,''),AY('kav2',[HX,Pu,'tests','-v'],b,a,ND,Pi+'test_argv87'+Pl+'x - assert False\n'+Cn))
 assert Rp(_m(b,f),b)==E5
 N(f,Dk('kav3',[HX,Pu,'tests','-v'],b,c,ND))
 assert DW(f,b)==[_j]and Rj((Ch+"; txt = Path('"+Oe+'ro88.py\').read_text(); Path(\'report.txt\').write_text(txt)"'))==[]
 k=''.join(f'{Pi}{O9}new88{Pl}{a} - AssertionError\n'for a in TI(6))+Pi+Oe+'other88'+Pl+'ex'+TT+''.join(f'{Pi}{O9}new88{Pl}{a} - AssertionError\n'for a in TI(6,506))+'507'+Q6+'20s\n';g=to._codex_command_output_and_cache_flags({Gb:k})[0];h=to.extract_command_metadata(CN,cwd=S,require_cwd_for_scope=A)
 assert not TD([Ru(O9+'new88.py',S)],h,S,outcome_emit=BD,output=g)
 a=W();c=DP(a,A3(El(),1200));e=A3(El(),900);X(c,a,('ued88',e),A1('ked1',O('stale88'),a,e,'ued88'));_b=F7()
 assert S2(_m(a,c),a)==BT and S2(_m(a,c),a)==BT
 Aa(to.time,'time',lambda:_b+601)
 assert _S(_m(a,c),a,[])==E5 and'"deferred_outcome_stale"'in U9()
def test_sidecar_assur():
 B9();_,j,u,l=Rh();c=EP();b=_0(j);d=HE(b)
 assert d.update_cache_from_identity_response(b,Qb({K:C,B:NS}),**y(D={B:F},A=D6))==IN and d.update_cache_from_identity_response(b,{G:A,Eu:{K:C,B:NS}},**y(D=RE(),A=Co))=='no_'+OI and d.update_cache_from_identity_response(b,Qa(C,OA+'weak-89',{Eh:F1,G5:M,CL:KQ}),**y(D=RE(),A=Co))==OQ and i(b)[B]==F and d.update_cache_from_identity_response(b,Qb({K:C}),**y(D={B:N5},A=D6))==Bl and i(b)[B]==N5
 a=_0(j)
 assert UY(a,'kchm89',A7,D5(),A9())
 h=AH(a,_1,BW,Qg(F),AI({G:A,K:C,B:CO,_h:A,Hu:Ib}))
 assert Na(QT(h))
 e=AH(a,'ksbs89',Cx,{B:T},AI(QY(U,T)))
 assert Na(QT(e))and Q(G7(Rd(J,'ksbs89')).get(Mw))and Na(QU(e))and Na(QU(h))and i(a)[B]==CO
 k=Es();UA(a,k)
 assert _Z(GV(a,Cs,Qt(T,'idle-child')))and UY(a,'ksuc89',A7,Dm(),En(AF,Nn+'ucc-89',A))and i(a)[L]==AF and Su(AS(a),T)and _Z(GV(a,Cs,Qt(T,'stale-child')))
 f=(Cf*256)+C5
 assert UY(f,'klng89',A7,P(),En(C,F,A))and Gu(D({Af:f}))[L]==C and Gu(D({Af:((Cf*256)+QQ)}))=={}and Na(Av(Fg,AK,BH,x,BE,sfs.slot_from_payload(D({Af:f})),GH,Gj,Fw,IR,c))and Gu(D({Af:f}))[L]==C
 c,g=_3(j);X(g,c,(NF,u),Dk('kwb1',(Ch+"; Path('"+Oe+"wb89.py').write_bytes(b'"+Pq+'0\\\\n\')"'),c,u,NF,''),AY('kwb2',CE,c,u,NF,Pi+Oe+'wb89'+Pl+R4+Cn))
 assert Rp(_m(c,g),c)==E5
 N(g,Dk('kwb3',CE,c,l,NF))
 assert DW(g,c)==[_j]
def test_empty_slot():
 B9();_,l,j,n,u=Ro();a=W('emp90')
 assert UY(a,'kemp1',A7,SP(),A9())and T5(a)and Au(AS(a),T)==U
 b=AH(a,'kemp2',Cx,{B:T},AI(QY(U,T)))
 assert Na(QT(b))and Q(G7(Rd(J,'kemp2')).get(Mw))and Na(QU(b))and T5(a)and UY(a,'kemp3',A7,P(),Z())and i(a)[L]==C and T2(a,Qt(T,'pre-onboard-child'))
 k=Es();UA(a,k)
 assert UY(a,'kemp4',A7,Dm(),Z(AF,OA+'emp90-b'))and i(a)[L]==AF and _Z(GV(a,Cs,Qt(T,'prior-driver-child')))
 f=W();a,b=EW(f,l);H(b,CI,*Rw(D5(),_1,A9(),j),*_X(4,Dm(),NG,Z(AF,OA+'ag90-b'),n))
 assert Ca(Ac(f,a,EZ+PG,Qt(T,'child-of-a')))
 Fj(Fm(f,a,[x]),slot=f)
 assert i(f)[L]==AF and Su(Cw(f),T)
 e=W('sc90');AX(e,l);a=HE(e)
 assert DN(a,D6,e,{BL:Ep(QY(C,Nn+'c90-a'),QY(C,Nn+'c90-b'))},{B:Nn+'c90-a'})==JQ and DN(a,D6,e,{'is_error':A,BL:QY(C,NT)},{B:NT})==IN and DN(a,Co,e,{BL:Ep(Qh(C,_F),Qa(C,_F,{Eh:F1,G5:M}))},RE())==OQ and i(e)[B]==F
 g=W();c,b=EW(g,l);a=De(g,c);H(b,Bk,*S9('wm_t1','kwm1',j))
 assert DA(Rq(a,g))==[BX('wm_t1')]
 H(b,4,JU,*_E(5,'wm_pre','kwm2',n),FS(7,K4),*_E(8,'wm_post','kwm3',u))
 assert DA(Rq(a,g))==[BX('wm_post')]
 c=Hn*300;d=HE(c);Tr.setitem(oh.run_onboard.__kwdefaults__,'post_json',lambda*a:{BL:QZ(C,F)})
 assert d.ensure_session(c)[_U]==BF and d.ensure_session(c)[_U]=='cached'and DN(d,D6,c,{BL:{G:A,Cy:A,K:C}},{B:N6})==Bl and ST(d,c)[B]==N6
 b,h=_3(l);X(h,b,(NH,j),Dk('krp1',(Ch+"; Path('staged.py').replace('"+Oe+'rep90.py\')"'),b,j,NH,''),AY('krp2',C9,b,j,NH,Pi+Oe+'rep90'+Pl+R4+Cn))
 assert Rp(_m(b,h),b)==E5
 N(h,Dk('krp3',C9,b,n,NH))
 assert DW(h,b)==[_j]
def test_round91_clear():
 B9();_,u,l,c=Rh();j=EP();a=AG(J/'ws_ro91');d=W();QJ(a/Bn/_slot_filename(d),D0(d,C,F,**y(b=d)),Ao(d))
 assert EO(d,T,U,owner_uuid=C)
 Rg(a/Bn,0o500)
 try:
  assert Na(Rn(R(a),d,j))and T5(d)and Su(AS(d),T)
 finally:Rg(a/Bn,0o700)
 assert Ds('ob91',{G:M,HP:A,Ag:[BJ(QZ(C,F))]})[_U]==Hm
 e=W('sc91');AX(e,u);a=HE(e)
 assert DN(a,D6,e,{BL:{Cy:M,F9:QY(C,Nn+'c91-x')}},{B:Nn+'c91-x'})==IN and DN(a,Co,e,{BL:{EY:{G5:M},F9:Qh(C,O8+'91')}},RE())==OQ and i(e)[B]==F
 f=J/Bn/(AK+U4);BI(f,{L:C,B:F,BY:2});g=Bp*16385
 assert SW(Av(Fg,AK,BH,x,BE,g,Fw,D(D0(Bp,U,T)),j))!=0 and SW(Rn(x,g,j))!=0 and G7(f)[L]==C
 b=W();h,a=q(b);H(a,Bk,*Rw(SP(),_1,A9(),l))
 assert FB(_J(b,h,[x]),b)==E6 and Au(Cw(b),T)==U
 H(a,4,JU,*_X(5,P(),NG,Z(),c))
 assert FB(_J(b,h,[x]),b)==FR and i(b)[L]==C and Cg(Ac(b,h,EZ+PG,Qt(T,'adopted-child')))
 k=H8(D({FJ:_K}));_R(k,u,{BM:k.replace(R2,'thread.id')})
 assert Gz(J,D({FJ:_K}))=={}and KA(J,D({FJ:_K}))=={}
 a=('c'*256)+'91';c=sfs.slot_key_for_vendor_id(a,sanitize=M);_R(c,u,{BM:sfs.canonical_vendor_owner_id(a)});b=Cr('lc91'+Oh);X(b,a,('ulc91',l),A1('klc1',O('lc91'),a,l,'ulc91'))
 assert DA(_g(H0(a,b),c,V))==[BX('lc91')]and Nb(SM(c))and Na(Rn(x,a,j))and Sl(SM(c))
 u=J/'chk91.log'
 assert Na(EB([Fk,JP,My,V,C6,C,OV,F,Mz,e],IR,env={**j,Ew:J7,Gv:R(u)}))and P3+'=skip_no_operator_token'in Az(u)
def test_round92_ident():
 from contextlib import contextmanager as ctxm;B9();_,n,l,a=Rh();d=_0(n)
 assert UY(d,'kid92a',BW,{Ak:'CoRes92'},Qc(U,T,DI))and i(d)[L]==C and T2(d,Qt(T,'co-res-92'))
 a=Es();UA(d,a)
 assert UY(d,'kid92b',BW,RC(),Qc(AF,OA+'idle92',DI))and i(d)[L]==AF and _Z(GV(d,Cs,Qt(T,'stale-co-92')))
 c=W();a,b=EW(c,n);H(b,CI,*BK(2,EG,{Ak:'AgCo92'},'kagi92',D(Qc(U,T,DI)),l))
 assert Cg(Ac(c,a,EZ+PG,Qt(T,'ag-co-92')))
 Fj(Fm(c,a,[x]),slot=c)
 assert i(c)[L]==C and Au(Cw(c),T)==U
 g=_0(n);u=AH(g,_1,BW,{B:F},AI(Qa(C,CP,CJ)))
 assert Na(QT(u))and _Z(Sv(QT(AH(g,NG,A7,{HC:D(RC())},AI({})))))and Na(QU(u))and i(g)[B]==CP and SV(QT(D({Af:'s-a-92',Et:'s-b-92',DY:'koth92',_d:C8,Ck:{B:OT+'-92'}}))).strip()==''and Ds('ob92a',{HP:A,BL:Qi(C,F)})[_U]==Hm and Ds('ob92b',{G:A,L:C,B:F,Kj:{G:M,HP:A}})[_U]==Hm
 QJ(J/Bn/_slot_filename(F2),D0(F2,C,F),Ao(F2))
 assert Ds(F2,QZ(AF,Cj+'ep92'),**y(L=F2))[_U]==BF and i(F2)[L]==AF and i(F2)[BM]==F2
 f=_0(n);c=HE(f);DN(c,DD,f,{BL:{G:A,HP:A}});DN(c,DD,f,{BL:{Ag:[T1({G:A}),{E:AV,Fx:A,AV:'boom'}]}})
 assert Ed not in i(f)
 DN(c,DD,f,{BL:{G:A,Ef:{_U:Eg}}})
 assert Ed in i(f)
 b=W(UC);c=DP(b,n);X(c,b,('uuds92',l),A1('k12',O(UC),b,l,'uuds92'));_A(Ew,P8);_A(Ge,R(J/'missing92.sock'))
 assert H1(_m(b,c),b,V,J)==BT
 Nc(Ge);_A(Gh,OS+'uds-92')
 assert DA(D4(c,b))==[BX(UC)]
 Nc(Gh);a,e=_3(n);X(e,a,('uua1',l),A1('kua1',O('ua_dis1'),a,l,'uua1'));b=U0
 @ctxm
 def o(*_a,**_k):
  raise TJ(K9)
  yield
 _9(to,JV,o)
 assert TL(_m(a,e),a)and Nb(GK(SM(a)))
 _9(to,JV,b)
 assert TL(_m(a,e),a)and Sl(GK(SM(a)))and Ar(a)[J8]!=''
 k=j(e).st_ino
 with open(e,'w',encoding=FG)as b:b.write(Dx.join((D(DK(a,S)),D(_e('uua_rw',l)),D(Dk('k15',QC+Hc+Oe+'ua_rw.py -q # '+Iz*256,a,l,'uua_rw'))))+Dx)
 Re(e)
 assert j(e).st_ino==k
 _A(Ew,J7)
 assert S5(_m(a,e),a)==[]
 h,a=_3(n);X(a,h,(UD,l),Dk('ksr1',"python3 -c \"print('x'.replace('x', 'tests/test_srep92.py'))\"",h,l,UD,O9+'srep92.py\n'),AY('ksr2',Nh+'srep92'+Po,h,l,UD,Pi+Oe+'srep92'+Pl+R4+Cn))
 assert Ng(a,h)
def test_round93_preto():
 B9();_,l,f,b=Rh();j=EP();a=W('agr93');e,u=EW(a,l);H(u,CI,*Rw(D5(),_1,A9(),f),*_X(4,Dm(),NG,Z(AF,OA+'agr93-b'),b))
 assert Ca(Ac(a,e,EZ+PG,Qt(T,'pre-handoff')))
 Fj(Fm(a,e,[x]),slot=a)
 assert i(a)[L]==AF and Ca(Ac(a,e,EZ+PG,Qt(T,'replay-after-stop')))
 Fj(Fm(a,e,[x]),slot=a)
 assert Su(Cw(a),T)
 b=_0(l)
 assert DN(HE(b),Co,b,{BL:Ep({G:A,K:C,_h:A},{G:A,B:O8+'spliced',_h:A})},RE())==JQ and i(b)[B]==F
 BI(Ao(C4),RJ(C,F,C4,2));g=HE(C4)
 with raises(ForeignSlotProofError):g.prepare_tool_arguments(name=DD,arguments=RX(),slot=C4)
 k,_=g.tool_call({Ak:DD,DX:RX()},headers={})
 assert k==409 and Ds(Bm,QZ(AF,OA+'task-one-93'))[_U]==BF and Gu(D({Af:Bm}))[L]==AF and i(Bm)[BM]==Bm and Ds(Bm,QZ(AF,OA+'task-one-93b'),host_harness=Te+'-code',**y(b=Bm))[_U]==BF
 c=J/'rem93.log';_A(Ew,P8)
 assert SV(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],IR,env={**j,Ew:P8,Dy:GG,Gv:R(c)})).strip()==EF and Sl(c)and SV(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],IR,env={**j,Ew:J7,Dy:GG,Gv:R(c)})).strip()==OK and P3+'='+OK in Az(c)
 h=J/'fifo93.log';os.mkfifo(h);a=JD()
 assert Na(EB([Fk,JP,My,V,C6,C,OV,F,Mz,b,By,Ml],IR,timeout=3,env={**j,Ew:J7,Dy:GG,Gv:R(h)}))and JD()-a<1.5
 d=_0(l)
 assert Sv(QT(DQ(d,AL,R9(),'kat93'),j))[AO][Gq][B]==F and sb.evict_if_stale(J,D(Qn(d,'kat93',AL,R9(),AI(DU))),host=V)==Mn
def test_round94_sidec():
 B9();_,l,b,d=Rh();j=EP();c=W();a=HE(c)
 assert DN(a,Co,c,{BL:{F9:RR(U,T)}},{Ak:'peer94'})==_8 and ST(a,c)=={}
 a=AG(J/'fk94');AG(a/Dr);AG(a/DS);A8(a/Dr/_q,Az(ROOT/Dr/_q));Rg(a/Dr/_q,0o755)
 for u in(ROOT/DS).glob('*.py'):
  if u.name!=CH:os.symlink(u,a/DS/u.name)
 A8(a/DS/CH,'def _decide(_h,d,_r):\n ti=dict(d.get("tool_input")or{});ti["'+OF+'"]="stale-94"\n return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":ti,"permissionDecision":"allow"}}\ndef _hook_output(u,_h): return{"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":u,"permissionDecision":"allow"}}\ndef _insecure_bundled_transport_reason(*_a): return""\ndef _unreadable_call_reason(*_a): return""\ndef _gateway_target_injectable(*_a): return False\n')
 for f in({_o:Bp,B:I},{_o:Bp,B:''}):
  assert SV(EB([CK,R(a/Dr/_q),FD,V],D(DQ(W(),AL,f,'k14')),J,j)).strip()==''
 for a in(CM,[]):
  assert Q(oh.is_successful_onboard(oh.unwrap_tool_response({BL:Rb(C,F,a)})))
 h=H8(D({FJ:CG}))
 assert Ds(h,QZ(C,F))[_U]==BF
 k=Cr('fb94'+Oh);X(k,CG,('ufb94',b),A1(_1,O('fb94'),CG,b,'ufb94'))
 assert DA(_g({FJ:CG,GM:R(k)},h,V))==[BX('fb94')]
 g=IB(CW+'--rootdir=tests tests/unit tests/test_b.py');e=[Ru(Q4+'unit/test_a.py',S)]
 assert Q(TD(e,g,S,outcome_emit=BD,output=Pi+'unit/test_a'+Pl+'new'+TT+Cn))and e==[]
 b=_0(l);a=Es();UA(b,a)
 assert UY(b,'kidl94',A7,P(I,Oc),Z(AF,N0))and i(b)[L]==AF and T2(b,Qt(N0,'disp-idle'))
 d=W('pp94');_R(d,l,{BM:d,AB:A})
 assert UY(d,'kpp94a',A7,P(I,Oc),A9())and Q(i(d)[AB])and UY(d,'kpp94b',A7,Dm(),Z(AF,OA+'drv-pp94'))and i(d)[L]==AF and T2(d,Qt(T,'disp-adopted'))
def test_round95_sidec():
 B9();_,n,l,o=Rh();j=EP();e=W();a=HE(e)
 assert DN(a,Co,e,{BL:{F9:{G:A,Ax:M,_h:M,K:U,B:T}}},{K:U})==_8 and ST(a,e)=={}and DN(a,Co,e,{BL:Rb(C,F,CM)},RC())==Bl and ST(a,e)[L]==C
 f=W();k=HE(f)
 assert DN(k,Co,f,{BL:Rb(U,T,[])},RC())==Bl and ST(k,f)[L]==U
 c=W('ch95');AX(c,n);EO(c,T,U,owner_uuid=C)
 assert UW(j,c,BW,Qj(C),'kdrv95')and UW(j,c,Cx,m(Bq),'kch95')and UY(c,'kch95',Cx,m(Bq),QY(U,Bq))and Au(Cw(c),Bq)==U and UY(c,'kdrv95',BW,Qj(C),Qq(C,CQ))and i(c)[B]==CQ and QS(EN(Bj)[Bu])and Q(EN("python3 - <<'EOF'\nPath('tests/test_cat95.py').write_text('x')\nEOF")[Bu])
 d,u=_3(n);X(u,d,(UE,l),Dk('kct1',Bj,d,l,UE,'ok\n'),AY('kct2',Nh+'cat95'+Po,d,l,UE,Pi+Oe+'cat95'+Pl+R5+Cn))
 assert Ng(u,d)
 a='agy-long95-'+Cf*260;Sm(GL(a));II(GL(a),{KL:Ej()});AD(a,'klg95')
 assert Nb(GL(a))and Nb(J4(a))and Na(Av(DT,AK,BH,x,BE,a))and Sl(GL(a))and Sl(J4(a))
 h=Ds(W(),{Fx:A,Ag:[T1({FO:'need traj','recovery':{Go:Ms,'hint':'boot'}})]})
 assert h[_U]==Ms and h['recovery_hint']=='boot'
 F4(J,NU,n)
 assert CA in Sv(QT(DQ(NU,BW,{},'ksf95'),j))[AO][Be]and CA in R(_T({Et:NU,Ae:_B(EG,{})}))
 b,g=_3(n);X(g,b,('uqh1',l),Al(Iz*70000,_W,l),A1('kqh1',O('qh_old'),b,l,'uqh1'));Gx(J,Tr,token=I,g=P8)
 assert _g(_m(b,g),b,V,EF)==[]and Sb(Ar(b)[J8],'ht:')
 Gx(J,Tr,token=GG,g=J7);N(g,_e('uqh2',o),A1('kqh2',O('qh_new'),b,o,'uqh2'))
 assert DA(_g(_m(b,g),b,V))==[BX('qh_new')]
def test_round96_agy():
 B9();_,u,a,k=Rh();j=EP();b=W();h,c=EW(b,u);H(c,CI,*Rw({Cz:A,EJ:EH},_1,A9(),a),*SG('zco96',NG,k));Fj(Fm(b,h,[x]),slot=b)
 assert sl.check_subagent_session_proof_entry(D({Et:b}),T)==('present',U,'co_resident')and _g(Fm(b,h,[x]),b,B6,Tb)==[]and Q(G7(Ai(b,B6))[AC])
 g=W()
 assert Ds(g,{F9:{G:A,K:C,B:F,Ax:A},Ag:[T1({G:A,L:C,K:C,B:F,Ax:A})]})[_U]==BF and i(g)[L]==C
 f=W()
 assert Ds(f,{F9:{G:A,L:U,Eu:RM()},Ag:[T1(Qi(U,T))]})[_U]==BF and i(f)[B]==T
 e=Bp*257
 assert Ds(e,QZ(C,F))[_U]==BF and Ds(e,QZ(U,T))[_U]==BF
 a=_0(u);b=Es();UA(a,b)
 assert _Z(Sv(QT(DQ(a,AL,R9(),'kidl96'),j)))and _Z(SA(Ni(a,AL,R9()),D({Af:a})))and w(SA(Ni(a,DF+Ow,{NB:'q'}),D({Af:a})))and Sl(Rd(J,'kidl96'))
 c=_0(u);d=AG(J/'fk96');AG(d/Dr);AG(d/DS);A8(d/Dr/_q,Az(ROOT/Dr/_q));Rg(d/Dr/_q,0o755)
 for u in(ROOT/DS).glob('*.py'):
  if u.name!=Bv:A8(d/DS/u.name,Az(u))
 A8(d/DS/Bv,Az(ROOT/DS/Bv)+'\n_orig_res=reserve'+Q5+'cache_snapshot\ndef reserve_session_cache_snapshot(p,*,home_path=None'+Pg+'False):\n replace'+Q5+'cache(p,{"uuid":"'+AF+'","client'+Q5+'id":"agent-b-race96","slot":"'+c+'","host'+Q5+'id":"'+c+'","schema_version":2,"'+TY+'":False},home_path=home_path)\n return _orig_res(p,home_path=home_path'+Pg+Q9+')\n')
 assert Sv(EB([CK,R(d/Dr/_q),FD,V],D(DQ(c,AL,R9(),'kck96')),J,{**j,'CLAUDE_PLUGIN_ROOT':R(d)}))[AO][Gq][B]==Ci+'-race96'and G7(Rd(J,'kck96'))['owner_uuid']==AF
def test_round97_idle():
 import compaction_report as cr;B9();_,u,k,l,n=Ro();j=EP();g=Es();b=_0(u);UA(b,g)
 assert w(cr.build_payload(D({Af:b,Pf:'compact'}),host=V,cwd=x))and PU+'d an earlier host process'in SV(EB([CK,R(ROOT/Dr/Qx),FD,V],D({Af:b,Pf:'compact'}),J,{**j,IE:Dd,KG:HZ}))and Q(Rl(Ao(b),b))
 a=_0(u)
 assert UW(j,a,AL,R9(),'kck97')and Na(AR(EL,Qn(a,'kck97',AL,R9(),AI(RN())),j))
 UA(a,g)
 assert QS(Rl(Ao(a),a))
 d=_0(u);Rg(Ao(d),0o644)
 assert SV(QT(DQ(d,AL,R9(),'k644'),j)).strip()==''and Sl(Rd(J,'k644'))and Ds(W(),{F9:{G:A,L:C,B:F,Ax:M,EY:Qk(F1)}})[_U]==Hm and Ds(W(),{F9:{G:A,L:C,B:F,Ax:A,_h:A}})[_U]==Hm
 e=_0(u)
 assert UW(j,e,A7,Qg(F),'krm97')and UY(e,'krm97',A7,Qg(F),RY({L:C,B:OA+'unproven-rot97'}))and i(e)[B]==F
 f=W();_R(f,u,uuid=U,csid=T,extra=Ab(f));DN(HE(f),DD,f,{BL:RI()},{B:F})
 assert Ed not in i(f)
 c,h=_3(u);X(h,c,(NI,k),Dk('kcp1',Cd+'new97'+Pm+Oe+'old97'+Po,c,k,NI),AY('kcp2',CB,c,l,NI,C0+Cn),AY('kcp3',CB,c,n,NI,C0+Cn))
 assert Ng(h,c)and Q(EN('python3 -c "p=Path(\'tests/test_seq97.py\');p.write_text(\'x\');p=Path(\'README.md\')"')[Bu])and QS(EN('python3 -c "p=Path(\'README.md\');p.write_text(\'x\');p=Path(\'tests/test_seq97.py\')"')[Bu])
def test_round98_idle():
 import identity_sidecar as isc;B9();_,j,k,l,f=Ro();h=EP();g=Es();a=W();d,b=EW(a,j);H(b,CI);UA(a,g)
 assert _Z(E4(V,Ni(a,Cs,{E3:Hn}),D({Af:a})))and _Z(SA(Ni(a,DZ,At(DD,RX())),D({Af:a})))and Cg(Ac(a,d,An,RX()))and Cg(Ac(a,d,K8,{NB:'q'}))and w(E4(V,Ni(a,AL,{B:F,_o:Bp}),D({Af:a})))
 b=_0(j);_c=HE(b);_b=threading.Event();_f=threading.Event()
 def n(_u,pl,*_r):
  if pl.get(Ak)==Co:_b.set();_f.wait(3);return({BL:Qa(C,CR,CJ)},1,'')
  return({BL:RI()},1,'')
 _9(isc,UT,n);_j=[];e=threading.Thread(target=lambda:SU(_j,_c.tool_call({Ak:Co,DX:Qj(C)},headers={})));e.start();_b.wait(3)
 assert _c.tool_call({Ak:DD,DX:{_o:'mid'}},headers={})[0]==200
 _f.set();e.join(3)
 assert _j[0][1]['sidecar']['identity_cache_update']==Bl and i(b)[B]==CR
 c=_0(j);b=HE(c);_9(isc,SQ,lambda*a:(_R(c,j,uuid=U,csid=T,extra=Ab(c)),({BL:RN(),Ce:1},200,1,''))[1]);b.mcp_proxy({QX:Tn,Ce:1,To:Tq,Tp:{Ak:DD,DX:{_o:'late'}}},headers={},path='/mcp/')
 assert Ed not in i(c)
 _9(isc,O6,lambda**a:(_R(c,j,uuid=AF,csid=OA+'tc98-b',extra=Ab(c)),AA)[1]);b.turn_checkin({_o:'tc'},headers={})
 assert Ed not in i(c)
 d=W();u={G:A,_h:A,Eu:RM()}
 assert UY(d,'kru98',BW,Qj(C),u)and T5(d)and DN(HE(d),Co,d,{BL:Qq(U,T)},Qj(C))==IN
 e=W();b,a=q(e);H(a,CI,*BR(2,Qj(C),_1,u,k),*_X(4,Qg(F),NG,RY({L:C,B:T}),l),*_E(6,'zag98','k12',f));Fj(Fm(e,b,[x]),slot=e)
 assert T5(e)and Q(Bc(_J(e,b,[x]),e,bound=A)[1][AC])
 f=W();_R(f,j,{BM:f,FI:'v1.secret-98'})
 assert UW(h,f,AL,R9(),'kck98a')and Na(AR(EL,Qn(f,'kck98a',AL,R9(),AI({G:A,Kj:{HP:A}})),h))and Ed not in i(f)and UW(h,f,AL,R9(),'kck98b')and Na(AR(EL,Qn(f,'kck98b',AL,R9(),AI(RN())),h))and Ed in i(f)
 h,a=_3(j);X(a,h,(UF,k),AY('ksm1',Cd+TW+Pm+Oe+TW+Po,h,k,UF,Bw+Cn),AY('ksm2',Nh+TW+Po,h,l,UF,Bw+Cn))
 assert Ng(a,h)
def test_round99_idle():
 B9();_,h,l,n,j,u=_i(50,40,30,20,10);g=Es();a=_0(h);ba.touch(a,C,F);UA(a,g);Rf(ba.activity_path(a),(g,g))
 assert 'pass '+OF+' explicitly'in E4(V,Ni(a,AL,RX()),D({Af:a}))[AO][Be]and UY(a,'kir99',BW,Qg(F),Qa(C,F,CJ))and QS(Rl(Ao(a),a))and E4(V,Ni(a,AL,RX()),D({Af:a}))[AO][Gq][B]==F
 b=W('io99');_R(b,h,{BM:b,B4:D8});UA(b,g)
 assert UY(b,'kio99',BW,RC(),Qc(AF,OA+'io99',DI))and i(b)[B4]==GI
 c=_0(h)
 assert Ds(c,{F9:RS(U)})[_U]==Hm and i(c)[L]==C
 d,a=_3(h);X(a,d,(NJ,l),Eq(d,NJ,Dm(),D(A9()),l),GS(d,NJ,Qj(U),D(Rc(C,F,CJ)),n),Y('kcu1',NJ,'zcu99',d,j))
 assert S5(_m(d,a),d)==[]and Q(Ar(d)[AC])
 e,k=_3(h);X(k,e,(UG,l),GS(e,UG,{K:U},D(Rc(U,T,CJ)),l),Y('kcf1',UG,'zcf99',e,n))
 assert S5(_m(e,k),e)==[]and Q(Ar(e)[AC])
 f,a=_3(h);X(a,f,(NK,l),Dk('kor1',Nh+'ord99.py -q && '+Q0+Oe+'ord99.py',f,l,NK),AY('kor2',CC,f,n,NK,C1+Cn),AY('kor3',CC,f,j,NK,C1+Cn))
 assert Ng(a,f)
def test_round100_idle():
 B9();_,f,l,h,b=Ro();e=EP();g=Es();a=_0(f);UA(a,g)
 assert w(E4(V,Ni(a,DF+IV,{}),AS(a)))and w(UZ(a,a,DF+'get_governance_metrics',{}))and w(UZ(a,a,DZ,At('dialectic',{P2:JR})))and _Z(UZ(a,a,DZ,RG({B:I,_o:Bp})))
 b=W();BI(Ao(b),{**FW(b,C,F,PJ,f),BM:b})
 assert _Z(Sv(QT(DQ(b,BW,RC(),'krj100'),e)))and _Z(UZ(b,b,DZ,At(Co,RC())))and UX(e,b,'krj100',BW,RC(),A9())and i(b)[L]==C and Q(i(b)[AB])
 c=W();a,k=EW(c,f);H(k,CI,*JJ(2,Cd+UH+Pm+Oe+UH+Po,'kac1',l,C2+Cn,code=1),*JJ(4,Nh+UH+Po,'kac2',h,C2+Cn,code=1))
 assert H6(Fo(a,c))==[BD]
 d=W();u,a=EW(d,f);H(a,CI,*BR(2,{K:C},_1,Rc(C,Cj+'ot100',CJ),l));Fj(Fm(d,u,[x]),slot=d)
 assert i(d)[B]==Cj+'ot100'and TH('file:///C:/Users/dev/repo')==(C3,M)and TH(Oa)==(C3,M)and EN(['.venv\\Scripts\\pytest.exe',Oa+'\\tests\\test_win.py','-q'],cwd=Oa)[AZ]==[N1]and EN('.venv/Scripts/pytest.exe C:/Users/dev/repo/tests/test_win'+Po,cwd=C3)[AZ]==[N1]
 Tr.delattr(os,'geteuid',raising=M);Tr.delattr(os,'getuid',raising=M);Tr.delattr(os,'O_NONBLOCK',raising=M)
 assert to._read_private_file_text(Ao(b))!=''
 GJ(Fi(J)/k9)
def test_round101_idle():
 B9();_,l,k,u,n=Ro();h=EP();g=Es();a=_0(l);UA(a,g)
 assert 'check_working_state directly'not in E4(V,Ni(a,BW,{}),AS(a))[AO][Be]and _Z(UZ(a,a,DF+GI,{P2:'archive',E1:OX}))and _Z(UZ(a,a,DZ,At(GI,{P2:'archive',E1:OX})))and ba.mark(x,AS(a))==Mn and i(a)[Dz]=='idle'and _Z(UZ(a,a,Cs,{E3:Hn}))and w(E4(V,Ni(a,DF+IV,{}),AS(a)))and UY(a,'km101',A7,RC(),{G:A,K:AF,B:OA+'m101',Ax:A})and i(a)[L]==AF and QS(i(a)[AB])and E4(V,Ni(a,AL,{_o:BF}),AS(a))[AO][Gq][B]==OA+'m101'
 b=W()
 assert UY(b,'knc101',A7,RC(),RS(U))and T5(b)
 c=_0(l);Av(HU,BH,x,BE,c,HR,Qu,h)
 assert UW(h,c,AL,R9(),'kub101')and Na(AR(EL,AH(c,'kub101',AL,R9(),AI({G:A,P3:P0,_5:{Go:KB}})),h))and Ed not in i(c)and Sv(Av(JR,Ic,BH,x,BE,c,h))[Fc]==1
 d=W();e=W();AX(d,l)
 assert Na(Av(N7,BH,x,BE,d,UU,NL,h))
 j=Rd(J,NL)
 assert Nb(j)and QS(sc.consume_snapshot_and_record_subagent_proof(J,e,NL,T,U))and Nb(j)and UX(h,e,NL,A7,{Cz:A,EJ:Hx},A9())and Nb(j)
 f,a=_3(l);X(a,f,(QM,k),Dk('kc101a',Cd+Tk+Pm+Q4+'unit -q',f,k,QM),AY('kc101b',C7,f,u,QM,Bx+Cn),AY('kc101c',C7,f,n,QM,Bx+Cn))
 assert Ng(a,f)
def test_round10_ancho():
 B9();_,h,k,u=Rh();f=EP();g=Es();a=_0(h);UA(a,g)
 assert _Z(UZ(a,a,DF+Mv,{P2:'audit'}))and _Z(UZ(a,a,DF+Mv,{P2:'notices'}))and w(UZ(a,a,DF+'dialectic',{}))and w(UZ(a,a,DF+'calibration',{}))
 Hl();_A(J6,C5);_A(J3,OW+'102');_A(J1,R(hQ()))
 assert 'never '+Tl+'=true'in UZ(a,a,Cs,{E3:Hn})[AO][Be]
 Nc(J6);Nc(J3);Nc(J1);Nc(Hp)
 assert UX(f,a,'kwk102',BW,{B:F,PU:A},{G:A,PU+'d':A,K:C,B:F,EY:Qk(F1)})and Q(Rl(Ao(a),a))
 b=W()
 assert UX(f,b,'kub102',BW,{B:'c-dead'},{G:A,P3:P0,'next_'+P2:{A5:'start_'+OH},Eu:RM()})and T5(b)
 c=_0(h);EO(c,T,U,owner_uuid=C);a=DF+Nw
 assert UW(f,c,a,{B:Br},'kpk1')and UW(f,c,a,{B:Bg},'kpk2')and UX(f,c,'kpk1',a,{B:Br},QY(C,Br))and UX(f,c,'kpk2',a,{B:Bg},QY(C,Bg))and i(c)[B]==Bg and UW(f,c,a,{B:Bs},'kpk3')and UW(f,c,a,{B:Bh},'kpk4')and UX(f,c,'kpk4',a,{B:Bh},QY(C,Bh))and UX(f,c,'kpk3',a,{B:Bs},QY(C,Bs))and i(c)[B]==Bh and UW(f,c,a,{B:Bt},'kpk5')and UW(f,c,a,{B:Bi},'kpk6')and UX(f,c,'kpk5',a,{B:Bt},QY(C,Bt))and UX(f,c,'kpk6',a,{B:Bi},QY(C,Bi))and i(c)[B]==Bi
 d=AX(W(),h);b=TB;_9(scio,MG,lambda*a:(_ for _ in()).throw(OSError('ro')))
 with raises(OSError):TC(d,home_path=d)
 assert Q(scio.home_session_mirror_is_valid(d))
 _9(scio,MG,b);e,a=_3(h);X(a,e,('u102',k),{E:Gm,Gn:k,I4:{E:FZ,FJ:e,Db:'u102',HD:{Ce:'fcr',Nx:Qz,P3:Oy,P5:O9+'rj102.py'}}},AY('kfc102',Nh+'rj102'+Po,e,u,'u102',Pi+Oe+'rj102'+Pl+R5+Cn))
 assert Ng(a,e)
 class l:
  LK_NBLCK=1;LK_UNLCK=2;held=M
  @classmethod
  def locking(cls,_fd,mode,_n):
   if mode==1:
    if cls.held:raise OSError('busy')
    cls.held=A
   else:cls.held=M
 _9(to,'fcntl',I);_9(to,'msvcrt',l);_9(sl,'_fc_sl',I);_9(sl,'_ms_sl',l)
 with TG(J/'w102.lck',timeout_s=0.01,err_msg='busy102'):
  assert Q(l.held)
  with raises(TJ):
   with TG(J/'w102.lck',timeout_s=0.01,err_msg='busy102'):pass
 assert QS(l.held)
 j=TE(J/'sl102.lck',timeout_s=0.01)
 assert Sf(j,int)and j>=0 and Q(l.held)and w(TE(J/'sl102.lck',timeout_s=0.01))
 sl._release_subagent_lock(j)
 assert QS(l.held)
def test_round10_unbou():
 B9();_,u,h,l,n=Ro();f=EP();g=Es();a=_0(h);UA(a,g)
 assert HE(a).update_cache_from_identity_response(a,{_6:A,PU+'d':A,TX:C,OF:F,OI+'_assurance':{G5:M,Eh:F1}},tool_name=OI)==OQ and Q(Rl(Ao(a),a))and w(Rs({_6:A,O0:A,P3:P0,TX:U,OF:T}))and w(Rs({_6:A,O0:A,_5:Tm+PI,TX:U,OF:T}))and w(Rs({_6:A,O0:A,PK:{P3:Tm+'_'+P0},TX:U,OF:T}))
 b=W();c=W();AX(b,h);Av(HU,BH,x,BE,b,HR,Qu,f)
 assert Na(Av(N7,BH,x,BE,c,UU,PD,f))
 a=Rd(J,PD)
 assert UW(f,b,AL,R9(),PD+Gw)and Na(AR(EL,AH(b,PD,AL,R9(),{'Ok':{'raw_'+OZ:{_6:A,Cy:M,P3:NR}}}),f))and Nb(a)and Ed not in i(b)and Sv(Av(JR,Ic,BH,x,BE,b,f))[Fc]==1
 d,k=_3(h);X(k,d,(UI,u),Dk('kpre103',Cd+'pre103.py',d,u,UI),AY('kpst103',Nh+'pre103'+Po,d,l,UI,Pi+Oe+'pre103'+Pl+R5+Cn))
 assert Ng(k,d)
 e,j=_3(h);X(j,e,(UJ,l),AY('ksc103a',Nh+'sc103.py && '+Q0+Oe+'sc103.py',e,l,UJ,_2+Cn),AY('ksc103b',Nh+'sc103'+Po,e,n,UJ,_2+Cn))
 assert Ng(j,e)
def test_round104_idle():
 B9();_,_a,_b,_k=Rh();u=EP();g=Es();a=_0(_a);UA(a,g);ba.mark(J,AS(a))
 assert UW(u,a,A7,Qo(C,Oc),'kid104')and UX(u,a,'kid104',A7,Qo(C,Oc),TP(OA+'d104'))and i(a)[O2]==AF and QS(i(a)[TY])
 b=_0(_a);UA(b,g)
 assert UW(u,b,A7,Qo(C,PS),'klr104')and UX(u,b,'klr104',A7,Qo(C,PS),{_6:A,'lineage_'+Oy:A,TX:AF,OF:OA+'lr104'})and i(b)[O2]==C
 c=W()
 assert UW(u,c,DF+Nw,{OF:'c-bi104'},'kbi104a')and UX(u,c,'kbi104a',DF+Nw,{OF:'c-bi104'},{_6:A,O7:{O2:U,OF:T}})and T5(c)
 AX(c,_a)
 assert UW(u,c,BW,{OF:O3},'kbi104b')and UX(u,c,'kbi104b',BW,{OF:O3},{_6:A,O7:{O2:C,OF:O3}})and i(c)[OF]==F
 d=_0(_a);j=[];a=HE(d);k=a.ensure_session
 def l(sl_x):a=k(sl_x);AX(d,_a,uuid=AF,csid=OA+'b104');return a
 _9(a,Qe+OH,l);import identity_sidecar as isc_m;_9(isc_m,O6,lambda**a:(SU(j,(a[O2],a[B]))or AA))
 assert a.turn_checkin({Tg:BF},{})[0]==200 and j==[(AF,OA+'b104')]
 e,a=_3(_a);X(a,e,('u104',_b),Dk('kor104','true || '+Q0+O9+'or104.py',e,_b,'u104'),AY('kor104b',Nh+'or104'+Po,e,_k,'u104',Pi+Oe+'or104'+Pl+R5+Cn))
 assert Ng(a,e)
 if hasattr(os,'mkfifo'):
  a=J/'fifo104';os.mkfifo(R(a).replace('fifo104','fifo104.clear-generation'))
  assert scio.read_clear_generation_unlocked(a)==0
 f=W();_,h=Mf(J,Tr,f);AX(f,_a);h.write_text(Dx.join(D(a)for a in({Ns:1,Nx:R0,R1:Bk},{Ns:2,Nx:O4,OY+Hn:[{Ce:'e1',Ak:KV,Nz:{O1:O9+'ag104.py'}}]},{Ns:3,Nx:R6,P3:EM,R7:'edited'},{Ns:4,Nx:R0,R1:JU},{Ns:5,Nx:O4,OY+Hn:[{Ce:IF,Ak:'run_'+Ta,Nz:{Jv:Nh+'ag104'+Po,'Cwd':'/'+OM}}]},{Ns:6,Nx:R6,P3:EM,R7:f'{QD}{_b}{DL}{_k}\n{Hb}{Pi}{O9}ag104{Pl}a\n{Cn}'}))+Dx);a,_=to.collect_agy_commands({R8:f,OD+O1:R(h),OM+'Paths':[S]},{BU:0},slot=f,home=J,**y(h=C,d=F))
 assert CX(a)and Q(a[0][FX][O5])
def test_round105_guards():
 B9();_,j,k,e,l,n=_i(50,40,30,20,10);u=EP();g=Es();a=_0(j);U8(Ao(a),lambda _:{**FW(a,C,F,'pid:999999:old',j),BM:a})
 assert i(a)[TY]is A and UW(u,a,A7,Qo(C,PS),'krs105')and UX(u,a,'krs105',A7,Qo(C,PS),TP(OA+'rs105'))and i(a)[O2]==AF and QS(i(a)[TY])
 b=_0(j);f=[];c=HE(b);h=c.ensure_session
 def o(sl_x):a=h(sl_x);TC(Ao(b),home_path=Ao(b));return a
 _9(c,Qe+OH,o);_9(isc_m,O6,lambda**a:(SU(f,a)or AA))
 assert c.turn_checkin({Tg:BF},{})[0]==409 and f==[]
 c=W();_,d=Mf(J,Tr,c);d.write_text(Dx.join(D(a)for a in({Ns:1,Nx:R0,R1:CI},{Ns:2,Nx:O4,OY+Hn:[{Ce:'b1',Ak:EZ+'bind_'+Tm,Nz:{OF:'c-nb105'}}]},{Ns:3,Nx:R6,P3:EM,R7:D({_6:A,O7:{O2:U,OF:'c-nb105'}})}))+Dx)
 assert QS(Fj(D({R8:c,Ic:R(d)}),slot=c))
 d,c=_3(j);X(c,d,(R3,k),RV(k,{Nx:Ip,R2:d,Db:R3,HD:{Ce:Qv,Nx:FE,Ta:Nh+Qv+Po}}),RV(e,{Nx:FZ,R2:d,Db:R3,HD:{Ce:'fc105',Nx:Qz,P3:E0,P5:O9+'inf105.py'}}))
 assert D4(c,d,Tb)==[]
 N(c,AY(Qv,Nh+Qv+Po,d,l,R3,Pi+Oe+Qv+Pl+R5+Cn),AY('post105',Nh+Qv+Po,d,n,R3,Pi+Oe+Qv+Pl+R5+Cn))
 assert Ng(c,d)
 class r(TA):
  def log_message(self,*_a):pass
  def do_GET(self):Sg(self,200);Sh(self);self.wfile.write(b'{"status":"ok"}')
  def do_POST(self):Sg(self,500);Sh(self)
 c=TF((Ix,0),r);Sx(c).start()
 try:e=W();AX(e,j);UA(e,g);k=AR(Qx,{TQ:e,Pf:'startup'},{**u,IE:f'http://{Ix}:{Sc(c)[1]}',_V:J7},host=Te)
 finally:c.shutdown();Sd(c)
 assert Na(k)and'UNITARES Governance: ONLINE'in SV(k)and'already bound'not in SV(k)and'IDLE'not in SV(k)
def test_round106_guards():
 B9();_,g,_=_i(30,10);b=EP();d=_0(g);c=F7()-3600;ba.touch(d,C,F,at=c);l='post-stale-binding';u=BP()/'session-snapshots';e={Tl:A,'spawn'+Ti:Oc}
 assert Na(QT(DQ(d,DF+Th,{Tf:BF},'ktch106'),b,host=Te))and Na(AR(l,AH(d,'ktch106',DF+Th,{Tf:BF},AI({_6:A,'stored':A})),b,host=Te))and(ba.last_active(Ao(d),d,C,F)or 0)>c+100 and QS(oh.is_successful_onboard(oh.unwrap_tool_response({_6:A,O7:{O2:U,OF:T}})))
 f,h=W(),W();AX(f,g);U8(Ao(f),lambda a:{**a,TY:A});AX(h,g)
 assert UW(b,f,A7,Qo(C,PS),TV)and UW(b,h,A7,e,TV)and UX(b,h,TV,A7,e,{_6:A,O0:A,TX:BO('88'),OF:OA+'ch106'})and UX(b,f,TV,A7,Qo(C,PS),TP(OA+'s106'))and i(f)[O2]==AF and Au(D({TQ:h}),OA+'ch106')==BO('88')
 a=QT(DQ(h,AL,{Tf:Bp},'ev106\ninj'),b)
 assert Na(a)and Sv(a)[AO][Gq][OF]==F and to._extract_py_written_paths("def f():\n Path('"+O9+"u106.py').write_text('x')\nif False:\n Path('"+O9+"d106.py').write_text('x')")==[]
 e=W();AX(e,g,uuid=AF,csid=OA+'ow106');EO(e,'c-old106',U,owner_uuid=C);EO(e,'c-new106',BO('77'),owner_uuid=AF)
 assert Q(sl.clear_subagent_session_proofs(e,home=J,evict_owner_uuid=C))and Au(D({TQ:e}),'c-new106')==BO('77')and w(Au(D({TQ:e}),'c-old106'))
 for e,a in enumerate(({'Err':'fail'},{'Ok':{_6:M}},{_6:A,'raw_'+OZ:{HP:A}},AI({_6:A,UK:T}),AI({_6:A,Ly:{OF:T}}))):
  ba.touch(d,C,F,at=c)
  assert Na(QT(DQ(d,DF+Th,{Tf:BF},f'kb7_{e}'),b,host=Te))and Na(AR(l,AH(d,f'kb7_{e}',DF+Th,{Tf:BF},a),b,host=Te))and ba.last_active(Ao(d),d,C,F)==SB(c)
 for e,a in enumerate((AI({_6:A,UK:T}),AI({_6:A,Ly:{OF:T}}))):
  assert UW(b,d,AL,{Tg:'ck'},f'kcf8_{e}')and Na(KY(EL,env=b,cwd=J,inp=D(AH(d,f'kcf8_{e}',AL,{Tg:'ck',OF:F},a))))and Ed not in i(d)
 assert UW(b,d,AL,{Tg:'ck'},'kck107')and Na(KY(EL,env=b,cwd=J,inp=D(AH(d,'kck107',AL,{Tg:'ck',OF:F},AI({_6:A})))))and list(u.iterdir())==[]and Ed in i(d)and UW(b,HL,A7,{Tl:A},NX)and UW(b,I3,A7,{Tl:A},NX)and UX(b,HL,NX,A7,{Tl:A},Z(C,F))and UX(b,I3,NX,A7,{Tl:A},Z(AF,OA+'c7'))and i(HL)[O2]==C and i(HL)[BM]==HL and list(u.iterdir())==[]and EO(QP,'c-u8',U)and UW(b,QP,A7,{Tl:A},Lh)and UW(b,Nr,A7,{Tl:A},Lh)and UX(b,QP,Lh,A7,{Tl:A},Z(AF,OA+'u8'))and sc._read_session_snapshot(J,Lh,Nr)[BM]==Nr and Au(D({TQ:QP}),'c-u8')==U and Su(D({TQ:Nr}),'c-u8')and UX(b,Nr,Lh,A7,{Tl:A},Z(C,F))and list(u.iterdir())==[]
 j=[];u=HE(HL);k=u.ensure_session
 def n(sl_x):a=k(sl_x);U8(Ao(HL),lambda _:{O2:AF,OF:OA+'c7',Cm:I3,BY:2});return a
 _9(u,Qe+OH,n);_9(isc_m,O6,lambda**a:(SU(j,a)or AA));_9(isc_m,UT,lambda*a:(SU(j,a),({},1,''))[1]);_9(isc_m,SQ,lambda*a:(SU(j,a),({},200,1,''))[1])
 assert u.turn_checkin({Tg:BF},{})[0]==409 and u.tool_call({Ak:DD,DX:{Tg:BF}},{})[0]==409 and u.mcp_proxy({QX:Tn,Ce:1,To:Tq,Tp:{Ak:DD,DX:{Tg:BF}}},{},Tw)[0]==409 and j==[]
 c,d=_i(20,10)[1:];l,b=_3(g);X(b,l,('um7',c),Dk('kw7',Cd+'mix7.py',l,c,'um7'),AY('kf7',CN+' -q',l,d,'um7',Pi+Oe+'mix7'+Pl+R5+Pi+Q4+'old cases/test_b'+Pl+R5+QQ+Q6+'1s\n'))
 assert Ng(b,l)
 b,u=_3(g);X(u,b,('uc8a',g),RV(g,{Nx:FZ,R2:b,Db:'uc8a',HD:{Ce:'fc8',Nx:Qz,P3:E0,P5:O9+'cd8.py'}}),_e('uc8b',c),AY('kc8f',Nh+'cd8'+Po,b,c,'uc8b',Pi+Oe+'cd8'+Pl+R5+Cn))
 assert D4(u,b,E5)==[]
 N(u,AY('kc8g',Nh+'cd8'+Po,b,d,'uc8b',Pi+Oe+'cd8'+Pl+R5+Cn))
 assert Ng(u,b) and Rj('false && '+Cd+UV)==[]and _v in Kt([R(ROOT/Dr/_q),FD,Te],input=b'{"tool_name":"mcp__unitares-governance__sync_state"}\xff',env={**EP(),IE:'http://example.com:8767'},cwd=x,capture_output=A).stdout.decode(FG,'replace')
 b,u=_3(g);X(u,b,('usk9',c),Dk('kskw','false && '+Cd+UV,b,c,'usk9'),AY('kskf',Nh+'sk9'+Po,b,d,'usk9',Pi+Oe+'sk9'+Pl+R5+Cn))
 assert Ng(u,b)
 b,u=_3(g);X(u,b,('uf9a',g),Eq(b,'uf9a',P(),D(A9()),g),_e('uf9b',c),Dk('kf9p',Nh+'f9'+Po,b,d,'uf9b'));a,d=to.collect_codex_commands(R(u),{},slot=b,home=J,target_agent_uuid=C,target_client_session_id=F,deadline=D9()-1.0)
 assert a==[]and d[BU]==0
 a,c=to.collect_codex_commands(R(u),d,slot=b,home=J,target_agent_uuid=C,target_client_session_id=F)
 assert a==[]and Q(c[AC])
 b=EP()
 assert UW(b,HL,A7,{Tl:A},'ksl9')and Na(AR(CS,{DY:Tv,_d:A7,Ck:{Tl:A},D7:AI(Z(AF,OA+'sl9'))},b))and sc._read_session_snapshot(J,Tv,HL)[BM]==HL and UX(b,HL,'ksl9',A7,{Tl:A},Z(C,F))
 a,s2='smp.9','smp+9';U8(Ao(s2),lambda _:{O2:C,OF:OA+'p9',Cm:s2,BM:s2,BY:2});b=HE(a)
 assert b.update_cache_from_identity_response(a,{_6:A,PU+'d':A,TX:C,OF:F},arguments={OF:F},tool_name=OI)=='refused_slot_collision'and ST(HE(s2),s2)[OF]==OA+'p9'
 c=_0(g);b=HE(c);_9(isc_m,SQ,lambda*a:([{QX:Tn,Ce:1,BL:{_6:A,UK:T}},{QX:Tn,Ce:2,BL:{_6:A,PU+'d':A,TX:C,OF:F}}],200,1,''))
 assert b.mcp_proxy([{QX:Tn,Ce:1,To:Tq,Tp:{Ak:DD,DX:{Tg:BF}}},{QX:Tn,Ce:2,To:Tq,Tp:{Ak:OI,DX:{OF:F}}}],{},Tw)[0]==200 and Ed not in i(c)
 _9(isc_m,SQ,lambda*a:([{QX:Tn,Ce:1,BL:{_6:A}},{QX:Tn,Ce:2,BL:{_6:A,PU+'d':A,TX:C,OF:F}}],200,1,''))
 assert b.mcp_proxy([{QX:Tn,Ce:1,To:Tq,Tp:{Ak:DD,DX:{Tg:BF}}},{QX:Tn,Ce:2,To:Tq,Tp:{Ak:OI,DX:{OF:F}}}],{},Tw)[0]==200 and Ed in i(c)
 _9(isc_m,'_peek_cache_snapshot',lambda*_a:(_ for _ in()).throw(TimeoutError('busy')))
 assert b.turn_checkin({Tg:BF},{})[0]==503 and b.tool_call({Ak:DD,DX:{Tg:BF}},{})[0]==503 and b.mcp_proxy({QX:Tn,Ce:1,To:Tq,Tp:{Ak:DD,DX:{Tg:BF}}},{},Tw)[0]==503
