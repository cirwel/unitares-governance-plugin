"""Contract test: Stop hook fires exactly one turn_stop check-in."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from contextlib import ExitStack
import pytest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

from _session_lookup import _slot_filename  # noqa: E402

# Reuse mock server + reusable TCP subclass from the session-start test file.
from tests.test_session_start_checkin import RecordingHandler, _ReusableTCPServer  # noqa: E402


class LazyOnboardHandler(RecordingHandler):
    """Mock governance server that returns a usable identity for onboard."""

    calls: list[dict] = []

    def do_POST(self):
        length = int(self.headers.get("content-length", 0))
        body = self.rfile.read(length)
        try:
            data = json.loads(body)
        except Exception:
            data = {"raw": body.decode(errors="replace")}
        LazyOnboardHandler.calls.append(data)

        if data.get("name") == "onboard":
            response = {
                "result": {
                    "success": True,
                    "uuid": "11111111-2222-4333-8444-555555555555",
                    "agent_id": "Claude_20260615",
                    "client_session_id": "agent-11111111-222",
                    "continuity_token": "v1.transient-token",
                    "session_resolution_source": "force_new",
                    "continuity_token_supported": True,
                    "display_name": "claude-test#slot",
                }
            }
        else:
            response = {"result": {"success": True}}

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())


def test_post_stop_emits_turn_stop_checkin(tmp_path):
    """post-stop hook posts a check-in with event='turn_stop'."""
    RecordingHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), RecordingHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    # Pre-populate a slot-scoped session cache in $PWD/.unitares.
    session_dir = tmp_path / ".unitares"
    session_dir.mkdir()
    slot = "test-slot"
    cache = session_dir / _slot_filename(slot)
    cache.write_text(json.dumps({
        "uuid": "86ae619f-87e0-4040-8f29-eacece0c7904",
        "client_session_id": "agent-test1234",
        "schema_version": 2,
        "slot": slot,
    }))
    cache.chmod(0o600)

    # Current Claude Stop payload: the tool count is not included.
    stop_payload = json.dumps({
        "hook_event_name": "Stop",
        "session_id": slot,
        "stop_hook_active": False,
        "last_assistant_message": "Completed the refactor; all tests pass.",
        "model": "claude-opus-4-1-20250805",
        "model_provider": "anthropic",
        "harness_version": "1.0.83",
    })

    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(tmp_path),
        }
        hook = PLUGIN_ROOT / "hooks" / "post-stop"
        # cwd=tmp_path is REQUIRED: bash overwrites $PWD at startup to
        # match the actual working directory, so env PWD alone doesn't
        # tell the hook where to find the session cache.
        subprocess.run(
            [str(hook), "--host", "claude"],
            env=env,
            cwd=str(tmp_path),
            input=stop_payload,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    checkins = [
        c for c in RecordingHandler.calls
        if c.get("name") == "process_agent_update"
        and c["arguments"].get("metadata", {}).get("event") == "turn_stop"
    ]
    assert len(checkins) == 1, (
        f"expected exactly 1 turn_stop check-in; got {len(checkins)}: "
        f"{[c.get('name') for c in RecordingHandler.calls]}"
    )
    text = checkins[0]["arguments"]["response_text"]
    assert "tool count unavailable" in text
    assert "Completed the refactor" in text
    assert checkins[0]["arguments"]["epistemic_class"] == "substrate_interpretation"
    assert "continuity_token" not in checkins[0]["arguments"]
    runtime = checkins[0]["arguments"]["provenance_context"]["runtime_provenance"]
    assert runtime["model"]["identifier"] == "claude-opus-4-1-20250805"
    assert runtime["model"]["provider"] == "anthropic"
    assert runtime["model"]["source"] == "harness_reported"
    assert runtime["model"]["exact"] is True
    assert runtime["harness"]["type"] == "claude-code"
    assert runtime["harness"]["version"] == "1.0.83"


def test_post_stop_lazy_onboards_when_cache_missing(tmp_path):
    """An un-onboarded Claude turn should get a slot-scoped identity before
    post-stop emits turn_stop. This is the fix for floor-only sessions that
    never called start_session manually."""
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    slot = "lazy-slot-1234"
    stop_payload = json.dumps({
        "hook_event_name": "Stop",
        "session_id": slot,
        "stop_hook_active": False,
        "last_assistant_message": "Inspected governance status.",
    })

    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "UNITARES_AUTO_ONBOARD": "on",
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(tmp_path),
        }
        hook = PLUGIN_ROOT / "hooks" / "post-stop"
        subprocess.run(
            [str(hook), "--host", "claude"],
            env=env,
            cwd=str(tmp_path),
            input=stop_payload,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    tool_names = [c.get("name") for c in LazyOnboardHandler.calls]
    assert tool_names == ["onboard", "process_agent_update"]
    assert LazyOnboardHandler.calls[0]["arguments"]["model_type"] == "claude-code"
    assert (
        LazyOnboardHandler.calls[0]["arguments"]["onboard_origin"]
        == "harness_backstop"
    )

    checkin = LazyOnboardHandler.calls[1]["arguments"]
    assert checkin["client_session_id"] == "agent-11111111-222"
    assert checkin["metadata"]["event"] == "turn_stop"
    assert checkin["epistemic_class"] == "substrate_interpretation"
    assert "continuity_token" not in checkin

    cache_path = tmp_path / ".unitares" / _slot_filename(slot)
    cached = json.loads(cache_path.read_text())
    assert cached["uuid"] == "11111111-2222-4333-8444-555555555555"
    assert cached["client_session_id"] == "agent-11111111-222"
    assert "continuity_token" not in cached


def test_lazy_onboard_names_the_session_after_its_launch_directory(tmp_path):
    """The first Stop can fire while the shell is in another directory; the
    label follows where the session started, not where the shell wandered."""
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    project = tmp_path / "unitares"
    elsewhere = tmp_path / "career"
    project.mkdir()
    elsewhere.mkdir()
    stop_payload = json.dumps({
        "hook_event_name": "Stop",
        "session_id": "label-slot-1234",
        "stop_hook_active": False,
        "last_assistant_message": "Checked a note in another folder.",
    })

    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "UNITARES_AUTO_ONBOARD": "on",
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "CLAUDE_PROJECT_DIR": str(project),
            "PWD": str(elsewhere),
        }
        subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "claude"],
            env=env,
            cwd=str(elsewhere),
            input=stop_payload,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    onboard = [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"]
    assert onboard, LazyOnboardHandler.calls
    name = onboard[0]["arguments"]["name"]
    assert name.split("#", 1)[0] == "claude-unitares"
    assert "career" not in name
    # The vendor session is declared with its launch directory, which is
    # where `claude --resume` must run.
    assert onboard[0]["arguments"]["host_session"] == {
        "harness": "claude-code",
        "session_id": "label-slot-1234",
        "workspace": str(project.resolve()),
    }



def test_codex_host_ignores_an_inherited_claude_project_dir(tmp_path):
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    claude_dir = tmp_path / "claude-launch"
    codex_dir = tmp_path / "codexwork"
    claude_dir.mkdir()
    codex_dir.mkdir()
    stop_payload = json.dumps({
        "hook_event_name": "Stop",
        "session_id": "codex-label-slot",
        "stop_hook_active": False,
        "last_assistant_message": "Did some work.",
    })
    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "UNITARES_AUTO_ONBOARD": "on",
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PLUGIN_ROOT": str(PLUGIN_ROOT),
            "CLAUDE_PROJECT_DIR": str(claude_dir),
            "PWD": str(codex_dir),
        }
        subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "codex"],
            env=env,
            cwd=str(codex_dir),
            input=stop_payload,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    onboard = [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"]
    assert onboard, LazyOnboardHandler.calls
    assert onboard[0]["arguments"]["name"].split("#", 1)[0] == "codex-codexwork"


def test_agy_post_stop_recovers_transcript_onboard_without_duplicate_mint(tmp_path):
    """When an agy session already called start_session via call_mcp_tool,
    post-stop --host agy recovers that identity from transcript.jsonl, does not
    lazy-onboard a duplicate, posts one turn_stop check-in, and emits byte-exact
    {}\\n on stdout."""
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    ws = tmp_path / "agy-work"
    ws.mkdir()
    conv_id = "6dafb6a1-3e48-4229-92ce-7b6dc6f5756a"
    brain_dir = tmp_path / "brain" / conv_id
    logs_dir = brain_dir / ".system_generated" / "logs"
    logs_dir.mkdir(parents=True)
    transcript = logs_dir / "transcript.jsonl"
    transcript.write_text(
        "\n".join(
            json.dumps(e)
            for e in [
                {"step_index": 0, "type": "USER_INPUT", "content": "analyze"},
                {
                    "step_index": 1,
                    "type": "PLANNER_RESPONSE",
                    "status": "DONE",
                    "tool_calls": [
                        {
                            "name": "call_mcp_tool",
                            "args": {
                                "Arguments": '{"client_hint":"antigravity","force_new":true,"model_type":"gemini-4-argon"}',
                                "ServerName": '"unitares-governance"',
                                "ToolName": '"start_session"',
                            },
                        }
                    ],
                },
                {
                    "step_index": 2,
                    "type": "GENERIC",
                    "status": "DONE",
                    "content": (
                        "Created At: 2026-10-25T12:00:14-06:00\n"
                        '{"success":true,"tool":"start_session",'
                        '"client_session_id":"agent-536907ac-e3b-pxdvtl3cyn3ospu7suu2",'
                        '"agent_uuid":"536907ac-e3b1-4a65-88eb-694bc59e9b02",'
                        '"agent_id":"Antigravity_Gemini_4_Argon_20261025",'
                        '"display_name":"antigravity-gemini-4-argon_536907ac"}'
                    ),
                },
                {
                    "step_index": 3,
                    "type": "PLANNER_RESPONSE",
                    "status": "DONE",
                    "content": "Completed the Antigravity analysis.",
                },
            ]
        )
        + "\n"
    )
    stop_payload = json.dumps(
        {
            "conversationId": conv_id,
            "workspacePaths": [str(ws)],
            "artifactDirectoryPath": str(brain_dir),
            "modelName": "gemini-4-argon",
            "terminationReason": "NO_TOOL_CALL",
        }
    )

    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "ANTIGRAVITY_APP_DATA_DIR": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "UNITARES_AUTO_ONBOARD": "on",
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(tmp_path),
        }
        res = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy"],
            env=env,
            cwd=str(tmp_path),
            input=stop_payload,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    assert res.returncode == 0
    assert res.stdout == "{}\n"
    tool_names = [c.get("name") for c in LazyOnboardHandler.calls]
    assert tool_names == ["process_agent_update"]
    checkin = LazyOnboardHandler.calls[0]["arguments"]
    assert checkin["client_session_id"] == "agent-536907ac-e3b-pxdvtl3cyn3ospu7suu2"
    assert "Completed the Antigravity analysis" in checkin["response_text"]
    assert "1 tool calls (call_mcp_tool)" in checkin["response_text"]
    runtime = checkin["provenance_context"]["runtime_provenance"]
    assert runtime["model"]["identifier"] == "gemini-4-argon"
    assert runtime["harness"]["type"] == "antigravity"


def test_agy_post_stop_emits_exact_json_stdout_on_invalid_input(tmp_path):
    res = subprocess.run(
        [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy"],
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(tmp_path)},
        cwd=str(tmp_path),
        input="{not-json",
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert res.returncode == 0
    assert res.stdout == "{}\n"


def test_agy_post_stop_skips_unbound_invoke_subagent_child(tmp_path):
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    sub_id = "25f6617b-f0fa-4c1a-858a-dcc0496f36ac"
    brain_dir = tmp_path / "brain" / sub_id
    logs_dir = brain_dir / ".system_generated" / "logs"
    logs_dir.mkdir(parents=True)
    transcript = logs_dir / "transcript.jsonl"
    transcript.write_text(
        "\n".join(
            json.dumps(e)
            for e in [
                {"step_index": 0, "type": "SYSTEM_MESSAGE", "content": "subagent task"},
                {
                    "step_index": 1,
                    "type": "PLANNER_RESPONSE",
                    "status": "DONE",
                    "content": "Subagent review done.",
                    "tool_calls": [{"name": "read_file"}],
                },
            ]
        )
        + "\n"
    )
    stop_payload = json.dumps(
        {
            "conversationId": sub_id,
            "workspacePaths": [],
            "artifactDirectoryPath": str(brain_dir),
            "modelName": "gemini-4-argon",
        }
    )

    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "ANTIGRAVITY_APP_DATA_DIR": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "UNITARES_AUTO_ONBOARD": "on",
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(tmp_path),
        }
        res = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy"],
            env=env,
            cwd=str(tmp_path),
            input=stop_payload,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    assert res.returncode == 0
    assert res.stdout == "{}\n"
    assert LazyOnboardHandler.calls == []


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_post_stop_posts_tool_outcomes_beside_the_checkin(tmp_path, host):
    """A bound Claude Stop posts counts from the transcript and one check-in."""
    RecordingHandler.calls = []
    RecordingHandler.paths = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), RecordingHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    session_dir = tmp_path / ".unitares"
    session_dir.mkdir()
    slot = "outcome-slot"
    cache = session_dir / _slot_filename(slot)
    cache.write_text(json.dumps({
        "uuid": "86ae619f-87e0-4040-8f29-eacece0c7904",
        "client_session_id": "agent-test1234",
        "schema_version": 2,
        "slot": slot,
    }))
    cache.chmod(0o600)

    def call(call_id):
        return {"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": call_id, "name": "Bash",
             "input": {"command": "make private-target"}}]}}

    def result(call_id, error):
        block = {"type": "tool_result", "tool_use_id": call_id,
                 "content": "Exit code 2\nprivate output"}
        if error:
            block["is_error"] = True
        return {"type": "user", "message": {"role": "user", "content": [block]}}

    transcript = tmp_path / "session.jsonl"
    transcript.write_text("".join(json.dumps(entry) + "\n" for entry in [
        {"type": "user", "message": {"role": "user", "content": "private prompt"}},
        call("a"), result("a", True), call("b"), result("b", True), call("c"), result("c", False),
    ]))
    if host == "codex":
        transcript.write_text("".join(json.dumps(entry) + "\n" for entry in [
            {"type": "session_meta", "payload": {"id": slot}},
            {"type": "event_msg", "payload": {"type": "task_started"}},
            *[{"type": "event_msg", "payload": {
                "type": "item_completed", "thread_id": slot,
                "item": {"type": "CommandExecution", "id": call_id,
                         "command": "make private-target", "cwd": "/private",
                         "status": "failed" if code else "completed", "exit_code": code}}}
              for call_id, code in (("a", 2), ("b", 2), ("c", 0))],
        ]))

    stop_payload = json.dumps({
        "hook_event_name": "Stop",
        "session_id": slot,
        "stop_hook_active": False,
        "last_assistant_message": "Done.",
        "transcript_path": str(transcript),
    })

    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(tmp_path),
        }
        subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", host],
            env=env,
            cwd=str(tmp_path),
            input=stop_payload,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    outcomes = [
        c for c in RecordingHandler.calls
        if c.get("observation_kind") == "tool_outcome_rollup"
    ]
    assert len(outcomes) == 1, RecordingHandler.calls
    body = outcomes[0]
    assert "/v1/runtime/observe" in RecordingHandler.paths
    assert body["agent_uuid"] == "86ae619f-87e0-4040-8f29-eacece0c7904"
    assert body["client_session_id"] == "agent-test1234"
    assert body["host_family"] == host
    assert body["tool_delta"] == 3
    assert body["tool_error_delta"] == 2
    assert body["tool_not_executed_delta"] == 0
    assert body["repeat_failure_delta"] == 1
    assert body["window_truncated"] is False
    assert body["window_basis"] == "transcript_cursor"
    # Secondary telemetry cannot use up the main check-in's time budget.
    primary_index = next(i for i, c in enumerate(RecordingHandler.calls)
                         if c.get("name") == "process_agent_update")
    assert primary_index < RecordingHandler.calls.index(body)
    wire = json.dumps(body)
    for private in ("private", "make", "Bash", "Exit code", slot):
        assert private not in wire

    checkins = [
        c for c in RecordingHandler.calls
        if c.get("name") == "process_agent_update"
        and c["arguments"].get("metadata", {}).get("event") == "turn_stop"
    ]
    assert len(checkins) == 1


def test_post_stop_attaches_git_breadcrumb_to_checkin_and_keeps_it_out_of_floor(tmp_path):
    """Bound turn_stop includes ; git=...; unbound floor observation never leaks repo info."""
    repo = tmp_path / "repo"
    repo.mkdir()
    for cmd in (
        ["git", "-C", str(repo), "init", "-b", "feature/test"],
        ["git", "-C", str(repo), "-c", "user.name=T", "-c", "user.email=t@e.com", "commit", "--allow-empty", "-m", "init"],
    ):
        subprocess.run(cmd, capture_output=True, check=True)
    sha = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()[:9]
    (repo / "dirty.py").write_text("x = 1\n")

    # 1) Bound session -> turn_stop includes git breadcrumb.
    RecordingHandler.calls = []
    RecordingHandler.paths = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), RecordingHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    home_dir = tmp_path / "home"
    session_dir = home_dir / ".unitares"
    session_dir.mkdir(parents=True)
    slot = "git-bound-slot"
    cache = session_dir / _slot_filename(slot)
    cache.write_text(json.dumps({
        "uuid": "86ae619f-87e0-4040-8f29-eacece0c7904",
        "client_session_id": "agent-git1234",
        "schema_version": 2,
        "slot": slot,
    }))
    cache.chmod(0o600)

    stop_payload = json.dumps({
        "hook_event_name": "Stop",
        "session_id": slot,
        "stop_hook_active": False,
        "last_assistant_message": "Updated dirty.py.",
    })
    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(home_dir),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(repo),
        }
        subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "claude"],
            env=env,
            cwd=str(repo),
            input=stop_payload,
            text=True,
            timeout=15,
            check=False,
        )

        checkins = [
            c for c in RecordingHandler.calls
            if c.get("name") == "process_agent_update"
            and c["arguments"].get("metadata", {}).get("event") == "turn_stop"
        ]
        assert len(checkins) == 1
        response_text = checkins[0]["arguments"]["response_text"]
        assert f"; git=feature/test@{sha}(dirty=1)" in response_text

        # 2) Unbound session -> floor_summary omits git breadcrumb completely.
        RecordingHandler.calls = []
        RecordingHandler.paths = []
        unbound_payload = json.dumps({
            "hook_event_name": "Stop",
            "session_id": "unbound-slot",
            "stop_hook_active": False,
            "last_assistant_message": "Unbound edit check.",
        })
        env["UNITARES_AUTO_ONBOARD"] = "off"
        subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "claude"],
            env=env,
            cwd=str(repo),
            input=unbound_payload,
            text=True,
            timeout=15,
            check=False,
        )
    finally:
        srv.shutdown()
        thread.join(timeout=2)

    assert "/v1/substrate/observe" in RecordingHandler.paths
    floor_calls = [
        c for c in RecordingHandler.calls
        if "summary_excerpt" in c and c.get("event") == "turn_stop"
    ]
    assert len(floor_calls) == 1
    floor_summary = floor_calls[0]["summary_excerpt"]
    assert "git=" not in floor_summary
    assert "feature/test" not in floor_summary
    assert sha not in floor_summary


def test_agy_session_start_binds_orchestrated_anchor_only_and_guards_subagents(tmp_path):
    """--session-start is a fast no-op for interactive agy sessions, pre-binds
    orchestrated thread anchors before Turn 1 tools run, and blocks in-process
    subagents (both with parentConversationId and with stripped lineage under
    the same owner PID) from claiming the parent thread anchor."""
    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    home_dir = tmp_path / "agy_home"
    home_dir.mkdir()
    ws = tmp_path / "wt"
    ws.mkdir()
    top_cid = "aaaaaaaa-1111-4222-8333-444444444444"
    sub_cid_proto = "bbbbbbbb-1111-4222-8333-444444444444"
    sub_cid_stripped = "cccccccc-1111-4222-8333-444444444444"
    next_turn_cid = "dddddddd-1111-4222-8333-444444444444"

    base_env = {
        "PATH": "/usr/bin:/bin:/usr/local/bin",
        "HOME": str(home_dir),
        "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
        "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
        "UNITARES_AUTO_ONBOARD": "on",
        "UNITARES_AUTO_ONBOARD_TIMEOUT": "invalid-garbage",
        "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
        "PLUGIN_ROOT": str(PLUGIN_ROOT),
        "PWD": str(ws),
    }

    try:
        # 1) Interactive (unanchored) SessionStart -> pure-bash no-op, emits {}\n.
        res_interactive = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=base_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": top_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_interactive.returncode == 0
        assert res_interactive.stdout == "{}\n"
        assert LazyOnboardHandler.calls == []
        assert not (home_dir / ".unitares" / _slot_filename(top_cid)).exists()

        # 2) Orchestrated SessionStart -> pre-binds thread anchor without check-in.
        orch_env = {
            **base_env,
            "UNITARES_CLIENT_SESSION_ID": "agent:/thread-98765",
            "UNITARES_ORCHESTRATED": "1",
            "UNITARES_ORCHESTRATED_OWNER_PID": "42424",
            "UNITARES_HOOK_HOST_PID": "42424",
        }
        res_orch = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=orch_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": top_cid, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_orch.returncode == 0
        orch_out = json.loads(res_orch.stdout)
        assert "injectSteps" in orch_out
        orch_msg = orch_out["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "11111111-2222-4333-8444-555555555555" in orch_msg
        assert "agent-11111111-222" in orch_msg
        assert [c.get("name") for c in LazyOnboardHandler.calls] == ["onboard"]
        assert (
            LazyOnboardHandler.calls[0]["arguments"]["client_session_id"]
            == "agent:/thread-98765"
        )
        assert (home_dir / ".unitares" / _slot_filename(top_cid)).exists()
        assert (ws / ".unitares" / _slot_filename(top_cid)).exists()

        # 3a) In-process child with parentConversationId under same OWNER_PID -> skipped.
        LazyOnboardHandler.calls = []
        res_sub_proto = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=orch_env,
            cwd=str(ws),
            input=json.dumps(
                {
                    "conversationId": sub_cid_proto,
                    "parentConversationId": top_cid,
                    "workspacePaths": [str(ws)],
                }
            ),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_sub_proto.returncode == 0
        assert res_sub_proto.stdout == "{}\n"
        assert LazyOnboardHandler.calls == []
        assert not (home_dir / ".unitares" / _slot_filename(sub_cid_proto)).exists()

        # 3b) In-process child with stripped parentConversationId & no transcript yet
        # under the SAME OWNER_PID -> blocked by .orchestrated-anchor-* owner guard!
        res_sub_stripped = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy", "--session-start"],
            env=orch_env,
            cwd=str(ws),
            input=json.dumps({"conversationId": sub_cid_stripped, "workspacePaths": [str(ws)]}),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_sub_stripped.returncode == 0
        assert res_sub_stripped.stdout == "{}\n"
        assert LazyOnboardHandler.calls == []
        assert not (home_dir / ".unitares" / _slot_filename(sub_cid_stripped)).exists()

        # 4) Turn 1 Stop on top_cid reuses the SessionStart binding (no second onboard).
        res_stop = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "agy"],
            env=orch_env,
            cwd=str(ws),
            input=json.dumps(
                {
                    "conversationId": top_cid,
                    "workspacePaths": [str(ws)],
                    "last_assistant_message": "Opened PR with Turn-1 attribution.",
                    "modelName": "gemini-4-carbon-high",
                }
            ),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert res_stop.returncode == 0
        assert res_stop.stdout == "{}\n"
        assert [c.get("name") for c in LazyOnboardHandler.calls] == [
            "process_agent_update"
        ]

        # 5) Subsequent turn in a NEW agy OS process (real run-hook.cmd PPID == os.getpid())
        # with a new conversation slot is allowed to bind the thread anchor, and
        # concurrent callbacks under the same owner PID allow only one slot to bind.
        import os
        from concurrent.futures import ThreadPoolExecutor

        LazyOnboardHandler.calls = []
        real_owner_env = {
            **base_env,
            "UNITARES_AUTO_ONBOARD_TIMEOUT": " .5 ",
            "UNITARES_CLIENT_SESSION_ID": "agent:/thread-98765",
            "UNITARES_ORCHESTRATED": "1",
            "UNITARES_ORCHESTRATED_OWNER_PID": str(os.getpid()),
        }

        def _invoke_run_hook(cid: str):
            return subprocess.run(
                [
                    "/bin/sh",
                    "-c",
                    f'exec "{PLUGIN_ROOT / "hooks" / "run-hook.cmd"}" post-stop --host agy --session-start',
                ],
                env=real_owner_env,
                cwd=str(ws),
                input=json.dumps({"conversationId": cid, "workspacePaths": [str(ws)]}),
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )

        race_a = next_turn_cid
        race_b = "eeeeeeee-1111-4222-8333-444444444444"
        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(_invoke_run_hook, race_a)
            f2 = pool.submit(_invoke_run_hook, race_b)
            r1, r2 = f1.result(), f2.result()

        assert r1.returncode == 0 and r2.returncode == 0
        race_outputs = [json.loads(r1.stdout), json.loads(r2.stdout)]
        assert sum(1 for out in race_outputs if "injectSteps" in out) == 1
        assert sum(1 for out in race_outputs if out == {}) == 1
        onboards = [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"]
        assert len(onboards) == 1
    finally:
        srv.shutdown()
        thread.join(timeout=2)


def test_post_stop_timeout_at_most_preserves_float_spellings():
    script = """
    eval "$(sed -n '/^_timeout_at_most()/,/^}/p' hooks/post-stop)"
    for v in '.5' '+0.5' '1.' ' 0.5 ' '2.5' '0' '-1' 'nan' 'inf' '1e999' 'garbage'; do
      printf '%s=%s\\n' "$v" "$(_timeout_at_most "$v" 15)"
    done
    """
    res = subprocess.run(
        ["/bin/bash", "-c", script],
        cwd=str(PLUGIN_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    got = dict(line.split("=", 1) for line in res.stdout.strip().splitlines())
    assert got[".5"] == "0.5"
    assert got["+0.5"] == "0.5"
    assert got["1."] == "1"
    assert got[" 0.5 "] == "0.5"
    assert got["2.5"] == "2.5"
    for invalid in ("0", "-1", "nan", "inf", "1e999", "garbage"):
        assert got[invalid] == "15"


def _idle_stop(tmp_path, host, *, hold_cache_lock=False, python_shim=None):
    """Run one Stop over a binding idle for two days, with a transcript that
    has tool calls in it, so both the turn_stop check-in and the
    tool-outcome rollup would be sent if the binding were used.

    ``python_shim`` is a bash snippet run before every python3 the hook
    starts (with the script path in ``$SCRIPT``), to stage a race or a failure."""
    import os
    import time

    from _session_cache_io import session_cache_lock

    RecordingHandler.calls = []
    RecordingHandler.paths = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), RecordingHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    slot = "idle-inherited-slot"
    old_csid = "agent-idle-predecessor-csid"
    cache = tmp_path / ".unitares" / _slot_filename(slot)
    cache.parent.mkdir()
    cache.write_text(json.dumps({
        "uuid": "86ae619f-87e0-4040-8f29-eacece0c7904",
        "client_session_id": old_csid,
        "schema_version": 2,
        "slot": slot,
    }))
    cache.chmod(0o600)
    two_days_ago = time.time() - 2 * 24 * 3600
    os.utime(cache, (two_days_ago, two_days_ago))

    transcript = tmp_path / "session.jsonl"
    if host == "codex":
        entries = [
            {"type": "session_meta", "payload": {"id": slot}},
            {"type": "event_msg", "payload": {"type": "task_started"}},
            {"type": "event_msg", "payload": {
                "type": "item_completed", "thread_id": slot,
                "item": {"type": "CommandExecution", "id": "a", "command": "true",
                         "cwd": "/", "status": "failed", "exit_code": 2}}},
        ]
    else:
        entries = [
            {"type": "user", "message": {"role": "user", "content": "go"}},
            {"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": "a", "name": "Bash", "input": {"command": "true"}}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "a", "content": "x", "is_error": True}]}},
        ]
    transcript.write_text("".join(json.dumps(entry) + "\n" for entry in entries))

    path = "/usr/bin:/bin:/usr/local/bin"
    if python_shim is not None:
        shim_dir = tmp_path / "shim-bin"
        shim_dir.mkdir()
        shim = shim_dir / "python3"
        shim.write_text(
            "#!/bin/bash\n"
            f"CACHE={str(cache)!r}\n"
            f"STATE={str(tmp_path / 'shim-state')!r}\n"
            # Hooks start python3 -I -X pycache_prefix=... <script>: the
            # script is the first argument that is not an option or its value.
            'SCRIPT=""; skip=0; for a in "$@"; do if [ "$skip" = 1 ]; then skip=0; continue; fi; case "$a" in -X) skip=1;; -*) ;; *) SCRIPT="$a"; break;; esac; done\n'
            + python_shim
            + f"\nexec {sys.executable!r} \"$@\"\n"
        )
        shim.chmod(0o755)
        path = f"{shim_dir}:{path}"

    try:
        with ExitStack() as stack:
            if hold_cache_lock:
                stack.enter_context(session_cache_lock(cache))
            subprocess.run(
                [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", host],
                env={
                    "PATH": path,
                    "HOME": str(tmp_path),
                    "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
                    "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
                    "UNITARES_AUTO_ONBOARD": "off",
                    "UNITARES_SESSION_CACHE_LOCK_TIMEOUT_S": "0.2",
                    "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
                    "PWD": str(tmp_path),
                },
                cwd=str(tmp_path),
                input=json.dumps({
                    "hook_event_name": "Stop",
                    "session_id": slot,
                    "last_assistant_message": "Done.",
                    "transcript_path": str(transcript),
                }),
                text=True,
                capture_output=True,
                timeout=30,
                check=False,
            )
    finally:
        srv.shutdown()
        thread.join(timeout=2)
    return cache, old_csid


def _assert_no_evidence_under(old_csid):
    assert old_csid not in json.dumps(RecordingHandler.calls)
    assert not [
        c for c in RecordingHandler.calls if c.get("name") == "process_agent_update"
    ]
    assert not [
        c for c in RecordingHandler.calls
        if c.get("observation_kind") == "tool_outcome_rollup"
    ]
    assert "/v1/runtime/observe" not in RecordingHandler.paths
    assert "/v1/substrate/observe" in RecordingHandler.paths


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_a_binding_marked_inherited_at_this_stop_is_not_used_for_its_evidence(tmp_path, host):
    """The Stop that marks an idle binding prior_process must not then send
    its turn_stop or tool-outcome evidence under that binding."""
    cache, old_csid = _idle_stop(tmp_path, host)

    assert json.loads(cache.read_text())["prior_process"] is True
    _assert_no_evidence_under(old_csid)


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_an_idle_binding_the_stop_could_not_mark_is_not_used_for_its_evidence(tmp_path, host):
    """A cache lock timeout leaves the idle binding unmarked; it still
    belongs to the earlier process, so this turn's evidence is withheld."""
    cache, old_csid = _idle_stop(tmp_path, host, hold_cache_lock=True)

    assert json.loads(cache.read_text()).get("prior_process") is not True
    _assert_no_evidence_under(old_csid)


