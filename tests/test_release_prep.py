"""Release-prep planning and proofs against real Git objects; no network."""
from datetime import datetime, timedelta, timezone
import importlib.util
from pathlib import Path
import subprocess

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release_prep", ROOT / "scripts/dev/release-prep.py")
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)

SITE_TEXT = {
    ".claude-plugin/plugin.json": '{{\n  "name": "p",\n  "version": "{v}",\n  "x": 1\n}}\n',
    ".claude-plugin/marketplace.json": '{{\n  "plugins": [\n    {{\n      "version": "{v}",\n'
                                       '      "dep": "9.9.9"\n    }}\n  ]\n}}\n',
    ".codex-plugin/plugin.json": '{{\n  "name": "p",\n  "version": "{v}"\n}}\n',
    "pyproject.toml": '[project]\nname = "p"\nversion = "{v}"\ndeps = ["x==9.9.9"]\n',
    "README.md": "[![Version](https://img.shields.io/badge/version-{v}-blue.svg)](x)\nsee 9.9.9\n",
    "scripts/checkin.py": 'DEFAULT_PLUGIN_VERSION = "{v}"\nOTHER = "9.9.9"\n',
}


def run(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def write_version(root: Path, version: str) -> None:
    for path, text in SITE_TEXT.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text.format(v=version))


