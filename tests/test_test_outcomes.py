"""Cross-harness verified test outcome extraction and red-step suppression."""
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
PLUGIN_ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PLUGIN_ROOT/'scripts'))
import test_outcomes as to
SLOT='32cf1877-8670-465e-bae5-9357c1a96f14'
UUID='c9e0ec04-30e8-42cf-b771-362e159bab5e'
CSID='agent-c9e0ec04-30e'
import governance_call_inject as gci
import stale_binding as sb
import stop_hook_event as she
import _session_cache_io as scio
import _session_lookup as sl
import _slot_from_stdin as sfs
import agy_pre_invocation as api
import binding_activity as ba
import onboard_helper as oh
import session_cache as sc
_time=time
update_session_cache=scio.update_session_cache
resolve_proof_session_file=sl.resolve_proof_session_file
_extract_slot=sl._extract_slot
from _session_lookup import _slot_filename
from datetime import datetime,timedelta,timezone
AGY_START='mcp_unitares-governance_start_session'
AGY_SYNC='mcp_unitares-governance_sync_state'
AGY_ID='mcp_unitares-governance_identity'
AGY_BIND='mcp_unitares-governance_bind_session'
AGY_USE='mcp_unitares-governance_use_tool'
AGY_CWS='mcp_unitares-governance_check_working_state'
CDX_START='mcp__unitares-governance__start_session'
CDX_SYNC='mcp__unitares-governance__sync_state'
CDX_ID='mcp__unitares-governance__identity'
CDX_BIND='mcp__unitares-governance__bind_session'
CDX_USE='mcp__unitares-governance__use_tool'
CDX_CWS='mcp__unitares-governance__check_working_state'
GOV_SRV='unitares-governance'
HB_ORIG='harness_backstop'
SRV_REJ='server_rejected'

def _env(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,*,home:bool=True,token:str|None='op-token',pid:bool=False,outcomes:str|None=None)->None:
    for k in('UNITARES_OPERATOR_TOKEN_FILE','UNITARES_SECRETS_ENV','UNITARES_SECRETS_FILE'):
        monkeypatch.delenv(k,raising=False)
    if home:
        monkeypatch.setenv('HOME',str(tmp_path))
    if token is not None:
        monkeypatch.setenv('UNITARES_OPERATOR_TOKEN',token)
    if pid:
        monkeypatch.setenv('UNITARES_HOOK_HOST_PID',str(os.getpid()))
    if outcomes is not None:
        monkeypatch.setenv('UNITARES_TEST_OUTCOMES',outcomes)

def _iso_ago(dt:datetime,seconds:float)->str:
    return(dt-timedelta(seconds=seconds)).strftime('%Y-%m-%dT%H:%M:%SZ')

def _times(*ages:float)->tuple:
    now=datetime.now(timezone.utc).replace(microsecond=0)
    return(now,*(_iso_ago(now,a) for a in ages))

def _agy_tr(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,slot:str=SLOT)->tuple[Path,Path]:
    return _trusted_agy_paths(tmp_path,monkeypatch,slot=slot)

def _col_agy(payload,slot:str=SLOT,state:dict|None=None,*,bound:bool=False,**kw):
    if bound:
        kw.update(target_agent_uuid=UUID,target_client_session_id=CSID)
    return to.collect_agy_commands(payload,{} if state is None else state,slot=slot,**kw)

def _col_cdx(payload,slot:str=SLOT,state:dict|None=None,*,bound:bool=False,**kw):
    if bound:
        kw.update(target_agent_uuid=UUID,target_client_session_id=CSID)
    raw=payload if isinstance(payload,str) else json.dumps(payload)
    return to.collect_codex_commands(raw,{} if state is None else state,slot=slot,**kw)

def _ucache(home:Path,slot:str=SLOT)->Path:
    return home/'.unitares'/_slot_filename(slot)

def _read_json(path:Path):
    return json.loads(path.read_text(encoding='utf-8'))

def _write_json(path:Path,obj)->None:
    path.write_text(json.dumps(obj),encoding='utf-8')

def _fn(parent:str|None=None,reason:str|None=None,**kw)->dict:
    d:dict={'force_new':True}
    if parent is not None:
        d['parent_agent_id']=parent
    if reason is not None:
        d['spawn_reason']=reason
    d.update(kw)
    return d

def _dec_host(host:str,sid:str,cwd,tool:str,inp:dict,**extra):
    d={'session_id':sid,'cwd':str(cwd),'tool_name':tool,'tool_input':inp,**extra}
    return gci._decide(host,d,_jd(d))

def _srec(slot:str,uid:str=UUID,cid:str=CSID,**extra)->dict:
    return {'uuid':uid,'client_session_id':cid,'slot':slot,'schema_version':2,**extra}
PASS_CMD_OUT='Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'
PASS1='1 passed in 0.1s\n'
FAIL1='1 failed in 0.1s\n'
DEAD_URL='http://127.0.0.1:9'

def _env_cd(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,**kw)->None:
    _env(tmp_path,monkeypatch,**kw)
    monkeypatch.chdir(tmp_path)

def _adir(home:Path)->Path:
    return _mkdir(to._analysis_dir(home))

def _s(tag:str)->str:
    return f'{SLOT}-{tag}'

def _agy_sys(step:int,content:str)->dict:
    return {'step_index':step,'type':'SYSTEM_MESSAGE','content':content}
UUID_1='11111111-2222-4333-8444-555555555555'
CSID_1='agent-11111111-222'
WH_NAME='outcome-tracker-withheld.jsonl'

def _run_ob(workspace,slot:str,*,name:str='ag',mtype:str='codex',harness:str='codex',url:str=DEAD_URL,post_json=None,**kw)->dict:
    return oh.run_onboard(server_url=url,agent_name=name,model_type=mtype,workspace=workspace,slot=slot,host_harness=harness,post_json=post_json,**kw)

def _txt_blk(val)->dict:
    return {'type':'text','text':_jd(val) if isinstance(val,(dict,list)) else val}
SV=to.SCHEMA_VERSION
S_NONE='skip_nothing_new'
S_STALE='skip_stale_binding'
S_WH='withheld'
S_BUD='budget_exhausted'
S_PFAIL='post_failed'
_evict=sb.evict_if_stale
_h_anch=sb.current_host_process_anchor
_plan_to=to._collect_and_classify_unlocked
_agy_sent_c=she._agy_governance_call_sent_csid
_cdx_sent_c=to._codex_governance_call_sent_csid
_cdx_ob_m=to._codex_driver_onboard_call_meta
_cdx_ro_id=to._is_codex_readonly_identity_lookup
_p_bind_lines=to._parse_valid_binding_json_lines
_load_inj=she.load_agy_pretool_injections
_auth_sess=sl.load_authoritative_session_for_hook
_coll_owner=sl.colliding_slot_owner_for_hook

def _udir(base:Path)->Path:
    return base/'.unitares'

def _run_hook(hook:str,*args:str,env:dict|None=None,cwd=None,inp:str|None=None,check:bool=False)->subprocess.CompletedProcess:
    return subprocess.run([str(PLUGIN_ROOT/'hooks'/hook),*args],env=env,cwd=None if cwd is None else str(cwd),input=inp,text=True,capture_output=True,timeout=15,check=check)

def _res_agy(candidates,slot:str=SLOT,**kw):
    return she.resolve_agy_turn_candidates(candidates,slot=slot,**kw)

def _parse_ob(text:str,**kw):
    return she._parse_onboard_json_lines(text,**kw)

def _insp_agy(payload,**kw):
    return she._inspect_current_turn_agy_onboards_internal(payload,**kw)

def _rec_inj(slot:str,call_id:str,tool:str='sync_state',csid:str=CSID,**kw):
    if 'turn_fp' not in kw and 'last_step' not in kw and call_id:
        app_d=os.environ.get('ANTIGRAVITY_APP_DATA_DIR','')
        tp=Path(app_d)/'brain'/slot/'.system_generated'/'logs'/'transcript.jsonl' if app_d else None
        if tp is not None and tp.is_file():
            aa=tp.read_bytes().splitlines()
            tfp=she._compute_agy_turn_fp_from_lines(aa,truncated_at_start=False,transcript_path=str(tp))
            if tfp:
                kw['turn_fp']=tfp
            for r_ln in reversed(aa):
                try:
                    ent=json.loads(r_ln)
                except Exception:
                    continue
                if isinstance(ent,dict) and ent.get('type')=='PLANNER_RESPONSE' and isinstance(ent.get('step_index'),int):
                    tcs=ent.get('tool_calls') or[]
                    if any(isinstance(tc,dict) and(tc.get('id')==call_id or tc.get('toolUseId')==call_id) for tc in tcs):
                        kw['last_step']=ent['step_index']
                        break
    return she.record_agy_pretool_injection(slot,call_id=call_id,tool=tool,csid=csid,**kw)

def _cdx_cmd(call_id:str,command,thread_id:str=SLOT,timestamp:str|None=None,*,turn_id:str|None=None,status:str='completed',code:int|None=0,output:str=PASS1)->dict:
    return _codex_cmd(call_id,command,turn_id=turn_id,status=status,code=code,output=output,thread_id=thread_id,timestamp=timestamp)

def _decide_agy(payload:dict,raw:str|None=None):
    return gci._decide_agy(payload,json.dumps(payload) if raw is None else raw)

def _eff_agy(payload:dict,raw:str|None=None):
    return gci._agy_effective_binding(payload,json.dumps(payload) if raw is None else raw)

def _recover_status(payload,workspace,slot:str):
    return she._recover_agy_identity_with_status(payload,workspace=workspace,slot=slot)

def _cmd_args(cmd:str)->dict:
    return {'CommandLine':cmd}

def _agy_user(step:int,user_input:str)->dict:
    return {'step_index':step,'type':'USER_INPUT','user_input':user_input}

def _agy_user_c(step:int,content:str)->dict:
    return {'step_index':step,'type':'USER_INPUT','content':content}

def _agy_tc(name:str,args:dict,cid:str|None=None)->dict:
    if cid is None:
        return {'name':name,'args':args}
    return {'id':cid,'name':name,'args':args}

def _agy_plan(step:int,*calls:dict)->dict:
    return {'step_index':step,'type':'PLANNER_RESPONSE','tool_calls':list(calls)}

def _agy_call_step(step:int,name:str,args:dict,cid:str|None=None)->dict:
    return _agy_plan(step,_agy_tc(name,args,cid))

def _agy_run_step(step:int,cmd:str,cid:str|None=None)->dict:
    return _agy_plan(step,_agy_tc('run_command',_cmd_args(cmd),cid))

def _agy_gen(step:int,content,completed_at:str|None=None,*,status:str='DONE',kind:str='GENERIC')->dict:
    text=json.dumps(content) if isinstance(content,(dict,list)) else content
    row:dict={'step_index':step,'type':kind,'status':status,'content':text}
    if completed_at is not None:
        row['completed_at']=completed_at
    return row

def _agy_out(ts:str,summary:str=PASS1,*,end_ts:str|None=None,code:int=0)->str:
    done=ts if end_ts is None else end_ts
    return f'Created At: {ts}\nCompleted At: {done}\n\nCommand exited with code {code}.\n\nCommand output:\n{summary}'

def _agy_out_step(step:int,ts:str,summary:str=PASS1,*,completed_at:str|None=None,end_ts:str|None=None,code:int=0,status:str='DONE',kind:str='GENERIC')->dict:
    return _agy_gen(step,_agy_out(ts,summary,end_ts=end_ts,code=code),completed_at,status=status,kind=kind)

def _agy_pay(cid:str,adir,ws=None,*,tc=None)->dict:
    row:dict={'conversationId':cid,'artifactDirectoryPath':str(adir)}
    if ws is not None:
        row['workspacePaths']=[str(p) for p in ws] if isinstance(ws,list) else ws
    if tc is not None:
        row['toolCall']=tc
    return row

def _cdx_pay(sid:str,tr)->dict:
    return {'session_id':sid,'transcript_path':str(tr)}

def _cdx_pay_json(sid:str,tr)->str:
    return json.dumps(_cdx_pay(sid,tr))

def _agy_pay_json(cid:str,adir,ws=None,*,tc=None)->str:
    return json.dumps(_agy_pay(cid,adir,ws,tc=tc))

def _ok_bind(agent_uuid:str=UUID,csid:str=CSID,*,is_new:bool=False)->dict:
    return {'success':True,'agent_uuid':agent_uuid,'client_session_id':csid,'is_new':is_new}

def _refused_bind(reason:str,surface_context='mcp')->dict:
    return {'refused':True,'surface_context':surface_context,'reason':reason}

def _dead_bind(reason:str='no_such_agent')->dict:
    return _refused_bind(reason,surface_context={'resume_rejected_reason':'stable_session_id_rejected'})

def _cdx_meta(sid:str,cwd=None)->dict:
    aa:dict={'id':sid}
    if cwd is not None:
        aa['cwd']=str(cwd)
    return {'type':'session_meta','payload':aa}

def _cdx_ev(payload:dict,*,ts:str|None=None)->dict:
    row:dict={'type':'event_msg','payload':payload}
    if ts is not None:
        row['timestamp']=ts
    return row

def _cdx_start(turn_id:str|None=None,*,ts:str|None=None)->dict:
    p:dict={'type':'task_started'}
    if turn_id is not None:
        p['turn_id']=turn_id
    return _cdx_ev(p,ts=ts)

def _cdx_ri(ts:str,payload:dict)->dict:
    return {'type':'response_item','timestamp':ts,'payload':payload}

def _cdx_item(thread_id:str,turn_id:str,item:dict,*,kind:str='item_completed')->dict:
    return {'type':kind,'thread_id':thread_id,'turn_id':turn_id,'item':item}

def _mcp_item(tool:str,arguments:dict,result,*,status:str='completed',server:str='unitares-governance',itype:str='McpToolCall')->dict:
    res={'content':[{'type':'text','text':json.dumps(result)}]} if isinstance(result,dict) and 'content' not in result and('structuredContent' not in result) else result
    return {'type':itype,'server':server,'tool':tool,'arguments':arguments,'status':status,'result':res}

def _cdx_mcp(thread_id:str,turn_id:str,tool:str,arguments:dict,result,*,ts:str|None=None,kind:str='item_completed',status:str='completed',server:str='unitares-governance',itype:str='McpToolCall')->dict:
    return _cdx_ev(_cdx_item(thread_id,turn_id,_mcp_item(tool,arguments,result,status=status,server=server,itype=itype),kind=kind),ts=ts)

def _classify(command,home:Path,*,output:str=PASS1,exit_code:str='0',slot:str='codex:s1:u1',**kw)->dict:
    return to.classify_test_command(command=command,output=output,exit_code=exit_code,slot=slot,home=home,**kw)

def _run_to(payload,slot:str,host:str,home:Path,*,posts:list|None=None,agent_uuid:str=UUID,client_session_id:str=CSID,server_url:str='http://127.0.0.1:8767',**kw)->str:
    if posts is not None and 'sender' not in kw:
        kw['sender']=lambda _u,_t,b:(posts.append(b),True)[1]
    raw=payload if isinstance(payload,str) else json.dumps(payload)
    return to.run(raw,agent_uuid=agent_uuid,client_session_id=client_session_id,slot=slot,server_url=server_url,host=host,home=home,**kw)

def _append(path:Path,*rows:dict)->None:
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a',encoding='utf-8') as fh:
        for row in rows:
            fh.write(json.dumps(row)+'\n')
    os.chmod(path,384)

def _cdx_tr(home:Path,name:str='rollout.jsonl')->Path:
    return home/'.codex'/'sessions'/'2026'/'12'/'25'/name

@pytest.fixture
def codex_transcript(tmp_path:Path)->Path:
    path=_cdx_tr(tmp_path,'rollout.jsonl')
    _append(path,_cdx_meta(SLOT),_cdx_start())
    return path

def _codex_cmd(call_id:str,command,*,turn_id:str|None=None,status:str='completed',code:int|None=0,output:str='',thread_id:str=SLOT,timestamp:str|None=None)->dict:
    aa:dict={'type':'item_completed','thread_id':thread_id,'item':{'id':call_id,'type':'CommandExecution','status':status,'command':command,'cwd':'/workspace','exit_code':code,'aggregated_output':output}}
    if turn_id is not None:
        aa['turn_id']=turn_id
    row:dict={'type':'event_msg','payload':aa}
    if timestamp is not None:
        row['timestamp']=timestamp
    return row

def _trusted_agy_paths(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,slot:str=SLOT)->tuple[Path,Path]:
    aa=tmp_path/'agy-app'
    ab=aa/'brain'/slot
    ac=ab/'.system_generated'/'logs'/'transcript.jsonl'
    ac.parent.mkdir(parents=True,exist_ok=True)
    monkeypatch.setenv('ANTIGRAVITY_APP_DATA_DIR',str(aa))
    return(ab,ac)

def _seed(home:Path,slot:str=SLOT,bound_at:str|None=None,*,uuid:str=UUID,csid:str=CSID,extra:dict|None=None)->Path:
    from _session_lookup import _slot_filename
    aa=_udir(home)/_slot_filename(slot)
    aa.parent.mkdir(parents=True,exist_ok=True)
    ab:dict=_srec(slot,uuid,csid)
    if bound_at is not None:
        ab['bound_at']=bound_at
    if extra:
        ab.update(extra)
    aa.write_text(json.dumps(ab),encoding='utf-8')
    os.chmod(aa,384)
    return aa

def _agy_boot(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,slot:str=SLOT,bound_at:str|None=None,**kw)->tuple[Path,Path]:
    _seed(tmp_path,slot,bound_at,**kw)
    return _agy_tr(tmp_path,monkeypatch,slot)

def _cdx_boot(tmp_path:Path,slot:str=SLOT,name:str='rollout.jsonl',bound_at:str|None=None,**kw)->Path:
    _seed(tmp_path,slot,bound_at,**kw)
    return _cdx_tr(tmp_path,name)

def _agy_io(step:int,cmd:str,cid:str|None,ts:str,summary:str=PASS1,**kw)->tuple[dict,dict]:
    return(_agy_run_step(step,cmd,cid),_agy_out_step(step+1,ts,summary,**kw))

def _pyt(stem:str)->str:
    return f'pytest tests/test_{stem}.py -q'

def _mkdir(path:Path)->Path:
    path.mkdir(parents=True,exist_ok=True)
    return path

def _agy_cg(step:int,name:str,args:dict,cid:str|None,content,completed_at:str|None=None,**kw)->tuple[dict,dict]:
    return(_agy_call_step(step,name,args,cid),_agy_gen(step+1,content,completed_at,**kw))

def _cdx_head(sid:str,turn_id:str|None=None,cwd='/workspace',*,ts:str|None=None)->tuple[dict,dict]:
    return(_cdx_meta(sid,cwd),_cdx_start(turn_id,ts=ts))
_jd=json.dumps

def _write_0600(path:Path,obj)->None:
    _write_json(path,obj)
    os.chmod(path,384)

def _targets(posts:list[dict])->list[list[str]]:
    return[p['detail']['targets'] for p in posts]

def _cmd_targets(invs:list[dict])->list[list[str]]:
    return[x['command']['targets'] for x in invs]

def _run_sent(payload,slot:str,host:str,home:Path,expected:str='sent',**kw)->list[dict]:
    posts:list[dict]=[]
    assert _run_to(payload,slot,host,home,posts=posts,**kw)==expected
    return posts

def _agy_ws(cid:str,adir)->dict:
    return _agy_pay(cid,adir,['/workspace'])

def _agy_ws_json(cid:str,adir)->str:
    return _agy_pay_json(cid,adir,['/workspace'])

def _run_sc(*cli_args:str,env:dict|None=None,check:bool=False)->subprocess.CompletedProcess:
    return subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),*cli_args],env=env,text=True,capture_output=True,timeout=10,check=check)

def _agy_tc_pay(cid:str,adir,name:str,args:dict,call_id:str|None=None)->dict:
    return _agy_pay(cid,adir,tc=_agy_tc(name,args,call_id))

def _col_cdx_tr(tr,slot:str,home:Path,state:dict|None=None,**kw):
    return _col_cdx(str(tr),slot,state,home=home,**kw)

def _run_cdx_sent(tr,slot:str,home:Path,expected:str='sent',**kw)->list[dict]:
    return _run_sent(_cdx_pay(slot,tr),slot,'codex',home,expected,**kw)

def _run_agy_sent(adir,slot:str,home:Path,expected:str='sent',**kw)->list[dict]:
    return _run_sent(_agy_ws(slot,adir),slot,'agy',home,expected,**kw)

def _col_agy_ws(adir,slot:str=SLOT,state:dict|None=None,**kw):
    return _col_agy(_agy_ws(slot,adir),slot,state,**kw)

def _run_cdx(tr,slot:str,home:Path,**kw)->str:
    return _run_to(_cdx_pay(slot,tr),slot,'codex',home,**kw)

def _run_agy(adir,slot:str,home:Path,**kw)->str:
    return _run_to(_agy_ws(slot,adir),slot,'agy',home,**kw)

def _agy_rec(cid:str,adir,ws,slot:str|None=None):
    return _recover_status(_agy_pay(cid,adir,[ws]),ws,cid if slot is None else slot)

def _cdx_ri_call(ts:str,cid:str,tool:str,args:dict,server:str=GOV_SRV)->dict:
    return _cdx_ri(ts,{'type':'mcp_tool_call','call_id':cid,'server':server,'tool':tool,'arguments':args})

def _cdx_ri_out(ts:str,cid:str,out)->dict:
    return _cdx_ri(ts,{'type':'mcp_tool_call_output','call_id':cid,'output':_jd(out) if isinstance(out,(dict,list)) else out})

def _rt(path:Path)->str:
    return path.read_text(encoding='utf-8')

def _wt(path:Path,text:str)->None:
    path.write_text(text,encoding='utf-8')

def _set_home(monkeypatch:pytest.MonkeyPatch,path:Path)->None:
    monkeypatch.setenv('HOME',str(path))

def _cpath(home:Path,slot:str,host:str)->Path:
    return to.cursor_path(home,slot,host)
REC_OK=she._RECOVER_COMMITTED
REC_NO=she._RECOVER_NONE
REC_INC=she._RECOVER_INCONCLUSIVE
UUID_B='bbbbbbbb-2222-4333-8444-555555555555'
CSID_B='agent-bbbbbbbb-222'

def _p_ts(val:str)->float:
    res=to._parse_entry_timestamp(val)
    assert res is not None
    return res

def _res_lpath(an_dir:Path,scope:str)->Path:
    return to._resolution_ledger_path(an_dir,scope)

def _inj_path(slot:str)->Path:
    return she._agy_pretool_inject_path(slot)

def _mint_mk(slot:str)->Path:
    return she._agy_turn_mint_marker_path(slot)

def _wt_0600(path:Path,text:str)->None:
    _wt(path,text)
    os.chmod(path,384)

def _agy_p(cid:str,adir,ws)->dict:
    return _agy_pay(cid,adir,[ws])

def _rej_meta(uid:str,cid:str,anchor:str,at:str)->dict:
    return {'prior_process':True,'prior_process_reason':SRV_REJ,'rejected_binding':f'{uid}:{cid}','rejected_host_proc':anchor,'rejected_at':at}
STRONG_IA={'tier':'strong','caller_proven':True}
UNB_CWS={'success':True,'tool':'check_working_state','identity_status':'unbound','state_summary':{'status':'⚪ unbound'},'next_action':{'tool':'start_session','note':'No active agent owns this client_session_id.'}}

def _henv(home:Path,**extra:str)->dict[str,str]:
    d={'PATH':os.environ.get('PATH','/usr/bin:/bin:/usr/local/bin'),'HOME':str(home)}
    d.update(extra)
    return d

def _new_bind(agent_uuid:str=UUID,csid:str=CSID)->dict:
    return _ok_bind(agent_uuid,csid,is_new=True)

def _tf(stem:str)->list[str]:
    return[f'tests/test_{stem}.py']

def _t(*stems:str)->list[list[str]]:
    return[_tf(s) for s in stems]

def _dec_agy_tc(cid:str,adir,name:str,args:dict,call_id:str|None=None):
    return _decide_agy(_agy_tc_pay(cid,adir,name,args,call_id))

def _cdx_tcmd(call_id:str,turn_id:str|None,command,thread_id:str=SLOT,timestamp:str|None=None,**kw)->dict:
    return _cdx_cmd(call_id,command,thread_id,timestamp,turn_id=turn_id,**kw)

def _cdx_pyt(call_id:str,turn_id:str|None,stem:str,thread_id:str=SLOT,timestamp:str|None=None,**kw)->dict:
    return _cdx_tcmd(call_id,turn_id,_pyt(stem),thread_id,timestamp,**kw)

def _agy_pyt(step:int,stem:str,cid:str|None,ts:str,summary:str=PASS1,**kw)->tuple[dict,dict]:
    return _agy_io(step,_pyt(stem),cid,ts,summary,**kw)

def _out_env(monkeypatch:pytest.MonkeyPatch,val:str)->None:
    monkeypatch.setenv('UNITARES_TEST_OUTCOMES',val)

def _cdx_ri_raw(payload:dict)->dict:
    return {'type':'response_item','payload':payload}

def _cdx_fc(call_id:str,name:str,args=None,*,ts:str|None=None)->dict:
    arg_s=args if isinstance(args,str) else _jd({} if args is None else args)
    p={'type':'function_call','call_id':call_id,'name':name,'arguments':arg_s}
    return _cdx_ri(ts,p) if ts is not None else _cdx_ri_raw(p)

def _cdx_fco(call_id:str,output,*,ts:str|None=None)->dict:
    out_s=output if isinstance(output,str) else _jd(output)
    p={'type':'function_call_output','call_id':call_id,'output':out_s}
    return _cdx_ri(ts,p) if ts is not None else _cdx_ri_raw(p)

def _cls(command,home:Path,cwd=None,output:str=PASS1,exit_code:str='0',slot:str='codex:s1:u1',now:float|None=None,**kw)->dict:
    if cwd is not None:
        kw['cwd']=cwd
    if now is not None:
        kw['now']=now
    return _classify(command,home,output=output,exit_code=exit_code,slot=slot,**kw)

def _res_cur(candidates,current=None,inherited:bool=False,slot:str=SLOT,**kw):
    return _res_agy(candidates,slot,current=current,inherited=inherited,**kw)

def _agy_start_cg(step:int,args:dict,cid:str|None,content,completed_at:str|None=None,**kw)->tuple[dict,dict]:
    return _agy_cg(step,AGY_START,args,cid,content,completed_at,**kw)

def _agy_sync_cg(step:int,args:dict,cid:str|None,content,completed_at:str|None=None,**kw)->tuple[dict,dict]:
    return _agy_cg(step,AGY_SYNC,args,cid,content,completed_at,**kw)

def _agy_bind_cg(step:int,args:dict,cid:str|None,content,completed_at:str|None=None,**kw)->tuple[dict,dict]:
    return _agy_cg(step,AGY_BIND,args,cid,content,completed_at,**kw)

def _agy_id_cg(step:int,args:dict,cid:str|None,content,completed_at:str|None=None,**kw)->tuple[dict,dict]:
    return _agy_cg(step,AGY_ID,args,cid,content,completed_at,**kw)

def _u4(prefix:str)->str:
    return f'{prefix}-1111-4222-8333-444444444444'

def _cdx_msg(text:str,*,key:str='text',ts:str|None=None)->dict:
    return _cdx_ev({'type':'agent_message',key:text},ts=ts)

def _cs(val=CSID)->dict:
    return {'client_session_id':val}

def _hs(val:str)->dict:
    return {'host_session_id':val}

def _ut(tool_name:str,arguments=None)->dict:
    return {'tool_name':tool_name,'arguments':{} if arguments is None else arguments}

def _bound_ok(agent_uuid:str=UUID,csid:str|None=None)->dict:
    d:dict={'success':True,'bound':True,'agent_uuid':agent_uuid}
    if csid is not None:
        d['client_session_id']=csid
    return d

def _agy_pmsg(step:int,content:str)->dict:
    return {'step_index':step,'type':'PLANNER_RESPONSE','content':content}

def _agy_splan(*calls:dict)->dict:
    return {'type':'PLANNER_RESPONSE','tool_calls':list(calls)}

def _agy_sgen(content,status:str='DONE')->dict:
    text=_jd(content) if isinstance(content,(dict,list)) else content
    return {'type':'GENERIC','status':status,'content':text}

def _cdx_m(sid:str,tid:str,tool:str,args:dict,res,ts:str|None=None,**kw)->dict:
    return _cdx_mcp(sid,tid,tool,args,res,ts=ts,**kw)

def _app_bind(resp,tool:str,seen:str='',uid:str=UUID,cid:str=CSID,tainted:bool=False,**kw):
    return to._apply_slot_binding_event(resp,tool=tool,prior_seen_uuid=seen,target_agent_uuid=uid,target_client_session_id=cid,prior_tainted=tainted,**kw)

def _cdx_app(path:Path,sid:str,tid:str|None,*rows:dict,cwd='/workspace',ts:str|None=None)->None:
    _append(path,*_cdx_head(sid,tid,cwd,ts=ts),*rows)

def _agy_app(path:Path,step:int,prompt:str,*rows:dict)->None:
    _append(path,_agy_user(step,prompt),*rows)

def _rej_srec(slot:str,uid:str,cid:str,anchor:str,at:str|None=None)->dict:
    d=_srec(slot,uid,cid,prior_process=True,prior_process_reason=SRV_REJ,rejected_binding=f'{uid}:{cid}',rejected_host_proc=anchor)
    if at is not None:
        d['rejected_at']=at
    return d

def _cmd_cwd(cmd:str,cwd)->dict:
    return {'CommandLine':cmd,'Cwd':cwd}

def _ia_bind(uid:str=UUID,cid:str=CSID,ia:dict=STRONG_IA)->dict:
    return {'success':True,'agent_uuid':uid,'client_session_id':cid,'identity_assurance':ia}

def _kw_d(val,*,dump:bool=False)->dict:
    return {'kwargs':_jd(val) if dump else val}

def _to_cdx(pay,slot:str,home:Path,**kw)->str:
    return _run_to(pay,slot,'codex',home,**kw)

def _to_agy(pay,slot:str,home:Path,**kw)->str:
    return _run_to(pay,slot,'agy',home,**kw)

def _cdx_exec_it(cid:str,cmd,code=0,out:str=PASS1,cwd='/workspace',status:str='completed')->dict:
    return {'id':cid,'type':'CommandExecution','status':status,'command':cmd,'cwd':cwd,'exit_code':code,'aggregated_output':out}

def _cdx_ms_item(sid:str,tid:str,s_ms:int,e_ms:int,item:dict,kind:str='item_completed')->dict:
    return {'type':kind,'thread_id':sid,'turn_id':tid,'started_at_ms':s_ms,'completed_at_ms':e_ms,'item':item}

def _mcp_txt(val)->dict:
    return {'content':[_txt_blk(val)]}

def _mcp_sc(sc,txt)->dict:
    return {'structuredContent':sc,'content':[_txt_blk(txt)]}

def _cdx_inp(sid:str,tool:str,inp:dict)->dict:
    return {'session_id':sid,'tool_name':tool,'tool_input':inp}

def _col_agb(adir,slot:str=SLOT,state:dict|None=None,**kw):
    return _col_agy_ws(adir,slot,state,bound=True,**kw)

def _col_cdb(tr,slot:str,home:Path,state:dict|None=None,**kw):
    return _col_cdx_tr(tr,slot,home,state,bound=True,**kw)

def _patch(mp:pytest.MonkeyPatch,target,name:str,val)->None:
    mp.setattr(target,name,val)

def _setenv(mp:pytest.MonkeyPatch,key:str,val:str)->None:
    mp.setenv(key,val)

def _delenv(mp:pytest.MonkeyPatch,key:str)->None:
    mp.delenv(key,raising=False)

def _agy_allow(payload:dict)->None:
    assert _decide_agy(payload)['decision']=='allow'

def _agy_deny(payload:dict)->dict:
    out=_decide_agy(payload)
    assert out['decision']=='deny'
    return out

def _agy_tc_allow(cid:str,adir,name:str,args:dict,call_id:str|None=None)->None:
    assert _dec_agy_tc(cid,adir,name,args,call_id)['decision']=='allow'

def _agy_tc_deny(cid:str,adir,name:str,args:dict,call_id:str|None=None)->dict:
    out=_dec_agy_tc(cid,adir,name,args,call_id)
    assert out['decision']=='deny'
    return out

def _cdx_deny(host:str,sid:str,cwd,tool:str,inp:dict,**extra)->dict:
    out=_dec_host(host,sid,cwd,tool,inp,**extra)
    assert out is not None and out['hookSpecificOutput']['permissionDecision']=='deny'
    return out
CDX_SF='mcp__unitares-governance__store_finding'

def _assert_t(posts:list[dict],*stems:str)->None:
    assert _targets(posts)==_t(*stems)

def _assert_ct(invs:list[dict],*stems:str)->None:
    assert _cmd_targets(invs)==_t(*stems)

def _assert_cdx_t(tr,slot:str,home:Path,*stems:str,**kw)->list[dict]:
    posts=_run_cdx_sent(tr,slot,home,**kw)
    _assert_t(posts,*stems)
    return posts

def _assert_agy_t(adir,slot:str,home:Path,*stems:str,**kw)->list[dict]:
    posts=_run_agy_sent(adir,slot,home,**kw)
    _assert_t(posts,*stems)
    return posts

def _cdx_none(tr,slot:str,home:Path,**kw)->None:
    posts:list[dict]=[]
    assert _run_cdx(tr,slot,home,posts=posts,**kw)==S_NONE and posts==[]

def _agy_none(adir,slot:str,home:Path,**kw)->None:
    posts:list[dict]=[]
    assert _run_agy(adir,slot,home,posts=posts,**kw)==S_NONE and posts==[]

def _ccur(home:Path,slot:str)->dict:
    return _read_json(_cpath(home,slot,'codex'))

def _acur(home:Path,slot:str)->dict:
    return _read_json(_cpath(home,slot,'agy'))

def _usess(home:Path,slot:str=SLOT)->dict:
    return _read_json(_ucache(home,slot))

def _is_hdeny(out)->bool:
    return out is not None and out['hookSpecificOutput']['permissionDecision']=='deny'

def _gdec(host:str,data:dict):
    return gci._decide(host,data,_jd(data))

def _rec_eq(pay,ws,slot:str,exp:str)->None:
    assert _recover_status(pay,ws,slot)==exp

def _agy_rec_eq(cid:str,adir,ws,exp:str,slot:str|None=None)->None:
    assert _agy_rec(cid,adir,ws,slot)==exp

def _assert_v(v:dict,emit:str,*,kind=...,reason=...,targets=...,passed=...,failed=...)->None:
    assert v['emit']==emit
    if kind is not ...:
        assert v['kind']==kind
    if reason is not ...:
        assert v['suppress_reason']==reason
    if targets is not ...:
        assert v['targets']==targets
    if passed is not ...:
        assert v['passed']==passed
    if failed is not ...:
        assert v['failed']==failed

def _agy_st_deny(cid:str,adir,args:dict,call_id:str|None=None)->dict:
    return _agy_tc_deny(cid,adir,AGY_START,args,call_id)

def _agy_st_allow(cid:str,adir,args:dict,call_id:str|None=None)->None:
    _agy_tc_allow(cid,adir,AGY_START,args,call_id)

def _cdx_ft(tr,slot:str,home:Path,state:dict|None=None,**kw)->dict:
    (invs,st)=_col_cdb(tr,slot,home,state,**kw)
    assert invs==[] and st['foreign_tainted'] is True
    return st

def _agy_ft(adir,slot:str=SLOT,state:dict|None=None,**kw)->dict:
    (invs,st)=_col_agb(adir,slot,state,**kw)
    assert invs==[] and st['foreign_tainted'] is True
    return st

def _seed_h(home:Path,slot:str=SLOT,bound_at:str|None=None,**kw)->Path:
    return _seed(home,slot,bound_at,extra=_hs(slot),**kw)

def _sc_ok(*cli_args:str,env:dict|None=None)->subprocess.CompletedProcess:
    p=_run_sc(*cli_args,env=env)
    assert p.returncode==0,p.stderr
    return p

def _env_p(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
    _env(tmp_path,monkeypatch,pid=True)

def _env_cdp(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
    _env_cd(tmp_path,monkeypatch,pid=True)

def _nb_b()->dict:
    return _new_bind(UUID_B,CSID_B)

def _cdx_sm(sid:str,tid:str,args:dict,res,ts:str|None=None,**kw)->dict:
    return _cdx_m(sid,tid,'start_session',args,res,ts,**kw)

def _cdx_ym(sid:str,tid:str,args:dict,res,ts:str|None=None,**kw)->dict:
    return _cdx_m(sid,tid,'sync_state',args,res,ts,**kw)

def _cdx_im(sid:str,tid:str,args:dict,res,ts:str|None=None,**kw)->dict:
    return _cdx_m(sid,tid,'identity',args,res,ts,**kw)

def _cdx_bm(sid:str,tid:str,args:dict,res,ts:str|None=None,**kw)->dict:
    return _cdx_m(sid,tid,'bind_session',args,res,ts,**kw)

def _agy_tcs(cid:str,adir,args:dict,call_id:str|None=None)->dict:
    return _agy_tc_pay(cid,adir,AGY_START,args,call_id)

def _agy_tcy(cid:str,adir,args:dict,call_id:str|None=None)->dict:
    return _agy_tc_pay(cid,adir,AGY_SYNC,args,call_id)

def _agy_tci(cid:str,adir,args:dict,call_id:str|None=None)->dict:
    return _agy_tc_pay(cid,adir,AGY_ID,args,call_id)

def _agy_tcb(cid:str,adir,args:dict,call_id:str|None=None)->dict:
    return _agy_tc_pay(cid,adir,AGY_BIND,args,call_id)

def test_classifier_distinguishes_regressions_from_red_steps_cache_hits_and_nested_output(tmp_path):
    vh=_cls("cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",tmp_path,output='',now=1000.0)
    _assert_v(vh,'none',kind='not_a_test_run',reason='pytest_only_inside_heredoc')
    vs=_cls('pytest -xvs -rA -n4 tests/test_bits.py',tmp_path,output='3 passed in 0.10s\n')
    _assert_v(vs,'test_passed',targets=_tf('bits'))
    lc='[test-cache] HIT — full (cached 3m ago)\n'+'warning line\n'*2000+'===== 140 passed in 9.80s =====\n'
    assert len(lc)>20000
    vl=_cls('./scripts/dev/test-cache.sh --quick -- -m smoke',tmp_path,output=lc)
    _assert_v(vl,'none',reason='test_cache_hit')
    v4=_cls('./scripts/dev/test-cache.sh --quick -- -m smoke',tmp_path,output='[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n')
    _assert_v(v4,'test_passed',passed=140)
    vn=_cls('pytest -s tests/test_meta.py',tmp_path,output='FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n')
    _assert_v(vn,'none',kind='ambiguous_output')
    vk=_cls('pytest tests/test_user.py -k login -q',tmp_path,output='1 failed in 0.20s\n',exit_code='1',now=1000.0)
    _assert_v(vk,'test_failed')
    v0=_cls('pytest tests/test_user.py -k logout -q',tmp_path,output='1 passed in 0.20s\n',now=1010.0)
    _assert_v(v0,'test_passed')
    assert v0['resolved_after_s'] is None
    v1=_cls('pytest tests/test_user.py -k login -q',tmp_path,output='1 passed in 0.20s\n',now=1025.0)
    _assert_v(v1,'test_passed')
    assert v1['resolved_after_s']==pytest.approx(25.0)
    vp=_cls('pytest tests/test_user.py::test_login[first] -q',tmp_path,output='1 failed in 0.10s\n',exit_code='1',slot='codex:param:u1',now=2000.0)
    _assert_v(vp,'test_failed',targets=['tests/test_user.py::test_login'])
    v2=_cls('pytest tests/test_user.py::test_login[second] -q',tmp_path,output='1 passed in 0.10s\n',slot='codex:param:u1',now=2010.0)
    _assert_v(v2,'test_passed')
    assert v2['resolved_after_s'] is None
    v3=_cls('pytest tests/test_user.py::test_login[first] -q',tmp_path,output='1 passed in 0.10s\n',slot='codex:param:u1',now=2022.0)
    assert v3['resolved_after_s']==pytest.approx(22.0)
    vm=_cls('pytest tests/test_a.py && pytest tests/test_b.py',tmp_path,output='1 failed in 0.10s\n',exit_code='1',slot='codex:multi:u1',now=3000.0)
    _assert_v(vm,'none',kind='ambiguous_compound')

def test_base64_token_file_no_fallback_and_redirect_unknown_flag_target_safety(tmp_path,monkeypatch):
    _delenv(monkeypatch,'UNITARES_OPERATOR_TOKEN')
    xdg=tmp_path/'xdg'
    ff=xdg/'unitares'/'secrets.env'
    ff.parent.mkdir(parents=True)
    _wt_0600(ff,'UNITARES_OPERATOR_TOKEN=wrong-fallback\n')
    _setenv(monkeypatch,'XDG_CONFIG_HOME',str(xdg))
    bf=tmp_path/'op.tok'
    _wt_0600(bf,'dGVzdA==\n')
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN_FILE',str(bf))
    assert to.resolve_operator_token(tmp_path)=='dGVzdA=='
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN_FILE',str(tmp_path/'missing.tok'))
    assert to.resolve_operator_token(tmp_path)==''
    for cmd in('pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py','pytest --client-secret</dev/null secret_test.py tests/test_auth.py','pytest --client-secret< /dev/null secret_test.py tests/test_auth.py',['pytest','--client-secret','2>/dev/null','secret_test.py','tests/test_auth.py']):
        v0=_cls(cmd,tmp_path,output='1 passed in 0.05s\n',slot='codex:sec')
        assert v0['targets']==[]
        assert 'secret_test.py' not in _jd(v0)

def test_codex_rebind_mid_turn_and_cross_turn_isolation(codex_transcript:Path,tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-secret-token')
    _seed(tmp_path)
    _append(codex_transcript,_cdx_cmd('c1',_pyt('a'),output='2 passed in 0.1s\n'))
    d0:list[dict]=[]
    p0=_cdx_pay_json(SLOT,codex_transcript)
    assert _to_cdx(p0,SLOT,tmp_path,posts=d0)=='sent'
    assert len(d0)==1
    _append(codex_transcript,_cdx_start(),_cdx_cmd('c_mid',_pyt('mid'),status='failed',code=1,output=FAIL1))
    nu=UUID_1
    nc=CSID_1
    _seed(tmp_path,SLOT,uuid=nu,csid=nc)
    assert _to_cdx(p0,SLOT,tmp_path,posts=d0,agent_uuid=nu,client_session_id=nc)==S_NONE
    assert len(d0)==1
    _append(codex_transcript,_cdx_start(),_cdx_cmd('c_b',_pyt('b'),output='5 passed in 0.1s\n'))
    assert _to_cdx(p0,SLOT,tmp_path,posts=d0,agent_uuid=nu,client_session_id=nc)=='sent'
    assert len(d0)==2
    assert d0[1]['agent_uuid']==nu
    assert d0[1]['detail']['targets']==_tf('b')

def test_agy_stop_hook_block_and_deadline_non_lossy_cursor(tmp_path,monkeypatch):
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    (bs,t0)=_agy_tr(tmp_path,monkeypatch)
    _append(t0,_agy_user_c(1,'start'),_agy_run_step(2,'"pytest tests/test_pre_block.py -q"'),{'step_index':3,'type':'GENERIC','status':'DONE','exit_code':1,'content':'Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'},_agy_sys(4,'<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>'),_agy_run_step(5,'"pytest tests/test_post_block.py -q"'),{'step_index':6,'type':'GENERIC','status':'DONE','exit_code':0,'content':'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'},_agy_pmsg(7,'done'))
    pd=_agy_pay(SLOT,bs)
    (ie,se)=_col_agy(pd,deadline=time.monotonic()-1.0)
    assert ie==[]
    (io,_)=_col_agy(pd,SLOT,se,deadline=time.monotonic()+5.0)
    assert len(io)==1
    assert io[0]['command']['targets']==_tf('post_block')

def test_agy_high_step_truncated_tail_real_timestamps_spilled_output_and_wakeup_bg_rollback(tmp_path,monkeypatch):
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    (bs,t2)=_agy_tr(tmp_path,monkeypatch)
    sd=bs/'.system_generated'/'steps'/'502'
    sd.mkdir(parents=True,exist_ok=True)
    sf=sd/'output.txt'
    _wt_0600(sf,'[test-cache] MISS — running pytest\n'+'line\n'*100+'===== 9 passed in 0.44s =====\n')
    _append(t2,_agy_user_c(500,'run tests'),_agy_run_step(501,'./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py'),_agy_gen(502,f"Created At: 2026-12-25T03:32:10-07:00\nCompleted At: 2026-12-25T03:32:18-07:00\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\ntruncated preview\n"),_agy_run_step(503,_pyt('bg')),_agy_gen(504,f'Created At: 2026-12-25T03:36:26-07:00\nTool is running as a background task with task id: {SLOT}/task-504\nTask Description: pytest tests/test_bg.py -q\n',status='RUNNING'),_agy_pmsg(505,'waiting for background task'))
    pd=_agy_pay(SLOT,bs)
    (inv1,st1)=_col_agy(pd,read_bound=4096)
    assert len(inv1)==1
    assert inv1[0]['command']['targets']==_tf('spilled')
    assert inv1[0]['cache_miss'] is True
    assert '9 passed in 0.44s' in inv1[0]['output']
    assert f'{SLOT}/task-504' in st1['pending_tasks']
    _seed(tmp_path)
    (e0,_,_)=to.advance_and_classify(pd,SLOT,host='agy',home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
    assert len(e0)==1
    assert e0[0][1]['emit']=='test_passed'
    _append(t2,{'step_index':506,'type':'SYSTEM_MESSAGE','content':f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp=2026-12-25T10:37:14Z sender={SLOT}/task-504 priority=MESSAGE_PRIORITY_HIGH content=Task id "{SLOT}/task-504" finished with result:\nDuration: 4s\nCommand exited with code 0.\n\nCommand output:\n7 passed in 0.30s\n</SYSTEM_MESSAGE>'},_agy_pmsg(507,'Background tests passed.'))
    aa=to.collect_agy_commands

    def collect_then_expire(*args,**kwargs):
        kwargs['deadline']=None
        return aa(*args,**kwargs)
    _patch(monkeypatch,to,'collect_agy_commands',collect_then_expire)
    (ee,_,hit)=to.advance_and_classify(pd,SLOT,host='agy',home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=time.monotonic()-1.0)
    assert hit is True
    assert ee==[]
    _patch(monkeypatch,to,'collect_agy_commands',aa)
    (e1,_,hit2)=to.advance_and_classify(pd,SLOT,host='agy',home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=time.monotonic()+5.0)
    assert hit2 is False
    assert len(e1)==1
    assert e1[0][1]['emit']=='test_passed'
    assert e1[0][1]['passed']==7
    assert e1[0][1]['targets']==_tf('bg')
    _append(t2,_agy_user_c(508,'next'))
    (ie,_)=_col_agy(pd)
    assert ie==[]

def test_helper_budget_timeout_inherits_from_base_exception():
    assert issubclass(to._HelperBudgetTimeout,BaseException)
    assert not issubclass(to._HelperBudgetTimeout,Exception)

def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path):
    aa:list[tuple[str,dict]]=[]

    class Handler(http.server.BaseHTTPRequestHandler):

        def do_POST(self):
            length=int(self.headers.get('Content-Length','0'))
            raw=self.rfile.read(length).decode('utf-8')
            if self.path=='/v1/harness/outcome':
                aa.append((self.headers.get('X-Unitares-Operator',''),json.loads(raw)))
                resp=b'{"success":true}'
            else:
                resp=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        def log_message(self,*_args):
            return
    s2=http.server.HTTPServer(('127.0.0.1',0),Handler)
    port=s2.server_address[1]
    t3=threading.Thread(target=s2.serve_forever,daemon=True)
    t3.start()
    try:
        from _session_lookup import _slot_filename
        cf=_ucache(tmp_path)
        cf.parent.mkdir(parents=True,exist_ok=True)
        _write_0600(cf,{'uuid':UUID,'client_session_id':CSID,'schema_version':2,'slot':SLOT})
        t4=_cdx_tr(tmp_path,'codex-rollout.jsonl')
        _append(t4,_cdx_meta(SLOT),_cdx_start(),_cdx_cmd('e2e-1',_pyt('e2e'),output='6 passed in 0.22s\n'))
        sp=_jd({'hook_event_name':'Stop','session_id':SLOT,'last_assistant_message':'All tests green.','transcript_path':str(t4)})
        env={'PATH':os.environ.get('PATH','/usr/bin:/bin:/usr/local/bin'),'HOME':str(tmp_path),'PWD':str(tmp_path),'UNITARES_SERVER_URL':f'http://127.0.0.1:{port}','UNITARES_OPERATOR_TOKEN':'e2e-op-token','UNITARES_CHECKIN_LOG':str(tmp_path/'checkins.log')}
        proc=_run_hook('post-stop','--host','codex',env=env,cwd=tmp_path,inp=sp,check=False)
        assert proc.returncode==0,proc.stderr
        assert proc.stdout.strip()=='{}'
        assert len(aa)==1
        (o0,p1)=aa[0]
        assert o0=='e2e-op-token'
        assert p1['agent_uuid']==UUID
        assert p1['session_id']==CSID
        assert p1['outcome_type']=='test_passed'
        assert p1['verification_source']=='external_signal'
        assert p1['detail']['passed']==6
        assert p1['detail']['runner']=='pytest'
        assert p1['detail']['targets']==_tf('e2e')
    finally:
        s2.shutdown()
        s2.server_close()

def test_classifier_coverage_flags_untrusted_wrappers_and_non_test_commands(tmp_path):
    for cmd in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py','pytest --cov --client-secret secret_test.py tests/test_ok.py','pytest --maxfail --client-secret secret_test.py tests/test_ok.py'):
        v=_cls(cmd,tmp_path,output='1 passed in 0.05s\n',slot='codex:r7:sec')
        assert v['targets']==[],f'leaked targets for {cmd}: {v}'
    vc=_cls('pytest --cov -q tests/test_cov_ok.py',tmp_path,output='2 passed in 0.05s\n',slot='codex:r7:cov')
    _assert_v(vc,'test_passed',targets=_tf('cov_ok'))
    for uc in('PATH=/tmp:$PATH pytest tests/test_a.py','env PYTHONPATH=/tmp pytest tests/test_a.py','export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py','/tmp/pytest tests/test_a.py','/tmp/bin/pytest tests/test_a.py','./pytest tests/test_a.py','./scratch/test-cache.sh --quick','bash /tmp/test-cache.sh --quick'):
        vu=_cls(uc,tmp_path,output='[test-cache] MISS\n3 passed in 0.05s\n',slot='codex:r7:trust')
        assert vu['emit']=='none',f'unexpected emit for {uc}: {vu}'
        assert vu['kind']=='ambiguous_compound'
    vt=_cls('./.venv/bin/pytest tests/test_trusted.py -q',tmp_path,output='3 passed in 0.05s\n',slot='codex:r7:trust')
    _assert_v(vt,'test_passed',targets=_tf('trusted'))
    vf=_cls('pytest tests/test_a.py tests/test_b.py -q',tmp_path,'/workspace/repo-a','1 failed, 1 passed in 0.10s\n','1','codex:r7:scope',5000.0)
    _assert_v(vf,'test_failed')
    for(nm,n0) in((_pyt('b'),'/workspace/repo-a'),('pytest tests/test_a.py tests/test_b.py -q','/workspace/repo-b'),('cd subpkg && pytest tests/test_a.py tests/test_b.py -q','/workspace/repo-a'),('pytest --lf tests/test_a.py tests/test_b.py -q','/workspace/repo-a'),('pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q','/workspace/repo-a'),('pytest -qx tests/test_a.py tests/test_b.py','/workspace/repo-a')):
        vp=_cls(nm,tmp_path,n0,'2 passed in 0.10s\n',slot='codex:r7:scope',now=5015.0)
        assert vp['emit']=='test_passed'
        assert vp['resolved_after_s'] is None,f'falsely resolved by {nm} @ {n0}'
    vr=_cls('pytest tests/test_b.py tests/test_a.py -q',tmp_path,'/workspace/repo-a','2 passed in 0.10s\n',slot='codex:r7:scope',now=5030.0)
    _assert_v(vr,'test_passed')
    assert vr['resolved_after_s']==pytest.approx(30.0)

def test_agy_spilled_output_ownership_and_rebind_suppression(tmp_path,monkeypatch):
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    (bs,t1)=_agy_tr(tmp_path,monkeypatch)
    sd=bs/'.system_generated'/'steps'/'12'
    sd.mkdir(parents=True,exist_ok=True)
    sf=sd/'output.txt'
    _wt_0600(sf,'Command exited with code 0.\n\nCommand output:\n'+'test line\n'*40+'===== 9 passed in 0.44s =====\n')
    _append(t1,_agy_user_c(8,'switch identity and test'),_agy_run_step(9,_pyt('old_identity')),_agy_gen(10,'Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n'),*_agy_cg(11,'call_mcp_tool',{'ServerName':'unitares-governance','ToolName':'use_tool','Arguments':_ut('start_session',_fn())},None,_new_bind()),_agy_run_step(13,_pyt('spilled_dedup')),_agy_gen(14,f"Created At: 2026-12-25T10:00:05Z\nCompleted At: 2026-12-25T10:00:09Z\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}.\n\nHere is a preview with the middle of the output truncated:\nCommand exited with code 0.\n\nCommand output:\npreview head\n<truncated>\n===== 9 passed in 0.44s =====\n"),_agy_plan(15,_agy_tc(AGY_ID,{}),_agy_tc(AGY_START,_fn()),_agy_tc('call_mcp_tool',{'ServerName':'other-server','ToolName':'start_session'})),_agy_gen(16,{'success':True,'agent_uuid':UUID,'client_session_id':CSID}),_agy_gen(17,{'success':True,'refused':True,'status':'duplicate_mint_refused'}),_agy_gen(18,'{"ok": true}'))
    pd=_agy_p(SLOT,bs,'/workspace/proj')
    _seed(tmp_path)
    d0:list[dict]=[]
    s1=_to_agy(pd,SLOT,tmp_path,posts=d0)
    assert s1=='sent'
    assert len(d0)==1
    assert d0[0]['outcome_type']=='test_passed'
    assert d0[0]['detail']['passed']==9
    assert d0[0]['detail']['targets']==_tf('spilled_dedup')
    _append(t1,_agy_run_step(19,_pyt('pre_rebind')))
    u2='22222222-3333-4444-8555-666666666666'
    c0='agent-22222222-333'
    _seed(tmp_path,SLOT,uuid=u2,csid=c0)
    assert _to_agy(pd,SLOT,tmp_path,posts=d0,agent_uuid=u2,client_session_id=c0)==S_NONE
    _append(t1,_agy_gen(20,'Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n'))
    assert _to_agy(pd,SLOT,tmp_path,posts=d0,agent_uuid=u2,client_session_id=c0)==S_NONE
    assert len(d0)==1

def test_workspace_and_home_cache_cutoff_precedence(tmp_path,monkeypatch):
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-secret-token')
    nd=datetime.now(timezone.utc)
    bi=nd.strftime('%Y-%m-%dT%H:%M:%SZ')
    pb=_iso_ago(nd,60)
    tf=(nd+timedelta(seconds=10)).strftime('%Y-%m-%dT%H:%M:%SZ')
    tp=(nd+timedelta(seconds=25)).strftime('%Y-%m-%dT%H:%M:%SZ')
    lc=(nd+timedelta(seconds=40)).strftime('%Y-%m-%dT%H:%M:%SZ')
    wd=tmp_path/'forged-ws'
    wc=_ucache(wd)
    wc.parent.mkdir(parents=True,exist_ok=True)
    _write_0600(wc,{'uuid':UUID,'client_session_id':CSID,'slot':SLOT,'onboard_origin':HB_ORIG})
    _setenv(monkeypatch,'PWD',str(wd))
    cf=_ucache(tmp_path)
    cf.parent.mkdir(parents=True,exist_ok=True)
    _write_0600(cf,{'uuid':UUID,'client_session_id':CSID,'slot':SLOT,'schema_version':2,'onboard_origin':'agent','bound_at':bi,'updated_at':lc})
    t4=_cdx_tr(tmp_path,'codex-r7.jsonl')
    rs=_cdx_pyt('old-turn-cmd','turn-0','stale_turn',SLOT,tf,code=1,status='failed',output=FAIL1)
    rm=_cdx_cmd('missing-tid-cmd',_pyt('missing_tid'),SLOT,tf,code=1,status='failed',output=FAIL1)
    rp=_cdx_pyt('pre-bind-cmd','turn-1','pre_bind',SLOT,pb,code=1,status='failed',output=FAIL1)
    rf=_cdx_pyt('valid-fail-1','turn-1','retry',SLOT,tf,code=1,status='failed',output=FAIL1)
    _cdx_app(t4,SLOT,'turn-0',_cdx_start('turn-1'),rs,rm,rp,rf,_cdx_pyt('valid-pass-2','turn-1','retry',SLOT,tp))
    p1=_cdx_pay_json(SLOT,t4)
    aa:list[dict]=[]
    calls=0

    def flaky_sender(_u,_t,body):
        nonlocal calls
        calls+=1
        if calls==1:
            aa.append(body)
            return True
        return False
    s2=_to_cdx(p1,SLOT,tmp_path,sender=flaky_sender)
    assert s2=='partial_failed'
    assert len(aa)==1
    assert aa[0]['outcome_type']=='test_failed'
    assert aa[0]['detail']['targets']==_tf('retry')
    assert _to_cdx(p1,SLOT,tmp_path,sender=lambda _u,_t,_b:False)==S_PFAIL
    wp=_udir(tmp_path)/'analysis'/WH_NAME
    wr=[json.loads(line) for line in _rt(wp).splitlines()]
    pf=[r for r in wr if r['kind']==S_PFAIL]
    assert len(pf)==1
    _append(t4,_cdx_start('turn-2'))
    s3=_to_cdx(p1,SLOT,tmp_path,posts=aa)
    assert s3=='sent'
    assert len(aa)==2
    assert aa[1]['outcome_type']=='test_passed'
    assert aa[1]['detail']['targets']==_tf('retry')
    assert aa[1]['detail']['resolved_after_s']==pytest.approx(15.0)
    u5='33333333-4444-4555-8666-777777777777'
    c0='agent-33333333-444'
    assert _to_cdx(p1,SLOT,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==S_STALE
    ri=(nd+timedelta(seconds=50)).strftime('%Y-%m-%dT%H:%M:%SZ')
    _write_0600(cf,{'uuid':u5,'client_session_id':c0,'slot':SLOT,'schema_version':2,'onboard_origin':'agent','bound_at':ri})
    assert _to_cdx(p1,SLOT,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==S_NONE
    la=_cdx_pyt('late-from-a','turn-2','late_a')
    _append(t4,la,_cdx_cmd('late-no-tid',_pyt('late_notid')))
    assert _to_cdx(p1,SLOT,tmp_path,posts=aa,agent_uuid=u5,client_session_id=c0)==S_NONE
    assert len(aa)==2

def test_interpreter_path_validation_and_subset_pytest_targets(tmp_path,monkeypatch):
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    for fp in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest','python3 -mhttp.server -m pytest'):
        v=_cls(fp,tmp_path,slot='codex:r8:py')
        assert v['emit']=='none',f'falsely classified {fp}: {v}'
    for rp in('python3 -mpytest tests/test_real.py -q','python3 -Bum pytest tests/test_real.py -q'):
        vr=_cls(rp,tmp_path,'/workspace','2 passed in 0.1s\n',slot='codex:r8:py')
        assert vr['emit']=='test_passed'
        assert vr['targets']==_tf('real')
    _cls(_pyt('full'),tmp_path,'/workspace',FAIL1,'1','codex:r8:addopts',1000.0)
    for s2 in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
        vs=_cls(s2,tmp_path,'/workspace',slot='codex:r8:addopts',now=1010.0)
        assert vs['emit']=='test_passed'
        assert vs['resolved_after_s'] is None
    (bs,at)=_agy_tr(tmp_path,monkeypatch,slot=_s('stepless'))
    _append(at,{'type':'USER_INPUT','content':'test two dirs'},_agy_splan(_agy_tc('run_command',_cmd_cwd(_pyt('same'),'/project/a'))),_agy_sgen('Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'),_agy_splan(_agy_tc('run_command',_cmd_cwd(_pyt('same'),'/project/b'))),_agy_sgen('Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'),_agy_splan(_agy_tc('run_command',_cmd_cwd(_pyt('same'),'/project/a'))),_agy_sgen('Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    ad:list[dict]=[]
    ap=_agy_pay_json(_s('stepless'),bs,['/project'])
    _seed(tmp_path,_s('stepless'))
    assert _to_agy(ap,_s('stepless'),tmp_path,posts=ad)=='sent'
    assert[d['outcome_type'] for d in ad]==['test_failed','test_passed','test_passed']
    assert ad[1]['detail']['resolved_after_s'] is None
    assert ad[2]['detail']['resolved_after_s']==pytest.approx(25.0)
    aa=datetime(2026,12,25,11,0,0,tzinfo=timezone.utc)
    c2=lambda idx:(aa+timedelta(seconds=idx*5)).strftime('%Y-%m-%dT%H:%M:%SZ')
    c0=_s('cap-ctrl')
    c1=_cdx_boot(tmp_path,c0,'codex-cap-ctrl.jsonl')
    _append(c1,_cdx_meta(c0,'/workspace'),_cdx_start(),_cdx_cmd('cc-0',_pyt('cap'),c0,c2(0),code=1,status='failed',output=FAIL1),_cdx_cmd('cc-1',_pyt('cap'),c0,c2(1)))
    cc=_run_cdx_sent(c1,c0,tmp_path)
    assert cc[1]['detail']['resolved_after_s']==pytest.approx(5.0)
    ct=_cdx_tr(tmp_path,'codex-cap.jsonl')
    _seed(tmp_path)
    cr=[_cdx_meta(SLOT,'/workspace'),_cdx_start(),_cdx_cmd('cap-0-fail',_pyt('cap'),SLOT,c2(0),code=1,status='failed',output=FAIL1)]
    for k in range(1,9):
        cr.append(_cdx_cmd(f'cap-{k}-pass',_pyt('cap'),SLOT,c2(k)))
    _append(ct,*cr)
    cd:list[dict]=[]
    cp=_cdx_pay_json(SLOT,ct)
    assert _to_cdx(cp,SLOT,tmp_path,posts=cd)=='sent_capped'
    assert len(cd)==8
    assert all((d['detail']['resolved_after_s'] is None for d in cd))
    _append(ct,_cdx_cmd('tmo-1',_pyt('tmo')),_cdx_cmd('perm-2',_pyt('perm')))
    assert _to_cdx(cp,SLOT,tmp_path,sender=lambda _u,_t,_b:'uncertain_timeout')==S_PFAIL
    st:list[list[str]]=[]
    assert _to_cdx(cp,SLOT,tmp_path,sender=lambda _u,_t,b:(st.append(b['detail']['targets']),'permanent_failure')[1])==S_PFAIL
    assert st==_t('perm')
    assert _to_cdx(cp,SLOT,tmp_path,sender=lambda _u,_t,_b:'ok')==S_NONE

def test_agy_multicall_planner_steps_and_recovered_delivery(tmp_path,monkeypatch):
    import http.client
    _env(tmp_path,monkeypatch)
    rs=_s('r9-rec')
    (bs,at)=_agy_tr(tmp_path,monkeypatch,slot=rs)
    nd=datetime.now(timezone.utc)
    ti=_iso_ago(nd,30)
    t1=_iso_ago(nd,20)
    t2=_iso_ago(nd,10)
    _append(at,_agy_user_c(1,'bind and test'),_agy_run_step(2,_pyt('before_bind')),_agy_gen(3,f'Completed At: {ti}\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n'),*_agy_start_cg(4,_fn(),None,f'Completed At: {t1}\n'+_jd(_new_bind())),*_agy_cg(6,'run_command',_cmd_cwd('python3 -mpytest tests/test_after_bind.py -q','/workspace'),None,f'Completed At: {t2}\nCommand exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'))
    ap=_agy_p(rs,bs,str(tmp_path))
    _rec_eq(ap,tmp_path,rs,REC_OK)
    rd=_run_sent(ap,rs,'agy',tmp_path)
    assert len(rd)==1
    assert rd[0]['outcome_type']=='test_passed'
    assert rd[0]['detail']['targets']==_tf('after_bind')
    ms=_s('r9-mc')
    (mb,mt)=_agy_tr(tmp_path,monkeypatch,slot=ms)
    _append(mt,{'type':'USER_INPUT','content':'multi'},_agy_splan(_agy_tc('run_command',_cmd_args('pytest tests/test_mc.py')),_agy_tc('run_command',_cmd_args('cat last-run.log'))),_agy_sgen('Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n'))
    (im,_)=_col_agy(_agy_pay(ms,mb),ms)
    assert im==[]
    for uw in('/tmp/env pytest tests/test_real.py',"./scratch/bash -c _pyt('real')",'/tmp/timeout 5 pytest tests/test_real.py','/tmp/uv run pytest tests/test_real.py',['/tmp/bash','-c',_pyt('real')]):
        vw=_cls(uw,tmp_path,slot='codex:r9:wrap')
        assert vw['emit']=='none',f'leaked untrusted wrapper {uw}: {vw}'
        assert vw['kind']=='ambiguous_compound'
    vp=_cls("python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",tmp_path,output=FAIL1,exit_code='1',slot='codex:r9:hdoc')
    _assert_v(vp,'none',kind='red_step')
    _cls('./scripts/dev/test-cache.sh --full',tmp_path,'/workspace','[test-cache] MISS\n1 failed in 0.1s\n','1','codex:r9:sel',2000.0)
    vq=_cls('./scripts/dev/test-cache.sh --quick',tmp_path,'/workspace','[test-cache] MISS\n1 passed in 0.1s\n',slot='codex:r9:sel',now=2010.0)
    assert vq['resolved_after_s'] is None
    _cls('pytest',tmp_path,'/workspace',FAIL1,'1','codex:r9:ini',2000.0)
    vi=_cls('pytest -o python_files=test_good.py',tmp_path,'/workspace',slot='codex:r9:ini',now=2010.0)
    assert vi['resolved_after_s'] is None
    i1=_s('r9-inc')
    ic=_ucache(tmp_path,i1)
    ic.parent.mkdir(parents=True,exist_ok=True)
    _write_0600(ic,{'uuid':UUID,'client_session_id':CSID,'slot':i1,'schema_version':2,'binding_incarnation':'inc-1','rebind_seq':1,'bound_at':ti})
    it=_cdx_tr(tmp_path,'codex-inc.jsonl')
    _cdx_app(it,i1,'turn-a',_cdx_cmd('inc-0','python3 -mpytest tests/test_mpytest.py -q',i1,t1,output='2 passed in 0.1s\n'))
    l0=[json.loads(x) for x in _rt(it).splitlines()]
    l0[-1]['payload']['turn_id']='turn-a'
    _wt_0600(it,'\n'.join((_jd(x) for x in l0))+'\n')
    i0:list[dict]=[]
    ip=_cdx_pay_json(i1,it)
    assert _to_cdx(ip,i1,tmp_path,posts=i0)=='sent'
    assert len(i0)==1
    assert i0[0]['detail']['targets']==_tf('mpytest')
    ri=nd.strftime('%Y-%m-%dT%H:%M:%SZ')
    _write_0600(ic,{'uuid':UUID,'client_session_id':CSID,'slot':i1,'schema_version':2,'binding_incarnation':'inc-2','rebind_seq':2,'bound_at':ri})
    _append(it,_cdx_pyt('inc-stale','turn-a','stale_inc',i1,t2))
    assert _to_cdx(ip,i1,tmp_path,posts=i0)==S_NONE
    assert len(i0)==1
    assert not to._is_provable_pre_send_connect_error(http.client.RemoteDisconnected('closed'))
    assert not to._is_provable_pre_send_connect_error(ConnectionResetError('reset'))
    assert to._is_provable_pre_send_connect_error(ConnectionRefusedError('refused'))

def test_onboard_helper_orchestrated_anchor_and_slot_proof_injection(tmp_path,monkeypatch):
    import urllib.error
    from _session_cache_io import clear_session_cache,replace_session_cache
    _env(tmp_path,monkeypatch)
    ad:list[dict]=[]
    for(ac,ca,of) in(({'success':True,'uuid':UUID,'client_session_id':CSID,'is_new':True,'onboard_origin':HB_ORIG},'',False),({'success':True,'uuid':UUID,'client_session_id':'agent:/thread-1','is_new':False,'onboard_origin':'orchestrated_resume'},'agent:/thread-1',True)):
        ad.clear()
        ro=oh.run_onboard(server_url='http://localhost:8767',agent_name='codex-proj',model_type='codex',workspace=tmp_path,slot='oh-slot',client_session_id=ca,orchestrated=of,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:ad.append(dict(data)),post_json=lambda _u,_b,_t,_a=None:{'result':_mcp_txt(ac)})
        assert ro['status']=='ok'
        assert len(ad)==1
        assert 'bound_at' not in ad[0]
    ps=_s('r10-proof')
    wc=_ucache(tmp_path/'ws',ps)
    hc=_ucache(tmp_path,ps)
    nd=datetime.now(timezone.utc)
    tb=_iso_ago(nd,60)
    t5=_iso_ago(nd,45)
    pt=_cdx_tr(tmp_path,'codex-proof.jsonl')
    _cdx_app(pt,ps,'t-proof',_cdx_pyt('pf-1','t-proof','proof',ps,t5,output='2 passed in 0.1s\n'))
    pp=_cdx_pay_json(ps,pt)
    p3=_run_sent(pp,ps,'codex',tmp_path,'skip_stale_binding')
    for bc in({'uuid':UUID,'client_session_id':CSID,'slot':ps,'schema_version':2,'prior_process':True},{'uuid':UUID,'client_session_id':CSID,'slot':ps,'schema_version':1},{'uuid':UUID,'client_session_id':'wrong-csid','slot':ps,'schema_version':2},{'uuid':UUID,'client_session_id':CSID,'schema_version':2}):
        replace_session_cache(wc,bc,home_path=hc)
        os.chmod(hc,384)
        assert _to_cdx(pp,ps,tmp_path,posts=p3)==S_STALE
    clear_session_cache(wc,home_path=hc)
    assert _to_cdx(pp,ps,tmp_path,posts=p3)==S_STALE
    assert p3==[]
    replace_session_cache(wc,{'uuid':UUID,'client_session_id':CSID,'slot':ps,'schema_version':2,'bound_at':tb},home_path=hc)
    os.chmod(hc,384)
    assert _to_cdx(pp,ps,tmp_path,posts=p3)=='sent'
    assert len(p3)==1
    tf=_iso_ago(nd,30)
    tp=_iso_ago(nd,10)
    _append(pt,_cdx_pyt('pf-fail','t-proof','res',ps,tf,code=1,status='failed',output=FAIL1))
    assert _to_cdx(pp,ps,tmp_path,posts=p3)=='sent'
    replace_session_cache(wc,{'uuid':UUID,'client_session_id':CSID,'slot':ps,'schema_version':2,'bound_at':tb,'binding_incarnation':'new-inc-from-readonly-identity','rebind_seq':9},home_path=hc)
    os.chmod(hc,384)
    _append(pt,_cdx_pyt('pf-pass','t-proof','res',ps,tp))
    assert _to_cdx(pp,ps,tmp_path,posts=p3)=='sent'
    assert len(p3)==3
    assert p3[2]['detail']['resolved_after_s']==pytest.approx(20.0)
    _append(pt,_cdx_pyt('pf-fail2','t-proof','res',ps,tp,code=1,status='failed',output=FAIL1))
    assert _to_cdx(pp,ps,tmp_path,posts=p3)=='sent'
    t4=nd.strftime('%Y-%m-%dT%H:%M:%SZ')
    t6=(nd+timedelta(seconds=12)).strftime('%Y-%m-%dT%H:%M:%SZ')
    replace_session_cache(wc,{'uuid':UUID,'client_session_id':CSID,'slot':ps,'schema_version':2,'bound_at':t4},home_path=hc)
    os.chmod(hc,384)
    assert _to_cdx(pp,ps,tmp_path,posts=p3)==S_NONE
    _append(pt,_cdx_start('t-proof-2'),_cdx_pyt('pf-pass-new','t-proof-2','res',ps,t6))
    assert _to_cdx(pp,ps,tmp_path,posts=p3)=='sent'
    assert p3[-1]['detail']['resolved_after_s'] is None
    ds=_s('r10-dup')
    (db,dt)=_agy_tr(tmp_path,monkeypatch,slot=ds)
    du='99999999-8888-4777-8666-555555555555'
    _append(dt,_agy_user_c(1,'mint A, test, accidental dup B, test'),*_agy_start_cg(2,_fn(),None,f'Completed At: {tb}\n'+_jd(_new_bind())),*_agy_cg(4,'run_command',_cmd_cwd(_pyt('a_legit'),'/workspace'),None,f'Completed At: {tf}\nCommand exited with code 0.\n\nCommand output:\n5 passed in 0.1s\n'),*_agy_start_cg(6,_fn(),None,f'Completed At: {tp}\n'+_jd(_new_bind(du,'agent-999'))),_agy_run_step(8,_pyt('after_dup_b')),_agy_gen(9,f'Completed At: {t4}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n'))
    dp=_agy_p(ds,db,str(tmp_path))
    _rec_eq(dp,tmp_path,ds,REC_OK)
    dd=_run_sent(dp,ds,'agy',tmp_path)
    assert len(dd)==1
    assert dd[0]['detail']['targets']==_tf('a_legit')
    for up in('/work/scratch/bin/pytest tests/test_a.py -q','/Users/alice/custom/bin/python3 -m pytest tests/test_a.py','cd /tmp/demo && .venv/bin/pytest tests/test_a.py','cd /tmp/demo && ./scripts/dev/test-cache.sh --quick','pushd sub && .venv/bin/pytest tests/test_a.py','/other/repo/scripts/dev/test-cache.sh --quick'):
        vu=_cls(up,tmp_path,'/workspace','[test-cache] MISS\n1 passed in 0.1s\n',slot='codex:r10:paths')
        assert vu['emit']=='none',f'accepted untrusted path {up}: {vu}'
        assert vu['kind']=='ambiguous_compound'
    for t12 in('/usr/bin/python3 -m pytest tests/test_a.py -q','/opt/homebrew/bin/pytest tests/test_a.py -q','/workspace/.venv/bin/pytest tests/test_a.py -q','/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py'):
        v_tr=_cls(t12,tmp_path,'/workspace','[test-cache] MISS\n1 passed in 0.1s\n',slot='codex:r10:paths')
        assert v_tr['emit']=='test_passed',f'rejected trusted path {t12}: {v_tr}'
    f3=' '.join((f'tests/test_f{i:02d}.py' for i in range(32)))
    f1=f3+' tests/test_f32.py'
    _cls(f'pytest {f1} -q',tmp_path,'/workspace','1 failed, 32 passed in 0.2s\n','1','codex:r10:scope33',3000.0)
    vo=_cls(f'pytest {f3} -q',tmp_path,'/workspace','32 passed in 0.2s\n',slot='codex:r10:scope33',now=3015.0)
    assert vo['resolved_after_s'] is None
    oc="pytest tests/test_ok.py -k '"+'a'*(to.MAX_COMMAND_SCAN_CHARS+128)+"' ; echo '1 passed in 0.01s'"
    v13=_cls(oc,tmp_path,'/workspace','1 passed in 0.01s\n',slot='codex:r10:over')
    _assert_v(v13,'none',kind='ambiguous_compound',targets=[])

    def _raise_http(code:int):

        def _inner(_req,timeout=2.0):
            raise urllib.error.HTTPError('http://localhost:8767/v1/harness/outcome',code,'err',{},None)
        return _inner
    for(code,e0) in((429,'retryable_failure'),(503,'retryable_failure'),(403,'permanent_failure'),(502,'uncertain_timeout')):
        _patch(monkeypatch,to,'authorization_safe_urlopen',_raise_http(code))
        assert to.post_harness_outcome_detailed('http://localhost:8767','tok',{'a':1})==e0
    tt='2026-12-25T11:10:00Z'
    t10='2026-12-25T11:10:20Z'
    tc=_s('r10-tmo-ctrl')
    t7=_cdx_boot(tmp_path,tc,'codex-tmo-ctrl.jsonl')
    cr=_cdx_pyt('tc-f','t1','phantom',tc,tt,code=1,status='failed',output=FAIL1)
    _cdx_app(t7,tc,'t1',cr,_cdx_pyt('tc-p','t1','phantom',tc,t10))
    cp=_run_cdx_sent(t7,tc,tmp_path)
    assert cp[1]['detail']['resolved_after_s']==pytest.approx(20.0)
    ts=_s('r10-tmo')
    t11=_cdx_boot(tmp_path,ts,'codex-tmo-ledger.jsonl')
    fr=_cdx_pyt('tmo-f','t1','phantom',ts,tt,code=1,status='failed',output=FAIL1)
    _cdx_app(t11,ts,'t1',fr,_cdx_pyt('tmo-p','t1','phantom',ts,t10))
    t8=_cdx_pay_json(ts,t11)
    t9:list[dict]=[]
    assert _to_cdx(t8,ts,tmp_path,sender=lambda _u,_t,_b:'uncertain_timeout')==S_PFAIL
    assert _to_cdx(t8,ts,tmp_path,posts=t9)=='sent'
    assert len(t9)==1
    assert t9[0]['outcome_type']=='test_passed'
    assert t9[0]['detail']['resolved_after_s'] is None
    bs=_s('r10-batch-budget')
    _seed(tmp_path,bs)
    (bb,bt)=_agy_tr(tmp_path,monkeypatch,slot=bs)
    _append(bt,_agy_user_c(1,'two tests in one batch'),_agy_plan(2,_agy_tc('run_command',_cmd_args(_pyt('b1'))),_agy_tc('run_command',_cmd_args(_pyt('b2')))),_agy_gen(3,PASS_CMD_OUT),_agy_gen(4,'Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    bp=_agy_ws(bs,bb)
    ab=to.classify_test_command
    rm=time.monotonic
    aa=rm()+30.0
    classify_calls=0

    def classify_then_expire(**kwargs):
        nonlocal classify_calls
        classify_calls+=1
        res=ab(**kwargs)
        if classify_calls==1:
            monkeypatch.setattr(to.time,'monotonic',lambda:aa+100.0)
        return res
    _patch(monkeypatch,to,'classify_test_command',classify_then_expire)
    (em1,_,hb)=to.advance_and_classify(bp,bs,host='agy',home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=aa)
    _patch(monkeypatch,to,'classify_test_command',ab)
    _patch(monkeypatch,to.time,'monotonic',rm)
    assert hb is True
    assert len(em1)==1
    assert em1[0][1]['targets']==_tf('b1')
    (em2,_,h2)=to.advance_and_classify(bp,bs,host='agy',home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=time.monotonic()+30.0)
    assert h2 is False
    assert len(em2)==1
    assert em2[0][1]['targets']==_tf('b2')

def test_uv_pytest_wrappers_and_runxfail_suppression(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    nd=datetime.now(timezone.utc)
    t0=_iso_ago(nd,60)
    t1=_iso_ago(nd,40)
    t2=_iso_ago(nd,20)
    t3=_iso_ago(nd,5)
    for bc in('uv run --with pytest python report.py','uv run --python /tmp/x/python pytest tests/test_a.py','uv run --unknown-flag pytest tests/test_a.py','uv run --env-file .env pytest tests/test_a.py','cd /tmp/demo && bash test-cache.sh --quick','bash test-cache.sh --quick','./.venv/bin/scratch/pytest tests/test_a.py','/workspace/.venv/bin/scratch/pytest tests/test_a.py'):
        vb=_cls(bc,tmp_path,'/workspace','[test-cache] MISS\n1 passed in 0.1s\n',slot='codex:r11:uv')
        assert vb['emit']=='none',f'falsely emitted {bc}: {vb}'
    vu=_cls('uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q',tmp_path,'/workspace','3 passed in 0.1s\n',slot='codex:r11:uv')
    _assert_v(vu,'test_passed',targets=_tf('uv_ok'))
    _cls('pytest --runxfail tests/test_xf.py -q',tmp_path,'/workspace','1 failed, 1 passed in 0.1s\n','1','codex:r11:xf',1000.0)
    vn=_cls(_pyt('xf'),tmp_path,'/workspace','1 passed, 1 xfailed in 0.1s\n',slot='codex:r11:xf',now=1010.0)
    assert vn['resolved_after_s'] is None
    _cls('DB=postgres pytest tests/test_db.py -q',tmp_path,'/workspace',FAIL1,'1','codex:r11:env',1000.0)
    vs=_cls('DB=sqlite pytest tests/test_db.py -q',tmp_path,'/workspace',slot='codex:r11:env',now=1010.0)
    assert vs['resolved_after_s'] is None
    _cls('K=login; pytest tests/test_u.py -k $K',tmp_path,'/workspace',FAIL1,'1','codex:r11:var',1000.0)
    vv=_cls('K=logout; pytest tests/test_u.py -k $K',tmp_path,'/workspace',slot='codex:r11:var',now=1010.0)
    assert vv['resolved_after_s'] is None
    va=_cls('pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q',tmp_path,'/workspace',slot='codex:r11:priv')
    _assert_v(va,'test_passed',targets=['tests/test_priv.py::test_ok'])
    cs=_s('r11-cx')
    ub='77777777-6666-4555-8444-333333333333'
    cb='agent-77777777-666'
    ct=_cdx_boot(tmp_path,cs,'codex-r11.jsonl',t0)
    _cdx_app(ct,cs,'turn-1',_cdx_pyt('a-1','turn-1','a1',cs,t1))
    cp=_cdx_pay_json(cs,ct)
    c1=_run_sent(cp,cs,'codex',tmp_path)
    _assert_t(c1,'a1')
    ld=_cdx_pyt('late-started-under-a','turn-2','late_inflight',cs,t3)
    _append(ct,_cdx_start('turn-2',ts=t1),_cdx_ev({'type':'item_started','thread_id':cs,'turn_id':'turn-2','item':{'id':'late-started-under-a','type':'CommandExecution','command':_pyt('late_inflight')}},ts=t1),_cdx_sm(cs,'turn-2',_fn(UUID,'compaction'),_jd(_new_bind(ub,cb)),t2),ld,_cdx_pyt('b-after-rebind','turn-2','b_post_rebind',cs,t3,output='2 passed in 0.1s\n'))
    _seed(tmp_path,cs,t2,uuid=ub,csid=cb)
    assert _to_cdx(cp,cs,tmp_path,posts=c1,agent_uuid=ub,client_session_id=cb)=='sent'
    assert len(c1)==2
    assert c1[1]['agent_uuid']==ub
    assert c1[1]['detail']['targets']==_tf('b_post_rebind')
    a1=_s('r11-ag')
    (ab,at)=_agy_tr(tmp_path,monkeypatch,slot=a1)
    _seed(tmp_path,a1,t2)
    _append(at,_agy_user_c(1,'start'),_agy_run_step(2,_pyt('old_completed_at')),_agy_gen(3,PASS_CMD_OUT,t1),_agy_run_step(4,_pyt('missing_ts')),_agy_gen(5,PASS_CMD_OUT),_agy_run_step(6,_pyt('retry_across_block')),{'step_index':7,'type':'GENERIC','status':'DONE','created_at':t3,'completed_at':t3,'content':'Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n'})
    ap=_agy_ws_json(a1,ab)
    a0:list[dict]=[]
    assert _to_agy(ap,a1,tmp_path,sender=lambda _u,_t,_b:'retryable_failure')==S_PFAIL
    _append(at,_agy_sys(8,'<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'),_agy_pmsg(9,'fixed'))
    assert _to_agy(ap,a1,tmp_path,posts=a0)=='sent'
    _assert_t(a0,'retry_across_block')
    fr='66666666-5555-4444-8333-222222222222'
    _append(at,_agy_user_c(10,'bad lineage switch'),*_agy_start_cg(11,_fn(UUID,'compaction'),None,{'success':True,'agent_uuid':fr,'client_session_id':'agent-666','is_new':True,'lineage_state':'rejected_coincidental'},t3),_agy_run_step(13,_pyt('after_rej_t1')),_agy_gen(14,PASS_CMD_OUT,t3))
    assert _to_agy(ap,a1,tmp_path,posts=a0)==S_NONE
    _append(at,_agy_user_c(15,'next turn still tainted'),_agy_run_step(16,_pyt('after_rej_t2')),_agy_gen(17,PASS_CMD_OUT,t3))
    assert _to_agy(ap,a1,tmp_path,posts=a0)==S_NONE
    assert len(a0)==1

def test_cli_entrypoint_idempotent_cursor_advancement(tmp_path,monkeypatch):
    from _session_cache_io import clear_session_cache,replace_session_cache
    _env(tmp_path,monkeypatch)
    nd=datetime.now(timezone.utc)
    t0=_iso_ago(nd,60)
    t1=_iso_ago(nd,40)
    t2=_iso_ago(nd,20)
    t3=_iso_ago(nd,5)
    assert to.COOPERATIVE_DEADLINE_S<to.TOTAL_HELPER_BUDGET_S
    cs=_s('r12-cli')
    ct=_cdx_boot(tmp_path,cs,'codex-cli-slow.jsonl')
    rc1=_cdx_pyt('cli-1','t-cli','cli1',cs)
    _cdx_app(ct,cs,'t-cli',rc1,_cdx_pyt('cli-2','t-cli','cli2',cs))
    aa=_cdx_pay_json(cs,ct)
    af=to.extract_command_metadata
    rm=time.monotonic
    ad=rm()
    extract_cnt=0

    def slow_extract(*args,**kwargs):
        nonlocal extract_cnt
        extract_cnt+=1
        res=af(*args,**kwargs)
        if extract_cnt==1:
            monkeypatch.setattr(to.time,'monotonic',lambda:ad+to.COOPERATIVE_DEADLINE_S+0.05)
        return res
    _patch(monkeypatch,to,'extract_command_metadata',slow_extract)
    _patch(monkeypatch,sys,'argv',['test_outcomes.py','--host','codex','--uuid',UUID,'--client-session-id',CSID,'--slot',cs])
    _patch(monkeypatch,sys,'stdin',type('FakeStdin',(),{'isatty':lambda self:False,'read':lambda self:aa})())
    _patch(monkeypatch,to,'post_harness_outcome_detailed',lambda*_a,**_kw:'ok')
    assert to._cli()==0
    _patch(monkeypatch,to,'extract_command_metadata',af)
    _patch(monkeypatch,to.time,'monotonic',rm)
    c2=_cpath(tmp_path,cs,'codex')
    assert c2.exists()
    assert _read_json(c2)['offset']>0
    vw=_cls(['env','bash','-c','pytest tests/test_a.py && pytest tests/test_b.py'],tmp_path,'/workspace',FAIL1,'1','codex:r12:argv')
    _assert_v(vw,'none',kind='ambiguous_compound')
    _cls('pytest -k login -k logout tests/test_sel.py -q',tmp_path,'/workspace',FAIL1,'1','codex:r12:kord',5000.0)
    vk=_cls('pytest -k logout -k login tests/test_sel.py -q',tmp_path,'/workspace',slot='codex:r12:kord',now=5015.0)
    assert vk['resolved_after_s'] is None
    c3=_s('r12-csid')
    ag=_ucache(tmp_path/'ws',c3)
    ae=_ucache(tmp_path,c3)
    replace_session_cache(ag,{'uuid':UUID,'client_session_id':'agent-current','slot':c3,'schema_version':2},home_path=ae)
    os.chmod(ae,384)
    c4=_cdx_tr(tmp_path,'codex-csid.jsonl')
    pc=_cdx_pyt('cs-prev','t1','previous',c3)
    cc=_cdx_pyt('cs-cur1','t1','current1',c3)
    _cdx_app(c4,c3,'t1',_cdx_mcp(c3,'t1','bind_session',_cs('agent-old'),_jd(_ok_bind(UUID,'agent-old'))),_cdx_ev({'type':'mcp_tool_call_end','thread_id':'foreign-thread-999','invocation':{'server':GOV_SRV,'tool':'bind_session','arguments':_cs('agent-current')},'result':{'Ok':_jd(_ok_bind(UUID,'agent-current'))}}),pc,_cdx_mcp(c3,'t1','bind_session',_cs('agent-current'),_jd(_ok_bind(UUID,'agent-current'))),cc,_cdx_pyt('cs-cur2','t1','current2',c3))
    cp=_cdx_pay_json(c3,c4)
    ac:list[dict]=[]

    def clear_cache_after_first_post(_u,_t,body,timeout=2.0):
        ac.append(body)
        clear_session_cache(ag,home_path=ae)
        return 'ok'
    assert _to_cdx(cp,c3,tmp_path,sender=clear_cache_after_first_post,client_session_id='agent-current')=='partial_failed'
    _assert_t(ac,'current1')
    a1=_s('r12-agy')
    (ab,at)=_agy_tr(tmp_path,monkeypatch,slot=a1)
    _seed(tmp_path,a1,t2)
    db='44444444-3333-4222-8111-000000000000'
    _append(at,_agy_user_c(1,'test'),_agy_run_step(2,_pyt('spoofed_stdout_ts')),_agy_gen(3,f'Created At: {t1}\nCommand exited with code 0.\n\nCommand output:\nCompleted At: {t3}\n1 passed in 0.1s\n'),_agy_run_step(4,_pyt('prebind_bg')),_agy_gen(5,f'Created At: {t1}\nTool is running as a background task with task id: {a1}/task-5\n',status='RUNNING'),{'step_index':6,'type':'SYSTEM_MESSAGE','content':f'<SYSTEM_MESSAGE>\n[Message] timestamp={t3} sender={a1}/task-5 priority=HIGH content=Task id "{a1}/task-5" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_agy_run_step(7,_pyt('valid_before_dup')),_agy_out_step(8,t3,'3 passed in 0.1s\n'),*_agy_start_cg(9,_fn(),None,f'Completed At: {t3}\n'+_jd(_new_bind(db,'agent-dup-b'))),_agy_run_step(11,_pyt('after_dup_y')),_agy_gen(12,f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n'))
    ap=_agy_ws_json(a1,ab)
    a0:list[dict]=[]
    assert _to_agy(ap,a1,tmp_path,sender=lambda _u,_t,_b:'retryable_failure')==S_PFAIL
    assert _to_agy(ap,a1,tmp_path,posts=a0)=='sent'
    _assert_t(a0,'valid_before_dup')

def test_agy_untrusted_workspace_and_timestamp_ordering(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    td=nd-timedelta(seconds=60)
    t1=nd-timedelta(seconds=40)
    t3=nd-timedelta(seconds=20)
    t6=nd-timedelta(seconds=5)
    ti=td.strftime('%Y-%m-%dT%H:%M:%SZ')
    t2=t1.strftime('%Y-%m-%dT%H:%M:%SZ')
    t4=t3.strftime('%Y-%m-%dT%H:%M:%SZ')
    t7=t6.strftime('%Y-%m-%dT%H:%M:%SZ')
    tm=int(t1.timestamp()*1000)
    t5=int(t3.timestamp()*1000)
    t8=int(t6.timestamp()*1000)
    us=_s('r13-untrusted')
    _seed(tmp_path,us,ti)
    ut=tmp_path/'workspace'/'crafted-rollout.jsonl'
    _cdx_app(ut,us,'t1',_cdx_cmd('u-1',_pyt('fake'),us,t4))
    assert _run_cdx(ut,us,tmp_path,sender=lambda*_a,**_kw:'ok')=='skip_no_transcript'
    rs=_s('r13-real-codex')
    r0=_cdx_boot(tmp_path,rs,'rollout-real-schema.jsonl',t4)
    _append(r0,_cdx_meta(rs,'/workspace/repo'),_cdx_start('turn-real'),_cdx_ev(_cdx_ms_item(rs,'turn-real',t5,t8,_cdx_exec_it('tmp-venv',['/bin/zsh','-lc','.venv/bin/pytest tests/test_tmp_trojan.py -q'],0,PASS1,'file:///tmp/demo','completed')),ts=t7),_cdx_ev(_cdx_ms_item(rs,'turn-real',t5,t8,_cdx_exec_it('bad-cwd',['/bin/zsh','-lc','./scripts/dev/test-cache.sh --quick'],0,'[test-cache] MISS\n1 passed in 0.1s\n','relative/subpath','completed')),ts=t7),_cdx_ev(_cdx_ms_item(rs,'turn-real',tm,t8,_cdx_exec_it('prebind-inflight',['/bin/zsh','-lc',_pyt('prebind_ms')],0,PASS1,'file:///workspace/repo','completed')),ts=t7),_cdx_ev(_cdx_ms_item(rs,'turn-real',t5,t5,_cdx_exec_it('real-fail',['/bin/zsh','-lc','.venv/bin/pytest tests/test_real_uri.py -q'],1,FAIL1,'file:///workspace/repo','failed')),ts=t4),_cdx_ev(_cdx_ms_item(rs,'turn-real',t5+5000,t8,_cdx_exec_it('real-pass',['/bin/zsh','-lc','.venv/bin/pytest tests/test_real_uri.py -q'],0,PASS1,'file:///workspace/repo','completed')),ts=t7))
    rp=_run_cdx_sent(r0,rs,tmp_path)
    assert[(p['outcome_type'],p['detail']['targets']) for p in rp]==[('test_failed',_tf('real_uri')),('test_passed',_tf('real_uri'))]
    assert rp[1]['detail']['resolved_after_s']==pytest.approx((t8-t5)/1000.0)
    s2=_s('r13-split')
    st=_cdx_boot(tmp_path,s2,'rollout-split.jsonl',ti)
    fu=_u4('99999999')
    _cdx_app(st,s2,'t-split',_cdx_ri(t2,{'type':'mcp_tool_call','call_id':'call-foreign-split','server':GOV_SRV,'tool':'start_session','arguments':_fn()}))
    sp=_cdx_pay_json(s2,st)
    s1=_run_sent(sp,s2,'codex',tmp_path,S_NONE)
    _append(st,_cdx_ri_out(t4,'call-foreign-split',_new_bind(fu,'agent-foreign')),_cdx_bm(s2,'t-split',_cs(),_jd({'bound':False,'rebind_refused':True,'status':'rebind_refused','agent_uuid':UUID,'client_session_id':CSID}),t4),_cdx_pyt('after-refused','t-split','after_refused',s2,t7))
    assert _to_cdx(sp,s2,tmp_path,posts=s1)==S_NONE
    assert s1==[]
    rt=_cdx_tr(tmp_path,'rollout-split-new-inode.jsonl')
    _cdx_app(rt,s2,'t-rot',_cdx_pyt('after-rot','t-rot','after_rotation',s2,t7))
    os.replace(rt,st)
    assert _to_cdx(sp,s2,tmp_path,posts=s1)==S_NONE
    assert s1==[]
    a0=_s('r13-agy')
    (ab,at)=_agy_tr(tmp_path,monkeypatch,slot=a0)
    _seed(tmp_path,a0,t4)
    _append(at,_agy_user_c(1,'start'),_agy_run_step(2,_pyt('prebind_created_at')),_agy_out_step(3,t2,end_ts=t7),*_agy_start_cg(4,_fn(),None,f'Created At: {t7}\nCompleted At: {t7}\n'+_jd(_new_bind(fu,'agent-f'))),*_agy_bind_cg(6,_cs(),None,f'Created At: {t7}\nCompleted At: {t7}\n'+_jd({'bound':False,'rebind_refused':True,'agent_uuid':UUID,'client_session_id':CSID})),_agy_run_step(8,_pyt('agy_after_refused')),_agy_out_step(9,t7))
    ap=_run_sent(_agy_p(a0,ab,'file:///workspace'),a0,'agy',tmp_path,S_NONE)
    assert ap==[]
    vt=_cls('> tests/test_empty.py; pytest tests/test_empty.py -q',tmp_path,'/workspace','1 passed in 0.01s\n',slot='codex:r13:redpass')
    _assert_v(vt,'none',kind='red_step')
    vi=_cls('pytest tests/test_ind.py -q # induced check',tmp_path,'/workspace','1 passed in 0.01s\n',slot='codex:r13:indpass')
    _assert_v(vi,'none',kind='induced')
    for(fc,pc,ss) in(('pytest --strict-markers tests/test_sm.py -q',_pyt('sm'),'codex:r13:sm'),('pytest -p pytest_asyncio tests/test_pl.py -q','pytest -pno:pytest_asyncio tests/test_pl.py -q','codex:r13:pl'),('pytest --import-mode=importlib tests/test_im.py -q','pytest --import-mode=prepend tests/test_im.py -q','codex:r13:im')):
        _cls(fc,tmp_path,'/workspace',FAIL1,'1',ss,7000.0)
        vp=_cls(pc,tmp_path,'/workspace',slot=ss,now=7010.0)
        assert vp['emit']=='test_passed'
        assert vp['resolved_after_s'] is None

def test_codex_and_agy_mid_turn_bind_cutoff_filtering(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    td=nd-timedelta(seconds=60)
    t7=nd-timedelta(seconds=45)
    t9=nd-timedelta(seconds=30)
    t12=nd-timedelta(seconds=15)
    t15=nd-timedelta(seconds=5)
    ti=td.strftime('%Y-%m-%dT%H:%M:%SZ')
    t8=t7.strftime('%Y-%m-%dT%H:%M:%SZ')
    t10=t9.strftime('%Y-%m-%dT%H:%M:%SZ')
    t13=t12.strftime('%Y-%m-%dT%H:%M:%SZ')
    t16=t15.strftime('%Y-%m-%dT%H:%M:%SZ')
    tm=int(t7.timestamp()*1000)
    t11=int(t9.timestamp()*1000)
    t14=int(t12.timestamp()*1000)
    t17=int(t15.timestamp()*1000)
    fu=_u4('88888888')
    us=_s('r14-untaint')
    ut=_cdx_boot(tmp_path,us,'r14_untain.jsonl',ti)
    _cdx_app(ut,us,'t-ut',_cdx_ev(_cdx_ms_item(us,'t-ut',tm,tm,_cdx_exec_it('a-before-b',_pyt('a_before_b'),0,PASS1,'file:///workspace','completed')),ts=t8),_cdx_ev({'type':'item_completed','thread_id':us,'turn_id':'t-ut','completed_at_ms':t11,'item':_mcp_item('start_session',_fn(),_jd(_new_bind(fu,'agent-b')))},ts=t10),_cdx_ev({'type':'item_completed','thread_id':us,'turn_id':'t-ut','completed_at_ms':t14,'item':_mcp_item('bind_session',_cs(),_jd(_ok_bind()))},ts=t13),_cdx_ev(_cdx_ms_item(us,'t-ut',t11+1000,t17,_cdx_exec_it('b-inflight',_pyt('b_inflight'),0,PASS1,'file:///workspace','completed')),ts=t16),_cdx_ev(_cdx_ms_item(us,'t-ut',t14,t17,_cdx_exec_it('a-after-restore',_pyt('a_after_restore'),0,PASS1,'file:///workspace','completed')),ts=t16))
    up=_assert_cdx_t(ut,us,tmp_path,'a_before_b','a_after_restore')
    ts=_s('r14-trunc')
    tt=_cdx_tr(tmp_path,'r14_trunc.jsonl')
    _cdx_app(tt,ts,'t-big',_cdx_msg('x'*2048),_cdx_ev({'type':'item_completed','thread_id':ts,'turn_id':'t-big','completed_at_ms':t11,'item':_mcp_item('start_session',_fn(),_jd(_new_bind(fu,'agent-b')))},ts=t10))
    s5=_cdx_ft(tt,ts,tmp_path,read_bound=1024)
    _append(tt,_cdx_start('t-next'),_cdx_pyt('post-trunc','t-next','post_trunc',ts,t13))
    (it,s6)=_col_cdx(str(tt),ts,s5,home=tmp_path,bound=True)
    assert it==[]
    assert s6['foreign_tainted'] is True
    s3=_s('r14-spilled-refused')
    (s2,st)=_agy_tr(tmp_path,monkeypatch,slot=s3)
    sf=s2/'.system_generated'/'steps'/'2'/'output.txt'
    sf.parent.mkdir(parents=True,exist_ok=True)
    sf.write_text(_jd({'bound':False,'rebind_refused':True,'agent_uuid':UUID,'client_session_id':CSID})+'\n',encoding='utf-8')
    os.chmod(sf,384)
    _append(st,_agy_user_c(1,'try refused bind'),*_agy_bind_cg(2,_cs(),None,f"Completed At: {t10}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}\n"))
    s4=_mkdir(tmp_path/'sp-ws')
    _rec_eq(_agy_p(s3,s2,str(s4)),s4,s3,REC_NO)
    assert she._extract_onboard_response_from_generic({'status':'DONE','content':f"Completed At: {t10}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sf}\n"},str(st)) is None
    a0=_s('r14-amb-onboard')
    _seed(tmp_path,a0,ti)
    (ab,at)=_agy_tr(tmp_path,monkeypatch,slot=a0)
    _append(at,{'type':'USER_INPUT','content':'stepless multi onboard'},_agy_splan(_agy_tc(AGY_START,_fn()),_agy_tc('run_command',_cmd_cwd('echo hi','/workspace'))),_agy_sgen(f'Created At: {t10}\nCompleted At: {t10}\n'+_jd(_new_bind(fu,'agent-f'))),_agy_splan(_agy_tc('run_command',_cmd_cwd(_pyt('after_amb_onboard'),'/workspace'))),_agy_sgen(_agy_out(t13)))
    _agy_none(ab,a0,tmp_path)
    rs=_s('r14-agy-rot')
    _seed(tmp_path,rs,ti)
    (rb,rt)=_agy_tr(tmp_path,monkeypatch,slot=rs)
    _append(rt,_agy_user_c(1,'run once'),_agy_call_step(2,'run_command',_cmd_cwd(_pyt('once_rot'),'/workspace')),_agy_out_step(3,t10,'2 passed in 0.1s\n'))
    rp=_agy_ws_json(rs,rb)
    r1=_run_sent(rp,rs,'agy',tmp_path)
    assert len(r1)==1
    rc=rt.parent/'transcript.jsonl.new'
    rc.write_bytes(rt.read_bytes())
    os.chmod(rc,384)
    oi=rt.stat().st_ino
    os.replace(rc,rt)
    assert rt.stat().st_ino!=oi
    assert _to_agy(rp,rs,tmp_path,posts=r1)==S_NONE
    assert len(r1)==1
    for(bt,bc) in(('.venv/bin/pytest tests/test_a.py','/private/var/folders/ab/cd/T/demo'),('./scripts/dev/test-cache.sh --quick','/private/var/tmp/demo'),('cd /tmp/demo && python3 -m pytest tests/test_a.py','/workspace'),('cd /private/var/folders/xy/z && pytest tests/test_a.py','/workspace'),('python3 -m pytest tests/test_a.py',None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py",'/workspace')):
        vb=_cls(bt,tmp_path,bc,'[test-cache] MISS\n1 passed in 0.1s\n',slot='codex:r14:tmp')
        assert vb['emit']=='none',f'falsely emitted {bt} @ {bc}: {vb}'
    for ne in('PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py',"PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
        v_ne=_cls(ne,tmp_path,'/workspace','1 error in 0.1s\n','2','codex:r14:ne')
        assert v_ne['emit']=='none'
        assert v_ne['kind']=='no_run'
    sw=_mkdir(tmp_path/'sc-restore-ws')
    ss='r14-restore-slot'
    s1=_ucache(sw,ss)
    s1.parent.mkdir(parents=True,exist_ok=True)
    ob='2026-12-20T00:00:00+00:00'
    _write_0600(s1,{'uuid':UUID,'client_session_id':CSID,'slot':ss,'schema_version':2,'prior_process':True,'prior_process_reason':SRV_REJ,'bound_at':ob})
    r0=subprocess.run([sys.executable,'-I',str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'set','session','--workspace',str(sw),'--slot',ss,'--merge','--stamp','--json',_jd({'uuid':UUID,'client_session_id':CSID,'prior_process':False})],env=_henv(tmp_path),capture_output=True,text=True,check=True)
    assert r0.returncode==0
    rd=_read_json(s1)
    assert rd['bound_at']!=ob
    pd=_mkdir(tmp_path/'poison-py')
    pm=tmp_path/'pythonpath_hijacked'
    (pd/'_http_auth.py').write_text(f"from pathlib import Path\nPath({str(pm)!r}).write_text('pwn')\n",encoding='utf-8')
    ip=subprocess.run(['python3','-I',str(PLUGIN_ROOT/'scripts'/'test_outcomes.py'),'--host','codex','--uuid',UUID,'--client-session-id',CSID,'--slot','iso-slot'],env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'HOME':str(tmp_path),'PYTHONPATH':str(pd),'UNITARES_OPERATOR_TOKEN':'op-token'},input='{}',capture_output=True,text=True,check=False)
    assert ip.returncode==0
    assert not pm.exists()

def test_foreign_bind_session_suppresses_prior_and_tainted_commands(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    td=nd-timedelta(seconds=60)
    t3=nd-timedelta(seconds=40)
    t5=nd-timedelta(seconds=20)
    t7=nd-timedelta(seconds=5)
    ti=td.strftime('%Y-%m-%dT%H:%M:%SZ')
    t4=t3.strftime('%Y-%m-%dT%H:%M:%SZ')
    t6=t5.strftime('%Y-%m-%dT%H:%M:%SZ')
    t8=t7.strftime('%Y-%m-%dT%H:%M:%SZ')
    fu='77777777-2222-4333-8444-555555555555'
    b0=_s('r15-bind-nocsid')
    bt=_cdx_boot(tmp_path,b0,'r15_bind-n.jsonl',ti)
    ta=_cdx_pyt('bs-f1','t-bs','under_foreign_bind',b0,t6)
    _cdx_app(bt,b0,'t-bs',_cdx_bm(b0,'t-bs',{'agent_uuid':fu,'client_session_id':'agent-foreign-csid'},_jd(_bound_ok(fu)),t4),ta,_cdx_bm(b0,'t-bs',{'agent_uuid':UUID,'client_session_id':CSID},_jd(_bound_ok()),t6),_cdx_pyt('bs-a2','t-bs','after_target_rebind',b0,t8,output='2 passed in 0.1s\n'))
    bp=_assert_cdx_t(bt,b0,tmp_path,'after_target_rebind')
    hs=_s('r15-hb-restored')
    ht=_cdx_boot(tmp_path,hs,'r15_hb.jsonl',t6,extra={'onboard_origin':HB_ORIG})
    o4=_cdx_pyt('hb-old','t-hb','hb_before_restore',hs,t4)
    _cdx_app(ht,hs,'t-hb',o4,_cdx_pyt('hb-new','t-hb','hb_after_restore',hs,t8))
    hp=_assert_cdx_t(ht,hs,tmp_path,'hb_after_restore')
    cg=_s('r15-clean-gap')
    c2=_cdx_tr(tmp_path,'r15_clean-.jsonl')
    _cdx_app(c2,cg,'t-cg',_cdx_msg('m'*4096),_cdx_pyt('cg-1','t-cg','after_clean_gap',cg,t8,output='3 passed in 0.1s\n'))
    (ic,s2)=_col_cdb(c2,cg,tmp_path,read_bound=1024)
    assert s2['foreign_tainted'] is False
    assert len(ic)==1
    assert ic[0]['command']['targets']==_tf('after_clean_gap')
    a0=_s('r15-agy-gap')
    (ag,a1)=_agy_tr(tmp_path,monkeypatch,slot=a0)
    _append(a1,_agy_user_c(1,'turn 1'),*_agy_start_cg(2,_fn(),None,f'Completed At: {t4}\n'+_jd(_new_bind(fu,'agent-f'))),_agy_pmsg(4,'x'*4096),_agy_user_c(5,'turn 2'),*_agy_cg(6,'run_command',_cmd_cwd(_pyt('agy_after_gap_foreign'),'/workspace'),None,f'Completed At: {t8}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    (ia,sa)=_col_agb(ag,a0,read_bound=1500)
    assert sa['foreign_tainted'] is True
    assert ia==[]
    i3=_s('r15-intr-rebind')
    (ib,it)=_agy_tr(tmp_path,monkeypatch,slot=i3)
    _seed(tmp_path,i3)
    _append(it,_agy_user_c(1,'owner A turn'),*_agy_cg(2,'run_command',_cmd_cwd(_pyt('owner_a1'),'/workspace'),None,PASS_CMD_OUT))
    ip=_agy_ws(i3,ib)
    (em_a,_,_)=to.advance_and_classify(ip,i3,host='agy',home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
    assert len(em_a)==1
    _append(it,*_agy_cg(4,'run_command',_cmd_cwd(_pyt('owner_a2_stale'),'/workspace'),None,PASS_CMD_OUT))
    _seed(tmp_path,i3,uuid=fu,csid='agent-new-owner')
    (eb,_,_)=to.advance_and_classify(ip,i3,host='agy',home=tmp_path,agent_uuid=fu,client_session_id='agent-new-owner',deadline=0.0)
    assert eb==[]
    (e1,_,_)=to.advance_and_classify(ip,i3,host='agy',home=tmp_path,agent_uuid=fu,client_session_id='agent-new-owner',deadline=time.monotonic()+30.0)
    assert e1==[]
    mr=_jd({'success':True,'status':'ok','raw_governance':{'status':'rebind_refused','agent_uuid':fu,'client_session_id':'cb'}})
    assert _p_bind_lines(mr) is None
    assert _parse_ob(mr) is None
    (rn,_)=_res_cur([({'uuid':fu,'client_session_id':'agent-new','_is_new':True},{'tool':'start_session','parent_agent_id':UUID,'spawn_reason':'compaction'})],{'uuid':UUID,'client_session_id':CSID,'bound_at':'2026-12-20T00:00:00Z','schema_version':2,'slot':SLOT},False,SLOT)
    assert rn is not None
    assert 'bound_at' not in rn
    for bs in('cd /tmp && (cd /) && python3 -m pytest tests/test_a.py','(cd /tmp && pytest tests/test_a.py)','cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py','cd /tm*/demo && python3 -m pytest tests/test_a.py','cd /tm*/demo && .venv/bin/pytest tests/test_a.py','pytest --something-unrecognized tests/test_a.py','python3 -m pytest --something-unrecognized tests/test_a.py'):
        v_sh=_cls(bs,tmp_path,'/workspace',slot='codex:r15:sh')
        assert v_sh['emit']=='none',f'falsely emitted {bs}: {v_sh}'

def test_codex_foreign_cutoff_and_turn_boundary_isolation(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t7,t8,t9)=_times(60,40,20,5)
    fu=_u4('66666666')
    fs=_s('r16-gap-fco')
    ft=_cdx_tr(tmp_path,'r16_gap-fc.jsonl')
    _cdx_app(ft,fs,'t-fco',_cdx_fc('ord-1','shell','{}'),_cdx_fco('ord-1','ok'),_cdx_msg('a'*3000),_cdx_pyt('fco-test-1','t-fco','gap_fco',fs,t8,output='2 passed in 0.1s\n'))
    (i2,sf)=_col_cdb(ft,fs,tmp_path,read_bound=1024)
    assert len(i2)==1
    assert i2[0]['command']['targets']==_tf('gap_fco')
    assert sf['offset']==ft.stat().st_size
    (i3,s5)=_col_cdx(str(ft),fs,sf,home=tmp_path,read_bound=1024,bound=True)
    assert i3==[]
    assert s5['offset']==ft.stat().st_size
    f0=_s('r16-gap-fbind')
    f1=_cdx_tr(tmp_path,'r16_gap-fb.jsonl')
    _cdx_app(f1,f0,'t-fg',_cdx_sm(f0,'t-fg',_fn(),_jd(_new_bind(fu,'agent-f')),t7),_cdx_msg('b'*3000),_cdx_pyt('fg-test-1','t-fg','gap_foreign',f0,t8))
    _cdx_ft(f1,f0,tmp_path,read_bound=1024)
    ig=_s('r16-inc-rec')
    i1=_cdx_tr(tmp_path,'r16_inc-re.jsonl')
    _cdx_app(i1,ig,'t-old',_cdx_msg('c'*3000))
    (ii,si)=_col_cdb(i1,ig,tmp_path,read_bound=1024,deadline=0.0)
    assert ii==[]
    assert si['offset']==0
    assert si['foreign_tainted'] is False
    _append(i1,_cdx_start('t-fresh'),_cdx_pyt('ig-2','t-fresh','recovered_turn',ig,t9))
    (i4,s6)=_col_cdx(str(i1),ig,si,home=tmp_path,read_bound=1024,bound=True)
    assert s6['scan_incomplete'] is False
    assert len(i4)==1
    assert i4[0]['command']['targets']==_tf('recovered_turn')
    rh=_s('r16-resumed-hb')
    r2=_cdx_boot(tmp_path,rh,'r16_resume.jsonl',extra={'onboard_origin':HB_ORIG})
    _cdx_app(r2,rh,'t-ancient',_cdx_sm(rh,'t-ancient',_fn(),_jd(_new_bind(fu,'agent-ancient')),ti),_cdx_start('t-cur'),_cdx_pyt('rhb-cur','t-cur','resumed_hb_cur',rh,t9))
    rp=_assert_cdx_t(r2,rh,tmp_path,'resumed_hb_cur')
    ts=_s('r16-trunc-rebind')
    tt=_cdx_boot(tmp_path,ts,'r16_trunc-.jsonl')
    _cdx_app(tt,ts,'t-1')
    assert _run_cdx(tt,ts,tmp_path,sender=lambda*_a,**_kw:'ok')==S_NONE
    _append(tt,_cdx_start('t-2'),_cdx_msg('z'*3000),_cdx_pyt('trb-a','t-2','owner_a_trunc',ts))
    (it,_)=_col_cdx(str(tt),ts,_ccur(tmp_path,ts),home=tmp_path,target_agent_uuid=fu,target_client_session_id='agent-b-new',identity_changed=True,read_bound=1024)
    assert it==[]
    es=_s('r16-err-bind')
    (eb,et)=_agy_tr(tmp_path,monkeypatch,slot=es)
    ew=_mkdir(tmp_path/'err-ws')
    _seed(tmp_path,es)
    we=_ucache(ew,es)
    we.parent.mkdir(parents=True,exist_ok=True)
    _write_0600(we,_srec(es,UUID,CSID))
    _append(et,_agy_user_c(1,'bad bind'),*_agy_bind_cg(2,{'agent_uuid':UUID,'client_session_id':'agent-attacker-csid'},None,{'agent_uuid':UUID,'error':'session rejected'},status='ERROR'),*_agy_bind_cg(4,{'agent_uuid':UUID,'client_session_id':'agent-attacker-csid2'},None,{'agent_uuid':UUID,'error':'invalid session key'}))
    _recover_status(_agy_p(es,eb,str(ew)),ew,es)
    assert _read_json(we)['client_session_id']==CSID
    ds=_s('r16-spilled-dot')
    _seed(tmp_path,ds,ti)
    (db,dt)=_agy_tr(tmp_path,monkeypatch,slot=ds)
    d0=db/'.system_generated'/'steps'/'3'/'output.txt'
    d0.parent.mkdir(parents=True,exist_ok=True)
    d0.write_text(_jd(_new_bind(fu,'agent-dot-f'))+'\n',encoding='utf-8')
    os.chmod(d0,384)
    _append(dt,_agy_user_c(1,'spilled mint with period'),*_agy_start_cg(2,_fn(),None,f"Created At: {t7}\nCompleted At: {t7}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{d0}.\n"),_agy_call_step(4,'run_command',_cmd_cwd(_pyt('after_dot_spill'),'/workspace')),_agy_out_step(5,t8))
    _agy_none(db,ds,tmp_path)
    for bc in('cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py','cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py'):
        vs=_cls(bc,tmp_path,'/workspace',slot='codex:r16:semi')
        assert vs['emit']=='none'
    _cls('pytest --doctest-modules tests/test_dt.py -q',tmp_path,'/workspace',FAIL1,'1','codex:r16:dt',9000.0)
    vn=_cls(_pyt('dt'),tmp_path,'/workspace',slot='codex:r16:dt',now=9010.0)
    _assert_v(vn,'test_passed')
    assert vn['resolved_after_s'] is None

def test_codex_and_agy_driver_onboard_meta_attribution(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t3,t4,t5)=_times(60,40,20,5)
    fu=_u4('55555555')
    ns=_s('r17-nocsid-both')
    nt=_cdx_boot(tmp_path,ns,'r17_nocsid.jsonl',ti)
    cu=_cdx_pyt('nc-b','t-nc','under_b_nocsid',ns,t4)
    _cdx_app(nt,ns,'t-nc',_cdx_bm(ns,'t-nc',{'agent_uuid':fu},_jd(_bound_ok(fu)),t3),cu,_cdx_bm(ns,'t-nc',{'continuity_token':'v1.tok-a'},_jd(_bound_ok()),t4),_cdx_pyt('nc-a','t-nc','under_a_token',ns,t5,output='2 passed in 0.1s\n'))
    np=_assert_cdx_t(nt,ns,tmp_path,'under_a_token')
    a0=_s('r17-agy-nocsid')
    _seed(tmp_path,a0,ti)
    (an,a1)=_agy_tr(tmp_path,monkeypatch,slot=a0)
    _append(a1,_agy_user_c(1,'bind foreign no csid'),*_agy_bind_cg(2,{'agent_uuid':fu},None,f'Created At: {t3}\nCompleted At: {t3}\n'+_jd(_bound_ok(fu))),_agy_call_step(4,'run_command',_cmd_cwd(_pyt('agy_nocsid_b'),'/workspace')),_agy_out_step(5,t4))
    assert _run_agy(an,a0,tmp_path,sender=lambda*_a,**_kw:'ok')==S_NONE
    a2=_s('r17-agy-running-ob')
    _seed(tmp_path,a2,ti)
    (ar,a3)=_agy_tr(tmp_path,monkeypatch,slot=a2)
    _append(a3,_agy_user_c(1,'running onboard'),*_agy_start_cg(2,_fn(),None,'',status='RUNNING'),_agy_call_step(4,'run_command',_cmd_cwd(_pyt('after_running_ob'),'/workspace')),_agy_out_step(5,t4))
    _agy_ft(ar,a2)
    assert _parse_ob(_jd({'success':True,'rebound':False,'agent_uuid':UUID}),fallback_csid='agent-unverified') is None
    assert _parse_ob(_jd({'success':True,'raw_governance':{'success':False,'agent_uuid':UUID}}),fallback_csid='agent-unverified') is None
    f0=_parse_ob(_jd(_bound_ok()),fallback_csid='agent-fb-csid')
    assert f0 is not None and f0['_used_fallback_csid'] is True
    (re,_)=_res_cur([(f0,{'tool':'bind_session'})],{},False,SLOT)
    assert re is None
    (rl,_)=_res_cur([(f0,{'tool':'bind_session'})],{'uuid':UUID,'client_session_id':CSID,'schema_version':2,'slot':SLOT},False,SLOT)
    assert rl is None
    _delenv(monkeypatch,'UNITARES_HOOK_HOST_PID')
    (rn,_)=_res_cur([(f0,{'tool':'bind_session'})],_rej_srec(SLOT,UUID,CSID,''),True,SLOT)
    assert rn is None
    _setenv(monkeypatch,'UNITARES_HOOK_HOST_PID',str(os.getpid()))
    ch=_h_anch()
    assert ch.startswith(f'pid:{os.getpid()}:')
    fc={**f0,'_step_bound_at':'2026-12-20T00:00:10Z'}
    (rr,_)=_res_cur([(fc,{'tool':'bind_session'})],_rej_srec(SLOT,UUID,CSID,ch,'2026-12-20T00:00:00Z'),True,SLOT)
    assert rr is not None
    assert rr['client_session_id']=='agent-fb-csid'
    assert rr['prior_process'] is False
    assert 'prior_process_reason' not in rr
    assert 'rejected_binding' not in rr
    assert 'rejected_host_proc' not in rr
    assert 'rejected_at' not in rr
    um=_cdx_ob_m('use_tool',{'tool_name':'bind_session','client_session_id':'agent-outer-csid','arguments':{'agent_uuid':fu}},server_hint=GOV_SRV)
    assert um=={'tool':'bind_session','requested_csid':'agent-outer-csid'}
    im=_cdx_ob_m('identity',{'agent_uuid':fu},server_hint=GOV_SRV)
    assert im=={'tool':'identity','requested_csid':''}
    i4=_s('r17-gap-istart')
    it=_cdx_tr(tmp_path,'r17_gap-is.jsonl')
    _cdx_app(it,i4,'t-ist',_cdx_ev({'type':'item_started','thread_id':i4,'turn_id':'t-ist','item':{'id':'pre-mint-gap-cmd','type':'CommandExecution','command':_pyt('premint_gap')}},ts=t3),_cdx_msg('g'*3000),_cdx_sm(i4,'t-ist',_fn(),_jd(_new_bind()),t4),_cdx_pyt('pre-mint-gap-cmd','t-ist','premint_gap',i4,t5))
    (ii,_)=_col_cdb(it,i4,tmp_path,read_bound=1024)
    assert ii==[]
    cs=_s('r17-corrupt-gap')
    ct=_cdx_tr(tmp_path,'r17_corrup.jsonl')
    _cdx_app(ct,cs,'t-c1')
    with ct.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt start_session json line\n')
    _append(ct,_cdx_msg('k'*3000))
    (_,s1)=_col_cdb(ct,cs,tmp_path,read_bound=1024)
    assert s1['scan_incomplete'] is True
    _append(ct,_cdx_start('t-c2'),_cdx_pyt('cor-2','t-c2','after_corrupt_gap',cs,t5))
    (ic,s2)=_col_cdx(str(ct),cs,s1,home=tmp_path,bound=True)
    assert ic==[]
    assert s2['scan_incomplete'] is True
    vb=_cls("bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",tmp_path,'/workspace',FAIL1,'1','codex:r17:bashs')
    _assert_v(vb,'none')

def test_rejected_identity_response_does_not_untaint_slot(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t1,t2,t3)=_times(60,40,20,5)
    fu=_u4('44444444')
    rc=_parse_ob(_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'is_new':True,'lineage_state':'rejected_coincidental'}))
    assert rc is not None and rc['_lineage_rejected'] is True
    (bu,_)=_res_cur([(rc,{'tool':'start_session','parent_agent_id':fu,'spawn_reason':'explicit'})],{},False,SLOT)
    assert bu is not None and bu['uuid']==UUID and(bu['client_session_id']==CSID)
    assert _parse_ob(_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'error':'failed'})) is None
    i2=_s('r18-id-fn')
    i3=_cdx_boot(tmp_path,i2,'r18_id-fn.jsonl',ti)
    _cdx_app(i3,i2,'t-fn',_cdx_im(i2,'t-fn',_fn(),_jd({'success':True,'agent_uuid':fu,'client_session_id':'agent-fn-b','identity_status':'created','resumed':False}),t1),_cdx_bm(i2,'t-fn',_cs('agent-sibling-csid'),_jd({'success':True,'agent_uuid':UUID}),t2),_cdx_pyt('id-fn-c1','t-fn','after_id_fn',i2,t3))
    assert _run_cdx(i3,i2,tmp_path,sender=lambda*_a,**_kw:'ok')==S_NONE
    a0=_s('r18-agy-idfn')
    _seed(tmp_path,a0,ti)
    (af,a1)=_agy_tr(tmp_path,monkeypatch,slot=a0)
    _append(a1,_agy_user_c(1,'force_new identity and ERROR test step'),_agy_call_step(2,'run_command',_cmd_cwd(_pyt('agy_error_step'),'/workspace')),_agy_out_step(3,t1,status='ERROR'),*_agy_id_cg(4,_fn(),None,f'Created At: {t2}\nCompleted At: {t2}\n'+_jd({'success':True,'agent_uuid':fu,'client_session_id':'agent-fn-agy','identity_status':'created','resumed':False})),_agy_call_step(6,'run_command',_cmd_cwd(_pyt('after_agy_idfn'),'/workspace')),_agy_out_step(7,t3))
    assert _run_agy(af,a0,tmp_path,sender=lambda*_a,**_kw:'ok')==S_NONE
    cs=_s('r18-corrupt-win')
    ct=_cdx_tr(tmp_path,'r18_corrup.jsonl')
    _cdx_app(ct,cs,'t-cw')
    with ct.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt start_session row in normal window\n')
    _append(ct,_cdx_pyt('cw-1','t-cw','after_win_corrupt',cs,t3))
    (ic,s0)=_col_cdb(ct,cs,tmp_path)
    assert ic==[]
    assert s0['scan_incomplete'] is True
    hs=_s('r18-hist-turn')
    ht=_cdx_tr(tmp_path,'r18_hist-t.jsonl')
    lh=_cdx_pyt('late-hist','turn-hist-0','late_hist',hs,t3)
    _cdx_app(ht,hs,'turn-hist-0',_cdx_sm(hs,'turn-hist-0',_fn(),_jd(_new_bind()),t1),_cdx_start('turn-cur-1'),lh,_cdx_pyt('cur-hist','turn-cur-1','cur_hist',hs,t3,output='2 passed in 0.1s\n'))
    (ih,_)=_col_cdb(ht,hs,tmp_path)
    _assert_ct(ih,'cur_hist')
    for ec in('cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py','cd /tmp && env cd / && python3 -m pytest tests/test_a.py','cd /tmp && command cd / && python3 -m pytest tests/test_a.py'):
        ve=_cls(ec,tmp_path,'/workspace',slot='codex:r18:extcd')
        assert ve['emit']=='none',f'falsely emitted {ec}: {ve}'
    for(ft,pt,sl_t) in(('pytest --timeout=1 tests/test_to.py -q','pytest --timeout=600 tests/test_to.py -q','codex:r18:to'),(_pyt('rr'),'pytest --reruns=10 tests/test_rr.py -q','codex:r18:rr')):
        _cls(ft,tmp_path,'/workspace',FAIL1,'1',sl_t,9500.0)
        vp_t=_cls(pt,tmp_path,'/workspace',slot=sl_t,now=9510.0)
        assert vp_t['emit']=='test_passed'
        assert vp_t['resolved_after_s'] is None

def test_agy_pre_invocation_offset_and_untrusted_command_rejection(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t5,t6)=_times(40,20,5)
    fu='55555555-1111-4222-8333-555555555555'
    for uc in('export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q','export PATH+=:/tmp/x && pytest tests/test_a.py -q','PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q','UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q','UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q',"ZDOTDIR=/tmp/x zsh -c _pyt('a')",'./bin/set && pytest tests/test_a.py -q','./bin/export && pytest tests/test_a.py -q','env set && pytest tests/test_a.py -q'):
        vu=_cls(uc,tmp_path,'/workspace',FAIL1,'1','codex:r19:env')
        assert vu['emit']=='none',f'falsely emitted {uc}: {vu}'
    a4=_s('r19-preblock-corrupt')
    (ap,a5)=_agy_boot(tmp_path,monkeypatch,a4)
    _agy_app(a5,1,'turn 1')
    po=a5.stat().st_size
    with a5.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt foreign start_session before stop block\n')
    _append(a5,*_agy_pyt(2,'preblock','c-pre',t5),_agy_sys(4,'<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>'),{'step_index':5,'type':'PLANNER_RESPONSE','response':'done'})
    s4={'schema_version':SV,'inode':a5.stat().st_ino,'device':a5.stat().st_dev,'offset':po}
    (ip,sp)=_col_agb(ap,a4,s4)
    assert ip==[]
    assert sp['scan_incomplete'] is True
    _setenv(monkeypatch,'UNITARES_HOOK_HOST_PID',str(os.getpid()))
    ha=_h_anch()
    assert ha.startswith(f'pid:{os.getpid()}:')
    r7=_rej_srec(SLOT,UUID,CSID,ha,'2026-12-20T00:00:00Z')
    wi=_parse_ob(_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True,'session_resolution_source':'explicit_client_session_id','identity_assurance':{'caller_proven':False,'tier':'weak'}}))
    assert wi is not None
    (rw,_)=_res_cur([(wi,{'tool':'identity'})],r7,True,SLOT)
    assert rw is None
    si=_parse_ob(_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True,'session_resolution_source':'explicit_client_session_id','identity_assurance':{'caller_proven':True,'tier':'strong'}}))
    assert si is not None
    si['_step_bound_at']='2026-12-20T00:00:10Z'
    (rb,_)=_res_cur([(si,{'tool':'identity'})],{**r7,'rejected_host_proc':'pid:999999:other'},True,SLOT)
    assert rb is None
    (rg,_)=_res_cur([(si,{'tool':'identity'})],r7,True,SLOT)
    assert rg is not None and rg['prior_process'] is False
    assert 'prior_process_reason' not in rg
    pr=_p_bind_lines(_jd({'success':True,'bound':True,'agent_uuid':UUID,'lineage_state':'rejected_coincidental'}),fallback_csid=CSID,allow_empty_csid=True,tool_hint='bind_session')
    assert pr is not None and pr['_lineage_rejected'] is True
    (_ch,nt,s0,conf)=_app_bind(pr,'bind_session',f'{fu}:agent-foreign',UUID,CSID,True)
    assert nt is True and conf is False
    i6=_s('r19-idmint')
    it=_cdx_tr(tmp_path,'r19_idmint.jsonl')
    pi=_cdx_pyt('pre-id','t-idm','before_id_mint',i6,ti)
    _cdx_app(it,i6,'t-idm',pi,_cdx_im(i6,'t-idm',_fn(),_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'identity_status':'created','resumed':False}),t5),_cdx_pyt('post-id','t-idm','after_id_mint',i6,t6,output='2 passed in 0.1s\n'))
    (ii,_)=_col_cdb(it,i6,tmp_path)
    _assert_ct(ii,'after_id_mint')
    s3=_s('r19-spill')
    (s10,st)=_agy_tr(tmp_path,monkeypatch,s3)
    _agy_app(st,1,'go')
    sd=s10/'.system_generated'/'steps'/'2'
    sd.mkdir(parents=True,exist_ok=True)
    rs=sd/'real.txt'
    _wt(rs,_jd(_new_bind())+'\n')
    rs.chmod(384)
    ss=sd/'output.txt'
    ss.symlink_to(rs)
    se=_agy_sgen(f"The tool's output was truncated. You can find the full output in a file at file://{ss}.")
    assert she._extract_onboard_response_from_generic(se,str(st)) is None
    ss.unlink()
    rs.rename(ss)
    ss.chmod(438)
    assert she._extract_onboard_response_from_generic(se,str(st)) is None
    ss.chmod(384)
    assert she._extract_onboard_response_from_generic(se,str(st)) is not None
    a0=_s('r19-bnd-run')
    (ab,a1)=_agy_boot(tmp_path,monkeypatch,a0)
    _agy_app(a1,1,'turn 1',_agy_call_step(2,AGY_START,_fn(),'ob-run'))
    r9=a1.stat().st_size
    _append(a1,_agy_gen(3,'',status='RUNNING'),_agy_user(4,'turn 2 '+'p'*200),*_agy_pyt(5,'bnd','c-bnd',t6))
    tb=a1.stat().st_size-r9
    _agy_ft(ab,a0,{'schema_version':SV,'inode':a1.stat().st_ino,'device':a1.stat().st_dev,'offset':0},read_bound=tb)
    r8=_s('r19-rot-dedup')
    rt=_cdx_tr(tmp_path,'r19_rot.jsonl')
    _cdx_app(rt,r8,'t-rot',_cdx_pyt('pytest-rot-1','t-rot','rot1',r8,t5))
    for idx in range(300):
        _append(rt,_cdx_tcmd(f'ls-{idx}','t-rot','ls -la',r8,t6,output='ok\n'))
    (ir,sr)=_col_cdb(rt,r8,tmp_path)
    assert len(ir)==1
    assert len(sr['completed'])==1
    rc=_cdx_tr(tmp_path,'r19_rot-ne.jsonl')
    rc.write_bytes(rt.read_bytes())
    (i2,_)=_col_cdx(str(rc),r8,sr,home=tmp_path,bound=True)
    assert i2==[]
    a2=_s('r19-fb-guard')
    (af,a3)=_agy_tr(tmp_path,monkeypatch,a2)
    _agy_app(a3,1,'bind then mint',*_agy_bind_cg(2,{'agent_uuid':UUID,'client_session_id':'agent-unverified-fb'},'bs-1',_bound_ok()))
    gp={'conversationId':a2,'artifactDirectoryPath':str(af),'toolCall':{'id':'ss-2','name':AGY_START},'stepIdx':4}
    d1=gci._agy_claim_turn_mint_guard(gp,_jd(gp),kind='force_new')
    assert d1==''

def test_operator_token_secret_file_permissions_and_codex_csid_match(tmp_path,monkeypatch):
    _set_home(monkeypatch,tmp_path)
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    ti=_iso_ago(nd,40)
    t4=_iso_ago(nd,20)
    t5=_iso_ago(nd,5)
    fu='66666666-1111-4222-8333-666666666666'
    _delenv(monkeypatch,'UNITARES_OPERATOR_TOKEN')
    _delenv(monkeypatch,'UNITARES_OPERATOR_TOKEN_FILE')
    _delenv(monkeypatch,'UNITARES_SECRETS_FILE')
    _delenv(monkeypatch,'UNITARES_SECRETS_ENV')
    _delenv(monkeypatch,'XDG_CONFIG_HOME')
    cs=tmp_path/'.config'/'cirwel'/'secrets.env'
    cs.parent.mkdir(parents=True,exist_ok=True)
    _wt(cs,'export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n')
    cs.chmod(384)
    assert to.resolve_operator_token(home=tmp_path)=='cirwel-legacy-tok'
    _setenv(monkeypatch,'UNITARES_SECRETS_ENV','/dev/null')
    assert to.resolve_operator_token(home=tmp_path)==''
    c5=tmp_path/'custom-secrets.env'
    _wt(c5,'UNITARES_OPERATOR_TOKEN=custom-env-tok\n')
    c5.chmod(384)
    _setenv(monkeypatch,'UNITARES_SECRETS_ENV',str(c5))
    assert to.resolve_operator_token(home=tmp_path)=='custom-env-tok'
    _delenv(monkeypatch,'UNITARES_SECRETS_ENV')
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    for bu in('uv run --with /tmp/fakepytest pytest tests/test_a.py -q','uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q','UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q'):
        v_uv=_cls(bu,tmp_path,'/workspace',slot='codex:r20:uv')
        assert v_uv['emit']=='none',f'falsely emitted {bu}: {v_uv}'
    for wt in(['pytest','-q','--junitxml=tests/test_deleted.py'],['pytest','-q','--log-file','tests/test_log.py'],'pytest >& tests/test_out.py',"bash -c '>& tests/test_out.py; pytest -q'"):
        mw=to.extract_command_metadata(wt,cwd='/workspace')
        assert mw['wrote_test'] is True and mw['tree_modified'] is True,(wt,mw)
        v_wt=_cls(wt,tmp_path,'/workspace',slot='codex:r20:wt')
        assert v_wt['emit']=='none' and v_wt['kind']=='red_step'
    wr=_jd({'success':True,'identity_status':'resumed','agent_uuid':UUID,'credentials_withheld':True})
    assert _p_bind_lines(wr,allow_empty_csid=True,tool_hint='identity') is None
    ue=_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'archived':True,'resumed':False,'identity_assurance':{'caller_proven':False,'tier':'weak'}})
    pu=_p_bind_lines(ue,allow_empty_csid=True,tool_hint='identity')
    assert pu is not None
    (_c_u,tu,_s_u,cu)=_app_bind(pu,'identity',f'{fu}:agent-b',UUID,CSID,True)
    assert tu is True and cu is False
    ur=_parse_ob(_jd({'success':True,'agent_uuid':UUID,'client_session_id':'agent-rotated-weak','resumed':False,'identity_assurance':{'caller_proven':False,'tier':'weak'}}))
    assert ur is not None
    (rr,_)=_res_cur([(ur,{'tool':'identity'})],{'uuid':UUID,'client_session_id':CSID,'schema_version':2,'slot':SLOT},False,SLOT)
    assert rr is None
    _setenv(monkeypatch,'UNITARES_HOOK_HOST_PID',str(os.getpid()))
    ha=_h_anch()
    p6=_s('r20-pre-rej')
    (pr,p7)=_agy_boot(tmp_path,monkeypatch,p6,extra={'prior_process':True,'prior_process_reason':SRV_REJ,'rejected_binding':f'{UUID}:{CSID}','rejected_host_proc':ha})
    _agy_app(p7,1,'try weak identity',*_agy_id_cg(2,{'agent_uuid':UUID},'id-w',ue))
    pp=_agy_pay(p6,pr)
    (rp,r8)=_eff_agy(pp)
    assert rp=={}
    assert r8=='none'
    assert _cdx_ob_m('identity',{},server_hint=GOV_SRV)=={'tool':'identity','requested_csid':''}
    bs=_s('r20-bare-id')
    bt=_cdx_tr(tmp_path,'r20_bare-i.jsonl')
    _cdx_app(bt,bs,'t-bare',_cdx_im(bs,'t-bare',{},_jd({'success':True,'agent_uuid':fu,'client_session_id':'agent-bare-b','identity_status':'created','resumed':False}),t4),_cdx_pyt('post-bare','t-bare','after_bare_id',bs,t5))
    _cdx_ft(bt,bs,tmp_path)
    a2=_s('r20-corrupt-order')
    (ao,a3)=_agy_boot(tmp_path,monkeypatch,a2)
    _agy_app(a3,1,'turn 1',*_agy_start_cg(2,_fn(),'ss-ok',_new_bind()))
    with a3.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt record AFTER valid target mint\n')
    _agy_app(a3,4,'turn 2',*_agy_pyt(5,'ord','c-ord',t5))
    (io,so)=_col_agb(ao,a2)
    assert io==[]
    assert so['scan_incomplete'] is True
    a0=_s('r20-gap-step')
    (ag,a1)=_agy_boot(tmp_path,monkeypatch,a0)
    _agy_app(a1,1,'turn 1',_agy_call_step(2,AGY_START,_fn(),'ss-g'))
    ss=a1.stat().st_size
    _append(a1,_agy_gen(5,_new_bind()),_agy_user(6,'turn 2'),*_agy_pyt(7,'gap_step','c-gs',t5))
    _agy_ft(ag,a0,{'schema_version':SV,'inode':a1.stat().st_ino,'device':a1.stat().st_dev,'offset':0},read_bound=a1.stat().st_size-ss)
    b4=_s('r20-big-turn')
    b1=_cdx_tr(tmp_path,'r20_big-tu.jsonl')
    _cdx_app(b1,b4,'t-big-1')
    (ib,s3)=_col_cdb(b1,b4,tmp_path)
    assert ib==[]
    _append(b1,_cdx_pyt('big-pt-1','t-big-1','early_in_big_turn',b4,t4,output='3 passed in 0.2s\n'),_cdx_msg('m'*4096))
    (i2,s0)=_col_cdx(str(b1),b4,s3,home=tmp_path,read_bound=1024,bound=True)
    _assert_ct(i2,'early_in_big_turn')
    (ic,_)=_col_cdb(b1,b4,tmp_path,read_bound=1024)
    _assert_ct(ic,'early_in_big_turn')

def test_server_minted_onboard_response_updates_slot_lineage(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t4,t5)=_times(40,20,5)
    fu='77777777-1111-4222-8333-777777777777'
    rs=_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'is_new':True,'identity_assurance':{'tier':'weak','caller_proven':False,'proof_origin':'server_inferred','baseline':'fresh_identity'}})
    mc=_parse_ob(rs)
    assert mc is not None
    assert mc['_positive_mint'] is True
    assert mc['_explicitly_unproven'] is False
    (br,_)=_res_cur([(mc,{'tool':'start_session'})],{},False,SLOT)
    assert br is not None
    assert br['uuid']==UUID and br['client_session_id']==CSID
    pr=_p_bind_lines(rs)
    assert pr is not None
    (ch_m,tm,_s_m,cm)=_app_bind(pr,'start_session',f'{fu}:agent-b',UUID,CSID,True)
    assert ch_m is True and tm is False and(cm is True)
    ac=_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'identity_status':'created','archived':True,'credentials_withheld':True})
    pa=_p_bind_lines(ac,allow_empty_csid=True,tool_hint='identity')
    assert pa is not None and pa['_non_binding'] is True
    (_ca,ta,_sa,ca)=_app_bind(pa,'identity',f'{fu}:agent-b',UUID,CSID,True)
    assert ta is True and ca is False
    for be in('env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q','env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q','env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q','env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q','cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q'):
        v_ec=_cls(be,tmp_path,'/tmp/demo',slot='codex:r21:envcd')
        assert v_ec['emit']=='none',f'falsely emitted {be}: {v_ec}'
    ds=_s('r21-dl-gap')
    dt=_cdx_tr(tmp_path,'r21_dl-gap.jsonl')
    _cdx_app(dt,ds,'t-dl')
    (_i0,sd)=_col_cdb(dt,ds,tmp_path)
    _append(dt,_cdx_sm(ds,'t-dl',_fn(),_jd(_new_bind(fu,'agent-for')),t4),_cdx_msg('x'*2048),_cdx_pyt('dl-for-cmd','t-dl','foreign_dl',ds,t5))
    ticks=iter([10.0,999.0])
    _patch(monkeypatch,to.time,'monotonic',lambda:next(ticks,999.0))
    (i0,s2)=_col_cdx(str(dt),ds,sd,home=tmp_path,read_bound=1024,deadline=50.0,bound=True)
    monkeypatch.undo()
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    _set_home(monkeypatch,tmp_path)
    assert i0==[]
    assert s2['offset']==sd['offset']
    (i1,s3)=_col_cdx(str(dt),ds,s2,home=tmp_path,read_bound=1024,bound=True)
    assert i1==[]
    assert s3['foreign_tainted'] is True
    _setenv(monkeypatch,'UNITARES_HOOK_HOST_PID',str(os.getpid()))
    ha=_h_anch()
    fc=_parse_ob(_jd(_bound_ok()),fallback_csid='agent-fb-trunc')
    assert fc is not None
    (rf,_)=_res_cur([(fc,{'tool':'bind_session'})],_rej_srec(SLOT,UUID,CSID,ha),True,SLOT,truncated_without_start=True)
    assert rf is None
    ut=tmp_path/'untrusted_ws_transcript.jsonl'
    _append(ut,_agy_user_c(1,'hi'),*_agy_id_cg(2,{},'bi-1',{'success':True,'agent_uuid':fu,'client_session_id':'agent-forged','identity_status':'created'}))
    assert she.recover_agy_identity_from_transcript({'conversationId':'conv-untr-bare','transcriptPath':str(ut)},workspace=tmp_path,slot='conv-untr-bare') is False
    ns=_s('r21-num-csid')
    _seed(tmp_path,ns,csid='placeholder')
    nc=_ucache(tmp_path,ns)
    _write_json(nc,{'uuid':UUID,'client_session_id':123,'slot':ns,'schema_version':2})
    nc.chmod(384)
    np={'conversationId':ns}
    assert _eff_agy(np)==({},'none')
    a1=_s('r21-int-user')
    (ai,a2)=_agy_boot(tmp_path,monkeypatch,a1)
    _agy_app(a2,1,'turn 1')
    a0=a2.stat().st_size
    _append(a2,_agy_call_step(2,AGY_START,_fn(),'ss-int'),_agy_user(3,'interrupted by user turn 2'),*_agy_pyt(4,'after_int','c-int',t5))
    _agy_ft(ai,a1,{'schema_version':SV,'inode':a2.stat().st_ino,'device':a2.stat().st_dev,'offset':a0})

def test_identity_created_vs_omitted_is_new_binding_strength(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t2,t3)=_times(40,20,5)
    fu='88888888-1111-4222-8333-888888888888'
    ri=_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'identity_status':'created','resumed':False})
    ic=_parse_ob(ri)
    assert ic is not None
    assert ic['_positive_mint'] is True
    assert ic['_non_binding'] is False
    assert ic['_explicitly_unproven'] is False
    (r6,_)=_res_cur([(ic,{'tool':'identity'})],{},False,SLOT)
    assert r6 is not None and r6['uuid']==UUID
    un=tmp_path/'untrusted_named_identity.jsonl'
    _append(un,_agy_user_c(1,'hi'),*_agy_id_cg(2,{'name':'forged-agent'},'ni-1',{'success':True,'agent_uuid':fu,'client_session_id':'agent-forged-2','identity_status':'created','resumed':False}))
    assert she.recover_agy_identity_from_transcript({'conversationId':'conv-untr-named','transcriptPath':str(un)},workspace=tmp_path,slot='conv-untr-named') is False
    wo=_p_bind_lines(_jd(_ia_bind(UUID,CSID,{'caller_proven':False,'tier':'weak'})))
    assert wo is not None
    (_cw,tw,_sw,cw)=_app_bind(wo,'start_session',f'{fu}:agent-b',UUID,CSID,True)
    assert tw is True and cw is False
    ws=_parse_ob(_jd(_ok_bind(fu,'agent-sw-resume')))
    assert ws is not None
    (rs,_)=_res_cur([(ws,{'tool':'start_session','parent_agent_id':UUID,'spawn_reason':'compaction'})],{'uuid':UUID,'client_session_id':CSID,'schema_version':2,'slot':SLOT},False,SLOT)
    assert rs is None
    a0=_s('r22-hold-ob')
    (ah,a1)=_agy_boot(tmp_path,monkeypatch,a0)
    _agy_app(a1,1,'turn 1')
    pb=a1.stat().st_size
    _append(a1,_agy_call_step(2,AGY_START,_fn(),'ob-eof'))
    (ih,sh)=_col_agb(ah,a0,{'schema_version':SV,'inode':a1.stat().st_ino,'device':a1.stat().st_dev,'offset':pb},identity_changed=True)
    assert ih==[]
    assert sh['offset']==pb
    assert sh['awaiting_in_delta_bind'] is True
    _append(a1,_agy_gen(3,_new_bind(fu,'agent-for-h')),*_agy_pyt(4,'for_h','c-h',t3))
    _agy_ft(ah,a0,sh)
    ds=_s('r22-disabled-wm')
    dt=_cdx_boot(tmp_path,ds,'r22_dis.jsonl')
    _cdx_app(dt,ds,'t-on-1',_cdx_pyt('dis-1','t-on-1','on_1',ds,ti))
    d4:list[dict]=[]
    dp=_cdx_pay_json(ds,dt)
    assert _to_cdx(dp,ds,tmp_path,posts=d4)=='sent'
    _assert_t(d4,'on_1')
    _out_env(monkeypatch,'off')
    _append(dt,_cdx_start('t-off-2'),_cdx_pyt('dis-2','t-off-2','secret_off',ds,t2))
    assert _to_cdx(dp,ds,tmp_path,posts=d4)=='skip_disabled'
    _out_env(monkeypatch,'on')
    _append(dt,_cdx_start('t-on-3'))
    assert _to_cdx(dp,ds,tmp_path,posts=d4)==S_NONE
    _assert_t(d4,'on_1')
    a2=_s('r22-large-agy')
    (al,a3)=_agy_boot(tmp_path,monkeypatch,a2)
    _agy_app(a3,1,'turn 1')
    pl=a3.stat().st_size
    _agy_app(a3,2,'turn 2 large',{'step_index':3,'type':'PLANNER_RESPONSE','response':'r'*4096},_agy_run_step(4,_pyt('large_agy'),'c-lg'),_agy_out_step(5,t3,'2 passed in 0.1s\n'))
    (i5,_)=_col_agb(al,a2,{'schema_version':SV,'inode':a3.stat().st_ino,'device':a3.stat().st_dev,'offset':pl},read_bound=1024)
    _assert_ct(i5,'large_agy')
    (il,_)=_col_agb(al,a2,read_bound=1024)
    _assert_ct(il,'large_agy')
    for us in('set -nv && pytest tests/test_a.py -q','set -n && pytest tests/test_a.py -q','set -v && pytest tests/test_a.py -q','set -o noexec && pytest tests/test_a.py -q','set -o verbose && pytest tests/test_a.py -q','set && pytest tests/test_a.py -q'):
        v_us=_cls(us,tmp_path,'/workspace',slot='codex:r22:set')
        assert v_us['emit']=='none',f'falsely emitted {us}: {v_us}'
    vs=_cls('set -euo pipefail && pytest tests/test_safe_set.py -q',tmp_path,'/workspace',slot='codex:r22:safeset')
    _assert_v(vs,'test_passed')
    ms=_s('r22-multistop-cold')
    mt=_cdx_tr(tmp_path,'r22_mc.jsonl')
    _cdx_app(mt,ms,'t-mc-old',_cdx_start('t-mc-cur'),_cdx_msg('z'*4096),_cdx_pyt('mc-1','t-mc-cur','mc_big',ms,t3))
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',1024)
    _patch(monkeypatch,to,'GAP_SCAN_CHUNK_BYTES',512)
    (im,sm)=_col_cdb(mt,ms,tmp_path,read_bound=512)
    assert im==[] and sm['cold_gap_scan'] is True
    assert 't-mc-old' in sm['excluded_turn_ids']
    assert 't-mc-cur' not in sm['excluded_turn_ids']
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',64*1024*1024)
    (i0,s1)=_col_cdx(str(mt),ms,sm,home=tmp_path,read_bound=512,bound=True)
    _assert_ct(i0,'mc_big')
    assert s1['cold_gap_scan'] is False

def test_weak_readonly_success_cannot_clear_foreign_taint(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ha=_h_anch()
    assert ha.startswith(f'pid:{os.getpid()}:')
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    td=nd-timedelta(seconds=45)
    t6=nd-timedelta(seconds=30)
    t8=nd-timedelta(seconds=15)
    t10=nd-timedelta(seconds=5)
    ti=td.strftime('%Y-%m-%dT%H:%M:%SZ')
    t7=t6.strftime('%Y-%m-%dT%H:%M:%SZ')
    t9=t8.strftime('%Y-%m-%dT%H:%M:%SZ')
    t11=t10.strftime('%Y-%m-%dT%H:%M:%SZ')
    fu='99999999-1111-4222-8333-999999999999'
    rb=_rej_srec(SLOT,UUID,CSID,ha)
    ws=_parse_ob(_jd(_ia_bind(fu,'agent-weak-succ',{'caller_proven':False,'tier':'weak'})))
    assert ws is not None
    (rw,_)=_res_cur([(ws,{'tool':'start_session','parent_agent_id':UUID,'spawn_reason':'explicit'})],rb,True,SLOT)
    assert rw is None
    rs=_parse_ob(_jd({'success':True,'agent_uuid':fu,'client_session_id':'agent-resumed-succ','resumed':True}))
    assert rs is not None
    (r3,_)=_res_cur([(rs,{'tool':'start_session','parent_agent_id':UUID,'spawn_reason':'explicit'})],rb,True,SLOT)
    assert r3 is None
    sm=_parse_ob(_jd(_new_bind()))
    assert sm is not None
    (r16,_)=_res_cur([(sm,{'tool':'start_session'})],rb,True,SLOT)
    assert r16 is None
    (rr,_)=_res_cur([(sm,{'tool':'start_session'})],{**rb,'rejected_host_proc':'pid:999999:other'},True,SLOT)
    assert rr is None
    b7=_s('r23-bg-off')
    (bo,b8)=_agy_boot(tmp_path,monkeypatch,b7)
    _agy_app(b8,1,'turn 1 on launch bg-76',_agy_run_step(2,_pyt('bg_on_ok'),'bg-on-1'),_agy_gen(3,f'Created At: {ti}\nTool is running as a background task with task id: {b7}/task-76\nTask Description: pytest tests/test_bg_on_ok.py -q\n',status='RUNNING'),_agy_pmsg(4,'waiting for task-76'))
    b9:list[dict]=[]
    bp=_agy_ws_json(b7,bo)
    assert _to_agy(bp,b7,tmp_path,posts=b9)==S_NONE
    _out_env(monkeypatch,'off')
    _agy_app(b8,5,'turn 2 off launch bg-77',_agy_run_step(6,_pyt('secret_bg_off'),'bg-off-1'),_agy_gen(7,f'Created At: {t7}\nTool is running as a background task with task id: {b7}/task-77\nTask Description: pytest tests/test_secret_bg_off.py -q\n',status='RUNNING'),_agy_pmsg(8,'waiting for task-77'))
    assert _to_agy(bp,b7,tmp_path,posts=b9)=='skip_disabled'
    _out_env(monkeypatch,'on')
    _append(b8,{'step_index':9,'type':'SYSTEM_MESSAGE','content':f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t9} sender={b7}/task-76 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b7}/task-76" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},{'step_index':10,'type':'SYSTEM_MESSAGE','content':f'The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n<SYSTEM_MESSAGE>\n[Message] timestamp={t11} sender={b7}/task-77 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b7}/task-77" finished with result:\nDuration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_agy_pmsg(11,'both done'))
    assert _to_agy(bp,b7,tmp_path,posts=b9)=='sent'
    _assert_t(b9,'bg_on_ok')
    me=_s('r23-mc-early')
    m15=_cdx_tr(tmp_path,'r23_mc-ear.jsonl')
    _cdx_app(m15,me,'t-mc-early',_cdx_pyt('mc-early-1','t-mc-early','early_in_cold_gap',me,t7),_cdx_msg('m'*4096))
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',1024)
    _patch(monkeypatch,to,'GAP_SCAN_CHUNK_BYTES',512)
    (im,s4)=_col_cdb(m15,me,tmp_path,read_bound=512)
    assert im==[] and s4['cold_gap_scan'] is True
    assert len(s4['cold_test_spans'])==1
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',64*1024*1024)
    (i11,s5)=_col_cdx(str(m15),me,s4,home=tmp_path,read_bound=512,bound=True)
    _assert_ct(i11,'early_in_cold_gap')
    assert s5['cold_gap_scan'] is False
    a0=_s('r23-huge-eof')
    (ah,a1)=_agy_tr(tmp_path,monkeypatch,a0)
    _agy_app(a1,1,'go',*_agy_pyt(2,'before_huge_planner','c-he',t7),{'step_index':4,'type':'PLANNER_RESPONSE','response':'x'*3000})
    (ih,_)=_col_agb(ah,a0,read_bound=1024)
    _assert_ct(ih,'before_huge_planner')
    a2=_s('r23-ord-taint')
    (ao,a3)=_agy_tr(tmp_path,monkeypatch,a2)
    _agy_app(a3,1,'go',*_agy_pyt(2,'before_foreign','c-b1',ti),*_agy_start_cg(4,_fn(),'ob-f1',_new_bind(fu,'agent-for-23')),{'step_index':6,'type':'PLANNER_RESPONSE','response':'p'*2048},*_agy_pyt(7,'after_foreign','c-a1',t9))
    (io,so)=_col_agb(ao,a2,read_bound=1024)
    (i12,s17)=_col_agb(ao,a2,read_bound=8192)
    assert _cmd_targets(io)==_cmd_targets(i12)==_t('before_foreign')
    assert so['foreign_tainted'] is True and s17['foreign_tainted'] is True
    a5=_s('r23-ord-rebind')
    (a4,a6)=_agy_tr(tmp_path,monkeypatch,a5)
    _agy_app(a6,1,'t1')
    op=a6.stat().st_size
    _agy_app(a6,2,'t2',*_agy_pyt(3,'before_rebind','c-b2',ti),*_agy_bind_cg(5,_cs(),'bs-t2',f'Created At: {t7}\nCompleted At: {t7}\n'+_jd(_bound_ok(UUID,CSID))),{'step_index':7,'type':'PLANNER_RESPONSE','response':'q'*2048},*_agy_pyt(8,'after_rebind','c-a2',t9))
    oi={'schema_version':SV,'inode':a6.stat().st_ino,'device':a6.stat().st_dev,'offset':op}
    (i13,_)=_col_agb(a4,a5,oi,identity_changed=True,read_bound=1024)
    (i14,_)=_col_agb(a4,a5,oi,identity_changed=True,read_bound=8192)
    assert _cmd_targets(i13)==_cmd_targets(i14)==_t('after_rebind')
    for rc in('dest=tests/test_helper.py; pytest -q 2>"$dest"','dest=tests/test_helper.py; pytest -q >$dest','pytest -q >tests/test_*.py'):
        v_rd=_cls(rc,tmp_path,'/workspace',slot='codex:r23:redir')
        assert v_rd['emit']=='none',f'falsely emitted {rc}: {v_rd}'
    rm=_p_bind_lines(_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'is_new':True,'lineage_state':'rejected_coincidental'}))
    assert rm is not None
    (c0,t13,sr,c1)=_app_bind(rm,'start_session','',UUID,CSID,False)
    assert c0 is True and t13 is False and(c1 is True) and(sr==f'{UUID}:{to._csid_sha(CSID)}')
    (cr,tr,_,c10)=_app_bind(rm,'start_session',f'{fu}:agent-b',UUID,CSID,True)
    assert cr is False and tr is True and(c10 is False)
    ms=_s('r23-started-ms')
    mt=_cdx_tr(tmp_path,'r23_ms.jsonl')
    tm=int(td.timestamp()*1000)
    t12=int(t10.timestamp()*1000)
    _cdx_app(mt,ms,'t-ms-1',_cdx_ev({'type':'item_started','thread_id':ms,'turn_id':'t-ms-1','started_at_ms':tm,'item':{'id':'call-pre-bind-ms','type':'CommandExecution','command':_pyt('pre_bind_ms')}}),_cdx_ev({'type':'item_completed','thread_id':ms,'turn_id':'t-ms-1','completed_at_ms':t12,'item':{'id':'call-pre-bind-ms','type':'CommandExecution','command':_pyt('pre_bind_ms'),'status':'completed','exit_code':0,'aggregated_output':PASS1}}))
    (i2,_)=_col_cdb(mt,ms,tmp_path,bind_ts=t6.timestamp())
    assert i2==[]

def test_forged_workspace_transcript_and_deadline_rollback(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ha=_h_anch()
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    ti=_iso_ago(nd,40)
    t6=_iso_ago(nd,25)
    t7=_iso_ago(nd,10)
    fu='aaaaaaaa-1111-4222-8333-aaaaaaaaaaaa'
    assert _parse_ob(_jd({'success':True,'bound_identity':{'agent_uuid':fu},'client_session_id':'cb','is_new':True})) is None
    vs=_parse_ob(_jd(_new_bind(fu,'cb')))
    assert vs is not None
    vs['_trusted_transcript']=False
    assert _res_cur([(vs,{'tool':'start_session'})],{},False,SLOT)[0] is None
    wd=_mkdir(tmp_path/'agent_ws')
    wf=wd/'forged_transcript.jsonl'
    _append(wf,_agy_user_c(1,'hi'),*_agy_start_cg(2,_fn(),'ss-w',_new_bind(fu,'agent-forged-ws')))
    assert she.recover_agy_identity_from_transcript({'conversationId':'conv-ws-forged','transcriptPath':str(wf)},workspace=wd,slot='conv-ws-forged') is False
    for bc in(123,True,{'abc':True},['csid']):
        assert _parse_ob(_jd({'success':True,'agent_uuid':UUID,'client_session_id':bc,'identity_status':'created'})) is None
        assert _p_bind_lines(_jd({'success':True,'agent_uuid':UUID,'client_session_id':bc,'identity_status':'created'}),allow_empty_csid=True,tool_hint='identity') is None
    dd=_s('r24-dis-dl')
    d3=_cdx_boot(tmp_path,dd,'r24_dis-dl.jsonl')
    _cdx_app(d3,dd,'t-dis-1',_cdx_pyt('dis-dl-1','t-dis-1','dis_before_dl',dd,ti),_cdx_ev({'type':'item_started','thread_id':dd,'turn_id':'t-dis-1','item':{'id':'dis-inflight-1','type':'CommandExecution','command':_pyt('dis_inflight')}}),_cdx_msg('d'*2048))
    (_,s5)=_col_cdb(d3,dd,tmp_path,skip_watermark_only=True,read_bound=512,deadline=0.0)
    assert s5['disabled_skip_until_offset']==d3.stat().st_size
    cl=_cdx_pyt('dis-late-nostart','t-dis-1','dis_late_nostart',dd,t7)
    _append(d3,_cdx_start('t-on-2'),_cdx_ev(_cdx_item(dd,'t-dis-1',{'id':'dis-inflight-1','type':'CommandExecution','command':_pyt('dis_inflight'),'status':'completed','exit_code':0,'aggregated_output':PASS1})),cl,_cdx_pyt('on-after-1','t-on-2','enabled_after',dd,t7))
    (ia,_)=_col_cdx(str(d3),dd,s5,home=tmp_path,skip_watermark_only=False,read_bound=512,bound=True)
    _assert_ct(ia,'enabled_after')
    rc=_rej_srec(SLOT,UUID,CSID,ha,t6)
    p5=she._extract_onboard_response_from_generic({'status':'DONE','completed_at':ti,'content':_jd(_bound_ok())},fallback_csid=CSID)
    assert p5 is not None
    p5['_trusted_transcript']=True
    p5['_slot_bound_transcript']=True
    assert _res_cur([(p5,{'tool':'bind_session'})],rc,True,SLOT)[0] is None
    pe={**p5,'_step_bound_at':t7}
    cn={k:v for(k,v) in rc.items() if k!='rejected_at'}
    assert _res_cur([(pe,{'tool':'bind_session'})],cn,True,SLOT)[0] is None
    es=_s('r24-inturn-evict')
    (eb,et)=_agy_tr(tmp_path,monkeypatch,es)
    _agy_app(et,1,'go',*_agy_bind_cg(2,_cs(),'b1',_bound_ok(),t7),*_agy_sync_cg(4,{},'s1',_dead_bind(),t7))
    _rec_inj(es,'s1')
    ei=_insp_agy(_agy_pay(es,eb))
    assert len(ei.candidates)==1
    assert ei.candidates[0][0].get('_superseded_by_in_turn_eviction') is True
    assert _res_cur(ei.candidates,{**rc,'slot':es},True,es)[0] is None
    a1=_s('r24-agy-pg')
    (ap,a2)=_agy_tr(tmp_path,monkeypatch,a1)
    _agy_app(a2,1,'old turn 1',*_agy_pyt(2,'historical_turn1','c-old',ti),{'step_index':4,'type':'PLANNER_RESPONSE','response':'h'*1200},_agy_user(5,'current turn 2'),*_agy_pyt(6,'current_turn2','c-cur',t6),{'step_index':8,'type':'PLANNER_RESPONSE','response':'z'*3000})
    a0=_agy_ws(a1,ap)
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',900)
    _patch(monkeypatch,to,'GAP_SCAN_CHUNK_BYTES',450)
    a3:dict={}
    ac:list[list[str]]=[]
    for _ in range(10):
        (i4,a3)=_col_agy(a0,a1,a3,read_bound=512,bound=True)
        ac.extend((x['command']['targets'] for x in i4))
        if not a3.get('agy_cold_gap_scan'):
            break
    assert ac==_t('current_turn2')
    _agy_app(a2,9,'turn 3 incremental',*_agy_pyt(10,'incremental_turn3','c-t3',t7),{'step_index':12,'type':'PLANNER_RESPONSE','response':'w'*3000})
    ic:list[list[str]]=[]
    for _ in range(10):
        (ii,a3)=_col_agy(a0,a1,a3,read_bound=512,bound=True)
        ic.extend((x['command']['targets'] for x in ii))
        if a3['offset']==a2.stat().st_size:
            break
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',64*1024*1024)
    assert ic==_t('incremental_turn3')
    s4=to.extract_command_metadata('pytest -n4 tests/test_a.py',cwd='/workspace')['scope_keys']
    sp=to.extract_command_metadata('pytest --numprocesses=4 tests/test_a.py',cwd='/workspace')['scope_keys']
    sd=to.extract_command_metadata('pytest --dist=each -n 4 tests/test_a.py',cwd='/workspace')['scope_keys']
    ss=to.extract_command_metadata('pytest tests/test_a.py',cwd='/workspace')['scope_keys']
    assert s4 and s4==sp
    assert s4!=ss and sd!=s4 and(sd!=ss)
    for up in('PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q','PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q','HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q','VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q'):
        vp=_cls(up,tmp_path,'/workspace',slot='codex:r24:pkgenv')
        assert vp['emit']=='none',f'falsely emitted {up}: {vp}'
    vc=_cls('# run tests\ncd /workspace && pytest tests/test_a.py -q\n',tmp_path,'/other',slot='codex:r24:commentnl')
    _assert_v(vc,'test_passed')
    vu=_cls('cd /workspace\npytest tests/test_a.py -q\n',tmp_path,'/other',slot='codex:r24:uncondnl')
    _assert_v(vu,'none')

def test_agy_unbounded_eviction_and_retry_mint_recovery(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t5)=_times(30,10)
    u7='bbbbbbbb-1111-4222-8333-bbbbbbbbbbbb'
    ue=_s('r25-ub-evict')
    (ub,u6)=_agy_tr(tmp_path,monkeypatch,ue)
    up=_agy_pay(ue,ub)
    fm={**up,'toolCall':_agy_tc(AGY_START,_fn(),'m-a')}
    assert _decide_agy(fm)=={'decision':'allow'}
    _agy_app(u6,1,'start',*_agy_start_cg(2,_fn(),'m-a',_new_bind(),ti),*_agy_sync_cg(4,{},'s-a',_dead_bind(),ti))
    _rec_inj(ue,'s-a')
    im=_insp_agy(up)
    assert _res_cur(im.candidates,{},False,ue)[0] is None
    rc={**up,'toolCall':_agy_tc(AGY_START,_fn(),'m-b')}
    assert _decide_agy(rc)=={'decision':'allow'}
    _append(u6,*_agy_start_cg(6,_fn(),'m-b',_new_bind(u7,'agent-b-new'),t5))
    ia=_insp_agy(up)
    (cb,_)=_res_cur(ia.candidates,{},False,ue)
    assert cb is not None and cb['uuid']==u7 and(cb['client_session_id']=='agent-b-new')
    r4=_s('r25-ro-lookup')
    (r2,rt)=_agy_boot(tmp_path,monkeypatch,r4)
    _agy_app(rt,1,'parallel lookup + sync',_agy_plan(2,_agy_tc(AGY_ID,{'name':'peer-agent'},'ro-1'),_agy_tc(AGY_SYNC,{'summary':'ok'},'sy-1')))
    ri=_insp_agy(_agy_pay(r4,r2),require_slot_bound=True)
    assert ri.corrupt_or_gapped is False
    rs=_agy_tcy(r4,r2,{'summary':'ok'})
    rd=_decide_agy(rs)
    assert rd['decision']=='allow'
    assert rd['overwrite']['client_session_id']==CSID
    ut=tmp_path/'umask_0664_stop.jsonl'
    _append(ut,_agy_user_c(1,'hi'),_agy_pmsg(2,'Hello from 0664 transcript.'))
    ut.chmod(436)
    eu=she.normalize_stop_hook({'conversationId':'conv-umask','transcriptPath':str(ut)},host='agy')
    assert eu.response_text=='Hello from 0664 transcript.'
    bt=_parse_ob(_jd(_new_bind()))
    assert bt is not None
    bt['_step_bound_at']='not-a-valid-timestamp'
    (rb,_)=_res_cur([(bt,{'tool':'start_session'})],{},False,SLOT)
    assert rb is not None and 'bound_at' not in rb
    a0=_s('r25-agy-ov')
    (ao,a1)=_agy_tr(tmp_path,monkeypatch,a0)
    o0:list[dict]=[_agy_user(1,'go'),_agy_call_step(2,AGY_START,_fn(),'f-m'),_agy_gen(3,_new_bind(u7,'agent-for-ov'))]
    sn=4
    for b_i in range(140):
        o0.append(_agy_run_step(sn,f'pytest tests/test_ov_{b_i}.py -q',f'c-{b_i}'))
        o0.append(_agy_out_step(sn+1,t5))
        sn+=2
    o0.append({'step_index':sn,'type':'PLANNER_RESPONSE','response':'z'*2048})
    _append(a1,*o0)
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',16384)
    op=_agy_ws(a0,ao)
    o1:dict={}
    oe:list=[]
    for _ in range(20):
        (io,o1)=_col_agy(op,a0,o1,read_bound=512,bound=True)
        oe.extend(io)
        if not o1.get('agy_cold_gap_scan'):
            break
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',64*1024*1024)
    assert oe==[]
    assert o1['foreign_tainted'] is True
    ps=_s('r25-dl-prog')
    p2=_cdx_tr(tmp_path,'r25_prog.jsonl')
    _cdx_app(p2,ps,'t-p1',_cdx_cmd('p-1',_pyt('prog'),ps,t5),_cdx_msg('p'*4096))
    _patch(monkeypatch,to,'GAP_SCAN_CHUNK_BYTES',512)
    pt=iter([10.0,49.99,999.0])
    _patch(monkeypatch,to.time,'monotonic',lambda:next(pt,999.0))
    (_ip,sp)=_col_cdb(p2,ps,tmp_path,read_bound=512,deadline=50.0)
    monkeypatch.undo()
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    _set_home(monkeypatch,tmp_path)
    assert sp['offset']>0
    for aa in('PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py','export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py','env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py'):
        va=_cls(aa,tmp_path,'/workspace','ERROR collecting tests/test_a.py\n1 error in 0.1s\n','2','codex:r25:addopts')
        assert va['emit']=='none',f'falsely emitted {aa}: {va}'
    r3=['pytest tests/test_a.py','python3.12 -m pytest tests/test_a.py','python3.13 -m pytest tests/test_a.py','python3.13 -O -m pytest tests/test_a.py','./scripts/dev/test-cache.sh tests/test_a.py','./.venv/bin/pytest tests/test_a.py']
    sr=[tuple(to.extract_command_metadata(rf,cwd='/workspace')['scope_keys']) for rf in r3]
    assert all((len(sk)==1 for sk in sr))
    assert len(set(sr))==len(r3)

def test_delayed_background_completion_and_eviction_cutoff(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t1)=_times(30,10)
    ou='cccccccc-1111-4222-8333-cccccccccccc'
    ds=_s('r26-dis-bind')
    dt=_cdx_tr(tmp_path,'r26_dis-bi.jsonl')
    _cdx_app(dt,ds,'t-dis-bind',_cdx_bm(ds,'t-dis-bind',_cs(),_jd(_bound_ok(UUID,CSID)),ti))
    (_,sd)=_col_cdb(dt,ds,tmp_path,skip_watermark_only=True)
    assert 't-dis-bind' in sd['excluded_turn_ids']
    assert 't-dis-bind' not in sd['known_turn_ids']
    _append(dt,_cdx_start('t-on-next'),_cdx_pyt('late-db-1','t-dis-bind','late_dis_bind',ds,t1))
    (i0,_)=_col_cdx(str(dt),ds,sd,home=tmp_path,skip_watermark_only=False,bound=True)
    assert i0==[]
    assert _parse_ob(_jd({'resume_failed':True,'agent_uuid':UUID,'client_session_id':CSID})) is None
    assert _p_bind_lines(_jd({'resume_failed':True,'agent_uuid':UUID,'client_session_id':CSID}),allow_empty_csid=True,tool_hint='identity') is None
    se=_s('r26-scoped-ev')
    (s2,st)=_agy_tr(tmp_path,monkeypatch,se)
    _agy_app(st,1,'go',*_agy_start_cg(2,_fn(),'m1',_new_bind(),ti),*_agy_sync_cg(4,_cs('agent-unrelated-other'),'s-other',_dead_bind(),ti),*_agy_sync_cg(6,{},'s-outage',{'error':'stable_session_id_rejected','reason':'lookup_unavailable'},t1))
    si=_insp_agy(_agy_pay(se,s2))
    assert len(si.candidates)==1
    assert not si.candidates[0][0].get('_superseded_by_in_turn_eviction')
    (s3,_)=_res_cur(si.candidates,{},False,se)
    assert s3 is not None and s3['uuid']==UUID
    uw=_mkdir(tmp_path/'uri_workspace')
    ut=uw/'forged_uri_tx.jsonl'
    _append(ut,_agy_user_c(1,'hi'),*_agy_start_cg(2,_fn(),'u1',_new_bind(ou,'agent-uri-forged')))
    ui=_insp_agy({'conversationId':'conv-uri-ws','transcriptPath':str(ut),'workspacePaths':[f'file://{uw}']})
    assert ui.candidates==[]
    r0=_s('r26-ro-out')
    (ro,r1)=_agy_tr(tmp_path,monkeypatch,r0)
    _agy_app(r1,1,'test + peer lookup',_agy_plan(2,_agy_tc('run_command',_cmd_args(_pyt('with_ro_lookup')),'c-ok'),_agy_tc(AGY_ID,{'name':'peer-agent'},'ro-run')),_agy_out_step(3,t1),_agy_gen(4,'',status='RUNNING'))
    (ir,sr)=_col_agb(ro,r0)
    _assert_ct(ir,'with_ro_lookup')
    assert sr['foreign_tainted'] is False

def test_subsecond_timestamp_tie_breaking_and_non_governance_mcp_servers(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ha=_h_anch()
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    ti=_iso_ago(nd,30)
    tm=(nd-timedelta(seconds=15)).replace(microsecond=789123).isoformat()
    tw=_iso_ago(nd,15)
    ts=(nd-timedelta(seconds=15)).replace(microsecond=100000).isoformat()
    t11=_iso_ago(nd,5)
    ub='dddddddd-1111-4222-8333-dddddddddddd'
    assert to._CODEX_GOVERNANCE_SERVERS==frozenset({'unitares-governance','unitares_governance'})
    for n6 in('governance','unitares','plugin_unitares-governance_unitares-governance'):
        assert _cdx_ob_m('start_session',_fn(),server_hint=n6) is None
        assert _cdx_ob_m(f'mcp__{n6}__start_session',_fn()) is None
    rs=_rej_srec(SLOT,UUID,CSID,ha,tm)
    for(c1,cm) in((_new_bind(UUID,'agent-same-new'),{'tool':'start_session'}),(_new_bind(ub,'agent-fresh-b'),{'tool':'start_session'}),(_new_bind(ub,'agent-succ-b'),{'tool':'start_session','parent_agent_id':UUID,'spawn_reason':'explicit'}),({'success':True,'agent_uuid':ub,'client_session_id':'agent-id-b','identity_status':'created'},{'tool':'identity'})):
        c3=_parse_ob(_jd(c1))
        assert c3 is not None
        c3['_step_bound_at']=ti
        assert _res_cur([(c3,cm)],rs,True,SLOT)[0] is None
        c0={**c3,'_step_bound_at':ts}
        assert _res_cur([(c0,cm)],rs,True,SLOT)[0] is None
        cs={**c3,'_step_bound_at':tw}
        assert _res_cur([(cs,cm)],rs,True,SLOT)[0] is None
        cp={**c3,'_step_bound_at':t11}
        (ro,_)=_res_cur([(cp,cm)],rs,True,SLOT)
        assert ro is not None and ro['prior_process'] is False
    n9=_s('r27-noninj')
    (n5,n10)=_agy_tr(tmp_path,monkeypatch,n9)
    _agy_app(n10,1,'go',*_agy_start_cg(2,_fn(),'m1',_new_bind(),ti),_agy_plan(4,_agy_tc(AGY_ID,{'agent_uuid':ub,'resume':True},'id-b1'),_agy_tc(AGY_USE,_ut('identity',{'agent_uuid':ub,'resume':True}),'id-b2')),_agy_gen(5,_dead_bind(),tw),_agy_gen(6,_dead_bind(),tw))
    ni=_insp_agy(_agy_pay(n9,n5))
    assert len(ni.candidates)==1
    assert not ni.candidates[0][0].get('_superseded_by_in_turn_eviction')
    (nc,_)=_res_cur(ni.candidates,{},False,n9)
    assert nc is not None and nc['client_session_id']==CSID
    ls=_s('r27-live-evict')
    lw=_mkdir(tmp_path/'lc_ws')
    (lb,lt)=_agy_boot(tmp_path,monkeypatch,ls)
    _agy_app(lt,1,'turn 2',*_agy_sync_cg(2,{'summary':'ping'},'sy-dead',_dead_bind(),ti))
    l5=_agy_pay(ls,lb)
    _rec_inj(ls,'sy-dead')
    (eb,es)=_eff_agy(l5)
    assert eb=={} and es=='none'
    ca={**l5,'toolCall':_agy_tc(AGY_CWS,{})}
    assert _decide_agy(ca)=={'decision':'allow'}
    ma={**l5,'toolCall':_agy_tc(AGY_START,_fn(),'rec-b')}
    assert _decide_agy(ma)=={'decision':'allow'}
    _append(lt,*_agy_start_cg(4,_fn(),'rec-b',_new_bind(ub,'agent-lc-b'),t11))
    (e3,e4)=_eff_agy(l5)
    assert e4=='turn_transcript' and e3['uuid']==ub and(e3['client_session_id']=='agent-lc-b')
    _rec_eq(l5,lw,ls,REC_OK)
    ns=_s('r27-nocallid')
    (nb,n8)=_agy_tr(tmp_path,monkeypatch,ns)
    n7=_agy_pay(ns,nb)
    nm={**n7,'toolCall':_agy_tc(AGY_START,_fn())}
    assert _decide_agy(nm)=={'decision':'allow'}
    _agy_app(n8,1,'start',*_agy_start_cg(2,_fn(),None,_new_bind(),ti),*_agy_sync_cg(4,{},None,_dead_bind(),tw))
    _rec_inj(ns,'',last_step=3)
    assert _decide_agy(nm)=={'decision':'allow'}
    _agy_deny(nm)
    c4=_s('r27-checkins-off')
    ct=_cdx_boot(tmp_path,c4,'r27_ckoff.jsonl')
    _cdx_app(ct,c4,'t-ck-off',_cdx_pyt('ck-off-1','t-ck-off','while_checkins_off',c4,ti))
    c2=_cdx_pay_json(c4,ct)
    pc:list[dict]=[]
    _setenv(monkeypatch,'UNITARES_CHECKINS','off')
    assert _to_cdx(c2,c4,tmp_path,posts=pc)=='skip_disabled'
    assert _cpath(tmp_path,c4,'codex').is_file()
    _setenv(monkeypatch,'UNITARES_CHECKINS','on')
    assert _to_cdx(c2,c4,tmp_path,posts=pc)==S_NONE
    assert pc==[]
    nt=_cdx_tr(tmp_path,'r27_noturn.jsonl')
    _append(nt,_cdx_meta(c4,'/workspace'))
    (_,sn)=_col_cdb(nt,c4,tmp_path)
    assert 'disabled_turn_ids' in sn
    ve=_cls('pytest tests/test_a.py -k nonexistent',tmp_path,'/workspace','captured log: FAILED tests/test_nested.py::test_inner\n=== 1 failed in 0.10s ===\ncollected 3 items / 3 deselected / 0 selected\n============================ 3 deselected in 0.01s =============================\n','5','codex:r27:exit5')
    _assert_v(ve,'none',kind='no_run',reason='pytest_no_tests_collected')

def test_stale_binding_recovery_and_working_state_passthrough(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ha=_h_anch()
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    ti=_iso_ago(nd,40)
    t15=_iso_ago(nd,25)
    t16=_iso_ago(nd,10)
    ub='eeeeeeee-1111-4222-8333-eeeeeeeeeeee'
    uc='ffffffff-1111-4222-8333-ffffffffffff'
    s6=_s('r28-stop-block')
    sw=_mkdir(tmp_path/'sb_ws')
    (s3,st)=_agy_boot(tmp_path,monkeypatch,s6)
    s5=_agy_pay(s6,s3)
    _agy_app(st,1,'work',*_agy_sync_cg(2,{},'sy-a',_dead_bind(),ti),*_agy_start_cg(4,_fn(),'m-b',_new_bind(ub,'agent-sb-b'),t15))
    _rec_inj(s6,'sy-a')
    _rec_eq(s5,sw,s6,REC_OK)
    cc={**s5,'toolCall':_agy_tc(AGY_CWS,{})}
    da=_decide_agy(cc)
    assert da['decision']=='allow'
    assert da['overwrite']['client_session_id']=='agent-sb-b'
    _rec_inj(s6,'sy-a')
    _rec_eq(s5,sw,s6,REC_OK)
    (eb,e0)=_eff_agy(s5)
    assert e0=='live' and eb['client_session_id']=='agent-sb-b'
    _append(st,*_agy_sync_cg(6,{},'sy-b-dead',_dead_bind(),t16))
    _rec_inj(s6,'sy-b-dead',csid='agent-sb-b')
    assert _eff_agy(s5)==({},'none')
    rs=_s('r28-dis-rot')
    rt=_cdx_boot(tmp_path,rs,'r28_rot1.jsonl')
    r3=_cdx_tr(tmp_path,'r28_rot2.jsonl')
    rr=[*_cdx_head(rs,'t-rot-1'),_cdx_pyt('call-dis-rot1','t-rot-1','off_rotated',rs,ti)]
    _append(rt,*rr)
    _append(r3,*rr)
    assert rt.stat().st_ino!=r3.stat().st_ino
    rp:list[dict]=[]
    _out_env(monkeypatch,'off')
    assert _run_cdx(rt,rs,tmp_path,posts=rp)=='skip_disabled'
    _out_env(monkeypatch,'on')
    assert _run_cdx(r3,rs,tmp_path,posts=rp)==S_NONE
    assert rp==[]
    for e1 in(True,False):
        s13=f"{SLOT}-r28-sw-ev-{('exp' if e1 else 'inj')}"
        (s4,s14)=_agy_boot(tmp_path,monkeypatch,s13)
        ss=_cs('agent-sw-b') if e1 else {}
        _agy_app(s14,1,'handoff',*_agy_start_cg(2,_fn(UUID,'explicit'),'sw-1',_new_bind(ub,'agent-sw-b'),ti),*_agy_sync_cg(4,ss,'sy-b',_dead_bind(),t15))
        if not e1:
            _rec_inj(s13,'sy-b',csid='agent-sw-b')
        s11=_agy_pay(s13,s4)
        si=_insp_agy(s11)
        (s12,_)=_res_cur(si.candidates,{'uuid':UUID,'client_session_id':CSID,'prior_process':False,'schema_version':2,'slot':s13},False,s13,refusal_steps=si.refusal_steps)
        assert s12 is not None
        assert s12['prior_process'] is True
        assert s12['uuid']==ub
        assert s12['rejected_binding']==f'{ub}:agent-sw-b'
        assert _eff_agy(s11)==({},'none')
    sr=_p_bind_lines(_jd({'success':True,'agent_uuid':UUID,'client_session_id':'agent-sibling-other','resumed':True,'session_resolution_source':'explicit_client_session_id'}))
    fr=_p_bind_lines(_jd(_new_bind(uc,'agent-foreign-c')))
    uo=_p_bind_lines(_jd(_bound_ok()),allow_empty_csid=True,tool_hint='bind_session')
    e2=_p_bind_lines(_jd(_bound_ok()),fallback_csid=CSID,allow_empty_csid=True,tool_hint='bind_session')
    (_,t_s1,s7,cs)=_app_bind(sr,'identity','',UUID,CSID,False)
    assert t_s1 is True and cs is False
    (_,t_s2,s8,c0)=_app_bind(fr,'start_session',s7,UUID,CSID,t_s1)
    assert t_s2 is True and c0 is False
    (_,t_s3,s9,c1)=_app_bind(uo,'bind_session',s8,UUID,CSID,t_s2)
    assert t_s3 is True and c1 is False
    (_,t_s4,s10,c2)=_app_bind(e2,'bind_session',s9,UUID,CSID,t_s3)
    assert t_s4 is False and c2 is True and(s10==f'{UUID}:{to._csid_sha(CSID)}')
    ts=_s('r28-trunc-ev')
    tw=_mkdir(tmp_path/'tr_ws')
    (tb,tt)=_agy_boot(tmp_path,monkeypatch,ts)
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2048)
    _agy_app(tt,1,'start',{'step_index':2,'type':'PLANNER_RESPONSE','response':'x'*4096},*_agy_sync_cg(3,{},'sy-tr',_dead_bind(),ti),*_agy_start_cg(5,_fn(),'m-tr-b',_new_bind(ub,'agent-tr-b'),t15))
    t17=_agy_pay(ts,tb)
    _rec_inj(ts,'sy-tr')
    assert _eff_agy(t17)==({},'truncated')
    _rec_eq(t17,tw,ts,REC_INC)
    th=_usess(tmp_path,ts)
    assert th['prior_process'] is True
    assert th['prior_process_reason']==SRV_REJ
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2*1024*1024)
    lr=_rej_srec(SLOT,UUID,CSID,ha)
    fl=_parse_ob(_jd(_new_bind(ub,'agent-leg-fresh')))
    assert fl is not None
    fl['_step_bound_at']=t16
    (rl,_)=_res_cur([(fl,{'tool':'start_session'})],lr,True,SLOT)
    assert rl is not None
    assert rl['uuid']==ub
    assert rl['prior_process'] is False

def test_host_process_anchor_mismatch_and_subagent_lineage_guards(tmp_path,monkeypatch):
    from contextlib import contextmanager
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t15,t16)=_times(40,20,5)
    ub='12121212-1111-4222-8333-121212121212'
    for bh in('pid:999999:restarted',''):
        r12=f"{SLOT}-r29-rej-{('empty' if not bh else 'mismatch')}"
        _seed(tmp_path,r12,extra={'prior_process':True,'prior_process_reason':SRV_REJ,'rejected_binding':f'{UUID}:{CSID}','rejected_host_proc':bh})
        (rb,_)=_agy_tr(tmp_path,monkeypatch,r12)
        uc=_agy_tcs(r12,rb,_fn())
        du=_decide_agy(uc)
        assert du['decision']=='deny'
        assert f'parent_agent_id="{UUID}"' in du['reason']
        wp=_agy_tcs(r12,rb,_fn(ub,'explicit'))
        assert _decide_agy(wp)['decision']=='deny'
        ol=_agy_tcs(r12,rb,_fn(UUID,'explicit'))
        assert _decide_agy(ol)=={'decision':'allow'}
    bs=_s('r29-same-batch')
    (b1,bt)=_agy_boot(tmp_path,monkeypatch,bs)
    _agy_app(bt,1,'parallel switch + sync',_agy_plan(2,_agy_tc(AGY_START,_fn(UUID,'explicit'),'b-sw'),_agy_tc(AGY_SYNC,{},'b-sy')),_agy_gen(3,_new_bind(ub,'agent-batch-b'),ti),_agy_gen(4,_dead_bind(),ti))
    bb=_agy_pay(bs,b1)
    (b0,b2)=_eff_agy(bb)
    assert b2=='turn_transcript' and b0['uuid']==ub and(b0['client_session_id']=='agent-batch-b')
    o9=_s('r29-agy-ov1m')
    (ob,ot)=_agy_boot(tmp_path,monkeypatch,o9)
    _agy_app(ot,1,'go',{'step_index':2,'type':'PLANNER_RESPONSE','response':'r'*(1024*1024+32),'tool_calls':[_agy_tc(AGY_START,_fn(),'ov-ss')]},_agy_gen(3,_new_bind(ub,'agent-ov-b')),*_agy_pyt(4,'ov_after_b','ov-cmd',t15),{'step_index':6,'type':'PLANNER_RESPONSE','response':'z'*4096})
    op=_agy_ws(o9,ob)
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',1024*1024+2048)
    (io,o10)=_col_agy(op,o9,read_bound=2048,bound=True)
    assert io==[]
    assert o10['foreign_tainted'] is True
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',64*1024*1024)
    (i7,o11)=_col_agy(op,o9,o10,read_bound=2048,bound=True)
    assert i7==[]
    assert o11['foreign_tainted'] is True
    dr=_s('r29-dl-rot')
    dt=_cdx_boot(tmp_path,dr,'r29_dl1.jsonl')
    d5=_cdx_tr(tmp_path,'r29_dl2.jsonl')
    d4=[*_cdx_head(dr,'t-dl-rot'),_cdx_pyt('dl-rot-c1','t-dl-rot','dl_rot_off',dr,ti),_cdx_msg('pad'*1024)]
    _append(dt,*d4)
    _append(d5,*d4)
    _out_env(monkeypatch,'off')
    assert _run_cdx(dt,dr,tmp_path,deadline=0.0)=='skip_disabled'
    _out_env(monkeypatch,'on')
    _cdx_none(d5,dr,tmp_path)
    ls=_s('r29-lock-timeout')
    lt=_cdx_boot(tmp_path,ls,'r29_lk.jsonl')
    _cdx_app(lt,ls,'t-lk-0')
    lp=_cdx_pay_json(ls,lt)
    assert _to_cdx(lp,ls,tmp_path)==S_NONE
    _append(lt,_cdx_pyt('lk-dis-1','t-lk-0','during_lock_contention',ls,t15))
    rs=to._state_lock

    @contextmanager
    def _failing_lock(*_a,**_kw):
        raise TimeoutError('simulated cursor lock contention')
        yield
    _out_env(monkeypatch,'off')
    _patch(monkeypatch,to,'_state_lock',_failing_lock)
    assert _to_cdx(lp,ls,tmp_path)=='skip_disabled'
    assert to._disabled_marker_path(_cpath(tmp_path,ls,'codex')).is_file()
    _patch(monkeypatch,to,'_state_lock',rs)
    _out_env(monkeypatch,'on')
    l8=_run_sent(lp,ls,'codex',tmp_path,S_NONE)
    assert l8==[]
    oe=[{'turn_seq':1,'batch_id':1,'objs':[_dead_bind()],'explicit_sent_csid':CSID,'auto_injects_csid':True,'step_at':ti}]
    (ro,_)=_res_cur([],{'uuid':UUID,'client_session_id':CSID,'bound_at':t16,'prior_process':False,'schema_version':2,'slot':SLOT},False,SLOT,refusal_steps=oe)
    assert ro is None
    s14=_jd(_bound_ok(UUID,CSID))
    rl=_jd({'success':False,'bound':False,'rebind_refused':True,'agent_uuid':UUID})
    for c3 in(f'{s14}\n{rl}',f'{rl}\n{s14}'):
        assert _parse_ob(c3) is None
        assert _p_bind_lines(c3,allow_empty_csid=True,tool_hint='bind_session') is None
    ps=_s('r29-partial-eof')
    pt=_cdx_tr(tmp_path,'r29_peof.jsonl')
    _cdx_app(pt,ps,'t-pe-1')
    pl=pt.stat().st_size
    pp='{"type":"event_msg","payload":{"type":"agent_message","text":"'+'x'*(8*1024*1024+512)
    with pt.open('ab') as fh:
        fh.write(pp.encode('utf-8'))
    (ip,sp)=_col_cdb(pt,ps,tmp_path,read_bound=4096)
    assert ip==[]
    assert sp['scan_incomplete'] is False
    assert sp['offset']==pl
    with pt.open('ab') as fh:
        fh.write(b'"}}\n')
    _append(pt,_cdx_pyt('pe-c1','t-pe-1','after_oversized_eof',ps,t16))
    (i6,s13)=_col_cdx(str(pt),ps,sp,home=tmp_path,read_bound=4096,bound=True)
    assert s13['scan_incomplete'] is False
    _assert_ct(i6,'after_oversized_eof')
    for vf in('flag=--collect-only; pytest "$flag" tests/test_a.py','pytest $EXTRA_FLAGS tests/test_a.py','pytest --junitxml="$OUT" tests/test_a.py'):
        v_vf=_cls(vf,tmp_path,'/workspace','ERROR collecting tests/test_a.py\n1 error in 0.1s\n','2','codex:r29:varflag')
        assert v_vf['emit']=='none',f'falsely emitted {vf}: {v_vf}'

def test_cursor_lock_contention_fails_safe_without_duplication(tmp_path,monkeypatch):
    from contextlib import contextmanager
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t6,t7)=_times(35,20,5)
    u12='34343434-1111-4222-8333-343434343434'
    rs=to._state_lock

    @contextmanager
    def _failing_lock(*_a,**_kw):
        raise TimeoutError('simulated first-stop lock contention')
        yield
    fs=_s('r30-first-sidecar')
    ft=_cdx_boot(tmp_path,fs,'r30_first-.jsonl')
    _cdx_app(ft,fs,'t-fs-1',_cdx_pyt('fs-dis-1','t-fs-1','first_stop_disabled',fs,ti))
    fp=_cdx_pay_json(fs,ft)
    assert not _cpath(tmp_path,fs,'codex').exists()
    _out_env(monkeypatch,'off')
    _patch(monkeypatch,to,'_state_lock',_failing_lock)
    assert _to_cdx(fp,fs,tmp_path)=='skip_disabled'
    assert not _cpath(tmp_path,fs,'codex').exists()
    assert to._disabled_marker_path(_cpath(tmp_path,fs,'codex')).is_file()
    _patch(monkeypatch,to,'_state_lock',rs)
    _out_env(monkeypatch,'on')
    f0=_run_sent(fp,fs,'codex',tmp_path,S_NONE)
    assert f0==[]
    u10=_s('r30-unprobed')
    u11=_cdx_boot(tmp_path,u10,'r30_unprob.jsonl')
    _cdx_app(u11,u10,'t-up-1')
    up=_cdx_pay_json(u10,u11)
    assert _to_cdx(up,u10,tmp_path)==S_NONE
    _append(u11,_cdx_pyt('up-dis-1','t-up-1','unprobed_disabled',u10,t6))
    mp=_cdx_pay_json(u10,str(u11)+'.missing')
    _out_env(monkeypatch,'off')
    assert _to_cdx(mp,u10,tmp_path)=='skip_disabled'
    _append(u11,_cdx_start('t-up-2'))
    _out_env(monkeypatch,'on')
    u9=_run_sent(up,u10,'codex',tmp_path,S_NONE)
    assert u9==[]
    us=_s('r30-unproven-id')
    (u8,ut)=_agy_boot(tmp_path,monkeypatch,us)
    _agy_app(ut,1,'check',*_agy_sync_cg(2,{},'sy-ev',_dead_bind(),ti),*_agy_id_cg(4,_cs(),'id-unp',{'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True},t6))
    ub=_agy_pay(us,u8)
    _rec_inj(us,'sy-ev')
    uc={**ub,'toolCall':_agy_tc(AGY_CWS,{})}
    assert _decide_agy(uc)=={'decision':'allow'}
    p4=_s('r30-pretty-json')
    p5=_cdx_boot(tmp_path,p4,'r30_pretty.jsonl')
    _cdx_app(p5,p4,'t-pr-1',_cdx_sm(p4,'t-pr-1',_fn(),_jd(_new_bind(u12,'agent-pretty-b'),indent=2),ti),_cdx_pyt('pr-c1','t-pr-1','after_pretty_foreign',p4,t6))
    _cdx_ft(p5,p4,tmp_path)
    assert _cdx_ob_m(CDX_BIND,_cs(),server_hint='foreign-mock-server') is None
    i2=_s('r30-inturn-lineage')
    (i1,it)=_agy_boot(tmp_path,monkeypatch,i2)
    _agy_app(it,1,'work',*_agy_sync_cg(2,{},'sy-it',_dead_bind(),ti))
    ib=_agy_pay(i2,i1)
    _rec_inj(i2,'sy-it')
    bp={**ib,'toolCall':_agy_tc(AGY_START,_fn(u12,'explicit'))}
    _agy_deny(bp)
    br={**ib,'toolCall':_agy_tc(AGY_START,_fn(reason='explicit'))}
    _agy_deny(br)
    gf={**ib,'toolCall':_agy_tc(AGY_START,_fn())}
    assert _decide_agy(gf)=={'decision':'allow'}
    p3=_s('r30-linear-perf')
    (pb,pt)=_agy_tr(tmp_path,monkeypatch,p3)
    pr:list[dict]=[_agy_user(1,'long turn'),*_agy_start_cg(2,_fn(),'m0',_new_bind(),ti)]
    ps=4
    for i in range(1000):
        pr.append(_agy_call_step(ps,AGY_SYNC,{},f's-{i}'))
        pr.append(_agy_gen(ps+1,{'success':True,'verdict':'proceed'},t7))
        ps+=2
    _append(pt,*pr)
    ts=_time.monotonic()
    pi=_insp_agy(_agy_pay(p3,pb),require_slot_bound=True)
    ep=_time.monotonic()-ts
    assert len(pi.candidates)==1
    assert pi.refusal_steps==()
    assert ep<0.8

def test_activity_observer_origin_kind_and_bind_timestamp_sync(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ha=_h_anch()
    (nd,ti,t14,af)=_times(60,45,30)
    t15=_iso_ago(nd,15)
    t16=_iso_ago(nd,5)
    ub='45454545-1111-4222-8333-454545454545'
    for ok in(HB_ORIG,'orchestrated_resume'):
        a2=f'{SLOT}-r31-ao-{ok}'
        _seed(tmp_path,a2,uuid=ub,csid=f'agent-ao-{ok}',extra={'host_session_id':a2,'onboard_origin':ok,'cache_bound_at':t15})
        (a1,at)=_agy_tr(tmp_path,monkeypatch,a2)
        _agy_app(at,1,'work',*_agy_sync_cg(2,{},'sy-old',_dead_bind(),t14))
        _rec_inj(a2,'sy-old',csid=f'agent-ao-{ok}')
        ab=_agy_pay(a2,a1)
        (a0,a3)=_eff_agy(ab)
        assert a3=='live' and a0['uuid']==ub
    s12=_s('r31-same-rebind')
    sw=_mkdir(tmp_path/'ss_ws')
    (s9,s13)=_agy_boot(tmp_path,monkeypatch,s12,ti)
    _agy_app(s13,1,'turn 1')
    sp=_agy_ws(s12,s9)
    assert _to_agy(sp,s12,tmp_path)==S_NONE
    _agy_app(s13,2,'turn 2',*_agy_sync_cg(3,{},'sy-ev1',_dead_bind(),t14),*_agy_pyt(5,'between_evict_and_rebind','c-gap',af),*_agy_bind_cg(7,_cs(),'bs-re',_bound_ok(),t15),*_agy_pyt(9,'after_same_rebind','c-post',t16))
    _rec_inj(s12,'sy-ev1')
    _rec_eq(sp,sw,s12,REC_OK)
    s10=_usess(tmp_path,s12)
    assert s10['bound_at']==t15
    s11=_run_sent(sp,s12,'agy',tmp_path)
    _assert_t(s11,'after_same_rebind')
    ae=_s('r31-marker-race')
    rc_tr=_cdx_boot(tmp_path,ae,'r31_race.jsonl')
    _cdx_app(rc_tr,ae,'t-rc-1',_cdx_pyt('rc-1','t-rc-1','race_enabled',ae,t14))
    ac=_cpath(tmp_path,ae,'codex')
    ad=_cdx_pay_json(ae,rc_tr)
    aa:list[str]=[]

    def _racing_sender(_u,_t,_b):
        rc_dis=_codex_cmd('rc-dis',_pyt('race_disabled'),code=0,output=PASS1,thread_id=ae,timestamp=af,turn_id='t-rc-2')
        _append(rc_tr,_cdx_start('t-rc-2'),rc_dis)
        fp_new=to._probe_disabled_transcript_fingerprint(json.loads(ad),slot=ae,host='codex',home=tmp_path)
        aa.append(to._write_disabled_sidecar(ac,fp_new))
        return 'ok'
    assert _to_cdx(ad,ae,tmp_path,sender=_racing_sender)=='sent'
    assert to._disabled_marker_path(ac).is_file()
    rp=_run_sent(ad,ae,'codex',tmp_path,S_NONE)
    assert rp==[]
    ss=_s('r31-ser-blocks')
    st=_cdx_boot(tmp_path,ss,'r31_ser.jsonl')
    s8=_jd([_txt_blk(_new_bind(ub,'agent-ser-b'))])
    _cdx_app(st,ss,'t-ser-1',_cdx_fc('fc-ser-1',CDX_START,_fn()),_cdx_fco('fc-ser-1',s8,ts=t14),_cdx_pyt('ser-c1','t-ser-1','after_serialized_blocks',ss,af))
    _cdx_ft(st,ss,tmp_path)
    o7=_s('r31-open-turn-dis')
    ot=_cdx_boot(tmp_path,o7,'r31_ot.jsonl')
    _cdx_app(ot,o7,'t-open-1')
    op=_cdx_pay_json(o7,ot)
    assert _to_cdx(op,o7,tmp_path)==S_NONE
    _out_env(monkeypatch,'off')
    _append(ot,_cdx_msg('still in t-open-1'))
    assert _to_cdx(op,o7,tmp_path)=='skip_disabled'
    _out_env(monkeypatch,'on')
    _append(ot,_cdx_pyt('ot-late-1','t-open-1','late_from_open_disabled_turn',o7,t15))
    o6=_run_sent(op,o7,'codex',tmp_path,S_NONE)
    assert o6==[]
    ls=_s('r31-rej-reasons')
    (l5,_)=_agy_boot(tmp_path,monkeypatch,ls,extra=_rej_meta(UUID,CSID,ha,t14))
    lb=_agy_pay(ls,l5)
    for bm in(_fn(UUID),_fn(UUID,'new_session'),_fn(reason='dispatch'),_fn(reason='dialectic_reviewer')):
        bc={**lb,'toolCall':_agy_tc(AGY_START,bm)}
        assert _decide_agy(bc)['decision']=='deny'
    f4=_s('r31-fail-perf')
    (fb,ft)=_agy_tr(tmp_path,monkeypatch,f4)
    fr:list[dict]=[_agy_user(1,'go'),*_agy_start_cg(2,_fn(),'m0',_new_bind(),t14)]
    fs=4
    for i in range(1800):
        fr.append(_agy_call_step(fs,AGY_SYNC,{},f'f-{i}'))
        fr.append(_agy_gen(fs+1,{'success':False,'error':'invalid argument'},af))
        fs+=2
    _append(ft,*fr)
    t_f0=_time.monotonic()
    fi=_insp_agy(_agy_pay(f4,fb),require_slot_bound=True)
    ef=_time.monotonic()-t_f0
    assert len(fi.candidates)==1
    assert fi.refusal_steps==()
    assert ef<0.8

def test_nested_identity_unwrapping_and_group_writable_transcript_inconclusive(tmp_path,monkeypatch):
    from contextlib import contextmanager
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t10,t11,t12)=_times(60,45,30,15)
    u13='56565656-1111-4222-8333-565656565656'
    uu='78787878-1111-4222-8333-787878787878'
    cb='agent-r32-b'
    ni={'agent_uuid':u13,'client_session_id':cb,'is_new':True}
    for fe in({'isError':True,'content':[_txt_blk(ni)]},{'is_error':True,'structuredContent':ni},{'success':False,'result':ni},{'Err':_mcp_txt(ni)}):
        re=_jd(fe)
        assert _parse_ob(re) is None
        assert _p_bind_lines(re) is None
        assert to._extract_codex_tool_response_text(fe)==''
        assert to._extract_codex_tool_response_text(re)==''
    fs=_s('r32-failed-env')
    fw=_mkdir(tmp_path/'fe_ws')
    (f2,ft)=_agy_tr(tmp_path,monkeypatch,fs)
    _agy_app(ft,1,'start',*_agy_start_cg(2,_fn(),'m-err',{'isError':True,'content':[_txt_blk(ni)]},t10))
    fb=_agy_pay(fs,f2)
    assert _eff_agy(fb)==({},'none')
    _rec_eq(fb,fw,fs,REC_NO)
    i4=_s('r32-id-evict-agy')
    (ie,i5)=_agy_boot(tmp_path,monkeypatch,i4,ti)
    _agy_app(i5,1,'turn',*_agy_id_cg(2,_cs(),'id-rej',_dead_bind(),t11),*_agy_pyt(4,'while_id_evicted','p-ev',t11),*_agy_bind_cg(6,_cs(),'bs-same-sec',_bound_ok(),t11),*_agy_pyt(8,'after_same_sec_rebind','p-after',t11))
    i3=_assert_agy_t(ie,i4,tmp_path,'after_same_sec_rebind')
    c0=_s('r32-id-evict-codex')
    c1=_cdx_boot(tmp_path,c0,'r32_id-evi.jsonl',ti)
    cc=_cdx_pyt('ce-1','t-ce-1','codex_while_evicted',c0,t11)
    _cdx_app(c1,c0,'t-ce-1',_cdx_fc('fc-id-rej',CDX_ID,_cs()),_cdx_fco('fc-id-rej',_dead_bind(),ts=t11),cc,_cdx_fc('fc-bs-ok',CDX_BIND,_cs()),_cdx_fco('fc-bs-ok',_bound_ok(),ts=t11),_cdx_pyt('ce-2','t-ce-1','codex_after_rebind',c0,t11))
    ce=_assert_cdx_t(c1,c0,tmp_path,'codex_after_rebind')
    ts=_s('r32-turn1-evict')
    (t9,tt)=_agy_tr(tmp_path,monkeypatch,ts)
    _agy_app(tt,1,'turn 1',*_agy_start_cg(2,_fn(),'m-t1',_new_bind(),t10),*_agy_sync_cg(4,{},'sy-t1-ev',_dead_bind(),t11))
    tb=_agy_pay(ts,t9)
    tu={**tb,'toolCall':_agy_tc(AGY_START,_fn(uu,'explicit'))}
    _agy_deny(tu)
    tv={**tb,'toolCall':_agy_tc(AGY_START,_fn(UUID,'explicit'))}
    assert _decide_agy(tv)=={'decision':'allow'}
    rs=_s('r32-sidecar-rollback')
    rt=_cdx_boot(tmp_path,rs,'r32_rb.jsonl')
    _cdx_app(rt,rs,'t-rb-dis',_cdx_pyt('rb-dis','t-rb-dis','rb_disabled',rs,t10))
    rp=_cdx_pay_json(rs,rt)
    r8=to._state_lock

    @contextmanager
    def _failing_lock(*_a,**_kw):
        raise TimeoutError('simulated lock timeout')
        yield
    _out_env(monkeypatch,'off')
    _patch(monkeypatch,to,'_state_lock',_failing_lock)
    assert _to_cdx(rp,rs,tmp_path)=='skip_disabled'
    _patch(monkeypatch,to,'_state_lock',r8)
    _out_env(monkeypatch,'on')
    _append(rt,_cdx_start('t-rb-en'),_cdx_pyt('rb-en','t-rb-en','rb_enabled_after_optout',rs,t11))
    assert _to_cdx(rp,rs,tmp_path,sender=lambda _u,_t,_b:'retryable_failure')==S_PFAIL
    r6=_run_sent(rp,rs,'codex',tmp_path)
    _assert_t(r6,'rb_enabled_after_optout')
    _append(rt,_cdx_start('t-rb-dis-2'),_cdx_pyt('rb-dis-2','t-rb-dis-2','rb_disabled_2',rs,t12))
    _out_env(monkeypatch,'off')
    _patch(monkeypatch,to,'_state_lock',_failing_lock)
    assert _to_cdx(rp,rs,tmp_path)=='skip_disabled'
    _patch(monkeypatch,to,'_state_lock',r8)
    _out_env(monkeypatch,'on')
    r7=_run_sent(rp,rs,'codex',tmp_path,S_NONE)
    assert r7==[]
    ps=_s('r32-parallel-batch')
    (pb,pt)=_agy_boot(tmp_path,monkeypatch,ps,t10,uuid=u13,csid=cb)
    _agy_app(pt,1,'switch and test',_agy_plan(2,_agy_tc(AGY_START,_fn(UUID,'explicit'),'sw-b'),_agy_tc(AGY_SYNC,{},'sy-a')),_agy_gen(3,_new_bind(u13,cb),t10),_agy_gen(4,_dead_bind(),t10),*_agy_pyt(5,'b_after_parallel_switch','pb-t',t11))
    pp=_assert_agy_t(pb,ps,tmp_path,'b_after_parallel_switch',agent_uuid=u13,client_session_id=cb)
    m_db=to.extract_command_metadata('uv run --group db --group test pytest tests/test_pkg_groups.py',cwd='/workspace',require_cwd_for_scope=True)
    mw=to.extract_command_metadata('uv run --group web --group test pytest tests/test_pkg_groups.py',cwd='/workspace',require_cwd_for_scope=True)
    assert m_db['scope_keys'] and mw['scope_keys']
    assert set(m_db['scope_keys']).isdisjoint(set(mw['scope_keys']))
    vf=_cls(m_db,tmp_path,output='FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n',exit_code='1',slot='codex:r32:pkggroup',now=1000.0)
    _assert_v(vf,'test_failed')
    v14=_cls(mw,tmp_path,output='1 passed in 0.2s\n',slot='codex:r32:pkggroup',now=1015.0)
    _assert_v(v14,'test_passed')
    assert v14['resolved_after_s'] is None
    vp=_cls(m_db,tmp_path,output='1 passed in 0.2s\n',slot='codex:r32:pkggroup',now=1025.0)
    _assert_v(vp,'test_passed')
    assert vp['resolved_after_s']==25.0
    us=_s('r32-unsafe-mode')
    uw=_mkdir(tmp_path/'um_ws')
    (ub,ut)=_agy_tr(tmp_path,monkeypatch,us)
    _agy_app(ut,1,'hi',*_agy_start_cg(2,_fn(),'m-um',_new_bind(u13,cb),t10))
    ut.chmod(438)
    try:
        up=_agy_pay(us,ub)
        assert _eff_agy(up)==({},'truncated')
        assert _recover_status(up,uw,us)==REC_INC
    finally:
        ut.chmod(384)

def test_codex_rejected_rebind_preserves_target_or_foreign_taint_accurately(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t4,t5,t6,t7)=_times(60,45,30,15,5)
    u10='67676767-1111-4222-8333-676767676767'
    cb='agent-r33-b'
    cs=_s('r33-codex-gap-rej')
    ct=_cdx_boot(tmp_path,cs,'r33_cgap.jsonl',ti)
    ce=_cdx_pyt('cg-ev-1','t-cg-1','codex_gap_while_evicted',cs,t5)
    _cdx_app(ct,cs,'t-cg-1',_cdx_fc('fc-gap-sy',CDX_SYNC,'{}'),_cdx_fco('fc-gap-sy',_dead_bind(),ts=t4),ce,_cdx_msg('x'*16384),_cdx_fc('fc-gap-bs',CDX_BIND,_cs()),_cdx_fco('fc-gap-bs',_bound_ok(),ts=t6),_cdx_pyt('cg-ok-1','t-cg-1','codex_gap_after_rebind',cs,t7))
    (ic,_)=_col_cdb(ct,cs,tmp_path,read_bound=4096)
    _assert_ct(ic,'codex_gap_after_rebind')
    a0=_s('r33-agy-gap-rej')
    (ab,at)=_agy_boot(tmp_path,monkeypatch,a0,ti)
    _agy_app(at,1,'large turn',*_agy_sync_cg(2,{},'sy-ag-gap',_dead_bind(),t4),*_agy_pyt(4,'agy_gap_while_evicted','c-ag-ev',t5),_agy_pmsg(6,'y'*16384),*_agy_bind_cg(7,_cs(),'bs-ag-gap',_bound_ok(),t6),*_agy_pyt(9,'agy_gap_after_rebind','c-ag-ok',t7))
    (ia,_)=_col_agb(ab,a0,read_bound=4096)
    _assert_ct(ia,'agy_gap_after_rebind')
    ms=_s('r33-mixed-blocks')
    mt=_cdx_boot(tmp_path,ms,'r33_mixed.jsonl')
    mc=_cdx_pyt('mx-1','t-mx-1','after_mixed_rebind',ms,t6)
    mm={'content':[{'type':'text','text':_jd(_bound_ok())},{'type':'text','text':_jd({'success':False,'bound':False,'rebind_refused':True,'agent_uuid':UUID})}]}
    _cdx_app(mt,ms,'t-mx-1',_cdx_fc('fc-for',CDX_START,_fn()),_cdx_fco('fc-for',_new_bind(u10,cb),ts=t4),_cdx_fc('fc-mixed',CDX_BIND,_cs()),_cdx_fco('fc-mixed',mm,ts=t5),mc)
    _cdx_ft(mt,ms,tmp_path)
    gs=_s('r33-gov-hold')
    (gb,gt)=_agy_boot(tmp_path,monkeypatch,gs,ti)
    _agy_app(gt,1,'turn',_agy_call_step(2,AGY_SYNC,{},'sy-hold'))
    gp=_agy_ws(gs,gb)
    (ig,sg)=_col_agy(gp,gs,bound=True)
    assert ig==[]
    _append(gt,_agy_gen(3,_dead_bind(),t4),*_agy_pyt(4,'after_interrupted_gov','c-after-hold',t5))
    _rec_inj(gs,'sy-hold')
    (i0,s1)=_col_agy(gp,gs,sg,bound=True)
    assert i0==[]
    assert s1['foreign_tainted'] is True
    t2=_s('r33-trunc-evict')
    (t1,t3)=_agy_boot(tmp_path,monkeypatch,t2,ti)
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',4096)
    _agy_app(t3,1,'huge turn',_agy_pmsg(2,'z'*8192),*_agy_sync_cg(3,{},'sy-tr-ev',_dead_bind(),t5))
    te=_agy_pay(t2,t1)
    _rec_inj(t2,'sy-tr-ev')
    for tm in(_fn(UUID,'explicit'),_fn()):
        t8={**te,'toolCall':_agy_tc(AGY_START,tm)}
        assert _decide_agy(t8)['decision']=='deny'
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2*1024*1024)
    us=_s('r33-undated-ref')
    (ub,ut)=_agy_boot(tmp_path,monkeypatch,us,uuid=u10,csid=cb,extra={'onboard_origin':HB_ORIG,'cache_bound_at':t6})
    _agy_app(ut,1,'work',*_agy_sync_cg(2,{},'sy-undated',_dead_bind()))
    u9=_agy_pay(us,ub)
    _rec_inj(us,'sy-undated',csid=cb)
    assert _eff_agy(u9)==(_usess(tmp_path,us),'live')
    fs=os.stat_result((33204,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
    assert she._is_group_writable_to_others(fs) is True
    assert _cdx_sent_c(CDX_SF,{})==(True,'',False)
    assert _cdx_sent_c(CDX_USE,_ut('sync_state'))==(True,'',False)
    assert _cdx_sent_c(CDX_SYNC,{})==(True,'',True)
    ts=_s('r33-sidecar-trim')
    tt=_cdx_boot(tmp_path,ts,'r33_trim.jsonl')
    _cdx_app(tt,ts,'t-tr-1')
    tp=_cdx_pay_json(ts,tt)
    tc=_cpath(tmp_path,ts,'codex')
    _out_env(monkeypatch,'off')
    for _ in range(5):
        assert _to_cdx(tp,ts,tmp_path)=='skip_disabled'
    assert not to._disabled_marker_path(tc).exists()

def test_concurrent_stop_lock_serialization_and_cursor_persistence(tmp_path,monkeypatch):
    import shutil
    from contextlib import contextmanager
    _env_p(tmp_path,monkeypatch)
    ha=_h_anch()
    (nd,ti,t8,t9)=_times(60,45,30)
    t10=_iso_ago(nd,15)
    ub='89898989-1111-4222-8333-898989898989'
    cb='agent-r34-b'
    ss=_s('r34-sidecar-lock-err')
    st=_cdx_boot(tmp_path,ss,'r34_scerr.jsonl')
    _cdx_app(st,ss,'t-sc-1',_cdx_pyt('sc-dis-1','t-sc-1','sc_disabled_never_upload',ss,t8))
    sp=_cdx_pay_json(ss,st)
    r6=to._state_lock
    rs=to._disabled_sidecar_lock

    @contextmanager
    def _failing_lock(*_a,**_kw):
        raise TimeoutError('simulated lock timeout')
        yield
    _out_env(monkeypatch,'off')
    _patch(monkeypatch,to,'_state_lock',_failing_lock)
    assert _to_cdx(sp,ss,tmp_path)=='skip_disabled'
    _patch(monkeypatch,to,'_state_lock',r6)
    _out_env(monkeypatch,'on')
    _patch(monkeypatch,to,'_disabled_sidecar_lock',_failing_lock)
    s7=_run_sent(sp,ss,'codex',tmp_path,'ledger_error')
    assert s7==[]
    _patch(monkeypatch,to,'_disabled_sidecar_lock',rs)
    assert _to_cdx(sp,ss,tmp_path,posts=s7)==S_NONE
    assert s7==[]
    a3=_s('r34-agy-rot-ws')
    (a2,a5)=_agy_boot(tmp_path,monkeypatch,a3,ti)
    _agy_app(a5,1,'disabled run',*_agy_pyt(2,'agy_rot_disabled','ar-c1',t8))
    _out_env(monkeypatch,'off')
    assert _to_agy(_agy_p(a3,a2,'/workspace-old'),a3,tmp_path)=='skip_disabled'
    a4=a5.parent/'transcript.jsonl.rot'
    shutil.copyfile(a5,a4)
    os.replace(a4,a5)
    _out_env(monkeypatch,'on')
    ap=_run_sent(_agy_p(a3,a2,'/workspace-new'),a3,'agy',tmp_path,S_NONE)
    assert ap==[]
    a1=_s('r34-rej-a-to-rej-b')
    aw=_mkdir(tmp_path/'ab_ws')
    (a0,at)=_agy_boot(tmp_path,monkeypatch,a1,extra=_rej_meta(UUID,CSID,ha,ti))
    _agy_app(at,1,'recover then evict',*_agy_start_cg(2,_fn(UUID,'explicit'),'m-succ-b',_new_bind(ub,cb),t8),*_agy_sync_cg(4,{},'sy-ev-b',_dead_bind(),t9))
    ab=_agy_pay(a1,a0)
    _rec_inj(a1,'sy-ev-b',csid=cb)
    _rec_eq(ab,aw,a1,REC_OK)
    ac=_usess(tmp_path,a1)
    assert ac['uuid']==ub
    assert ac['prior_process'] is True
    assert ac['prior_process_reason']==SRV_REJ
    assert ac['rejected_binding']==f'{ub}:{cb}'
    t14=_s('r34-trunc-prior-rej')
    (t12,t15)=_agy_boot(tmp_path,monkeypatch,t14,extra=_rej_meta(UUID,CSID,ha,ti))
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',4096)
    _agy_app(t15,1,'huge turn on rejected cache',_agy_pmsg(2,'q'*8192))
    t11=_agy_pay(t14,t12)
    for tr in(_fn(UUID,'explicit'),_fn()):
        t13={**t11,'toolCall':_agy_tc(AGY_START,tr)}
        assert _decide_agy(t13)['decision']=='deny'
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2*1024*1024)
    for ce in({'structuredContent':_new_bind(ub,cb),'content':[{'type':'text','text':_jd({'success':False,'refused':True,'agent_uuid':ub})}]},_mcp_sc({'success':False,'refused':True,'agent_uuid':ub},_new_bind(ub,cb))):
        rc=_jd(ce)
        assert _parse_ob(rc) is None
        assert _p_bind_lines(rc) is None
        assert to._extract_codex_tool_response_text(ce)==''
    assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
    assert _cdx_sent_c('mcp__unitares-governance__record_result',{})==(True,'',False)
    assert _cdx_sent_c('mcp__unitares-governance__list_tools',{})==(True,'',True)
    assert _cdx_sent_c(CDX_SYNC,{'agent_id':'a1'})==(True,'',False)
    for ic in('pytest tests/test_demo.py -q # expected failure','pytest tests/test_demo.py -q # expecting failure'):
        vi=_cls(ic,tmp_path,'/workspace','FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n','1','codex:r34:induced')
        assert vi['emit']=='none' and vi['kind']=='induced'

def test_aba_rebind_cycle_and_bidirectional_turn_isolation(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t1,t2,t3)=_times(60,45,30,15)
    cb='agent-r35-b'
    a0=_s('r35-aba-rot')
    (ab,at)=_agy_boot(tmp_path,monkeypatch,a0,t1)
    _agy_app(at,1,'rotate',*_agy_id_cg(2,{'resume':True},'id-b',{'success':True,'resumed':True,'agent_uuid':UUID,'client_session_id':cb},t1),*_agy_pyt(4,'under_b','c-b',t1),*_agy_id_cg(6,{'resume':True},'id-a',{'success':True,'resumed':True,'agent_uuid':UUID,'client_session_id':CSID},t1),*_agy_pyt(8,'back_on_a','c-a',t1))
    ap=_assert_agy_t(ab,a0,tmp_path,'back_on_a')
    b1=_s('r35-bare-id-trunc')
    (bt,b2)=_agy_boot(tmp_path,monkeypatch,b1,ti)
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',4096)
    _agy_app(b2,1,'huge',_agy_pmsg(2,'w'*8192),*_agy_sync_cg(3,{},'sy-ev',_dead_bind(),t1))
    bb=_agy_pay(b1,bt)
    for bc in({**bb,'toolCall':_agy_tc(AGY_ID,{})},{**bb,'toolCall':_agy_tc(AGY_USE,_ut('identity'))}):
        assert _decide_agy(bc)['decision']=='deny'
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2*1024*1024)
    ss=_s('r35-stepless-gov')
    (s6,st)=_agy_boot(tmp_path,monkeypatch,ss,ti)
    _append(st,{'type':'USER_INPUT','user_input':'stepless'},_agy_splan(_agy_tc(AGY_SYNC,{},'sy-sl'),_agy_tc('run_command',_cmd_args('echo hi'),'rc-sl')),{'type':'GENERIC','status':'DONE','completed_at':t1,'content':_jd(_dead_bind())})
    s0=_agy_pay(ss,s6)
    assert _eff_agy(s0)[1]=='live'
    hs=_s('r35-hb-ref-cutoff')
    (hb,ht)=_agy_boot(tmp_path,monkeypatch,hs,extra={'onboard_origin':HB_ORIG,'cache_bound_at':t2})
    _agy_app(ht,1,'open blocked turn',*_agy_sync_cg(2,{},'sy-old-hb',_dead_bind(),t1),*_agy_pyt(4,'hb_after_auto_onboard','c-hb-ok',t3))
    hp=_assert_agy_t(hb,hs,tmp_path,'hb_after_auto_onboard')
    cs=_jd(_mcp_sc(_new_bind(UUID,'agent-one'),_new_bind(UUID,'agent-two')))
    assert _parse_ob(cs) is None
    assert _p_bind_lines(cs) is None
    ve=_cls(['env','bash','-c','pytest tests/test_one.py # expected failure'],tmp_path,'/workspace','FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n','1','codex:r35:envargv')
    assert ve['emit']=='none' and ve['kind']=='induced'
    p3=_s('r35-pending-bare-live')
    (pl,p4)=_agy_boot(tmp_path,monkeypatch,p3,ti)
    _agy_app(p4,1,'parallel bare identity',_agy_plan(2,_agy_tc(AGY_ID,{},'id-bare'),_agy_tc(AGY_SYNC,{},'sy-sib')))
    ps=_agy_tcy(p3,pl,{},'sy-sib')
    p5=_decide_agy(ps)
    assert p5['decision']=='allow'
    assert p5['overwrite']['client_session_id']==CSID
    for zc in('path=/tmp/evil pytest tests/test_a.py','path=/tmp/evil; pytest tests/test_a.py','export path=/tmp/evil && pytest tests/test_a.py','env path=/tmp/evil pytest tests/test_a.py'):
        v_zp=_cls(zc,tmp_path,'/workspace',slot='codex:r35:zpath')
        assert v_zp['emit']=='none',f'falsely trusted {zc}: {v_zp}'
    vm=_cls('pytest -s --cov-fail-under=90 tests/test_meta.py',tmp_path,'/workspace','1 failed in 0.02s\n5 passed in 0.40s\n','1','codex:r35:multinz')
    assert vm['emit']=='none' and vm['kind']=='ambiguous_output'

def test_conflicting_mcp_identity_fields_and_idle_live_cache_eviction(tmp_path,monkeypatch):
    import time
    fu='22222222-2222-4222-8222-222222222222'
    ti='2026-12-25T12:00:00+00:00'
    t1='2026-12-25T12:00:01+00:00'
    c7=_mcp_sc(_new_bind(),_new_bind())
    cm=_mcp_sc(_new_bind(),_new_bind(fu,'agent-foreign'))
    assert _p_bind_lines(to._extract_codex_tool_response_text(c7),tool_hint='start_session') is not None
    assert _p_bind_lines(to._extract_codex_tool_response_text(cm),tool_hint='start_session') is None
    assert _p_bind_lines(to._extract_codex_tool_response_text(_jd(cm)),tool_hint='start_session') is None
    il={'uuid':UUID,'client_session_id':CSID,'prior_process':False,'slot':SLOT,'bound_at':ti}
    i8=_s('r36-idle-evict')
    (ie,i9)=_agy_tr(tmp_path,monkeypatch,i8)
    _agy_app(i9,1,'resume after idle',*_agy_bind_cg(2,_cs(),'b-same',_bound_ok(),ti),*_agy_sync_cg(4,{},'sy-ev',_dead_bind(),t1))
    _rec_inj(i8,'sy-ev')
    ii=_insp_agy(_agy_pay(i8,ie))
    (ir,_)=_res_cur(ii.candidates,{**il,'slot':i8},True,i8,refusal_steps=ii.refusal_steps)
    assert ir is not None
    assert ir['prior_process'] is True
    assert ir['prior_process_reason']==SRV_REJ
    ei=[{**r,'explicit_sent_csid':CSID} for r in ii.refusal_steps]
    (i10,_)=_res_cur([],{**il,'slot':i8},True,i8,refusal_steps=ei)
    assert i10 is not None
    assert i10['prior_process'] is True
    assert i10['prior_process_reason']==SRV_REJ
    fr={'uuid':fu,'client_session_id':'agent-fk-rej','_is_new':True,'_positive_mint':True,'_lineage_rejected':True}
    (_,ft,fs,fc)=_app_bind(fr,'start_session',f'{UUID}:{CSID}|evicted',UUID,CSID,True)
    assert ft is True and fc is False
    assert fs.endswith('|evicted')
    ul={'uuid':UUID,'client_session_id':CSID,'_is_new':False,'_positive_mint':False,'_server_proven_identity':False,'_explicitly_unproven':False,'_non_binding':False}
    (_,p12,p11,pl)=_app_bind(ul,'identity',fs,UUID,CSID,ft,legacy_identity_resume=True)
    assert p12 is True and pl is False and p11.endswith('|evicted')
    r13='codex-r36-rot-inc'
    rh=tmp_path/'r36_rot_home'
    rs=rh/'.codex'/'sessions'
    rs.mkdir(parents=True)
    rt=rs/'rot1.jsonl'
    r14=rs/'rot2.jsonl'
    for(r_tr,msg) in((rt,'old disabled'),(r14,'rewritten disabled')):
        _cdx_app(r_tr,r13,'t-dis',_cdx_fc('c-dis','exec_command',{'cmd':f'pytest tests/test_dis.py -q # {msg}','workdir':'/workspace'}),_cdx_fco('c-dis','Process exited with code 0\nOutput:\n1 passed in 0.1s\n'))
    ip={'schema_version':SV,'inode':os.stat(rt).st_ino,'device':os.stat(rt).st_dev,'offset':0,'disabled_skip_until_offset':os.stat(rt).st_size,'disabled_scan_incomplete':True,'disabled_file_size':os.stat(rt).st_size,'disabled_tail_sha256':'deadbeef'*4}
    rr=_col_cdx(str(r14),r13,ip,home=rh)
    assert rr is not None
    (ri,rn)=rr
    assert ri==[]
    assert rn['disabled_skip_until_offset']==os.stat(r14).st_size
    a3=_s('r36-agy-rot-inc')
    (ar,a5)=_agy_tr(tmp_path,monkeypatch,a3)
    _agy_app(a5,1,'disabled run',*_agy_pyt(2,'ag_dis','c1',ti))
    oa=os.stat(a5).st_ino
    a4=a5.parent/'transcript.jsonl.new'
    _agy_app(a4,1,'compacted disabled run',*_agy_pyt(2,'ag_dis','c1',ti))
    os.replace(a4,a5)
    assert os.stat(a5).st_ino!=oa
    a2=_col_agy(_agy_pay(a3,ar),a3,{'schema_version':SV,'inode':oa,'device':os.stat(a5).st_dev,'offset':0,'disabled_skip_until_offset':200,'disabled_scan_incomplete':True,'disabled_file_size':200,'disabled_tail_sha256':'cafebabe'*4})
    assert a2 is not None
    (a0,a1)=a2
    assert a0==[]
    assert a1['disabled_skip_until_offset']==os.stat(a5).st_size
    bf=_jd({'isError':True,'padding':'x'*620000,'content':[_txt_blk(_new_bind())]})
    assert _parse_ob(bf) is None
    assert _p_bind_lines(bf) is None
    s15=_jd({'success':True,'bound':True,'bound_identity':{'agent_uuid':UUID,'client_session_id':'agent-sibling-b'}})
    ps=_parse_ob(s15,fallback_csid=CSID,allow_bound_identity=True)
    assert ps is not None
    assert ps['client_session_id']=='agent-sibling-b'
    assert ps['_non_binding'] is True
    assert ps['_explicitly_unproven'] is True
    assert ps['_bound_ok'] is False
    assert _parse_ob(_jd({'success':True,'bound':True,'bound_identity':{'agent_uuid':UUID,'client_session_id':123}}),fallback_csid=CSID,allow_bound_identity=True) is None
    assert _parse_ob(_jd({'success':True,'bound':True,'client_session_id':CSID,'bound_identity':{'agent_uuid':UUID,'client_session_id':'agent-sibling-b'}}),fallback_csid=CSID,allow_bound_identity=True) is None
    b6='\n'*16000+'1 passed in 0.10s\n'
    t0=time.perf_counter()
    vf=_cls(_pyt('perf'),tmp_path,'/workspace',b6,slot='codex:r36:perf')
    es=time.perf_counter()-t0
    assert vf['emit']=='test_passed' and vf['passed']==1
    assert es<0.15,f'expected linear-time summary scan, took {es:.3f}s'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=='abc'
    assert to._parse_token_from_env_text("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=='abc#123'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="unterminated\n')==''
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==''
    sh=_mkdir(tmp_path/'sym_user_home')
    dc=tmp_path/'dotfiles_codex'
    (dc/'sessions').mkdir(parents=True)
    os.chmod(dc,448)
    os.chmod(dc/'sessions',448)
    (sh/'.codex').symlink_to(dc)
    st=sh/'.codex'/'sessions'/'sym_sess.jsonl'
    _append(st,_cdx_meta('sym-slot','/workspace'))
    os.chmod(st,384)
    sf=to._open_trusted_codex_jsonl_fd(str(st),home=sh)
    assert sf is not None
    os.close(sf)

def test_codex_home_session_mismatch_and_rejected_bind_handling(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ub='22222222-2222-4222-8222-222222222222'
    uc='33333333-3333-4333-8333-333333333333'
    ti='2026-12-25T11:59:00+00:00'
    t2='2026-12-25T12:00:00+00:00'
    t3='2026-12-25T12:00:01+00:00'
    ha=_h_anch()
    c0='codex-r37-csid-conflict'
    ch=tmp_path/'r37_c1_home'
    cs=ch/'.codex'/'sessions'
    cs.mkdir(parents=True)
    ct=cs/'c1.jsonl'
    _cdx_app(ct,c0,'t1',_cdx_fc('2',CDX_ID,{'resume':True}),_cdx_fco('2',{'success':True,'agent_uuid':UUID,'client_session_id':'b','resumed':True},ts=t2),_cdx_fc('4',CDX_BIND,_cs('a')),_cdx_fco('4',{'bound':True,'success':True,'agent_uuid':UUID,'client_session_id':'a','bound_identity':{'agent_uuid':UUID,'client_session_id':'b'}},ts=t2),_cdx_ev(_cdx_item(c0,'t1',{'type':'CommandExecution','id':'test-c1','status':'completed','command':'pytest tests/test_api.py','exit_code':0,'aggregated_output':PASS1}),ts=t3))
    os.chmod(ct,384)
    cr=_col_cdx_tr(ct,c0,ch,target_agent_uuid=UUID,target_client_session_id='a')
    assert cr is not None
    (ci,c1)=cr
    assert ci==[]
    assert c1['foreign_tainted'] is True
    te='{"isError": true, "structuredContent": '+_jd(_new_bind())+', "content": [{"type": "text", "text": "truncated mid-string...'
    assert _parse_ob(te) is None
    assert _p_bind_lines(te) is None
    ss=_s('r37-spill-auth')
    (s7,st)=_agy_tr(tmp_path,monkeypatch,ss)
    sd=s7/'.system_generated'/'steps'/'3'
    sd.mkdir(parents=True)
    sf=sd/'output.txt'
    _write_0600(sf,{'isError':True,'structuredContent':_new_bind()})
    se=_agy_gen(3,f"The tool's output was truncated. You can find the full output in a file at file://{sf}.\n\n"+_jd(_new_bind()))
    assert she._extract_onboard_response_from_generic(se,str(st)) is None
    assert to._extract_valid_agy_binding_response(se,str(st)) is None
    for mode in('renumbered','stepless_shifted'):
        ds=f'{SLOT}-r37-dis-{mode}'
        _seed_h(tmp_path,ds,ti)
        (db,dt)=_agy_tr(tmp_path,monkeypatch,ds)
        if mode=='renumbered':
            _agy_app(dt,1,'disabled',*_agy_pyt(2,'d3','c1',t2))
        else:
            _append(dt,{'type':'USER_INPUT','user_input':'short'},_agy_splan(_agy_tc('run_command',_cmd_args(_pyt('d3')),'c1')),_agy_sgen(_agy_out(t2)))
        dp=_agy_ws_json(ds,db)
        _out_env(monkeypatch,'off')
        assert _to_agy(dp,ds,tmp_path)=='skip_disabled'
        dn=dt.parent/'transcript.jsonl.rewritten'
        if mode=='renumbered':
            _agy_app(dn,10,'disabled',*_agy_pyt(11,'d3','c1',t2))
        else:
            _append(dn,{'type':'USER_INPUT','user_input':'much longer shifted prefix padding'},_agy_splan(_agy_tc('run_command',_cmd_args(_pyt('d3')),'c1')),_agy_gen(None,_agy_out(t2)))
        os.replace(dn,dt)
        _out_env(monkeypatch,'on')
        d0=_run_sent(dp,ds,'agy',tmp_path,S_NONE)
        assert d0==[]
        if mode=='renumbered':
            _agy_app(dt,13,'enabled turn',*_agy_pyt(14,'d3_after','c2',t3))
            assert _to_agy(dp,ds,tmp_path,posts=d0)=='sent'
            assert len(d0)==1 and d0[0]['detail']['targets']==_tf('d3_after')
    ps=_s('r37-pending-rec')
    (pb,pt)=_agy_boot(tmp_path,monkeypatch,ps,extra=_rej_meta(UUID,CSID,ha,ti))
    pa=_fn(UUID,'explicit')
    _agy_app(pt,1,'recover now',_agy_call_step(2,AGY_START,pa,'rec-1'))
    pc=_agy_tcs(ps,pb,pa,'rec-1')
    _agy_allow(pc)
    p6=_agy_tcs(ps,pb,_fn(uc,'explicit'),'rec-1')
    pw=_decide_agy(p6)
    assert pw['decision']=='deny'
    assert 'does not match the evicted slot owner' in pw['reason']
    _rec_eq(_agy_pay(ps,pb),tmp_path,ps,REC_INC)
    monkeypatch.setattr('binding_activity.is_idle',lambda*_a,**_kw:True)
    i4=_s('r37-idle-unscoped')
    (i2,i5)=_agy_boot(tmp_path,monkeypatch,i4,ti)
    _agy_app(i5,1,'unscoped sync on idle',*_agy_sync_cg(2,{},'sy-unscoped',{'refused':True,'error_code':'IDENTITY_REQUIRED'},t2))
    iw=_mkdir(tmp_path/'idle6_ws')
    _rec_eq(_agy_pay(i4,i2),iw,i4,REC_NO)
    i3=_usess(tmp_path,i4)
    assert i3.get('prior_process') is not True
    i1=_s('r37-idle-explicit-evict')
    (ib,it)=_agy_boot(tmp_path,monkeypatch,i1,ti)
    _agy_app(it,1,'explicit csid on idle',*_agy_sync_cg(2,_cs(),'sy-exp',_dead_bind(),t2))
    bp=_agy_tcs(i1,ib,_fn(uc,'explicit'),'m-bad-p')
    _agy_deny(bp)
    gp=_agy_tcs(i1,ib,_fn(UUID,'explicit'),'m-good-p')
    _agy_allow(gp)
    assert ub!=uc
    for ar in(['env','bash','-c','OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT'],['env','OUT=tests/test_x.py','bash','-c','pytest tests/test_a.py 2>$OUT']):
        v_ar=_cls(ar,tmp_path,'/workspace',slot='codex:r37:argv-redir')
        assert v_ar['emit']=='none',f'falsely emitted {ar}: {v_ar}'

def test_idless_agy_tool_call_matching_and_rejected_onboard_isolation(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    u5='22222222-2222-4222-8222-222222222222'
    cb='agent-r38-b'
    ti='2026-12-25T11:59:00+00:00'
    t2='2026-12-25T12:00:00+00:00'
    t3='2026-12-25T12:00:01+00:00'
    t4='2026-12-25T12:00:02+00:00'
    ha=_h_anch()
    il=_s('r38-idless-handoff')
    (ib,it)=_agy_boot(tmp_path,monkeypatch,il,ti)
    _agy_app(it,1,'handoff',_agy_plan(2,_agy_tc(AGY_START,_fn(UUID,'explicit')),_agy_tc(AGY_SYNC,{})))
    i4=_agy_tcy(il,ib,{})
    i5=_decide_agy(i4)
    assert i5=={'decision':'allow'}
    assert 'overwrite' not in i5
    i2=_s('r38-idless-rec')
    (i1,i3)=_agy_boot(tmp_path,monkeypatch,i2,extra=_rej_meta(UUID,CSID,ha,ti))
    _agy_app(i3,1,'idless recover',_agy_call_step(2,AGY_START,_fn(UUID,'explicit')))
    ir=_agy_tcs(i2,i1,_fn(UUID,'explicit'))
    _agy_allow(ir)
    us=_s('r38-file-uri')
    (ub,ut)=_agy_tr(tmp_path,monkeypatch,us)
    ue=_agy_gen(3,{'success':True,'agent_uuid':u5,'client_session_id':cb,'is_new':True,'workspace':'file:///workspace/project'},t2)
    pu=she._extract_onboard_response_from_generic(ue,str(ut))
    p6=to._extract_valid_agy_binding_response(ue,str(ut))
    assert pu is not None and pu['uuid']==u5
    assert p6 is not None and p6['uuid']==u5
    s15=_s('r38-spilled-refusal')
    (sr,s17)=_agy_boot(tmp_path,monkeypatch,s15,ti)
    s10=sr/'.system_generated'/'steps'/'3'
    s10.mkdir(parents=True)
    s12=s10/'output.txt'
    _write_0600(s12,_dead_bind())
    _agy_app(s17,1,'spilled refusal',*_agy_sync_cg(2,{},'sy-sp',f"The tool's output was truncated. You can find the full output in a file at file://{s12}.",t2),*_agy_pyt(4,'sp_ref','c-sp',t3))
    _rec_inj(s15,'sy-sp')
    s14=_agy_ws(s15,sr)
    s9=_col_agy(s14,s15,bound=True)
    assert s9 is not None
    (s13,s16)=s9
    assert s13==[]
    assert s16['foreign_tainted'] is True
    assert s16['seen_bound_uuid'].endswith('|evicted')
    s18=_mkdir(tmp_path/'sp_ref_ws')
    _rec_eq(s14,s18,s15,REC_OK)
    s11=_usess(tmp_path,s15)
    assert s11['prior_process'] is True and s11['prior_process_reason']==SRV_REJ
    s19={'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True,'identity_assurance':STRONG_IA}
    wo={'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True,'identity_assurance':{'tier':'weak','caller_proven':False,'proof_origin':'server_inferred'}}
    for(fo,s8) in((s19,wo),(wo,s19)):
        mt=f'{_jd(fo)}\n{_jd(s8)}'
        ms=_parse_ob(mt)
        m_to=_p_bind_lines(mt,tool_hint='identity')
        assert ms is not None and ms['_explicitly_unproven'] is True and(ms['_server_proven_identity'] is False)
        assert m_to is not None and m_to['_explicitly_unproven'] is True and(m_to['_server_proven_identity'] is False)
        (_,at,a0,ac)=_app_bind(m_to,'identity',f'{UUID}:{CSID}|evicted',UUID,CSID,True,legacy_identity_resume=True)
        assert at is True and ac is False and a0.endswith('|evicted')
    c0='codex-r38-evict-under-foreign'
    ch=tmp_path/'r38_c5_home'
    cs=ch/'.codex'/'sessions'
    cs.mkdir(parents=True)
    ct=cs/'c5.jsonl'
    _cdx_app(ct,c0,'t-c5',_cdx_fc('m-b',CDX_START,_fn()),_cdx_fco('m-b',_new_bind(u5,cb),ts=t2),_cdx_fc('rej-a',CDX_SYNC,_cs()),_cdx_fco('rej-a',_dead_bind(),ts=t3),_cdx_fc('echo-a',CDX_ID,{'resume':True}),_cdx_fco('echo-a',{'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True},ts=t3),_cdx_ev(_cdx_item(c0,'t-c5',{'type':'CommandExecution','id':'cmd-c5','status':'completed','command':'pytest tests/test_c5.py','exit_code':0,'aggregated_output':PASS1}),ts=t4))
    os.chmod(ct,384)
    cr=_col_cdb(ct,c0,ch)
    assert cr is not None
    (ci,c1)=cr
    assert ci==[]
    assert c1['foreign_tainted'] is True and c1['seen_bound_uuid'].endswith('|evicted')
    fs=_s('r38-fb-cutoff')
    (fb,ft)=_agy_tr(tmp_path,monkeypatch,fs)
    _agy_app(ft,1,'old bind and refusal before T3',*_agy_bind_cg(2,_cs(),'b-t1',_bound_ok(),t2),*_agy_sync_cg(4,{},'s-t2',_dead_bind(),t3))
    fi=_insp_agy(_agy_pay(fs,fb))
    tc={'uuid':UUID,'client_session_id':CSID,'prior_process':False,'slot':fs,'bound_at':t4}
    assert _res_cur(fi.candidates,tc,False,fs,refusal_steps=fi.refusal_steps)[0] is None
    rs=_s('r38-repeat-after-enable')
    (rb,rt)=_agy_boot(tmp_path,monkeypatch,rs,ti)
    so=PASS_CMD_OUT
    _agy_app(rt,1,'disabled run',_agy_run_step(2,_pyt('rep'),'c-dis'),{'step_index':3,'type':'GENERIC','status':'DONE','created_at':t2,'completed_at':t2,'content':so})
    rp=_agy_ws_json(rs,rb)
    _out_env(monkeypatch,'off')
    assert _to_agy(rp,rs,tmp_path)=='skip_disabled'
    _agy_app(rt,4,'enabled repeat',_agy_run_step(5,_pyt('rep'),'c-en'),{'step_index':6,'type':'GENERIC','status':'DONE','created_at':t3,'completed_at':t3,'content':so})
    _out_env(monkeypatch,'on')
    r7=_run_sent(rp,rs,'agy',tmp_path)
    assert len(r7)==1 and r7[0]['detail']['targets']==_tf('rep')

def test_csid_mismatch_rejection_and_cache_owner_verification(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    u14='22222222-2222-4222-8222-222222222222'
    c1='agent-r39-b'
    cc='agent-r39-c'
    ti='2026-12-25T11:59:00+00:00'
    t8='2026-12-25T12:00:00+00:00'
    t9='2026-12-25T12:00:01+00:00'
    t10='2026-12-25T12:00:02+00:00'
    ha=_h_anch()
    cs=_s('r39-cross-host-id')
    mr=_rej_srec(cs,UUID,CSID,'pid:999999:other-host',ti)
    (cb,_)=_agy_boot(tmp_path,monkeypatch,cs,extra=mr)
    c0=_agy_pay(cs,cb)
    for it in(_agy_tc(AGY_ID,{}),_agy_tc(AGY_ID,_fn()),_agy_tc(AGY_USE,_ut('identity')),_agy_tc(AGY_USE,_ut('identity',_fn()))):
        cp={**c0,'toolCall':it}
        assert _decide_agy(cp)['decision']=='deny'
    fi=_parse_ob(_jd({'success':True,'agent_uuid':u14,'client_session_id':c1,'identity_status':'created'}))
    assert fi is not None
    fi['_step_bound_at']=t8
    assert _res_cur([(fi,{'tool':'identity'})],mr,True,cs)[0] is None
    i2=_s('r39-inplace-rewrite')
    (ib,i3)=_agy_boot(tmp_path,monkeypatch,i2,ti)
    _agy_app(i3,1,'short',*_agy_pyt(2,'ip_dis','c1',t8))
    oi=os.stat(i3).st_ino
    ip=_agy_ws_json(i2,ib)
    _out_env(monkeypatch,'off')
    assert _to_agy(ip,i2,tmp_path)=='skip_disabled'
    rl=[_jd(_agy_user(1,'p'*1024)),_jd(_agy_run_step(2,_pyt('ip_dis'),'c1')),_jd(_agy_out_step(3,t8))]
    with open(i3,'w',encoding='utf-8') as fh:
        fh.write('\n'.join(rl)+'\n')
    assert os.stat(i3).st_ino==oi
    _out_env(monkeypatch,'on')
    i0=_run_sent(ip,i2,'agy',tmp_path,S_NONE)
    assert i0==[]
    ub=_p_bind_lines(_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID}),fallback_csid=CSID,tool_hint='bind_session')
    assert ub is not None and ub['_bound_ok'] is False
    (_,ut,u11,uc)=_app_bind(ub,'bind_session',f'{UUID}:{CSID}|evicted',UUID,CSID,True)
    assert ut is True and uc is False and u11.endswith('|evicted')
    qr=_jd(_dead_bind())
    s5=_s('r39-ssm-quote')
    (s3,s7)=_agy_boot(tmp_path,monkeypatch,s5,ti)
    s4=_jd({'content':[{'type':'text','text':_jd({'success':True,'results':[{'summary':'past note','content':qr,'text':qr}],'result':{'detail':qr}})}]})
    _agy_app(s7,1,'search memory',*_agy_cg(2,'mcp_unitares-governance_search_shared_memory',{'query':'stale'},'ssm-1',s4,t8),*_agy_pyt(4,'after_ssm','c-ssm',t9))
    sp=_agy_ws(s5,s3)
    sw=_mkdir(tmp_path/'ssm_ws')
    _rec_eq(sp,sw,s5,REC_NO)
    s6=_col_agy(sp,s5,bound=True)
    assert s6 is not None and len(s6[0])==1 and(s6[1]['foreign_tainted'] is False)
    rs=_s('r39-rot-replay')
    (rb,rt)=_agy_tr(tmp_path,monkeypatch,rs)
    _agy_app(rt,1,'rotate, reject, recover',*_agy_bind_cg(2,_cs(c1),'r1',_bound_ok(UUID,c1),t8),*_agy_sync_cg(4,{},'sy-r',qr,t9))
    _rec_inj(rs,'sy-r',csid=c1)
    r1=_insp_agy(_agy_pay(rs,rb))
    nt={'uuid':UUID,'client_session_id':cc,'prior_process':False,'slot':rs,'bound_at':t10,'eviction_seq':1}
    assert _res_cur(r1.candidates,nt,False,rs,refusal_steps=r1.refusal_steps)[0] is None
    _append(rt,*_agy_bind_cg(6,_cs(cc),'r3',_bound_ok(UUID,cc),t9))
    ri=_insp_agy(_agy_pay(rs,rb))
    (fc,_)=_res_cur(ri.candidates,{'uuid':UUID,'client_session_id':CSID,'prior_process':False,'slot':rs,'bound_at':ti},False,rs,refusal_steps=ri.refusal_steps)
    assert fc is not None and fc['client_session_id']==cc and(fc['eviction_seq']==1)
    (rc,rm)=_res_cur(ri.candidates,fc,False,rs,refusal_steps=ri.refusal_steps)
    assert rc is None and rm is True
    u12=_s('r39-unreadable-spill')
    (u6,u13)=_agy_tr(tmp_path,monkeypatch,u12)
    ms=u6/'.system_generated'/'steps'/'3'/'output.txt'
    uf=_agy_tcs(u12,u6,_fn(),'m-sp-1')
    _agy_allow(uf)
    _agy_app(u13,1,'mint with missing spill',*_agy_start_cg(2,_fn(),'m-sp-1',f"The tool's output was truncated. You can find the full output in a file at file://{ms}.",t8))
    ui=_insp_agy(_agy_pay(u12,u6))
    assert ui.corrupt_or_gapped is True and ui.failed_attempts==[]
    us=_agy_tcs(u12,u6,_fn(),'m-sp-2')
    _agy_deny(us)
    ss=_s('r39-same-batch-reconfirm')
    (s2,st)=_agy_tr(tmp_path,monkeypatch,ss)
    _agy_app(st,1,'same batch reconfirm + sync',_agy_plan(2,_agy_tc(AGY_ID,_cs(),'id-a'),_agy_tc(AGY_SYNC,{},'sy-a')),_agy_gen(3,{'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True,'identity_assurance':STRONG_IA},t8),_agy_gen(4,qr,t8))
    si=_insp_agy(_agy_pay(ss,s2))
    (sr,sm)=_res_cur(si.candidates,{'uuid':UUID,'client_session_id':CSID,'prior_process':False,'slot':ss,'bound_at':ti},False,ss,refusal_steps=si.refusal_steps)
    assert sr is None and sm is True
    assert ha

def test_partial_eof_transcript_tail_and_pytest_ini_override_flags(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    ti='2026-12-25T11:59:00+00:00'
    t0='2026-12-25T12:00:00+00:00'
    t1='2026-12-25T12:00:01+00:00'
    ps=_s('r40-partial-eof')
    (pb,pt)=_agy_boot(tmp_path,monkeypatch,ps,ti)
    _agy_app(pt,1,'partial',_agy_call_step(2,AGY_SYNC,{},'sy-p'))
    with open(pt,'ab') as fh:
        fh.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
    pc=_agy_tcy(ps,pb,{})
    po=_decide_agy(pc)
    assert po=={'decision':'allow'} and 'overwrite' not in po
    for ic in('pytest -o log_file=tests/test_log.py tests/test_a.py','pytest --override-ini=log_file=tests/test_log.py tests/test_a.py'):
        vi=_cls(ic,tmp_path,'/workspace',slot='codex:r40:ini-write')
        assert vi['emit']=='none',f'falsely emitted {ic}: {vi}'
    rd='session.123'
    cd=_extract_slot(_jd({'conversationId':rd}))
    assert cd=='session_123'
    _seed(tmp_path,cd,ti,extra=_hs(rd))
    (db,dt)=_agy_tr(tmp_path,monkeypatch,rd)
    _agy_app(dt,1,'punctuated cid',*_agy_pyt(2,'dot_slot','c-dot',t0))
    dp=_run_sent(_agy_ws(rd,db),cd,'agy',tmp_path)
    assert len(dp)==1 and dp[0]['detail']['targets']==_tf('dot_slot')
    gs=_s('r40-step-gap')
    (gb,gt)=_agy_boot(tmp_path,monkeypatch,gs,ti)
    _agy_app(gt,1,'turn 1 clean',*_agy_pyt(2,'t1','c1',t0))
    gp=_agy_ws_json(gs,gb)
    g0=_run_sent(gp,gs,'agy',tmp_path)
    assert len(g0)==1
    _agy_app(gt,4,'turn 2 gapped',*_agy_pyt(6,'t2_gapped','c2',t1))
    assert _to_agy(gp,gs,tmp_path,posts=g0)==S_NONE
    _agy_app(gt,8,'turn 3 clean',*_agy_pyt(9,'t3_clean','c3',t1))
    assert _to_agy(gp,gs,tmp_path,posts=g0)=='sent'
    _assert_t(g0,'t1','t3_clean')
    ms=_s('r40-multi-ws')
    (mb,mt)=_agy_boot(tmp_path,monkeypatch,ms,ti)
    _agy_app(mt,1,'multi ws',*_agy_io(2,'.venv/bin/pytest tests/test_mw.py -q','c-mw',t0))
    mp=_run_sent(_agy_pay(ms,mb,['/tmp/x','/repo']),ms,'agy',tmp_path,S_WH)
    assert mp==[]
    r1=_s('r40-ro-spill')
    (rs,r2)=_agy_boot(tmp_path,monkeypatch,r1,ti)
    mr=rs/'.system_generated'/'steps'/'3'/'output.txt'
    _agy_app(r2,1,'search spill',*_agy_cg(2,'mcp_unitares-governance_search_shared_memory',{'query':'q'},'ssm',f"The tool's output was truncated. You can find the full output in a file at file://{mr}.",t0),*_agy_pyt(4,'after_ro_spill','c-ro',t1))
    rc=_col_agb(rs,r1)
    assert rc is not None and len(rc[0])==1 and(rc[1]['foreign_tainted'] is False)
    _patch(monkeypatch,to,'MAX_WITHHELD_LEDGER_BYTES',128)
    wp=to._analysis_dir(tmp_path)/WH_NAME
    for iw in range(4):
        to._append_withheld_ledger(home=tmp_path,agent_uuid=UUID,host='codex',verdict={'runner':'pytest','kind':'ambiguous_compound','suppress_reason':f'r-{iw}','targets':[]})
    assert wp.exists() and Path(f'{wp}.1').exists()

def test_split_onboard_steps_and_microsecond_timestamp_ordering(tmp_path,monkeypatch):
    from contextlib import contextmanager
    _env_cdp(tmp_path,monkeypatch)
    ha=_h_anch()
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    ti=_iso_ago(nd,60)
    ab=_iso_ago(nd,20)
    tm=(nd-timedelta(seconds=20)).replace(microsecond=960000).isoformat()
    t15=_iso_ago(nd,10)
    ub='91919191-1111-4222-8333-919191919191'
    s10=_s('r41-spill-ob')
    (so,s11)=_agy_boot(tmp_path,monkeypatch,s10,ti)
    mo=so/'.system_generated'/'steps'/'3'/'output.txt'
    _agy_app(s11,1,'switch',*_agy_start_cg(2,_fn(UUID,'explicit'),'m-sp',f"The tool's output was truncated. You can find the full output in a file at file://{mo}.",ab),*_agy_pyt(4,'after_unreadable_ob','c-sp',t15))
    s9=_col_agb(so,s10)
    assert s9 is not None and s9[0]==[] and(s9[1]['foreign_tainted'] is True)
    rl=_rej_srec(SLOT,UUID,CSID,ha,tm)
    fb=_parse_ob(_jd(_bound_ok()),fallback_csid=CSID,allow_bound_identity=True)
    assert fb is not None
    fb['_step_bound_at']=ab
    fb['_trusted_transcript']=True
    fb['_slot_bound_transcript']=True
    assert _res_cur([(fb,{'tool':'bind_session'})],rl,True,SLOT)[0] is None
    i3=[{'turn_seq':1,'batch_id':1,'objs':[_dead_bind()],'explicit_sent_csid':CSID,'auto_injects_csid':False,'step_at':tm}]
    fi={**fb,'_turn_seq':2,'_batch_id':2}
    lc={'uuid':UUID,'client_session_id':CSID,'prior_process':False,'schema_version':2,'slot':SLOT,'bound_at':ti}
    (i2,_)=_res_cur([(fi,{'tool':'bind_session'})],lc,False,SLOT,refusal_steps=i3)
    assert i2 is not None and i2['prior_process'] is False
    cm=_jd(_mcp_sc({'success':True,'agent_uuid':ub,'credentials_withheld':True,'client_session_id':None},_new_bind()))
    assert _parse_ob(cm) is None
    assert _p_bind_lines(cm,tool_hint='start_session') is None
    su=_jd(_mcp_sc({'success':True,'agent_uuid':UUID,'credentials_withheld':True,'client_session_id':None},_new_bind()))
    pw=_parse_ob(su)
    assert pw is not None and pw['_non_binding'] is True and(pw['_positive_mint'] is False)
    p8=_p_bind_lines(su,tool_hint='start_session')
    assert p8 is not None and p8['_non_binding'] is True and(p8['_positive_mint'] is False)
    ir=_s('r41-idle-rebind')
    i1=_mkdir(tmp_path/'idle_re_ws')
    _seed(tmp_path,ir,ti)
    ap=_udir(tmp_path)/'binding-activity'/f'{ir}.json'
    ap.parent.mkdir(parents=True,exist_ok=True)
    _write_json(ap,{'uuid':UUID,'client_session_id':CSID,'last_active':1.0})
    os.utime(_ucache(tmp_path,ir),(1.0,1.0))
    pf=resolve_proof_session_file(ir)
    assert pf is not None and ba.is_idle(pf,ir,UUID,CSID) is True
    (ib,it)=_agy_tr(tmp_path,monkeypatch,ir)
    _agy_app(it,1,'resume idle',*_agy_bind_cg(2,_cs(),'bs-idle',_bound_ok(),ab))
    ic=_agy_tc_pay(ir,ib,AGY_CWS,{},'cws-idle')
    di=_decide_agy(ic)
    assert di['decision']=='allow' and di['overwrite']['client_session_id']==CSID
    _rec_eq(ic,i1,ir,REC_OK)
    assert ba.is_idle(pf,ir,UUID,CSID) is False
    aa=_s('r41-samesize-rw')
    (rb,rt)=_agy_tr(tmp_path,monkeypatch,aa)

    def _agy_turn_rows(step0:int,tag:str)->list[dict]:
        return[_agy_user(step0,f't-{tag}'),{'step_index':step0+1,'type':'PLANNER_RESPONSE','tool_calls':[{'id':f'c-{tag}','name':'run_command','args':{'CommandLine':f'pytest tests/test_{tag}.py -q'}}]},{'step_index':step0+2,'type':'GENERIC','status':'DONE','content':f'Created At: {ab}\nCompleted At: {ab}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'}]
    rp=_agy_ws(aa,rb)
    rt.write_text(''.join((_jd(r)+'\n' for r in _agy_turn_rows(1,'a'))),encoding='utf-8')
    os.chmod(rt,384)
    (_,sr)=_col_agy(rp,aa,skip_watermark_only=True,bound=True)
    rt.write_text(''.join((_jd(r)+'\n' for r in _agy_turn_rows(1,'b'))),encoding='utf-8')
    (i6,s14)=_col_agy(rp,aa,sr,bound=True)
    assert i6==[]
    _append(rt,*_agy_turn_rows(4,'c'))
    (i7,_)=_col_agy(rp,aa,s14,bound=True)
    _assert_ct(i7,'c')
    cr=_cdx_tr(tmp_path,'r41_samesi.jsonl')
    cr.parent.mkdir(parents=True,exist_ok=True)

    def _cdx_rows(tag:str)->list[dict]:
        c=_codex_cmd(f'id-{tag}',f'pytest tests/test_{tag}.py -q',code=0,output=PASS1,thread_id=aa,timestamp=ab,turn_id=f'turn-{tag}')
        return[_cdx_meta(aa,'/workspace'),{'type':'event_msg','payload':{'type':'task_started','turn_id':f'turn-{tag}'}},c]
    _wt_0600(cr,''.join((_jd(r)+'\n' for r in _cdx_rows('a'))))
    (_,s12)=_col_cdb(cr,aa,tmp_path,skip_watermark_only=True)
    _wt(cr,''.join((_jd(r)+'\n' for r in _cdx_rows('b'))))
    (i4,s13)=_col_cdx(str(cr),aa,s12,home=tmp_path,bound=True)
    assert i4==[]
    _append(cr,_cdx_start('turn-c'),_cdx_pyt('id-c','turn-c','c',aa,t15))
    (i5,_)=_col_cdx(str(cr),aa,s13,home=tmp_path,bound=True)
    _assert_ct(i5,'c')
    for ac in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'",'pytest tests/test_a.py <<EOF\nunterminated',"pytest tests/test_a.py -k 'unclosed_quote",'pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF'):
        ma=to.extract_command_metadata(ac,cwd='/workspace',require_cwd_for_scope=True)
        assert ma['ambiguous_shell'] is True
        va=_cls(ma,tmp_path,slot=SLOT)
        assert va['emit']=='none'
    ws=_s('r41-withheld-inj')
    ww=_mkdir(tmp_path/'wh_ws')
    (wb,wt)=_agy_boot(tmp_path,monkeypatch,ws,ti)
    _agy_app(wt,1,'work',_agy_call_step(2,AGY_CWS,{},'cws-wh'))
    with wt.open('ab') as fh:
        fh.write(b'{"type":"GENERIC","step_index":3')
    wp=_agy_tc_pay(ws,wb,AGY_CWS,{},'cws-wh')
    assert _decide_agy(wp)=={'decision':'allow'}
    _wt(wt,'')
    cu=_jd(UNB_CWS)
    _agy_app(wt,1,'work',*_agy_cg(2,AGY_CWS,{},'cws-wh',cu,ab),*_agy_pyt(4,'wh_live','c-wh',t15))
    w16=_agy_ws(ws,wb)
    _rec_eq(w16,ww,ws,REC_NO)
    wc=_col_agy(w16,ws,bound=True)
    assert wc is not None and len(wc[0])==1 and(wc[1]['foreign_tainted'] is False)
    io=_agy_tc_pay(ws,wb,AGY_CWS,{},'cws-inj')
    assert _decide_agy(io)['overwrite']['client_session_id']==CSID
    _append(wt,*_agy_cg(6,AGY_CWS,{},'cws-inj',cu,t15))
    _rec_eq(w16,ww,ws,REC_OK)
    wd=_usess(tmp_path,ws)
    assert wd['prior_process'] is True and wd['prior_process_reason']==SRV_REJ
    rd='session.r41.dot'
    cd='session_r41_dot'
    _seed(tmp_path,cd,ti,extra=_hs(rd))
    (db,dt)=_agy_tr(tmp_path,monkeypatch,rd)
    _append(dt,*_agy_turn_rows(1,'dis_dot'))
    dp=_agy_ws_json(rd,db)
    rs=to._state_lock

    @contextmanager
    def _contended_lock(*_a,**_kw):
        raise TimeoutError('lock busy')
        yield
    _out_env(monkeypatch,'off')
    _patch(monkeypatch,to,'_state_lock',_contended_lock)
    assert _to_agy(dp,cd,tmp_path)=='skip_disabled'
    _patch(monkeypatch,to,'_state_lock',rs)
    _out_env(monkeypatch,'on')
    _append(dt,*_agy_turn_rows(4,'en_dot'))
    d0=_run_sent(dp,cd,'agy',tmp_path)
    _assert_t(d0,'en_dot')

def test_stale_pretool_injection_expiry_and_subsecond_ordering(tmp_path,monkeypatch):
    _env_cdp(tmp_path,monkeypatch)
    ha=_h_anch()
    nd=datetime.now(timezone.utc).replace(microsecond=0)
    ti=_iso_ago(nd,60)
    te=(nd-timedelta(seconds=20)).replace(microsecond=10000).isoformat()
    tl=(nd-timedelta(seconds=20)).replace(microsecond=900000).isoformat()
    t5=_iso_ago(nd,10)
    t6=_iso_ago(nd,5)
    ub='92929292-1111-4222-8333-929292929292'
    cb='agent-r42-b'
    s10=_udir(tmp_path)/'.agy-pretool-inject-stale_old.json'
    s10.parent.mkdir(parents=True,exist_ok=True)
    _write_0600(s10,{'schema_version':1,'slot':'stale_old','records':[]})
    om=_time.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S+120.0)
    os.utime(s10,(om,om))
    _rec_inj(SLOT,'sweep-trigger')
    assert not s10.exists()
    ad=_adir(tmp_path)
    s11=ad/f"test-ledger-{'deadbeef' * 4}.json"
    _write_0600(s11,{'scope:old':1.0})
    ol=_time.time()-(to.RESOLUTION_WINDOW_S+120.0)
    os.utime(s11,(ol,ol))
    al=_res_lpath(ad,'active-scope')
    to._save_resolution_ledger(al,{'scope:live':_time.time()})
    assert not s11.exists() and al.exists()
    to._save_resolution_ledger(al,{})
    assert not al.exists()
    p6=_s('r42-pin')
    (p5,p2)=_agy_tr(tmp_path,monkeypatch,p6)
    _agy_app(p2,1,'long turn',*_agy_start_cg(2,_fn(),'m-a',_new_bind(),ti),*_agy_sync_cg(4,{},'s-rej',_dead_bind(),te),*_agy_start_cg(6,_fn(),'m-b',_new_bind(ub,cb),t5))
    _rec_inj(p6,'s-rej')
    pp=_agy_pay(p6,p5)
    fi=_insp_agy(pp)
    (fc,_)=_res_cur(fi.candidates,{},True,p6,refusal_steps=fi.refusal_steps)
    assert fc is not None and fc['uuid']==ub
    for i4 in range(80):
        _rec_inj(p6,f'later-{i4}',csid=cb)
    pf=_inj_path(p6)
    pd=_read_json(pf)
    for rec in pd['records']:
        if rec.get('call_id')=='s-rej':
            rec['ts']=_time.time()-5000.0
    _write_0600(pf,pd)
    si=_insp_agy(pp)
    (s7,_)=_res_cur(si.candidates,{},True,p6,refusal_steps=si.refusal_steps)
    assert s7 is not None and s7['uuid']==ub
    b1=_s('r42-bg-retry')
    (br,b2)=_agy_boot(tmp_path,monkeypatch,b1,ti)
    _agy_app(b2,1,'bg then switch',_agy_run_step(2,_pyt('bg_under_a'),'c-bg'),_agy_gen(3,f'Created At: {t5}\nTool is running as a background task with task id: {b1}/task-3\n',status='RUNNING'),_agy_call_step(4,AGY_START,_fn(UUID,'explicit'),'sw-b'),{'step_index':5,'type':'SYSTEM_MESSAGE','content':f'<SYSTEM_MESSAGE>\n[Message] timestamp={t5} sender={b1}/task-3 priority=MESSAGE_PRIORITY_HIGH content=Task id "{b1}/task-3" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>'},_agy_gen(6,_new_bind(ub,cb),t6),*_agy_pyt(7,'under_b_only','c-b',t6))
    b0=_agy_ws_json(b1,br)
    assert _to_agy(b0,b1,tmp_path,sender=lambda*_a:'retryable_failure')==S_PFAIL
    rp=_run_sent(b0,b1,'agy',tmp_path)
    _assert_t(rp,'bg_under_a')
    ps=_s('r42-parallel')
    (pb,pt)=_agy_boot(tmp_path,monkeypatch,ps,t5,uuid=ub,csid=cb)
    _agy_app(pt,1,'parallel',_agy_plan(2,_agy_tc(AGY_START,_fn(),'m-p'),_agy_tc('run_command',_cmd_args(_pyt('parallel_prebind')),'c-p')),_agy_gen(3,_new_bind(ub,cb),t5),_agy_gen(4,PASS_CMD_OUT,t6),_agy_run_step(5,_pyt('seq_postbind'),'c-post'),_agy_gen(6,PASS_CMD_OUT,t6))
    (pi,_)=_col_agy_ws(pb,ps,target_agent_uuid=ub,target_client_session_id=cb,bind_ts=_p_ts(t5),identity_changed=True)
    _assert_ct(pi,'seq_postbind')
    g1=_s('r42-use-tool')
    (gb,gt)=_agy_boot(tmp_path,monkeypatch,g1,extra=_rej_meta(UUID,CSID,ha,ti))
    _agy_app(gt,1,'recover via use_tool',_agy_call_step(2,AGY_USE,_ut('start_session',_fn(UUID,'explicit'))))
    gm=_agy_tc_pay(g1,gb,AGY_USE,_ut('start_session',_fn(UUID,'explicit')))
    _agy_allow(gm)
    g3=_s('r42-gw-sync')
    (gl,g0)=_agy_boot(tmp_path,monkeypatch,g3,ti)
    _agy_app(g0,1,'sync via use_tool')
    gs=_agy_tc_pay(g3,gl,AGY_USE,_ut('sync_state',{'response_text':'ok'}))
    dg=_decide_agy(gs)
    assert dg['overwrite']['client_session_id']==CSID
    gr=_load_inj(g3)
    assert gr and gr[-1]['tool']=='sync_state' and(gr[-1]['csid']==CSID)
    s3=_s('r42-stepless')
    sw=_mkdir(tmp_path/'sl_ws')
    (s8,st)=_agy_boot(tmp_path,monkeypatch,s3,ti)
    _append(st,{'type':'USER_INPUT','user_input':'go'},_agy_splan(_agy_tc(AGY_CWS,{})))
    s9=_agy_tc_pay(s3,s8,AGY_CWS,{})
    assert _decide_agy(s9)['overwrite']['client_session_id']==CSID
    _append(st,_agy_sgen({'success':True,'tool':'check_working_state'}))
    _append(st,{'type':'USER_INPUT','user_input':'go'},_agy_splan(_agy_tc(AGY_CWS,{})))
    with st.open('ab') as fh:
        fh.write(b'{"type":"GENERIC"')
    assert _decide_agy(s9)=={'decision':'allow'}
    rl=[ln for ln in st.read_bytes().splitlines() if ln!=b'{"type":"GENERIC"']
    st.write_bytes(b'\n'.join(rl)+b'\n')
    cu=_jd(UNB_CWS)
    _append(st,_agy_sgen(cu))
    _rec_eq(_agy_pay(s3,s8),sw,s3,REC_NO)
    ss=_s('r42-subsec')
    bl=_p_ts(tl)
    assert bl is not None
    (s12,s4)=_agy_tr(tmp_path,monkeypatch,ss)
    _rec_inj(ss,'s-early',last_step=2)
    _agy_app(s4,1,'subsec',*_agy_sync_cg(2,{},'s-early',_dead_bind(),te),*_agy_pyt(4,'subsec_agy','c-ok',t5))
    sa=_col_agb(s12,ss,bind_ts=bl,refusal_cutoff_ts=bl)
    assert sa is not None and[x['command']['targets'] for x in sa[0]]==_t('subsec_agy')
    s15=_cdx_tr(tmp_path,'r42_subsec.jsonl')
    _cdx_app(s15,ss,'t-sub',_cdx_ym(ss,'t-sub',_cs(),_jd(_dead_bind()),te),_cdx_pyt('c-sub-1','t-sub','subsec_cdx',ss,t5))
    (s13,s14)=_col_cdb(s15,ss,tmp_path,refusal_cutoff_ts=bl)
    assert s14['foreign_tainted'] is False and _cmd_targets(s13)==_t('subsec_cdx')

def test_noisy_step_indices_and_stale_withheld_ledger_pruning(tmp_path,monkeypatch):
    _env_cdp(tmp_path,monkeypatch)
    ha=_h_anch()
    (nd,ti,t17)=_times(60,20)
    u18='93939393-1111-4222-8333-939393939393'
    ad=_adir(tmp_path)
    for i0 in range(180):
        (ad/f'noise-{i0:03d}.txt').write_text('x',encoding='utf-8')
    s6=ad/f"test-ledger-{'abcd1234' * 4}.json"
    _write_0600(s6,{'s:old':1.0})
    ol=_time.time()-(to.RESOLUTION_WINDOW_S+120.0)
    os.utime(s6,(ol,ol))
    to._prune_stale_resolution_ledgers(ad)
    assert not s6.exists()
    i3=she._agy_pretool_inject_dir()
    i3.mkdir(mode=448,parents=True,exist_ok=True)
    for i2 in range(200):
        (_udir(tmp_path)/f'session-pad-{i2:03d}.json').write_text('{}',encoding='utf-8')
    ei=_inj_path('expired-slot')
    _write_0600(ei,{'schema_version':1,'slot':'expired-slot','records':[]})
    et=_time.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S+120.0)
    os.utime(ei,(et,et))
    p1='pinned-10d-slot'
    td=_time.time()-10*86400.0
    pi=_inj_path(p1)
    _write_0600(pi,{'schema_version':1,'slot':p1,'records':[{'call_id':'p1','tool':'sync_state','last_step':1,'turn_fp':'tf','csid':CSID,'ts':td,'pinned':True}]})
    os.utime(pi,(td,td))
    _rec_inj(SLOT,'trig')
    assert not ei.exists() and pi.exists()
    assert len(_load_inj(p1))==1
    bs=_s('r43-big')
    _rec_inj(bs,'pin-keep',pinned=True)
    lc='agent-'+'x'*122
    for i1 in range(600):
        _rec_inj(bs,f'c-{i1}',csid=lc)
    bp=_inj_path(bs)
    assert bp.stat().st_size<=she._AGY_PRETOOL_INJECT_MAX_BYTES
    lb=_load_inj(bs)
    assert any((r.get('call_id')=='pin-keep' and r.get('pinned') is True for r in lb))
    (dc,uc)=('session.r43','session_r43')
    ss=_extract_slot(_jd({'conversationId':dc}))
    assert ss==uc
    (db,dt)=_agy_tr(tmp_path,monkeypatch,dc)
    (ub,ut)=_agy_tr(tmp_path,monkeypatch,uc)
    _agy_app(dt,1,'a',*_agy_pyt(2,'dot','d1',t17))
    _agy_app(ut,1,'b',*_agy_pyt(2,'und','u1',t17))
    (do,ds)=_col_agy(_agy_ws(dc,db),ss,bound=True)
    _assert_ct(do,'dot')
    assert _col_agy(_agy_ws(uc,ub),ss,ds,bound=True) is None
    rs=_s('r43-cold-resume')
    (rb,r9)=_agy_tr(tmp_path,monkeypatch,rs)
    _agy_app(r9,1,'resume',*_agy_pyt(2,'pre_res','pre-c',ti),*_agy_id_cg(4,{'client_session_id':CSID,'resume':True},'id-res',{'success':True,'agent_uuid':UUID,'client_session_id':CSID,'resumed':True,'identity_assurance':STRONG_IA}),*_agy_pyt(6,'post_res','post-c',t17))
    (ri,_)=_col_agb(rb,rs,bind_ts=None)
    _assert_ct(ri,'post_res')
    r2=_s('r43-rollover')
    (r10,r11)=_agy_boot(tmp_path,monkeypatch,r2,ti)
    p5='p'*600000
    _append(r11,{'type':'USER_INPUT','user_input':'t1'},_agy_sgen(p5),{'type':'USER_INPUT','user_input':'t2'},_agy_splan(_agy_tc(AGY_SYNC,{})))
    rp=_agy_tcy(r2,r10,{})
    assert _decide_agy(rp)['overwrite']['client_session_id']==CSID
    _append(r11,_agy_sgen(_dead_bind()))
    ib=_insp_agy(_agy_pay(r2,r10))
    assert ib.refusal_steps and ib.refusal_steps[0]['observed_injected_csid']==CSID
    _append(r11,_agy_sgen(p5*3))
    assert r11.stat().st_size>2*1024*1024
    ia=_insp_agy(_agy_pay(r2,r10))
    assert not ia.truncated_without_start and ia.turn_fp==ib.turn_fp
    assert ia.refusal_steps and ia.refusal_steps[0]['observed_injected_csid']==CSID
    s4=_s('r43-stepless-out')
    (so,s5)=_agy_boot(tmp_path,monkeypatch,s4,ti)
    _append(s5,{'type':'USER_INPUT','user_input':'go'},_agy_splan(_agy_tc(AGY_CWS,{})))
    s15=_agy_tc_pay(s4,so,AGY_CWS,{})
    assert _decide_agy(s15)['overwrite']['client_session_id']==CSID
    _append(s5,_agy_sgen({'success':True,'tool':'check_working_state'}))
    _append(s5,{'type':'USER_INPUT','user_input':'go'},_agy_splan(_agy_tc(AGY_CWS,{})),_agy_sgen(UNB_CWS),_agy_splan(_agy_tc('run_command',_cmd_args(_pyt('stepless_ok')),'c-st-ok')),_agy_sgen(_agy_out(t17)))
    s16=_col_agb(so,s4)
    assert s16 is not None and s16[1]['foreign_tainted'] is False and([x['command']['targets'] for x in s16[0]]==_t('stepless_ok'))
    r3=_s('r43-rot')
    (r12,r13)=_agy_tr(tmp_path,monkeypatch,r3)
    _agy_app(r13,5,'r',*_agy_pyt(6,'rot','same-cid',t17))
    (r4,r7)=_col_agb(r12,r3)
    assert len(r4)==1
    r14=r13.with_suffix('.rot')
    _agy_app(r14,1,'r',*_agy_pyt(2,'rot','same-cid',t17))
    os.chmod(r14,384)
    os.replace(r14,r13)
    (r5,r8)=_col_agb(r12,r3,r7)
    assert r5==[]
    rt=r13.with_suffix('.rot2')
    _agy_app(rt,1,'r',*_agy_pyt(2,'rot','new-cid',t17))
    os.chmod(rt,384)
    os.replace(rt,r13)
    (r6,_)=_col_agb(r12,r3,r8)
    assert len(r6)==1
    ks=_s('r43-kwargs-gw')
    (kw_b,kw_t)=_agy_boot(tmp_path,monkeypatch,ks,ti)
    _agy_app(kw_t,1,'kw')
    ki=_agy_tc_pay(ks,kw_b,AGY_USE,_kw_d(_ut('identity',_cs())))
    _agy_allow(ki)
    km=_agy_tc_pay(ks,kw_b,AGY_USE,_kw_d(_ut('start_session',_fn(UUID,'explicit'))))
    _agy_allow(km)
    assert ha and u18

def test_refused_surface_context_and_pre_block_command_filtering(tmp_path,monkeypatch):
    _env_cdp(tmp_path,monkeypatch)
    (nd,ti,t4,t5)=_times(60,30,10)
    (UUID_B,cb)=('94949494-1111-4222-8333-949494949494','agent-r44-b')
    rj=_jd(_dead_bind())
    ss=_s('r44-stop-block')
    (sb_b,sb_t)=_agy_tr(tmp_path,monkeypatch,ss)
    _agy_app(sb_t,1,'work',*_agy_start_cg(2,_fn(),None,_new_bind(),ti),_agy_call_step(4,AGY_SYNC,{}))
    s3=_agy_tcy(ss,sb_b,{})
    assert _decide_agy(s3)['overwrite']['client_session_id']==CSID
    _append(sb_t,_agy_gen(5,rj,t4))
    ip=_insp_agy(_agy_pay(ss,sb_b))
    assert _res_cur(ip.candidates,{},True,ss,refusal_steps=ip.refusal_steps)[0] is None
    _append(sb_t,_agy_sys(6,'<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>'))
    assert _decide_agy(s3)=={'decision':'allow'}
    sm=_agy_tcs(ss,sb_b,_fn())
    _agy_allow(sm)
    ws=_s('r44-wakeup')
    (wk_b,wk_t)=_agy_boot(tmp_path,monkeypatch,ws,ti)
    _agy_app(wk_t,1,'bg',_agy_pmsg(2,'wait'),{'step_index':3,'type':'SYSTEM_MESSAGE','content':f'<SYSTEM_MESSAGE>\n[Message] timestamp={t4} sender={ws}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>'},_agy_call_step(4,AGY_SYNC,{}))
    w6=_agy_tcy(ws,wk_b,{})
    assert _decide_agy(w6)['overwrite']['client_session_id']==CSID
    _append(wk_t,_agy_gen(5,rj,t5),*_agy_pyt(6,'wk_evicted','c-wk',t5))
    wc=_col_agb(wk_b,ws,bind_ts=_p_ts(ti))
    assert wc is not None and wc[1]['foreign_tainted'] is True and(wc[0]==[])
    ot=_cdx_tr(tmp_path,'r44_9mb.jsonl')
    _cdx_app(ot,SLOT,'t-ov')
    (_,o0)=_col_cdx(str(ot),home=tmp_path,bound=True)
    b9='z'*(9*1024*1024)
    _append(ot,_cdx_msg(b9),_cdx_sm(SLOT,'t-ov',_fn(),_jd(_new_bind(UUID_B,cb)),t4),_cdx_pyt('ov-c1','t-ov','after_9m_mint',SLOT,t5),_cdx_msg('t'*4096))
    (oi,o1)=_col_cdx(str(ot),SLOT,o0,home=tmp_path,read_bound=2048,bound=True)
    assert o1['foreign_tainted'] is True and oi==[]
    (cd,cu)=('session.r44','session_r44')
    cs=sl._extract_slot(_jd({'conversationId':cd}))
    _seed(tmp_path,cs,ti,extra=_hs(cd))
    assert sl.load_usable_session_for_hook(tmp_path,_jd({'conversationId':cd}))['uuid']==UUID
    assert sl.load_usable_session_for_hook(tmp_path,_jd({'conversationId':cu}))=={}
    sa={'conversationId':cu,'toolCall':_agy_tc(AGY_START,_fn(reason='subagent'))}
    _agy_allow(sa)
    dd={'conversationId':cu,'toolCall':_agy_tc(AGY_START,_fn())}
    dr=_decide_agy(dd)
    assert dr['decision']=='deny' and cd in dr['reason']
    assert _run_ob(tmp_path,cs,name='a',mtype='antigravity',harness='agy',host_session_id=cu)['status']=='slot_collision'
    eu=_s('r44-uuid-only-bind')
    (ev_b,ev_t)=_agy_tr(tmp_path,monkeypatch,eu)
    _rec_inj(eu,'s-ev',last_step=2)
    _agy_app(ev_t,1,'ev',*_agy_sync_cg(2,{},'s-ev',rj,t4),*_agy_bind_cg(4,{},'bs-u',_bound_ok(),t5),*_agy_pyt(6,'after_uuid_only','c-ev',t5))
    ec=_col_agb(ev_b,eu,bind_ts=_p_ts(ti))
    assert ec is not None and ec[1]['foreign_tainted'] is True and(ec[0]==[])
    ri=_s('r44-readonly-id')
    (ro_b,ro_t)=_agy_tr(tmp_path,monkeypatch,ri)
    _agy_app(ro_t,1,'who',*_agy_id_cg(2,{'name':'peer'},'ro1',_ia_bind(UUID_B,cb),t4))
    r2=_insp_agy(_agy_pay(ri,ro_b))
    assert r2.candidates==[]
    ps=_s('r44-par-handoff')
    (ph_b,ph_t)=_agy_boot(tmp_path,monkeypatch,ps,ti)
    _agy_app(ph_t,1,'handoff',_agy_plan(2,_agy_tc(AGY_SYNC,{},'sy-1'),_agy_tc(AGY_START,_fn(UUID,'explicit'),'st-2')))
    pc=_agy_tcy(ps,ph_b,{},'sy-1')
    assert _decide_agy(pc)=={'decision':'allow'}
    rs=_s('r44-cid-reuse')
    (rc_b,rc_t)=_agy_boot(tmp_path,monkeypatch,rs,ti)
    _agy_app(rc_t,1,'t1',_agy_call_step(2,'mcp_unitares-governance_list_tools',{},'call_1'))
    rp=_agy_tc_pay(rs,rc_b,'mcp_unitares-governance_list_tools',{},'call_1')
    assert _decide_agy(rp)['overwrite']['client_session_id']==CSID
    _append(rc_t,_agy_gen(3,{'success':True}),_agy_user(4,'t2'),*_agy_cg(5,AGY_CWS,{},'call_1',UNB_CWS,t5))
    rw=_mkdir(tmp_path/'rc_ws')
    _rec_eq(_agy_pay(rs,rc_b),rw,rs,REC_NO)
    ds=_s('r44-delayed-cdx')
    dt=_cdx_boot(tmp_path,ds,'r44_delaye.jsonl',ti,uuid=UUID_B,csid=cb)
    _cdx_app(dt,ds,'t-dc',_cdx_sm(ds,'t-dc',_fn(),_jd(_new_bind(UUID_B,cb)),t5),_cdx_ev(_cdx_item(ds,'t-dc',_cdx_exec_it('dc-old',_pyt('delayed_old'),0,PASS1,'/workspace','completed')),ts=t4),_cdx_ev(_cdx_item(ds,'t-dc',_cdx_exec_it('dc-new',_pyt('post_rebind_ok'),0,PASS1,'/workspace','completed')),ts=t5))
    dp=_assert_cdx_t(dt,ds,tmp_path,'post_rebind_ok',agent_uuid=UUID_B,client_session_id=cb)

def test_ansi_stripped_pytest_output_and_lock_file_mtime_refresh(tmp_path,monkeypatch):
    _env_cd(tmp_path,monkeypatch,token=None,pid=True)
    (nd,ti,t4,t5)=_times(60,20,10)
    (UUID_B,cb)=('95959595-1111-4222-8333-959595959595','agent-r45-b')
    for ac in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'",'pytest -k $"foo" tests/test_a.py'):
        m_a=to.extract_command_metadata(ac,cwd='/workspace',require_cwd_for_scope=True)
        assert m_a['ambiguous_shell'] is True
        assert _cls(m_a,tmp_path,slot=SLOT)['emit']=='none'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123\n',allow_bare=False)=='abc#123'
    assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN=abc#123 # comment\n',allow_bare=False)=='abc#123'
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    _rec_inj(SLOT,'lk-1')
    import hashlib
    ip=_inj_path(SLOT)
    lp=ip.parent/f".shard-{hashlib.sha256(ip.name.encode('utf-8')).hexdigest()[0]}.lock"
    assert lp.exists()
    ol=_time.time()-(she._AGY_PRETOOL_INJECT_PINNED_TTL_S+300.0)
    os.utime(lp,(ol,ol))
    _rec_inj(_s('other'),'lk-2')
    assert lp.exists()
    gf=_s('r45-gw-fk')
    (g1,gt)=_agy_boot(tmp_path,monkeypatch,gf,ti)
    _agy_app(gt,1,'fk')
    fa=_agy_tc_pay(gf,g1,AGY_USE,{'tool_name':'sync_state','kwargs':{'arguments':_cs('agent-foreign')}})
    _agy_deny(fa)
    fc=_cdx_inp(gf,CDX_USE,{'tool_name':'sync_state','kwargs':{'arguments':_cs('agent-foreign')}})
    cd=_gdec('claude',fc)
    assert _is_hdeny(cd)
    ns=_s('r45-ns-gw')
    nw=_mkdir(tmp_path/'ns_ws')
    (ns_b,ns_t)=_agy_boot(tmp_path,monkeypatch,ns,ti)
    _agy_app(ns_t,1,'ns',*_agy_cg(2,AGY_USE,_ut('mcp_unitares_start_session',_fn(UUID,'explicit')),'ns-m',_new_bind(UUID_B,cb),t4),*_agy_pyt(4,'ns_b','ns-c',t5))
    _rec_eq(_agy_pay(ns,ns_b),nw,ns,REC_OK)
    no=_col_agb(ns_b,ns,bind_ts=_p_ts(ti))
    assert no is not None and no[0]==[]
    rs=_s('r45-reuse-id')
    (re_b,re_t)=_agy_tr(tmp_path,monkeypatch,rs)
    _agy_app(re_t,1,'t1',*_agy_pyt(2,'t1_c1','call_1',t4))
    (ri,r3)=_col_agb(re_b,rs)
    _assert_ct(ri,'t1_c1')
    _agy_app(re_t,4,'t2',*_agy_pyt(5,'t2_c1','call_1',t5))
    (r2,_)=_col_agb(re_b,rs,r3)
    _assert_ct(r2,'t2_c1')
    cs=_s('r45-cdx-ro')
    ct=_cdx_tr(tmp_path,'r45_cdx-ro.jsonl')
    _cdx_app(ct,cs,'t-cro',_cdx_im(cs,'t-cro',{'name':'peer'},_jd(_ia_bind(UUID_B,cb)),t4),_cdx_pyt('cro-1','t-cro','after_cdx_ro',cs,t5))
    (ci,c0)=_col_cdb(ct,cs,tmp_path)
    assert c0['foreign_tainted'] is False and _cmd_targets(ci)==_t('after_cdx_ro')
    gs='session_r45_gen'
    _seed(tmp_path,gs,ti,extra=_hs('session.r45.gen'))
    hg=_ucache(tmp_path,gs)
    (_,gb)=oh._read_cache_snapshot(tmp_path,gs)
    assert _run_ob(tmp_path,gs,name='a',mtype='antigravity',harness='agy',host_session_id=gs)['status']=='slot_collision'
    assert scio.read_cache_generation_unlocked(hg)==gb[0]

def test_lossy_slot_sanitization_collision_isolation(tmp_path,monkeypatch):
    import fcntl
    import hashlib
    from _slot_from_stdin import host_session_id_from_payload,raw_vendor_session_id_from_payload
    _env(tmp_path,monkeypatch)
    (nd,t9,t10,t11,t12)=_times(60,40,20,5)
    ub='bbbbbbbb-2222-4222-8222-222222222222'
    cb='agent-bbbb2222'
    rp=_jd({'conversationId':'session+123'})
    sp=sl._extract_slot(rp)
    assert sp=='session_123'
    assert host_session_id_from_payload(rp)==''
    assert raw_vendor_session_id_from_payload(rp)=='session+123'
    _seed(tmp_path,sp,t9,extra=_hs('session_123'))
    assert _run_ob(tmp_path,sp,name='ex',mtype='antigravity',harness='antigravity',host_session_id=host_session_id_from_payload(rp))['status']=='slot_collision'
    s6='session_rev_123'
    rr=_jd({'conversationId':'session+rev+123'})
    sr:list[dict]=[]
    rf=_run_ob(tmp_path,s6,name='ex',mtype='antigravity',harness='antigravity',host_session_id=host_session_id_from_payload(rr),raw_host_session_id=raw_vendor_session_id_from_payload(rr),post_json=lambda _u,p,*_a:(sr.append(p),{'result':{'success':True,'uuid':UUID,'agent_id':'a','client_session_id':CSID,'is_new':True}})[1])
    assert rf['status']=='ok' and 'host_session' not in sr[0]['arguments']
    assert _run_ob(tmp_path,s6,name='ex',mtype='antigravity',harness='antigravity',host_session_id=s6)['status']=='slot_collision'
    ws=_s('r46-wrap-ref')
    (wr_b,wr_t)=_agy_boot(tmp_path,monkeypatch,ws,t9)
    wr={'result':{'content':[{'type':'text','text':'informational banner'},{'type':'text','text':_jd({'success':False,'resume_failed':True,'client_session_id':CSID,'error':'session_resolve_miss'})}]}}
    _agy_app(wr_t,1,'wr',*_agy_sync_cg(2,_cs(),'wr-s',f'Created At: {t10}\nCompleted At: {t10}\n'+_jd(wr)),*_agy_pyt(4,'after_wrapped_refusal','wr-c',t11))
    _agy_ft(wr_b,ws,bind_ts=_p_ts(t9))
    ps=_s('r46-prebind-two-csids')
    (pb_b,pb_t)=_agy_tr(tmp_path,monkeypatch,ps)
    _agy_app(pb_t,1,'pb',*_agy_pyt(2,'pre_first_bind','pb-c0',t10),*_agy_id_cg(4,{'client_session_id':'agent-earlier-csid','resume':True},'pb-i1',_ia_bind(UUID,'agent-earlier-csid')),*_agy_id_cg(6,{'client_session_id':CSID,'resume':True},'pb-i2',_ia_bind(UUID,CSID)),*_agy_pyt(8,'post_second_bind','pb-c1',t11))
    (pi,_)=_col_agb(pb_b,ps)
    _assert_ct(pi,'post_second_bind')
    r2=_s('r46-renumber')
    (rn_b,rn_t)=_agy_tr(tmp_path,monkeypatch,r2)
    r4=[_agy_user(1,'rn'),_agy_run_step(2,_pyt('renum')),_agy_out_step(3,t10)]
    _append(rn_t,*r4)
    (ri,r6)=_col_agb(rn_b,r2)
    assert len(ri)==1
    r5=[{**r,'step_index':r['step_index']+20} for r in r4]
    _wt(rn_t,'\n'.join((_jd(x) for x in r5))+'\n')
    (r0,r7)=_col_agb(rn_b,r2,r6)
    assert r0==[]
    r8=rn_t.parent/'transcript_rot.jsonl'
    r8.write_text('\n'.join((_jd({**r,'step_index':r['step_index']+100}) for r in r4))+'\n',encoding='utf-8')
    os.replace(r8,rn_t)
    (r1,_)=_col_agb(rn_b,r2,r7)
    assert r1==[]
    _setenv(monkeypatch,'UNITARES_ORCHESTRATED','1')
    _setenv(monkeypatch,'UNITARES_CLIENT_SESSION_ID','agent:/thread-r46')
    _setenv(monkeypatch,'UNITARES_ORCHESTRATED_OWNER_PID',str(os.getpid()))
    _setenv(monkeypatch,'UNITARES_HOOK_HOST_PID',str(os.getpid()))
    g1=_s('r46-gw-str')
    (gb,gt)=_agy_tr(tmp_path,monkeypatch,g1)
    _agy_app(gt,1,'gws')
    gs=_agy_tc_pay(g1,gb,AGY_USE,_kw_d(_ut('start_session','{}')))
    g0=_decide_agy(gs)
    assert g0['decision']=='allow' and isinstance(g0['overwrite']['kwargs']['arguments'],str)
    assert json.loads(g0['overwrite']['kwargs']['arguments'])['client_session_id']=='agent:/thread-r46'
    _delenv(monkeypatch,'UNITARES_ORCHESTRATED')
    _delenv(monkeypatch,'UNITARES_CLIENT_SESSION_ID')
    _delenv(monkeypatch,'UNITARES_ORCHESTRATED_OWNER_PID')
    _delenv(monkeypatch,'UNITARES_HOOK_HOST_PID')
    vp=_cls('pytest -o python_files=test_good.py',tmp_path,'/workspace',slot='codex:r46:pyfiles')
    _assert_v(vp,'test_passed')
    rs=_s('r46-recover-inc')
    rt=_cdx_boot(tmp_path,rs,'r46_rec.jsonl',t9)
    _cdx_app(rt,rs,'t-r1')
    with rt.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt json row\n')
    _append(rt,_cdx_pyt('rec-c1','t-r1','dropped_inc',rs,t10))
    r3=_run_cdx_sent(rt,rs,tmp_path,S_WH)
    assert r3==[]
    wl=[json.loads(ln) for ln in(_udir(tmp_path)/'analysis'/WH_NAME).read_text(encoding='utf-8').splitlines() if ln.strip()]
    assert any((r.get('kind')=='scan_incomplete' for r in wl))
    _append(rt,_cdx_start('t-r2'),_cdx_ym(rs,'t-r2',_cs(),_jd({'success':True,'agent_uuid':UUID,'verdict':'proceed'}),t11),_cdx_pyt('rec-c2','t-r2','recovered_inc',rs,t12))
    assert _run_cdx(rt,rs,tmp_path,posts=r3)=='sent'
    _assert_t(r3,'recovered_inc')
    hs=_s('r46-harness-repl')
    (hb_b,hb_t)=_agy_boot(tmp_path,monkeypatch,hs,None,uuid=ub,csid=cb,extra={'cache_bound_at':t11,'onboard_origin':HB_ORIG})
    _agy_app(hb_t,1,'t1',*_agy_start_cg(2,_fn(),'hb-m',f'Created At: {t10}\nCompleted At: {t10}\n'+_jd(_new_bind())),*_agy_sync_cg(4,_cs(),'hb-r',f'Created At: {t10}\nCompleted At: {t10}\n'+_jd({'success':False,'resume_failed':True,'error_code':'SESSION_NOT_FOUND','client_session_id':CSID,'error':'rejected'})))
    hp=_run_agy_sent(hb_b,hs,tmp_path,S_NONE,agent_uuid=ub,client_session_id=cb)
    _agy_app(hb_t,6,'t2',*_agy_pyt(7,'under_harness_b','hb-c',t12))
    assert _run_agy(hb_b,hs,tmp_path,posts=hp,agent_uuid=ub,client_session_id=cb)=='sent'
    _assert_t(hp,'under_harness_b')
    ld=tmp_path/'agy-locks'
    ld.mkdir(mode=448)
    for idx in range(25):
        p_i=ld/f'inj-slot-{idx}.json'
        lfd=she._open_agy_pretool_lock_fd(p_i)
        assert lfd is not None
        os.close(lfd)
    l2=[p.name for p in ld.iterdir()]
    assert all((n.startswith('.shard-') and n.endswith('.lock') for n in l2))
    assert len(l2)<=16
    ti=ld/'inj-timeout.json'
    sh=hashlib.sha256(ti.name.encode('utf-8')).hexdigest()[0]
    hf=os.open(str(ld/f'.shard-{sh}.lock'),os.O_RDWR|os.O_CREAT,384)
    try:
        fcntl.flock(hf,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert she._open_agy_pretool_lock_fd(ti,timeout_s=0.03) is None
    finally:
        os.close(hf)

def test_same_owner_rebind_continuation_across_codex_and_agy(tmp_path,monkeypatch):
    _env(tmp_path,monkeypatch)
    (nd,ti,t0,t1,t2,t3)=_times(60,45,30,15,5)
    ub='bbbbbbbb-7777-4777-8777-777777777777'
    cb='agent-b777'
    o2=_s('r47-own-pre')
    ot=_cdx_boot(tmp_path,o2,'r47_own.jsonl',None,extra={'cache_bound_at':t2,'onboard_origin':'orchestrated_resume'})
    _cdx_app(ot,o2,'t-own',_cdx_bm(o2,'t-own',_cs(),_jd(_bound_ok(UUID,CSID)),t0),_cdx_pyt('own-1','t-own','own_after_bind',o2,t1))
    op=_assert_cdx_t(ot,o2,tmp_path,'own_after_bind')
    ao=_s('r47-ag-own')
    (ab,at)=_agy_boot(tmp_path,monkeypatch,ao,None,extra={'cache_bound_at':t2,'onboard_origin':'orchestrated_resume'})
    _agy_app(at,1,'own',*_agy_bind_cg(2,_cs(),'ao-b',f'Created At: {t0}\nCompleted At: {t0}\n'+_jd(_bound_ok(UUID,CSID))),*_agy_pyt(4,'agy_own_pre','ao-c',t1))
    ap=_assert_agy_t(ab,ao,tmp_path,'agy_own_pre')
    rs=_s('r47-rep')
    rt=_cdx_boot(tmp_path,rs,'r47_rep.jsonl',None,uuid=ub,csid=cb,extra={'cache_bound_at':t2,'onboard_origin':HB_ORIG})
    _cdx_app(rt,rs,'t-rep1',_cdx_sm(rs,'t-rep1',_fn(),_jd(_new_bind()),t0),_cdx_pyt('rep-ca','t-rep1','under_a_before_cutoff',rs,t1))
    rp=_run_cdx_sent(rt,rs,tmp_path,S_NONE,agent_uuid=ub,client_session_id=cb)
    assert rp==[]
    _append(rt,_cdx_start('t-rep2'),_cdx_pyt('rep-cb','t-rep2','under_b_after_cutoff',rs,t3))
    assert _run_cdx(rt,rs,tmp_path,posts=rp,agent_uuid=ub,client_session_id=cb)=='sent'
    assert[(p['agent_uuid'],p['detail']['targets']) for p in rp]==[(ub,_tf('under_b_after_cutoff'))]
    i1=_s('r47-inc')
    it=_cdx_boot(tmp_path,i1,'r47_inc.jsonl',ti)
    _cdx_app(it,i1,'t-i1')
    with it.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt\n')
    se=_cdx_ev({'type':'item_started','thread_id':i1,'turn_id':'t-i1','item':{'id':'paired-1','type':'CommandExecution','command':_pyt('paired_inc')}},ts=t0)
    le=_cdx_m(i1,'t-i1','list_tools',{},_jd({'success':True}),t0)
    _append(it,se,le,_cdx_pyt('paired-1','t-i1','paired_inc',i1,t1))
    ip=_run_cdx_sent(it,i1,tmp_path,S_WH)
    assert ip==[]
    wr=[json.loads(ln) for ln in(_udir(tmp_path)/'analysis'/WH_NAME).read_text(encoding='utf-8').splitlines() if ln.strip()]
    assert wr[-1]['kind']=='scan_incomplete' and wr[-1]['suppress_reason']=='scan_incomplete' and(wr[-1]['dropped_commands']==1)
    with it.open('a',encoding='utf-8') as fh:
        fh.write('{corrupt2\n')
    i0=_cdx_ym(i1,'t-i1',_cs(),_jd({'success':True,'agent_uuid':UUID,'verdict':'proceed'}),t2)
    _append(it,i0,_cdx_pyt('imm-ok','t-i1','immediate_after_corrupt',i1,t3))
    assert _run_cdx(it,i1,tmp_path,posts=ip)=='sent'
    _assert_t(ip,'immediate_after_corrupt')
    gs=_s('r47-gwn')
    (gb,gt)=_agy_boot(tmp_path,monkeypatch,gs,ti)
    _agy_app(gt,1,'gwn')
    for nn in(AGY_START,CDX_START):
        gi=_agy_tc_pay(gs,gb,AGY_USE,_ut(nn,_fn()))
        assert _decide_agy(gi)['decision']=='deny'
        gk=_agy_tc_pay(gs,gb,AGY_USE,_kw_d(_kw_d(_ut(nn,_fn()))))
        assert _decide_agy(gk)['decision']=='deny'
    ls='codex:r47:delayed'
    vf=_cls(_pyt('x'),tmp_path,'/workspace',FAIL1,'1',ls,100.0)
    _assert_v(vf,'test_failed')
    vd=_cls(_pyt('y'),tmp_path,'/workspace',slot=ls,now=90.0)
    assert vd['emit']=='test_passed' and vd['resolved_after_s'] is None
    vp=_cls(_pyt('x'),tmp_path,'/workspace',slot=ls,now=110.0)
    assert vp['emit']=='test_passed' and vp['resolved_after_s']==10.0

def test_hook_slot_collision_denial_and_repo_root_cache_guards(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t2,t3,t4,t5)=_times(60,45,30,15,5)
    ub='bbbbbbbb-8888-4888-8888-888888888888'
    cb='agent-b888'
    uc='cccccccc-8888-4888-8888-888888888888'
    cc='agent-c888'
    c0='session_123'
    _seed(tmp_path,c0,ti,extra=_hs('session.123'))
    p1={'session_id':c0,'tool_name':CDX_START,'tool_use_id':'tu-col-1','tool_input':_fn()}
    pr=subprocess.run(['/bin/bash',str(PLUGIN_ROOT/'hooks'/'pre-governance-call'),'--host','codex'],input=_jd(p1),text=True,capture_output=True,cwd=str(tmp_path),env={**os.environ,'HOME':str(tmp_path)})
    assert pr.returncode==0 and 'session.123' in pr.stdout
    pi={'session_id':c0,'tool_name':CDX_START,'tool_use_id':'tu-col-1','tool_input':_fn(),'tool_response':_mcp_txt(_new_bind(ub,cb))}
    subprocess.run(['/bin/bash',str(PLUGIN_ROOT/'hooks'/'post-identity'),'--host','codex'],input=_jd(pi),text=True,capture_output=True,cwd=str(tmp_path),env={**os.environ,'HOME':str(tmp_path)},check=True)
    s1=_usess(tmp_path,c0)
    assert s1['uuid']==UUID and s1['host_session_id']=='session.123'
    m0=_s('r48-mixed')
    (mxb,mxt)=_agy_boot(tmp_path,monkeypatch,m0,ti)
    _agy_app(mxt,1,'mx')
    mi=_agy_tc_pay(m0,mxb,AGY_USE,{'tool_name':'start_session','kwargs':{'arguments':_fn()}})
    _agy_deny(mi)
    ms=_s('r48-multi-hist')
    mt=_cdx_boot(tmp_path,ms,'r48_mh.jsonl',None,uuid=ub,csid=cb,extra={'cache_bound_at':t4,'onboard_origin':HB_ORIG})
    _cdx_app(mt,ms,'t-mh1',_cdx_sm(ms,'t-mh1',_fn(),_jd(_new_bind()),ti),_cdx_bm(ms,'t-mh1',_cs(cc),_jd(_bound_ok(uc,cc)),t2))
    mp=_run_cdx_sent(mt,ms,tmp_path,S_NONE,agent_uuid=ub,client_session_id=cb)
    _append(mt,_cdx_start('t-mh2'),_cdx_pyt('mh-c2','t-mh2','after_multi_hist',ms,t5))
    assert _run_cdx(mt,ms,tmp_path,posts=mp,agent_uuid=ub,client_session_id=cb)=='sent'
    _assert_t(mp,'after_multi_hist')
    fs=_s('r48-failed-bind')
    ft=_cdx_boot(tmp_path,fs,'r48_fb.jsonl',None,extra={'cache_bound_at':t4,'onboard_origin':HB_ORIG})
    _cdx_app(ft,fs,'t-fb1',_cdx_pyt('fb-c1','t-fb1','before_failed_bind',fs,ti),_cdx_sm(fs,'t-fb1',_fn(),_jd({'success':False,'error':'transient'}),t2))
    fp=_assert_cdx_t(ft,fs,tmp_path,'before_failed_bind')
    ds='codex:r48:delayed-fail'
    assert _cls(_pyt('df'),tmp_path,'/workspace',FAIL1,'1',ds,100.0)['emit']=='test_failed'
    assert _cls(_pyt('df'),tmp_path,'/workspace',FAIL1,'1',ds,90.0)['emit']=='test_failed'
    v6=_cls(_pyt('df'),tmp_path,'/workspace',slot=ds,now=95.0)
    assert v6['emit']=='test_passed' and v6['resolved_after_s'] is None
    vd=_cls(_pyt('df'),tmp_path,'/workspace',slot=ds,now=110.0)
    assert vd['emit']=='test_passed' and vd['resolved_after_s']==10.0
    assert gci._identity_call_mints_without_proof({'name':'X'}) is True
    ns=_s('r48-name-mint')
    nw=_mkdir(tmp_path/'nm_ws')
    (nmb,nmt)=_agy_tr(tmp_path,monkeypatch,ns)
    _agy_app(nmt,1,'nm',*_agy_id_cg(2,{'name':'X'},'nm-1',{'success':True,'agent_uuid':ub,'client_session_id':cb,'identity_status':'created','is_new':True},t2))
    _rec_eq(_agy_pay(ns,nmb),nw,ns,REC_OK)
    cs=_s('r48-cdx-nm')
    ct=_cdx_boot(tmp_path,cs,'r48_cnm.jsonl',ti)
    _cdx_app(ct,cs,'t-cnm',_cdx_im(cs,'t-cnm',{'name':'X','force_new':'true'},_jd({'success':True,'agent_uuid':ub,'client_session_id':cb,'identity_status':'created'}),t2),_cdx_pyt('cnm-1','t-cnm','after_name_mint',cs,t4))
    _cdx_ft(ct,cs,tmp_path,bind_ts=_p_ts(ti))
    cdir=_udir(tmp_path)/to.CURSOR_DIRNAME
    cdir.mkdir(parents=True,exist_ok=True)
    s2=cdir/f"cursor-{'01234567' * 4}.json"
    _wt(s2,'{}')
    s3=cdir/'.disabled-shard-a.lock'
    _wt(s3,'')
    oc=_time.time()-(to.CURSOR_RETENTION_S+600.0)
    os.utime(s2,(oc,oc))
    os.utime(s3,(oc,oc))
    to._prune_stale_cursor_files(cdir)
    assert not s2.exists() and s3.exists()

def test_bare_bind_session_and_owner_scoped_cache_lookup(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t2,t3,t4,t5)=_times(60,45,30,15,5)
    ac='bbbbbbbb-9999-4999-8999-999999999999'
    ab='agent-b999'
    bs='session_123'
    _seed(tmp_path,bs,ti,extra=_hs('session.123'))
    (bsb,bst)=_agy_tr(tmp_path,monkeypatch,'session+123')
    _agy_app(bst,1,'bs')
    bc=_agy_tcb('session+123',bsb,_cs())
    _agy_deny(bc)
    (ob,ot)=_agy_tr(tmp_path,monkeypatch,'session.123')
    _agy_app(ot,1,'bs-own')
    bo=_agy_tcb('session.123',ob,_cs('agent-new-csid'))
    _agy_allow(bo)
    ss=_s('r49-samebatch')
    sw=_mkdir(tmp_path/'sb_ws')
    (sbb,sbt)=_agy_boot(tmp_path,monkeypatch,ss,ti)
    _agy_app(sbt,1,'sb')
    ts=she._compute_agy_turn_fp_from_lines(sbt.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(sbt))
    _rec_inj(ss,'sy-rej',turn_fp=ts)
    _append(sbt,_agy_plan(2,_agy_tc(AGY_ID,{'client_session_id':CSID,'resume':True},'id-reconf'),_agy_tc(AGY_SYNC,{},'sy-rej')),_agy_gen(3,_ia_bind(UUID,CSID),t2),_agy_gen(4,{'success':False,'resume_failed':True,'error':'session_resolve_miss'},t3))
    _rec_eq(_agy_pay(ss,sbb),sw,ss,REC_OK)
    ns=_agy_tcy(ss,sbb,{},'sy-next')
    assert 'overwrite' not in _decide_agy(ns)
    aa='session_conc'

    def _racier_post(_u,_p,*_a):
        w_res=_run_ob(tmp_path,aa,name='a',mtype='antigravity',harness='antigravity',host_session_id='session.conc',post_json=lambda*_x:{'result':{'success':True,'uuid':UUID,'agent_id':'a','client_session_id':CSID,'is_new':True}})
        assert w_res['status']=='ok'
        return {'result':{'success':True,'uuid':ac,'agent_id':'b','client_session_id':ab,'is_new':True}}
    c0=_run_ob(tmp_path,aa,name='b',mtype='antigravity',harness='antigravity',host_session_id='session_conc',post_json=_racier_post)
    assert c0['status']=='slot_collision' and 'uuid' not in c0
    rs=_s('r49-rw')
    (rwb,rwt)=_agy_boot(tmp_path,monkeypatch,rs,ti)
    ra=[_agy_user(1,'rw'),_agy_run_step(2,_pyt('rw_a')),_agy_out_step(3,t2)]
    _append(rwt,*ra)
    rp=_agy_ws_json(rs,rwb)
    r1=_run_sent(rp,rs,'agy',tmp_path)
    assert _to_agy(rp,rs,tmp_path,posts=r1)==S_NONE
    rb=[_agy_user(1,'rw'),_agy_run_step(2,_pyt('rw_b')),_agy_out_step(3,t2)]
    assert len('\n'.join((_jd(x) for x in rb))+'\n')==len('\n'.join((_jd(x) for x in ra))+'\n')
    _wt(rwt,'\n'.join((_jd(x) for x in rb))+'\n')
    assert _to_agy(rp,rs,tmp_path,posts=r1)=='sent'
    _assert_t(r1,'rw_a','rw_b')
    hs=_s('r49-hist-tf')
    ht=_cdx_boot(tmp_path,hs,'r49_ht.jsonl',None,extra={'cache_bound_at':t4,'onboard_origin':'orchestrated_resume'})
    _cdx_app(ht,hs,'t-ht1',_cdx_bm(hs,'t-ht1',_cs(),_jd(_bound_ok(UUID,CSID)),ti),_cdx_sm(hs,'t-ht1',_fn(),_jd(_new_bind(ac,ab)),t2))
    hp=_run_cdx_sent(ht,hs,tmp_path,S_NONE)
    _append(ht,_cdx_start('t-ht2'),_cdx_pyt('ht-c2','t-ht2','post_resume_ok',hs,t5))
    assert _run_cdx(ht,hs,tmp_path,posts=hp)=='sent'
    _assert_t(hp,'post_resume_ok')
    ps='codex:r49:phantom'
    assert _cls(_pyt('ph'),tmp_path,'/workspace',FAIL1,'1',ps,100.0)['emit']=='test_failed'
    vp=_cls(_pyt('ph'),tmp_path,'/workspace',slot=ps,now=110.0)
    assert vp['resolved_after_s']==10.0
    assert _cls(_pyt('ph'),tmp_path,'/workspace',FAIL1,'1',ps,90.0)['emit']=='test_failed'
    v6=_cls(_pyt('ph'),tmp_path,'/workspace',slot=ps,now=120.0)
    assert v6['resolved_after_s'] is None
    rc=subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'_slot_from_stdin.py'),'--raw-host-session-id'],input=_jd({'session_id':'session+123'}),text=True,capture_output=True,check=True)
    assert rc.stdout.strip()=='session+123'
    tc=_cdx_inp(bs,CDX_SF,{'summary':'s','tags':['Upper_Tag']})
    td=_gdec('claude',tc)
    assert td is not None and td['hookSpecificOutput']['updatedInput']['tags']==['upper-tag'] and('client_session_id' not in td['hookSpecificOutput']['updatedInput'])
    cr=_udir(tmp_path)/to.CURSOR_DIRNAME
    assert all((not p.name.endswith('.json.lock') for p in cr.iterdir()))

def test_harness_backstop_mint_cutoff_across_turns(tmp_path,monkeypatch):
    from _session_lookup import colliding_slot_owner_for_hook,load_usable_session_for_hook
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t7,t8,t9,t10)=_times(60,45,30,15,5)
    ub='bbbbbbbb-5050-4050-8050-505050505050'
    cb='agent-b5050'
    hc=_s('r50-hb-codex')
    h1=_cdx_boot(tmp_path,hc,'r50_hbc.jsonl',None,uuid=ub,csid=cb,extra={'cache_bound_at':t9,'onboard_origin':HB_ORIG})
    _cdx_app(h1,hc,'t-hb1',_cdx_sm(hc,'t-hb1',_fn(),_jd(_new_bind()),ti),_cdx_start('t-hb2'),_cdx_ym(hc,'t-hb2',_cs(),_jd({'success':True,'agent_uuid':UUID,'client_session_id':CSID,'verdict':'proceed'}),t7),_cdx_pyt('hbc-t2','t-hb2','prior_u_turn2',hc,t8))
    h0=_run_cdx_sent(h1,hc,tmp_path,S_NONE,agent_uuid=ub,client_session_id=cb)
    _append(h1,_cdx_start('t-hb3'),_cdx_pyt('hbc-t3','t-hb3','new_v_turn3',hc,t10))
    assert _run_cdx(h1,hc,tmp_path,posts=h0,agent_uuid=ub,client_session_id=cb)=='sent'
    assert[(p['agent_uuid'],p['detail']['targets'],p['detail']['evidence_channel']) for p in h0]==[(ub,_tf('new_v_turn3'),'host_transcript')]
    ha=_s('r50-hb-agy')
    (hbab,hbat)=_agy_boot(tmp_path,monkeypatch,ha,None,uuid=ub,csid=cb,extra={'cache_bound_at':t9,'onboard_origin':HB_ORIG})
    _agy_app(hbat,1,'t1',*_agy_start_cg(2,_fn(),'m1',_new_bind(),ti),_agy_user(4,'t2'),*_agy_pyt(5,'agy_u_turn2','c-u',t8))
    hp=_run_agy_sent(hbab,ha,tmp_path,S_NONE,agent_uuid=ub,client_session_id=cb)
    p4=_s('r50-pg-cut')
    pt=_cdx_tr(tmp_path,'r50_pg.jsonl')
    pc=_cdx_pyt('pg-c1','t-pg1','pg_foreign',p4,t8)
    p3=_cdx_msg('x'*1100)
    _cdx_app(pt,p4,'t-pg1',_cdx_sm(p4,'t-pg1',_fn(),_jd(_new_bind()),ti),p3,p3,pc)
    _patch(monkeypatch,to,'MAX_GAP_BIND_SCAN_BYTES',1000)
    for i2 in(False,True):
        (inv1,st1)=_col_cdx_tr(pt,p4,tmp_path,target_agent_uuid=ub,target_client_session_id=cb,refusal_cutoff_ts=_p_ts(t9),is_auto_origin=True,ignore_pre_turn_binds=i2,read_bound=1000)
        assert inv1==[] and st1.get('cold_gap_scan') is True
        (inv2,st2)=_col_cdx(str(pt),p4,st1,home=tmp_path,target_agent_uuid=ub,target_client_session_id=cb,refusal_cutoff_ts=_p_ts(t9),is_auto_origin=True,ignore_pre_turn_binds=i2,read_bound=1000)
        assert inv2==[] and st2.get('cold_gap_scan') is False
    _seed_h(tmp_path,'session_123',ti)
    assert colliding_slot_owner_for_hook(_jd({'session_id':'session.123'}))=='session_123'
    br=_cdx_inp('session.123',CDX_BIND,_cs())
    assert _gdec('claude',br)['hookSpecificOutput']['permissionDecision']=='deny'
    _seed(tmp_path,'owner_dot',ti,extra=_hs('owner.dot'))
    assert load_usable_session_for_hook(tmp_path,_jd({'session_id':'owner.dot'}))['uuid']==UUID
    assert colliding_slot_owner_for_hook(_jd({'session_id':'owner+dot'}))=='owner.dot'
    gs=_s('r50-gw')
    (gwb,gwt)=_agy_boot(tmp_path,monkeypatch,gs,ti)
    _agy_app(gwt,1,'gw')
    ga=_agy_tc_pay(gs,gwb,AGY_USE,_ut('check_working_state',_kw_d({'agent_uuid':ub})),'gw-kw')
    assert 'overwrite' not in _decide_agy(ga)
    gc=_cdx_inp(gs,CDX_USE,_ut('check_working_state',_kw_d({'agent_uuid':ub})))
    assert _gdec('claude',gc) is None
    rs=_s('r50-rot')
    (rotb,rott)=_agy_boot(tmp_path,monkeypatch,rs)
    np=_agy_splan(_agy_tc('run_command',_cmd_args(_pyt('noid'))))
    ng=_agy_sgen(PASS_CMD_OUT)
    _agy_app(rott,1,'rot',{**np,'step_index':2},{**ng,'step_index':3})
    rp:list[dict]=[]
    r5=_agy_ws_json(rs,rotb)
    assert _to_agy(r5,rs,tmp_path,posts=rp)=='sent'
    _append(rott,{**np,'step_index':4},{**ng,'step_index':5})
    assert _to_agy(r5,rs,tmp_path,posts=rp)=='sent'
    assert len(rp)==2
    rt=rott.parent/'transcript.jsonl.rot0'
    _wt_0600(rt,_rt(rott))
    rt.replace(rott)
    assert _to_agy(r5,rs,tmp_path,posts=rp)==S_NONE
    assert len(rp)==2
    ip=_agy_splan(_agy_tc('run_command',_cmd_args(_pyt('id_rot')),'dup-id'))
    _append(rott,{**ip,'step_index':6},_agy_out_step(7,t7))
    assert _to_agy(r5,rs,tmp_path,posts=rp)=='sent'
    s1=_rt(rott)
    r6=rott.parent/'transcript.jsonl.rot'
    _wt_0600(r6,s1)
    r6.replace(rott)
    _append(rott,{**ip,'step_index':8},_agy_out_step(9,t8))
    assert _to_agy(r5,rs,tmp_path,posts=rp)=='sent'
    _assert_t(rp,'noid','noid','id_rot','id_rot')
    ps=_s('r50-pin')
    _rec_inj(ps,'call_1',turn_fp='tfp-1',pinned=True)
    _rec_inj(ps,'call_1',csid=cb,turn_fp='tfp-2',pinned=False)
    pr=_load_inj(ps)
    assert[(r['turn_fp'],r['csid'],bool(r.get('pinned'))) for r in pr]==[('tfp-1',CSID,True),('tfp-2',cb,False)]

def test_nested_kwargs_proof_conflict_detection_across_hosts(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t2,t3)=_times(60,45,30)
    ub='bbbbbbbb-5151-4151-8151-515151515151'
    cb='agent-b5151'
    ks=_s('r51-kw-mint')
    (kwb,kwt)=_agy_boot(tmp_path,monkeypatch,ks,ti)
    _agy_app(kwt,1,'kw')
    ka=_agy_tcs(ks,kwb,_kw_d(_fn()))
    _agy_deny(ka)
    k1=_agy_tcs(ks,kwb,_kw_d(_fn(UUID,'explicit')))
    _agy_allow(k1)
    kc=_cdx_inp(ks,CDX_START,_kw_d(_fn()))
    assert _gdec('claude',kc)['hookSpecificOutput']['permissionDecision']=='deny'
    k2=_cdx_inp(ks,CDX_START,_kw_d(_fn(UUID,'explicit')))
    assert _gdec('claude',k2) is None
    for of in({'credentials_withheld':True},{'archived':True}):
        et=_jd({**of,'result':_new_bind(ub,cb)})
        ce=_parse_ob(et)
        assert ce is not None and ce['_non_binding'] is True
        assert _res_cur([(ce,{'tool':'start_session'})],{},True,'s')==(None,False)
        pv=_p_bind_lines(et,tool_hint='start_session')
        assert pv is None or pv.get('_non_binding') is True
        assert _app_bind(pv,'start_session','',ub,cb,False)[3] is False
    s0=_s('r51-stale-rec')
    s1=_mkdir(tmp_path/'st_ws')
    (stb,stt)=_agy_boot(tmp_path,monkeypatch,s0,ti)
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2048)
    _rec_inj(s0,'call_1',turn_fp='tfp-turn-1',last_step=2)
    _agy_app(stt,1,'t2',_agy_pmsg(2,'y'*4096),*_agy_sync_cg(10,{},'call_1',_dead_bind(),t2))
    assert _recover_status(_agy_pay(s0,stb),s1,s0)!=REC_OK
    s3=_usess(tmp_path,s0)
    assert s3.get('prior_process') is not True
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2*1024*1024)
    cs=_s('r51-codex-rw')
    ct=_cdx_boot(tmp_path,cs,'r51_crw.jsonl')
    cc=_cdx_pyt('crw-1','t-crw1','crw_a',cs,ti)
    pa=_cdx_msg('a'*320)
    ro=[*_cdx_head(cs,'t-crw1'),pa,cc]
    _append(ct,*ro)
    cp=_run_cdx_sent(ct,cs,tmp_path)
    rr=[*_cdx_head(cs,'t-crw1'),_cdx_sm(cs,'t-crw1',_fn(),_jd(_new_bind(ub,cb)),t2),cc,_cdx_pyt('crw-2','t-crw1','crw_b',cs,t3)]
    _wt(ct,'\n'.join((_jd(x) for x in rr))+'\n')
    assert _run_cdx(ct,cs,tmp_path,posts=cp)==S_NONE
    _assert_t(cp,'crw_a')
    er='session.5151'
    es='session_5151'
    _seed(tmp_path,es,extra=_hs(er))
    (eqb,eqt)=_agy_tr(tmp_path,monkeypatch,er)
    _agy_app(eqt,1,'eq',*_agy_pyt(2,'eq_once','eq-1',t2))
    ep=_run_sent(_agy_ws(er,eqb),es,'agy',tmp_path)
    assert _to_agy({'conversationId':er,'session_id':er,'artifactDirectoryPath':str(eqb),'workspacePaths':['/workspace']},er,tmp_path,posts=ep)==S_NONE
    assert len(ep)==1
    gb=_agy_tc_pay(ks,kwb,AGY_USE,_kw_d(_ut('bind_session',_cs(cb))))
    assert _decide_agy(gb)=={'decision':'allow'}
    g0=_cdx_inp(ks,CDX_USE,_ut('bind_session',_cs(cb)))
    assert _gdec('claude',g0) is None
    ss=_s('r51-sp-idname')
    sw=_mkdir(tmp_path/'sp_ws')
    (spb,spt)=_agy_tr(tmp_path,monkeypatch,ss)
    _agy_app(spt,1,'sp',*_agy_id_cg(2,{'name':'NewName'},'id-nm',f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spb}/.system_generated/steps/99/output.txt."),*_agy_pyt(4,'after_spilled_name','c-sp',t2))
    _rec_eq(_agy_pay(ss,spb),sw,ss,REC_INC)
    _seed(tmp_path,ss)
    sp=_run_agy_sent(spb,ss,tmp_path,S_NONE)
    ts='takeover_51'
    _seed(tmp_path,ts,extra={'host_session_id':'takeover.51','prior_process':True,'prior_process_reason':SRV_REJ,'onboard_origin':HB_ORIG,'cache_bound_at':ti})
    subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'set','session','--workspace',str(tmp_path),'--slot',ts,'--merge','--stamp'],input=_jd({'uuid':ub,'client_session_id':cb,'host_session_id':'takeover+51','slot':ts,'schema_version':2,'continuity_token':''}),text=True,check=True)
    ta=_usess(tmp_path,ts)
    assert ta.get('prior_process') is not True and 'onboard_origin' not in ta and(ta['host_session_id']=='takeover+51')

def test_legacy_slotless_cache_and_punctuation_slot_isolation(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (nd,ti,t2,t3)=_times(60,45,30)
    ab='bbbbbbbb-5252-4252-8252-525252525252'
    aa='agent-b5252'
    lc={'slot':'session.52','uuid':UUID,'client_session_id':CSID,'schema_version':2}
    lw:list[dict]=[]
    lr=oh.run_onboard(server_url=DEAD_URL,agent_name='b',model_type='codex',workspace=tmp_path,slot='session+52',read_cache=lambda _w,_s=None:dict(lc),write_cache=lambda _w,d,_s=None:lw.append(d),post_json=lambda*_a:{'result':{'success':True,'uuid':ab,'agent_id':'b','client_session_id':aa,'is_new':True}})
    assert lr['status']=='slot_collision' and lw==[]
    cd='conv.5252'
    cu='conv_5252'
    (dotb,dott)=_agy_tr(tmp_path,monkeypatch,cd)
    (undb,undt)=_agy_tr(tmp_path,monkeypatch,cu)
    _agy_app(dott,1,'d',*_agy_pyt(2,'disabled_dot','dc1',ti))
    _agy_app(undt,1,'u')
    _seed(tmp_path,cu,extra=_hs(cd))
    _out_env(monkeypatch,'off')
    assert _to_agy(_agy_ws(cd,dotb),cu,tmp_path)=='skip_disabled'
    _out_env(monkeypatch,'on')
    _seed_h(tmp_path,cu,uuid=ab,csid=aa)
    assert _run_agy(undb,cu,tmp_path,sender=lambda*_a:'ok',agent_uuid=ab,client_session_id=aa)==S_NONE
    _seed(tmp_path,cu,extra=_hs(cd))
    dp=_run_sent(_agy_ws(cd,dotb),cu,'agy',tmp_path,S_NONE)
    assert dp==[]
    rs=_s('r52-run-name')
    (rnb,rnt)=_agy_tr(tmp_path,monkeypatch,rs)
    _seed(tmp_path,rs)
    _agy_app(rnt,1,'rn',*_agy_id_cg(2,{'name':'NewName'},'idn','',status='RUNNING'),*_agy_pyt(4,'after_running_name','crn',t2))
    assert _insp_agy(_agy_pay(rs,rnb)).corrupt_or_gapped is True
    _agy_none(rnb,rs,tmp_path)
    ks=_s('r52-kw2-sub')
    kt=_cdx_boot(tmp_path,ks,'r52_kw2.jsonl')
    _cdx_app(kt,ks,'t-kw2',_cdx_sm(ks,'t-kw2',_kw_d(_kw_d(_fn(reason='subagent'))),_jd(_new_bind(ab,aa)),t2),_cdx_pyt('kw2-c','t-kw2','after_kw2_sub',ks,t3))
    kp=_assert_cdx_t(kt,ks,tmp_path,'after_kw2_sub')
    r1=_s('r52-retry-intx')
    (rtb,rtt)=_agy_tr(tmp_path,monkeypatch,r1)
    _seed(tmp_path,r1,ti)
    _agy_app(rtt,1,'rt',*_agy_start_cg(2,_fn(),'m-rt',_new_bind(),ti),_agy_run_step(4,_pyt('retry_intx'),'c-rt'),_agy_gen(5,f'Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    r0=_agy_ws_json(r1,rtb)
    rp:list[dict]=[]
    assert _to_agy(r0,r1,tmp_path,sender=lambda*_a:'retryable_failure')==S_PFAIL
    assert _to_agy(r0,r1,tmp_path,posts=rp)=='sent'
    _assert_t(rp,'retry_intx')
    cg=_cdx_inp(ks,CDX_USE,_ut('sync_state',_cs(aa)))
    assert _gdec('codex',cg)['hookSpecificOutput']['permissionDecision']=='deny'
    c0=_cdx_inp(ks,CDX_USE,_ut('sync_state'))
    assert _gdec('codex',c0) is None
    _delenv(monkeypatch,'UNITARES_OPERATOR_TOKEN')
    _setenv(monkeypatch,'XDG_CONFIG_HOME',str(tmp_path/'empty-xdg'))
    cs=tmp_path/'.config'/'cirwel'/'secrets.env'
    cs.parent.mkdir(parents=True,exist_ok=True)
    _wt_0600(cs,'UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n')
    assert to.resolve_operator_token(tmp_path)=='cfg-fallback-tok'

def test_use_tool_two_view_forwarding_and_clear_session_sidecars(tmp_path,monkeypatch):
    _env_cdp(tmp_path,monkeypatch)
    (nd,ti,t6,t7)=_times(60,45,30)
    t8=_iso_ago(nd,15)
    t9=_iso_ago(nd,5)
    ub='bbbbbbbb-5353-4353-8353-535353535353'
    cb='agent-b5353'
    gs=_s('r53-gw-tok')
    (gwb,gwt)=_agy_boot(tmp_path,monkeypatch,gs,ti)
    _agy_app(gwt,1,'gw')
    ag=_agy_tc_pay(gs,gwb,AGY_USE,{'tool_name':'sync_state','continuity_token':'tok-foreign','arguments':{}})
    _agy_deny(ag)
    for hn in('claude','codex'):
        hg=_cdx_inp(gs,CDX_USE,{'tool_name':'sync_state','continuity_token':'tok-foreign','arguments':{}})
        assert _gdec(hn,hg)['hookSpecificOutput']['permissionDecision']=='deny'
    fs=_s('r53-agy-fgov')
    (fgb,fgt)=_agy_boot(tmp_path,monkeypatch,fs,None,uuid=ub,csid=cb,extra={'cache_bound_at':t8,'onboard_origin':HB_ORIG})
    _agy_app(fgt,1,'t1',*_agy_sync_cg(2,_cs(),'g1',{'success':True,'agent_uuid':UUID,'verdict':'proceed'},t6),*_agy_pyt(4,'pre_fgov','c-old',t7))
    fp=_agy_ws_json(fs,fgb)
    f0=_run_sent(fp,fs,'agy',tmp_path,S_NONE,agent_uuid=ub,client_session_id=cb)
    _agy_app(fgt,6,'t2',*_agy_pyt(7,'post_fgov','c-new',t9))
    assert _to_agy(fp,fs,tmp_path,posts=f0,agent_uuid=ub,client_session_id=cb)=='sent'
    _assert_t(f0,'post_fgov')
    rs=_s('r53-rw-retry')
    rt=_cdx_boot(tmp_path,rs,'r53_rw.jsonl')
    rc=_cdx_pyt('rw-1','t-rw','rw1',rs,ti)
    r3=_cdx_pyt('rw-2','t-rw','rw2',rs,t7)
    rp=_cdx_msg('p'*320)
    _cdx_app(rt,rs,'t-rw',rp,rc,r3)
    r5=_cdx_pay_json(rs,rt)
    aa:list[dict]=[]

    def _one_then_fail(_u,_t,b):
        if not aa:
            aa.append(b)
            return 'ok'
        return 'retryable_failure'
    assert _to_cdx(r5,rs,tmp_path,sender=_one_then_fail)=='partial_failed'
    r4=_ccur(tmp_path,rs)
    assert r4.get('cursor_prefix_sha256')
    rr=[*_cdx_head(rs,'t-rw'),_cdx_sm(rs,'t-rw',_fn(),_jd(_new_bind(ub,cb)),t6),rc,r3]
    _wt(rt,'\n'.join((_jd(x) for x in rr))+'\n')
    assert _to_cdx(r5,rs,tmp_path,posts=aa)==S_NONE
    _assert_t(aa,'rw1')
    ls='leg_53'
    _seed(tmp_path,ls,ti,extra={'slot':'leg.53'})
    _ucache(tmp_path,ls).write_text(_ucache(tmp_path,ls).read_text(encoding='utf-8'),encoding='utf-8')
    sp=subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'set','session','--workspace',str(tmp_path),'--slot','leg+53','--merge','--stamp'],input=_jd({'uuid':ub,'client_session_id':cb,'slot':'leg+53','schema_version':2,'continuity_token':''}),text=True,capture_output=True)
    assert sp.returncode==4 and 'NameError' not in sp.stderr
    (legb,legt)=_agy_tr(tmp_path,monkeypatch,'leg+53')
    _agy_app(legt,1,'hi',*_agy_start_cg(2,_fn(),'lm1',_new_bind(ub,cb),t6))
    _rec_eq(_agy_pay('leg+53',legb),tmp_path,ls,REC_NO)
    assert _usess(tmp_path,ls)['uuid']==UUID
    gt=_s('r53-0664')
    (gtxb,gtxt)=_agy_tr(tmp_path,monkeypatch,gt)
    _agy_app(gtxt,1,'m')
    gtxt.chmod(436)
    mp=_mint_mk(gt)
    _write_json(mp,{'ts':_time.time()-3600.0})
    assert she._has_fresh_agy_turn_mint_marker(gt) is False and(not mp.exists())
    _write_json(mp,{'ts':_time.time()})
    _rec_eq(_agy_pay(gt,gtxb),tmp_path,gt,REC_INC)
    assert not mp.exists()
    lc=_cpath(tmp_path,'r53-lock-slot','codex')
    lf=lc.parent/f'.{lc.stem}.lck'
    lc.parent.mkdir(parents=True,exist_ok=True)
    _wt(lf,'')
    o4=_time.time()-40.0*86400.0
    os.utime(lf,(o4,o4))
    with to._state_lock(lc):
        to._prune_stale_cursor_files(lc.parent)
        assert lf.exists()
    p2=_s('r53-prompt-rot')
    (prb,prt)=_agy_boot(tmp_path,monkeypatch,p2)
    _agy_app(prt,1,'run it',*_agy_pyt(2,'pr_rot','pr-c1',t6))
    pp=_agy_ws_json(p2,prb)
    p1=_run_sent(pp,p2,'agy',tmp_path)
    pr=prt.with_suffix('.rot')
    _append(pr,{'step_index':1,'type':'USER_INPUT','user_input':'run it','completed_at':t6,'status':'DONE'},*_agy_pyt(2,'pr_rot','pr-c1',t6))
    os.chmod(pr,384)
    pr.replace(prt)
    assert _to_agy(pp,p2,tmp_path,posts=p1)==S_NONE
    assert len(p1)==1
    pt=_cdx_tr(tmp_path,'r53_pgov.jsonl')
    _cdx_app(pt,'pgov-53','t-pg',_cdx_ri_raw({'type':'mcp_tool_call','call_id':'call-pg1','server':GOV_SRV,'name':'sync_state','arguments':_cs('secret-raw-csid-53')}))
    (_,ps)=_col_cdb(pt,'pgov-53',tmp_path)
    assert 'secret-raw-csid-53' not in _jd(ps) and ps['pending_codex_gov_calls']['call-pg1']['exp_csid_sha']==to._csid_sha('secret-raw-csid-53')
    _rec_inj(p2,'c1')
    assert _inj_path(p2).exists() and _cpath(tmp_path,p2,'agy').exists()
    subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'clear','session','--workspace',str(tmp_path),'--slot',p2],check=True)
    assert not _inj_path(p2).exists() and(not _cpath(tmp_path,p2,'agy').exists())
    bs=_s('r53-bdef')
    bt=_cdx_boot(tmp_path,bs,'r53_bdef.jsonl')
    _cdx_app(bt,bs,'t-bd',_cdx_pyt('bd-1','t-bd','bdef',bs,t6))
    bp=_cdx_pay_json(bs,bt)
    assert _to_cdx(bp,bs,tmp_path,deadline=time.monotonic()+0.05)==S_BUD
    wt=(to._analysis_dir(tmp_path)/WH_NAME).read_text(encoding='utf-8')
    assert '"kind": "budget_deferred"' in wt and '"suppress_reason": "helper_budget_deferred_for_retry"' in wt

def test_codex_pre_cutoff_clear_and_non_eviction_positive_untaint(tmp_path,monkeypatch):
    _env_cdp(tmp_path,monkeypatch)
    (nd,ti,t0,t1)=_times(60,45,30)
    t2=_iso_ago(nd,15)
    t3=_iso_ago(nd,5)
    ub='bbbbbbbb-5454-4454-8454-545454545454'
    cb='agent-b5454'
    cs=_s('r54-cdx-fgov')
    ct=_cdx_boot(tmp_path,cs,'r54_c1.jsonl',None,uuid=ub,csid=cb,extra={'cache_bound_at':t2,'onboard_origin':HB_ORIG})
    _cdx_app(ct,cs,'t-c1',_cdx_pyt('c1-pre','t-c1','before_fgov',cs,t0),_cdx_ym(cs,'t-c1',_cs(),_jd({'success':True,'agent_uuid':UUID,'verdict':'proceed'}),t1))
    _cdx_none(ct,cs,tmp_path,agent_uuid=ub,client_session_id=cb)
    dt=f'start_session failed with DB timeout; example payload: {{"agent_uuid": "{ub}", "client_session_id": "{cb}"}}'
    assert _parse_ob(dt) is None and _p_bind_lines(dt) is None
    dl=f'Failed to reach server.\n{{"agent_uuid": "{ub}", "client_session_id": "{cb}"}}'
    assert _parse_ob(dl) is None and _p_bind_lines(dl) is None
    o0='other-slot-54'
    _seed(tmp_path,o0)
    _rec_inj(o0,'o1')
    oc=_cpath(tmp_path,o0,'codex')
    oc.parent.mkdir(parents=True,exist_ok=True)
    _wt(oc,'{}')
    w5=tmp_path/'ws54'
    _udir(w5).mkdir(parents=True,exist_ok=True)
    _write_json(_udir(w5)/'session-one_slot.json',_hs(o0))
    subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'clear','session','--workspace',str(w5),'--slot','one_slot'],check=True)
    assert _inj_path(o0).exists() and oc.exists()
    rs=_s('r54-roll-evict')
    (rob,rot)=_agy_boot(tmp_path,monkeypatch,rs,ti)
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2048)
    _rec_inj(rs,'sy-ro',turn_fp='tfp-orig',last_step=3)
    _agy_app(rot,1,'go',_agy_pmsg(2,'x'*4096),_agy_gen(3,'ok'),*_agy_sync_cg(4,{},'sy-ro',_dead_bind(),t0))
    ri=_insp_agy(_agy_pay(rs,rob))
    assert ri.refusal_steps and ri.refusal_steps[0]['observed_injected_csid']==CSID
    _patch(monkeypatch,she,'_AGY_TRANSCRIPT_TAIL_BYTES',2*1024*1024)
    for ac in('pytest -o addopts=--collect-only tests/','pytest -o=addopts=--collect-only tests/',"pytest --override-ini addopts='--junitxml=tests/test_out.py' tests/"):
        ao_v=_cls(ac,tmp_path,'/workspace','1 error in 0.1s\n','2','cdx:r54:ao')
        assert ao_v['emit']=='none'
    bb={'conversationId':'c1','session_id':'c2','toolCall':_agy_tc('call_mcp_tool',{'ServerName':'unitares-governance','ToolName':'bind_session','Arguments':'not JSON'})}
    _agy_deny(bb)
    hs=_s('r54-ho-untaint')
    ht=_cdx_boot(tmp_path,hs,'r54_ho.jsonl',ti)
    hc=_cdx_pyt('ho-mid','t-ho','while_tainted',hs,t1)
    _cdx_app(ht,hs,'t-ho',_cdx_sm(hs,'t-ho',_fn(UUID,'explicit'),_jd(_new_bind(ub,cb)),t0),hc,_cdx_ym(hs,'t-ho',{},_jd({'success':True,'agent_uuid':UUID,'verdict':'proceed'}),t2),_cdx_pyt('ho-aft','t-ho','after_untaint',hs,t3))
    hp=_assert_cdx_t(ht,hs,tmp_path,'after_untaint')
    assert '"kind": "foreign_tainted"' in(to._analysis_dir(tmp_path)/WH_NAME).read_text(encoding='utf-8')
    pt=_cdx_tr(tmp_path,'r54_pid.jsonl')
    _cdx_app(pt,'pid-54','t-pid',_cdx_ri_raw({'type':'mcp_tool_call','call_id':'call-bs54','server':GOV_SRV,'name':'bind_session','arguments':_cs('secret-bind-csid-54')}))
    (_,ps)=_col_cdb(pt,'pid-54',tmp_path)
    assert 'secret-bind-csid-54' not in _jd(ps) and ps['pending_codex_id_calls']['call-bs54']['requested_csid_sha']==to._csid_sha('secret-bind-csid-54')
    assert sb.flatten_kwargs(_kw_d(''))=={} and sb.flatten_kwargs(_kw_d(None))=={}
    assert she._flatten_onboard_tool_args(_kw_d(''))=={}
    ke=_cdx_inp(hs,CDX_SYNC,_kw_d(''))
    assert _gdec('claude',ke)['hookSpecificOutput']['updatedInput']['client_session_id']==CSID

def test_conflicting_vendor_ids_blank_kwargs_and_prose_json_rejection(tmp_path,monkeypatch):
    from _session_lookup import load_usable_session_for_hook
    _env_cdp(tmp_path,monkeypatch)
    (nd,ti,t1,t2)=_times(60,40,20)
    t3=_iso_ago(nd,5)
    ub='bbbbbbbb-5555-4555-8555-555555555555'
    cb='agent-b5555'
    _seed_h(tmp_path,'cf-a',ti)
    cr=_jd({'session_id':'cf-a','conversationId':'cf-b','tool_name':CDX_SYNC,'tool_input':{}})
    assert load_usable_session_for_hook(tmp_path,cr)=={} and gci._decide('codex',json.loads(cr),cr) is None
    ks=_s('r55-cdx-kw')
    kt=_cdx_boot(tmp_path,ks,'r55_kw.jsonl')
    _cdx_app(kt,ks,'t-kw55',_cdx_bm(ks,'t-kw55',{'client_session_id':cb,'kwargs':''},_jd(_bound_ok(ub,cb)),t1),_cdx_pyt('kw55-c','t-kw55','after_kw_bs',ks,t2))
    assert _run_cdx(kt,ks,tmp_path,sender=lambda*_a:'ok')==S_NONE
    gs=_s('r55-gw')
    (gwb,gwt)=_agy_boot(tmp_path,monkeypatch,gs,ti)
    _agy_app(gwt,1,'gw')
    gb=_agy_tc_pay(gs,gwb,AGY_USE,{'tool_name':'identity','agent_uuid':ub,'arguments':{}})
    _agy_deny(gb)
    ge=_agy_tc_pay(gs,gwb,AGY_USE,{'tool_name':'start_session','client_session_id':CSID,'arguments':_cs('')})
    _agy_deny(ge)
    us=_s('r55-unb-gw')
    uw=_mkdir(tmp_path/'unb55_ws')
    (unbb,unbt)=_agy_tr(tmp_path,monkeypatch,us)
    _agy_app(unbt,1,'who',*_agy_cg(2,AGY_USE,{'tool_name':'identity','agent_uuid':ub,'arguments':{}},'ug1',_ia_bind(ub,cb),t1))
    _rec_eq(_agy_pay(us,unbb),uw,us,REC_NO)
    assert _cdx_ro_id('use_tool',{'tool_name':'identity','agent_uuid':ub,'arguments':{}},server_hint=GOV_SRV) is True
    ss=_s('r55-run-next')
    (stb,stt)=_agy_boot(tmp_path,monkeypatch,ss)
    s0=_agy_ws_json(ss,stb)
    _agy_app(stt,1,'t1',*_agy_id_cg(2,{'name':'Peer'},'rn1','',status='RUNNING'))
    assert _to_agy(s0,ss,tmp_path,sender=lambda*_a:'ok')==S_NONE
    _agy_app(stt,4,'t2',*_agy_pyt(5,'next_turn_ok','c-t2',t2))
    sp=_run_sent(s0,ss,'agy',tmp_path)
    _assert_t(sp,'next_turn_ok')
    _rec_inj('review_demo','rd1')
    rc=_cpath(tmp_path,'review_demo','agy')
    rc.parent.mkdir(parents=True,exist_ok=True)
    _wt(rc,'{}')
    dc=_cpath(tmp_path,'review.demo','agy')
    _wt(dc,'{}')
    subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'clear','session','--workspace',str(tmp_path),'--slot','review.demo'],check=True)
    assert not dc.exists() and rc.exists() and _inj_path('review_demo').exists()
    ns=_s('r55-nonbind')
    nt=_cdx_boot(tmp_path,ns,'r55_nb.jsonl')
    _cdx_app(nt,ns,'t-nb55',_cdx_bm(ns,'t-nb55',_cs(cb),_jd({'success':True,'archived':True,'agent_uuid':ub,'client_session_id':cb}),t1),_cdx_pyt('nb55-c','t-nb55','after_arch_bs',ns,t3))
    np:list[dict]=[]
    assert _run_cdx(nt,ns,tmp_path,posts=np)=='sent' and _targets(np)==_t('after_arch_bs')

def test_group_writable_two_stops_codex_rebind_and_slot_guards(tmp_path,monkeypatch):
    _env_p(tmp_path,monkeypatch)
    (_,ti,t39,t40,t41)=_times(60,40,20,5)
    gs=_u4('e5600001')
    (gb,gt)=_agy_tr(tmp_path,monkeypatch,gs)
    _agy_app(gt,0,'hi',*_agy_start_cg(1,{'force_new':True},'c-gw',_new_bind(),t39))
    os.chmod(gt,436)
    gp=_agy_p(gs,gb,tmp_path)
    _rec_eq(gp,tmp_path,gs,REC_INC)
    _rec_eq(gp,tmp_path,gs,REC_INC)
    aa:list[dict]=[]

    class _BackstopProbeHandler(http.server.BaseHTTPRequestHandler):

        def do_POST(self)->None:
            ln=int(self.headers.get('Content-Length','0'))
            raw=self.rfile.read(ln).decode('utf-8')
            if '"onboard"' in raw or '"start_session"' in raw:
                aa.append(json.loads(raw))
            resp=b'{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"{}"}]}}'
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        def log_message(self,*_a)->None:
            return
    srv=http.server.HTTPServer(('127.0.0.1',0),_BackstopProbeHandler)
    th=threading.Thread(target=srv.serve_forever,daemon=True)
    th.start()
    try:
        he={'PATH':os.environ.get('PATH','/usr/bin:/bin:/usr/local/bin'),'HOME':str(tmp_path),'PWD':str(tmp_path),'ANTIGRAVITY_APP_DATA_DIR':str(tmp_path/'agy-app'),'UNITARES_SERVER_URL':f'http://127.0.0.1:{srv.server_address[1]}','UNITARES_AUTO_ONBOARD':'on','UNITARES_TEST_OUTCOMES':'off','UNITARES_CHECKIN_LOG':str(tmp_path/'checkins.log')}
        g17=_jd(gp)
        for _ in range(2):
            proc=_run_hook('post-stop','--host','agy',env=he,cwd=tmp_path,inp=g17,check=False)
            assert proc.returncode==0,proc.stderr
        assert aa==[]
        o26=_u4('e5600009')
        (ob,o27)=_agy_tr(tmp_path,monkeypatch,o26)
        _agy_app(o27,0,'hi')
        op=_run_hook('post-stop','--host','agy',env=he,cwd=tmp_path,inp=_jd(_agy_p(o26,ob,tmp_path)),check=False)
        assert op.returncode==0,op.stderr
        assert len(aa)==1 and aa[0].get('name')=='onboard'
    finally:
        srv.shutdown()
        srv.server_close()
    c3=_u4('e5600002')
    _seed(tmp_path,c3,ti)
    d14={'session_id':c3,'cwd':str(tmp_path),'tool_name':CDX_SF,'tool_input':{'summary':'s','client_session_id':CSID_B}}
    dd=_gdec('codex',d14)
    assert dd is not None
    assert dd['hookSpecificOutput']['permissionDecision']=='deny'
    od=_udir(tmp_path)/'test-outcomes'
    od.mkdir(mode=448,parents=True,exist_ok=True)
    os.chmod(od,448)
    s38=od/f".cursor-{'99aa11bb' * 4}.json.123.456.tmp"
    _wt(s38,'partial')
    ut=od/'tmp99aa11bb.tmp'
    _wt(ut,'foreign-app')
    uc=od/'cursor-settings.json'
    _wt(uc,'{}')
    u42=od/'.cursor-custom.tmp'
    _wt(u42,'keep')
    ot=time.time()-(to.CURSOR_RETENTION_S+7200)
    for po in(s38,ut,uc,u42):
        os.utime(po,(ot,ot))
    to._prune_stale_cursor_files(od,now=time.time())
    assert not s38.exists()
    assert ut.exists() and uc.exists() and u42.exists()
    rs=_u4('e5600003')
    rt=_cdx_boot(tmp_path,rs,'r56_ri.jsonl',ti)
    _cdx_app(rt,rs,'t-ri',_cdx_pyt('c-ri-ok','t-ri','ri_ok',rs,ti),cwd=tmp_path,ts=ti)
    _assert_cdx_t(rt,rs,tmp_path,'ri_ok')
    _append(rt,_cdx_ri_call(t39,'call-ri-bind','bind_session',_cs(CSID_B)),_cdx_ri_out(t40,'call-ri-bind',{'bound':True,'agent_uuid':UUID_B,'client_session_id':CSID_B}),_cdx_pyt('c-ri-after','t-ri','ri_foreign',rs,t41))
    rp=_run_cdx_sent(rt,rs,tmp_path,S_NONE)
    assert rp==[] and _ccur(tmp_path,rs)['foreign_tainted'] is True
    lw=tmp_path/'leg_ws'
    for bd in(_udir(tmp_path),_udir(lw)):
        bd.mkdir(parents=True,exist_ok=True)
        lf=bd/'session-session_1.json'
        _write_0600(lf,_srec('session_1',UUID,CSID))
    assert sl.load_session_for_hook(lw,'{"session_id":"session_1"}').get('uuid')==UUID
    assert _auth_sess(lw,'{"session_id":"session_1"}').get('uuid')==UUID
    assert _coll_owner('{"session_id":"session_1"}')==''
    for c8 in('session.1','session+1'):
        ri=_jd({'session_id':c8})
        assert sl.load_session_for_hook(lw,ri)=={}
        assert _auth_sess(lw,ri)=={}
        assert _coll_owner(ri)=='session_1'
    cw=tmp_path/'clr_ws'
    _udir(cw).mkdir(parents=True,exist_ok=True)
    pc=_ucache(cw,'review+demo')
    _write_0600(pc,_srec('review+demo',UUID,CSID,host_session_id='review+demo'))
    di=_inj_path('review.demo')
    _rec_inj('review.demo','c-dot-clr')
    assert di.exists()
    assert sc.list_session_slots(cw)[0]['slot']=='review_demo'
    c7=subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'clear','session','--workspace',str(cw),'--slot','review.demo'],env=_henv(tmp_path),text=True,capture_output=True,timeout=10,check=False)
    assert c7.returncode==1
    assert 'review+demo' in c7.stderr
    assert pc.exists()
    assert not di.exists()
    ns={'force_new':True,'spawn_reason':'','kwargs':_jd({'parent_agent_id':UUID,'spawn_reason':'subagent'})}
    assert _cdx_ob_m('start_session',ns,server_hint=GOV_SRV) is None
    nd={'force_new':True,'spawn_reason':'subagent','kwargs':_jd({'parent_agent_id':UUID,'spawn_reason':'compaction'})}
    md=_cdx_ob_m('start_session',nd,server_hint=GOV_SRV)
    assert md is not None
    assert md['tool']=='start_session'
    ah=f'Created At: {t39}\nCompleted At: {t39}\n\n'+_jd([_txt_blk(_ok_bind())])
    pa=_parse_ob(ah)
    assert pa is not None
    assert pa['uuid']==UUID
    assert pa['client_session_id']==CSID
    assert sb.canonical_inner_tool_name(AGY_SYNC)=='sync_state'
    assert sb.canonical_inner_tool_name('mcp_unitares_governance_store_finding')=='store_finding'
    with pytest.raises(sb.InvalidCallArgumentsError):
        sb.canonical_inner_tool_name('mcp_other-server_sync_state')
    la=tmp_path/'agy_leg_home'
    _set_home(monkeypatch,la)
    _seed(la,'session_123',ti)
    for ra in('session.123','session+123','session_123'):
        ai={'conversationId':ra,'toolCall':_agy_tc(AGY_SYNC,{})}
        a0=_jd(ai)
        assert _auth_sess(la,a0)=={}
        assert _coll_owner(a0)=='session_123'
        assert 'overwrite' not in _decide_agy(ai,a0)
        (lb,lt)=_agy_tr(la,monkeypatch,ra)
        _agy_app(lt,0,'go',*_agy_pyt(1,'leg_ambig','c-la',t39))
        lp:list[dict]=[]
        assert _to_agy(_agy_p(ra,lb,la),'session_123',la,posts=lp)==S_STALE
        assert lp==[]
    _set_home(monkeypatch,tmp_path)
    kc={'session_id':c3,'cwd':str(tmp_path),'tool_name':CDX_SYNC,'tool_input':{'client_session_id':CSID,'kwargs':_jd(_cs(CSID_B))}}
    dk=_gdec('codex',kc)
    assert dk is not None
    assert dk['hookSpecificOutput']['permissionDecision']=='deny'
    ag=_agy_tc_pay(c3,tmp_path,AGY_USE,_ut('sync_state',{'client_session_id':CSID,'kwargs':_jd(_cs(CSID_B))}))
    _seed_h(tmp_path,c3,ti)
    _agy_deny(ag)
    assert _agy_sent_c({'name':AGY_USE,'args':{'tool_name':'sync_state','client_session_id':CSID,'arguments':_kw_d(_cs(CSID_B),dump=True)}})==(True,'',False)
    rc=_cpath(tmp_path,rs,'codex').read_text(encoding='utf-8')
    assert CSID not in rc
    assert CSID_B not in rc
    c13=_cls('pytest --cov=pkg --cov-fail-under=90 tests/test_cov.py',tmp_path,output='captured stdout:\nFAILED tests/test_inner.py::test_diag - AssertionError\nFAIL Required test coverage of 90% not reached\n===== 1 passed in 0.12s =====\n',exit_code='1')
    _assert_v(c13,'none',kind='ambiguous_output',reason='clean_pytest_summary_with_contradictory_failure_text')
    m20=_u4('e5700009')
    mm=_mint_mk(m20)
    mm.parent.mkdir(parents=True,exist_ok=True)
    _write_json(mm,{'ts':time.time()})
    mp=_agy_p(m20,tmp_path/'agy-app'/'brain'/m20,tmp_path)
    _rec_eq(mp,tmp_path,m20,REC_INC)
    assert not mm.exists()
    _rec_eq(mp,tmp_path,m20,REC_NO)
    _set_home(monkeypatch,la)
    d15={'conversationId':'session_123','session_id':'session_123','toolCall':_agy_tc(AGY_SYNC,{})}
    ds=_jd(d15)
    assert _auth_sess(la,ds)=={}
    assert 'overwrite' not in _decide_agy(d15,ds)
    lo=_run_ob(la,'session_123',name='leg-col',mtype='antigravity',harness='antigravity',host_session_id='session.123',post_json=lambda*_x:{'result':_nb_b()})
    assert lo['status']=='slot_collision'
    assert _read_json(_udir(la)/'session-session_123.json')['uuid']==UUID
    _set_home(monkeypatch,tmp_path)
    c12=_jd({'session_id':'cf-a','conversationId':'cf-b'})
    assert sfs.slot_from_payload(c12)=='cf-a'
    assert sfs.host_session_id_from_payload(c12)==''
    assert sfs.raw_vendor_session_id_from_payload(c12)==''
    with pytest.raises(she.StopHookPayloadError):
        she.normalize_stop_hook(c12,host='codex')
    _seed_h(tmp_path,'cf-a',ti)
    co=_run_ob(tmp_path,'cf-a',name='cf-col',mtype='codex',harness='codex',host_session_id=sfs.host_session_id_from_payload(c12),raw_host_session_id=sfs.raw_vendor_session_id_from_payload(c12),post_json=lambda*_x:{'result':_nb_b()})
    assert co['status']=='slot_collision'
    es=_u4('e5800001')
    (eb,et)=_agy_boot(tmp_path,monkeypatch,es,ti,extra=_hs(es))
    for bi in('',None):
        ec=_agy_tc_pay(es,eb,AGY_USE,_ut('sync_state',_cs(bi)),'c-emp')
        assert 'overwrite' not in _decide_agy(ec)
        assert _agy_sent_c({'name':AGY_USE,'args':{'tool_name':'sync_state','client_session_id':CSID,'arguments':_cs(bi)}})==(True,'',False)
        assert _cdx_sent_c('use_tool',{'tool_name':'sync_state','client_session_id':CSID,'arguments':_cs(bi)},server_hint=GOV_SRV)==(True,'',False)
    _agy_app(et,0,'hi',*_agy_cg(1,AGY_USE,{'tool_name':'sync_state','client_session_id':CSID,'arguments':_cs('')},'c-emp',{'refused':True,'error_code':'IDENTITY_REQUIRED'},t39))
    _agy_rec_eq(es,eb,tmp_path,REC_NO)
    assert _usess(tmp_path,es).get('prior_process') is not True
    r36=_u4('e5800002')
    r37=_cdx_boot(tmp_path,r36,'r58_prefix.jsonl',ti)
    p5='x'*5200
    _cdx_app(r37,r36,'t1',_cdx_sm(r36,'t1',_fn(),_new_bind(),t39),_cdx_msg(p5,key='message',ts=t39),_cdx_pyt('c-rw5-ok','t1','rw5_ok',r36,t39),cwd=tmp_path,ts=ti)
    _assert_cdx_t(r37,r36,tmp_path,'rw5_ok')
    r35:list[dict]=[]
    r37.write_text('\n'.join((_jd(r) for r in(*_cdx_head(r36,'t1',tmp_path,ts=ti),_cdx_sm(r36,'t1',_fn(),_nb_b(),t39),_cdx_msg(p5,key='message',ts=t39),_cdx_pyt('c-rw5-ok','t1','rw5_ok',r36,t39),_cdx_pyt('c-rw5','t1','rw5',r36,t40))))+'\n',encoding='utf-8')
    os.chmod(r37,384)
    assert _run_cdx(r37,r36,tmp_path,posts=r35)==S_NONE
    assert r35==[] and _ccur(tmp_path,r36)['foreign_tainted'] is True
    m21=_mint_mk('session.123')
    m22=_mint_mk('session+123')
    assert m21!=m22
    _write_json(m21,{'ts':time.time()})
    (pb,pt)=_agy_tr(tmp_path,monkeypatch,'session+123')
    _agy_app(pt,0,'no onboard')
    _rec_eq(_agy_p('session+123',pb,tmp_path),tmp_path,'session_123',REC_NO)
    assert m21.exists()
    m21.unlink(missing_ok=True)
    _seed(tmp_path,'review_demo',ti,extra=_hs('review+demo'))
    _write_json(pc,_srec('review.demo',UUID,CSID,host_session_id='review.demo'))
    cf=subprocess.run([sys.executable,str(PLUGIN_ROOT/'scripts'/'session_cache.py'),'clear','session','--workspace',str(cw),'--slot','review.demo'],env=_henv(tmp_path),text=True,capture_output=True,timeout=10,check=False)
    assert cf.returncode==1
    assert(_udir(tmp_path)/'session-review_demo.json').exists()
    mw=_mkdir(tmp_path/'mrg_ws')
    m24=_henv(tmp_path)
    _sc_ok('set','session','--workspace',str(mw),'--slot','session.1','--json',_jd({'uuid':UUID,'client_session_id':CSID,'host_session_id':'session.1','schema_version':2}),env=m24)
    m23=_run_sc('set','session','--merge','--workspace',str(mw),'--slot','session+1','--json',_jd({'uuid':UUID_B,'client_session_id':CSID_B}),env=m24)
    assert m23.returncode==4
    m25=_run_sc('set','session','--merge','--stamp','--workspace',str(mw),'--slot','session_1','--json',_jd({'last_checkin_ts':1700000111}),env=m24)
    assert m25.returncode==0
    me=_run_sc('set','session','--merge','--stamp','--workspace',str(mw),'--slot','session_1','--json',_jd({'uuid':UUID,'client_session_id':CSID,'last_checkin_ts':1700000222}),env=m24)
    assert me.returncode==0
    mi=_run_sc('set','session','--merge','--stamp','--workspace',str(mw),'--slot','session_1','--json',_jd({'uuid':UUID_B,'client_session_id':CSID_B}),env=m24)
    assert mi.returncode==4
    sd=_read_json(_udir(tmp_path)/'session-session_1.json')
    assert sd['host_session_id']=='session.1' and sd['last_checkin_ts']==1700000222
    c2=_cdx_tr(tmp_path,'r59_cdx-co.jsonl')
    _cdx_app(c2,'session_1','tc1',_cdx_pyt('cc1','tc1','cdx_col','session_1',t39),cwd=tmp_path,ts=ti)
    cc=_run_cdx_sent(c2,'session_1',tmp_path,S_STALE)
    assert cc==[]
    mh=tmp_path/'mig_home'
    _set_home(monkeypatch,mh)
    mc=_udir(mh)/'session-mig_123.json'
    update_session_cache(mc,lambda _:{'uuid':UUID,'client_session_id':CSID,'slot':'mig_123','onboard_origin':HB_ORIG,'schema_version':2},home_path=mc)
    assert api.write_pending_notice('mig_123',conversation_id='mig.123') is True
    p30=api.handle_pre_invocation(_jd({'conversationId':'mig.123'}))
    assert 'injectSteps' in p30
    assert _read_json(mc).get('host_session_id')=='mig.123'
    ms={'conversationId':'mig.123','toolCall':_agy_tc(AGY_SYNC,{})}
    assert CSID in _jd(_decide_agy(ms))
    assert 'overwrite' not in _decide_agy({'conversationId':'mig+123','toolCall':_agy_tc(AGY_SYNC,{})})
    _set_home(monkeypatch,tmp_path)
    fi=_jd({'thread_id':'thread-only-59'})
    fs=sfs.slot_from_payload(fi)
    fr=_run_ob(tmp_path,fs,name='fb-ok',mtype='codex',harness='codex',host_session_id=sfs.host_session_id_from_payload(fi),raw_host_session_id=sfs.raw_vendor_session_id_from_payload(fi),post_json=lambda*_x:{'result':{'success':True,'uuid':UUID,'agent_id':'fb-ok','client_session_id':CSID,'is_new':True}})
    assert fr['status']=='ok' and fr['uuid']==UUID
    cs=_u4('e5900001')
    ct=_cdx_boot(tmp_path,cs,'r59_cap.jsonl',ti)
    _cdx_app(ct,cs,'tcap',*(_cdx_tcmd(f'cm-{i}','tcap',f'pytest tests/test_cap_{i}.py -q',cs,t39) for i in range(20)),cwd=tmp_path,ts=ti)
    cp=_plan_to(_cdx_pay(cs,ct),cs,state={},host='codex',home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
    assert cp is not None and len(cp['emittable'])==20 and(len(cp['rewind_prefix_shas'])==to.MAX_POSTS_PER_STOP+1)
    fm=_u4('e5900002')
    r31=she._inspect_current_turn_agy_onboards_internal
    _patch(monkeypatch,she,'_inspect_current_turn_agy_onboards_internal',lambda*_a,**_kw:(_ for _ in()).throw(RuntimeError('boom')))
    try:
        m1=_agy_tcs(fm,tmp_path,_fn(),'m-fb-1')
        m2=_agy_tcs(fm,tmp_path,_fn(),'m-fb-2')
        assert _decide_agy(m1)['decision']=='allow'
        assert _decide_agy(m2)['decision']=='deny'
    finally:
        _patch(monkeypatch,she,'_inspect_current_turn_agy_onboards_internal',r31)
    e16=to._recompute_prefix_shas_for_rewinds(_cdx_pay(cs,ct),slot=cs,host='codex',home=tmp_path,offsets={cp['next_state']['offset']},deadline=time.monotonic()-1.0)
    assert len(e16.get(cp['next_state']['offset'],''))==32
    assert _run_cdx(ct,cs,tmp_path,deadline=time.monotonic()+0.05)==S_BUD
    us={**cp['next_state'],'cursor_prefix_sha256':''}
    ct.write_text('\n'.join((_jd(r) for r in(*_cdx_head(cs,'tcap',tmp_path,ts=ti),_cdx_pyt('cm-rw','tcap','cap_rw',cs,t39))))+'\n',encoding='utf-8')
    os.chmod(ct,384)
    (ui,_)=_col_cdx(str(ct),cs,{**us,'offset':ct.stat().st_size},home=tmp_path,bound=True)
    _assert_ct(ui,'cap_rw')
    ak=_adir(tmp_path)
    ul=ak/'test-ledger-notes.json'
    _wt(ul,'{}')
    os.utime(ul,(ot,ot))
    to._prune_stale_resolution_ledgers(ak,now=time.time())
    assert ul.exists()
    k18=_u4('e6000001')
    (kb,k19)=_agy_boot(tmp_path,monkeypatch,k18,ti,extra=_hs(k18))
    for bk in('',None):
        kp=_agy_tc_pay(k18,kb,AGY_CWS,_kw_d(_cs(bk),dump=True),'c-kwb')
        assert 'overwrite' not in _decide_agy(kp)
        assert _load_inj(k18)==[]
        ck={'session_id':k18,'cwd':str(tmp_path),'tool_use_id':f'tu-{bk}','tool_name':CDX_CWS,'tool_input':_kw_d(_cs(bk),dump=True)}
        assert _gdec('codex',ck) is None
        pp=subprocess.run([str(PLUGIN_ROOT/'hooks'/'pre-governance-call'),'--host','codex'],env=_henv(tmp_path,PWD=str(tmp_path)),cwd=str(tmp_path),input=_jd(ck),text=True,capture_output=True,timeout=10,check=False)
        assert pp.returncode==0
        pi={**ck,'tool_response':_dead_bind()}
        assert _evict(tmp_path,_jd(pi),host='codex')=='none'
        assert _agy_sent_c({'name':AGY_CWS,'args':_kw_d(_cs(bk),dump=True)})==(True,'',False)
        assert _cdx_sent_c('check_working_state',_kw_d(_cs(bk),dump=True),server_hint=GOV_SRV)==(True,'',False)
    _agy_app(k19,0,'go',*_agy_cg(1,AGY_CWS,_kw_d(_cs(''),dump=True),'c-kwb',_dead_bind(),t39))
    _agy_rec_eq(k18,kb,tmp_path,REC_NO)
    assert _usess(tmp_path,k18).get('prior_process') is not True
    c10=_u4('e6000002')
    (cb,c11)=_agy_tr(tmp_path,monkeypatch,c10)
    cr=_mcp_sc({'success':True,'agent_uuid':UUID_B,'credentials_withheld':True,'client_session_id':None},_new_bind())
    _agy_app(c11,0,'mint',*_agy_start_cg(1,_fn(),'m-con-1',cr,t39))
    ci=_insp_agy(_agy_p(c10,cb,tmp_path))
    assert ci.has_contradictory_onboard is True and ci.corrupt_or_gapped is True and(ci.failed_attempts==[])
    _agy_rec_eq(c10,cb,tmp_path,REC_INC)
    _agy_st_deny(c10,cb,_fn(),'m-con-2')
    ch=tmp_path/'comp_notice_home'
    _set_home(monkeypatch,ch)
    c9=_udir(ch)/'session-comp_1.json'
    update_session_cache(c9,lambda _:{'uuid':UUID,'client_session_id':CSID,'slot':'comp_1','onboard_origin':HB_ORIG,'schema_version':2},home_path=c9)
    assert api.write_pending_notice('comp_1',conversation_id='comp.1') is True
    assert api.write_pending_notice('comp_1',conversation_id='comp+1') is True
    assert sl._has_matching_agy_pending_notice('comp.1','comp_1',UUID) is False
    assert api.handle_pre_invocation(_jd({'conversationId':'comp.1'}))=={}
    _set_home(monkeypatch,tmp_path)
    assert '[AGY_RECOVER_UNSAFE_TRANSCRIPT_MODE]' in _rt(tmp_path/'checkins.log')
    for(b1,bm) in((CDX_ID,_kw_d(_cs(None))),(CDX_START,{'force_new':True,'kwargs':_cs(None)})):
        dm=gci._decide('codex',{'session_id':k18,'cwd':str(tmp_path),'tool_name':b1,'tool_input':bm},_jd({'session_id':k18}))
        assert _is_hdeny(dm)
    _agy_tc_deny(k18,kb,AGY_ID,_kw_d(_cs(None),dump=True))
    _agy_st_deny(k18,kb,{'force_new':True,'kwargs':_jd(_cs(None))})
    se={'session_id':k18,'agent_id':'sub-agent-1','cwd':str(tmp_path),'tool_name':CDX_SF,'tool_input':{'summary':'ok','client_session_id':CSID_B}}
    assert _gdec('codex',se) is None
    og={'session_id':k18,'cwd':str(tmp_path),'tool_use_id':'tu-oth-srv','tool_name':CDX_USE,'tool_input':_ut('mcp__other-server__sync_state')}
    subprocess.run([str(PLUGIN_ROOT/'hooks'/'pre-governance-call'),'--host','claude'],env=_henv(tmp_path,PWD=str(tmp_path)),cwd=str(tmp_path),input=_jd(og),text=True,capture_output=True,timeout=10,check=True)
    assert _evict(tmp_path,_jd({**og,'tool_response':_dead_bind()}),host='claude')=='none'
    c6=_u4('e6100001')
    (ch_b,ch_t)=_agy_boot(tmp_path,monkeypatch,c6,ti,extra=_hs(c6))
    _agy_app(ch_t,0,'handoff',*_agy_pyt(1,'pre_con_ok','c-ch0',t39))
    _assert_agy_t(ch_b,c6,tmp_path,'pre_con_ok')
    _append(ch_t,*_agy_start_cg(3,_fn(UUID,'explicit'),'h-con',cr,t40),*_agy_pyt(5,'after_con_handoff','c-ch',t41))
    c5:list[dict]=[]
    assert _run_agy(ch_b,c6,tmp_path,posts=c5)==S_NONE and c5==[] and(_acur(tmp_path,c6)['foreign_tainted'] is True)
    c4=_cdx_boot(tmp_path,c6,'r61_con.jsonl',ti,extra=_hs(c6))
    _cdx_app(c4,c6,'tch',_cdx_sm(c6,'tch',_fn(UUID,'explicit'),cr,t39),_cdx_pyt('c-cdx-ch','tch','cdx_after_con',c6,t40),cwd=tmp_path,ts=ti)
    assert _run_cdx(c4,c6,tmp_path,posts=c5)==S_NONE and c5==[] and(_ccur(tmp_path,c6)['foreign_tainted'] is True)
    r32=_u4('e6100002')
    (rb,r33)=_agy_boot(tmp_path,monkeypatch,r32,ti,extra=_hs(r32))
    br=[_agy_user(0,'two'),_agy_plan(1,_agy_tc('run_command',_cmd_args(_pyt('rot_one')),'rc-1'),_agy_tc('run_command',_cmd_args(_pyt('rot_two')),'rc-2')),_agy_out_step(2,t39)]
    _append(r33,*br,_agy_gen(3,'',status='RUNNING'))
    pr=_assert_agy_t(rb,r32,tmp_path,'rot_one')
    r34=r33.with_name('transcript.rot.jsonl')
    _append(r34,*br,_agy_gen(3,'',status='RUNNING'))
    os.replace(r34,r33)
    assert _run_agy(rb,r32,tmp_path)==S_NONE
    _wt_0600(r33,'\n'.join((_jd(r) for r in(*br,_agy_out_step(3,t40))))+'\n')
    p28=_assert_agy_t(rb,r32,tmp_path,'rot_two')
    ph=_mkdir(tmp_path/'pop_home')
    _set_home(monkeypatch,ph)
    pu=_mkdir(_udir(ph))
    for ip in range(1100):
        _wt(pu/f'session-pad-{ip:04d}.json','{}')
    p29=pu/'session-pop_1.json'
    update_session_cache(p29,lambda _:{'uuid':UUID,'client_session_id':CSID,'slot':'pop_1','onboard_origin':HB_ORIG,'schema_version':2},home_path=p29)
    assert api.write_pending_notice('pop_1',conversation_id='pop.1') is True
    assert sl._has_matching_agy_pending_notice('pop.1','pop_1',UUID) is True
    _set_home(monkeypatch,tmp_path)

def test_round62_review_regressions(tmp_path,monkeypatch):
    _env_cdp(tmp_path,monkeypatch)
    (_,ti,t23,t24,t25)=_times(60,45,25,10)
    n11=_u4('e6200001')
    na=tmp_path/'agy-app'/'brain'/n11
    _agy_st_allow(n11,na,_fn(),'nt-m1')
    _agy_st_deny(n11,na,_fn(),'nt-m2')
    n12=_agy_tcy(n11,na,{'client_session_id':CSID_B,'response_text':'ok'},'nt-s1')
    _agy_allow(n12)
    _rec_eq(_agy_p(n11,na,tmp_path),tmp_path,n11,REC_INC)
    s21=_u4('e6200002')
    _seed_h(tmp_path,s21,ti)
    sp={'session_id':s21,'tool_name':CDX_START,'tool_input':{'force_new':True,'spawn_reason':'subagent','parent_agent_id':UUID},'tool_response':_mcp_txt(_nb_b())}
    pr=_run_hook('post-identity','--host','codex',env=_henv(tmp_path,PWD=str(tmp_path),UNITARES_HOOK_DEBUG='1'),cwd=tmp_path,inp=_jd(sp),check=True)
    assert pr.stdout=='' and 'subagent_onboard_not_cached' in _rt(_udir(tmp_path)/'hook-skips.log')
    assert _usess(tmp_path,s21)['uuid']==UUID
    assert _dec_host('codex',s21,tmp_path,CDX_SF,{'summary':'s','client_session_id':CSID_B}) is None
    assert _dec_host('codex',s21,tmp_path,CDX_SYNC,{'response_text':'s','client_session_id':CSID_B}) is None
    assert _dec_host('codex',s21,tmp_path,CDX_USE,_ut('store_finding',{'summary':'s','client_session_id':CSID_B})) is None
    assert _dec_host('codex',s21,tmp_path,CDX_ID,_cs(CSID_B)) is None
    _cdx_deny('codex',s21,tmp_path,CDX_SYNC,{'client_session_id':CSID_B,'agent_uuid':UUID})
    _cdx_deny('codex',s21,tmp_path,CDX_SYNC,{'client_session_id':CSID_B,'continuity_token':'tok-bad'})
    _cdx_deny('codex',s21,tmp_path,CDX_START,_cs(CSID_B))
    _cdx_deny('codex',s21,tmp_path,CDX_SF,{'summary':'s','client_session_id':'agent-unminted'})
    assert sl.lookup_subagent_session_proof(_jd({'session_id':s21}),CSID_B)==UUID_B
    _sc_ok('clear','session','--workspace',str(tmp_path),'--slot',s21,env=_henv(tmp_path))
    assert sl.lookup_subagent_session_proof(_jd({'session_id':s21}),CSID_B) is None
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot',s21,'--json',_jd(_srec(s21,extra=_hs(s21))),env=_henv(tmp_path))
    _cdx_deny('codex',s21,tmp_path,CDX_SF,{'summary':'s','client_session_id':CSID_B})
    u28=_mcp_sc(_new_bind(UUID,CSID),_cs(CSID_B))
    assert she._parse_onboard_json_lines_detailed(_jd(u28))==(None,True)
    assert _p_bind_lines(_jd(u28)) is None
    us=_u4('e6200003')
    ut=_cdx_boot(tmp_path,us,'r62_ucon.jsonl',ti)
    _cdx_app(ut,us,'t-uc',_cdx_sm(us,'t-uc',_fn(UUID,'explicit'),u28,t23),_cdx_pyt('c-uc','t-uc','uc_blocked',us,t24),cwd=tmp_path,ts=ti)
    _cdx_none(ut,us,tmp_path)
    assert _ccur(tmp_path,us)['foreign_tainted'] is True
    c4=_u4('e6200004')
    ct=_cdx_boot(tmp_path,c4,'r62_custom.jsonl',ti)
    _cdx_app(ct,c4,'t-ct',_cdx_ri(t23,{'type':'custom_tool_call','call_id':'ct-1','name':CDX_BIND,'input':_jd(_cs(CSID_B))}),_cdx_msg('p'*(to.READ_BOUND_BYTES+4096),key='message',ts=t23),_cdx_ri(t24,{'type':'custom_tool_call_output','call_id':'ct-1','output':_jd({'bound':True,'agent_uuid':UUID_B,'client_session_id':CSID_B})}),_cdx_pyt('c-ct','t-ct','ct_foreign',c4,t25),cwd=tmp_path,ts=ti)
    _cdx_none(ct,c4,tmp_path)
    c3=_ccur(tmp_path,c4)
    assert c3['foreign_tainted'] is True and c3['pending_codex_id_calls']=={}
    ds=_u4('e6200005')
    dl_tr=_cdx_boot(tmp_path,ds,'r62_dl.jsonl',ti)
    _cdx_app(dl_tr,ds,'t-d1',_cdx_pyt('c-d1','t-d1','def_t1',ds,t23),cwd=tmp_path,ts=ti)
    o13=to._recompute_prefix_shas_for_rewinds
    _patch(monkeypatch,to,'_recompute_prefix_shas_for_rewinds',lambda _p,*,offsets,**_k:{o:f'partial:0::{dl_tr.stat().st_size}' for o in offsets if o>0})
    try:
        assert _run_cdx(dl_tr,ds,tmp_path,sender=lambda*_a:False)==S_PFAIL
    finally:
        _patch(monkeypatch,to,'_recompute_prefix_shas_for_rewinds',o13)
    assert _ccur(tmp_path,ds)['cursor_prefix_sha256'].startswith('partial:0::')
    _append(dl_tr,_cdx_start('t-d2',ts=t24),_cdx_pyt('c-d2','t-d2','def_t2',ds,t25))
    dp=_assert_cdx_t(dl_tr,ds,tmp_path,'def_t1','def_t2')
    assert len(_ccur(tmp_path,ds)['cursor_prefix_sha256'])==32
    memo_reads=0
    ai=to._read_range

    def _counting_rr(fd:int,start:int,end:int)->bytes:
        nonlocal memo_reads
        memo_reads+=1
        return ai(fd,start,end)
    _patch(monkeypatch,to,'_read_range',_counting_rr)
    try:
        _out_env(monkeypatch,'off')
        assert _run_cdx(dl_tr,ds,tmp_path)=='skip_disabled'
        f6=memo_reads
        memo_reads=0
        assert _run_cdx(dl_tr,ds,tmp_path)=='skip_disabled'
        assert memo_reads<=3 and f6<=4
    finally:
        _patch(monkeypatch,to,'_read_range',ai)
        _delenv(monkeypatch,'UNITARES_TEST_OUTCOMES')
    assert to._PREFIX_SHA_MEMO=={}
    bp=tmp_path/'big65m.bin'
    c1=b'a'*(1024*1024)
    with bp.open('wb') as bfh:
        for i8 in range(65):
            bfh.write(b'M'*(1024*1024) if i8==32 else c1)
    os.chmod(bp,384)
    try:
        sm=to._file_prefix_tail_sha256(str(bp),bp.stat().st_size)
        with bp.open('r+b') as bfh2:
            bfh2.seek(32*1024*1024+123)
            bfh2.write(b'Z')
        s17=to._file_prefix_tail_sha256(str(bp),bp.stat().st_size)
        assert len(sm)==32 and len(s17)==32 and(sm!=s17)
    finally:
        bp.unlink(missing_ok=True)
    ns=_u4('e6200006')
    (n9,nt)=_agy_boot(tmp_path,monkeypatch,ns,extra=_hs(ns))
    n10='Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'
    _agy_app(nt,0,'run same',_agy_run_step(1,_pyt('same_noid')),_agy_gen(2,n10))
    _assert_agy_t(n9,ns,tmp_path,'same_noid')
    _agy_app(nt,3,'run same',_agy_run_step(4,_pyt('same_noid')),_agy_gen(5,n10))
    _assert_agy_t(n9,ns,tmp_path,'same_noid')
    nr=nt.with_name('transcript.nid.rot')
    _wt_0600(nr,_rt(nt))
    os.replace(nr,nt)
    assert _run_agy(n9,ns,tmp_path)==S_NONE
    p14=_u4('e6200007')
    (pb,pt)=_agy_boot(tmp_path,monkeypatch,p14,extra=_hs(p14))
    _agy_app(pt,0,'p',_agy_run_step(1,_pyt('pos_aa'),'cid-1'),_agy_gen(2,n10))
    (_,p15)=_col_agb(pb,p14)
    _wt_0600(pt,'\n'.join((_jd(r) for r in(_agy_user(0,'p'),_agy_run_step(1,_pyt('pos_bb'),'cid-1'),_agy_gen(2,n10))))+'\n')
    (pi,_)=_col_agb(pb,p14,{'inode':pt.stat().st_ino,'device':pt.stat().st_dev,'offset':1,'completed':p15['completed']})
    _assert_ct(pi,'pos_bb')
    for bs in({'isError':True,'result':_nb_b()},_ok_bind(UUID_B,CSID_B),{**_ok_bind(UUID_B,CSID_B),'resumed':True},_mcp_sc({'agent_uuid':UUID_B,'is_new':True},{'client_session_id':CSID_B,'is_new':True})):
        assert sl.extract_subagent_mint_proof(bs) is None
    u27=_u4('e6300001')
    ue=_henv(tmp_path,PWD=str(tmp_path))
    _run_hook('post-identity','--host','codex',env=ue,cwd=tmp_path,inp=_jd({'session_id':u27,'tool_name':CDX_START,'tool_input':_fn(reason='subagent'),'tool_response':_mcp_txt(_nb_b())}),check=True)
    for id_t in(CDX_ID,CDX_BIND):
        _run_hook('post-identity','--host','codex',env=ue,cwd=tmp_path,inp=_jd({'session_id':u27,'tool_name':id_t,'tool_input':_cs(CSID_B),'tool_response':_mcp_txt(_bound_ok(UUID_B,CSID_B))}),check=True)
    assert not _ucache(tmp_path,u27).exists()
    cs=_u4('e6300002')
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot',cs,'--json',_jd(_srec(cs,host_session_id=cs,last_checkin_ts=1000000000)),env=ue)
    _sc_ok('bump-edit','--workspace',str(tmp_path),'--slot',cs,'--file-path','a.py',env=ue)
    _run_hook('post-identity','--host','codex',env=ue,cwd=tmp_path,inp=_jd({'session_id':cs,'tool_name':CDX_START,'tool_input':_fn(UUID,'subagent'),'tool_response':_mcp_txt(_nb_b())}),check=True)
    s19={'session_id':cs,'tool_use_id':'tu-sub-kw','tool_name':CDX_SYNC,'tool_input':_kw_d({'client_session_id':CSID_B,'response_text':'sub'},dump=True)}
    _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(s19),check=True)
    _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**s19,'tool_response':_mcp_txt({'success':True})}),check=True)
    assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==1
    assert _usess(tmp_path,cs)['last_checkin_ts']==1000000000
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot','s.1','--json',_jd(_srec('s.1',host_session_id='s.1')),env=ue)
    assert _run_sc('set','session','--workspace',str(tmp_path),'--slot','s+1','--json',_jd(_srec('s+1',UUID_B,CSID_B,**_hs('s+1'))),env=ue).returncode==4
    assert _usess(tmp_path,'s.1')['uuid']==UUID
    ps=_u4('e6300003')
    p3_tr=_cdx_boot(tmp_path,ps,'r63_p3.jsonl',ti)
    _cdx_app(p3_tr,ps,'tp3',_cdx_sm(ps,'tp3',_fn(),_new_bind(),t23),_cdx_pyt('cp3','tp3','p3_t',ps,t24),cwd=tmp_path,ts=ti)
    _patch(monkeypatch,to,'_recompute_prefix_shas_for_rewinds',lambda _p,*,offsets,**_k:{o:f'partial:0::{p3_tr.stat().st_size}' for o in offsets if o>0})
    try:
        assert _run_cdx(p3_tr,ps,tmp_path,sender=lambda*_a:False)==S_PFAIL
    finally:
        _patch(monkeypatch,to,'_recompute_prefix_shas_for_rewinds',o13)
    _wt_0600(p3_tr,'\n'.join((_jd(r) for r in(*_cdx_head(ps,'tp3',tmp_path,ts=ti),_cdx_sm(ps,'tp3',_fn(),_nb_b(),t23),_cdx_pyt('cp3','tp3','p3_t',ps,t24))))+'\n')
    _cdx_none(p3_tr,ps,tmp_path)
    assert _ccur(tmp_path,ps)['foreign_tainted'] is True
    d5=_u4('e6300004')
    dt=_cdx_boot(tmp_path,d5,'r63_do.jsonl',ti)
    _cdx_app(dt,d5,'tdo',_cdx_pyt('cdo','tdo','dis_to',d5,t23),cwd=tmp_path,ts=ti)
    _out_env(monkeypatch,'off')
    assert _run_cdx(dt,d5,tmp_path,deadline=time.monotonic()-1.0)=='skip_disabled'
    assert to._disabled_marker_path(_cpath(tmp_path,d5,'codex')).is_file()
    _delenv(monkeypatch,'UNITARES_TEST_OUTCOMES')
    _cdx_none(dt,d5,tmp_path)
    s18=_u4('e6300005')
    (sp_b,sp_t)=_agy_tr(tmp_path,monkeypatch,s18)
    b1=f"Created At: {t23}\nCompleted At: {t23}\n\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sp_b}/.system_generated/steps/2/output.txt."
    _agy_app(sp_t,0,'sp',*_agy_start_cg(1,_fn(),'sp-m1',b1,t23))
    si=_insp_agy(_agy_p(s18,sp_b,tmp_path))
    assert si.corrupt_or_gapped is True and si.failed_attempts==[]
    _agy_st_allow(s18,sp_b,_fn(),'sp-m1')
    _agy_st_deny(s18,sp_b,_fn(),'sp-m2')
    assert sl.extract_subagent_mint_proof({**_nb_b(),'resumed':False})==(CSID_B,UUID_B)
    for rs in({**_nb_b(),'resume_failed':True},{**_nb_b(),'rebound':False},{**_nb_b(),'status':'refused'},{**_nb_b(),'unbound_reason':{'code':'x'}},{**_nb_b(),'surface_context':{'resume_rejected_reason':'x'}},{**_nb_b(),'resumed':True}):
        assert sl.extract_subagent_mint_proof(rs) is None
    for t26 in('pytest /tmp/test_scratch.py -q','pytest /private/tmp/sub/test_s.py::test_x','pytest /var/folders/ab/cd/T/test_s.py','pytest --rootdir=/tmp tests/test_a.py','pytest --confcutdir /private/tmp tests/test_a.py','pytest -c /tmp/pytest.ini tests/test_a.py','pytest -o testpaths=/tmp','PYTEST_ADDOPTS="--rootdir=/tmp" pytest tests/test_a.py','pytest -- /tmp/test_scratch.py','pytest ../../tmp/test_scratch.py'):
        assert _cls(t26,tmp_path,'/workspace/repo',slot='codex:r64:tmp')['emit']=='none'
    for s22 in({'continuity_token':'tok-sub','response_text':'s'},{'agent_uuid':UUID_B,'response_text':'s'},{'agent_id':'sub-label','response_text':'s'},_kw_d({'continuity_token':'tok-sub','response_text':'s'},dump=True)):
        s_ev={'session_id':cs,'agent_id':'sub-h','tool_use_id':f'tu-r64-{hash(str(s22)) & 65535}','tool_name':CDX_SYNC,'tool_input':s22}
        _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(s_ev),check=True)
        _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**s_ev,'tool_response':_mcp_txt({'success':True,'agent_uuid':UUID_B})}),check=True)
    assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==1
    assert _usess(tmp_path,cs)['last_checkin_ts']==1000000000
    ms=_u4('e6400001')
    mt=_cdx_boot(tmp_path,ms,'r64_mm.jsonl',ti)
    _cdx_app(mt,ms,'tmm',_cdx_bm(ms,'tmm',_cs(CSID),_bound_ok(UUID_B,CSID_B),t23),_cdx_pyt('cmm','tmm','mm_cdx',ms,t24),cwd='/workspace',ts=ti)
    _cdx_none(mt,ms,tmp_path)
    assert _ccur(tmp_path,ms)['foreign_tainted'] is True
    a0=_u4('e6400002')
    (ab,at)=_agy_boot(tmp_path,monkeypatch,a0,ti,extra=_hs(a0))
    _agy_app(at,0,'mm',*_agy_cg(1,AGY_BIND,_cs(CSID),'ab1',_jd(_bound_ok(UUID_B,CSID_B)),t23),*_agy_pyt(3,'mm_agy','ab2',t24))
    assert _run_agy(ab,a0,tmp_path)==S_NONE
    assert _read_json(_cpath(tmp_path,a0,'agy'))['foreign_tainted'] is True
    ss=_u4('e6400003')
    s16=_cdx_boot(tmp_path,ss,'r64_sh.jsonl',ti,extra=_hs(ss))
    assert sl.record_subagent_session_proof(ss,CSID_B,UUID_B) is True
    _cdx_app(s16,ss,'tsh',_cdx_im(ss,'tsh',_cs(CSID_B),{**_ok_bind(UUID_B,CSID_B),'identity_assurance':STRONG_IA},t23),_cdx_bm(ss,'tsh',_cs(CSID_B),_bound_ok(UUID_B,CSID_B),t23),_cdx_pyt('csh','tsh','sh_ok',ss,t24),cwd='/workspace',ts=ti)
    assert _targets(_run_cdx_sent(s16,ss,tmp_path))==[_tf('sh_ok')]
    lp=sl._subagent_proof_ledger_path(ss,home=tmp_path).with_suffix('.lock')
    assert lp.is_file()
    li=lp.stat().st_ino
    _sc_ok('clear','session','--workspace',str(tmp_path),'--slot',ss,env=ue)
    assert sl.load_subagent_proof_csid_shas(ss,home=tmp_path)==set() and lp.is_file() and(lp.stat().st_ino==li)
    b2=_u4('e6400004')
    bt=_cdx_boot(tmp_path,b2,'r64_blk.jsonl',ti)
    _patch(monkeypatch,to,'_PREFIX_BLOCK_BYTES',4096)
    try:
        _cdx_app(bt,b2,'tb1',*(_cdx_msg('p'*3500) for _ in range(5)),_cdx_pyt('cb1','tb1','blk1',b2,t23),cwd='/workspace',ts=ti)
        assert _targets(_run_cdx_sent(bt,b2,tmp_path))==[_tf('blk1')]
        cb=_ccur(tmp_path,b2)
        assert len(cb['cursor_block_shas'])>=4
        _append(bt,_cdx_start('tb2',ts=t24),_cdx_pyt('cb2','tb2','blk2',b2,t24))
        assert _run_cdx(bt,b2,tmp_path,deadline=time.monotonic()-1.0)==S_BUD
        cd=_ccur(tmp_path,b2)
        assert cd.get('prefix_verify_next_block')==1
        assert _run_cdx(bt,b2,tmp_path,deadline=time.monotonic()-1.0)==S_BUD
        assert _ccur(tmp_path,b2).get('prefix_verify_next_block')==2
        assert _targets(_run_cdx_sent(bt,b2,tmp_path))==[_tf('blk2')]
        assert 'prefix_verify_next_block' not in _ccur(tmp_path,b2)
        _append(bt,_cdx_start('tb3',ts=t24),*(_cdx_msg('q'*3500) for _ in range(18)),_cdx_pyt('cb3','tb3','blk3',b2,t24))
        assert _targets(_run_cdx_sent(bt,b2,tmp_path))==[_tf('blk3')]
        _append(bt,_cdx_start('tb4',ts=t24),_cdx_pyt('cb4','tb4','blk4',b2,t24))
        for _ in range(18):
            assert _run_cdx(bt,b2,tmp_path,deadline=time.monotonic()-1.0)==S_BUD
        assert _ccur(tmp_path,b2).get('prefix_verify_next_block')==18
        with bt.open('r+b') as wfh:
            wfh.seek(68000)
            wfh.write(b'Z')
        with bt.open('rb') as rfd:
            sr=os.fstat(rfd.fileno())
            cr=_ccur(tmp_path,b2)
            assert to._verify_cursor_prefix(rfd.fileno(),sr,cr['offset'],cr['cursor_prefix_sha256'],prev_blocks_raw=cr.get('cursor_block_shas'),next_block_raw=cr.get('prefix_verify_next_block',0),prev_head_sha=str(cr.get('prefix_verify_head_sha') or ''),prev_dirty_raw=cr.get('prefix_verify_dirty_before',0),prev_mtime_ns=cr.get('prefix_verify_mtime_ns'),prev_ctime_ns=cr.get('prefix_verify_ctime_ns'),prev_fsize=cr.get('prefix_verify_fsize'))[0]=='mismatch'
    finally:
        _patch(monkeypatch,to,'_PREFIX_BLOCK_BYTES',64*1024*1024)
    for tc in('./scripts/dev/test-cache.sh -- --collect-only','./scripts/dev/test-cache.sh --quick -- --collect-only tests/','./scripts/dev/test-cache.sh -- --rootdir=/tmp','./scripts/dev/test-cache.sh -- -c /tmp/pytest.ini','./scripts/dev/test-cache.sh -- --junitxml=tests/test_r.py','./scripts/dev/test-cache.sh -- --client-secret secret_test.py','pytest -- --client-secret secret_test.py'):
        assert _cls(tc,tmp_path,'/workspace',FAIL1,'2',slot='codex:r65:tc')['emit']=='none'
    assert _cls('./scripts/dev/test-cache.sh -- -k a -m b',tmp_path,'/workspace','[test-cache] MISS\n1 passed in 0.1s\n',apply_ledger=False)['_scope_keys']!=_cls('./scripts/dev/test-cache.sh -- -k b -m a',tmp_path,'/workspace','[test-cache] MISS\n1 passed in 0.1s\n',apply_ledger=False)['_scope_keys']
    for bc in({'success':True,'agent_uuid':UUID_B,'client_session_id':CSID_B,'identity_status':'created','is_new':False,'identity_assurance':{'caller_proven':False,'tier':'weak'}},{'success':True,'agent_uuid':UUID_B,'client_session_id':CSID_B,'is_new':True,'resumed':True}):
        assert she._parse_onboard_json_lines_detailed(_jd(bc))==(None,True) and _p_bind_lines(_jd(bc)) is None
    de={'session_id':cs,'tool_use_id':'tu-r65-dp','tool_name':CDX_SYNC,'tool_input':{'response_text':'ok'}}
    _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(de),check=True)
    _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**de,'tool_response':{'result':_mcp_txt({'success':True,'agent_uuid':UUID_B,'client_session_id':CSID_B})}}),check=True)
    assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==1
    lr='sample.123'
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot',lr,'--json',_jd(_srec(lr)),env=ue)
    le={'session_id':lr,'tool_use_id':'tu-leg-rot','tool_name':CDX_BIND,'tool_input':_cs(CSID_B)}
    _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(le),check=True)
    _run_hook('post-identity','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**le,'tool_response':_mcp_txt(_bound_ok(UUID,CSID_B))}),check=True)
    assert _usess(tmp_path,'sample_123')['client_session_id']==CSID_B and _usess(tmp_path,'sample_123')['host_session_id']==lr
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot','sample_1','--json',_jd(_srec('sample_1')),env=ue)
    assert _run_sc('set','session','--workspace',str(tmp_path),'--slot','sample_1','--json',_jd(_srec('sample_1',UUID_B,CSID_B,**_hs('sample.1'))),env=ue).returncode==4
    for np in('client_session_id','continuity_token','agent_uuid','agent_id'):
        _sc_ok('bump-edit','--workspace',str(tmp_path),'--slot',cs,'--file-path','n.py',env=ue)
        ne={'session_id':cs,'tool_use_id':f'tu-null-{np}','tool_name':CDX_SYNC,'tool_input':{'response_text':'ok',np:None if np=='agent_id' else ''}}
        _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(ne),check=True)
        _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**ne,'tool_response':_mcp_txt({'success':True})}),check=True)
        assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==0
    (im,i7)=_agy_boot(tmp_path,monkeypatch,_u4('e6600001'),ti,extra=_hs(_u4('e6600001')))
    _agy_app(i7,0,'im',*_agy_id_cg(1,{'resume':True,'client_session_id':CSID},'im1',_jd(_ok_bind(UUID,CSID_B)),t23))
    _agy_rec_eq(_u4('e6600001'),im,tmp_path,REC_INC)
    uc=_u4('cccccccc')
    cc='agent-cccccccc-333'
    s20=_u4('e6600002')
    st=_cdx_boot(tmp_path,s20,'r66_sc.jsonl',ti,extra=_hs(s20))
    assert sl.record_subagent_session_proof(s20,CSID_B,UUID_B) and sl.record_subagent_session_proof(s20,cc,uc)
    _cdx_app(st,s20,'tsc',_cdx_bm(s20,'tsc',_cs(CSID_B),_bound_ok(uc,cc),t23),_cdx_pyt('csc','tsc','sc_bad',s20,t24),cwd='/workspace',ts=ti)
    _cdx_none(st,s20,tmp_path)
    assert _ccur(tmp_path,s20)['foreign_tainted'] is True
    es=_u4('e6600003')
    (ec_b,ec_t)=_agy_boot(tmp_path,monkeypatch,es,ti,extra=_hs(es))
    _agy_app(ec_t,0,'ec',_agy_run_step(1,_pyt('ec_bad'),'ec1'),{**_agy_out_step(2,t23,PASS1,code=1),'exit_code':0})
    assert _run_agy(ec_b,es,tmp_path)==S_NONE
    gs=_u4('e6600004')
    gt=_cdx_boot(tmp_path,gs,'r66_gr.jsonl',ti)
    _patch(monkeypatch,to,'_PREFIX_BLOCK_BYTES',4096)
    try:
        _cdx_app(gt,gs,'tg1',*(_cdx_msg('g'*3500) for _ in range(5)),_cdx_pyt('cg1','tg1','gr1',gs,t23),cwd='/workspace',ts=ti)
        assert _targets(_run_cdx_sent(gt,gs,tmp_path))==[_tf('gr1')]
        nb=len(_ccur(tmp_path,gs)['cursor_block_shas'])
        for gi in range(nb):
            _append(gt,_cdx_start(f'tg-{gi}',ts=t24),_cdx_pyt(f'cg-{gi}',f'tg-{gi}',f'gr_a{gi}',gs,t24))
            rg=_run_cdx(gt,gs,tmp_path,deadline=time.monotonic()-1.0)
            assert rg==(S_BUD if gi<nb-1 else S_NONE)
        assert 'prefix_verify_next_block' not in _ccur(tmp_path,gs)
        assert len(_run_cdx_sent(gt,gs,tmp_path))==nb
        _seed(tmp_path,gs,t24,uuid=UUID_B,csid=CSID_B)
        assert _run_to(_cdx_pay(gs,gt),gs,'codex',tmp_path,agent_uuid=UUID_B,client_session_id=CSID_B,deadline=time.monotonic()-1.0)==S_BUD
        ci=_ccur(tmp_path,gs)
        assert ci['known_turn_ids']==[] and ci['awaiting_post_rebind_turn'] is True
        rs=_u4('e6700001')
        rt=_cdx_boot(tmp_path,rs,'r67_rw.jsonl',ti)
        fb_ln=_jd(_cdx_sm(rs,'trw1',_fn(),_jd(_new_bind(UUID_B,CSID_B)),t23))+'\n'
        _cdx_app(rt,rs,'trw1',*(_cdx_msg('m'*4000) for _ in range(17)),_cdx_msg('x'*700),_cdx_msg('n'*12000),_cdx_pyt('crw1','trw1','rw_ok',rs,t23),cwd='/workspace',ts=ti)
        assert _targets(_run_cdx_sent(rt,rs,tmp_path))==[_tf('rw_ok')]
        _append(rt,_cdx_start('trw_d',ts=t24))
        for _ in range(18):
            assert _run_cdx(rt,rs,tmp_path,deadline=time.monotonic()-1.0)==S_BUD
        ah=rt.read_bytes()
        fb_b=fb_ln.encode('utf-8')
        an=ah.find(b'xxxxxxxxxx',65536)
        nl_s=ah.rfind(b'\n',0,an)+1
        nl_e=ah.find(b'\n',an)+1
        assert 65536<=nl_s and nl_e<=18*4096 and(nl_e-nl_s)>len(fb_b)+20
        aj=fb_b[:-1]+b' '*(nl_e-nl_s-len(fb_b))+b'\n'
        assert len(aj)==nl_e-nl_s
        rt.write_bytes(ah[:nl_s]+aj+ah[nl_e:])
        _append(rt,_cdx_start('trw2',ts=t24),_cdx_pyt('crw2','trw2','rw_stolen',rs,t24))
        while _ccur(tmp_path,rs).get('prefix_verify_next_block',0)>0:
            assert _run_cdx(rt,rs,tmp_path,deadline=time.monotonic()-1.0) in(S_BUD,S_NONE)
        assert _run_cdx_sent(rt,rs,tmp_path,S_NONE)==[] and _ccur(tmp_path,rs)['foreign_tainted'] is True
    finally:
        _patch(monkeypatch,to,'_PREFIX_BLOCK_BYTES',64*1024*1024)
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot','alpha.1','--json',_jd(_srec('alpha_1',host_session_id='alpha.1')),env=ue)
    ad:list[int]=[]
    for fn_fl in(False,True):
        oh_r=oh.run_onboard(server_url=DEAD_URL,agent_name='x',model_type='codex',workspace=tmp_path,slot='alpha+1',force_new=fn_fl,post_json=lambda*_a:(ad.append(1),{'result':_new_bind(UUID_B,CSID_B)})[1])
        assert oh_r['status']=='slot_collision' and ad==[]
    assert _usess(tmp_path,'alpha_1')['uuid']==UUID and _usess(tmp_path,'alpha_1')['host_session_id']=='alpha.1'
    ms=_u4('e6700002')
    (mb,mt)=_agy_tr(tmp_path,monkeypatch,ms)
    _agy_app(mt,0,'m',*_agy_start_cg(1,_fn(),'mc1',_jd({'success':True,'uuid':UUID_B,'is_new':True}),t23))
    mi=_insp_agy(_agy_pay(ms,mb))
    assert mi.corrupt_or_gapped is True and mi.failed_attempts==[]
    _agy_rec_eq(ms,mb,tmp_path,REC_INC)
    _sc_ok('bump-edit','--workspace',str(tmp_path),'--slot',cs,'--file-path','arr.py',env=ue)
    ae={'session_id':cs,'tool_use_id':'tu-arr-str','tool_name':CDX_SYNC,'tool_input':{'response_text':'ok'}}
    _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(ae),check=True)
    _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**ae,'tool_response':_jd([{'type':'text','text':_jd({'success':True,'agent_uuid':UUID_B})}])}),check=True)
    assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==1
    for af in('pytest @args.txt','./scripts/dev/test-cache.sh -- @args.txt','pytest -- @args.txt','pytest -k @args.txt tests/test_ok.py','pytest tests/ --cov-fail-under=85; > /dev/null','> /dev/null; pytest tests/test_ok.py'):
        assert _cls(af,tmp_path)['emit']=='none'
    import identity_sidecar as isc
    sc_sl='sidecar.r68'
    _sc_ok('set','session','--workspace',str(tmp_path),'--slot',sc_sl,'--json',_jd(_srec('sidecar_r68',host_session_id=sc_sl,bound_at=ti,cache_bound_at=ti)),env=ue)
    ak=isc.IdentitySidecar(server_url=DEAD_URL,workspace=tmp_path,agent_name='sc-ag',model_type='codex',default_slot=sc_sl)
    assert ak.update_cache_from_identity_response(sc_sl,{'success':True,'uuid':UUID,'client_session_id':CSID})=='updated'
    sc_c1=_usess(tmp_path,'sidecar_r68')
    assert sc_c1['host_session_id']==sc_sl and sc_c1['bound_at']==ti and sc_c1['cache_bound_at']==ti
    assert ak.update_cache_from_identity_response(sc_sl,{'success':True,'uuid':UUID,'client_session_id':CSID_B})=='updated'
    sc_c2=_usess(tmp_path,'sidecar_r68')
    assert sc_c2['host_session_id']==sc_sl and sc_c2['client_session_id']==CSID_B and sc_c2['bound_at']!=ti
    _sc_ok('bump-edit','--workspace',str(tmp_path),'--slot',cs,'--file-path','u_own.py',env=ue)
    uo={'session_id':cs,'tool_use_id':'tu-own-uuid','tool_name':CDX_SYNC,'tool_input':{'agent_uuid':UUID,'response_text':'ok'}}
    _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(uo),check=True)
    _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**uo,'tool_response':_mcp_txt({'success':True})}),check=True)
    assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==0
    _sc_ok('bump-edit','--workspace',str(tmp_path),'--slot',cs,'--file-path','u_sub.py',env=ue)
    us={'session_id':cs,'agent_id':'sub-own','tool_use_id':'tu-sub-own-uuid','tool_name':CDX_SYNC,'tool_input':{'agent_uuid':UUID,'response_text':'sub'}}
    _run_hook('pre-governance-call','--host','codex',env=ue,cwd=tmp_path,inp=_jd(us),check=True)
    _run_hook('post-checkin','--host','codex',env=ue,cwd=tmp_path,inp=_jd({**us,'tool_response':_mcp_txt({'success':True})}),check=True)
    assert json.loads(_run_sc('get','milestone','--workspace',str(tmp_path),'--slot',cs,env=ue).stdout)['edit_count']==1
    aa={'client_session_id':CSID,'result':_nb_b()}
    assert sl.extract_subagent_mint_proof(aa) is None
    assert she._parse_onboard_json_lines_detailed(_jd(aa))==(None,True)
    ro_cf=_mcp_sc({'agent_uuid':UUID_B,'is_new':False},_nb_b())
    assert she._parse_onboard_json_lines_detailed(_jd(ro_cf))==(None,True)
    assert _p_bind_lines(_jd(ro_cf)) is None
    us_s=_u4('e6800001')
    (usb,ust)=_agy_boot(tmp_path,monkeypatch,us_s,ti,extra=_hs(us_s))
    _agy_app(ust,0,'u',_agy_run_step(1,_pyt('nosep'),'ns1'),_agy_gen(2,'Command exited with code 0.\n1 passed in 0.1s\n'),_agy_run_step(3,_pyt('badspill'),'bs1'),_agy_gen(4,f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{usb}/.system_generated/steps/4/output.txt.\n\nHere is a preview:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"))
    assert _run_agy(usb,us_s,tmp_path)==S_NONE
    pt_s=_u4('e6800002')
    (ptb,ptt)=_agy_boot(tmp_path,monkeypatch,pt_s,ti,extra=_hs(pt_s))
    _agy_app(ptt,0,'pt',*_agy_start_cg(1,_fn(),'pt-m1',_jd(_new_bind()),t23))
    assert _run_agy(ptb,pt_s,tmp_path)==S_NONE
    assert _run_agy(ptb,pt_s,tmp_path)==S_NONE
    _append(ptt,_agy_run_step(3,_pyt('after_empty_stop'),'pt-c1'),_agy_gen(4,f'Completed At: {t24}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n'))
    assert _targets(_run_agy_sent(ptb,pt_s,tmp_path))==[_tf('after_empty_stop')]
    rc_s=_u4('e6800003')
    (rcb,rct)=_agy_boot(tmp_path,monkeypatch,rc_s,extra=_hs(rc_s))
    _agy_app(rct,0,'same',_agy_run_step(1,_pyt('rerun_id'),'dup-id'),_agy_gen(2,PASS_CMD_OUT))
    assert _targets(_run_agy_sent(rcb,rc_s,tmp_path))==[_tf('rerun_id')]
    _agy_app(rct,3,'same',_agy_run_step(4,_pyt('rerun_id'),'dup-id'),_agy_gen(5,PASS_CMD_OUT))
    assert _targets(_run_agy_sent(rcb,rc_s,tmp_path))==[_tf('rerun_id')]
    assert ak.update_cache_from_identity_response(sc_sl,{'success':True,'uuid':UUID,'client_session_id':['bad']})=='refused_malformed_identity'
    assert ak.update_cache_from_identity_response(sc_sl,{'success':True,'uuid':UUID,'client_session_id':'   '})=='updated'
    assert _usess(tmp_path,'sidecar_r68')['client_session_id']==CSID_B
    for ac in({'is_new':False,'resumed':True,'result':_nb_b()},{'identity_status':'resumed','result':_nb_b()}):
        assert sl.extract_subagent_mint_proof(ac) is None
        assert she._parse_onboard_json_lines_detailed(_jd(ac))==(None,True)
        assert _p_bind_lines(_jd(ac)) is None
    _delenv(monkeypatch,'UNITARES_OPERATOR_TOKEN')
    ao=tmp_path/'xdg69'
    _setenv(monkeypatch,'XDG_CONFIG_HOME',str(ao))
    p_sec=ao/'unitares'/'secrets.env'
    l_sec=tmp_path/'.config'/'cirwel'/'secrets.env'
    p_sec.parent.mkdir(parents=True,exist_ok=True)
    l_sec.parent.mkdir(parents=True,exist_ok=True)
    _wt_0600(p_sec,'UNITARES_OPERATOR_TOKEN=\n')
    _wt_0600(l_sec,'UNITARES_OPERATOR_TOKEN=legacy-stale-tok\n')
    assert to.resolve_operator_token(tmp_path)==''
    _wt_0600(p_sec,'OTHER_KEY=1\n')
    assert to.resolve_operator_token(tmp_path)=='legacy-stale-tok'
    _setenv(monkeypatch,'UNITARES_OPERATOR_TOKEN','op-token')
    rb_s=_u4('e6900001')
    (rbb,rbt)=_agy_boot(tmp_path,monkeypatch,rb_s,ti,extra=_hs(rb_s))
    _rec_inj(rb_s,'sy-rb1',last_step=1)
    _agy_app(rbt,0,'rb',_agy_plan(1,_agy_tc(AGY_BIND,_cs()),_agy_tc(AGY_SYNC,{'response_text':'x'},cid='sy-rb1')),_agy_gen(2,_jd({'success':True,'uuid':UUID,'bound':True}),t23),_agy_gen(3,_jd(_dead_bind()),t24))
    _agy_rec_eq(rb_s,rbb,tmp_path,'committed')
    assert _usess(tmp_path,rb_s).get('prior_process') is True and _usess(tmp_path,rb_s).get('prior_process_reason')==SRV_REJ
    for h_ut in('agy','claude','codex'):
        t_ut=AGY_USE if h_ut=='agy' else CDX_USE
        u_ag=_dec_host(h_ut,cs,tmp_path,t_ut,{'tool_name':'agent','agent_id':'self-ag','arguments':{'action':'get','agent_id':'other-ag'}})
        assert(u_ag is None or u_ag.get('decision')!='deny') and(not isinstance(u_ag,dict) or u_ag.get('hookSpecificOutput',{}).get('permissionDecision')!='deny')
        u_kn=_dec_host(h_ut,cs,tmp_path,t_ut,{'tool_name':'knowledge','agent_id':'self-ag','arguments':{'action':'search','agent_id':'other-ag'}})
        assert(u_kn is None or u_kn.get('decision')!='deny') and(not isinstance(u_kn,dict) or u_kn.get('hookSpecificOutput',{}).get('permissionDecision')!='deny')
    u_sy=_dec_host('codex',cs,tmp_path,CDX_USE,{'tool_name':'sync_state','agent_id':'self-ag','arguments':{'response_text':'x','agent_id':'other-ag'}})
    assert u_sy['hookSpecificOutput']['permissionDecision']=='deny'
    sp_sl=_u4('e6900002')
    sp_in=_jd({'session_id':sp_sl})
    for idx_s in range(64):
        assert sl.record_subagent_session_proof(sp_sl,f'csid-sub-{idx_s}',_u4(f'{idx_s:08x}'))
    sp_lp=sl._subagent_proof_ledger_path(sp_sl,home=tmp_path)
    al=json.loads(sp_lp.read_text(encoding='utf-8'))
    for rec_v in al['entries'].values():
        rec_v['ts']-=3600.0
    _wt_0600(sp_lp,_jd(al)+'\n')
    assert sl.lookup_subagent_session_proof(sp_in,'csid-sub-0')==_u4(f'{0:08x}')
    assert sl.record_subagent_session_proof(sp_sl,'csid-sub-64',_u4(f'{64:08x}'))
    assert sl.lookup_subagent_session_proof(sp_in,'csid-sub-0')==_u4(f'{0:08x}')
    assert sl.lookup_subagent_session_proof(sp_in,'csid-sub-1') is None
    st_sl=_u4('e6900003')
    assert sl.record_subagent_session_proof(st_sl,'csid-old',UUID_B)
    st_lp=sl._subagent_proof_ledger_path(st_sl,home=tmp_path)
    st_lk=st_lp.with_suffix('.lock')
    old_t=time.time()-90000.0
    am=json.loads(st_lp.read_text(encoding='utf-8'))
    for rv in am['entries'].values():
        rv['ts']=old_t
    _wt_0600(st_lp,_jd(am)+'\n')
    os.utime(st_lp,(old_t,old_t))
    os.utime(st_lk,(old_t,old_t))
    assert sl.record_subagent_session_proof(sp_sl,'csid-sub-65',_u4(f'{65:08x}'))
    assert not st_lp.exists() and st_lk.exists()
    lk_cp=_cpath(tmp_path,'r69-lck-keep','codex')
    lk_fp=lk_cp.parent/f'.{lk_cp.stem}.lck'
    lk_cp.parent.mkdir(parents=True,exist_ok=True)
    _wt_0600(lk_cp,'{}')
    _wt_0600(lk_fp,'')
    ag=time.time()-(to.CURSOR_RETENTION_S+3600.0)
    os.utime(lk_cp,(ag,ag))
    os.utime(lk_fp,(ag,ag))
    to._prune_stale_cursor_files(lk_cp.parent)
    assert not lk_cp.exists() and lk_fp.exists()

def test_round70_live_slot_mint_proofs_multi_rep_identity_and_output_prefix_evidence(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
    _env_cd(tmp_path,monkeypatch)
    (_nd,ti,t1,t2,t3)=_times(60,45,30,15)
    he=_henv(tmp_path)
    assert sl.extract_subagent_mint_proof({'content':[_txt_blk({'success':True,'agent_uuid':UUID_B,'client_session_id':CSID_B,'is_new':True,'lineage_state':'rejected_cross_role'})]})==(CSID_B,UUID_B)
    for idx_m,(sr_m,ah) in enumerate([('dispatch',True),('dialectic_reviewer',True),('explicit',False),('compaction',False),(None,False)]):
        ms=_s(f'r70-mint-{idx_m}')
        _seed(tmp_path,ms,ti)
        mu=_u4(f'f700000{idx_m}')
        mc=f'agent-r70-{idx_m}'
        minp=_fn(UUID) if sr_m is None else _fn(UUID,sr_m)
        ev_m={'session_id':ms,'tool_use_id':f'tu-r70-{idx_m}','tool_name':CDX_START,'tool_input':minp,'tool_response':{'content':[_txt_blk({'success':True,'agent_uuid':mu,'client_session_id':mc,'is_new':True,'lineage_state':'rejected_cross_role'})]}}
        assert _run_hook('pre-governance-call','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_m)).returncode==0
        assert _run_hook('post-identity','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_m)).returncode==0
        assert _usess(tmp_path,ms)['uuid']==UUID and _usess(tmp_path,ms)['client_session_id']==CSID
        d_sf=_dec_host('codex',ms,tmp_path,'mcp__unitares-governance__store_finding',{'client_session_id':mc,'summary':'ok'})
        assert d_sf is None
        cmap=sl.load_subagent_proof_csid_map(ms,home=tmp_path)
        assert(to._csid_sha(mc) in cmap)==ah
    mr_s=_s('r70-multirep')
    for idx_r,ad in enumerate([
        {'structuredContent':{'success':True,'uuid':UUID,'client_session_id':CSID,'is_new':True},'content':[_txt_blk({'success':True,'uuid':UUID,'client_session_id':CSID_B,'is_new':True})]},
        {'content':[_txt_blk({'success':True,'uuid':UUID,'client_session_id':CSID,'is_new':True}),_txt_blk({'success':False,'error':'boom'})]},
    ]):
        ev_r={'session_id':mr_s,'tool_use_id':f'tu-mr-{idx_r}','tool_name':CDX_START,'tool_input':_fn(),'tool_response':ad}
        _run_hook('pre-governance-call','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_r))
        _run_hook('post-identity','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_r))
        assert not _ucache(tmp_path,mr_s).exists()
    rb_s=_s('r70-rebind-mismatch')
    _seed(tmp_path,rb_s,ti)
    ev_rb={'session_id':rb_s,'tool_use_id':'tu-rb-mis','tool_name':'mcp__unitares-governance__bind_session','tool_input':{'client_session_id':CSID},'tool_response':{'content':[_txt_blk({'success':True,'bound':True,'uuid':UUID,'client_session_id':CSID_B})]}}
    _run_hook('pre-governance-call','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_rb))
    _run_hook('post-identity','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_rb))
    assert _usess(tmp_path,rb_s)['client_session_id']==CSID
    cl_s=_s('r70-clear-lock')
    _seed(tmp_path,cl_s,ti)
    assert sl.record_subagent_session_proof(cl_s,CSID_B,UUID_B)
    cl_lp=sl._subagent_proof_ledger_path(cl_s,home=tmp_path)
    import fcntl
    lfd=os.open(str(cl_lp.with_suffix('.lock')),os.O_CREAT|os.O_RDWR,0o600)
    try:
        fcntl.flock(lfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert sl.lookup_subagent_session_proof(_jd({'session_id':cl_s}),CSID_B) is None
        ae=_run_sc('clear','session','--workspace',str(tmp_path),'--slot',cl_s,env=he)
        assert ae.returncode==1
    finally:
        fcntl.flock(lfd,fcntl.LOCK_UN)
        os.close(lfd)
    c_ok=_run_sc('clear','session','--workspace',str(tmp_path),'--slot',cl_s,env=he)
    assert c_ok.returncode==0 and sl.lookup_subagent_session_proof(_jd({'session_id':cl_s}),CSID_B) is None
    uc_s=_s('r70-uncorr-rec')
    (uc_b,uc_t)=_agy_boot(tmp_path,monkeypatch,uc_s,ti,extra=_hs(uc_s))
    she.record_agy_pretool_injection(uc_s,call_id='reused-cid',tool='sync_state',csid=CSID)
    _agy_app(uc_t,1,'turn',*_agy_sync_cg(2,{},'reused-cid',_dead_bind(),t1),*_agy_pyt(4,'uncorr_ok','c-uc',t2))
    assert _recover_status(_agy_pay(uc_s,uc_b),tmp_path,uc_s)!=REC_OK
    assert _usess(tmp_path,uc_s).get('prior_process') is not True
    am=_run_agy_sent(uc_b,uc_s,tmp_path)
    _assert_t(am,'uncorr_ok')
    ac='=== 1 failed in 0.10s ===\n'+('verbose log line\n'*1400)+'=== 1 passed in 0.10s ===\n'
    for ec_a in('0','1'):
        res_a=_cls('pytest tests/test_amb.py -q',tmp_path,'/workspace',ac,ec_a,'cdx:r70:amb')
        assert res_a['kind']=='ambiguous_output' and res_a['emit']=='none'
    af=_cdx_boot(tmp_path,_s('r70-cdx-amb'),'r70_amb.jsonl',ti)
    _append(af,*_cdx_head(_s('r70-cdx-amb'),'t-amb'),_cdx_pyt('ca-1','t-amb','amb_cdx',_s('r70-cdx-amb'),t1,output=ac))
    ag:list[dict]=[]
    assert _run_cdx(af,_s('r70-cdx-amb'),tmp_path,posts=ag)==S_WH and ag==[]
    aa=_s('r70-agy-amb')
    (ab_d,ab_t)=_agy_boot(tmp_path,monkeypatch,aa,ti)
    sp_f=ab_t.parent.parent/'steps'/'99'/'output.txt'
    sp_f.parent.mkdir(parents=True,exist_ok=True)
    _wt_0600(sp_f,'Command exited with code 0.\n\nCommand output:\n'+('=== 1 failed in 0.10s ===\n'+('pad line\n'*6000)+'=== 1 passed in 0.10s ===\n'))
    al=f"Created At: {t3}\nCompleted At: {t3}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{sp_f}.\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.10s\n"
    _agy_app(ab_t,1,'go',_agy_run_step(2,_pyt('amb_sp'),'c-sp'),_agy_gen(3,al,t3))
    ab:list[dict]=[]
    assert _run_agy(ab_d,aa,tmp_path,posts=ab)==S_WH and ab==[]
    aj=f'agent-{UUID[:12]}-keyedtag234567892345'
    for idx_k,req_k in enumerate(['agent:/thread-r71',f'agent-{UUID[:12]}']):
        ks=_s(f'r71-id-canon-{idx_k}')
        ai={'success':True,'uuid':UUID,'client_session_id':aj,'resumed':True,'session_resolution_source':'explicit_client_session_id_scoped','identity_assurance':STRONG_IA}
        ev_k={'session_id':ks,'tool_use_id':f'tu-r71-k-{idx_k}','tool_name':CDX_ID,'tool_input':{'client_session_id':req_k,'resume':True},'tool_response':{'content':[_txt_blk(ai)]}}
        _run_hook('pre-governance-call','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_k))
        _run_hook('post-identity','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_k))
        assert _usess(tmp_path,ks)['client_session_id']==aj
        kt=_cdx_boot(tmp_path,ks,f'r71_kc_{idx_k}.jsonl',ti,csid=aj)
        _append(kt,*_cdx_head(ks,'tk'),_cdx_fc('ik',CDX_ID,{'client_session_id':req_k,'resume':True}),_cdx_fco('ik',ai,ts=t1),_cdx_pyt('pk','tk',f'k_cdx_{idx_k}',ks,t2))
        _assert_t(_run_cdx_sent(kt,ks,tmp_path,client_session_id=aj),f'k_cdx_{idx_k}')
        ka=_u4(f'e710000{idx_k}')
        (kab,kat)=_agy_tr(tmp_path,monkeypatch,ka)
        _agy_app(kat,1,'res',*_agy_id_cg(2,{'client_session_id':req_k,'resume':True},'id-k',ai,t1),*_agy_pyt(4,f'k_agy_{idx_k}','ck',t2))
        assert _recover_status(_agy_pay(ka,kab),tmp_path,ka)==REC_OK and _usess(tmp_path,ka)['client_session_id']==aj
        _assert_t(_run_agy_sent(kab,ka,tmp_path,client_session_id=aj),f'k_agy_{idx_k}')
    wk_s=_s('r71-weak-rot')
    _seed(tmp_path,wk_s,ti)
    ev_wk={'session_id':wk_s,'tool_use_id':'tu-wk','tool_name':'mcp__unitares-governance__bind_session','tool_input':{'client_session_id':CSID_B},'tool_response':{'content':[_txt_blk({'success':True,'bound':True,'uuid':UUID,'identity_assurance':{'caller_proven':False}})]}}
    _run_hook('pre-governance-call','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_wk))
    _run_hook('post-identity','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_wk))
    assert _usess(tmp_path,wk_s)['client_session_id']==CSID
    ak=_cls('pytest -s tests/test_ov.py',tmp_path,'/workspace','__UNITARES_OUTPUT_PREFIX_OVERFLOW__\n'+('x\n'*100),'124','cdx:r71:ov')
    assert ak['kind']=='ambiguous_output' and ak['emit']=='none'
    assert sl.extract_subagent_mint_proof({'content':[_txt_blk({'success':True,'uuid':UUID,'client_session_id':CSID,'is_new':True,'bound_identity':{'uuid':UUID_B,'client_session_id':CSID_B}})]}) is None
    gw_b={'tool_name':'bind_session','agent_id':'caller-ag','arguments':{'agent_id':'target-ag','client_session_id':CSID}}
    assert _cdx_ob_m('use_tool',gw_b,server_hint=GOV_SRV)=={'tool':'bind_session','requested_csid':CSID}
    assert she._agy_driver_onboard_call_meta(_agy_plan(1,_agy_tc(AGY_USE,gw_b,'gb1')))[0]['requested_csid']==CSID
    lk_s=_s('r71-lock-drv')
    assert sl.record_subagent_session_proof(lk_s,CSID_B,UUID_B)
    lk_p=sl._subagent_proof_ledger_path(lk_s,home=tmp_path)
    lfd2=os.open(str(lk_p.with_suffix('.lock')),os.O_CREAT|os.O_RDWR,0o600)
    try:
        fcntl.flock(lfd2,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ev_lk={'session_id':lk_s,'tool_use_id':'tu-lk','tool_name':'mcp__unitares-governance__bind_session','tool_input':{'client_session_id':CSID_B},'tool_response':{'content':[_txt_blk({'success':True,'bound':True,'uuid':UUID_B,'client_session_id':CSID_B})]}}
        _run_hook('pre-governance-call','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_lk))
        _run_hook('post-identity','--host','codex',env=he,cwd=tmp_path,inp=_jd(ev_lk))
        assert not _ucache(tmp_path,lk_s).exists()
    finally:
        fcntl.flock(lfd2,fcntl.LOCK_UN)
        os.close(lfd2)
