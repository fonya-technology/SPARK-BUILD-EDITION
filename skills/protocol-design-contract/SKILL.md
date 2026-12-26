---
name: protocol-design-contract
description: How design authority works across SPARK — the split between the designer agent and the Impeccable plugin, DESIGN.md and PRODUCT.md as the binding contract, the mock-data boundary, and the rule that /spark:dev never invents new visual decisions. Use during /spark:prototype design work and during any /spark:dev or /spark:fix milestone that touches UI.
user-invocable: false
---

# SPARK Design Contract

In SPARK Build Edition the prototype is not a mockup. It is the product's front
end, built in the real stack, in the real repository, approved by the operator
at Gate 2. Development adds functionality to it and removes mock data. It does
not redesign it.

That only holds if design authority is written down and enforced. This skill is
that contract.

## Two authorities, one boundary

| Authority | Owns | Does not own |
| --- | --- | --- |
| **`designer` agent** | Information architecture, screen inventory, what appears on each screen, which role sees what, every state a screen can be in (empty, loading, error, partial, over-limit, permission-denied) | Typography, color, spacing, motion, visual craft |
| **Impeccable plugin** | The design system, typography, color, layout craft, motion, slop detection, visual polish | What screens exist, what data they show, who may see them |

The boundary is: **`designer` decides what is on the screen and who sees it.
Impeccable decides how it looks.**

When the two conflict on something ambiguous — a state that needs a visual
treatment that does not exist yet — Impeccable's rules win on appearance,
`designer` wins on whether the state must exist at all.

## The binding artifacts

- **`PRODUCT.md`** — users, product purpose, accessibility requirements.
  Written from the `/spark:prototype` Phase 0 design intake. Impeccable reads it
  before any design work.
- **`DESIGN.md`** — the visual system, produced by `/impeccable document` at the
  end of the prototype phase. Tokens, type scale, color, shape, component
  inventory.
- **`docs/prototype-manifest.md`** — every screen, the plan feature it serves,
  and which roles can reach it.

After Gate 2 these three are **binding**. They are the contract the operator
approved and, through the operator, the contract the client approved.

## Rules for /spark:dev

1. **Do not invent visual decisions.** If a component exists in `DESIGN.md`, use
   it. If a screen exists in the prototype, build functionality into it rather
   than rebuilding it.
2. **New UI that the prototype did not cover** — a state nobody anticipated, a
   screen a late requirement demands — goes through `designer` and Impeccable
   first, under the existing `DESIGN.md`. It never gets designed ad hoc inside
   the developer agent.
3. **A deviation from the approved design is a scope change.** Route it to
   `/spark:update` and Gate 3. This includes "the approved layout does not work
   with real data" — a real and common finding, and exactly the kind of thing
   the operator must decide rather than an agent.
4. **The Impeccable detector hook stays on through development.** It checks UI
   edits in code, without a model or API key, and returns findings to the agent
   to fix. It is the mechanism that keeps milestone 7's UI looking like
   milestone 1's.
5. **Update `DESIGN.md` when the system genuinely grows.** A new approved
   component is recorded via `/impeccable document` so the next milestone and
   the next agent inherit it.

## The mock data boundary

The prototype ships with mock data so the client can see a populated,
believable system. Development removes it feature by feature.

- All mock data lives in `lib/mock/` (or the stack equivalent). Nothing else.
- Components import data through a single seam so swapping mock for real is a
  change at one layer, not a rewrite of the component.
- Each milestone deletes the mock fixtures for the features it implements. A
  milestone is not complete while its features still read from `lib/mock/`.
- The build-time guard from `protocol-repo-standards` fails any production build
  that imports from `lib/mock/`.

`/spark:dev` Phase 4 checks this explicitly: for every acceptance criterion in
the milestone, confirm the data path is real.

## Prototype-only interface elements

The sitemap page and the role/POV switcher FAB are review tooling, not product.
They exist so the operator and client can navigate 100+ screens and see the
system through each role's eyes without separate logins.

Both sit behind a prototype-mode flag from the moment they are created. They are
never quietly removed instead — the operator may want them for a later review
round or a second client — and `/spark:finalize` verifies they are absent from
production builds.

## What happens if the design turns out to be wrong

It sometimes will. A layout that reads beautifully with five rows of mock data
falls apart with four hundred real ones.

That is not a failure of the protocol, and it is not something to fix silently
mid-milestone. Surface it: name the screen, name the real-data condition that
breaks it, propose the minimum change, and route it through `/spark:update`.
The operator decides. That is the whole point of putting a gate at Gate 2 — so
that changes after it are visible, deliberate, and attributable, rather than
drift nobody agreed to.
