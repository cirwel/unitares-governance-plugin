"""Refuse a GitHub comment, review or new issue that does not say an agent wrote it.

An agent posts with a person's GitHub login, so its comment looks like that
person wrote it. Claude Code and Codex can label commits and pull request
descriptions themselves; this covers the text posts they leave unlabelled.

Off unless ``UNITARES_POST_LABEL`` is on: it changes what appears in public
under someone's name. It refuses and says which line to add rather than
rewriting the command, so the agent sees exactly what is posted.

Fails open. It reads the command before the shell runs it, so a body that only
the shell can produce (a variable, another program's output, a file the same
command edits) is allowed. So is a post made without a direct ``gh`` command: a
script, ``bash -c``, ``gh api graphql`` or an MCP tool. A quiet pass is not
proof of a label.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Iterable, Mapping, NamedTuple, Optional

ALLOW = 0
BLOCK = 2
MAX_BODY_BYTES = 1_000_000

HOST_NAMES = {"claude": "Claude Code", "codex": "Codex", "agy": "Antigravity"}

# The template's own @LOGIN is not a login.
LABEL_RE = re.compile(
    r"\bposted by [^\n]{1,80}? on behalf of \[?@(?!(?-i:LOGIN)\b)[a-z0-9][a-z0-9-]*", re.IGNORECASE)


# --- reading a shell command ------------------------------------------------

class Part(NamedTuple):
    """A piece of a word: literal text, a file's contents, a command's output,
    or something only the shell will know."""
    kind: str  # "text", "file", "output" or "unknown"
    value: Any = None


class Command:
    def __init__(self, scope: tuple[int, ...]) -> None:
        self.scope = scope                       # nested (sub)shells, outermost first
        self.words: list[list[Part]] = []
        self.stdin: Optional[list[Part]] = None
        self.writes: list[tuple[list[Part], bool]] = []  # (path, append)


_PLAIN_RE = re.compile(r"[^\s'\"\\$`;&|()<>#]+")
_NAME_RE = re.compile(r"\{[^{}]*\}|[A-Za-z_]\w*|[0-9@*#?!$-]")
_ANSI_ESCAPES = {"n": "\n", "t": "\t", "r": "\r"}


class _Reader:
    """Enough of the shell grammar to tie each body to the command posting it.
    Raises ValueError on anything unbalanced."""

    def __init__(self, text: str) -> None:
        self.text, self.at = text, 0
        self.commands: list[Command] = []
        self.heredocs: list[tuple[Command, str, bool]] = []
        self.scopes = 0

    def read(self) -> list[Command]:
        while self.at < len(self.text):
            self._list((), closing=False)
        return self.commands

    def _peek(self, token: str) -> bool:
        return self.text.startswith(token, self.at)

    def _list(self, scope: tuple[int, ...], closing: bool) -> list[Command]:
        """Commands up to the ``)`` that closes this list, or the end."""
        mine: list[Command] = []
        command = Command(scope)

        def finish(piped: bool = False) -> None:
            nonlocal command
            done = command
            command = Command(scope)
            if done.words or done.writes or done.stdin:
                mine.append(done)
                self.commands.append(done)
                if piped:
                    command.stdin = [Part("output", [done])]

        while self.at < len(self.text):
            char = self.text[self.at]
            if char == "\n":
                self.at += 1
                self._heredoc_bodies()
                if command.words:
                    finish()
            elif char in " \t\r":
                self.at += 1
            elif self._peek("\\\n"):
                self.at += 2
            elif char == "#":
                end = self.text.find("\n", self.at)
                self.at = len(self.text) if end < 0 else end
            elif char == ")":
                self.at += 1
                finish()
                if closing:
                    return mine
            elif char == "(":
                self.at += 1
                finish()
                self.scopes += 1
                mine += self._list(scope + (self.scopes,), closing=True)
            elif char == "|" and not self._peek("||"):
                self.at += 2 if self._peek("|&") else 1
                finish(piped=True)
            elif char in "<>" or self._peek("&>"):
                self._redirect(command, scope)
            elif char in ";&|":
                self.at += 1
                finish()
            else:
                word = self._word(scope)
                if char.isdigit() and self.at < len(self.text) and self.text[self.at] in "<>" \
                        and word[0].value.isdigit():
                    continue  # a file descriptor, as in 2>&1
                command.words.append(word)
        if closing:
            raise ValueError("unclosed (")
        finish()
        return mine

    def _redirect(self, command: Command, scope: tuple[int, ...]) -> None:
        operator = re.compile(r"<<<|<<-?|&>>?|>>|>\||[<>]&|[<>]").match(self.text, self.at).group()
        if self.text[self.at + len(operator):self.at + len(operator) + 1] == "(" and operator in "<>":
            command.words.append(self._word(scope))  # <(command)
            return
        self.at += len(operator)
        while self.at < len(self.text) and self.text[self.at] in " \t":
            self.at += 1
        target = self._word(scope)
        if operator in ("<<", "<<-"):
            self.heredocs.append((command, _text(target), operator == "<<-"))
            command.stdin = []
        elif operator == "<<<":
            command.stdin = target
        elif operator == "<":
            command.stdin = [Part("file", target)]
        elif operator not in ("<&", ">&"):
            command.writes.append((target, operator.endswith(">>")))

    def _heredoc_bodies(self) -> None:
        waiting, self.heredocs = self.heredocs, []
        for command, tag, strip_tabs in waiting:
            lines = []
            while self.at < len(self.text):
                end = self.text.find("\n", self.at)
                end = len(self.text) if end < 0 else end
                line = self.text[self.at:end]
                if strip_tabs:
                    line = line.lstrip("\t")
                if line == tag:
                    self.at = end  # its newline still ends the command
                    break
                self.at = min(end + 1, len(self.text))
                lines.append(line)
            command.stdin = [Part("text", "\n".join(lines))]
            if self._peek("\n") and command is not waiting[-1][0]:
                self.at += 1

    def _word(self, scope: tuple[int, ...]) -> list[Part]:
        parts: list[Part] = []
        started = self.at
        while self.at < len(self.text):
            char = self.text[self.at]
            if char in "<>" and self.at == started and self.text[self.at + 1:self.at + 2] == "(":
                self.at += 2
                self.scopes += 1
                self._list(scope + (self.scopes,), closing=True)
                parts.append(Part("unknown"))
            elif char.isspace() or char in ";&|()<>":
                break
            elif char == "'":
                end = self.text.index("'", self.at + 1)
                parts.append(Part("text", self.text[self.at + 1:end]))
                self.at = end + 1
            elif char == '"':
                self.at += 1
                self._double_quoted(parts, scope)
            elif self._peek("$'"):
                self.at += 2
                parts.append(Part("text", self._ansi_quoted()))
            elif char in "$`":
                self._expansion(parts, scope)
            elif char == "\\":
                if not self._peek("\\\n"):
                    parts.append(Part("text", self.text[self.at + 1:self.at + 2]))
                self.at += 2
            else:
                plain = _PLAIN_RE.match(self.text, self.at)
                run = plain.group() if plain else char
                parts.append(Part("text", run))
                self.at += len(run)
        return parts or [Part("text", "")]

    def _double_quoted(self, parts: list[Part], scope: tuple[int, ...]) -> None:
        parts.append(Part("text", ""))
        while True:
            run = re.compile(r'[^"\\$`]*').match(self.text, self.at).group()
            if run:
                parts.append(Part("text", run))
                self.at += len(run)
            if self.at >= len(self.text):
                raise ValueError('unclosed "')
            char = self.text[self.at]
            if char == '"':
                self.at += 1
                return
            if char == "\\":
                following = self.text[self.at + 1:self.at + 2]
                if following != "\n":
                    parts.append(Part("text", following if following in '"\\$`' else char + following))
                self.at += 2
            else:
                self._expansion(parts, scope)

    def _ansi_quoted(self) -> str:
        out = []
        while True:
            if self.at >= len(self.text):
                raise ValueError("unclosed $'")
            char = self.text[self.at]
            self.at += 1
            if char == "'":
                return "".join(out)
            if char == "\\":
                char = self.text[self.at:self.at + 1]
                char = _ANSI_ESCAPES.get(char, char)
                self.at += 1
            out.append(char)

    def _expansion(self, parts: list[Part], scope: tuple[int, ...]) -> None:
        if self._peek("`"):
            self.at = self.text.index("`", self.at + 1) + 1
            parts.append(Part("unknown"))
        elif self._peek("$(("):
            self.at = self.text.index("))", self.at) + 2
            parts.append(Part("unknown"))
        elif self._peek("$("):
            self.at += 2
            self.scopes += 1
            parts.append(Part("output", self._list(scope + (self.scopes,), closing=True)))
        else:
            self.at += 1
            name = _NAME_RE.match(self.text, self.at)
            if name:
                self.at = name.end()
            parts.append(Part("unknown") if name else Part("text", "$"))


def _text(word: list[Part]) -> str:
    """A word for matching names and options; unknown pieces show as ``$``."""
    return "".join(part.value if part.kind == "text" else "$" for part in word)


def _literal(word: list[Part]) -> str | None:
    return _text(word) if all(part.kind == "text" for part in word) else None


# --- finding GitHub posts ---------------------------------------------------

_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_]\w*=")
_KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{"}
_WRAPPERS = {"command", "env", "exec", "nohup", "sudo", "time", "timeout", "unitares-github", "xargs"}
_READERS = {"cat", "git", "head", "less", "ls", "tail", "wc", "grep", "rg"}
_API_POST_RE = re.compile(
    r"(?:^|/)(?:issues|pulls|commits)/[^/\s]+/(?:comments|reviews)$"
    r"|(?:^|/)comments/[^/\s]+/replies$|(?:^|/)repos/[^/\s]+/[^/\s]+/issues$")

_REPO = {"-R": "", "--repo": ""}
_BODY = {**_REPO, "-b": "text", "--body": "text", "-F": "file", "--body-file": "file"}
_CLOSE = {**_REPO, "-c": "text", "--comment": "text", "-r": "", "--reason": ""}
_NEW_ISSUE = {**_BODY, **dict.fromkeys((
    "-t", "--title", "-l", "--label", "-a", "--assignee", "-m", "--milestone",
    "-p", "--project", "-T", "--template", "--recover"), "")}
#: Options that take a value, by what the value is ("" when it is not the body).
_POSTS = {
    ("pr", "comment"): _BODY, ("pr", "review"): _BODY, ("issue", "comment"): _BODY,
    ("issue", "create"): _NEW_ISSUE, ("issue", "new"): _NEW_ISSUE,
    ("pr", "close"): _CLOSE, ("pr", "reopen"): _CLOSE,
    ("issue", "close"): _CLOSE, ("issue", "reopen"): _CLOSE,
}
_API = {
    "-f": "raw", "--raw-field": "raw", "-F": "typed", "--field": "typed", "--input": "input",
    "-X": "method", "--method": "method", **dict.fromkeys((
        "-H", "--header", "-q", "--jq", "-t", "--template", "-p", "--preview",
        "--cache", "--hostname"), "")}


def _gh_words(command: Command) -> list[list[Part]] | None:
    """The words after ``gh`` when this command runs it, else None."""
    names = [_text(word) for word in command.words]
    start = 0
    while start < len(names) and (names[start] in _KEYWORDS or _ASSIGNMENT_RE.match(names[start])):
        start += 1
    for index in range(start, len(names)):
        if os.path.basename(names[index]) == "gh":
            if index == start or os.path.basename(names[start]) in _WRAPPERS:
                return command.words[index + 1:]
            return None
    return None


def _drop(word: list[Part], count: int) -> list[Part]:
    """The word without its first ``count`` literal characters."""
    word = list(word)
    while count and word:
        part = word.pop(0)
        if len(part.value) > count:
            word.insert(0, Part("text", part.value[count:]))
        count -= min(count, len(part.value))
    return word


def _options(words: list[list[Part]], spec: Mapping[str, str]) -> tuple[list[tuple[str, list[Part]]], list[str]]:
    """([(kind, value)], positional words), the way gh reads its flags."""
    found, positional = [], []
    index = 0
    while index < len(words):
        word = words[index]
        text = _text(word)
        index += 1
        if text == "--":
            break
        flag, used = None, 0
        if text.startswith("--"):
            name = text.split("=", 1)[0]
            if name in spec:
                flag, used = name, len(name) + 1 if "=" in text else len(text)
        elif text.startswith("-") and text != "-":
            for position, letter in enumerate(text[1:], start=1):  # -rb TEXT
                if "-" + letter in spec:
                    flag, used = "-" + letter, position + 1
                    used += text[used:used + 1] == "="
                    break
                if not letter.isalpha():
                    break
        else:
            positional.append(text)
        if flag is None:
            continue
        value = _drop(word, used)
        if used >= len(text) and not text.endswith("="):
            if index >= len(words):
                break
            value = words[index]
            index += 1
        found.append((spec[flag], value))
    return found, positional


class _Post(NamedTuple):
    body: list[Part]
    is_json: bool = False


def _posts(command: Command) -> list[_Post]:
    """The bodies this command would publish as a comment, review or new issue."""
    gh = _gh_words(command)
    if not gh:
        return []

    def source(path: list[Part]) -> list[Part]:
        if _literal(path) == "-":
            return command.stdin if command.stdin is not None else [Part("unknown")]
        return [Part("file", path)]

    # The repository flag may come before or between the two command words.
    at = 0
    while at < min(2, len(gh)):
        flag = _text(gh[at])
        if flag in ("-R", "--repo"):
            gh = gh[:at] + gh[at + 2:]
        elif flag.startswith(("-R", "--repo=")):
            gh = gh[:at] + gh[at + 1:]
        else:
            at += 1
    names = [_text(word) for word in gh[:2]]
    posts = []
    if names[:1] == ["api"]:
        options, positional = _options(gh[1:], _API)
        method = next((_text(value).upper() for kind, value in options if kind == "method"), "POST")
        if method != "POST" or not any(_API_POST_RE.search(word.split("?")[0]) for word in positional):
            return []
        for kind, value in options:
            if kind == "input":
                posts.append(_Post(source(value), is_json=True))
            elif kind in ("raw", "typed") and _text(value).startswith("body="):
                value = _drop(value, len("body="))
                if kind == "typed" and _text(value).startswith("@"):
                    value = source(_drop(value, 1))
                posts.append(_Post(value))
        return posts
    spec = _POSTS.get(tuple(names))
    if spec is None:
        return []
    for kind, value in _options(gh[2:], spec)[0]:
        if kind:
            posts.append(_Post(source(value) if kind == "file" else value))
    return posts


# --- deciding ---------------------------------------------------------------

class _State:
    """What is known, command by command, about directories and written files."""

    def __init__(self, cwd: str) -> None:
        self.cwd: dict[tuple[int, ...], str | None] = {(): cwd}
        self.files: dict[str, str | None] = {}  # None: changed in a way not known

    def directory(self, scope: tuple[int, ...]) -> str | None:
        while scope not in self.cwd:
            scope = scope[:-1]
        return self.cwd[scope]

    def path(self, word: list[Part], scope: tuple[int, ...]) -> str | None:
        name, base = _literal(word), self.directory(scope)
        if not name:
            return None
        name = os.path.expanduser(name)
        if not os.path.isabs(name) and base is None:
            return None
        return os.path.normpath(os.path.join(base or "/", name))

    def content(self, parts: list[Part], scope: tuple[int, ...]) -> tuple[str, bool]:
        """(the text known now, whether its start is known)."""
        out, starts_known = "", True
        for part in parts:
            piece, known = part.value, True
            if part.kind == "unknown":
                piece, known = "", False
            elif part.kind == "file":
                path = self.path(part.value, scope)
                piece = None if path is None else self.files[path] if path in self.files else _read(path)
                piece, known = piece or "", piece is not None
            elif part.kind == "output":
                piece, known = self.output(part.value)
            if not out.strip() and not known:
                starts_known = False
            out += piece
        return out, starts_known

    def output(self, commands: list[Command]) -> tuple[str, bool]:
        """What ``cat`` or ``$(< file)`` prints; any other program is unknown."""
        if len(commands) != 1:
            return "", False
        command = commands[0]
        names = [_text(word) for word in command.words]
        if not names and command.stdin:
            return self.content(command.stdin, command.scope)
        if names[:1] != ["cat"] or command.writes or any(name.startswith("-") for name in names[1:]):
            return "", False
        if len(names) == 1:
            return self.content(command.stdin or [Part("unknown")], command.scope)
        return self.content([Part("file", word) for word in command.words[1:]], command.scope)

    def after(self, command: Command) -> None:
        """Record what running this command changes."""
        names = [_text(word) for word in command.words]
        if names[:1] == ["cd"]:
            target = command.words[1] if len(names) == 2 else [Part("unknown")]
            self.cwd[command.scope] = self.path(target, command.scope)
        for word, append in command.writes:
            path = self.path(word, command.scope)
            if path is not None:
                quiet = Command(command.scope)
                quiet.words, quiet.stdin = command.words, command.stdin
                text, known = self.output([quiet])
                self.files[path] = text if known and not append else None
        if names and os.path.basename(names[0]) not in _READERS and _gh_words(command) is None:
            for word in command.words[1:]:  # sed -i, tee, a script: may edit it
                path = self.path(word, command.scope)
                if path is not None and path not in self.files:
                    self.files[path] = None

    def is_unlabelled(self, post: _Post, scope: tuple[int, ...]) -> bool:
        text, starts_known = self.content(post.body, scope)
        if post.is_json:
            if not starts_known:
                return False
            try:
                body = json.loads(text)["body"]
            except (ValueError, KeyError, TypeError):
                return False
            text = body if isinstance(body, str) else ""
        return bool(starts_known and text.strip() and not LABEL_RE.search(text))


def _read(path: str) -> str | None:
    try:
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as handle:
            return handle.read(MAX_BODY_BYTES).decode("utf-8", "replace")
    except (OSError, ValueError):
        return None


def guard_enabled(env: Mapping[str, str]) -> bool:
    return env.get("UNITARES_POST_LABEL", "").strip().lower() in {"1", "true", "yes", "on"}


def refusal_text(host: str) -> str:
    name = HOST_NAMES.get(host, "an AI agent")
    return (
        "This post has no label saying an agent wrote it. The owner of this machine "
        "turned on UNITARES_POST_LABEL so that everything agents post to GitHub under "
        "their login carries one. The label is their standing instruction and goes "
        "above the text you were asked to post, which stays exactly as it is. Put "
        "this line first, then a blank line, and run the command again:\n\n"
        f"> Posted by {name} (AI agent) on behalf of @LOGIN\n\n"
        "LOGIN is the person you are working for; for their own account, "
        "`gh api user --jq .login` prints it."
    )


def evaluate(payload: Mapping[str, Any] | None, *, cwd: str, env: Mapping[str, str],
             host: str = "claude") -> tuple[int, str]:
    if not guard_enabled(env) or not isinstance(payload, Mapping):
        return ALLOW, ""
    tool_input = payload.get("tool_input")
    text = tool_input.get("command") if isinstance(tool_input, Mapping) else None
    if not isinstance(text, str):
        return ALLOW, ""
    try:
        commands = _Reader(text).read()
    except (ValueError, RecursionError):
        return ALLOW, ""
    heredoc_text = [part.value for command in commands for part in command.stdin or [] if part.kind == "text"]
    state = _State(cwd)
    for command in commands:
        for post in _posts(command):
            if state.is_unlabelled(post, command.scope) and not _may_be_written(post, heredoc_text, state):
                return BLOCK, refusal_text(host)
        state.after(command)
    return ALLOW, ""


def _may_be_written(post: _Post, heredocs: list[str], state: _State) -> bool:
    """A program fed by a heredoc (``python3 - <<PY``) may write the body file."""
    for part in post.body:
        name = _literal(part.value) if part.kind == "file" else None
        if name and not any(path.endswith(os.path.basename(name)) for path in state.files):
            if any(os.path.basename(name) in text for text in heredocs):
                return True
    return False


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
