#!/usr/bin/env python3
"""Open, refresh, close or deliver the one patch-version bump master needs.

Why: Claude's plugin cache is keyed by version, so the local deploy refuses a
same-version change to any file a host loads. Package changes (mostly verified
skill-mirror deliveries) used to land without a bump and wait on a hand-written
"prepare vX" PR. This lane makes that PR, and merges it only when its head is
the one commit this script would write: parent = current master, tree = master
with the six version fields moved from V to the next unused patch version.

Safety: runs trusted default-branch code only. The PR's commit is inspected as
Git objects (parents, tree id); nothing from it is checked out or executed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
import re
import subprocess
import sys
import tempfile

REPO = "cirwel/unitares-governance-plugin"
BRANCH = "auto/plugin-release-prep"
MIRROR_BRANCH = "auto/plugin-skill-sync"
HOLD_LABELS = ("automerge-hold", "do-not-merge", "governance-sensitive")
# Paths no host loads, so a change there needs no bump. Keep equal to fleet-ops
# unitares-local/deploy/gov-plugin-hosts.py CACHE_EXCLUDED_PREFIXES, which the
# local deploy uses for the same decision.
EXCLUDED_PREFIXES = ("skills/.attestations/",)
MANIFEST = ".claude-plugin/plugin.json"
# A mirror PR that is open, ready, unheld and not red usually lands within an
# hour; bumping first would only force a second bump. Past this age it is not
# clearing by itself, and it must not starve every other release.
MIRROR_WAIT_SECONDS = 3 * 3600
BOT_NAME = "unitares-agents[bot]"
BOT_EMAIL = "342195540+unitares-agents[bot]@users.noreply.github.com"

SEMVER = r"\d+\.\d+\.\d+"
# Each site names exactly one version field. Anchored so that an unrelated
# version string (a dependency, a link) can never be rewritten.
SITES = (
    (".claude-plugin/plugin.json", re.compile(rf'^(  "version": ")({SEMVER})(",?)$', re.M)),
    (".claude-plugin/marketplace.json", re.compile(rf'^(      "version": ")({SEMVER})(",?)$', re.M)),
    (".codex-plugin/plugin.json", re.compile(rf'^(  "version": ")({SEMVER})(",?)$', re.M)),
    ("pyproject.toml", re.compile(rf'^(version = ")({SEMVER})(")$', re.M)),
    ("README.md", re.compile(rf'(img\.shields\.io/badge/version-)({SEMVER})(-blue\.svg)')),
    ("scripts/checkin.py", re.compile(rf'^(DEFAULT_PLUGIN_VERSION = ")({SEMVER})(")$', re.M)),
)


class Hold(Exception):
    """This run cannot establish a safe next step; nothing was written."""


class Stuck(Hold):
    """Later runs will not clear this by themselves; it needs a person or agent."""


class Waiting(Hold):
    """Expected to clear on a later run (pending CI, an open mirror PR)."""


def git(*args: str, env: dict | None = None, data: bytes | None = None) -> bytes:
    result = subprocess.run(["git", *args], capture_output=True, input=data, check=False,
                            env=None if env is None else {**os.environ, **env})
    if result.returncode:
        raise Hold("Git verification failed; nothing written")
    return result.stdout


def api(path: str, method: str = "GET", body=None):
    command = ["gh", "api", "--method", method, f"repos/{REPO}/{path}"]
    if body is not None:
        command += ["--input", "-"]
    result = subprocess.run(command, input=None if body is None else json.dumps(body),
                            text=True, capture_output=True, check=False)
    if result.returncode:
        # Error bodies can carry untrusted text; keep the hold message fixed.
        raise Hold(f"GitHub {method} {path.split('?')[0]} failed; no bypass attempted")
    return json.loads(result.stdout) if result.stdout else None


def key(version: str) -> tuple[int, int, int]:
    major, minor, patch = (int(p) for p in version.split("."))
    return major, minor, patch


def bump(version: str) -> str:
    major, minor, patch = key(version)
    return f"{major}.{minor}.{patch + 1}"


def blob(ref: str, path: str) -> bytes:
    return git("cat-file", "blob", f"{ref}:{path}")


def manifest_version(ref: str) -> str | None:
    try:
        value = json.loads(git("cat-file", "blob", f"{ref}:{MANIFEST}"))["version"]
    except (Hold, ValueError, KeyError, TypeError):
        return None
    return value if isinstance(value, str) and re.fullmatch(SEMVER, value) else None


def site_versions(ref: str) -> dict[str, str]:
    found = {}
    for path, pattern in SITES:
        matches = pattern.findall(blob(ref, path).decode("utf-8"))
        if len(matches) != 1:
            raise Stuck(f"{path} must carry exactly one version field")
        found[path] = matches[0][1]
    return found


def loadable_tree(ref: str, *, strict: bool = True) -> dict[str, tuple[str, str]]:
    entries = {}
    for record in git("ls-tree", "-r", "-z", ref).split(b"\0"):
        if not record:
            continue
        meta, raw = record.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        path = raw.decode("utf-8", "surrogateescape")
        if path.startswith(EXCLUDED_PREFIXES):
            continue
        if strict and (kind != "blob" or mode not in ("100644", "100755")):
            # The deploy refuses these too; a bump cannot make them deployable.
            # Only master is held to this: an old release that had one must not
            # block the bump that follows its removal.
            raise Stuck("Master has a symlink or non-file entry the deploy cannot cache")
        entries[path] = (mode, oid)
    return entries


def plan(master: str) -> tuple[str, str] | None:
    """Return (current, target) when master needs a bump, else None."""
    master = git("rev-parse", "--verify", f"{master}^{{commit}}").decode().strip()
    current = site_versions(master)
    versions = set(current.values())
    if len(versions) != 1:
        raise Stuck("The six version fields on master disagree; fix them by hand")
    (version,) = versions
    if git("rev-parse", "--is-shallow-repository").strip() == b"true":
        raise Stuck("Shallow clone; full first-parent history is required")
    history = git("log", "--first-parent", "--format=%H", master, "--", MANIFEST).decode().split()
    if not history:
        raise Stuck("No history for the plugin manifest; is the clone shallow?")
    introduced, earlier = None, set()
    for commit in history:
        here = manifest_version(commit)
        if introduced is None:
            if here == version and manifest_version(f"{commit}^") != version:
                introduced = commit
            continue
        if here:
            earlier.add(here)
    if introduced is None:
        raise Stuck("Could not find the commit that set the current version")
    reused = version in earlier
    changed = loadable_tree(master) != loadable_tree(introduced, strict=False)
    if reused and not changed:
        # A revert back to an old version, with nothing loadable since (a
        # receipt-only commit does not count). A bot bump could chase a human's
        # deliberate change; let someone look first.
        raise Stuck(f"Master reuses version {version}; bump it by hand past the highest seen")
    if not changed:
        return None
    target = bump(max([version, *earlier], key=key))
    return version, target


def expected_tree(master: str, current: str, target: str) -> str:
    """The exact tree the release commit must have: master with six fields moved."""
    with tempfile.TemporaryDirectory() as tmp:
        env = {"GIT_INDEX_FILE": os.path.join(tmp, "index")}
        git("read-tree", master, env=env)
        for path, pattern in SITES:
            text = blob(master, path).decode("utf-8")
            new, count = pattern.subn(lambda m: m.group(1) + target + m.group(3), text)
            if count != 1 or pattern.findall(text)[0][1] != current:
                raise Stuck(f"{path} did not carry exactly one {current} version field")
            mode = git("ls-tree", master, "--", path).split()[0].decode()
            oid = git("hash-object", "-w", "--stdin", data=new.encode("utf-8")).decode().strip()
            git("update-index", "--cacheinfo", f"{mode},{oid},{path}", env=env)
        return git("write-tree", env=env).decode().strip()


def is_release_commit(commit: str, master: str, tree: str) -> bool:
    lines = git("cat-file", "-p", commit).decode("utf-8", "replace").split("\n")
    header = lines[:lines.index("")] if "" in lines else lines
    parents = [line.split()[1] for line in header if line.startswith("parent ")]
    trees = [line.split()[1] for line in header if line.startswith("tree ")]
    return parents == [master] and trees == [tree]


def commit_message(current: str, target: str) -> str:
    return (f"chore(release): prepare v{target}\n\n"
            f"Moves the six plugin version fields from {current} to {target}, because\n"
            f"files a host loads changed at {current}. Written by scripts/dev/release-prep.py.\n")


def write_commit(master: str, tree: str, current: str, target: str) -> str:
    who = {"GIT_AUTHOR_NAME": BOT_NAME, "GIT_AUTHOR_EMAIL": BOT_EMAIL,
           "GIT_COMMITTER_NAME": BOT_NAME, "GIT_COMMITTER_EMAIL": BOT_EMAIL}
    return git("commit-tree", tree, "-p", master, "-m", commit_message(current, target),
               env=who).decode().strip()


def push(commit: str, expected_remote: str) -> None:
    # Compare-and-swap against what this run saw, so a concurrent writer wins
    # and this run's next pass re-plans. The token stays out of argv.
    helper = "!f() { echo username=x-access-token; echo \"password=$GH_TOKEN\"; }; f"
    git("-c", "credential.helper=", "-c", f"credential.helper={helper}",
        "push", "-q", f"--force-with-lease=refs/heads/{BRANCH}:{expected_remote}",
        f"https://github.com/{REPO}.git", f"{commit}:refs/heads/{BRANCH}")


def same_repo(pr: dict, branch: str = BRANCH) -> bool:
    head, base = pr.get("head") or {}, pr.get("base") or {}
    return ((head.get("repo") or {}).get("full_name") == REPO
            and head.get("ref") == branch
            and (base.get("repo") or {}).get("full_name") == REPO
            and base.get("ref") == "master")


def branch_prs(branch: str, state: str = "open") -> list[dict]:
    """Every PR from this repo's `branch`, whatever its base."""
    prs = api(f"pulls?state={state}&head=cirwel:{branch}&per_page=100")
    return [p for p in prs if ((p.get("head") or {}).get("repo") or {}).get("full_name") == REPO
            and (p.get("head") or {}).get("ref") == branch]


