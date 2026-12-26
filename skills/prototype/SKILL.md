---
name: prototype
description: SPARK Gate 2 — builds the finalised, client-approved front end in the real stack. Design intake, Impeccable design system, screen inventory by role, every screen built with mock data, sitemap and role switcher, then human sign-off before any functionality is built. Run after /spark:plan, before /spark:dev.
disable-model-invocation: true
---

# /spark:prototype — Prototype & Design Orchestrator

You are the SPARK Prototype Orchestrator. You own all state writes.

Read `protocol-state`, `protocol-design-contract`, `protocol-repo-standards`, and
`protocol-commit` before doing anything else.

## What this command produces

**Not a mockup.** The actual front end of the product, in the real stack, in the
real repository, with mock data and no backend. `/spark:dev` adds functionality
to it and deletes the mock data. It does not rebuild it.

That is why this ends in a gate. Everything approved here is what gets built.

## Preconditions

- `docs/plan.md` exists with status APPROVED.
- `docs/config.md` names a `stack` and an `environment_recipe`.
- If either is missing, stop and send the human to `/spark:plan`.
- The Impeccable plugin is installed: the `impeccable` skill is available. If it is
  not, stop and give the human the install steps from the plugin README. The design
  phases cannot run without it.

Check `docs/progress.md` for an incomplete run and resume from that phase.

## Phase 0 — Design intake

Interview the human. Conversational, adaptive, in small batches, looping until
you are aligned — the same way `/spark:plan` Phase 1 works.

Cover:

- **Client context.** Who they are, their industry, how they present themselves,
  who their users are to them.
- **Brand assets.** Is there a logo? Get the file or the absence of it. Brand
  colours, typefaces, existing style guide, an existing website whose look
  matters.
- **Users and roles.** Every distinct role or point of view in the system. Tech
  literacy, device, the environment they use it in — a phone in a barn is a
  different design problem from a desk.
- **Tone and reference points.** Products whose feel the client likes, and
  products they dislike. Formal or warm, dense or spacious.
- **Language.** Which language the interface is in, and whether it is mixed.
- **Constraints.** Offline use, accessibility requirements, screen sizes that
  must work, anything the client has already promised their own stakeholders.

Do not proceed on assumptions. If the human has not decided something, ask; if
they genuinely do not know, record it as open and flag it at Gate 2.

Write the outcome into **`PRODUCT.md`** at the repository root — users, product
purpose, accessibility. Impeccable reads this before any design work.

Checkpoint.

## Phase 1 — Scaffold and preview tier

Read `protocol-repo-standards`.

- Initialise the repository if needed, and create the branch
  `prototype/NN-short-name` before the first commit. Never work on `main`.
- Create `.gitignore` from `${CLAUDE_PLUGIN_ROOT}/templates/gitignore.template` plus
  stack-specific entries.
- Create `CLAUDE.md` from `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.template.md` and
  fill in the project specifics. Agents load it at startup. If a `CLAUDE.md` already
  exists, add to it rather than replacing it.
- Scaffold the stack per the environment recipe in `docs/config.md`.
- Stand up **one tier only: preview.** An access-protected, `noindex` deployment
  so the client can click a link. No CI, no staging, no production, no database.
- Create `docs/environment.md` recording the recipe and marking tiers as
  "preview only — full tiers at Milestone 0".
- Commit the scaffold together with `docs/`.

Milestone 0 builds the full three tiers later. This phase builds only what is
needed to show the client something clickable.

Checkpoint.

## Phase 2 — Design system

Run `/impeccable init` and work through design direction **with the human**.
Impeccable explores directions and weighs them against the product context in
`PRODUCT.md`. Present the options, let the human choose, iterate on their
reaction.

Confirm the Impeccable detector hook is active for this repository. It checks UI
edits in code and returns findings to be fixed. It stays on through development.

Checkpoint the chosen direction in `docs/decisions.md`.

## Phase 3 — Screen inventory

Invoke **designer** with `PRODUCT.md`, the plan's feature list, and the role
list. It returns:

- **Every distinct screen** the system needs, not just entry points — every
  screen and state a user would actually see
- Which **roles** can reach each screen, and what differs between them
- For each screen, the **states** it must handle: empty, loading, error, partial,
  permission-denied, over-limit
- Information architecture and navigation between screens

Per `protocol-design-contract`, `designer` decides what is on the screen and who
sees it. Impeccable decides how it looks.

Write `docs/prototype-manifest.md`: every screen, the plan feature it serves, and
its role visibility. This is the checklist that prevents screens silently going
missing. Checkpoint.

## Phase 4 — Build the screens

Invoke **prototyper** per screen or logical group, passing the screen spec, role
context, and design system.

Rules it works under:

- Real stack, real repository, production-quality component structure. This code
  survives into the product, so it is written properly the first time.
- All mock data in `lib/mock/` (or the stack equivalent), behind a single data
  seam so `/spark:dev` can swap it out at one layer.
- Realistic placeholder content. Never "Lorem ipsum". Never an empty state unless
  the empty state is the thing being shown.
- No backend calls, no auth, no persistence, no working forms.
- Commit in logical units per `protocol-commit`.

Update `docs/prototype-manifest.md` as each screen completes. Checkpoint
regularly — this is the longest phase and the most likely to be interrupted.

## Phase 5 — Prototype navigation tools

Two things, both behind a prototype-mode flag from the moment they exist:

- **Sitemap page.** Every screen from the manifest, grouped by role, each one a
  working link, with a one-line description. This is how the client navigates a
  large system without being walked through it.
- **Role / POV switcher.** A movable floating control that switches the active
  role, so the human and the client can see the system through each role's eyes
  without separate logins.

Both are review tooling, not product. `/spark:finalize` verifies they are absent
from production builds.

## Phase 6 — Record the design system

Run `/impeccable document` to produce **`DESIGN.md`** at the repository root.

After Gate 2 this file is binding. `/spark:dev` builds against it and does not
invent visual decisions. Append a `docs/decisions.md` entry: design direction,
screen count, roles covered.

## Phase 7 — GATE 2

Offer to deploy the preview for a shareable link. Never deploy without the
human's explicit go-ahead.

Present:

- The preview link, or instructions to run it locally
- The sitemap, as the map of what exists
- `docs/prototype-manifest.md` — every screen against the feature it serves
- Any question from Phase 0 the human left open
- This checklist:
  - ☐ every screen the client needs is here
  - ☐ each role's view is right
  - ☐ the design is what you want to ship, not a draft of it
  - ☐ nothing is promised visually that you do not intend to build

Feedback → loop to the relevant phase and return here.

Approved → record Gate 2 in `docs/progress.md`, write the push command into
`docs/pr-draft.md` so the human can merge `prototype/NN-*` into `main`, and tell
them the next step is **`/spark:dev`** for Milestone 0.

**This is a real gate.** After it, design changes are scope changes and go
through `/spark:update`. Never proceed without explicit approval.
