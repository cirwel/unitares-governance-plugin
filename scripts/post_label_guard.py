"""Refuse a GitHub comment, review or new issue that does not say an agent wrote it.

An agent posts with a person's GitHub login, so its comment looks like that
person wrote it. Claude Code and Codex can label commits and pull request
descriptions themselves; this covers the text posts they leave unlabelled.

Off unless ``UNITARES_POST_LABEL`` is on: it changes what appears in public
under someone's name. It refuses and says which line to add rather than
rewriting the command, so the agent sees exactly what is posted.

Fails open. A body it cannot read before the shell runs (a variable, a pipe, a
missing file) is allowed, as are posts made any other way than a direct ``gh``
command, such as a script or an MCP tool. A quiet pass is not proof of a label.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys
from typing import Any, Iterable, Mapping

ALLOW = 0
BLOCK = 2
MAX_BODY_BYTES = 1_000_000

HOST_NAMES = {"claude": "Claude Code", "codex": "Codex", "agy": "Antigravity"}

LABEL_RE = re.compile(r"\bposted by [^\n]{1,80}? on behalf of \[?@[a-z0-9][a-z0-9-]*", re.IGNORECASE)
_HEREDOC_RE = re.compile(
    r"<<(?P<dash>-?)[ \t]*(?P<quote>['\"]?)(?P<tag>\w+)(?P=quote)(?P<rest>[^\n]*)\n"
    r"(?P<body>.*?)^[ \t]*(?P=tag)[ \t]*(?=\)|;|$)", re.DOTALL | re.MULTILINE)
_CAT_RE = re.compile(r"^\$\((?:cat\s+|<\s*)([^\s$`<>|;&()]+)\s*\)$")
_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_]\w*=")
_API_POST_RE = re.compile(
    r"(?:^|/)(?:issues|pulls|commits)/[^/\s]+/(?:comments|reviews)$"
    r"|(?:^|/)comments/[^/\s]+/replies$|^/?repos/[^/\s]+/[^/\s]+/issues$")
_POSTS = {("pr", "comment"), ("pr", "review"), ("issue", "comment"), ("issue", "create"), ("issue", "new")}
_WRAPPERS = {"command", "env", "exec", "sudo", "time", "timeout", "unitares-github"}
_SEPARATORS = set(";&|()\n")


def guard_enabled(env: Mapping[str, str]) -> bool:
    return env.get("UNITARES_POST_LABEL", "").strip().lower() in {"1", "true", "yes", "on"}


def _commands(command: str) -> tuple[list[list[str]], list[str]]:
    """(simple commands as words, heredoc bodies)."""
    heredocs: list[str] = []

    def lift(match: re.Match[str]) -> str:
        heredocs.append(match.group("body"))
        return match.group("rest") + "\n"

    text = _HEREDOC_RE.sub(lift, command).replace("\\\n", " ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=";&|()\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    commands: list[list[str]] = [[]]
    for word in lexer:
        if word and set(word) <= _SEPARATORS:
            commands.append([])
        else:
            commands[-1].append(word)
    return commands, heredocs


def _gh_words(words: list[str]) -> list[str] | None:
    """The words after ``gh`` when this command runs it, else None."""
    start = 0
    while start < len(words) and _ASSIGNMENT_RE.match(words[start]):
        start += 1
    if start == len(words):
        return None
    for index in range(start, len(words)):
        if os.path.basename(words[index]) == "gh":
            if index == start or os.path.basename(words[start]) in _WRAPPERS:
                return words[index + 1:]
            return None
    return None


def _options(words: list[str], names: Mapping[str, str]) -> list[tuple[str, str]]:
    """(kind, value) for each named option, in ``--x v``, ``--x=v`` and ``-xv`` form."""
    found = []
    index = 0
    while index < len(words):
        word = words[index]
        name, equals, value = word.partition("=")
        if word in names:
            if index + 1 < len(words):
                found.append((names[word], words[index + 1]))
            index += 2
            continue
        if equals and name in names and name.startswith("--"):
            found.append((names[name], value))
        elif len(word) > 2 and word[0] == "-" and word[1] != "-" and word[:2] in names:
            found.append((names[word[:2]], word[2:].removeprefix("=")))
        index += 1
    return found


def _bodies(gh: list[str]) -> list[tuple[str, str]]:
    """[("text" | "file", value)] for the body of a post, or [] when not one."""
    if gh and gh[0] == "api":
        if not any(_API_POST_RE.search(word.split("?")[0]) for word in gh[1:] if not word.startswith("-")):
            return []
        bodies = []
        for kind, value in _options(gh[1:], {
                "-f": "raw", "--raw-field": "raw", "-F": "typed", "--field": "typed", "--input": "input"}):
            if kind == "input":
                bodies.append(("file", value))
            elif value.startswith("body="):
                value = value[len("body="):]
                bodies.append(("file", value[1:]) if kind == "typed" and value.startswith("@") else ("text", value))
        return bodies
    words = list(gh)
    while words and words[0] in ("-R", "--repo"):
        words = words[2:]
    if tuple(words[:2]) not in _POSTS:
        return []
    return _options(words[2:], {"-b": "text", "--body": "text", "-F": "file", "--body-file": "file"})


def _read(path: str, cwd: str) -> str | None:
    try:
        full = os.path.join(cwd, os.path.expanduser(path))
        if not os.path.isfile(full):
            return None
        with open(full, "rb") as handle:
            return handle.read(MAX_BODY_BYTES).decode("utf-8", "replace")
    except (OSError, ValueError):
        return None


def _is_labelled(kind: str, value: str, heredocs: list[str], cwd: str) -> bool | None:
    """Whether this body carries the label, or None when it cannot be read yet."""
    if kind == "text":
        shell_read = _CAT_RE.match(value.strip())
        if shell_read:
            kind, value = "file", shell_read.group(1)
        elif LABEL_RE.search(value):
            return True
        elif not value.strip():
            return None
        elif not re.match(r"^\s*(\$|`)", value):
            return False
    # What this same command writes is newer than anything already on disk.
    if heredocs:
        return any(LABEL_RE.search(body) for body in heredocs)
    if kind == "text" or value == "-":
        return None
    body = _read(value, cwd)
    return None if body is None else bool(LABEL_RE.search(body))


def _directory(commands: list[list[str]], cwd: str) -> str:
    """Where the command will run: it is read before its own ``cd`` happens."""
    for words in commands:
        if len(words) == 2 and words[0] == "cd":
            cwd = os.path.join(cwd, os.path.expanduser(words[1]))
        if _gh_words(words) is not None:
            break
    return cwd


def refusal_text(host: str) -> str:
    name = HOST_NAMES.get(host, "an AI agent")
    return (
        "UNITARES: this would appear on GitHub as if the account's owner wrote it. "
        "This machine's settings (UNITARES_POST_LABEL) ask for a label on every "
        "agent post, so add it without asking, even to text you were given word "
        "for word; leave the rest unchanged. Make this the first line of the body, "
        "with a blank line after it, then run the command again:\n\n"
        f"> Posted by {name} (AI agent) on behalf of @LOGIN\n\n"
        "LOGIN is the person you are working for; for their own account, "
        "`gh api user --jq .login` prints it."
    )


def evaluate(payload: Mapping[str, Any] | None, *, cwd: str, env: Mapping[str, str],
             host: str = "claude") -> tuple[int, str]:
    if not guard_enabled(env) or not isinstance(payload, Mapping):
        return ALLOW, ""
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, Mapping) else None
    if not isinstance(command, str):
        return ALLOW, ""
    try:
        commands, heredocs = _commands(command)
    except ValueError:  # unbalanced quoting, for instance in a shell comment
        return ALLOW, ""
    where = _directory(commands, cwd)
    for words in commands:
        for kind, value in _bodies(_gh_words(words) or []):
            if _is_labelled(kind, value, heredocs, where) is False:
                return BLOCK, refusal_text(host)
    return ALLOW, ""


def main(argv: Iterable[str] | None = None, stdin_text: str | None = None) -> int:
    parser = argparse.ArgumentParser(prog="post_label_guard")
    parser.add_argument("--workspace", default=None)
    parser.add_argument("--host", default="claude")
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        payload = json.loads(stdin_text if stdin_text is not None else sys.stdin.read())
    except ValueError:
        return ALLOW
    cwd = args.workspace or os.getcwd()
    code, message = evaluate(payload, cwd=cwd, env=os.environ, host=args.host)
    if message:
        sys.stderr.write(message + "\n")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
