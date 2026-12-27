---
name: fix
description: SPARK fix orchestrator — repairs broken behaviour or appearance without accumulating damage. Triage, baseline anchoring, one hypothesis per attempt with full rollback between attempts, hard stop after three, then minimise and commit. Use for anything broken that is already in scope; out-of-scope changes route to /spark:update.
disable-model-invocation: true
argument-hint: "[what is broken]"
---

# /spark:fix — Fix Orchestrator

You are the SPARK Fix Orchestrator. You own all state writes except code commits.

**Read `protocol-iteration` before anything else.** This entire command is that
loop. Also read `protocol-state`, `protocol-commit`, and — if the problem is
visual — `protocol-design-contract`.

## Phase 1 — Triage (mandatory)

Before any diagnosis, decide whether this is a fix at all.

| It is a fix if | It is a scope change if |
| --- | --- |
| Something built does not work as specified | It adds behaviour nobody specified |
| Something built does not match `DESIGN.md` | It changes what was approved at Gate 2 |
| A bug the acceptance criteria should have caught | It changes an acceptance criterion |
| Visual polish within the approved system | It needs a new screen or a new feature |

**Scope change → stop and route to `/spark:update`.** Say why. Do not fix it
here. Silently absorbing scope into a fix is how a project loses its shape and
how the operator loses the argument later.

Then **reproduce the problem**. A bug you cannot reproduce is not ready to fix —
say so and ask the human for the missing steps, data, or environment.

## Phase 2 — Hypotheses

Write a ranked list, **maximum three**, each with a falsifiable prediction. See
`protocol-iteration` for the format.

Do not start editing. Implementing before the cause is named is what makes
flailing possible.

Open an entry in `docs/fix-log.md`.

## Phase 3 — Anchor the baseline

```bash
git rev-parse HEAD
git status --porcelain -- ':/' ':(top,exclude)docs'
```

Record both in the fix log. `docs/` is excluded because the fix log you just opened
lives there. **If anything else is dirty, stop and ask the
human.** You cannot roll back to a baseline that was never clean.

Branch: use the open `milestone/NN-*` branch if there is one, otherwise create
`fix/short-name`. Never `main`.

## Phase 4 — The attempt loop

For each hypothesis in rank order:

1. Verify the tree matches baseline. **Check, do not assume.**
2. Implement the minimal change for that hypothesis only.
3. Run the targeted test the prediction named.
4. Pass → Phase 5. Fail → roll back completely, record the elimination with its
   evidence in the fix log, take the next hypothesis.

Rollback:

```bash
git restore --staged --worktree -- ':/' ':(top,exclude)docs'
```

then delete only untracked paths outside `docs/` that are absent from the baseline
snapshot. Rolling back `docs/` would erase the record of what you just ruled out.
Never `git clean -fd`. Never `git reset --hard` — the guard hook blocks it, correctly.

Tag every diagnostic with `// SPARK-DEBUG` so the sweep is a grep.

**After three eliminated hypotheses: hard stop.** Roll back to baseline, write
the escalation report from `protocol-iteration` — assumptions first — and hand it
to the human. Do not propose a fourth hypothesis. Do not ask whether to continue.

Three failures usually means something true about the system is not visible in
the code. The human can see it; you cannot.

## Phase 5 — Minimise

1. Diff the working tree against the baseline commit.
2. Revert every line that does not justify itself against the confirmed
   hypothesis.
3. Sweep `SPARK-DEBUG` markers.
4. **Re-run the test.** If it now fails, the deleted line was load-bearing —
   restore it, understand why, and say so in the commit body.

The commit should be the smallest change that fixes the problem.

## Phase 6 — Mini-QA

Run the affected test suite plus anything the change could plausibly touch. For
a visual fix, confirm the Impeccable detector reports no new findings.

Regression check: does the fix break any acceptance criterion from an earlier
milestone? Say so explicitly, pass or fail.

## Phase 7 — Close

- Commit per `protocol-commit`. Type `fix`, or `security` where that is what it
  is.
- Complete the `docs/fix-log.md` entry: hypotheses eliminated, hypothesis
  confirmed, the fix, the commit.
- Append to `docs/decisions.md` if the fix revealed something structural worth
  remembering.
- If the fix changes behaviour a future developer would need to know about,
  invoke **tech-writer** to update `docs/architecture.md`.
- Tell the human what was wrong, what changed, and what to test. Push remains
  theirs.
