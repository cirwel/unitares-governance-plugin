"""Refuse a GitHub comment, review or new issue that does not say an agent wrote it.

An agent posts with a person's GitHub login, so its comment looks like that
person wrote it. Claude Code and Codex can label commits and pull request
descriptions themselves; this covers the text posts they leave unlabelled.

Off unless ``UNITARES_POST_LABEL`` is on: it changes what appears in public
under someone's name. It refuses and says which line to add rather than
rewriting the command, so the agent sees exactly what is posted.

Fails open. It reads the command before the shell runs it, so it allows a body
whose first or last line starts with something only the shell can produce (a
variable, another program's output) and a file the same command edits. It also
allows a post made without a direct ``gh`` command (a script, ``bash -c``,
``gh api graphql``, an MCP tool) and inline review comments given to ``gh api``
as ``comments[][body]`` fields. A quiet pass is not proof of a label.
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

# On the first or last line, naming an AI, agent or bot. The template's own
# @LOGIN is not a login; UNKNOWN stands for one the shell will fill in.
UNKNOWN = "\0"
LABEL_RE = re.compile(
    r"\W{0,20}(?:sub\W{0,20})?posted by "  # after any > * _ <sub>
    r"(?P<author>.{1,80}?) on behalf of "
    r"\[?@(?:\0|(?!(?-i:LOGIN)\b)[a-z0-9])", re.IGNORECASE)
_AGENT_RE = re.compile(r"\b(?:ai|agent|bot)\b", re.IGNORECASE)
_MAY_BE_LABEL_RE = re.compile(r"[^\w\0]*\0")  # starts with something unknown
_HTML_COMMENT_RE = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)


def _is_label(line: str) -> bool:
    match = LABEL_RE.match(line)
    return bool(match and " on behalf of " not in match["author"] and _AGENT_RE.search(match["author"]))


def is_unlabelled(text: str) -> bool:
    """True when the text is certain to be posted without a label."""
    lines = [line for line in _HTML_COMMENT_RE.sub("", text).splitlines() if line.strip()]
    return bool(lines) and not any(
        _is_label(line) or _MAY_BE_LABEL_RE.match(line) for line in (lines[0], lines[-1]))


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
        self.piped = False
        self.writes: list[tuple[list[Part], bool]] = []  # (path, whether it gets exactly stdout)


_BLANK = " \t\r\n"  # what separates words; other Unicode spaces are ordinary text
_PLAIN_RE = re.compile(r"[^ \t\r\n'\"\\$`;&|()<>#]+")
_HEREDOC_EXPANSION_RE = re.compile(r"\\[$`\\]|\$\([^)]{0,999}\)|\$\{[^}]{0,999}\}|\$[A-Za-z_0-9@*#?!]\w*|`[^`]{0,999}`")
_NAME_RE = re.compile(r"\{[^{}]*\}|[A-Za-z_]\w*|[0-9@*#?!$-]")
_ANSI_ESCAPES = {"n": "\n", "t": "\t", "r": "\r"}


class _Reader:
    """Enough of the shell grammar to tie each body to the command posting it.
    Raises ValueError on anything unbalanced."""

    def __init__(self, text: str) -> None:
        self.text, self.at = text, 0
        self.commands: list[Command] = []
        self.heredocs: list[tuple[Command, str, bool, bool]] = []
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
                    command.piped = True

        while self.at < len(self.text):
            char = self.text[self.at]
            if char == "\n":
                self.at += 1
                self._heredoc_bodies()
                if command.words or not command.piped:  # a line may end after |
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
                self._redirect(command, scope, "")
            elif char in ";&|":
                self.at += 1
                finish()
            else:
                word = self._word(scope)
                if char.isdigit() and self.at < len(self.text) and self.text[self.at] in "<>" \
                        and word[0].value.isdigit():
                    self._redirect(command, scope, word[0].value)  # as in 2>&1
                    continue
                command.words.append(word)
        if closing:
            raise ValueError("unclosed (")
        finish()
        return mine

    def _redirect(self, command: Command, scope: tuple[int, ...], descriptor: str) -> None:
        operator = re.compile(r"<<<|<<-?|&>>?|>>|>\||[<>]&|[<>]").match(self.text, self.at).group()
        if self.text[self.at + len(operator):self.at + len(operator) + 1] == "(" and operator in "<>":
            command.words.append(self._word(scope))  # <(command)
            return
        self.at += len(operator)
        while self.at < len(self.text) and self.text[self.at] in " \t":
            self.at += 1
        start = self.at
        target = self._word(scope)
        if operator[0] == "<" and descriptor not in ("", "0"):
            command = Command(scope)  # not its standard input; read and ignored
        if operator in ("<<", "<<-"):
            quoted = any(mark in self.text[start:self.at] for mark in "'\"\\")
            self.heredocs.append((command, _text(target), operator == "<<-", quoted))
            command.stdin = []
        elif operator == "<<<":
            command.stdin = target
        elif operator == "<":
            command.stdin = [Part("file", target)]
        elif operator not in ("<&", ">&"):
            command.writes.append((target, operator in (">", ">|") and descriptor in ("", "1")))

    def _heredoc_bodies(self) -> None:
        waiting, self.heredocs = self.heredocs, []
        for index, (command, tag, strip_tabs, quoted) in enumerate(waiting, start=1):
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
            body = "\n".join(lines)
            command.stdin = [Part("text", body)] if quoted else _expanded(body)
            if self._peek("\n") and index < len(waiting):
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
            elif char in _BLANK or char in ";&|()<>":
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


def _expanded(body: str) -> list[Part]:
    """An unquoted heredoc, in which the shell still fills in variables."""
    parts, at = [], 0
    for match in _HEREDOC_EXPANSION_RE.finditer(body):
        parts.append(Part("text", body[at:match.start()]))
        escaped = match.group().startswith("\\")
        parts.append(Part("text", match.group()[1:]) if escaped else Part("unknown"))
        at = match.end()
    return [part for part in parts if part.value != ""] + [Part("text", body[at:])]


def _text(word: list[Part]) -> str:
    """A word for matching names and options; unknown pieces show as ``$``."""
    return "".join(part.value if part.kind == "text" else "$" for part in word)


def _literal(word: list[Part]) -> str | None:
    return _text(word) if all(part.kind == "text" for part in word) else None


# --- finding GitHub posts ---------------------------------------------------

_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_]\w*=")
_KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{"}
_WRAPPERS = {"command", "env", "exec", "nohup", "sudo", "time", "timeout", "unitares-github", "xargs"}
#: Programs that never write a file they are given by name.
_READERS = {"cat", "cd", "diff", "echo", "file", "git", "grep", "head", "less", "ls", "printf",
            "popd", "pushd", "rg", "stat", "tail", "test", "wc", "[", "[["}
_API_POST_RE = re.compile(
    r"(?:^|/)(?:issues|pulls|commits)/[^/\s]+/(?:comments|reviews)$"
    r"|(?:^|/)comments/[^/\s]+/replies$|(?:^|/)reviews/[^/\s]+/events$|(?:^|/)repos/[^/\s]+/[^/\s]+/issues$")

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


def _program(names: list[str]) -> int:
    """Where the program name is, after shell keywords and assignments."""
    start = 0
    while start < len(names) and (names[start] in _KEYWORDS or _ASSIGNMENT_RE.match(names[start])):
        start += 1
    return start


def _gh_words(command: Command) -> list[list[Part]] | None:
    """The words after ``gh`` when this command runs it, else None."""
    names = [_text(word) for word in command.words]
    start = _program(names)
    for index in range(start, len(names)):
        if os.path.basename(names[index]) == "gh":
            return command.words[index + 1:]
        program = os.path.basename(names[index])
        if program in _READERS or index == start and program not in _WRAPPERS:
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
            positional += map(_text, words[index:])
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
        self.programs: list[str] = []  # what the programs run so far were told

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

    def content(self, parts: list[Part], scope: tuple[int, ...]) -> str:
        """The text as far as it is known now, with UNKNOWN for the rest."""
        out = []
        for part in parts:
            piece = part.value
            if part.kind == "unknown":
                piece = UNKNOWN
            elif part.kind == "file":
                path = self.path(part.value, scope)
                piece = None if path is None else self._file(path)
            elif part.kind == "output":
                piece = self.output(part.value)
            out.append(UNKNOWN if piece is None else piece)
        return "".join(out)

    def _file(self, path: str) -> str | None:
        if path in self.files:
            return self.files[path]
        if any(os.path.basename(path) in told for told in self.programs):
            return None
        return _read(path)

    def output(self, commands: list[Command]) -> str:
        """What ``cat`` or ``$(< file)`` prints; any other program is unknown."""
        if len(commands) != 1:
            return UNKNOWN
        command = commands[0]
        names = [_text(word) for word in command.words]
        if any(gets_stdout for _, gets_stdout in command.writes):
            return UNKNOWN
        if not names or names == ["cat"]:
            return self.content(command.stdin or [Part("unknown")], command.scope)
        if names[0] != "cat" or any(name.startswith("-") for name in names):
            return UNKNOWN
        return self.content([Part("file", word) for word in command.words[1:]], command.scope)

    def after(self, command: Command) -> None:
        """Record what running this command changes."""
        names = [_text(word) for word in command.words]
        start = _program(names)
        if names[start:start + 1] in (["cd"], ["pushd"], ["popd"]):
            plain = names[start] != "popd" and len(names) == start + 2 and names[-1][:1] not in ("-", "+")
            self.cwd[command.scope] = self.path(command.words[-1], command.scope) if plain else None
        if start < len(names) and os.path.basename(names[start]) not in _READERS and _gh_words(command) is None:
            # sed -i, tee, a script, python3 - <<PY: may write any file it names.
            told = [*names[start + 1:], *(part.value for part in command.stdin or [] if part.kind == "text")]
            self.programs += told
            for path in self.files:
                if any(os.path.basename(path) in text for text in told):
                    self.files[path] = None
        for word, gets_stdout in command.writes:
            path = self.path(word, command.scope)
            if path is not None:
                written = command.stdin if names == ["cat"] and gets_stdout else None
                literal = written and all(part.kind == "text" for part in written)
                self.files[path] = _text(written) if literal else None

    def is_unlabelled(self, post: _Post, scope: tuple[int, ...]) -> bool:
        text = self.content(post.body, scope)
        if not post.is_json:
            return is_unlabelled(text)
        try:
            request = json.loads(text)  # UNKNOWN is not valid JSON: allowed
        except ValueError:
            return False
        if not isinstance(request, dict):
            return False
        # One label covers a review: its inline comments are shown with it.
        comments = request.get("comments")
        texts = [request, *(comments if isinstance(comments, list) else [])]
        texts = [item.get("body") for item in texts if isinstance(item, dict)]
        texts = [body for body in texts if isinstance(body, str) and body.strip()]
        return bool(texts) and all(map(is_unlabelled, texts))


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
    if not any(map(_posts, commands)):
        return ALLOW, ""
    state = _State(cwd)
    for command in commands:
        if any(state.is_unlabelled(post, command.scope) for post in _posts(command)):
            return BLOCK, refusal_text(host)
        state.after(command)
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
