# Contributing

This repository ships hooks and guidance into live agent sessions. Every
change, including docs, skills, commands, and tests, goes through a branch and
pull request. Direct pushes to `master` are not part of the normal workflow.

## Preferred Workflow

Use this delivery flow:

1. Fetch the current default branch and create a fresh short-lived branch.
2. Claim any single-writer surface before editing it.
3. Keep the branch focused on one topic and run the relevant tests.
4. Commit only intentional files and push with an upstream.
5. Release the owned surface claim after the commit is visible upstream.
6. Run `git prepr`, open or update a draft PR, and run `git closeout --strict`.
7. Once CI is green and the review is recorded, mark the PR ready and add the
   `approved-to-merge` label. The maintainers' merge queue delivers it; a
   direct merge through their GitHub runner is refused.

The local `git prepr` gate rejects all active claims, so the implementable
order is push, release, pre-PR gate, PR. This differs from keeping a claim
through PR creation, but it avoids an impossible gate while keeping the edit
protected until its commit is durable upstream.

Never reuse a branch after its PR is merged or closed. A follow-up starts from
current `master` on a new branch even when it is only one line. This prevents a
valid commit from being pushed to a head that no open PR can deliver.

For unclaimed staged changes in an otherwise clean worktree, the repository
helper runs the commit, push, pre-PR, and draft-PR steps:

```bash
SHIP_BRANCH_PREFIX=codex/auto ./scripts/dev/ship.sh "fix: describe the change"
```

For claimed changes, commit and push manually while the claim remains active,
then release it and run the pre-PR/PR steps. The helper creates a branch only
from an up-to-date `master`; `SHIP_BRANCH_PREFIX` makes author attribution
explicit. It refuses merged or closed PR heads. Re-running it on a clean
upstream branch resumes a failed delivery. It never merges or enables
auto-merge. Set `SHIP_SCOPE` to a task or issue id when the pre-PR duplicate
scan is useful; do not use a broad commit-message phrase.

Recommended branch prefixes:

- `codex/` for Codex-authored changes
- `claude/` for Claude-authored changes
- `ops/` for operational changes
- `docs/` for documentation-only changes

Examples:

- `codex/codex-plugin-manifest`
- `docs/skill-refresh`
- `ops/session-start-hardening`

## What Belongs Together

Good PR scope:

- one plugin packaging change
- one skill refresh batch
- one hook behavior change
- one README or docs cleanup pass

Bad PR scope:

- hooks + skills + Discord bridge + repo restructuring all mixed together

If a change touches both behavior and docs, keep them together only if the docs explain that exact behavior change.

## Practical Review Standard

### The `review` check

Every pull request gets a `review` check from the `Review Gate` workflow. It
calls no model. It reads the review records posted on the pull request and
reports whether the current diff has one:

- **Passing:** a record for this exact diff is clean, or each of its findings
  has an answer.
- **Neutral:** no completed review of this diff. Either nobody ran one, or a
  reviewer was unavailable. This is a warning, not a block.
- **Action required:** a review left findings without answers, or the diff
  touches a path in `scripts/dev/review_policy.json` and does not yet have
  passing reviews from two model families other than its authors. A pull
  request declaring `Classification: capability` needs the same two families on
  any path; off the listed paths it stays neutral until a review passes, then
  holds here until the second does.

What the check does not show:

- **GitHub does not require it.** Master's required checks are `Plugin tests`
  and `Scope guard`, so GitHub itself would merge over a red `review`. The
  maintainers' merge queue does require it: it will not deliver a pull request
  whose `review` is red or missing, and on a listed path or a capability pull
  request it needs it green.
- **A record is not proof.** The check shows that a review was recorded for
  the diff. It cannot show that the review was careful or honest.
- **Off the listed paths, one record is enough** unless the pull request
  declares `Classification: capability`, and it may come from the
  author's own model family. Use another family anyway.
- **A maintainer can waive the second family** for a small change to a listed
  path that one family has passed. The gate's own files can never be waived.

