"""Hooks start Python isolated, so neither the project nor the client's environment loads code into a hook's Python (#699).

A plain `python3 -c` or `python3 -` puts the working directory first on
sys.path, and a hook's working directory is the user's project: a `json.py`
in a cloned repository or a checked-out branch ran inside the hooks. A plain
`python3` also loads modules from an inherited PYTHONPATH (a `sitecustomize`
among them) and from user site-packages. `python3 -I` loads none of these and
ignores every PYTHON* variable. `hooks/run-hook.cmd` cannot do this for the
hooks: hooks run /usr/bin/python3, which on macOS is 3.9, and there is no
PYTHONSAFEPATH before 3.11.

Under -I a script's own directory is not on sys.path either, so each script a
hook launches that imports a sibling from `scripts/` puts that directory on
sys.path itself before the first such import.
"""

from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "hooks"
SCRIPTS = ROOT / "scripts"
# Entry points that run hooks: the plugin's own, and the opt-in hooks plugin's runner.
ENTRY_FILES = sorted(p for p in HOOKS.iterdir() if p.is_file() and p.suffix != ".json") + [
    ROOT / "plugins" / "unitares-hooks" / "runner" / "run-hook"
]

# A launch is `python3` followed by anything an argument can start with: a
# flag (`-c`, `-`, `-m`, `-u`, ...), a quoted or variable script path, a bare
# path or `*.py` name, a heredoc or redirect from input, a line continuation,
# or nothing at all (the end of a pipeline line). It is isolated only when the
# first argument is `-I`. `command -v python3 >/dev/null` and prose such as
# "python3 is missing" are not launches.
LAUNCH = re.compile(
    r"""(?<![\w.-])python3"""
    r"""(?:[ \t]+(?!-I\b)(?=[-"'$/.~<\\]|[\w./-]*\.py\b)|[ \t]*<|[ \t]*$)"""
)
ISOLATED = re.compile(r"""(?<![\w.-])python3[ \t]+-I\b""")
COMMENT = re.compile(r"^[ \t]*#")


def _plain_launches(text: str) -> list[int]:
    """1-based line numbers of python3 launches that lack -I."""
    return [
        number
        for number, line in enumerate(text.split("\n"), 1)
        if not COMMENT.match(line) and LAUNCH.search(line)
    ]


@pytest.mark.parametrize(
    "line",
    [
        'python3 "${OBSERVER}" --workspace "${PWD}"',
        '  SLOT=$(printf x | python3 "${SLOT_HELPER}" 2>/dev/null || true)',
        'FIRE=$(python3 -c "import json; print(1)")',
        "  CACHE_MTIME=$(python3 - \"${WORKSPACE_CACHE}\" <<'PY' 2>/dev/null || echo 0",
        '    exec python3 "$REPORTER" run',
        "  | python3 -c '",
        "  | python3 -",
        '/usr/bin/python3 "$X"',
        'python3 -E "${HELPER}"',
        'python3 -u "${HELPER}"',
        "python3 -m json.tool",
        "python3 <<'PY'",
        "python3<<'PY'",
        "python3 /path/to/script.py",
        "python3 scripts/checkin.py --flag",
        "python3 ~/bin/x.py",
        "  | python3",
        "python3 \\",
    ],
)
def test_scanner_flags_a_plain_launch(line: str) -> None:
    assert _plain_launches(line) == [1]


@pytest.mark.parametrize(
    "line",
    [
        'python3 -I "${OBSERVER}" --workspace "${PWD}"',
        "  | python3 -I -c '",
        "CACHE_MTIME=$(python3 -I - \"${WORKSPACE_CACHE}\" <<'PY'",
        "if command -v python3 >/dev/null 2>&1; then",
        '  _missing_runtime "python3 is missing"',
        '# python3 "${HELPER}" is not run here',
        "      # `cmd | python3 - <<'PY' ... PY` is broken",
        'python3 -I -E "${HELPER}"',
        "python3 -I <<'PY'",
        "  command -v python3 >/dev/null 2>&1 || return 0",
        'echo "needs python3, git and bash"',
    ],
)
def test_scanner_passes_isolated_launches_and_prose(line: str) -> None:
    assert _plain_launches(line) == []


def test_every_hook_python_launch_is_isolated() -> None:
    plain = {
        str(path.relative_to(ROOT)): lines
        for path in ENTRY_FILES
        if (lines := _plain_launches(path.read_text()))
    }
    assert plain == {}, f"python3 launches without -I (file: lines): {plain}"
    isolated = sum(
        len(ISOLATED.findall(line))
        for path in ENTRY_FILES
        for line in path.read_text().split("\n")
        if not COMMENT.match(line)
    )
    # The scan must be reading the launches, not silently matching nothing.
    assert isolated > 0


