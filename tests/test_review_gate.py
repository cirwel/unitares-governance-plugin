"""The review gate: this repository's policy, launcher, workflow and review.sh.

No GitHub, network or model calls. The tests against the real engine read the
pinned commit from a local cirwel/unitares checkout (UNITARES_REVIEW_ENGINE_REPO,
which CI sets, or a `unitares` directory beside this repository) and skip
when there is none.
"""
from __future__ import annotations

import fnmatch
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("plugin_review_gate", ROOT / "scripts/dev/plugin_review_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
POLICY = (ROOT / gate.POLICY_PATH).read_text()
WORKFLOW = (ROOT / ".github/workflows/review-gate.yml").read_text()
REVIEW_SH = ROOT / "scripts/dev/review.sh"


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, text=True, capture_output=True).stdout


def _policy_repo(tmp_path: Path, text: str = POLICY) -> Path:
    repo = tmp_path / "repo"
    (repo / "scripts/dev").mkdir(parents=True)
    (repo / gate.POLICY_PATH).write_text(text)
    _git(repo, "init", "-q", "-b", "master")
    _git(repo, "add", ".")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "policy")
    return repo


def _fake_engine(tmp_path: Path, *, base: str = POLICY, default: str = POLICY):
    def git(*args):
        return default if args[1].startswith("HEAD:") else base
    published = Mock()  # the launcher wraps post_check; this is what gets called
    return SimpleNamespace(
        published=published,
        git=Mock(side_effect=git), POLICY_FILE=tmp_path / "other-policy.json",
        second_family_check=lambda result, text, sensitive, families, *a, **k: (result, text),
        base_policy_paths=lambda base: [],
        WAIVER_NEVER=(gate.POLICY_PATH,), main=Mock(return_value=0), post_check=published,
        gh_json=Mock(return_value={"state": "open", "head": {"sha": "abc123"}, "base": {"ref": "master"}}),
    )


# --- policy ----------------------------------------------------------------


def test_policy_covers_hooks_identity_and_the_gate_itself():
    paths = gate.policy_paths(POLICY)
    for path in (*gate.PROTECTED_PATHS, "hooks/post-stop", "hooks/codex-hooks.json",
                 "scripts/identity_sidecar.py", "scripts/_http_auth.py"):
        assert any(fnmatch.fnmatchcase(path, p) for p in paths), path


def test_policy_leaves_the_automated_deliveries_alone():
    paths = gate.policy_paths(POLICY)
    for path in (*gate.AUTOMATED_PATHS, "skills/governance-lifecycle/SKILL.md"):
        assert not any(fnmatch.fnmatchcase(path, p) for p in paths), path


def test_every_policy_pattern_matches_a_tracked_file():
    """A renamed file must not leave its protection behind under the old name."""
    tracked = _git(ROOT, "ls-files").splitlines()
    for pattern in gate.policy_paths(POLICY):
        assert any(fnmatch.fnmatchcase(path, pattern) for path in tracked), pattern


def test_waiver_can_never_cover_the_gate():
    never = json.loads(POLICY)["waiver"]["never_waive"]
    for path in ("scripts/dev/plugin_review_gate.py", gate.POLICY_PATH,
                 "scripts/dev/review.sh", ".github/workflows/review-gate.yml"):
        assert path in never


@pytest.mark.parametrize("text", [
    "not json", "[]", "{}", '{"second_family_paths": []}',
    '{"second_family_paths": ["elsewhere.py"]}',
    json.dumps({"second_family_paths": ["*"]}),  # would hold every mirror and bump
    json.dumps({**json.loads(POLICY), "proposal_advisory": True}),
    json.dumps({**json.loads(POLICY),
                "second_family_paths": json.loads(POLICY)["second_family_paths"] + ["skills/*"]}),
])
def test_bad_policies_are_refused(text):
    with pytest.raises(gate.PolicyError):
        gate.policy_paths(text)


# --- launcher ----------------------------------------------------------------


