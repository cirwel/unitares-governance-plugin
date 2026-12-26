"""How long each host's Stop hook waits for a lazy onboard.

Runs the real hook from a copy of the plugin whose onboarding helper only
records its arguments.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SERVER_ONBOARD_LIMIT_S = 15.0  # src/mcp_handlers/identity/handlers.py in unitares


def _onboard_wait(tmp_path: Path, host: str, override: str | None = None) -> float:
    plugin = tmp_path / "plugin"
    for part in ("hooks", "scripts", "config"):
        shutil.copytree(ROOT / part, plugin / part)
    record = tmp_path / "argv.json"
    (plugin / "scripts" / "onboard_helper.py").write_text(
        f"import json, sys\njson.dump(sys.argv[1:], open({str(record)!r}, 'w'))\nprint('{{}}')\n"
    )
    env = {k: v for k, v in os.environ.items() if not k.startswith("UNITARES_")}
    env |= {"HOME": str(tmp_path), "UNITARES_AUTO_ONBOARD": "on",
            "UNITARES_SERVER_URL": "http://127.0.0.1:9",
            "UNITARES_CHECKIN_LOG": str(tmp_path / "checkins.log")}
    if override is not None:
        env["UNITARES_AUTO_ONBOARD_TIMEOUT"] = override
    subprocess.run(
        [str(plugin / "hooks" / "post-stop"), "--host", host], env=env, cwd=tmp_path,
        input=json.dumps({"session_id": "36fb66eb-7f82-41e8-a965-b91dbf03039f",
                          "hook_event_name": "Stop", "last_assistant_message": "done"}),
        text=True, capture_output=True, timeout=30, check=True,
    )
    argv = json.loads(record.read_text())
    return float(argv[argv.index("--timeout") + 1])


def test_claude_outlasts_the_server_limit(tmp_path: Path) -> None:
    assert _onboard_wait(tmp_path, "claude") > SERVER_ONBOARD_LIMIT_S


@pytest.mark.parametrize("override", [None, "20"])
def test_codex_stays_capped_because_its_stop_blocks_the_turn(tmp_path: Path, override) -> None:
    assert _onboard_wait(tmp_path, "codex", override) == 5.0


def test_an_operator_value_is_used_for_claude(tmp_path: Path) -> None:
    assert _onboard_wait(tmp_path, "claude", "3") == 3.0


def test_a_claude_stop_ends_before_its_watchdog() -> None:
    """Onboard and check-in waits together stay well inside run-hook.cmd's limit."""
    post_stop = (ROOT / "hooks" / "post-stop").read_text()
    onboard = int(re.search(r"UNITARES_AUTO_ONBOARD_TIMEOUT:-(\d+)}", post_stop)[1])
    checkin = int(re.search(r"UNITARES_CHECKIN_TIMEOUT:-(\d+)}", post_stop)[1])
    watchdog = int(re.search(r"UNITARES_STOP_HOOK_LIMIT_S:-(\d+)}",
                             (ROOT / "hooks" / "run-hook.cmd").read_text())[1])
    assert checkin == 20
    assert onboard + checkin <= watchdog / 2