CACHE_FLAG = '-X pycache_prefix="${UNITARES_PYCACHE_PREFIX-}"'
LAUNCHERS = [HOOKS / "run-hook.cmd", ROOT / "plugins" / "unitares-hooks" / "runner" / "run-hook"]


def test_every_isolated_launch_keeps_the_bytecode_cache() -> None:
    """-I turns off Apple's bytecode cache, and hooks ran about twice as slowly
    without it; each launch points it back (the reason is in hooks/run-hook.cmd)."""
    missing: dict[str, list[int]] = {}
    for path in ENTRY_FILES:
        for number, line in enumerate(path.read_text().split("\n"), 1):
            if COMMENT.match(line):
                continue
            for match in ISOLATED.finditer(line):
                if not line[match.end():].startswith(" " + CACHE_FLAG):
                    missing.setdefault(str(path.relative_to(ROOT)), []).append(number)
    assert missing == {}, f"python3 -I without {CACHE_FLAG} (file: lines): {missing}"


@pytest.mark.parametrize("launcher", LAUNCHERS, ids=lambda p: p.name)
def test_launcher_sets_the_cache_prefix_itself(launcher: Path) -> None:
    text = launcher.read_text()
    reset = text.index('UNITARES_PYCACHE_PREFIX=""')
    assert reset < text.index("export UNITARES_PYCACHE_PREFIX")
    first_launch = ISOLATED.search("\n".join(
        line for line in text[reset:].split("\n") if not COMMENT.match(line)
    ))
    assert first_launch, f"{launcher.name} launches no isolated python3 after setting the prefix"


def _apple_cache_prefix() -> str | None:
    """The bytecode cache a plain /usr/bin/python3 uses, when it is Apple's."""
    probe = subprocess.run(
        ["/usr/bin/python3", "-c", "import sys; print(sys.pycache_prefix or '')"],
        env={"HOME": "/nonexistent-home", "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
        timeout=30,
    )
    prefix = probe.stdout.strip()
    return prefix if probe.returncode == 0 and "com.apple.python" in prefix else None


def test_hooks_use_their_own_cache_prefix_not_an_inherited_one(tmp_path: Path) -> None:
    planted = tmp_path / "planted-cache"
    planted.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    project = tmp_path / "project"
    project.mkdir()
    payload = {"session_id": "iso-test", "cwd": str(project), "hook_event_name": "UserPromptSubmit", "prompt": "hello there world"}
    result = subprocess.run(
        ["/bin/bash", str(HOOKS / "run-hook.cmd"), "user-prompt-submit", "--host", "claude"],
        input=json.dumps(payload),
        cwd=project,
        env={
            "HOME": str(home),
            "PATH": "/usr/bin:/bin",
            "EVAL_UNITARES_OFFLINE": "1",
            "UNITARES_PYCACHE_PREFIX": str(planted),
        },
        text=True,
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    assert list(planted.rglob("*")) == []
    if _apple_cache_prefix():
        assert list((home / "Library" / "Caches" / "com.apple.python").rglob("*.pyc"))


def _launched_scripts() -> list[Path]:
    """Every scripts/*.py a hook names on a non-comment line.

    Matches the bare file name too, because some hooks build the path at run
    time (pre-push: `run_guard merged_pr_guard.py`)."""
    names: set[str] = set()
    for path in ENTRY_FILES:
        for line in path.read_text().split("\n"):
            if not COMMENT.match(line):
                names.update(re.findall(r"(?<![\w.-])([A-Za-z0-9_]+\.py)\b", line))
    return sorted(SCRIPTS / name for name in names if (SCRIPTS / name).is_file())


def _siblings() -> set[str]:
    return {p.stem for p in SCRIPTS.glob("*.py")}


def _imports_sibling(node: ast.AST, siblings: set[str], *, into_functions: bool) -> bool:
    for child in ast.walk(node) if into_functions else _walk_module_level(node):
        if isinstance(child, ast.Import):
            if any(a.name.split(".")[0] in siblings for a in child.names):
                return True
        elif isinstance(child, ast.ImportFrom) and child.level == 0 and child.module:
            if child.module.split(".")[0] in siblings:
                return True
    return False


_DEFERRED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


def _walk_module_level(node: ast.AST):
    """The nodes that run when the module loads: ast.walk minus function and lambda bodies.

    A class body runs at load, so it is walked. A node that is itself a
    function yields nothing, so a top-level `def main()` never counts."""
    if isinstance(node, _DEFERRED):
        return
    todo = [node]
    while todo:
        current = todo.pop()
        yield current
        for child in ast.iter_child_nodes(current):
            if not isinstance(child, _DEFERRED):
                todo.append(child)


def _is_sys_path_insert(statement: ast.stmt) -> bool:
    """A top-level statement that calls sys.path.insert at module level (bare or under an if)."""
    return any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "insert"
        and ast.unparse(node.func.value) == "sys.path"
        for node in _walk_module_level(statement)
    )


def test_hooks_launch_scripts() -> None:
    names = {p.name for p in _launched_scripts()}
    assert {
        "file_lease_hook.py",
        "presence_release.py",
        "stop_hook_event.py",
        "merged_pr_guard.py",
        "post_label_guard.py",
    } <= names


@pytest.mark.parametrize("script", _launched_scripts(), ids=lambda p: p.name)
def test_launched_script_puts_its_directory_on_sys_path_first(script: Path) -> None:
    """A script that imports a sibling must insert its directory before the first one runs."""
    siblings = _siblings() - {script.stem}
    body = ast.parse(script.read_text()).body
    if not any(_imports_sibling(s, siblings, into_functions=True) for s in body):
        return
    inserts = [i for i, s in enumerate(body) if _is_sys_path_insert(s)]
    assert inserts, f"{script.name} imports a sibling but never inserts its directory into sys.path"
    module_level = [i for i, s in enumerate(body) if _imports_sibling(s, siblings, into_functions=False)]
    if module_level:
        assert inserts[0] < module_level[0], (
            f"{script.name}: the first sibling import (statement {module_level[0]}) "
            f"runs before sys.path.insert (statement {inserts[0]})"
        )


def test_runtime_worker_starts_isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    """The long-lived worker a hook spawns inherits the client's environment too."""
    monkeypatch.syspath_prepend(str(SCRIPTS))
    import runtime_observer

    command = runtime_observer._worker_command(
        state_path=Path("state.json"), workspace=Path("."), slot="s", host_pid=1, host_token="t"
    )
    script = str((SCRIPTS / "runtime_observer.py").resolve())
    assert command[0] == sys.executable
    assert "-I" in command[1 : command.index(script)]


# Scripts that start Python with sys.executable but are not reached from a
# hook, each with the reason. Their children run with the caller's environment.
NOT_HOOK_REACHED = {
    "u_run.py": "started by a person through the u-run command, not by a hook",
}


def _executable_launches(tree: ast.AST) -> list[ast.AST]:
    """List or tuple literals whose first element is sys.executable."""
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.List, ast.Tuple))
        and node.elts
        and ast.unparse(node.elts[0]) == "sys.executable"
    ]


