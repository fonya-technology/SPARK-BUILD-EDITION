#!/usr/bin/env python3
"""SPARK guard - PreToolUse hook body.

Reads the hook payload on stdin. Exit 0 allows the tool call; exit 2 blocks it
and returns stderr to Claude as the reason.

Scope: the rules apply only inside a SPARK project, meaning a repository whose
docs/config.md carries the SPARK marker. Every other repository on the machine
is left alone.

Commands are split into words the way a shell would, so the guard acts on what
a command *does*. `grep "git push" docs/` is a search, not a push.

This is a guardrail against an agent's honest mistakes, not a security boundary.
A command built to hide what it does can get past it. Protect `main` on the
remote as well.
"""

import json
import os
import re
import subprocess
import sys

ENV_ALLOWED = {".env.example", ".env.template", ".env.sample", ".env.defaults"}
DEFAULT_BRANCHES = {"main", "master"}
SHELLS = {"bash", "sh", "zsh", "dash", "pwsh", "powershell", "cmd"}
WRAPPERS = {"sudo", "command", "env", "time", "nohup", "exec", "builtin", "xargs"}
SEPARATORS = {";", "&", "&&", "|", "||", "\n", "(", ")", "{", "}"}
KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!"}

# Git global options that take their value as the next word.
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}

PS_WRITERS = {"set-content", "add-content", "out-file", "new-item", "clear-content", "sc", "ac", "ni"}
COPIERS = {"cp", "mv", "install", "ln", "copy", "move", "copy-item", "move-item", "cpi", "mi"}


class Blocked(Exception):
    pass


# ------------------------------------------------------------------- messages

MSG_PUSH = (
    "`git push` is reserved for the human operator. Agents commit locally only.\n"
    "Finish the commit, write the exact push command into docs/pr-draft.md,\n"
    "and hand it to the human. Do not attempt another route to the remote."
)
MSG_PR = (
    "Opening and merging pull requests is reserved for the human operator.\n"
    "Write the title and body into docs/pr-draft.md and hand it over."
)
MSG_DESTRUCTIVE = (
    "Destructive git operations (hard reset, forced clean, history rewrite) are\n"
    "not permitted. To undo a failed attempt, use the rollback in\n"
    "protocol-iteration. If history genuinely needs repair, describe the problem\n"
    "and your recommended fix to the human and let them run it."
)
MSG_ENV = (
    "Writing to {} is not permitted.\n"
    "Real environment files hold secrets and are never agent-written.\n"
    "Write .env.example instead, with a placeholder and an explanatory\n"
    "comment for each variable, then tell the human which values to fill in."
)
MSG_BRANCH = (
    "You are on `{}`. SPARK never commits to the default branch.\n"
    "Create the correct branch first:\n"
    "  milestone/NN-short-name   milestone work\n"
    "  prototype/NN-short-name   prototype work\n"
    "  fix/short-name            standalone fixes\n"
    "  chore/short-name          finalisation, handover, and state files\n"
    "Then re-run the commit."
)


# -------------------------------------------------------------- project scope

def native(path: str) -> str:
    """Turn a Git Bash path (/c/Users/x) into one Windows Python can open."""
    m = re.match(r"^/([a-zA-Z])(/.*)?$", path)
    if os.name == "nt" and m:
        return f"{m.group(1)}:{m.group(2) or '/'}"
    return os.path.expanduser(path)


def is_spark(path: str) -> bool:
    """True if path sits inside a repository that SPARK manages."""
    path = os.path.abspath(path or ".")
    while True:
        try:
            with open(os.path.join(path, "docs", "config.md"), encoding="utf-8", errors="replace") as f:
                head = f.read(4096)
            if "# SPARK Config" in head or "spark_edition:" in head:
                return True
        except OSError:
            pass
        parent = os.path.dirname(path)
        # .git marks the repository root: never look at an enclosing project.
        if parent == path or os.path.exists(os.path.join(path, ".git")):
            return False
        path = parent