#: A binding the next turn wrote: fresh, so the mark only refreshes it.
LATER_CSID = "agent-later-turn-csid"
LATER_BINDING = json.dumps({
    "uuid": "bbbbbbbb-2222-4333-8444-555555555555",
    "client_session_id": LATER_CSID,
    "schema_version": 2,
    "slot": "idle-inherited-slot",
})


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_a_binding_written_after_the_stop_read_is_not_used_for_its_evidence(tmp_path, host):
    """Stop runs asynchronously: the next turn can replace the binding
    between this Stop's read and its mark. The mark leaves the replacement
    alone, and this turn's evidence must not then be sent under it."""
    shim = (
        'case "$SCRIPT" in *binding_activity.py)\n'
        f"  printf '%s' {LATER_BINDING!r} > \"$CACHE\"; chmod 600 \"$CACHE\";;\n"
        "esac"
    )
    cache, old_csid = _idle_stop(tmp_path, host, python_shim=shim)

    assert json.loads(cache.read_text())["client_session_id"] == LATER_CSID
    assert json.loads(cache.read_text()).get("prior_process") is not True
    _assert_no_evidence_under(old_csid)
    _assert_no_evidence_under(LATER_CSID)


@pytest.mark.parametrize("host", ["claude", "codex"])
def test_a_failed_reread_after_the_mark_withholds_the_evidence(tmp_path, host):
    """The mark writes prior_process, then the re-read fails and prints
    nothing. The binding read before the mark must not survive that."""
    shim = (
        'case "$SCRIPT" in *_session_lookup.py)\n'
        '  if [[ -e "$STATE" ]]; then exit 1; fi\n'
        '  : > "$STATE";;\n'
        "esac"
    )
    cache, old_csid = _idle_stop(tmp_path, host, python_shim=shim)

    assert (tmp_path / "shim-state").exists()
    assert json.loads(cache.read_text())["prior_process"] is True
    _assert_no_evidence_under(old_csid)


