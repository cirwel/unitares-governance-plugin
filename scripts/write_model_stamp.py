"""Stamp a Claude Code knowledge-graph call with the model that made it.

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

Which calls: ``knowledge``, ``store_finding`` and ``leave_note`` called
directly (the only knowledge tools whose MCP schema keeps runtime provenance),
and any knowledge-family target of ``use_tool``. The server records the stamp
only where it creates a row and ignores it elsewhere, so a call is stamped
unless its action is a read that nothing can override (``_is_direct_knowledge_read``),
which is left untouched. Only the arguments the call itself carries are stripped and
stamped: the server takes runtime provenance from those alone and drops any
copy inside a ``kwargs`` wrapper (and its MCP wire drops an undeclared
``kwargs`` on a direct call), so a wrapper can neither override the stamp nor
stand in for one, and the hook never rewrites a wrapper into arguments the
server would not have read.

A call made inside a subagent carries ``agent_id``. So can other in-process
agents, so ``agent_id`` alone is not taken as proof of a subagent: the call is
marked ``execution_scope="subagent"`` (with ``subagent_type``) and looked up in
``<session transcript without .jsonl>/subagents/agent-<id>.jsonl`` only when
that file exists under real (not symlinked) directories. Otherwise it gets no
scope mark and no model, because its model cannot be read from the driver's
transcript. A subagent's row is attributed to the driver identity whose
session it shares; the mark says so.

Model fields the caller put on the call are always removed, whether or not
the lookup succeeds, so a caller-supplied ``source=harness_reported`` does not
pass for this stamp on the routes the hook sees. This is a best-effort report,
not proof: tool arguments are written by the agent, and an agent set on
misreporting its own model can still reach the field by routes this hook does
not rewrite (the identity sidecar, REST, a retried call Claude replays without
its rewrite). The field is display only.

Descriptive only: nothing here touches identity, the session binding, or any
cache file.
"""

from __future__ import annotations

import json
import os
import re
import stat
from pathlib import Path
from typing import Any, Optional

try:
    from _redact import redact_secrets
except ImportError:  # pragma: no cover - package-relative import in tests
    from scripts._redact import redact_secrets

KNOWLEDGE_FAMILY = frozenset({
    "knowledge", "store_finding", "leave_note", "update_finding", "search_shared_memory",
})
# Called directly, only these keep runtime provenance through the server's MCP
# argument boundary (unitares SELECTED_ARGUMENT_PASSTHROUGH_TOOLS); the
# others drop it before dispatch, so there is nothing to stamp or forge. A
# use_tool target is dispatched without that boundary, so the whole family
# counts there.
DIRECT_PROVENANCE_TOOLS = frozenset({"knowledge", "store_finding", "leave_note"})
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
_O_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_O_NONBLOCK = getattr(os, "O_NONBLOCK", 0)  # absent on native Windows
_O_DIRECTORY = getattr(os, "O_DIRECTORY", 0)
_O_BINARY = getattr(os, "O_BINARY", 0)  # Windows: no newline translation, no ^Z stop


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


def _tool(value: Any) -> Optional[str]:
    return value.strip().casefold() if isinstance(value, str) else None


def is_knowledge_call(suffix: str, tool_input: dict) -> bool:
    """Whether this call can carry runtime provenance to a knowledge tool."""
    if suffix in DIRECT_PROVENANCE_TOOLS:
        return True
    if suffix == GATEWAY_SUFFIX:
        return _tool(tool_input.get("tool_name")) in KNOWLEDGE_FAMILY
    return False


# A call whose action is a read creates no row, so it is left untouched
# rather than rewritten for a stamp the server would discard (a rewrite can
# cost an auto-mode retry). Only an action nothing can override counts:
#   - a direct `knowledge` call keeps `action` through the MCP wire, which
#     drops an undeclared `kwargs`, and the server runs exactly that action;
#     store_finding and leave_note always create (their wire drops `action`);
#   - a use_tool target is dispatched with its `kwargs` merged first, so its
#     action is trusted only when its arguments carry no `kwargs`; an alias
#     then runs the action it names, else its own (KNOWLEDGE_ALIAS_ACTIONS).
# Reads are an allowlist of the knowledge router's pure read actions; any
# other action, a blank one, or one added later is stripped and stamped.
_KNOWLEDGE_READ_ACTIONS = frozenset(
    {"search", "get", "list", "details", "stats", "audit", "notices"}
)
KNOWLEDGE_ALIAS_ACTIONS = {
    "store_finding": "store",
    "update_finding": "update",
    "search_shared_memory": "search",
}


def _is_read_action(action: Any) -> bool:
    return isinstance(action, str) and action.strip().casefold() in _KNOWLEDGE_READ_ACTIONS


def _is_direct_knowledge_read(suffix: str, call: dict) -> bool:
    """A call whose effective action, which nothing can override, is a read."""
    if suffix == "knowledge":
        return _is_read_action(call.get("action"))
    if suffix != GATEWAY_SUFFIX:
        return False
    target = _tool(call.get("tool_name"))
    arguments = _object_arguments(call.get("arguments"))
    if arguments is None or "kwargs" in arguments:
        return False
    if target == "knowledge":
        return _is_read_action(arguments.get("action"))
    if target in KNOWLEDGE_ALIAS_ACTIONS:
        action = arguments["action"] if "action" in arguments else KNOWLEDGE_ALIAS_ACTIONS[target]
        return _is_read_action(action)
    return False


def _object_arguments(value: Any) -> Optional[dict]:
    """A use_tool ``arguments`` value as the dict the server will dispatch:
    the MCP wire accepts a JSON-object string and converts it, so the hook
    does the same. None for anything that is not an object."""
    if value is None:
        return {}
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (ValueError, RecursionError):
            return None
    return dict(value) if isinstance(value, dict) else None


