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
and any knowledge-family target of ``use_tool``, whatever the action. The
server records the stamp only where it creates a row and ignores it on a read
or an edit, so the hook does not have to predict the server's action routing
to get it right. The caller passes through ``normalize_call`` first, which
flattens ``kwargs`` wrappers into the form server dispatch acts on; the hook
checks, stamps and forwards that one form.

A call made inside a subagent carries ``agent_id``. So can other in-process
agents, so ``agent_id`` alone is not taken as proof of a subagent: the call is
marked ``execution_scope="subagent"`` (with ``subagent_type``) and looked up in
``<session transcript without .jsonl>/subagents/agent-<id>.jsonl`` only when
that file exists under real (not symlinked) directories. Otherwise it gets no
scope mark and no model, because its model cannot be read from the driver's
transcript. A subagent's row is attributed to the driver identity whose
session it shares; the mark says so.

Model fields the caller put on the call are always removed, whether or not
the lookup succeeds, so a caller-supplied ``source=harness_reported`` cannot
pass for this stamp.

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
    from kwargs_flatten import flatten_kwargs
except ImportError:  # pragma: no cover - package-relative import in tests
    from scripts._redact import redact_secrets
    from scripts.kwargs_flatten import flatten_kwargs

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
    """Whether this call (or the ``use_tool`` target) is a knowledge-family call."""
    if suffix in DIRECT_PROVENANCE_TOOLS:
        return True
    if suffix == GATEWAY_SUFFIX:
        try:
            flat = flatten_kwargs(tool_input)
        except ValueError:
            return False  # the server cannot read a target through it either
        return _tool(flat.get("tool_name")) in KNOWLEDGE_FAMILY
    return False


def normalize_call(suffix: str, tool_input: dict) -> dict:
    """A knowledge-family call in the flat form server dispatch acts on.

    ``kwargs`` wrappers are merged in (inner keys winning), for both the
    ``use_tool`` call and its target's arguments. Raises ValueError for a
    wrapper the server could read differently (a non-object ``kwargs`` or one
    nested deeper than it unwraps). Returns a new dict.
    """
    flat = flatten_kwargs(tool_input)
    if suffix == GATEWAY_SUFFIX:
        nested = flat.get("arguments")
        if nested is not None:
            if not isinstance(nested, dict):
                raise ValueError("refusing use_tool arguments that are not an object")
            flat["arguments"] = flatten_kwargs(nested, "arguments.arguments")
    return flat


def _target(suffix: str, normalized: dict) -> Optional[dict]:
    """The dict a normalized knowledge call's own arguments live in."""
    if suffix in DIRECT_PROVENANCE_TOOLS:
        return normalized
    if suffix == GATEWAY_SUFFIX and _tool(normalized.get("tool_name")) in KNOWLEDGE_FAMILY:
        nested = normalized.get("arguments")
        nested = dict(nested) if isinstance(nested, dict) else {}
        normalized["arguments"] = nested  # never edit a dict the caller holds
        return nested
    return None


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
    fd = _open_at(str(path), None, os.O_RDONLY | _O_NONBLOCK | _O_NOFOLLOW)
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
        return None  # no descriptor-relative opens on this platform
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
        fd = _open_at(name, subagents_fd, os.O_RDONLY | _O_NONBLOCK | _O_NOFOLLOW)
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
        or not (os.path.isabs(transcript) or ntpath.isabs(transcript))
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


def strip_caller_model(suffix: str, normalized: dict) -> bool:
    """Remove caller-supplied model fields from a normalized knowledge call."""
    target = _target(suffix, normalized)
    return False if target is None else _strip(target)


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
    fd = _subagent_fd(transcript, agent_id)
    if fd is None:
        # Not established to be a subagent (another in-process agent also
        # carries agent_id): no scope mark, and no model from the driver's file.
        return None, None
    scope = {"execution_scope": "subagent"}
    agent_type = _identifier(data.get("agent_type"), 64)
    if agent_type:
        scope["subagent_type"] = agent_type
    if tool_use_id is None:
        os.close(fd)
        return None, scope
    return _model_in(fd, tool_use_id), scope


def stamp_write_model(data: dict, suffix: str, normalized: dict) -> bool:
    """Stamp a normalized knowledge call in place; True if it changed.

    Caller model fields are removed before the lookup runs, and a failed
    lookup only means no stamp: the removal stands either way.
    """
    target = _target(suffix, normalized)
    if target is None:
        return False
    changed = _strip(target)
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
