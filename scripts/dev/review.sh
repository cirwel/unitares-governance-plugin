#!/usr/bin/env bash
# review.sh: review this branch's pull request diff with the public UNITARES
# review engine, at the commit the Review Gate workflow reads records with.
# The engine runs a reviewer CLI read-only, posts the result on the pull
# request as a record bound to the diff, and the workflow turns that record
# into the `review` check.
#
#   ./scripts/dev/review.sh --reviewer codex          # review and post a record
#   ./scripts/dev/review.sh --fresh --reviewer antigravity
#   ./scripts/dev/review.sh record ...                # a review done elsewhere
#   ./scripts/dev/review.sh dispose ...               # answer recorded findings
#   ./scripts/dev/review.sh key                       # this diff's key
#
# Reviewers: claude, codex, antigravity. Use one from a model family that did
# not write the change. Exit codes are the engine's: 0 complete, 1 findings,
# 2 unreviewed, 3 a second model family is still needed.
#
# The writer and the reader stay on one engine version. The pin is
# ENGINE_COMMIT in plugin_review_gate.py, read from origin/master and never
# from the working tree, so a branch cannot choose the engine its own review
# runs. Changing the pin is a reviewed change to that file.
#
# No --background: a caller that lends this script a short-lived GitHub token
# revokes it when the script returns. Background the caller instead.

set -euo pipefail

SELF="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
PROJECT_ROOT="$(cd "$(dirname "$SELF")/../.." && pwd)"
cd "$PROJECT_ROOT"

GATE=scripts/dev/plugin_review_gate.py

usage() {
    sed -n '2,24p' "$SELF" | sed -E 's/^# ?//'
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

COMMIT="$(git show "origin/master:$GATE" 2>/dev/null | pin_from || true)"
if [[ -z "$COMMIT" ]]; then
    if git rev-parse --verify --quiet origin/master >/dev/null 2>&1 \
            && ! git cat-file -e "origin/master:$GATE" 2>/dev/null; then
        # origin/master has no gate at all (the change that adds it is still
        # open), so there is no reviewed pin to protect yet.
        COMMIT="$(pin_from < "$GATE" || true)"
        echo "[review] origin/master has no $GATE; using this checkout's engine pin" >&2
    fi
fi
if [[ -z "$COMMIT" ]]; then
    echo "[review] cannot read ENGINE_COMMIT from origin/master:$GATE; fetch origin first" >&2
    exit 2
fi

if [[ -n "${UNITARES_REVIEW_ENGINE_SOURCE:-}" ]]; then
    ENGINE_SOURCE="$UNITARES_REVIEW_ENGINE_SOURCE"
else
    COMMON_DIR="$(cd "$(git rev-parse --git-common-dir)" && pwd -P)"
    ENGINE_SOURCE="$(dirname "$(dirname "$COMMON_DIR")")/unitares"
fi
if ! git -C "$ENGINE_SOURCE" rev-parse --git-dir >/dev/null 2>&1; then
    echo "[review] no cirwel/unitares checkout at $ENGINE_SOURCE; set UNITARES_REVIEW_ENGINE_SOURCE" >&2
    exit 2
fi
# One tree per pin, so two runs or two pins never share one.
ENGINE="${UNITARES_REVIEW_ENGINE_DIR:-$(dirname "$ENGINE_SOURCE")/wt/unitares-governance-plugin-review-engine-${COMMIT:0:12}}"

if [[ ! -d "$ENGINE" ]]; then
    if ! git -C "$ENGINE_SOURCE" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
        git -C "$ENGINE_SOURCE" fetch --quiet origin "$COMMIT" || {
            echo "[review] cannot fetch engine commit $COMMIT into $ENGINE_SOURCE" >&2
            exit 2
        }
    fi
    mkdir -p "$(dirname "$ENGINE")"
    # A concurrent run may have created it first; the checks below decide.
    git -C "$ENGINE_SOURCE" worktree add --quiet --detach "$ENGINE" "$COMMIT" 2>/dev/null || true
fi
# Locked so worktree cleanup leaves it alone; already-locked is fine.
git -C "$ENGINE_SOURCE" worktree lock --reason \
    "plugin review engine pinned at ${COMMIT:0:12} (scripts/dev/review.sh)" "$ENGINE" 2>/dev/null || true
# Run only an unchanged copy of the pinned commit, as plugin_review_gate.py does.
if [[ "$(git -C "$ENGINE" rev-parse HEAD 2>/dev/null)" != "$COMMIT" \
      || -L "$ENGINE/scripts/dev/review_gate.py" \
      || -n "$(git -C "$ENGINE" status --porcelain --untracked-files=no 2>/dev/null || echo unreadable)" ]]; then
    echo "[review] $ENGINE is not an unchanged checkout of $COMMIT; refusing to run it" >&2
    exit 2
fi

case "${1:-}" in
    record|dispose|waive|key|sweep) CMD=("$@") ;;
    *) CMD=(review "$@") ;;
esac

exec python3 "$ENGINE/scripts/dev/review_gate.py" "${CMD[@]}"
