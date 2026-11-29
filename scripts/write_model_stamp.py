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

A call made inside a subagent carries ``agent_id``. So can other in-process
agents, so ``agent_id`` alone is not taken as proof of a subagent: the call is
marked ``execution_scope="subagent"`` (with ``subagent_type``) and looked up in
``<session transcript without .jsonl>/subagents/agent-<id>.jsonl`` only when
that file exists. Otherwise it gets no scope mark and no model, because its
model cannot be read from the driver's transcript. A subagent's row is
attributed to the driver identity whose session it shares; the mark says so.

Model fields the caller put on the call are always removed, and that removal
does not depend on the lookup succeeding. They travel in arguments an agent
writes, so a caller-supplied ``source=harness_reported`` would otherwise be
indistinguishable from this stamp.

Descriptive only: nothing here touches identity, the session binding, or any
cache file.
"""

from __future__ import annotations

import json
import ntpath
import os
import re
import stat
from pathlib import Path
from typing import Any, Optional

try:
    from _redact import redact_secrets
except ImportError:  # pragma: no cover - package-relative import in tests
    from scripts._redact import redact_secrets

# Knowledge-graph calls that create a row. Updates are left alone: an edit must
# not change the model a row says created it.
NOTE_SUFFIX = "leave_note"  # its own tool: always creates a row
KNOWLEDGE_CREATE_ACTIONS = frozenset({"store", "note", "promote"})
KNOWLEDGE_SUFFIX = "knowledge"
GATEWAY_SUFFIX = "use_tool"
# Aliases of `knowledge` and the action the server injects when the caller
# names none (tool_stability._TOOL_ALIASES); an explicit action wins.
KNOWLEDGE_ALIAS_ACTIONS = {
    "store_finding": "store",
    "update_finding": "update",
    "search_shared_memory": "search",
}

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
    """One retainable identifier, or None (never a cut or credential-shaped one)."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or len(text) > maximum or "://" in text:
        return None
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        return None
    if redact_secrets(text) != text:
        return None
    return text if _IDENTIFIER_RE.fullmatch(text) else None


def _action(value: Any) -> Optional[str]:
    # The server lowercases actions, so " Store " creates a row too.
    return value.strip().casefold() if isinstance(value, str) else None


def unwrap_like_server(arguments: dict) -> dict:
    """The arguments as server dispatch acts on them (params_step.unwrap_kwargs).

    One ``kwargs`` level, an object or a JSON-object string, is merged over
    the outer keys with its keys winning; any other ``kwargs`` value is left
    in place, as the server leaves it. Returns a new dict.
    """
    if "kwargs" not in arguments:
        return dict(arguments)
    wrapped = arguments["kwargs"]
    if isinstance(wrapped, str):
        try:
            wrapped = json.loads(wrapped)
        except (ValueError, RecursionError):
            return dict(arguments)
    if not isinstance(wrapped, dict):
        return dict(arguments)
    flat = {key: value for key, value in arguments.items() if key != "kwargs"}
    flat.update(wrapped)
    return flat


def _creates_row(tool: str, arguments: dict) -> bool:
    if tool == NOTE_SUFFIX:
        return True
    if tool == KNOWLEDGE_SUFFIX:
        action = arguments.get("action")
    elif tool in KNOWLEDGE_ALIAS_ACTIONS:
        # The alias's action applies only when the caller names none.
        action = arguments["action"] if "action" in arguments else KNOWLEDGE_ALIAS_ACTIONS[tool]
    else:
        return False
    return _action(action) in KNOWLEDGE_CREATE_ACTIONS


def _tool(value: Any) -> Optional[str]:
    return value.strip().casefold() if isinstance(value, str) else None


def creation_target(suffix: str, tool_input: dict) -> Optional[dict]:
    """The row's arguments, as the server will read them, if this call creates
    a row; else None. Does not modify ``tool_input``."""
    flat = unwrap_like_server(tool_input)
    if suffix != GATEWAY_SUFFIX:
        return flat if _creates_row(suffix, flat) else None
    target, nested = _tool(flat.get("tool_name")), flat.get("arguments")
    if target is None or target == GATEWAY_SUFFIX or not isinstance(nested, dict):
        return None  # the server refuses use_tool invoking use_tool
    inner = unwrap_like_server(nested)
    return inner if _creates_row(target, inner) else None


def prepare_creation(suffix: str, updated: dict) -> Optional[dict]:
    """Rewrite ``updated`` into the form the server acts on and return the dict
    that holds the row's arguments, or None (``updated`` untouched) when the
    call creates no row. Sending the unwrapped form means no wrapped value can
    later override the stamp."""
    target = creation_target(suffix, updated)
    if target is None:
        return None
    if suffix == GATEWAY_SUFFIX:
        outer = unwrap_like_server(updated)
        outer["arguments"] = target
        updated.clear()
        updated.update(outer)
        return target
    updated.clear()
    updated.update(target)
    return updated


