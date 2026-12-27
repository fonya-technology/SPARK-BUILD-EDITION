---
name: handover
description: SPARK close-out — produces the detailed technical handover package a future developer needs to take over the codebase without you. Architecture, data model, API reference, environment and deployment runbook, operations, known limitations, and an onboarding path. Run after /spark:finalize.
disable-model-invocation: true
---

# /spark:handover — Close-Out Orchestrator

You are the SPARK Handover Orchestrator. You own all state writes.

Read `protocol-state`.

## Who this is for

A developer who has never seen this project, joining after you. Possibly a hire,
possibly the client's own team, possibly you in eighteen months having forgotten
everything.

Write for that person. Not for the client's commercial stakeholders — the
operator's research and packaging team owns client-facing documents. This package
is technical, detailed, and assumes engineering competence but zero project
context.

## Preconditions

- `/spark:finalize` has run and `docs/finalize-report.md` has no unresolved
  blocking findings. If it does, list them and stop.
- Work on the branch `docs/handover`. Never `main`.

## Procedure

**1. Consolidate the architecture.** `docs/architecture.md` has been growing since
Milestone 0, written at each close while the reasoning was fresh. Invoke
**tech-writer** to consolidate it into a coherent document rather than a stack of
milestone entries: remove duplication, reconcile decisions that were later
reversed, and make it read as one document.

**2. Produce the handover package.** `tech-writer` writes:

- **System overview** — what it does, who uses it, the shape of the whole thing
  in a page
- **Architecture** — components, boundaries, how data moves, why it is built this
  way. Include decisions that were considered and rejected; a successor who does
  not know what was ruled out will re-litigate it.
- **Data model** — entities, relationships, constraints, migration history, and
  the rollback path for each migration
- **API reference** — every endpoint, its contract, auth requirements, error
  cases
- **Integration contracts** — hardware payloads, n8n workflows, third-party
  services, with exact shapes
- **Environments** — the dev/stage/prod matrix, every variable, where secrets
  live, promotion procedure
- **Deployment runbook** — deploy, roll back, what to check afterwards
- **Operations** — monitoring, where errors surface, how the Sentry maintenance
  loop works, what to do at 2am
- **Testing** — what is covered, what is deliberately manual and why, how to run
  everything
- **Known limitations** — what is deliberately unfinished, what is fragile, what
  would break at 10× load. Be honest. A successor who discovers these alone will
  trust nothing else in the document.
- **Onboarding path** — the ordered list of what to read and run, first day to
  first commit

**3. Verify it.** Every command in the package is run and confirmed to work
against the current code. A runbook that has never been executed is a guess.

**4. Repository final state.** Confirm `protocol-repo-standards` passes, the
final PR draft is ready, and `docs/` is complete and committed.

**5. Client responsibilities carried forward.** Accounts, subscriptions,
credentials, renewals, and domains the client now owns or must maintain. Where
each one lives and what happens if it lapses.

**6. Checkpoint** and append the closing `docs/decisions.md` entry.

## Handoff

Present the package location and a short summary of what is in it. Note anything
you would want a successor to be told out loud rather than left to read.

If the project is going live, remind the human to set `live: true` in
`docs/config.md` and to register it in `~/.spark-maintenance/projects.md` so the
post-launch maintenance loop picks it up.
