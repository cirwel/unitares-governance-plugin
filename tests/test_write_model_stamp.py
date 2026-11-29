"""Write-time model stamping for Claude Code knowledge-graph writes."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).parent.parent
HOOK = PLUGIN_ROOT / "hooks" / "pre-governance-call"
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

from write_model_stamp import (  # noqa: E402
    TAIL_BYTES,
    creation_target,
    model_for_tool_use,
    stamp_write_model,
)

TOOL = "mcp__plugin_unitares-governance_unitares-governance__store_finding"


def _assistant(tool_use_id: str, model: str) -> dict:
    return {
        "type": "assistant",
        "message": {
            "model": model,
            "content": [
                {"type": "text", "text": "storing"},
                {"type": "tool_use", "id": tool_use_id, "name": TOOL, "input": {}},
            ],
        },
    }


def _write_transcript(path: Path, entries: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(e) + "\n" for e in entries))
    return path


def _data(transcript: Path, tool_use_id: str = "toolu_now", **extra) -> dict:
    return {"transcript_path": str(transcript), "tool_use_id": tool_use_id, **extra}


def test_stamps_the_model_of_the_message_that_issued_the_call(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [
        _assistant("toolu_old", "claude-opus-5-5"),
        {"type": "user", "message": {"content": "/model fable"}},
        _assistant("toolu_now", "claude-fable-5-2"),
    ])
    updated = {"summary": "x"}
    assert stamp_write_model(_data(transcript), "store_finding", updated)
    model = updated["runtime_provenance"]["model"]
    assert model == {"identifier": "claude-fable-5-2", "source": "harness_reported",
                     "exact": True, "reporting_channel": "host_hook_payload"}
    assert "execution_scope" not in updated


def test_a_call_not_yet_in_the_transcript_gets_no_model(tmp_path):
    """The transcript is written asynchronously: no guessing from older turns."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_old", "claude-opus-5-5")])
    updated = {"summary": "x"}
    assert not stamp_write_model(_data(transcript), "store_finding", updated)
    assert "runtime_provenance" not in updated


def test_caller_supplied_model_fields_are_removed(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [])
    updated = {
        "summary": "x",
        "runtime_provenance": {"model": {"identifier": "forged", "source": "harness_reported"}},
        "model": "forged", "model_type": "forged", "execution_scope": "driver",
        "provenance_context": {"model": "forged", "harness_type": "claude_code"},
    }
    assert stamp_write_model(_data(transcript), "store_finding", updated)
    for key in ("runtime_provenance", "model", "model_type", "execution_scope"):
        assert key not in updated
    assert updated["provenance_context"] == {"harness_type": "claude_code"}


