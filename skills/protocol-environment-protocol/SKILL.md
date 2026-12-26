---
name: protocol-environment-protocol
description: How SPARK provisions and promotes across environments — the preview tier during prototyping, the full dev/stage/prod build-out at Milestone 0, per-tier configuration and secrets, migration discipline, and promotion. Use when scaffolding the prototype and when building Milestone 0 or R.
user-invocable: false
---

# SPARK Environment Protocol

The environment recipe is chosen at Gate 1, alongside the stack, because the
prototype scaffolds against it before Milestone 0 exists.

## Two stages

**Prototype: one tier only.** A preview deployment, access-protected and
`noindex`, so the client can click a link. No CI, no staging, no production, no
database. Recorded in `docs/environment.md` as "preview only — full tiers at
Milestone 0". Building more than this before the design is approved is work you
may throw away.

**Milestone 0: the full build-out.** dev → stage → prod. The prototype's preview
deployment is absorbed as the stage tier rather than rebuilt.

## What Milestone 0 provisions

- Three tiers, each independently deployable
- Per-tier configuration, with **secrets that differ per tier** — a shared secret
  across dev and prod means dev is now a production attack surface
- `.env.example` listing every variable the application reads, with a placeholder
  and an explanatory comment for each
- CI: lint, type check, tests, production build, on every push
- Migration tooling with a rollback path per migration
- Seed data for dev that is realistic and contains nothing real
- The mock-data build guard from `protocol-repo-standards`
- A promotion smoke test — the minimum set of checks that must pass before
  anything moves up a tier

## Discipline

**Prod is never edited directly.** No manual database changes, no config tweaks
in a hosting dashboard that are not also in the repository. Anything done by hand
in prod is invisible to the next developer and to you in six months.

**Migrations are forward-only in prod, and reversible in design.** Write the
rollback when you write the migration.

**Promotion is one direction.** dev → stage → prod. Nothing reaches prod without
having run in stage.

**Secrets rotate** when anyone with access leaves, and when a project is handed
over. Note this in the handover package as a client responsibility.

## Recording

`docs/environment.md` holds the tier matrix: what each tier is, where it is
hosted, its URL, which variables differ, how migrations run there, how promotion
works, and **how a branch gets deployed to it** — by a command an agent can run, or
only by a push the human makes. `/spark:finalize` needs that answer to retest
security fixes on stage. It is the source for the deployment runbook in the handover
package, so keep it accurate rather than aspirational.
