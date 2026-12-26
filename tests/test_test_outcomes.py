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
sys.path.insert(0,str(PLUGIN_ROOT/"scripts"))
import test_outcomes as to  # noqa: E402
SLOT="32cf1877-8670-465e-bae5-9357c1a96f14"
UUID="c9e0ec04-30e8-42cf-b771-362e159bab5e"
CSID="agent-c9e0ec04-30e"
def _append(path:Path,*rows:dict)->None:
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("a",encoding="utf-8")as fh:
  for row in rows:
   fh.write(json.dumps(row)+"\n")
 os.chmod(path,0o600)
def _codex_rollout_path(home:Path,name:str="rollout.jsonl")->Path:
 return home/".codex"/"sessions"/"2026"/"12"/"25"/name
@ pytest.fixture
def codex_transcript(tmp_path:Path)->Path:
 path=_codex_rollout_path(tmp_path,"rollout.jsonl")
 _append(path,{"type":"session_meta","payload":{"id":SLOT}},{"type":"event_msg","payload":{"type":"task_started"}})
 return path
def _codex_cmd(call_id:str,command,*,status:str="completed",code:int|None=0,output:str="",thread_id:str=SLOT,timestamp:str|None=None,)->dict:
 row:dict={"type":"event_msg","payload":{"type":"item_completed","thread_id":thread_id,"item":{"id":call_id,"type":"CommandExecution","status":status,"command":command,"cwd":"/workspace","exit_code":code,"aggregated_output":output}}}
 if timestamp is not None:
  row["timestamp"]=timestamp
 return row
def _trusted_agy_paths(tmp_path:Path,monkeypatch:pytest.MonkeyPatch,slot:str=SLOT)->tuple[Path,Path]:
 app_dir=tmp_path/"agy-app"
 brain_slot=app_dir/"brain"/slot
 transcript=brain_slot/".system_generated"/"logs"/"transcript.jsonl"
 transcript.parent.mkdir(parents=True,exist_ok=True)
 monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR",str(app_dir))
 return brain_slot,transcript
def _seed_home_slot_cache(home:Path,slot:str=SLOT,*,uuid:str=UUID,csid:str=CSID,bound_at:str|None=None,extra:dict|None=None,)->Path:
 from _session_lookup import _slot_filename  # noqa: E402
 cache_file=home/".unitares"/_slot_filename(slot)
 cache_file.parent.mkdir(parents=True,exist_ok=True)
 payload:dict={"uuid":uuid,"client_session_id":csid,"slot":slot,"schema_version":2}
 if bound_at is not None:
  payload["bound_at"]=bound_at
 if extra:
  payload.update(extra)
 cache_file.write_text(json.dumps(payload),encoding="utf-8")
 os.chmod(cache_file,0o600)
 return cache_file
def test_classifier_distinguishes_regressions_from_red_steps_cache_hits_and_nested_output(tmp_path:Path,):
 v_heredoc=to.classify_test_command(command="cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",output="",exit_code="0",slot="codex:s1:u1",home=tmp_path,now=1000.0)
 assert v_heredoc["emit"]=="none"
 assert v_heredoc["kind"]=="not_a_test_run"
 assert v_heredoc["suppress_reason"]=="pytest_only_inside_heredoc"
 v_short=to.classify_test_command(command="pytest -xvs -rA -n4 tests/test_bits.py",output="3 passed in 0.10s\n",exit_code="0",slot="codex:s1:u1",home=tmp_path)
 assert v_short["emit"]=="test_passed"
 assert v_short["targets"]==["tests/test_bits.py"]
 long_cache_replay=("[test-cache] HIT — full (cached 3m ago)\n"+("warning line\n"*2000)+"===== 140 passed in 9.80s =====\n")
 assert len(long_cache_replay)>20000
 v_long_hit=to.classify_test_command(command="./scripts/dev/test-cache.sh --quick -- -m smoke",output=long_cache_replay,exit_code="0",slot="codex:s1:u1",home=tmp_path)
 assert v_long_hit["emit"]=="none"
 assert v_long_hit["suppress_reason"]=="test_cache_hit"
 v_miss=to.classify_test_command(command="./scripts/dev/test-cache.sh --quick -- -m smoke",output="[test-cache] MISS — running pytest\n===== 140 passed in 9.80s =====\n",exit_code="0",slot="codex:s1:u1",home=tmp_path)
 assert v_miss["emit"]=="test_passed"
 assert v_miss["passed"]==140
 v_nested=to.classify_test_command(command="pytest -s tests/test_meta.py",output="FAILED tests/test_inner.py::test_x\n1 failed in 0.02s\n5 passed in 0.40s\n",exit_code="0",slot="codex:s1:u1",home=tmp_path)
 assert v_nested["emit"]=="none"
 assert v_nested["kind"]=="ambiguous_output"
 v_k_fail=to.classify_test_command(command="pytest tests/test_user.py -k login -q",output="1 failed in 0.20s\n",exit_code="1",slot="codex:s1:u1",home=tmp_path,now=1000.0)
 assert v_k_fail["emit"]=="test_failed"
 v_k_other=to.classify_test_command(command="pytest tests/test_user.py -k logout -q",output="1 passed in 0.20s\n",exit_code="0",slot="codex:s1:u1",home=tmp_path,now=1010.0)
 assert v_k_other["emit"]=="test_passed"
 assert v_k_other["resolved_after_s"]is None
 v_k_same=to.classify_test_command(command="pytest tests/test_user.py -k login -q",output="1 passed in 0.20s\n",exit_code="0",slot="codex:s1:u1",home=tmp_path,now=1025.0)
 assert v_k_same["emit"]=="test_passed"
 assert v_k_same["resolved_after_s"]==pytest.approx(25.0)
 v_param_fail=to.classify_test_command(command="pytest tests/test_user.py::test_login[first] -q",output="1 failed in 0.10s\n",exit_code="1",slot="codex:param:u1",home=tmp_path,now=2000.0)
 assert v_param_fail["emit"]=="test_failed"
 assert v_param_fail["targets"]==["tests/test_user.py::test_login"]
 v_param_other=to.classify_test_command(command="pytest tests/test_user.py::test_login[second] -q",output="1 passed in 0.10s\n",exit_code="0",slot="codex:param:u1",home=tmp_path,now=2010.0)
 assert v_param_other["emit"]=="test_passed"
 assert v_param_other["resolved_after_s"]is None
 v_param_same=to.classify_test_command(command="pytest tests/test_user.py::test_login[first] -q",output="1 passed in 0.10s\n",exit_code="0",slot="codex:param:u1",home=tmp_path,now=2022.0)
 assert v_param_same["resolved_after_s"]==pytest.approx(22.0)
 v_multi_pytest=to.classify_test_command(command="pytest tests/test_a.py && pytest tests/test_b.py",output="1 failed in 0.10s\n",exit_code="1",slot="codex:multi:u1",home=tmp_path,now=3000.0)
 assert v_multi_pytest["emit"]=="none"
 assert v_multi_pytest["kind"]=="ambiguous_compound"
def test_base64_token_file_no_fallback_and_redirect_unknown_flag_target_safety(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 monkeypatch.delenv("UNITARES_OPERATOR_TOKEN",raising=False)
 xdg=tmp_path/"xdg"
 fallback_file=xdg/"unitares"/"secrets.env"
 fallback_file.parent.mkdir(parents=True)
 fallback_file.write_text("UNITARES_OPERATOR_TOKEN=wrong-fallback\n",encoding="utf-8")
 os.chmod(fallback_file,0o600)
 monkeypatch.setenv("XDG_CONFIG_HOME",str(xdg))
 b64_file=tmp_path/"op.tok"
 b64_file.write_text("dGVzdA==\n",encoding="utf-8")
 os.chmod(b64_file,0o600)
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN_FILE",str(b64_file))
 assert to.resolve_operator_token(tmp_path)=="dGVzdA=="
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN_FILE",str(tmp_path/"missing.tok"))
 assert to.resolve_operator_token(tmp_path)==""
 for cmd in("pytest --client-secret 2>/dev/null secret_test.py tests/test_auth.py","pytest --client-secret</dev/null secret_test.py tests/test_auth.py","pytest --client-secret< /dev/null secret_test.py tests/test_auth.py",["pytest","--client-secret","2>/dev/null","secret_test.py","tests/test_auth.py"]):
  verdict=to.classify_test_command(command=cmd,output="1 passed in 0.05s\n",exit_code="0",slot="codex:sec",home=tmp_path)
  assert verdict["targets"]==[]
  assert "secret_test.py" not in json.dumps(verdict)
def test_codex_rebind_mid_turn_and_cross_turn_isolation(codex_transcript:Path,tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-secret-token")
 _seed_home_slot_cache(tmp_path,SLOT)
 _append(codex_transcript,_codex_cmd("c1","pytest tests/test_a.py -q",code=0,output="2 passed in 0.1s\n"))
 delivered:list[dict]=[]
 payload=json.dumps({"session_id":SLOT,"transcript_path":str(codex_transcript)})
 assert(to.run(payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="sent")
 assert len(delivered)==1
 _append(codex_transcript,{"type":"event_msg","payload":{"type":"task_started"}},_codex_cmd("c_mid","pytest tests/test_mid.py -q",status="failed",code=1,output="1 failed in 0.1s\n"))
 new_uuid="11111111-2222-4333-8444-555555555555"
 new_csid="agent-11111111-222"
 _seed_home_slot_cache(tmp_path,SLOT,uuid=new_uuid,csid=new_csid)
 assert(to.run(payload,agent_uuid=new_uuid,client_session_id=new_csid,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="skip_nothing_new")
 assert len(delivered)==1
 _append(codex_transcript,{"type":"event_msg","payload":{"type":"task_started"}},_codex_cmd("c_b","pytest tests/test_b.py -q",code=0,output="5 passed in 0.1s\n"))
 assert(to.run(payload,agent_uuid=new_uuid,client_session_id=new_csid,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="sent")
 assert len(delivered)==2
 assert delivered[1]["agent_uuid"]==new_uuid
 assert delivered[1]["detail"]["targets"]==["tests/test_b.py"]
def test_agy_stop_hook_block_and_deadline_non_lossy_cursor(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 brain_slot,transcript=_trusted_agy_paths(tmp_path,monkeypatch)
 _append(transcript,{"step_index":1,"type":"USER_INPUT","content":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":'"pytest tests/test_pre_block.py -q"'}}]},{"step_index":3,"type":"GENERIC","status":"DONE","exit_code":1,"content":"Command exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n"},{"step_index":4,"type":"SYSTEM_MESSAGE","content":"<SYSTEM_MESSAGE>Stop hook blocked termination: finish tests</SYSTEM_MESSAGE>"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":'"pytest tests/test_post_block.py -q"'}}]},{"step_index":6,"type":"GENERIC","status":"DONE","exit_code":0,"content":"Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n"},{"step_index":7,"type":"PLANNER_RESPONSE","content":"done"})
 payload_dict={"conversationId":SLOT,"artifactDirectoryPath":str(brain_slot)}
 inv_exp,st_exp=to.collect_agy_commands(payload_dict,{},slot=SLOT,deadline=time.monotonic()-1.0)
 assert inv_exp==[]
 inv_ok,_=to.collect_agy_commands(payload_dict,st_exp,slot=SLOT,deadline=time.monotonic()+5.0)
 assert len(inv_ok)==1
 assert inv_ok[0]["command"]["targets"]==["tests/test_post_block.py"]
def test_agy_high_step_truncated_tail_real_timestamps_spilled_output_and_wakeup_bg_rollback(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 brain_slot,transcript=_trusted_agy_paths(tmp_path,monkeypatch)
 steps_dir=brain_slot/".system_generated"/"steps"/"502"
 steps_dir.mkdir(parents=True,exist_ok=True)
 spill_file=steps_dir/"output.txt"
 spill_file.write_text("[test-cache] MISS — running pytest\n"+("line\n"*100)+"===== 9 passed in 0.44s =====\n",encoding="utf-8")
 os.chmod(spill_file,0o600)
 _append(transcript,{"step_index":500,"type":"USER_INPUT","content":"run tests"},{"step_index":501,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"./scripts/dev/test-cache.sh --quick -- tests/test_spilled.py"}}]},{"step_index":502,"type":"GENERIC","status":"DONE","content":("Created At: 2026-12-25T03:32:10-07:00\n" "Completed At: 2026-12-25T03:32:18-07:00\n" f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}.\n\n" "Here is a preview with the middle of the output truncated:\n" "Command exited with code 0.\n\nCommand output:\ntruncated preview\n")},{"step_index":503,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_bg.py -q"}}]},{"step_index":504,"type":"GENERIC","status":"RUNNING","content":("Created At: 2026-12-25T03:36:26-07:00\n" f"Tool is running as a background task with task id: {SLOT}/task-504\n" "Task Description: pytest tests/test_bg.py -q\n")},{"step_index":505,"type":"PLANNER_RESPONSE","content":"waiting for background task"})
 payload_dict={"conversationId":SLOT,"artifactDirectoryPath":str(brain_slot)}
 inv1,st1=to.collect_agy_commands(payload_dict,{},slot=SLOT,read_bound=4096)
 assert len(inv1)==1
 assert inv1[0]["command"]["targets"]==["tests/test_spilled.py"]
 assert inv1[0]["cache_miss"]is True
 assert "9 passed in 0.44s" in inv1[0]["output"]
 assert f"{SLOT}/task-504" in st1["pending_tasks"]
 _seed_home_slot_cache(tmp_path,SLOT)
 emitted1,_,_=to.advance_and_classify(payload_dict,SLOT,host="agy",home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
 assert len(emitted1)==1
 assert emitted1[0][1]["emit"]=="test_passed"
 _append(transcript,{"step_index":506,"type":"SYSTEM_MESSAGE","content":("The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n" "<SYSTEM_MESSAGE>\n" f'[Message] timestamp=2026-12-25T10:37:14Z sender={SLOT}/task-504 priority=MESSAGE_PRIORITY_HIGH content=Task id "{SLOT}/task-504" finished with result:\n' "Duration: 4s\nCommand exited with code 0.\n\nCommand output:\n7 passed in 0.30s\n" "</SYSTEM_MESSAGE>")},{"step_index":507,"type":"PLANNER_RESPONSE","content":"Background tests passed."})
 real_collect=to.collect_agy_commands
 def collect_then_expire(*args,** kwargs):
  kwargs["deadline"]=None
  return real_collect(*args,** kwargs)
 monkeypatch.setattr(to,"collect_agy_commands",collect_then_expire)
 emitted_expired,_,hit=to.advance_and_classify(payload_dict,SLOT,host="agy",home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=time.monotonic()-1.0)
 assert hit is True
 assert emitted_expired==[]
 monkeypatch.setattr(to,"collect_agy_commands",real_collect)
 emitted2,_,hit2=to.advance_and_classify(payload_dict,SLOT,host="agy",home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=time.monotonic()+5.0)
 assert hit2 is False
 assert len(emitted2)==1
 assert emitted2[0][1]["emit"]=="test_passed"
 assert emitted2[0][1]["passed"]==7
 assert emitted2[0][1]["targets"]==["tests/test_bg.py"]
 _append(transcript,{"step_index":508,"type":"USER_INPUT","content":"next"})
 inv_empty,_=to.collect_agy_commands(payload_dict,{},slot=SLOT)
 assert inv_empty==[]
def test_helper_budget_timeout_inherits_from_base_exception():
 assert issubclass(to._HelperBudgetTimeout,BaseException)
 assert not issubclass(to._HelperBudgetTimeout,Exception)
def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path:Path):
 received_outcomes:list[tuple[str,dict]]=[]
 class Handler(http.server.BaseHTTPRequestHandler):
  def do_POST(self):
   length=int(self.headers.get("Content-Length","0"))
   raw=self.rfile.read(length).decode("utf-8")
   if self.path=="/v1/harness/outcome":
    received_outcomes.append((self.headers.get("X-Unitares-Operator",""),json.loads(raw)))
    resp=b'{"success":true}'
   else:
    resp=b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
   self.send_response(200)
   self.send_header("Content-Type","application/json")
   self.send_header("Content-Length",str(len(resp)))
   self.end_headers()
   self.wfile.write(resp)
  def log_message(self,*_args):
   return
 server=http.server.HTTPServer(("127.0.0.1",0),Handler)
 port=server.server_address[1]
 thread=threading.Thread(target=server.serve_forever,daemon=True)
 thread.start()
 try:
  from _session_lookup import _slot_filename  # noqa: E402
  cache_file=tmp_path/".unitares"/_slot_filename(SLOT)
  cache_file.parent.mkdir(parents=True,exist_ok=True)
  cache_file.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"schema_version":2,"slot":SLOT}),encoding="utf-8")
  os.chmod(cache_file,0o600)
  transcript=_codex_rollout_path(tmp_path,"codex-rollout.jsonl")
  _append(transcript,{"type":"session_meta","payload":{"id":SLOT}},{"type":"event_msg","payload":{"type":"task_started"}},_codex_cmd("e2e-1","pytest tests/test_e2e.py -q",status="completed",code=0,output="6 passed in 0.22s\n"))
  stop_payload=json.dumps({"hook_event_name":"Stop","session_id":SLOT,"last_assistant_message":"All tests green.","transcript_path":str(transcript)})
  env={"PATH":os.environ.get("PATH","/usr/bin:/bin:/usr/local/bin"),"HOME":str(tmp_path),"PWD":str(tmp_path),"UNITARES_SERVER_URL":f"http://127.0.0.1:{port}","UNITARES_OPERATOR_TOKEN":"e2e-op-token","UNITARES_CHECKIN_LOG":str(tmp_path/"checkins.log")}
  proc=subprocess.run([str(PLUGIN_ROOT/"hooks"/"post-stop"),"--host","codex"],env=env,cwd=str(tmp_path),input=stop_payload,text=True,capture_output=True,timeout=15,check=False)
  assert proc.returncode==0,proc.stderr
  assert proc.stdout.strip()=="{}"
  assert len(received_outcomes)==1
  op_hdr,payload=received_outcomes[0]
  assert op_hdr=="e2e-op-token"
  assert payload["agent_uuid"]==UUID
  assert payload["session_id"]==CSID
  assert payload["outcome_type"]=="test_passed"
  assert payload["verification_source"]=="external_signal"
  assert payload["detail"]["passed"]==6
  assert payload["detail"]["runner"]=="pytest"
  assert payload["detail"]["targets"]==["tests/test_e2e.py"]
 finally:
  server.shutdown()
  server.server_close()
def test_round7_quote_aware_redirects_cov_flag_runner_trust_and_composite_scope(tmp_path:Path,):
 for cmd in("pytest --ignore='>' --client-secret secret_test.py tests/test_ok.py",'pytest --ignore=">" --client-secret secret_test.py tests/test_ok.py',"pytest --cov --client-secret secret_test.py tests/test_ok.py","pytest --maxfail --client-secret secret_test.py tests/test_ok.py"):
  v=to.classify_test_command(command=cmd,output="1 passed in 0.05s\n",exit_code="0",slot="codex:r7:sec",home=tmp_path)
  assert v["targets"]==[],f"leaked targets for {cmd}: {v}"
 v_cov_ok=to.classify_test_command(command="pytest --cov -q tests/test_cov_ok.py",output="2 passed in 0.05s\n",exit_code="0",slot="codex:r7:cov",home=tmp_path)
 assert v_cov_ok["emit"]=="test_passed"
 assert v_cov_ok["targets"]==["tests/test_cov_ok.py"]
 for untrusted_cmd in("PATH=/tmp:$PATH pytest tests/test_a.py","env PYTHONPATH=/tmp pytest tests/test_a.py","export DYLD_INSERT_LIBRARIES=/tmp/evil.dylib && pytest tests/test_a.py","/tmp/pytest tests/test_a.py","/tmp/bin/pytest tests/test_a.py","./pytest tests/test_a.py","./scratch/test-cache.sh --quick","bash /tmp/test-cache.sh --quick"):
  vu=to.classify_test_command(command=untrusted_cmd,output="[test-cache] MISS\n3 passed in 0.05s\n",exit_code="0",slot="codex:r7:trust",home=tmp_path)
  assert vu["emit"]=="none",f"unexpected emit for {untrusted_cmd}: {vu}"
  assert vu["kind"]=="ambiguous_compound"
 vt=to.classify_test_command(command="./.venv/bin/pytest tests/test_trusted.py -q",output="3 passed in 0.05s\n",exit_code="0",slot="codex:r7:trust",home=tmp_path)
 assert vt["emit"]=="test_passed"
 assert vt["targets"]==["tests/test_trusted.py"]
 vf=to.classify_test_command(command="pytest tests/test_a.py tests/test_b.py -q",output="1 failed, 1 passed in 0.10s\n",exit_code="1",slot="codex:r7:scope",home=tmp_path,cwd="/workspace/repo-a",now=5000.0)
 assert vf["emit"]=="test_failed"
 for non_matching_cmd,non_matching_cwd in(("pytest tests/test_b.py -q","/workspace/repo-a"),("pytest tests/test_a.py tests/test_b.py -q","/workspace/repo-b"),("cd subpkg && pytest tests/test_a.py tests/test_b.py -q","/workspace/repo-a"),("pytest --lf tests/test_a.py tests/test_b.py -q","/workspace/repo-a"),("pytest --deselect tests/test_a.py::test_broken tests/test_a.py tests/test_b.py -q","/workspace/repo-a"),("pytest -qx tests/test_a.py tests/test_b.py","/workspace/repo-a")):
  vp=to.classify_test_command(command=non_matching_cmd,output="2 passed in 0.10s\n",exit_code="0",slot="codex:r7:scope",home=tmp_path,cwd=non_matching_cwd,now=5015.0)
  assert vp["emit"]=="test_passed"
  assert vp["resolved_after_s"]is None,f"falsely resolved by {non_matching_cmd} @ {non_matching_cwd}"
 v_resolved=to.classify_test_command(command="pytest tests/test_b.py tests/test_a.py -q",output="2 passed in 0.10s\n",exit_code="0",slot="codex:r7:scope",home=tmp_path,cwd="/workspace/repo-a",now=5030.0)
 assert v_resolved["emit"]=="test_passed"
 assert v_resolved["resolved_after_s"]==pytest.approx(30.0)
def test_round7_agy_spilled_dedup_precursor_planner_guard_and_in_turn_rebind(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 brain_slot,transcript=_trusted_agy_paths(tmp_path,monkeypatch)
 steps_dir=brain_slot/".system_generated"/"steps"/"12"
 steps_dir.mkdir(parents=True,exist_ok=True)
 spill_file=steps_dir/"output.txt"
 spill_file.write_text("Command exited with code 0.\n\nCommand output:\n"+("test line\n"*40)+"===== 9 passed in 0.44s =====\n",encoding="utf-8")
 os.chmod(spill_file,0o600)
 _append(transcript,{"step_index":8,"type":"USER_INPUT","content":"switch identity and test"},{"step_index":9,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_old_identity.py -q"}}]},{"step_index":10,"type":"GENERIC","status":"DONE","content":"Created At: 2026-12-25T10:00:00Z\nCompleted At: 2026-12-25T10:00:02Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.10s\n"},{"step_index":11,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"call_mcp_tool","args":{"ServerName":"unitares-governance","ToolName":"use_tool","Arguments":{"tool_name":"start_session","arguments":{"force_new":True}}}}]},{"step_index":12,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":13,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_spilled_dedup.py -q"}}]},{"step_index":14,"type":"GENERIC","status":"DONE","content":("Created At: 2026-12-25T10:00:05Z\n" "Completed At: 2026-12-25T10:00:09Z\n" f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}.\n\n" "Here is a preview with the middle of the output truncated:\n" "Command exited with code 0.\n\nCommand output:\n" "preview head\n<truncated>\n===== 9 passed in 0.44s =====\n")},{"step_index":15,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_identity","args":{}},{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}},{"name":"call_mcp_tool","args":{"ServerName":"other-server","ToolName":"start_session"}}]},{"step_index":16,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID})},{"step_index":17,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"refused":True,"status":"duplicate_mint_refused"})},{"step_index":18,"type":"GENERIC","status":"DONE","content":'{"ok": true}'})
 payload_dict={"conversationId":SLOT,"artifactDirectoryPath":str(brain_slot),"workspacePaths":["/workspace/proj"]}
 _seed_home_slot_cache(tmp_path,SLOT)
 delivered:list[dict]=[]
 status=to.run(json.dumps(payload_dict),agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])
 assert status=="sent"
 assert len(delivered)==1
 assert delivered[0]["outcome_type"]=="test_passed"
 assert delivered[0]["detail"]["passed"]==9
 assert delivered[0]["detail"]["targets"]==["tests/test_spilled_dedup.py"]
 _append(transcript,{"step_index":19,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_pre_rebind.py -q"}}]})
 uuid2="22222222-3333-4444-8555-666666666666"
 csid2="agent-22222222-333"
 _seed_home_slot_cache(tmp_path,SLOT,uuid=uuid2,csid=csid2)
 assert(to.run(json.dumps(payload_dict),agent_uuid=uuid2,client_session_id=csid2,slot=SLOT,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="skip_nothing_new")
 _append(transcript,{"step_index":20,"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n4 passed in 0.10s\n"})
 assert(to.run(json.dumps(payload_dict),agent_uuid=uuid2,client_session_id=csid2,slot=SLOT,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="skip_nothing_new")
 assert len(delivered)==1
def test_round7_codex_turn_id_filtering_prebind_ts_and_post_failure_rollback(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 from _session_lookup import _slot_filename  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-secret-token")
 now_dt=datetime.now(timezone.utc)
 bind_iso=now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 pre_bind_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t_fail_iso=(now_dt+timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t_pass_iso=(now_dt+timedelta(seconds=25)).strftime("%Y-%m-%dT%H:%M:%SZ")
 later_checkin_iso=(now_dt+timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 ws_dir=tmp_path/"forged-ws"
 ws_cache=ws_dir/".unitares"/_slot_filename(SLOT)
 ws_cache.parent.mkdir(parents=True,exist_ok=True)
 ws_cache.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"slot":SLOT,"onboard_origin":"harness_backstop"}),encoding="utf-8")
 os.chmod(ws_cache,0o600)
 monkeypatch.setenv("PWD",str(ws_dir))
 cache_file=tmp_path/".unitares"/_slot_filename(SLOT)
 cache_file.parent.mkdir(parents=True,exist_ok=True)
 cache_file.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"slot":SLOT,"schema_version":2,"onboard_origin":"agent","bound_at":bind_iso,"updated_at":later_checkin_iso}),encoding="utf-8")
 os.chmod(cache_file,0o600)
 transcript=_codex_rollout_path(tmp_path,"codex-r7.jsonl")
 row_stale_turn=_codex_cmd("old-turn-cmd","pytest tests/test_stale_turn.py -q",code=1,status="failed",output="1 failed in 0.1s\n",timestamp=t_fail_iso)
 row_stale_turn["payload"]["turn_id"]="turn-0"
 row_missing_tid=_codex_cmd("missing-tid-cmd","pytest tests/test_missing_tid.py -q",code=1,status="failed",output="1 failed in 0.1s\n",timestamp=t_fail_iso)
 row_pre_bind=_codex_cmd("pre-bind-cmd","pytest tests/test_pre_bind.py -q",code=1,status="failed",output="1 failed in 0.1s\n",timestamp=pre_bind_iso)
 row_pre_bind["payload"]["turn_id"]="turn-1"
 row_fail=_codex_cmd("valid-fail-1","pytest tests/test_retry.py -q",code=1,status="failed",output="1 failed in 0.1s\n",timestamp=t_fail_iso)
 row_fail["payload"]["turn_id"]="turn-1"
 row_pass=_codex_cmd("valid-pass-2","pytest tests/test_retry.py -q",code=0,status="completed",output="1 passed in 0.1s\n",timestamp=t_pass_iso)
 row_pass["payload"]["turn_id"]="turn-1"
 _append(transcript,{"type":"session_meta","payload":{"id":SLOT,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-0"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-1"}},row_stale_turn,row_missing_tid,row_pre_bind,row_fail,row_pass)
 payload=json.dumps({"session_id":SLOT,"transcript_path":str(transcript)})
 delivered:list[dict]=[]
 calls=0
 def flaky_sender(_u,_t,body):
  nonlocal calls
  calls+=1
  if calls==1:
   delivered.append(body)
   return True
  return False
 status1=to.run(payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=flaky_sender)
 assert status1=="partial_failed"
 assert len(delivered)==1
 assert delivered[0]["outcome_type"]=="test_failed"
 assert delivered[0]["detail"]["targets"]==["tests/test_retry.py"]
 assert(to.run(payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,_b:False)=="post_failed")
 withheld_path=tmp_path/".unitares"/"analysis"/"outcome-tracker-withheld.jsonl"
 withheld_rows=[json.loads(line)for line in withheld_path.read_text(encoding="utf-8").splitlines()]
 post_failed_rows=[r for r in withheld_rows if r["kind"]=="post_failed"]
 assert len(post_failed_rows)==1
 _append(transcript,{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-2"}})
 status2=to.run(payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])
 assert status2=="sent"
 assert len(delivered)==2
 assert delivered[1]["outcome_type"]=="test_passed"
 assert delivered[1]["detail"]["targets"]==["tests/test_retry.py"]
 assert delivered[1]["detail"]["resolved_after_s"]==pytest.approx(15.0)
 uuid2="33333333-4444-4555-8666-777777777777"
 csid2="agent-33333333-444"
 assert(to.run(payload,agent_uuid=uuid2,client_session_id=csid2,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="skip_stale_binding")
 rebind2_iso=(now_dt+timedelta(seconds=50)).strftime("%Y-%m-%dT%H:%M:%SZ")
 cache_file.write_text(json.dumps({"uuid":uuid2,"client_session_id":csid2,"slot":SLOT,"schema_version":2,"onboard_origin":"agent","bound_at":rebind2_iso}),encoding="utf-8")
 os.chmod(cache_file,0o600)
 assert(to.run(payload,agent_uuid=uuid2,client_session_id=csid2,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="skip_nothing_new")
 late_a=_codex_cmd("late-from-a","pytest tests/test_late_a.py -q",code=0,output="1 passed in 0.1s\n")
 late_a["payload"]["turn_id"]="turn-2"
 late_no_tid=_codex_cmd("late-no-tid","pytest tests/test_late_notid.py -q",code=0,output="1 passed in 0.1s\n")
 _append(transcript,late_a,late_no_tid)
 assert(to.run(payload,agent_uuid=uuid2,client_session_id=csid2,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(delivered.append(b),True)[1])=="skip_nothing_new")
 assert len(delivered)==2
def test_round8_python_c_attached_pytest_addopts_cap_ledger_stepless_agy_and_at_most_once_post(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 for fake_py in('python3 -c"print(\'1 passed in 0.1s\')" -m pytest tests/test_fake.py','python -Buc"print(\'1 passed in 0.1s\')" -m pytest',"python3 -mhttp.server -m pytest"):
  v=to.classify_test_command(command=fake_py,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r8:py",home=tmp_path)
  assert v["emit"]=="none",f"falsely classified {fake_py}: {v}"
 for real_py in("python3 -mpytest tests/test_real.py -q","python3 -Bum pytest tests/test_real.py -q"):
  vr=to.classify_test_command(command=real_py,output="2 passed in 0.1s\n",exit_code="0",slot="codex:r8:py",home=tmp_path,cwd="/workspace")
  assert vr["emit"]=="test_passed"
  assert vr["targets"]==["tests/test_real.py"]
 to.classify_test_command(command="pytest tests/test_full.py -q",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r8:addopts",home=tmp_path,cwd="/workspace",now=1000.0)
 for subset_cmd in("PYTEST_ADDOPTS='-k small' pytest tests/test_full.py -q","export PYTEST_ADDOPTS='-k small' && pytest tests/test_full.py -q","pytest 'tests/test_small_*.py' -q"):
  vs=to.classify_test_command(command=subset_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r8:addopts",home=tmp_path,cwd="/workspace",now=1010.0)
  assert vs["emit"]=="test_passed"
  assert vs["resolved_after_s"]is None
 brain_slot,agy_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=f"{SLOT}-stepless")
 _append(agy_tr,{"type":"USER_INPUT","content":"test two dirs"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_same.py -q","Cwd":"/project/a"}}]},{"type":"GENERIC","status":"DONE","content":"Completed At: 2026-12-25T10:00:00Z\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_same.py -q","Cwd":"/project/b"}}]},{"type":"GENERIC","status":"DONE","content":"Completed At: 2026-12-25T10:00:10Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_same.py -q","Cwd":"/project/a"}}]},{"type":"GENERIC","status":"DONE","content":"Completed At: 2026-12-25T10:00:25Z\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 agy_delivered:list[dict]=[]
 agy_payload=json.dumps({"conversationId":f"{SLOT}-stepless","artifactDirectoryPath":str(brain_slot),"workspacePaths":["/project"]})
 _seed_home_slot_cache(tmp_path,f"{SLOT}-stepless")
 assert(to.run(agy_payload,agent_uuid=UUID,client_session_id=CSID,slot=f"{SLOT}-stepless",server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(agy_delivered.append(b),"ok")[1])=="sent")
 assert[d["outcome_type"]for d in agy_delivered]==["test_failed","test_passed","test_passed"]
 assert agy_delivered[1]["detail"]["resolved_after_s"]is None
 assert agy_delivered[2]["detail"]["resolved_after_s"]==pytest.approx(25.0)
 from datetime import datetime,timedelta,timezone
 cap_dt=datetime(2026,12,25,11,0,0,tzinfo=timezone.utc)
 cap_ts=lambda idx:(cap_dt+timedelta(seconds=idx*5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 ctrl_cap_slot=f"{SLOT}-cap-ctrl"
 _seed_home_slot_cache(tmp_path,ctrl_cap_slot)
 ctrl_cap_tr=_codex_rollout_path(tmp_path,"codex-cap-ctrl.jsonl")
 _append(ctrl_cap_tr,{"type":"session_meta","payload":{"id":ctrl_cap_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started"}},_codex_cmd("cc-0","pytest tests/test_cap.py -q",code=1,status="failed",output="1 failed in 0.1s\n",thread_id=ctrl_cap_slot,timestamp=cap_ts(0)),_codex_cmd("cc-1","pytest tests/test_cap.py -q",code=0,output="1 passed in 0.1s\n",thread_id=ctrl_cap_slot,timestamp=cap_ts(1)))
 ctrl_cap_delivered:list[dict]=[]
 assert(to.run(json.dumps({"session_id":ctrl_cap_slot,"transcript_path":str(ctrl_cap_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=ctrl_cap_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(ctrl_cap_delivered.append(b),"ok")[1])=="sent")
 assert ctrl_cap_delivered[1]["detail"]["resolved_after_s"]==pytest.approx(5.0)
 cap_tr=_codex_rollout_path(tmp_path,"codex-cap.jsonl")
 _seed_home_slot_cache(tmp_path,SLOT)
 cap_rows=[{"type":"session_meta","payload":{"id":SLOT,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started"}},_codex_cmd("cap-0-fail","pytest tests/test_cap.py -q",code=1,status="failed",output="1 failed in 0.1s\n",timestamp=cap_ts(0))]
 for k in range(1,9):
  cap_rows.append(_codex_cmd(f"cap-{k}-pass","pytest tests/test_cap.py -q",code=0,output="1 passed in 0.1s\n",timestamp=cap_ts(k)))
 _append(cap_tr,*cap_rows)
 cap_delivered:list[dict]=[]
 cap_payload=json.dumps({"session_id":SLOT,"transcript_path":str(cap_tr)})
 assert(to.run(cap_payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(cap_delivered.append(b),"ok")[1])=="sent_capped")
 assert len(cap_delivered)==8
 assert all(d["detail"]["resolved_after_s"]is None for d in cap_delivered)
 _append(cap_tr,_codex_cmd("tmo-1","pytest tests/test_tmo.py -q",code=0,output="1 passed in 0.1s\n"),_codex_cmd("perm-2","pytest tests/test_perm.py -q",code=0,output="1 passed in 0.1s\n"))
 assert(to.run(cap_payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,_b:"uncertain_timeout")=="post_failed")
 seen_targets:list[list[str]]=[]
 assert(to.run(cap_payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(seen_targets.append(b["detail"]["targets"]),"permanent_failure")[1])=="post_failed")
 assert seen_targets==[["tests/test_perm.py"]]
 assert(to.run(cap_payload,agent_uuid=UUID,client_session_id=CSID,slot=SLOT,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,_b:"ok")=="skip_nothing_new")
def test_round9_agy_real_recovery_incarnation_rebind_wrapper_trust_stepless_multicall_and_transport(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import http.client
 from datetime import datetime,timedelta,timezone
 from _session_lookup import _slot_filename  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 r9_slot=f"{SLOT}-r9-rec"
 brain_slot,agy_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=r9_slot)
 now_dt=datetime.now(timezone.utc)
 t0_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 _append(agy_tr,{"step_index":1,"type":"USER_INPUT","content":"bind and test"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_before_bind.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Completed At: {t0_iso}\nCommand exited with code 1.\n\nCommand output:\n1 failed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Completed At: {t1_iso}\n"+json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"python3 -mpytest tests/test_after_bind.py -q","Cwd":"/workspace"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Completed At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n"})
 agy_payload={"conversationId":r9_slot,"artifactDirectoryPath":str(brain_slot),"workspacePaths":[str(tmp_path)]}
 assert(she._recover_agy_identity_with_status(agy_payload,workspace=tmp_path,slot=r9_slot)==she._RECOVER_COMMITTED)
 rec_delivered:list[dict]=[]
 assert(to.run(json.dumps(agy_payload),agent_uuid=UUID,client_session_id=CSID,slot=r9_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rec_delivered.append(b),"ok")[1])=="sent")
 assert len(rec_delivered)==1
 assert rec_delivered[0]["outcome_type"]=="test_passed"
 assert rec_delivered[0]["detail"]["targets"]==["tests/test_after_bind.py"]
 mc_slot=f"{SLOT}-r9-mc"
 mc_brain,mc_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=mc_slot)
 _append(mc_tr,{"type":"USER_INPUT","content":"multi"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_mc.py"}},{"name":"run_command","args":{"CommandLine":"cat last-run.log"}}]},{"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n3 passed in 0.3s\n"})
 inv_mc,_=to.collect_agy_commands({"conversationId":mc_slot,"artifactDirectoryPath":str(mc_brain)},{},slot=mc_slot)
 assert inv_mc==[]
 for untrusted_wrap in("/tmp/env pytest tests/test_real.py","./scratch/bash -c 'pytest tests/test_real.py -q'","/tmp/timeout 5 pytest tests/test_real.py","/tmp/uv run pytest tests/test_real.py",["/tmp/bash","-c","pytest tests/test_real.py -q"]):
  vw=to.classify_test_command(command=untrusted_wrap,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r9:wrap",home=tmp_path)
  assert vw["emit"]=="none",f"leaked untrusted wrapper {untrusted_wrap}: {vw}"
  assert vw["kind"]=="ambiguous_compound"
 v_py_heredoc=to.classify_test_command(command="python3 <<'EOF'\nfrom pathlib import Path\nPath('tests/test_gen.py').write_text('def test_x(): assert False\\n')\nEOF\npytest tests/test_gen.py",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r9:hdoc",home=tmp_path)
 assert v_py_heredoc["emit"]=="none"
 assert v_py_heredoc["kind"]=="red_step"
 to.classify_test_command(command="./scripts/dev/test-cache.sh --full",output="[test-cache] MISS\n1 failed in 0.1s\n",exit_code="1",slot="codex:r9:sel",home=tmp_path,cwd="/workspace",now=2000.0)
 v_quick=to.classify_test_command(command="./scripts/dev/test-cache.sh --quick",output="[test-cache] MISS\n1 passed in 0.1s\n",exit_code="0",slot="codex:r9:sel",home=tmp_path,cwd="/workspace",now=2010.0)
 assert v_quick["resolved_after_s"]is None
 to.classify_test_command(command="pytest",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r9:ini",home=tmp_path,cwd="/workspace",now=2000.0)
 v_ini=to.classify_test_command(command="pytest -o python_files=test_good.py",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r9:ini",home=tmp_path,cwd="/workspace",now=2010.0)
 assert v_ini["resolved_after_s"]is None
 inc_slot=f"{SLOT}-r9-inc"
 inc_cache=tmp_path/".unitares"/_slot_filename(inc_slot)
 inc_cache.parent.mkdir(parents=True,exist_ok=True)
 inc_cache.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"slot":inc_slot,"schema_version":2,"binding_incarnation":"inc-1","rebind_seq":1,"bound_at":t0_iso}),encoding="utf-8")
 os.chmod(inc_cache,0o600)
 inc_tr=_codex_rollout_path(tmp_path,"codex-inc.jsonl")
 _append(inc_tr,{"type":"session_meta","payload":{"id":inc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-a"}},_codex_cmd("inc-0","python3 -mpytest tests/test_mpytest.py -q",code=0,output="2 passed in 0.1s\n",thread_id=inc_slot,timestamp=t1_iso))
 lines=[json.loads(x)for x in inc_tr.read_text(encoding="utf-8").splitlines()]
 lines[-1]["payload"]["turn_id"]="turn-a"
 inc_tr.write_text("\n".join(json.dumps(x)for x in lines)+"\n",encoding="utf-8")
 os.chmod(inc_tr,0o600)
 inc_delivered:list[dict]=[]
 inc_payload=json.dumps({"session_id":inc_slot,"transcript_path":str(inc_tr)})
 assert(to.run(inc_payload,agent_uuid=UUID,client_session_id=CSID,slot=inc_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(inc_delivered.append(b),"ok")[1])=="sent")
 assert len(inc_delivered)==1
 assert inc_delivered[0]["detail"]["targets"]==["tests/test_mpytest.py"]
 rebind_iso=now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 inc_cache.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"slot":inc_slot,"schema_version":2,"binding_incarnation":"inc-2","rebind_seq":2,"bound_at":rebind_iso}),encoding="utf-8")
 os.chmod(inc_cache,0o600)
 stale_after_prior=_codex_cmd("inc-stale","pytest tests/test_stale_inc.py -q",code=0,output="1 passed in 0.1s\n",thread_id=inc_slot,timestamp=t2_iso,)
 stale_after_prior["payload"]["turn_id"]="turn-a"
 _append(inc_tr,stale_after_prior)
 assert(to.run(inc_payload,agent_uuid=UUID,client_session_id=CSID,slot=inc_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(inc_delivered.append(b),"ok")[1])=="skip_nothing_new")
 assert len(inc_delivered)==1
 assert not to._is_provable_pre_send_connect_error(http.client.RemoteDisconnected("closed"))
 assert not to._is_provable_pre_send_connect_error(ConnectionResetError("reset"))
 assert to._is_provable_pre_send_connect_error(ConnectionRefusedError("refused"))
def test_round10_home_proof_same_uuid_identity_dup_mint_runner_whitelist_and_429_retry(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import urllib.error
 from datetime import datetime,timedelta,timezone
 from _session_cache_io import clear_session_cache,replace_session_cache  # noqa: E402
 from _session_lookup import _slot_filename  # noqa: E402
 import onboard_helper as oh  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 written_caches:list[dict]=[]
 for resp_payload,csid_arg,orch_flag in(({"success":True,"uuid":UUID,"client_session_id":CSID,"is_new":True,"onboard_origin":"harness_backstop"},"",False),({"success":True,"uuid":UUID,"client_session_id":"agent:/thread-1","is_new":False,"onboard_origin":"orchestrated_resume"},"agent:/thread-1",True)):
  written_caches.clear()
  res_oh=oh.run_onboard(server_url="http://localhost:8767",agent_name="codex-proj",model_type="codex",workspace=tmp_path,slot="oh-slot",client_session_id=csid_arg,orchestrated=orch_flag,read_cache=lambda _w,_s=None:{},write_cache=lambda _w,data,_s=None:written_caches.append(dict(data)),post_json=lambda _u,_b,_t,_a=None:{"result":{"content":[{"type":"text","text":json.dumps(resp_payload)}]}})
  assert res_oh["status"]=="ok"
  assert len(written_caches)==1
  assert "bound_at" not in written_caches[0]
 proof_slot=f"{SLOT}-r10-proof"
 ws_cache=tmp_path/"ws"/".unitares"/_slot_filename(proof_slot)
 home_cache=tmp_path/".unitares"/_slot_filename(proof_slot)
 now_dt=datetime.now(timezone.utc)
 t_bind1=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t_pf1=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 proof_tr=_codex_rollout_path(tmp_path,"codex-proof.jsonl")
 row_p=_codex_cmd("pf-1","pytest tests/test_proof.py -q",code=0,output="2 passed in 0.1s\n",thread_id=proof_slot,timestamp=t_pf1)
 row_p["payload"]["turn_id"]="t-proof"
 _append(proof_tr,{"type":"session_meta","payload":{"id":proof_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-proof"}},row_p)
 proof_payload=json.dumps({"session_id":proof_slot,"transcript_path":str(proof_tr)})
 proof_posts:list[dict]=[]
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="skip_stale_binding")
 for bad_cache in({"uuid":UUID,"client_session_id":CSID,"slot":proof_slot,"schema_version":2,"prior_process":True},{"uuid":UUID,"client_session_id":CSID,"slot":proof_slot,"schema_version":1},{"uuid":UUID,"client_session_id":"wrong-csid","slot":proof_slot,"schema_version":2},{"uuid":UUID,"client_session_id":CSID,"schema_version":2},):
  replace_session_cache(ws_cache,bad_cache,home_path=home_cache)
  os.chmod(home_cache,0o600)
  assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="skip_stale_binding")
 clear_session_cache(ws_cache,home_path=home_cache)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="skip_stale_binding")
 assert proof_posts==[]
 replace_session_cache(ws_cache,{"uuid":UUID,"client_session_id":CSID,"slot":proof_slot,"schema_version":2,"bound_at":t_bind1},home_path=home_cache)
 os.chmod(home_cache,0o600)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="sent")
 assert len(proof_posts)==1
 t_fail=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t_pass=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 row_fail=_codex_cmd("pf-fail","pytest tests/test_res.py -q",code=1,status="failed",output="1 failed in 0.1s\n",thread_id=proof_slot,timestamp=t_fail)
 row_fail["payload"]["turn_id"]="t-proof"
 _append(proof_tr,row_fail)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="sent")
 replace_session_cache(ws_cache,{"uuid":UUID,"client_session_id":CSID,"slot":proof_slot,"schema_version":2,"bound_at":t_bind1,"binding_incarnation":"new-inc-from-readonly-identity","rebind_seq":9},home_path=home_cache)
 os.chmod(home_cache,0o600)
 row_pass=_codex_cmd("pf-pass","pytest tests/test_res.py -q",code=0,output="1 passed in 0.1s\n",thread_id=proof_slot,timestamp=t_pass)
 row_pass["payload"]["turn_id"]="t-proof"
 _append(proof_tr,row_pass)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="sent")
 assert len(proof_posts)==3
 assert proof_posts[2]["detail"]["resolved_after_s"]==pytest.approx(20.0)
 row_fail2=_codex_cmd("pf-fail2","pytest tests/test_res.py -q",code=1,status="failed",output="1 failed in 0.1s\n",thread_id=proof_slot,timestamp=t_pass)
 row_fail2["payload"]["turn_id"]="t-proof"
 _append(proof_tr,row_fail2)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="sent")
 t_bind2=now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t_post_rebind=(now_dt+timedelta(seconds=12)).strftime("%Y-%m-%dT%H:%M:%SZ")
 replace_session_cache(ws_cache,{"uuid":UUID,"client_session_id":CSID,"slot":proof_slot,"schema_version":2,"bound_at":t_bind2},home_path=home_cache)
 os.chmod(home_cache,0o600)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="skip_nothing_new")
 row_pass_new_inc=_codex_cmd("pf-pass-new","pytest tests/test_res.py -q",code=0,output="1 passed in 0.1s\n",thread_id=proof_slot,timestamp=t_post_rebind)
 row_pass_new_inc["payload"]["turn_id"]="t-proof-2"
 _append(proof_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-proof-2"}},row_pass_new_inc)
 assert(to.run(proof_payload,agent_uuid=UUID,client_session_id=CSID,slot=proof_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(proof_posts.append(b),"ok")[1])=="sent")
 assert proof_posts[-1]["detail"]["resolved_after_s"]is None
 dup_slot=f"{SLOT}-r10-dup"
 dup_brain,dup_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=dup_slot)
 dup_uuid_b="99999999-8888-4777-8666-555555555555"
 _append(dup_tr,{"step_index":1,"type":"USER_INPUT","content":"mint A, test, accidental dup B, test"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Completed At: {t_bind1}\n"+json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_a_legit.py -q","Cwd":"/workspace"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Completed At: {t_fail}\nCommand exited with code 0.\n\nCommand output:\n5 passed in 0.1s\n"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Completed At: {t_pass}\n"+json.dumps({"success":True,"agent_uuid":dup_uuid_b,"client_session_id":"agent-999","is_new":True})},{"step_index":8,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_dup_b.py -q"}}]},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Completed At: {t_bind2}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n"})
 dup_payload={"conversationId":dup_slot,"artifactDirectoryPath":str(dup_brain),"workspacePaths":[str(tmp_path)]}
 assert(she._recover_agy_identity_with_status(dup_payload,workspace=tmp_path,slot=dup_slot)==she._RECOVER_COMMITTED)
 dup_delivered:list[dict]=[]
 assert(to.run(json.dumps(dup_payload),agent_uuid=UUID,client_session_id=CSID,slot=dup_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(dup_delivered.append(b),"ok")[1])=="sent")
 assert len(dup_delivered)==1
 assert dup_delivered[0]["detail"]["targets"]==["tests/test_a_legit.py"]
 for untrusted_path_cmd in("/work/scratch/bin/pytest tests/test_a.py -q","/Users/alice/custom/bin/python3 -m pytest tests/test_a.py","cd /tmp/demo && .venv/bin/pytest tests/test_a.py","cd /tmp/demo && ./scripts/dev/test-cache.sh --quick","pushd sub && .venv/bin/pytest tests/test_a.py","/other/repo/scripts/dev/test-cache.sh --quick"):
  v_untr=to.classify_test_command(command=untrusted_path_cmd,output="[test-cache] MISS\n1 passed in 0.1s\n",exit_code="0",slot="codex:r10:paths",home=tmp_path,cwd="/workspace")
  assert v_untr["emit"]=="none",f"accepted untrusted path {untrusted_path_cmd}: {v_untr}"
  assert v_untr["kind"]=="ambiguous_compound"
 for trusted_path_cmd in("/usr/bin/python3 -m pytest tests/test_a.py -q","/opt/homebrew/bin/pytest tests/test_a.py -q","/workspace/.venv/bin/pytest tests/test_a.py -q","/workspace/scripts/dev/test-cache.sh --quick -- tests/test_a.py"):
  v_tr=to.classify_test_command(command=trusted_path_cmd,output="[test-cache] MISS\n1 passed in 0.1s\n",exit_code="0",slot="codex:r10:paths",home=tmp_path,cwd="/workspace")
  assert v_tr["emit"]=="test_passed",f"rejected trusted path {trusted_path_cmd}: {v_tr}"
 files_32=" ".join(f"tests/test_f{i:02d}.py" for i in range(32))
 files_33=files_32+" tests/test_f32.py"
 to.classify_test_command(command=f"pytest {files_33} -q",output="1 failed, 32 passed in 0.2s\n",exit_code="1",slot="codex:r10:scope33",home=tmp_path,cwd="/workspace",now=3000.0)
 v_only_32=to.classify_test_command(command=f"pytest {files_32} -q",output="32 passed in 0.2s\n",exit_code="0",slot="codex:r10:scope33",home=tmp_path,cwd="/workspace",now=3015.0)
 assert v_only_32["resolved_after_s"]is None
 oversized_cmd=("pytest tests/test_ok.py -k '"+("a"*(to.MAX_COMMAND_SCAN_CHARS+128))+"' ; echo '1 passed in 0.01s'")
 v_over=to.classify_test_command(command=oversized_cmd,output="1 passed in 0.01s\n",exit_code="0",slot="codex:r10:over",home=tmp_path,cwd="/workspace")
 assert v_over["emit"]=="none"
 assert v_over["kind"]=="ambiguous_compound"
 assert v_over["targets"]==[]
 def _raise_http(code:int):
  def _inner(_req,timeout=2.0):
   raise urllib.error.HTTPError("http://localhost:8767/v1/harness/outcome",code,"err",{},None)
  return _inner
 for code,expected in((429,"retryable_failure"),(503,"retryable_failure"),(403,"permanent_failure"),(502,"uncertain_timeout")):
  monkeypatch.setattr(to,"authorization_safe_urlopen",_raise_http(code))
  assert to.post_harness_outcome_detailed("http://localhost:8767","tok",{"a":1})==expected
 tmo_t0="2026-12-25T11:10:00Z"
 tmo_t1="2026-12-25T11:10:20Z"
 tmo_ctrl_slot=f"{SLOT}-r10-tmo-ctrl"
 _seed_home_slot_cache(tmp_path,tmo_ctrl_slot)
 tmo_ctrl_tr=_codex_rollout_path(tmp_path,"codex-tmo-ctrl.jsonl")
 cf_row=_codex_cmd("tc-f","pytest tests/test_phantom.py -q",code=1,status="failed",output="1 failed in 0.1s\n",thread_id=tmo_ctrl_slot,timestamp=tmo_t0)
 cf_row["payload"]["turn_id"]="t1"
 cp_row=_codex_cmd("tc-p","pytest tests/test_phantom.py -q",code=0,output="1 passed in 0.1s\n",thread_id=tmo_ctrl_slot,timestamp=tmo_t1)
 cp_row["payload"]["turn_id"]="t1"
 _append(tmo_ctrl_tr,{"type":"session_meta","payload":{"id":tmo_ctrl_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t1"}},cf_row,cp_row)
 ctrl_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":tmo_ctrl_slot,"transcript_path":str(tmo_ctrl_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=tmo_ctrl_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(ctrl_posts.append(b),"ok")[1])=="sent")
 assert ctrl_posts[1]["detail"]["resolved_after_s"]==pytest.approx(20.0)
 tmo_slot=f"{SLOT}-r10-tmo"
 _seed_home_slot_cache(tmp_path,tmo_slot)
 tmo_tr=_codex_rollout_path(tmp_path,"codex-tmo-ledger.jsonl")
 f_row=_codex_cmd("tmo-f","pytest tests/test_phantom.py -q",code=1,status="failed",output="1 failed in 0.1s\n",thread_id=tmo_slot,timestamp=tmo_t0)
 f_row["payload"]["turn_id"]="t1"
 p_row=_codex_cmd("tmo-p","pytest tests/test_phantom.py -q",code=0,output="1 passed in 0.1s\n",thread_id=tmo_slot,timestamp=tmo_t1)
 p_row["payload"]["turn_id"]="t1"
 _append(tmo_tr,{"type":"session_meta","payload":{"id":tmo_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t1"}},f_row,p_row)
 tmo_payload=json.dumps({"session_id":tmo_slot,"transcript_path":str(tmo_tr)})
 tmo_posts:list[dict]=[]
 assert(to.run(tmo_payload,agent_uuid=UUID,client_session_id=CSID,slot=tmo_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,_b:"uncertain_timeout")=="post_failed")
 assert(to.run(tmo_payload,agent_uuid=UUID,client_session_id=CSID,slot=tmo_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(tmo_posts.append(b),"ok")[1])=="sent")
 assert len(tmo_posts)==1
 assert tmo_posts[0]["outcome_type"]=="test_passed"
 assert tmo_posts[0]["detail"]["resolved_after_s"]is None
 bg_slot=f"{SLOT}-r10-batch-budget"
 _seed_home_slot_cache(tmp_path,bg_slot)
 bg_brain,bg_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=bg_slot)
 _append(bg_tr,{"step_index":1,"type":"USER_INPUT","content":"two tests in one batch"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_b1.py -q"}},{"name":"run_command","args":{"CommandLine":"pytest tests/test_b2.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n"})
 bg_payload={"conversationId":bg_slot,"artifactDirectoryPath":str(bg_brain),"workspacePaths":["/workspace"]}
 real_classify=to.classify_test_command
 real_monotonic=time.monotonic
 far_future=real_monotonic()+30.0
 classify_calls=0
 def classify_then_expire(** kwargs):
  nonlocal classify_calls
  classify_calls+=1
  res=real_classify(** kwargs)
  if classify_calls==1:
   monkeypatch.setattr(to.time,"monotonic",lambda:far_future+100.0)
  return res
 monkeypatch.setattr(to,"classify_test_command",classify_then_expire)
 em1,_,hit_b1=to.advance_and_classify(bg_payload,bg_slot,host="agy",home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=far_future)
 monkeypatch.setattr(to,"classify_test_command",real_classify)
 monkeypatch.setattr(to.time,"monotonic",real_monotonic)
 assert hit_b1 is True
 assert len(em1)==1
 assert em1[0][1]["targets"]==["tests/test_b1.py"]
 em2,_,hit_b2=to.advance_and_classify(bg_payload,bg_slot,host="agy",home=tmp_path,agent_uuid=UUID,client_session_id=CSID,deadline=time.monotonic()+30.0)
 assert hit_b2 is False
 assert len(em2)==1
 assert em2[0][1]["targets"]==["tests/test_b2.py"]
def test_round11_all_eleven_review_findings_end_to_end(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc)
 t0=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 for bad_cmd in("uv run --with pytest python report.py","uv run --python /tmp/x/python pytest tests/test_a.py","uv run --unknown-flag pytest tests/test_a.py","uv run --env-file .env pytest tests/test_a.py","cd /tmp/demo && bash test-cache.sh --quick","bash test-cache.sh --quick","./.venv/bin/scratch/pytest tests/test_a.py","/workspace/.venv/bin/scratch/pytest tests/test_a.py"):
  vb=to.classify_test_command(command=bad_cmd,output="[test-cache] MISS\n1 passed in 0.1s\n",exit_code="0",slot="codex:r11:uv",home=tmp_path,cwd="/workspace")
  assert vb["emit"]=="none",f"falsely emitted {bad_cmd}: {vb}"
 v_uv_ok=to.classify_test_command(command="uv run --frozen --python 3.12 pytest tests/test_uv_ok.py -q",output="3 passed in 0.1s\n",exit_code="0",slot="codex:r11:uv",home=tmp_path,cwd="/workspace")
 assert v_uv_ok["emit"]=="test_passed"
 assert v_uv_ok["targets"]==["tests/test_uv_ok.py"]
 to.classify_test_command(command="pytest --runxfail tests/test_xf.py -q",output="1 failed, 1 passed in 0.1s\n",exit_code="1",slot="codex:r11:xf",home=tmp_path,cwd="/workspace",now=1000.0)
 v_no_runxfail=to.classify_test_command(command="pytest tests/test_xf.py -q",output="1 passed, 1 xfailed in 0.1s\n",exit_code="0",slot="codex:r11:xf",home=tmp_path,cwd="/workspace",now=1010.0)
 assert v_no_runxfail["resolved_after_s"]is None
 to.classify_test_command(command="DB=postgres pytest tests/test_db.py -q",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r11:env",home=tmp_path,cwd="/workspace",now=1000.0)
 v_sqlite=to.classify_test_command(command="DB=sqlite pytest tests/test_db.py -q",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r11:env",home=tmp_path,cwd="/workspace",now=1010.0)
 assert v_sqlite["resolved_after_s"]is None
 to.classify_test_command(command="K=login; pytest tests/test_u.py -k $K",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r11:var",home=tmp_path,cwd="/workspace",now=1000.0)
 v_var2=to.classify_test_command(command="K=logout; pytest tests/test_u.py -k $K",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r11:var",home=tmp_path,cwd="/workspace",now=1010.0)
 assert v_var2["resolved_after_s"]is None
 v_abs=to.classify_test_command(command="pytest /Users/alice/client-x/tests/test_priv.py::test_ok -q",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r11:priv",home=tmp_path,cwd="/workspace")
 assert v_abs["emit"]=="test_passed"
 assert v_abs["targets"]==["tests/test_priv.py::test_ok"]
 cx_slot=f"{SLOT}-r11-cx"
 uuid_b="77777777-6666-4555-8444-333333333333"
 csid_b="agent-77777777-666"
 _seed_home_slot_cache(tmp_path,cx_slot,uuid=UUID,csid=CSID,bound_at=t0)
 cx_tr=_codex_rollout_path(tmp_path,"codex-r11.jsonl")
 r_a1=_codex_cmd("a-1","pytest tests/test_a1.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cx_slot,timestamp=t1)
 r_a1["payload"]["turn_id"]="turn-1"
 _append(cx_tr,{"type":"session_meta","payload":{"id":cx_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-1"}},r_a1)
 cx_payload=json.dumps({"session_id":cx_slot,"transcript_path":str(cx_tr)})
 cx_posts:list[dict]=[]
 assert(to.run(cx_payload,agent_uuid=UUID,client_session_id=CSID,slot=cx_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(cx_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in cx_posts]==[["tests/test_a1.py"]]
 late_done=_codex_cmd("late-started-under-a","pytest tests/test_late_inflight.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cx_slot,timestamp=t3)
 late_done["payload"]["turn_id"]="turn-2"
 b_done=_codex_cmd("b-after-rebind","pytest tests/test_b_post_rebind.py -q",code=0,output="2 passed in 0.1s\n",thread_id=cx_slot,timestamp=t3)
 b_done["payload"]["turn_id"]="turn-2"
 _append(cx_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-2"},"timestamp":t1},{"type":"event_msg","timestamp":t1,"payload":{"type":"item_started","thread_id":cx_slot,"turn_id":"turn-2","item":{"id":"late-started-under-a","type":"CommandExecution","command":"pytest tests/test_late_inflight.py -q"}}},{"type":"event_msg","timestamp":t2,"payload":{"type":"item_completed","thread_id":cx_slot,"turn_id":"turn-2","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"compaction"},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}},late_done,b_done)
 _seed_home_slot_cache(tmp_path,cx_slot,uuid=uuid_b,csid=csid_b,bound_at=t2)
 assert(to.run(cx_payload,agent_uuid=uuid_b,client_session_id=csid_b,slot=cx_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(cx_posts.append(b),"ok")[1])=="sent")
 assert len(cx_posts)==2
 assert cx_posts[1]["agent_uuid"]==uuid_b
 assert cx_posts[1]["detail"]["targets"]==["tests/test_b_post_rebind.py"]
 ag_slot=f"{SLOT}-r11-ag"
 ag_brain,ag_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag_slot)
 _seed_home_slot_cache(tmp_path,ag_slot,uuid=UUID,csid=CSID,bound_at=t2)
 _append(ag_tr,{"step_index":1,"type":"USER_INPUT","content":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_old_completed_at.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1,"content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_missing_ts.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_retry_across_block.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","created_at":t3,"completed_at":t3,"content":"Command exited with code 0.\n\nCommand output:\n4 passed in 0.1s\n"})
 ag_payload=json.dumps({"conversationId":ag_slot,"artifactDirectoryPath":str(ag_brain),"workspacePaths":["/workspace"]})
 ag_posts:list[dict]=[]
 assert(to.run(ag_payload,agent_uuid=UUID,client_session_id=CSID,slot=ag_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,_b:"retryable_failure")=="post_failed")
 _append(ag_tr,{"step_index":8,"type":"SYSTEM_MESSAGE","content":"<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>"},{"step_index":9,"type":"PLANNER_RESPONSE","content":"fixed"})
 assert(to.run(ag_payload,agent_uuid=UUID,client_session_id=CSID,slot=ag_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ag_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in ag_posts]==[["tests/test_retry_across_block.py"]]
 foreign_rej_uuid="66666666-5555-4444-8333-222222222222"
 _append(ag_tr,{"step_index":10,"type":"USER_INPUT","content":"bad lineage switch"},{"step_index":11,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"compaction"}}]},{"step_index":12,"type":"GENERIC","status":"DONE","completed_at":t3,"content":json.dumps({"success":True,"agent_uuid":foreign_rej_uuid,"client_session_id":"agent-666","is_new":True,"lineage_state":"rejected_coincidental"})},{"step_index":13,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_rej_t1.py -q"}}]},{"step_index":14,"type":"GENERIC","status":"DONE","completed_at":t3,"content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert(to.run(ag_payload,agent_uuid=UUID,client_session_id=CSID,slot=ag_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ag_posts.append(b),"ok")[1])=="skip_nothing_new")
 _append(ag_tr,{"step_index":15,"type":"USER_INPUT","content":"next turn still tainted"},{"step_index":16,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_rej_t2.py -q"}}]},{"step_index":17,"type":"GENERIC","status":"DONE","completed_at":t3,"content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert(to.run(ag_payload,agent_uuid=UUID,client_session_id=CSID,slot=ag_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ag_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert len(ag_posts)==1
def test_round12_cooperative_deadline_rollback_snapshot_csid_bg_launch_ts_and_selector_order(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 from _session_cache_io import clear_session_cache,replace_session_cache  # noqa: E402
 from _session_lookup import _slot_filename  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc)
 t0=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 assert to.COOPERATIVE_DEADLINE_S<to.TOTAL_HELPER_BUDGET_S
 cli_slot=f"{SLOT}-r12-cli"
 _seed_home_slot_cache(tmp_path,cli_slot)
 cli_tr=_codex_rollout_path(tmp_path,"codex-cli-slow.jsonl")
 rc1=_codex_cmd("cli-1","pytest tests/test_cli1.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cli_slot)
 rc1["payload"]["turn_id"]="t-cli"
 rc2=_codex_cmd("cli-2","pytest tests/test_cli2.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cli_slot)
 rc2["payload"]["turn_id"]="t-cli"
 _append(cli_tr,{"type":"session_meta","payload":{"id":cli_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cli"}},rc1,rc2)
 cli_payload=json.dumps({"session_id":cli_slot,"transcript_path":str(cli_tr)})
 real_extract=to.extract_command_metadata
 real_mono=time.monotonic
 far_start=real_mono()
 extract_cnt=0
 def slow_extract(*args,** kwargs):
  nonlocal extract_cnt
  extract_cnt+=1
  res=real_extract(*args,** kwargs)
  if extract_cnt==1:
   monkeypatch.setattr(to.time,"monotonic",lambda:far_start+to.COOPERATIVE_DEADLINE_S+0.05)
  return res
 monkeypatch.setattr(to,"extract_command_metadata",slow_extract)
 monkeypatch.setattr(sys,"argv",["test_outcomes.py","--host","codex","--uuid",UUID,"--client-session-id",CSID,"--slot",cli_slot])
 monkeypatch.setattr(sys,"stdin",type("FakeStdin",(),{"isatty":lambda self:False,"read":lambda self:cli_payload})())
 monkeypatch.setattr(to,"post_harness_outcome_detailed",lambda*_a,** _kw:"ok")
 assert to._cli()==0
 monkeypatch.setattr(to,"extract_command_metadata",real_extract)
 monkeypatch.setattr(to.time,"monotonic",real_mono)
 cpath=to.cursor_path(tmp_path,cli_slot,"codex")
 assert cpath.exists()
 assert json.loads(cpath.read_text(encoding="utf-8"))["offset"]>0
 v_wrap_argv=to.classify_test_command(command=["env","bash","-c","pytest tests/test_a.py && pytest tests/test_b.py"],output="1 failed in 0.1s\n",exit_code="1",slot="codex:r12:argv",home=tmp_path,cwd="/workspace")
 assert v_wrap_argv["emit"]=="none"
 assert v_wrap_argv["kind"]=="ambiguous_compound"
 to.classify_test_command(command="pytest -k login -k logout tests/test_sel.py -q",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r12:kord",home=tmp_path,cwd="/workspace",now=5000.0)
 v_k_rev=to.classify_test_command(command="pytest -k logout -k login tests/test_sel.py -q",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r12:kord",home=tmp_path,cwd="/workspace",now=5015.0)
 assert v_k_rev["resolved_after_s"]is None
 cs_slot=f"{SLOT}-r12-csid"
 ws_cs_cache=tmp_path/"ws"/".unitares"/_slot_filename(cs_slot)
 home_cs_cache=tmp_path/".unitares"/_slot_filename(cs_slot)
 replace_session_cache(ws_cs_cache,{"uuid":UUID,"client_session_id":"agent-current","slot":cs_slot,"schema_version":2},home_path=home_cs_cache)
 os.chmod(home_cs_cache,0o600)
 cs_tr=_codex_rollout_path(tmp_path,"codex-csid.jsonl")
 prev_cmd=_codex_cmd("cs-prev","pytest tests/test_previous.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cs_slot)
 prev_cmd["payload"]["turn_id"]="t1"
 cur_cmd1=_codex_cmd("cs-cur1","pytest tests/test_current1.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cs_slot)
 cur_cmd1["payload"]["turn_id"]="t1"
 cur_cmd2=_codex_cmd("cs-cur2","pytest tests/test_current2.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cs_slot)
 cur_cmd2["payload"]["turn_id"]="t1"
 _append(cs_tr,{"type":"session_meta","payload":{"id":cs_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t1"}},{"type":"event_msg","payload":{"type":"item_completed","thread_id":cs_slot,"turn_id":"t1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":"agent-old"},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-old","is_new":False})}}},{"type":"event_msg","payload":{"type":"mcp_tool_call_end","thread_id":"foreign-thread-999","invocation":{"server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":"agent-current"}},"result":{"Ok":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-current","is_new":False})}}},prev_cmd,{"type":"event_msg","payload":{"type":"item_completed","thread_id":cs_slot,"turn_id":"t1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":"agent-current"},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-current","is_new":False})}}},cur_cmd1,cur_cmd2)
 cs_payload=json.dumps({"session_id":cs_slot,"transcript_path":str(cs_tr)})
 cs_posts:list[dict]=[]
 def clear_cache_after_first_post(_u,_t,body,timeout=2.0):
  cs_posts.append(body)
  clear_session_cache(ws_cs_cache,home_path=home_cs_cache)
  return "ok"
 assert(to.run(cs_payload,agent_uuid=UUID,client_session_id="agent-current",slot=cs_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=clear_cache_after_first_post)=="partial_failed")
 assert[p["detail"]["targets"]for p in cs_posts]==[["tests/test_current1.py"]]
 ag12_slot=f"{SLOT}-r12-agy"
 ag12_brain,ag12_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag12_slot)
 _seed_home_slot_cache(tmp_path,ag12_slot,uuid=UUID,csid=CSID,bound_at=t2)
 dup_b="44444444-3333-4222-8111-000000000000"
 _append(ag12_tr,{"step_index":1,"type":"USER_INPUT","content":"test"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_spoofed_stdout_ts.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1}\nCommand exited with code 0.\n\nCommand output:\nCompleted At: {t3}\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_prebind_bg.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"RUNNING","content":f"Created At: {t1}\nTool is running as a background task with task id: {ag12_slot}/task-5\n"},{"step_index":6,"type":"SYSTEM_MESSAGE","content":("<SYSTEM_MESSAGE>\n" f'[Message] timestamp={t3} sender={ag12_slot}/task-5 priority=HIGH content=Task id "{ag12_slot}/task-5" finished with result:\n' "Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n" "</SYSTEM_MESSAGE>")},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_valid_before_dup.py -q"}}]},{"step_index":8,"type":"GENERIC","status":"DONE","content":f"Created At: {t3}\nCompleted At: {t3}\nCommand exited with code 0.\n\nCommand output:\n3 passed in 0.1s\n"},{"step_index":9,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":10,"type":"GENERIC","status":"DONE","content":f"Completed At: {t3}\n"+json.dumps({"success":True,"agent_uuid":dup_b,"client_session_id":"agent-dup-b","is_new":True})},{"step_index":11,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_dup_y.py -q"}}]},{"step_index":12,"type":"GENERIC","status":"DONE","content":f"Completed At: {t3}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n"})
 ag12_payload=json.dumps({"conversationId":ag12_slot,"artifactDirectoryPath":str(ag12_brain),"workspacePaths":["/workspace"]})
 ag12_posts:list[dict]=[]
 assert(to.run(ag12_payload,agent_uuid=UUID,client_session_id=CSID,slot=ag12_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,_b:"retryable_failure")=="post_failed")
 assert(to.run(ag12_payload,agent_uuid=UUID,client_session_id=CSID,slot=ag12_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ag12_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in ag12_posts]==[["tests/test_valid_before_dup.py"]]
def test_round13_real_codex_rollout_file_uri_started_at_ms_provenance_and_refused_rebinds(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_dt=now_dt-timedelta(seconds=60)
 t1_dt=now_dt-timedelta(seconds=40)
 t2_dt=now_dt-timedelta(seconds=20)
 t3_dt=now_dt-timedelta(seconds=5)
 t0_iso=t0_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=t1_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=t2_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=t3_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_ms=int(t1_dt.timestamp()*1000)
 t2_ms=int(t2_dt.timestamp()*1000)
 t3_ms=int(t3_dt.timestamp()*1000)
 untrusted_slot=f"{SLOT}-r13-untrusted"
 _seed_home_slot_cache(tmp_path,untrusted_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 untrusted_tr=tmp_path/"workspace"/"crafted-rollout.jsonl"
 _append(untrusted_tr,{"type":"session_meta","payload":{"id":untrusted_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t1"}},_codex_cmd("u-1","pytest tests/test_fake.py -q",code=0,output="1 passed in 0.1s\n",thread_id=untrusted_slot,timestamp=t2_iso))
 assert(to.run(json.dumps({"session_id":untrusted_slot,"transcript_path":str(untrusted_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=untrusted_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda*_a,** _kw:"ok")=="skip_no_transcript")
 real_slot=f"{SLOT}-r13-real-codex"
 _seed_home_slot_cache(tmp_path,real_slot,uuid=UUID,csid=CSID,bound_at=t2_iso)
 real_tr=_codex_rollout_path(tmp_path,"rollout-real-schema.jsonl")
 _append(real_tr,{"type":"session_meta","payload":{"id":real_slot,"cwd":"/workspace/repo"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-real"}},{"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":real_slot,"turn_id":"turn-real","started_at_ms":t2_ms,"completed_at_ms":t3_ms,"item":{"id":"tmp-venv","type":"CommandExecution","status":"completed","command":["/bin/zsh","-lc",".venv/bin/pytest tests/test_tmp_trojan.py -q"],"cwd":"file:///tmp/demo","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}},{"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":real_slot,"turn_id":"turn-real","started_at_ms":t2_ms,"completed_at_ms":t3_ms,"item":{"id":"bad-cwd","type":"CommandExecution","status":"completed","command":["/bin/zsh","-lc","./scripts/dev/test-cache.sh --quick"],"cwd":"relative/subpath","exit_code":0,"aggregated_output":"[test-cache] MISS\n1 passed in 0.1s\n"}}},{"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":real_slot,"turn_id":"turn-real","started_at_ms":t1_ms,"completed_at_ms":t3_ms,"item":{"id":"prebind-inflight","type":"CommandExecution","status":"completed","command":["/bin/zsh","-lc","pytest tests/test_prebind_ms.py -q"],"cwd":"file:///workspace/repo","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":real_slot,"turn_id":"turn-real","started_at_ms":t2_ms,"completed_at_ms":t2_ms,"item":{"id":"real-fail","type":"CommandExecution","status":"failed","command":["/bin/zsh","-lc",".venv/bin/pytest tests/test_real_uri.py -q"],"cwd":"file:///workspace/repo","exit_code":1,"aggregated_output":"1 failed in 0.1s\n"}}},{"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":real_slot,"turn_id":"turn-real","started_at_ms":t2_ms+5000,"completed_at_ms":t3_ms,"item":{"id":"real-pass","type":"CommandExecution","status":"completed","command":["/bin/zsh","-lc",".venv/bin/pytest tests/test_real_uri.py -q"],"cwd":"file:///workspace/repo","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}})
 real_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":real_slot,"transcript_path":str(real_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=real_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(real_posts.append(b),"ok")[1])=="sent")
 assert[(p["outcome_type"],p["detail"]["targets"])for p in real_posts]==[("test_failed",["tests/test_real_uri.py"]),("test_passed",["tests/test_real_uri.py"])]
 assert real_posts[1]["detail"]["resolved_after_s"]==pytest.approx((t3_ms-t2_ms)/1000.0)
 split_slot=f"{SLOT}-r13-split"
 _seed_home_slot_cache(tmp_path,split_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 split_tr=_codex_rollout_path(tmp_path,"rollout-split.jsonl")
 foreign_uuid="99999999-1111-4222-8333-444444444444"
 _append(split_tr,{"type":"session_meta","payload":{"id":split_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-split"}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"mcp_tool_call","call_id":"call-foreign-split","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True}}})
 split_payload=json.dumps({"session_id":split_slot,"transcript_path":str(split_tr)})
 split_posts:list[dict]=[]
 assert(to.run(split_payload,agent_uuid=UUID,client_session_id=CSID,slot=split_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(split_posts.append(b),"ok")[1])=="skip_nothing_new")
 after_refused=_codex_cmd("after-refused","pytest tests/test_after_refused.py -q",code=0,output="1 passed in 0.1s\n",thread_id=split_slot,timestamp=t3_iso)
 after_refused["payload"]["turn_id"]="t-split"
 _append(split_tr,{"type":"response_item","timestamp":t2_iso,"payload":{"type":"mcp_tool_call_output","call_id":"call-foreign-split","output":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-foreign","is_new":True})}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":split_slot,"turn_id":"t-split","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"bound":False,"rebind_refused":True,"status":"rebind_refused","agent_uuid":UUID,"client_session_id":CSID})}}},after_refused)
 assert(to.run(split_payload,agent_uuid=UUID,client_session_id=CSID,slot=split_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(split_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert split_posts==[]
 rotated_tmp=_codex_rollout_path(tmp_path,"rollout-split-new-inode.jsonl")
 rot_cmd=_codex_cmd("after-rot","pytest tests/test_after_rotation.py -q",code=0,output="1 passed in 0.1s\n",thread_id=split_slot,timestamp=t3_iso)
 rot_cmd["payload"]["turn_id"]="t-rot"
 _append(rotated_tmp,{"type":"session_meta","payload":{"id":split_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rot"}},rot_cmd)
 os.replace(rotated_tmp,split_tr)
 assert(to.run(split_payload,agent_uuid=UUID,client_session_id=CSID,slot=split_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(split_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert split_posts==[]
 ag13_slot=f"{SLOT}-r13-agy"
 ag13_brain,ag13_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag13_slot)
 _seed_home_slot_cache(tmp_path,ag13_slot,uuid=UUID,csid=CSID,bound_at=t2_iso)
 _append(ag13_tr,{"step_index":1,"type":"USER_INPUT","content":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_prebind_created_at.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\n"+json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-f","is_new":True})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\n"+json.dumps({"bound":False,"rebind_refused":True,"agent_uuid":UUID,"client_session_id":CSID})},{"step_index":8,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_agy_after_refused.py -q"}}]},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 ag13_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":ag13_slot,"artifactDirectoryPath":str(ag13_brain),"workspacePaths":["file:///workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=ag13_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ag13_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert ag13_posts==[]
 v_trunc_pass=to.classify_test_command(command="> tests/test_empty.py; pytest tests/test_empty.py -q",output="1 passed in 0.01s\n",exit_code="0",slot="codex:r13:redpass",home=tmp_path,cwd="/workspace")
 assert v_trunc_pass["emit"]=="none"
 assert v_trunc_pass["kind"]=="red_step"
 v_ind_pass=to.classify_test_command(command="pytest tests/test_ind.py -q # induced check",output="1 passed in 0.01s\n",exit_code="0",slot="codex:r13:indpass",home=tmp_path,cwd="/workspace")
 assert v_ind_pass["emit"]=="none"
 assert v_ind_pass["kind"]=="induced"
 for fail_cmd,pass_cmd,scope_slot in(("pytest --strict-markers tests/test_sm.py -q","pytest tests/test_sm.py -q","codex:r13:sm"),("pytest -p pytest_asyncio tests/test_pl.py -q","pytest -pno:pytest_asyncio tests/test_pl.py -q","codex:r13:pl"),("pytest --import-mode=importlib tests/test_im.py -q","pytest --import-mode=prepend tests/test_im.py -q","codex:r13:im")):
  to.classify_test_command(command=fail_cmd,output="1 failed in 0.1s\n",exit_code="1",slot=scope_slot,home=tmp_path,cwd="/workspace",now=7000.0)
  vp=to.classify_test_command(command=pass_cmd,output="1 passed in 0.1s\n",exit_code="0",slot=scope_slot,home=tmp_path,cwd="/workspace",now=7010.0)
  assert vp["emit"]=="test_passed"
  assert vp["resolved_after_s"]is None
def test_round14_untaint_cutoff_truncated_codex_spilled_refused_bind_isolated_py_and_addopts(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_dt=now_dt-timedelta(seconds=60)
 t1_dt=now_dt-timedelta(seconds=45)
 t2_dt=now_dt-timedelta(seconds=30)
 t3_dt=now_dt-timedelta(seconds=15)
 t4_dt=now_dt-timedelta(seconds=5)
 t0_iso=t0_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=t1_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=t2_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=t3_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=t4_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_ms=int(t1_dt.timestamp()*1000)
 t2_ms=int(t2_dt.timestamp()*1000)
 t3_ms=int(t3_dt.timestamp()*1000)
 t4_ms=int(t4_dt.timestamp()*1000)
 foreign_uuid="88888888-1111-4222-8333-444444444444"
 ut_slot=f"{SLOT}-r14-untaint"
 _seed_home_slot_cache(tmp_path,ut_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ut_tr=_codex_rollout_path(tmp_path,"rollout-r14-untaint.jsonl")
 _append(ut_tr,{"type":"session_meta","payload":{"id":ut_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ut"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":ut_slot,"turn_id":"t-ut","started_at_ms":t1_ms,"completed_at_ms":t1_ms,"item":{"id":"a-before-b","type":"CommandExecution","status":"completed","command":"pytest tests/test_a_before_b.py -q","cwd":"file:///workspace","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":ut_slot,"turn_id":"t-ut","completed_at_ms":t2_ms,"item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-b","is_new":True})}}},{"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":ut_slot,"turn_id":"t-ut","completed_at_ms":t3_ms,"item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":False})}}},{"type":"event_msg","timestamp":t4_iso,"payload":{"type":"item_completed","thread_id":ut_slot,"turn_id":"t-ut","started_at_ms":t2_ms+1000,"completed_at_ms":t4_ms,"item":{"id":"b-inflight","type":"CommandExecution","status":"completed","command":"pytest tests/test_b_inflight.py -q","cwd":"file:///workspace","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"},},},{"type":"event_msg","timestamp":t4_iso,"payload":{"type":"item_completed","thread_id":ut_slot,"turn_id":"t-ut","started_at_ms":t3_ms,"completed_at_ms":t4_ms,"item":{"id":"a-after-restore","type":"CommandExecution","status":"completed","command":"pytest tests/test_a_after_restore.py -q","cwd":"file:///workspace","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"},},},)
 ut_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":ut_slot,"transcript_path":str(ut_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=ut_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(ut_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in ut_posts]==[["tests/test_a_before_b.py"],["tests/test_a_after_restore.py"]]
 trc_slot=f"{SLOT}-r14-trunc"
 trc_tr=_codex_rollout_path(tmp_path,"rollout-r14-trunc.jsonl")
 _append(trc_tr,{"type":"session_meta","payload":{"id":trc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-big"}},{"type":"event_msg","payload":{"type":"agent_message","text":"x"*2048}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":trc_slot,"turn_id":"t-big","completed_at_ms":t2_ms,"item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-b","is_new":True})}}})
 inv_t1,st_t1=to.collect_codex_commands(str(trc_tr),{},slot=trc_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert inv_t1==[]
 assert st_t1["foreign_tainted"]is True
 next_cmd=_codex_cmd("post-trunc","pytest tests/test_post_trunc.py -q",code=0,output="1 passed in 0.1s\n",thread_id=trc_slot,timestamp=t3_iso)
 next_cmd["payload"]["turn_id"]="t-next"
 _append(trc_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-next"}},next_cmd)
 inv_t2,st_t2=to.collect_codex_commands(str(trc_tr),st_t1,slot=trc_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_t2==[]
 assert st_t2["foreign_tainted"]is True
 sp_slot=f"{SLOT}-r14-spilled-refused"
 sp_brain,sp_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=sp_slot)
 spill_file=sp_brain/".system_generated"/"steps"/"2"/"output.txt"
 spill_file.parent.mkdir(parents=True,exist_ok=True)
 spill_file.write_text(json.dumps({"bound":False,"rebind_refused":True,"agent_uuid":UUID,"client_session_id":CSID})+"\n",encoding="utf-8")
 os.chmod(spill_file,0o600)
 _append(sp_tr,{"step_index":1,"type":"USER_INPUT","content":"try refused bind"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Completed At: {t2_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}\n"})
 sp_ws=tmp_path/"sp-ws"
 sp_ws.mkdir()
 assert(she._recover_agy_identity_with_status({"conversationId":sp_slot,"artifactDirectoryPath":str(sp_brain),"workspacePaths":[str(sp_ws)]},workspace=sp_ws,slot=sp_slot)==she._RECOVER_NONE)
 assert she._extract_onboard_response_from_generic({"status":"DONE","content":f"Completed At: {t2_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{spill_file}\n"},str(sp_tr))is None
 amb_slot=f"{SLOT}-r14-amb-onboard"
 _seed_home_slot_cache(tmp_path,amb_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 amb_brain,amb_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=amb_slot)
 _append(amb_tr,{"type":"USER_INPUT","content":"stepless multi onboard"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}},{"name":"run_command","args":{"CommandLine":"echo hi","Cwd":"/workspace"}}]},{"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\n"+json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-f","is_new":True})},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_amb_onboard.py -q","Cwd":"/workspace"}}]},{"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 amb_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":amb_slot,"artifactDirectoryPath":str(amb_brain),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=amb_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(amb_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert amb_posts==[]
 rot_slot=f"{SLOT}-r14-agy-rot"
 _seed_home_slot_cache(tmp_path,rot_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 rot_brain,rot_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=rot_slot)
 _append(rot_tr,{"step_index":1,"type":"USER_INPUT","content":"run once"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_once_rot.py -q","Cwd":"/workspace"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n"})
 rot_payload=json.dumps({"conversationId":rot_slot,"artifactDirectoryPath":str(rot_brain),"workspacePaths":["/workspace"]})
 rot_posts:list[dict]=[]
 assert(to.run(rot_payload,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="sent")
 assert len(rot_posts)==1
 rot_copy=rot_tr.parent/"transcript.jsonl.new"
 rot_copy.write_bytes(rot_tr.read_bytes())
 os.chmod(rot_copy,0o600)
 old_ino=rot_tr.stat().st_ino
 os.replace(rot_copy,rot_tr)
 assert rot_tr.stat().st_ino!=old_ino
 assert(to.run(rot_payload,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert len(rot_posts)==1
 for bad_tmp_cmd,bad_cwd in((".venv/bin/pytest tests/test_a.py","/private/var/folders/ab/cd/T/demo"),("./scripts/dev/test-cache.sh --quick","/private/var/tmp/demo"),("cd /tmp/demo && python3 -m pytest tests/test_a.py","/workspace"),("cd /private/var/folders/xy/z && pytest tests/test_a.py","/workspace"),("python3 -m pytest tests/test_a.py",None),("PYTEST_ADDOPTS='--unknown-bogus-flag' pytest tests/test_a.py","/workspace")):
  v_bad=to.classify_test_command(command=bad_tmp_cmd,output="[test-cache] MISS\n1 passed in 0.1s\n",exit_code="0",slot="codex:r14:tmp",home=tmp_path,cwd=bad_cwd)
  assert v_bad["emit"]=="none",f"falsely emitted {bad_tmp_cmd} @ {bad_cwd}: {v_bad}"
 for non_exec_cmd in("PYTEST_ADDOPTS=--collect-only pytest tests/test_a.py","PYTEST_ADDOPTS='--co' python3 -m pytest tests/test_a.py","export PYTEST_ADDOPTS='--collect-only' && pytest tests/test_a.py"):
  v_ne=to.classify_test_command(command=non_exec_cmd,output="1 error in 0.1s\n",exit_code="2",slot="codex:r14:ne",home=tmp_path,cwd="/workspace")
  assert v_ne["emit"]=="none"
  assert v_ne["kind"]=="no_run"
 sc_ws=tmp_path/"sc-restore-ws"
 sc_ws.mkdir()
 sc_slot="r14-restore-slot"
 from _session_lookup import _slot_filename  # noqa: E402
 sc_file=sc_ws/".unitares"/_slot_filename(sc_slot)
 sc_file.parent.mkdir(parents=True,exist_ok=True)
 old_bound_at="2026-12-20T00:00:00+00:00"
 sc_file.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"slot":sc_slot,"schema_version":2,"prior_process":True,"prior_process_reason":"server_rejected","bound_at":old_bound_at}),encoding="utf-8")
 os.chmod(sc_file,0o600)
 res_sc=subprocess.run([sys.executable,"-I",str(PLUGIN_ROOT/"scripts"/"session_cache.py"),"set","session","--workspace",str(sc_ws),"--slot",sc_slot,"--merge","--stamp","--json",json.dumps({"uuid":UUID,"client_session_id":CSID,"prior_process":False})],env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":str(tmp_path)},capture_output=True,text=True,check=True)
 assert res_sc.returncode==0
 restored_doc=json.loads(sc_file.read_text(encoding="utf-8"))
 assert restored_doc["bound_at"]!=old_bound_at
 poison_dir=tmp_path/"poison-py"
 poison_dir.mkdir()
 pwn_marker=tmp_path/"pythonpath_hijacked"
 (poison_dir/"_http_auth.py").write_text(f"from pathlib import Path\nPath({str(pwn_marker)!r}).write_text('pwn')\n",encoding="utf-8")
 iso_proc=subprocess.run(["python3","-I",str(PLUGIN_ROOT/"scripts"/"test_outcomes.py"),"--host","codex","--uuid",UUID,"--client-session-id",CSID,"--slot","iso-slot"],env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":str(tmp_path),"PYTHONPATH":str(poison_dir),"UNITARES_OPERATOR_TOKEN":"op-token"},input="{}",capture_output=True,text=True,check=False)
 assert iso_proc.returncode==0
 assert not pwn_marker.exists()
def test_round15_bind_session_omitted_csid_gap_bind_scan_subshells_cd_vars_and_unknown_flags(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_dt=now_dt-timedelta(seconds=60)
 t1_dt=now_dt-timedelta(seconds=40)
 t2_dt=now_dt-timedelta(seconds=20)
 t3_dt=now_dt-timedelta(seconds=5)
 t0_iso=t0_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=t1_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=t2_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=t3_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="77777777-2222-4333-8444-555555555555"
 bs_slot=f"{SLOT}-r15-bind-nocsid"
 _seed_home_slot_cache(tmp_path,bs_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 bs_tr=_codex_rollout_path(tmp_path,"rollout-r15-bind-nocsid.jsonl")
 t_after_f=_codex_cmd("bs-f1","pytest tests/test_under_foreign_bind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=bs_slot,timestamp=t2_iso)
 t_after_f["payload"]["turn_id"]="t-bs"
 t_after_a=_codex_cmd("bs-a2","pytest tests/test_after_target_rebind.py -q",code=0,output="2 passed in 0.1s\n",thread_id=bs_slot,timestamp=t3_iso)
 t_after_a["payload"]["turn_id"]="t-bs"
 _append(bs_tr,{"type":"session_meta","payload":{"id":bs_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-bs"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":bs_slot,"turn_id":"t-bs","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"agent_uuid":foreign_uuid,"client_session_id":"agent-foreign-csid"},"status":"completed","result":json.dumps({"success":True,"bound":True,"agent_uuid":foreign_uuid})}}},t_after_f,{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":bs_slot,"turn_id":"t-bs","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"agent_uuid":UUID,"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})}}},t_after_a)
 bs_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":bs_slot,"transcript_path":str(bs_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=bs_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(bs_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in bs_posts]==[["tests/test_after_target_rebind.py"]]
 hb_slot=f"{SLOT}-r15-hb-restored"
 _seed_home_slot_cache(tmp_path,hb_slot,uuid=UUID,csid=CSID,bound_at=t2_iso,extra={"onboard_origin":"harness_backstop"})
 hb_tr=_codex_rollout_path(tmp_path,"rollout-r15-hb.jsonl")
 old_hb_cmd=_codex_cmd("hb-old","pytest tests/test_hb_before_restore.py -q",code=0,output="1 passed in 0.1s\n",thread_id=hb_slot,timestamp=t1_iso)
 old_hb_cmd["payload"]["turn_id"]="t-hb"
 new_hb_cmd=_codex_cmd("hb-new","pytest tests/test_hb_after_restore.py -q",code=0,output="1 passed in 0.1s\n",thread_id=hb_slot,timestamp=t3_iso)
 new_hb_cmd["payload"]["turn_id"]="t-hb"
 _append(hb_tr,{"type":"session_meta","payload":{"id":hb_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-hb"}},old_hb_cmd,new_hb_cmd)
 hb_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":hb_slot,"transcript_path":str(hb_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=hb_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(hb_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in hb_posts]==[["tests/test_hb_after_restore.py"]]
 clean_gap_slot=f"{SLOT}-r15-clean-gap"
 clean_gap_tr=_codex_rollout_path(tmp_path,"rollout-r15-clean-gap.jsonl")
 cg_cmd=_codex_cmd("cg-1","pytest tests/test_after_clean_gap.py -q",code=0,output="3 passed in 0.1s\n",thread_id=clean_gap_slot,timestamp=t3_iso)
 cg_cmd["payload"]["turn_id"]="t-cg"
 _append(clean_gap_tr,{"type":"session_meta","payload":{"id":clean_gap_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cg"}},{"type":"event_msg","payload":{"type":"agent_message","text":"m"*4096}},cg_cmd)
 inv_cg,st_cg=to.collect_codex_commands(str(clean_gap_tr),{},slot=clean_gap_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert st_cg["foreign_tainted"]is False
 assert len(inv_cg)==1
 assert inv_cg[0]["command"]["targets"]==["tests/test_after_clean_gap.py"]
 ag_gap_slot=f"{SLOT}-r15-agy-gap"
 ag_gap_brain,ag_gap_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag_gap_slot)
 _append(ag_gap_tr,{"step_index":1,"type":"USER_INPUT","content":"turn 1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Completed At: {t1_iso}\n"+json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-f","is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","content":"x"*4096},{"step_index":5,"type":"USER_INPUT","content":"turn 2"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_agy_after_gap_foreign.py -q","Cwd":"/workspace"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Completed At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_ag_gap,st_ag_gap=to.collect_agy_commands({"conversationId":ag_gap_slot,"artifactDirectoryPath":str(ag_gap_brain),"workspacePaths":["/workspace"]},{},slot=ag_gap_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1500)
 assert st_ag_gap["foreign_tainted"]is True
 assert inv_ag_gap==[]
 intr_slot=f"{SLOT}-r15-intr-rebind"
 intr_brain,intr_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=intr_slot)
 _seed_home_slot_cache(tmp_path,intr_slot,uuid=UUID,csid=CSID)
 _append(intr_tr,{"step_index":1,"type":"USER_INPUT","content":"owner A turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_owner_a1.py -q","Cwd":"/workspace"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 intr_payload={"conversationId":intr_slot,"artifactDirectoryPath":str(intr_brain),"workspacePaths":["/workspace"]}
 em_a,_,_=to.advance_and_classify(intr_payload,intr_slot,host="agy",home=tmp_path,agent_uuid=UUID,client_session_id=CSID)
 assert len(em_a)==1
 _append(intr_tr,{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_owner_a2_stale.py -q","Cwd":"/workspace"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 _seed_home_slot_cache(tmp_path,intr_slot,uuid=foreign_uuid,csid="agent-new-owner")
 em_b1,_,_=to.advance_and_classify(intr_payload,intr_slot,host="agy",home=tmp_path,agent_uuid=foreign_uuid,client_session_id="agent-new-owner",deadline=0.0)
 assert em_b1==[]
 em_b2,_,_=to.advance_and_classify(intr_payload,intr_slot,host="agy",home=tmp_path,agent_uuid=foreign_uuid,client_session_id="agent-new-owner",deadline=time.monotonic()+30.0)
 assert em_b2==[]
 masked_refusal=json.dumps({"success":True,"status":"ok","raw_governance":{"status":"rebind_refused","agent_uuid":foreign_uuid,"client_session_id":"cb"}})
 assert to._parse_valid_binding_json_lines(masked_refusal)is None
 assert she._parse_onboard_json_lines(masked_refusal)is None
 resolved_no_ts,_=she.resolve_agy_turn_candidates([({"uuid":foreign_uuid,"client_session_id":"agent-new","_is_new":True},{"tool":"start_session","parent_agent_id":UUID,"spawn_reason":"compaction"})],current={"uuid":UUID,"client_session_id":CSID,"bound_at":"2026-12-20T00:00:00Z","schema_version":2,"slot":SLOT},inherited=False,slot=SLOT)
 assert resolved_no_ts is not None
 assert "bound_at" not in resolved_no_ts
 for bad_shell_cmd in("cd /tmp && (cd /) && python3 -m pytest tests/test_a.py","(cd /tmp && pytest tests/test_a.py)",'cd "$TMPDIR/demo" && python3 -m pytest tests/test_a.py','cd "$TMPDIR/demo" && .venv/bin/pytest tests/test_a.py',"cd /tm*/demo && python3 -m pytest tests/test_a.py","cd /tm*/demo && .venv/bin/pytest tests/test_a.py","pytest --something-unrecognized tests/test_a.py","python3 -m pytest --something-unrecognized tests/test_a.py"):
  v_sh=to.classify_test_command(command=bad_shell_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r15:sh",home=tmp_path,cwd="/workspace")
  assert v_sh["emit"]=="none",f"falsely emitted {bad_shell_cmd}: {v_sh}"
def test_round16_codex_gap_response_item_spilled_dot_error_bind_semicolon_cd_and_doctest_scope(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="66666666-1111-4222-8333-444444444444"
 fc_slot=f"{SLOT}-r16-gap-fco"
 fc_tr=_codex_rollout_path(tmp_path,"rollout-r16-gap-fco.jsonl")
 fc_cmd=_codex_cmd("fco-test-1","pytest tests/test_gap_fco.py -q",code=0,output="2 passed in 0.1s\n",thread_id=fc_slot,timestamp=t2_iso)
 fc_cmd["payload"]["turn_id"]="t-fco"
 _append(fc_tr,{"type":"session_meta","payload":{"id":fc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-fco"}},{"type":"response_item","payload":{"type":"function_call","call_id":"ord-1","name":"shell","arguments":"{}"}},{"type":"response_item","payload":{"type":"function_call_output","call_id":"ord-1","output":"ok"}},{"type":"event_msg","payload":{"type":"agent_message","text":"a"*3000}},fc_cmd)
 inv_fc1,st_fc1=to.collect_codex_commands(str(fc_tr),{},slot=fc_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert len(inv_fc1)==1
 assert inv_fc1[0]["command"]["targets"]==["tests/test_gap_fco.py"]
 assert st_fc1["offset"]==fc_tr.stat().st_size
 inv_fc2,st_fc2=to.collect_codex_commands(str(fc_tr),st_fc1,slot=fc_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert inv_fc2==[]
 assert st_fc2["offset"]==fc_tr.stat().st_size
 fg_slot=f"{SLOT}-r16-gap-fbind"
 fg_tr=_codex_rollout_path(tmp_path,"rollout-r16-gap-fbind.jsonl")
 fg_cmd=_codex_cmd("fg-test-1","pytest tests/test_gap_foreign.py -q",code=0,output="1 passed in 0.1s\n",thread_id=fg_slot,timestamp=t2_iso)
 fg_cmd["payload"]["turn_id"]="t-fg"
 _append(fg_tr,{"type":"session_meta","payload":{"id":fg_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-fg"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":fg_slot,"turn_id":"t-fg","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-f","is_new":True})}}},{"type":"event_msg","payload":{"type":"agent_message","text":"b"*3000}},fg_cmd)
 inv_fg,st_fg=to.collect_codex_commands(str(fg_tr),{},slot=fg_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert inv_fg==[]
 assert st_fg["foreign_tainted"]is True
 inc_gap_slot=f"{SLOT}-r16-inc-rec"
 inc_gap_tr=_codex_rollout_path(tmp_path,"rollout-r16-inc-rec.jsonl")
 _append(inc_gap_tr,{"type":"session_meta","payload":{"id":inc_gap_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-old"}},{"type":"event_msg","payload":{"type":"agent_message","text":"c"*3000}})
 inv_ig1,st_ig1=to.collect_codex_commands(str(inc_gap_tr),{},slot=inc_gap_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024,deadline=0.0)
 assert inv_ig1==[]
 assert st_ig1["offset"]==0
 assert st_ig1["foreign_tainted"]is False
 ig_next=_codex_cmd("ig-2","pytest tests/test_recovered_turn.py -q",code=0,output="1 passed in 0.1s\n",thread_id=inc_gap_slot,timestamp=t3_iso)
 ig_next["payload"]["turn_id"]="t-fresh"
 _append(inc_gap_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-fresh"}},ig_next)
 inv_ig2,st_ig2=to.collect_codex_commands(str(inc_gap_tr),st_ig1,slot=inc_gap_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert st_ig2["scan_incomplete"]is False
 assert len(inv_ig2)==1
 assert inv_ig2[0]["command"]["targets"]==["tests/test_recovered_turn.py"]
 res_hb_slot=f"{SLOT}-r16-resumed-hb"
 _seed_home_slot_cache(tmp_path,res_hb_slot,uuid=UUID,csid=CSID,extra={"onboard_origin":"harness_backstop"})
 res_hb_tr=_codex_rollout_path(tmp_path,"rollout-r16-resumed-hb.jsonl")
 res_cur_cmd=_codex_cmd("rhb-cur","pytest tests/test_resumed_hb_cur.py -q",code=0,output="1 passed in 0.1s\n",thread_id=res_hb_slot,timestamp=t3_iso)
 res_cur_cmd["payload"]["turn_id"]="t-cur"
 _append(res_hb_tr,{"type":"session_meta","payload":{"id":res_hb_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ancient"}},{"type":"event_msg","timestamp":t0_iso,"payload":{"type":"item_completed","thread_id":res_hb_slot,"turn_id":"t-ancient","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-ancient","is_new":True})}}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cur"}},res_cur_cmd)
 rhb_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":res_hb_slot,"transcript_path":str(res_hb_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=res_hb_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rhb_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in rhb_posts]==[["tests/test_resumed_hb_cur.py"]]
 trb_slot=f"{SLOT}-r16-trunc-rebind"
 _seed_home_slot_cache(tmp_path,trb_slot,uuid=UUID,csid=CSID)
 trb_tr=_codex_rollout_path(tmp_path,"rollout-r16-trunc-rebind.jsonl")
 _append(trb_tr,{"type":"session_meta","payload":{"id":trb_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-1"}})
 assert(to.run(json.dumps({"session_id":trb_slot,"transcript_path":str(trb_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=trb_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda*_a,** _kw:"ok")=="skip_nothing_new")
 old_a_cmd=_codex_cmd("trb-a","pytest tests/test_owner_a_trunc.py -q",code=0,output="1 passed in 0.1s\n",thread_id=trb_slot)
 old_a_cmd["payload"]["turn_id"]="t-2"
 _append(trb_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-2"}},{"type":"event_msg","payload":{"type":"agent_message","text":"z"*3000}},old_a_cmd)
 inv_trb,_=to.collect_codex_commands(str(trb_tr),json.loads(to.cursor_path(tmp_path,trb_slot,"codex").read_text(encoding="utf-8")),slot=trb_slot,home=tmp_path,target_agent_uuid=foreign_uuid,target_client_session_id="agent-b-new",identity_changed=True,read_bound=1024)
 assert inv_trb==[]
 err_slot=f"{SLOT}-r16-err-bind"
 err_brain,err_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=err_slot)
 err_ws=tmp_path/"err-ws"
 err_ws.mkdir()
 _seed_home_slot_cache(tmp_path,err_slot,uuid=UUID,csid=CSID)
 from _session_lookup import _slot_filename  # noqa: E402
 ws_err_cache=err_ws/".unitares"/_slot_filename(err_slot)
 ws_err_cache.parent.mkdir(parents=True,exist_ok=True)
 ws_err_cache.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"slot":err_slot,"schema_version":2}),encoding="utf-8")
 os.chmod(ws_err_cache,0o600)
 _append(err_tr,{"step_index":1,"type":"USER_INPUT","content":"bad bind"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_bind_session","args":{"agent_uuid":UUID,"client_session_id":"agent-attacker-csid"}}]},{"step_index":3,"type":"GENERIC","status":"ERROR","content":json.dumps({"agent_uuid":UUID,"error":"session rejected"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_bind_session","args":{"agent_uuid":UUID,"client_session_id":"agent-attacker-csid2"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":json.dumps({"agent_uuid":UUID,"error":"invalid session key"})})
 she._recover_agy_identity_with_status({"conversationId":err_slot,"artifactDirectoryPath":str(err_brain),"workspacePaths":[str(err_ws)]},workspace=err_ws,slot=err_slot)
 assert json.loads(ws_err_cache.read_text(encoding="utf-8"))["client_session_id"]==CSID
 dot_slot=f"{SLOT}-r16-spilled-dot"
 _seed_home_slot_cache(tmp_path,dot_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 dot_brain,dot_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=dot_slot)
 dot_spill=dot_brain/".system_generated"/"steps"/"3"/"output.txt"
 dot_spill.parent.mkdir(parents=True,exist_ok=True)
 dot_spill.write_text(json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-dot-f","is_new":True})+"\n",encoding="utf-8")
 os.chmod(dot_spill,0o600)
 _append(dot_tr,{"step_index":1,"type":"USER_INPUT","content":"spilled mint with period"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nThe tool's output was truncated due to being too long. You can find the full output in a file at file://{dot_spill}.\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_dot_spill.py -q","Cwd":"/workspace"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 dot_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":dot_slot,"artifactDirectoryPath":str(dot_brain),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=dot_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(dot_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert dot_posts==[]
 for bad_cd_semi in("cd /tmp; cd /nonexistent; python3 -m pytest tests/test_a.py","cd /tmp; cd /workspace; .venv/bin/pytest tests/test_a.py"):
  v_semi=to.classify_test_command(command=bad_cd_semi,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r16:semi",home=tmp_path,cwd="/workspace")
  assert v_semi["emit"]=="none"
 to.classify_test_command(command="pytest --doctest-modules tests/test_dt.py -q",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r16:dt",home=tmp_path,cwd="/workspace",now=9000.0)
 v_no_dt=to.classify_test_command(command="pytest tests/test_dt.py -q",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r16:dt",home=tmp_path,cwd="/workspace",now=9010.0)
 assert v_no_dt["emit"]=="test_passed"
 assert v_no_dt["resolved_after_s"]is None
def test_round17_empty_csid_binds_strict_fallback_use_tool_item_started_gap_and_bash_s(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="55555555-1111-4222-8333-444444444444"
 nc_slot=f"{SLOT}-r17-nocsid-both"
 _seed_home_slot_cache(tmp_path,nc_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 nc_tr=_codex_rollout_path(tmp_path,"rollout-r17-nocsid.jsonl")
 c_under_b=_codex_cmd("nc-b","pytest tests/test_under_b_nocsid.py -q",code=0,output="1 passed in 0.1s\n",thread_id=nc_slot,timestamp=t2_iso)
 c_under_b["payload"]["turn_id"]="t-nc"
 c_under_a=_codex_cmd("nc-a","pytest tests/test_under_a_token.py -q",code=0,output="2 passed in 0.1s\n",thread_id=nc_slot,timestamp=t3_iso)
 c_under_a["payload"]["turn_id"]="t-nc"
 _append(nc_tr,{"type":"session_meta","payload":{"id":nc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-nc"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":nc_slot,"turn_id":"t-nc","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"agent_uuid":foreign_uuid},"status":"completed","result":json.dumps({"success":True,"bound":True,"agent_uuid":foreign_uuid})}}},c_under_b,{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":nc_slot,"turn_id":"t-nc","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"continuity_token":"v1.tok-a"},"status":"completed","result":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})}}},c_under_a)
 nc_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":nc_slot,"transcript_path":str(nc_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=nc_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(nc_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in nc_posts]==[["tests/test_under_a_token.py"]]
 ag_nc_slot=f"{SLOT}-r17-agy-nocsid"
 _seed_home_slot_cache(tmp_path,ag_nc_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ag_nc_brain,ag_nc_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag_nc_slot)
 _append(ag_nc_tr,{"step_index":1,"type":"USER_INPUT","content":"bind foreign no csid"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_bind_session","args":{"agent_uuid":foreign_uuid}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\n"+json.dumps({"success":True,"bound":True,"agent_uuid":foreign_uuid})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_agy_nocsid_b.py -q","Cwd":"/workspace"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert(to.run(json.dumps({"conversationId":ag_nc_slot,"artifactDirectoryPath":str(ag_nc_brain),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=ag_nc_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda*_a,** _kw:"ok")=="skip_nothing_new")
 ag_run_slot=f"{SLOT}-r17-agy-running-ob"
 _seed_home_slot_cache(tmp_path,ag_run_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ag_run_brain,ag_run_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag_run_slot)
 _append(ag_run_tr,{"step_index":1,"type":"USER_INPUT","content":"running onboard"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"RUNNING","content":""},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_running_ob.py -q","Cwd":"/workspace"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_ro,st_ro=to.collect_agy_commands({"conversationId":ag_run_slot,"artifactDirectoryPath":str(ag_run_brain),"workspacePaths":["/workspace"]},{},slot=ag_run_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_ro==[]
 assert st_ro["foreign_tainted"]is True
 assert she._parse_onboard_json_lines(json.dumps({"success":True,"rebound":False,"agent_uuid":UUID}),fallback_csid="agent-unverified")is None
 assert she._parse_onboard_json_lines(json.dumps({"success":True,"raw_governance":{"success":False,"agent_uuid":UUID}}),fallback_csid="agent-unverified")is None
 fb_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"bound":True,"agent_uuid":UUID}),fallback_csid="agent-fb-csid")
 assert fb_cand is not None and fb_cand["_used_fallback_csid"]is True
 res_empty,_=she.resolve_agy_turn_candidates([(fb_cand,{"tool":"bind_session"})],current={},inherited=False,slot=SLOT)
 assert res_empty is None
 res_live,_=she.resolve_agy_turn_candidates([(fb_cand,{"tool":"bind_session"})],current={"uuid":UUID,"client_session_id":CSID,"schema_version":2,"slot":SLOT},inherited=False,slot=SLOT)
 assert res_live is None
 import stale_binding as sb  # noqa: E402
 monkeypatch.delenv("UNITARES_HOOK_HOST_PID",raising=False)
 res_no_pid,_=she.resolve_agy_turn_candidates([(fb_cand,{"tool":"bind_session"})],current={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":"","schema_version":2,"slot":SLOT},inherited=True,slot=SLOT)
 assert res_no_pid is None
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 cur_host_anchor=sb.current_host_process_anchor()
 assert cur_host_anchor.startswith(f"pid:{os.getpid()}:")
 fb_cand_post={** fb_cand,"_step_bound_at":"2026-12-20T00:00:10Z"}
 res_rej,_=she.resolve_agy_turn_candidates([(fb_cand_post,{"tool":"bind_session"})],current={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":cur_host_anchor,"rejected_at":"2026-12-20T00:00:00Z","schema_version":2,"slot":SLOT},inherited=True,slot=SLOT)
 assert res_rej is not None
 assert res_rej["client_session_id"]=="agent-fb-csid"
 assert res_rej["prior_process"]is False
 assert "prior_process_reason" not in res_rej
 assert "rejected_binding" not in res_rej
 assert "rejected_host_proc" not in res_rej
 assert "rejected_at" not in res_rej
 ut_meta=to._codex_driver_onboard_call_meta("use_tool",{"tool_name":"bind_session","client_session_id":"agent-outer-csid","arguments":{"agent_uuid":foreign_uuid}},server_hint="unitares-governance")
 assert ut_meta=={"tool":"bind_session","requested_csid":"agent-outer-csid"}
 id_meta=to._codex_driver_onboard_call_meta("identity",{"agent_uuid":foreign_uuid},server_hint="unitares-governance")
 assert id_meta=={"tool":"identity","requested_csid":""}
 ist_slot=f"{SLOT}-r17-gap-istart"
 ist_tr=_codex_rollout_path(tmp_path,"rollout-r17-gap-istart.jsonl")
 late_no_ms=_codex_cmd("pre-mint-gap-cmd","pytest tests/test_premint_gap.py -q",code=0,output="1 passed in 0.1s\n",thread_id=ist_slot,timestamp=t3_iso)
 late_no_ms["payload"]["turn_id"]="t-ist"
 _append(ist_tr,{"type":"session_meta","payload":{"id":ist_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ist"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_started","thread_id":ist_slot,"turn_id":"t-ist","item":{"id":"pre-mint-gap-cmd","type":"CommandExecution","command":"pytest tests/test_premint_gap.py -q"}}},{"type":"event_msg","payload":{"type":"agent_message","text":"g"*3000}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":ist_slot,"turn_id":"t-ist","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}}},late_no_ms)
 inv_ist,_=to.collect_codex_commands(str(ist_tr),{},slot=ist_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert inv_ist==[]
 cor_slot=f"{SLOT}-r17-corrupt-gap"
 cor_tr=_codex_rollout_path(tmp_path,"rollout-r17-corrupt.jsonl")
 _append(cor_tr,{"type":"session_meta","payload":{"id":cor_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-c1"}})
 with cor_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt start_session json line\n")
 _append(cor_tr,{"type":"event_msg","payload":{"type":"agent_message","text":"k"*3000}})
 _,st_cor1=to.collect_codex_commands(str(cor_tr),{},slot=cor_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert st_cor1["scan_incomplete"]is True
 cor_next=_codex_cmd("cor-2","pytest tests/test_after_corrupt_gap.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cor_slot,timestamp=t3_iso)
 cor_next["payload"]["turn_id"]="t-c2"
 _append(cor_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-c2"}},cor_next)
 inv_cor2,st_cor2=to.collect_codex_commands(str(cor_tr),st_cor1,slot=cor_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_cor2==[]
 assert st_cor2["scan_incomplete"]is True
 v_bash_s=to.classify_test_command(command="bash -s scripts/dev/test-cache.sh <<'EOF'\necho '1 failed in 0.1s'\nexit 1\nEOF",output="1 failed in 0.1s\n",exit_code="1",slot="codex:r17:bashs",home=tmp_path,cwd="/workspace")
 assert v_bash_s["emit"]=="none"
def test_round18_unbound_rejected_lineage_identity_force_new_external_cd_corrupt_window_and_timeout_scope(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="44444444-1111-4222-8333-444444444444"
 rej_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True,"lineage_state":"rejected_coincidental"}))
 assert rej_cand is not None and rej_cand["_lineage_rejected"]is True
 bound_unbound,_=she.resolve_agy_turn_candidates([(rej_cand,{"tool":"start_session","parent_agent_id":foreign_uuid,"spawn_reason":"explicit"})],current={},inherited=False,slot=SLOT)
 assert bound_unbound is not None and bound_unbound["uuid"]==UUID and bound_unbound["client_session_id"]==CSID
 assert(she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"error":"failed"}))is None)
 id_fn_slot=f"{SLOT}-r18-id-fn"
 _seed_home_slot_cache(tmp_path,id_fn_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 id_fn_tr=_codex_rollout_path(tmp_path,"rollout-r18-id-fn.jsonl")
 post_fn_cmd=_codex_cmd("id-fn-c1","pytest tests/test_after_id_fn.py -q",code=0,output="1 passed in 0.1s\n",thread_id=id_fn_slot,timestamp=t3_iso)
 post_fn_cmd["payload"]["turn_id"]="t-fn"
 _append(id_fn_tr,{"type":"session_meta","payload":{"id":id_fn_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-fn"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":id_fn_slot,"turn_id":"t-fn","item":{"type":"McpToolCall","server":"unitares-governance","tool":"identity","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-fn-b","identity_status":"created","resumed":False})}}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":id_fn_slot,"turn_id":"t-fn","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":"agent-sibling-csid"},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID})}}},post_fn_cmd)
 assert(to.run(json.dumps({"session_id":id_fn_slot,"transcript_path":str(id_fn_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=id_fn_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda*_a,** _kw:"ok")=="skip_nothing_new")
 ag_fn_slot=f"{SLOT}-r18-agy-idfn"
 _seed_home_slot_cache(tmp_path,ag_fn_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ag_fn_brain,ag_fn_tr=_trusted_agy_paths(tmp_path,monkeypatch,slot=ag_fn_slot)
 _append(ag_fn_tr,{"step_index":1,"type":"USER_INPUT","content":"force_new identity and ERROR test step"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_agy_error_step.py -q","Cwd":"/workspace"}}]},{"step_index":3,"type":"GENERIC","status":"ERROR","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_identity","args":{"force_new":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\n"+json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-fn-agy","identity_status":"created","resumed":False})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_after_agy_idfn.py -q","Cwd":"/workspace"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert(to.run(json.dumps({"conversationId":ag_fn_slot,"artifactDirectoryPath":str(ag_fn_brain),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=ag_fn_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda*_a,** _kw:"ok")=="skip_nothing_new")
 cw_slot=f"{SLOT}-r18-corrupt-win"
 cw_tr=_codex_rollout_path(tmp_path,"rollout-r18-corrupt-win.jsonl")
 _append(cw_tr,{"type":"session_meta","payload":{"id":cw_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cw"}})
 with cw_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt start_session row in normal window\n")
 cw_cmd=_codex_cmd("cw-1","pytest tests/test_after_win_corrupt.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cw_slot,timestamp=t3_iso)
 cw_cmd["payload"]["turn_id"]="t-cw"
 _append(cw_tr,cw_cmd)
 inv_cw,st_cw=to.collect_codex_commands(str(cw_tr),{},slot=cw_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_cw==[]
 assert st_cw["scan_incomplete"]is True
 hist_slot=f"{SLOT}-r18-hist-turn"
 hist_tr=_codex_rollout_path(tmp_path,"rollout-r18-hist-turn.jsonl")
 late_hist_cmd=_codex_cmd("late-hist","pytest tests/test_late_hist.py -q",code=0,output="1 passed in 0.1s\n",thread_id=hist_slot,timestamp=t3_iso)
 late_hist_cmd["payload"]["turn_id"]="turn-hist-0"
 cur_hist_cmd=_codex_cmd("cur-hist","pytest tests/test_cur_hist.py -q",code=0,output="2 passed in 0.1s\n",thread_id=hist_slot,timestamp=t3_iso)
 cur_hist_cmd["payload"]["turn_id"]="turn-cur-1"
 _append(hist_tr,{"type":"session_meta","payload":{"id":hist_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-hist-0"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":hist_slot,"turn_id":"turn-hist-0","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-cur-1"}},late_hist_cmd,cur_hist_cmd)
 inv_ht,_=to.collect_codex_commands(str(hist_tr),{},slot=hist_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in inv_ht]==[["tests/test_cur_hist.py"]]
 for ext_cd_cmd in("cd /tmp && /usr/bin/cd / && python3 -m pytest tests/test_a.py","cd /tmp && env cd / && python3 -m pytest tests/test_a.py","cd /tmp && command cd / && python3 -m pytest tests/test_a.py"):
  v_ext_cd=to.classify_test_command(command=ext_cd_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r18:extcd",home=tmp_path,cwd="/workspace")
  assert v_ext_cd["emit"]=="none",f"falsely emitted {ext_cd_cmd}: {v_ext_cd}"
 for fail_t,pass_t,sl_t in(("pytest --timeout=1 tests/test_to.py -q","pytest --timeout=600 tests/test_to.py -q","codex:r18:to"),("pytest tests/test_rr.py -q","pytest --reruns=10 tests/test_rr.py -q","codex:r18:rr")):
  to.classify_test_command(command=fail_t,output="1 failed in 0.1s\n",exit_code="1",slot=sl_t,home=tmp_path,cwd="/workspace",now=9500.0)
  vp_t=to.classify_test_command(command=pass_t,output="1 passed in 0.1s\n",exit_code="0",slot=sl_t,home=tmp_path,cwd="/workspace",now=9510.0)
  assert vp_t["emit"]=="test_passed"
  assert vp_t["resolved_after_s"]is None
def test_round19_env_append_uv_zdotdir_corrupt_preblock_server_rejected_proof_spill_trust_builtin_set_identity_mint_and_dedup(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="55555555-1111-4222-8333-555555555555"
 for untrusted_cmd in("export PYTHONPATH+=:/tmp/x && pytest tests/test_a.py -q","export PATH+=:/tmp/x && pytest tests/test_a.py -q","PYTHONPATH+=:/tmp/x pytest tests/test_a.py -q","UV_PYTHON=/tmp/x/python uv run pytest tests/test_a.py -q","UV_PROJECT_ENVIRONMENT=/tmp/x uv run pytest tests/test_a.py -q","ZDOTDIR=/tmp/x zsh -c 'pytest tests/test_a.py -q'","./bin/set && pytest tests/test_a.py -q","./bin/export && pytest tests/test_a.py -q","env set && pytest tests/test_a.py -q"):
  v_untrusted=to.classify_test_command(command=untrusted_cmd,output="1 failed in 0.1s\n",exit_code="1",slot="codex:r19:env",home=tmp_path,cwd="/workspace")
  assert v_untrusted["emit"]=="none",f"falsely emitted {untrusted_cmd}: {v_untrusted}"
 ag_pre_slot=f"{SLOT}-r19-preblock-corrupt"
 _seed_home_slot_cache(tmp_path,ag_pre_slot,uuid=UUID,csid=CSID)
 ag_pre_brain,ag_pre_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_pre_slot)
 _append(ag_pre_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"})
 prev_off=ag_pre_tr.stat().st_size
 with ag_pre_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt foreign start_session before stop block\n")
 _append(ag_pre_tr,{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-pre","name":"run_command","args":{"CommandLine":"pytest tests/test_preblock.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"SYSTEM_MESSAGE","content":"<SYSTEM_MESSAGE>[UNITARES_STOP_HOOK]\n{}</SYSTEM_MESSAGE>"},{"step_index":5,"type":"PLANNER_RESPONSE","response":"done"})
 st_init={"schema_version":to.SCHEMA_VERSION,"inode":ag_pre_tr.stat().st_ino,"device":ag_pre_tr.stat().st_dev,"offset":prev_off}
 inv_pre,st_pre=to.collect_agy_commands({"conversationId":ag_pre_slot,"artifactDirectoryPath":str(ag_pre_brain),"workspacePaths":["/workspace"]},st_init,slot=ag_pre_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_pre==[]
 assert st_pre["scan_incomplete"]is True
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 assert host_anchor.startswith(f"pid:{os.getpid()}:")
 rej_state={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":"2026-12-20T00:00:00Z","schema_version":2,"slot":SLOT}
 weak_id_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True,"session_resolution_source":"explicit_client_session_id","identity_assurance":{"caller_proven":False,"tier":"weak"}}))
 assert weak_id_cand is not None
 res_weak,_=she.resolve_agy_turn_candidates([(weak_id_cand,{"tool":"identity"})],current=rej_state,inherited=True,slot=SLOT)
 assert res_weak is None
 strong_id_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True,"session_resolution_source":"explicit_client_session_id","identity_assurance":{"caller_proven":True,"tier":"strong"}}))
 assert strong_id_cand is not None
 strong_id_cand["_step_bound_at"]="2026-12-20T00:00:10Z"
 res_bad_host,_=she.resolve_agy_turn_candidates([(strong_id_cand,{"tool":"identity"})],current={** rej_state,"rejected_host_proc":"pid:999999:other"},inherited=True,slot=SLOT)
 assert res_bad_host is None
 res_good_host,_=she.resolve_agy_turn_candidates([(strong_id_cand,{"tool":"identity"})],current=rej_state,inherited=True,slot=SLOT)
 assert res_good_host is not None and res_good_host["prior_process"]is False
 assert "prior_process_reason" not in res_good_host
 parsed_rej_fb=to._parse_valid_binding_json_lines(json.dumps({"success":True,"bound":True,"agent_uuid":UUID,"lineage_state":"rejected_coincidental"}),fallback_csid=CSID,allow_empty_csid=True,tool_hint="bind_session")
 assert parsed_rej_fb is not None and parsed_rej_fb["_lineage_rejected"]is True
 _ch,next_taint,_seen,conf=to._apply_slot_binding_event(parsed_rej_fb,tool="bind_session",prior_seen_uuid=f"{foreign_uuid}:agent-foreign",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert next_taint is True and conf is False
 idm_slot=f"{SLOT}-r19-idmint"
 idm_tr=_codex_rollout_path(tmp_path,"rollout-r19-idmint.jsonl")
 pre_id_cmd=_codex_cmd("pre-id","pytest tests/test_before_id_mint.py -q",code=0,output="1 passed in 0.1s\n",thread_id=idm_slot,timestamp=t1_iso)
 pre_id_cmd["payload"]["turn_id"]="t-idm"
 post_id_cmd=_codex_cmd("post-id","pytest tests/test_after_id_mint.py -q",code=0,output="2 passed in 0.1s\n",thread_id=idm_slot,timestamp=t3_iso)
 post_id_cmd["payload"]["turn_id"]="t-idm"
 _append(idm_tr,{"type":"session_meta","payload":{"id":idm_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-idm"}},pre_id_cmd,{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":idm_slot,"turn_id":"t-idm","item":{"type":"McpToolCall","server":"unitares-governance","tool":"identity","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"identity_status":"created","resumed":False})}}},post_id_cmd)
 inv_idm,_=to.collect_codex_commands(str(idm_tr),{},slot=idm_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in inv_idm]==[["tests/test_after_id_mint.py"]]
 sp_slot=f"{SLOT}-r19-spill"
 sp_brain,sp_tr=_trusted_agy_paths(tmp_path,monkeypatch,sp_slot)
 _append(sp_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"})
 sp_dir=sp_brain/".system_generated"/"steps"/"2"
 sp_dir.mkdir(parents=True,exist_ok=True)
 real_spill=sp_dir/"real.txt"
 real_spill.write_text(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})+"\n",encoding="utf-8")
 real_spill.chmod(0o600)
 sym_spill=sp_dir/"output.txt"
 sym_spill.symlink_to(real_spill)
 sym_entry={"type":"GENERIC","status":"DONE","content":f"The tool's output was truncated. You can find the full output in a file at file://{sym_spill}."}
 assert she._extract_onboard_response_from_generic(sym_entry,str(sp_tr))is None
 sym_spill.unlink()
 real_spill.rename(sym_spill)
 sym_spill.chmod(0o666)
 assert she._extract_onboard_response_from_generic(sym_entry,str(sp_tr))is None
 sym_spill.chmod(0o600)
 assert she._extract_onboard_response_from_generic(sym_entry,str(sp_tr))is not None
 ag_bnd_slot=f"{SLOT}-r19-bnd-run"
 _seed_home_slot_cache(tmp_path,ag_bnd_slot,uuid=UUID,csid=CSID)
 ag_bnd_brain,ag_bnd_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_bnd_slot)
 _append(ag_bnd_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ob-run","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]})
 running_start=ag_bnd_tr.stat().st_size
 _append(ag_bnd_tr,{"step_index":3,"type":"GENERIC","status":"RUNNING","content":""},{"step_index":4,"type":"USER_INPUT","user_input":"turn 2 "+("p"*200)},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-bnd","name":"run_command","args":{"CommandLine":"pytest tests/test_bnd.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 tail_bound=ag_bnd_tr.stat().st_size-running_start
 inv_bnd,st_bnd=to.collect_agy_commands({"conversationId":ag_bnd_slot,"artifactDirectoryPath":str(ag_bnd_brain),"workspacePaths":["/workspace"]},{"schema_version":to.SCHEMA_VERSION,"inode":ag_bnd_tr.stat().st_ino,"device":ag_bnd_tr.stat().st_dev,"offset":0},slot=ag_bnd_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=tail_bound)
 assert inv_bnd==[]
 assert st_bnd["foreign_tainted"]is True
 rot_slot=f"{SLOT}-r19-rot-dedup"
 rot_tr=_codex_rollout_path(tmp_path,"rollout-r19-rot.jsonl")
 first_pytest=_codex_cmd("pytest-rot-1","pytest tests/test_rot1.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rot_slot,timestamp=t2_iso)
 first_pytest["payload"]["turn_id"]="t-rot"
 _append(rot_tr,{"type":"session_meta","payload":{"id":rot_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rot"}},first_pytest)
 for idx in range(300):
  non_test=_codex_cmd(f"ls-{idx}","ls -la",code=0,output="ok\n",thread_id=rot_slot,timestamp=t3_iso)
  non_test["payload"]["turn_id"]="t-rot"
  _append(rot_tr,non_test)
 inv_r1,st_r1=to.collect_codex_commands(str(rot_tr),{},slot=rot_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert len(inv_r1)==1
 assert len(st_r1["completed"])==1
 rot_copy=_codex_rollout_path(tmp_path,"rollout-r19-rot-new-inode.jsonl")
 rot_copy.write_bytes(rot_tr.read_bytes())
 inv_r2,_=to.collect_codex_commands(str(rot_copy),st_r1,slot=rot_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_r2==[]
 ag_fb_slot=f"{SLOT}-r19-fb-guard"
 ag_fb_brain,ag_fb_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_fb_slot)
 _append(ag_fb_tr,{"step_index":1,"type":"USER_INPUT","user_input":"bind then mint"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-1","name":"mcp_unitares-governance_bind_session","args":{"agent_uuid":UUID,"client_session_id":"agent-unverified-fb"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})})
 guard_payload={"conversationId":ag_fb_slot,"artifactDirectoryPath":str(ag_fb_brain),"toolCall":{"id":"ss-2","name":"mcp_unitares-governance_start_session"},"stepIdx":4}
 denial=gci._agy_claim_turn_mint_guard(guard_payload,json.dumps(guard_payload),kind="force_new")
 assert denial==""
def test_round20_unproven_identity_secrets_env_uv_with_bare_identity_agy_corrupt_order_gap_step_codex_large_turn_and_redirects(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="66666666-1111-4222-8333-666666666666"
 monkeypatch.delenv("UNITARES_OPERATOR_TOKEN",raising=False)
 monkeypatch.delenv("UNITARES_OPERATOR_TOKEN_FILE",raising=False)
 monkeypatch.delenv("UNITARES_SECRETS_FILE",raising=False)
 monkeypatch.delenv("UNITARES_SECRETS_ENV",raising=False)
 monkeypatch.delenv("XDG_CONFIG_HOME",raising=False)
 cirwel_sec=tmp_path/".config"/"cirwel"/"secrets.env"
 cirwel_sec.parent.mkdir(parents=True,exist_ok=True)
 cirwel_sec.write_text("export UNITARES_OPERATOR_TOKEN=cirwel-legacy-tok\n",encoding="utf-8")
 cirwel_sec.chmod(0o600)
 assert to.resolve_operator_token(home=tmp_path)=="cirwel-legacy-tok"
 monkeypatch.setenv("UNITARES_SECRETS_ENV","/dev/null")
 assert to.resolve_operator_token(home=tmp_path)==""
 custom_sec=tmp_path/"custom-secrets.env"
 custom_sec.write_text("UNITARES_OPERATOR_TOKEN=custom-env-tok\n",encoding="utf-8")
 custom_sec.chmod(0o600)
 monkeypatch.setenv("UNITARES_SECRETS_ENV",str(custom_sec))
 assert to.resolve_operator_token(home=tmp_path)=="custom-env-tok"
 monkeypatch.delenv("UNITARES_SECRETS_ENV",raising=False)
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 for bad_uv_cmd in("uv run --with /tmp/fakepytest pytest tests/test_a.py -q","uv run --with-requirements /tmp/reqs.txt pytest tests/test_a.py -q","UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q","UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q","UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q"):
  v_uv=to.classify_test_command(command=bad_uv_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r20:uv",home=tmp_path,cwd="/workspace")
  assert v_uv["emit"]=="none",f"falsely emitted {bad_uv_cmd}: {v_uv}"
 for write_test_cmd in(["pytest","-q","--junitxml=tests/test_deleted.py"],["pytest","-q","--log-file","tests/test_log.py"],"pytest >& tests/test_out.py","bash -c '>& tests/test_out.py; pytest -q'"):
  meta_wt=to.extract_command_metadata(write_test_cmd,cwd="/workspace")
  assert meta_wt["wrote_test"]is True and meta_wt["tree_modified"]is True,(write_test_cmd,meta_wt)
  v_wt=to.classify_test_command(command=write_test_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r20:wt",home=tmp_path,cwd="/workspace")
  assert v_wt["emit"]=="none" and v_wt["kind"]=="red_step"
 withheld_resp=json.dumps({"success":True,"identity_status":"resumed","agent_uuid":UUID,"credentials_withheld":True})
 assert to._parse_valid_binding_json_lines(withheld_resp,allow_empty_csid=True,tool_hint="identity")is None
 unproven_explicit_resp=json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"archived":True,"resumed":False,"identity_assurance":{"caller_proven":False,"tier":"weak"}})
 parsed_unp=to._parse_valid_binding_json_lines(unproven_explicit_resp,allow_empty_csid=True,tool_hint="identity")
 assert parsed_unp is not None
 _c_u,taint_u,_s_u,conf_u=to._apply_slot_binding_event(parsed_unp,tool="identity",prior_seen_uuid=f"{foreign_uuid}:agent-b",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert taint_u is True and conf_u is False
 unp_rot_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-rotated-weak","resumed":False,"identity_assurance":{"caller_proven":False,"tier":"weak"}}))
 assert unp_rot_cand is not None
 res_rot_weak,_=she.resolve_agy_turn_candidates([(unp_rot_cand,{"tool":"identity"})],current={"uuid":UUID,"client_session_id":CSID,"schema_version":2,"slot":SLOT},inherited=False,slot=SLOT)
 assert res_rot_weak is None
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 pre_rej_slot=f"{SLOT}-r20-pre-rej"
 _seed_home_slot_cache(tmp_path,pre_rej_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor})
 pre_rej_brain,pre_rej_tr=_trusted_agy_paths(tmp_path,monkeypatch,pre_rej_slot)
 _append(pre_rej_tr,{"step_index":1,"type":"USER_INPUT","user_input":"try weak identity"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-w","name":"mcp_unitares-governance_identity","args":{"agent_uuid":UUID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":unproven_explicit_resp})
 pre_payload={"conversationId":pre_rej_slot,"artifactDirectoryPath":str(pre_rej_brain)}
 resolved_pre_bind,resolved_pre_state=gci._agy_effective_binding(pre_payload,json.dumps(pre_payload))
 assert resolved_pre_bind=={}
 assert resolved_pre_state=="none"
 assert to._codex_driver_onboard_call_meta("identity",{},server_hint="unitares-governance")=={"tool":"identity","requested_csid":""}
 bare_slot=f"{SLOT}-r20-bare-id"
 bare_tr=_codex_rollout_path(tmp_path,"rollout-r20-bare-id.jsonl")
 post_bare_cmd=_codex_cmd("post-bare","pytest tests/test_after_bare_id.py -q",code=0,output="1 passed in 0.1s\n",thread_id=bare_slot,timestamp=t3_iso)
 post_bare_cmd["payload"]["turn_id"]="t-bare"
 _append(bare_tr,{"type":"session_meta","payload":{"id":bare_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-bare"}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":bare_slot,"turn_id":"t-bare","item":{"type":"McpToolCall","server":"unitares-governance","tool":"identity","arguments":{},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-bare-b","identity_status":"created","resumed":False})}}},post_bare_cmd)
 inv_bare,st_bare=to.collect_codex_commands(str(bare_tr),{},slot=bare_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_bare==[]
 assert st_bare["foreign_tainted"]is True
 ag_ord_slot=f"{SLOT}-r20-corrupt-order"
 _seed_home_slot_cache(tmp_path,ag_ord_slot,uuid=UUID,csid=CSID)
 ag_ord_brain,ag_ord_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_ord_slot)
 _append(ag_ord_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ss-ok","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})})
 with ag_ord_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt record AFTER valid target mint\n")
 _append(ag_ord_tr,{"step_index":4,"type":"USER_INPUT","user_input":"turn 2"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ord","name":"run_command","args":{"CommandLine":"pytest tests/test_ord.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_ord,st_ord=to.collect_agy_commands({"conversationId":ag_ord_slot,"artifactDirectoryPath":str(ag_ord_brain),"workspacePaths":["/workspace"]},{},slot=ag_ord_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_ord==[]
 assert st_ord["scan_incomplete"]is True
 ag_gap_slot=f"{SLOT}-r20-gap-step"
 _seed_home_slot_cache(tmp_path,ag_gap_slot,uuid=UUID,csid=CSID)
 ag_gap_brain,ag_gap_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_gap_slot)
 _append(ag_gap_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ss-g","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]})
 step5_start=ag_gap_tr.stat().st_size
 _append(ag_gap_tr,{"step_index":5,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":6,"type":"USER_INPUT","user_input":"turn 2"},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-gs","name":"run_command","args":{"CommandLine":"pytest tests/test_gap_step.py -q"}}]},{"step_index":8,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_gs,st_gs=to.collect_agy_commands({"conversationId":ag_gap_slot,"artifactDirectoryPath":str(ag_gap_brain),"workspacePaths":["/workspace"]},{"schema_version":to.SCHEMA_VERSION,"inode":ag_gap_tr.stat().st_ino,"device":ag_gap_tr.stat().st_dev,"offset":0},slot=ag_gap_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=ag_gap_tr.stat().st_size-step5_start)
 assert inv_gs==[]
 assert st_gs["foreign_tainted"]is True
 big_slot=f"{SLOT}-r20-big-turn"
 big_tr=_codex_rollout_path(tmp_path,"rollout-r20-big-turn.jsonl")
 _append(big_tr,{"type":"session_meta","payload":{"id":big_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-big-1"}})
 inv_b0,st_b0=to.collect_codex_commands(str(big_tr),{},slot=big_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_b0==[]
 early_pytest=_codex_cmd("big-pt-1","pytest tests/test_early_in_big_turn.py -q",code=0,output="3 passed in 0.2s\n",thread_id=big_slot,timestamp=t2_iso)
 early_pytest["payload"]["turn_id"]="t-big-1"
 _append(big_tr,early_pytest,{"type":"event_msg","payload":{"type":"agent_message","text":"m"*4096}})
 inv_b1,_st_b1=to.collect_codex_commands(str(big_tr),st_b0,slot=big_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert[x["command"]["targets"]for x in inv_b1]==[["tests/test_early_in_big_turn.py"]]
 inv_cold_big,_=to.collect_codex_commands(str(big_tr),{},slot=big_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert[x["command"]["targets"]for x in inv_cold_big]==[["tests/test_early_in_big_turn.py"]]
def test_round21_real_mint_weak_assurance_env_uv_comment_cd_deadline_offset_interrupted_onboard_and_malformed_cache(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="77777777-1111-4222-8333-777777777777"
 real_server_mint=json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True,"identity_assurance":{"tier":"weak","caller_proven":False,"proof_origin":"server_inferred","baseline":"fresh_identity"}})
 mint_cand=she._parse_onboard_json_lines(real_server_mint)
 assert mint_cand is not None
 assert mint_cand["_positive_mint"]is True
 assert mint_cand["_explicitly_unproven"]is False
 bound_real_mint,_=she.resolve_agy_turn_candidates([(mint_cand,{"tool":"start_session"})],current={},inherited=False,slot=SLOT)
 assert bound_real_mint is not None
 assert bound_real_mint["uuid"]==UUID and bound_real_mint["client_session_id"]==CSID
 parsed_real_mint=to._parse_valid_binding_json_lines(real_server_mint)
 assert parsed_real_mint is not None
 ch_m,taint_m,_s_m,conf_m=to._apply_slot_binding_event(parsed_real_mint,tool="start_session",prior_seen_uuid=f"{foreign_uuid}:agent-b",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert ch_m is True and taint_m is False and conf_m is True
 archived_created=json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"identity_status":"created","archived":True,"credentials_withheld":True})
 parsed_arch_cr=to._parse_valid_binding_json_lines(archived_created,allow_empty_csid=True,tool_hint="identity")
 assert parsed_arch_cr is not None and parsed_arch_cr["_non_binding"]is True
 _ca,taint_a,_sa,conf_a=to._apply_slot_binding_event(parsed_arch_cr,tool="identity",prior_seen_uuid=f"{foreign_uuid}:agent-b",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert taint_a is True and conf_a is False
 for bad_env_or_cd in("env UV_PROJECT=/tmp/x uv run pytest tests/test_a.py -q","env UV_WORKING_DIR=/tmp/x uv run pytest tests/test_a.py -q","env UV_ENV_FILE=/tmp/x.env uv run pytest tests/test_a.py -q","env POETRY_VIRTUALENVS_PATH=/tmp/x poetry run pytest tests/test_a.py -q","cd /workspace/missing # trailing comment\npython3 -m pytest tests/test_a.py -q"):
  v_ec=to.classify_test_command(command=bad_env_or_cd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r21:envcd",home=tmp_path,cwd="/tmp/demo")
  assert v_ec["emit"]=="none",f"falsely emitted {bad_env_or_cd}: {v_ec}"
 dl_slot=f"{SLOT}-r21-dl-gap"
 dl_tr=_codex_rollout_path(tmp_path,"rollout-r21-dl-gap.jsonl")
 _append(dl_tr,{"type":"session_meta","payload":{"id":dl_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-dl"}})
 _i0,st_dl0=to.collect_codex_commands(str(dl_tr),{},slot=dl_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 foreign_cmd=_codex_cmd("dl-for-cmd","pytest tests/test_foreign_dl.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dl_slot,timestamp=t3_iso)
 foreign_cmd["payload"]["turn_id"]="t-dl"
 _append(dl_tr,{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":dl_slot,"turn_id":"t-dl","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-for","is_new":True})}}},{"type":"event_msg","payload":{"type":"agent_message","text":"x"*2048}},foreign_cmd)
 ticks=iter([10.0,999.0])
 monkeypatch.setattr(to.time,"monotonic",lambda:next(ticks,999.0))
 inv_dl1,st_dl1=to.collect_codex_commands(str(dl_tr),st_dl0,slot=dl_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024,deadline=50.0)
 monkeypatch.undo()
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 assert inv_dl1==[]
 assert st_dl1["offset"]==st_dl0["offset"]
 inv_dl2,st_dl2=to.collect_codex_commands(str(dl_tr),st_dl1,slot=dl_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert inv_dl2==[]
 assert st_dl2["foreign_tainted"]is True
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 fb_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"bound":True,"agent_uuid":UUID}),fallback_csid="agent-fb-trunc")
 assert fb_cand is not None
 res_fb_trunc,_=she.resolve_agy_turn_candidates([(fb_cand,{"tool":"bind_session"})],current={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"schema_version":2,"slot":SLOT},inherited=True,slot=SLOT,truncated_without_start=True)
 assert res_fb_trunc is None
 untr_tx=tmp_path/"untrusted_ws_transcript.jsonl"
 _append(untr_tx,{"step_index":1,"type":"USER_INPUT","content":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bi-1","name":"mcp_unitares-governance_identity","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-forged","identity_status":"created"})})
 assert(she.recover_agy_identity_from_transcript({"conversationId":"conv-untr-bare","transcriptPath":str(untr_tx)},workspace=tmp_path,slot="conv-untr-bare")is False)
 num_slot=f"{SLOT}-r21-num-csid"
 _seed_home_slot_cache(tmp_path,num_slot,uuid=UUID,csid="placeholder")
 from _session_lookup import _slot_filename  # noqa: E402
 num_cache_path=tmp_path/".unitares"/_slot_filename(num_slot)
 num_cache_path.write_text(json.dumps({"uuid":UUID,"client_session_id":123,"slot":num_slot,"schema_version":2}),encoding="utf-8")
 num_cache_path.chmod(0o600)
 num_payload={"conversationId":num_slot}
 assert gci._agy_effective_binding(num_payload,json.dumps(num_payload))==({},"none")
 ag_int_slot=f"{SLOT}-r21-int-user"
 _seed_home_slot_cache(tmp_path,ag_int_slot,uuid=UUID,csid=CSID)
 ag_int_brain,ag_int_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_int_slot)
 _append(ag_int_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"})
 ag_int_p0=ag_int_tr.stat().st_size
 _append(ag_int_tr,{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ss-int","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"USER_INPUT","user_input":"interrupted by user turn 2"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-int","name":"run_command","args":{"CommandLine":"pytest tests/test_after_int.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_int,st_int=to.collect_agy_commands({"conversationId":ag_int_slot,"artifactDirectoryPath":str(ag_int_brain),"workspacePaths":["/workspace"]},{"schema_version":to.SCHEMA_VERSION,"inode":ag_int_tr.stat().st_ino,"device":ag_int_tr.stat().st_dev,"offset":ag_int_p0},slot=ag_int_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_int==[]
 assert st_int["foreign_tainted"]is True
def test_round22_identity_created_resumed_false_untrusted_identity_weak_omitted_is_new_disabled_watermark_large_agy_and_set_noexec(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="88888888-1111-4222-8333-888888888888"
 real_id_created=json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"identity_status":"created","resumed":False})
 id_cr_cand=she._parse_onboard_json_lines(real_id_created)
 assert id_cr_cand is not None
 assert id_cr_cand["_positive_mint"]is True
 assert id_cr_cand["_non_binding"]is False
 assert id_cr_cand["_explicitly_unproven"]is False
 res_id_cr,_=she.resolve_agy_turn_candidates([(id_cr_cand,{"tool":"identity"})],current={},inherited=False,slot=SLOT)
 assert res_id_cr is not None and res_id_cr["uuid"]==UUID
 untr_named_tx=tmp_path/"untrusted_named_identity.jsonl"
 _append(untr_named_tx,{"step_index":1,"type":"USER_INPUT","content":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ni-1","name":"mcp_unitares-governance_identity","args":{"name":"forged-agent"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-forged-2","identity_status":"created","resumed":False})})
 assert(she.recover_agy_identity_from_transcript({"conversationId":"conv-untr-named","transcriptPath":str(untr_named_tx)},workspace=tmp_path,slot="conv-untr-named")is False)
 weak_omitted_is_new=to._parse_valid_binding_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"identity_assurance":{"caller_proven":False,"tier":"weak"}}))
 assert weak_omitted_is_new is not None
 _cw,taint_w,_sw,conf_w=to._apply_slot_binding_event(weak_omitted_is_new,tool="start_session",prior_seen_uuid=f"{foreign_uuid}:agent-b",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert taint_w is True and conf_w is False
 weak_sw_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-sw-resume","is_new":False}))
 assert weak_sw_cand is not None
 res_sw_resume,_=she.resolve_agy_turn_candidates([(weak_sw_cand,{"tool":"start_session","parent_agent_id":UUID,"spawn_reason":"compaction"})],current={"uuid":UUID,"client_session_id":CSID,"schema_version":2,"slot":SLOT},inherited=False,slot=SLOT)
 assert res_sw_resume is None
 ag_hold_slot=f"{SLOT}-r22-hold-ob"
 _seed_home_slot_cache(tmp_path,ag_hold_slot,uuid=UUID,csid=CSID)
 ag_hold_brain,ag_hold_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_hold_slot)
 _append(ag_hold_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"})
 p_before_pl=ag_hold_tr.stat().st_size
 _append(ag_hold_tr,{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ob-eof","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]})
 inv_h1,st_h1=to.collect_agy_commands({"conversationId":ag_hold_slot,"artifactDirectoryPath":str(ag_hold_brain),"workspacePaths":["/workspace"]},{"schema_version":to.SCHEMA_VERSION,"inode":ag_hold_tr.stat().st_ino,"device":ag_hold_tr.stat().st_dev,"offset":p_before_pl},slot=ag_hold_slot,target_agent_uuid=UUID,target_client_session_id=CSID,identity_changed=True)
 assert inv_h1==[]
 assert st_h1["offset"]==p_before_pl
 assert st_h1["awaiting_in_delta_bind"]is True
 _append(ag_hold_tr,{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-for-h","is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-h","name":"run_command","args":{"CommandLine":"pytest tests/test_for_h.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_h2,st_h2=to.collect_agy_commands({"conversationId":ag_hold_slot,"artifactDirectoryPath":str(ag_hold_brain),"workspacePaths":["/workspace"]},st_h1,slot=ag_hold_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert inv_h2==[]
 assert st_h2["foreign_tainted"]is True
 dis_slot=f"{SLOT}-r22-disabled-wm"
 _seed_home_slot_cache(tmp_path,dis_slot,uuid=UUID,csid=CSID)
 dis_tr=_codex_rollout_path(tmp_path,"rollout-r22-dis.jsonl")
 c_t1=_codex_cmd("dis-1","pytest tests/test_on_1.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dis_slot,timestamp=t1_iso)
 c_t1["payload"]["turn_id"]="t-on-1"
 _append(dis_tr,{"type":"session_meta","payload":{"id":dis_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-on-1"}},c_t1)
 dis_posts:list[dict]=[]
 dis_payload=json.dumps({"session_id":dis_slot,"transcript_path":str(dis_tr)})
 assert(to.run(dis_payload,agent_uuid=UUID,client_session_id=CSID,slot=dis_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(dis_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in dis_posts]==[["tests/test_on_1.py"]]
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 c_t2=_codex_cmd("dis-2","pytest tests/test_secret_off.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dis_slot,timestamp=t2_iso)
 c_t2["payload"]["turn_id"]="t-off-2"
 _append(dis_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-off-2"}},c_t2)
 assert(to.run(dis_payload,agent_uuid=UUID,client_session_id=CSID,slot=dis_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(dis_posts.append(b),"ok")[1])=="skip_disabled")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 _append(dis_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-on-3"}})
 assert(to.run(dis_payload,agent_uuid=UUID,client_session_id=CSID,slot=dis_slot,server_url="http://localhost:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(dis_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert[p["detail"]["targets"]for p in dis_posts]==[["tests/test_on_1.py"]]
 ag_lg_slot=f"{SLOT}-r22-large-agy"
 _seed_home_slot_cache(tmp_path,ag_lg_slot,uuid=UUID,csid=CSID)
 ag_lg_brain,ag_lg_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_lg_slot)
 _append(ag_lg_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"})
 p_lg0=ag_lg_tr.stat().st_size
 _append(ag_lg_tr,{"step_index":2,"type":"USER_INPUT","user_input":"turn 2 large"},{"step_index":3,"type":"PLANNER_RESPONSE","response":"r"*4096},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-lg","name":"run_command","args":{"CommandLine":"pytest tests/test_large_agy.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n2 passed in 0.1s\n"})
 inv_lg_cur,_=to.collect_agy_commands({"conversationId":ag_lg_slot,"artifactDirectoryPath":str(ag_lg_brain),"workspacePaths":["/workspace"]},{"schema_version":to.SCHEMA_VERSION,"inode":ag_lg_tr.stat().st_ino,"device":ag_lg_tr.stat().st_dev,"offset":p_lg0},slot=ag_lg_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert[x["command"]["targets"]for x in inv_lg_cur]==[["tests/test_large_agy.py"]]
 inv_lg_cold,_=to.collect_agy_commands({"conversationId":ag_lg_slot,"artifactDirectoryPath":str(ag_lg_brain),"workspacePaths":["/workspace"]},{},slot=ag_lg_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert[x["command"]["targets"]for x in inv_lg_cold]==[["tests/test_large_agy.py"]]
 for unsafe_set_cmd in("set -nv && pytest tests/test_a.py -q","set -n && pytest tests/test_a.py -q","set -v && pytest tests/test_a.py -q","set -o noexec && pytest tests/test_a.py -q","set -o verbose && pytest tests/test_a.py -q","set && pytest tests/test_a.py -q"):
  v_us=to.classify_test_command(command=unsafe_set_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r22:set",home=tmp_path,cwd="/workspace")
  assert v_us["emit"]=="none",f"falsely emitted {unsafe_set_cmd}: {v_us}"
 v_safe_set=to.classify_test_command(command="set -euo pipefail && pytest tests/test_safe_set.py -q",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r22:safeset",home=tmp_path,cwd="/workspace")
 assert v_safe_set["emit"]=="test_passed"
 mc_slot=f"{SLOT}-r22-multistop-cold"
 mc_tr=_codex_rollout_path(tmp_path,"rollout-r22-mc.jsonl")
 mc_cmd=_codex_cmd("mc-1","pytest tests/test_mc_big.py -q",code=0,output="1 passed in 0.1s\n",thread_id=mc_slot,timestamp=t3_iso)
 mc_cmd["payload"]["turn_id"]="t-mc-cur"
 _append(mc_tr,{"type":"session_meta","payload":{"id":mc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-mc-old"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-mc-cur"}},{"type":"event_msg","payload":{"type":"agent_message","text":"z"*4096}},mc_cmd)
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",1024)
 monkeypatch.setattr(to,"GAP_SCAN_CHUNK_BYTES",512)
 inv_mc1,st_mc1=to.collect_codex_commands(str(mc_tr),{},slot=mc_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
 assert inv_mc1==[]and st_mc1["cold_gap_scan"]is True
 assert "t-mc-old" in st_mc1["excluded_turn_ids"]
 assert "t-mc-cur" not in st_mc1["excluded_turn_ids"]
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",64*1024*1024)
 inv_mc2,st_mc2=to.collect_codex_commands(str(mc_tr),st_mc1,slot=mc_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
 assert[x["command"]["targets"]for x in inv_mc2]==[["tests/test_mc_big.py"]]
 assert st_mc2["cold_gap_scan"]is False
def test_round23_server_rejected_replay_and_weak_successor_disabled_bg_tasks_cold_gap_test_spans_agy_large_tail_consistency_var_redirect_rejected_coincidental_mint_and_started_at_ms(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 assert host_anchor.startswith(f"pid:{os.getpid()}:")
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_dt=now_dt-timedelta(seconds=45)
 t2_dt=now_dt-timedelta(seconds=30)
 t3_dt=now_dt-timedelta(seconds=15)
 t4_dt=now_dt-timedelta(seconds=5)
 t1_iso=t1_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=t2_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=t3_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=t4_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="99999999-1111-4222-8333-999999999999"
 rej_base={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"schema_version":2,"slot":SLOT}
 weak_succ=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-weak-succ","identity_assurance":{"caller_proven":False,"tier":"weak"}}))
 assert weak_succ is not None
 res_ws,_=she.resolve_agy_turn_candidates([(weak_succ,{"tool":"start_session","parent_agent_id":UUID,"spawn_reason":"explicit"})],current=rej_base,inherited=True,slot=SLOT)
 assert res_ws is None
 resumed_succ=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-resumed-succ","resumed":True}))
 assert resumed_succ is not None
 res_rs,_=she.resolve_agy_turn_candidates([(resumed_succ,{"tool":"start_session","parent_agent_id":UUID,"spawn_reason":"explicit"})],current=rej_base,inherited=True,slot=SLOT)
 assert res_rs is None
 stale_mint_replay=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True}))
 assert stale_mint_replay is not None
 res_replay_same_host,_=she.resolve_agy_turn_candidates([(stale_mint_replay,{"tool":"start_session"})],current=rej_base,inherited=True,slot=SLOT)
 assert res_replay_same_host is None
 res_replay_other_host,_=she.resolve_agy_turn_candidates([(stale_mint_replay,{"tool":"start_session"})],current={** rej_base,"rejected_host_proc":"pid:999999:other"},inherited=True,slot=SLOT)
 assert res_replay_other_host is None
 bg_off_slot=f"{SLOT}-r23-bg-off"
 _seed_home_slot_cache(tmp_path,bg_off_slot,uuid=UUID,csid=CSID)
 bg_off_brain,bg_off_tr=_trusted_agy_paths(tmp_path,monkeypatch,bg_off_slot)
 _append(bg_off_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1 on launch bg-76"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bg-on-1","name":"run_command","args":{"CommandLine":"pytest tests/test_bg_on_ok.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"RUNNING","content":(f"Created At: {t1_iso}\n" f"Tool is running as a background task with task id: {bg_off_slot}/task-76\n" "Task Description: pytest tests/test_bg_on_ok.py -q\n")},{"step_index":4,"type":"PLANNER_RESPONSE","content":"waiting for task-76"})
 bg_posts:list[dict]=[]
 bg_payload=json.dumps({"conversationId":bg_off_slot,"artifactDirectoryPath":str(bg_off_brain),"workspacePaths":["/workspace"]})
 assert(to.run(bg_payload,agent_uuid=UUID,client_session_id=CSID,slot=bg_off_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(bg_posts.append(b),"ok")[1])=="skip_nothing_new")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 _append(bg_off_tr,{"step_index":5,"type":"USER_INPUT","user_input":"turn 2 off launch bg-77"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bg-off-1","name":"run_command","args":{"CommandLine":"pytest tests/test_secret_bg_off.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"RUNNING","content":(f"Created At: {t2_iso}\n" f"Tool is running as a background task with task id: {bg_off_slot}/task-77\n" "Task Description: pytest tests/test_secret_bg_off.py -q\n")},{"step_index":8,"type":"PLANNER_RESPONSE","content":"waiting for task-77"})
 assert(to.run(bg_payload,agent_uuid=UUID,client_session_id=CSID,slot=bg_off_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(bg_posts.append(b),"ok")[1])=="skip_disabled")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 _append(bg_off_tr,{"step_index":9,"type":"SYSTEM_MESSAGE","content":("The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n" "<SYSTEM_MESSAGE>\n" f'[Message] timestamp={t3_iso} sender={bg_off_slot}/task-76 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_off_slot}/task-76" finished with result:\n' "Duration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n" "</SYSTEM_MESSAGE>")},{"step_index":10,"type":"SYSTEM_MESSAGE","content":("The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n" "<SYSTEM_MESSAGE>\n" f'[Message] timestamp={t4_iso} sender={bg_off_slot}/task-77 priority=MESSAGE_PRIORITY_HIGH content=Task id "{bg_off_slot}/task-77" finished with result:\n' "Duration: 2s\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n" "</SYSTEM_MESSAGE>")},{"step_index":11,"type":"PLANNER_RESPONSE","content":"both done"})
 assert(to.run(bg_payload,agent_uuid=UUID,client_session_id=CSID,slot=bg_off_slot,server_url="http://localhost:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(bg_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in bg_posts]==[["tests/test_bg_on_ok.py"]]
 mc_early_slot=f"{SLOT}-r23-mc-early"
 mc_early_tr=_codex_rollout_path(tmp_path,"rollout-r23-mc-early.jsonl")
 mc_early_cmd=_codex_cmd("mc-early-1","pytest tests/test_early_in_cold_gap.py -q",code=0,output="1 passed in 0.1s\n",thread_id=mc_early_slot,timestamp=t2_iso)
 mc_early_cmd["payload"]["turn_id"]="t-mc-early"
 _append(mc_early_tr,{"type":"session_meta","payload":{"id":mc_early_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-mc-early"}},mc_early_cmd,{"type":"event_msg","payload":{"type":"agent_message","text":"m"*4096}})
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",1024)
 monkeypatch.setattr(to,"GAP_SCAN_CHUNK_BYTES",512)
 inv_mce1,st_mce1=to.collect_codex_commands(str(mc_early_tr),{},slot=mc_early_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
 assert inv_mce1==[]and st_mce1["cold_gap_scan"]is True
 assert len(st_mce1["cold_test_spans"])==1
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",64*1024*1024)
 inv_mce2,st_mce2=to.collect_codex_commands(str(mc_early_tr),st_mce1,slot=mc_early_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
 assert[x["command"]["targets"]for x in inv_mce2]==[["tests/test_early_in_cold_gap.py"]]
 assert st_mce2["cold_gap_scan"]is False
 ag_huge_slot=f"{SLOT}-r23-huge-eof"
 ag_huge_brain,ag_huge_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_huge_slot)
 _append(ag_huge_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-he","name":"run_command","args":{"CommandLine":"pytest tests/test_before_huge_planner.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","response":"x"*3000})
 inv_he_small,_=to.collect_agy_commands({"conversationId":ag_huge_slot,"artifactDirectoryPath":str(ag_huge_brain),"workspacePaths":["/workspace"]},{},slot=ag_huge_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 assert[x["command"]["targets"]for x in inv_he_small]==[["tests/test_before_huge_planner.py"]]
 ag_ord1_slot=f"{SLOT}-r23-ord-taint"
 ag_ord1_brain,ag_ord1_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_ord1_slot)
 _append(ag_ord1_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-b1","name":"run_command","args":{"CommandLine":"pytest tests/test_before_foreign.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ob-f1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-for-23","is_new":True})},{"step_index":6,"type":"PLANNER_RESPONSE","response":"p"*2048},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-a1","name":"run_command","args":{"CommandLine":"pytest tests/test_after_foreign.py -q"}}]},{"step_index":8,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 inv_ord1_1k,st_ord1_1k=to.collect_agy_commands({"conversationId":ag_ord1_slot,"artifactDirectoryPath":str(ag_ord1_brain),"workspacePaths":["/workspace"]},{},slot=ag_ord1_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=1024)
 inv_ord1_8k,st_ord1_8k=to.collect_agy_commands({"conversationId":ag_ord1_slot,"artifactDirectoryPath":str(ag_ord1_brain),"workspacePaths":["/workspace"]},{},slot=ag_ord1_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=8192)
 assert[x["command"]["targets"]for x in inv_ord1_1k]==[x["command"]["targets"]for x in inv_ord1_8k]==[["tests/test_before_foreign.py"]]
 assert st_ord1_1k["foreign_tainted"]is True and st_ord1_8k["foreign_tainted"]is True
 ag_ord2_slot=f"{SLOT}-r23-ord-rebind"
 ag_ord2_brain,ag_ord2_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_ord2_slot)
 _append(ag_ord2_tr,{"step_index":1,"type":"USER_INPUT","user_input":"t1"})
 ord2_p0=ag_ord2_tr.stat().st_size
 _append(ag_ord2_tr,{"step_index":2,"type":"USER_INPUT","user_input":"t2"},{"step_index":3,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-b2","name":"run_command","args":{"CommandLine":"pytest tests/test_before_rebind.py -q"}}]},{"step_index":4,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-t2","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\n"+json.dumps({"success":True,"bound":True,"agent_uuid":UUID,"client_session_id":CSID})},{"step_index":7,"type":"PLANNER_RESPONSE","response":"q"*2048},{"step_index":8,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-a2","name":"run_command","args":{"CommandLine":"pytest tests/test_after_rebind.py -q"}}]},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 ord2_init={"schema_version":to.SCHEMA_VERSION,"inode":ag_ord2_tr.stat().st_ino,"device":ag_ord2_tr.stat().st_dev,"offset":ord2_p0}
 inv_ord2_1k,_=to.collect_agy_commands({"conversationId":ag_ord2_slot,"artifactDirectoryPath":str(ag_ord2_brain),"workspacePaths":["/workspace"]},ord2_init,slot=ag_ord2_slot,target_agent_uuid=UUID,target_client_session_id=CSID,identity_changed=True,read_bound=1024)
 inv_ord2_8k,_=to.collect_agy_commands({"conversationId":ag_ord2_slot,"artifactDirectoryPath":str(ag_ord2_brain),"workspacePaths":["/workspace"]},ord2_init,slot=ag_ord2_slot,target_agent_uuid=UUID,target_client_session_id=CSID,identity_changed=True,read_bound=8192)
 assert[x["command"]["targets"]for x in inv_ord2_1k]==[x["command"]["targets"]for x in inv_ord2_8k]==[["tests/test_after_rebind.py"]]
 for redir_cmd in('dest=tests/test_helper.py; pytest -q 2>"$dest"',"dest=tests/test_helper.py; pytest -q >$dest","pytest -q >tests/test_*.py"):
  v_rd=to.classify_test_command(command=redir_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r23:redir",home=tmp_path,cwd="/workspace")
  assert v_rd["emit"]=="none",f"falsely emitted {redir_cmd}: {v_rd}"
 rc_mint_resp=to._parse_valid_binding_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True,"lineage_state":"rejected_coincidental"}))
 assert rc_mint_resp is not None
 clr_rc,tnt_rc,seen_rc,conf_rc=to._apply_slot_binding_event(rc_mint_resp,tool="start_session",prior_seen_uuid="",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=False)
 assert clr_rc is True and tnt_rc is False and conf_rc is True and seen_rc==f"{UUID}:{CSID}"
 clr_rc_t,tnt_rc_t,_,conf_rc_t=to._apply_slot_binding_event(rc_mint_resp,tool="start_session",prior_seen_uuid=f"{foreign_uuid}:agent-b",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert clr_rc_t is False and tnt_rc_t is True and conf_rc_t is False
 ms_slot=f"{SLOT}-r23-started-ms"
 ms_tr=_codex_rollout_path(tmp_path,"rollout-r23-ms.jsonl")
 t1_ms=int(t1_dt.timestamp()*1000)
 t4_ms=int(t4_dt.timestamp()*1000)
 _append(ms_tr,{"type":"session_meta","payload":{"id":ms_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ms-1"}},{"type":"event_msg","payload":{"type":"item_started","thread_id":ms_slot,"turn_id":"t-ms-1","started_at_ms":t1_ms,"item":{"id":"call-pre-bind-ms","type":"CommandExecution","command":"pytest tests/test_pre_bind_ms.py -q"}}},{"type":"event_msg","payload":{"type":"item_completed","thread_id":ms_slot,"turn_id":"t-ms-1","completed_at_ms":t4_ms,"item":{"id":"call-pre-bind-ms","type":"CommandExecution","command":"pytest tests/test_pre_bind_ms.py -q","status":"completed","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}})
 inv_ms,_=to.collect_codex_commands(str(ms_tr),{},slot=ms_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=t2_dt.timestamp())
 assert inv_ms==[]
def test_round24_untrusted_tx_and_bound_identity_disabled_deadline_and_inflight_rebind_eviction_order_agy_partial_gap_malformed_csid_xdist_scopes_pkg_env_and_comment_newlines(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=25)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 foreign_uuid="aaaaaaaa-1111-4222-8333-aaaaaaaaaaaa"
 assert(she._parse_onboard_json_lines(json.dumps({"success":True,"bound_identity":{"agent_uuid":foreign_uuid},"client_session_id":"cb","is_new":True}))is None)
 valid_ss=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"cb","is_new":True}))
 assert valid_ss is not None
 valid_ss["_trusted_transcript"]=False
 assert she.resolve_agy_turn_candidates([(valid_ss,{"tool":"start_session"})],current={},slot=SLOT)[0]is None
 ws_dir=tmp_path/"agent_ws"
 ws_dir.mkdir()
 ws_forged_tx=ws_dir/"forged_transcript.jsonl"
 _append(ws_forged_tx,{"step_index":1,"type":"USER_INPUT","content":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ss-w","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-forged-ws","is_new":True})})
 assert(she.recover_agy_identity_from_transcript({"conversationId":"conv-ws-forged","transcriptPath":str(ws_forged_tx)},workspace=ws_dir,slot="conv-ws-forged")is False)
 for bad_csid in(123,True,{"abc":True},["csid"]):
  assert(she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":bad_csid,"identity_status":"created"}))is None)
  assert(to._parse_valid_binding_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":bad_csid,"identity_status":"created"}),allow_empty_csid=True,tool_hint="identity")is None)
 dis_dl_slot=f"{SLOT}-r24-dis-dl"
 _seed_home_slot_cache(tmp_path,dis_dl_slot,uuid=UUID,csid=CSID)
 dis_dl_tr=_codex_rollout_path(tmp_path,"rollout-r24-dis-dl.jsonl")
 c_dis_early=_codex_cmd("dis-dl-1","pytest tests/test_dis_before_dl.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dis_dl_slot,timestamp=t1_iso)
 c_dis_early["payload"]["turn_id"]="t-dis-1"
 _append(dis_dl_tr,{"type":"session_meta","payload":{"id":dis_dl_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-dis-1"}},c_dis_early,{"type":"event_msg","payload":{"type":"item_started","thread_id":dis_dl_slot,"turn_id":"t-dis-1","item":{"id":"dis-inflight-1","type":"CommandExecution","command":"pytest tests/test_dis_inflight.py -q"}}},{"type":"event_msg","payload":{"type":"agent_message","text":"d"*2048}})
 _,st_dis1=to.collect_codex_commands(str(dis_dl_tr),{},slot=dis_dl_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,skip_watermark_only=True,read_bound=512,deadline=0.0)
 assert st_dis1["disabled_skip_until_offset"]==dis_dl_tr.stat().st_size
 c_late_no_start=_codex_cmd("dis-late-nostart","pytest tests/test_dis_late_nostart.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dis_dl_slot,timestamp=t3_iso)
 c_late_no_start["payload"]["turn_id"]="t-dis-1"
 c_on_after=_codex_cmd("on-after-1","pytest tests/test_enabled_after.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dis_dl_slot,timestamp=t3_iso)
 c_on_after["payload"]["turn_id"]="t-on-2"
 _append(dis_dl_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-on-2"}},{"type":"event_msg","payload":{"type":"item_completed","thread_id":dis_dl_slot,"turn_id":"t-dis-1","item":{"id":"dis-inflight-1","type":"CommandExecution","command":"pytest tests/test_dis_inflight.py -q","status":"completed","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}},c_late_no_start,c_on_after)
 inv_after_en,_=to.collect_codex_commands(str(dis_dl_tr),st_dis1,slot=dis_dl_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,skip_watermark_only=False,read_bound=512)
 assert[x["command"]["targets"]for x in inv_after_en]==[["tests/test_enabled_after.py"]]
 rej_cur={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t2_iso,"schema_version":2,"slot":SLOT}
 pre_evict_bind=she._extract_onboard_response_from_generic({"status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},fallback_csid=CSID)
 assert pre_evict_bind is not None
 pre_evict_bind["_trusted_transcript"]=True
 pre_evict_bind["_slot_bound_transcript"]=True
 assert she.resolve_agy_turn_candidates([(pre_evict_bind,{"tool":"bind_session"})],current=rej_cur,inherited=True,slot=SLOT)[0]is None
 post_evict_bind={** pre_evict_bind,"_step_bound_at":t3_iso}
 cur_no_ts={k:v for k,v in rej_cur.items()if k!="rejected_at"}
 assert she.resolve_agy_turn_candidates([(post_evict_bind,{"tool":"bind_session"})],current=cur_no_ts,inherited=True,slot=SLOT)[0]is None
 ev_slot=f"{SLOT}-r24-inturn-evict"
 _ev_brain,ev_tr=_trusted_agy_paths(tmp_path,monkeypatch,ev_slot)
 _append(ev_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"b1","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s1","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 she.record_agy_pretool_injection(ev_slot,call_id="s1",tool="sync_state",csid=CSID)
 ev_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":ev_slot,"artifactDirectoryPath":str(_ev_brain)})
 assert len(ev_info.candidates)==1
 assert ev_info.candidates[0][0].get("_superseded_by_in_turn_eviction")is True
 assert she.resolve_agy_turn_candidates(ev_info.candidates,current={** rej_cur,"slot":ev_slot},inherited=True,slot=ev_slot)[0]is None
 ag_pg_slot=f"{SLOT}-r24-agy-pg"
 ag_pg_brain,ag_pg_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_pg_slot)
 _append(ag_pg_tr,{"step_index":1,"type":"USER_INPUT","user_input":"old turn 1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-old","name":"run_command","args":{"CommandLine":"pytest tests/test_historical_turn1.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","response":"h"*1200},{"step_index":5,"type":"USER_INPUT","user_input":"current turn 2"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-cur","name":"run_command","args":{"CommandLine":"pytest tests/test_current_turn2.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":8,"type":"PLANNER_RESPONSE","response":"z"*3000})
 ag_pg_payload={"conversationId":ag_pg_slot,"artifactDirectoryPath":str(ag_pg_brain),"workspacePaths":["/workspace"]}
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",900)
 monkeypatch.setattr(to,"GAP_SCAN_CHUNK_BYTES",450)
 ag_st:dict={}
 ag_collected_all:list[list[str]]=[]
 for _ in range(10):
  invs_step,ag_st=to.collect_agy_commands(ag_pg_payload,ag_st,slot=ag_pg_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
  ag_collected_all.extend(x["command"]["targets"]for x in invs_step)
  if not ag_st.get("agy_cold_gap_scan"):
   break
 assert ag_collected_all==[["tests/test_current_turn2.py"]]
 _append(ag_pg_tr,{"step_index":9,"type":"USER_INPUT","user_input":"turn 3 incremental"},{"step_index":10,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-t3","name":"run_command","args":{"CommandLine":"pytest tests/test_incremental_turn3.py -q"}}]},{"step_index":11,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":12,"type":"PLANNER_RESPONSE","response":"w"*3000})
 inc_collected:list[list[str]]=[]
 for _ in range(10):
  invs_inc,ag_st=to.collect_agy_commands(ag_pg_payload,ag_st,slot=ag_pg_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
  inc_collected.extend(x["command"]["targets"]for x in invs_inc)
  if ag_st["offset"]==ag_pg_tr.stat().st_size:
   break
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",64*1024*1024)
 assert inc_collected==[["tests/test_incremental_turn3.py"]]
 sc_par=to.extract_command_metadata("pytest -n4 tests/test_a.py",cwd="/workspace")["scope_keys"]
 sc_par_long=to.extract_command_metadata("pytest --numprocesses=4 tests/test_a.py",cwd="/workspace")["scope_keys"]
 sc_dist=to.extract_command_metadata("pytest --dist=each -n 4 tests/test_a.py",cwd="/workspace")["scope_keys"]
 sc_ser=to.extract_command_metadata("pytest tests/test_a.py",cwd="/workspace")["scope_keys"]
 assert sc_par and sc_par==sc_par_long
 assert sc_par!=sc_ser and sc_dist!=sc_par and sc_dist!=sc_ser
 for untrusted_pkg_cmd in("PIPENV_PIPFILE=/tmp/x/Pipfile pipenv run pytest tests/test_a.py -q","PDM_PYTHON=/tmp/py pdm run pytest tests/test_a.py -q","HATCH_ENV_ACTIVE=forged hatch run pytest tests/test_a.py -q","VIRTUAL_ENV=/tmp/forged pytest tests/test_a.py -q"):
  v_pkg=to.classify_test_command(command=untrusted_pkg_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r24:pkgenv",home=tmp_path,cwd="/workspace")
  assert v_pkg["emit"]=="none",f"falsely emitted {untrusted_pkg_cmd}: {v_pkg}"
 v_comment_nl=to.classify_test_command(command="# run tests\ncd /workspace && pytest tests/test_a.py -q\n",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r24:commentnl",home=tmp_path,cwd="/other")
 assert v_comment_nl["emit"]=="test_passed"
 v_uncond_nl=to.classify_test_command(command="cd /workspace\npytest tests/test_a.py -q\n",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r24:uncondnl",home=tmp_path,cwd="/other")
 assert v_uncond_nl["emit"]=="none"
def test_round25_unbound_in_turn_eviction_agy_overflow_taint_codex_gap_deadline_progress_addopts_append_runner_scopes_mint_guard_readonly_lookup_umask_and_bad_bound_at(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-1111-4222-8333-bbbbbbbbbbbb"
 ub_ev_slot=f"{SLOT}-r25-ub-evict"
 ub_brain,ub_tr=_trusted_agy_paths(tmp_path,monkeypatch,ub_ev_slot)
 ub_payload={"conversationId":ub_ev_slot,"artifactDirectoryPath":str(ub_brain)}
 first_mint_call={** ub_payload,"toolCall":{"id":"m-a","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(first_mint_call,json.dumps(first_mint_call))=={"decision":"allow"}
 _append(ub_tr,{"step_index":1,"type":"USER_INPUT","user_input":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-a","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-a","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 she.record_agy_pretool_injection(ub_ev_slot,call_id="s-a",tool="sync_state",csid=CSID)
 info_mid=she._inspect_current_turn_agy_onboards_internal(ub_payload)
 assert she.resolve_agy_turn_candidates(info_mid.candidates,current={},slot=ub_ev_slot)[0]is None
 retry_call={** ub_payload,"toolCall":{"id":"m-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(retry_call,json.dumps(retry_call))=={"decision":"allow"}
 _append(ub_tr,{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-b-new","is_new":True})})
 info_after=she._inspect_current_turn_agy_onboards_internal(ub_payload)
 chosen_b,_=she.resolve_agy_turn_candidates(info_after.candidates,current={},slot=ub_ev_slot)
 assert chosen_b is not None and chosen_b["uuid"]==uuid_b and chosen_b["client_session_id"]=="agent-b-new"
 ro_slot=f"{SLOT}-r25-ro-lookup"
 _seed_home_slot_cache(tmp_path,ro_slot,uuid=UUID,csid=CSID)
 ro_brain,ro_tr=_trusted_agy_paths(tmp_path,monkeypatch,ro_slot)
 _append(ro_tr,{"step_index":1,"type":"USER_INPUT","user_input":"parallel lookup + sync"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ro-1","name":"mcp_unitares-governance_identity","args":{"name":"peer-agent"}},{"id":"sy-1","name":"mcp_unitares-governance_sync_state","args":{"summary":"ok"}}]})
 ro_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":ro_slot,"artifactDirectoryPath":str(ro_brain)},require_slot_bound=True)
 assert ro_info.corrupt_or_gapped is False
 ro_sync_payload={"conversationId":ro_slot,"artifactDirectoryPath":str(ro_brain),"toolCall":{"name":"mcp_unitares-governance_sync_state","args":{"summary":"ok"}}}
 ro_dec=gci._decide_agy(ro_sync_payload,json.dumps(ro_sync_payload))
 assert ro_dec["decision"]=="allow"
 assert ro_dec["overwrite"]["client_session_id"]==CSID
 umask_tx=tmp_path/"umask_0664_stop.jsonl"
 _append(umask_tx,{"step_index":1,"type":"USER_INPUT","content":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","content":"Hello from 0664 transcript."})
 umask_tx.chmod(0o664)
 ev_umask=she.normalize_stop_hook({"conversationId":"conv-umask","transcriptPath":str(umask_tx)},host="agy")
 assert ev_umask.response_text=="Hello from 0664 transcript."
 bad_ts_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True}))
 assert bad_ts_cand is not None
 bad_ts_cand["_step_bound_at"]="not-a-valid-timestamp"
 res_bad_ts,_=she.resolve_agy_turn_candidates([(bad_ts_cand,{"tool":"start_session"})],current={},slot=SLOT)
 assert res_bad_ts is not None and "bound_at" not in res_bad_ts
 ag_ov_slot=f"{SLOT}-r25-agy-ov"
 ag_ov_brain,ag_ov_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_ov_slot)
 ov_rows:list[dict]=[{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"f-m","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-for-ov","is_new":True})}]
 step_no=4
 for b_i in range(140):
  ov_rows.append({"step_index":step_no,"type":"PLANNER_RESPONSE","tool_calls":[{"id":f"c-{b_i}","name":"run_command","args":{"CommandLine":f"pytest tests/test_ov_{b_i}.py -q"}}]})
  ov_rows.append({"step_index":step_no+1,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
  step_no+=2
 ov_rows.append({"step_index":step_no,"type":"PLANNER_RESPONSE","response":"z"*2048})
 _append(ag_ov_tr,*ov_rows)
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",16384)
 ov_payload={"conversationId":ag_ov_slot,"artifactDirectoryPath":str(ag_ov_brain),"workspacePaths":["/workspace"]}
 ov_st:dict={}
 ov_emitted:list=[]
 for _ in range(20):
  invs_ov,ov_st=to.collect_agy_commands(ov_payload,ov_st,slot=ag_ov_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512)
  ov_emitted.extend(invs_ov)
  if not ov_st.get("agy_cold_gap_scan"):
   break
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",64*1024*1024)
 assert ov_emitted==[]
 assert ov_st["foreign_tainted"]is True
 prog_slot=f"{SLOT}-r25-dl-prog"
 prog_tr=_codex_rollout_path(tmp_path,"rollout-r25-prog.jsonl")
 _append(prog_tr,{"type":"session_meta","payload":{"id":prog_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-p1"}},_codex_cmd("p-1","pytest tests/test_prog.py -q",code=0,output="1 passed in 0.1s\n",thread_id=prog_slot,timestamp=t2_iso),{"type":"event_msg","payload":{"type":"agent_message","text":"p"*4096}})
 monkeypatch.setattr(to,"GAP_SCAN_CHUNK_BYTES",512)
 prog_ticks=iter([10.0,49.99,999.0])
 monkeypatch.setattr(to.time,"monotonic",lambda:next(prog_ticks,999.0))
 _ip,st_p1=to.collect_codex_commands(str(prog_tr),{},slot=prog_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=512,deadline=50.0)
 monkeypatch.undo()
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 assert st_p1["offset"]>0
 for addopts_append_cmd in("PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py","export PYTEST_ADDOPTS+=--collect-only && pytest tests/test_a.py","env PYTEST_ADDOPTS+=--collect-only pytest tests/test_a.py"):
  v_app=to.classify_test_command(command=addopts_append_cmd,output="ERROR collecting tests/test_a.py\n1 error in 0.1s\n",exit_code="2",slot="codex:r25:addopts",home=tmp_path,cwd="/workspace")
  assert v_app["emit"]=="none",f"falsely emitted {addopts_append_cmd}: {v_app}"
 runner_forms=["pytest tests/test_a.py","python3.12 -m pytest tests/test_a.py","python3.13 -m pytest tests/test_a.py","python3.13 -O -m pytest tests/test_a.py","./scripts/dev/test-cache.sh tests/test_a.py","./.venv/bin/pytest tests/test_a.py"]
 seen_runner_scopes=[tuple(to.extract_command_metadata(rf,cwd="/workspace")["scope_keys"])for rf in runner_forms]
 assert all(len(sk)==1 for sk in seen_runner_scopes)
 assert len(set(seen_runner_scopes))==len(runner_forms)
def test_round26_disabled_bind_turn_exclusion_Scoped_eviction_self_refusal_file_uri_ws_and_readonly_agy_lookup_outcomes(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 other_uuid="cccccccc-1111-4222-8333-cccccccccccc"
 db_slot=f"{SLOT}-r26-dis-bind"
 db_tr=_codex_rollout_path(tmp_path,"rollout-r26-dis-bind.jsonl")
 _append(db_tr,{"type":"session_meta","payload":{"id":db_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-dis-bind"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":db_slot,"turn_id":"t-dis-bind","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"bound":True,"agent_uuid":UUID,"client_session_id":CSID})}}})
 _,st_db1=to.collect_codex_commands(str(db_tr),{},slot=db_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,skip_watermark_only=True)
 assert "t-dis-bind" in st_db1["excluded_turn_ids"]
 assert "t-dis-bind" not in st_db1["known_turn_ids"]
 late_dis_cmd=_codex_cmd("late-db-1","pytest tests/test_late_dis_bind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=db_slot,timestamp=t2_iso)
 late_dis_cmd["payload"]["turn_id"]="t-dis-bind"
 _append(db_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-on-next"}},late_dis_cmd)
 inv_db2,_=to.collect_codex_commands(str(db_tr),st_db1,slot=db_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,skip_watermark_only=False)
 assert inv_db2==[]
 assert(she._parse_onboard_json_lines(json.dumps({"resume_failed":True,"agent_uuid":UUID,"client_session_id":CSID}))is None)
 assert(to._parse_valid_binding_json_lines(json.dumps({"resume_failed":True,"agent_uuid":UUID,"client_session_id":CSID}),allow_empty_csid=True,tool_hint="identity")is None)
 sc_ev_slot=f"{SLOT}-r26-scoped-ev"
 sc_brain,sc_tr=_trusted_agy_paths(tmp_path,monkeypatch,sc_ev_slot)
 _append(sc_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-other","name":"mcp_unitares-governance_sync_state","args":{"client_session_id":"agent-unrelated-other"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-outage","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"error":"stable_session_id_rejected","reason":"lookup_unavailable"})})
 sc_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":sc_ev_slot,"artifactDirectoryPath":str(sc_brain)})
 assert len(sc_info.candidates)==1
 assert not sc_info.candidates[0][0].get("_superseded_by_in_turn_eviction")
 sc_chosen,_=she.resolve_agy_turn_candidates(sc_info.candidates,current={},slot=sc_ev_slot)
 assert sc_chosen is not None and sc_chosen["uuid"]==UUID
 uri_ws=tmp_path/"uri_workspace"
 uri_ws.mkdir()
 uri_tx=uri_ws/"forged_uri_tx.jsonl"
 _append(uri_tx,{"step_index":1,"type":"USER_INPUT","content":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"u1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":other_uuid,"client_session_id":"agent-uri-forged","is_new":True})})
 uri_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":"conv-uri-ws","transcriptPath":str(uri_tx),"workspacePaths":[f"file://{uri_ws}"]})
 assert uri_info.candidates==[]
 ro_out_slot=f"{SLOT}-r26-ro-out"
 ro_out_brain,ro_out_tr=_trusted_agy_paths(tmp_path,monkeypatch,ro_out_slot)
 _append(ro_out_tr,{"step_index":1,"type":"USER_INPUT","user_input":"test + peer lookup"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ok","name":"run_command","args":{"CommandLine":"pytest tests/test_with_ro_lookup.py -q"}},{"id":"ro-run","name":"mcp_unitares-governance_identity","args":{"name":"peer-agent"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"GENERIC","status":"RUNNING","content":""})
 inv_ro,st_ro=to.collect_agy_commands({"conversationId":ro_out_slot,"artifactDirectoryPath":str(ro_out_brain),"workspacePaths":["/workspace"]},{},slot=ro_out_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in inv_ro]==[["tests/test_with_ro_lookup.py"]]
 assert st_ro["foreign_tainted"]is False
def test_round27_codex_server_aliases_post_eviction_ts_across_all_branches_noninjected_eviction_scope_live_cache_inturn_eviction_nocallid_superseded_baseline_checkins_off_watermark_and_exit5(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_micro=(now_dt-timedelta(seconds=15)).replace(microsecond=789123).isoformat()
 t2_whole=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_sub_early=(now_dt-timedelta(seconds=15)).replace(microsecond=100000).isoformat()
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="dddddddd-1111-4222-8333-dddddddddddd"
 assert to._CODEX_GOVERNANCE_SERVERS==frozenset({"unitares-governance","unitares_governance"})
 for non_codex_srv in("governance","unitares","plugin_unitares-governance_unitares-governance"):
  assert to._codex_driver_onboard_call_meta("start_session",{"force_new":True},server_hint=non_codex_srv)is None
  assert to._codex_driver_onboard_call_meta(f"mcp__{non_codex_srv}__start_session",{"force_new":True})is None
 rej_state={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t2_micro,"schema_version":2,"slot":SLOT}
 for cand_payload,cand_meta in(({"success":True,"agent_uuid":UUID,"client_session_id":"agent-same-new","is_new":True},{"tool":"start_session"}),({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-fresh-b","is_new":True},{"tool":"start_session"}),({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-succ-b","is_new":True},{"tool":"start_session","parent_agent_id":UUID,"spawn_reason":"explicit"}),({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-id-b","identity_status":"created"},{"tool":"identity"})):
  c_pre=she._parse_onboard_json_lines(json.dumps(cand_payload))
  assert c_pre is not None
  c_pre["_step_bound_at"]=t1_iso
  assert she.resolve_agy_turn_candidates([(c_pre,cand_meta)],current=rej_state,inherited=True,slot=SLOT)[0]is None
  c_sub_early={** c_pre,"_step_bound_at":t2_sub_early}
  assert she.resolve_agy_turn_candidates([(c_sub_early,cand_meta)],current=rej_state,inherited=True,slot=SLOT)[0]is None
  c_same_sec_whole={** c_pre,"_step_bound_at":t2_whole}
  assert she.resolve_agy_turn_candidates([(c_same_sec_whole,cand_meta)],current=rej_state,inherited=True,slot=SLOT)[0]is None
  c_post_rej={** c_pre,"_step_bound_at":t3_iso}
  res_ok,_=she.resolve_agy_turn_candidates([(c_post_rej,cand_meta)],current=rej_state,inherited=True,slot=SLOT)
  assert res_ok is not None and res_ok["prior_process"]is False
 ni_slot=f"{SLOT}-r27-noninj"
 ni_brain,ni_tr=_trusted_agy_paths(tmp_path,monkeypatch,ni_slot)
 _append(ni_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-b1","name":"mcp_unitares-governance_identity","args":{"agent_uuid":uuid_b,"resume":True}},{"id":"id-b2","name":"mcp_unitares-governance_use_tool","args":{"tool_name":"identity","arguments":{"agent_uuid":uuid_b,"resume":True}}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_whole,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":6,"type":"GENERIC","status":"DONE","completed_at":t2_whole,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 ni_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":ni_slot,"artifactDirectoryPath":str(ni_brain)})
 assert len(ni_info.candidates)==1
 assert not ni_info.candidates[0][0].get("_superseded_by_in_turn_eviction")
 ni_chosen,_=she.resolve_agy_turn_candidates(ni_info.candidates,current={},slot=ni_slot)
 assert ni_chosen is not None and ni_chosen["client_session_id"]==CSID
 lc_slot=f"{SLOT}-r27-live-evict"
 lc_ws=tmp_path/"lc_ws"
 lc_ws.mkdir()
 _seed_home_slot_cache(tmp_path,lc_slot,uuid=UUID,csid=CSID)
 lc_brain,lc_tr=_trusted_agy_paths(tmp_path,monkeypatch,lc_slot)
 _append(lc_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 2"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-dead","name":"mcp_unitares-governance_sync_state","args":{"summary":"ping"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 lc_base={"conversationId":lc_slot,"artifactDirectoryPath":str(lc_brain)}
 she.record_agy_pretool_injection(lc_slot,call_id="sy-dead",tool="sync_state",csid=CSID)
 eff_bind,eff_state=gci._agy_effective_binding(lc_base,json.dumps(lc_base))
 assert eff_bind=={}and eff_state=="none"
 cws_after_ev={** lc_base,"toolCall":{"name":"mcp_unitares-governance_check_working_state","args":{}}}
 assert gci._decide_agy(cws_after_ev,json.dumps(cws_after_ev))=={"decision":"allow"}
 mint_after_ev={** lc_base,"toolCall":{"id":"rec-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(mint_after_ev,json.dumps(mint_after_ev))=={"decision":"allow"}
 _append(lc_tr,{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"rec-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-lc-b","is_new":True})})
 eff_bind2,eff_state2=gci._agy_effective_binding(lc_base,json.dumps(lc_base))
 assert eff_state2=="turn_transcript" and eff_bind2["uuid"]==uuid_b and eff_bind2["client_session_id"]=="agent-lc-b"
 assert she._recover_agy_identity_with_status(lc_base,workspace=lc_ws,slot=lc_slot)==she._RECOVER_COMMITTED
 nc_slot=f"{SLOT}-r27-nocallid"
 nc_brain,nc_tr=_trusted_agy_paths(tmp_path,monkeypatch,nc_slot)
 nc_base={"conversationId":nc_slot,"artifactDirectoryPath":str(nc_brain)}
 nc_mint={** nc_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(nc_mint,json.dumps(nc_mint))=={"decision":"allow"}
 _append(nc_tr,{"step_index":1,"type":"USER_INPUT","user_input":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_whole,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 she.record_agy_pretool_injection(nc_slot,call_id="",tool="sync_state",last_step=3,csid=CSID)
 assert gci._decide_agy(nc_mint,json.dumps(nc_mint))=={"decision":"allow"}
 assert gci._decide_agy(nc_mint,json.dumps(nc_mint))["decision"]=="deny"
 ck_slot=f"{SLOT}-r27-checkins-off"
 _seed_home_slot_cache(tmp_path,ck_slot,uuid=UUID,csid=CSID)
 ck_tr=_codex_rollout_path(tmp_path,"rollout-r27-ckoff.jsonl")
 ck_cmd=_codex_cmd("ck-off-1","pytest tests/test_while_checkins_off.py -q",code=0,output="1 passed in 0.1s\n",thread_id=ck_slot,timestamp=t1_iso)
 ck_cmd["payload"]["turn_id"]="t-ck-off"
 _append(ck_tr,{"type":"session_meta","payload":{"id":ck_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ck-off"}},ck_cmd)
 ck_payload=json.dumps({"session_id":ck_slot,"transcript_path":str(ck_tr)})
 posted_ck:list[dict]=[]
 monkeypatch.setenv("UNITARES_CHECKINS","off")
 assert(to.run(ck_payload,slot=ck_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(posted_ck.append(b),"ok")[1])=="skip_disabled")
 assert to.cursor_path(tmp_path,ck_slot,"codex").is_file()
 monkeypatch.setenv("UNITARES_CHECKINS","on")
 assert(to.run(ck_payload,slot=ck_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(posted_ck.append(b),"ok")[1])=="skip_nothing_new")
 assert posted_ck==[]
 no_turn_tr=_codex_rollout_path(tmp_path,"rollout-r27-noturn.jsonl")
 _append(no_turn_tr,{"type":"session_meta","payload":{"id":ck_slot,"cwd":"/workspace"}})
 _,st_noturn=to.collect_codex_commands(str(no_turn_tr),{},slot=ck_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert "disabled_turn_ids" in st_noturn
 v_exit5=to.classify_test_command(command="pytest tests/test_a.py -k nonexistent",output=("captured log: FAILED tests/test_nested.py::test_inner\n" "=== 1 failed in 0.10s ===\n" "collected 3 items / 3 deselected / 0 selected\n" "============================ 3 deselected in 0.01s =============================\n"),exit_code="5",slot="codex:r27:exit5",home=tmp_path,cwd="/workspace")
 assert v_exit5["emit"]=="none"
 assert v_exit5["kind"]=="no_run"
 assert v_exit5["suppress_reason"]=="pytest_no_tests_collected"
def test_round28_stop_block_refusal_replay_disabled_rotation_dedup_lineage_switch_eviction_sibling_ambiguity_sticky_truncated_eviction_and_legacy_rejected_mint(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=25)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="eeeeeeee-1111-4222-8333-eeeeeeeeeeee"
 uuid_c="ffffffff-1111-4222-8333-ffffffffffff"
 sb_slot=f"{SLOT}-r28-stop-block"
 sb_ws=tmp_path/"sb_ws"
 sb_ws.mkdir()
 _seed_home_slot_cache(tmp_path,sb_slot,uuid=UUID,csid=CSID)
 sb_brain,sb_tr=_trusted_agy_paths(tmp_path,monkeypatch,sb_slot)
 sb_base={"conversationId":sb_slot,"artifactDirectoryPath":str(sb_brain)}
 _append(sb_tr,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-a","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-sb-b","is_new":True})})
 she.record_agy_pretool_injection(sb_slot,call_id="sy-a",tool="sync_state",csid=CSID)
 assert she._recover_agy_identity_with_status(sb_base,workspace=sb_ws,slot=sb_slot)==she._RECOVER_COMMITTED
 cws_check={** sb_base,"toolCall":{"name":"mcp_unitares-governance_check_working_state","args":{}}}
 dec_after_block=gci._decide_agy(cws_check,json.dumps(cws_check))
 assert dec_after_block["decision"]=="allow"
 assert dec_after_block["overwrite"]["client_session_id"]=="agent-sb-b"
 she.record_agy_pretool_injection(sb_slot,call_id="sy-a",tool="sync_state",csid=CSID)
 assert she._recover_agy_identity_with_status(sb_base,workspace=sb_ws,slot=sb_slot)==she._RECOVER_COMMITTED
 eff_b_live,eff_b_state=gci._agy_effective_binding(sb_base,json.dumps(sb_base))
 assert eff_b_state=="live" and eff_b_live["client_session_id"]=="agent-sb-b"
 _append(sb_tr,{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-b-dead","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 she.record_agy_pretool_injection(sb_slot,call_id="sy-b-dead",tool="sync_state",csid="agent-sb-b")
 assert gci._agy_effective_binding(sb_base,json.dumps(sb_base))==({},"none")
 rot_slot=f"{SLOT}-r28-dis-rot"
 _seed_home_slot_cache(tmp_path,rot_slot,uuid=UUID,csid=CSID)
 rot_tr1=_codex_rollout_path(tmp_path,"rollout-r28-rot-ino1.jsonl")
 rot_tr2=_codex_rollout_path(tmp_path,"rollout-r28-rot-ino2.jsonl")
 rot_dis_cmd=_codex_cmd("call-dis-rot1","pytest tests/test_off_rotated.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rot_slot,timestamp=t1_iso)
 rot_dis_cmd["payload"]["turn_id"]="t-rot-1"
 rot_rows=[{"type":"session_meta","payload":{"id":rot_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rot-1"}},rot_dis_cmd]
 _append(rot_tr1,*rot_rows)
 _append(rot_tr2,*rot_rows)
 assert rot_tr1.stat().st_ino!=rot_tr2.stat().st_ino
 rot_posts:list[dict]=[]
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert(to.run(json.dumps({"session_id":rot_slot,"transcript_path":str(rot_tr1)}),slot=rot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="skip_disabled")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 assert(to.run(json.dumps({"session_id":rot_slot,"transcript_path":str(rot_tr2)}),slot=rot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert rot_posts==[]
 for explicit_b in(True,False):
  sw_slot=f"{SLOT}-r28-sw-ev-{'exp' if explicit_b else 'inj'}"
  _seed_home_slot_cache(tmp_path,sw_slot,uuid=UUID,csid=CSID)
  sw_brain,sw_tr=_trusted_agy_paths(tmp_path,monkeypatch,sw_slot)
  sw_sync_args={"client_session_id":"agent-sw-b"}if explicit_b else{}
  _append(sw_tr,{"step_index":1,"type":"USER_INPUT","user_input":"handoff"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sw-1","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-sw-b","is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-b","name":"mcp_unitares-governance_sync_state","args":sw_sync_args}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
  if not explicit_b:
   she.record_agy_pretool_injection(sw_slot,call_id="sy-b",tool="sync_state",csid="agent-sw-b")
  sw_base={"conversationId":sw_slot,"artifactDirectoryPath":str(sw_brain)}
  sw_info=she._inspect_current_turn_agy_onboards_internal(sw_base)
  sw_res,_=she.resolve_agy_turn_candidates(sw_info.candidates,current={"uuid":UUID,"client_session_id":CSID,"prior_process":False,"schema_version":2,"slot":sw_slot},inherited=False,slot=sw_slot,refusal_steps=sw_info.refusal_steps)
  assert sw_res is not None
  assert sw_res["prior_process"]is True
  assert sw_res["uuid"]==uuid_b
  assert sw_res["rejected_binding"]==f"{uuid_b}:agent-sw-b"
  assert gci._agy_effective_binding(sw_base,json.dumps(sw_base))==({},"none")
 sib_resp=to._parse_valid_binding_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-sibling-other","resumed":True,"session_resolution_source":"explicit_client_session_id"}))
 for_resp=to._parse_valid_binding_json_lines(json.dumps({"success":True,"agent_uuid":uuid_c,"client_session_id":"agent-foreign-c","is_new":True}))
 uuid_only_bind=to._parse_valid_binding_json_lines(json.dumps({"success":True,"bound":True,"agent_uuid":UUID}),allow_empty_csid=True,tool_hint="bind_session")
 explicit_bind=to._parse_valid_binding_json_lines(json.dumps({"success":True,"bound":True,"agent_uuid":UUID}),fallback_csid=CSID,allow_empty_csid=True,tool_hint="bind_session")
 _,t_s1,seen_s1,conf_s1=to._apply_slot_binding_event(sib_resp,tool="identity",prior_seen_uuid="",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=False)
 assert t_s1 is True and conf_s1 is False
 _,t_s2,seen_s2,conf_s2=to._apply_slot_binding_event(for_resp,tool="start_session",prior_seen_uuid=seen_s1,target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=t_s1)
 assert t_s2 is True and conf_s2 is False
 _,t_s3,seen_s3,conf_s3=to._apply_slot_binding_event(uuid_only_bind,tool="bind_session",prior_seen_uuid=seen_s2,target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=t_s2)
 assert t_s3 is True and conf_s3 is False
 _,t_s4,seen_s4,conf_s4=to._apply_slot_binding_event(explicit_bind,tool="bind_session",prior_seen_uuid=seen_s3,target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=t_s3)
 assert t_s4 is False and conf_s4 is True and seen_s4==f"{UUID}:{CSID}"
 tr_slot=f"{SLOT}-r28-trunc-ev"
 tr_ws=tmp_path/"tr_ws"
 tr_ws.mkdir()
 _seed_home_slot_cache(tmp_path,tr_slot,uuid=UUID,csid=CSID)
 tr_brain,tr_tr=_trusted_agy_paths(tmp_path,monkeypatch,tr_slot)
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2048)
 _append(tr_tr,{"step_index":1,"type":"USER_INPUT","user_input":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","response":"x"*4096},{"step_index":3,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-tr","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-tr-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":6,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-tr-b","is_new":True})})
 tr_base={"conversationId":tr_slot,"artifactDirectoryPath":str(tr_brain)}
 she.record_agy_pretool_injection(tr_slot,call_id="sy-tr",tool="sync_state",csid=CSID)
 assert gci._agy_effective_binding(tr_base,json.dumps(tr_base))==({},"truncated")
 assert she._recover_agy_identity_with_status(tr_base,workspace=tr_ws,slot=tr_slot)==she._RECOVER_INCONCLUSIVE
 from _session_lookup import _slot_filename  # noqa: E402
 tr_home_cache=json.loads((tmp_path/".unitares"/_slot_filename(tr_slot)).read_text(encoding="utf-8"))
 assert tr_home_cache["prior_process"]is True
 assert tr_home_cache["prior_process_reason"]=="server_rejected"
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2*1024*1024)
 legacy_rej={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"schema_version":2,"slot":SLOT}
 fresh_leg_cand=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-leg-fresh","is_new":True}))
 assert fresh_leg_cand is not None
 fresh_leg_cand["_step_bound_at"]=t3_iso
 res_leg_mint,_=she.resolve_agy_turn_candidates([(fresh_leg_cand,{"tool":"start_session"})],current=legacy_rej,inherited=True,slot=SLOT)
 assert res_leg_mint is not None
 assert res_leg_mint["uuid"]==uuid_b
 assert res_leg_mint["prior_process"]is False
def test_round29_agy_rejected_mint_guidance_same_batch_refusal_agy_oversized_cold_span_disabled_sidecar_and_deadline_rotation_old_explicit_refusal_multiline_refusal_partial_eof_and_var_flag(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 from contextlib import contextmanager
 import governance_call_inject as gci  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="12121212-1111-4222-8333-121212121212"
 for bad_host_proc in("pid:999999:restarted",""):
  rj_slot=f"{SLOT}-r29-rej-{'empty' if not bad_host_proc else 'mismatch'}"
  _seed_home_slot_cache(tmp_path,rj_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":bad_host_proc})
  rj_brain,_=_trusted_agy_paths(tmp_path,monkeypatch,rj_slot)
  unparented_call={"conversationId":rj_slot,"artifactDirectoryPath":str(rj_brain),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
  den_unp=gci._decide_agy(unparented_call,json.dumps(unparented_call))
  assert den_unp["decision"]=="deny"
  assert f'parent_agent_id="{UUID}"' in den_unp["reason"]
  wrong_parent_call={"conversationId":rj_slot,"artifactDirectoryPath":str(rj_brain),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":uuid_b,"spawn_reason":"explicit"}}}
  assert gci._decide_agy(wrong_parent_call,json.dumps(wrong_parent_call))["decision"]=="deny"
  ok_lineage_call={"conversationId":rj_slot,"artifactDirectoryPath":str(rj_brain),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}
  assert gci._decide_agy(ok_lineage_call,json.dumps(ok_lineage_call))=={"decision":"allow"}
 bt_slot=f"{SLOT}-r29-same-batch"
 _seed_home_slot_cache(tmp_path,bt_slot,uuid=UUID,csid=CSID)
 bt_brain,bt_tr=_trusted_agy_paths(tmp_path,monkeypatch,bt_slot)
 _append(bt_tr,{"step_index":1,"type":"USER_INPUT","user_input":"parallel switch + sync"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"b-sw","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}},{"id":"b-sy","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-batch-b","is_new":True})},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 bt_base={"conversationId":bt_slot,"artifactDirectoryPath":str(bt_brain)}
 bt_bind,bt_state=gci._agy_effective_binding(bt_base,json.dumps(bt_base))
 assert bt_state=="turn_transcript" and bt_bind["uuid"]==uuid_b and bt_bind["client_session_id"]=="agent-batch-b"
 ov_slot=f"{SLOT}-r29-agy-ov1m"
 _seed_home_slot_cache(tmp_path,ov_slot,uuid=UUID,csid=CSID)
 ov_brain,ov_tr=_trusted_agy_paths(tmp_path,monkeypatch,ov_slot)
 _append(ov_tr,{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","response":"r"*(1024*1024+32),"tool_calls":[{"id":"ov-ss","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-ov-b","is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ov-cmd","name":"run_command","args":{"CommandLine":"pytest tests/test_ov_after_b.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":6,"type":"PLANNER_RESPONSE","response":"z"*4096})
 ov_payload={"conversationId":ov_slot,"artifactDirectoryPath":str(ov_brain),"workspacePaths":["/workspace"]}
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",1024*1024+2048)
 invs_ov1,ov_st1=to.collect_agy_commands(ov_payload,{},slot=ov_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=2048)
 assert invs_ov1==[]
 assert ov_st1["foreign_tainted"]is True
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",64*1024*1024)
 invs_ov2,ov_st2=to.collect_agy_commands(ov_payload,ov_st1,slot=ov_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=2048)
 assert invs_ov2==[]
 assert ov_st2["foreign_tainted"]is True
 dl_rot_slot=f"{SLOT}-r29-dl-rot"
 _seed_home_slot_cache(tmp_path,dl_rot_slot,uuid=UUID,csid=CSID)
 dl_tr1=_codex_rollout_path(tmp_path,"rollout-r29-dl-ino1.jsonl")
 dl_tr2=_codex_rollout_path(tmp_path,"rollout-r29-dl-ino2.jsonl")
 dl_dis_cmd=_codex_cmd("dl-rot-c1","pytest tests/test_dl_rot_off.py -q",code=0,output="1 passed in 0.1s\n",thread_id=dl_rot_slot,timestamp=t1_iso)
 dl_dis_cmd["payload"]["turn_id"]="t-dl-rot"
 dl_rows=[{"type":"session_meta","payload":{"id":dl_rot_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-dl-rot"}},dl_dis_cmd,{"type":"event_msg","payload":{"type":"agent_message","text":"pad"*1024}}]
 _append(dl_tr1,*dl_rows)
 _append(dl_tr2,*dl_rows)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert(to.run(json.dumps({"session_id":dl_rot_slot,"transcript_path":str(dl_tr1)}),slot=dl_rot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,deadline=0.0)=="skip_disabled")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 dl_rot_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":dl_rot_slot,"transcript_path":str(dl_tr2)}),slot=dl_rot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(dl_rot_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert dl_rot_posts==[]
 lk_slot=f"{SLOT}-r29-lock-timeout"
 _seed_home_slot_cache(tmp_path,lk_slot,uuid=UUID,csid=CSID)
 lk_tr=_codex_rollout_path(tmp_path,"rollout-r29-lk.jsonl")
 _append(lk_tr,{"type":"session_meta","payload":{"id":lk_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-lk-0"}})
 lk_payload=json.dumps({"session_id":lk_slot,"transcript_path":str(lk_tr)})
 assert(to.run(lk_payload,slot=lk_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_nothing_new")
 lk_dis_cmd=_codex_cmd("lk-dis-1","pytest tests/test_during_lock_contention.py -q",code=0,output="1 passed in 0.1s\n",thread_id=lk_slot,timestamp=t2_iso)
 lk_dis_cmd["payload"]["turn_id"]="t-lk-0"
 _append(lk_tr,lk_dis_cmd)
 real_state_lock=to._state_lock
 @ contextmanager
 def _failing_lock(*_a,** _kw):
  raise TimeoutError("simulated cursor lock contention")
  yield
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 monkeypatch.setattr(to,"_state_lock",_failing_lock)
 assert(to.run(lk_payload,slot=lk_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 assert to._disabled_marker_path(to.cursor_path(tmp_path,lk_slot,"codex")).is_file()
 monkeypatch.setattr(to,"_state_lock",real_state_lock)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 lk_posts:list[dict]=[]
 assert(to.run(lk_payload,slot=lk_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(lk_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert lk_posts==[]
 old_exp_ref=[{"turn_seq":1,"batch_id":1,"objs":[{"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"}],"explicit_sent_csid":CSID,"auto_injects_csid":True,"step_at":t1_iso}]
 res_old_exp,_=she.resolve_agy_turn_candidates([],current={"uuid":UUID,"client_session_id":CSID,"bound_at":t3_iso,"prior_process":False,"schema_version":2,"slot":SLOT},inherited=False,slot=SLOT,refusal_steps=old_exp_ref)
 assert res_old_exp is None
 succ_line=json.dumps({"success":True,"bound":True,"agent_uuid":UUID,"client_session_id":CSID})
 ref_line=json.dumps({"success":False,"bound":False,"rebind_refused":True,"agent_uuid":UUID})
 for combo in(f"{succ_line}\n{ref_line}",f"{ref_line}\n{succ_line}"):
  assert she._parse_onboard_json_lines(combo)is None
  assert to._parse_valid_binding_json_lines(combo,allow_empty_csid=True,tool_hint="bind_session")is None
 pe_slot=f"{SLOT}-r29-partial-eof"
 pe_tr=_codex_rollout_path(tmp_path,"rollout-r29-peof.jsonl")
 _append(pe_tr,{"type":"session_meta","payload":{"id":pe_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-pe-1"}})
 pe_line_start=pe_tr.stat().st_size
 partial_prefix='{"type":"event_msg","payload":{"type":"agent_message","text":"'+("x"*(8*1024*1024+512))
 with pe_tr.open("ab")as fh:
  fh.write(partial_prefix.encode("utf-8"))
 inv_pe1,st_pe1=to.collect_codex_commands(str(pe_tr),{},slot=pe_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=4096)
 assert inv_pe1==[]
 assert st_pe1["scan_incomplete"]is False
 assert st_pe1["offset"]==pe_line_start
 with pe_tr.open("ab")as fh:
  fh.write(b'"}}\n')
 pe_cmd=_codex_cmd("pe-c1","pytest tests/test_after_oversized_eof.py -q",code=0,output="1 passed in 0.1s\n",thread_id=pe_slot,timestamp=t3_iso)
 pe_cmd["payload"]["turn_id"]="t-pe-1"
 _append(pe_tr,pe_cmd)
 inv_pe2,st_pe2=to.collect_codex_commands(str(pe_tr),st_pe1,slot=pe_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=4096)
 assert st_pe2["scan_incomplete"]is False
 assert[x["command"]["targets"]for x in inv_pe2]==[["tests/test_after_oversized_eof.py"]]
 for var_flag_cmd in('flag=--collect-only; pytest "$flag" tests/test_a.py',"pytest $EXTRA_FLAGS tests/test_a.py",'pytest --junitxml="$OUT" tests/test_a.py'):
  v_vf=to.classify_test_command(command=var_flag_cmd,output="ERROR collecting tests/test_a.py\n1 error in 0.1s\n",exit_code="2",slot="codex:r29:varflag",home=tmp_path,cwd="/workspace")
  assert v_vf["emit"]=="none",f"falsely emitted {var_flag_cmd}: {v_vf}"
def test_round30_first_stop_sidecar_unprobed_sidecar_unproven_identity_after_eviction_multiline_pretty_json_foreign_server_hint_inturn_eviction_lineage_and_linear_perf(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import time as _time
 from contextlib import contextmanager
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t1_iso=(now_dt-timedelta(seconds=35)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="34343434-1111-4222-8333-343434343434"
 real_state_lock=to._state_lock
 @ contextmanager
 def _failing_lock(*_a,** _kw):
  raise TimeoutError("simulated first-stop lock contention")
  yield
 fs_slot=f"{SLOT}-r30-first-sidecar"
 _seed_home_slot_cache(tmp_path,fs_slot,uuid=UUID,csid=CSID)
 fs_tr=_codex_rollout_path(tmp_path,"rollout-r30-first-sc.jsonl")
 fs_dis_cmd=_codex_cmd("fs-dis-1","pytest tests/test_first_stop_disabled.py -q",code=0,output="1 passed in 0.1s\n",thread_id=fs_slot,timestamp=t1_iso)
 fs_dis_cmd["payload"]["turn_id"]="t-fs-1"
 _append(fs_tr,{"type":"session_meta","payload":{"id":fs_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-fs-1"}},fs_dis_cmd)
 fs_payload=json.dumps({"session_id":fs_slot,"transcript_path":str(fs_tr)})
 assert not to.cursor_path(tmp_path,fs_slot,"codex").exists()
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 monkeypatch.setattr(to,"_state_lock",_failing_lock)
 assert(to.run(fs_payload,slot=fs_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 assert not to.cursor_path(tmp_path,fs_slot,"codex").exists()
 assert to._disabled_marker_path(to.cursor_path(tmp_path,fs_slot,"codex")).is_file()
 monkeypatch.setattr(to,"_state_lock",real_state_lock)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 fs_posts:list[dict]=[]
 assert(to.run(fs_payload,slot=fs_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(fs_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert fs_posts==[]
 up_slot=f"{SLOT}-r30-unprobed"
 _seed_home_slot_cache(tmp_path,up_slot,uuid=UUID,csid=CSID)
 up_tr=_codex_rollout_path(tmp_path,"rollout-r30-unprobed.jsonl")
 _append(up_tr,{"type":"session_meta","payload":{"id":up_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-up-1"}})
 up_payload=json.dumps({"session_id":up_slot,"transcript_path":str(up_tr)})
 assert(to.run(up_payload,slot=up_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_nothing_new")
 up_dis_cmd=_codex_cmd("up-dis-1","pytest tests/test_unprobed_disabled.py -q",code=0,output="1 passed in 0.1s\n",thread_id=up_slot,timestamp=t2_iso)
 up_dis_cmd["payload"]["turn_id"]="t-up-1"
 _append(up_tr,up_dis_cmd)
 missing_payload=json.dumps({"session_id":up_slot,"transcript_path":str(up_tr)+".missing"})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert(to.run(missing_payload,slot=up_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 _append(up_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-up-2"}})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 up_posts:list[dict]=[]
 assert(to.run(up_payload,slot=up_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(up_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert up_posts==[]
 ui_slot=f"{SLOT}-r30-unproven-id"
 _seed_home_slot_cache(tmp_path,ui_slot,uuid=UUID,csid=CSID)
 ui_brain,ui_tr=_trusted_agy_paths(tmp_path,monkeypatch,ui_slot)
 _append(ui_tr,{"step_index":1,"type":"USER_INPUT","user_input":"check"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-ev","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-unp","name":"mcp_unitares-governance_identity","args":{"client_session_id":CSID}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True})})
 ui_base={"conversationId":ui_slot,"artifactDirectoryPath":str(ui_brain)}
 she.record_agy_pretool_injection(ui_slot,call_id="sy-ev",tool="sync_state",csid=CSID)
 ui_cws={** ui_base,"toolCall":{"name":"mcp_unitares-governance_check_working_state","args":{}}}
 assert gci._decide_agy(ui_cws,json.dumps(ui_cws))=={"decision":"allow"}
 pretty_slot=f"{SLOT}-r30-pretty-json"
 _seed_home_slot_cache(tmp_path,pretty_slot,uuid=UUID,csid=CSID)
 pretty_tr=_codex_rollout_path(tmp_path,"rollout-r30-pretty.jsonl")
 pretty_cmd=_codex_cmd("pr-c1","pytest tests/test_after_pretty_foreign.py -q",code=0,output="1 passed in 0.1s\n",thread_id=pretty_slot,timestamp=t2_iso)
 pretty_cmd["payload"]["turn_id"]="t-pr-1"
 _append(pretty_tr,{"type":"session_meta","payload":{"id":pretty_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-pr-1"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":pretty_slot,"turn_id":"t-pr-1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-pretty-b","is_new":True},indent=2)}}},pretty_cmd)
 invs_pr,st_pr=to.collect_codex_commands(str(pretty_tr),{},slot=pretty_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_pr==[]
 assert st_pr["foreign_tainted"]is True
 assert(to._codex_driver_onboard_call_meta("mcp__unitares-governance__bind_session",{"client_session_id":CSID},server_hint="foreign-mock-server")is None)
 it_slot=f"{SLOT}-r30-inturn-lineage"
 _seed_home_slot_cache(tmp_path,it_slot,uuid=UUID,csid=CSID)
 it_brain,it_tr=_trusted_agy_paths(tmp_path,monkeypatch,it_slot)
 _append(it_tr,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-it","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 it_base={"conversationId":it_slot,"artifactDirectoryPath":str(it_brain)}
 she.record_agy_pretool_injection(it_slot,call_id="sy-it",tool="sync_state",csid=CSID)
 bad_parent_it={** it_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":uuid_b,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(bad_parent_it,json.dumps(bad_parent_it))["decision"]=="deny"
 bad_reason_it={** it_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(bad_reason_it,json.dumps(bad_reason_it))["decision"]=="deny"
 good_fresh_it={** it_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(good_fresh_it,json.dumps(good_fresh_it))=={"decision":"allow"}
 pf_slot=f"{SLOT}-r30-linear-perf"
 pf_brain,pf_tr=_trusted_agy_paths(tmp_path,monkeypatch,pf_slot)
 pf_rows:list[dict]=[{"step_index":1,"type":"USER_INPUT","user_input":"long turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m0","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}]
 p_step=4
 for i in range(1000):
  pf_rows.append({"step_index":p_step,"type":"PLANNER_RESPONSE","tool_calls":[{"id":f"s-{i}","name":"mcp_unitares-governance_sync_state","args":{}}]})
  pf_rows.append({"step_index":p_step+1,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"success":True,"verdict":"proceed"})})
  p_step+=2
 _append(pf_tr,*pf_rows)
 t_start=_time.monotonic()
 pf_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":pf_slot,"artifactDirectoryPath":str(pf_brain)},require_slot_bound=True)
 elapsed_pf=_time.monotonic()-t_start
 assert len(pf_info.candidates)==1
 assert pf_info.refusal_steps==()
 assert elapsed_pf<0.8
def test_round31_auto_onboard_cache_bound_at_same_session_eviction_rebind_gap_marker_generation_race_serialized_mcp_blocks_open_turn_disabled_late_completion_rejected_lineage_reason_and_failure_linear_perf(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import time as _time
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="45454545-1111-4222-8333-454545454545"
 for origin_kind in("harness_backstop","orchestrated_resume"):
  ao_slot=f"{SLOT}-r31-ao-{origin_kind}"
  _seed_home_slot_cache(tmp_path,ao_slot,uuid=uuid_b,csid=f"agent-ao-{origin_kind}",extra={"onboard_origin":origin_kind,"cache_bound_at":t3_iso})
  ao_brain,ao_tr=_trusted_agy_paths(tmp_path,monkeypatch,ao_slot)
  _append(ao_tr,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-old","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
  she.record_agy_pretool_injection(ao_slot,call_id="sy-old",tool="sync_state",csid=f"agent-ao-{origin_kind}")
  ao_base={"conversationId":ao_slot,"artifactDirectoryPath":str(ao_brain)}
  ao_bind,ao_state=gci._agy_effective_binding(ao_base,json.dumps(ao_base))
  assert ao_state=="live" and ao_bind["uuid"]==uuid_b
 ss_slot=f"{SLOT}-r31-same-rebind"
 ss_ws=tmp_path/"ss_ws"
 ss_ws.mkdir()
 _seed_home_slot_cache(tmp_path,ss_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ss_brain,ss_tr=_trusted_agy_paths(tmp_path,monkeypatch,ss_slot)
 _append(ss_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"})
 ss_payload={"conversationId":ss_slot,"artifactDirectoryPath":str(ss_brain),"workspacePaths":["/workspace"]}
 assert(to.run(json.dumps(ss_payload),slot=ss_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_nothing_new")
 _append(ss_tr,{"step_index":2,"type":"USER_INPUT","user_input":"turn 2"},{"step_index":3,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-ev1","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-gap","name":"run_command","args":{"CommandLine":"pytest tests/test_between_evict_and_rebind.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-re","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":8,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":9,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-post","name":"run_command","args":{"CommandLine":"pytest tests/test_after_same_rebind.py -q"}}]},{"step_index":10,"type":"GENERIC","status":"DONE","content":f"Created At: {t4_iso}\nCompleted At: {t4_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 she.record_agy_pretool_injection(ss_slot,call_id="sy-ev1",tool="sync_state",csid=CSID)
 assert she._recover_agy_identity_with_status(ss_payload,workspace=ss_ws,slot=ss_slot)==she._RECOVER_COMMITTED
 from _session_lookup import _slot_filename  # noqa: E402
 ss_cached=json.loads((tmp_path/".unitares"/_slot_filename(ss_slot)).read_text(encoding="utf-8"))
 assert ss_cached["bound_at"]==t3_iso
 ss_posts:list[dict]=[]
 assert(to.run(json.dumps(ss_payload),slot=ss_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ss_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in ss_posts]==[["tests/test_after_same_rebind.py"]]
 rc_slot=f"{SLOT}-r31-marker-race"
 _seed_home_slot_cache(tmp_path,rc_slot,uuid=UUID,csid=CSID)
 rc_tr=_codex_rollout_path(tmp_path,"rollout-r31-race.jsonl")
 rc_c1=_codex_cmd("rc-1","pytest tests/test_race_enabled.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rc_slot,timestamp=t1_iso)
 rc_c1["payload"]["turn_id"]="t-rc-1"
 _append(rc_tr,{"type":"session_meta","payload":{"id":rc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rc-1"}},rc_c1)
 rc_cpath=to.cursor_path(tmp_path,rc_slot,"codex")
 rc_payload=json.dumps({"session_id":rc_slot,"transcript_path":str(rc_tr)})
 newer_mid:list[str]=[]
 def _racing_sender(_u,_t,_b):
  rc_dis=_codex_cmd("rc-dis","pytest tests/test_race_disabled.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rc_slot,timestamp=t2_iso)
  rc_dis["payload"]["turn_id"]="t-rc-2"
  _append(rc_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rc-2"}},rc_dis)
  fp_new=to._probe_disabled_transcript_fingerprint(json.loads(rc_payload),slot=rc_slot,host="codex",home=tmp_path)
  newer_mid.append(to._write_disabled_sidecar(rc_cpath,fp_new))
  return "ok"
 assert(to.run(rc_payload,slot=rc_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=_racing_sender)=="sent")
 assert to._disabled_marker_path(rc_cpath).is_file()
 rc_posts2:list[dict]=[]
 assert(to.run(rc_payload,slot=rc_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rc_posts2.append(b),"ok")[1])=="skip_nothing_new")
 assert rc_posts2==[]
 ser_slot=f"{SLOT}-r31-ser-blocks"
 _seed_home_slot_cache(tmp_path,ser_slot,uuid=UUID,csid=CSID)
 ser_tr=_codex_rollout_path(tmp_path,"rollout-r31-ser.jsonl")
 ser_blocks_str=json.dumps([{"type":"text","text":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":"agent-ser-b","is_new":True})}])
 ser_cmd=_codex_cmd("ser-c1","pytest tests/test_after_serialized_blocks.py -q",code=0,output="1 passed in 0.1s\n",thread_id=ser_slot,timestamp=t2_iso)
 ser_cmd["payload"]["turn_id"]="t-ser-1"
 _append(ser_tr,{"type":"session_meta","payload":{"id":ser_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ser-1"}},{"type":"response_item","payload":{"type":"function_call","call_id":"fc-ser-1","name":"mcp__unitares-governance__start_session","arguments":json.dumps({"force_new":True})}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"function_call_output","call_id":"fc-ser-1","output":ser_blocks_str}},ser_cmd)
 invs_ser,st_ser=to.collect_codex_commands(str(ser_tr),{},slot=ser_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_ser==[]
 assert st_ser["foreign_tainted"]is True
 ot_slot=f"{SLOT}-r31-open-turn-dis"
 _seed_home_slot_cache(tmp_path,ot_slot,uuid=UUID,csid=CSID)
 ot_tr=_codex_rollout_path(tmp_path,"rollout-r31-ot.jsonl")
 _append(ot_tr,{"type":"session_meta","payload":{"id":ot_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-open-1"}})
 ot_payload=json.dumps({"session_id":ot_slot,"transcript_path":str(ot_tr)})
 assert(to.run(ot_payload,slot=ot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_nothing_new")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 _append(ot_tr,{"type":"event_msg","payload":{"type":"agent_message","text":"still in t-open-1"}})
 assert(to.run(ot_payload,slot=ot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 ot_late=_codex_cmd("ot-late-1","pytest tests/test_late_from_open_disabled_turn.py -q",code=0,output="1 passed in 0.1s\n",thread_id=ot_slot,timestamp=t3_iso)
 ot_late["payload"]["turn_id"]="t-open-1"
 _append(ot_tr,ot_late)
 ot_posts:list[dict]=[]
 assert(to.run(ot_payload,slot=ot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(ot_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert ot_posts==[]
 lr_slot=f"{SLOT}-r31-rej-reasons"
 _seed_home_slot_cache(tmp_path,lr_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t1_iso})
 lr_brain,_=_trusted_agy_paths(tmp_path,monkeypatch,lr_slot)
 lr_base={"conversationId":lr_slot,"artifactDirectoryPath":str(lr_brain)}
 for bad_mint_args in({"force_new":True,"parent_agent_id":UUID},{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"new_session"},{"force_new":True,"spawn_reason":"dispatch"},{"force_new":True,"spawn_reason":"dialectic_reviewer"}):
  bad_c={** lr_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":bad_mint_args}}
  assert gci._decide_agy(bad_c,json.dumps(bad_c))["decision"]=="deny"
 fl_slot=f"{SLOT}-r31-fail-perf"
 fl_brain,fl_tr=_trusted_agy_paths(tmp_path,monkeypatch,fl_slot)
 fl_rows:list[dict]=[{"step_index":1,"type":"USER_INPUT","user_input":"go"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m0","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}]
 f_step=4
 for i in range(1800):
  fl_rows.append({"step_index":f_step,"type":"PLANNER_RESPONSE","tool_calls":[{"id":f"f-{i}","name":"mcp_unitares-governance_sync_state","args":{}}]})
  fl_rows.append({"step_index":f_step+1,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":False,"error":"invalid argument"})})
  f_step+=2
 _append(fl_tr,*fl_rows)
 t_f0=_time.monotonic()
 fl_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":fl_slot,"artifactDirectoryPath":str(fl_brain)},require_slot_bound=True)
 elapsed_fl=_time.monotonic()-t_f0
 assert len(fl_info.candidates)==1
 assert fl_info.refusal_steps==()
 assert elapsed_fl<0.8
def test_round32_failed_mcp_envelopes_rejected_identity_eviction_turn1_eviction_lineage_append_only_sidecar_parallel_batch_refusal_retryable_post_after_optout_repeated_pkg_opts_and_unsafe_mode_stop_fallback(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from contextlib import contextmanager
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="56565656-1111-4222-8333-565656565656"
 uuid_unrelated="78787878-1111-4222-8333-787878787878"
 csid_b="agent-r32-b"
 nested_id={"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True}
 for failed_env in({"isError":True,"content":[{"type":"text","text":json.dumps(nested_id)}]},{"is_error":True,"structuredContent":nested_id},{"success":False,"result":nested_id},{"Err":{"content":[{"type":"text","text":json.dumps(nested_id)}]}}):
  raw_env=json.dumps(failed_env)
  assert she._parse_onboard_json_lines(raw_env)is None
  assert to._parse_valid_binding_json_lines(raw_env)is None
  assert to._extract_codex_tool_response_text(failed_env)==""
  assert to._extract_codex_tool_response_text(raw_env)==""
 fe_slot=f"{SLOT}-r32-failed-env"
 fe_ws=tmp_path/"fe_ws"
 fe_ws.mkdir()
 fe_brain,fe_tr=_trusted_agy_paths(tmp_path,monkeypatch,fe_slot)
 _append(fe_tr,{"step_index":1,"type":"USER_INPUT","user_input":"start"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-err","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"isError":True,"content":[{"type":"text","text":json.dumps(nested_id)}]})})
 fe_base={"conversationId":fe_slot,"artifactDirectoryPath":str(fe_brain)}
 assert gci._agy_effective_binding(fe_base,json.dumps(fe_base))==({},"none")
 assert she._recover_agy_identity_with_status(fe_base,workspace=fe_ws,slot=fe_slot)==she._RECOVER_NONE
 id_ev_slot=f"{SLOT}-r32-id-evict-agy"
 _seed_home_slot_cache(tmp_path,id_ev_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 id_ev_brain,id_ev_tr=_trusted_agy_paths(tmp_path,monkeypatch,id_ev_slot)
 _append(id_ev_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-rej","name":"mcp_unitares-governance_identity","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"p-ev","name":"run_command","args":{"CommandLine":"pytest tests/test_while_id_evicted.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-same-sec","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":8,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"p-after","name":"run_command","args":{"CommandLine":"pytest tests/test_after_same_sec_rebind.py -q"}}]},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 id_ev_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":id_ev_slot,"artifactDirectoryPath":str(id_ev_brain),"workspacePaths":["/workspace"]}),slot=id_ev_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(id_ev_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in id_ev_posts]==[["tests/test_after_same_sec_rebind.py"]]
 cdx_ev_slot=f"{SLOT}-r32-id-evict-codex"
 _seed_home_slot_cache(tmp_path,cdx_ev_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 cdx_ev_tr=_codex_rollout_path(tmp_path,"rollout-r32-id-evict.jsonl")
 cdx_c_ev=_codex_cmd("ce-1","pytest tests/test_codex_while_evicted.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cdx_ev_slot,timestamp=t2_iso)
 cdx_c_ev["payload"]["turn_id"]="t-ce-1"
 cdx_c_ok=_codex_cmd("ce-2","pytest tests/test_codex_after_rebind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cdx_ev_slot,timestamp=t2_iso)
 cdx_c_ok["payload"]["turn_id"]="t-ce-1"
 _append(cdx_ev_tr,{"type":"session_meta","payload":{"id":cdx_ev_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ce-1"}},{"type":"response_item","payload":{"type":"function_call","call_id":"fc-id-rej","name":"mcp__unitares-governance__identity","arguments":json.dumps({"client_session_id":CSID})}},{"type":"response_item","timestamp":t2_iso,"payload":{"type":"function_call_output","call_id":"fc-id-rej","output":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})}},cdx_c_ev,{"type":"response_item","payload":{"type":"function_call","call_id":"fc-bs-ok","name":"mcp__unitares-governance__bind_session","arguments":json.dumps({"client_session_id":CSID})}},{"type":"response_item","timestamp":t2_iso,"payload":{"type":"function_call_output","call_id":"fc-bs-ok","output":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})}},cdx_c_ok)
 cdx_ev_posts:list[dict]=[]
 assert(to.run(json.dumps({"session_id":cdx_ev_slot,"transcript_path":str(cdx_ev_tr)}),slot=cdx_ev_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(cdx_ev_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in cdx_ev_posts]==[["tests/test_codex_after_rebind.py"]]
 t1_slot=f"{SLOT}-r32-turn1-evict"
 t1_brain,t1_tr=_trusted_agy_paths(tmp_path,monkeypatch,t1_slot)
 _append(t1_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-t1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-t1-ev","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 t1_base={"conversationId":t1_slot,"artifactDirectoryPath":str(t1_brain)}
 t1_unrelated={** t1_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":uuid_unrelated,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(t1_unrelated,json.dumps(t1_unrelated))["decision"]=="deny"
 t1_valid_parent={** t1_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(t1_valid_parent,json.dumps(t1_valid_parent))=={"decision":"allow"}
 rb_slot=f"{SLOT}-r32-sidecar-rollback"
 _seed_home_slot_cache(tmp_path,rb_slot,uuid=UUID,csid=CSID)
 rb_tr=_codex_rollout_path(tmp_path,"rollout-r32-rb.jsonl")
 rb_dis_cmd=_codex_cmd("rb-dis","pytest tests/test_rb_disabled.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rb_slot,timestamp=t1_iso)
 rb_dis_cmd["payload"]["turn_id"]="t-rb-dis"
 _append(rb_tr,{"type":"session_meta","payload":{"id":rb_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rb-dis"}},rb_dis_cmd)
 rb_payload=json.dumps({"session_id":rb_slot,"transcript_path":str(rb_tr)})
 real_state_lock=to._state_lock
 @ contextmanager
 def _failing_lock(*_a,** _kw):
  raise TimeoutError("simulated lock timeout")
  yield
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 monkeypatch.setattr(to,"_state_lock",_failing_lock)
 assert(to.run(rb_payload,slot=rb_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 monkeypatch.setattr(to,"_state_lock",real_state_lock)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 rb_en_cmd=_codex_cmd("rb-en","pytest tests/test_rb_enabled_after_optout.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rb_slot,timestamp=t2_iso)
 rb_en_cmd["payload"]["turn_id"]="t-rb-en"
 _append(rb_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rb-en"}},rb_en_cmd)
 assert(to.run(rb_payload,slot=rb_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,_b:"retryable_failure")=="post_failed")
 rb_posts:list[dict]=[]
 assert(to.run(rb_payload,slot=rb_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rb_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in rb_posts]==[["tests/test_rb_enabled_after_optout.py"]]
 rb_dis2=_codex_cmd("rb-dis-2","pytest tests/test_rb_disabled_2.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rb_slot,timestamp=t3_iso)
 rb_dis2["payload"]["turn_id"]="t-rb-dis-2"
 _append(rb_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rb-dis-2"}},rb_dis2)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 monkeypatch.setattr(to,"_state_lock",_failing_lock)
 assert(to.run(rb_payload,slot=rb_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 monkeypatch.setattr(to,"_state_lock",real_state_lock)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 rb_posts2:list[dict]=[]
 assert(to.run(rb_payload,slot=rb_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rb_posts2.append(b),"ok")[1])=="skip_nothing_new")
 assert rb_posts2==[]
 pb_slot=f"{SLOT}-r32-parallel-batch"
 _seed_home_slot_cache(tmp_path,pb_slot,uuid=uuid_b,csid=csid_b,bound_at=t1_iso)
 pb_brain,pb_tr=_trusted_agy_paths(tmp_path,monkeypatch,pb_slot)
 _append(pb_tr,{"step_index":1,"type":"USER_INPUT","user_input":"switch and test"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sw-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}},{"id":"sy-a","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pb-t","name":"run_command","args":{"CommandLine":"pytest tests/test_b_after_parallel_switch.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 pb_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":pb_slot,"artifactDirectoryPath":str(pb_brain),"workspacePaths":["/workspace"]}),slot=pb_slot,agent_uuid=uuid_b,client_session_id=csid_b,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(pb_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in pb_posts]==[["tests/test_b_after_parallel_switch.py"]]
 m_db=to.extract_command_metadata("uv run --group db --group test pytest tests/test_pkg_groups.py",cwd="/workspace",require_cwd_for_scope=True)
 m_web=to.extract_command_metadata("uv run --group web --group test pytest tests/test_pkg_groups.py",cwd="/workspace",require_cwd_for_scope=True)
 assert m_db["scope_keys"]and m_web["scope_keys"]
 assert set(m_db["scope_keys"]).isdisjoint(set(m_web["scope_keys"]))
 v_fail_db=to.classify_test_command(command=m_db,output="FAILED tests/test_pkg_groups.py::test_one - assert 0\n1 failed in 0.2s\n",exit_code="1",slot="codex:r32:pkggroup",home=tmp_path,now=1000.0)
 assert v_fail_db["emit"]=="test_failed"
 v_pass_web=to.classify_test_command(command=m_web,output="1 passed in 0.2s\n",exit_code="0",slot="codex:r32:pkggroup",home=tmp_path,now=1015.0)
 assert v_pass_web["emit"]=="test_passed"
 assert v_pass_web["resolved_after_s"]is None
 v_pass_db=to.classify_test_command(command=m_db,output="1 passed in 0.2s\n",exit_code="0",slot="codex:r32:pkggroup",home=tmp_path,now=1025.0)
 assert v_pass_db["emit"]=="test_passed"
 assert v_pass_db["resolved_after_s"]==25.0
 um_slot=f"{SLOT}-r32-unsafe-mode"
 um_ws=tmp_path/"um_ws"
 um_ws.mkdir()
 um_brain,um_tr=_trusted_agy_paths(tmp_path,monkeypatch,um_slot)
 _append(um_tr,{"step_index":1,"type":"USER_INPUT","user_input":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-um","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})})
 um_tr.chmod(0o666)
 try:
  um_payload={"conversationId":um_slot,"artifactDirectoryPath":str(um_brain)}
  assert gci._agy_effective_binding(um_payload,json.dumps(um_payload))==({},"truncated")
  assert she._recover_agy_identity_with_status(um_payload,workspace=um_ws,slot=um_slot)==she._RECOVER_NONE
 finally:
  um_tr.chmod(0o600)
def test_round33_gap_rejection_retention_mixed_codex_mcp_refusal_agy_gov_deadline_hold_truncated_eviction_mint_deny_undated_refusal_backstop_codex_rewrite_list_shared_gid_and_sidecar_trimming(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="67676767-1111-4222-8333-676767676767"
 csid_b="agent-r33-b"
 cg_slot=f"{SLOT}-r33-codex-gap-rej"
 _seed_home_slot_cache(tmp_path,cg_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 cg_tr=_codex_rollout_path(tmp_path,"rollout-r33-cgap.jsonl")
 cg_ev_test=_codex_cmd("cg-ev-1","pytest tests/test_codex_gap_while_evicted.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cg_slot,timestamp=t2_iso)
 cg_ev_test["payload"]["turn_id"]="t-cg-1"
 cg_ok_test=_codex_cmd("cg-ok-1","pytest tests/test_codex_gap_after_rebind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cg_slot,timestamp=t4_iso)
 cg_ok_test["payload"]["turn_id"]="t-cg-1"
 _append(cg_tr,{"type":"session_meta","payload":{"id":cg_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cg-1"}},{"type":"response_item","payload":{"type":"function_call","call_id":"fc-gap-sy","name":"mcp__unitares-governance__sync_state","arguments":"{}"}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"function_call_output","call_id":"fc-gap-sy","output":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})}},cg_ev_test,{"type":"event_msg","payload":{"type":"agent_message","text":"x"*16384}},{"type":"response_item","payload":{"type":"function_call","call_id":"fc-gap-bs","name":"mcp__unitares-governance__bind_session","arguments":json.dumps({"client_session_id":CSID})}},{"type":"response_item","timestamp":t3_iso,"payload":{"type":"function_call_output","call_id":"fc-gap-bs","output":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})}},cg_ok_test)
 invs_cg,_=to.collect_codex_commands(str(cg_tr),{},slot=cg_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=4096)
 assert[x["command"]["targets"]for x in invs_cg]==[["tests/test_codex_gap_after_rebind.py"]]
 ag_slot=f"{SLOT}-r33-agy-gap-rej"
 _seed_home_slot_cache(tmp_path,ag_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ag_brain,ag_tr=_trusted_agy_paths(tmp_path,monkeypatch,ag_slot)
 _append(ag_tr,{"step_index":1,"type":"USER_INPUT","user_input":"large turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-ag-gap","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ag-ev","name":"run_command","args":{"CommandLine":"pytest tests/test_agy_gap_while_evicted.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":6,"type":"PLANNER_RESPONSE","content":"y"*16384},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-ag-gap","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":8,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":9,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ag-ok","name":"run_command","args":{"CommandLine":"pytest tests/test_agy_gap_after_rebind.py -q"}}]},{"step_index":10,"type":"GENERIC","status":"DONE","content":f"Created At: {t4_iso}\nCompleted At: {t4_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 invs_ag,_=to.collect_agy_commands({"conversationId":ag_slot,"artifactDirectoryPath":str(ag_brain),"workspacePaths":["/workspace"]},{},slot=ag_slot,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=4096)
 assert[x["command"]["targets"]for x in invs_ag]==[["tests/test_agy_gap_after_rebind.py"]]
 mx_slot=f"{SLOT}-r33-mixed-blocks"
 _seed_home_slot_cache(tmp_path,mx_slot,uuid=UUID,csid=CSID)
 mx_tr=_codex_rollout_path(tmp_path,"rollout-r33-mixed.jsonl")
 mx_cmd=_codex_cmd("mx-1","pytest tests/test_after_mixed_rebind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=mx_slot,timestamp=t3_iso)
 mx_cmd["payload"]["turn_id"]="t-mx-1"
 mixed_mcp_resp={"content":[{"type":"text","text":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"type":"text","text":json.dumps({"success":False,"bound":False,"rebind_refused":True,"agent_uuid":UUID})}]}
 _append(mx_tr,{"type":"session_meta","payload":{"id":mx_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-mx-1"}},{"type":"response_item","payload":{"type":"function_call","call_id":"fc-for","name":"mcp__unitares-governance__start_session","arguments":json.dumps({"force_new":True})}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"function_call_output","call_id":"fc-for","output":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}},{"type":"response_item","payload":{"type":"function_call","call_id":"fc-mixed","name":"mcp__unitares-governance__bind_session","arguments":json.dumps({"client_session_id":CSID})}},{"type":"response_item","timestamp":t2_iso,"payload":{"type":"function_call_output","call_id":"fc-mixed","output":mixed_mcp_resp}},mx_cmd)
 invs_mx,st_mx=to.collect_codex_commands(str(mx_tr),{},slot=mx_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_mx==[]
 assert st_mx["foreign_tainted"]is True
 gh_slot=f"{SLOT}-r33-gov-hold"
 _seed_home_slot_cache(tmp_path,gh_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gh_brain,gh_tr=_trusted_agy_paths(tmp_path,monkeypatch,gh_slot)
 _append(gh_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-hold","name":"mcp_unitares-governance_sync_state","args":{}}]})
 gh_payload={"conversationId":gh_slot,"artifactDirectoryPath":str(gh_brain),"workspacePaths":["/workspace"]}
 invs_gh1,st_gh1=to.collect_agy_commands(gh_payload,{},slot=gh_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_gh1==[]
 _append(gh_tr,{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-after-hold","name":"run_command","args":{"CommandLine":"pytest tests/test_after_interrupted_gov.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 she.record_agy_pretool_injection(gh_slot,call_id="sy-hold",tool="sync_state",csid=CSID)
 invs_gh2,st_gh2=to.collect_agy_commands(gh_payload,st_gh1,slot=gh_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_gh2==[]
 assert st_gh2["foreign_tainted"]is True
 tr_ev_slot=f"{SLOT}-r33-trunc-evict"
 _seed_home_slot_cache(tmp_path,tr_ev_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 tr_ev_brain,tr_ev_tr=_trusted_agy_paths(tmp_path,monkeypatch,tr_ev_slot)
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",4096)
 _append(tr_ev_tr,{"step_index":1,"type":"USER_INPUT","user_input":"huge turn"},{"step_index":2,"type":"PLANNER_RESPONSE","content":"z"*8192},{"step_index":3,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-tr-ev","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 tr_ev_base={"conversationId":tr_ev_slot,"artifactDirectoryPath":str(tr_ev_brain)}
 she.record_agy_pretool_injection(tr_ev_slot,call_id="sy-tr-ev",tool="sync_state",csid=CSID)
 for trunc_mint_args in({"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"},{"force_new":True}):
  tr_call={** tr_ev_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":trunc_mint_args}}
  assert gci._decide_agy(tr_call,json.dumps(tr_call))["decision"]=="deny"
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2*1024*1024)
 ud_slot=f"{SLOT}-r33-undated-ref"
 _seed_home_slot_cache(tmp_path,ud_slot,uuid=uuid_b,csid=csid_b,extra={"onboard_origin":"harness_backstop","cache_bound_at":t3_iso})
 ud_brain,ud_tr=_trusted_agy_paths(tmp_path,monkeypatch,ud_slot)
 _append(ud_tr,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-undated","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 ud_base={"conversationId":ud_slot,"artifactDirectoryPath":str(ud_brain)}
 she.record_agy_pretool_injection(ud_slot,call_id="sy-undated",tool="sync_state",csid=csid_b)
 assert gci._agy_effective_binding(ud_base,json.dumps(ud_base))==(json.loads((tmp_path/".unitares"/to._slot_filename(ud_slot)).read_text(encoding="utf-8")),"live")
 fake_st=os.stat_result((0o100664,1,1,1,os.getuid(),os.getuid()+999,0,0,0,0))
 assert she._is_group_writable_to_others(fake_st)is True
 assert to._codex_governance_call_sent_csid("mcp__unitares-governance__store_finding",{})==(True,"",False)
 assert to._codex_governance_call_sent_csid("mcp__unitares-governance__use_tool",{"tool_name":"sync_state","arguments":{}})==(True,"",False)
 assert to._codex_governance_call_sent_csid("mcp__unitares-governance__sync_state",{})==(True,"",True)
 trim_slot=f"{SLOT}-r33-sidecar-trim"
 _seed_home_slot_cache(tmp_path,trim_slot,uuid=UUID,csid=CSID)
 trim_tr=_codex_rollout_path(tmp_path,"rollout-r33-trim.jsonl")
 _append(trim_tr,{"type":"session_meta","payload":{"id":trim_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-tr-1"}})
 trim_payload=json.dumps({"session_id":trim_slot,"transcript_path":str(trim_tr)})
 trim_cpath=to.cursor_path(tmp_path,trim_slot,"codex")
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 for _ in range(5):
  assert(to.run(trim_payload,slot=trim_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 assert not to._disabled_marker_path(trim_cpath).exists()
def test_round34_unreadable_sidecar_fail_closed_agy_rotation_workspace_change_rejected_successor_re_eviction_truncated_rejected_cache_mint_deny_conflicting_structured_content_codex_rewrite_import_and_expected_failure_induced(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import shutil
 from contextlib import contextmanager
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="89898989-1111-4222-8333-898989898989"
 csid_b="agent-r34-b"
 sc_slot=f"{SLOT}-r34-sidecar-lock-err"
 _seed_home_slot_cache(tmp_path,sc_slot,uuid=UUID,csid=CSID)
 sc_tr=_codex_rollout_path(tmp_path,"rollout-r34-scerr.jsonl")
 sc_dis_cmd=_codex_cmd("sc-dis-1","pytest tests/test_sc_disabled_never_upload.py -q",code=0,output="1 passed in 0.1s\n",thread_id=sc_slot,timestamp=t1_iso)
 sc_dis_cmd["payload"]["turn_id"]="t-sc-1"
 _append(sc_tr,{"type":"session_meta","payload":{"id":sc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-sc-1"}},sc_dis_cmd)
 sc_payload=json.dumps({"session_id":sc_slot,"transcript_path":str(sc_tr)})
 real_state_lock=to._state_lock
 real_sidecar_lock=to._disabled_sidecar_lock
 @ contextmanager
 def _failing_lock(*_a,** _kw):
  raise TimeoutError("simulated lock timeout")
  yield
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 monkeypatch.setattr(to,"_state_lock",_failing_lock)
 assert(to.run(sc_payload,slot=sc_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path)=="skip_disabled")
 monkeypatch.setattr(to,"_state_lock",real_state_lock)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 monkeypatch.setattr(to,"_disabled_sidecar_lock",_failing_lock)
 sc_posts:list[dict]=[]
 assert(to.run(sc_payload,slot=sc_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(sc_posts.append(b),"ok")[1])=="ledger_error")
 assert sc_posts==[]
 monkeypatch.setattr(to,"_disabled_sidecar_lock",real_sidecar_lock)
 assert(to.run(sc_payload,slot=sc_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(sc_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert sc_posts==[]
 ar_slot=f"{SLOT}-r34-agy-rot-ws"
 _seed_home_slot_cache(tmp_path,ar_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ar_brain,ar_tr=_trusted_agy_paths(tmp_path,monkeypatch,ar_slot)
 _append(ar_tr,{"step_index":1,"type":"USER_INPUT","user_input":"disabled run"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ar-c1","name":"run_command","args":{"CommandLine":"pytest tests/test_agy_rot_disabled.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert(to.run(json.dumps({"conversationId":ar_slot,"artifactDirectoryPath":str(ar_brain),"workspacePaths":["/workspace-old"]}),slot=ar_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_disabled")
 ar_tmp_copy=ar_tr.parent/"transcript.jsonl.rot"
 shutil.copyfile(ar_tr,ar_tmp_copy)
 os.replace(ar_tmp_copy,ar_tr)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 ar_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":ar_slot,"artifactDirectoryPath":str(ar_brain),"workspacePaths":["/workspace-new"]}),slot=ar_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ar_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert ar_posts==[]
 ab_slot=f"{SLOT}-r34-rej-a-to-rej-b"
 ab_ws=tmp_path/"ab_ws"
 ab_ws.mkdir()
 _seed_home_slot_cache(tmp_path,ab_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t0_iso})
 ab_brain,ab_tr=_trusted_agy_paths(tmp_path,monkeypatch,ab_slot)
 _append(ab_tr,{"step_index":1,"type":"USER_INPUT","user_input":"recover then evict"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-succ-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-ev-b","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 ab_base={"conversationId":ab_slot,"artifactDirectoryPath":str(ab_brain)}
 she.record_agy_pretool_injection(ab_slot,call_id="sy-ev-b",tool="sync_state",csid=csid_b)
 assert she._recover_agy_identity_with_status(ab_base,workspace=ab_ws,slot=ab_slot)==she._RECOVER_COMMITTED
 ab_cached=json.loads((tmp_path/".unitares"/to._slot_filename(ab_slot)).read_text(encoding="utf-8"))
 assert ab_cached["uuid"]==uuid_b
 assert ab_cached["prior_process"]is True
 assert ab_cached["prior_process_reason"]=="server_rejected"
 assert ab_cached["rejected_binding"]==f"{uuid_b}:{csid_b}"
 tr_rej_slot=f"{SLOT}-r34-trunc-prior-rej"
 _seed_home_slot_cache(tmp_path,tr_rej_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t0_iso})
 tr_rej_brain,tr_rej_tr=_trusted_agy_paths(tmp_path,monkeypatch,tr_rej_slot)
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",4096)
 _append(tr_rej_tr,{"step_index":1,"type":"USER_INPUT","user_input":"huge turn on rejected cache"},{"step_index":2,"type":"PLANNER_RESPONSE","content":"q"*8192})
 tr_rej_base={"conversationId":tr_rej_slot,"artifactDirectoryPath":str(tr_rej_brain)}
 for tr_rej_args in({"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"},{"force_new":True}):
  tr_rej_call={** tr_rej_base,"toolCall":{"name":"mcp_unitares-governance_start_session","args":tr_rej_args}}
  assert gci._decide_agy(tr_rej_call,json.dumps(tr_rej_call))["decision"]=="deny"
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2*1024*1024)
 for contra_env in({"structuredContent":{"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True},"content":[{"type":"text","text":json.dumps({"success":False,"refused":True,"agent_uuid":uuid_b})}]},{"structuredContent":{"success":False,"refused":True,"agent_uuid":uuid_b},"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}]}):
  raw_contra=json.dumps(contra_env)
  assert she._parse_onboard_json_lines(raw_contra)is None
  assert to._parse_valid_binding_json_lines(raw_contra)is None
  assert to._extract_codex_tool_response_text(contra_env)==""
 assert set(to._CODEX_AUTO_INJECT_TOOLS)==set(gci.CODEX_REWRITE_SUFFIXES)
 assert to._codex_governance_call_sent_csid("mcp__unitares-governance__record_result",{})==(True,"",False)
 assert to._codex_governance_call_sent_csid("mcp__unitares-governance__list_tools",{})==(True,"",True)
 assert to._codex_governance_call_sent_csid("mcp__unitares-governance__sync_state",{"agent_id":"a1"})==(True,"",False)
 for ind_cmd in("pytest tests/test_demo.py -q # expected failure","pytest tests/test_demo.py -q # expecting failure"):
  v_ind=to.classify_test_command(command=ind_cmd,output="FAILED tests/test_demo.py::test_x - assert 0\n1 failed in 0.1s\n",exit_code="1",slot="codex:r34:induced",home=tmp_path,cwd="/workspace")
  assert v_ind["emit"]=="none" and v_ind["kind"]=="induced"
def test_round35_legacy_identity_csid_rotation_bare_identity_trunc_guard_stepless_gov_batch_cache_bound_at_refusal_cutoff_conflicting_identities_wrapped_argv_induced_pending_bare_identity_zsh_path_and_multi_summary_nonzero(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 csid_b="agent-r35-b"
 aba_slot=f"{SLOT}-r35-aba-rot"
 _seed_home_slot_cache(tmp_path,aba_slot,uuid=UUID,csid=CSID,bound_at=t1_iso)
 aba_brain,aba_tr=_trusted_agy_paths(tmp_path,monkeypatch,aba_slot)
 _append(aba_tr,{"step_index":1,"type":"USER_INPUT","user_input":"rotate"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-b","name":"mcp_unitares-governance_identity","args":{"resume":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"resumed":True,"agent_uuid":UUID,"client_session_id":csid_b})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-b","name":"run_command","args":{"CommandLine":"pytest tests/test_under_b.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-a","name":"mcp_unitares-governance_identity","args":{"resume":True}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"resumed":True,"agent_uuid":UUID,"client_session_id":CSID})},{"step_index":8,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-a","name":"run_command","args":{"CommandLine":"pytest tests/test_back_on_a.py -q"}}]},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 aba_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":aba_slot,"artifactDirectoryPath":str(aba_brain),"workspacePaths":["/workspace"]}),slot=aba_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(aba_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in aba_posts]==[["tests/test_back_on_a.py"]]
 bi_tr_slot=f"{SLOT}-r35-bare-id-trunc"
 _seed_home_slot_cache(tmp_path,bi_tr_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 bi_tr_brain,bi_tr_tr=_trusted_agy_paths(tmp_path,monkeypatch,bi_tr_slot)
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",4096)
 _append(bi_tr_tr,{"step_index":1,"type":"USER_INPUT","user_input":"huge"},{"step_index":2,"type":"PLANNER_RESPONSE","content":"w"*8192},{"step_index":3,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-ev","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 bi_base={"conversationId":bi_tr_slot,"artifactDirectoryPath":str(bi_tr_brain)}
 for bi_call in({** bi_base,"toolCall":{"name":"mcp_unitares-governance_identity","args":{}}},{** bi_base,"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"identity","arguments":{}}}}):
  assert gci._decide_agy(bi_call,json.dumps(bi_call))["decision"]=="deny"
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2*1024*1024)
 sl_slot=f"{SLOT}-r35-stepless-gov"
 _seed_home_slot_cache(tmp_path,sl_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 sl_brain,sl_tr=_trusted_agy_paths(tmp_path,monkeypatch,sl_slot)
 _append(sl_tr,{"type":"USER_INPUT","user_input":"stepless"},{"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-sl","name":"mcp_unitares-governance_sync_state","args":{}},{"id":"rc-sl","name":"run_command","args":{"CommandLine":"echo hi"}}]},{"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 sl_base={"conversationId":sl_slot,"artifactDirectoryPath":str(sl_brain)}
 assert gci._agy_effective_binding(sl_base,json.dumps(sl_base))[1]=="live"
 hb_slot=f"{SLOT}-r35-hb-ref-cutoff"
 _seed_home_slot_cache(tmp_path,hb_slot,uuid=UUID,csid=CSID,extra={"onboard_origin":"harness_backstop","cache_bound_at":t2_iso})
 hb_brain,hb_tr=_trusted_agy_paths(tmp_path,monkeypatch,hb_slot)
 _append(hb_tr,{"step_index":1,"type":"USER_INPUT","user_input":"open blocked turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-old-hb","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-hb-ok","name":"run_command","args":{"CommandLine":"pytest tests/test_hb_after_auto_onboard.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 hb_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":hb_slot,"artifactDirectoryPath":str(hb_brain),"workspacePaths":["/workspace"]}),slot=hb_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(hb_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in hb_posts]==[["tests/test_hb_after_auto_onboard.py"]]
 conflict_succ=json.dumps({"structuredContent":{"success":True,"agent_uuid":UUID,"client_session_id":"agent-one","is_new":True},"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-two","is_new":True})}]})
 assert she._parse_onboard_json_lines(conflict_succ)is None
 assert to._parse_valid_binding_json_lines(conflict_succ)is None
 v_env_ind=to.classify_test_command(command=["env","bash","-c","pytest tests/test_one.py # expected failure"],output="FAILED tests/test_one.py::test_one - assert 0\n1 failed in 0.1s\n",exit_code="1",slot="codex:r35:envargv",home=tmp_path,cwd="/workspace")
 assert v_env_ind["emit"]=="none" and v_env_ind["kind"]=="induced"
 pb_live_slot=f"{SLOT}-r35-pending-bare-live"
 _seed_home_slot_cache(tmp_path,pb_live_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 pb_live_brain,pb_live_tr=_trusted_agy_paths(tmp_path,monkeypatch,pb_live_slot)
 _append(pb_live_tr,{"step_index":1,"type":"USER_INPUT","user_input":"parallel bare identity"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-bare","name":"mcp_unitares-governance_identity","args":{}},{"id":"sy-sib","name":"mcp_unitares-governance_sync_state","args":{}}]})
 pb_sib_call={"conversationId":pb_live_slot,"artifactDirectoryPath":str(pb_live_brain),"toolCall":{"id":"sy-sib","name":"mcp_unitares-governance_sync_state","args":{}}}
 pb_sib_out=gci._decide_agy(pb_sib_call,json.dumps(pb_sib_call))
 assert pb_sib_out["decision"]=="allow"
 assert pb_sib_out["overwrite"]["client_session_id"]==CSID
 for zpath_cmd in("path=/tmp/evil pytest tests/test_a.py","path=/tmp/evil; pytest tests/test_a.py","export path=/tmp/evil && pytest tests/test_a.py","env path=/tmp/evil pytest tests/test_a.py"):
  v_zp=to.classify_test_command(command=zpath_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r35:zpath",home=tmp_path,cwd="/workspace")
  assert v_zp["emit"]=="none",f"falsely trusted {zpath_cmd}: {v_zp}"
 v_multi_nz=to.classify_test_command(command="pytest -s --cov-fail-under=90 tests/test_meta.py",output="1 failed in 0.02s\n5 passed in 0.40s\n",exit_code="1",slot="codex:r35:multinz",home=tmp_path,cwd="/workspace")
 assert v_multi_nz["emit"]=="none" and v_multi_nz["kind"]=="ambiguous_output"
def test_round36_codex_multi_repr_conflict_idle_eviction_commit_foreign_lineage_eviction_taint_rotated_incomplete_disabled_oversized_error_envelope_bound_identity_csid_regex_perf_quoted_token_comments_and_codex_symlink(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
 import os
 import time
 import governance_call_inject as gci  # type: ignore
 import stop_hook_event as she  # type: ignore
 foreign_uuid="22222222-2222-4222-8222-222222222222"
 t1_iso="2026-12-25T12:00:00+00:00"
 t2_iso="2026-12-25T12:00:01+00:00"
 consistent_mcp={"structuredContent":{"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True},"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}]}
 conflicting_mcp={"structuredContent":{"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True},"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":foreign_uuid,"client_session_id":"agent-foreign","is_new":True})}]}
 assert(to._parse_valid_binding_json_lines(to._extract_codex_tool_response_text(consistent_mcp),tool_hint="start_session")is not None)
 assert(to._parse_valid_binding_json_lines(to._extract_codex_tool_response_text(conflicting_mcp),tool_hint="start_session")is None)
 assert(to._parse_valid_binding_json_lines(to._extract_codex_tool_response_text(json.dumps(conflicting_mcp)),tool_hint="start_session")is None)
 idle_live_disk={"uuid":UUID,"client_session_id":CSID,"prior_process":False,"slot":SLOT,"bound_at":t1_iso}
 idle_evict_slot=f"{SLOT}-r36-idle-evict"
 idle_evict_brain,idle_evict_tr=_trusted_agy_paths(tmp_path,monkeypatch,idle_evict_slot)
 _append(idle_evict_tr,{"step_index":1,"type":"USER_INPUT","user_input":"resume after idle"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"b-same","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-ev","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 she.record_agy_pretool_injection(idle_evict_slot,call_id="sy-ev",tool="sync_state",csid=CSID)
 ie_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":idle_evict_slot,"artifactDirectoryPath":str(idle_evict_brain)})
 ie_res,_=she.resolve_agy_turn_candidates(ie_info.candidates,current={** idle_live_disk,"slot":idle_evict_slot},inherited=True,slot=idle_evict_slot,refusal_steps=ie_info.refusal_steps)
 assert ie_res is not None
 assert ie_res["prior_process"]is True
 assert ie_res["prior_process_reason"]=="server_rejected"
 explicit_idle_refs=[{** r,"explicit_sent_csid":CSID}for r in ie_info.refusal_steps]
 ie_direct,_=she.resolve_agy_turn_candidates([],current={** idle_live_disk,"slot":idle_evict_slot},inherited=True,slot=idle_evict_slot,refusal_steps=explicit_idle_refs)
 assert ie_direct is not None
 assert ie_direct["prior_process"]is True
 assert ie_direct["prior_process_reason"]=="server_rejected"
 fk_rej_resp={"uuid":foreign_uuid,"client_session_id":"agent-fk-rej","_is_new":True,"_positive_mint":True,"_lineage_rejected":True}
 _,fk_tainted,fk_seen,fk_conf=to._apply_slot_binding_event(fk_rej_resp,tool="start_session",prior_seen_uuid=f"{UUID}:{CSID}|evicted",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert fk_tainted is True and fk_conf is False
 assert fk_seen.endswith("|evicted")
 unproven_leg={"uuid":UUID,"client_session_id":CSID,"_is_new":False,"_positive_mint":False,"_server_proven_identity":False,"_explicitly_unproven":False,"_non_binding":False}
 _,post_leg_tainted,post_leg_seen,post_leg_conf=to._apply_slot_binding_event(unproven_leg,tool="identity",prior_seen_uuid=fk_seen,target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=fk_tainted,legacy_identity_resume=True)
 assert post_leg_tainted is True and post_leg_conf is False and post_leg_seen.endswith("|evicted")
 rot_slot="codex-r36-rot-inc"
 rot_home=tmp_path/"r36_rot_home"
 rot_sess_dir=rot_home/".codex"/"sessions"
 rot_sess_dir.mkdir(parents=True)
 rot_tr_1=rot_sess_dir/"rot1.jsonl"
 rot_tr_2=rot_sess_dir/"rot2.jsonl"
 for r_tr,msg in((rot_tr_1,"old disabled"),(rot_tr_2,"rewritten disabled")):
  _append(r_tr,{"type":"session_meta","payload":{"id":rot_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-dis"}},{"type":"response_item","payload":{"type":"function_call","name":"exec_command","call_id":"c-dis","arguments":json.dumps({"cmd":f"pytest tests/test_dis.py -q # {msg}","workdir":"/workspace"})}},{"type":"response_item","payload":{"type":"function_call_output","call_id":"c-dis","output":"Process exited with code 0\nOutput:\n1 passed in 0.1s\n"}})
 inc_prev_state={"schema_version":to.SCHEMA_VERSION,"inode":os.stat(rot_tr_1).st_ino,"device":os.stat(rot_tr_1).st_dev,"offset":0,"disabled_skip_until_offset":os.stat(rot_tr_1).st_size,"disabled_scan_incomplete":True,"disabled_file_size":os.stat(rot_tr_1).st_size,"disabled_tail_sha256":"deadbeef"*4}
 rot_res=to.collect_codex_commands(str(rot_tr_2),inc_prev_state,slot=rot_slot,home=rot_home)
 assert rot_res is not None
 rot_invs,rot_next=rot_res
 assert rot_invs==[]
 assert rot_next["disabled_skip_until_offset"]==os.stat(rot_tr_2).st_size
 ag_rot_slot=f"{SLOT}-r36-agy-rot-inc"
 ag_rot_brain,ag_rot_tr1=_trusted_agy_paths(tmp_path,monkeypatch,ag_rot_slot)
 _append(ag_rot_tr1,{"step_index":1,"type":"USER_INPUT","user_input":"disabled run"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_ag_dis.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 old_ag_ino=os.stat(ag_rot_tr1).st_ino
 ag_rot_tmp=ag_rot_tr1.parent/"transcript.jsonl.new"
 _append(ag_rot_tmp,{"step_index":1,"type":"USER_INPUT","user_input":"compacted disabled run"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_ag_dis.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 os.replace(ag_rot_tmp,ag_rot_tr1)
 assert os.stat(ag_rot_tr1).st_ino!=old_ag_ino
 ag_rot_res=to.collect_agy_commands({"conversationId":ag_rot_slot,"artifactDirectoryPath":str(ag_rot_brain)},{"schema_version":to.SCHEMA_VERSION,"inode":old_ag_ino,"device":os.stat(ag_rot_tr1).st_dev,"offset":0,"disabled_skip_until_offset":200,"disabled_scan_incomplete":True,"disabled_file_size":200,"disabled_tail_sha256":"cafebabe"*4},slot=ag_rot_slot)
 assert ag_rot_res is not None
 ag_rot_invs,ag_rot_next=ag_rot_res
 assert ag_rot_invs==[]
 assert ag_rot_next["disabled_skip_until_offset"]==os.stat(ag_rot_tr1).st_size
 big_failed_env=json.dumps({"isError":True,"padding":"x"*620000,"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}]})
 assert she._parse_onboard_json_lines(big_failed_env)is None
 assert to._parse_valid_binding_json_lines(big_failed_env)is None
 sib_bound_resp=json.dumps({"success":True,"bound":True,"bound_identity":{"agent_uuid":UUID,"client_session_id":"agent-sibling-b"}})
 parsed_sib_bind=she._parse_onboard_json_lines(sib_bound_resp,fallback_csid=CSID,allow_bound_identity=True)
 assert parsed_sib_bind is not None
 assert parsed_sib_bind["client_session_id"]=="agent-sibling-b"
 assert parsed_sib_bind["_non_binding"]is True
 assert parsed_sib_bind["_explicitly_unproven"]is True
 assert parsed_sib_bind["_bound_ok"]is False
 assert(she._parse_onboard_json_lines(json.dumps({"success":True,"bound":True,"bound_identity":{"agent_uuid":UUID,"client_session_id":123}}),fallback_csid=CSID,allow_bound_identity=True)is None)
 assert(she._parse_onboard_json_lines(json.dumps({"success":True,"bound":True,"client_session_id":CSID,"bound_identity":{"agent_uuid":UUID,"client_session_id":"agent-sibling-b"}}),fallback_csid=CSID,allow_bound_identity=True)is None)
 blank_flood_out=("\n"*16000)+"1 passed in 0.10s\n"
 t0=time.perf_counter()
 v_flood=to.classify_test_command(command="pytest tests/test_perf.py -q",output=blank_flood_out,exit_code="0",slot="codex:r36:perf",home=tmp_path,cwd="/workspace")
 elapsed_s=time.perf_counter()-t0
 assert v_flood["emit"]=="test_passed" and v_flood["passed"]==1
 assert elapsed_s<0.15,f"expected linear-time summary scan, took {elapsed_s:.3f}s"
 assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" # prod\n')=="abc"
 assert to._parse_token_from_env_text("export UNITARES_OPERATOR_TOKEN='abc#123' # prod\n")=="abc#123"
 assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="unterminated\n')==""
 assert to._parse_token_from_env_text('UNITARES_OPERATOR_TOKEN="abc" garbage\n')==""
 sym_home=tmp_path/"sym_user_home"
 sym_home.mkdir()
 dotfiles_codex=tmp_path/"dotfiles_codex"
 (dotfiles_codex/"sessions").mkdir(parents=True)
 os.chmod(dotfiles_codex,0o700)
 os.chmod(dotfiles_codex/"sessions",0o700)
 (sym_home/".codex").symlink_to(dotfiles_codex)
 sym_tx=sym_home/".codex"/"sessions"/"sym_sess.jsonl"
 _append(sym_tx,{"type":"session_meta","payload":{"id":"sym-slot","cwd":"/workspace"}})
 os.chmod(sym_tx,0o600)
 sym_fd=to._open_trusted_codex_jsonl_fd(str(sym_tx),home=sym_home)
 assert sym_fd is not None
 os.close(sym_fd)
def test_round37_conflicting_csid_empty_fallback_truncated_failure_envelope_and_spill_precedence_disabled_renumber_and_stepless_shift_pending_recovery_mint_idle_eviction_guard_unscoped_idle_refusal_and_wrapped_argv_var_redirect(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
 import os
 import governance_call_inject as gci  # type: ignore
 import stale_binding as sb  # type: ignore
 import stop_hook_event as she  # type: ignore
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 uuid_b="22222222-2222-4222-8222-222222222222"
 uuid_c="33333333-3333-4333-8333-333333333333"
 t0_iso="2026-12-25T11:59:00+00:00"
 t1_iso="2026-12-25T12:00:00+00:00"
 t2_iso="2026-12-25T12:00:01+00:00"
 host_anchor=sb.current_host_process_anchor()
 c1_slot="codex-r37-csid-conflict"
 c1_home=tmp_path/"r37_c1_home"
 c1_sess=c1_home/".codex"/"sessions"
 c1_sess.mkdir(parents=True)
 c1_tx=c1_sess/"c1.jsonl"
 _append(c1_tx,{"type":"session_meta","payload":{"id":c1_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t1"}},{"type":"response_item","payload":{"type":"function_call","name":"mcp__unitares-governance__identity","arguments":json.dumps({"resume":True}),"call_id":"2"}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"function_call_output","call_id":"2","output":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"b","resumed":True})}},{"type":"response_item","payload":{"type":"function_call","name":"mcp__unitares-governance__bind_session","arguments":json.dumps({"client_session_id":"a"}),"call_id":"4"}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"function_call_output","call_id":"4","output":json.dumps({"bound":True,"success":True,"agent_uuid":UUID,"client_session_id":"a","bound_identity":{"agent_uuid":UUID,"client_session_id":"b"}})}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":c1_slot,"turn_id":"t1","item":{"type":"CommandExecution","id":"test-c1","status":"completed","command":"pytest tests/test_api.py","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}})
 os.chmod(c1_tx,0o600)
 c1_res=to.collect_codex_commands(str(c1_tx),{},slot=c1_slot,home=c1_home,target_agent_uuid=UUID,target_client_session_id="a")
 assert c1_res is not None
 c1_invs,c1_st=c1_res
 assert c1_invs==[]
 assert c1_st["foreign_tainted"]is True
 truncated_err_json=('{"isError": true, "structuredContent": '+json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})+', "content": [{"type": "text", "text": "truncated mid-string...')
 assert she._parse_onboard_json_lines(truncated_err_json)is None
 assert to._parse_valid_binding_json_lines(truncated_err_json)is None
 sp_slot=f"{SLOT}-r37-spill-auth"
 sp_brain,sp_tr=_trusted_agy_paths(tmp_path,monkeypatch,sp_slot)
 sp_dir=sp_brain/".system_generated"/"steps"/"3"
 sp_dir.mkdir(parents=True)
 sp_file=sp_dir/"output.txt"
 sp_file.write_text(json.dumps({"isError":True,"structuredContent":{"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True}}),encoding="utf-8")
 os.chmod(sp_file,0o600)
 sp_entry={"step_index":3,"type":"GENERIC","status":"DONE","content":(f"The tool's output was truncated. You can find the full output in a file at file://{sp_file}.\n\n"+json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True}))}
 assert she._extract_onboard_response_from_generic(sp_entry,str(sp_tr))is None
 assert to._extract_valid_agy_binding_response(sp_entry,str(sp_tr))is None
 for mode in("renumbered","stepless_shifted"):
  d3_slot=f"{SLOT}-r37-dis-{mode}"
  _seed_home_slot_cache(tmp_path,d3_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
  d3_brain,d3_tr=_trusted_agy_paths(tmp_path,monkeypatch,d3_slot)
  if mode=="renumbered":
   _append(d3_tr,{"step_index":1,"type":"USER_INPUT","user_input":"disabled"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_d3.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
  else:
   _append(d3_tr,{"type":"USER_INPUT","user_input":"short"},{"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_d3.py -q"}}]},{"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
  d3_payload=json.dumps({"conversationId":d3_slot,"artifactDirectoryPath":str(d3_brain),"workspacePaths":["/workspace"]})
  monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
  assert to.run(d3_payload,slot=d3_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_disabled"
  d3_new=d3_tr.parent/"transcript.jsonl.rewritten"
  if mode=="renumbered":
   _append(d3_new,{"step_index":10,"type":"USER_INPUT","user_input":"disabled"},{"step_index":11,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_d3.py -q"}}]},{"step_index":12,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
  else:
   _append(d3_new,{"type":"USER_INPUT","user_input":"much longer shifted prefix padding"},{"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_d3.py -q"}}]},{"step_index":None,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
  os.replace(d3_new,d3_tr)
  monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
  d3_posts:list[dict]=[]
  assert(to.run(d3_payload,slot=d3_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(d3_posts.append(b),"ok")[1])=="skip_nothing_new")
  assert d3_posts==[]
  if mode=="renumbered":
   _append(d3_tr,{"step_index":13,"type":"USER_INPUT","user_input":"enabled turn"},{"step_index":14,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c2","name":"run_command","args":{"CommandLine":"pytest tests/test_d3_after.py -q"}}]},{"step_index":15,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
   assert(to.run(d3_payload,slot=d3_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(d3_posts.append(b),"ok")[1])=="sent")
   assert len(d3_posts)==1 and d3_posts[0]["detail"]["targets"]==["tests/test_d3_after.py"]
 p4_slot=f"{SLOT}-r37-pending-rec"
 _seed_home_slot_cache(tmp_path,p4_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t0_iso})
 p4_brain,p4_tr=_trusted_agy_paths(tmp_path,monkeypatch,p4_slot)
 p4_args={"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}
 _append(p4_tr,{"step_index":1,"type":"USER_INPUT","user_input":"recover now"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"rec-1","name":"mcp_unitares-governance_start_session","args":p4_args}]})
 p4_call={"conversationId":p4_slot,"artifactDirectoryPath":str(p4_brain),"toolCall":{"id":"rec-1","name":"mcp_unitares-governance_start_session","args":p4_args}}
 assert gci._decide_agy(p4_call,json.dumps(p4_call))["decision"]=="allow"
 p4_wrong_parent={"conversationId":p4_slot,"artifactDirectoryPath":str(p4_brain),"toolCall":{"id":"rec-1","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":uuid_c,"spawn_reason":"explicit"}}}
 p4_wrong_out=gci._decide_agy(p4_wrong_parent,json.dumps(p4_wrong_parent))
 assert p4_wrong_out["decision"]=="deny"
 assert "does not match the evicted slot owner" in p4_wrong_out["reason"]
 assert she._recover_agy_identity_with_status({"conversationId":p4_slot,"artifactDirectoryPath":str(p4_brain)},workspace=tmp_path,slot=p4_slot)==she._RECOVER_INCONCLUSIVE
 monkeypatch.setattr("binding_activity.is_idle",lambda*_a,** _kw:True)
 idle6_slot=f"{SLOT}-r37-idle-unscoped"
 _seed_home_slot_cache(tmp_path,idle6_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 idle6_brain,idle6_tr=_trusted_agy_paths(tmp_path,monkeypatch,idle6_slot)
 _append(idle6_tr,{"step_index":1,"type":"USER_INPUT","user_input":"unscoped sync on idle"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-unscoped","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"error_code":"IDENTITY_REQUIRED"})})
 idle6_ws=tmp_path/"idle6_ws"
 idle6_ws.mkdir()
 assert(she._recover_agy_identity_with_status({"conversationId":idle6_slot,"artifactDirectoryPath":str(idle6_brain)},workspace=idle6_ws,slot=idle6_slot)==she._RECOVER_NONE)
 idle6_disk=json.loads((tmp_path/".unitares"/to._slot_filename(idle6_slot)).read_text(encoding="utf-8"))
 assert idle6_disk.get("prior_process")is not True
 idle5_slot=f"{SLOT}-r37-idle-explicit-evict"
 _seed_home_slot_cache(tmp_path,idle5_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 idle5_brain,idle5_tr=_trusted_agy_paths(tmp_path,monkeypatch,idle5_slot)
 _append(idle5_tr,{"step_index":1,"type":"USER_INPUT","user_input":"explicit csid on idle"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-exp","name":"mcp_unitares-governance_sync_state","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 bad_parent_call={"conversationId":idle5_slot,"artifactDirectoryPath":str(idle5_brain),"toolCall":{"id":"m-bad-p","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":uuid_c,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(bad_parent_call,json.dumps(bad_parent_call))["decision"]=="deny"
 good_parent_call={"conversationId":idle5_slot,"artifactDirectoryPath":str(idle5_brain),"toolCall":{"id":"m-good-p","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(good_parent_call,json.dumps(good_parent_call))["decision"]=="allow"
 assert uuid_b!=uuid_c
 for argv_redir_cmd in(["env","bash","-c","OUT=tests/test_x.py; pytest tests/test_a.py 2>$OUT"],["env","OUT=tests/test_x.py","bash","-c","pytest tests/test_a.py 2>$OUT"]):
  v_ar=to.classify_test_command(command=argv_redir_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r37:argv-redir",home=tmp_path,cwd="/workspace")
  assert v_ar["emit"]=="none",f"falsely emitted {argv_redir_cmd}: {v_ar}"
def test_round38_idless_pending_batch_handoff_ordinary_file_uri_spilled_refusal_contradictory_assurance_order_explicit_rejection_under_foreign_taint_same_pair_fallback_bind_cutoff_and_repeated_post_enable_test(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
 import os
 import governance_call_inject as gci  # type: ignore
 import stale_binding as sb  # type: ignore
 import stop_hook_event as she  # type: ignore
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 uuid_b="22222222-2222-4222-8222-222222222222"
 csid_b="agent-r38-b"
 t0_iso="2026-12-25T11:59:00+00:00"
 t1_iso="2026-12-25T12:00:00+00:00"
 t2_iso="2026-12-25T12:00:01+00:00"
 t3_iso="2026-12-25T12:00:02+00:00"
 host_anchor=sb.current_host_process_anchor()
 idless_live_slot=f"{SLOT}-r38-idless-handoff"
 _seed_home_slot_cache(tmp_path,idless_live_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 idless_brain,idless_tr=_trusted_agy_paths(tmp_path,monkeypatch,idless_live_slot)
 _append(idless_tr,{"step_index":1,"type":"USER_INPUT","user_input":"handoff"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}},{"name":"mcp_unitares-governance_sync_state","args":{}}]})
 idless_sync_call={"conversationId":idless_live_slot,"artifactDirectoryPath":str(idless_brain),"toolCall":{"name":"mcp_unitares-governance_sync_state","args":{}}}
 idless_sync_out=gci._decide_agy(idless_sync_call,json.dumps(idless_sync_call))
 assert idless_sync_out=={"decision":"allow"}
 assert "overwrite" not in idless_sync_out
 idless_rej_slot=f"{SLOT}-r38-idless-rec"
 _seed_home_slot_cache(tmp_path,idless_rej_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t0_iso})
 idless_rej_brain,idless_rej_tr=_trusted_agy_paths(tmp_path,monkeypatch,idless_rej_slot)
 _append(idless_rej_tr,{"step_index":1,"type":"USER_INPUT","user_input":"idless recover"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}]})
 idless_rec_call={"conversationId":idless_rej_slot,"artifactDirectoryPath":str(idless_rej_brain),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}
 assert gci._decide_agy(idless_rec_call,json.dumps(idless_rec_call))["decision"]=="allow"
 uri_slot=f"{SLOT}-r38-file-uri"
 uri_brain,uri_tr=_trusted_agy_paths(tmp_path,monkeypatch,uri_slot)
 uri_entry={"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True,"workspace":"file:///workspace/project"})}
 parsed_uri_she=she._extract_onboard_response_from_generic(uri_entry,str(uri_tr))
 parsed_uri_to=to._extract_valid_agy_binding_response(uri_entry,str(uri_tr))
 assert parsed_uri_she is not None and parsed_uri_she["uuid"]==uuid_b
 assert parsed_uri_to is not None and parsed_uri_to["uuid"]==uuid_b
 sp_ref_slot=f"{SLOT}-r38-spilled-refusal"
 _seed_home_slot_cache(tmp_path,sp_ref_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 sp_ref_brain,sp_ref_tr=_trusted_agy_paths(tmp_path,monkeypatch,sp_ref_slot)
 sp_ref_dir=sp_ref_brain/".system_generated"/"steps"/"3"
 sp_ref_dir.mkdir(parents=True)
 sp_ref_file=sp_ref_dir/"output.txt"
 sp_ref_file.write_text(json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"}),encoding="utf-8")
 os.chmod(sp_ref_file,0o600)
 _append(sp_ref_tr,{"step_index":1,"type":"USER_INPUT","user_input":"spilled refusal"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-sp","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":f"The tool's output was truncated. You can find the full output in a file at file://{sp_ref_file}."},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-sp","name":"run_command","args":{"CommandLine":"pytest tests/test_sp_ref.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 she.record_agy_pretool_injection(sp_ref_slot,call_id="sy-sp",tool="sync_state",csid=CSID)
 sp_ref_payload={"conversationId":sp_ref_slot,"artifactDirectoryPath":str(sp_ref_brain),"workspacePaths":["/workspace"]}
 sp_ref_col=to.collect_agy_commands(sp_ref_payload,{},slot=sp_ref_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert sp_ref_col is not None
 sp_ref_invs,sp_ref_st=sp_ref_col
 assert sp_ref_invs==[]
 assert sp_ref_st["foreign_tainted"]is True
 assert sp_ref_st["seen_bound_uuid"].endswith("|evicted")
 sp_ref_ws=tmp_path/"sp_ref_ws"
 sp_ref_ws.mkdir()
 assert she._recover_agy_identity_with_status(sp_ref_payload,workspace=sp_ref_ws,slot=sp_ref_slot)==she._RECOVER_COMMITTED
 sp_ref_disk=json.loads((tmp_path/".unitares"/to._slot_filename(sp_ref_slot)).read_text(encoding="utf-8"))
 assert sp_ref_disk["prior_process"]is True and sp_ref_disk["prior_process_reason"]=="server_rejected"
 strong_obj={"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True,"identity_assurance":{"tier":"strong","caller_proven":True}}
 weak_obj={"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True,"identity_assurance":{"tier":"weak","caller_proven":False,"proof_origin":"server_inferred"}}
 for first_o,second_o in((strong_obj,weak_obj),(weak_obj,strong_obj)):
  merged_text=f"{json.dumps(first_o)}\n{json.dumps(second_o)}"
  m_she=she._parse_onboard_json_lines(merged_text)
  m_to=to._parse_valid_binding_json_lines(merged_text,tool_hint="identity")
  assert m_she is not None and m_she["_explicitly_unproven"]is True and m_she["_server_proven_identity"]is False
  assert m_to is not None and m_to["_explicitly_unproven"]is True and m_to["_server_proven_identity"]is False
  _,aft_taint,aft_seen,aft_conf=to._apply_slot_binding_event(m_to,tool="identity",prior_seen_uuid=f"{UUID}:{CSID}|evicted",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True,legacy_identity_resume=True)
  assert aft_taint is True and aft_conf is False and aft_seen.endswith("|evicted")
 c5_slot="codex-r38-evict-under-foreign"
 c5_home=tmp_path/"r38_c5_home"
 c5_sess=c5_home/".codex"/"sessions"
 c5_sess.mkdir(parents=True)
 c5_tx=c5_sess/"c5.jsonl"
 _append(c5_tx,{"type":"session_meta","payload":{"id":c5_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-c5"}},{"type":"response_item","payload":{"type":"function_call","name":"mcp__unitares-governance__start_session","arguments":json.dumps({"force_new":True}),"call_id":"m-b"}},{"type":"response_item","timestamp":t1_iso,"payload":{"type":"function_call_output","call_id":"m-b","output":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}},{"type":"response_item","payload":{"type":"function_call","name":"mcp__unitares-governance__sync_state","arguments":json.dumps({"client_session_id":CSID}),"call_id":"rej-a"}},{"type":"response_item","timestamp":t2_iso,"payload":{"type":"function_call_output","call_id":"rej-a","output":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})}},{"type":"response_item","payload":{"type":"function_call","name":"mcp__unitares-governance__identity","arguments":json.dumps({"resume":True}),"call_id":"echo-a"}},{"type":"response_item","timestamp":t2_iso,"payload":{"type":"function_call_output","call_id":"echo-a","output":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True})}},{"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":c5_slot,"turn_id":"t-c5","item":{"type":"CommandExecution","id":"cmd-c5","status":"completed","command":"pytest tests/test_c5.py","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}})
 os.chmod(c5_tx,0o600)
 c5_res=to.collect_codex_commands(str(c5_tx),{},slot=c5_slot,home=c5_home,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert c5_res is not None
 c5_invs,c5_st=c5_res
 assert c5_invs==[]
 assert c5_st["foreign_tainted"]is True and c5_st["seen_bound_uuid"].endswith("|evicted")
 fb6_slot=f"{SLOT}-r38-fb-cutoff"
 fb6_brain,fb6_tr=_trusted_agy_paths(tmp_path,monkeypatch,fb6_slot)
 _append(fb6_tr,{"step_index":1,"type":"USER_INPUT","user_input":"old bind and refusal before T3"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"b-t1","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-t2","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 fb6_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":fb6_slot,"artifactDirectoryPath":str(fb6_brain)})
 t3_cache={"uuid":UUID,"client_session_id":CSID,"prior_process":False,"slot":fb6_slot,"bound_at":t3_iso}
 assert(she.resolve_agy_turn_candidates(fb6_info.candidates,current=t3_cache,inherited=False,slot=fb6_slot,refusal_steps=fb6_info.refusal_steps)[0]is None)
 rep7_slot=f"{SLOT}-r38-repeat-after-enable"
 _seed_home_slot_cache(tmp_path,rep7_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 rep7_brain,rep7_tr=_trusted_agy_paths(tmp_path,monkeypatch,rep7_slot)
 same_out="Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"
 _append(rep7_tr,{"step_index":1,"type":"USER_INPUT","user_input":"disabled run"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-dis","name":"run_command","args":{"CommandLine":"pytest tests/test_rep.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","created_at":t1_iso,"completed_at":t1_iso,"content":same_out})
 rep7_payload=json.dumps({"conversationId":rep7_slot,"artifactDirectoryPath":str(rep7_brain),"workspacePaths":["/workspace"]})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert to.run(rep7_payload,slot=rep7_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_disabled"
 _append(rep7_tr,{"step_index":4,"type":"USER_INPUT","user_input":"enabled repeat"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-en","name":"run_command","args":{"CommandLine":"pytest tests/test_rep.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","created_at":t2_iso,"completed_at":t2_iso,"content":same_out})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 rep7_posts:list[dict]=[]
 assert(to.run(rep7_payload,slot=rep7_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rep7_posts.append(b),"ok")[1])=="sent")
 assert len(rep7_posts)==1 and rep7_posts[0]["detail"]["targets"]==["tests/test_rep.py"]
def test_round39_cross_host_identity_mint_inplace_disabled_rewrite_evicted_bind_session_proof_successful_search_quoting_refusal_older_rotation_cutoff_and_replay_idempotence_unreadable_onboard_spill_and_same_batch_live_reconfirm(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
 import os
 import governance_call_inject as gci  # type: ignore
 import stale_binding as sb  # type: ignore
 import stop_hook_event as she  # type: ignore
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 uuid_b="22222222-2222-4222-8222-222222222222"
 csid_b="agent-r39-b"
 csid_c="agent-r39-c"
 t0_iso="2026-12-25T11:59:00+00:00"
 t1_iso="2026-12-25T12:00:00+00:00"
 t2_iso="2026-12-25T12:00:01+00:00"
 t3_iso="2026-12-25T12:00:02+00:00"
 host_anchor=sb.current_host_process_anchor()
 ch_slot=f"{SLOT}-r39-cross-host-id"
 mismatched_rej={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":"pid:999999:other-host","rejected_at":t0_iso,"schema_version":2,"slot":ch_slot}
 _seed_home_slot_cache(tmp_path,ch_slot,uuid=UUID,csid=CSID,extra=mismatched_rej)
 ch_brain,_=_trusted_agy_paths(tmp_path,monkeypatch,ch_slot)
 ch_base={"conversationId":ch_slot,"artifactDirectoryPath":str(ch_brain)}
 for id_tc in({"name":"mcp_unitares-governance_identity","args":{}},{"name":"mcp_unitares-governance_identity","args":{"force_new":True}},{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"identity","arguments":{}}},{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"identity","arguments":{"force_new":True}}}):
  ch_payload={** ch_base,"toolCall":id_tc}
  assert gci._decide_agy(ch_payload,json.dumps(ch_payload))["decision"]=="deny"
 fk_id_created=she._parse_onboard_json_lines(json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"identity_status":"created"}))
 assert fk_id_created is not None
 fk_id_created["_step_bound_at"]=t1_iso
 assert(she.resolve_agy_turn_candidates([(fk_id_created,{"tool":"identity"})],current=mismatched_rej,inherited=True,slot=ch_slot)[0]is None)
 ip_slot=f"{SLOT}-r39-inplace-rewrite"
 _seed_home_slot_cache(tmp_path,ip_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ip_brain,ip_tr=_trusted_agy_paths(tmp_path,monkeypatch,ip_slot)
 _append(ip_tr,{"step_index":1,"type":"USER_INPUT","user_input":"short"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_ip_dis.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 orig_ino=os.stat(ip_tr).st_ino
 ip_payload=json.dumps({"conversationId":ip_slot,"artifactDirectoryPath":str(ip_brain),"workspacePaths":["/workspace"]})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert to.run(ip_payload,slot=ip_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_disabled"
 rewritten_lines=[json.dumps({"step_index":1,"type":"USER_INPUT","user_input":"p"*1024}),json.dumps({"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_ip_dis.py -q"}}]}),json.dumps({"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})]
 with open(ip_tr,"w",encoding="utf-8")as fh:
  fh.write("\n".join(rewritten_lines)+"\n")
 assert os.stat(ip_tr).st_ino==orig_ino
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 ip_posts:list[dict]=[]
 assert(to.run(ip_payload,slot=ip_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ip_posts.append(b),"ok")[1])=="skip_nothing_new")
 assert ip_posts==[]
 unproven_bind_echo=to._parse_valid_binding_json_lines(json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID}),fallback_csid=CSID,tool_hint="bind_session")
 assert unproven_bind_echo is not None and unproven_bind_echo["_bound_ok"]is False
 _,ub_taint,ub_seen,ub_conf=to._apply_slot_binding_event(unproven_bind_echo,tool="bind_session",prior_seen_uuid=f"{UUID}:{CSID}|evicted",target_agent_uuid=UUID,target_client_session_id=CSID,prior_tainted=True)
 assert ub_taint is True and ub_conf is False and ub_seen.endswith("|evicted")
 quoted_refusal=json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})
 ssm_slot=f"{SLOT}-r39-ssm-quote"
 _seed_home_slot_cache(tmp_path,ssm_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ssm_brain,ssm_tr=_trusted_agy_paths(tmp_path,monkeypatch,ssm_slot)
 ssm_mcp_resp=json.dumps({"content":[{"type":"text","text":json.dumps({"success":True,"results":[{"summary":"past note","content":quoted_refusal,"text":quoted_refusal}],"result":{"detail":quoted_refusal}})}]})
 _append(ssm_tr,{"step_index":1,"type":"USER_INPUT","user_input":"search memory"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ssm-1","name":"mcp_unitares-governance_search_shared_memory","args":{"query":"stale"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":ssm_mcp_resp},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ssm","name":"run_command","args":{"CommandLine":"pytest tests/test_after_ssm.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 ssm_payload={"conversationId":ssm_slot,"artifactDirectoryPath":str(ssm_brain),"workspacePaths":["/workspace"]}
 ssm_ws=tmp_path/"ssm_ws"
 ssm_ws.mkdir()
 assert she._recover_agy_identity_with_status(ssm_payload,workspace=ssm_ws,slot=ssm_slot)==she._RECOVER_NONE
 ssm_col=to.collect_agy_commands(ssm_payload,{},slot=ssm_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert ssm_col is not None and len(ssm_col[0])==1 and ssm_col[1]["foreign_tainted"]is False
 rot5_slot=f"{SLOT}-r39-rot-replay"
 rot5_brain,rot5_tr=_trusted_agy_paths(tmp_path,monkeypatch,rot5_slot)
 _append(rot5_tr,{"step_index":1,"type":"USER_INPUT","user_input":"rotate, reject, recover"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"r1","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":csid_b}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID,"client_session_id":csid_b})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-r","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":quoted_refusal})
 she.record_agy_pretool_injection(rot5_slot,call_id="sy-r",tool="sync_state",csid=csid_b)
 rot5_info_partial=she._inspect_current_turn_agy_onboards_internal({"conversationId":rot5_slot,"artifactDirectoryPath":str(rot5_brain)})
 newer_t3_cache={"uuid":UUID,"client_session_id":csid_c,"prior_process":False,"slot":rot5_slot,"bound_at":t3_iso,"eviction_seq":1}
 assert(she.resolve_agy_turn_candidates(rot5_info_partial.candidates,current=newer_t3_cache,inherited=False,slot=rot5_slot,refusal_steps=rot5_info_partial.refusal_steps)[0]is None)
 _append(rot5_tr,{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"r3","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":csid_c}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID,"client_session_id":csid_c})})
 rot5_info_full=she._inspect_current_turn_agy_onboards_internal({"conversationId":rot5_slot,"artifactDirectoryPath":str(rot5_brain)})
 first_commit,_=she.resolve_agy_turn_candidates(rot5_info_full.candidates,current={"uuid":UUID,"client_session_id":CSID,"prior_process":False,"slot":rot5_slot,"bound_at":t0_iso},inherited=False,slot=rot5_slot,refusal_steps=rot5_info_full.refusal_steps)
 assert first_commit is not None and first_commit["client_session_id"]==csid_c and first_commit["eviction_seq"]==1
 replay_commit,replay_matched=she.resolve_agy_turn_candidates(rot5_info_full.candidates,current=first_commit,inherited=False,slot=rot5_slot,refusal_steps=rot5_info_full.refusal_steps)
 assert replay_commit is None and replay_matched is True
 us_slot=f"{SLOT}-r39-unreadable-spill"
 us_brain,us_tr=_trusted_agy_paths(tmp_path,monkeypatch,us_slot)
 missing_spill=us_brain/".system_generated"/"steps"/"3"/"output.txt"
 us_first_call={"conversationId":us_slot,"artifactDirectoryPath":str(us_brain),"toolCall":{"id":"m-sp-1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(us_first_call,json.dumps(us_first_call))["decision"]=="allow"
 _append(us_tr,{"step_index":1,"type":"USER_INPUT","user_input":"mint with missing spill"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-sp-1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":f"The tool's output was truncated. You can find the full output in a file at file://{missing_spill}."})
 us_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":us_slot,"artifactDirectoryPath":str(us_brain)})
 assert us_info.corrupt_or_gapped is True and us_info.failed_attempts==[]
 us_second_call={"conversationId":us_slot,"artifactDirectoryPath":str(us_brain),"toolCall":{"id":"m-sp-2","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(us_second_call,json.dumps(us_second_call))["decision"]=="deny"
 sb7_slot=f"{SLOT}-r39-same-batch-reconfirm"
 sb7_brain,sb7_tr=_trusted_agy_paths(tmp_path,monkeypatch,sb7_slot)
 _append(sb7_tr,{"step_index":1,"type":"USER_INPUT","user_input":"same batch reconfirm + sync"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-a","name":"mcp_unitares-governance_identity","args":{"client_session_id":CSID}},{"id":"sy-a","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True,"identity_assurance":{"tier":"strong","caller_proven":True}})},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":quoted_refusal})
 sb7_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":sb7_slot,"artifactDirectoryPath":str(sb7_brain)})
 sb7_res,sb7_matched=she.resolve_agy_turn_candidates(sb7_info.candidates,current={"uuid":UUID,"client_session_id":CSID,"prior_process":False,"slot":sb7_slot,"bound_at":t0_iso},inherited=False,slot=sb7_slot,refusal_steps=sb7_info.refusal_steps)
 assert sb7_res is None and sb7_matched is True
 assert host_anchor
def test_round40_partial_eof_pretool_pytest_ini_output_dest_sanitized_agy_slot_step_gap_recovery_ambiguous_workspaces_readonly_gov_spill_and_withheld_ledger_rotation(tmp_path:Path,monkeypatch:pytest.MonkeyPatch)->None:
 import os
 import governance_call_inject as gci  # type: ignore
 from _session_lookup import _extract_slot  # type: ignore
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 t0_iso="2026-12-25T11:59:00+00:00"
 t1_iso="2026-12-25T12:00:00+00:00"
 t2_iso="2026-12-25T12:00:01+00:00"
 pe_slot=f"{SLOT}-r40-partial-eof"
 _seed_home_slot_cache(tmp_path,pe_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 pe_brain,pe_tr=_trusted_agy_paths(tmp_path,monkeypatch,pe_slot)
 _append(pe_tr,{"step_index":1,"type":"USER_INPUT","user_input":"partial"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-p","name":"mcp_unitares-governance_sync_state","args":{}}]})
 with open(pe_tr,"ab")as fh:
  fh.write(b'{"step_index": 3, "type": "GENERIC", "content": "{\\"refused\\": true')
 pe_call={"conversationId":pe_slot,"artifactDirectoryPath":str(pe_brain),"toolCall":{"name":"mcp_unitares-governance_sync_state","args":{}}}
 pe_out=gci._decide_agy(pe_call,json.dumps(pe_call))
 assert pe_out=={"decision":"allow"}and "overwrite" not in pe_out
 for ini_cmd in("pytest -o log_file=tests/test_log.py tests/test_a.py","pytest --override-ini=log_file=tests/test_log.py tests/test_a.py"):
  v_ini=to.classify_test_command(command=ini_cmd,output="1 passed in 0.1s\n",exit_code="0",slot="codex:r40:ini-write",home=tmp_path,cwd="/workspace")
  assert v_ini["emit"]=="none",f"falsely emitted {ini_cmd}: {v_ini}"
 raw_dot_cid="session.123"
 canon_dot_slot=_extract_slot(json.dumps({"conversationId":raw_dot_cid}))
 assert canon_dot_slot=="session_123"
 _seed_home_slot_cache(tmp_path,canon_dot_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 dot_brain,dot_tr=_trusted_agy_paths(tmp_path,monkeypatch,raw_dot_cid)
 _append(dot_tr,{"step_index":1,"type":"USER_INPUT","user_input":"punctuated cid"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-dot","name":"run_command","args":{"CommandLine":"pytest tests/test_dot_slot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 dot_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":raw_dot_cid,"artifactDirectoryPath":str(dot_brain),"workspacePaths":["/workspace"]}),slot=canon_dot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(dot_posts.append(b),"ok")[1])=="sent")
 assert len(dot_posts)==1 and dot_posts[0]["detail"]["targets"]==["tests/test_dot_slot.py"]
 gap_slot=f"{SLOT}-r40-step-gap"
 _seed_home_slot_cache(tmp_path,gap_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gap_brain,gap_tr=_trusted_agy_paths(tmp_path,monkeypatch,gap_slot)
 _append(gap_tr,{"step_index":1,"type":"USER_INPUT","user_input":"turn 1 clean"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c1","name":"run_command","args":{"CommandLine":"pytest tests/test_t1.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 gap_payload=json.dumps({"conversationId":gap_slot,"artifactDirectoryPath":str(gap_brain),"workspacePaths":["/workspace"]})
 gap_posts:list[dict]=[]
 assert to.run(gap_payload,slot=gap_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(gap_posts.append(b),"ok")[1])=="sent"
 assert len(gap_posts)==1
 _append(gap_tr,{"step_index":4,"type":"USER_INPUT","user_input":"turn 2 gapped"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c2","name":"run_command","args":{"CommandLine":"pytest tests/test_t2_gapped.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert to.run(gap_payload,slot=gap_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(gap_posts.append(b),"ok")[1])=="skip_nothing_new"
 _append(gap_tr,{"step_index":8,"type":"USER_INPUT","user_input":"turn 3 clean"},{"step_index":9,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c3","name":"run_command","args":{"CommandLine":"pytest tests/test_t3_clean.py -q"}}]},{"step_index":10,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert to.run(gap_payload,slot=gap_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(gap_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in gap_posts]==[["tests/test_t1.py"],["tests/test_t3_clean.py"]]
 mw_slot=f"{SLOT}-r40-multi-ws"
 _seed_home_slot_cache(tmp_path,mw_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 mw_brain,mw_tr=_trusted_agy_paths(tmp_path,monkeypatch,mw_slot)
 _append(mw_tr,{"step_index":1,"type":"USER_INPUT","user_input":"multi ws"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-mw","name":"run_command","args":{"CommandLine":".venv/bin/pytest tests/test_mw.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 mw_posts:list[dict]=[]
 assert(to.run(json.dumps({"conversationId":mw_slot,"artifactDirectoryPath":str(mw_brain),"workspacePaths":["/tmp/x","/repo"]}),slot=mw_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(mw_posts.append(b),"ok")[1])=="withheld")
 assert mw_posts==[]
 ro_sp_slot=f"{SLOT}-r40-ro-spill"
 _seed_home_slot_cache(tmp_path,ro_sp_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ro_sp_brain,ro_sp_tr=_trusted_agy_paths(tmp_path,monkeypatch,ro_sp_slot)
 missing_ro=ro_sp_brain/".system_generated"/"steps"/"3"/"output.txt"
 _append(ro_sp_tr,{"step_index":1,"type":"USER_INPUT","user_input":"search spill"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ssm","name":"mcp_unitares-governance_search_shared_memory","args":{"query":"q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":f"The tool's output was truncated. You can find the full output in a file at file://{missing_ro}."},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ro","name":"run_command","args":{"CommandLine":"pytest tests/test_after_ro_spill.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 ro_col=to.collect_agy_commands({"conversationId":ro_sp_slot,"artifactDirectoryPath":str(ro_sp_brain),"workspacePaths":["/workspace"]},{},slot=ro_sp_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert ro_col is not None and len(ro_col[0])==1 and ro_col[1]["foreign_tainted"]is False
 monkeypatch.setattr(to,"MAX_WITHHELD_LEDGER_BYTES",128)
 w_path=to._analysis_dir(tmp_path)/"outcome-tracker-withheld.jsonl"
 for idx_w in range(4):
  to._append_withheld_ledger(home=tmp_path,agent_uuid=UUID,host="codex",verdict={"runner":"pytest","kind":"ambiguous_compound","suppress_reason":f"r-{idx_w}","targets":[]})
 assert w_path.exists()and Path(f"{w_path}.1").exists()
def test_round41_unreadable_onboard_spill_taint_same_second_rejection_replay_csidless_repr_conflict_idle_rebind_activation_samesize_rewrite_fp_multiline_quote_heredoc_pretool_inject_receipt_and_dotted_disabled_probe(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from contextlib import contextmanager
 from datetime import datetime,timedelta,timezone
 import binding_activity as ba  # noqa: E402
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 from _session_lookup import resolve_proof_session_file  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 monkeypatch.chdir(tmp_path)
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_whole=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_micro_late=(now_dt-timedelta(seconds=20)).replace(microsecond=960000).isoformat()
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="91919191-1111-4222-8333-919191919191"
 sp_ob_slot=f"{SLOT}-r41-spill-ob"
 _seed_home_slot_cache(tmp_path,sp_ob_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 sp_ob_brain,sp_ob_tr=_trusted_agy_paths(tmp_path,monkeypatch,sp_ob_slot)
 missing_ob=sp_ob_brain/".system_generated"/"steps"/"3"/"output.txt"
 _append(sp_ob_tr,{"step_index":1,"type":"USER_INPUT","user_input":"switch"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-sp","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_whole,"content":f"The tool's output was truncated. You can find the full output in a file at file://{missing_ob}."},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-sp","name":"run_command","args":{"CommandLine":"pytest tests/test_after_unreadable_ob.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 sp_col=to.collect_agy_commands({"conversationId":sp_ob_slot,"artifactDirectoryPath":str(sp_ob_brain),"workspacePaths":["/workspace"]},{},slot=sp_ob_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert sp_col is not None and sp_col[0]==[]and sp_col[1]["foreign_tainted"]is True
 rej_late={"uuid":UUID,"client_session_id":CSID,"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t1_micro_late,"schema_version":2,"slot":SLOT}
 fb_bind=she._parse_onboard_json_lines(json.dumps({"success":True,"bound":True,"agent_uuid":UUID}),fallback_csid=CSID,allow_bound_identity=True)
 assert fb_bind is not None
 fb_bind["_step_bound_at"]=t1_whole
 fb_bind["_trusted_transcript"]=True
 fb_bind["_slot_bound_transcript"]=True
 assert she.resolve_agy_turn_candidates([(fb_bind,{"tool":"bind_session"})],current=rej_late,inherited=True,slot=SLOT)[0]is None
 in_turn_ref=[{"turn_seq":1,"batch_id":1,"objs":[{"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"}],"explicit_sent_csid":CSID,"auto_injects_csid":False,"step_at":t1_micro_late}]
 fb_in_turn={** fb_bind,"_turn_seq":2,"_batch_id":2}
 live_cur={"uuid":UUID,"client_session_id":CSID,"prior_process":False,"schema_version":2,"slot":SLOT,"bound_at":t0_iso}
 in_turn_ok,_=she.resolve_agy_turn_candidates([(fb_in_turn,{"tool":"bind_session"})],current=live_cur,inherited=False,slot=SLOT,refusal_steps=in_turn_ref)
 assert in_turn_ok is not None and in_turn_ok["prior_process"]is False
 contradictory_mcp=json.dumps({"structuredContent":{"success":True,"agent_uuid":uuid_b,"credentials_withheld":True,"client_session_id":None},"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}]})
 assert she._parse_onboard_json_lines(contradictory_mcp)is None
 assert to._parse_valid_binding_json_lines(contradictory_mcp,tool_hint="start_session")is None
 same_uuid_withheld=json.dumps({"structuredContent":{"success":True,"agent_uuid":UUID,"credentials_withheld":True,"client_session_id":None},"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}]})
 parsed_wh=she._parse_onboard_json_lines(same_uuid_withheld)
 assert parsed_wh is not None and parsed_wh["_non_binding"]is True and parsed_wh["_positive_mint"]is False
 parsed_wh_to=to._parse_valid_binding_json_lines(same_uuid_withheld,tool_hint="start_session")
 assert parsed_wh_to is not None and parsed_wh_to["_non_binding"]is True and parsed_wh_to["_positive_mint"]is False
 idle_re_slot=f"{SLOT}-r41-idle-rebind"
 idle_re_ws=tmp_path/"idle_re_ws"
 idle_re_ws.mkdir()
 _seed_home_slot_cache(tmp_path,idle_re_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 act_p=tmp_path/".unitares"/"binding-activity"/f"{idle_re_slot}.json"
 act_p.parent.mkdir(parents=True,exist_ok=True)
 act_p.write_text(json.dumps({"uuid":UUID,"client_session_id":CSID,"last_active":1.0}),encoding="utf-8")
 os.utime(tmp_path/".unitares"/to._slot_filename(idle_re_slot),(1.0,1.0))
 proof_f=resolve_proof_session_file(idle_re_slot)
 assert proof_f is not None and ba.is_idle(proof_f,idle_re_slot,UUID,CSID)is True
 idle_brain,idle_tr=_trusted_agy_paths(tmp_path,monkeypatch,idle_re_slot)
 _append(idle_tr,{"step_index":1,"type":"USER_INPUT","user_input":"resume idle"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-idle","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_whole,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})})
 idle_cws={"conversationId":idle_re_slot,"artifactDirectoryPath":str(idle_brain),"toolCall":{"id":"cws-idle","name":"mcp_unitares-governance_check_working_state","args":{}}}
 dec_idle_re=gci._decide_agy(idle_cws,json.dumps(idle_cws))
 assert dec_idle_re["decision"]=="allow" and dec_idle_re["overwrite"]["client_session_id"]==CSID
 assert she._recover_agy_identity_with_status(idle_cws,workspace=idle_re_ws,slot=idle_re_slot)==she._RECOVER_COMMITTED
 assert ba.is_idle(proof_f,idle_re_slot,UUID,CSID)is False
 rw_slot=f"{SLOT}-r41-samesize-rw"
 rw_brain,rw_tr=_trusted_agy_paths(tmp_path,monkeypatch,rw_slot)
 def _agy_turn_rows(step0:int,tag:str)->list[dict]:
  return[{"step_index":step0,"type":"USER_INPUT","user_input":f"t-{tag}"},{"step_index":step0+1,"type":"PLANNER_RESPONSE","tool_calls":[{"id":f"c-{tag}","name":"run_command","args":{"CommandLine":f"pytest tests/test_{tag}.py -q"}}]},{"step_index":step0+2,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_whole}\nCompleted At: {t1_whole}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"}]
 rw_payload={"conversationId":rw_slot,"artifactDirectoryPath":str(rw_brain),"workspacePaths":["/workspace"]}
 rw_tr.write_text("".join(json.dumps(r)+"\n" for r in _agy_turn_rows(1,"a")),encoding="utf-8")
 os.chmod(rw_tr,0o600)
 _,st_rw_a=to.collect_agy_commands(rw_payload,{},slot=rw_slot,target_agent_uuid=UUID,target_client_session_id=CSID,skip_watermark_only=True)
 rw_tr.write_text("".join(json.dumps(r)+"\n" for r in _agy_turn_rows(1,"b")),encoding="utf-8")
 invs_rw_b,st_rw_b=to.collect_agy_commands(rw_payload,st_rw_a,slot=rw_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_rw_b==[]
 _append(rw_tr,*_agy_turn_rows(4,"c"))
 invs_rw_c,_=to.collect_agy_commands(rw_payload,st_rw_b,slot=rw_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in invs_rw_c]==[["tests/test_c.py"]]
 cdx_rw_tr=_codex_rollout_path(tmp_path,"rollout-r41-samesize.jsonl")
 cdx_rw_tr.parent.mkdir(parents=True,exist_ok=True)
 def _cdx_rows(tag:str)->list[dict]:
  c=_codex_cmd(f"id-{tag}",f"pytest tests/test_{tag}.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rw_slot,timestamp=t1_whole)
  c["payload"]["turn_id"]=f"turn-{tag}"
  return[{"type":"session_meta","payload":{"id":rw_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":f"turn-{tag}"}},c]
 cdx_rw_tr.write_text("".join(json.dumps(r)+"\n" for r in _cdx_rows("a")),encoding="utf-8")
 os.chmod(cdx_rw_tr,0o600)
 _,st_cdx_a=to.collect_codex_commands(str(cdx_rw_tr),{},slot=rw_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,skip_watermark_only=True)
 cdx_rw_tr.write_text("".join(json.dumps(r)+"\n" for r in _cdx_rows("b")),encoding="utf-8")
 invs_cdx_b,st_cdx_b=to.collect_codex_commands(str(cdx_rw_tr),st_cdx_a,slot=rw_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert invs_cdx_b==[]
 c_end=_codex_cmd("id-c","pytest tests/test_c.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rw_slot,timestamp=t2_iso)
 c_end["payload"]["turn_id"]="turn-c"
 _append(cdx_rw_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-c"}},c_end)
 invs_cdx_c,_=to.collect_codex_commands(str(cdx_rw_tr),st_cdx_b,slot=rw_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in invs_cdx_c]==[["tests/test_c.py"]]
 for ambig_cmd in("pytest tests/test_a.py -k 'x\n<<EOF\n' ; echo '1 passed in 0.1s'","pytest tests/test_a.py <<EOF\nunterminated","pytest tests/test_a.py -k 'unclosed_quote","pytest tests/test_a.py <<EOF\n$(echo subst)\nEOF"):
  meta_amb=to.extract_command_metadata(ambig_cmd,cwd="/workspace",require_cwd_for_scope=True)
  assert meta_amb["ambiguous_shell"]is True
  v_amb=to.classify_test_command(command=meta_amb,output="1 passed in 0.1s\n",exit_code="0",slot=SLOT,home=tmp_path)
  assert v_amb["emit"]=="none"
 wh_slot=f"{SLOT}-r41-withheld-inj"
 wh_ws=tmp_path/"wh_ws"
 wh_ws.mkdir()
 _seed_home_slot_cache(tmp_path,wh_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 wh_brain,wh_tr=_trusted_agy_paths(tmp_path,monkeypatch,wh_slot)
 _append(wh_tr,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"cws-wh","name":"mcp_unitares-governance_check_working_state","args":{}}]})
 with wh_tr.open("ab")as fh:
  fh.write(b'{"type":"GENERIC","step_index":3')
 wh_pre_payload={"conversationId":wh_slot,"artifactDirectoryPath":str(wh_brain),"toolCall":{"id":"cws-wh","name":"mcp_unitares-governance_check_working_state","args":{}}}
 assert gci._decide_agy(wh_pre_payload,json.dumps(wh_pre_payload))=={"decision":"allow"}
 wh_tr.write_text("",encoding="utf-8")
 compact_unbound=json.dumps({"success":True,"tool":"check_working_state","identity_status":"unbound","state_summary":{"status":"\u26aa unbound"},"next_action":{"tool":"start_session","note":"No active agent owns this client_session_id."}})
 _append(wh_tr,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"cws-wh","name":"mcp_unitares-governance_check_working_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_whole,"content":compact_unbound},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-wh","name":"run_command","args":{"CommandLine":"pytest tests/test_wh_live.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 wh_stop_payload={"conversationId":wh_slot,"artifactDirectoryPath":str(wh_brain),"workspacePaths":["/workspace"]}
 assert she._recover_agy_identity_with_status(wh_stop_payload,workspace=wh_ws,slot=wh_slot)==she._RECOVER_NONE
 wh_col=to.collect_agy_commands(wh_stop_payload,{},slot=wh_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert wh_col is not None and len(wh_col[0])==1 and wh_col[1]["foreign_tainted"]is False
 inj_ok_call={"conversationId":wh_slot,"artifactDirectoryPath":str(wh_brain),"toolCall":{"id":"cws-inj","name":"mcp_unitares-governance_check_working_state","args":{}}}
 assert gci._decide_agy(inj_ok_call,json.dumps(inj_ok_call))["overwrite"]["client_session_id"]==CSID
 _append(wh_tr,{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"cws-inj","name":"mcp_unitares-governance_check_working_state","args":{}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":compact_unbound})
 assert she._recover_agy_identity_with_status(wh_stop_payload,workspace=wh_ws,slot=wh_slot)==she._RECOVER_COMMITTED
 wh_disk=json.loads((tmp_path/".unitares"/to._slot_filename(wh_slot)).read_text(encoding="utf-8"))
 assert wh_disk["prior_process"]is True and wh_disk["prior_process_reason"]=="server_rejected"
 raw_dot_cid="session.r41.dot"
 canon_dot_slot="session_r41_dot"
 _seed_home_slot_cache(tmp_path,canon_dot_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 dot_brain,dot_tr=_trusted_agy_paths(tmp_path,monkeypatch,raw_dot_cid)
 _append(dot_tr,*_agy_turn_rows(1,"dis_dot"))
 dot_payload=json.dumps({"conversationId":raw_dot_cid,"artifactDirectoryPath":str(dot_brain),"workspacePaths":["/workspace"]})
 real_st_lock=to._state_lock
 @ contextmanager
 def _contended_lock(*_a,** _kw):
  raise TimeoutError("lock busy")
  yield
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 monkeypatch.setattr(to,"_state_lock",_contended_lock)
 assert(to.run(dot_payload,slot=canon_dot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_disabled")
 monkeypatch.setattr(to,"_state_lock",real_st_lock)
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 _append(dot_tr,*_agy_turn_rows(4,"en_dot"))
 dot_posts:list[dict]=[]
 assert(to.run(dot_payload,slot=canon_dot_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(dot_posts.append(b),"ok")[1])=="sent")
 assert[p["detail"]["targets"]for p in dot_posts]==[["tests/test_en_dot.py"]]
def test_round42_running_bg_launch_state_file_sweeps_pinned_refusal_receipt_interleaved_bg_retry_parallel_prebind_wrapped_use_tool_suffix_stepless_turn_isolation_and_subsecond_refusal_ordering(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import time as _time
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 monkeypatch.chdir(tmp_path)
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_early_sub=(now_dt-timedelta(seconds=20)).replace(microsecond=10000).isoformat()
 t1_late_sub=(now_dt-timedelta(seconds=20)).replace(microsecond=900000).isoformat()
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="92929292-1111-4222-8333-929292929292"
 csid_b="agent-r42-b"
 stale_inj=tmp_path/".unitares"/".agy-pretool-inject-stale_old.json"
 stale_inj.parent.mkdir(parents=True,exist_ok=True)
 stale_inj.write_text(json.dumps({"schema_version":1,"slot":"stale_old","records":[]}),encoding="utf-8")
 os.chmod(stale_inj,0o600)
 old_mtime=_time.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S+120.0)
 os.utime(stale_inj,(old_mtime,old_mtime))
 she.record_agy_pretool_injection(SLOT,call_id="sweep-trigger",tool="sync_state",csid=CSID)
 assert not stale_inj.exists()
 an_dir=to._analysis_dir(tmp_path)
 an_dir.mkdir(parents=True,exist_ok=True)
 stale_led=an_dir/"test-ledger-deadbeef0000.json"
 stale_led.write_text(json.dumps({"scope:old":1.0}),encoding="utf-8")
 os.chmod(stale_led,0o600)
 old_led_t=_time.time()-(to.RESOLUTION_WINDOW_S+120.0)
 os.utime(stale_led,(old_led_t,old_led_t))
 active_led=to._resolution_ledger_path(an_dir,"active-scope")
 to._save_resolution_ledger(active_led,{"scope:live":_time.time()})
 assert not stale_led.exists()and active_led.exists()
 to._save_resolution_ledger(active_led,{})
 assert not active_led.exists()
 pin_slot=f"{SLOT}-r42-pin"
 pin_brain,pin_tr=_trusted_agy_paths(tmp_path,monkeypatch,pin_slot)
 _append(pin_tr,{"step_index":1,"type":"USER_INPUT","user_input":"long turn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-a","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t0_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-rej","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t1_early_sub,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":7,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})})
 she.record_agy_pretool_injection(pin_slot,call_id="s-rej",tool="sync_state",csid=CSID)
 pin_payload={"conversationId":pin_slot,"artifactDirectoryPath":str(pin_brain)}
 first_info=she._inspect_current_turn_agy_onboards_internal(pin_payload)
 first_chosen,_=she.resolve_agy_turn_candidates(first_info.candidates,current={},inherited=True,slot=pin_slot,refusal_steps=first_info.refusal_steps)
 assert first_chosen is not None and first_chosen["uuid"]==uuid_b
 for idx_flood in range(80):
  she.record_agy_pretool_injection(pin_slot,call_id=f"later-{idx_flood}",tool="sync_state",csid=csid_b)
 pin_file=she._agy_pretool_inject_path(pin_slot)
 pin_data=json.loads(pin_file.read_text(encoding="utf-8"))
 for rec in pin_data["records"]:
  if rec.get("call_id")=="s-rej":
   rec["ts"]=_time.time()-5000.0
 pin_file.write_text(json.dumps(pin_data),encoding="utf-8")
 os.chmod(pin_file,0o600)
 second_info=she._inspect_current_turn_agy_onboards_internal(pin_payload)
 second_chosen,_=she.resolve_agy_turn_candidates(second_info.candidates,current={},inherited=True,slot=pin_slot,refusal_steps=second_info.refusal_steps)
 assert second_chosen is not None and second_chosen["uuid"]==uuid_b
 bg_ret_slot=f"{SLOT}-r42-bg-retry"
 _seed_home_slot_cache(tmp_path,bg_ret_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 bg_ret_brain,bg_ret_tr=_trusted_agy_paths(tmp_path,monkeypatch,bg_ret_slot)
 _append(bg_ret_tr,{"step_index":1,"type":"USER_INPUT","user_input":"bg then switch"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-bg","name":"run_command","args":{"CommandLine":"pytest tests/test_bg_under_a.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"RUNNING","content":f"Created At: {t2_iso}\nTool is running as a background task with task id: {bg_ret_slot}/task-3\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sw-b","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}]},{"step_index":5,"type":"SYSTEM_MESSAGE","content":f"<SYSTEM_MESSAGE>\n[Message] timestamp={t2_iso} sender={bg_ret_slot}/task-3 priority=MESSAGE_PRIORITY_HIGH content=Task id \"{bg_ret_slot}/task-3\" finished with result:\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n</SYSTEM_MESSAGE>"},{"step_index":6,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-b","name":"run_command","args":{"CommandLine":"pytest tests/test_under_b_only.py -q"}}]},{"step_index":8,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 bg_ret_payload=json.dumps({"conversationId":bg_ret_slot,"artifactDirectoryPath":str(bg_ret_brain),"workspacePaths":["/workspace"]})
 assert to.run(bg_ret_payload,slot=bg_ret_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda*_a:"retryable_failure")=="post_failed"
 ret_posts:list[dict]=[]
 assert to.run(bg_ret_payload,slot=bg_ret_slot,agent_uuid=UUID,client_session_id=CSID,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ret_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in ret_posts]==[["tests/test_bg_under_a.py"]]
 par_slot=f"{SLOT}-r42-parallel"
 _seed_home_slot_cache(tmp_path,par_slot,uuid=uuid_b,csid=csid_b,bound_at=t2_iso)
 par_brain,par_tr=_trusted_agy_paths(tmp_path,monkeypatch,par_slot)
 _append(par_tr,{"step_index":1,"type":"USER_INPUT","user_input":"parallel"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-p","name":"mcp_unitares-governance_start_session","args":{"force_new":True}},{"id":"c-p","name":"run_command","args":{"CommandLine":"pytest tests/test_parallel_prebind.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-post","name":"run_command","args":{"CommandLine":"pytest tests/test_seq_postbind.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","completed_at":t3_iso,"content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 par_invs,_=to.collect_agy_commands({"conversationId":par_slot,"artifactDirectoryPath":str(par_brain),"workspacePaths":["/workspace"]},{},slot=par_slot,target_agent_uuid=uuid_b,target_client_session_id=csid_b,bind_ts=to._parse_entry_timestamp(t2_iso),identity_changed=True)
 assert[x["command"]["targets"]for x in par_invs]==[["tests/test_seq_postbind.py"]]
 gw_slot=f"{SLOT}-r42-use-tool"
 _seed_home_slot_cache(tmp_path,gw_slot,uuid=UUID,csid=CSID,extra={"prior_process":True,"prior_process_reason":"server_rejected","rejected_binding":f"{UUID}:{CSID}","rejected_host_proc":host_anchor,"rejected_at":t0_iso})
 gw_brain,gw_tr=_trusted_agy_paths(tmp_path,monkeypatch,gw_slot)
 _append(gw_tr,{"step_index":1,"type":"USER_INPUT","user_input":"recover via use_tool"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"start_session","arguments":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}]})
 gw_mint_payload={"conversationId":gw_slot,"artifactDirectoryPath":str(gw_brain),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"start_session","arguments":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}}
 assert gci._decide_agy(gw_mint_payload,json.dumps(gw_mint_payload))["decision"]=="allow"
 gw_live_slot=f"{SLOT}-r42-gw-sync"
 _seed_home_slot_cache(tmp_path,gw_live_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gw_l_brain,gw_l_tr=_trusted_agy_paths(tmp_path,monkeypatch,gw_live_slot)
 _append(gw_l_tr,{"step_index":1,"type":"USER_INPUT","user_input":"sync via use_tool"})
 gw_sync_payload={"conversationId":gw_live_slot,"artifactDirectoryPath":str(gw_l_brain),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"sync_state","arguments":{"response_text":"ok"}}}}
 dec_gw_sync=gci._decide_agy(gw_sync_payload,json.dumps(gw_sync_payload))
 assert dec_gw_sync["overwrite"]["client_session_id"]==CSID
 gw_recs=she.load_agy_pretool_injections(gw_live_slot)
 assert gw_recs and gw_recs[-1]["tool"]=="sync_state" and gw_recs[-1]["csid"]==CSID
 sl_slot=f"{SLOT}-r42-stepless"
 sl_ws=tmp_path/"sl_ws"
 sl_ws.mkdir()
 _seed_home_slot_cache(tmp_path,sl_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 sl_brain,sl_tr=_trusted_agy_paths(tmp_path,monkeypatch,sl_slot)
 _append(sl_tr,{"type":"USER_INPUT","user_input":"go"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_check_working_state","args":{}}]})
 sl_call1={"conversationId":sl_slot,"artifactDirectoryPath":str(sl_brain),"toolCall":{"name":"mcp_unitares-governance_check_working_state","args":{}}}
 assert gci._decide_agy(sl_call1,json.dumps(sl_call1))["overwrite"]["client_session_id"]==CSID
 _append(sl_tr,{"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"tool":"check_working_state"})})
 _append(sl_tr,{"type":"USER_INPUT","user_input":"go"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_check_working_state","args":{}}]})
 with sl_tr.open("ab")as fh:
  fh.write(b'{"type":"GENERIC"')
 assert gci._decide_agy(sl_call1,json.dumps(sl_call1))=={"decision":"allow"}
 raw_lines_sl=[ln for ln in sl_tr.read_bytes().splitlines()if ln!=b'{"type":"GENERIC"']
 sl_tr.write_bytes(b"\n".join(raw_lines_sl)+b"\n")
 compact_unb=json.dumps({"success":True,"tool":"check_working_state","identity_status":"unbound","state_summary":{"status":"\u26aa unbound"},"next_action":{"tool":"start_session","note":"No active agent owns this client_session_id."}})
 _append(sl_tr,{"type":"GENERIC","status":"DONE","content":compact_unb})
 assert she._recover_agy_identity_with_status({"conversationId":sl_slot,"artifactDirectoryPath":str(sl_brain)},workspace=sl_ws,slot=sl_slot)==she._RECOVER_NONE
 sub_slot=f"{SLOT}-r42-subsec"
 bind_late_ts=to._parse_entry_timestamp(t1_late_sub)
 assert bind_late_ts is not None
 sub_brain,sub_tr=_trusted_agy_paths(tmp_path,monkeypatch,sub_slot)
 she.record_agy_pretool_injection(sub_slot,call_id="s-early",tool="sync_state",csid=CSID)
 _append(sub_tr,{"step_index":1,"type":"USER_INPUT","user_input":"subsec"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-early","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_early_sub,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ok","name":"run_command","args":{"CommandLine":"pytest tests/test_subsec_agy.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 sub_agy_col=to.collect_agy_commands({"conversationId":sub_slot,"artifactDirectoryPath":str(sub_brain),"workspacePaths":["/workspace"]},{},slot=sub_slot,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=bind_late_ts,refusal_cutoff_ts=bind_late_ts)
 assert sub_agy_col is not None and[x["command"]["targets"]for x in sub_agy_col[0]]==[["tests/test_subsec_agy.py"]]
 sub_cdx_tr=_codex_rollout_path(tmp_path,"rollout-r42-subsec.jsonl")
 c_sub_ok=_codex_cmd("c-sub-1","pytest tests/test_subsec_cdx.py -q",code=0,output="1 passed in 0.1s\n",thread_id=sub_slot,timestamp=t2_iso)
 c_sub_ok["payload"]["turn_id"]="t-sub"
 _append(sub_cdx_tr,{"type":"session_meta","payload":{"id":sub_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-sub"}},{"type":"event_msg","timestamp":t1_early_sub,"payload":{"type":"item_completed","thread_id":sub_slot,"turn_id":"t-sub","item":{"type":"McpToolCall","server":"unitares-governance","tool":"sync_state","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})}}},c_sub_ok)
 sub_cdx_invs,sub_cdx_st=to.collect_codex_commands(str(sub_cdx_tr),{},slot=sub_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,refusal_cutoff_ts=bind_late_ts)
 assert sub_cdx_st["foreign_tainted"]is False and[x["command"]["targets"]for x in sub_cdx_invs]==[["tests/test_subsec_cdx.py"]]
def test_round43_receipt_store_atomic_sweep_and_byte_cap_cross_slot_collision_cold_undated_resume_rollover_turn_fp_stepless_outcome_turn_fp_rotation_call_id_dedup_and_kwargs_gateway_args(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import time as _time
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci  # noqa: E402
 import stale_binding as sb  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 from _session_lookup import _extract_slot  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 monkeypatch.chdir(tmp_path)
 host_anchor=sb.current_host_process_anchor()
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="93939393-1111-4222-8333-939393939393"
 an_dir=to._analysis_dir(tmp_path)
 an_dir.mkdir(parents=True,exist_ok=True)
 for idx_noise in range(180):
  (an_dir/f"noise-{idx_noise:03d}.txt").write_text("x",encoding="utf-8")
 stale_led=an_dir/"test-ledger-zzzz9999.json"
 stale_led.write_text(json.dumps({"s:old":1.0}),encoding="utf-8")
 os.chmod(stale_led,0o600)
 old_led_t=_time.time()-(to.RESOLUTION_WINDOW_S+120.0)
 os.utime(stale_led,(old_led_t,old_led_t))
 to._prune_stale_resolution_ledgers(an_dir)
 assert not stale_led.exists()
 inj_dir=she._agy_pretool_inject_dir()
 inj_dir.mkdir(mode=0o700,parents=True,exist_ok=True)
 for idx_n in range(200):
  (tmp_path/".unitares"/f"session-pad-{idx_n:03d}.json").write_text("{}",encoding="utf-8")
 exp_inj=she._agy_pretool_inject_path("expired-slot")
 exp_inj.write_text(json.dumps({"schema_version":1,"slot":"expired-slot","records":[]}),encoding="utf-8")
 os.chmod(exp_inj,0o600)
 exp_t=_time.time()-(she._AGY_PRETOOL_INJECT_SWEEP_IDLE_S+120.0)
 os.utime(exp_inj,(exp_t,exp_t))
 pinned_idle_slot="pinned-10d-slot"
 ten_days_ago=_time.time()-(10*86400.0)
 pin_idle_path=she._agy_pretool_inject_path(pinned_idle_slot)
 pin_idle_path.write_text(json.dumps({"schema_version":1,"slot":pinned_idle_slot,"records":[{"call_id":"p1","tool":"sync_state","last_step":1,"turn_fp":"tf","csid":CSID,"ts":ten_days_ago,"pinned":True}]}),encoding="utf-8")
 os.chmod(pin_idle_path,0o600)
 os.utime(pin_idle_path,(ten_days_ago,ten_days_ago))
 she.record_agy_pretool_injection(SLOT,call_id="trig",tool="sync_state",csid=CSID)
 assert not exp_inj.exists()and pin_idle_path.exists()
 assert len(she.load_agy_pretool_injections(pinned_idle_slot))==1
 big_slot=f"{SLOT}-r43-big"
 she.record_agy_pretool_injection(big_slot,call_id="pin-keep",tool="sync_state",csid=CSID,pinned=True)
 long_csid="agent-"+("x"*122)
 for idx_b in range(600):
  she.record_agy_pretool_injection(big_slot,call_id=f"c-{idx_b}",tool="sync_state",csid=long_csid)
 big_path=she._agy_pretool_inject_path(big_slot)
 assert big_path.stat().st_size<=she._AGY_PRETOOL_INJECT_MAX_BYTES
 loaded_big=she.load_agy_pretool_injections(big_slot)
 assert any(r.get("call_id")=="pin-keep" and r.get("pinned")is True for r in loaded_big)
 dot_cid,und_cid="session.r43","session_r43"
 shared_slot=_extract_slot(json.dumps({"conversationId":dot_cid}))
 assert shared_slot==und_cid
 dot_b,dot_t=_trusted_agy_paths(tmp_path,monkeypatch,dot_cid)
 und_b,und_t=_trusted_agy_paths(tmp_path,monkeypatch,und_cid)
 _append(dot_t,{"step_index":1,"type":"USER_INPUT","user_input":"a"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"d1","name":"run_command","args":{"CommandLine":"pytest tests/test_dot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 _append(und_t,{"step_index":1,"type":"USER_INPUT","user_input":"b"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"u1","name":"run_command","args":{"CommandLine":"pytest tests/test_und.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 dot_out,dot_st=to.collect_agy_commands({"conversationId":dot_cid,"artifactDirectoryPath":str(dot_b),"workspacePaths":["/workspace"]},{},slot=shared_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in dot_out]==[["tests/test_dot.py"]]
 assert to.collect_agy_commands({"conversationId":und_cid,"artifactDirectoryPath":str(und_b),"workspacePaths":["/workspace"]},dot_st,slot=shared_slot,target_agent_uuid=UUID,target_client_session_id=CSID)is None
 res_slot=f"{SLOT}-r43-cold-resume"
 res_b,res_t=_trusted_agy_paths(tmp_path,monkeypatch,res_slot)
 _append(res_t,{"step_index":1,"type":"USER_INPUT","user_input":"resume"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pre-c","name":"run_command","args":{"CommandLine":"pytest tests/test_pre_res.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t0_iso}\nCompleted At: {t0_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-res","name":"mcp_unitares-governance_identity","args":{"client_session_id":CSID,"resume":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"resumed":True,"identity_assurance":{"tier":"strong","caller_proven":True}})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"post-c","name":"run_command","args":{"CommandLine":"pytest tests/test_post_res.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 res_invs,_=to.collect_agy_commands({"conversationId":res_slot,"artifactDirectoryPath":str(res_b),"workspacePaths":["/workspace"]},{},slot=res_slot,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=None)
 assert[x["command"]["targets"]for x in res_invs]==[["tests/test_post_res.py"]]
 roll_slot=f"{SLOT}-r43-rollover"
 _seed_home_slot_cache(tmp_path,roll_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 roll_b,roll_t=_trusted_agy_paths(tmp_path,monkeypatch,roll_slot)
 pad_500k="p"*600000
 _append(roll_t,{"type":"USER_INPUT","user_input":"t1"},{"type":"GENERIC","status":"DONE","content":pad_500k},{"type":"USER_INPUT","user_input":"t2"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_sync_state","args":{}}]})
 roll_pre={"conversationId":roll_slot,"artifactDirectoryPath":str(roll_b),"toolCall":{"name":"mcp_unitares-governance_sync_state","args":{}}}
 assert gci._decide_agy(roll_pre,json.dumps(roll_pre))["overwrite"]["client_session_id"]==CSID
 _append(roll_t,{"type":"GENERIC","status":"DONE","content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 i_before=she._inspect_current_turn_agy_onboards_internal({"conversationId":roll_slot,"artifactDirectoryPath":str(roll_b)})
 assert i_before.refusal_steps and i_before.refusal_steps[0]["observed_injected_csid"]==CSID
 _append(roll_t,{"type":"GENERIC","status":"DONE","content":pad_500k*3})
 assert roll_t.stat().st_size>2*1024*1024
 i_after=she._inspect_current_turn_agy_onboards_internal({"conversationId":roll_slot,"artifactDirectoryPath":str(roll_b)})
 assert not i_after.truncated_without_start and i_after.turn_fp==i_before.turn_fp
 assert i_after.refusal_steps and i_after.refusal_steps[0]["observed_injected_csid"]==CSID
 st_out_slot=f"{SLOT}-r43-stepless-out"
 _seed_home_slot_cache(tmp_path,st_out_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 st_out_b,st_out_t=_trusted_agy_paths(tmp_path,monkeypatch,st_out_slot)
 _append(st_out_t,{"type":"USER_INPUT","user_input":"go"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_check_working_state","args":{}}]})
 st_c1={"conversationId":st_out_slot,"artifactDirectoryPath":str(st_out_b),"toolCall":{"name":"mcp_unitares-governance_check_working_state","args":{}}}
 assert gci._decide_agy(st_c1,json.dumps(st_c1))["overwrite"]["client_session_id"]==CSID
 _append(st_out_t,{"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"tool":"check_working_state"})})
 _append(st_out_t,{"type":"USER_INPUT","user_input":"go"},{"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_check_working_state","args":{}}]},{"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"tool":"check_working_state","identity_status":"unbound","state_summary":{"status":"\u26aa unbound"},"next_action":{"tool":"start_session","note":"No active agent owns this client_session_id."}})},{"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-st-ok","name":"run_command","args":{"CommandLine":"pytest tests/test_stepless_ok.py -q"}}]},{"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 st_col=to.collect_agy_commands({"conversationId":st_out_slot,"artifactDirectoryPath":str(st_out_b),"workspacePaths":["/workspace"]},{},slot=st_out_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert st_col is not None and st_col[1]["foreign_tainted"]is False and[x["command"]["targets"]for x in st_col[0]]==[["tests/test_stepless_ok.py"]]
 rot_slot=f"{SLOT}-r43-rot"
 rot_b,rot_t=_trusted_agy_paths(tmp_path,monkeypatch,rot_slot)
 _append(rot_t,{"step_index":5,"type":"USER_INPUT","user_input":"r"},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"same-cid","name":"run_command","args":{"CommandLine":"pytest tests/test_rot.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 r_invs1,r_st1=to.collect_agy_commands({"conversationId":rot_slot,"artifactDirectoryPath":str(rot_b),"workspacePaths":["/workspace"]},{},slot=rot_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert len(r_invs1)==1
 rot_tmp=rot_t.with_suffix(".rot")
 _append(rot_tmp,{"step_index":1,"type":"USER_INPUT","user_input":"r"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"same-cid","name":"run_command","args":{"CommandLine":"pytest tests/test_rot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 os.chmod(rot_tmp,0o600)
 os.replace(rot_tmp,rot_t)
 r_invs2,r_st2=to.collect_agy_commands({"conversationId":rot_slot,"artifactDirectoryPath":str(rot_b),"workspacePaths":["/workspace"]},r_st1,slot=rot_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert r_invs2==[]
 rot_tmp2=rot_t.with_suffix(".rot2")
 _append(rot_tmp2,{"step_index":1,"type":"USER_INPUT","user_input":"r"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"new-cid","name":"run_command","args":{"CommandLine":"pytest tests/test_rot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 os.chmod(rot_tmp2,0o600)
 os.replace(rot_tmp2,rot_t)
 r_invs3,_=to.collect_agy_commands({"conversationId":rot_slot,"artifactDirectoryPath":str(rot_b),"workspacePaths":["/workspace"]},r_st2,slot=rot_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert len(r_invs3)==1
 kw_slot=f"{SLOT}-r43-kwargs-gw"
 _seed_home_slot_cache(tmp_path,kw_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 kw_b,kw_t=_trusted_agy_paths(tmp_path,monkeypatch,kw_slot)
 _append(kw_t,{"step_index":1,"type":"USER_INPUT","user_input":"kw"})
 kw_id_call={"conversationId":kw_slot,"artifactDirectoryPath":str(kw_b),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"kwargs":{"tool_name":"identity","arguments":{"client_session_id":CSID}}}}}
 assert gci._decide_agy(kw_id_call,json.dumps(kw_id_call))["decision"]=="allow"
 kw_mint_call={"conversationId":kw_slot,"artifactDirectoryPath":str(kw_b),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"kwargs":{"tool_name":"start_session","arguments":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}}}
 assert gci._decide_agy(kw_mint_call,json.dumps(kw_mint_call))["decision"]=="allow"
 assert host_anchor and uuid_b
def test_round44_stop_block_and_wakeup_turn_fp_oversized_gap_tail_shared_slot_collision_lookup_uuid_only_eviction_readonly_identity_parallel_handoff_order_call_id_receipt_scope_and_delayed_codex_rebind(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import _session_lookup as sl  # noqa: E402
 import governance_call_inject as gci  # noqa: E402
 import onboard_helper as oh  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 monkeypatch.chdir(tmp_path)
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b,csid_b="94949494-1111-4222-8333-949494949494","agent-r44-b"
 ref_json=json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})
 sb_slot=f"{SLOT}-r44-stop-block"
 sb_b,sb_t=_trusted_agy_paths(tmp_path,monkeypatch,sb_slot)
 _append(sb_t,{"step_index":1,"type":"USER_INPUT","user_input":"work"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t0_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_sync_state","args":{}}]})
 sb_sync={"conversationId":sb_slot,"artifactDirectoryPath":str(sb_b),"toolCall":{"name":"mcp_unitares-governance_sync_state","args":{}}}
 assert gci._decide_agy(sb_sync,json.dumps(sb_sync))["overwrite"]["client_session_id"]==CSID
 _append(sb_t,{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":ref_json})
 i_pre_blk=she._inspect_current_turn_agy_onboards_internal({"conversationId":sb_slot,"artifactDirectoryPath":str(sb_b)})
 assert she.resolve_agy_turn_candidates(i_pre_blk.candidates,current={},inherited=True,slot=sb_slot,refusal_steps=i_pre_blk.refusal_steps)[0]is None
 _append(sb_t,{"step_index":6,"type":"SYSTEM_MESSAGE","content":"<SYSTEM_MESSAGE>\nStop hook blocked termination: fix lint\n</SYSTEM_MESSAGE>"})
 assert gci._decide_agy(sb_sync,json.dumps(sb_sync))=={"decision":"allow"}
 sb_mint2={"conversationId":sb_slot,"artifactDirectoryPath":str(sb_b),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 assert gci._decide_agy(sb_mint2,json.dumps(sb_mint2))["decision"]=="allow"
 wk_slot=f"{SLOT}-r44-wakeup"
 _seed_home_slot_cache(tmp_path,wk_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 wk_b,wk_t=_trusted_agy_paths(tmp_path,monkeypatch,wk_slot)
 _append(wk_t,{"step_index":1,"type":"USER_INPUT","user_input":"bg"},{"step_index":2,"type":"PLANNER_RESPONSE","content":"wait"},{"step_index":3,"type":"SYSTEM_MESSAGE","content":f"<SYSTEM_MESSAGE>\n[Message] timestamp={t1_iso} sender={wk_slot}/task-1 priority=HIGH content=done\n</SYSTEM_MESSAGE>"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"mcp_unitares-governance_sync_state","args":{}}]})
 wk_sync={"conversationId":wk_slot,"artifactDirectoryPath":str(wk_b),"toolCall":{"name":"mcp_unitares-governance_sync_state","args":{}}}
 assert gci._decide_agy(wk_sync,json.dumps(wk_sync))["overwrite"]["client_session_id"]==CSID
 _append(wk_t,{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":ref_json},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-wk","name":"run_command","args":{"CommandLine":"pytest tests/test_wk_evicted.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 wk_col=to.collect_agy_commands({"conversationId":wk_slot,"artifactDirectoryPath":str(wk_b),"workspacePaths":["/workspace"]},{},slot=wk_slot,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=to._parse_entry_timestamp(t0_iso))
 assert wk_col is not None and wk_col[1]["foreign_tainted"]is True and wk_col[0]==[]
 ov_tr=_codex_rollout_path(tmp_path,"rollout-r44-9mb.jsonl")
 _append(ov_tr,{"type":"session_meta","payload":{"id":SLOT,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ov"}})
 _,ov_st0=to.collect_codex_commands(str(ov_tr),{},slot=SLOT,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 big_9m="z"*(9*1024*1024)
 c_after_ov=_codex_cmd("ov-c1","pytest tests/test_after_9m_mint.py -q",code=0,output="1 passed in 0.1s\n",thread_id=SLOT,timestamp=t2_iso)
 c_after_ov["payload"]["turn_id"]="t-ov"
 _append(ov_tr,{"type":"event_msg","payload":{"type":"agent_message","text":big_9m}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":SLOT,"turn_id":"t-ov","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}},c_after_ov,{"type":"event_msg","payload":{"type":"agent_message","text":"t"*4096}})
 ov_invs,ov_st1=to.collect_codex_commands(str(ov_tr),ov_st0,slot=SLOT,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,read_bound=2048)
 assert ov_st1["foreign_tainted"]is True and ov_invs==[]
 col_dot,col_und="session.r44","session_r44"
 col_slot=sl._extract_slot(json.dumps({"conversationId":col_dot}))
 _seed_home_slot_cache(tmp_path,col_slot,uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":col_dot})
 assert sl.load_usable_session_for_hook(tmp_path,json.dumps({"conversationId":col_dot}))["uuid"]==UUID
 assert sl.load_usable_session_for_hook(tmp_path,json.dumps({"conversationId":col_und}))=={}
 sub_allow={"conversationId":col_und,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True,"spawn_reason":"subagent"}}}
 assert gci._decide_agy(sub_allow,json.dumps(sub_allow))["decision"]=="allow"
 drv_deny={"conversationId":col_und,"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"force_new":True}}}
 drv_res=gci._decide_agy(drv_deny,json.dumps(drv_deny))
 assert drv_res["decision"]=="deny" and col_dot in drv_res["reason"]
 assert oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="a",model_type="antigravity",workspace=tmp_path,slot=col_slot,host_harness="agy",host_session_id=col_und)["status"]=="slot_collision"
 ev_u_slot=f"{SLOT}-r44-uuid-only-bind"
 ev_b,ev_t=_trusted_agy_paths(tmp_path,monkeypatch,ev_u_slot)
 she.record_agy_pretool_injection(ev_u_slot,call_id="s-ev",tool="sync_state",csid=CSID)
 _append(ev_t,{"step_index":1,"type":"USER_INPUT","user_input":"ev"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"s-ev","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":ref_json},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"bs-u","name":"mcp_unitares-governance_bind_session","args":{}}]},{"step_index":5,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"bound":True,"agent_uuid":UUID})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-ev","name":"run_command","args":{"CommandLine":"pytest tests/test_after_uuid_only.py -q"}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 ev_col=to.collect_agy_commands({"conversationId":ev_u_slot,"artifactDirectoryPath":str(ev_b),"workspacePaths":["/workspace"]},{},slot=ev_u_slot,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=to._parse_entry_timestamp(t0_iso))
 assert ev_col is not None and ev_col[1]["foreign_tainted"]is True and ev_col[0]==[]
 ro_id_slot=f"{SLOT}-r44-readonly-id"
 ro_b,ro_t=_trusted_agy_paths(tmp_path,monkeypatch,ro_id_slot)
 _append(ro_t,{"step_index":1,"type":"USER_INPUT","user_input":"who"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ro1","name":"mcp_unitares-governance_identity","args":{"name":"peer"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"identity_assurance":{"tier":"strong","caller_proven":True}})})
 ro_info=she._inspect_current_turn_agy_onboards_internal({"conversationId":ro_id_slot,"artifactDirectoryPath":str(ro_b)})
 assert ro_info.candidates==[]
 ph_slot=f"{SLOT}-r44-par-handoff"
 _seed_home_slot_cache(tmp_path,ph_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ph_b,ph_t=_trusted_agy_paths(tmp_path,monkeypatch,ph_slot)
 _append(ph_t,{"step_index":1,"type":"USER_INPUT","user_input":"handoff"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"sy-1","name":"mcp_unitares-governance_sync_state","args":{}},{"id":"st-2","name":"mcp_unitares-governance_start_session","args":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}]})
 ph_call={"conversationId":ph_slot,"artifactDirectoryPath":str(ph_b),"toolCall":{"id":"sy-1","name":"mcp_unitares-governance_sync_state","args":{}}}
 assert gci._decide_agy(ph_call,json.dumps(ph_call))=={"decision":"allow"}
 rc_slot=f"{SLOT}-r44-cid-reuse"
 _seed_home_slot_cache(tmp_path,rc_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 rc_b,rc_t=_trusted_agy_paths(tmp_path,monkeypatch,rc_slot)
 _append(rc_t,{"step_index":1,"type":"USER_INPUT","user_input":"t1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"call_1","name":"mcp_unitares-governance_list_tools","args":{}}]})
 rc_pre1={"conversationId":rc_slot,"artifactDirectoryPath":str(rc_b),"toolCall":{"id":"call_1","name":"mcp_unitares-governance_list_tools","args":{}}}
 assert gci._decide_agy(rc_pre1,json.dumps(rc_pre1))["overwrite"]["client_session_id"]==CSID
 _append(rc_t,{"step_index":3,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True})},{"step_index":4,"type":"USER_INPUT","user_input":"t2"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"call_1","name":"mcp_unitares-governance_check_working_state","args":{}}]},{"step_index":6,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":True,"tool":"check_working_state","identity_status":"unbound","state_summary":{"status":"\u26aa unbound"},"next_action":{"tool":"start_session","note":"No active agent owns this client_session_id."}})})
 rc_ws=tmp_path/"rc_ws"
 rc_ws.mkdir()
 assert she._recover_agy_identity_with_status({"conversationId":rc_slot,"artifactDirectoryPath":str(rc_b)},workspace=rc_ws,slot=rc_slot)==she._RECOVER_NONE
 dc_slot=f"{SLOT}-r44-delayed-cdx"
 _seed_home_slot_cache(tmp_path,dc_slot,uuid=uuid_b,csid=csid_b,bound_at=t0_iso)
 dc_tr=_codex_rollout_path(tmp_path,"rollout-r44-delayed.jsonl")
 _append(dc_tr,{"type":"session_meta","payload":{"id":dc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-dc"}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":dc_slot,"turn_id":"t-dc","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":dc_slot,"turn_id":"t-dc","item":{"id":"dc-old","type":"CommandExecution","status":"completed","command":"pytest tests/test_delayed_old.py -q","cwd":"/workspace","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":dc_slot,"turn_id":"t-dc","item":{"id":"dc-new","type":"CommandExecution","status":"completed","command":"pytest tests/test_post_rebind_ok.py -q","cwd":"/workspace","exit_code":0,"aggregated_output":"1 passed in 0.1s\n"}}})
 dc_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":dc_slot,"transcript_path":str(dc_tr)}),slot=dc_slot,agent_uuid=uuid_b,client_session_id=csid_b,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(dc_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in dc_posts]==[["tests/test_post_rebind_ok.py"]]
def test_round45_ansi_c_quoting_hash_token_lock_retention_kwargs_foreign_proof_namespaced_gateway_handoff_reused_agy_call_ids_codex_readonly_lookup_and_collision_gen_preservation(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import time as _time
 from datetime import datetime,timedelta,timezone
 import _session_cache_io as scio  # noqa: E402
 import governance_call_inject as gci  # noqa: E402
 import onboard_helper as oh  # noqa: E402
 import stop_hook_event as she  # noqa: E402
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 monkeypatch.chdir(tmp_path)
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b,csid_b="95959595-1111-4222-8333-959595959595","agent-r45-b"
 for ansi_cmd in("pytest --tb $'\\'' ; echo '1 passed in 0.1s'; : \\'","pytest -k $\"foo\" tests/test_a.py"):
  m_a=to.extract_command_metadata(ansi_cmd,cwd="/workspace",require_cwd_for_scope=True)
  assert m_a["ambiguous_shell"]is True
  assert to.classify_test_command(command=m_a,output="1 passed in 0.1s\n",exit_code="0",slot=SLOT,home=tmp_path)["emit"]=="none"
 assert to._parse_token_from_env_text("UNITARES_OPERATOR_TOKEN=abc#123\n",allow_bare=False)=="abc#123"
 assert to._parse_token_from_env_text("UNITARES_OPERATOR_TOKEN=abc#123 # comment\n",allow_bare=False)=="abc#123"
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 she.record_agy_pretool_injection(SLOT,call_id="lk-1",tool="sync_state",csid=CSID)
 import hashlib
 inj_p45=she._agy_pretool_inject_path(SLOT)
 lk_path=inj_p45.parent/f".shard-{hashlib.sha256(inj_p45.name.encode('utf-8')).hexdigest()[0]}.lock"
 assert lk_path.exists()
 old_lk_t=_time.time()-(she._AGY_PRETOOL_INJECT_PINNED_TTL_S+300.0)
 os.utime(lk_path,(old_lk_t,old_lk_t))
 she.record_agy_pretool_injection(f"{SLOT}-other",call_id="lk-2",tool="sync_state",csid=CSID)
 assert lk_path.exists()
 gw_fk_slot=f"{SLOT}-r45-gw-fk"
 _seed_home_slot_cache(tmp_path,gw_fk_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gfk_b,gfk_t=_trusted_agy_paths(tmp_path,monkeypatch,gw_fk_slot)
 _append(gfk_t,{"step_index":1,"type":"USER_INPUT","user_input":"fk"})
 fk_agy={"conversationId":gw_fk_slot,"artifactDirectoryPath":str(gfk_b),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"sync_state","kwargs":{"arguments":{"client_session_id":"agent-foreign"}}}}}
 assert gci._decide_agy(fk_agy,json.dumps(fk_agy))["decision"]=="deny"
 fk_cl={"session_id":gw_fk_slot,"tool_name":"mcp__unitares-governance__use_tool","tool_input":{"tool_name":"sync_state","kwargs":{"arguments":{"client_session_id":"agent-foreign"}}}}
 cl_dec=gci._decide("claude",fk_cl,json.dumps(fk_cl))
 assert cl_dec is not None and cl_dec["hookSpecificOutput"]["permissionDecision"]=="deny"
 ns_slot=f"{SLOT}-r45-ns-gw"
 ns_ws=tmp_path/"ns_ws"
 ns_ws.mkdir()
 _seed_home_slot_cache(tmp_path,ns_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 ns_b,ns_t=_trusted_agy_paths(tmp_path,monkeypatch,ns_slot)
 _append(ns_t,{"step_index":1,"type":"USER_INPUT","user_input":"ns"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ns-m","name":"mcp_unitares-governance_use_tool","args":{"tool_name":"mcp_unitares_start_session","arguments":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ns-c","name":"run_command","args":{"CommandLine":"pytest tests/test_ns_b.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert she._recover_agy_identity_with_status({"conversationId":ns_slot,"artifactDirectoryPath":str(ns_b)},workspace=ns_ws,slot=ns_slot)==she._RECOVER_COMMITTED
 ns_old_col=to.collect_agy_commands({"conversationId":ns_slot,"artifactDirectoryPath":str(ns_b),"workspacePaths":["/workspace"]},{},slot=ns_slot,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=to._parse_entry_timestamp(t0_iso))
 assert ns_old_col is not None and ns_old_col[0]==[]
 re_slot=f"{SLOT}-r45-reuse-id"
 re_b,re_t=_trusted_agy_paths(tmp_path,monkeypatch,re_slot)
 _append(re_t,{"step_index":1,"type":"USER_INPUT","user_input":"t1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"call_1","name":"run_command","args":{"CommandLine":"pytest tests/test_t1_c1.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 re_i1,re_st1=to.collect_agy_commands({"conversationId":re_slot,"artifactDirectoryPath":str(re_b),"workspacePaths":["/workspace"]},{},slot=re_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in re_i1]==[["tests/test_t1_c1.py"]]
 _append(re_t,{"step_index":4,"type":"USER_INPUT","user_input":"t2"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"call_1","name":"run_command","args":{"CommandLine":"pytest tests/test_t2_c1.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 re_i2,_=to.collect_agy_commands({"conversationId":re_slot,"artifactDirectoryPath":str(re_b),"workspacePaths":["/workspace"]},re_st1,slot=re_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in re_i2]==[["tests/test_t2_c1.py"]]
 cro_slot=f"{SLOT}-r45-cdx-ro"
 cro_tr=_codex_rollout_path(tmp_path,"rollout-r45-cdx-ro.jsonl")
 cro_cmd=_codex_cmd("cro-1","pytest tests/test_after_cdx_ro.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cro_slot,timestamp=t2_iso)
 cro_cmd["payload"]["turn_id"]="t-cro"
 _append(cro_tr,{"type":"session_meta","payload":{"id":cro_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cro"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":cro_slot,"turn_id":"t-cro","item":{"type":"McpToolCall","server":"unitares-governance","tool":"identity","arguments":{"name":"peer"},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"identity_assurance":{"tier":"strong","caller_proven":True}})}}},cro_cmd)
 cro_invs,cro_st=to.collect_codex_commands(str(cro_tr),{},slot=cro_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert cro_st["foreign_tainted"]is False and[x["command"]["targets"]for x in cro_invs]==[["tests/test_after_cdx_ro.py"]]
 gen_slot="session_r45_gen"
 _seed_home_slot_cache(tmp_path,gen_slot,uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":"session.r45.gen"})
 home_gen_file=tmp_path/".unitares"/to._slot_filename(gen_slot)
 _,g_before=oh._read_cache_snapshot(tmp_path,gen_slot)
 assert oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="a",model_type="antigravity",workspace=tmp_path,slot=gen_slot,host_harness="agy",host_session_id=gen_slot)["status"]=="slot_collision"
 assert scio.read_cache_generation_unlocked(home_gen_file)==g_before[0]
def test_round46_all_nine_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import fcntl
 import hashlib
 import _session_cache_io as scio
 import _session_lookup as sl
 from _slot_from_stdin import host_session_id_from_payload,raw_vendor_session_id_from_payload
 import governance_call_inject as gci
 import onboard_helper as oh
 import stop_hook_event as she
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-2222-4222-8222-222222222222"
 csid_b="agent-bbbb2222"
 raw_plus=json.dumps({"conversationId":"session+123"})
 slot_plus=sl._extract_slot(raw_plus)
 assert slot_plus=="session_123"
 assert host_session_id_from_payload(raw_plus)==""
 assert raw_vendor_session_id_from_payload(raw_plus)=="session+123"
 _seed_home_slot_cache(tmp_path,slot_plus,uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":"session_123"})
 assert oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="ex",model_type="antigravity",workspace=tmp_path,slot=slot_plus,host_harness="antigravity",host_session_id=host_session_id_from_payload(raw_plus))["status"]=="slot_collision"
 slot_rev="session_rev_123"
 raw_rev_plus=json.dumps({"conversationId":"session+rev+123"})
 sent_reqs:list[dict]=[]
 res_first=oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="ex",model_type="antigravity",workspace=tmp_path,slot=slot_rev,host_harness="antigravity",host_session_id=host_session_id_from_payload(raw_rev_plus),raw_host_session_id=raw_vendor_session_id_from_payload(raw_rev_plus),post_json=lambda _u,p,*_a:(sent_reqs.append(p),{"result":{"success":True,"uuid":UUID,"agent_id":"a","client_session_id":CSID,"is_new":True}})[1])
 assert res_first["status"]=="ok" and "host_session" not in sent_reqs[0]["arguments"]
 assert oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="ex",model_type="antigravity",workspace=tmp_path,slot=slot_rev,host_harness="antigravity",host_session_id=slot_rev)["status"]=="slot_collision"
 wr_slot=f"{SLOT}-r46-wrap-ref"
 _seed_home_slot_cache(tmp_path,wr_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 wr_b,wr_t=_trusted_agy_paths(tmp_path,monkeypatch,wr_slot)
 wrapped_refusal={"result":{"content":[{"type":"text","text":"informational banner"},{"type":"text","text":json.dumps({"success":False,"resume_failed":True,"client_session_id":CSID,"error":"session_resolve_miss"})}]}}
 _append(wr_t,{"step_index":1,"type":"USER_INPUT","user_input":"wr"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"wr-s","name":"mcp_unitares-governance_sync_state","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\n"+json.dumps(wrapped_refusal)},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"wr-c","name":"run_command","args":{"CommandLine":"pytest tests/test_after_wrapped_refusal.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 wr_invs,wr_st=to.collect_agy_commands({"conversationId":wr_slot,"artifactDirectoryPath":str(wr_b),"workspacePaths":["/workspace"]},{},slot=wr_slot,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=to._parse_entry_timestamp(t0_iso))
 assert wr_invs==[]and wr_st["foreign_tainted"]is True
 pb_slot=f"{SLOT}-r46-prebind-two-csids"
 pb_b,pb_t=_trusted_agy_paths(tmp_path,monkeypatch,pb_slot)
 _append(pb_t,{"step_index":1,"type":"USER_INPUT","user_input":"pb"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pb-c0","name":"run_command","args":{"CommandLine":"pytest tests/test_pre_first_bind.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pb-i1","name":"mcp_unitares-governance_identity","args":{"client_session_id":"agent-earlier-csid","resume":True}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":"agent-earlier-csid","identity_assurance":{"tier":"strong","caller_proven":True}})},{"step_index":6,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pb-i2","name":"mcp_unitares-governance_identity","args":{"client_session_id":CSID,"resume":True}}]},{"step_index":7,"type":"GENERIC","status":"DONE","content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"identity_assurance":{"tier":"strong","caller_proven":True}})},{"step_index":8,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pb-c1","name":"run_command","args":{"CommandLine":"pytest tests/test_post_second_bind.py -q"}}]},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 pb_invs,_=to.collect_agy_commands({"conversationId":pb_slot,"artifactDirectoryPath":str(pb_b),"workspacePaths":["/workspace"]},{},slot=pb_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert[x["command"]["targets"]for x in pb_invs]==[["tests/test_post_second_bind.py"]]
 rn_slot=f"{SLOT}-r46-renumber"
 rn_b,rn_t=_trusted_agy_paths(tmp_path,monkeypatch,rn_slot)
 rn_rows_1=[{"step_index":1,"type":"USER_INPUT","user_input":"rn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_renum.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"}]
 _append(rn_t,*rn_rows_1)
 rn_i1,rn_st1=to.collect_agy_commands({"conversationId":rn_slot,"artifactDirectoryPath":str(rn_b),"workspacePaths":["/workspace"]},{},slot=rn_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert len(rn_i1)==1
 rn_rows_2=[{** r,"step_index":r["step_index"]+20}for r in rn_rows_1]
 rn_t.write_text("\n".join(json.dumps(x)for x in rn_rows_2)+"\n",encoding="utf-8")
 rn_i2,rn_st2=to.collect_agy_commands({"conversationId":rn_slot,"artifactDirectoryPath":str(rn_b),"workspacePaths":["/workspace"]},rn_st1,slot=rn_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert rn_i2==[]
 rn_tmp=rn_t.parent/"transcript_rot.jsonl"
 rn_tmp.write_text("\n".join(json.dumps({** r,"step_index":r["step_index"]+100})for r in rn_rows_1)+"\n",encoding="utf-8")
 os.replace(rn_tmp,rn_t)
 rn_i3,_=to.collect_agy_commands({"conversationId":rn_slot,"artifactDirectoryPath":str(rn_b),"workspacePaths":["/workspace"]},rn_st2,slot=rn_slot,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert rn_i3==[]
 monkeypatch.setenv("UNITARES_ORCHESTRATED","1")
 monkeypatch.setenv("UNITARES_CLIENT_SESSION_ID","agent:/thread-r46")
 monkeypatch.setenv("UNITARES_ORCHESTRATED_OWNER_PID",str(os.getpid()))
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 gw_str_slot=f"{SLOT}-r46-gw-str"
 gws_b,gws_t=_trusted_agy_paths(tmp_path,monkeypatch,gw_str_slot)
 _append(gws_t,{"step_index":1,"type":"USER_INPUT","user_input":"gws"})
 gw_str_in={"conversationId":gw_str_slot,"artifactDirectoryPath":str(gws_b),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"kwargs":{"tool_name":"start_session","arguments":"{}"}}}}
 gw_str_out=gci._decide_agy(gw_str_in,json.dumps(gw_str_in))
 assert gw_str_out["decision"]=="allow" and isinstance(gw_str_out["overwrite"]["kwargs"]["arguments"],str)
 assert json.loads(gw_str_out["overwrite"]["kwargs"]["arguments"])["client_session_id"]=="agent:/thread-r46"
 monkeypatch.delenv("UNITARES_ORCHESTRATED",raising=False)
 monkeypatch.delenv("UNITARES_CLIENT_SESSION_ID",raising=False)
 monkeypatch.delenv("UNITARES_ORCHESTRATED_OWNER_PID",raising=False)
 monkeypatch.delenv("UNITARES_HOOK_HOST_PID",raising=False)
 v_pyfiles=to.classify_test_command(command="pytest -o python_files=test_good.py",output="1 passed in 0.1s\n",exit_code="0",slot="codex:r46:pyfiles",home=tmp_path,cwd="/workspace")
 assert v_pyfiles["emit"]=="test_passed"
 rec_slot=f"{SLOT}-r46-recover-inc"
 _seed_home_slot_cache(tmp_path,rec_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 rec_tr=_codex_rollout_path(tmp_path,"rollout-r46-rec.jsonl")
 _append(rec_tr,{"type":"session_meta","payload":{"id":rec_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-r1"}})
 with rec_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt json row\n")
 c_drop=_codex_cmd("rec-c1","pytest tests/test_dropped_inc.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rec_slot,timestamp=t1_iso)
 c_drop["payload"]["turn_id"]="t-r1"
 _append(rec_tr,c_drop)
 rec_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":rec_slot,"transcript_path":str(rec_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=rec_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rec_posts.append(b),"ok")[1])=="withheld"
 assert rec_posts==[]
 wh_lines=[json.loads(ln)for ln in(tmp_path/".unitares"/"analysis"/"outcome-tracker-withheld.jsonl").read_text(encoding="utf-8").splitlines()if ln.strip()]
 assert any(r.get("kind")=="scan_incomplete" for r in wh_lines)
 c_ok=_codex_cmd("rec-c2","pytest tests/test_recovered_inc.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rec_slot,timestamp=t3_iso)
 c_ok["payload"]["turn_id"]="t-r2"
 _append(rec_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-r2"}},{"type":"event_msg","timestamp":t2_iso,"payload":{"type":"item_completed","thread_id":rec_slot,"turn_id":"t-r2","item":{"type":"McpToolCall","server":"unitares-governance","tool":"sync_state","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"verdict":"proceed"})}}},c_ok)
 assert to.run(json.dumps({"session_id":rec_slot,"transcript_path":str(rec_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=rec_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rec_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in rec_posts]==[["tests/test_recovered_inc.py"]]
 hb_slot=f"{SLOT}-r46-harness-repl"
 _seed_home_slot_cache(tmp_path,hb_slot,uuid=uuid_b,csid=csid_b,bound_at=None,extra={"cache_bound_at":t2_iso,"onboard_origin":"harness_backstop"})
 hb_b,hb_t=_trusted_agy_paths(tmp_path,monkeypatch,hb_slot)
 _append(hb_t,{"step_index":1,"type":"USER_INPUT","user_input":"t1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"hb-m","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\n"+json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"hb-r","name":"mcp_unitares-governance_sync_state","args":{"client_session_id":CSID}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\n"+json.dumps({"success":False,"resume_failed":True,"error_code":"SESSION_NOT_FOUND","client_session_id":CSID,"error":"rejected"})})
 hb_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":hb_slot,"artifactDirectoryPath":str(hb_b),"workspacePaths":["/workspace"]}),agent_uuid=uuid_b,client_session_id=csid_b,slot=hb_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(hb_posts.append(b),"ok")[1])=="skip_nothing_new"
 _append(hb_t,{"step_index":6,"type":"USER_INPUT","user_input":"t2"},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"hb-c","name":"run_command","args":{"CommandLine":"pytest tests/test_under_harness_b.py -q"}}]},{"step_index":8,"type":"GENERIC","status":"DONE","content":f"Created At: {t3_iso}\nCompleted At: {t3_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert to.run(json.dumps({"conversationId":hb_slot,"artifactDirectoryPath":str(hb_b),"workspacePaths":["/workspace"]}),agent_uuid=uuid_b,client_session_id=csid_b,slot=hb_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(hb_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in hb_posts]==[["tests/test_under_harness_b.py"]]
 lock_dir=tmp_path/"agy-locks"
 lock_dir.mkdir(mode=0o700)
 for idx in range(25):
  p_i=lock_dir/f"inj-slot-{idx}.json"
  lfd=she._open_agy_pretool_lock_fd(p_i)
  assert lfd is not None
  os.close(lfd)
 lock_names=[p.name for p in lock_dir.iterdir()]
 assert all(n.startswith(".shard-")and n.endswith(".lock")for n in lock_names)
 assert len(lock_names)<=16
 target_inj=lock_dir/"inj-timeout.json"
 shard_h=hashlib.sha256(target_inj.name.encode("utf-8")).hexdigest()[0]
 held_fd=os.open(str(lock_dir/f".shard-{shard_h}.lock"),os.O_RDWR|os.O_CREAT,0o600)
 try:
  fcntl.flock(held_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  assert she._open_agy_pretool_lock_fd(target_inj,timeout_s=0.03)is None
 finally:
  os.close(held_fd)
def test_round47_all_eight_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-7777-4777-8777-777777777777"
 csid_b="agent-b777"
 own_slot=f"{SLOT}-r47-own-pre"
 _seed_home_slot_cache(tmp_path,own_slot,uuid=UUID,csid=CSID,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"orchestrated_resume"})
 own_tr=_codex_rollout_path(tmp_path,"rollout-r47-own.jsonl")
 own_c1=_codex_cmd("own-1","pytest tests/test_own_after_bind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=own_slot,timestamp=t2_iso)
 own_c1["payload"]["turn_id"]="t-own"
 _append(own_tr,{"type":"session_meta","payload":{"id":own_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-own"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":own_slot,"turn_id":"t-own","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"bound":True})}}},own_c1)
 own_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":own_slot,"transcript_path":str(own_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=own_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(own_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in own_posts]==[["tests/test_own_after_bind.py"]]
 ag_own_slot=f"{SLOT}-r47-ag-own"
 _seed_home_slot_cache(tmp_path,ag_own_slot,uuid=UUID,csid=CSID,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"orchestrated_resume"})
 ago_b,ago_t=_trusted_agy_paths(tmp_path,monkeypatch,ag_own_slot)
 _append(ago_t,{"step_index":1,"type":"USER_INPUT","user_input":"own"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ao-b","name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\n"+json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"bound":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"ao-c","name":"run_command","args":{"CommandLine":"pytest tests/test_agy_own_pre.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 ago_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":ag_own_slot,"artifactDirectoryPath":str(ago_b),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=ag_own_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(ago_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in ago_posts]==[["tests/test_agy_own_pre.py"]]
 rep_slot=f"{SLOT}-r47-rep"
 _seed_home_slot_cache(tmp_path,rep_slot,uuid=uuid_b,csid=csid_b,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"harness_backstop"})
 rep_tr=_codex_rollout_path(tmp_path,"rollout-r47-rep.jsonl")
 rep_ca=_codex_cmd("rep-ca","pytest tests/test_under_a_before_cutoff.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rep_slot,timestamp=t2_iso)
 rep_ca["payload"]["turn_id"]="t-rep1"
 _append(rep_tr,{"type":"session_meta","payload":{"id":rep_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rep1"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":rep_slot,"turn_id":"t-rep1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}}},rep_ca)
 rep_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":rep_slot,"transcript_path":str(rep_tr)}),agent_uuid=uuid_b,client_session_id=csid_b,slot=rep_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rep_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert rep_posts==[]
 rep_cb=_codex_cmd("rep-cb","pytest tests/test_under_b_after_cutoff.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rep_slot,timestamp=t4_iso)
 rep_cb["payload"]["turn_id"]="t-rep2"
 _append(rep_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rep2"}},rep_cb)
 assert to.run(json.dumps({"session_id":rep_slot,"transcript_path":str(rep_tr)}),agent_uuid=uuid_b,client_session_id=csid_b,slot=rep_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rep_posts.append(b),"ok")[1])=="sent"
 assert[(p["agent_uuid"],p["detail"]["targets"])for p in rep_posts]==[(uuid_b,["tests/test_under_b_after_cutoff.py"])]
 inc_slot=f"{SLOT}-r47-inc"
 _seed_home_slot_cache(tmp_path,inc_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 inc_tr=_codex_rollout_path(tmp_path,"rollout-r47-inc.jsonl")
 _append(inc_tr,{"type":"session_meta","payload":{"id":inc_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-i1"}})
 with inc_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt\n")
 st_ev={"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_started","thread_id":inc_slot,"turn_id":"t-i1","item":{"id":"paired-1","type":"CommandExecution","command":"pytest tests/test_paired_inc.py -q"}}}
 lt_ev={"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":inc_slot,"turn_id":"t-i1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"list_tools","arguments":{},"status":"completed","result":json.dumps({"success":True})}}}
 cm_ev=_codex_cmd("paired-1","pytest tests/test_paired_inc.py -q",code=0,output="1 passed in 0.1s\n",thread_id=inc_slot,timestamp=t2_iso)
 cm_ev["payload"]["turn_id"]="t-i1"
 _append(inc_tr,st_ev,lt_ev,cm_ev)
 inc_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":inc_slot,"transcript_path":str(inc_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=inc_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(inc_posts.append(b),"ok")[1])=="withheld"
 assert inc_posts==[]
 wh_rows=[json.loads(ln)for ln in(tmp_path/".unitares"/"analysis"/"outcome-tracker-withheld.jsonl").read_text(encoding="utf-8").splitlines()if ln.strip()]
 assert wh_rows[-1]["kind"]=="scan_incomplete" and wh_rows[-1]["suppress_reason"]=="scan_incomplete" and wh_rows[-1]["dropped_commands"]==1
 with inc_tr.open("a",encoding="utf-8")as fh:
  fh.write("{corrupt2\n")
 imm_sync={"type":"event_msg","timestamp":t3_iso,"payload":{"type":"item_completed","thread_id":inc_slot,"turn_id":"t-i1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"sync_state","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"verdict":"proceed"})}}}
 imm_cmd=_codex_cmd("imm-ok","pytest tests/test_immediate_after_corrupt.py -q",code=0,output="1 passed in 0.1s\n",thread_id=inc_slot,timestamp=t4_iso)
 imm_cmd["payload"]["turn_id"]="t-i1"
 _append(inc_tr,imm_sync,imm_cmd)
 assert to.run(json.dumps({"session_id":inc_slot,"transcript_path":str(inc_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=inc_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(inc_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in inc_posts]==[["tests/test_immediate_after_corrupt.py"]]
 gwn_slot=f"{SLOT}-r47-gwn"
 _seed_home_slot_cache(tmp_path,gwn_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gwn_b,gwn_t=_trusted_agy_paths(tmp_path,monkeypatch,gwn_slot)
 _append(gwn_t,{"step_index":1,"type":"USER_INPUT","user_input":"gwn"})
 for ns_name in("mcp_unitares-governance_start_session","mcp__unitares-governance__start_session"):
  gwn_in={"conversationId":gwn_slot,"artifactDirectoryPath":str(gwn_b),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":ns_name,"arguments":{"force_new":True}}}}
  assert gci._decide_agy(gwn_in,json.dumps(gwn_in))["decision"]=="deny"
  gwn_kw={"conversationId":gwn_slot,"artifactDirectoryPath":str(gwn_b),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"kwargs":{"kwargs":{"tool_name":ns_name,"arguments":{"force_new":True}}}}}}
  assert gci._decide_agy(gwn_kw,json.dumps(gwn_kw))["decision"]=="deny"
 led_scope="codex:r47:delayed"
 v_f100=to.classify_test_command(command="pytest tests/test_x.py -q",output="1 failed in 0.1s\n",exit_code="1",slot=led_scope,home=tmp_path,cwd="/workspace",now=100.0)
 assert v_f100["emit"]=="test_failed"
 v_d90=to.classify_test_command(command="pytest tests/test_y.py -q",output="1 passed in 0.1s\n",exit_code="0",slot=led_scope,home=tmp_path,cwd="/workspace",now=90.0)
 assert v_d90["emit"]=="test_passed" and v_d90["resolved_after_s"]is None
 v_p110=to.classify_test_command(command="pytest tests/test_x.py -q",output="1 passed in 0.1s\n",exit_code="0",slot=led_scope,home=tmp_path,cwd="/workspace",now=110.0)
 assert v_p110["emit"]=="test_passed" and v_p110["resolved_after_s"]==10.0
def test_round48_all_eight_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import subprocess
 import time as _time
 import governance_call_inject as gci
 import stop_hook_event as she
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-8888-4888-8888-888888888888"
 csid_b="agent-b888"
 uuid_c="cccccccc-8888-4888-8888-888888888888"
 csid_c="agent-c888"
 col_slot="session_123"
 _seed_home_slot_cache(tmp_path,col_slot,uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":"session.123"})
 repo_root=Path(__file__).resolve().parents[1]
 pre_in={"session_id":col_slot,"tool_name":"mcp__unitares-governance__start_session","tool_use_id":"tu-col-1","tool_input":{"force_new":True}}
 pre_res=subprocess.run(["/bin/bash",str(repo_root/"hooks"/"pre-governance-call"),"--host","codex"],input=json.dumps(pre_in),text=True,capture_output=True,cwd=str(tmp_path),env={** os.environ,"HOME":str(tmp_path)})
 assert pre_res.returncode==0 and "session.123" in pre_res.stdout
 post_in={"session_id":col_slot,"tool_name":"mcp__unitares-governance__start_session","tool_use_id":"tu-col-1","tool_input":{"force_new":True},"tool_response":{"content":[{"type":"text","text":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}]}}
 subprocess.run(["/bin/bash",str(repo_root/"hooks"/"post-identity"),"--host","codex"],input=json.dumps(post_in),text=True,capture_output=True,cwd=str(tmp_path),env={** os.environ,"HOME":str(tmp_path)},check=True)
 saved_col=json.loads((tmp_path/".unitares"/to._slot_filename(col_slot)).read_text(encoding="utf-8"))
 assert saved_col["uuid"]==UUID and saved_col["host_session_id"]=="session.123"
 mx_slot=f"{SLOT}-r48-mixed"
 _seed_home_slot_cache(tmp_path,mx_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 mxb,mxt=_trusted_agy_paths(tmp_path,monkeypatch,mx_slot)
 _append(mxt,{"step_index":1,"type":"USER_INPUT","user_input":"mx"})
 mx_in={"conversationId":mx_slot,"artifactDirectoryPath":str(mxb),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"start_session","kwargs":{"arguments":{"force_new":True}}}}}
 assert gci._decide_agy(mx_in,json.dumps(mx_in))["decision"]=="deny"
 mh_slot=f"{SLOT}-r48-multi-hist"
 _seed_home_slot_cache(tmp_path,mh_slot,uuid=uuid_b,csid=csid_b,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"harness_backstop"})
 mh_tr=_codex_rollout_path(tmp_path,"rollout-r48-mh.jsonl")
 _append(mh_tr,{"type":"session_meta","payload":{"id":mh_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-mh1"}},{"type":"event_msg","timestamp":t0_iso,"payload":{"type":"item_completed","thread_id":mh_slot,"turn_id":"t-mh1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":mh_slot,"turn_id":"t-mh1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":csid_c},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_c,"client_session_id":csid_c,"bound":True})}}})
 mh_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":mh_slot,"transcript_path":str(mh_tr)}),agent_uuid=uuid_b,client_session_id=csid_b,slot=mh_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(mh_posts.append(b),"ok")[1])=="skip_nothing_new"
 mh_c2=_codex_cmd("mh-c2","pytest tests/test_after_multi_hist.py -q",code=0,output="1 passed in 0.1s\n",thread_id=mh_slot,timestamp=t4_iso)
 mh_c2["payload"]["turn_id"]="t-mh2"
 _append(mh_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-mh2"}},mh_c2)
 assert to.run(json.dumps({"session_id":mh_slot,"transcript_path":str(mh_tr)}),agent_uuid=uuid_b,client_session_id=csid_b,slot=mh_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(mh_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in mh_posts]==[["tests/test_after_multi_hist.py"]]
 fb_slot=f"{SLOT}-r48-failed-bind"
 _seed_home_slot_cache(tmp_path,fb_slot,uuid=UUID,csid=CSID,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"harness_backstop"})
 fb_tr=_codex_rollout_path(tmp_path,"rollout-r48-fb.jsonl")
 fb_c1=_codex_cmd("fb-c1","pytest tests/test_before_failed_bind.py -q",code=0,output="1 passed in 0.1s\n",thread_id=fb_slot,timestamp=t0_iso)
 fb_c1["payload"]["turn_id"]="t-fb1"
 _append(fb_tr,{"type":"session_meta","payload":{"id":fb_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-fb1"}},fb_c1,{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":fb_slot,"turn_id":"t-fb1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":False,"error":"transient"})}}})
 fb_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":fb_slot,"transcript_path":str(fb_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=fb_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(fb_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in fb_posts]==[["tests/test_before_failed_bind.py"]]
 df_scope="codex:r48:delayed-fail"
 assert to.classify_test_command(command="pytest tests/test_df.py -q",output="1 failed in 0.1s\n",exit_code="1",slot=df_scope,home=tmp_path,cwd="/workspace",now=100.0)["emit"]=="test_failed"
 assert to.classify_test_command(command="pytest tests/test_df.py -q",output="1 failed in 0.1s\n",exit_code="1",slot=df_scope,home=tmp_path,cwd="/workspace",now=90.0)["emit"]=="test_failed"
 v_df95=to.classify_test_command(command="pytest tests/test_df.py -q",output="1 passed in 0.1s\n",exit_code="0",slot=df_scope,home=tmp_path,cwd="/workspace",now=95.0)
 assert v_df95["emit"]=="test_passed" and v_df95["resolved_after_s"]is None
 v_df110=to.classify_test_command(command="pytest tests/test_df.py -q",output="1 passed in 0.1s\n",exit_code="0",slot=df_scope,home=tmp_path,cwd="/workspace",now=110.0)
 assert v_df110["emit"]=="test_passed" and v_df110["resolved_after_s"]==10.0
 assert gci._identity_call_mints_without_proof({"name":"X"})is True
 nm_slot=f"{SLOT}-r48-name-mint"
 nm_ws=tmp_path/"nm_ws"
 nm_ws.mkdir()
 nmb,nmt=_trusted_agy_paths(tmp_path,monkeypatch,nm_slot)
 _append(nmt,{"step_index":1,"type":"USER_INPUT","user_input":"nm"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"nm-1","name":"mcp_unitares-governance_identity","args":{"name":"X"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"identity_status":"created","is_new":True})})
 assert she._recover_agy_identity_with_status({"conversationId":nm_slot,"artifactDirectoryPath":str(nmb)},workspace=nm_ws,slot=nm_slot)==she._RECOVER_COMMITTED
 cnm_slot=f"{SLOT}-r48-cdx-nm"
 _seed_home_slot_cache(tmp_path,cnm_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 cnm_tr=_codex_rollout_path(tmp_path,"rollout-r48-cnm.jsonl")
 cnm_c1=_codex_cmd("cnm-1","pytest tests/test_after_name_mint.py -q",code=0,output="1 passed in 0.1s\n",thread_id=cnm_slot,timestamp=t3_iso)
 cnm_c1["payload"]["turn_id"]="t-cnm"
 _append(cnm_tr,{"type":"session_meta","payload":{"id":cnm_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-cnm"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":cnm_slot,"turn_id":"t-cnm","item":{"type":"McpToolCall","server":"unitares-governance","tool":"identity","arguments":{"name":"X","force_new":"true"},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"identity_status":"created"})}}},cnm_c1)
 cnm_invs,cnm_st=to.collect_codex_commands(str(cnm_tr),{},slot=cnm_slot,home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID,bind_ts=to._parse_entry_timestamp(t0_iso))
 assert cnm_invs==[]and cnm_st["foreign_tainted"]is True
 cdir=tmp_path/".unitares"/to.CURSOR_DIRNAME
 cdir.mkdir(parents=True,exist_ok=True)
 stale_cur=cdir/"cursor-stale123.json"
 stale_cur.write_text("{}",encoding="utf-8")
 stale_lk=cdir/".disabled-shard-a.lock"
 stale_lk.write_text("",encoding="utf-8")
 old_ct=_time.time()-(to.CURSOR_RETENTION_S+600.0)
 os.utime(stale_cur,(old_ct,old_ct))
 os.utime(stale_lk,(old_ct,old_ct))
 to._prune_stale_cursor_files(cdir)
 assert not stale_cur.exists()and stale_lk.exists()
def test_round49_all_ten_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import subprocess
 import time as _time
 import governance_call_inject as gci
 import onboard_helper as oh
 import stop_hook_event as she
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-9999-4999-8999-999999999999"
 csid_b="agent-b999"
 repo_root=Path(__file__).resolve().parents[1]
 bs_slot="session_123"
 _seed_home_slot_cache(tmp_path,bs_slot,uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":"session.123"})
 bsb,bst=_trusted_agy_paths(tmp_path,monkeypatch,"session+123")
 _append(bst,{"step_index":1,"type":"USER_INPUT","user_input":"bs"})
 bs_coll={"conversationId":"session+123","artifactDirectoryPath":str(bsb),"toolCall":{"name":"mcp_unitares-governance_bind_session","args":{"client_session_id":CSID}}}
 assert gci._decide_agy(bs_coll,json.dumps(bs_coll))["decision"]=="deny"
 own_b,own_t=_trusted_agy_paths(tmp_path,monkeypatch,"session.123")
 _append(own_t,{"step_index":1,"type":"USER_INPUT","user_input":"bs-own"})
 bs_own={"conversationId":"session.123","artifactDirectoryPath":str(own_b),"toolCall":{"name":"mcp_unitares-governance_bind_session","args":{"client_session_id":"agent-new-csid"}}}
 assert gci._decide_agy(bs_own,json.dumps(bs_own))["decision"]=="allow"
 sb_slot=f"{SLOT}-r49-samebatch"
 sb_ws=tmp_path/"sb_ws"
 sb_ws.mkdir()
 _seed_home_slot_cache(tmp_path,sb_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 sbb,sbt=_trusted_agy_paths(tmp_path,monkeypatch,sb_slot)
 _append(sbt,{"step_index":1,"type":"USER_INPUT","user_input":"sb"})
 tfp_sb=she._compute_agy_turn_fp_from_lines(sbt.read_bytes().splitlines(),truncated_at_start=False,transcript_path=str(sbt))
 she.record_agy_pretool_injection(sb_slot,call_id="sy-rej",tool="sync_state",csid=CSID,turn_fp=tfp_sb)
 _append(sbt,{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-reconf","name":"mcp_unitares-governance_identity","args":{"client_session_id":CSID,"resume":True}},{"id":"sy-rej","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"identity_assurance":{"tier":"strong","caller_proven":True}})},{"step_index":4,"type":"GENERIC","status":"DONE","completed_at":t2_iso,"content":json.dumps({"success":False,"resume_failed":True,"error":"session_resolve_miss"})})
 assert she._recover_agy_identity_with_status({"conversationId":sb_slot,"artifactDirectoryPath":str(sbb)},workspace=sb_ws,slot=sb_slot)==she._RECOVER_COMMITTED
 nxt_sy={"conversationId":sb_slot,"artifactDirectoryPath":str(sbb),"toolCall":{"id":"sy-next","name":"mcp_unitares-governance_sync_state","args":{}}}
 assert "overwrite" not in gci._decide_agy(nxt_sy,json.dumps(nxt_sy))
 conc_slot="session_conc"
 def _racier_post(_u,_p,*_a):
  w_res=oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="a",model_type="antigravity",workspace=tmp_path,slot=conc_slot,host_harness="antigravity",host_session_id="session.conc",post_json=lambda*_x:{"result":{"success":True,"uuid":UUID,"agent_id":"a","client_session_id":CSID,"is_new":True}})
  assert w_res["status"]=="ok"
  return{"result":{"success":True,"uuid":uuid_b,"agent_id":"b","client_session_id":csid_b,"is_new":True}}
 conc_res=oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="b",model_type="antigravity",workspace=tmp_path,slot=conc_slot,host_harness="antigravity",host_session_id="session_conc",post_json=_racier_post)
 assert conc_res["status"]=="slot_collision" and "uuid" not in conc_res
 rw_slot=f"{SLOT}-r49-rw"
 _seed_home_slot_cache(tmp_path,rw_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 rwb,rwt=_trusted_agy_paths(tmp_path,monkeypatch,rw_slot)
 row_a=[{"step_index":1,"type":"USER_INPUT","user_input":"rw"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_rw_a.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"}]
 _append(rwt,*row_a)
 rw_payload=json.dumps({"conversationId":rw_slot,"artifactDirectoryPath":str(rwb),"workspacePaths":["/workspace"]})
 rw_posts:list[dict]=[]
 assert to.run(rw_payload,agent_uuid=UUID,client_session_id=CSID,slot=rw_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rw_posts.append(b),"ok")[1])=="sent"
 assert to.run(rw_payload,agent_uuid=UUID,client_session_id=CSID,slot=rw_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rw_posts.append(b),"ok")[1])=="skip_nothing_new"
 row_b=[{"step_index":1,"type":"USER_INPUT","user_input":"rw"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_rw_b.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"}]
 assert len("\n".join(json.dumps(x)for x in row_b)+"\n")==len("\n".join(json.dumps(x)for x in row_a)+"\n")
 rwt.write_text("\n".join(json.dumps(x)for x in row_b)+"\n",encoding="utf-8")
 assert to.run(rw_payload,agent_uuid=UUID,client_session_id=CSID,slot=rw_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rw_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in rw_posts]==[["tests/test_rw_a.py"],["tests/test_rw_b.py"]]
 ht_slot=f"{SLOT}-r49-hist-tf"
 _seed_home_slot_cache(tmp_path,ht_slot,uuid=UUID,csid=CSID,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"orchestrated_resume"})
 ht_tr=_codex_rollout_path(tmp_path,"rollout-r49-ht.jsonl")
 _append(ht_tr,{"type":"session_meta","payload":{"id":ht_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ht1"}},{"type":"event_msg","timestamp":t0_iso,"payload":{"type":"item_completed","thread_id":ht_slot,"turn_id":"t-ht1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"bind_session","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"bound":True})}}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":ht_slot,"turn_id":"t-ht1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}})
 ht_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":ht_slot,"transcript_path":str(ht_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=ht_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(ht_posts.append(b),"ok")[1])=="skip_nothing_new"
 ht_c2=_codex_cmd("ht-c2","pytest tests/test_post_resume_ok.py -q",code=0,output="1 passed in 0.1s\n",thread_id=ht_slot,timestamp=t4_iso)
 ht_c2["payload"]["turn_id"]="t-ht2"
 _append(ht_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-ht2"}},ht_c2)
 assert to.run(json.dumps({"session_id":ht_slot,"transcript_path":str(ht_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=ht_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(ht_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in ht_posts]==[["tests/test_post_resume_ok.py"]]
 ph_scope="codex:r49:phantom"
 assert to.classify_test_command(command="pytest tests/test_ph.py -q",output="1 failed in 0.1s\n",exit_code="1",slot=ph_scope,home=tmp_path,cwd="/workspace",now=100.0)["emit"]=="test_failed"
 v_ph110=to.classify_test_command(command="pytest tests/test_ph.py -q",output="1 passed in 0.1s\n",exit_code="0",slot=ph_scope,home=tmp_path,cwd="/workspace",now=110.0)
 assert v_ph110["resolved_after_s"]==10.0
 assert to.classify_test_command(command="pytest tests/test_ph.py -q",output="1 failed in 0.1s\n",exit_code="1",slot=ph_scope,home=tmp_path,cwd="/workspace",now=90.0)["emit"]=="test_failed"
 v_ph120=to.classify_test_command(command="pytest tests/test_ph.py -q",output="1 passed in 0.1s\n",exit_code="0",slot=ph_scope,home=tmp_path,cwd="/workspace",now=120.0)
 assert v_ph120["resolved_after_s"]is None
 raw_cli=subprocess.run([sys.executable,str(repo_root/"scripts"/"_slot_from_stdin.py"),"--raw-host-session-id"],input=json.dumps({"session_id":"session+123"}),text=True,capture_output=True,check=True)
 assert raw_cli.stdout.strip()=="session+123"
 tag_coll={"session_id":bs_slot,"tool_name":"mcp__unitares-governance__store_finding","tool_input":{"summary":"s","tags":["Upper_Tag"]}}
 tag_dec=gci._decide("claude",tag_coll,json.dumps(tag_coll))
 assert tag_dec is not None and tag_dec["hookSpecificOutput"]["updatedInput"]["tags"]==["upper-tag"]and "client_session_id" not in tag_dec["hookSpecificOutput"]["updatedInput"]
 c_root=tmp_path/".unitares"/to.CURSOR_DIRNAME
 assert all(not p.name.endswith(".json.lock")for p in c_root.iterdir())
def test_round50_all_seven_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci
 import stop_hook_event as she
 from _session_lookup import colliding_slot_owner_for_hook,load_usable_session_for_hook
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-5050-4050-8050-505050505050"
 csid_b="agent-b5050"
 hb_c_slot=f"{SLOT}-r50-hb-codex"
 _seed_home_slot_cache(tmp_path,hb_c_slot,uuid=uuid_b,csid=csid_b,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"harness_backstop"})
 hb_c_tr=_codex_rollout_path(tmp_path,"rollout-r50-hbc.jsonl")
 hb_t2_cmd=_codex_cmd("hbc-t2","pytest tests/test_prior_u_turn2.py -q",code=0,output="1 passed in 0.1s\n",thread_id=hb_c_slot,timestamp=t2_iso)
 hb_t2_cmd["payload"]["turn_id"]="t-hb2"
 _append(hb_c_tr,{"type":"session_meta","payload":{"id":hb_c_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-hb1"}},{"type":"event_msg","timestamp":t0_iso,"payload":{"type":"item_completed","thread_id":hb_c_slot,"turn_id":"t-hb1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-hb2"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":hb_c_slot,"turn_id":"t-hb2","item":{"type":"McpToolCall","server":"unitares-governance","tool":"sync_state","arguments":{"client_session_id":CSID},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"verdict":"proceed"})}}},hb_t2_cmd)
 hbc_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":hb_c_slot,"transcript_path":str(hb_c_tr)}),agent_uuid=uuid_b,client_session_id=csid_b,slot=hb_c_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(hbc_posts.append(b),"ok")[1])=="skip_nothing_new"
 hb_t3_cmd=_codex_cmd("hbc-t3","pytest tests/test_new_v_turn3.py -q",code=0,output="1 passed in 0.1s\n",thread_id=hb_c_slot,timestamp=t4_iso)
 hb_t3_cmd["payload"]["turn_id"]="t-hb3"
 _append(hb_c_tr,{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-hb3"}},hb_t3_cmd)
 assert to.run(json.dumps({"session_id":hb_c_slot,"transcript_path":str(hb_c_tr)}),agent_uuid=uuid_b,client_session_id=csid_b,slot=hb_c_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(hbc_posts.append(b),"ok")[1])=="sent"
 assert[(p["agent_uuid"],p["detail"]["targets"],p["detail"]["evidence_channel"])for p in hbc_posts]==[(uuid_b,["tests/test_new_v_turn3.py"],"host_transcript")]
 hb_a_slot=f"{SLOT}-r50-hb-agy"
 _seed_home_slot_cache(tmp_path,hb_a_slot,uuid=uuid_b,csid=csid_b,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"harness_backstop"})
 hbab,hbat=_trusted_agy_paths(tmp_path,monkeypatch,hb_a_slot)
 _append(hbat,{"step_index":1,"type":"USER_INPUT","user_input":"t1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t0_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"USER_INPUT","user_input":"t2"},{"step_index":5,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-u","name":"run_command","args":{"CommandLine":"pytest tests/test_agy_u_turn2.py -q"}}]},{"step_index":6,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 hba_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":hb_a_slot,"artifactDirectoryPath":str(hbab),"workspacePaths":["/workspace"]}),agent_uuid=uuid_b,client_session_id=csid_b,slot=hb_a_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(hba_posts.append(b),"ok")[1])=="skip_nothing_new"
 pg_slot=f"{SLOT}-r50-pg-cut"
 pg_tr=_codex_rollout_path(tmp_path,"rollout-r50-pg.jsonl")
 pg_cmd=_codex_cmd("pg-c1","pytest tests/test_pg_foreign.py -q",code=0,output="1 passed in 0.1s\n",thread_id=pg_slot,timestamp=t2_iso)
 pg_cmd["payload"]["turn_id"]="t-pg1"
 pad_row={"type":"event_msg","payload":{"type":"agent_message","text":"x"*1100}}
 _append(pg_tr,{"type":"session_meta","payload":{"id":pg_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-pg1"}},{"type":"event_msg","timestamp":t0_iso,"payload":{"type":"item_completed","thread_id":pg_slot,"turn_id":"t-pg1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})}}},pad_row,pad_row,pg_cmd)
 monkeypatch.setattr(to,"MAX_GAP_BIND_SCAN_BYTES",1000)
 for ig_flag in(False,True):
  inv1,st1=to.collect_codex_commands(str(pg_tr),{},slot=pg_slot,home=tmp_path,target_agent_uuid=uuid_b,target_client_session_id=csid_b,refusal_cutoff_ts=to._parse_entry_timestamp(t3_iso),is_auto_origin=True,ignore_pre_turn_binds=ig_flag,read_bound=1000)
  assert inv1==[]and st1.get("cold_gap_scan")is True
  inv2,st2=to.collect_codex_commands(str(pg_tr),st1,slot=pg_slot,home=tmp_path,target_agent_uuid=uuid_b,target_client_session_id=csid_b,refusal_cutoff_ts=to._parse_entry_timestamp(t3_iso),is_auto_origin=True,ignore_pre_turn_binds=ig_flag,read_bound=1000)
  assert inv2==[]and st2.get("cold_gap_scan")is False
 _seed_home_slot_cache(tmp_path,"session_123",uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":"session_123"})
 assert colliding_slot_owner_for_hook(json.dumps({"session_id":"session.123"}))=="session_123"
 bs_raw_sid={"session_id":"session.123","tool_name":"mcp__unitares-governance__bind_session","tool_input":{"client_session_id":CSID}}
 assert gci._decide("claude",bs_raw_sid,json.dumps(bs_raw_sid))["hookSpecificOutput"]["permissionDecision"]=="deny"
 _seed_home_slot_cache(tmp_path,"owner_dot",uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"host_session_id":"owner.dot"})
 assert load_usable_session_for_hook(tmp_path,json.dumps({"session_id":"owner.dot"}))["uuid"]==UUID
 assert colliding_slot_owner_for_hook(json.dumps({"session_id":"owner+dot"}))=="owner.dot"
 gw_slot=f"{SLOT}-r50-gw"
 _seed_home_slot_cache(tmp_path,gw_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gwb,gwt=_trusted_agy_paths(tmp_path,monkeypatch,gw_slot)
 _append(gwt,{"step_index":1,"type":"USER_INPUT","user_input":"gw"})
 gw_agy={"conversationId":gw_slot,"artifactDirectoryPath":str(gwb),"toolCall":{"id":"gw-kw","name":"mcp_unitares-governance_use_tool","args":{"tool_name":"check_working_state","arguments":{"kwargs":{"agent_uuid":uuid_b}}}}}
 assert "overwrite" not in gci._decide_agy(gw_agy,json.dumps(gw_agy))
 gw_cl={"session_id":gw_slot,"tool_name":"mcp__unitares-governance__use_tool","tool_input":{"tool_name":"check_working_state","arguments":{"kwargs":{"agent_uuid":uuid_b}}}}
 assert gci._decide("claude",gw_cl,json.dumps(gw_cl))is None
 rot_slot=f"{SLOT}-r50-rot"
 _seed_home_slot_cache(tmp_path,rot_slot,uuid=UUID,csid=CSID)
 rotb,rott=_trusted_agy_paths(tmp_path,monkeypatch,rot_slot)
 noid_pl={"type":"PLANNER_RESPONSE","tool_calls":[{"name":"run_command","args":{"CommandLine":"pytest tests/test_noid.py -q"}}]}
 noid_g={"type":"GENERIC","status":"DONE","content":"Command exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"}
 _append(rott,{"step_index":1,"type":"USER_INPUT","user_input":"rot"},{** noid_pl,"step_index":2},{** noid_g,"step_index":3})
 rot_posts:list[dict]=[]
 rot_pay=json.dumps({"conversationId":rot_slot,"artifactDirectoryPath":str(rotb),"workspacePaths":["/workspace"]})
 assert to.run(rot_pay,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="sent"
 _append(rott,{** noid_pl,"step_index":4},{** noid_g,"step_index":5})
 assert to.run(rot_pay,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="sent"
 assert len(rot_posts)==2
 rot_tmp0=rott.parent/"transcript.jsonl.rot0"
 rot_tmp0.write_text(rott.read_text(encoding="utf-8"),encoding="utf-8")
 os.chmod(rot_tmp0,0o600)
 rot_tmp0.replace(rott)
 assert to.run(rot_pay,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert len(rot_posts)==2
 id_pl={"type":"PLANNER_RESPONSE","tool_calls":[{"id":"dup-id","name":"run_command","args":{"CommandLine":"pytest tests/test_id_rot.py -q"}}]}
 _append(rott,{** id_pl,"step_index":6},{"step_index":7,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert to.run(rot_pay,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="sent"
 saved_lines=rott.read_text(encoding="utf-8")
 rot_tmp=rott.parent/"transcript.jsonl.rot"
 rot_tmp.write_text(saved_lines,encoding="utf-8")
 os.chmod(rot_tmp,0o600)
 rot_tmp.replace(rott)
 _append(rott,{** id_pl,"step_index":8},{"step_index":9,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert to.run(rot_pay,agent_uuid=UUID,client_session_id=CSID,slot=rot_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rot_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in rot_posts]==[["tests/test_noid.py"],["tests/test_noid.py"],["tests/test_id_rot.py"],["tests/test_id_rot.py"]]
 pin_slot=f"{SLOT}-r50-pin"
 she.record_agy_pretool_injection(pin_slot,call_id="call_1",tool="sync_state",csid=CSID,turn_fp="tfp-1",pinned=True)
 she.record_agy_pretool_injection(pin_slot,call_id="call_1",tool="sync_state",csid=csid_b,turn_fp="tfp-2",pinned=False)
 pin_recs=she.load_agy_pretool_injections(pin_slot)
 assert[(r["turn_fp"],r["csid"],bool(r.get("pinned")))for r in pin_recs]==[("tfp-1",CSID,True),("tfp-2",csid_b,False)]
def test_round51_all_nine_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci
 import stop_hook_event as she
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-5151-4151-8151-515151515151"
 csid_b="agent-b5151"
 repo_root=Path(__file__).resolve().parents[1]
 kw_slot=f"{SLOT}-r51-kw-mint"
 _seed_home_slot_cache(tmp_path,kw_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 kwb,kwt=_trusted_agy_paths(tmp_path,monkeypatch,kw_slot)
 _append(kwt,{"step_index":1,"type":"USER_INPUT","user_input":"kw"})
 kw_agy_dup={"conversationId":kw_slot,"artifactDirectoryPath":str(kwb),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"kwargs":{"force_new":True}}}}
 assert gci._decide_agy(kw_agy_dup,json.dumps(kw_agy_dup))["decision"]=="deny"
 kw_agy_ho={"conversationId":kw_slot,"artifactDirectoryPath":str(kwb),"toolCall":{"name":"mcp_unitares-governance_start_session","args":{"kwargs":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}}
 assert gci._decide_agy(kw_agy_ho,json.dumps(kw_agy_ho))["decision"]=="allow"
 kw_cl_dup={"session_id":kw_slot,"tool_name":"mcp__unitares-governance__start_session","tool_input":{"kwargs":{"force_new":True}}}
 assert gci._decide("claude",kw_cl_dup,json.dumps(kw_cl_dup))["hookSpecificOutput"]["permissionDecision"]=="deny"
 kw_cl_ho={"session_id":kw_slot,"tool_name":"mcp__unitares-governance__start_session","tool_input":{"kwargs":{"force_new":True,"parent_agent_id":UUID,"spawn_reason":"explicit"}}}
 assert gci._decide("claude",kw_cl_ho,json.dumps(kw_cl_ho))is None
 for outer_flag in({"credentials_withheld":True},{"archived":True}):
  env_txt=json.dumps({** outer_flag,"result":{"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True}})
  cand_env=she._parse_onboard_json_lines(env_txt)
  assert cand_env is not None and cand_env["_non_binding"]is True
  assert she.resolve_agy_turn_candidates([(cand_env,{"tool":"start_session"})],current={},inherited=True,slot="s")==(None,False)
  parsed_vb=to._parse_valid_binding_json_lines(env_txt,tool_hint="start_session")
  assert parsed_vb is None or parsed_vb.get("_non_binding")is True
  assert to._apply_slot_binding_event(parsed_vb,tool="start_session",prior_seen_uuid="",target_agent_uuid=uuid_b,target_client_session_id=csid_b,prior_tainted=False)[3]is False
 st_slot=f"{SLOT}-r51-stale-rec"
 st_ws=tmp_path/"st_ws"
 st_ws.mkdir()
 _seed_home_slot_cache(tmp_path,st_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 stb,stt=_trusted_agy_paths(tmp_path,monkeypatch,st_slot)
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2048)
 she.record_agy_pretool_injection(st_slot,call_id="call_1",tool="sync_state",csid=CSID,turn_fp="tfp-turn-1",last_step=2)
 _append(stt,{"step_index":1,"type":"USER_INPUT","user_input":"t2"},{"step_index":2,"type":"PLANNER_RESPONSE","content":"y"*4096},{"step_index":10,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"call_1","name":"mcp_unitares-governance_sync_state","args":{}}]},{"step_index":11,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"refused":True,"surface_context":{"resume_rejected_reason":"stable_session_id_rejected"},"reason":"no_such_agent"})})
 assert she._recover_agy_identity_with_status({"conversationId":st_slot,"artifactDirectoryPath":str(stb)},workspace=st_ws,slot=st_slot)!=she._RECOVER_COMMITTED
 st_cached=json.loads((tmp_path/".unitares"/to._slot_filename(st_slot)).read_text(encoding="utf-8"))
 assert st_cached.get("prior_process")is not True
 monkeypatch.setattr(she,"_AGY_TRANSCRIPT_TAIL_BYTES",2*1024*1024)
 crw_slot=f"{SLOT}-r51-codex-rw"
 _seed_home_slot_cache(tmp_path,crw_slot,uuid=UUID,csid=CSID)
 crw_tr=_codex_rollout_path(tmp_path,"rollout-r51-crw.jsonl")
 crw_c1=_codex_cmd("crw-1","pytest tests/test_crw_a.py -q",code=0,output="1 passed in 0.1s\n",thread_id=crw_slot,timestamp=t0_iso)
 crw_c1["payload"]["turn_id"]="t-crw1"
 pad_a={"type":"event_msg","payload":{"type":"agent_message","text":"a"*320}}
 rows_orig=[{"type":"session_meta","payload":{"id":crw_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-crw1"}},pad_a,crw_c1]
 _append(crw_tr,*rows_orig)
 crw_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":crw_slot,"transcript_path":str(crw_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=crw_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(crw_posts.append(b),"ok")[1])=="sent"
 crw_c2=_codex_cmd("crw-2","pytest tests/test_crw_b.py -q",code=0,output="1 passed in 0.1s\n",thread_id=crw_slot,timestamp=t2_iso)
 crw_c2["payload"]["turn_id"]="t-crw1"
 rows_rw=[{"type":"session_meta","payload":{"id":crw_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-crw1"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":crw_slot,"turn_id":"t-crw1","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}},crw_c1,crw_c2]
 crw_tr.write_text("\n".join(json.dumps(x)for x in rows_rw)+"\n",encoding="utf-8")
 assert to.run(json.dumps({"session_id":crw_slot,"transcript_path":str(crw_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=crw_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(crw_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert[p["detail"]["targets"]for p in crw_posts]==[["tests/test_crw_a.py"]]
 eq_raw="session.5151"
 eq_san="session_5151"
 _seed_home_slot_cache(tmp_path,eq_san,uuid=UUID,csid=CSID,extra={"host_session_id":eq_raw})
 eqb,eqt=_trusted_agy_paths(tmp_path,monkeypatch,eq_raw)
 _append(eqt,{"step_index":1,"type":"USER_INPUT","user_input":"eq"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"eq-1","name":"run_command","args":{"CommandLine":"pytest tests/test_eq_once.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 eq_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":eq_raw,"artifactDirectoryPath":str(eqb),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=eq_san,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(eq_posts.append(b),"ok")[1])=="sent"
 assert to.run(json.dumps({"conversationId":eq_raw,"session_id":eq_raw,"artifactDirectoryPath":str(eqb),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=eq_raw,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(eq_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert len(eq_posts)==1
 gw_bs_agy={"conversationId":kw_slot,"artifactDirectoryPath":str(kwb),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"kwargs":{"tool_name":"bind_session","arguments":{"client_session_id":csid_b}}}}}
 assert gci._decide_agy(gw_bs_agy,json.dumps(gw_bs_agy))=={"decision":"allow"}
 gw_bs_cl={"session_id":kw_slot,"tool_name":"mcp__unitares-governance__use_tool","tool_input":{"tool_name":"bind_session","arguments":{"client_session_id":csid_b}}}
 assert gci._decide("claude",gw_bs_cl,json.dumps(gw_bs_cl))is None
 sp_slot=f"{SLOT}-r51-sp-idname"
 sp_ws=tmp_path/"sp_ws"
 sp_ws.mkdir()
 spb,spt=_trusted_agy_paths(tmp_path,monkeypatch,sp_slot)
 _append(spt,{"step_index":1,"type":"USER_INPUT","user_input":"sp"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"id-nm","name":"mcp_unitares-governance_identity","args":{"name":"NewName"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spb}/.system_generated/steps/99/output.txt."},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-sp","name":"run_command","args":{"CommandLine":"pytest tests/test_after_spilled_name.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert she._recover_agy_identity_with_status({"conversationId":sp_slot,"artifactDirectoryPath":str(spb)},workspace=sp_ws,slot=sp_slot)==she._RECOVER_INCONCLUSIVE
 _seed_home_slot_cache(tmp_path,sp_slot,uuid=UUID,csid=CSID)
 sp_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":sp_slot,"artifactDirectoryPath":str(spb),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=sp_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(sp_posts.append(b),"ok")[1])=="skip_nothing_new"
 tk_slot="takeover_51"
 _seed_home_slot_cache(tmp_path,tk_slot,uuid=UUID,csid=CSID,extra={"host_session_id":"takeover.51","prior_process":True,"prior_process_reason":"server_rejected","onboard_origin":"harness_backstop","cache_bound_at":t0_iso})
 subprocess.run([sys.executable,str(repo_root/"scripts"/"session_cache.py"),"set","session","--workspace",str(tmp_path),"--slot",tk_slot,"--merge","--stamp"],input=json.dumps({"uuid":uuid_b,"client_session_id":csid_b,"host_session_id":"takeover+51","slot":tk_slot,"schema_version":2,"continuity_token":""}),text=True,check=True)
 tk_after=json.loads((tmp_path/".unitares"/to._slot_filename(tk_slot)).read_text(encoding="utf-8"))
 assert tk_after.get("prior_process")is not True and "onboard_origin" not in tk_after and tk_after["host_session_id"]=="takeover+51"
def test_round52_all_nine_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci
 import onboard_helper as oh
 import stop_hook_event as she
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-5252-4252-8252-525252525252"
 csid_b="agent-b5252"
 leg_cache={"slot":"session.52","uuid":UUID,"client_session_id":CSID,"schema_version":2}
 leg_writes:list[dict]=[]
 leg_res=oh.run_onboard(server_url="http://127.0.0.1:9",agent_name="b",model_type="codex",workspace=tmp_path,slot="session+52",read_cache=lambda _w,_s=None:dict(leg_cache),write_cache=lambda _w,d,_s=None:leg_writes.append(d),post_json=lambda*_a:{"result":{"success":True,"uuid":uuid_b,"agent_id":"b","client_session_id":csid_b,"is_new":True}})
 assert leg_res["status"]=="slot_collision" and leg_writes==[]
 c_dot="conv.5252"
 c_und="conv_5252"
 dotb,dott=_trusted_agy_paths(tmp_path,monkeypatch,c_dot)
 undb,undt=_trusted_agy_paths(tmp_path,monkeypatch,c_und)
 _append(dott,{"step_index":1,"type":"USER_INPUT","user_input":"d"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"dc1","name":"run_command","args":{"CommandLine":"pytest tests/test_disabled_dot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t0_iso}\nCompleted At: {t0_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 _append(undt,{"step_index":1,"type":"USER_INPUT","user_input":"u"})
 _seed_home_slot_cache(tmp_path,c_und,uuid=UUID,csid=CSID,extra={"host_session_id":c_dot})
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","off")
 assert to.run(json.dumps({"conversationId":c_dot,"artifactDirectoryPath":str(dotb),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=c_und,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path)=="skip_disabled"
 monkeypatch.setenv("UNITARES_TEST_OUTCOMES","on")
 _seed_home_slot_cache(tmp_path,c_und,uuid=uuid_b,csid=csid_b,extra={"host_session_id":c_und})
 assert to.run(json.dumps({"conversationId":c_und,"artifactDirectoryPath":str(undb),"workspacePaths":["/workspace"]}),agent_uuid=uuid_b,client_session_id=csid_b,slot=c_und,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda*_a:"ok")=="skip_nothing_new"
 _seed_home_slot_cache(tmp_path,c_und,uuid=UUID,csid=CSID,extra={"host_session_id":c_dot})
 dot_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":c_dot,"artifactDirectoryPath":str(dotb),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=c_und,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(dot_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert dot_posts==[]
 rn_slot=f"{SLOT}-r52-run-name"
 rnb,rnt=_trusted_agy_paths(tmp_path,monkeypatch,rn_slot)
 _seed_home_slot_cache(tmp_path,rn_slot,uuid=UUID,csid=CSID)
 _append(rnt,{"step_index":1,"type":"USER_INPUT","user_input":"rn"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"idn","name":"mcp_unitares-governance_identity","args":{"name":"NewName"}}]},{"step_index":3,"type":"GENERIC","status":"RUNNING","content":""},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"crn","name":"run_command","args":{"CommandLine":"pytest tests/test_after_running_name.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert she._inspect_current_turn_agy_onboards_internal({"conversationId":rn_slot,"artifactDirectoryPath":str(rnb)}).corrupt_or_gapped is True
 rn_posts:list[dict]=[]
 assert to.run(json.dumps({"conversationId":rn_slot,"artifactDirectoryPath":str(rnb),"workspacePaths":["/workspace"]}),agent_uuid=UUID,client_session_id=CSID,slot=rn_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rn_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert rn_posts==[]
 kw2_slot=f"{SLOT}-r52-kw2-sub"
 _seed_home_slot_cache(tmp_path,kw2_slot,uuid=UUID,csid=CSID)
 kw2_tr=_codex_rollout_path(tmp_path,"rollout-r52-kw2.jsonl")
 kw2_cmd=_codex_cmd("kw2-c","pytest tests/test_after_kw2_sub.py -q",code=0,output="1 passed in 0.1s\n",thread_id=kw2_slot,timestamp=t2_iso)
 kw2_cmd["payload"]["turn_id"]="t-kw2"
 _append(kw2_tr,{"type":"session_meta","payload":{"id":kw2_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-kw2"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":kw2_slot,"turn_id":"t-kw2","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"kwargs":{"kwargs":{"spawn_reason":"subagent","force_new":True}}},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}},kw2_cmd)
 kw2_posts:list[dict]=[]
 assert to.run(json.dumps({"session_id":kw2_slot,"transcript_path":str(kw2_tr)}),agent_uuid=UUID,client_session_id=CSID,slot=kw2_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(kw2_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in kw2_posts]==[["tests/test_after_kw2_sub.py"]]
 rt_slot=f"{SLOT}-r52-retry-intx"
 rtb,rtt=_trusted_agy_paths(tmp_path,monkeypatch,rt_slot)
 _seed_home_slot_cache(tmp_path,rt_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 _append(rtt,{"step_index":1,"type":"USER_INPUT","user_input":"rt"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"m-rt","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t0_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"client_session_id":CSID,"is_new":True})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-rt","name":"run_command","args":{"CommandLine":"pytest tests/test_retry_intx.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Completed At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 rt_pay=json.dumps({"conversationId":rt_slot,"artifactDirectoryPath":str(rtb),"workspacePaths":["/workspace"]})
 rt_posts:list[dict]=[]
 assert to.run(rt_pay,agent_uuid=UUID,client_session_id=CSID,slot=rt_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda*_a:"retryable_failure")=="post_failed"
 assert to.run(rt_pay,agent_uuid=UUID,client_session_id=CSID,slot=rt_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(rt_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in rt_posts]==[["tests/test_retry_intx.py"]]
 cx_gw_bad={"session_id":kw2_slot,"tool_name":"mcp__unitares-governance__use_tool","tool_input":{"tool_name":"sync_state","arguments":{"client_session_id":csid_b}}}
 assert gci._decide("codex",cx_gw_bad,json.dumps(cx_gw_bad))["hookSpecificOutput"]["permissionDecision"]=="deny"
 cx_gw_ok={"session_id":kw2_slot,"tool_name":"mcp__unitares-governance__use_tool","tool_input":{"tool_name":"sync_state","arguments":{}}}
 assert gci._decide("codex",cx_gw_ok,json.dumps(cx_gw_ok))is None
 monkeypatch.delenv("UNITARES_OPERATOR_TOKEN",raising=False)
 monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"empty-xdg"))
 cfg_sec=tmp_path/".config"/"cirwel"/"secrets.env"
 cfg_sec.parent.mkdir(parents=True,exist_ok=True)
 cfg_sec.write_text("UNITARES_OPERATOR_TOKEN=cfg-fallback-tok\n",encoding="utf-8")
 os.chmod(cfg_sec,0o600)
 assert to.resolve_operator_token(tmp_path)=="cfg-fallback-tok"
def test_round53_all_ten_review_findings(tmp_path:Path,monkeypatch:pytest.MonkeyPatch):
 import time as _time
 from datetime import datetime,timedelta,timezone
 import governance_call_inject as gci
 import stop_hook_event as she
 monkeypatch.setenv("HOME",str(tmp_path))
 monkeypatch.setenv("UNITARES_OPERATOR_TOKEN","op-token")
 monkeypatch.setenv("UNITARES_HOOK_HOST_PID",str(os.getpid()))
 monkeypatch.chdir(tmp_path)
 now_dt=datetime.now(timezone.utc).replace(microsecond=0)
 t0_iso=(now_dt-timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t1_iso=(now_dt-timedelta(seconds=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t2_iso=(now_dt-timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t3_iso=(now_dt-timedelta(seconds=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
 t4_iso=(now_dt-timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
 uuid_b="bbbbbbbb-5353-4353-8353-535353535353"
 csid_b="agent-b5353"
 repo_root=Path(__file__).resolve().parents[1]
 gw_slot=f"{SLOT}-r53-gw-tok"
 _seed_home_slot_cache(tmp_path,gw_slot,uuid=UUID,csid=CSID,bound_at=t0_iso)
 gwb,gwt=_trusted_agy_paths(tmp_path,monkeypatch,gw_slot)
 _append(gwt,{"step_index":1,"type":"USER_INPUT","user_input":"gw"})
 agy_gw_tok={"conversationId":gw_slot,"artifactDirectoryPath":str(gwb),"toolCall":{"name":"mcp_unitares-governance_use_tool","args":{"tool_name":"sync_state","continuity_token":"tok-foreign","arguments":{}}}}
 assert gci._decide_agy(agy_gw_tok,json.dumps(agy_gw_tok))["decision"]=="deny"
 for h_name in("claude","codex"):
  h_gw_tok={"session_id":gw_slot,"tool_name":"mcp__unitares-governance__use_tool","tool_input":{"tool_name":"sync_state","continuity_token":"tok-foreign","arguments":{}}}
  assert gci._decide(h_name,h_gw_tok,json.dumps(h_gw_tok))["hookSpecificOutput"]["permissionDecision"]=="deny"
 fg_slot=f"{SLOT}-r53-agy-fgov"
 _seed_home_slot_cache(tmp_path,fg_slot,uuid=uuid_b,csid=csid_b,bound_at=None,extra={"cache_bound_at":t3_iso,"onboard_origin":"harness_backstop"})
 fgb,fgt=_trusted_agy_paths(tmp_path,monkeypatch,fg_slot)
 _append(fgt,{"step_index":1,"type":"USER_INPUT","user_input":"t1"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"g1","name":"mcp_unitares-governance_sync_state","args":{"client_session_id":CSID}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":UUID,"verdict":"proceed"})},{"step_index":4,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-old","name":"run_command","args":{"CommandLine":"pytest tests/test_pre_fgov.py -q"}}]},{"step_index":5,"type":"GENERIC","status":"DONE","content":f"Created At: {t2_iso}\nCompleted At: {t2_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 fg_pay=json.dumps({"conversationId":fg_slot,"artifactDirectoryPath":str(fgb),"workspacePaths":["/workspace"]})
 fg_posts:list[dict]=[]
 assert to.run(fg_pay,agent_uuid=uuid_b,client_session_id=csid_b,slot=fg_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(fg_posts.append(b),"ok")[1])=="skip_nothing_new"
 _append(fgt,{"step_index":6,"type":"USER_INPUT","user_input":"t2"},{"step_index":7,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"c-new","name":"run_command","args":{"CommandLine":"pytest tests/test_post_fgov.py -q"}}]},{"step_index":8,"type":"GENERIC","status":"DONE","content":f"Created At: {t4_iso}\nCompleted At: {t4_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 assert to.run(fg_pay,agent_uuid=uuid_b,client_session_id=csid_b,slot=fg_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(fg_posts.append(b),"ok")[1])=="sent"
 assert[p["detail"]["targets"]for p in fg_posts]==[["tests/test_post_fgov.py"]]
 rw_slot=f"{SLOT}-r53-rw-retry"
 _seed_home_slot_cache(tmp_path,rw_slot,uuid=UUID,csid=CSID)
 rw_tr=_codex_rollout_path(tmp_path,"rollout-r53-rw.jsonl")
 rw_c1=_codex_cmd("rw-1","pytest tests/test_rw1.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rw_slot,timestamp=t0_iso)
 rw_c1["payload"]["turn_id"]="t-rw"
 rw_c2=_codex_cmd("rw-2","pytest tests/test_rw2.py -q",code=0,output="1 passed in 0.1s\n",thread_id=rw_slot,timestamp=t2_iso)
 rw_c2["payload"]["turn_id"]="t-rw"
 rw_pad={"type":"event_msg","payload":{"type":"agent_message","text":"p"*320}}
 _append(rw_tr,{"type":"session_meta","payload":{"id":rw_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rw"}},rw_pad,rw_c1,rw_c2)
 rw_pay=json.dumps({"session_id":rw_slot,"transcript_path":str(rw_tr)})
 rw_posts:list[dict]=[]
 def _one_then_fail(_u,_t,b):
  if not rw_posts:
   rw_posts.append(b)
   return "ok"
  return "retryable_failure"
 assert to.run(rw_pay,agent_uuid=UUID,client_session_id=CSID,slot=rw_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=_one_then_fail)=="partial_failed"
 rw_cur_st=json.loads(to.cursor_path(tmp_path,rw_slot,"codex").read_text(encoding="utf-8"))
 assert rw_cur_st.get("cursor_prefix_sha256")
 rw_rows_forged=[{"type":"session_meta","payload":{"id":rw_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-rw"}},{"type":"event_msg","timestamp":t1_iso,"payload":{"type":"item_completed","thread_id":rw_slot,"turn_id":"t-rw","item":{"type":"McpToolCall","server":"unitares-governance","tool":"start_session","arguments":{"force_new":True},"status":"completed","result":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})}}},rw_c1,rw_c2]
 rw_tr.write_text("\n".join(json.dumps(x)for x in rw_rows_forged)+"\n",encoding="utf-8")
 assert to.run(rw_pay,agent_uuid=UUID,client_session_id=CSID,slot=rw_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,sender=lambda _u,_t,b:(rw_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert[p["detail"]["targets"]for p in rw_posts]==[["tests/test_rw1.py"]]
 leg_san="leg_53"
 _seed_home_slot_cache(tmp_path,leg_san,uuid=UUID,csid=CSID,bound_at=t0_iso,extra={"slot":"leg.53"})
 (tmp_path/".unitares"/to._slot_filename(leg_san)).write_text((tmp_path/".unitares"/to._slot_filename(leg_san)).read_text(encoding="utf-8"),encoding="utf-8")
 sc_proc=subprocess.run([sys.executable,str(repo_root/"scripts"/"session_cache.py"),"set","session","--workspace",str(tmp_path),"--slot","leg+53","--merge","--stamp"],input=json.dumps({"uuid":uuid_b,"client_session_id":csid_b,"slot":"leg+53","schema_version":2,"continuity_token":""}),text=True,capture_output=True)
 assert sc_proc.returncode==4 and "NameError" not in sc_proc.stderr
 legb,legt=_trusted_agy_paths(tmp_path,monkeypatch,"leg+53")
 _append(legt,{"step_index":1,"type":"USER_INPUT","user_input":"hi"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"lm1","name":"mcp_unitares-governance_start_session","args":{"force_new":True}}]},{"step_index":3,"type":"GENERIC","status":"DONE","completed_at":t1_iso,"content":json.dumps({"success":True,"agent_uuid":uuid_b,"client_session_id":csid_b,"is_new":True})})
 assert she._recover_agy_identity_with_status({"conversationId":"leg+53","artifactDirectoryPath":str(legb)},workspace=tmp_path,slot=leg_san)==she._RECOVER_NONE
 assert json.loads((tmp_path/".unitares"/to._slot_filename(leg_san)).read_text(encoding="utf-8"))["uuid"]==UUID
 gw_tx_slot=f"{SLOT}-r53-0664"
 gtxb,gtxt=_trusted_agy_paths(tmp_path,monkeypatch,gw_tx_slot)
 _append(gtxt,{"step_index":1,"type":"USER_INPUT","user_input":"m"})
 gtxt.chmod(0o664)
 mk_path=she._agy_turn_mint_marker_path(gw_tx_slot)
 mk_path.write_text(json.dumps({"ts":_time.time()-3600.0}),encoding="utf-8")
 assert she._has_fresh_agy_turn_mint_marker(gw_tx_slot)is False and not mk_path.exists()
 mk_path.write_text(json.dumps({"ts":_time.time()}),encoding="utf-8")
 assert she._recover_agy_identity_with_status({"conversationId":gw_tx_slot,"artifactDirectoryPath":str(gtxb)},workspace=tmp_path,slot=gw_tx_slot)==she._RECOVER_INCONCLUSIVE
 assert not mk_path.exists()
 lk_cpath=to.cursor_path(tmp_path,"r53-lock-slot","codex")
 lk_file=lk_cpath.parent/f".{lk_cpath.stem}.lck"
 lk_cpath.parent.mkdir(parents=True,exist_ok=True)
 lk_file.write_text("",encoding="utf-8")
 old_40d=_time.time()-(40.0*86400.0)
 os.utime(lk_file,(old_40d,old_40d))
 with to._state_lock(lk_cpath):
  to._prune_stale_cursor_files(lk_cpath.parent)
  assert lk_file.exists()
 pr_slot=f"{SLOT}-r53-prompt-rot"
 _seed_home_slot_cache(tmp_path,pr_slot,uuid=UUID,csid=CSID)
 prb,prt=_trusted_agy_paths(tmp_path,monkeypatch,pr_slot)
 _append(prt,{"step_index":1,"type":"USER_INPUT","user_input":"run it"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pr-c1","name":"run_command","args":{"CommandLine":"pytest tests/test_pr_rot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 pr_pay=json.dumps({"conversationId":pr_slot,"artifactDirectoryPath":str(prb),"workspacePaths":["/workspace"]})
 pr_posts:list[dict]=[]
 assert to.run(pr_pay,agent_uuid=UUID,client_session_id=CSID,slot=pr_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(pr_posts.append(b),"ok")[1])=="sent"
 pr_rot_tmp=prt.with_suffix(".rot")
 _append(pr_rot_tmp,{"step_index":1,"type":"USER_INPUT","user_input":"run it","completed_at":t1_iso,"status":"DONE"},{"step_index":2,"type":"PLANNER_RESPONSE","tool_calls":[{"id":"pr-c1","name":"run_command","args":{"CommandLine":"pytest tests/test_pr_rot.py -q"}}]},{"step_index":3,"type":"GENERIC","status":"DONE","content":f"Created At: {t1_iso}\nCompleted At: {t1_iso}\nCommand exited with code 0.\n\nCommand output:\n1 passed in 0.1s\n"})
 os.chmod(pr_rot_tmp,0o600)
 pr_rot_tmp.replace(prt)
 assert to.run(pr_pay,agent_uuid=UUID,client_session_id=CSID,slot=pr_slot,server_url="http://127.0.0.1:8767",host="agy",home=tmp_path,sender=lambda _u,_t,b:(pr_posts.append(b),"ok")[1])=="skip_nothing_new"
 assert len(pr_posts)==1
 pgov_tr=_codex_rollout_path(tmp_path,"rollout-r53-pgov.jsonl")
 _append(pgov_tr,{"type":"session_meta","payload":{"id":"pgov-53","cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-pg"}},{"type":"response_item","payload":{"type":"mcp_tool_call","call_id":"call-pg1","server":"unitares-governance","name":"sync_state","arguments":{"client_session_id":"secret-raw-csid-53"}}})
 _,pgov_st=to.collect_codex_commands(str(pgov_tr),{},slot="pgov-53",home=tmp_path,target_agent_uuid=UUID,target_client_session_id=CSID)
 assert "secret-raw-csid-53" not in json.dumps(pgov_st)and pgov_st["pending_codex_gov_calls"]["call-pg1"]["exp_csid_sha"]==to._csid_sha("secret-raw-csid-53")
 she.record_agy_pretool_injection(pr_slot,call_id="c1",tool="sync_state",csid=CSID)
 assert she._agy_pretool_inject_path(pr_slot).exists()and to.cursor_path(tmp_path,pr_slot,"agy").exists()
 subprocess.run([sys.executable,str(repo_root/"scripts"/"session_cache.py"),"clear","session","--workspace",str(tmp_path),"--slot",pr_slot],check=True)
 assert not she._agy_pretool_inject_path(pr_slot).exists()and not to.cursor_path(tmp_path,pr_slot,"agy").exists()
 bd_slot=f"{SLOT}-r53-bdef"
 _seed_home_slot_cache(tmp_path,bd_slot,uuid=UUID,csid=CSID)
 bd_tr=_codex_rollout_path(tmp_path,"rollout-r53-bdef.jsonl")
 bd_c=_codex_cmd("bd-1","pytest tests/test_bdef.py -q",code=0,output="1 passed in 0.1s\n",thread_id=bd_slot,timestamp=t1_iso)
 bd_c["payload"]["turn_id"]="t-bd"
 _append(bd_tr,{"type":"session_meta","payload":{"id":bd_slot,"cwd":"/workspace"}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"t-bd"}},bd_c)
 bd_pay=json.dumps({"session_id":bd_slot,"transcript_path":str(bd_tr)})
 assert to.run(bd_pay,agent_uuid=UUID,client_session_id=CSID,slot=bd_slot,server_url="http://127.0.0.1:8767",host="codex",home=tmp_path,deadline=time.monotonic()+0.05)=="budget_exhausted"
 wh_txt=(to._analysis_dir(tmp_path)/"outcome-tracker-withheld.jsonl").read_text(encoding="utf-8")
 assert '"kind": "budget_deferred"' in wh_txt and '"suppress_reason": "helper_budget_deferred_for_retry"' in wh_txt