def _target(suffix: str, call: dict) -> Optional[dict]:
    """The dict to edit for a knowledge call's own arguments, or None.

    For ``use_tool`` it is a copy of the target's arguments (never the dict
    the caller holds); ``_commit`` puts it back only if it was changed.
    """
    if _is_direct_knowledge_read(suffix, call):
        return None
    if suffix in DIRECT_PROVENANCE_TOOLS:
        return call
    if suffix == GATEWAY_SUFFIX and _tool(call.get("tool_name")) in KNOWLEDGE_FAMILY:
        return _object_arguments(call.get("arguments"))  # None: use_tool refuses it
    return None


def _commit(suffix: str, call: dict, target: dict, changed: bool) -> bool:
    if changed and suffix == GATEWAY_SUFFIX:
        call["arguments"] = target
    return changed


def _open_at(name: str, dir_fd: Optional[int], flags: int) -> Optional[int]:
    try:
        if dir_fd is None:
            return os.open(name, flags)
        return os.open(name, flags, dir_fd=dir_fd)
    except (OSError, ValueError, NotImplementedError, TypeError):
        return None


def _is_regular(fd: int) -> bool:
    try:
        return stat.S_ISREG(os.fstat(fd).st_mode)
    except OSError:
        return False


def _open_file(path: Path) -> Optional[int]:
    """A regular file opened without following a symlink or blocking on a FIFO."""
    if not _O_NOFOLLOW:
        # No O_NOFOLLOW (native Windows): refuse a symlink by name first. A
        # swap between this check and the open is not guarded there.
        try:
            if stat.S_ISLNK(os.lstat(path).st_mode):
                return None
        except (OSError, ValueError):
            return None
    fd = _open_at(str(path), None, os.O_RDONLY | _O_BINARY | _O_NONBLOCK | _O_NOFOLLOW)
    if fd is not None and not _is_regular(fd):
        os.close(fd)
        return None
    return fd


def _open_subagent_file(session_dir: Path, name: str) -> Optional[int]:
    """``<session_dir>/subagents/<name>``, each directory pinned as a
    descriptor and refused if it is a symlink, the file opened relative to the
    pinned ``subagents`` directory. Read from the returned descriptor, so a
    directory swapped after the check cannot redirect the read."""
    if os.open not in getattr(os, "supports_dir_fd", set()) or not _O_DIRECTORY:
        # No descriptor-relative opens (native Windows): a subagent cannot be
        # established safely, so its call gets no scope mark and no model.
        return None
    dir_flags = os.O_RDONLY | _O_DIRECTORY | _O_NOFOLLOW
    session_fd = _open_at(str(session_dir), None, dir_flags)
    if session_fd is None:
        return None
    try:
        subagents_fd = _open_at("subagents", session_fd, dir_flags)
    finally:
        os.close(session_fd)
    if subagents_fd is None:
        return None
    try:
        fd = _open_at(name, subagents_fd, os.O_RDONLY | _O_BINARY | _O_NONBLOCK | _O_NOFOLLOW)
    finally:
        os.close(subagents_fd)
    if fd is not None and not _is_regular(fd):
        os.close(fd)
        return None
    return fd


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


def _model_in(fd: int, tool_use_id: str) -> Optional[str]:
    """The ``message.model`` of the assistant entry holding ``tool_use_id``.
    Closes ``fd``."""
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


def model_for_tool_use(transcript: Path, tool_use_id: str) -> Optional[str]:
    """The model of the assistant entry holding ``tool_use_id`` in ``transcript``."""
    fd = _open_file(transcript)
    return None if fd is None else _model_in(fd, tool_use_id)


def _main_transcript(data: dict) -> Optional[str]:
    transcript = data.get("transcript_path")
    if (
        not isinstance(transcript, str)
        or not os.path.isabs(transcript)  # native semantics, as os.open reads it
        or not transcript.endswith(".jsonl")
        or len(Path(transcript).name) <= len(".jsonl")
    ):
        return None
    return transcript


def _subagent_fd(transcript: str, agent_id: str) -> Optional[int]:
    """An open descriptor on the subagent's own transcript, or None."""
    name = f"agent-{agent_id}.jsonl"
    given = Path(transcript)
    if given.name == name and given.parent.name == "subagents":
        session_dir = given.parent.parent  # transcript_path is already that file
    else:
        session_dir = given.with_suffix("")
    return _open_subagent_file(session_dir, name)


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


def strip_caller_model(suffix: str, call: dict) -> bool:
    """Remove caller-supplied model fields from a knowledge call in place."""
    target = _target(suffix, call)
    return False if target is None else _commit(suffix, call, target, _strip(target))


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
    agent_type = _identifier(data.get("agent_type"), 64)  # before any fd is held
    fd = _subagent_fd(transcript, agent_id)
    if fd is None:
        # Not established to be a subagent (another in-process agent also
        # carries agent_id): no scope mark, and no model from the driver's file.
        return None, None
    scope = {"execution_scope": "subagent"}
    if agent_type:
        scope["subagent_type"] = agent_type
    if tool_use_id is None:
        os.close(fd)
        return None, scope
    return _model_in(fd, tool_use_id), scope


def stamp_write_model(data: dict, suffix: str, call: dict) -> bool:
    """Stamp a knowledge call in place; True if it changed.

    Caller model fields are removed before the lookup runs, and a failed
    lookup only means no stamp: the removal stands either way.
    """
    target = _target(suffix, call)
    if target is None:
        return False
    changed = _strip(target)
    try:
        model, scope = _lookup(data)
    except Exception:
        return _commit(suffix, call, target, changed)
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
    return _commit(suffix, call, target, changed)
