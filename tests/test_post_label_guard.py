from __future__ import annotations

import json
import os
import random
from pathlib import Path
import subprocess
import time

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
    "cat <<'EOF' | gh pr comment 5 -F -\n{}\nEOF",
    "gh pr comment 5 -F - <<< '{}'",
    "gh pr comment 5 -F - 3</dev/null <<'EOF'\n{}\nEOF",
    "cat 2>/dev/null <<'EOF' |\n{}\nEOF\n  gh pr comment 5 -F -",
    "gh pr comment 5 -F - <<'A' 3<<'B'\n{}\nA\nother\nB",
    "timeout 30 gh pr comment 5 -b '{}'",
    "gh api -f body='{}' -- repos/o/r/issues/5/comments",
    "gh pr comment 5 --body $'{}\\n\\nIt\\'s fine'",
    "gh pr review 5 -rb '{}'",
    "gh --repo=o/r pr comment 5 -b '{}'",
    "gh -Ro/r issue comment 5 -b '{}'",
    "gh pr -R o/r comment 5 -b '{}'",
    "gh issue create -t -b -b '{}'",
    "gh api https://api.github.com/repos/o/r/issues -f title=x -f body='{}'",
    "for n in 1 2; do gh pr comment $n -b '{}'; done",
    "if gh pr comment 5 -b '{}'; then :; fi",
    "{ gh pr comment 5 -b '{}'; }",
    "nohup gh pr comment 5 -b '{}' > log 2>&1 &",
    "gh pr close 5 -c '{}'",
    "gh issue close 5 --reason completed --comment '{}'",
    "gh pr reopen 5 -c '{}'",
    "# post the reviewer's findings\ngh pr comment 5 -b '{}'",
    "gh issue create -t '-broken thing' -b '{}'",
    "gh api repos/o/r/pulls/5/reviews --input - <<'EOF'\n{\"event\": \"COMMENT\", \"body\": \"{}\"}\nEOF",
    "gh api repos/o/r/issues --input - <<'EOF'\n{\"title\": \"" + LABEL + "\", \"body\": \"{}\"}\nEOF",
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
    "gh pr comment 5 --body \"$(./render.sh)\"",
    "ls # later; gh pr comment 5 -b hi",
    "cat > notes.md <<\\EOF\ngh pr comment 5 -b hi\nEOF",
    "cat > notes.md <<'END-OF-DOC'\ngh pr comment 5 -b hi\nEND-OF-DOC",
    "gh api repos/o/r/pulls/5/reviews -f event=APPROVE",
    "gh api repos/o/r/pulls/5/reviews --input - <<'EOF'\n{\"event\": \"APPROVE\"}\nEOF",
    "gh api -X GET repos/o/r/issues/5/comments -f body=hi",
    "gh pr close 5 --delete-branch",
    "echo $((1<<2)) && ls",
    "gh pr comment 5 -F - <<EOF\n$BODY\nEOF",
    "gh pr comment 5 -b \"Looks good\n\n$FOOTER\"",
    "gh api repos/o/r/issues/5/comments --input - <<< \"{\\\"body\\\": \\\"$TEXT\\\"}\"",
    "time echo gh pr comment 5 -b hi",
    "gh pr comment 5 -b \"> Posted by Claude Code (AI agent) on behalf of @$LOGIN\n\nhi\"",
    "gh pr comment 5 -F - <<EOF\n> Posted by Claude Code (AI agent) on behalf of @${LOGIN}\n\nhi\nEOF",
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
    (tmp_path / "b.json").write_text(json.dumps({"body": "hi"}))
    assert _run("gh api repos/o/r/issues/5/comments --input b.json", tmp_path) == guard.BLOCK


@pytest.mark.parametrize("before", [
    "git commit -m \"$(cat <<'EOF'\nfix: x\nEOF\n)\" && git push && ",
    "python3 - <<'PY'\nprint(1)\nPY\n",
])
def test_an_unrelated_heredoc_does_not_decide(tmp_path, before):
    (tmp_path / "reply.md").write_text(LABEL)
    assert _run(before + "gh pr comment 5 -F reply.md", tmp_path) == guard.ALLOW
    assert _run(before + 'gh pr comment 5 --body "$BODY"', tmp_path) == guard.ALLOW
    (tmp_path / "reply.md").write_text("hi")
    assert _run(before.replace("fix: x", LABEL).replace("print(1)", LABEL)
                + "gh pr comment 5 -F reply.md", tmp_path) == guard.BLOCK


