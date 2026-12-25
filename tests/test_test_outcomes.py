"""Cross-harness verified test outcome extraction and red-step suppression."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import test_outcomes as to  # noqa: E402

SLOT = "32cf1877-8670-465e-bae5-9357c1a96f14"
UUID = "c9e0ec04-30e8-42cf-b771-362e159bab5e"
CSID = "agent-c9e0ec04-30e"


def _append(path: Path, *rows: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")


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

    # 4. Tree-hash cache hit with no summary emits nothing rather than guessing.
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

    # 5. Standing regression emits test_failed and records target in resolution ledger.
    v_fail = to.classify_test_command(
        command="python3 -m pytest tests/test_core.py -q",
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
    assert v_fail["targets"] == ["tests/test_core.py"]

    # 6. Follow-up green run resolves that target and reports resolved_after_s.
    v_pass = to.classify_test_command(
        command="python3 -m pytest tests/test_core.py -q",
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


def test_codex_stop_emits_external_signal_outcomes_and_withholds_red_steps(
    codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-secret-token")
    _append(
        codex_transcript,
        # Shell-array command form used by Codex exec_command / CommandExecution:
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
        # Foreign child thread must never be attributed to parent slot:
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
    # Secret in command must be redacted before leaving the hook.
    assert "sk-1234567890" not in body["detail"]["command"]

    # Red-step run was audited locally in withheld ledger.
    withheld_path = tmp_path / ".unitares" / "analysis" / "outcome-tracker-withheld.jsonl"
    assert withheld_path.exists()
    withheld_rows = [json.loads(ln) for ln in withheld_path.read_text().splitlines()]
    assert len(withheld_rows) == 1
    assert withheld_rows[0]["kind"] == "red_step"
    assert withheld_rows[0]["host"] == "codex"

    # Re-running at the same Stop offset sends nothing twice.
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


def test_agy_stop_extracts_sync_spilled_and_background_run_command_outcomes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    # Create operator-neutral XDG secrets.env (mode 0600) instead of env var.
    monkeypatch.delenv("UNITARES_OPERATOR_TOKEN", raising=False)
    xdg = tmp_path / "xdg"
    secrets_file = xdg / "unitares" / "secrets.env"
    secrets_file.parent.mkdir(parents=True)
    secrets_file.write_text('export UNITARES_OPERATOR_TOKEN="xdg-op-token"\n', encoding="utf-8")
    os.chmod(secrets_file, 0o600)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(xdg))

    brain_dir = tmp_path / "brain" / SLOT / ".system_generated"
    transcript = brain_dir / "logs" / "transcript.jsonl"
    spilled = brain_dir / "steps" / "12" / "output.txt"
    spilled.parent.mkdir(parents=True, exist_ok=True)
    spilled.write_text("...\n19 passed, 1 failed in 2.40s\n", encoding="utf-8")

    # Turn 1 (prior historical turn — must NOT be emitted on first sight!)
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
        # Turn 2 (current active turn):
        # 1) Sync spilled output failure + 2) Background task that finishes via SYSTEM_MESSAGE!
        {"step_index": 10, "type": "USER_INPUT", "content": "run tests"},
        {
            "step_index": 11,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {"name": "read_file", "args": {"Path": '"/tmp/a.py"'}},
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_suite.py -q"'}},
                {"name": "run_command", "args": {"CommandLine": '"./scripts/dev/test-cache.sh --quick"'}},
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
        "artifactDirectoryPath": str(tmp_path / "brain" / SLOT),
    })

    # Stop #1: emits only the sync spilled failure from Turn 2 (not Turn 1's historical pass),
    # and remembers pending task-14 across the turn cursor!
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
    assert delivered[0]["detail"]["host_family"] == "agy"

    # Turn 3: background task-14 finishes via SYSTEM_MESSAGE wakeup!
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


def test_agy_step_gap_fails_closed_without_cross_tool_misattribution(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-token")
    brain_dir = tmp_path / "brain" / SLOT / ".system_generated"
    transcript = brain_dir / "logs" / "transcript.jsonl"
    # Omitted step_index=12 GENERIC between PLANNER(11) and GENERIC(13):
    # positional pairing without step_index contiguity would misattribute tool[1] to tool[0].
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
        "artifactDirectoryPath": str(tmp_path / "brain" / SLOT),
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
