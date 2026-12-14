#!/bin/sh
set -eu
test -x .githooks/pre-commit
if current=$(git config --get core.hooksPath); then
  if [ "$current" = .githooks ]; then exit 0; fi
  echo '既存の core.hooksPath との統合が必要です。' >&2
  exit 1
fi
for hook in "$(git rev-parse --git-path hooks)"/*; do
  case "$hook" in *.sample) continue ;; esac
  if [ -f "$hook" ] && [ -x "$hook" ]; then
    echo "既存 hook との統合が必要です ($hook)" >&2
    exit 1
  fi
done
git config --local core.hooksPath .githooks
