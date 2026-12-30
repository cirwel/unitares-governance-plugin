"""The opt-in launcher loads the checked-in template only for the child session."""

import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

import pytest


HOOKS = Path(__file__).resolve().parents[1] / "hooks"


def test_launcher_preserves_template_and_project_without_writing_settings(tmp_path):
    root = tmp_path / "plug 'in $dir"
    root.mkdir()
    for name in ("claude_with_hooks.py", "claude-hooks.json", "run-hook.cmd"):
        shutil.copy2(HOOKS / name, root / name)
    fake = tmp_path / "claude"
    fake.write_text('#!/bin/sh\nprintf "%s\\n" "$PWD" "$@"\n')
    fake.chmod(0o755)
    project = tmp_path / "project"
    project.mkdir()
    env = dict(os.environ, HOME=str(tmp_path), PATH=str(tmp_path))
    result = subprocess.run(
        [sys.executable, str(root / "claude_with_hooks.py"), "--resume", "a session", "--", "--settings"],
        cwd=project, env=env, capture_output=True, text=True, check=True,
    )
    cwd, flag, config, *args = result.stdout.splitlines()
    assert Path(cwd).samefile(project)
    assert flag == "--settings"
    assert args == ["--resume", "a session", "--", "--settings"]
    assert not (tmp_path / ".claude").exists()
    assert not list(project.iterdir())
    template = json.loads((HOOKS / "claude-hooks.json").read_text())
    for groups in template["hooks"].values():
        for group in groups:
            for hook in group["hooks"]:
                prefix, path, *args = shlex.split(hook["command"])
                assert path == "${CLAUDE_PLUGIN_ROOT}/hooks/run-hook.cmd"
                hook["command"] = shlex.join([prefix, str(root.resolve() / "run-hook.cmd"), *args])
    assert json.loads(config) == template


@pytest.mark.parametrize("arg", ["--settings", "--settings={}"])
def test_launcher_does_not_shadow_other_inline_settings(arg):
    result = subprocess.run(
        [sys.executable, str(HOOKS / "claude_with_hooks.py"), arg],
        capture_output=True, text=True, env={"PATH": ""},
    )
    assert result.returncode != 0
    assert "supplies --settings" in result.stderr


def test_thread_launcher_with_optional_claude_hooks_binds_the_conversation(tmp_path):
    # Stand in for Claude Code, consuming exactly the inline settings from
    # the documented bridge command. The guard checks the CLI process ID.
    fake = tmp_path / "claude"
    fake.write_text(
        """#!/usr/bin/env python3
import json, os, subprocess, sys
assert sys.argv[1] == "--settings"
assert sys.argv[3:] == ["-p", "prompt"]
assert os.environ["UNITARES_ORCHESTRATED_OWNER_PID"] == str(os.getpid())
groups = json.loads(sys.argv[2])["hooks"]["PreToolUse"]
command = next(hook["command"] for group in groups for hook in group["hooks"]
               if "pre-governance-call" in hook["command"])
payload = {"session_id": "bridge-test", "hook_event_name": "PreToolUse",
           "tool_name": "mcp__plugin_unitares-governance_unitares__start_session", "tool_input": {}}
subprocess.run(["/bin/sh", "-c", command], input=json.dumps(payload), text=True, check=True)
"""
    )
    fake.chmod(0o755)
    env = dict(os.environ, PATH=os.pathsep.join([str(tmp_path), os.environ["PATH"]]))
    env.pop("CLAUDE_PLUGIN_ROOT", None)
    result = subprocess.run(
        [str(HOOKS.parent / "scripts/thread-anchor-exec"), "bridge-1", "--",
         sys.executable, str(HOOKS / "claude_with_hooks.py"), "-p", "prompt"],
        cwd=tmp_path, env=env, text=True, capture_output=True, timeout=30, check=True,
    )
    updated = json.loads(result.stdout)["hookSpecificOutput"]["updatedInput"]
    assert updated["client_session_id"] == "agent:/thread-bridge-1"
    assert updated["orchestrated"] is True
