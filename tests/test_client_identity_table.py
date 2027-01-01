"""A client is registered only under its own name, never under a default one.

hooks/post-stop and hooks/session-start used to fall back to model type
`codex` for any client they did not list, to client `claude` when a caller
named none, and scripts/onboard_helper.py to `claude-code` when a caller gave
no model type. No unlisted client reached those paths yet, but the first one
added would have been registered as Codex (operator, 2027-01-01: "registering
as codex by default isn't good"). These tests keep one table of supported
clients, in step across both hooks, with no fallback row and no default host.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
POST_STOP = ROOT / "hooks" / "post-stop"
SESSION_START = ROOT / "hooks" / "session-start"
sys.path.insert(0, str(ROOT / "scripts"))

# Every row of a `case` table assigning the model type, the catch-all included.
ROW = re.compile(r'^\s*([A-Za-z0-9_.-]+|\*)\)\s*(HOST_MODEL_TYPE|EAGER_MODEL_TYPE)="([^"]*)"\s*;;', re.M)


def rows(path: Path, var: str) -> dict[str, str]:
    return {host: value for host, name, value in ROW.findall(path.read_text()) if name == var}


def test_post_stop_table_names_each_supported_client() -> None:
    assert rows(POST_STOP, "HOST_MODEL_TYPE") == {
        "claude": "claude-code", "codex": "codex", "agy": "antigravity"}


def test_session_start_rows_equal_post_stop_for_the_clients_it_serves() -> None:
    """session-start serves Claude and Codex; its rows must be exactly post-stop's."""
    served = {"claude", "codex"}
    post = rows(POST_STOP, "HOST_MODEL_TYPE")
    eager = rows(SESSION_START, "EAGER_MODEL_TYPE")
    assert {h: v for h, v in eager.items() if h != "*"} == {h: post[h] for h in served}
    assert eager.get("*") == "", "session-start's catch-all must mint nothing"


@pytest.mark.parametrize(("path", "var"), [(POST_STOP, "HOST_MODEL_TYPE"), (SESSION_START, "EAGER_MODEL_TYPE")])
def test_no_fallback_model_type(path: Path, var: str) -> None:
    """The model type is set only by a named row, never by a blanket assignment."""
    text = path.read_text()
    blanket = re.findall(rf'^\s*{var}="(?:codex|claude-code|antigravity)"\s*$', text, re.M)
    assert blanket == []
    assert rows(path, var).get("*", "") == "", "the catch-all row must not name a client"


@pytest.mark.parametrize("path", [POST_STOP, SESSION_START])
def test_no_default_host(path: Path) -> None:
    assert re.search(r'^HOOK_HOST=""\s*$', path.read_text(), re.M)
    assert not re.search(r'^HOOK_HOST="[^"]+"\s*$', path.read_text(), re.M)


def run_hook(hook: Path, args: list[str], tmp_path: Path) -> tuple[subprocess.CompletedProcess, bool]:
    """Run a hook with a fake python3 first on PATH; report whether it was reached.

    Every identity step in these hooks goes through python3, so a hook that
    stops at its client check never touches it (review PR 705: an end-to-end
    check against a dead server could not tell a regression apart)."""
    shim = tmp_path / "bin"
    shim.mkdir(exist_ok=True)
    marker = tmp_path / "python3-called"
    (shim / "python3").write_text(f'#!/bin/sh\ntouch "{marker}"\nexit 0\n')
    (shim / "python3").chmod(0o755)
    env = {**os.environ, "PATH": f"{shim}:{os.environ['PATH']}", "HOME": str(tmp_path),
           "PLUGIN_ROOT": str(ROOT), "CLAUDE_PLUGIN_ROOT": str(ROOT),
           "UNITARES_SERVER_URL": "http://127.0.0.1:9"}
    env.pop("UNITARES_CHECKINS", None)
    payload = json.dumps({"session_id": "s-test", "cwd": str(tmp_path)})
    done = subprocess.run([str(hook), *args], input=payload, text=True, capture_output=True,
                          timeout=30, env=env, cwd=tmp_path)
    reached = marker.exists()
    marker.unlink(missing_ok=True)
    return done, reached


@pytest.mark.parametrize("hook", [POST_STOP, SESSION_START])
@pytest.mark.parametrize("args", [["--host", "muse"], ["--host=muse"], ["--host", ""], ["--host"], []])
def test_unnamed_or_unlisted_client_gets_no_identity_work(hook: Path, args: list[str], tmp_path: Path) -> None:
    done, reached = run_hook(hook, args, tmp_path)
    assert (done.returncode, done.stdout, reached) == (0, "", False)
    assert not (tmp_path / ".unitares").exists()


@pytest.mark.parametrize("hook", [POST_STOP, SESSION_START])
@pytest.mark.parametrize("args", [["--host", "claude", "--host", ""], ["--host", "claude", "--host"],
                                  ["--host", "claude", "--host=muse"], ["--host=claude", "--host="]])
def test_a_later_empty_or_unlisted_host_replaces_an_earlier_one(hook: Path, args: list[str], tmp_path: Path) -> None:
    """A wrapper that adds a baseline --host and forwards the caller's cannot keep the baseline."""
    done, reached = run_hook(hook, args, tmp_path)
    assert (done.returncode, done.stdout, reached) == (0, "", False)


def test_session_start_a_later_host_wins() -> None:
    """--host claude --host codex is Codex, as in post-stop; checked by the hook's own parse."""
    script = SESSION_START.read_text()
    parse = script[script.index('HOOK_HOST=""'):script.index('if [[ "${HOOK_HOST}" != "claude"')]
    for args, want in ((["--host", "claude", "--host", "codex"], "codex"),
                       (["--other", "--host", "codex"], "codex"),
                       (["--host=claude", "--host=codex"], "codex")):
        done = subprocess.run(["bash", "-euo", "pipefail", "-c", parse + 'printf %s "$HOOK_HOST"', "hook", *args],
                              capture_output=True, text=True, timeout=10)
        assert done.stdout == want, (args, done.stdout, done.stderr)


@pytest.mark.parametrize("hook", [POST_STOP, SESSION_START])
def test_control_a_named_client_does_reach_identity_work(hook: Path, tmp_path: Path) -> None:
    """Proves the fake python3 above is reachable, and that --host=codex works too."""
    _, reached = run_hook(hook, ["--host=codex"], tmp_path)
    assert reached


@pytest.mark.parametrize("value", [None, "", "   "])
def test_onboard_helper_requires_a_model_type(value: str | None) -> None:
    import onboard_helper

    argv = ["--name", "x", "--workspace", "/tmp"]
    if value is not None:
        argv += ["--model-type", value]
    with pytest.raises(SystemExit) as exited:
        onboard_helper.main(argv)
    assert exited.value.code == 2
