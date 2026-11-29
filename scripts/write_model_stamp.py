"""Stamp a Claude Code knowledge-graph write with the model that made it.

The server records a call's ``runtime_provenance`` on every knowledge-graph
row it creates. Claude Code reports no model in PreToolUse input, and the
identity's ``model_type`` is the harness name written once at onboard, so
without this a Claude row names no model, and a stamp taken once per session
would go stale after ``/model``, an automatic fallback, or a subagent running
another model.

Every PreToolUse input carries ``tool_use_id`` and ``transcript_path``. The
transcript entry that holds that tool_use is the assistant message that
issued this call, and its ``message.model`` is the model that produced it:
exact for this call, whatever was switched before it. The transcript is
written asynchronously, so the entry can be missing when the hook runs; then
no model is stamped rather than one guessed from an older message.

A call made inside a subagent carries ``agent_id`` and ``agent_type``. Its
transcript is ``<session transcript without .jsonl>/subagents/agent-<id>.jsonl``,
which is searched instead, and the write is marked ``execution_scope`` /
``subagent_type`` because the row is attributed to the driver identity whose
session the subagent shares.

Any model fields the caller put on the call are removed first. They travel in
the same arguments an agent writes, so a caller-supplied
``source=harness_reported`` would be indistinguishable from this stamp.

Descriptive only: nothing here touches identity, the session binding, or any
cache file, and every failure leaves the call as the caller sent it minus the
removed fields.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Optional

# Knowledge-graph calls that create a row. Updates are left alone: an edit must
# not change the model a row says created it.
CREATE_SUFFIXES = frozenset({"store_finding", "leave_note"})
KNOWLEDGE_CREATE_ACTIONS = frozenset({"store", "note"})
KNOWLEDGE_SUFFIX = "knowledge"
GATEWAY_SUFFIX = "use_tool"

# Fields a caller could use to claim a model or scope for this write.
CALLER_MODEL_FIELDS = (
    "runtime_provenance",
    "model_provenance",
    "model",
    "model_type",
    "model_source",
    "model_provider",
    "execution_scope",
    "subagent_type",
)

# How much of a transcript to search, from its end. The issuing message is the
# newest assistant entry or close to it; a long session's transcript runs to
# tens of megabytes and the hook must stay fast.
TAIL_BYTES = 2 * 1024 * 1024
_MODEL_MAX = 160
_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/+@-]*$")
_AGENT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,128}$")
_TOOL_USE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,128}$")


def _identifier(value: Any, maximum: int = _MODEL_MAX) -> Optional[str]:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or len(text) > maximum or "://" in text:
        return None
    return text if _IDENTIFIER_RE.fullmatch(text) else None


def creation_target(suffix: str, tool_input: dict) -> Optional[dict]:
    """The argument dict a row-creating call sends to the server, or None."""
    if suffix in CREATE_SUFFIXES:
        return tool_input
    if suffix == KNOWLEDGE_SUFFIX:
        action = tool_input.get("action")
        return tool_input if action in KNOWLEDGE_CREATE_ACTIONS else None
    if suffix == GATEWAY_SUFFIX:
        target = tool_input.get("tool_name")
        nested = tool_input.get("arguments")
        if not isinstance(target, str) or not isinstance(nested, dict):
            return None
        return creation_target(target.strip().casefold(), nested)
    return None


def _transcript_for(data: dict) -> Optional[Path]:
    transcript = data.get("transcript_path")
    if not isinstance(transcript, str) or not transcript.endswith(".jsonl"):
        return None
    agent_id = data.get("agent_id")
    if agent_id is None:
        return Path(transcript)
    if not isinstance(agent_id, str) or not _AGENT_ID_RE.fullmatch(agent_id):
        return None
    return Path(transcript[: -len(".jsonl")]) / "subagents" / f"agent-{agent_id}.jsonl"


def model_for_tool_use(transcript: Path, tool_use_id: str) -> Optional[str]:
    """The ``message.model`` of the assistant entry holding ``tool_use_id``."""
    try:
        size = os.path.getsize(transcript)
        with open(transcript, "rb") as handle:
            if size > TAIL_BYTES:
                handle.seek(size - TAIL_BYTES)
            chunk = handle.read()
    except OSError:
        return None
    needle = tool_use_id.encode()
    for line in reversed(chunk.splitlines()):
        if needle not in line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            continue  # the first line of the tail may be cut mid-record
        if not isinstance(entry, dict) or entry.get("type") != "assistant":
            continue
        message = entry.get("message")
        if not isinstance(message, dict):
            continue
        content = message.get("content")
        if not isinstance(content, list):
            continue
        if any(
            isinstance(block, dict)
            and block.get("type") == "tool_use"
            and block.get("id") == tool_use_id
            for block in content
        ):
            return _identifier(message.get("model"))
    return None


def _strip_caller_model(target: dict) -> bool:
    changed = False
    for key in CALLER_MODEL_FIELDS:
        if key in target:
            del target[key]
            changed = True
    context = target.get("provenance_context")
    if isinstance(context, dict):
        cleaned = {k: v for k, v in context.items() if k not in CALLER_MODEL_FIELDS}
        if len(cleaned) != len(context):
            target["provenance_context"] = cleaned
            changed = True
    return changed


def stamp_write_model(data: dict, suffix: str, updated: dict) -> bool:
    """Stamp ``updated`` (the call's new input) in place; True if it changed."""
    target = creation_target(suffix, updated)
    if target is None:
        return False
    if suffix == GATEWAY_SUFFIX:
        # `updated` is a shallow copy; its nested arguments are still the
        # caller's dict, so stamp a copy of them instead.
        target = dict(target)
        updated["arguments"] = target
    changed = _strip_caller_model(target)

    agent_id = data.get("agent_id")
    if agent_id is not None:
        target["execution_scope"] = "subagent"
        agent_type = _identifier(data.get("agent_type"), 64)
        if agent_type:
            target["subagent_type"] = agent_type
        changed = True

    tool_use_id = data.get("tool_use_id")
    transcript = _transcript_for(data)
    if (
        transcript is not None
        and isinstance(tool_use_id, str)
        and _TOOL_USE_ID_RE.fullmatch(tool_use_id)
    ):
        model = model_for_tool_use(transcript, tool_use_id)
        if model:
            target["runtime_provenance"] = {
                "model": {
                    "identifier": model,
                    "source": "harness_reported",
                    "exact": True,
                    "reporting_channel": "host_hook_payload",
                },
                "harness": {"type": "claude-code", "source": "harness_reported"},
            }
            changed = True
    return changed
