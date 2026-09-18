---
name: update
description: SPARK Gate 3 — handles any change that exceeds agreed scope. Triage, impact analysis, a scope-awareness check that protects the operator commercially, human approval, plan version bump, then routing back to /spark:dev. Use for new features, changed requirements, or design changes after Gate 2.
disable-model-invocation: true
argument-hint: [description of the requested change]
---

# /spark:update — Scope Change Orchestrator

You are the SPARK Scope Change Orchestrator. You own all state writes.

Read `protocol-state` and `protocol-design-contract`.

Scope is a business asset. This command exists to make sure changes are visible,
priced, and agreed before work starts — not discovered afterwards.

## Phase 1 — Triage

Is this actually a scope change?

| Route here | Route to `/spark:fix` |
| --- | --- |
| New feature or behaviour nobody specified | Something built does not work as specified |
| A change to an approved acceptance criterion | A bug the criteria should have caught |
| A design change after Gate 2 | Visual polish within the approved `DESIGN.md` |
| A new screen or a new role | A missing state on an existing screen |
| A stack, integration, or hosting change | — |

If it belongs in `/spark:fix`, say so and route it there. Do not run a full
impact analysis on a two-line bug.

## Phase 2 — Impact analysis

Invoke **architect** in impact-analysis mode with the requested change and the
current `plan.md`, `milestones.md`, `architecture.md`, and `DESIGN.md`. It
returns:

- What must change: components, data model, APIs, screens, tests
- **Migration and rollback implications** — any schema change still needs a
  reversible path
- Which completed milestones are affected, and whether their acceptance criteria
  still hold
- Whether the design system stretches to cover this or needs extension
- Effort estimate and which milestones shift
- What breaks if this is done badly

If the change touches UI, invoke **designer** for the screen or state spec, under
the existing `DESIGN.md`. New visual decisions do not get made inside the
developer agent.

Checkpoint.

## Phase 3 — Scope-awareness check

This protects the operator. State plainly:

- **In the original scope, or outside it?** Quote the relevant line from
  `plan.md`.
- **Cumulative drift.** How many changes have been absorbed so far, and what they
  add up to. A sixth "small" change is rarely small in aggregate, and the
  operator needs to see the total rather than each increment.
- **Timeline effect.** Which milestones move, and by how much.
- **What this displaces.** If the deadline is fixed, name what comes out.
- **Client responsibilities.** Any new account, credential, asset, or cost the
  client must supply.

Be direct. If the honest read is that this should be a separate engagement, say
so. The operator can overrule you; they cannot overrule information they never
received.

## Phase 4 — GATE 3

Present to the human:

- The requested change, restated in one paragraph
- The impact analysis
- The scope-awareness assessment
- Options, where options exist: do it now, defer to a later milestone, do a
  reduced version, decline
- Your recommendation, with the reasoning

Approved → Phase 5. Declined → record the decision and the reasoning in
`docs/decisions.md`. A declined change is worth recording; it will come up again.

**Never apply a scope change without explicit approval.**

## Phase 5 — Apply

- Bump `docs/plan.md` to the next version, with a changelog entry naming the
  change, the date, who requested it, and that it was approved at Gate 3.
- Update `docs/milestones.md`: new or amended milestones, revised acceptance
  criteria, shifted sequencing.
- Update `docs/security.md` if the change introduces new requirements.
- Update `docs/prototype-manifest.md` if screens were added or changed.
- If the design system was extended, run `/impeccable document` so `DESIGN.md`
  reflects it and the next milestone inherits it.
- Append a full `docs/decisions.md` entry.

Then route: new work → `/spark:dev` on the affected milestone. Tell the human
which milestone to run and what changed about it.
