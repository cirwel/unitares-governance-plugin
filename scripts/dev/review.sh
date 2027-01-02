#!/usr/bin/env bash
# review.sh: review this branch's pull request diff with the public UNITARES
# review engine, at the commit the Review Gate workflow reads records with.
# The engine runs a reviewer CLI read-only, posts the result on the pull
# request as a record bound to the diff, and the workflow turns that record
# into the `review` check.
#
#   ./scripts/dev/review.sh --reviewer codex          # review and post a record
#   ./scripts/dev/review.sh --fresh --reviewer antigravity
#   ./scripts/dev/review.sh record FILE --reviewer-name NAME   # a review done elsewhere
#   ./scripts/dev/review.sh record --emit ...         # print the record, post nothing
#   ./scripts/dev/review.sh dispose ...               # answer recorded findings
#   ./scripts/dev/review.sh waive ...                 # maintainer only
#   ./scripts/dev/review.sh key                       # this diff's key
#   ./scripts/dev/review.sh sweep ...                 # a review host's loop
#   ./scripts/dev/review.sh --pr N <any of the above> # --pr and --base go first
#
# A relative FILE is read from the repository root, wherever you call from.
#
# Reviewers: claude, codex, antigravity. Use one from a model family that did
# not write the change. Exit codes are the engine's: 0 complete, 1 findings,
# 2 unreviewed, 3 a second model family is still needed. For a command's own
# options, give it --help (for example: record --help).
#
# The writer and the reader stay on one engine version and one set of rules.
# The engine pin (ENGINE_COMMIT) and the launcher that applies this
# repository's policy, plugin_review_gate.py, are both read from origin/master
# and never from the working tree, so a branch cannot choose what its own
# review runs. Changing either is a reviewed change to that file.
#
# No --background: a caller that lends this script a short-lived GitHub token
# revokes it when the script returns. Background the caller instead.

set -euo pipefail

CALLER_DIR="$PWD"
SELF="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
PROJECT_ROOT="$(cd "$(dirname "$SELF")/../.." && pwd)"
cd "$PROJECT_ROOT"

GATE=scripts/dev/plugin_review_gate.py