@pytest.mark.parametrize("host", ["claude", "codex"])
@pytest.mark.parametrize("status", [1, 2, 127])
def test_a_mark_helper_that_fails_withholds_the_evidence(tmp_path, host, status):
    """The mark helper exits non-zero before it records the idle binding as
    inherited. The binding still reads back unchanged, but the hook cannot
    know it was checked, so this turn's evidence goes to the floor."""
    shim = f'case "$SCRIPT" in *binding_activity.py) exit {status};; esac'
    cache, old_csid = _idle_stop(tmp_path, host, python_shim=shim)

    assert json.loads(cache.read_text()).get("prior_process") is not True
    _assert_no_evidence_under(old_csid)


def test_agy_post_stop_skips_auto_onboard_when_transcript_scan_is_inconclusive(
    tmp_path, monkeypatch
):
    """When Antigravity's current-turn transcript scan aborts before finding the
    turn start (e.g. a corrupt JSON line or 2 MB tail truncation), --recover-agy-identity
    exits 3 and hooks/post-stop suppresses fallback auto-onboarding and clears cached
    non-anchor CSID/UUID so unverified turns route to the substrate floor."""
    import stop_hook_event

    monkeypatch.setenv("HOME", str(tmp_path))

    slot = "agy-inconclusive-slot"
    corrupt_tx = tmp_path / "inconclusive.jsonl"
    corrupt_tx.write_bytes(
        b"\n".join(
            [
                json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "start"}).encode(),
                json.dumps(
                    {
                        "step_index": 1,
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "name": "call_mcp_tool",
                                "args": {
                                    "ServerName": '"unitares-governance"',
                                    "ToolName": '"start_session"',
                                    "Arguments": '{"force_new":true}',
                                },
                            }
                        ],
                    }
                ).encode(),
                json.dumps(
                    {
                        "step_index": 2,
                        "type": "GENERIC",
                        "status": "DONE",
                        "content": json.dumps(
                            {
                                "success": True,
                                "tool": "start_session",
                                "agent_uuid": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                                "client_session_id": "agent-aaaaaaaa-explicit",
                            }
                        ),
                    }
                ).encode(),
                b"{corrupt mid-turn record",
                json.dumps(
                    {"step_index": 4, "type": "PLANNER_RESPONSE", "content": "Turn complete."}
                ).encode(),
            ]
        )
        + b"\n"
    )
    payload_str = json.dumps(
        {
            "conversationId": slot,
            "transcriptPath": str(corrupt_tx),
            "workspacePaths": [str(tmp_path)],
        }
    )

    rc = stop_hook_event.main(
        [
            "--host",
            "agy",
            "--recover-agy-identity",
            "--workspace",
            str(tmp_path),
            "--slot",
            slot,
        ],
        stdin_text=payload_str,
    )
    assert rc == 3

    # Clean unbound transcript without start_session returns 4 (conclusive empty).
    clean_slot = "agy-clean-slot"
    clean_tx = tmp_path / "clean_unbound.jsonl"
    clean_tx.write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "hi"})
        + "\n"
        + json.dumps({"step_index": 1, "type": "PLANNER_RESPONSE", "content": "hello"})
        + "\n"
    )
    clean_payload_str = json.dumps(
        {
            "conversationId": clean_slot,
            "transcriptPath": str(clean_tx),
            "workspacePaths": [str(tmp_path)],
        }
    )
    rc_clean = stop_hook_event.main(
        [
            "--host",
            "agy",
            "--recover-agy-identity",
            "--workspace",
            str(tmp_path),
            "--slot",
            clean_slot,
        ],
        stdin_text=clean_payload_str,
    )
    assert rc_clean == 4

    LazyOnboardHandler.calls = []
    srv = _ReusableTCPServer(("127.0.0.1", 0), LazyOnboardHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_AUTO_ONBOARD": "on",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
            "CLAUDE_PLUGIN_ROOT": str(PLUGIN_ROOT),
            "PWD": str(tmp_path),
        }
        hook = PLUGIN_ROOT / "hooks" / "post-stop"

        # Positive control: conclusive empty-onboard turn (rc=4) auto-onboards normally.
        proc_clean = subprocess.run(
            [str(hook), "--host", "agy"],
            env=env,
            cwd=str(tmp_path),
            input=clean_payload_str,
            text=True,
            capture_output=True,
            timeout=15,
            check=False,
        )
        assert proc_clean.returncode == 0
        assert proc_clean.stdout.strip() == "{}"
        clean_onboard_calls = [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"]
        assert len(clean_onboard_calls) == 1

        # Inconclusive scan (rc=3) on unbound slot: suppresses fallback auto-onboarding.
        LazyOnboardHandler.calls = []
        proc = subprocess.run(
            [str(hook), "--host", "agy"],
            env=env,
            cwd=str(tmp_path),
            input=payload_str,
            text=True,
            capture_output=True,
            timeout=15,
            check=False,
        )
        assert proc.returncode == 0
        assert proc.stdout.strip() == "{}"
        onboard_calls = [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"]
        assert onboard_calls == [], f"Expected post-stop to skip auto-onboard on rc=3, got {onboard_calls}"

        # Inconclusive scan (rc=3) on an already-bound slot: preserves cached identity
        # (never dropping session continuity on >2 MB turns) without calling onboard.
        bound_inconc_slot = "agy-bound-inconclusive-slot"
        session_dir = tmp_path / ".unitares"
        session_dir.mkdir(exist_ok=True)
        bound_csid = "agent-bound-cached-owner"
        cache_file = session_dir / _slot_filename(bound_inconc_slot)
        cache_file.write_text(
            json.dumps(
                {
                    "uuid": "99999999-8888-4777-8666-555555555555",
                    "client_session_id": bound_csid,
                    "schema_version": 2,
                    "slot": bound_inconc_slot,
                }
            )
        )
        cache_file.chmod(0o600)
        LazyOnboardHandler.calls = []
        proc_bound = subprocess.run(
            [str(hook), "--host", "agy"],
            env=env,
            cwd=str(tmp_path),
            input=json.dumps(
                {
                    "conversationId": bound_inconc_slot,
                    "transcriptPath": str(corrupt_tx),
                    "workspacePaths": [str(tmp_path)],
                }
            ),
            text=True,
            capture_output=True,
            timeout=15,
            check=False,
        )
        assert proc_bound.returncode == 0
        assert [c for c in LazyOnboardHandler.calls if c.get("name") == "onboard"] == []
        bound_checkins = [
            c
            for c in LazyOnboardHandler.calls
            if c.get("name") == "process_agent_update"
        ]
        assert len(bound_checkins) == 1
        assert bound_checkins[0]["arguments"]["client_session_id"] == bound_csid
    finally:
        srv.shutdown()
        thread.join(timeout=2)
