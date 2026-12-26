#!/usr/bin/env python3
"""Tests for the SPARK hooks. Standard library only.

    python tests/test_guard.py

Each case hands a fake payload to the real hook script and reads its exit code.
The commands themselves are never run.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "hooks", "scripts")
CONFIG = "# SPARK Config\n\nspark_edition: Build Edition v1.1\n"


def make_repo(base, name, branch, spark):
    path = os.path.join(base, name)
    os.makedirs(os.path.join(path, "docs"))
    subprocess.run(["git", "init", "-q", "-b", branch, path], check=True)
    if spark:
        with open(os.path.join(path, "docs", "config.md"), "w") as f:
            f.write(CONFIG)
    return path


def find_bash():
    """Git Bash on Windows: plain `bash` there can be the WSL launcher."""
    if os.name == "nt":
        git = shutil.which("git")
        folder = os.path.dirname(git) if git else ""
        for _ in range(4):
            candidate = os.path.join(folder, "bin", "bash.exe")
            if os.path.exists(candidate):
                return candidate
            folder = os.path.dirname(folder)
    return shutil.which("bash")


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.main = make_repo(cls.tmp, "main", "main", True)
        cls.work = make_repo(cls.tmp, "work", "milestone/01-auth", True)
        cls.other = make_repo(cls.tmp, "other", "main", False)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def blocked(self, tool, value, cwd=None):
        key = "command" if tool in ("Bash", "PowerShell") else "file_path"
        payload = {"tool_name": tool, "tool_input": {key: value}, "cwd": cwd or self.work}
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "guard.py")],
                           input=json.dumps(payload), capture_output=True, text=True)
        self.assertNotIn("internal error", p.stderr, value)
        self.assertIn(p.returncode, (0, 2), p.stderr)
        return p.returncode == 2

    def deny(self, tool, *values, cwd=None):
        for v in values:
            with self.subTest(tool=tool, blocked=v):
                self.assertTrue(self.blocked(tool, v, cwd))

    def allow(self, tool, *values, cwd=None):
        for v in values:
            with self.subTest(tool=tool, allowed=v):
                self.assertFalse(self.blocked(tool, v, cwd))


class Push(Base):
    def test_blocked_in_both_shells(self):
        for tool in ("Bash", "PowerShell"):
            self.deny(tool, "git push", "git push -u origin milestone/01-auth",
                      "git push --force", "git -C . push", "git --no-pager push",
                      "git -c user.name=x push", "npm test; git push", "git.exe push",
                      "gh pr create --fill", "gh pr merge 3 --squash")

    def test_blocked_when_nested(self):
        self.deny("Bash", "npm test && git push", "(git push)", "echo $(git push)",
                  'echo "$(git push)"', "bash -c 'git push'", "FOO=1 git push",
                  "sudo git push", "if true; then git push; fi", "bash <<EOF\ngit push\nEOF",
                  "npm test\ngit push", "git \\\n  push", "powershell -Command git push")
        self.deny("PowerShell", "if ($?) { git push }", "& git push", "iex 'git push'",
                  "pwsh -c 'git push'", 'cmd /c "git push"')

    def test_mentions_are_not_pushes(self):
        self.allow("Bash", 'grep -rn "git push" docs/', "echo 'git push origin x' > docs/pr-draft.md",
                   "cat > docs/pr-draft.md <<'EOF'\ngit push -u origin x\nEOF",
                   'git commit -m "docs: explain git push"', "git log --grep push",
                   "git stash push", "git config push.default", "npm run build # then git push",
                   "gh pr view 3", "git pull", "git fetch")
        self.allow("PowerShell", 'Select-String "git push" docs\\*.md', "git stash push",
                   "@'\ngit push\n'@ | Set-Content docs\\pr-draft.md")


class Destructive(Base):
    def test_blocked(self):
        self.deny("Bash", "git reset --hard", "git reset -q --hard HEAD~1", "git -C . reset --hard",
                  "git clean -fd", "git clean -xdf", "git clean --force", "git filter-branch x",
                  "git filter-repo --path x")
        self.deny("PowerShell", "git reset --hard", "git clean -fd")

    def test_allowed(self):
        self.allow("Bash", "git reset HEAD~1", "git reset --soft HEAD~1", "git clean -nfd", "git clean -n",
                   "git restore --staged --worktree -- ':/' ':(top,exclude)docs'", "git status")


class Branches(Base):
    def test_default_branch(self):
        self.deny("Bash", "git commit -m x", "git add . && git commit -m x", "git cherry-pick abc",
                  "git merge milestone/01-auth", "git revert HEAD", cwd=self.main)
        self.deny("PowerShell", "git commit -m x", cwd=self.main)
        self.allow("Bash", "git merge --ff-only origin/main", "git merge --abort", "git log", cwd=self.main)

    def test_feature_branch(self):
        self.allow("Bash", "git commit -m x", "git merge main")

    def test_branch_created_in_the_same_command(self):
        self.allow("Bash", "git checkout -b milestone/02-x && git commit -m x",
                   "git switch -c fix/y; git add . ; git commit -m x", cwd=self.main)

    def test_switching_back_to_main(self):
        self.deny("Bash", "git checkout main && git commit -m x", "git switch main && git merge fix/y")

    def test_follows_directory(self):
        self.allow("Bash", f'cd "{self.work}" && git commit -m x', f'git -C "{self.work}" commit -m x', cwd=self.main)
        self.deny("Bash", f'cd "{self.main}" && git commit -m x', f'git -C "{self.main}" commit -m x')


class Env(Base):
    def test_file_tools(self):
        for tool in ("Write", "Edit"):
            self.deny(tool, os.path.join(self.work, ".env"), os.path.join(self.work, ".env.local"),
                      os.path.join(self.work, "apps", "web", ".env.production"))
            self.allow(tool, os.path.join(self.work, ".env.example"), os.path.join(self.work, "src", "env.ts"))

    def test_shell_writes(self):
        self.deny("Bash", "echo K=1 > .env", "echo K=1 >> .env.local", "echo K=1 >.env", "cp .env.example .env",
                  "echo K=1 | tee -a .env", "sed -i s/a/b/ .env", "cat > .env <<EOF\nK=1\nEOF")
        self.deny("PowerShell", "Set-Content .env 'K=1'", "'K=1' | Out-File -FilePath .env", "'K=1' > .env",
                  "Copy-Item .env.example .env", "Set-Content -Path apps\\web\\.env -Value x")

    def test_reads_and_examples(self):
        self.allow("Bash", "echo K= > .env.example", "test -f .env", "grep -c . .env 2>/dev/null",
                   "npm run build > build.log 2>&1", "cp .env.example docs/env.txt", "git check-ignore .env")


class Scope(Base):
    def test_other_repositories_are_left_alone(self):
        self.allow("Bash", "git push", "git commit -m x", "echo K=1 > .env", "git reset --hard", "gh pr create", cwd=self.other)
        self.allow("PowerShell", "git push", cwd=self.other)
        self.allow("Write", os.path.join(self.other, ".env"), cwd=self.other)

    def test_reaching_into_a_spark_project(self):
        self.deny("Bash", f'cd "{self.work}" && git push', f'git -C "{self.work}" push', cwd=self.other)
        self.deny("Write", os.path.join(self.work, ".env"), cwd=self.other)

    def test_subfolder(self):
        sub = os.path.join(self.work, "apps", "api")
        os.makedirs(sub, exist_ok=True)
        self.deny("Bash", "git push", cwd=sub)


class Robust(Base):
    def test_odd_input_does_not_crash(self):
        self.allow("Bash", "", "echo 'unclosed git", 'echo "unclosed $(git', "<<EOF", "git", "git -C", "gh", "cd")
        self.allow("PowerShell", "", "echo `", "git `")

    def test_wrapper_and_context(self):
        bash = find_bash()
        if not bash:
            self.skipTest("bash not found")

        def run(script, *args, cwd, data=""):
            env = dict(os.environ, CLAUDE_PROJECT_DIR=cwd)
            env.pop("SPARK_GUARD_OFF", None)
            return subprocess.run([bash, os.path.join(SCRIPTS, script).replace("\\", "/"), *args],
                                  input=data, capture_output=True, text=True, cwd=cwd, env=env)

        push = json.dumps({"tool_name": "PowerShell", "tool_input": {"command": "git push"}, "cwd": self.work})
        p = run("guard.sh", cwd=self.work, data=push)
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertIn("reserved for the human", p.stderr)
        self.assertEqual(run("guard.sh", cwd=self.work, data="{}").returncode, 0)

        with open(os.path.join(self.work, "docs", "progress.md"), "w") as f:
            f.write("# Progress\n\ncurrent_command: /spark:dev\n\n## Checkpoint log\n- old noise\n")
        out = run("context.sh", "start", cwd=self.work).stdout
        self.assertIn("current_command: /spark:dev", out)
        self.assertNotIn("old noise", out)
        self.assertIn("baseline", run("context.sh", "precompact", cwd=self.work).stdout)
        self.assertEqual(run("context.sh", "start", cwd=self.other).stdout, "")


if __name__ == "__main__":
    unittest.main()
