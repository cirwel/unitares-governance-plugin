"""Cross-harness verified test outcome extraction and red-step suppression."""

from __future__ import annotations

import http.server
import json
import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))
import test_outcomes as to  # noqa: E402

SLOT = "32cf1877-8670-465e-bae5-9357c1a96f14"
UUID = "c9e0ec04-30e8-42cf-b771-362e159bab5e"
CSID = "agent-c9e0ec04-30e"


def _append(path: Path, *rows: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    os.chmod(path, 0o600)


@pytest.fixture
def codex_transcript(tmp_path: Path) -> Path:
    path = tmp_path / "rollout.jsonl"
    _append(
        path,
        {"type": "session_meta", "payload": {"id": SLOT}},
        {"type": "event_msg", "payload": {"type": "task_started"}},
    )
    return path


def _codex_cmd(
    call_id: str,
    command,
    *,
    status: str = "completed",
    code: int = 0,
    output: str = "",
    thread_id: str = SLOT,
) -> dict:
    return {
        "type": "event_msg",
        "payload": {
            "type": "item_completed",
            "thread_id": thread_id,
            "item": {
                "id": call_id,
                "type": "CommandExecution",
                "status": status,
                "command": command,
                "cwd": "/workspace",
                "exit_code": code,
                "aggregated_output": output,
            },
        },
    }


def _trusted_agy_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, slot: str = SLOT) -> tuple[Path, Path]:
    app_dir = tmp_path / "agy-app"
    brain_slot = app_dir / "brain" / slot
    transcript = brain_slot / ".system_generated" / "logs" / "transcript.jsonl"
    transcript.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("ANTIGRAVITY_APP_DATA_DIR", str(app_dir))
    return brain_slot, transcript


def test_classifier_distinguishes_regressions_from_red_steps_heredocs_and_induced(
    tmp_path: Path,
):
    # 1. Heredoc-only mention of pytest is not a test run.
    v_heredoc = to.classify_test_command(
        command="cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",
        output="",
        exit_code="0",
        slot="codex:s1",
        home=tmp_path,
        now=1000.0,
    )
    assert v_heredoc["emit"] == "none"
    assert v_heredoc["kind"] == "not_a_test_run"
    assert v_heredoc["suppress_reason"] == "pytest_only_inside_heredoc"

    # 2. Writing a test file and running pytest in the same command is a TDD red step.
    v_red = to.classify_test_command(
        command="cat <<'EOF' > tests/test_red.py\ndef test_red(): assert 1 == 2\nEOF\npytest tests/test_red.py -q",
        output="1 failed in 0.12s\n",
        exit_code="1",
        slot="codex:s1",
        home=tmp_path,
        now=1010.0,
    )
    assert v_red["emit"] == "none"
    assert v_red["kind"] == "red_step"
    assert v_red["suppress_reason"] == "wrote_test_file_in_same_command"

    # 3. Deliberately induced / stashed regression check is withheld.
    v_induced = to.classify_test_command(
        command="git stash push -q && pytest tests/test_guard.py -q",
        output="1 failed, 3 passed in 0.44s\n",
        exit_code="1",
        slot="codex:s1",
        home=tmp_path,
        now=1020.0,
    )
    assert v_induced["emit"] == "none"
    assert v_induced["kind"] == "induced"

    # 4. Tree-hash cache hit or lock timeout with no pytest output emits nothing.
    v_cache = to.classify_test_command(
        command="./scripts/dev/test-cache.sh --quick",
        output="[test-cache] cache hit — skipping pytest\n",
        exit_code="0",
        slot="codex:s1",
        home=tmp_path,
        now=1025.0,
    )
    assert v_cache["emit"] == "none"
    assert v_cache["kind"] == "no_run"

    v_lock = to.classify_test_command(
        command="./scripts/dev/test-cache.sh --quick",
        output="[test-cache] timed out waiting for lock\n",
        exit_code="3",
        slot="codex:s1",
        home=tmp_path,
        now=1026.0,
    )
    assert v_lock["emit"] == "none"
    assert v_lock["kind"] == "no_run"
    assert v_lock["suppress_reason"] == "no_pytest_output_evidence"

    # 5. Standing regression emits test_failed — even when target contains 'simulate'
    # and stdout/stderr are redirected to /tmp/pytest.log 2>&1!
    v_fail = to.classify_test_command(
        command="python3 -m pytest tests/test_simulate_update.py -k simulate_err > /tmp/pytest.log 2>&1",
        output="2 failed, 10 passed in 1.25s\n",
        exit_code="1",
        slot="codex:s1",
        home=tmp_path,
        now=1030.0,
    )
    assert v_fail["emit"] == "test_failed"
    assert v_fail["kind"] == "regression"
    assert v_fail["failed"] == 2
    assert v_fail["passed"] == 10
    assert v_fail["tree_modified_in_command"] is False
    assert v_fail["targets"] == ["tests/test_simulate_update.py"]

    # 6. Follow-up green run resolves that target and reports resolved_after_s.
    v_pass = to.classify_test_command(
        command="python3 -m pytest tests/test_simulate_update.py -q",
        output="12 passed in 0.88s\n",
        exit_code="0",
        slot="codex:s1",
        home=tmp_path,
        now=1075.4,
    )
    assert v_pass["emit"] == "test_passed"
    assert v_pass["kind"] == "pass"
    assert v_pass["passed"] == 12
    assert v_pass["resolved_after_s"] == pytest.approx(45.4)


