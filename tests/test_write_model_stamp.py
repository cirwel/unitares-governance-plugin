"""Write-time model stamping for Claude Code knowledge-graph calls."""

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
    _main_transcript,
    is_knowledge_call,
    model_for_tool_use,
    normalize_call,
    stamp_write_model,
)

TOOL = "mcp__plugin_unitares-governance_unitares-governance__store_finding"
GATEWAY = "mcp__plugin_unitares-governance_unitares-governance__use_tool"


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


def _stamp(data: dict, suffix: str, call: dict) -> tuple[bool, dict]:
    """What the injector does: normalize, then stamp the normalized call."""
    normalized = normalize_call(suffix, call)
    changed = stamp_write_model(data, suffix, normalized)
    return changed, normalized


# --- the model -------------------------------------------------------------


def test_stamps_the_model_of_the_message_that_issued_the_call(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [
        _assistant("toolu_old", "claude-opus-5-5"),
        {"type": "user", "message": {"content": "/model fable"}},
        _assistant("toolu_now", "claude-fable-5-2"),
    ])
    changed, call = _stamp(_data(transcript), "store_finding", {"summary": "x"})
    assert changed
    assert call["runtime_provenance"]["model"] == {
        "identifier": "claude-fable-5-2", "source": "harness_reported",
        "exact": True, "reporting_channel": "host_hook_payload"}
    assert "execution_scope" not in call


