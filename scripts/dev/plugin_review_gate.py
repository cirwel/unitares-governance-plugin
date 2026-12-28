#!/usr/bin/env python3
"""Run the pinned UNITARES review engine with this repository's review policy.

The review-gate workflow runs this file from the default branch. A pull
request's code is fetched only as Git objects by the engine, never checked out
or executed. Nothing here runs a reviewer or calls a model: the unchanged
engine reads the review records already posted on the pull request and sets
the `review` check from them.
"""
from __future__ import annotations

import argparse
import fnmatch
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

# cirwel/unitares commit whose scripts/dev/review_gate.py is the engine.
# scripts/dev/review.sh and .github/workflows/review-gate.yml use the same one.
ENGINE_COMMIT = "53108d30d4b1112279d2768f02fc0f172badb175"
POLICY_PATH = "scripts/dev/review_policy.json"
# A policy that stops covering any of these is refused outright.
PROTECTED_PATHS = (
    "hooks/session-start",
    "hooks/claude-hooks.json",
    "scripts/onboard_helper.py",
    "scripts/session_cache.py",
    ".mcp.json",
    ".github/workflows/mirror-delivery.yml",
    ".github/workflows/ci.yml",
    ".github/workflows/a-workflow-added-later.yml",
    ".github/workflows/review-gate.yml",
    "scripts/dev/plugin_review_gate.py",
    "scripts/dev/review.sh",
    POLICY_PATH,
)
# Files the automated skill mirror and version bump change. Those pull
# requests have no model author, so a policy that covers one of them would
# hold every such delivery forever.
AUTOMATED_PATHS = (
    "skills/SKILLS_MANIFEST.sha256",
    "skills/.attestations/example.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    "pyproject.toml",
    "README.md",
    "scripts/checkin.py",
)


ENGINE_UNREVIEWED_ADVICE = ("add review-requested for shared-host review, "
                            "or run review.sh --reviewer PROVIDER locally")
UNREVIEWED_ADVICE = "run scripts/dev/review.sh --reviewer PROVIDER (see CONTRIBUTING.md)"
ENGINE_GUIDE = "docs/operations/github-workflow-conventions.md#review-workflow"
GUIDE = "CONTRIBUTING.md#the-review-check"


class PolicyError(ValueError):
    """The trusted policy is unavailable or would drop required coverage."""