def test_valid_policy_runs_the_engine_ci_command(tmp_path):
    (tmp_path / "scripts/dev").mkdir(parents=True)
    (tmp_path / gate.POLICY_PATH).write_text(POLICY)
    engine = _fake_engine(tmp_path)
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 0
    engine.main.assert_called_once_with(["--pr", "7", "ci", "--repo", "owner/plugin", "--post-status"])
    engine.published.assert_not_called()
    assert engine.POLICY_FILE == tmp_path / gate.POLICY_PATH
    assert "scripts/dev/plugin_review_gate.py" in engine.WAIVER_NEVER


def test_missing_policy_publishes_action_required_instead_of_running(tmp_path):
    engine = _fake_engine(tmp_path)
    engine.git.side_effect = SystemExit("missing object")
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    engine.main.assert_not_called()
    assert engine.published.call_args.args[2:4] == ("abc123", "action_required")


def test_checked_out_policy_that_differs_from_its_commit_is_refused(tmp_path):
    (tmp_path / "scripts/dev").mkdir(parents=True)
    (tmp_path / gate.POLICY_PATH).write_text('{"second_family_paths": ["*"]}')
    engine = _fake_engine(tmp_path)
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    engine.main.assert_not_called()


def test_bad_policy_on_the_pull_request_base_replaces_an_earlier_green_check(tmp_path):
    (tmp_path / "scripts/dev").mkdir(parents=True)
    (tmp_path / gate.POLICY_PATH).write_text(POLICY)
    engine = _fake_engine(tmp_path, base="malformed")
    engine.main.side_effect = lambda argv: engine.base_policy_paths("origin/other-base")
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    assert engine.published.call_args.args[3] == "action_required"


def test_closed_pull_request_gets_no_check_on_a_policy_error(tmp_path):
    engine = _fake_engine(tmp_path)
    engine.git.side_effect = SystemExit("missing object")
    engine.gh_json.return_value = {"state": "closed"}
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    engine.published.assert_not_called()


def test_engine_checkout_at_another_revision_is_refused_before_import(tmp_path, monkeypatch):
    source = tmp_path / "scripts/dev/review_gate.py"
    source.parent.mkdir(parents=True)
    source.write_text("raise AssertionError('unpinned code executed')\n")
    monkeypatch.setattr(gate.subprocess, "check_output",
                        Mock(side_effect=["0" * 40, source.read_bytes()]))
    with pytest.raises(ValueError, match="unchanged pinned revision"):
        gate.load_engine(tmp_path)


def test_engine_file_that_differs_from_the_pinned_commit_is_refused(tmp_path, monkeypatch):
    source = tmp_path / "scripts/dev/review_gate.py"
    source.parent.mkdir(parents=True)
    source.write_text("raise AssertionError('edited code executed')\n")
    monkeypatch.setattr(gate.subprocess, "check_output",
                        Mock(side_effect=[gate.ENGINE_COMMIT + "\n", b"the committed file\n"]))
    with pytest.raises(ValueError, match="unchanged pinned revision"):
        gate.load_engine(tmp_path)


# --- workflow and review.sh ---------------------------------------------------


def test_workflow_runs_default_branch_code_and_the_exact_pinned_engine():
    assert "ref: ${{ github.event.repository.default_branch }}" in WORKFLOW
    assert f"repository: cirwel/unitares\n          ref: {gate.ENGINE_COMMIT}\n" in WORKFLOW
    assert "sparse-checkout: scripts/dev/review_gate.py" in WORKFLOW
    assert "python3 -I scripts/dev/plugin_review_gate.py --engine-checkout .review-engine" in WORKFLOW
    for event in ("pull_request_target:", "issue_comment:", "pull_request_review:",
                  "pull_request_review_comment:"):
        assert event in WORKFLOW
    # Never the pull request's code, never more than a check write, no secrets.
    assert "pull_request.head.sha" not in WORKFLOW and "pull_request.head.ref" not in WORKFLOW
    assert "refs/pull" not in WORKFLOW
    assert "working-directory" not in WORKFLOW
    assert "secrets." not in WORKFLOW
    assert WORKFLOW.count("persist-credentials: false") == 2
    permissions = WORKFLOW.split("permissions:\n")[1].split("\n\n")[0]
    assert sorted(line.strip() for line in permissions.splitlines()) == [
        "checks: write", "contents: read", "issues: read", "pull-requests: read"]