def test_each_heredoc_belongs_to_its_own_command():
    two = "gh pr comment 5 -F - <<'A'\n{}\nA\ngh pr comment 6 -F - <<'B'\n{}\nB"
    assert _run(two.replace("{}", LABEL)) == guard.ALLOW
    assert _run(two.replace("{}", LABEL, 1)) == guard.BLOCK
    assert _run(two.replace("{}", "hi", 1).replace("{}", LABEL)) == guard.BLOCK


@pytest.mark.parametrize("edit", [
    "printf '%s\\n\\nhi\\n' '" + LABEL + "' > b.md && ",
    "sed -i '' '1s/^/" + LABEL + "/' b.md && ",
    "echo hi | tee b.md && ",
    "./render b.md && ",
    "python3 - <<'PY'\nopen('b.md', 'w').write('x')\nPY\n",
])
def test_a_file_the_command_may_have_changed_is_not_judged(tmp_path, edit):
    (tmp_path / "b.md").write_text("hi")
    assert _run("gh pr comment 5 -F b.md", tmp_path) == guard.BLOCK
    assert _run(edit + "gh pr comment 5 -F b.md", tmp_path) == guard.ALLOW


@pytest.mark.parametrize("before", ["cat b.md", "test -s b.md", "if [ -s b.md ]; then echo b.md; fi"])
def test_reading_the_file_first_does_not_hide_it(tmp_path, before):
    (tmp_path / "b.md").write_text("hi")
    assert _run(before + " && gh pr comment 5 -F b.md", tmp_path) == guard.BLOCK


def test_only_what_runs_before_the_post_can_have_changed_its_file(tmp_path):
    (tmp_path / "b.md").write_text("hi")
    later = "\npython3 - <<'PY'\nprint('b.md')\nPY"
    assert _run("gh pr comment 5 -F b.md" + later, tmp_path) == guard.BLOCK
    write = "cat > b.md <<'EOF'\nhi\nEOF\n"
    assert _run(write + "gh pr comment 5 -F b.md", tmp_path) == guard.BLOCK
    assert _run(write + "./render b.md\ngh pr comment 5 -F b.md", tmp_path) == guard.ALLOW


def test_an_empty_redirect_line_is_its_own_command(tmp_path):
    (tmp_path / "b.md").write_text("hi")
    assert _run("> b.md\ngh pr comment 5 -F b.md", tmp_path) == guard.ALLOW
    assert _run("> other.md\ngh pr comment 5 -F b.md", tmp_path) == guard.BLOCK


def test_files_are_read_only_for_a_post(tmp_path, monkeypatch):
    read = []
    monkeypatch.setattr(guard, "_read", lambda path: read.append(Path(path).name) or "hi")
    _run("cat secret.txt > copy.txt && gh pr view 5", tmp_path)
    _run("cat secret.txt > copy.txt && gh pr comment 5 -F note.md", tmp_path)
    assert read == ["note.md"]


@pytest.mark.parametrize("body,expected", [
    (LABEL + "\n\nhi", guard.ALLOW),
    ("hi\n\n<sub>Posted by Codex (AI agent) on behalf of @octocat</sub>\n", guard.ALLOW),
    ("\U0001f916 *Posted by a bot on behalf of [@octocat](https://github.com/octocat)*\n\nhi", guard.ALLOW),
    ("<!-- " + LABEL + " -->\nhi", guard.BLOCK),
    ("Use this line:\n\n" + LABEL + "\n\nas the label", guard.BLOCK),
    ("The note was posted by an agent on behalf of @octocat", guard.BLOCK),
    ("Posted by Mallory on behalf of @octocat\n\nhi", guard.BLOCK),
    ("Posted by Mallory on behalf of @octocat. The bot is on behalf of @x\n\nhi", guard.BLOCK),
])
def test_the_label_has_to_be_visible_and_name_an_agent(tmp_path, body, expected):
    (tmp_path / "b.md").write_text(body)
    assert _run("gh pr comment 5 -F b.md", tmp_path) == expected


def test_inline_review_comments_are_covered_by_one_label(tmp_path):
    def review(**fields):
        (tmp_path / "r.json").write_text(json.dumps({"event": "COMMENT", **fields}))
        return _run("gh api repos/o/r/pulls/5/reviews --input r.json", tmp_path)
    inline = [{"path": "a.py", "line": 1, "body": "hi"}]
    assert review(comments=inline) == guard.BLOCK
    assert review(comments=inline, body=LABEL) == guard.ALLOW
    assert _run("gh api repos/o/r/pulls/5/reviews/9/events -f event=COMMENT -f body=hi") == guard.BLOCK