The listed paths are a chosen set, not everything a session runs: `hooks/`,
the onboarding, session, identity and binding helpers, the code that holds or
sends the bearer token or strips secrets, the server address, every workflow,
and the gate's own files. Hook helpers that only report,
recall or log are left out, and a test names each one. The plugin manifests
and `scripts/checkin.py` are left out because the version bump edits them; a
test pins the hook and server files the manifests point at.

To review a branch that has an open pull request, run a reviewer from a model
family that did not write the change:

```bash
./scripts/dev/review.sh --reviewer codex
./scripts/dev/review.sh --reviewer antigravity
```

Reviewers are `claude`, `codex` and `antigravity`. The script runs the reviewer
read-only and posts its result as a comment bound to the diff. A later push
that changes the diff needs a new review. `record` posts a review done
elsewhere and `dispose` answers findings; `--help` lists the other commands.
Local runs apply the same policy and rules as the check. Two things it needs:

- A `cirwel/unitares` checkout beside this repository, or
  `UNITARES_REVIEW_ENGINE_SOURCE` pointing at one.
- A GitHub App token. It refuses to post a record under a personal login.
  The maintainers' agents run it as `unitares-github -- review --reviewer codex`,
  which lends it the agents' App token. Without that App, `record --emit`
  prints a record to post another way.

The gate takes authorship from a `claude/`, `codex/` or `gemini/` branch
prefix and from a `Model:` line in the pull request description. A change it
can prove is wholly Dependabot's can pass on a listed path with two families'
reviews. Any other pull request with neither (an outside contributor, a branch
named `docs/...` with no signature) passes normally off the listed paths
unless it declares `Classification: capability`. It can never pass on a listed
path or as a capability change, and no waiver applies. To land such a change, an agent
reproduces it on its own signed branch, credits the original, and has two
other families review it. Do not add a model signature to someone else's pull
request.

The check and the script run the same engine: `scripts/dev/review_gate.py` from
`cirwel/unitares` at the commit named by `ENGINE_COMMIT` in
`scripts/dev/plugin_review_gate.py`. The workflow names the same commit, and a
test keeps the two equal. The workflow's steps execute only default-branch
code and that pinned file. It reads the policy from the pull request's base,
so a pull request cannot change the rules applied to itself. Anyone who can
push a branch here can also add a workflow that writes a check named
`review`, which is one reason every workflow file is on the list: the diff
that does it needs two families, and reviewers should read a new or changed
workflow as they would a change to the gate.

The skill mirror and the version bump carry no model author. Their files stay
out of the policy, so those pull requests show a neutral check and deliver as
before.

### Routine delivery and the canonical skill mirror

The owning agent completes ordinary validated PRs by marking them ready and
adding `approved-to-merge`; the merge queue then delivers them (enrolled
2026-12-28), and no step waits for the operator to click. Never put that label
on an `auto/plugin-skill-sync` or `auto/plugin-release-prep` PR: the workflow
below merges those, after checks the queue does not run. The operator
decides reserved policy and authority changes once. Approved content may then
propagate without another approval of the same decision.

Operator-delegated on 2026-10-14: `Verified mirror delivery` owns completion
of `auto/plugin-skill-sync` PRs. After CI it independently compares every skill
file and attestation with canonical `cirwel/unitares` master, recomputes the
manifest, and rejects any change outside `skills/`. It checks the current PR
head and honors `automerge-hold`, `do-not-merge`, and `governance-sensitive`.
It updates a behind branch and waits for fresh CI, or merges the verified head
using GitHub's normal protections. It never executes code from the PR.

Operator-approved on 2026-11-28: the same workflow owns the version bump, on
`auto/plugin-release-prep`. Claude's plugin cache is keyed by version, so the
local deploy refuses any change to a file a host loads (everything except
`skills/.attestations/`) at an unchanged version. When master has such a
change, `scripts/dev/release-prep.py` writes one commit: parent current master,
tree master with the six version fields moved to the next unused patch version.
It waits while a healthy mirror PR is open, so one bump covers both. It merges
only a head whose parent and tree are exactly that commit's, after CI passes,
and honors the same hold labels. A hand bump on master closes its PR. You may
still bump by hand in a PR; keep all six fields in step (CI checks this).

