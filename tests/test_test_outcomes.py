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
    code: int | None = 0,
    output: str = "",
    thread_id: str = SLOT,
    timestamp: str | None = None,
) -> dict:
    row: dict = {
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
    if timestamp is not None:
        row["timestamp"] = timestamp
    return row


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
    # 1. Heredoc-only mention of pytest is not a test run; here-strings `<<<` and
    # quoted bit-shifts `"1 << n"` do NOT swallow subsequent pytest commands!
    v_heredoc = to.classify_test_command(
        command="cat <<'EOF' > tests/test_new.py\nimport pytest\ndef test_a(): assert False\nEOF",
        output="",
        exit_code="0",
        slot="codex:s1:u1",
        home=tmp_path,
        now=1000.0,
    )
    assert v_heredoc["emit"] == "none"
    assert v_heredoc["kind"] == "not_a_test_run"
    assert v_heredoc["suppress_reason"] == "pytest_only_inside_heredoc"

    v_bitshift = to.classify_test_command(
        command='pytest -k "not (1 << 4)" tests/test_bits.py -q',
        output="3 passed in 0.10s\n",
        exit_code="0",
        slot="codex:s1:u1",
        home=tmp_path,
    )
    assert v_bitshift["emit"] == "test_passed"

    # 2. Writing a test file via redirect OR inline python3 -c in the same command is a TDD red step,
    # while `cp tests/test_a.py /tmp/backup` or read-only `open('tests/test_a.py')` is NOT a red step!
    for red_cmd in (
        "cat <<'EOF' > tests/test_red.py\ndef test_red(): assert 1 == 2\nEOF\npytest tests/test_red.py -q",
        "python3 -c \"from pathlib import Path; Path('tests/test_red.py').write_text('def test_r(): assert 0')\" && pytest tests/test_red.py -q",
    ):
        v_red = to.classify_test_command(
            command=red_cmd,
            output="1 failed in 0.12s\n",
            exit_code="1",
            slot="codex:s1:u1",
            home=tmp_path,
            now=1010.0,
        )
        assert v_red["emit"] == "none", red_cmd
        assert v_red["kind"] == "red_step", red_cmd
        assert v_red["suppress_reason"] == "wrote_test_file_in_same_command"

    # 3. `git stash push` is withheld as induced, while `--deselect` is NOT suppressed!
    v_induced = to.classify_test_command(
        command="git stash push -q && pytest tests/test_guard.py -q",
        output="1 failed, 3 passed in 0.44s\n",
        exit_code="1",
        slot="codex:s1:u1",
        home=tmp_path,
        now=1020.0,
    )
    assert v_induced["emit"] == "none"
    assert v_induced["kind"] == "induced"

    v_deselect = to.classify_test_command(
        command="pytest tests/test_suite.py --deselect tests/test_flaky.py::test_x -q",
        output="1 failed, 8 passed, 1 deselected in 0.40s\n",
        exit_code="1",
        slot="codex:s1:u1",
        home=tmp_path,
        now=1021.0,
    )
    assert v_deselect["emit"] == "test_failed"
    assert v_deselect["targets"] == ["tests/test_suite.py"]

    # 4. Real `[test-cache] HIT — ...` WITH replayed `140 passed in 9.8s` tail MUST be withheld!
    v_real_cache_hit = to.classify_test_command(
        command="./scripts/dev/test-cache.sh --quick -- -m smoke",
        output="[test-cache] HIT — quick:-m smoke (cached 2m ago)\n===== 140 passed in 9.80s =====\n",
        exit_code="0",
        slot="codex:s1:u1",
        home=tmp_path,
    )
    assert v_real_cache_hit["emit"] == "none"
    assert v_real_cache_hit["suppress_reason"] == "test_cache_hit"

    # Non-executing flags, pipes, all-skipped, exit 5, and lock timeouts all withhold!
    for cmd, out, code, expected_reason in (
        ("pytest --collect-only", "=== test session starts ===\ncollected 12 items\n", "0", "non_executing_pytest_flag"),
        ("pytest --version", "pytest 9.1.0\n", "0", "non_executing_pytest_flag"),
        ("pytest tests/ | head -20", "=== test session starts ===\n5 passed in 0.1s\n", "0", "compound_command_with_non_test_clause"),
        ("true || pytest tests/test_a.py; echo '9 passed in 0.1s'", "9 passed in 0.1s\n", "0", "compound_command_with_non_test_clause"),
        ("pytest tests/test_skip.py", "5 skipped in 0.05s\n", "0", "no_passed_tests_recorded"),
        ("pytest -k nothing_matches", "=== test session starts ===\ncollected 0 items\n=== no tests ran in 0.01s ===\n", "5", "pytest_no_tests_collected"),
        ("./scripts/dev/test-cache.sh --quick", "[test-cache] timed out waiting for lock\n", "3", "nonzero_exit_without_failure_evidence"),
        ("timeout 1 pytest tests/test_slow.py", "=== test session starts ===\ncollected 5 items\n", "124", "nonzero_exit_without_failure_evidence"),
    ):
        v = to.classify_test_command(
            command=cmd, output=out, exit_code=code, slot="codex:s1:u1", home=tmp_path
        )
        assert v["emit"] == "none", (cmd, v)
        assert v["suppress_reason"] == expected_reason, (cmd, v)

    # 5. Unrelated directory runs (`tests/unit` vs `tests/integration`) do NOT cross-resolve!
    v_unit_fail = to.classify_test_command(
        command="pytest tests/unit -q",
        output="1 failed in 0.30s\n",
        exit_code="1",
        slot="codex:s1:u1",
        home=tmp_path,
        now=1030.0,
    )
    assert v_unit_fail["emit"] == "test_failed"
    v_integ_pass = to.classify_test_command(
        command="pytest tests/integration -q",
        output="4 passed in 0.20s\n",
        exit_code="0",
        slot="codex:s1:u1",
        home=tmp_path,
        now=1050.0,
    )
    assert v_integ_pass["emit"] == "test_passed"
    assert v_integ_pass["resolved_after_s"] is None

    # Passing the SAME `tests/unit` suite resolves it cleanly!
    v_unit_pass = to.classify_test_command(
        command="pytest tests/unit -q",
        output="5 passed in 0.25s\n",
        exit_code="0",
        slot="codex:s1:u1",
        home=tmp_path,
        now=1075.4,
    )
    assert v_unit_pass["emit"] == "test_passed"
    assert v_unit_pass["resolved_after_s"] == pytest.approx(45.4)


def test_large_heredoc_end_to_end_and_unknown_flag_target_isolation(
    codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-token")
    # 64 KB setup export/heredoc? Use a valid non-other setup + 64 KB env/heredoc test in collector:
    giant_heredoc_only = (
        "cat <<'EOF' > tests/test_gen.py\n" + ("#" * 65536) + "\ndef test_x(): assert 0\nEOF\npytest tests/test_gen.py -q"
    )
    t0 = time.monotonic()
    _append(
        codex_transcript,
        _codex_cmd("g1", giant_heredoc_only, status="failed", code=1, output="1 failed in 0.05s\n"),
    )
    status = to.run(
        json.dumps({"session_id": SLOT, "transcript_path": str(codex_transcript)}),
        agent_uuid=UUID,
        client_session_id=CSID,
        slot=SLOT,
        server_url="http://localhost:8767",
        host="codex",
        home=tmp_path,
        sender=lambda *_a, **_k: True,
    )
    elapsed = time.monotonic() - t0
    assert elapsed < 0.3
    # Reached collector AND classified as red_step (`withheld`), NOT dropped by 32 KB prefilter!
    assert status == "withheld"

    # Unknown option `--client-secret secret_test_key.py` and separate redirect `> /tmp/secret_test.py`
    # must NEVER leak into targets!
    v_sec = to.classify_test_command(
        command=(
            "DATABASE_URL=postgres://admin:hunter2@db.internal/app "
            "API_TOKEN=private_test_key.py "
            "pytest --client-secret secret_test_key.py tests/test_auth.py::test_key[sk-1234567890abcdefghijklmnop12345678] > /tmp/out_test_log.txt 2>&1"
        ),
        output="1 passed in 0.05s\n",
        exit_code="0",
        slot="codex:sec",
        home=tmp_path,
    )
    assert v_sec["targets"] == ["tests/test_auth.py::test_key"]
    body = to.build_outcome_body(
        agent_uuid=UUID,
        client_session_id=CSID,
        host="codex",
        verdict=v_sec,
    )
    serialized = json.dumps(body)
    assert "command" not in body["detail"]
    for secret in ("hunter2", "private_test_key.py", "secret_test_key.py", "out_test_log.txt", "sk-1234567890"):
        assert secret not in serialized


def test_codex_closing_turn_isolation_across_unbound_turns_and_rebinds(
    codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-secret-token")
    _append(
        codex_transcript,
        _codex_cmd(
            "c1",
            "pytest tests/test_tdd.py -q",
            status="failed",
            code=1,
            output="1 failed in 0.10s\n",
            timestamp="2026-12-25T10:00:10Z",
        ),
        _codex_cmd(
            "c2",
            ["/bin/zsh", "-lc", "API_KEY=sk-1234567890abcdefghijklmnop pytest tests/test_tdd.py -q"],
            status="completed",
            code=0,
            output="4 passed in 0.31s\n",
            timestamp="2026-12-25T10:00:28.5Z",
        ),
    )

    delivered: list[dict] = []
    payload = json.dumps({"session_id": SLOT, "transcript_path": str(codex_transcript)})
    assert (
        to.run(
            payload,
            agent_uuid=UUID,
            client_session_id=CSID,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="codex",
            home=tmp_path,
            sender=lambda _u, _t, b: (delivered.append(b), True)[1],
        )
        == "sent"
    )
    assert len(delivered) == 2
    assert delivered[1]["detail"]["resolved_after_s"] == pytest.approx(18.5)

    # Turn 2 runs UNBOUND (hook does not call test_outcomes.py at Turn 2 Stop!).
    # Then Turn 3 starts and binds to a NEW identity B (`new_uuid`).
    # Identity B must ONLY emit Turn 3's `c_turn3`, NEVER Turn 2's unread `c_unbound_turn2`!
    _append(
        codex_transcript,
        {"type": "event_msg", "payload": {"type": "task_started"}},
        _codex_cmd(
            "c_unbound_turn2",
            "pytest tests/test_unbound.py -q",
            status="failed",
            code=1,
            output="3 failed in 0.20s\n",
            timestamp="2026-12-25T10:01:00Z",
        ),
        {"type": "event_msg", "payload": {"type": "task_started"}},
        _codex_cmd(
            "c_turn3",
            "pytest tests/test_turn3.py -q",
            status="completed",
            code=0,
            output="7 passed in 0.15s\n",
            timestamp="2026-12-25T10:02:00Z",
        ),
    )

    new_uuid = "11111111-2222-4333-8444-555555555555"
    new_csid = "agent-11111111-222"
    assert (
        to.run(
            payload,
            agent_uuid=new_uuid,
            client_session_id=new_csid,
            slot=SLOT,
            server_url="http://localhost:8767",
            host="codex",
            home=tmp_path,
            sender=lambda _u, _t, b: (delivered.append(b), True)[1],
        )
        == "sent"
    )
    assert len(delivered) == 3
    assert delivered[2]["agent_uuid"] == new_uuid
    assert delivered[2]["outcome_type"] == "test_passed"
    assert delivered[2]["detail"]["targets"] == ["tests/test_turn3.py"]


def test_agy_strict_header_spill_and_authenticated_background_sender(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "op-token")
    brain_slot, transcript = _trusted_agy_paths(tmp_path, monkeypatch)
    spilled_13 = brain_slot / ".system_generated" / "steps" / "13" / "output.txt"
    spilled_13.parent.mkdir(parents=True, exist_ok=True)
    spilled_13.write_text("...\n19 passed, 1 failed in 2.40s\n", encoding="utf-8")
    os.chmod(spilled_13, 0o600)

    other_spilled = brain_slot / ".system_generated" / "steps" / "1" / "output.txt"
    other_spilled.parent.mkdir(parents=True, exist_ok=True)
    other_spilled.write_text("99 failed in 1.00s\n", encoding="utf-8")
    os.chmod(other_spilled, 0o600)

    _append(
        transcript,
        {"step_index": 10, "type": "USER_INPUT", "content": "run tests"},
        {
            "step_index": 11,
            "type": "PLANNER_RESPONSE",
            "tool_calls": [
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_clean.py -q"'}},
                {"name": "run_command", "args": {"CommandLine": '"pytest tests/test_spilled.py -q"'}},
                {"name": "run_command", "args": {"CommandLine": '"./scripts/dev/test-cache.sh --quick"'}},
            ],
        },
        # Step 12: stdout mentions file://.../steps/1/output.txt inside Command output — must NOT be read as a spill!
        {
            "step_index": 12,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 0,
            "content": f"Command exited with code 0.\n\nCommand output:\nsee file://{other_spilled}\n10 passed in 0.40s\n",
        },
        # Step 13: genuine Antigravity truncation header at top of content -> reads spilled_13!
        {
            "step_index": 13,
            "type": "GENERIC",
            "status": "DONE",
            "exit_code": 1,
            "content": f"The tool's output was truncated due to being too long. You can find the full output in a file at file://{spilled_13}.\nCommand exited with code 1.\n",
        },
        {
            "step_index": 14,
            "type": "GENERIC",
            "status": "DONE",
            "content": f"Tool is running as a background task with task id: {SLOT}/task-14\n",
        },
        {"step_index": 15, "type": "PLANNER_RESPONSE", "content": "waiting"},
    )

    delivered: list[dict] = []
    payload = json.dumps({"conversationId": SLOT, "artifactDirectoryPath": str(brain_slot)})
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
    assert len(delivered) == 2
    assert delivered[0]["outcome_type"] == "test_passed"
    assert delivered[0]["detail"]["passed"] == 10
    assert delivered[1]["outcome_type"] == "test_failed"
    assert delivered[1]["detail"]["failed"] == 1

    # Authentic background completion arrives in next turn:
    _append(
        transcript,
        {
            "step_index": 16,
            "type": "SYSTEM_MESSAGE",
            "content": (
                "The following is a <SYSTEM_MESSAGE> not actually sent by the user.\n\n"
                f'<SYSTEM_MESSAGE>\n[Message] timestamp=2026-12-25T10:02:00Z sender={SLOT}/task-14 priority=MESSAGE_PRIORITY_HIGH content=Task id "{SLOT}/task-14" finished with result:\n'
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
            sender=lambda _u, _t, b: (delivered.append(b), True)[1],
        )
        == "sent"
    )
    assert len(delivered) == 3
    assert delivered[2]["outcome_type"] == "test_passed"
    assert delivered[2]["detail"]["passed"] == 140


def test_deadline_exhaustion_preserves_unprocessed_cursor_offset(
    codex_transcript: Path, tmp_path: Path
):
    _append(
        codex_transcript,
        _codex_cmd("d1", "pytest tests/test_1.py", code=0, output="1 passed in 0.1s\n"),
        _codex_cmd("d2", "pytest tests/test_2.py", code=0, output="2 passed in 0.1s\n"),
    )
    # Expired deadline before entry loop: processed_end stays at start, so a later
    # non-expired call still sees d1 and d2!
    inv_expired, state_expired = to.collect_codex_commands(
        str(codex_transcript),
        {},
        slot=SLOT,
        deadline=time.monotonic() - 1.0,
    )
    assert inv_expired == []
    inv_next, _ = to.collect_codex_commands(
        str(codex_transcript),
        state_expired,
        slot=SLOT,
        deadline=time.monotonic() + 5.0,
    )
    assert len(inv_next) == 2


def test_remote_server_guard_strict_opt_in_cap_accounting_and_fast_fail(
    codex_transcript: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setenv("UNITARES_OPERATOR_TOKEN", "local-op-token")
    monkeypatch.setenv("UNITARES_ALLOW_REMOTE_OPERATOR_TOKEN", "disabled")
    for idx in range(10):
        _append(
            codex_transcript,
            _codex_cmd(f"r{idx}", f"pytest tests/test_{idx}.py", code=0, output="2 passed in 0.1s\n"),
        )
    payload = json.dumps({"session_id": SLOT, "transcript_path": str(codex_transcript)})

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
        assert payload["detail"]["runner"] == "pytest"
        assert payload["detail"]["targets"] == ["tests/test_e2e.py"]
    finally:
        server.shutdown()
        server.server_close()