@pytest.mark.parametrize("odd", ["\u00a0", "\u2003", "\x0b", "\x0c", "\x00", "\u2028"])
def test_unusual_characters_do_not_stall_the_reader(odd):
    assert _run(f"echo a{odd}b {odd} && gh pr comment 5 -b hi") == guard.BLOCK


def test_random_input_always_finishes():
    pick = random.Random(7)
    pieces = list("'\"\\$`;&|()<>#{}\n\t -=ab1") + ["<<EOF\n", "EOF\n", "$(", "<(", "gh pr comment 5 -b ", "\u00a0"]
    started = time.monotonic()
    for _ in range(3000):
        _run("".join(pick.choices(pieces, k=40)))
    assert time.monotonic() - started < 10


def test_directory_changes_are_followed(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.md").write_text("hi")
    (tmp_path / "b.md").write_text(LABEL)
    assert _run("gh pr view 5 && cd sub && gh pr comment 5 -F b.md", tmp_path) == guard.BLOCK
    assert _run("(cd sub && ls); gh pr comment 5 -F b.md", tmp_path) == guard.ALLOW
    for enter in ("{ cd sub; ", "pushd sub && ", "if cd sub; then "):
        assert _run(enter + "gh pr comment 5 -F b.md", tmp_path) == guard.BLOCK
    for unsure in ('cd "$DIR"', "cd -", "popd", "cd"):
        assert _run(unsure + " && gh pr comment 5 -F b.md", tmp_path / "sub") == guard.ALLOW


@pytest.mark.parametrize("body", ["`run()` fails", "```\ncode\n```", "$5 off", "Costs $5"])
def test_literal_markdown_is_not_taken_for_an_expansion(body):
    assert _run(f"gh pr comment 5 -b '{body}'") == guard.BLOCK


def test_a_large_command_is_read_quickly():
    started = time.monotonic()
    assert _run("echo <<A\n" * 5000) == guard.ALLOW
    for filler in ("word ", "-", "<!--", "> ", "posted by ", "posted by an ai "):
        assert _run("gh pr comment 5 -b '" + filler * 50_000 + "'") in (guard.BLOCK, guard.ALLOW)
    for filler in ("$(", "${", "`", "$a"):
        _run("gh pr comment 5 -F - <<EOF\nhi" + filler * 50_000 + "\nEOF")
    assert time.monotonic() - started < 3


def test_every_post_in_a_command_is_checked():
    assert _run(f"gh pr comment 5 -b '{LABEL}' && gh pr comment 6 -b hi") == guard.BLOCK


@pytest.mark.parametrize("env", [{}, {"UNITARES_POST_LABEL": "off"}, {"UNITARES_POST_LABEL": "0"}])
def test_off_by_default(env):
    assert _run("gh pr comment 5 -b hi", env=env) == guard.ALLOW


def test_the_suggested_line_satisfies_the_guard():
    line = next(l for l in guard.refusal_text("claude").splitlines() if l.startswith(">"))
    assert _run(f"gh pr comment 5 -b '{line.replace('LOGIN', 'octocat')}'") == guard.ALLOW
    assert _run(f"gh pr comment 5 -b '{line}'") == guard.BLOCK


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
    assert _hook("gh pr comment 5 -b hi", UNITARES_POST_LABEL=" True").returncode == 2
    assert _hook("ls", **ON).returncode == 0
    # A command that also mentions a push still reaches this check.
    assert _hook("gh pr comment 5 -b 'please push'", **ON).returncode == 2


def test_hook_still_refuses_a_push_to_a_merged_branch(tmp_path):
    """The two checks share the hook; drive the older one through it."""
    subprocess.run(["git", "init", "-q", "-b", "feature/x", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com",
                    "commit", "-q", "--allow-empty", "--no-gpg-sign", "-m", "x"], check=True)
    fake = tmp_path / "bin" / "gh"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\necho '" + json.dumps(
        [{"number": 7, "state": "MERGED", "mergedAt": "2026-01-01T00:00:00Z"}]) + "'\n")
    fake.chmod(0o755)
    path = f"{fake.parent}:{os.environ['PATH']}"
    for command in ("git push", f"git push && gh pr comment 5 -b '{LABEL}'"):
        result = _hook(f"cd {tmp_path} && {command}", PATH=path, **ON)
        assert result.returncode == 2
        assert "#7" in result.stderr