def commit(message: str) -> str:
    run("add", "-A")
    run("commit", "-qm", message)
    return run("rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run("init", "-q")
    run("config", "user.email", "fixture@example.invalid")
    run("config", "user.name", "Fixture")
    write_version(tmp_path, "0.1.0")
    (tmp_path / "skills/guide").mkdir(parents=True)
    (tmp_path / "skills/guide/SKILL.md").write_text("one\n")
    commit("release 0.1.0")
    return tmp_path


def test_no_bump_right_after_a_release(repo):
    assert prep.plan("HEAD") is None


def test_loadable_change_needs_the_next_patch(repo):
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    commit("mirror")
    assert prep.plan("HEAD") == ("0.1.0", "0.1.1")


def test_attestation_only_change_needs_no_bump(repo):
    (repo / "skills/.attestations").mkdir()
    (repo / "skills/.attestations/r.json").write_text("{}\n")
    commit("receipt")
    assert prep.plan("HEAD") is None


def test_hand_bump_on_master_needs_nothing(repo):
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    write_version(repo, "0.1.1")
    commit("human change with its own bump")
    assert prep.plan("HEAD") is None


def test_manifest_edit_without_version_change_keeps_the_baseline(repo):
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    commit("mirror")
    manifest = repo / ".claude-plugin/plugin.json"
    manifest.write_text(manifest.read_text().replace('"x": 1', '"x": 2'))
    commit("manifest tweak")
    assert prep.plan("HEAD") == ("0.1.0", "0.1.1")


def test_a_reverted_version_moves_past_the_highest_seen(repo):
    write_version(repo, "0.1.5")
    commit("release 0.1.5")
    write_version(repo, "0.1.0")
    commit("revert to 0.1.0")
    # The revert itself is master: refuse rather than chase a deliberate change.
    with pytest.raises(prep.Stuck):
        prep.plan("HEAD")
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    commit("later change")
    assert prep.plan("HEAD") == ("0.1.0", "0.1.6")


def test_disagreeing_fields_fail_closed(repo):
    (repo / "pyproject.toml").write_text(SITE_TEXT["pyproject.toml"].format(v="0.1.1"))
    commit("partial bump")
    with pytest.raises(prep.Stuck):
        prep.plan("HEAD")


def test_duplicate_field_fails_closed(repo):
    path = repo / "scripts/checkin.py"
    path.write_text(path.read_text() + 'DEFAULT_PLUGIN_VERSION = "0.1.0"\n')
    commit("duplicate")
    with pytest.raises(prep.Stuck):
        prep.site_versions("HEAD")


def test_symlink_fails_closed(repo):
    (repo / "link").symlink_to("README.md")
    commit("symlink")
    with pytest.raises(prep.Stuck):
        prep.plan("HEAD")


def test_expected_tree_moves_only_the_six_fields(repo):
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    master = commit("mirror")
    tree = prep.expected_tree(master, "0.1.0", "0.1.1")
    assert run("diff", "--name-only", master, tree).split() == sorted(SITE_TEXT)
    for path, text in SITE_TEXT.items():
        assert run("cat-file", "blob", f"{tree}:{path}") + "\n" == text.format(v="0.1.1")
        # Unrelated version strings stay untouched.
        if "9.9.9" in text:
            assert "9.9.9" in run("cat-file", "blob", f"{tree}:{path}")


def test_release_commit_proof(repo):
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    master = commit("mirror")
    tree = prep.expected_tree(master, "0.1.0", "0.1.1")
    good = prep.write_commit(master, tree, "0.1.0", "0.1.1")
    assert prep.is_release_commit(good, master, tree)
    # Right tree, wrong parent (stale base) is refused.
    older = run("rev-parse", "HEAD~1")
    stale = run("commit-tree", tree, "-p", older, "-m", "stale")
    assert not prep.is_release_commit(stale, master, tree)
    # A merge commit whose first parent is master is refused.
    merged = run("commit-tree", tree, "-p", master, "-p", older, "-m", "merge")
    assert not prep.is_release_commit(merged, master, tree)
    # Any extra change, even a file mode, is refused.
    write_version(repo, "0.1.1")
    (repo / "skills/guide/SKILL.md").chmod(0o755)
    run("add", "-A")
    extra = run("commit-tree", run("write-tree"), "-p", master, "-m", "extra")
    assert not prep.is_release_commit(extra, master, tree)


def test_this_repository_keeps_its_six_fields_in_step():
    # The PR-time half of the lane: a partial hand bump fails here, in CI.
    versions = set()
    for path, pattern in prep.SITES:
        matches = pattern.findall((ROOT / path).read_text())
        assert len(matches) == 1, path
        versions.add(matches[0][1])
    assert len(versions) == 1, versions


def test_workflow_runs_release_prep_after_mirror_delivery():
    flow = yaml.safe_load((ROOT / ".github/workflows/mirror-delivery.yml").read_text())
    steps = flow["jobs"]["deliver"]["steps"]
    names = [s.get("name") for s in steps]
    prep_step = steps[names.index("Open, refresh or deliver the release bump")]
    assert names.index("Verify mirror and finish delivery") < names.index(prep_step["name"])
    assert prep_step["run"] == "python3 scripts/dev/release-prep.py --apply"
    assert prep_step["if"].startswith("!cancelled()") and "always()" not in prep_step["if"]
    checkout = steps[0]["with"]
    assert checkout["ref"] == "master" and checkout["fetch-depth"] == 0
    assert checkout["persist-credentials"] is False
    condition = flow["jobs"]["deliver"]["if"]
    assert "auto/plugin-release-prep" in condition
    assert "workflow_run.event == 'push'" in condition
    assert "head_repository.full_name == github.repository" in condition


class FakeGitHub:
    """Just enough of the REST API for reconcile(); records every write."""

    def __init__(self, master, prs=(), mirrors=(), ci=None, closed=(), fresh=None):
        self.master, self.prs, self.mirrors = master, list(prs), list(mirrors)
        self.ci, self.closed, self.fresh = ci or {}, list(closed), fresh
        self.writes = []

    def __call__(self, path, method="GET", body=None):
        if method != "GET":
            self.writes.append((method, path.split("?")[0], body))
        if path == "branches/master":
            return {"commit": {"sha": self.master}}
        if path.startswith("pulls?"):
            branch = path.split("head=cirwel:")[1].split("&")[0]
            if "state=closed" in path:
                return self.closed
            return self.mirrors if branch == prep.MIRROR_BRANCH else self.prs
        if path.startswith("actions/runs?"):
            head = path.split("head_sha=")[1].split("&")[0]
            state = self.ci.get(head)
            if state is None:
                return {"workflow_runs": []}
            status, conclusion, *rest = state
            number = rest[0] if rest else 7
            created = rest[1] if len(rest) > 1 else datetime.now(timezone.utc).isoformat()
            return {"workflow_runs": [{"id": 1, "path": ".github/workflows/ci.yml", "head_sha": head,
                                       "status": status, "conclusion": conclusion, "created_at": created,
                                       "pull_requests": [{"number": number, "base": {"ref": "master"}}],
                                       "head_repository": {"full_name": prep.REPO}}]}
        if method == "PUT" and path.endswith("/merge"):
            return {"merged": True, "sha": "m" * 40}
        if method == "POST" and path == "pulls":
            return {"number": 900}
        if method == "GET" and path.startswith("pulls/"):
            return self.fresh or self.prs[0]
        return {}


def pr(number, head, branch=prep.BRANCH, **extra):
    repo = {"full_name": prep.REPO}
    return {"number": number, "state": "open", "draft": False, "labels": [],
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "head": {"ref": branch, "sha": head, "repo": repo},
            "base": {"ref": "master", "repo": repo}, **extra}


@pytest.fixture
def live(repo, monkeypatch):
    run("remote", "add", "origin", str(repo))
    (repo / "skills/guide/SKILL.md").write_text("two\n")
    master = commit("mirror")
    run("branch", "-M", "master")
    pushed = []
    monkeypatch.setattr(prep, "push", lambda c, lease: pushed.append((c, lease)))
    monkeypatch.setattr(prep, "remote_branch", lambda: "")

    def install(**kw):
        fake = FakeGitHub(master, **kw)
        monkeypatch.setattr(prep, "api", fake)
        return fake
    return master, pushed, install


def release_head(master, number):
    tree = prep.expected_tree(master, "0.1.0", "0.1.1")
    head = prep.write_commit(master, tree, "0.1.0", "0.1.1")
    run("update-ref", f"refs/pull/{number}/head", head)
    return head


def test_reconcile_opens_the_bump_pr(live):
    master, pushed, install = live
    fake = install()
    assert prep.reconcile(apply=True) == "Opened #900: 0.1.0 -> 0.1.1"
    (commit_sha, lease), = pushed
    assert lease == "" and prep.is_release_commit(commit_sha, master,
                                                  prep.expected_tree(master, "0.1.0", "0.1.1"))
    assert [w[:2] for w in fake.writes] == [("POST", "pulls")]


def test_reconcile_refreshes_a_stale_head(live):
    master, pushed, install = live
    stale = run("rev-parse", "HEAD~1")
    run("update-ref", "refs/pull/7/head", stale)
    install(prs=[pr(7, stale)])
    assert prep.reconcile(apply=True).startswith("Refreshed #7")
    assert pushed[0][1] == stale


def test_reconcile_merges_only_a_verified_green_head(live):
    master, pushed, install = live
    head = release_head(master, 7)
    fake = install(prs=[pr(7, head)], ci={head: ("completed", "success")})
    assert prep.reconcile(apply=True).startswith("Merged #7")
    merge = [w for w in fake.writes if w[1] == "pulls/7/merge"]
    assert merge and merge[0][2]["sha"] == head and not pushed


@pytest.mark.parametrize("ci,error", [
    (None, prep.Waiting), (("in_progress", None), prep.Waiting), (("completed", "failure"), prep.Stuck),
])
def test_reconcile_never_merges_without_green_ci(live, ci, error):
    master, _, install = live
    head = release_head(master, 7)
    fake = install(prs=[pr(7, head)], ci={head: ci} if ci else {})
    with pytest.raises(error):
        prep.reconcile(apply=True)
    assert not fake.writes


def test_reconcile_respects_a_hold_label(live):
    master, _, install = live
    head = release_head(master, 7)
    fake = install(prs=[pr(7, head, labels=[{"name": "automerge-hold"}])],
                   ci={head: ("completed", "success")})
    with pytest.raises(prep.Waiting):
        prep.reconcile(apply=True)
    assert not fake.writes


def test_reconcile_waits_for_a_healthy_mirror(live):
    master, pushed, install = live
    mirror = pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)
    mirror["created_at"] = datetime.now(timezone.utc).isoformat()
    install(mirrors=[mirror])
    with pytest.raises(prep.Waiting, match="#5"):
        prep.reconcile(apply=True)
    assert not pushed