def test_scripts_start_python_children_isolated() -> None:
    """A Python child a hook helper starts inherits the client's environment, so it needs -I too."""
    unisolated = {}
    for path in sorted(SCRIPTS.glob("*.py")):
        if path.name in NOT_HOOK_REACHED:
            continue
        for node in _executable_launches(ast.parse(path.read_text())):
            flags = node.elts[1:2]
            if not (flags and isinstance(flags[0], ast.Constant) and flags[0].value == "-I"):
                unisolated.setdefault(path.name, []).append(node.lineno)
    assert unisolated == {}, f"sys.executable launches without -I first (file: lines): {unisolated}"
    assert _executable_launches(ast.parse((SCRIPTS / "runtime_observer.py").read_text()))
    for name in NOT_HOOK_REACHED:
        assert (SCRIPTS / name).is_file(), f"{name} is exempt but gone: drop it from NOT_HOOK_REACHED"
        assert not any(name in p.read_text() for p in ENTRY_FILES), f"a hook now names {name}"


# As hooks/claude-hooks.json runs them: every hook names its host.
_CLAUDE = ("--host", "claude")
HOSTILE_RUNS = [
    ("session-end", _CLAUDE, {"hook_event_name": "SessionEnd"}),
    # --host codex goes through scripts/hook_invocations.py, exec'd by run-hook.cmd.
    ("session-end", ("--host", "codex"), {"hook_event_name": "SessionEnd"}),
    ("session-start", _CLAUDE, {"hook_event_name": "SessionStart", "source": "startup"}),
    ("user-prompt-submit", _CLAUDE, {"hook_event_name": "UserPromptSubmit", "prompt": "hello there world"}),
    ("pre-edit", _CLAUDE, {"hook_event_name": "PreToolUse", "tool_name": "Edit", "edit": True}),
    ("post-edit", _CLAUDE, {"hook_event_name": "PostToolUse", "tool_name": "Edit", "edit": True}),
    ("post-stop", _CLAUDE, {"hook_event_name": "Stop"}),
    ("post-tool-failure", _CLAUDE, {"hook_event_name": "PostToolUseFailure", "tool_name": "Bash", "error": "x"}),
    ("pre-push", _CLAUDE, {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "git push"}}),
]

