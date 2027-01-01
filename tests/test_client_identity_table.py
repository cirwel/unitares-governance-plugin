"""A client is registered only under its own name, never under a default one.

hooks/post-stop and hooks/session-start used to fall back to model type
`codex` for any client they did not list, and scripts/onboard_helper.py to
`claude-code` when a caller named none. No unlisted client reached those paths
yet, but the first one added would have been registered as Codex (operator,
2027-01-01: "registering as codex by default isn't good"). These tests keep one
table of supported clients, in step across both hooks, with no fallback row.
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

ROW = re.compile(r'^\s*([a-z]+)\)\s*(HOST_MODEL_TYPE|EAGER_MODEL_TYPE)="([^"]*)"\s*;;', re.M)


def table(path: Path, var: str) -> dict[str, str]:
    return {host: value for host, name, value in ROW.findall(path.read_text()) if name == var}


def test_post_stop_table_names_each_supported_client() -> None:
    assert table(POST_STOP, "HOST_MODEL_TYPE") == {
        "claude": "claude-code", "codex": "codex", "agy": "antigravity"}


def test_session_start_rows_match_post_stop() -> None:
    eager = table(SESSION_START, "EAGER_MODEL_TYPE")
    assert eager, "session-start lost its client table"
    assert eager == {h: v for h, v in table(POST_STOP, "HOST_MODEL_TYPE").items() if h in eager}


@pytest.mark.parametrize(("path", "var"), [(POST_STOP, "HOST_MODEL_TYPE"), (SESSION_START, "EAGER_MODEL_TYPE")])
def test_no_fallback_model_type(path: Path, var: str) -> None:
    """The model type is set only by a named row, never by a blanket assignment."""
    text = path.read_text()
    blanket = re.findall(rf'^\s*{var}="(?:codex|claude-code|antigravity)"\s*$', text, re.M)
    assert blanket == []
    assert not re.search(rf'^\s*\*\)\s*{var}="[^"]+"', text, re.M), "the catch-all row must not name a client"


def test_unlisted_client_gets_no_identity_work(tmp_path: Path) -> None:
    """post-stop for a client it does not list exits at once: no output, no cache."""
    env = {**os.environ, "HOME": str(tmp_path), "PLUGIN_ROOT": str(ROOT),
           "CLAUDE_PLUGIN_ROOT": str(ROOT), "UNITARES_AUTO_ONBOARD": "on",
           "UNITARES_SERVER_URL": "http://127.0.0.1:9"}
    payload = json.dumps({"session_id": "s-unlisted", "cwd": str(tmp_path)})
    done = subprocess.run([str(POST_STOP), "--host", "muse"], input=payload, text=True,
                          capture_output=True, timeout=30, env=env, cwd=tmp_path)
    assert (done.returncode, done.stdout) == (0, "")
    assert not (tmp_path / ".unitares").exists()


def test_onboard_helper_requires_a_model_type() -> None:
    import onboard_helper

    with pytest.raises(SystemExit) as exited:
        onboard_helper.main(["--name", "x", "--workspace", "/tmp"])
    assert exited.value.code == 2
