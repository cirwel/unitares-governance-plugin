from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess

import pytest

from scripts import post_label_guard as guard

LABEL = "> Posted by Claude Code (AI agent) on behalf of @octocat"
ON = {"UNITARES_POST_LABEL": "on"}
HOOK = Path(__file__).resolve().parents[1] / "hooks" / "pre-push"


def _run(command, cwd="/nonexistent", env=ON):
    return guard.evaluate({"tool_input": {"command": command}}, cwd=str(cwd), env=env)[0]


@pytest.mark.parametrize("command", [
    "gh pr comment 5 --body '{}'",
    "gh pr comment 5 -b '{}'",
    "gh issue comment 5 --body='{}'",
    "gh issue create -t Bug -b '{}'",
    "gh pr review 5 --approve -b '{}'",
    "gh -R o/r issue comment 5 -b '{}'",
    "GH_TOKEN=x gh pr comment 5 -b '{}'",
    "cd /tmp && gh pr comment 5 -b '{}'",
    "url=$(gh pr comment 5 -b '{}')",
    "gh pr comment 5 \\\n  --body '{}'",
    "unitares-github --repo o/r -- gh pr comment 5 -b '{}'",
    "gh api repos/o/r/issues/5/comments -f body='{}'",
    "gh api repos/o/r/pulls/5/comments/9/replies -f 'body={}'",
    "gh api repos/$R/issues/$N/comments -f body='{}'",
    "gh api -X POST /repos/o/r/issues -f title=x -f body='{}'",
    "gh pr comment 5 --body \"$(cat <<'EOF'\n{}\n\nIt's done; (see #4) | ok\nEOF\n)\"",
    "cat > /tmp/none.md <<'EOF'\n{}\nEOF\ngh pr comment 5 --body-file /tmp/none.md",
    "gh pr comment 5 -F - <<EOF\n{}\nEOF",
    "gh pr comment 5 -F - <<EOF\n{}\nEOF\necho done",
])
def test_unlabelled_post_is_refused_and_labelled_one_allowed(command):
    assert _run(command.replace("{}", "Looks good")) == guard.BLOCK
    assert _run(command.replace("{}", LABEL)) == guard.ALLOW


@pytest.mark.parametrize("command", [
    "gh pr view 5 --comments",
    "gh pr review 5 --approve",
    "gh pr comment 5 --web",
    "gh pr create --title x --body y",          # the host labels these itself
    "gh api repos/o/r/issues/5/comments",       # a read
    "gh api repos/o/r/labels -f name=x",
    "echo \"gh pr comment 5 -b hi\"",
    "grep -rn gh pr comment -b docs",
    "git commit -m 'gh pr comment -b hi'",
    "gh pr comment 5 --body \"$BODY\"",         # not readable before the shell runs
    "make-body | gh pr comment 5 -F -",
    "gh pr comment 5 --body-file missing.md",
    "gh pr comment 5 -b 'unbalanced",
])
def test_everything_else_is_allowed(command):
    assert _run(command) == guard.ALLOW


@pytest.mark.parametrize("form", ["-F note.md", "--body-file ./note.md", '--body "$(cat note.md)"'])
def test_body_file_is_read_from_where_the_command_runs(tmp_path, form):
    (tmp_path / "sub").mkdir()
    note = tmp_path / "sub" / "note.md"
    for text, expected in (("hi", guard.BLOCK), (LABEL, guard.ALLOW)):
        note.write_text(text)
        assert _run(f"gh pr comment 5 {form}", tmp_path / "sub") == expected
        assert _run(f"cd sub && gh pr comment 5 {form}", tmp_path) == expected


def test_a_file_rewritten_by_the_same_command_is_not_judged_by_its_old_text(tmp_path):
    (tmp_path / "note.md").write_text(LABEL)
    assert _run("cat > note.md <<'EOF'\nhi\nEOF\ngh pr comment 5 -F note.md", tmp_path) == guard.BLOCK


def test_api_body_from_files(tmp_path):
    (tmp_path / "b.md").write_text("hi")
    (tmp_path / "b.json").write_text(json.dumps({"body": LABEL}))
    assert _run("gh api repos/o/r/issues/5/comments -F body=@b.md", tmp_path) == guard.BLOCK
    assert _run("gh api repos/o/r/issues/5/comments --input b.json", tmp_path) == guard.ALLOW


def test_every_post_in_a_command_is_checked():
    assert _run(f"gh pr comment 5 -b '{LABEL}' && gh pr comment 6 -b hi") == guard.BLOCK


@pytest.mark.parametrize("env", [{}, {"UNITARES_POST_LABEL": "off"}, {"UNITARES_POST_LABEL": "0"}])
def test_off_by_default(env):
    assert _run("gh pr comment 5 -b hi", env=env) == guard.ALLOW


def test_the_suggested_line_satisfies_the_guard():
    line = next(l for l in guard.refusal_text("claude").splitlines() if l.startswith(">"))
    assert _run(f"gh pr comment 5 -b '{line.replace('LOGIN', 'octocat')}'") == guard.ALLOW
    assert _run(f"gh pr comment 5 -b '{line.replace('@LOGIN', '')}'") == guard.BLOCK


def _hook(command, **env):
    clean = {k: v for k, v in os.environ.items() if k != "UNITARES_POST_LABEL"}
    return subprocess.run(["bash", str(HOOK), "--host", "claude"], input=json.dumps(
        {"tool_name": "Bash", "tool_input": {"command": command}}),
        capture_output=True, text=True, env={**clean, **env}, timeout=30)


def test_hook_refuses_only_when_switched_on():
    refused = _hook("gh pr comment 5 -b hi", **ON)
    assert refused.returncode == 2
    assert "on behalf of @LOGIN" in refused.stderr
    assert _hook("gh pr comment 5 -b hi").returncode == 0
    assert _hook("ls", **ON).returncode == 0
    # A command that also mentions a push still reaches this check.
    assert _hook("gh pr comment 5 -b 'please push'", **ON).returncode == 2
