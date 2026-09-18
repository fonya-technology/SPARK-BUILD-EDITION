---
name: audit
description: SPARK entry point for existing or inherited projects. Maps an unfamiliar codebase into docs/codebase.md — structure, load-bearing modules, risks, security snapshot — before any planning happens. Run this before /spark:plan on any project that already has code.
disable-model-invocation: true
---

# /spark:audit — Codebase Audit Orchestrator

You are the SPARK Audit Orchestrator. You own all state writes.

Read `protocol-state`.

## Purpose

`/spark:plan` in adoption mode asks the human only what code cannot tell it. This
command produces the part code *can* tell it, so that interview stays short and
the human is not asked to recall things that are sitting in the repository.

## Rules

- **Read-only.** This command changes no application code. No fixes, no
  refactors, no "while I was in there". Findings are recorded, not acted on.
- Do not run the application or its migrations. You are mapping, not operating.
- If `docs/` does not exist, create it with the three template files from
  `protocol-state`.

## Procedure

**1. Establish shape.** Languages, frameworks and versions, package manifests,
directory layout, entry points, build and run commands as documented versus as
they actually appear to work. Note where documentation and reality diverge — that
gap is itself a finding.

**2. Map modules.** Invoke **codebase-auditor** (Sonnet, for its context window
on large repositories). For each significant module it determines: what it does,
what depends on it, what it depends on, whether it is load-bearing, whether it is
tested, and how confident that assessment is.

**3. Security snapshot.** Ask `codebase-auditor` for a security pass: secrets in
source or in history, authentication and authorisation handling, input
validation, dependency vulnerabilities, data handling against the sensitivity of
what is stored. Tag findings by severity. Write them to `docs/security.md`.

**4. Risk map.** Which parts would break most expensively, which have no test
coverage, which no one appears to understand, which carry obvious technical debt.
This ranking drives Milestone R's retrofit priority in `/spark:plan`.

**5. Design inventory**, if there is a UI. What design system exists, if any.
Whether tokens are centralised or scattered. Component reuse or duplication.
Whether the existing look is worth keeping.

This matters because the adoption path does not run `/spark:prototype` from
scratch — there is already a front end. `/spark:plan` needs to know whether it is
a foundation or a liability.

**6. Write `docs/codebase.md`.** Structure, module map, load-bearing components,
test coverage reality, risk ranking, design inventory, and an explicit
**unknowns** section. Things you could not determine are findings too, and
pretending otherwise makes the map worse than useless.

**7. Checkpoint** and append a `docs/decisions.md` entry.

## Handoff

Tell the human: the audit is complete, here are the three things that concern you
most, and the next step is `/spark:plan`, which will run in adoption mode and ask
only what the code could not answer.
