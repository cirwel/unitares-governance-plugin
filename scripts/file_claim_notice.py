#!/usr/bin/env python3
"""Tell an agent that a file it is editing has been claimed by someone else.

Hosts show a PreToolUse note beside the edit's result, so the agent reads it
after its first edit of that file, not before.

``file_claim`` lets any agent say which files it is working on. This helper
asks the server about the files of one edit and prints a notice for claims
held by others. It never blocks: a claim can be the agent's own, made by its
subagent or under an earlier identity, and the hook cannot tell. Every failure
exits 0; the first in a session says that claims could not be checked.

Commands: ``notice`` (one edit, hook payload on stdin; prints what to remember,
then the hook output), ``said`` (remember it, once shown), ``release`` (end the
claims of this session) and ``hint`` (one SessionStart line, /health answer on stdin).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http_auth import (  # noqa: E402
    authorization_safe_urlopen,
    governance_json_headers,
    read_limited_response,
)
from _session_lookup import _extract_slot, load_usable_session_for_hook  # noqa: E402
from edit_hook_event import EditHookPayloadError, normalize_edit_hook  # noqa: E402

DEFAULT_SERVER_URL = "http://localhost:8767"
MAX_PATHS_PER_CALL = 50
MAX_SHOWN = 5
KEEP_SECONDS = 7 * 86400
UNCHECKED = (
    "UNITARES could not check whether another agent has claimed the files you are editing. "
    "This is said once per session; the edit was not held up."
)
HINT = (
    "Files: before a change that takes several edits to files another agent may touch, "
    "call file_claim(action='claim', paths=[absolute paths], reason='...') and release them "
    "when done. Claims inform other agents; they block no edit."
)
# The Codex hook cannot add the session without also approving the call.
HINT_CODEX = HINT.replace("reason='...')", "reason='...', client_session_id='<yours>')")


def enabled() -> bool:
    value = os.environ.get("UNITARES_FILE_CLAIM_NOTICES", "on").strip().lower()
    return value not in ("0", "false", "off", "no")


def _budget() -> float:
    try:
        value = float(os.environ.get("UNITARES_FILE_CLAIM_TIMEOUT_S", "0.8"))
    except ValueError:
        return 0.8
    return value if 0 < value <= 3 else 0.8


def on_disk_path(path: str) -> str:
    """One name per file: links resolved and, on macOS, the case on disk."""
    resolved = os.path.realpath(path)
    try:
        import fcntl

        command = fcntl.F_GETPATH  # macOS only
    except (ImportError, AttributeError):
        return resolved
    missing: list[str] = []
    existing = resolved
    while not os.path.isdir(existing) and not os.path.isfile(existing):
        parent, name = os.path.split(existing)
        if parent == existing:
            return resolved
        missing.insert(0, name)
        existing = parent
    try:
        # O_EVTONLY names the file without asking to read it. Python 3.9 lacks the name.
        fd = os.open(existing, getattr(os, "O_EVTONLY", 0x8000) | os.O_NONBLOCK)
    except OSError:
        return resolved
    try:
        raw = fcntl.fcntl(fd, command, b"\0" * 1024)
        existing = os.fsdecode(raw.split(b"\0", 1)[0]) or existing
    except OSError:
        return resolved
    finally:
        os.close(fd)
    return os.path.join(existing, *missing)


def _post(route: str, body: dict[str, Any], timeout: float) -> Any:
    url = (os.environ.get("UNITARES_SERVER_URL", "").strip() or DEFAULT_SERVER_URL).rstrip("/")
    request = urllib.request.Request(
        f"{url}{route}", data=json.dumps(body).encode("utf-8"), headers=governance_json_headers()
    )
    with authorization_safe_urlopen(request, timeout=timeout) as response:
        return json.loads(read_limited_response(response))


def read_claims(paths: list[str], client_session_id: str, timeout: float) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    for start in range(0, len(paths), MAX_PATHS_PER_CALL):
        body: dict[str, Any] = {"paths": paths[start:start + MAX_PATHS_PER_CALL]}
        if client_session_id:
            body["client_session_id"] = client_session_id
        answer = _post("/v1/file-claims/check", body, timeout)
        result = answer.get("result") if isinstance(answer, dict) else None
        if not isinstance(result, dict) or not answer.get("success") or not isinstance(result.get("claims"), list):
            raise ValueError("the server did not answer about claims")
        found.extend(claim for claim in result["claims"] if isinstance(claim, dict))
    return found


def _others_words(value: object, limit: int) -> str:
    """Text another agent wrote, on one line and cut to length."""
    text = " ".join("".join(c if c.isprintable() else " " for c in str(value or "")).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def describe(claim: dict[str, Any]) -> str:
    path = _others_words(claim.get("path"), 300)
    until = _others_words(claim.get("expires_at"), 40)
    holder = claim.get("holder")
    if not isinstance(holder, dict):
        return f"- {path}: claimed until {until}. This session has no proven identity, so the holder is not shown."
    uuid = _others_words(holder.get("uuid"), 40)
    name = _others_words(holder.get("name"), 60)
    return (
        f"- {path}: claimed by {json.dumps(name, ensure_ascii=False) + ' ' if name else ''}({uuid}) "
        f"until {until}; their reason: {json.dumps(_others_words(claim.get('reason'), 160), ensure_ascii=False)}"
    )


def notice_text(claims: list[dict[str, Any]]) -> str:
    lines = [describe(claim) for claim in claims[:MAX_SHOWN]]
    if len(claims) > MAX_SHOWN:
        lines.append(f"- and {len(claims) - MAX_SHOWN} more")
    return "\n".join([
        "UNITARES: an agent has claimed a file you are editing. The edit was not blocked.",
        *lines,
        "If the claim is yours, a subagent's, or from an earlier identity of yours, carry on. Otherwise "
        "re-read the file and avoid undoing that work, or do something else first.",
    ])


def _key(claim: dict[str, Any]) -> str:
    # Extending a claim moves expires_at, and is not news; a new claim is.
    # Without a proven identity only expires_at tells two claims apart.
    since = claim.get("claimed_at") or claim.get("expires_at")
    holder = claim.get("holder")
    parts = [claim.get("path"), holder.get("uuid") if isinstance(holder, dict) else None, since]
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()[:16]


def _agent_id(payload: str) -> str:
    """The subagent this call came from, if it came from one."""
    try:
        return str(json.loads(payload).get("agent_id") or "").strip()
    except (ValueError, AttributeError):
        return ""


class Said:
    """What this agent was already told, so one claim is one notice.

    A subagent shares the session but not what its driver has read.

    One key per line, only ever appended: two edits at once lose nothing.
    """

    def __init__(self, payload: str) -> None:
        slot = _extract_slot(payload)
        self.path: Optional[Path] = None
        self.keys: list[str] = []
        if not slot:
            return
        digest = hashlib.sha256(slot.encode("utf-8")).hexdigest()[:24]
        agent = _agent_id(payload)
        agent = "-" + hashlib.sha256(agent.encode("utf-8")).hexdigest()[:12] if agent else ""
        self.session_files = f"file-claim-notices-{digest}*.txt"
        self.path = Path.home() / ".unitares" / f"file-claim-notices-{digest}{agent}.txt"
        try:
            self.keys = self.path.read_text(encoding="utf-8").split()
        except (OSError, ValueError):
            pass

    def add(self, keys: list[str]) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(mode=0o700, exist_ok=True)
        if not self.path.exists():
            self._sweep()
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, "".join(f"{key}\n" for key in keys).encode("utf-8"))
        finally:
            os.close(fd)

    def forget(self) -> None:
        """Remove this session's files."""
        if self.path is not None:
            for path in self.path.parent.glob(self.session_files):
                path.unlink(missing_ok=True)

    def _sweep(self) -> None:
        """Remove files left by sessions that never said they ended."""
        for path in self.path.parent.glob("file-claim-notices-*.txt"):
            try:
                if time.time() - path.stat().st_mtime > KEEP_SECONDS:
                    path.unlink()
            except OSError:
                pass  # another session removed it


