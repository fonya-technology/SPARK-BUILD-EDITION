#!/usr/bin/env bash
# SPARK context hook.
#
#   context.sh start       SessionStart: tell Claude where the project stands.
#   context.sh precompact  PreCompact: tell the summariser what must survive.
#
# Silent outside a SPARK project. Read-only: it never writes state and never
# resumes work by itself.

set -uo pipefail

root="${CLAUDE_PROJECT_DIR:-$PWD}"
config="$root/docs/config.md"
progress="$root/docs/progress.md"

grep -qE '^# SPARK Config|^spark_edition:' "$config" 2>/dev/null || exit 0

case "${1:-start}" in
  precompact)
    cat <<'EOF'
This session is running the SPARK protocol. The summary must keep, exactly:
the /spark: command in progress and its phase; the milestone and branch; the
baseline commit SHA; every hypothesis already eliminated and how many of the
three are used; which agents are still running and what each was asked; every
gate still waiting for the operator, and that it has NOT been approved.
Say that docs/progress.md is the source of truth if it disagrees.
EOF
    ;;
  start)
    [ -f "$progress" ] || exit 0
    echo "This is a SPARK project. Checkpoint from docs/progress.md:"
    echo
    # The state above the log is what matters; the log grows without limit.
    sed '/^## Checkpoint log/,$d' "$progress" | head -c 4000
    echo
    echo "This is status only. If a /spark: command was already running in this"
    echo "conversation, re-read its phase in docs/ and continue. Otherwise do not"
    echo "start or resume one: tell the operator which command to type."
    ;;
esac
exit 0