def _covered(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def policy_paths(text: str) -> list[str]:
    try:
        policy = json.loads(text)
    except (TypeError, ValueError):
        raise PolicyError("review policy is not valid JSON") from None
    paths = policy.get("second_family_paths") if isinstance(policy, dict) else None
    if not isinstance(paths, list) or not paths or any(not isinstance(p, str) or not p for p in paths):
        raise PolicyError("review policy needs a nonempty list of path patterns")
    if policy.get("proposal_advisory") is True:
        raise PolicyError("review policy must not enable the proposal-only bypass")
    if any(not _covered(path, paths) for path in PROTECTED_PATHS):
        raise PolicyError("review policy omits a protected hook, identity or gate path")
    if any(_covered(path, paths) for path in AUTOMATED_PATHS):
        raise PolicyError("review policy covers a file the automated mirror or version bump changes")
    return paths


def _require_engine_names(engine) -> None:
    # Setting a name the engine no longer reads would change nothing and say
    # nothing. A pin whose engine renamed one of these is refused instead.
    missing = [name for name in ("POLICY_FILE", "base_policy_paths", "second_family_check", "WAIVER_NEVER",
                                 "post_check")
               if not hasattr(engine, name)]
    if missing:
        raise PolicyError(f"pinned review engine has no {', '.join(missing)}")


def _install_rules(engine) -> None:
    """What this repository changes in the engine besides where the policy is read."""
    # An unreviewed ordinary change stays neutral: a visible warning. An
    # unreviewed change to a listed path must not read as passing, and GitHub
    # counts neutral as passing for a required check.
    original = engine.second_family_check

    def second_family_check(conclusion, description, sensitive, families, *args, **kwargs):
        if conclusion == "neutral" and sensitive:
            return "action_required", f"Sensitive plugin path needs completed review coverage: {description}"
        return original(conclusion, description, sensitive, families, *args, **kwargs)

    engine.second_family_check = second_family_check
    engine.WAIVER_NEVER = (*engine.WAIVER_NEVER, "scripts/dev/plugin_review_gate.py")
    # The engine's text for an unreviewed change names a review host and a
    # document that exist in its own repository, not in this one.
    publish = engine.post_check

    def post_check(repo, pr, head, conclusion, description, url):
        description = description.replace(ENGINE_UNREVIEWED_ADVICE, UNREVIEWED_ADVICE)
        if url.endswith(ENGINE_GUIDE):
            url = url[:-len(ENGINE_GUIDE)] + GUIDE
        return publish(repo, pr, head, conclusion, description, url)

    engine.post_check = post_check


def install_policy(engine, root: Path) -> None:
    """For the check: validate the default-branch policy and make every later read strict."""
    _require_engine_names(engine)
    trusted_path = root / POLICY_PATH
    try:
        default_text = engine.git("show", f"HEAD:{POLICY_PATH}")
        if trusted_path.read_text() != default_text:
            raise PolicyError("checked-out policy differs from its commit")
    except (OSError, SystemExit):
        raise PolicyError("default-branch review policy is missing or unreadable") from None
    policy_paths(default_text)
    # The engine's last fallback is the policy beside its own source, which
    # describes another repository. Point it at this repository's copy.
    engine.POLICY_FILE = trusted_path

    def trusted_base_paths(base: str) -> list[str]:
        try:
            text = engine.git("show", f"{base}:{POLICY_PATH}")
        except SystemExit:
            raise PolicyError("review policy is missing or unreadable on the pull request's base") from None
        return policy_paths(text)

    engine.base_policy_paths = trusted_base_paths
    _install_rules(engine)


def install_local_policy(engine, root: Path, scratch: Path) -> None:
    """For review.sh: the same rules on an author's machine.

    The policy is origin/master's, as the check will read it. Only when
    origin/master has none yet (the change adding the gate is still open) is
    this checkout's copy used. Either way the engine's own repository's
    policy, which sits beside its source, is never the fallback."""
    _require_engine_names(engine)
    try:
        text = engine.git("show", f"origin/master:{POLICY_PATH}")
    except SystemExit:
        try:
            text = (root / POLICY_PATH).read_text()
        except OSError:
            raise PolicyError("no review policy on origin/master or in this checkout") from None
        print(f"[review] origin/master has no {POLICY_PATH}; using this checkout's", file=sys.stderr)
    default_paths = policy_paths(text)
    copy = scratch / "review_policy.json"
    copy.write_text(text)
    engine.POLICY_FILE = copy

    def base_paths(base: str) -> list[str]:
        try:
            return policy_paths(engine.git("show", f"{base}:{POLICY_PATH}"))
        except SystemExit:
            return default_paths

    engine.base_policy_paths = base_paths
    _install_rules(engine)


def load_engine(checkout: Path):
    """Import only an unchanged copy of the pinned engine commit."""
    source = checkout / "scripts/dev/review_gate.py"
    try:
        head = subprocess.check_output(
            ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True).strip()
        committed = subprocess.check_output(
            ["git", "-C", str(checkout), "show", f"{ENGINE_COMMIT}:scripts/dev/review_gate.py"])
        if head != ENGINE_COMMIT or source.is_symlink() or source.read_bytes() != committed:
            raise ValueError("review engine checkout is not the unchanged pinned revision")
    except (OSError, subprocess.CalledProcessError):
        raise ValueError("cannot verify the pinned review engine checkout") from None
    spec = importlib.util.spec_from_file_location("plugin_pinned_review_engine", source)
    engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = engine
    spec.loader.exec_module(engine)
    return engine


def run_gate(engine, *, root: Path, repo: str, pr: int) -> int:
    try:
        install_policy(engine, root)
        return engine.main(["--pr", str(pr), "ci", "--repo", repo, "--post-status"])
    except PolicyError as exc:
        # A failed workflow alone would leave an earlier green `review` check
        # standing on this head, for example after the base was retargeted.
        print(f"plugin review gate: {exc}", file=sys.stderr)
        if not hasattr(engine, "post_check"):
            return 1  # nothing to publish with; the failed run is the signal
        info = engine.gh_json("api", f"repos/{repo}/pulls/{pr}")
        if info.get("state") == "open":
            engine.post_check(repo, pr, info["head"]["sha"], "action_required",
                              f"Review policy refused: {exc}",
                              f"https://github.com/{repo}/blob/{info['base']['ref']}/{POLICY_PATH}")
        return 1


def run_local(engine, *, root: Path, argv: list[str]) -> int:
    import tempfile
    with tempfile.TemporaryDirectory(prefix="plugin-review-policy-") as scratch:
        try:
            install_local_policy(engine, root, Path(scratch))
            # Inside the try: the engine reads a base's policy while it runs.
            return engine.main(argv)
        except PolicyError as exc:
            # 2 is the engine's "unreviewed"; 1 would read as review findings.
            print(f"plugin review gate: {exc}", file=sys.stderr)
            return 2


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # Everything after --local is the engine's, untouched: argparse would
    # stop at a "--" meant for the engine.
    local = None
    if "--local" in argv:
        at = argv.index("--local")
        argv, local = argv[:at], argv[at + 1:]
    parser = argparse.ArgumentParser(
        description=__doc__, epilog="--local ENGINE_ARGS...: run an engine command from review.sh "
                                    "with this repository's rules; must come last")
    parser.add_argument("--engine-checkout", type=Path, required=True)
    parser.add_argument("--repo")
    parser.add_argument("--pr", type=int)
    args = parser.parse_args(argv)
    engine = load_engine(args.engine_checkout.resolve())
    if local is not None:
        return run_local(engine, root=Path.cwd(), argv=local)
    if not args.repo or args.pr is None:
        parser.error("--repo and --pr are required for the check")
    return run_gate(engine, root=Path.cwd(), repo=args.repo, pr=args.pr)


if __name__ == "__main__":
    raise SystemExit(main())
