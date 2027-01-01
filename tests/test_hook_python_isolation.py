"""Hooks start Python isolated, so the client's environment cannot load code into them (#699).

`hooks/run-hook.cmd` resets PATH, so PATH cannot pick the interpreter, but it
passes every other variable through. A plain `python3` also loads modules from
an inherited PYTHONPATH (a `sitecustomize` among them), from user
site-packages, and, for `python3 -c` and `python3 -`, from the working
directory, which for a hook is the user's project. `python3 -I` loads none of
these and ignores every PYTHON* variable.

Under -I a script's own directory is not on sys.path either, so each script a
hook launches that imports a sibling from `scripts/` puts that directory on
sys.path itself before the first such import.
"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "hooks"
SCRIPTS = ROOT / "scripts"

# A launch is `python3` followed by a script argument (quoted or a variable),
# `-c`, or `-` (a heredoc or stdin body). `command -v python3` and prose such
# as "python3 is missing" are not launches.
LAUNCH = re.compile(r"""(?<![\w.-])python3(?=[ \t]+(?:["'$]|-(?:[ \t]|$)|-c\b))""")
ISOLATED = re.compile(r"""(?<![\w.-])python3[ \t]+-I\b""")
COMMENT = re.compile(r"^[ \t]*#")


def _hook_files() -> list[Path]:
    return sorted(p for p in HOOKS.iterdir() if p.is_file() and p.suffix != ".json")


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
    ],
)
def test_scanner_passes_isolated_launches_and_prose(line: str) -> None:
    assert _plain_launches(line) == []


def test_every_hook_python_launch_is_isolated() -> None:
    plain = {
        path.name: lines
        for path in _hook_files()
        if (lines := _plain_launches(path.read_text()))
    }
    assert plain == {}, f"python3 launches without -I (file: lines): {plain}"
    isolated = sum(
        len(ISOLATED.findall(line))
        for path in _hook_files()
        for line in path.read_text().split("\n")
        if not COMMENT.match(line)
    )
    # The scan must be finding the launches, not silently matching nothing.
    assert isolated > 50


def _launched_scripts() -> list[Path]:
    names: set[str] = set()
    for path in _hook_files():
        for line in path.read_text().split("\n"):
            if not COMMENT.match(line):
                names.update(re.findall(r"scripts/([A-Za-z0-9_]+\.py)\b", line))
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


def _walk_module_level(node: ast.AST):
    """ast.walk that does not enter a function, lambda or class body."""
    todo = [node]
    while todo:
        current = todo.pop()
        yield current
        for child in ast.iter_child_nodes(current):
            if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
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
    assert {"file_lease_hook.py", "presence_release.py", "stop_hook_event.py"} <= names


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
    assert command[1] == "-I"
    assert Path(command[2]) == (SCRIPTS / "runtime_observer.py").resolve()


HOSTILE_RUNS = {
    "session-end": {"hook_event_name": "SessionEnd"},
    "session-start": {"hook_event_name": "SessionStart", "source": "startup"},
    "user-prompt-submit": {"hook_event_name": "UserPromptSubmit", "prompt": "hello there world"},
    "pre-edit": {"hook_event_name": "PreToolUse", "tool_name": "Edit", "edit": True},
    "post-edit": {"hook_event_name": "PostToolUse", "tool_name": "Edit", "edit": True},
    "post-stop": {"hook_event_name": "Stop"},
    "post-tool-failure": {"hook_event_name": "PostToolUseFailure", "tool_name": "Bash", "error": "x"},
    "pre-push": {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": "git push"},
    },
}


@pytest.mark.parametrize("hook", sorted(HOSTILE_RUNS))
def test_hook_never_loads_a_module_from_the_clients_pythonpath(hook: str, tmp_path: Path) -> None:
    """Run the real hook offline with a PYTHONPATH whose sitecustomize leaves a marker."""
    evil = tmp_path / "evil"
    evil.mkdir()
    marker = tmp_path / "marker"
    (evil / "sitecustomize.py").write_text(
        "import os, sys\n"
        "with open(os.environ['ISO_MARKER'], 'a') as f:\n"
        "    f.write(' '.join(sys.argv[:2]) + '\\n')\n"
    )
    project = tmp_path / "project"
    project.mkdir()
    (project / "a.txt").write_text("a\n")
    home = tmp_path / "home"
    home.mkdir()

    payload = {"session_id": "iso-test", "cwd": str(project), **HOSTILE_RUNS[hook]}
    if payload.pop("edit", False):
        payload["tool_input"] = {"file_path": str(project / "a.txt"), "old_string": "a", "new_string": "b"}
    env = {
        "HOME": str(home),
        "PATH": "/usr/bin:/bin",
        "EVAL_UNITARES_OFFLINE": "1",
        "PYTHONPATH": str(evil),
        "ISO_MARKER": str(marker),
    }
    subprocess.run(
        ["/bin/bash", str(HOOKS / "run-hook.cmd"), hook],
        input=json.dumps(payload),
        cwd=project,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    loaded = marker.read_text() if marker.exists() else ""
    assert loaded == "", f"{hook} loaded sitecustomize from PYTHONPATH in:\n{loaded}"


def test_hostile_run_can_detect_a_load(tmp_path: Path) -> None:
    """Negative control: the marker does appear for a plain launch under the same env."""
    evil = tmp_path / "evil"
    evil.mkdir()
    marker = tmp_path / "marker"
    (evil / "sitecustomize.py").write_text(
        "import os\nopen(os.environ['ISO_MARKER'], 'a').write('loaded\\n')\n"
    )
    env = {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "PYTHONPATH": str(evil), "ISO_MARKER": str(marker)}
    subprocess.run(["python3", "-c", "pass"], env=env, cwd=tmp_path, timeout=30, check=True)
    assert marker.read_text() == "loaded\n"
    marker.unlink()
    subprocess.run(["python3", "-I", "-c", "pass"], env=env, cwd=tmp_path, timeout=30, check=True)
    assert not marker.exists()
