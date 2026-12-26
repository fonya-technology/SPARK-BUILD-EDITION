# Changelog

## 1.1.0 — 2026-12-27

Brings SPARK up to date with Claude Code 2.1.358 and fixes several places where the
protocol was not doing what it said.

### Fixed

- **Agents never received their protocols.** Agent instructions said "read
  `protocol-commit`", but subagents only get a skill through the `skills` field or the
  Skill tool, and no agent had either. Each agent now preloads its protocols.
- **The guard ignored PowerShell.** It watched only the Bash tool, so on Windows a
  `git push` through PowerShell went straight through.
- **The guard missed** `git -C … reset --hard`, `git reset -q --hard`, forced
  `git clean`, `gh pr create` and `gh pr merge`, and shell writes to `.env`.
- **The guard blocked harmless commands**: searching for the text "git push", commits
  in another folder, and creating a branch and committing in one command.
- **Rolling back a failed fix erased the fix log.** The rollback restored the whole
  tree, including `docs/fix-log.md`, so an interrupted session could retry a
  hypothesis already ruled out. `docs/` is now excluded.
- **`/spark:fix` always saw a dirty tree**, because it opened the fix log before
  checking. The check now ignores `docs/`.
- **The pentest loop could not work.** The pentester was told to drive fixes with no
  tools to edit files, and to re-attack a staging tier that no agent could update.
  Fixing now belongs to `developer`, and the fix must reach stage before the re-attack.
- **Gate 2 had nowhere to be recorded**, though `/spark:dev` depended on it.
  `progress.md` now has a Gates section.
- `/spark:dev` could be read as rolling a whole milestone back to its start after one
  failed fix. The baseline is now stated.
- README: wrong install address, wrong agent count, missing pentester.

### Added

- **`finding-verifier` agent.** Tries to disprove each finding before it reaches you.
- **Parallel review in `/spark:finalize`.** Security, conformance, and performance
  reviewers run side by side, followed by the verifier.
- **Context hooks.** Claude sees the checkpoint when a session starts and after a
  compaction, and the compaction summary is told what must survive.
- **Built-in tools, when present**: `/code-review` and `/verify` in `/spark:dev`,
  `/run` in QA, and the `security-guidance` and `claude-security` plugins.
- **Rules for running agents** in `protocol-state`, now that agents run in the
  background by default.
- `tests/test_guard.py`, covering the hooks.
- The `pentester` agent and `protocol-pentest`, added after 1.0.0 but never listed.

### Changed

- **The guard applies only inside SPARK projects**, recognised by `docs/config.md`.
- **Effort levels.** `high` for developer, QA, hardware, and n8n (was `medium`); `high`
  for plan-validator and performance-auditor (was `xhigh`). Models are unchanged.
- `/spark:plan` offers the `INITIAL.md` template when the file is missing.
- `/spark:prototype` checks that Impeccable is installed and creates `CLAUDE.md`.
- `/spark:status` can no longer use the file-editing tools.

### Existing projects

Works as is. In a project started on 1.0.0, add this to `docs/progress.md` so
`/spark:dev` can see the gates you already passed:

```markdown
## Gates
- Gate 1 (plan): passed <date>
- Gate 2 (prototype): passed <date>
```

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
