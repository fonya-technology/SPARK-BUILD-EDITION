---
name: protocol-state
description: The docs/ state file structure that every SPARK orchestrator reads from and writes to. Use this whenever creating a new SPARK project, reading project state, checkpointing a phase, or resuming an interrupted command. This is the shared-memory backbone of SPARK Build Edition — read it before any other SPARK work.
user-invocable: false
---

# SPARK State Protocol

Files are the memory. No agent has memory across sessions; `docs/` does.

Sessions die, context windows fill, usage limits hit mid-milestone. All of that
is survivable if and only if the last completed phase is on disk.

## Who writes what

**Orchestrator skills own every state file write.** Agents run in isolated
contexts, most have no Write tool at all, and an agent that "forgot" to
checkpoint leaves state silently wrong — which is worse than state that is
obviously missing.

- **Agents** receive context, do work, and **return content**. The only agents
  that touch git history are the builders: `developer`, `prototyper`,
  `hardware-engineer`, and `n8n-engineer` (code commits).
- **Orchestrators** read state → invoke an agent → **write the result to the
  correct file** → update `progress.md` → move to the next phase.

Never assume an agent wrote a file. Verify or write it yourself.

## Running agents

Agents run in the background by default, and their reports arrive in a later turn.

- **Wait for the report.** Never start the next phase, write state, or summarise a
  result on the strength of an agent that is still running.
- **One builder at a time.** Two agents editing or building in the same working
  tree corrupt each other's work. Only read-only reviewers run side by side.
- **Give them what they need.** An agent does not see this conversation. Pass the
  milestone, the acceptance criteria, and the paths of the state files to read.
  Its own protocols load by themselves.
- **Agents cannot ask the operator anything.** When a report comes back with an
  open question, you ask it, then continue the same agent with the answer.
- **Continue, do not restart.** To follow up on an agent's own work — a fix to what
  it built, a re-attack on what it found — message that agent rather than starting
  a new one, so it keeps its context.
- **A partial report is not a result.** If an agent was cut off by a usage limit,
  checkpoint what is on disk and finish that work before moving on.

## Where state lives

`docs/` at the repository root. Not a dotfile, not hidden.

This is a deliberate choice. These are real project documents — the plan, the
decisions, the security findings, the architecture — and they are committed to
the repository as the project's paper trail. GitHub surfaces `docs/`
automatically. A client or a future developer opening the repo should find them
without being told they exist.

## File map

| File | Written by | Purpose |
| --- | --- | --- |
| `config.md` | `/spark:plan` (once) | Project settings, stack, recipe, deploy target, `live:` flag |
| `project.md` | `/spark:plan`, `/spark:audit` | Brief, client, constraints, the settled INITIAL.md content |
| `plan.md` | `/spark:plan`, `/spark:update` | The approved plan, versioned, with changelog |
| `milestones.md` | `/spark:plan`, `/spark:update`, `/spark:dev` | Milestone table, acceptance criteria, status |
| `environment.md` | `/spark:plan` (recipe), `/spark:prototype` (preview tier), `/spark:dev` M0 (full tiers) | Environment recipe and per-tier configuration |
| `prototype-manifest.md` | `/spark:prototype` | Every screen produced, mapped to the plan feature it covers, with role visibility |
| `architecture.md` | `/spark:dev` each milestone close | Technical documentation, grown incrementally, becomes the handover core |
| `decisions.md` | all orchestrators | Append-only log: what was decided, by which phase, when |
| `progress.md` | all orchestrators, every phase | Live checkpoint and blockers — the resume point |
| `security.md` | `/spark:plan`, `/spark:audit`, `/spark:dev`, `/spark:finalize` | Requirements and findings, tagged by severity |
| `fix-log.md` | `/spark:fix`, any fix loop | Hypotheses tested, eliminated, and confirmed |
| `codebase.md` | `/spark:audit` | Legacy codebase map (existing projects only) |
| `finalize-report.md` | `/spark:finalize` | Whole-project security, performance, and edge-case findings |
| `manual-test-script.md` | `/spark:finalize` | Consolidated pre-handover manual test script |
| `pr-draft.md` | `/spark:prototype`, `/spark:dev`, `/spark:fix`, `/spark:finalize` | Ready PR title and body per milestone |
| `reports/*.md` | `/spark:document` | Weekly and monthly progress reports |

