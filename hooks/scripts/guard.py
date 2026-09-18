#!/usr/bin/env python3
"""SPARK guard — PreToolUse hook body.

Reads the hook payload on stdin. Exit 0 allows the tool call; exit 2 blocks it
and returns stderr to Claude as the reason.

Fails open on anything it cannot parse. A guard that bricks every tool call on
a malformed payload is worse than no guard at all.
"""

import json
import re
import subprocess
import sys

ENV_ALLOWED = (".env.example", ".env.template", ".env.sample", ".env.defaults")

# `git push`, `git -C /repo push`, `git --no-pager push`, etc.
GIT_SUB = r"\bgit\b(?:\s+(?:-[-\w]+|--[-\w]+=\S+)(?:\s+[^\s-]\S*)?)*\s+{}\b"
RE_PUSH = re.compile(GIT_SUB.format("push"))
RE_COMMIT = re.compile(GIT_SUB.format("commit"))
RE_FORCE = re.compile(r"\bgit\b.*\bpush\b.*(?:--force(?:-with-lease)?|(?<!\w)-f(?!\w))")
RE_REWRITE = re.compile(r"\bgit\b.*\b(?:filter-branch|filter-repo)\b")
RE_HARD_RESET = re.compile(r"\bgit\s+reset\s+--hard\b")


def block(msg: str) -> None:
    sys.stderr.write("SPARK guard blocked this action.\n\n" + msg + "\n")
    sys.exit(2)


def current_branch() -> str:
    """Current branch name, or "" if it cannot be determined.

    symbolic-ref is tried first because it reports the branch correctly on a
    repo with no commits yet, where rev-parse returns the literal "HEAD".
    That case matters: Milestone 0 and the prototype scaffold both run against
    a freshly initialised repo.
    """
    for args in (
        ["git", "symbolic-ref", "--short", "-q", "HEAD"],
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    ):
        try:
            out = subprocess.run(args, capture_output=True, text=True, timeout=5)
        except Exception:
            continue
        name = out.stdout.strip()
        if name and name != "HEAD":
            return name
    return ""


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    tool = payload.get("tool_name", "")
    ti = payload.get("tool_input") or {}

    # ------------------------------------------------------------ file writes
    if tool in ("Write", "Edit", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        name = path.replace("\\", "/").rsplit("/", 1)[-1]
        if name.startswith(".env") and name not in ENV_ALLOWED:
            block(
                f"Writing to {name} is not permitted.\n"
                "Real environment files hold secrets and are never agent-written.\n"
                "Write .env.example instead, with a placeholder and an explanatory\n"
                "comment for each variable, then tell the human which values to fill in."
            )
        sys.exit(0)

    if tool != "Bash":
        sys.exit(0)

    # --------------------------------------------------------------- commands
    cmd = re.sub(r"\s+", " ", ti.get("command", "") or "").strip()

    if RE_PUSH.search(cmd):
        block(
            "`git push` is reserved for the human operator. Agents commit locally only.\n"
            "Finish the commit, write the exact push command into docs/pr-draft.md,\n"
            "and hand it to the human. Do not attempt another route to the remote."
        )

    if RE_FORCE.search(cmd) or RE_REWRITE.search(cmd) or RE_HARD_RESET.search(cmd):
        block(
            "Destructive git operations (force push, hard reset, history rewrite) are\n"
            "not permitted. If history genuinely needs repair, describe the problem and\n"
            "your recommended fix to the human and let them run it."
        )

    if RE_COMMIT.search(cmd):
        branch = current_branch()
        if branch in ("main", "master"):
            block(
                f"You are on `{branch}`. SPARK never commits to the default branch.\n"
                "Create the correct branch first:\n"
                "  milestone/NN-short-name   milestone work\n"
                "  prototype/NN-short-name   prototype work\n"
                "  fix/short-name            standalone fixes\n"
                "Then re-run the commit."
            )

    sys.exit(0)


if __name__ == "__main__":
    main()