def test_review_sh_help_and_background_refusal_need_no_engine(tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}
    assert os.access(REVIEW_SH, os.X_OK)
    shown = subprocess.run([str(REVIEW_SH), "--help"], env=env, text=True, capture_output=True, timeout=20)
    assert shown.returncode == 0 and "--reviewer" in shown.stdout
    refused = subprocess.run([str(REVIEW_SH), "--reviewer", "codex", "--background"],
                             env=env, text=True, capture_output=True, timeout=20)
    assert refused.returncode == 2 and "--background" in refused.stderr


def test_review_sh_reads_its_pin_from_the_launcher_and_refuses_a_missing_engine(tmp_path):
    text = REVIEW_SH.read_text()
    assert 'git show "origin/master:$GATE" > "$LAUNCHER"' in text
    # The engine is reached only through the launcher, never run bare.
    assert 'python3 -I -u "$LAUNCHER" --engine-checkout "$ENGINE" --local' in text
    assert "review_gate.py" not in text.split("set -euo pipefail")[1].replace("plugin_review_gate.py", "").replace(
        '-L "$ENGINE/scripts/dev/review_gate.py"', "")
    assert "GATE=scripts/dev/plugin_review_gate.py" in text
    env = {"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": str(tmp_path),
           "UNITARES_REVIEW_ENGINE_SOURCE": str(tmp_path / "absent")}
    run = subprocess.run([str(REVIEW_SH), "key"], env=env, text=True, capture_output=True, timeout=30)
    assert run.returncode == 2
    # Reaching the engine lookup means the pin was read.
    assert "no cirwel/unitares checkout" in run.stderr and "ENGINE_COMMIT" not in run.stderr


def test_review_sh_pin_pattern_reads_the_launchers_commit():
    pattern = REVIEW_SH.read_text().split("pin_from() {\n")[1].split("\n}")[0].strip()
    assert pattern.startswith("sed -nE '") and pattern.endswith("'")
    read = subprocess.run(["sed", "-nE", pattern[len("sed -nE '"):-1]],
                          input=(ROOT / "scripts/dev/plugin_review_gate.py").read_text(),
                          text=True, capture_output=True, check=True).stdout.split()
    assert read == [gate.ENGINE_COMMIT]


