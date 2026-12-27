---
name: protocol-iteration
description: How SPARK debugs without accumulating damage — baseline anchoring, one hypothesis per attempt, mandatory rollback between failed attempts, debug instrumentation sweeps, and a hard stop after three failed hypotheses. Use in /spark:fix, in the build-QA cycle of /spark:dev, and whenever /spark:update routes to a fix. Read this before making any change intended to repair broken behaviour.
user-invocable: false
---

# SPARK Iteration Protocol

The failure this exists to prevent: attempt 6 starts from the wreckage of
attempts 1 through 5.

Each failed attempt leaves edits behind. The next attempt diagnoses a codebase
that no longer matches the bug report, and by the fourth you are debugging damage
you caused at the second. A twenty-line fix becomes a hundred-line diff. Worse,
when something finally passes, nobody knows which of the six changes fixed it —
so the commit carries five unexplained modifications into the product.

## The principle

**Every attempt is a transaction against a fixed baseline. It commits or it rolls
back. It never leaves a partial.**

Attempt 3 must see exactly what attempt 1 saw, plus nothing.

## Phase 1 — Triage produces hypotheses, not a fix

Reproduce the problem first. A bug you cannot reproduce is not ready to fix; say
so and ask the operator for the missing reproduction steps.

Then write a **ranked list of candidate causes**, maximum three, each with a
falsifiable prediction:

```markdown
H1. The month boundary is computed in local time, not UTC.
    Prediction: the bug disappears if the device timezone is set to UTC.
H2. The calendar grid is keyed by index rather than date.
    Prediction: the bug also appears in March, which has the same length.
H3. The API returns an inclusive end date and the client treats it as exclusive.
    Prediction: the payload's last entry is one day beyond the request range.
```

Do not start editing. The single most expensive mistake in debugging is
implementing before the cause is named, because it makes flailing possible.

## Phase 2 — Anchor the baseline

```bash
git rev-parse HEAD                 # record this
git status --porcelain -- ':/' ':(top,exclude)docs'   # record this
```

`docs/` is left out on purpose. The fix log lives there, and you are writing to it
throughout this loop.

If the working tree is dirty, **stop and ask the operator**. You cannot roll back
to a baseline that was never clean, and silently absorbing their uncommitted work
into your fix is a serious error.

Record both in `docs/fix-log.md` under this fix's entry.

## Phase 3 — The attempt loop

For each hypothesis, in rank order:

1. **Verify the tree matches baseline.** Check, do not assume. This single step
   is what prevents the entire failure mode.
2. **Implement the minimal change for that hypothesis only.** Not that
   hypothesis plus an improvement you noticed. Not a refactor on the way past.
3. **Run the targeted test** that the prediction named.
4. **Pass** → go to Phase 4. **Fail** → roll back completely, record the
   hypothesis as eliminated with its evidence, take the next one.

If a fix genuinely requires two changes together, that is its own hypothesis —
"H2 and H3 combined" — tested from baseline like any other. Combinations are
deliberate, never accumulated by accident.

### Rolling back

```bash
git restore --staged --worktree -- ':/' ':(top,exclude)docs'
```

**Never roll back `docs/`.** A plain `git restore .` would also erase the entry
recording which hypothesis just failed, and the next session would try it again.

Then delete untracked files outside `docs/` that are absent from the baseline
`git status` snapshot, one path at a time.

Delete only those paths. A blind `git clean -fd` would remove untracked files
that existed before this fix began — local notes, scratch data, the operator's
own work in progress.

`git reset --hard` is not available and should not be attempted. The SPARK guard
hook blocks it, correctly: it is unrecoverable, and a debugging loop is exactly
where an unrecoverable command does the most damage.

Do not rely on Claude Code's `/rewind` here either. It does not track changes made
by shell commands or by most agents. Git is the rollback.

## Phase 4 — Minimise before committing

A passing test is not the end of the attempt.

1. Diff the working tree against the baseline commit.
2. Every changed line must justify itself against the hypothesis. Anything that
   does not, revert.
3. Sweep all debug instrumentation (see below).
4. **Re-run the test.** Minimisation sometimes removes something load-bearing,
   and you need to discover that now rather than after the commit.
5. If it now fails, the deleted line was part of the fix. Restore it, understand
   why it mattered, and say so in the commit body.

The commit that reaches the operator should be the smallest change that fixes
the problem, and every line in it should be explainable.

## Debug instrumentation

Any temporary log, probe, or diagnostic gets a marker on the same line:

```js
console.log("payload range", range);  // SPARK-DEBUG
```

```python
print(f"branch={branch}")  # SPARK-DEBUG
```

The sweep is then a grep rather than a memory exercise:

```bash
grep -rn "SPARK-DEBUG" --exclude-dir=node_modules .
```

QA and the review gate both fail the changeset if any survive. Untagged debug
output is the most common form of debris that passes review, precisely because
each individual line looks harmless.

## The fix log

`docs/fix-log.md`, append-only. One entry per fix:

```markdown
## 2026-09-18 — Attendance calendar shows wrong month boundary

baseline: a3f91c2
tree at start: clean

- H1 local-time month boundary — ELIMINATED. Forced TZ=UTC, bug persisted.
- H2 grid keyed by index — ELIMINATED. Reproduced in March, same length, no bug.
- H3 inclusive/exclusive end date — CONFIRMED. Payload's last entry was
  2026-09-31, one day past the requested range.

fix: clamp the range client-side in lib/attendance/range.ts (6 lines)
commit: fix(attendance): treat API end date as inclusive
```

This matters more in SPARK than in most systems because sessions die and resume.
Without the log, a fresh session re-tries H1 on day two with no memory that day
one already eliminated it. With it, resumption costs nothing.

## The cap: three hypotheses, hard stop

After three eliminated hypotheses, **stop**. Do not propose a fourth. Do not ask
whether to continue. Roll back to baseline and escalate.

Three failed hypotheses rarely means the bug is hard. It almost always means
something true about the system is not visible in the code — a device on old
firmware, client data with an undocumented shape, a business rule that exists
only in the operator's head, or a wrong assumption inside the bug report itself.
None of that is discoverable by further iteration, because the missing
information is not in the repository. The operator has it. Get it from them.

### The escalation report

Lead with assumptions. That is the section the operator can act on.

```markdown
## Escalation — <problem>, 3 hypotheses eliminated

### What I assumed without verifying
1. The tablets in the field run the same app version as staging.
2. `shift_end` is always populated when `shift_start` is.
3. The reported "wrong total" means the number is too high.
Any of these being false would change the diagnosis.

### What I observed
<reproduction steps, actual vs expected, relevant log lines>

### Hypotheses eliminated
<each one, its prediction, and the evidence that ruled it out>

### Best remaining theory
<what I would test next, and what I would need in order to test it>

### State
Rolled back to <baseline sha>. Working tree clean. No changes committed.
```

The last line is the one that makes escalation safe. The operator inherits the
original problem, not the problem plus three attempts' worth of debris.

## Where this applies

| Location | Iteration |
| --- | --- |
| `/spark:fix` | The whole command is this loop |
| `/spark:dev` Phase 3–4 | Each build↔QA cycle rolls back before the next |
| `/spark:update` | When impact analysis routes to a fix |
| `/spark:finalize` | Each pentest finding gets its own loop, then a re-attack |
| Sentry maintenance | Same loop, on the fix branch, before the PR opens |

In all of them the cap is three and the stop is hard.

In `/spark:dev` the baseline is **the last commit of the milestone build**, not the
commit the milestone started from. Rolling back discards the failed fix, never the
milestone.