Checks of what a skill says live in `cirwel/unitares`, beside the text they
check. A test here that pins mirrored skill wording fails only after the
canonical change has merged, on a mirror PR its author does not watch (#204,
#367, #402). Tests in this repository cover the mirror's integrity, not its
wording.

The `mirror-delivery` environment allows only `master`, with no required human
reviewers. Its `UNITARES_AGENT_APP_PRIVATE_KEY` secret and
`UNITARES_AGENT_APP_CLIENT_ID` variable mint a short-lived token for this repo
only. The App authenticates delivery; the canonical commit, PR head and CI
establish what was checked. A blocked run explains the failed condition in its
Actions summary so an agent can investigate. A mirror that cannot land also
gets one open issue labelled `ci-finding`: at once when CI is red on the
current base, otherwise when a head has been held for three hours. A
maintainer hold label is deliberate and opens none. The issue closes when the
mirror lands or no mirror PR remains open. No general merge bypass is added.

Before opening or merging a PR, check:

- the README still matches the runtime story
- commands match current UNITARES semantics
- skills do not point at stale server paths
- hooks do not create noisy or misleading governance behavior
- Claude and Codex manifests each point at host-compatible MCP and hook files
- host-dependent hook commands select a host explicitly, with payload fixtures
  covering that host's edit and Stop wire formats
- synchronous Codex PostToolUse hooks remain bounded and do not make edit-level
  governance check-ins

Run the full local suite before delivery:

```bash
./scripts/dev/lint-command-cache-contract.sh
./scripts/dev/lint-doc-drift.sh
python3 scripts/dev/lint-doc-command-examples.py
./scripts/check-skill-freshness.sh
python3 -m pytest
```

## Current Principle

Prefer:

- meaningful check-ins over per-edit check-ins
- live runtime diagnostics over hardcoded thresholds
- adapter-specific behavior in adapter files
- shared guidance in shared skills and commands

## Worktree And Branch Cleanup

Cleanup is a reconciliation task, not a branch-age heuristic. This repository
uses squash merges, so ancestry-only commands such as `git branch --merged`
can misclassify a delivered branch as unmerged.

1. Inventory every worktree, local branch, remote-tracking ref, stash, and PR
   state before pruning any evidence.
2. Record locked worktrees and repo-rooted processes; do not remove a worktree
   that is locked, active, or dirty.
3. Treat dirty worktrees, branches without upstreams, and commits created after
   a PR merged as recoverable work until reviewed.
4. Fetch updates, then inspect the proposed `--prune` result before pruning
   remote-tracking refs.
5. Remove only clean, inactive worktrees whose branch has no post-merge commits.
6. Run `git branch-hygiene --include-gone` as a dry run before deleting merged
   local branches; use GitHub PR state for squash-merged heads.
7. Run `git worktree prune --dry-run --verbose` before pruning stale metadata.

Do not force-delete a branch merely because its upstream is gone. Preserve the
commit on a fresh branch and PR, or document why the work is intentionally
retired first.

## CI and canonical snapshots

CI validates an unchanged skill bundle against the canonical source revision
recorded by its last landed verified mirror. The selector reads only the trusted
event base history, proves that base is on plugin master ancestry, requires the
source to be an ancestor of canonical master, and proves exact skill bytes,
file modes, attestations, and manifest hashes. Unlanded stacked-PR bases fail
closed; use a base already on plugin master ancestry.
This lets a test or hook repair land when canonical master has newer guidance
that needs the repair before its mirror can pass.

Any change to the skills tree selects current canonical master instead. Missing
provenance, incomplete history, or content mismatches fail closed. Source-digest
and calendar-age freshness checks still run, using the selected snapshot. The
privileged mirror-delivery workflow still verifies an exact mirror of current
canonical master and successful CI for the exact PR head. No freshness or
required-check bypass is used.
