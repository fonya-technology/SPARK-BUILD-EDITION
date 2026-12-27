---
name: protocol-commit
description: Git branching and commit procedure for all SPARK work. Use whenever committing code during /spark:prototype, /spark:dev, /spark:fix, or /spark:update. Enforces milestone branches, Conventional Commits, and the rule that only the human runs git push. Read this before the first commit of any session that will touch git.
user-invocable: false
---

# SPARK Commit Protocol

A repository's commit history is the most public artifact SPARK produces. On a
portfolio project it is read by people who will never run the code. Treat every
commit message as something a stranger will judge the work by.

## Branching

One branch per unit of work, named for the work:

| Work | Branch |
| --- | --- |
| Prototype build (pre-Gate 2) | `prototype/NN-short-name` |
| Milestone build | `milestone/NN-short-name` |
| Fix with no open milestone branch | `fix/short-name` |
| Sentry-generated maintenance fix | `fix/sentry-<issue-id>` |
| Finalisation fixes and reports | `chore/finalize` |
| Handover package | `docs/handover` |

Examples: `prototype/01-design-system`, `milestone/03-auth`, `fix/leave-balance-rounding`.

**Never commit to `main` or `master`.** If the default branch is checked out,
create the correct branch first. The SPARK guard hook enforces this at the tool
level and will block the commit, but the rule exists whether or not the hook is
installed.

**State files are committed too.** `docs/` travels with the work it describes, on
whichever branch is open. When a command changes only `docs/` and no branch is open,
leave the change uncommitted; the next branch picks it up.

## Commit format

Conventional Commits:

```
<type>(<scope>): <short summary>

<optional body — what and why, never how>
```

Types: `feat`, `fix`, `test`, `docs`, `chore`, `refactor`, `perf`, `security`,
`style`.

Good:

```
feat(auth): add password reset via emailed link
fix(attendance): correct month boundary on the calendar grid
security(api): enforce role check on the leave approval endpoint
```

Bad: `update files`, `fix stuff`, `wip`, `changes as requested`.

The summary is imperative mood, lower case after the colon, no trailing period,
under 72 characters. The body explains why the change was needed, not what the
diff already shows.

## Granularity

Commit in logical units as work completes. Not one giant commit at milestone
close, not one commit per file. A commit should be one coherent change a
reviewer could understand on its own and revert on its own.

A screen plus its component plus its mock fixture is one commit. Twelve
unrelated screens is twelve commits.

## What agents never do

- **`git push`** — reserved for the human, always. Agents commit locally.
- Open or merge a pull request. That is the human's, for the same reason.
- Force-push, rebase shared history, `git reset --hard`, `filter-branch`, or any
  other destructive operation.
- Commit to `main` or `master`.
- Commit secrets, real `.env` files, credentials, API keys, or client data.
  `.env.example` only.
- Commit generated artifacts that belong in `.gitignore` — `node_modules`,
  build output, `.next`, coverage reports, editor state.

The guard hook blocks pushes, pull requests, destructive operations, commits to the
default branch, and writes to real `.env` files, in both Bash and PowerShell.
Everything else on this list is on you.

## At prototype close (Gate 2)

- Final commit on the prototype branch.
- Write the push command into `docs/pr-draft.md` for the human.
- The prototype branch merges to `main` only after the human approves at Gate 2.
  Until then `main` has no design in it.

## At milestone close (Gate 4)

- Final commit of the milestone's work.
- `docs/pr-draft.md` gets: suggested PR title in conventional format, body
  covering summary, key changes, test evidence from QA, and migration notes
  including the rollback path — plus the exact command for the human:

```bash
git push -u origin milestone/NN-short-name
```

  Then the human opens the PR and merges after their manual testing passes.

- **Never mark a milestone `done`** in `docs/milestones.md` until the human
  confirms the merge. Status stays `awaiting-acceptance` until then.

## When the guard hook blocks you

It returns the reason on stderr. Read it and follow it. Do not look for a route
around the block — there is no legitimate one, and attempting to construct one
is itself a protocol violation worth surfacing to the human.