def test_classifier_rejects_non_command_position_mentions_and_handles_compound_runs(
    tmp_path: Path,
):
    for non_test_cmd in (
        "rg pytest tests/",
        "grep -rn pytest src/",
        "cat /tmp/pytest.log",
        "pip install pytest",
        "python3 -m pip install pytest",
        'git commit -m "fix pytest"',
        'echo pytest && echo "8 passed in 0.5s"',
    ):
        verdict = to.classify_test_command(
            command=non_test_cmd,
            output="8 passed in 0.50s\n",
            exit_code="0",
            slot="codex:s2",
            home=tmp_path,
        )
        assert verdict["emit"] == "none", non_test_cmd
        assert verdict["kind"] is None, non_test_cmd

    # Compound pytest ; pytest sums counts across both summary lines so an early
    # failure followed by a passing suite still emits test_failed!
    v_multi = to.classify_test_command(
        command="pytest tests/test_a.py -q ; pytest tests/test_b.py -q",
        output="2 failed, 3 passed in 0.20s\n5 passed in 0.15s\n",
        exit_code="0",
        slot="codex:s2",
        home=tmp_path,
    )
    assert v_multi["emit"] == "test_failed"
    assert v_multi["passed"] == 8
    assert v_multi["failed"] == 2

    # Passing pytest chained with a failing linter (`&& ruff check`) is withheld as ambiguous.
    v_lint_fail = to.classify_test_command(
        command="pytest tests/test_a.py -q && ruff check src/",
        output="10 passed in 0.40s\nsrc/foo.py:1:1: F401 unused import\n",
        exit_code="1",
        slot="codex:s2",
        home=tmp_path,
    )
    assert v_lint_fail["emit"] == "none"
    assert v_lint_fail["kind"] == "ambiguous_compound"
    assert v_lint_fail["suppress_reason"] == "nonzero_exit_with_clean_pytest_summary"

    # Parametrized target IDs containing secret tokens strip bracketed payloads and redact.
    v_secret_target = to.classify_test_command(
        command="pytest tests/test_auth.py::test_key[sk-1234567890abcdefghijklmnop12345678]",
        output="1 passed in 0.05s\n",
        exit_code="0",
        slot="codex:s2",
        home=tmp_path,
    )
    assert v_secret_target["emit"] == "test_passed"
    assert v_secret_target["targets"] == ["tests/test_auth.py::test_key"]
    assert all("sk-1234567890" not in t for t in v_secret_target["targets"])