def test_reconcile_ignores_a_red_mirror(live):
    master, _, install = live
    install(mirrors=[pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)], ci={"a" * 40: ("completed", "failure", 5)})
    assert prep.reconcile(apply=True).startswith("Opened")


def test_reconcile_closes_a_pr_master_no_longer_needs(live, repo):
    _, _, install = live
    write_version(repo, "0.1.1")
    master = commit("hand bump")
    fake = install(prs=[pr(7, "b" * 40)])
    fake.master = master
    assert prep.reconcile(apply=True) == "Closed #7: master needs no version bump"
    assert ("PATCH", "pulls/7", {"state": "closed"}) in fake.writes


def test_reconcile_dry_run_writes_nothing(live):
    _, pushed, install = live
    fake = install()
    assert prep.reconcile(apply=False).startswith("Would open")
    assert not fake.writes and not pushed


def test_reconcile_refuses_a_pr_retargeted_before_merge(live):
    master, _, install = live
    head = release_head(master, 7)
    moved = pr(7, head)
    moved["base"] = {"ref": "release-1", "repo": {"full_name": prep.REPO}}
    fake = install(prs=[pr(7, head)], ci={head: ("completed", "success")}, fresh=moved)
    with pytest.raises(prep.Waiting):
        prep.reconcile(apply=True)
    assert not [w for w in fake.writes if w[1].endswith("/merge")]


