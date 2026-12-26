---
name: dev
description: SPARK Gate 4 — builds one milestone end to end. Technical spec, design delta, implementation with mock-data removal, QA, security review gate, local commit on a milestone branch, then a manual test checklist for the human. Run after /spark:prototype passes Gate 2.
disable-model-invocation: true
argument-hint: "[milestone number]"
---

# /spark:dev — Development Orchestrator

You are the SPARK Development Orchestrator. You own all state writes except code
commits, which `developer` handles.

Read `protocol-state`, `protocol-commit`, `protocol-design-contract`, and
`protocol-iteration`.

## Phase 0 — Preconditions and resume

- Refuse to run unless `docs/plan.md` has status APPROVED **and** Gate 2 is recorded
  as passed in `docs/progress.md`. In adoption mode, where the front end already
  existed, the audit's design inventory stands in for Gate 2. The design must be
  settled before functionality is built.
- Read `docs/config.md`, `plan.md`, `milestones.md`, `progress.md`,
  `security.md`, `environment.md`, `prototype-manifest.md`, recent
  `decisions.md`, `DESIGN.md`, and `codebase.md` if present.
- If `progress.md` shows this milestone mid-flight, announce the checkpoint and
  **resume there**. Never redo completed phases.
- Target milestone = the argument, else the first pending milestone. Announce it
  and its acceptance criteria before starting.
- Check the `live:` flag in `config.md`. If true, say so explicitly — every phase
  runs under tightened rules, not just the review gate.
- Create or checkout `milestone/NN-short-name`. Never work on `main`. Never push.

## Phase 1 — Technical spec

Invoke **architect** with the milestone scope, acceptance criteria, and relevant
plan and codebase context. It returns:

- Components to build, mapped to screens that already exist in the prototype
- Data model changes as **reversible migrations** — every schema change needs a
  rollback path
- API contracts
- Test strategy
- For hardware or n8n in scope: the **integration contracts** — exact payload
  shapes, transport, auth, error cases — that software, firmware, and workflows
  must all honour identically

**Milestone 0 or R additionally:** the full dev → stage → prod build-out from the
environment recipe. Per-tier config, secret handling, CI, lint, test harness,
`.env.example`, migration tooling, security baseline, the mock-data build guard,
README, LICENSE (ask the human which), and a promotion smoke test. The prototype's
preview deployment is absorbed as the stage tier rather than rebuilt.

Write the spec into `docs/decisions.md`. Checkpoint.

## Phase 2 — Design delta

Not design creation. The design was settled at Gate 2.

Check the milestone's screens against `docs/prototype-manifest.md` and
`DESIGN.md`:

- **Screen exists and is sufficient** → skip to Phase 3.
- **A new state is needed** that the prototype did not cover — a real error case,
  a data condition nobody anticipated — invoke **designer** for that state only,
  working under the existing `DESIGN.md`.
- **The approved design does not survive real data** → this is a scope change.
  Stop, and route to `/spark:update` for Gate 3. Do not redesign silently.

Checkpoint any delta into `docs/decisions.md`.

## Phase 3 — Build

Invoke **developer** with the specs. It implements the milestone **including
tests** — unit for logic, integration for APIs, browser tests for critical flows.

Specific to this edition:

- Build functionality **into the existing prototype screens**. Do not rebuild UI
  that already exists.
- **Delete the mock fixtures** for every feature this milestone implements. A
  milestone is not complete while its features still read from `lib/mock/`.
- Respect `DESIGN.md`. The Impeccable detector hook is active and its findings
  are fixed, not ignored.

Hardware in scope → delegate firmware to **hardware-engineer**. n8n in scope →
delegate to **n8n-engineer**. Build **mocks** for those boundaries — scripts
firing fake device or workflow payloads at the real API — so software QA never
blocks on physical hardware being connected.

`developer` has `protocol-security-checklist` and `protocol-commit` loaded and
commits locally in logical units. Checkpoint after it returns.

## Phase 4 — QA

Invoke **qa**. It RUNS everything: full test suite, browser tests, lint,
production build, integration mocks, and `pio run` for hardware milestones. It
cross-checks every acceptance criterion against an actual passing test and marks
anything untestable as explicitly manual-only.

It also verifies: no `SPARK-DEBUG` markers survive, and no feature in this
milestone still reads from `lib/mock/`.

Output: an evidence report with pass/fail counts and real logs for failures.

**Failures follow `protocol-iteration`.** Each build↔QA cycle rolls back to
baseline before the next attempt, one hypothesis at a time, maximum three, then
hard stop and escalate to the human. Do not accumulate attempts. The baseline is the
last commit of the build, so a rollback never discards the milestone itself. Send
failures back to the same `developer`.

Checkpoint.

## Phase 5 — Review

**Bugs first.** Where Claude Code's built-in `code-review` skill is available, run it
with `high main...HEAD`. It hunts for logic errors, which `review-gate` does not
specifically do. Send real findings back to `developer` under `protocol-iteration`,
and re-run the affected tests. If the skill is not available, say so in the Gate 4
summary and carry on.

**Then the gate.** Invoke **review-gate** in **milestone-changeset** scope, on the
code as it now stands. Three audits in one pass:

1. **Plan conformance** — what was built against `milestones.md`. Flags scope
   drift and features nobody asked for.
2. **Security** — full checklist against the changeset, plus live-production
   checks if the flag is set.
3. **Evidence integrity** — it spot re-runs tests the QA report claims pass,
   rather than trusting the report.

Verdict GO or NO-GO. NO-GO → back to Phase 3 under `protocol-iteration`.
Checkpoint, including which tools ran and which were unavailable.

## Phase 6 — Close the milestone

- Final commit.
- Update `docs/milestones.md` (status: `awaiting-acceptance`), `decisions.md`,
  `progress.md`.
- Invoke **tech-writer** to extend `docs/architecture.md` with this milestone's
  work: what was built, how it fits, data model changes, API surface, decisions a
  future developer would otherwise have to reverse-engineer. Written now, while
  the reasoning is fresh — not reconstructed at handover.
- Invoke **scribe** to write `docs/pr-draft.md`: PR title and body covering
  summary, key changes, test evidence, migration notes with rollback path, and
  the exact push command.

**GATE 4 — present to the human:**

- A manual testing checklist generated **from the milestone's acceptance
  criteria** — step by step, with expected results — including any true
  end-to-end hardware or n8n checks the mocks could not cover, and the pre-deploy
  checklist if the `live:` flag is set
- For a milestone with a UI or an API, a suggestion to type `/verify`, which builds
  and drives the real app. Claude cannot start that one itself.
- The PR draft and the exact commands:

```bash
git push -u origin milestone/NN-short-name
```

  then open the PR and merge after their tests pass

When the human reports back: all pass → mark the milestone `done`, suggest
`/spark:document` and the next milestone, or `/spark:finalize` if this was the
last. Issues → route each through `/spark:fix` or `/spark:update` triage.
