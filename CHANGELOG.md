# Changelog

## 1.0.0 — SPARK Build Edition

First release. Forked from SPARK Protocol v1.2, which covered the full arc from
market research to handover. This edition is scoped to development, for teams
where research and problem validation happen elsewhere.

### Removed

- **`researcher` and `risk-analyst` agents.** Market research, competitor
  analysis, and problem validation are handled upstream by a separate research
  team.
- **`spark-fixer` agent and the polling routine.** Replaced by Sentry's native
  Claude Agent integration, which detects production issues and opens fix
  branches. SPARK reviews those branches rather than running its own watcher.
- **`proposal.md` and the client-writing skill.** Client-facing commercial
  documents are produced upstream.
- **`user-guide-draft.md`.** Handover is now technical, aimed at a developer
  inheriting the codebase.

### Added

- **`challenger` agent.** Stress-tests the operator's `INITIAL.md` — loopholes,
  contradictions, redundancy, better approaches — and loops with the human until
  the plan is solid. This is what replaces the judgment lost with research and
  risk analysis.
- **`tech-writer` agent.** Grows `docs/architecture.md` at each milestone close
  and consolidates it into a full developer handover package. Written while the
  reasoning is fresh rather than reconstructed at the end.
- **`protocol-iteration`.** Hypothesis-driven debugging with a fixed baseline,
  mandatory rollback between failed attempts, `SPARK-DEBUG` tagging, a fix log,
  and a hard stop after three eliminated hypotheses. Prevents failed attempts
  accumulating into the changeset.
- **`protocol-design-contract`.** Defines the boundary between the `designer`
  agent and the Impeccable plugin, and makes post-Gate-2 design changes a scope
  change rather than drift.
- **`protocol-repo-standards`.** What a professional repository contains, and the
  three prototype-only things that must never ship.
- **Guard hook.** Deterministically blocks `git push`, commits to `main`,
  destructive git operations, and writes to real `.env` files.
- **Gate 2.** Prototype and design approval is now a formal gate. Four gates
  total.

### Changed

- **The prototype is built in the real stack, in the real repository.** It is the
  product's front end with mock data, not disposable static HTML. `/spark:dev`
  adds functionality and removes mock data rather than rebuilding the UI.
- **`designer` moved into `/spark:prototype`** for the full screen inventory, and
  is called during `/spark:dev` only for deltas the prototype did not cover.
- **`/spark:plan` starts from `INITIAL.md`** instead of a discovery interview.
- **`architect` absorbs stack selection**, returning 2–3 production-grade options
  with the matching environment recipe, verified by live search.
- **The environment recipe is chosen at Gate 1**, because the prototype scaffolds
  against it before Milestone 0 exists. The prototype stands up a preview tier
  only; Milestone 0 builds the full dev/stage/prod pipeline.
- **State moved from `.spark/` to `docs/`** — committed, visible, and readable as
  project documentation.
- **Packaged as a Claude Code plugin** rather than loose files in `~/.claude/`.
  Commands are skills with model invocation disabled.