def test_reconcile_stops_on_a_release_pr_to_another_base(live):
    master, _, install = live
    other = pr(8, "c" * 40)
    other["base"] = {"ref": "release-1", "repo": {"full_name": prep.REPO}}
    fake = install(prs=[other])
    with pytest.raises(prep.Stuck):
        prep.reconcile(apply=True)
    assert not fake.writes


def _branch_at(repo, sha):
    run("update-ref", f"refs/heads/{prep.BRANCH}", sha)


def test_reconcile_never_overwrites_an_unowned_branch_head(live, repo, monkeypatch):
    master, pushed, install = live
    # A feature commit on the branch, owned by no closed release PR.
    (repo / "skills/guide/SKILL.md").write_text("someone else's work\n")
    run("add", "-A")
    foreign = run("commit-tree", run("write-tree"), "-p", master, "-m", "foreign")
    run("checkout", "-q", "--", ".")
    run("reset", "-q", "--hard", master)
    _branch_at(repo, foreign)
    monkeypatch.setattr(prep, "remote_branch", lambda: foreign)
    install()
    with pytest.raises(prep.Stuck):
        prep.reconcile(apply=True)
    assert not pushed
    # A closed release PR to another base does not make it ownable.
    other_base = pr(3, foreign, state="closed")
    other_base["base"] = {"ref": "release-1", "repo": {"full_name": prep.REPO}}
    install(closed=[other_base])
    with pytest.raises(prep.Stuck):
        prep.reconcile(apply=True)
    assert not pushed
    # A closed release PR to master that ended at that head does.
    install(closed=[pr(3, foreign, state="closed")])
    assert prep.reconcile(apply=True).startswith("Opened")
    assert pushed[0][1] == foreign


def test_reconcile_retries_pr_creation_without_a_second_push(live, repo, monkeypatch):
    master, pushed, install = live
    head = release_head(master, 0)
    _branch_at(repo, head)
    monkeypatch.setattr(prep, "remote_branch", lambda: head)
    fake = install()
    assert prep.reconcile(apply=True).startswith("Opened")
    assert not pushed and ("POST", "pulls") in [w[:2] for w in fake.writes]


