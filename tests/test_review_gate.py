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
    return SimpleNamespace(
        git=Mock(side_effect=git), POLICY_FILE=tmp_path / "other-policy.json",
        second_family_check=lambda result, text, sensitive, families, *a, **k: (result, text),
        WAIVER_NEVER=(gate.POLICY_PATH,), main=Mock(return_value=0), post_check=Mock(),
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
    # This change's own files are untracked until it is committed.
    tracked += [str(p.relative_to(ROOT)) for p in (ROOT / "scripts/dev").iterdir()]
    tracked.append(".github/workflows/review-gate.yml")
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
    engine.post_check.assert_not_called()
    assert engine.POLICY_FILE == tmp_path / gate.POLICY_PATH
    assert "scripts/dev/plugin_review_gate.py" in engine.WAIVER_NEVER


def test_missing_policy_publishes_action_required_instead_of_running(tmp_path):
    engine = _fake_engine(tmp_path)
    engine.git.side_effect = SystemExit("missing object")
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    engine.main.assert_not_called()
    assert engine.post_check.call_args.args[2:4] == ("abc123", "action_required")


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
    assert engine.post_check.call_args.args[3] == "action_required"


def test_closed_pull_request_gets_no_check_on_a_policy_error(tmp_path):
    engine = _fake_engine(tmp_path)
    engine.git.side_effect = SystemExit("missing object")
    engine.gh_json.return_value = {"state": "closed"}
    assert gate.run_gate(engine, root=tmp_path, repo="owner/plugin", pr=7) == 1
    engine.post_check.assert_not_called()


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
    assert 'git show "origin/master:$GATE"' in text
    assert "GATE=scripts/dev/plugin_review_gate.py" in text
    env = {"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": str(tmp_path),
           "UNITARES_REVIEW_ENGINE_SOURCE": str(tmp_path / "absent")}
    run = subprocess.run([str(REVIEW_SH), "key"], env=env, text=True, capture_output=True, timeout=30)
    assert run.returncode == 2
    assert "UNITARES_REVIEW_ENGINE_SOURCE" in run.stderr or "ENGINE_COMMIT" in run.stderr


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
    for name in ("main", "git", "gh_json", "post_check", "sensitive_paths"):
        assert callable(getattr(engine, name)), name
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


def test_pinned_engine_waiver_limits_keep_the_gate_files_out(engine):
    never = engine.waiver_policy(POLICY)["never_waive"]
    for path in ("scripts/dev/plugin_review_gate.py", gate.POLICY_PATH,
                 "scripts/dev/review.sh", ".github/workflows/review-gate.yml"):
        assert path in never