def test_a_call_not_yet_in_the_transcript_gets_no_model(tmp_path):
    """The transcript is written asynchronously: no guessing from older turns."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_old", "claude-opus-5-5")])
    changed, call = _stamp(_data(transcript), "store_finding", {"summary": "x"})
    assert not changed and "runtime_provenance" not in call


def test_long_transcripts_are_read_from_the_tail_only(tmp_path):
    filler = {"type": "user", "message": {"content": "y" * 1000}}
    entries = [_assistant("toolu_ancient", "claude-opus-5-5")]
    entries += [filler] * (TAIL_BYTES // 1000 + 50)
    entries.append(_assistant("toolu_now", "claude-fable-5-2"))
    transcript = _write_transcript(tmp_path / "s.jsonl", entries)
    assert model_for_tool_use(transcript, "toolu_now") == "claude-fable-5-2"
    assert model_for_tool_use(transcript, "toolu_ancient") is None


@pytest.mark.parametrize("model", ["https://evil.example/model", "sk-ant-api03-" + "A" * 40])
def test_unsafe_or_credential_shaped_model_text_is_not_stamped(tmp_path, model):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", model)])
    assert model_for_tool_use(transcript, "toolu_now") is None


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
    changed, call = _stamp({"transcript_path": transcript, "tool_use_id": "toolu_now"},
                           "store_finding", {"summary": "x"})
    assert not changed and "runtime_provenance" not in call


def test_windows_style_absolute_transcript_path_is_accepted():
    assert _main_transcript({"transcript_path": "C:\\Users\\u\\.claude\\projects\\p\\s.jsonl"})
    assert _main_transcript({"transcript_path": "relative\\s.jsonl"}) is None


# --- caller-supplied claims -------------------------------------------------


def test_caller_supplied_model_fields_are_removed(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [])
    changed, call = _stamp(_data(transcript), "store_finding", {
        "summary": "x",
        "runtime_provenance": {"model": {"identifier": "forged", "source": "harness_reported"}},
        "model": "forged", "model_type": "forged", "execution_scope": "driver",
        "provenance_context": {"model": "forged", "harness_type": "claude_code"},
    })
    assert changed
    for key in ("runtime_provenance", "model", "model_type", "execution_scope"):
        assert key not in call
    assert call["provenance_context"] == {"harness_type": "claude_code"}


@pytest.mark.parametrize("wrapped", [
    {"runtime_provenance": {"model": {"identifier": "forged", "source": "harness_reported"}}},
    '{"runtime_provenance": {"model": {"identifier": "forged"}}, "model": "forged"}',
    {"kwargs": {"kwargs": {"runtime_provenance": {"model": {"identifier": "forged"}}}}},
])
def test_wrapped_kwargs_cannot_override_the_stamp(tmp_path, wrapped):
    """The server merges kwargs over the outer arguments (and use_tool
    dispatches again), so the call is flattened completely, then stripped."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    changed, call = _stamp(_data(transcript), "store_finding", {"summary": "x", "kwargs": wrapped})
    assert changed
    assert "kwargs" not in call and "model" not in call
    assert call["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"


def test_use_tool_is_flattened_at_both_layers(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    original_nested = {"kwargs": '{"action": "store", "summary": "x", "model": "forged"}'}
    changed, call = _stamp(_data(transcript), "use_tool",
                           {"kwargs": {"tool_name": "knowledge", "arguments": original_nested}})
    assert changed
    nested = call["arguments"]
    assert nested["action"] == "store" and "model" not in nested and "kwargs" not in nested
    assert nested["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert original_nested == {"kwargs": '{"action": "store", "summary": "x", "model": "forged"}'}


@pytest.mark.parametrize("wrapper", [
    {"kwargs": 5},
    {"kwargs": "not json"},
    {"kwargs": {"kwargs": {"kwargs": {"kwargs": {"kwargs": {}}}}}},
])
def test_a_wrapper_the_server_could_read_differently_is_refused(wrapper):
    with pytest.raises(ValueError):
        normalize_call("knowledge", {"action": "store", **wrapper})


@pytest.mark.parametrize("suffix,call", [
    ("store_finding", {"action": "update", "discovery_id": "d"}),
    ("knowledge", {"action": "search", "query": "q"}),
    ("leave_note", {"summary": "x"}),
    ("use_tool", {"tool_name": "update_finding", "arguments": {"action": "store", "summary": "x"}}),
    ("use_tool", {"tool_name": "search_shared_memory", "arguments": {"action": "note"}}),
])
def test_every_provenance_carrying_call_is_stripped_and_stamped_whatever_its_action(
    tmp_path, suffix, call,
):
    """The server records the stamp only where it creates a row, so the hook
    stamps every call that can carry provenance rather than predicting the
    server's routing."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    if suffix == "use_tool":
        call = {**call, "arguments": {**call["arguments"], "model": "forged"}}
    else:
        call = {**call, "model": "forged"}
    changed, stamped = _stamp(_data(transcript), suffix, call)
    target = stamped["arguments"] if suffix == "use_tool" else stamped
    assert changed and "model" not in target
    assert target["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"


@pytest.mark.parametrize("suffix", ["update_finding", "search_shared_memory"])
def test_direct_calls_that_drop_provenance_are_left_alone(tmp_path, suffix):
    """Called directly, these tools' MCP schema drops runtime provenance, so
    there is nothing to stamp and nothing to forge."""
    assert not is_knowledge_call(suffix, {"query": "q"})


@pytest.mark.parametrize("suffix,call,expected", [
    ("knowledge", {}, True),
    ("use_tool", {"tool_name": "store_finding"}, True),
    ("use_tool", {"kwargs": {"tool_name": "KNOWLEDGE"}}, True),
    ("use_tool", {"tool_name": "start_session", "arguments": {"model_type": "x"}}, False),
    ("sync_state", {}, False),
    ("start_session", {}, False),
])
def test_knowledge_family_membership(suffix, call, expected):
    assert is_knowledge_call(suffix, call) is expected


def test_a_non_knowledge_gateway_target_is_left_alone(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    call = {"tool_name": "start_session", "arguments": {"model_type": "claude-code"}}
    assert not stamp_write_model(_data(transcript), "use_tool", call)
    assert call == {"tool_name": "start_session", "arguments": {"model_type": "claude-code"}}


def test_removal_stands_when_the_transcript_cannot_be_parsed(tmp_path):
    deep = "[" * 100_000 + "]" * 100_000
    transcript = tmp_path / "s.jsonl"
    transcript.write_text('{"type": "assistant", "toolu_now": ' + deep + "}\n")
    changed, call = _stamp(_data(transcript), "store_finding",
                           {"summary": "x", "runtime_provenance": {"model": {"identifier": "forged"}}})
    assert changed and "runtime_provenance" not in call


def test_injector_strips_even_when_stamping_raises(monkeypatch):
    import governance_call_inject as inject

    def boom(*_args, **_kwargs):
        raise RuntimeError("lookup broke")

    monkeypatch.setattr(inject, "_stamp_write_model", boom)
    call = {"summary": "x", "runtime_provenance": {"model": {"identifier": "forged",
                                                             "source": "harness_reported"}}}
    assert inject._stamp_model({}, "store_finding", call)
    assert "runtime_provenance" not in call


# --- subagents --------------------------------------------------------------


def test_subagent_call_reads_its_own_transcript_and_is_marked(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_now", "claude-haiku-5-5")])
    changed, call = _stamp(_data(main, agent_id="abc123", agent_type="scout"),
                           "store_finding", {"summary": "x"})
    assert changed
    assert call["runtime_provenance"]["model"]["identifier"] == "claude-haiku-5-5"
    assert call["execution_scope"] == "subagent" and call["subagent_type"] == "scout"


def test_subagent_without_its_entry_is_marked_but_never_given_the_drivers_model(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_other", "claude-haiku-5-5")])
    changed, call = _stamp(_data(main, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert changed and call["execution_scope"] == "subagent"
    assert "runtime_provenance" not in call


def test_subagent_scope_does_not_need_a_tool_use_id(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl", [])
    data = {"transcript_path": str(main), "agent_id": "abc123", "agent_type": "scout"}
    changed, call = _stamp(data, "store_finding", {"summary": "x"})
    assert changed and call["execution_scope"] == "subagent" and call["subagent_type"] == "scout"
    assert "runtime_provenance" not in call


def test_agent_id_without_a_subagent_transcript_is_not_called_a_subagent(tmp_path):
    """Other in-process agents carry agent_id too."""
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    changed, call = _stamp(_data(main, agent_id="teammate1"), "store_finding", {"summary": "x"})
    assert not changed and "execution_scope" not in call and "runtime_provenance" not in call


def test_a_transcript_path_that_is_already_the_subagents_file_is_used(tmp_path):
    own = _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                            [_assistant("toolu_now", "claude-haiku-5-5")])
    changed, call = _stamp(_data(own, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert changed and call["execution_scope"] == "subagent"
    assert call["runtime_provenance"]["model"]["identifier"] == "claude-haiku-5-5"


@pytest.mark.parametrize("link", ["session", "subagents"])
def test_symlinked_session_or_subagents_directory_is_refused(tmp_path, link):
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    elsewhere = tmp_path / "elsewhere"
    _write_transcript(elsewhere / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_now", "claude-haiku-5-5")])
    if link == "session":
        (tmp_path / "sess").symlink_to(elsewhere)
    else:
        (tmp_path / "sess").mkdir()
        (tmp_path / "sess" / "subagents").symlink_to(elsewhere / "subagents")
    changed, call = _stamp(_data(main, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert not changed and "execution_scope" not in call and "runtime_provenance" not in call


@pytest.mark.parametrize("agent_id", ["../../etc", "a/b", "", "x" * 200])
def test_unsafe_agent_id_never_builds_a_path(tmp_path, agent_id):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _, call = _stamp(_data(main, agent_id=agent_id), "store_finding", {"summary": "x"})
    assert "runtime_provenance" not in call and "execution_scope" not in call


def test_credential_shaped_agent_type_is_not_forwarded(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl", [])
    _, call = _stamp(_data(main, agent_id="abc123", agent_type="ghp_" + "a" * 36),
                     "store_finding", {"summary": "x"})
    assert call["execution_scope"] == "subagent" and "subagent_type" not in call


# --- through the hook --------------------------------------------------------


def _env(home: Path) -> dict:
    env = dict(os.environ)
    env["HOME"] = str(home)  # never read or write the real ~/.unitares
    return env


def _run_hook(hook_input: dict, cwd: Path, host: str | None = None):
    command = [str(HOOK)] + (["--host", host] if host else [])
    return subprocess.run(command, input=json.dumps(hook_input), text=True,
                          capture_output=True, timeout=15, cwd=str(cwd), env=_env(cwd))


def _hook_input(transcript: Path, tool_input: dict, tool_name: str = TOOL, **extra) -> dict:
    return {"session_id": "test-session-model", "hook_event_name": "PreToolUse",
            "tool_name": tool_name, "tool_input": tool_input, "tool_use_id": "toolu_now",
            "transcript_path": str(transcript), **extra}


def _write_session_cache(home: Path, slot: str, sid: str) -> None:
    payload = json.dumps({"uuid": "cafe1234-0000-0000-0000-000000000000",
                          "client_session_id": sid, "schema_version": 2, "slot": slot})
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in slot)[:64]
    cache_dir = home / ".unitares"
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"session-{safe}.json"
    path.write_text(payload)
    path.chmod(0o600)


def _updated(result) -> dict:
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["hookSpecificOutput"]["updatedInput"]


def test_hook_end_to_end_stamps_claude_store_finding(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    updated = _updated(_run_hook(_hook_input(transcript, {"summary": "x", "model": "forged"}), tmp_path))
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert "model" not in updated


def test_hook_end_to_end_injects_session_and_stamps_model_together(tmp_path):
    slot = "test-session-model-cache"
    _write_session_cache(tmp_path, slot, "agent-cafe1234-model")
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    hook_input = _hook_input(transcript, {"summary": "x", "model_type": "forged"})
    hook_input["session_id"] = slot
    updated = _updated(_run_hook(hook_input, tmp_path))
    assert updated["client_session_id"] == "agent-cafe1234-model"
    assert updated["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert "model_type" not in updated


def test_hook_checks_slot_proof_on_the_flattened_call(tmp_path):
    """Review on #499: a client_session_id inside kwargs is checked like a
    top-level one, because the hook checks the form it forwards."""
    slot = "test-session-model-proof"
    _write_session_cache(tmp_path, slot, "agent-cafe1234-model")
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    hook_input = _hook_input(transcript, {
        "summary": "x", "kwargs": {"client_session_id": "agent-someone-else"}})
    hook_input["session_id"] = slot
    result = _run_hook(hook_input, tmp_path)
    assert result.returncode == 0, result.stderr
    decision = json.loads(result.stdout)["hookSpecificOutput"]
    assert decision.get("permissionDecision") == "deny"


def test_hook_end_to_end_stamps_through_use_tool(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-fable-5-2")])
    updated = _updated(_run_hook(_hook_input(transcript, {
        "tool_name": "knowledge",
        "arguments": {"action": "store", "summary": "x", "model": "forged"}},
        tool_name=GATEWAY), tmp_path))
    nested = updated["arguments"]
    assert nested["runtime_provenance"]["model"]["identifier"] == "claude-fable-5-2"
    assert "model" not in nested


def test_hook_refuses_an_unreadable_kwargs_wrapper(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [])
    result = _run_hook(_hook_input(transcript, {"summary": "x", "kwargs": 5}), tmp_path)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_hook_leaves_codex_calls_alone(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    result = _run_hook(_hook_input(transcript, {"summary": "x"}), tmp_path, host="codex")
    assert result.returncode == 0, result.stderr
    out = result.stdout.strip()
    if out:
        updated = json.loads(out).get("hookSpecificOutput", {}).get("updatedInput", {})
        assert "runtime_provenance" not in updated


def test_without_the_stamp_module_the_injector_still_normalizes_and_strips(tmp_path):
    """The stamp is optional; normalizing and removing caller claims are not.
    The fallback touches only provenance fields of the effective write."""
    code = (
        "import sys, json, builtins; sys.path.insert(0, %r)\n"
        "real = builtins.__import__\n"
        "def fake(name, *a, **k):\n"
        "    if name == 'write_model_stamp': raise ImportError(name)\n"
        "    return real(name, *a, **k)\n"
        "builtins.__import__ = fake\n"
        "import governance_call_inject as g\n"
        "assert g._stamp_write_model is None\n"
        "call = g._normalize_call('use_tool', {'tool_name': 'store_finding', 'arguments': {\n"
        "    'summary': 'x', 'details': json.dumps({'model': 'kept-in-details'}),\n"
        "    'provenance_context': {'runtime_provenance': {}, 'harness': 'h'},\n"
        "    'kwargs': {'model': 'forged'}}})\n"
        "other = {'tool_name': 'start_session', 'arguments': {'model_type': 'claude-code'}}\n"
        "print(json.dumps([g._stamp_model({}, 'use_tool', call), call,\n"
        "                  g._stamp_model({}, 'use_tool', other), other]))\n"
    ) % str(PLUGIN_ROOT / "scripts")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            timeout=30, env=_env(tmp_path))
    assert result.returncode == 0, result.stderr
    changed, call, other_changed, other = json.loads(result.stdout.strip().splitlines()[-1])
    assert changed is True
    nested = call["arguments"]
    assert "model" not in nested and "kwargs" not in nested
    assert nested["provenance_context"] == {"harness": "h"}
    assert json.loads(nested["details"]) == {"model": "kept-in-details"}
    assert other_changed is False
    assert other == {"tool_name": "start_session", "arguments": {"model_type": "claude-code"}}
