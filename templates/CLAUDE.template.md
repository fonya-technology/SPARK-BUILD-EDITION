# <Project Name>

Built with SPARK Build Edition. This file is gitignored — it is operator tooling,
not project source.

## Where state lives

`docs/` holds the plan, milestones, decisions, progress, security findings,
architecture, and reports. Read `docs/progress.md` first in any session to see
where things stand. `/spark:status` does this read-only.

## Design authority

`DESIGN.md` and `PRODUCT.md` at the repository root are binding. They were
approved by the operator at Gate 2. Do not make visual decisions outside them;
route design changes through `/spark:update`.

## Ground rules

- Never `git push`, and never open or merge a pull request. The operator does.
- Never commit to `main`.
- Never write a real `.env`.
- Tag temporary diagnostics with `SPARK-DEBUG`.
- When something breaks, follow the iteration protocol: one hypothesis at a time,
  full rollback between attempts (but never of `docs/`), hard stop at three.

## Project specifics

<!-- Stack, conventions, domain vocabulary, anything project-specific that an
     agent should know before touching this codebase. -->
