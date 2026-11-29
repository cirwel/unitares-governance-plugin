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
    stamp_write_model,
)

_DIR_FD = os.open in getattr(os, "supports_dir_fd", set()) and bool(getattr(os, "O_DIRECTORY", 0))
needs_dir_fd = pytest.mark.skipif(not _DIR_FD, reason="no descriptor-relative opens")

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
    """What the injector does: stamp a copy of the call's input."""
    stamped = dict(call)
    changed = stamp_write_model(data, suffix, stamped)
    return changed, stamped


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


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="no FIFOs on this platform")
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


def test_transcript_path_absoluteness_uses_native_semantics():
    """A drive-qualified path is relative to os.open on POSIX, so it is not
    accepted there; on Windows os.path.isabs accepts it."""
    windows = "C:\\Users\\u\\.claude\\projects\\p\\s.jsonl"
    assert bool(_main_transcript({"transcript_path": windows})) is (os.name == "nt")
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


def test_kwargs_wrappers_are_left_exactly_as_sent(tmp_path):
    """The server takes runtime provenance from the call's own arguments only
    and drops any copy inside kwargs (and its MCP wire drops an undeclared
    kwargs on a direct call), so the hook stamps the top level and never
    rewrites a wrapper into arguments the server would not have read."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    wrapped = {"summary": "y", "runtime_provenance": {"model": {"identifier": "forged"}}}
    changed, call = _stamp(_data(transcript), "knowledge",
                           {"action": "store", "summary": "x", "kwargs": wrapped})
    assert changed
    assert call["kwargs"] == wrapped and call["summary"] == "x"
    assert call["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"


def test_use_tool_stamps_a_copy_of_the_target_arguments(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    nested = {"action": "store", "summary": "x", "model": "forged"}
    changed, call = _stamp(_data(transcript), "use_tool", {"tool_name": "knowledge", "arguments": nested})
    assert changed
    assert "model" not in call["arguments"]
    assert call["arguments"]["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert nested == {"action": "store", "summary": "x", "model": "forged"}  # caller's dict untouched


def test_use_tool_json_string_arguments_are_read_as_the_object_they_encode(tmp_path):
    """The MCP wire converts a JSON-object string to the dict use_tool
    dispatches, so the hook strips and stamps that object."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    call = {"tool_name": "knowledge", "arguments": '{"action": "store", "model": "forged"}'}
    assert stamp_write_model(_data(transcript), "use_tool", call)
    assert call["arguments"]["action"] == "store" and "model" not in call["arguments"]
    assert call["arguments"]["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"


@pytest.mark.parametrize("arguments", ["not json", "[1, 2]", 5])
def test_use_tool_with_non_object_arguments_is_left_alone(tmp_path, arguments):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    call = {"tool_name": "knowledge", "arguments": arguments}
    assert not stamp_write_model(_data(transcript), "use_tool", call)
    assert call["arguments"] == arguments


@pytest.mark.parametrize("suffix,call", [
    ("store_finding", {"action": "update", "discovery_id": "d"}),
    ("knowledge", {"action": "store", "summary": "x"}),
    ("leave_note", {"summary": "x"}),
    ("use_tool", {"tool_name": "update_finding", "arguments": {"action": "store", "summary": "x"}}),
    ("use_tool", {"tool_name": "search_shared_memory", "arguments": {"action": "note"}}),
    ("use_tool", {"tool_name": "knowledge", "arguments": {
        "action": "search", "kwargs": {"action": "store"}}}),
    ("knowledge", {"action": "  ", "summary": "x"}),
    ("knowledge", {"action": "synthesize"}),
    ("knowledge", {"action": "a-future-action"}),
    ("use_tool", {"tool_name": "store_finding", "arguments": {"action": "supersede"}}),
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
    ("use_tool", {"tool_name": " KNOWLEDGE "}, True),
    ("use_tool", {"kwargs": {"tool_name": "knowledge"}}, False),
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


@needs_dir_fd
def test_subagent_call_reads_its_own_transcript_and_is_marked(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_now", "claude-haiku-5-5")])
    changed, call = _stamp(_data(main, agent_id="abc123", agent_type="scout"),
                           "store_finding", {"summary": "x"})
    assert changed
    assert call["runtime_provenance"]["model"]["identifier"] == "claude-haiku-5-5"
    assert call["execution_scope"] == "subagent" and call["subagent_type"] == "scout"


@needs_dir_fd
def test_subagent_without_its_entry_is_marked_but_never_given_the_drivers_model(tmp_path):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_other", "claude-haiku-5-5")])
    changed, call = _stamp(_data(main, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert changed and call["execution_scope"] == "subagent"
    assert "runtime_provenance" not in call


@needs_dir_fd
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


@needs_dir_fd
def test_a_transcript_path_that_is_already_the_subagents_file_is_used(tmp_path):
    own = _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                            [_assistant("toolu_now", "claude-haiku-5-5")])
    changed, call = _stamp(_data(own, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert changed and call["execution_scope"] == "subagent"
    assert call["runtime_provenance"]["model"]["identifier"] == "claude-haiku-5-5"


@needs_dir_fd
@pytest.mark.parametrize("link", ["session", "subagents"])
def test_symlinked_session_or_subagents_directory_is_refused(tmp_path, link):
    main = _write_transcript(tmp_path / "sess.jsonl", [])
    elsewhere = tmp_path / "elsewhere"
    _write_transcript(elsewhere / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_now", "claude-haiku-5-5")])
    if link == "session":
        (tmp_path / "sess").symlink_to(elsewhere, target_is_directory=True)
    else:
        (tmp_path / "sess").mkdir()
        (tmp_path / "sess" / "subagents").symlink_to(elsewhere / "subagents", target_is_directory=True)
    changed, call = _stamp(_data(main, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert not changed and "execution_scope" not in call and "runtime_provenance" not in call


@pytest.mark.parametrize("agent_id", ["../../etc", "a/b", "", "x" * 200])
def test_unsafe_agent_id_never_builds_a_path(tmp_path, agent_id):
    main = _write_transcript(tmp_path / "sess.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    _, call = _stamp(_data(main, agent_id=agent_id), "store_finding", {"summary": "x"})
    assert "runtime_provenance" not in call and "execution_scope" not in call


@needs_dir_fd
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


def test_hook_end_to_end_stamps_through_use_tool(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-fable-5-2")])
    updated = _updated(_run_hook(_hook_input(transcript, {
        "tool_name": "knowledge",
        "arguments": {"action": "store", "summary": "x", "model": "forged"}},
        tool_name=GATEWAY), tmp_path))
    nested = updated["arguments"]
    assert nested["runtime_provenance"]["model"]["identifier"] == "claude-fable-5-2"
    assert "model" not in nested


def test_hook_leaves_codex_calls_alone(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    result = _run_hook(_hook_input(transcript, {"summary": "x"}), tmp_path, host="codex")
    assert result.returncode == 0, result.stderr
    out = result.stdout.strip()
    if out:
        updated = json.loads(out).get("hookSpecificOutput", {}).get("updatedInput", {})
        assert "runtime_provenance" not in updated


def test_without_the_stamp_module_the_injector_still_strips(tmp_path):
    """The stamp is optional; removing caller claims is not.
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
        "call = {'tool_name': 'store_finding', 'arguments': {\n"
        "    'summary': 'x', 'model': 'forged', 'details': json.dumps({'model': 'kept-in-details'}),\n"
        "    'provenance_context': {'runtime_provenance': {}, 'harness': 'h'}}}\n"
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
    assert "model" not in nested
    assert nested["provenance_context"] == {"harness": "h"}
    assert json.loads(nested["details"]) == {"model": "kept-in-details"}
    assert other_changed is False
    assert other == {"tool_name": "start_session", "arguments": {"model_type": "claude-code"}}


def test_use_tool_arguments_are_not_replaced_when_nothing_changes(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [])
    nested = {"action": "search", "query": "q"}
    call = {"tool_name": "knowledge", "arguments": nested}
    assert not stamp_write_model(_data(transcript), "use_tool", call)
    assert call["arguments"] is nested



def test_cleartext_guard_checks_the_original_when_stamping_strips_a_proof(tmp_path):
    """Review on #499: stamping can remove a caller provenance object holding
    a proof field; the cleartext guard must still deny, since Claude can
    replay the original call without the rewrite."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    hook_input = _hook_input(transcript, {
        "summary": "x", "runtime_provenance": {"client_session_id": "agent-leak"}})
    env = _env(tmp_path)
    env["UNITARES_SERVER_URL"] = "http://gov.example.test"
    result = subprocess.run([str(HOOK)], input=json.dumps(hook_input), text=True,
                            capture_output=True, timeout=15, cwd=str(tmp_path), env=env)
    assert result.returncode == 0, result.stderr
    decision = json.loads(result.stdout)["hookSpecificOutput"]
    assert decision.get("permissionDecision") == "deny"
    assert "cleartext HTTP" in decision.get("permissionDecisionReason", "")



@pytest.mark.parametrize("action", ["search", " Details ", "list", "stats", "notices"])
def test_a_direct_knowledge_read_is_left_untouched(tmp_path, action):
    """The server runs a direct knowledge call's own action and records the
    stamp only on creation, so a read is not rewritten (a rewrite can cost an
    auto-mode retry)."""
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    call = {"action": action, "query": "q", "model": "m"}
    assert not stamp_write_model(_data(transcript), "knowledge", call)
    assert call == {"action": action, "query": "q", "model": "m"}


def test_hook_stamps_use_tool_and_injects_the_cached_session_together(tmp_path):
    slot = "test-session-model-gateway"
    _write_session_cache(tmp_path, slot, "agent-cafe1234-gw")
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    hook_input = _hook_input(transcript, {
        "tool_name": "store_finding", "arguments": {"summary": "x", "model": "forged"}},
        tool_name=GATEWAY)
    hook_input["session_id"] = slot
    updated = _updated(_run_hook(hook_input, tmp_path))
    assert updated["client_session_id"] == "agent-cafe1234-gw"
    nested = updated["arguments"]
    assert nested["runtime_provenance"]["model"]["identifier"] == "claude-opus-5-5"
    assert "model" not in nested



def test_a_knowledge_read_through_use_tool_is_left_untouched(tmp_path):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    call = {"tool_name": "knowledge", "arguments": {"action": "search", "query": "q"}}
    assert not stamp_write_model(_data(transcript), "use_tool", call)
    assert call == {"tool_name": "knowledge", "arguments": {"action": "search", "query": "q"}}



@pytest.mark.parametrize("call", [
    {"tool_name": "search_shared_memory", "arguments": {"query": "q"}},
    {"tool_name": "update_finding", "arguments": {"action": "details", "discovery_id": "d"}},
    {"tool_name": "knowledge", "arguments": {"action": "details", "discovery_id": "d"}},
])
def test_a_use_tool_read_nothing_can_override_is_left_untouched(tmp_path, call):
    transcript = _write_transcript(tmp_path / "s.jsonl", [_assistant("toolu_now", "claude-opus-5-5")])
    before = json.loads(json.dumps(call))
    assert not stamp_write_model(_data(transcript), "use_tool", call)
    assert call == before


def test_without_descriptor_relative_opens_no_call_is_a_subagent(tmp_path, monkeypatch):
    import write_model_stamp as wms

    main = _write_transcript(tmp_path / "sess.jsonl", [])
    _write_transcript(tmp_path / "sess" / "subagents" / "agent-abc123.jsonl",
                      [_assistant("toolu_now", "claude-haiku-5-5")])
    monkeypatch.setattr(wms, "_O_DIRECTORY", 0)
    changed, call = _stamp(_data(main, agent_id="abc123"), "store_finding", {"summary": "x"})
    assert not changed and "execution_scope" not in call and "runtime_provenance" not in call


def test_fallback_leaves_reads_untouched_too():
    code = (
        "import sys, json, builtins; sys.path.insert(0, %r)\n"
        "real = builtins.__import__\n"
        "def fake(name, *a, **k):\n"
        "    if name == 'write_model_stamp': raise ImportError(name)\n"
        "    return real(name, *a, **k)\n"
        "builtins.__import__ = fake\n"
        "import governance_call_inject as g\n"
        "read = {'action': 'search', 'query': 'q', 'model': 'm'}\n"
        "write = {'action': 'store', 'summary': 's', 'model': 'm'}\n"
        "print(json.dumps([g._stamp_model({}, 'knowledge', read), read,\n"
        "                  g._stamp_model({}, 'knowledge', write), write]))\n"
    ) % str(PLUGIN_ROOT / "scripts")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    read_changed, read, write_changed, write = json.loads(result.stdout.strip().splitlines()[-1])
    assert read_changed is False and read == {"action": "search", "query": "q", "model": "m"}
    assert write_changed is True and "model" not in write
