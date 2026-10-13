#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v gh >/dev/null 2>&1; then
  echo "Установите GitHub CLI: brew install gh"
  exit 1
fi
if ! gh auth status >/dev/null 2>&1; then
  echo "Войдите: gh auth login"
  exit 1
fi
REPO_NAME="${1:-barnsley-fern}"
if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin main
else
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
fi
gh repo view --json url -q .url