def within(budget: float, work: Callable[[], Any]) -> Any:
    """Run ``work``, or give up. A socket timeout bounds one read, not the whole call."""
    outcome: dict[str, Any] = {}

    def _run() -> None:
        try:
            outcome["value"] = work()
        except Exception as exc:
            outcome["error"] = exc

    worker = threading.Thread(target=_run, daemon=True)
    worker.start()
    worker.join(budget)
    if "value" not in outcome:
        raise outcome.get("error") or TimeoutError("no answer in time")
    return outcome["value"]


def session_id(payload: str, host: str, workspace: str) -> str:
    """The session this edit is proven to belong to, or nothing."""
    if host == "agy":
        # Its slot file alone can be idle, replaced this turn, or another conversation's.
        from governance_call_inject import _agy_effective_binding

        session, state = _agy_effective_binding(json.loads(payload), payload)
        if state not in ("live", "turn_transcript"):
            return ""
    else:
        session = load_usable_session_for_hook(workspace, payload)
    return str(session.get("client_session_id") or "").strip()


def notice(payload: str, host: str, workspace: str) -> tuple[str, list[str]]:
    """The text to show, and the keys to remember once it has been shown."""
    known: list[Said] = []
    budget = _budget()

    def _ask() -> list[dict[str, Any]]:
        event = normalize_edit_hook(payload, host=host)
        known.append(Said(payload))
        names: list[str] = []
        for path in event.paths:
            absolute = os.path.join(workspace, os.path.expanduser(path))
            # A claim made without the plugin keeps the spelling its agent used.
            names += [os.path.normpath(absolute), on_disk_path(absolute)]
        if not names:
            return []
        return read_claims(list(dict.fromkeys(names)), session_id(payload, host, workspace), budget)

    try:
        # Everything that touches a disk or the network shares the one deadline.
        claims = within(budget, _ask)
    except EditHookPayloadError:
        return "", []
    except Exception:
        # Without a session there is nowhere to remember that this was said.
        if not known or known[0].path is None or "unchecked" in known[0].keys:
            return "", []
        return UNCHECKED, ["unchecked"]
    news = list({
        _key(claim): claim for claim in claims
        if not claim.get("yours") and _key(claim) not in known[0].keys
    }.values())
    # Only what is shown counts as told; the rest comes up with a later edit.
    return (notice_text(news), [_key(claim) for claim in news[:MAX_SHOWN]]) if news else ("", [])