usage() {
    sed -n '2,32p' "$SELF" | sed -E 's/^# ?//'
    echo
    echo "The engine source is a cirwel/unitares checkout: UNITARES_REVIEW_ENGINE_SOURCE,"
    echo "or the unitares directory beside this repository's main checkout."
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac

for a in "$@"; do
    if [[ "$a" == --background ]]; then
        echo "[review] --background is not supported here; background the caller instead" >&2
        exit 2
    fi
done

pin_from() {
    sed -nE 's/^ENGINE_COMMIT = "([0-9a-f]{40})"$/\1/p'
}

SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/plugin-review.XXXXXX")"
trap 'rm -rf "$SCRATCH"' EXIT
# Bash skips the EXIT trap when a signal ends it; exiting from these runs it.
trap 'exit 130' INT
trap 'exit 143' TERM
LAUNCHER="$SCRATCH/plugin_review_gate.py"

if git show "origin/master:$GATE" > "$LAUNCHER" 2>/dev/null; then
    :
elif git rev-parse --verify --quiet origin/master >/dev/null 2>&1 \
        && ! git cat-file -e "origin/master:$GATE" 2>/dev/null; then
    # origin/master has no gate at all (the change that adds it is still
    # open), so there is no reviewed launcher or pin to protect yet.
    cp "$GATE" "$LAUNCHER"
    echo "[review] origin/master has no $GATE; using this checkout's launcher and engine pin" >&2
else
    echo "[review] cannot read origin/master:$GATE; fetch origin first" >&2
    exit 2
fi
COMMIT="$(pin_from < "$LAUNCHER" || true)"
if [[ -z "$COMMIT" ]]; then
    echo "[review] no ENGINE_COMMIT in $GATE as read from origin/master" >&2
    exit 2
fi

# A path from the environment is taken relative to where the caller stood,
# and made absolute: git -C would otherwise resolve it a second time.
absolute() {
    local path="$1"
    [[ "$path" == /* ]] || path="$CALLER_DIR/$path"
    while [[ "$path" == */ && "$path" != / ]]; do path="${path%/}"; done
    printf '%s\n' "$path"
}

if [[ -n "${UNITARES_REVIEW_ENGINE_SOURCE:-}" ]]; then
    ENGINE_SOURCE="$(absolute "$UNITARES_REVIEW_ENGINE_SOURCE")"
else
    COMMON_DIR="$(cd "$(git rev-parse --git-common-dir)" && pwd -P)"
    ENGINE_SOURCE="$(dirname "$(dirname "$COMMON_DIR")")/unitares"
fi
if ! git -C "$ENGINE_SOURCE" rev-parse --git-dir >/dev/null 2>&1; then
    echo "[review] no cirwel/unitares checkout at $ENGINE_SOURCE; set UNITARES_REVIEW_ENGINE_SOURCE" >&2
    exit 2
fi
# One tree per pin, shared by every run on that pin and never edited.
ENGINE="$(absolute "${UNITARES_REVIEW_ENGINE_DIR:-$(dirname "$ENGINE_SOURCE")/wt/unitares-governance-plugin-review-engine-${COMMIT:0:12}}")"

# Every run takes this lock for a moment, including one that finds the tree
# already there: a second run must not read a checkout the first is still
# writing.
CREATING="$ENGINE.creating"
mkdir -p "$(dirname "$ENGINE")"
waited=0
until mkdir "$CREATING" 2>/dev/null; do
    if (( waited >= 120 )); then
        echo "[review] $CREATING has been held for two minutes; if no review is starting, remove it" >&2
        exit 2
    fi
    sleep 1
    waited=$((waited + 1))
done
trap 'rmdir "$CREATING" 2>/dev/null || true; rm -rf "$SCRATCH"' EXIT
if [[ ! -d "$ENGINE" ]]; then
    if ! git -C "$ENGINE_SOURCE" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
        git -C "$ENGINE_SOURCE" fetch --quiet origin "$COMMIT" || {
            echo "[review] cannot fetch engine commit $COMMIT into $ENGINE_SOURCE" >&2
            exit 2
        }
    fi
    git -C "$ENGINE_SOURCE" worktree add --quiet --detach "$ENGINE" "$COMMIT" || true
fi
rmdir "$CREATING" 2>/dev/null || true
trap 'rm -rf "$SCRATCH"' EXIT
# Run only an unchanged copy of the pinned commit, as plugin_review_gate.py does.
if [[ "$(git -C "$ENGINE" rev-parse HEAD 2>/dev/null)" != "$COMMIT" \
      || -L "$ENGINE/scripts/dev/review_gate.py" \
      || -n "$(git -C "$ENGINE" status --porcelain --untracked-files=no 2>/dev/null || echo unreadable)" ]]; then
    echo "[review] $ENGINE is not an unchanged checkout of $COMMIT; refusing to run it" >&2
    echo "[review] if an interrupted run left it half-made: git -C $ENGINE_SOURCE worktree remove --force --force $ENGINE" >&2
    exit 2
fi
# Locked so worktree cleanup leaves it alone; already-locked is fine.
git -C "$ENGINE_SOURCE" worktree lock --reason \
    "plugin review engine pinned at ${COMMIT:0:12} (scripts/dev/review.sh)" "$ENGINE" 2>/dev/null || true

# --pr and --base belong to the engine itself and come before its command.
GLOBALS=()
while [[ $# -gt 0 ]]; do
    case "$1" in
        --pr|--base)
            [[ $# -ge 2 ]] || { echo "[review] $1 needs a value" >&2; exit 2; }
            GLOBALS+=("$1" "$2"); shift 2 ;;
        --pr=*|--base=*) GLOBALS+=("$1"); shift ;;
        *) break ;;
    esac
done
case "${1:-}" in
    review|record|dispose|waive|key|sweep) CMD=("$@") ;;
    *) CMD=(review "$@") ;;
esac

# The engine runs from the repository root, so it reads a relative FILE from
# there. Guessing which argument is the file went wrong twice; say it instead.
if [[ "$CALLER_DIR" != "$PROJECT_ROOT" ]]; then
    case "${CMD[0]}" in
        record|dispose)
            echo "[review] a relative FILE is read from $PROJECT_ROOT, not from $CALLER_DIR" >&2 ;;
    esac
fi

# Not exec: the scratch copy of the launcher is removed on exit.
# -u keeps stdout unbuffered through pipes even under -I (which ignores PYTHONUNBUFFERED).
python3 -I -u "$LAUNCHER" --engine-checkout "$ENGINE" --local \
    ${GLOBALS[@]+"${GLOBALS[@]}"} "${CMD[@]}"
