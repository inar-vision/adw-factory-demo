#!/usr/bin/env bash
# Run this on YOUR machine (needs `git` and `gh`, already authenticated via
# `gh auth login`). Seeds the empty demo repo with starter code and opens
# the sample issue the ADW pipeline will react to.
set -euo pipefail

REPO="inar-vision/adw-factory-demo"
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$DIR"
git init -q
git add -A
git commit -q -m "Seed: stringtools.slugify with a real bug + a failing test suite"
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/${REPO}.git"
git push -u origin main

gh issue create --repo "$REPO" \
  --title "slugify() doesn't handle punctuation, repeated spaces, or padding" \
  --body-file "$DIR/ISSUE.md"

echo "Seeded $REPO and opened the sample issue."
