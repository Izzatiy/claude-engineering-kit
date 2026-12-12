#!/usr/bin/env bash
# Run every local check: static validation, unit tests, shellcheck (if installed) and
# `claude plugin validate` (if the claude CLI is installed). Exit 1 on any failure.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1
status=0
echo "== static validation"; python3 scripts/validate.py || status=1
echo "== unit tests"; python3 -m unittest discover -s tests -q || status=1
if command -v shellcheck >/dev/null; then
  echo "== shellcheck"; shellcheck -S warning scripts/*.sh scripts/hooks/*.sh evals/*/scaffold.sh || status=1
else
  echo "== shellcheck: not installed, skipped"
fi
if command -v claude >/dev/null; then
  echo "== claude plugin validate"; claude plugin validate . || status=1
else
  echo "== claude plugin validate: claude CLI not installed, skipped"
fi
[ "$status" = 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED"
exit "$status"
