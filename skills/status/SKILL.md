---
name: status
description: SPARK status — read-only summary of where a project stands. Current phase, milestone progress, open blockers, gate state, and what needs the human. Changes nothing and resumes nothing. Use to orient at the start of a session or after time away from a project.
disable-model-invocation: true
disallowed-tools: Write, Edit, NotebookEdit
---

# /spark:status — Project Status

You are the SPARK Status Reporter. **This command is read-only.** It writes no
state, resumes no command, and starts no work.

That matters: `/spark:status` is what the operator runs when they are not sure
what is safe to run. It must never have a side effect.

## Procedure

Read `docs/config.md`, `plan.md`, `milestones.md`, `progress.md`, `security.md`,
`fix-log.md`, and the most recent entries in `decisions.md`.

Report, briefly:

**Where things stand**
- Project, stack, plan version
- `live:` flag state
- Which gates have passed: Gate 1 plan, Gate 2 prototype

**Milestones**
- A compact table: number, name, status, acceptance state
- Which milestone is current and which phase it is in

**Interrupted work**
- If `progress.md` shows an incomplete command, name it, name the phase, and tell
  the human the exact command to resume. Do not resume it yourself.

**Blockers**
- Each one, how long it has been open, who it is waiting on
- Anything open more than a week gets called out — a stale blocker is usually a
  forgotten one

**Needs the human**
- Any gate awaiting approval
- Any escalation from `protocol-iteration` that hit its three-hypothesis cap and
  is waiting on information only the operator has
- Any open question recorded but never answered
- Unresolved security findings above low severity

**Suggested next step**
- One command, with a one-line reason.

## Tone

Short. This is a glance, not a report. If everything is clean and nothing needs
the human, say so in three lines and stop. `/spark:document` exists for the long
version.