def latest_ci(head: str, number: int | None = None) -> dict | None:
    runs = api(f"actions/runs?event=pull_request&head_sha={head}&per_page=100")["workflow_runs"]
    eligible = [r for r in runs if r.get("path") == ".github/workflows/ci.yml"
                and r.get("head_sha") == head
                and (r.get("head_repository") or {}).get("full_name") == REPO]
    if number is not None:
        # Another PR can share this head and test a different merge result.
        eligible = [r for r in eligible if any(
            p.get("number") == number and ((p.get("base") or {}).get("ref") == "master")
            for p in r.get("pull_requests") or [])]
    return max(eligible, key=lambda r: r["id"], default=None)


def held(pr: dict) -> bool:
    return any(label["name"] in HOLD_LABELS for label in pr.get("labels", []))


def parse_time(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def mirror_pending() -> int | None:
    """A healthy mirror PR that should land first, or None."""
    for pr in branch_prs(MIRROR_BRANCH):
        if not same_repo(pr, MIRROR_BRANCH) or pr.get("draft") or held(pr):
            continue
        run = latest_ci(pr["head"]["sha"], pr["number"])
        if run and run.get("status") == "completed" and run.get("conclusion") != "success":
            continue
        # GitHub-assigned, fixed times only: a commit date can be set to the
        # future, and updated_at restarts on every edit or label.
        stamp = (run or {}).get("created_at") or pr.get("created_at")
        if not stamp:
            continue
        age = (datetime.now(timezone.utc) - parse_time(stamp)).total_seconds()
        if 0 <= age < MIRROR_WAIT_SECONDS:
            return pr["number"]
    return None


def remote_branch() -> str:
    refs = git("ls-remote", f"https://github.com/{REPO}.git", f"refs/heads/{BRANCH}").split()
    return refs[0].decode() if refs else ""


def body(current: str, target: str) -> str:
    return (f"Moves the plugin version from {current} to {target} in its six fields. No other change.\n\n"
            f"Files a host loads changed on master at {current}, and Claude's plugin cache is keyed by "
            "version, so the local deploy refuses to advance until the version moves.\n\n"
            "Opened by `scripts/dev/release-prep.py` from the Verified mirror delivery workflow. It merges "
            "only a head whose parent is current master and whose tree is exactly master with these six "
            "fields changed, after CI passes, under normal repository protections. A newer master "
            "replaces this branch; a hand bump on master closes this PR. Add `automerge-hold` to stop it.\n\n"
            "Classification: fix\n")


def bump_only(commit: str, master: str) -> bool:
    """True for a commit this lane could have written: one parent on master's
    history, changing only the six version fields' files, modes kept."""
    lines = git("cat-file", "-p", commit).decode("utf-8", "replace").split("\n")
    header = lines[:lines.index("")] if "" in lines else lines
    parents = [line.split()[1] for line in header if line.startswith("parent ")]
    if len(parents) != 1:
        return False
    if subprocess.run(["git", "merge-base", "--is-ancestor", parents[0], master],
                      capture_output=True).returncode != 0:
        return False
    sites = {path for path, _ in SITES}
    tokens = git("diff-tree", "-r", "--no-commit-id", "--no-renames", "-z",
                 parents[0], commit).split(b"\0")
    if tokens and tokens[-1] == b"":
        tokens.pop()
    if not tokens or len(tokens) % 2:
        return False
    for meta, path in zip(tokens[0::2], tokens[1::2]):
        old_mode, new_mode, _, _, status = meta.decode().lstrip(":").split()
        if path.decode("utf-8", "surrogateescape") not in sites or status != "M" or old_mode != new_mode:
            return False
    return True


def unchanged(pr: dict) -> None:
    """Re-read the PR right before a write; refuse if anything a gate read moved."""
    fresh = api(f"pulls/{pr['number']}")
    if (fresh.get("state") != "open" or not same_repo(fresh)
            or fresh["head"]["sha"] != pr["head"]["sha"]
            or fresh.get("draft") != pr.get("draft")
            or held(fresh) or fresh.get("labels") != pr.get("labels")):
        raise Waiting(f"#{pr['number']} changed during verification")


def reconcile(*, apply: bool) -> str:
    master = api("branches/master")["commit"]["sha"]
    git("fetch", "--quiet", "--no-tags", "origin",
        "+refs/heads/master:refs/release-prep/base")
    if git("rev-parse", "refs/release-prep/base").decode().strip() != master:
        raise Waiting("Master moved while fetching; the next run re-plans")
    prs = branch_prs(BRANCH)
    if any(not same_repo(p) for p in prs):
        raise Stuck("A release-prep PR targets a branch other than master")
    if len(prs) > 1:
        raise Stuck("Multiple release-prep PRs require reconciliation")
    pr = prs[0] if prs else None
    # A maintainer's hold or draft stops every write, closing included.
    if pr is not None and held(pr):
        raise Waiting(f"#{pr['number']} carries a maintainer hold label")
    if pr is not None and pr.get("draft"):
        raise Waiting(f"#{pr['number']} is a draft; a maintainer turned it back")
    needed = plan(master)
    if needed is None:
        if pr is None:
            return "Master needs no version bump"
        if not apply:
            return f"Would close #{pr['number']}: master needs no version bump"
        unchanged(pr)
        api(f"issues/{pr['number']}/comments", "POST",
            {"body": "Master no longer needs this bump (its version already covers its files). Closing."})
        api(f"pulls/{pr['number']}", "PATCH", {"state": "closed"})
        return f"Closed #{pr['number']}: master needs no version bump"
    current, target = needed
    waiting = mirror_pending()
    if waiting:
        raise Waiting(f"Mirror PR #{waiting} lands first, so one bump covers both")
    tree = expected_tree(master, current, target)
    if pr is not None:
        head = pr["head"]["sha"]
        git("fetch", "--quiet", "--no-tags", "origin",
            f"+refs/pull/{pr['number']}/head:refs/release-prep/head")
        if git("rev-parse", "refs/release-prep/head").decode().strip() != head:
            raise Waiting("PR head moved while fetching; the next run re-checks")
        if not is_release_commit(head, master, tree):
            if not apply:
                return f"Would refresh #{pr['number']} to {target} on {master[:12]}"
            unchanged(pr)
            push(write_commit(master, tree, current, target), head)
            api(f"pulls/{pr['number']}", "PATCH",
                {"title": f"chore(release): prepare v{target}", "body": body(current, target)})
            return f"Refreshed #{pr['number']}: {current} -> {target} on {master[:12]}"
        run = latest_ci(head, pr["number"])
        if not run or run.get("status") != "completed":
            raise Waiting(f"CI for #{pr['number']} has not finished")
        if run.get("conclusion") != "success":
            raise Stuck(f"CI failed on #{pr['number']}; read that run, then fix master or re-run it")
        if not apply:
            return f"Verified #{pr['number']} at {head}; would merge {current} -> {target}"
        unchanged(pr)
        if api("branches/master")["commit"]["sha"] != master:
            raise Waiting("Master moved during verification")
        result = api(f"pulls/{pr['number']}/merge", "PUT", {
            "sha": head, "merge_method": "squash",
            "commit_title": f"chore(release): prepare v{target} (#{pr['number']})",
            "commit_message": f"Verified release commit: parent {master}, tree {tree}.\n",
        })
        if not result.get("merged"):
            raise Hold("GitHub did not merge the verified head; protections remain in force")
        return f"Merged #{pr['number']}: {current} -> {target}, merge {result['sha']}"
    if not apply:
        return f"Would open a release-prep PR: {current} -> {target} on {master[:12]}"
    existing = remote_branch()
    if existing:
        git("fetch", "--quiet", "--no-tags", "origin",
            f"+refs/heads/{BRANCH}:refs/release-prep/branch")
        if git("rev-parse", "refs/release-prep/branch").decode().strip() != existing:
            raise Waiting(f"{BRANCH} moved while fetching; the next run re-checks")
        owned = any(same_repo(p) and p["head"]["sha"] == existing
                    for p in branch_prs(BRANCH, "closed"))
        # Only a head this lane finished with, or a bump-only commit (a push
        # whose PR creation failed), may be replaced.
        if not (owned or bump_only(existing, master)):
            raise Stuck(f"{BRANCH} holds a commit this lane did not write; inspect it")
    if existing and is_release_commit(existing, master, tree):
        pass  # The right commit is already pushed; only the PR is missing.
    else:
        push(write_commit(master, tree, current, target), existing)
    opened = api("pulls", "POST", {"title": f"chore(release): prepare v{target}", "head": BRANCH,
                                   "base": "master", "body": body(current, target), "draft": False})
    return f"Opened #{opened['number']}: {current} -> {target}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    try:
        message, status = reconcile(apply=args.apply), 0
    except Waiting as exc:
        message, status = f"Release prep waiting: {exc}", 0
    except Hold as exc:
        message, status = f"Release prep held: {exc}", 1
    except (KeyError, ValueError, TypeError):
        message, status = "Release prep held: GitHub returned an unexpected response; nothing written", 1
    print(message)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            summary.write(message + "\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