# Planted where a hook's Python must never look: a sitecustomize on PYTHONPATH,
# and a json.py in the project, which is the working directory of every hook.
_SITECUSTOMIZE = (
    "import os, sys\n"
    "with open(os.environ['ISO_MARKER'], 'a') as f:\n"
    "    f.write('PYTHONPATH sitecustomize: ' + repr(sys.argv[:2])[:120] + '\\n')\n"
)
_PROJECT_JSON = (
    "import os, sys\n"
    "with open(os.environ['ISO_MARKER'], 'a') as f:\n"
    "    f.write('project json.py: ' + repr(sys.argv[:2])[:120] + '\\n')\n"
)


@pytest.fixture(scope="module")
def unisolated_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A copy of the plugin whose hooks start python3 without -I: the positive control."""
    root = tmp_path_factory.mktemp("unisolated") / "plugin"
    # What the hooks and their scripts read from the plugin root. Symlinks stay
    # links, so a dangling one elsewhere in a checkout cannot fail the copy,
    # except in hooks/, which is copied as real files because the control
    # rewrites them: a rewrite through a link would change the real hook.
    for name in ("hooks", "scripts", "config", "skills", ".claude-plugin", ".codex-plugin"):
        if (ROOT / name).is_dir():
            shutil.copytree(
                ROOT / name,
                root / name,
                symlinks=name != "hooks",
                ignore=shutil.ignore_patterns("__pycache__"),
            )
    for path in (root / "hooks").iterdir():
        if path.is_file() and path.suffix != ".json":
            assert not path.is_symlink(), path
            path.write_text(ISOLATED.sub("python3", path.read_text()))
    return root


def _hostile_run(root: Path, hook: str, args: tuple, event: dict, tmp_path: Path):
    tmp_path.mkdir(parents=True)
    evil = tmp_path / "evil"
    evil.mkdir()
    (evil / "sitecustomize.py").write_text(_SITECUSTOMIZE)
    project = tmp_path / "project"
    project.mkdir()
    (project / "a.txt").write_text("a\n")
    (project / "json.py").write_text(_PROJECT_JSON)
    home = tmp_path / "home"
    home.mkdir()
    marker = tmp_path / "marker"

    payload = {"session_id": "iso-test", "cwd": str(project), **event}
    if payload.pop("edit", False):
        payload["tool_input"] = {"file_path": str(project / "a.txt"), "old_string": "a", "new_string": "b"}
    env = {
        "HOME": str(home),
        "PATH": "/usr/bin:/bin",
        "EVAL_UNITARES_OFFLINE": "1",
        # Keep Claude's Stop hook in the foreground, so its Python has run
        # when the marker is read (run-hook.cmd otherwise detaches it).
        "UNITARES_STOP_DETACH": "0",
        "PYTHONPATH": str(evil),
        "ISO_MARKER": str(marker),
    }
    result = subprocess.run(
        ["/bin/bash", str(root / "hooks" / "run-hook.cmd"), hook, *args],
        input=json.dumps(payload),
        cwd=project,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    return result, (marker.read_text() if marker.exists() else "")


# Hooks whose control run reaches a `python3 -c` or `python3 -` body, where the
# project directory leads sys.path: these prove the project json.py is covered.
REACHES_PROJECT_DIR = {"session-start", "post-edit"}


def _run_id(case) -> str:
    hook, args, _ = case
    return " ".join((hook, *args))


@pytest.mark.parametrize("case", HOSTILE_RUNS, ids=_run_id)
def test_hook_loads_nothing_from_the_project_or_the_clients_environment(
    case, tmp_path: Path, unisolated_root: Path
) -> None:
    hook, args, event = case
    # Control: with -I removed, the same run loads the planted modules, so the
    # hook does reach Python under this input and the marker can be written.
    _, control = _hostile_run(unisolated_root, hook, args, event, tmp_path / "control")
    assert control, f"{_run_id(case)} reached no unisolated python3 in the control copy"
    if hook in REACHES_PROJECT_DIR:
        assert "project json.py" in control, control

    result, loaded = _hostile_run(ROOT, hook, args, event, tmp_path / "real")
    # A hook that failed before or inside its Python would also leave no marker.
    assert result.returncode == 0, result.stderr
    assert "Traceback" not in result.stderr, result.stderr
    assert loaded == "", f"{_run_id(case)} loaded planted modules:\n{loaded}"
