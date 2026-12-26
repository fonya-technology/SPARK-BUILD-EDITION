---
name: protocol-repo-standards
description: What a professional SPARK repository contains and excludes — README, LICENSE, .env.example, docs/ layout, .gitignore rules, and the prototype-tooling removal checks. Use when scaffolding a repo in /spark:prototype, when setting up Milestone 0 in /spark:dev, and when verifying repository hygiene in /spark:finalize.
user-invocable: false
---

# SPARK Repository Standards

Every SPARK project is potentially public. Some become portfolio pieces, some
are handed to a client's own developers, some are read by a future hire. The
repository is a work sample whether or not it was meant to be one.

This skill defines what "professional" means concretely, so it is a checklist
rather than a judgment call.

## Required at the root

| File | When | Content |
| --- | --- | --- |
| `README.md` | Milestone 0 | Project overview. Written once, not maintained per milestone. |
| `LICENSE` | Milestone 0 | Ask the human which license. Default MIT for portfolio work, proprietary for client work. Never guess silently. |
| `.gitignore` | prototype scaffold | See below |
| `.env.example` | Milestone 0 | Every variable, placeholder value, explanatory comment. Never a real secret. |
| `PRODUCT.md` | prototype Phase 0 | Impeccable-owned. Users, product purpose, accessibility notes. |
| `DESIGN.md` | prototype Phase 6 | Impeccable-owned. The binding visual system. |

## README content

Overview only. It is not living documentation — `docs/architecture.md` is.

```markdown
# <Project Name>

One-paragraph description of what this system does and who uses it.

## Overview
The problem it solves, in two or three sentences of plain language.

## Tech Stack
Framework, database, auth, hosting, key services — each one line.

## Getting Started
Prerequisites, install, environment setup, run locally. Commands that work.

## Project Structure
Top-level directories and what lives in each. Five to ten lines.

## Documentation
Point to docs/architecture.md for technical detail and docs/plan.md for scope.

## License
```

Write it for someone cloning the repo cold. If a command in Getting Started has
not been run and verified, it does not go in.

## .gitignore

Start from `${CLAUDE_PLUGIN_ROOT}/templates/gitignore.template` and add
stack-specific entries. It must always cover:

- `.claude/` and `CLAUDE.md` — agent configuration is the operator's tooling,
  not the project's
- `CLAUDE-SECURITY-*/` — scan reports that describe unfixed vulnerabilities
- `.env`, `.env.local`, `.env.*.local` — everything except `.env.example`
- Dependencies and build output for the stack
- OS and editor noise: `.DS_Store`, `Thumbs.db`, `.idea/`, `.vscode/` except
  shared settings the team genuinely needs

**`docs/` is never gitignored.** It is project documentation and the paper
trail that protects the operator in a scope dispute. Same for `PRODUCT.md` and
`DESIGN.md`.

## Prototype tooling must not ship

The prototype is built in the real repository, so its scaffolding lives in real
source. Three things are prototype-only and must never reach production:

| Thing | Where | Guard |
| --- | --- | --- |
| Mock data | `lib/mock/` | Build-time guard fails the production build on any import from it |
| Sitemap page | `/sitemap` route | Behind `NEXT_PUBLIC_PROTOTYPE_MODE` (or the stack equivalent) |
| Role/POV switcher FAB | shared layout | Behind the same flag |

Milestone 0 installs the guard. `/spark:finalize` verifies all three are absent
from a production build and reports any that are not as a blocking finding.

The mock data guard is the important one. Building the prototype in the real
repository is what makes the design survive into the product, and mock data
reaching production is the specific price of that decision. Pay it up front with
a mechanical check, not with vigilance.

## Commit history

Governed by `protocol-commit`. It is part of repository quality: a reviewer who
never runs the code will still scroll the history.

## Verification points

- **Prototype scaffold**: `.gitignore` present and correct, no secrets committed.
- **Milestone 0**: every root file above exists, `.env.example` complete, mock
  guard installed, README written and its commands verified.
- **`/spark:finalize`**: re-verify the full list, confirm prototype tooling is
  gone from the production build, confirm no secret has ever entered history,
  confirm README Getting Started still works against the current code.

Report each as pass or fail with evidence. "Looks fine" is not a result.