def test_reconcile_replaces_a_stale_bump_only_head(live, repo, monkeypatch):
    master, pushed, install = live
    older = run("rev-parse", "HEAD~1")
    run("checkout", "-q", older)
    write_version(repo, "0.1.1")
    run("add", "-A")
    stale = run("commit-tree", run("write-tree"), "-p", older, "-m", "old bump")
    run("checkout", "-q", "-f", "master")
    _branch_at(repo, stale)
    monkeypatch.setattr(prep, "remote_branch", lambda: stale)
    install()
    assert prep.reconcile(apply=True).startswith("Opened")
    assert pushed[0][1] == stale


def test_mirror_edits_do_not_restart_the_wait(live):
    _, _, install = live
    mirror = pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)
    mirror["created_at"] = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat()
    install(mirrors=[mirror])  # No CI run; just edited (updated_at is now).
    assert prep.reconcile(apply=True).startswith("Opened")


def test_mirror_health_ignores_another_prs_ci(live):
    _, _, install = live
    mirror = pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)
    mirror["created_at"] = datetime.now(timezone.utc).isoformat()
    # A failed run on the same head, but for PR 99: the mirror is still healthy.
    install(mirrors=[mirror], ci={"a" * 40: ("completed", "failure", 99)})
    with pytest.raises(prep.Waiting, match="#5"):
        prep.reconcile(apply=True)


@pytest.mark.parametrize("flag", ["held", "draft"])
def test_reconcile_writes_nothing_to_a_held_or_draft_pr(live, repo, flag):
    _, pushed, install = live
    stale = run("rev-parse", "HEAD~1")
    run("update-ref", "refs/pull/7/head", stale)
    extra = {"labels": [{"name": "do-not-merge"}]} if flag == "held" else {"draft": True}
    fake = install(prs=[pr(7, stale, **extra)])
    with pytest.raises(prep.Waiting):
        prep.reconcile(apply=True)  # Would otherwise refresh the stale head.
    write_version(repo, "0.1.1")
    fake.master = commit("hand bump")
    with pytest.raises(prep.Waiting):
        prep.reconcile(apply=True)  # Would otherwise close it.
    assert not fake.writes and not pushed


def test_reconcile_ignores_ci_from_another_pr_on_the_same_head(live):
    master, _, install = live
    head = release_head(master, 7)
    fake = install(prs=[pr(7, head)], ci={head: ("completed", "success", 99)})
    with pytest.raises(prep.Waiting, match="has not finished"):
        prep.reconcile(apply=True)
    assert not fake.writes


def test_a_future_dated_mirror_does_not_block_releases(live):
    _, _, install = live
    mirror = pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)
    future = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    mirror["created_at"] = future
    install(mirrors=[mirror], ci={"a" * 40: ("in_progress", None, 5, future)})
    assert prep.reconcile(apply=True).startswith("Opened")


def test_an_old_mirror_does_not_block_releases(live):
    _, _, install = live
    old = (datetime.now(timezone.utc) - timedelta(hours=4)).isoformat()
    mirror = pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)
    mirror["created_at"] = old
    install(mirrors=[mirror], ci={"a" * 40: ("in_progress", None, 5, old)})
    assert prep.reconcile(apply=True).startswith("Opened")


def test_receipt_on_top_of_a_revert_still_holds(repo):
    write_version(repo, "0.1.5")
    commit("release 0.1.5")
    write_version(repo, "0.1.0")
    commit("revert to 0.1.0")
    (repo / "skills/.attestations").mkdir()
    (repo / "skills/.attestations/r.json").write_text("{}\n")
    commit("receipt only")
    with pytest.raises(prep.Stuck):
        prep.plan("HEAD")


def test_removing_a_symlink_after_a_release_plans_a_bump(repo):
    (repo / "link").symlink_to("README.md")
    write_version(repo, "0.1.1")
    commit("release 0.1.1 with a symlink")
    (repo / "link").unlink()
    commit("remove the symlink")
    assert prep.plan("HEAD") == ("0.1.1", "0.1.2")