def current_branch(cwd: str) -> str:
    """Current branch name, or "" if it cannot be determined.

    symbolic-ref reports the branch correctly on a repository with no commits
    yet, which is the state the prototype scaffold starts from.
    """
    try:
        out = subprocess.run(
            ["git", "symbolic-ref", "--short", "-q", "HEAD"],
            capture_output=True, text=True, timeout=5, cwd=cwd,
        )
        return out.stdout.strip()
    except Exception:
        return ""


# --------------------------------------------------------------- shell parsing

def strip_heredocs(cmd: str):
    """Remove heredoc bodies, which are data. Returns (command, bodies)."""
    marker = re.compile(r"(?<!<)<<(-?)\s*(['\"]?)([A-Za-z_]\w*)\2")
    bodies, out, lines, i = [], [], cmd.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        out.append(marker.sub(" ", line))
        i += 1
        for m in marker.finditer(line):
            body = []
            while i < len(lines):
                probe = lines[i].lstrip("\t") if m.group(1) else lines[i]
                i += 1
                if probe.rstrip("\r") == m.group(3):
                    break
                body.append(lines[i - 1])
            bodies.append("\n".join(body))
    return "\n".join(out), bodies


def tokenize(cmd: str, ps: bool):
    """Split into (kind, text) where kind is "word", "op" or "sub".

    "sub" is the inside of $(...) or backticks, which is itself a command.
    """
    escape = "`" if ps else "\\"
    tokens, word, started, i, n = [], [], False, 0, len(cmd)

    def flush():
        nonlocal started
        if started:
            tokens.append(("word", "".join(word)))
        word.clear()
        started = False

    def matching_paren(start: int) -> int:
        depth, j, quote = 1, start, ""
        while j < n:
            c = cmd[j]
            if quote:
                quote = "" if c == quote else quote
            elif c in "'\"":
                quote = c
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return j
            j += 1
        return n

    if ps:  # here-strings are data
        cmd = re.sub(r"@(['\"])\r?\n.*?\n\1@", "''", cmd, flags=re.S)
        n = len(cmd)

    while i < n:
        c = cmd[i]
        if c == escape and i + 1 < n:
            if cmd[i + 1] not in "\r\n":
                word.append(cmd[i + 1])
                started = True
            i += 2
        elif c == "'":
            end = cmd.find("'", i + 1)
            end = n if end < 0 else end
            word.append(cmd[i + 1:end])
            started, i = True, end + 1
        elif c == '"':
            started, i = True, i + 1
            while i < n and cmd[i] != '"':
                if cmd[i] == escape and i + 1 < n:
                    # Bash keeps the backslash unless it escapes something.
                    if not ps and cmd[i + 1] not in '"\\$`\n':
                        word.append(cmd[i])
                    word.append(cmd[i + 1])
                    i += 2
                elif cmd.startswith("$(", i):
                    end = matching_paren(i + 2)
                    tokens.append(("sub", cmd[i + 2:end]))
                    i = end + 1
                elif cmd[i] == "`" and not ps:
                    end = cmd.find("`", i + 1)
                    end = n if end < 0 else end
                    tokens.append(("sub", cmd[i + 1:end]))
                    i = end + 1
                else:
                    word.append(cmd[i])
                    i += 1
            i += 1
        elif cmd.startswith("$(", i):
            end = matching_paren(i + 2)
            tokens.append(("sub", cmd[i + 2:end]))
            word.append("$()")
            started, i = True, end + 1
        elif c == "`" and not ps:
            end = cmd.find("`", i + 1)
            end = n if end < 0 else end
            tokens.append(("sub", cmd[i + 1:end]))
            word.append("$()")
            started, i = True, end + 1
        elif c == "#" and not started:
            end = cmd.find("\n", i)
            i = n if end < 0 else end
        elif c == ">":
            # A digit or & glued to the front (2>, &>) belongs to the redirect.
            if "".join(word).isdigit():
                word.clear()
                started = False
            flush()
            i += 1
            while i < n and cmd[i] in ">|":
                i += 1
            if i < n and cmd[i] == "&":  # 2>&1 duplicates a stream, not a file
                i += 1
                while i < n and (cmd[i].isdigit() or cmd[i] == "-"):
                    i += 1
            else:
                tokens.append(("op", ">"))
        elif c in ";&|\n(){}":
            if c in "{}" and started:
                word.append(c)
                i += 1
                continue
            flush()
            if cmd.startswith("&>", i):
                i += 1
                continue
            two = cmd[i:i + 2]
            op = two if two in ("&&", "||") else c
            tokens.append(("op", op))
            i += len(op)
        elif c.isspace():
            flush()
            i += 1
        else:
            word.append(c)
            started = True
            i += 1
    flush()
    return tokens


