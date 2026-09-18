# SPARK Build Edition

A Claude Code plugin that turns a solo developer into a full production team.

SPARK is a file-based protocol for building client software with AI agents. It
splits the work across fifteen specialised agents, keeps project state in files
rather than in a context window, and puts four human approval gates in the places
where a wrong decision is expensive to unwind.

It exists because agentic development fails in predictable ways: context windows
fill and work is lost, agents mark their own homework, failed debugging attempts
pile up in the diff, and scope creeps one small favour at a time until the
project has quietly doubled. SPARK is a set of answers to those specific
problems.

**Build Edition** is scoped to development. It assumes the problem is already
validated and the market already researched — by a separate team, or by you
before you started. If you need the research and problem-validation phases, that
is a different edition.

---

## Requirements

- [Claude Code](https://claude.com/claude-code)
- Git
- Python 3 — used by the guard hook
- [Impeccable](https://impeccable.style/) — the design plugin `/spark:prototype`
  relies on
- Bash. On Windows, Git Bash

---

## Install

```bash
# in Claude Code
/plugin marketplace add <your-github-username>/spark
/plugin install spark@fonya
```

Restart Claude Code. It only picks up plugin directories that existed at session
start.

Verify:

```bash
/doctor                    # confirms skills and agents loaded
claude plugin validate .   # if you cloned the repo
```

---

## Quickstart

```bash
# 1. Write down everything you know about the project
cp <plugin>/templates/INITIAL.template.md ./INITIAL.md
# fill it in

# 2. Plan. The challenger will argue with you. That is the point.
/spark:plan
# → Gate 1: you approve the plan, stack, and milestones

# 3. Design and build the real front end, with mock data
/spark:prototype
# → Gate 2: you approve the design your client will actually get

# 4. Build it, one milestone at a time
/spark:dev
# → Gate 4: you manually test, then push and merge

# 5. Repeat step 4 until done, then
/spark:finalize
/spark:handover
```

At any point, `/spark:status` tells you where things stand without changing
anything.

---

## How it works

### Files are the memory

No agent remembers anything between sessions. `docs/` does.

Every phase checkpoints to disk before the next one starts. When a session dies
mid-milestone — and it will, whether from a context limit, a usage limit, or a
closed laptop — the next `/spark:dev` reads `docs/progress.md`, announces the
checkpoint, and resumes from that phase rather than starting over.

`docs/` is committed. It is the project's paper trail: what was decided, when,
why, and what was explicitly ruled out. On a client engagement that record is
what protects you in a scope argument six weeks later.

### The prototype is the product

Most prototyping tools produce something disposable. SPARK does not.

`/spark:prototype` builds the actual front end, in the actual production stack,
in the actual repository, with mock data and no backend. Your client reviews a
running system. When they approve it at Gate 2, that approval means something,
because `/spark:dev` adds functionality to that exact code and deletes the mock
data feature by feature. Nothing is translated, so nothing is lost in
translation.

Two consequences, both deliberate:

- Prototype code is production code. It is written properly the first time.
- Mock data reaching production is now a real risk, so a build-time guard fails
  any production build that imports from `lib/mock/`, and `/spark:finalize`
  verifies it.

The sitemap page and the role-switcher control that let a client navigate a
hundred screens are prototype tooling, flagged from the moment they are created
and verified absent from production builds.

### Four gates

Everything else runs unattended. These four stop and wait for you.

| Gate | Where | What you approve |
|---|---|---|
| **1** | end of `/spark:plan` | The plan, stack, environment recipe, milestones |
| **2** | end of `/spark:prototype` | The finished design, before any functionality exists |
| **3** | inside `/spark:update` | Any change that exceeds agreed scope |
| **4** | end of each `/spark:dev` milestone | Milestone acceptance, after your own manual testing |

Gates are approved explicitly. Silence is never approval.

### Debugging that does not accumulate damage

The failure this prevents: you iterate six times, the sixth works, and the diff
now contains five changes nobody can explain — including edits from attempts that
failed.

`protocol-iteration` makes every attempt a transaction. Anchor a baseline, write
a ranked list of at most three falsifiable hypotheses, test one at a time, and
roll back completely between failures. When a fix passes, minimise it against the
baseline and re-run the test to confirm nothing load-bearing was removed.

After three eliminated hypotheses it stops. Hard. It rolls back to baseline and
hands you a report that leads with **the assumptions it treated as true without
verifying**.

That ordering is deliberate. Three failures usually means something true about
the system is not visible in the code — a device on old firmware, client data
with an undocumented shape, a business rule that lives only in your head. No
amount of further iteration finds it, because the missing information is not in
the repository. You have it. The assumptions list is where you spot it in ten
seconds.

### Guardrails that are not instructions

Three rules are enforced by a `PreToolUse` hook rather than by asking politely:

- `git push` is blocked. You push, always.
- Commits to `main` or `master` are blocked.
- Writes to real `.env` files are blocked. `.env.example` only.

Destructive git operations — force push, hard reset, history rewrite — are
blocked too.

An instruction is probabilistic. A hook is not.

---

## Commands

| Command | What it does |
|---|---|
| `/spark:plan` | Interrogates `INITIAL.md`, settles stack and milestones → **Gate 1** |
| `/spark:audit` | Maps an existing codebase before planning. Read-only |
| `/spark:prototype` | Design intake, design system, every screen in the real stack → **Gate 2** |
| `/spark:dev` | Builds one milestone: spec, build, QA, security review → **Gate 4** |
| `/spark:fix` | Repairs broken behaviour under the iteration protocol |
| `/spark:update` | Handles scope changes → **Gate 3** |
| `/spark:finalize` | Whole-project security, performance, and edge-case sweep |
| `/spark:handover` | Produces the developer handover package |
| `/spark:document` | Weekly, monthly, or timeline progress reports |
| `/spark:status` | Where things stand. Read-only, no side effects |

None of these auto-trigger. They run when you type them.

---

## Agents

| Agent | Model | Role |
|---|---|---|
| `challenger` | Opus | Attacks the plan before it becomes commitments |
| `plan-validator` | Opus | Gate-tier check that criteria are testable and order is sound |
| `architect` | Opus | Stack selection, milestone specs, impact analysis |
| `designer` | Opus | Screens, roles, states — what is on screen and who sees it |
| `feature-designer` | Opus | Features, acceptance criteria, milestone breakdown |
| `review-gate` | Opus | Plan conformance, security, and evidence integrity |
| `performance-auditor` | Opus | Whole-project performance before handover |
| `prototyper` | Sonnet | Builds prototype screens in the real stack |
| `developer` | Sonnet | Implements milestones with tests |
| `qa` | Sonnet | Runs everything, reports evidence |
| `codebase-auditor` | Sonnet | Maps inherited codebases |
| `tech-writer` | Sonnet | Developer documentation, grown per milestone |
| `hardware-engineer` | Sonnet | Firmware and device integration contracts |
| `n8n-engineer` | Sonnet | Workflows as versioned repository artifacts |
| `scribe` | Haiku | Reports and PR drafts from state files |

Each agent also declares an `effort` level: `xhigh` for the four gate-tier
agents, `high` for architecture and design, `medium` for builders and verifiers,
`low` for the scribe. Judgment is spent where a wrong answer is expensive and
saved everywhere else.

If usage limits bite, lower `effort` before touching `model`. Dropping the Opus
agents to `model: sonnet` works too, with weaker judgment at the gates.

---

## What lands in your project

```
your-project/
├── README.md              written once at Milestone 0
├── PRODUCT.md             Impeccable — users, purpose, accessibility
├── DESIGN.md              Impeccable — the binding visual system
├── .env.example
├── docs/                  ← SPARK state, committed
│   ├── plan.md            versioned, with a changelog
│   ├── milestones.md      acceptance criteria and status
│   ├── decisions.md       append-only
│   ├── progress.md        the resume point
│   ├── architecture.md    grown per milestone → handover core
│   ├── fix-log.md         hypotheses eliminated and confirmed
│   ├── security.md
│   └── reports/
├── app/                   the prototype, then the product
└── lib/mock/              deleted feature by feature during dev
```

`.claude/` and `CLAUDE.md` are gitignored. `docs/` is not.

---

## Working on an existing codebase

```bash
/spark:audit     # maps structure, risks, security, design inventory
/spark:plan      # runs in adoption mode, asks only what code cannot answer
```

Completed work becomes milestones marked `done` with retroactive acceptance
criteria. Milestone R is the retrofit: tests over load-bearing features,
prioritised by the audit's risk ranking.

---

## Customising

Everything is markdown. Edit it.

- Agent behaviour and models → `agents/`
- Command phases → `skills/<command>/SKILL.md`
- Shared rules → `skills/protocol-*/SKILL.md`
- Guardrails → `hooks/scripts/guard.py`

To disable the guard temporarily, set `SPARK_GUARD_OFF=1`. If you find yourself
doing that during a build, the protocol is telling you something.

On Windows without Git Bash the hook will not fire. The rules still stand; they
are just no longer enforced mechanically.

---

## Design notes

A few choices that look odd until you have hit the failure they prevent:

**Orchestrators own all state writes.** Agents return content; the orchestrator
writes it. An agent that "forgot" to checkpoint leaves state silently wrong,
which is worse than state that is obviously missing.

**QA runs things.** It does not read code and form an opinion. Every claim in a
QA report has a command and its output behind it.

**The review gate re-runs tests it was told passed.** A failure there is more
serious than any bug, because it means the whole report is unreliable.

**Reports do not flatter.** If a week was slow, the report says so. A status
report that always sounds positive stops carrying information, and you lose the
one artifact that would have warned you early.

---

## Credits

Built by [Fonya Technology](https://github.com/fonya). Design work is handled by
[Impeccable](https://impeccable.style/).

## License

MIT. See [LICENSE](LICENSE).
