#!/usr/bin/env bash
# Create a version-only release PR from the latest origin/main.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
version=${1:?Usage: bash scripts/release-pr.sh X.Y.Z}
repo=webscrape-ai/webscrape-ai
if [[ -n $(git status --porcelain) ]]; then
  echo 'Commit or stash local changes before preparing a release.' >&2
  exit 1
fi
if [[ ! $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo 'Expected a stable X.Y.Z version.' >&2
  exit 1
fi
gh auth status --active >/dev/null
git fetch origin main
branch="release/sdk-$version"
git switch --no-track -c "$branch" origin/main
python3 sdk/release.py --prepare "$version"
git add -u sdk
git commit -m "Release SDKs $version"
git push --set-upstream origin "$branch"
gh pr create --repo "$repo" --base main --head "$branch" \
  --title "Release SDKs $version" \
  --body "Merging publishes $version to PyPI, npm, crates.io and the Go module proxy after checks pass. Maven Central runs only when enabled. Review the API changes and document any migration steps before merging."