def test_codex_stop_emits_external_signal_outcomes_and_withholds_red_steps(
    codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-secret-token")
    _append(
        codex_transcript,
        _codex_cmd(
            "c1",
            ["/bin/zsh", "-lc", "cat <<'EOF' > tests/test_tdd.py\ndef test_x(): assert 0\nEOF\npytest tests/test_tdd.py"],
            status="failed",
            code=1,
            output="1 failed in 0.08s\n",
        ),
        _codex_cmd(
            "c2",
            ["/bin/zsh", "-lc", "API_KEY=sk-1234567890abcdefghijklmnop pytest tests/test_tdd.py -q"],
            status="completed",
            code=0,
            output="4 passed in 0.31s\n",
        ),
        _codex_cmd(
            "c3",
            "pytest tests/test_child.py",
            status="failed",
            code=1,
            output="1 failed in 0.10s\n",
            thread_id="child-thread",
        ),
    )

    delivered: list[tuple[str, str, dict]] = []

    def fake_sender(url: str, token: str, body: dict) -> bool:
        delivered.append((url, token, body))
        return True

    payload = json.dumps({"session_id": SLOT, "transcript_path": str(codex_transcript)})
    status = to.run(
        payload,
        agent_uuid=UUID,
        client_session_id=CSID,
        slot=SLOT,
        server_url="http://localhost:8767",
        host="codex",
        home=tmp_path,
        sender=fake_sender,
    )
    assert status == "sent"
    assert len(delivered) == 1
    url, token, body = delivered[0]
    assert url == "http://localhost:8767"
    assert token == "op-secret-token"
    assert body["agent_uuid"] == UUID
    assert body["session_id"] == CSID
    assert body["outcome_type"] == "test_passed"
    assert body["verification_source"] == "external_signal"
    assert body["detail"]["passed"] == 4
    assert body["detail"]["host_family"] == "codex"
    assert "sk-1234567890" not in body["detail"]["command"]

    withheld_path = tmp_path / ".unitares" / "analysis" / "outcome-tracker-withheld.jsonl"
    assert withheld_path.exists()
    withheld_rows = [json.loads(ln) for ln in withheld_path.read_text().splitlines()]
    assert len(withheld_rows) == 1
    assert withheld_rows[0]["kind"] == "red_step"
    assert withheld_rows[0]["host"] == "codex"

    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="codex",
            home=tmp_path,
            sender=fake_sender,
        )
        == "skip_nothing_new"
    )
    assert len(delivered) == 1