def test_review_sh_help_works_from_another_directory(tmp_path):
    shown = subprocess.run(["./dev/review.sh", "--help"], cwd=ROOT / "scripts", text=True,
                           capture_output=True, timeout=20,
                           env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    assert shown.returncode == 0 and "--reviewer" in shown.stdout


def test_plugin_manifests_point_only_at_paths_the_policy_covers():
    """The manifests change on every version bump, so the policy cannot list
    them. What they point at is pinned here instead, and this file is listed."""
    paths = gate.policy_paths(POLICY)
    claude = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
    assert "hooks" not in claude and "mcpServers" not in claude
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    entry = next(p for p in market["plugins"] if p["name"] == claude["name"])
    assert "hooks" not in entry and "mcpServers" not in entry
    # The optional hooks plugin's components live only in its covered directory.
    extra = [p for p in market["plugins"] if p["name"] != claude["name"]]
    assert [(p["name"], p["source"]) for p in extra] == [("unitares-hooks", "./plugins/unitares-hooks")]
    # Allow-listed: any component key (hooks, mcpServers, lspServers...) fails here.
    assert set(extra[0]) <= {"name", "description", "author", "source", "category"}
    assert codex["mcpServers"] == "./.codex-mcp.json"
    assert "hooks" not in codex and not (ROOT / "hooks/hooks.json").exists()
    # A portable root manifest could override the Codex manifest pinned here.
    assert not (ROOT / "plugin.json").exists()
    # The optional hook templates and launcher still need independent review.
    for target in ("./hooks/claude-hooks.json", "./hooks/claude_with_hooks.py", "./hooks/agy-hooks.json",
                   "./hooks/codex-hooks.json", codex["mcpServers"], "./.mcp.json", "./tests/test_review_gate.py",
                   "./plugins/unitares-hooks/.claude-plugin/plugin.json", "./plugins/unitares-hooks/hooks/hooks.json",
                   "./plugins/unitares-hooks/runner/run-hook", "./plugins/unitares-hooks/runner/find_main_plugin.py"):
        assert (ROOT / target).is_file(), target
        assert any(fnmatch.fnmatchcase(target[2:], p) for p in paths), target


def test_launcher_refuses_an_engine_without_the_names_it_replaces(tmp_path):
    (tmp_path / "scripts/dev").mkdir(parents=True)
    (tmp_path / gate.POLICY_PATH).write_text(POLICY)
    engine = _fake_engine(tmp_path)
    del engine.base_policy_paths
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    engine.main.assert_not_called()
    assert engine.published.call_args.args[3] == "action_required"


# --- the real pinned engine ----------------------------------------------------


def _engine_repo() -> str | None:
    for candidate in (os.environ.get("UNITARES_REVIEW_ENGINE_REPO"), str(ROOT.parent / "unitares"),
                      str(Path(_git(ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
                          .parent.parent / "unitares")):
        if candidate and subprocess.run(
                ["git", "-C", candidate, "cat-file", "-e", f"{gate.ENGINE_COMMIT}^{{commit}}"],
                capture_output=True).returncode == 0:
            return candidate
    return None


@pytest.fixture()
def engine(tmp_path, monkeypatch):
    source_repo = _engine_repo()
    if not source_repo:
        if os.environ.get("UNITARES_REVIEW_ENGINE_REPO"):
            pytest.fail("UNITARES_REVIEW_ENGINE_REPO does not contain the pinned engine commit")
        pytest.skip("no cirwel/unitares checkout with the pinned engine commit")
    source = tmp_path / "engine.py"
    source.write_bytes(subprocess.check_output(
        ["git", "-C", source_repo, "show", f"{gate.ENGINE_COMMIT}:scripts/dev/review_gate.py"]))
    spec = importlib.util.spec_from_file_location("plugin_engine_under_test", source)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    repo = _policy_repo(tmp_path)
    monkeypatch.chdir(repo)
    gate.install_policy(module, repo)
    return module


def test_pinned_engine_has_everything_the_launcher_replaces(engine):
    import inspect
    for name in ("main", "git", "gh_json", "post_check", "sensitive_paths"):
        assert callable(getattr(engine, name)), name
    # The check command must still look these up by the names replaced.
    ci = inspect.getsource(engine.cmd_ci)
    for call in ("base_policy_paths(", "second_family_check(", "base_waiver_policy(", "proposal_advisory("):
        assert call in ci, call
    assert "POLICY_FILE" in inspect.getsource(engine.second_family_paths)
    assert "scripts/dev/plugin_review_gate.py" in engine.WAIVER_NEVER
    assert engine.POLICY_FILE.read_text() == POLICY


def test_pinned_engine_reads_this_repositorys_policy_from_the_base(engine):
    paths = engine.base_policy_paths("HEAD")
    assert paths == json.loads(POLICY)["second_family_paths"]
    changed = ["hooks/post-stop", "skills/knowledge-graph/SKILL.md", "README.md", "scripts/checkin.py"]
    assert engine.sensitive_paths(changed, paths) == ["hooks/post-stop"]
    with pytest.raises(gate.PolicyError):
        engine.base_policy_paths("no-such-ref")


def test_pinned_engine_holds_sensitive_changes_until_two_other_families_pass(engine):
    check = engine.second_family_check
    sensitive = ["hooks/post-stop"]
    # No review at all: a warning on an ordinary change, blocking on a listed path.
    assert check("neutral", "UNREVIEWED", [], set(), set())[0] == "neutral"
    assert check("neutral", "UNREVIEWED", sensitive, set(), set())[0] == "action_required"
    # One other family, the author's own family, or unknown authorship: held.
    assert check("success", "CLEAN", sensitive, {"openai"}, {"anthropic"})[0] == "action_required"
    assert check("success", "CLEAN", sensitive, {"openai", "anthropic"}, {"anthropic"})[0] == "action_required"
    assert check("success", "CLEAN", sensitive, {"openai", "google"}, set())[0] == "action_required"
    # Two families that did not write it: passes. An ordinary change needs one record.
    assert check("success", "CLEAN", sensitive, {"openai", "google"}, {"anthropic"})[0] == "success"
    assert check("success", "CLEAN", [], {"openai"}, {"anthropic"})[0] == "success"


def test_pinned_engine_counts_hosted_families_and_holds_capability_changes(engine):
    assert engine.reviewer_family("glm-5.3") == "zhipu"
    assert engine.reviewer_family("grok-4.7") == "xai"
    assert engine.reviewer_family("grok") is None
    assert engine.reviewer_family("deepseek-v3.2") == "deepseek"
    check = engine.second_family_check
    # Unreviewed stays a warning; one family is held; two pass.
    assert check("neutral", "UNREVIEWED", [], set(), {"anthropic"}, capability=True)[0] == "neutral"
    assert check("success", "CLEAN", [], {"openai"}, {"anthropic"}, capability=True)[0] == "action_required"
    assert check("success", "CLEAN", [], {"openai", "xai"}, {"anthropic"}, capability=True)[0] == "success"


def test_pinned_engine_waiver_limits_keep_the_gate_files_out(engine):
    # An empty policy: only what the engine and the launcher fix in code.
    never = engine.waiver_policy("{}")["never_waive"]
    for path in ("scripts/dev/plugin_review_gate.py", gate.POLICY_PATH,
                 "scripts/dev/review.sh", ".github/workflows/review-gate.yml"):
        assert path in never


def test_pinned_engine_unreviewed_text_points_at_this_repository(engine, monkeypatch):
    conclusion, description = engine.review_check(None)
    assert conclusion == "neutral" and gate.ENGINE_UNREVIEWED_ADVICE in description
    assert gate.ENGINE_GUIDE in __import__("inspect").getsource(engine.cmd_ci)
    sent = {}
    monkeypatch.setattr(engine, "gh_json", lambda *a: [{"check_runs": []}])
    monkeypatch.setattr(engine, "_launch", lambda cmd, **kw: sent.update(json.loads(kw["input"])))
    engine.post_check("owner/plugin", 7, "abc123", conclusion, description,
                      f"https://github.com/owner/plugin/blob/master/{gate.ENGINE_GUIDE}")
    assert "review-requested" not in sent["output"]["title"]
    assert "scripts/dev/review.sh --reviewer PROVIDER" in sent["output"]["title"]
    assert sent["details_url"] == "https://github.com/owner/plugin/blob/master/CONTRIBUTING.md#the-review-check"
    assert "### The `review` check" in (ROOT / "CONTRIBUTING.md").read_text()


# Scripts a hook runs that are deliberately outside the two-family list: they
# report, recall or log, and decide neither identity nor where requests go.
# scripts/checkin.py is here only because the automated version bump edits it.
HOOK_SCRIPTS_NOT_LISTED = {
    "_freshness_warning.py", "activity_observer.py", "anchor_bind_report.py",
    "auto_checkin_decision.py", "checkin.py", "compaction_report.py", "continuity_probe.py",
    "edit_hook_event.py", "failure_reflex.py", "hook_invocations.py", "kg_recall.py",
    "merged_pr_guard.py", "post_label_guard.py", "presence_release.py", "prompt_recall.py",
    "runtime_observer.py", "safe_append_log.py", "substrate_floor.py", "tool_outcomes.py",
}


def test_every_script_a_hook_runs_is_listed_or_deliberately_left_out():
    """A new script wired into a hook needs a decision, not a default."""
    import re
    paths = gate.policy_paths(POLICY)
    named = set()
    for hook in (ROOT / "hooks").iterdir():
        if hook.is_file():
            for name in re.findall(r"scripts/([\w.-]+)", hook.read_text(errors="ignore")):
                if (ROOT / "scripts" / name).is_file():
                    named.add(name)
    listed = {n for n in named if any(fnmatch.fnmatchcase(f"scripts/{n}", p) for p in paths)}
    assert named - listed == HOOK_SCRIPTS_NOT_LISTED
    assert len(named) > 20


# --- review.sh's path through the launcher --------------------------------------


def _local_engine(tmp_path, *, master: str | None = POLICY, base: str | None = POLICY):
    engine = _fake_engine(tmp_path)

    def git(*args):
        text = master if args[1].startswith("origin/master:") else base
        if text is None:
            raise SystemExit("missing object")
        return text
    engine.git = Mock(side_effect=git)
    return engine


def test_local_run_uses_origin_masters_policy_and_the_same_rules(tmp_path):
    engine = _local_engine(tmp_path)
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    gate.install_local_policy(engine, tmp_path, scratch)
    assert engine.POLICY_FILE.read_text() == POLICY and engine.POLICY_FILE.parent == scratch
    assert engine.base_policy_paths("origin/master") == json.loads(POLICY)["second_family_paths"]
    assert engine.second_family_check("neutral", "UNREVIEWED", ["hooks/x"], set())[0] == "action_required"
    assert "scripts/dev/plugin_review_gate.py" in engine.WAIVER_NEVER


def test_local_run_falls_back_to_the_checkout_only_when_master_has_no_policy(tmp_path, capsys):
    (tmp_path / "scripts/dev").mkdir(parents=True)
    (tmp_path / gate.POLICY_PATH).write_text(POLICY)
    engine = _local_engine(tmp_path, master=None, base=None)
    gate.install_local_policy(engine, tmp_path, tmp_path)
    assert "using this checkout's" in capsys.readouterr().err
    # A base without a policy gets this repository's, never the engine's own.
    assert engine.base_policy_paths("origin/old-base") == json.loads(POLICY)["second_family_paths"]


def test_local_run_refuses_a_bad_policy_and_passes_arguments_through(tmp_path):
    bad = _local_engine(tmp_path, master='{"second_family_paths": ["*"]}')
    assert gate.run_local(bad, root=tmp_path, argv=["key"]) == 2
    bad.main.assert_not_called()
    good = _local_engine(tmp_path)
    assert gate.run_local(good, root=tmp_path, argv=["--pr", "7", "review", "--reviewer", "codex"]) == 0
    good.main.assert_called_once_with(["--pr", "7", "review", "--reviewer", "codex"])


@pytest.mark.parametrize("given, sent", [
    ("--reviewer codex", "review --reviewer codex"),
    ("review --reviewer codex", "review --reviewer codex"),
    ("key", "key"),
    ("--pr 42 record notes.md", "--pr 42 record notes.md"),
    ("--pr 42 --reviewer codex", "--pr 42 review --reviewer codex"),
    ("--base origin/x --pr=42 dispose", "--base origin/x --pr=42 dispose"),
])
def test_review_sh_puts_engine_options_before_the_command(given, sent, tmp_path):
    """Run the script's own routing lines with a stand-in for the launcher."""
    text = REVIEW_SH.read_text()
    routing = text[text.index("# --pr and --base belong to the engine itself"):]
    script = tmp_path / "route.sh"
    script.write_text("set -euo pipefail\nLAUNCHER=l ENGINE=e CALLER_DIR=/ PROJECT_ROOT=/\n"
                      "python3() { shift 6; echo \"$@\"; }\n" + routing)
    out = subprocess.run(["/bin/bash", str(script), *given.split()], text=True, capture_output=True, timeout=20)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == sent


def test_pinned_engine_takes_the_local_rules_too(engine, tmp_path):
    scratch = tmp_path / "local"
    scratch.mkdir()
    # No origin/master in the temporary repository: the checkout's copy is used.
    gate.install_local_policy(engine, Path.cwd(), scratch)
    assert engine.sensitive_paths(["hooks/post-stop", "README.md"], engine.base_policy_paths("HEAD")) == ["hooks/post-stop"]
    assert engine.second_family_paths() == json.loads(POLICY)["second_family_paths"]


def test_local_run_reports_a_bad_base_policy_as_unreviewed_not_as_findings(tmp_path):
    engine = _local_engine(tmp_path, base="malformed")
    engine.main.side_effect = lambda argv: engine.base_policy_paths("origin/other-base")
    assert gate.run_local(engine, root=tmp_path, argv=["review"]) == 2


def test_command_line_hands_everything_after_local_to_the_engine(tmp_path, monkeypatch):
    engine = _local_engine(tmp_path)
    monkeypatch.setattr(gate, "load_engine", lambda checkout: engine)
    monkeypatch.chdir(tmp_path)
    forwarded = ["--pr", "7", "record", "--", "-notes.md", "--local"]
    assert gate.main(["--engine-checkout", str(tmp_path), "--local", *forwarded]) == 0
    engine.main.assert_called_once_with(forwarded)


def test_command_line_runs_the_check_without_local(tmp_path, monkeypatch):
    (tmp_path / "scripts/dev").mkdir(parents=True)
    (tmp_path / gate.POLICY_PATH).write_text(POLICY)
    engine = _fake_engine(tmp_path)
    monkeypatch.setattr(gate, "load_engine", lambda checkout: engine)
    monkeypatch.chdir(tmp_path)
    assert gate.main(["--engine-checkout", str(tmp_path), "--repo", "owner/plugin", "--pr", "7"]) == 0
    engine.main.assert_called_once_with(["--pr", "7", "ci", "--repo", "owner/plugin", "--post-status"])
    with pytest.raises(SystemExit):
        gate.main(["--engine-checkout", str(tmp_path)])


def test_review_sh_makes_environment_paths_absolute_and_cleans_up_on_signals():
    text = REVIEW_SH.read_text()
    helper = text[text.index("absolute() {"):text.index("\n}\n", text.index("absolute() {")) + 3]
    def run(value):
        return subprocess.run(["/bin/bash", "-c", f'CALLER_DIR=/work\n{helper}\nabsolute "$1"', "_", value],
                              text=True, capture_output=True, check=True).stdout.strip()
    assert run("canonical-projects/unitares") == "/work/canonical-projects/unitares"
    assert run("/tmp/engine///") == "/tmp/engine"
    assert run("/") == "/"
    assert 'ENGINE_SOURCE="$(absolute "$UNITARES_REVIEW_ENGINE_SOURCE")"' in text
    assert 'ENGINE="$(absolute "${UNITARES_REVIEW_ENGINE_DIR:-' in text
    assert "trap 'exit 130' INT" in text and "trap 'exit 143' TERM" in text


def test_check_run_fails_cleanly_when_the_engine_cannot_publish(tmp_path, capsys):
    engine = _fake_engine(tmp_path)
    del engine.post_check
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    assert "no post_check" in capsys.readouterr().err
    engine.main.assert_not_called()


def test_review_sh_locks_the_engine_tree_only_after_verifying_it():
    text = REVIEW_SH.read_text()
    assert text.index("refusing to run it") < text.index("worktree lock --reason")
    assert "worktree remove --force --force" in text


def test_review_sh_leaves_arguments_alone_and_says_where_a_file_is_read_from(tmp_path):
    text = REVIEW_SH.read_text()
    routing = text[text.index("# --pr and --base belong to the engine itself"):]
    for name in ("notes.md", "codex", "record"):
        (tmp_path / name).write_text("")
    script = tmp_path / "route.sh"
    script.write_text(f"set -euo pipefail\nLAUNCHER=l ENGINE=e CALLER_DIR={tmp_path} PROJECT_ROOT=/elsewhere\n"
                      "python3() { shift 6; echo \"$@\"; }\n" + routing)
    given = ["record", "--emit", "notes.md", "--reviewer-name", "codex"]
    out = subprocess.run(["/bin/bash", str(script), *given], text=True, capture_output=True, timeout=20)
    assert out.stdout.strip() == " ".join(given)
    assert "read from /elsewhere" in out.stderr
    quiet = subprocess.run(["/bin/bash", str(script), "--reviewer", "codex"], text=True, capture_output=True, timeout=20)
    assert quiet.stdout.strip() == "review --reviewer codex" and quiet.stderr == ""


def test_every_workflow_is_on_the_list():
    paths = gate.policy_paths(POLICY)
    for workflow in (ROOT / ".github/workflows").iterdir():
        assert any(fnmatch.fnmatchcase(f".github/workflows/{workflow.name}", p) for p in paths), workflow.name
    # Dependabot's own configuration and the funding file are not workflows.
    assert not any(fnmatch.fnmatchcase(".github/dependabot.yml", p) for p in paths)


def test_workflow_comment_filter_uses_the_pinned_engines_markers(engine):
    """Records, dispositions and waivers must each wake the check."""
    assert f"'{engine.MARKER}'" in WORKFLOW and f"'{engine.WAIVER_MARKER}'" in WORKFLOW
    assert f"'{engine.CODEX_BOT}'" in WORKFLOW
    record = engine.Record(key="k", verdict="FINDINGS", findings=1, disposed=True, reviewer="codex")
    assert engine.MARKER in engine.render_marker(record)  # a disposition carries the record marker
