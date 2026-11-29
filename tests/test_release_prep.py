"""Release-prep planning and proofs against real Git objects; no network."""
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
    assert "always()" in prep_step["if"]
    checkout = steps[0]["with"]
    assert checkout["ref"] == "master" and checkout["fetch-depth"] == 0
    assert checkout["persist-credentials"] is False
    condition = flow["jobs"]["deliver"]["if"]
    assert "auto/plugin-release-prep" in condition
    assert "workflow_run.event == 'push'" in condition


class FakeGitHub:
    """Just enough of the REST API for reconcile(); records every write."""

    def __init__(self, master, prs=(), mirrors=(), ci=None):
        self.master, self.prs, self.mirrors = master, list(prs), list(mirrors)
        self.ci = ci or {}
        self.writes = []

    def __call__(self, path, method="GET", body=None):
        if method != "GET":
            self.writes.append((method, path.split("?")[0], body))
        if path == "branches/master":
            return {"commit": {"sha": self.master}}
        if path.startswith("pulls?"):
            branch = path.split("head=cirwel:")[1].split("&")[0]
            return self.mirrors if branch == prep.MIRROR_BRANCH else self.prs
        if path.startswith("actions/runs?"):
            head = path.split("head_sha=")[1].split("&")[0]
            state = self.ci.get(head)
            if state is None:
                return {"workflow_runs": []}
            status, conclusion = state
            return {"workflow_runs": [{"id": 1, "path": ".github/workflows/ci.yml", "head_sha": head,
                                       "status": status, "conclusion": conclusion,
                                       "head_repository": {"full_name": prep.REPO}}]}
        if path.startswith("commits/"):
            from datetime import datetime, timezone
            return {"commit": {"committer": {"date": datetime.now(timezone.utc).isoformat()}}}
        if method == "PUT" and path.endswith("/merge"):
            return {"merged": True, "sha": "m" * 40}
        if method == "POST" and path == "pulls":
            return {"number": 900}
        if method == "GET" and path.startswith("pulls/"):
            return self.prs[0]
        return {}


def pr(number, head, branch=prep.BRANCH, **extra):
    repo = {"full_name": prep.REPO}
    return {"number": number, "state": "open", "draft": False, "labels": [],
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
    install(mirrors=[pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)])
    with pytest.raises(prep.Waiting, match="#5"):
        prep.reconcile(apply=True)
    assert not pushed


def test_reconcile_ignores_a_red_mirror(live):
    master, _, install = live
    install(mirrors=[pr(5, "a" * 40, branch=prep.MIRROR_BRANCH)], ci={"a" * 40: ("completed", "failure")})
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