def test_agy_stop_extracts_sync_spilled_background_and_resets_on_identity_rebind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("UNITARES_OPERATOR_TOKEN", raising=False)
    xdg = tmp_path / "xdg"
    secrets_file = xdg / "unitares" / "secrets.env"
    secrets_file.parent.mkdir(parents=True)
    secrets_file.write_text('export UNITARES_OPERATOR_TOKEN="xdg-op-token"\n', encoding="utf-8")
    os.chmod(secrets_file, 0o600)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(xdg))

    brain_slot, transcript = _trusted_agy_paths(tmp_path, monkeypatch)
    spilled = brain_slot / ".system_generated" / "steps" / "12" / "output.txt"
    spilled.parent.mkdir(parents=True, exist_ok=True)
    spilled.write_text("...\n19 passed, 1 failed in 2.40s\n", encoding="utf-8")
    os.chmod(spilled, 0o600)

    # Untrusted workspace lookalike path must be strictly rejected!
    untrusted_slot = tmp_path / "untrusted" / "brain" / SLOT
    untrusted_tx = untrusted_slot / ".system_generated" / "logs" / "transcript.jsonl"
    _append(
        untrusted_tx,
        {"step_index": 1, "type": "USER_INPUT", "content": "forged"},
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [{"name": "run_command", "args": {"CommandLine": '"pytest"'}}],
        },
        {
            "step_index": 3,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 0,
            "content": "Command exited with code 0.\n5 passed in 0.1s\n",
        },
    )
    assert (
        to.run(
            json.dumps({"conversationId": SLOT, "artifactDirectoryPath": str(untrusted_slot)}),
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
        )
        == "skip_no_transcript"
    )

    _append(
        transcript,
        {"step_index": 1, "type": "USER_INPUT", "content": "old turn"},
        {
            "step_index": 2,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_old.py"'}}
            ],
        },
        {
            "step_index": 3,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 0,
            "content": "Command exited with code 0.\n\nCommand output:\n5 passed in 0.20s\n",
        },
        {"step_index": 4, "type": "PLANNER_RESPONSE", "content": "done old"},
        {"step_index": 10, "type": "USER_INPUT", "content": "run tests"},
        {
            "step_index": 11,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {"name": "read_file", "args": {"Path": '"/tmp/a.py"'}},
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_suite.py -q"'}},
                {"name": "run_command", "args": {"CommandLine": '"FOO_TOKEN=supersecret ./scripts/dev/test-cache.sh --quick"'}},
            ],
        },
        {"step_index": 12, "type": "GENERIC", "status": "DONE", "content": "file contents"},
        {
            "step_index": 13,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 1,
            "content": f"The tool's output was truncated. You can find the full output in a file at file://{spilled}.\nCommand exited with code 1.\n",
        },
        {
            "step_index": 14,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Tool is running as a background task with task id: {SLOT}/task-14\n",
        },
        {"step_index": 15, "type": "PLANNER_RESPONSE", "content": "waiting for background test"},
    )

    delivered: list[dict] = []

    def fake_sender(_url: str, token: str, body: dict) -> bool:
        assert token == "xdg-op-token"
        delivered.append(body)
        return True

    payload = json.dumps({
        "conversationId": SLOT,
        "artifactDirectoryPath": str(brain_slot),
    })

    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=fake_sender,
        )
        == "sent"
    )
    assert len(delivered) == 1
    assert delivered[0]["outcome_type"] == "test_failed"
    assert delivered[0]["detail"]["passed"] == 19
    assert delivered[0]["detail"]["failed"] == 1

    # Persisted cursor state must redact inline env secrets in pending_tasks!
    cpath = to.cursor_path(tmp_path, SLOT, "agy")
    raw_cursor = cpath.read_text(encoding="utf-8")
    assert "supersecret" not in raw_cursor

    # Turn 3: background task-14 finishes via SYSTEM_MESSAGE wakeup under the SAME identity!
    _append(
        transcript,
        {
            "step_index": 16,
            "type": "SYSTEM_MESSAGE",
            "content": (
                "The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n"
                f'<SYSTEM_MESSAGE>\n[Message] sender={SLOT}/task-14 content=Task id "{SLOT}/task-14" finished with result:\n'
                "Duration: 12s\nCommand exited with code 0.\n\nCommand output:\n140 passed in 9.81s\n</SYSTEM_MESSAGE>"
            ),
        },
        {"step_index": 17, "type": "PLANNER_RESPONSE", "content": "all green"},
    )
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=fake_sender,
        )
        == "sent"
    )
    assert len(delivered) == 2
    assert delivered[1]["outcome_type"] == "test_passed"
    assert delivered[1]["detail"]["passed"] == 140

    # Turn 4: old identity launches task-20, then slot rebinds to a NEW agent_uuid/csid.
    # The rebound agent must NOT inherit task-20 from the earlier identity!
    _append(
        transcript,
        {"step_index": 18, "type": "USER_INPUT", "content": "bg"},
        {
            "step_index": 19,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [{"name": "run_command", "args": {"CommandLine": '"pytest tests/test_bg.py"'}}],
        },
        {
            "step_index": 20,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Tool is running as a background task with task id: {SLOT}/task-20\n",
        },
        {"step_index": 21, "type": "PLANNER_RESPONSE", "content": "queued"},
    )
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=fake_sender,
        )
        == "skip_nothing_new"
    )
    _append(
        transcript,
        {
            "step_index": 22,
            "type": "SYSTEM_MESSAGE",
            "content": (
                "The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n"
                f'<SYSTEM_MESSAGE>\n[Message] sender={SLOT}/task-20 content=Task id "{SLOT}/task-20" finished with result:\n'
                "Command exited with code 0.\n\nCommand output:\n7 passed in 0.2s\n</SYSTEM_MESSAGE>"
            ),
        },
        {"step_index": 23, "type": "PLANNER_RESPONSE", "content": "done"},
    )
    assert (
        to.run(
            payload,
            agent_uuid="11111111-2222-4333-8444-555555555555",
            client_session_id="agent-11111111-222",
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=fake_sender,
        )
        == "skip_nothing_new"
    )
    assert len(delivered) == 2