def hook_output(text: str, host: str) -> str:
    if host == "agy":
        # "allow" defers to the normal permission flow; it approves nothing.
        return json.dumps({"decision": "allow", "reason": text})
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}})


def release(payload: str, host: str, workspace: str, budget: float) -> None:
    client_session_id = session_id(payload, host, workspace)
    if client_session_id:
        _post("/v1/tools/call", {
            "name": "file_claim",
            "arguments": {"action": "release", "all": True, "client_session_id": client_session_id},
        }, budget)


def hint(health: str, host: str) -> str:
    """The line, if the server's /health answer lists the claims route."""
    line = HINT_CODEX if host == "codex" else HINT
    return line if json.loads(health)["endpoints"].get("check_file_claims") else ""


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("notice", "said", "release", "hint"))
    parser.add_argument("--host", choices=("claude", "codex", "agy"), default="claude")
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument("--budget", type=float, default=0.6)
    parser.add_argument("--keys", default="")
    args = parser.parse_args(argv)
    output = ""
    try:
        if args.command == "release":
            # Claims outlive the switch that silences notices, so release anyway.
            payload = sys.stdin.read()
            if _agent_id(payload) or os.environ.get("UNITARES_ORCHESTRATED_SUBAGENT") == "1":
                return 0  # the claims may be the driver's, which goes on
            try:
                within(args.budget, lambda: release(payload, args.host, args.workspace, args.budget))
            finally:
                within(0.1, lambda: Said(payload).forget())
        elif args.command == "hint":
            output = hint(sys.stdin.read(), args.host) if enabled() else ""
        elif args.command == "said":
            payload = sys.stdin.read()
            within(args.budget, lambda: Said(payload).add([key for key in args.keys.split(",") if key]))
        elif enabled():
            text, keys = notice(sys.stdin.read(), args.host, args.workspace)
            if text:
                output = ",".join(keys) + "\n" + hook_output(text, args.host)
    except Exception:
        output = ""
    if output:
        print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
