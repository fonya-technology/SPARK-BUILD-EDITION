---
name: protocol-maintenance-protocol
description: Post-launch maintenance across live client projects using Sentry's native Claude Agent integration — how issues become fix branches, how those branches get reviewed before a PR, and how the operator tracks projects across engagements. Use when handling a production issue on a launched project.
user-invocable: false
---

# SPARK Maintenance Protocol

After handover, projects keep running. Errors appear at 2am on a Sunday in a
codebase nobody has opened for three months.

SPARK does not poll for these or run its own watcher. **Sentry's native Claude
Agent integration** detects the issue, analyses it, and opens a fix branch. SPARK
takes over from there, so that an automated fix still passes through the same
review discipline as everything else.

## The loop

1. **Sentry detects** a production error. Seer finds the root cause and hands it to
   the Claude Agent, which puts a proposed fix on a branch. Leave automatic pull
   request creation off in Seer's settings, so the review below comes first.
2. **The operator reviews the branch** before anything else happens. An automated
   fix on a live client system is not merged unread.
3. **`review-gate` runs in `branch-diff` scope** against the fix branch: security
   checklist, plan conformance where relevant, and evidence integrity. `live:
   true` applies, so the tightened checks are in force.
4. **`/spark:fix` handles anything the fix branch got wrong**, under
   `protocol-iteration` — one hypothesis at a time, full rollback between
   attempts, hard stop at three.
5. **The operator pushes and merges.** Never an agent.
6. **`docs/fix-log.md` and `docs/architecture.md` are updated** if the fix
   changed behaviour a future developer needs to know about.

## Branch naming

`fix/sentry-<issue-id>` so the branch traces back to the issue that produced it.
Sentry may choose its own name. Create this branch from it before changing
anything, and keep the issue link in the commit body.

## Cross-project tracking

`~/.spark-maintenance/projects.md` lives outside any repository — it is about the
operator, not any single engagement. For each live project: name, repository
path, deploy target, client contact, the date it went live, and any standing
maintenance agreement.

A project is registered here at `/spark:handover`, at the same time `live:` is
set to `true` in its `docs/config.md`.

## Judgment

**Not every Sentry issue deserves a fix.** Some are client misuse, some are
transient infrastructure, some are noise from a third party. Triage before
building: if the error is not in the operator's code and not the operator's
responsibility, say so and tell the client rather than quietly absorbing
maintenance nobody is paying for.

**A production fix is not the moment for improvements.** Fix the error. Anything
else noticed along the way goes to the operator as a separate note.