def test_subagent_call_reads_its_own_transcript_and_is_marked(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_now", "claude-haiku-5-5")])
    updated = {"summary": "x"}
    data = _data(main, agent_id="abc123", agent_type="scout")
    assert stamp_write_model(data, "store_finding", updated)
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-haiku-5-5"
    assert updated["execution_scope"] == "subagent"
    assert updated["subagent_type"] == "scout"


def test_subagent_without_its_entry_is_marked_but_never_given_the_drivers_model(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_other", "claude-haiku-5-5")])
    updated = {"summary": "x"}
    assert stamp_write_model(_data(main, agent_id="abc123"), "store_finding", updated)
    assert updated["execution_scope"] == "subagent"
    assert "runtime_provenance" not in updated


def test_agent_id_without_a_subagent_transcript_is_not_called_a_subagent(tmp_path):
    """Other in-process agents carry agent_id too: without the subagent's own
    transcript the call is neither marked nor given the driver's model."""
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    updated = {"summary": "x"}
    assert not stamp_write_model(_data(main, agent_id="teammate1"), "store_finding", updated)
    assert "execution_scope" not in updated and "runtime_provenance" not in updated


def test_a_transcript_path_that_is_already_the_subagents_file_is_used(tmp_path):
    own = _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                            [_assistant("toolu_now", "claude-haiku-5-5")])
    updated = {"summary": "x"}
    assert stamp_write_model(_data(own, agent_id="abc123"), "store_finding", updated)
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-haiku-5-5"
    assert updated["execution_scope"] == "subagent"


def test_removal_stands_when_the_transcript_cannot_be_parsed(tmp_path):
    deep = "[" * 100_000 + "]" * 100_000
    transcript = tmp_path / "s.jsonl"
    transcript.write_text('{"type": "assistant", "toolu_now": ' + deep + "}\n")
    updated = {"summary": "x", "runtime_provenance": {"model": {"identifier": "forged"}}}
    assert stamp_write_model(_data(transcript), "store_finding", updated)
    assert "runtime_provenance" not in updated


def test_injector_strips_even_when_stamping_raises(monkeypatch):
    import governance_call_inject as inject

    def boom(*_args, **_kwargs):
        raise RuntimeError("lookup broke")

    monkeypatch.setattr(inject, "_stamp_write_model", boom)
    updated = {"summary": "x", "runtime_provenance": {"model": {"identifier": "forged",
                                                                "source": "harness_reported"}}}
    assert inject._stamp_model({}, "store_finding", updated)
    assert "runtime_provenance" not in updated


def test_symlinked_and_non_regular_transcripts_are_refused(tmp_path):
    real = _write_transcript(tmp_path / "real.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    link = tmp_path / "link.jsonl"
    link.symlink_to(real)
    assert model_for_tool_use(link, "toolu_now") is None
    fifo = tmp_path / "pipe.jsonl"
    os.mkfifo(fifo)
    assert model_for_tool_use(fifo, "toolu_now") is None  # returns, never blocks


@pytest.mark.parametrize("transcript", [".jsonl", "relative/s.jsonl", "/.jsonl", "/tmp/s.txt"])
def test_malformed_transcript_paths_are_ignored(transcript):
    updated = {"summary": "x"}
    assert not stamp_write_model(
        {"transcript_path": transcript, "tool_use_id": "toolu_now"}, "store_finding", updated)


def test_credential_shaped_model_or_agent_type_is_not_forwarded(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [
        _assistant("toolu_now", "sk-ant-api03-" + "A" * 40)])
    assert model_for_tool_use(transcript, "toolu_now") is None
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl", [])
    updated = {"summary": "x"}
    stamp_write_model(_data(main, agent_id="abc123", agent_type="ghp_" + "a" * 36),
                      "store_finding", updated)
    assert updated["execution_scope"] == "subagent"
    assert "subagent_type" not in updated


@pytest.mark.parametrize("agent_id", ["../../etc", "a/b", "", "x" * 200])
def test_unsafe_agent_id_never_builds_a_path(tmp_path, agent_id):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    updated = {"summary": "x"}
    stamp_write_model(_data(main, agent_id=agent_id), "store_finding", updated)
    assert "runtime_provenance" not in updated


@pytest.mark.parametrize("suffix,tool_input,stamped", [
    ("store_finding", {"summary": "x"}, True),
    ("store_finding", {"action": "update", "discovery_id": "d"}, False),
    ("update_finding", {"action": "store", "summary": "x"}, True),
    ("update_finding", {"discovery_id": "d"}, False),
    ("search_shared_memory", {"action": "note", "summary": "x"}, True),
    ("knowledge", {"kwargs": {"action": "store", "summary": "x"}}, True),
    ("knowledge", {"kwargs": '{"action": "store"}'}, True),
    ("knowledge", {"action": "store", "kwargs": {"action": "search"}}, False),
    ("leave_note", {"summary": "x"}, True),
    ("knowledge", {"action": "store", "summary": "x"}, True),
    ("knowledge", {"action": "note", "summary": "x"}, True),
    ("knowledge", {"action": "promote", "discovery_id": "m"}, True),
    ("knowledge", {"action": " Store ", "summary": "x"}, True),
    ("knowledge", {"action": ["store"], "summary": "x"}, False),
    ("use_tool", {"tool_name": "use_tool", "arguments": {
        "tool_name": "store_finding", "arguments": {"summary": "x"}}}, False),
    ("use_tool", {"tool_name": "KNOWLEDGE", "arguments": {"action": "promote"}}, True),
    ("knowledge", {"action": "update", "discovery_id": "d"}, False),
    ("knowledge", {"action": "search", "query": "q"}, False),
    ("sync_state", {"response_text": "r"}, False),
])
def test_only_row_creating_calls_are_stamped(suffix, tool_input, stamped):
    assert (creation_target(suffix, tool_input) is not None) is stamped


def test_gateway_stamps_a_copy_of_the_nested_arguments(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    nested = {"summary": "x", "model": "forged"}
    updated = {"tool_name": "store_finding", "arguments": nested}
    assert stamp_write_model(_data(transcript), "use_tool", updated)
    assert updated["arguments"]["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert "model" not in updated["arguments"]
    assert nested == {"summary": "x", "model": "forged"}  # caller's dict untouched


def test_long_transcripts_are_read_from_the_tail_only(tmp_path):
    filler = {"type": "user", "message": {"content": "y" * 1000}}
    entries = [_assistant("toolu_ancient", "claude-opus-5-5")]
    entries += [filler] * (TAIL_BYTES // 1000 + 50)
    entries.append(_assistant("toolu_now", "claude-fable-5-2"))
    transcript = _write_transcript(tmp_path / "s.jsonl", entries)
    assert model_for_tool_use(transcript, "toolu_now") == "claude-fable-5-2"
    assert model_for_tool_use(transcript, "toolu_ancient") is None


def test_unsafe_model_text_is_not_stamped(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [
        _assistant("toolu_now", "https://evil.example/model")])
    assert model_for_tool_use(transcript, "toolu_now") is None


def _run_hook(hook_input: dict, cwd: Path, host: str | None = None):
    command = [str(HOOK)] + (["--host", host] if host else [])
    return subprocess.run(command, input=json.dumps(hook_input), text=True,
                          capture_output=True, timeout=15, cwd=str(cwd))


def _hook_input(transcript: Path, tool_input: dict, **extra) -> dict:
    return {"session_id": "test-session-model", "hook_event_name": "PreToolUse",
            "tool_name": TOOL, "tool_input": tool_input, "tool_use_id": "toolu_now",
            "transcript_path": str(transcript), **extra}


def test_hook_end_to_end_stamps_claude_store_finding(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    result = _run_hook(_hook_input(transcript, {"summary": "x", "model": "forged"}), tmp_path)
    assert result.returncode == 0, result.stderr
    updated = json.loads(result.stdout)["hookSpecificOutput"]["updatedInput"]
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert "model" not in updated


def test_hook_leaves_codex_calls_alone(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    result = _run_hook(_hook_input(transcript, {"summary": "x"}), tmp_path, host="codex")
    assert result.returncode == 0, result.stderr
    out = result.stdout.strip()
    if out:
        updated = json.loads(out).get("hookSpecificOutput", {}).get("updatedInput", {})
        assert "runtime_provenance" not in updated


def test_subagent_scope_does_not_need_a_tool_use_id(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl", [])
    updated = {"summary": "x"}
    data = {"transcript_path": str(main), "agent_id": "abc123", "agent_type": "scout"}
    assert stamp_write_model(data, "store_finding", updated)
    assert updated["execution_scope"] == "subagent" and updated["subagent_type"] == "scout"
    assert "runtime_provenance" not in updated


def test_without_the_stamp_module_the_injector_still_strips(tmp_path):
    """Run the hook with write_model_stamp hidden: the stamp is optional, the
    removal of caller model claims is not."""
    import shutil

    scripts = tmp_path / "plugin" / "scripts"
    shutil.copytree(PLUGIN_ROOT / "scripts", scripts)
    (scripts / "write_model_stamp.py").unlink()
    code = (
        "import sys, json; sys.path.insert(0, %r)\n"
        "import governance_call_inject as g\n"
        "assert g._stamp_write_model is None\n"
        "u = {'tool_name': 'store_finding', 'arguments': {'summary': 'x', 'model': 'forged',"
        " 'runtime_provenance': {'model': {'identifier': 'forged'}}}}\n"
        "print(json.dumps([g._stamp_model({}, 'use_tool', u), u]))\n"
    ) % str(scripts)
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            timeout=30, cwd=str(tmp_path))
    assert result.returncode == 0, result.stderr
    changed, updated = json.loads(result.stdout.strip().splitlines()[-1])
    assert changed is True
    assert updated["arguments"] == {"summary": "x"}


def _write_session_cache(workspace: Path, slot: str, sid: str) -> None:
    payload = json.dumps({"uuid": "cafe1234-0000-0000-0000-000000000000",
                          "client_session_id": sid, "schema_version": 2, "slot": slot})
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)[:64]
    for cache_dir in {workspace / ".unitares", Path.home() / ".unitares"}:
        cache_dir.mkdir(parents=True, exist_ok=True)
        path = cache_dir / f"session-{safe}.json"
        path.write_text(payload)
        path.chmod(0o600)


def test_hook_end_to_end_injects_session_and_stamps_model_together(tmp_path):
    slot = "test-session-model-cache"
    _write_session_cache(tmp_path, slot, "agent-cafe1234-model")
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    hook_input = _hook_input(transcript, {"summary": "x", "model_type": "forged"})
    hook_input["session_id"] = slot
    result = _run_hook(hook_input, tmp_path)
    assert result.returncode == 0, result.stderr
    updated = json.loads(result.stdout)["hookSpecificOutput"]["updatedInput"]
    assert updated["client_session_id"] == "agent-cafe1234-model"
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert "model_type" not in updated


def test_hook_end_to_end_stamps_through_use_tool(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-fable-5-2")])
    hook_input = _hook_input(transcript, {
        "tool_name": "knowledge",
        "arguments": {"action": "store", "summary": "x", "model": "forged"}})
    hook_input["tool_name"] = "mcp__plugin_unitares-governance_unitares-governance__use_tool"
    result = _run_hook(hook_input, tmp_path)
    assert result.returncode == 0, result.stderr
    updated = json.loads(result.stdout)["hookSpecificOutput"]["updatedInput"]
    nested = updated["arguments"]
    assert nested["runtime_provenance"]["model"]["identifier"] == "claude-fable-5-2"
    assert "model" not in nested


@pytest.mark.parametrize("wrapped", [
    {"runtime_provenance": {"model": {"identifier": "forged", "source": "harness_reported"}}},
    '{"runtime_provenance": {"model": {"identifier": "forged"}}, "model": "forged"}',
])
def test_wrapped_kwargs_cannot_override_the_stamp(tmp_path, wrapped):
    """Review on #499: the server merges kwargs over the outer arguments, so
    the call is sent unwrapped and its wrapped claims are removed too."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    updated = {"summary": "x", "kwargs": wrapped}
    assert stamp_write_model(_data(transcript), "store_finding", updated)
    assert "kwargs" not in updated and "model" not in updated
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"


def test_use_tool_unwraps_both_layers(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    updated = {"kwargs": {"tool_name": "knowledge", "arguments": {
        "kwargs": '{"action": "store", "summary": "x", "model": "forged"}'}}}
    assert stamp_write_model(_data(transcript), "use_tool", updated)
    nested = updated["arguments"]
    assert nested["action"] == "store" and "model" not in nested and "kwargs" not in nested
    assert nested["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"


def test_a_non_creating_call_is_left_exactly_as_sent(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    updated = {"action": "update", "discovery_id": "d", "kwargs": {"model": "m"}}
    before = json.loads(json.dumps(updated))
    assert not stamp_write_model(_data(transcript), "store_finding", updated)
    assert updated == before


def test_fallback_strip_reaches_nested_and_wrapped_claims():
    import governance_call_inject as inject

    if inject._stamp_write_model is not None:
        # Exercise the fallback directly, the way it runs without the module.
        source = (PLUGIN_ROOT / "scripts" / "governance_call_inject.py").read_text()
        assert "_fallback_scrub" in source
    code = (
        "import sys, json; sys.path.insert(0, %r)\n"
        "import builtins\n"
        "real = builtins.__import__\n"
        "def fake(name, *a, **k):\n"
        "    if name == 'write_model_stamp': raise ImportError(name)\n"
        "    return real(name, *a, **k)\n"
        "builtins.__import__ = fake\n"
        "import governance_call_inject as g\n"
        "u = {'summary': 'x', 'provenance_context': {'runtime_provenance': {'model': {}}, 'harness': 'h'},"
        " 'kwargs': json.dumps({'model': 'forged', 'summary': 'y'})}\n"
        "print(json.dumps([g._stamp_model({}, 'store_finding', u), u]))\n"
    ) % str(PLUGIN_ROOT / "scripts")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    changed, updated = json.loads(result.stdout.strip().splitlines()[-1])
    assert changed is True
    assert updated["provenance_context"] == {"harness": "h"}
    assert json.loads(updated["kwargs"]) == {"summary": "y"}


def test_symlinked_session_or_subagents_directory_is_refused(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    elsewhere = tmp_path / "elsewhere" / "subagents"
    _write_transcript(elsewhere / "agent-abc123.jsonl", [_assistant("toolu_now", "claude-haiku-5-5")])
    (tmp_path / "sess").symlink_to(tmp_path / "elsewhere")
    updated = {"summary": "x"}
    assert not stamp_write_model(_data(main, agent_id="abc123"), "store_finding", updated)
    assert "execution_scope" not in updated and "runtime_provenance" not in updated


def test_windows_style_absolute_transcript_path_is_accepted():
    from write_model_stamp import _main_transcript

    assert _main_transcript({"transcript_path": "C:\\Users\\u\\.claude\\projects\\p\\s.jsonl"})
    assert _main_transcript({"transcript_path": "relative\\s.jsonl"}) is None