def split_commands(cmd: str, ps: bool):
    """Yield (words, redirect_targets) per simple command, and ("sub", text)."""
    words, targets, expect_target = [], [], False
    for kind, text in tokenize(cmd, ps):
        if kind == "sub":
            yield "sub", text
        elif kind == "op" and text == ">":
            expect_target = True
        elif kind == "op" and text in SEPARATORS:
            if words or targets:
                yield words, targets
            words, targets, expect_target = [], [], False
        elif expect_target:
            targets.append(text)
            expect_target = False
        else:
            words.append(text)
    if words or targets:
        yield words, targets


# ----------------------------------------------------------------------- rules

def env_name(path: str) -> str:
    """The file name if path is a real environment file, else ""."""
    name = path.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
    low = name.lower()
    if low in ENV_ALLOWED:
        return ""
    return name if low in (".env", ".envrc") or low.startswith(".env.") else ""


def program(word: str) -> str:
    name = word.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return name[:-4] if name.endswith(".exe") else name


class Session:
    """Follows directory and branch changes across one chained command."""

    def __init__(self, cwd: str):
        self.cwd = cwd
        self.branches = {}  # directory -> branch chosen earlier in the chain

    def resolve(self, path: str) -> str:
        return os.path.normpath(os.path.join(self.cwd, native(path)))

    def check_env(self, path: str) -> None:
        name = env_name(path)
        if name and is_spark(os.path.dirname(self.resolve(path))):
            raise Blocked(MSG_ENV.format(name))

    def run(self, cmd: str, ps: bool, depth: int = 0) -> None:
        if depth > 5:
            return
        bodies = []
        if not ps:
            cmd, bodies = strip_heredocs(cmd)
        for words, targets in split_commands(cmd, ps):
            if words == "sub":
                self.run(targets, ps, depth + 1)
                continue
            for target in targets:
                self.check_env(target)
            self.simple(list(words), ps, depth, bodies)

    def simple(self, words, ps, depth, bodies) -> None:
        # Peel assignments, keywords and wrappers off the front.
        while words:
            head = program(words[0])
            if words[0] in KEYWORDS or re.match(r"^[A-Za-z_]\w*\+?=", words[0]):
                words.pop(0)
            elif head in WRAPPERS:
                words.pop(0)
                while words and words[0].startswith("-"):
                    words.pop(0)
            else:
                break
        if not words:
            return
        head, args = program(words[0]), words[1:]

        if head in ("cd", "pushd", "set-location", "sl", "chdir"):
            dest = [a for a in args if not a.startswith("-")]
            if dest:
                self.cwd = self.resolve(dest[0])
        elif head in SHELLS:
            self.nested_shell(head, args, depth, bodies)
        elif head in ("eval", "iex", "invoke-expression"):
            self.run(" ".join(a for a in args if a.lower() != "-command"), ps, depth + 1)
        elif head == "git":
            self.git(args)
        elif head == "gh":
            plain = [a.lower() for a in args if not a.startswith("-")]
            if plain[:2] in (["pr", "create"], ["pr", "merge"], ["pr", "new"], ["repo", "sync"]):
                if is_spark(self.cwd):
                    raise Blocked(MSG_PR)
        elif head == "tee" or head in PS_WRITERS or head == "tee-object":
            for arg in args:
                self.check_env(arg)
        elif head in COPIERS:
            files = [a for a in args if not a.startswith("-")]
            if len(files) > 1:
                self.check_env(files[-1])
        elif head == "sed" and any(re.match(r"^(-[a-zA-Z]*i|--in-place)", a) for a in args):
            for arg in args:
                self.check_env(arg)

    def nested_shell(self, head, args, depth, bodies) -> None:
        inner_ps = head in ("pwsh", "powershell")
        for i, arg in enumerate(args):
            low = arg.lower()
            if (
                (inner_ps and len(low) > 1 and "-command".startswith(low))
                or (head == "cmd" and low in ("/c", "/k"))
                or (not inner_ps and head != "cmd" and re.match(r"^-[a-z]*c$", arg))
            ):
                # `sh -c` takes one word; PowerShell and cmd take the rest.
                rest = args[i + 1:]
                text = " ".join(rest) if inner_ps or head == "cmd" else "".join(rest[:1])
                self.run(text, inner_ps, depth + 1)
                return
        if not args:
            for body in bodies:  # bash <<EOF ... EOF
                self.run(body, inner_ps, depth + 1)

    def git(self, args) -> None:
        cwd, i = self.cwd, 0
        while i < len(args) and args[i].startswith("-"):
            if args[i] in GIT_VALUE_OPTS:
                if args[i] in ("-C", "--work-tree") and i + 1 < len(args):
                    cwd = os.path.normpath(os.path.join(cwd, native(args[i + 1])))
                i += 1
            i += 1
        if i >= len(args) or not is_spark(cwd):
            return
        sub, rest = args[i], args[i + 1:]
        plain = [a for a in rest if not a.startswith("-")]

        if sub in ("push", "send-pack") or (sub == "subtree" and plain[:1] == ["push"]):
            raise Blocked(MSG_PUSH)

        if sub in ("filter-branch", "filter-repo") or (sub == "reset" and "--hard" in rest):
            raise Blocked(MSG_DESTRUCTIVE)
        if sub == "clean":
            flags = "".join(a[1:] for a in rest if re.match(r"^-[a-zA-Z]+$", a))
            forced = "f" in flags or "--force" in rest
            if forced and "n" not in flags and "--dry-run" not in rest:
                raise Blocked(MSG_DESTRUCTIVE)

        if sub in ("checkout", "switch"):
            made = [rest[j + 1] for j, a in enumerate(rest[:-1])
                    if a in ("-b", "-B", "-c", "-C", "--create", "--orphan")]
            if made:
                self.branches[cwd] = made[0]
            elif len(plain) == 1 and "--" not in rest:
                known = sub == "switch" or plain[0] in DEFAULT_BRANCHES or "/" in plain[0]
                if known and not os.path.exists(os.path.join(cwd, plain[0])):
                    self.branches[cwd] = plain[0]

        makes_commit = sub in ("commit", "cherry-pick", "revert", "am") or (
            sub == "merge" and not {"--abort", "--ff-only", "--quit"} & set(rest)
        )
        if makes_commit and "--dry-run" not in rest and "--abort" not in rest:
            branch = self.branches.get(cwd) or current_branch(cwd)
            if branch in DEFAULT_BRANCHES:
                raise Blocked(MSG_BRANCH.format(branch))


# ----------------------------------------------------------------- entry point

def check(payload: dict) -> None:
    tool = payload.get("tool_name", "")
    ti = payload.get("tool_input") or {}
    session = Session(native(payload.get("cwd") or os.getcwd()))
    if tool in ("Write", "Edit", "NotebookEdit"):
        session.check_env(ti.get("file_path") or ti.get("notebook_path") or "")
    elif tool in ("Bash", "PowerShell", "Monitor"):
        session.run(ti.get("command") or "", ps=tool == "PowerShell")


def main() -> None:
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except Exception:
        sys.exit(0)  # unreadable payload: never brick every tool call
    try:
        check(payload)
    except Blocked as reason:
        sys.stderr.write(f"SPARK guard blocked this action.\n\n{reason}\n")
        sys.exit(2)
    except Exception as err:
        sys.stderr.write(f"spark-guard: internal error, this call was not checked: {err}\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