def test_agy_step_gap_and_empty_stop_preserve_batch_safety(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-token")
    brain_slot, transcript = _trusted_agy_paths(tmp_path, monkeypatch)
    _append(
        transcript,
        {"step_index": 10, "type": "USER_INPUT", "content": "go"},
        {
            "step_index": 11,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_a.py"'}},
                {"name": "run_command", "args": {"CommandLine": '"echo 5 passed in 0.10s"'}},
            ],
        },
        {
            "step_index": 13,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 0,
            "content": "Command exited with code 0.\n\nCommand output:\n5 passed in 0.10s\n",
        },
        {"step_index": 14, "type": "PLANNER_RESPONSE", "content": "done"},
    )
    delivered: list[dict] = []
    payload = json.dumps({
        "conversationId": SLOT,
        "artifactDirectoryPath": str(brain_slot),
    })
    status = to.run(
        payload,
        agent_uuid=UUID,
        client_session_id=CSID,
        slot=SLOT,
        server_url="http://localhost:8767",
        host="agy",
        home=tmp_path,
        sender=lambda _u, _t, b: (delivered.append(b), True)[1],
    )
    assert status == "skip_nothing_new"
    assert delivered == []

    # Partial batch followed by an empty Stop (no complete newline yet) preserves generic_idx/prev_batch_step!
    _append(
        transcript,
        {"step_index": 20, "type": "USER_INPUT", "content": "batch"},
        {
            "step_index": 21,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {"name": "read_file", "args": {"Path": '"/tmp/x"'}},
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_b.py"'}},
            ],
        },
        {"step_index": 22, "type": "GENERIC", "status": "DONE", "content": "x"},
    )
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=lambda _u, _t, b: (delivered.append(b), True)[1],
        )
        == "skip_nothing_new"
    )
    # Empty Stop with zero new bytes:
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=lambda _u, _t, b: (delivered.append(b), True)[1],
        )
        == "skip_nothing_new"
    )
    # Second tool result arrives at step_index 23:
    _append(
        transcript,
        {
            "step_index": 23,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 0,
            "content": "Command exited with code 0.\n\nCommand output:\n3 passed in 0.09s\n",
        },
    )
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="agy",
            home=tmp_path,
            sender=lambda _u, _t, b: (delivered.append(b), True)[1],
        )
        == "sent"
    )
    assert len(delivered) == 1
    assert delivered[0]["detail"]["passed"] == 3


def test_remote_server_guard_claude_session_provenance_and_fast_fail(
    codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "local-op-token")
    monkeypatch.delenv("UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN", raising=False)
    _append(
        codex_transcript,
        _codex_cmd("r1", "pytest tests/test_a.py", code=0, output="2 passed in 0.1s\n"),
        _codex_cmd("r2", "pytest tests/test_b.py", code=0, output="3 passed in 0.1s\n"),
    )
    payload = json.dumps({"session_id": SLOT, "transcript_path": str(codex_transcript)})

    # Non-loopback server_url must refuse operator-token exfiltration by default!
    sent_calls = 0

    def fail_once_sender(_url: str, _token: str, _body: dict) -> bool:
        nonlocal sent_calls
        sent_calls += 1
        return False

    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="https://remote-unitares.example",
            host="codex",
            home=tmp_path,
            sender=fail_once_sender,
        )
        == "skip_untrusted_remote_server"
    )
    assert sent_calls == 0
    assert not (tmp_path / ".unitares").exists()

    # On loopback, first failed POST stops immediately rather than retrying every queued run!
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://127.0.0.1:8767",
            host="codex",
            home=tmp_path,
            sender=fail_once_sender,
        )
        == "post_failed"
    )
    assert sent_calls == 1

    # Opt-in Claude validates sessionId == slot on transcript entries and session_id == slot on payload.
    monkeypatch.setenv("UNITARES_TEST_OUTCOMES_CLAUDE", "on")
    claude_tx = tmp_path / "claude-session.jsonl"
    _append(
        claude_tx,
        {"sessionId": "other-session", "type": "user", "message": {"role": "user", "content": "hi"}},
        {
            "sessionId": "other-session",
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [{"type": "tool_use", "id": "b1", "name": "Bash", "input": {"command": "pytest"}}],
            },
        },
        {
            "sessionId": "other-session",
            "type": "user",
            "message": {
                "role": "user",
                "content": [{"type": "tool_result", "tool_use_id": "b1", "content": "4 passed in 0.1s\n"}],
            },
        },
    )
    assert (
        to.run(
            json.dumps({"session_id": SLOT, "transcript_path": str(claude_tx)}),
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="claude",
            home=tmp_path,
        )
        == "skip_no_transcript"
    )


