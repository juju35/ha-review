#!/usr/bin/env bash
# Applies patches/<repo>.patch on each repo's main, pushes the branch, opens the PR and enables squash auto-merge.
# Run from the ha-review folder on a machine where gh is logged in as juju35.
set -euo pipefail
cd "$(dirname "$0")/.."
BRANCH=test/reproducible-screenshots
TITLE="test: make screenshot captures reproducible"
WORK=$(mktemp -d)
for patch in patches/*.patch; do
  repo=$(basename "$patch" .patch)
  if gh pr list -R "juju35/$repo" --head "$BRANCH" --state all --json number --jq '.[0].number' | grep -q .; then
    echo "skip $repo: PR already exists"; continue
  fi
  git clone -q --depth 1 "https://github.com/juju35/$repo" "$WORK/$repo"
  if ! git -C "$WORK/$repo" apply --check "$PWD/$patch" 2>/dev/null; then
    echo "SKIP $repo: patch no longer applies (redo it by hand)"; continue
  fi
  git -C "$WORK/$repo" switch -q -c "$BRANCH"
  git -C "$WORK/$repo" apply "$PWD/$patch"
  git -C "$WORK/$repo" add -A
  git -C "$WORK/$repo" -c user.name=juju35 -c user.email=julienstephan29@gmail.com commit -q -m "$TITLE"
  git -C "$WORK/$repo" push -q -u origin "$BRANCH"
  gh pr create -R "juju35/$repo" --head "$BRANCH" --title "$TITLE" --body-file pr-body.md
  gh pr merge -R "juju35/$repo" "$BRANCH" --squash --auto --subject "$TITLE" --body-file pr-body.md || true
  echo "done $repo"
done
rm -rf "$WORK"
