#!/usr/bin/env bash
# SPARK guard hook — PreToolUse. Thin wrapper around guard.py.
#
# Enforces the three rules SPARK cannot afford to leave to instruction-following:
#   1. Only the human runs `git push`. Agents commit locally, always.
#   2. No agent commits to main/master. Work happens on a branch.
#   3. No agent writes a real .env file. Only .env.example and friends.
#
# Exit 0 = allow. Exit 2 = block, and stderr is returned to Claude so it knows
# why and what to do instead.
#
# Escape hatch: set SPARK_GUARD_OFF=1 to disable. Intended for debugging the
# hook itself, not for routine work. If you find yourself setting it during a
# build, the protocol is telling you something.
#
# Windows: requires Git Bash. Without it, see the fallback note in README.md.

set -uo pipefail

if [ "${SPARK_GUARD_OFF:-0}" = "1" ]; then
  exit 0
fi

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  # No interpreter: fail open rather than bricking every tool call, but say so.
  echo "spark-guard: python not found, guard is INACTIVE" >&2
  exit 0
fi

exec "$PY" "$DIR/guard.py"