def test_claude_defaults_off_and_world_readable_secrets_file_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("UNITARES_OPERATOR_TOKEN", raising=False)
    monkeypatch.delenv("UNITARES_TEST_OUTCOMES_CLAUDE", raising=False)
    assert to.enabled("claude") is False
    assert to.enabled("codex") is True
    assert to.enabled("agy") is True

    bad_secrets = tmp_path / "world.env"
    bad_secrets.write_text("UNITARES_OPERATOR_TOKEN=leaked\n", encoding="utf-8")
    os.chmod(bad_secrets, 0o644)
    monkeypatch.setenv("UNITARES_SECRETS_FILE", str(bad_secrets))
    assert to.resolve_operator_token(tmp_path) == ""
    assert (
        to.run(
            "{}",
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="codex",
            home=tmp_path,
        )
        == "skip_no_operator_token"
    )
    assert not (tmp_path / ".unitares").exists()


def test_post_stop_hook_wires_codex_test_outcomes_end_to_end(tmp_path: Path):
    received_outcomes: list[tuple[str, dict]] = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            if self.path == "/v1/harness/outcome":
                received_outcomes.append(
                    (self.headers.get("X-Unitares-Operator", ""), json.loads(raw))
                )
                resp = b'{"success":true}'
            else:
                resp = b'{"result":{"content":[{"type":"text","text":"{}"}]}}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        def log_message(self, *_args):
            return

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        # Write bound slot cache for SLOT in HOME=tmp_path:
        from _session_lookup import _slot_filename  # noqa: E402

        cache_file = tmp_path / ".unitares" / _slot_filename(SLOT)
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(
            json.dumps(
                {
                    "uuid": UUID,
                    "client_session_id": CSID,
                    "schema_version": 2,
                    "slot": SLOT,
                }
            ),
            encoding="utf-8",
        )
        os.chmod(cache_file, 0o600)

        transcript = tmp_path / "codex-rollout.jsonl"
        _append(
            transcript,
            {"type": "session_meta", "payload": {"id": SLOT}},
            {"type": "event_msg", "payload": {"type": "task_started"}},
            _codex_cmd(
                "e2e-1",
                "pytest tests/test_e2e.py -q",
                status="completed",
                code=0,
                output="6 passed in 0.22s\n",
            ),
        )

        stop_payload = json.dumps(
            {
                "hook_event_name": "Stop",
                "session_id": SLOT,
                "last_assistant_message": "All tests green.",
                "transcript_path": str(transcript),
            }
        )
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin:/usr/local/bin"),
            "HOME": str(tmp_path),
            "PWD": str(tmp_path),
            "UNITARES_SERVER_URL": f"http://127.0.0.1:{port}",
            "UNITARES_OPERATOR_TOKEN": "e2e-op-token",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log"),
        }
        proc = subprocess.run(
            [str(PLUGIN_ROOT / "hooks" / "post-stop"), "--host", "codex"],
            env=env,
            cwd=str(tmp_path),
            input=stop_payload,
            text=True,
            capture_output=True,
            timeout=15,
            check=False,
        )
        assert proc.returncode == 0, proc.stderr
        assert proc.stdout.strip() == "{}"
        assert len(received_outcomes) == 1
        op_hdr, payload = received_outcomes[0]
        assert op_hdr == "e2e-op-token"
        assert payload["agent_uuid"] == UUID
        assert payload["session_id"] == CSID
        assert payload["outcome_type"] == "test_passed"
        assert payload["verification_source"] == "external_signal"
        assert payload["detail"]["passed"] == 6
    finally:
        server.shutdown()
        server.server_close()
