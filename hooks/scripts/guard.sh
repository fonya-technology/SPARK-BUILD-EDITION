#!/usr/bin/env bash
# SPARK guard hook - PreToolUse. Thin wrapper around guard.py.
#
# Inside a SPARK project it enforces the rules SPARK cannot afford to leave to
# instruction-following:
#   1. Only the human pushes, opens pull requests, and merges them.
#   2. No agent commits to main/master. Work happens on a branch.
#   3. No agent writes a real .env file. Only .env.example and friends.
#   4. No hard reset, forced clean, or history rewrite.
#
# Exit 0 = allow. Exit 2 = block, and stderr is returned to Claude so it knows
# why and what to do instead.
#
# Escape hatch: start Claude Code with SPARK_GUARD_OFF=1 to disable. Intended
# for debugging the hook itself, not for routine work.
#
# Windows: requires Git Bash. See README.md.

set -uo pipefail

[ "${SPARK_GUARD_OFF:-0}" = "1" ] && exit 0

payload="$(cat)"

# Most tool calls cannot break any rule. Skip starting Python for those.
case "$payload" in
  *git*|*gh*|*.env*) ;;
  *) exit 0 ;;
esac

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# On Windows, `python3` can be a Microsoft Store stub that exits with an error
# when Python is not installed, so try each candidate until one really runs.
for py in python3 python py; do
  command -v "$py" >/dev/null 2>&1 || continue
  printf '%s' "$payload" | "$py" "$DIR/guard.py"
  rc=$?
  if [ "$rc" -eq 0 ] || [ "$rc" -eq 2 ]; then exit "$rc"; fi
done

echo "spark-guard: no working Python found, guard is INACTIVE" >&2
exit 1