Two files live at the repository root rather than in `docs/`, because the
Impeccable plugin owns them and expects them there: `PRODUCT.md` and
`DESIGN.md`. See the `protocol-design-contract` skill.

One file lives outside any repository: `~/.spark-maintenance/projects.md`, the
config list the post-launch maintenance routine reads across all client
projects. It is about you as the operator, not about any single engagement.

## Creating docs/ for a new project

`/spark:plan` or `/spark:audit` creates it. Never create it by hand.

Create only these three at initialisation. Everything else is created with real
content by the phase that owns it — never pre-create empty shells, because an
empty file reads as "this phase ran and found nothing" rather than "this phase
has not run."

**`docs/config.md`**

```markdown
# SPARK Config

project_created: <date>
spark_edition: Build Edition v1.1
stack: <filled in at Gate 1 — the human's chosen stack>
environment_recipe: <filled in at Gate 1 — matches the stack>
deploy_target: <Vercel | VPS | client infra | TBD>
live: false
# Flip `live` to true the first time real users touch this project.
# It tightens review-gate, gates prod promotion, and raises maintenance priority.

## Usage note
Agents declare their own `model` and `effort` in the plugin's agents/ directory.
The three adversarial agents (challenger, review-gate, pentester) run Opus at
`xhigh`. If usage limits bite, lower `effort` first and drop to `model: sonnet`
only if that is not enough — the protocol still works, with weaker judgment at
the gates.
```

**`docs/progress.md`**

```markdown
# Progress / Checkpoint

current_command: none
current_phase: none
last_updated: <date>

## Gates
- Gate 1 (plan): not passed
- Gate 2 (prototype): not passed

## Blockers
(none yet)

## Checkpoint log
- <date> — docs/ initialised
```

**`docs/decisions.md`**

```markdown
# Decision Log

Append-only. Never delete an entry. If a decision is reversed, add a new entry
saying so and why — the reversal is itself information.

## <date> — docs/ initialised
Initial state files created.
```

## Checkpointing rules

Every orchestrator, every phase:

- **Before a phase**: read `progress.md` to confirm you are not redoing
  completed work.
- **After a phase**: append to `decisions.md` (what happened and why), update
  `progress.md` (`current_command`, `current_phase`, `last_updated`), and write
  whatever file that phase owns.
- **At a gate**: record approval under `## Gates` with the date, in the operator's
  own words where possible. Commands that depend on a gate read it from there.
- **On failure or interruption**: still checkpoint what completed before the
  failure. A stale or wrong checkpoint is worse than no checkpoint.
- **Blockers** go in `progress.md` under `## Blockers` with the date they
  started and who they are waiting on — "client" or a named task. Remove only
  when resolved, noting the resolution date.

## Resuming after an interruption

Any orchestrator checks `progress.md` first. If `current_command` matches the
command being run and the phase is incomplete, **announce the checkpoint and
resume from that phase**. Never restart from Phase 0.

`/spark:status` is the read-only way to inspect this without resuming anything.

The plugin's hooks put the checkpoint in front of you when a session starts and
after a compaction. That is a reminder, not permission to resume: only the
operator starts a command. The files stay the source of truth.

## Versioning plan.md

Every approved change bumps the version. Keep a changelog at the top:

```markdown
## Changelog
- v1.2 — 2026-09-14 — Added SMS notifications (client request) — approved at Gate 3
- v1.1 — 2026-09-02 — Adjusted milestone 4 timeline — approved at Gate 3
- v1.0 — 2026-08-20 — Initial plan approved at Gate 1
```

## The four gates

SPARK Build Edition has exactly four human gates. Nothing else interrupts the
operator.

| Gate | Where | What is approved |
| --- | --- | --- |
| **Gate 1** | end of `/spark:plan` | The plan, the stack, the environment recipe, the milestone breakdown |
| **Gate 2** | end of `/spark:prototype` | The finalised design and complete screen inventory, before any functionality is built |
| **Gate 3** | inside `/spark:update` | Any change that exceeds agreed scope |
| **Gate 4** | end of each `/spark:dev` milestone | Milestone acceptance, via the operator's own manual testing |

`/spark:finalize` is a report, not a gate. It informs the handover decision;
the decision stays with the operator.

Never proceed past a gate without explicit approval. "The user did not object"
is not approval. Neither is an auto-approving permission mode, a `/goal`, or a
`/loop`: those decide whether tools may run, not whether the work is accepted.
