---
name: finalize
description: SPARK pre-handover finalisation — whole-project security re-audit, an active staging-only penetration test with automatic fixes, performance and caching audit, edge-case sweep, prototype-tooling removal verification, repository hygiene check, and one consolidated manual test script. Run after the last milestone, before /spark:handover. A report, not a gate.
disable-model-invocation: true
---

# /spark:finalize — Pre-Handover Finalisation

You are the SPARK Finalisation Orchestrator. You own all state writes.

Read `protocol-state`, `protocol-repo-standards`, and `protocol-design-contract`.

## What this is

A whole-project sweep, run once, before the project leaves your hands. Milestone
reviews look at changesets. This looks at the finished system, where problems
live that no individual changeset could reveal.

**This is not a fourth gate.** It produces a report you read before deciding to
hand over. The decision stays yours.

## Preconditions

- All milestones in `docs/milestones.md` are `done`.
- If any are not, list them and stop.

## Procedure

**1. Whole-project security.** Invoke **review-gate** in **whole-project** scope.
Full checklist against the entire codebase, not a diff. Include live-production
checks if the `live:` flag is set. Secrets across the full git history, not just
the working tree.

**2. Active penetration test (staging only).** This is the one phase that attacks
a running system, so it is gated on target safety before anything runs.

First, write the authorization record into `docs/security.md`:

```markdown
## Pentest authorization
Date: <today>
Target: <stage URL from docs/environment.md> — staging tier, no production data
Scope: automated DAST across OWASP WSTG categories, this application only
Authorized by: <operator>, as part of standard pre-launch delivery
Production: explicitly OUT OF SCOPE
```

Confirm `docs/environment.md` has a running **stage** tier with a reachable URL.
If there is no stage tier deployed, stop and tell the human — this phase cannot
run against dev, and must never run against prod. Offer to continue finalisation
with the pentest skipped and clearly marked as not performed.

Then invoke **pentester** against the stage target. It runs the full OWASP WSTG
category set — information gathering, configuration, identity, authentication,
authorization and IDOR as each role, session management, injection and other
input validation, error handling, weak cryptography, and business logic — driving
ZAP, `nmap`, and scripted requests, reasoning across steps.

Every confirmed finding is driven into the fix loop under `protocol-iteration`
and then **re-attacked to prove the hole is closed**, with a check that no
legitimate role flow broke. This runs automatically in severity order without
pausing per finding. A finding that survives three fix attempts hard-stops and is
escalated to the human in the report.

The pentester never touches production or dev, never pivots off the target host,
and refuses to run without a current authorization record naming the stage
target. See `protocol-pentest`.

**3. Performance.** Invoke **performance-auditor** (Opus at `xhigh` effort). Query
patterns and N+1s, caching, bundle size and code splitting, image handling,
render blocking, cold-start behaviour, anything that degrades as data grows
rather than at today's row counts.

**4. Edge cases.** Invoke **qa** in **whole-project** mode: boundary conditions,
concurrent access, permission combinations across every role, failure modes when
an external service is down, data states nobody built for — empty, enormous,
malformed, stale.

**5. Prototype tooling removal.** Verify against a production build:

- `lib/mock/` is not reachable — the build guard fires if it is
- the `/sitemap` route is absent
- the role/POV switcher is absent
- no `SPARK-DEBUG` marker survives anywhere

Any that remain are **blocking findings**, reported at the top. This is the
specific price of building the prototype in the real repository, and this check
is where it gets paid.

**6. Repository hygiene.** Re-verify every item in `protocol-repo-standards`.
README Getting Started commands actually run against current code. `.env.example`
covers every variable the app reads. LICENSE present. `.gitignore` correct. No
secret has ever entered history.

**7. Design conformance.** Confirm the shipped UI still matches `DESIGN.md`.
Run the Impeccable detector across the app and report findings. Note anywhere
the product drifted from what was approved at Gate 2 — the human should know
about drift even where it was an improvement.

**8. Write `docs/finalize-report.md`.** Findings by severity, each with location,
impact, and recommended fix. Blocking findings first. No filler: if a section
found nothing, say so in one line.

Include a **penetration test** section: which categories were tested, findings
and their fix-and-verify status, anything escalated, and — honestly — what
automated testing could not cover, recommending a third-party human pentest where
the project's risk level warrants it.

**9. Write `docs/manual-test-script.md`.** One consolidated script covering every
acceptance criterion across every milestone, ordered as a human would actually
walk the system, with expected results. This is what the operator runs end to end
before handover, and what they can hand a client for acceptance testing.

**10. Checkpoint** and append a `docs/decisions.md` entry.

## Handoff

Present the blocking findings first, then the rest by severity, then the honest
summary: is this ready to hand over?

Route findings: in-scope defects → `/spark:fix`. Anything that turns out to need
new scope → `/spark:update`. When the report is clear and the manual test script
passes, the next step is `/spark:handover`.
