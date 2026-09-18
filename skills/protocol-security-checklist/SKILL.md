---
name: protocol-security-checklist
description: The security checklist SPARK applies while writing code and at every review gate — authorisation, input handling, secrets, dependencies, data protection, and the extra checks that apply once a project is live. Use while implementing a milestone and when auditing any changeset or whole project.
user-invocable: false
---

# SPARK Security Checklist

Security is applied while writing, not bolted on at review. The review gate
exists to catch what was missed, not to be the first time anyone looked.

## Every changeset

**Authorisation, not just authentication.** Knowing who someone is does not mean
they may do this. Check permission on every protected path, server-side, on every
request. Client-side role checks are presentation, never protection. The most
common real-world breach in role-based systems is an endpoint that verifies the
session and forgets to verify the role.

**Input handling.** Validate on the server regardless of client validation.
Parameterised queries, always — no string-built SQL. Escape output by context.
Validate file uploads by content, not by extension or declared type.

**Secrets.** None in source. None in git history. None in logs. None in client
bundles. `.env.example` carries names and placeholders only.

**Dependencies.** Check what this changeset adds. Known vulnerabilities, packages
that are unmaintained, packages whose name is suspiciously close to a popular one.

**Data protection proportionate to what is stored.** Personal data, payment data,
health data, and minors' data each raise the bar. Encrypt in transit always, at
rest where sensitivity warrants. Collect the minimum the feature needs.

**Errors leak.** Stack traces, query text, internal paths, and library versions
do not reach the user. Log the detail server-side; return something useful and
opaque.

**Sessions.** Expiry, invalidation on logout, rotation on privilege change,
secure and httpOnly cookie flags.

## Additionally when `live: true`

The project has real users and real data. The failure mode changes from
"embarrassing" to "irreversible".

- **Migrations run against real data.** Test on a copy first. Every migration has
  a verified rollback path, not a promised one.
- **No destructive operation without a reversal.** Dropping a column is not
  reversible because you wrote a down-migration; the data is gone. Deprecate,
  then remove in a later release.
- **Rate limiting** on anything expensive or abusable.
- **Backups exist and have been restored at least once.** An untested backup is a
  belief, not a backup.
- **Deploys are reversible** and the rollback procedure has actually been run.

## Reporting

Findings tagged **CRITICAL**, **HIGH**, **MEDIUM**, **LOW**, each with location,
concrete impact, and the specific fix.

Be exact about impact. "Missing authorisation check" is vague; "any authenticated
user can approve any leave request by calling PATCH /api/leave/:id directly" is a
finding the operator can act on and prioritise.

CRITICAL or HIGH findings block a milestone. Do not soften them because the
milestone is otherwise complete.