def _open_regular(path: Path) -> Optional[int]:
    """Open a regular file without following a symlink or blocking on a FIFO."""
    flags = os.O_RDONLY | os.O_NONBLOCK
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(path, flags)
    except (OSError, ValueError):  # ValueError: embedded NUL or lone surrogate
        return None
    try:
        if stat.S_ISREG(os.fstat(fd).st_mode):
            return fd
    except OSError:
        pass
    os.close(fd)
    return None


def _read_tail(fd: int) -> bytes:
    """At most TAIL_BYTES from the end, sized from the open descriptor."""
    size = os.fstat(fd).st_size
    start = max(0, size - TAIL_BYTES)
    os.lseek(fd, start, os.SEEK_SET)
    chunks, remaining = [], size - start
    while remaining > 0:
        chunk = os.read(fd, min(remaining, 1024 * 1024))
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def model_for_tool_use(transcript: Path, tool_use_id: str) -> Optional[str]:
    """The ``message.model`` of the assistant entry holding ``tool_use_id``."""
    fd = _open_regular(transcript)
    if fd is None:
        return None
    try:
        chunk = _read_tail(fd)
    except OSError:
        return None
    finally:
        os.close(fd)
    needle = tool_use_id.encode()
    for line in reversed(chunk.splitlines()):
        if needle not in line:
            continue
        try:
            entry = json.loads(line)
        except (ValueError, RecursionError):
            continue  # a cut first line, or absurdly nested JSON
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


def _main_transcript(data: dict) -> Optional[str]:
    transcript = data.get("transcript_path")
    if (
        not isinstance(transcript, str)
        or not (os.path.isabs(transcript) or ntpath.isabs(transcript))
        or not transcript.endswith(".jsonl")
        or len(Path(transcript).name) <= len(".jsonl")
    ):
        return None
    return transcript


def _is_real_dir(path: Path) -> bool:
    try:
        mode = os.lstat(path).st_mode
    except (OSError, ValueError):
        return False
    return stat.S_ISDIR(mode) and not stat.S_ISLNK(mode)


def _subagent_transcript(transcript: str, agent_id: str) -> Optional[Path]:
    """The subagent's own transcript, when this call came from one.

    The session directory and its ``subagents`` directory must be real
    directories, not symlinks: O_NOFOLLOW guards only the file itself.
    """
    name = f"agent-{agent_id}.jsonl"
    given = Path(transcript)
    if given.name == name and given.parent.name == "subagents":
        candidate = given  # already the subagent's file
    else:
        candidate = given.with_suffix("") / "subagents" / name
    if not (_is_real_dir(candidate.parent) and _is_real_dir(candidate.parent.parent)):
        return None
    fd = _open_regular(candidate)
    if fd is None:
        return None
    os.close(fd)
    return candidate


def strip_caller_model(suffix: str, updated: dict) -> bool:
    """Remove caller-supplied model fields from a row-creating call in place."""
    target = prepare_creation(suffix, updated)
    return False if target is None else _strip(target)


def _strip(target: dict) -> bool:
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


def _lookup(data: dict) -> tuple[Optional[str], Optional[dict]]:
    """(model, scope fields) for this call; either may be None."""
    transcript = _main_transcript(data)
    if transcript is None:
        return None, None
    tool_use_id = data.get("tool_use_id")
    if not isinstance(tool_use_id, str) or not _TOOL_USE_ID_RE.fullmatch(tool_use_id):
        tool_use_id = None  # the scope can still be established; the model cannot
    agent_id = data.get("agent_id")
    if agent_id is None:
        model = model_for_tool_use(Path(transcript), tool_use_id) if tool_use_id else None
        return model, None
    if not isinstance(agent_id, str) or not _AGENT_ID_RE.fullmatch(agent_id):
        return None, None
    own = _subagent_transcript(transcript, agent_id)
    if own is None:
        # Not established to be a subagent (another in-process agent also
        # carries agent_id): no scope mark, and no model from the driver's file.
        return None, None
    scope = {"execution_scope": "subagent"}
    agent_type = _identifier(data.get("agent_type"), 64)
    if agent_type:
        scope["subagent_type"] = agent_type
    model = model_for_tool_use(own, tool_use_id) if tool_use_id else None
    return model, scope


def stamp_write_model(data: dict, suffix: str, updated: dict) -> bool:
    """Stamp ``updated`` (the call's new input) in place; True if it changed.

    Caller model fields are removed before the lookup runs, and a failed
    lookup only means no stamp: the removal stands either way.
    """
    original = dict(updated)
    target = prepare_creation(suffix, updated)
    if target is None:
        return False
    changed = _strip(target) or updated != original
    try:
        model, scope = _lookup(data)
    except Exception:
        return changed
    if scope:
        target.update(scope)
        changed = True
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
