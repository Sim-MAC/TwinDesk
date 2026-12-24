#!/bin/bash
# Merge an upstream TwinDesk release tag into this iOS 15 / TrollStore fork.
#
# Usage: sync-upstream.sh <upstream-tag>     e.g. sync-upstream.sh v3.3.4
#
# Exit codes: 0 = merged and committed, 2 = already up to date,
#             1 = needs a human (unresolvable conflict / new AppIntents use).
#
# The fork's own changes on top of upstream are: SiriKit instead of
# AppIntents, iOS 15 SwiftUI fallbacks, deployment target 15.0, the
# TrollStore update check, and the removal of every non-iOS platform.
# Almost every upstream merge conflict comes from that last item, so it
# is resolved mechanically here:
#   - files deleted in the fork but modified upstream  -> stay deleted
#   - non-iOS top-level dirs re-added by upstream      -> pruned again
#   - README.md                                        -> fork version
#   - ios/TwinDesk/Lang/*.json                         -> key union
# Anything else is left for a human instead of guessing.
set -euo pipefail

TAG="${1:?usage: sync-upstream.sh <upstream-tag>}"

# Open (or find) the "needs attention" issue over the REST API. The
# workflow's own notification step searches with `gh issue list
# --search`, whose GraphQL search the Actions token cannot use
# ("Resource not accessible by integration"), so the issue is opened
# here instead; the workflow step then finds it already open. Never
# fails the sync: notification is best-effort.
open_attention_issue() {
  [ -n "${GH_TOKEN:-}" ] && [ -n "${GITHUB_REPOSITORY:-}" ] || return 0
  local title="Upstream sync needs attention" existing
  existing=$(gh api "repos/$GITHUB_REPOSITORY/issues?state=open&per_page=100" \
    --jq "[.[] | select(.title == \"$title\" and (.pull_request | not))] | length" 2>/dev/null) || return 0
  [ "$existing" = "0" ] || return 0
  gh api "repos/$GITHUB_REPOSITORY/issues" -f title="$title" \
    -f body="The scheduled upstream sync of $TAG needs a human: a merge conflict that is not mechanical, new AppIntents use, or an iOS 15 fallback that no longer applies. Log: ${GITHUB_SERVER_URL:-https://github.com}/$GITHUB_REPOSITORY/actions/runs/${GITHUB_RUN_ID:-}" \
    >/dev/null 2>&1 || true
}
UPSTREAM_URL="https://github.com/InukaAsith/TwinDesk.git"
PRUNE=(android android-tv ios-control linux linux-helper nix tools
       windows windows-helper .mcp.json)

git remote get-url upstream >/dev/null 2>&1 || git remote add upstream "$UPSTREAM_URL"
# Fetch into a private ref, not refs/tags/$TAG: the workflow tags the
# merge commit with that same version name for the fork's own release.
git fetch --quiet --no-tags upstream "refs/tags/$TAG:refs/upstream/$TAG"

if git merge-base --is-ancestor "refs/upstream/$TAG" HEAD; then
  echo "$TAG is already merged into HEAD; nothing to do."
  exit 2
fi

# A conflicting merge exits non-zero; the resolution below decides whether
# the conflicts are the mechanical kind. A clean merge is fine too.
git merge --no-commit --no-ff "refs/upstream/$TAG" || true

# Deleted in the fork, modified upstream: the deletion wins.
# (Not --diff-filter=DU: that is "deleted OR unmerged" and would also
# delete the both-modified files resolved below.)
git status --porcelain | awk '$1 == "DU" {print $2}' |
  xargs -r git rm -qf --ignore-unmatch --

# Prune non-iOS platforms upstream (re-)added since the last sync.
for d in "${PRUNE[@]}"; do
  git rm -rqf --ignore-unmatch -- "$d" 2>/dev/null || true
  rm -rf -- "$d"
done
# Keep this fork's workflows exactly as they are. The Actions
# GITHUB_TOKEN has no `workflows` permission, so a merge commit that
# creates or updates any .github/workflows file is rejected on push;
# upstream workflow changes are therefore not taken.
git rm -rqf --ignore-unmatch -- .github/workflows
git checkout HEAD -- .github/workflows

# Both-modified conflicts with a known resolution.
while IFS= read -r f; do
  case "$f" in
    README.md|ios/TwinDesk/Core/Intents.swift)
      # Intents.swift is the fork's SiriKit port; upstream's AppIntents
      # version is never taken (new behaviour is ported by
      # ios15-patches.py into ShortcutActions.swift).
      git checkout --ours -- "$f" && git add -- "$f" ;;
    ios/TwinDesk/Lang/*.json)
      python3 - "$f" <<'PY'
import json, subprocess, sys
path = sys.argv[1]
def stage(n):
    out = subprocess.check_output(["git", "show", f":{n}:{path}"])
    return json.loads(out)
ours, theirs = stage(2), stage(3)
merged = dict(theirs)                       # upstream wording wins
for k, v in ours.items():                   # keep fork-only keys
    merged.setdefault(k, v)
with open(path, "w", encoding="utf-8") as fh:
    json.dump(merged, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
PY
      git add -- "$f" ;;
  esac
done < <(git status --porcelain | awk '$1 == "UU" {print $2}')

# Known content conflicts and iOS 16+ APIs in newly merged code get
# their iOS 15 fallbacks from ios15-patches.py (exact-string edits; a
# pattern that no longer matches stops the sync for a human).
if ! python3 .github/scripts/ios15-patches.py; then
  echo "iOS 15 fallbacks no longer apply cleanly to $TAG." >&2
  open_attention_issue
  exit 1
fi

# Anything still conflicted needs a human; do not commit a guess.
if [ -n "$(git diff --name-only --diff-filter=U)" ]; then
  echo "Unresolvable conflicts merging $TAG:" >&2
  git diff --name-only --diff-filter=U >&2
  open_attention_issue
  exit 1
fi

# iOS 15 invariants. The deployment target is what makes the compiler
# reject unguarded iOS 16+ APIs, so pin it even if upstream raises theirs.
python3 - <<'PY'
import re
p = "ios/project.yml"
s = open(p, encoding="utf-8").read()
s2 = re.sub(r'(deploymentTarget:\s*\n\s*iOS:\s*)"[^"]+"', r'\1"15.0"', s)
assert '"15.0"' in s2, "could not pin iOS deployment target to 15.0"
open(p, "w", encoding="utf-8").write(s2)
PY
if grep -rq "import AppIntents" ios --include='*.swift'; then
  echo "Upstream $TAG uses AppIntents again; it needs a SiriKit port first:" >&2
  grep -rl "import AppIntents" ios --include='*.swift' >&2
  open_attention_issue
  exit 1
fi

git add -A
git commit --no-edit -m "Merge upstream $TAG (iOS 15 fork sync)"
echo "Merged $TAG."
