---
name: protocol-n8n-protocol
description: Rules for projects with n8n automation — workflows as versioned repository artifacts, credential handling, idempotency and failure behaviour, mocks for QA, and documenting workflows for handover. Use in any milestone with n8n in scope.
user-invocable: false
---

# SPARK n8n Protocol

An n8n workflow is application logic. It is treated like application logic, not
like a setting someone configured once in a browser.

## Workflows are repository artifacts

Export the workflow JSON into the repository and commit it.

A workflow that exists only inside a running n8n instance is undocumented,
unreviewable, and gone the moment that instance is rebuilt or the account lapses.
On a client project that is a handover failure waiting to happen.

## Credentials never enter the export

Reference credentials by name. Document what each one needs in `.env.example` and
in the handover package, including who owns the account and what happens if it
expires.

Scrub exports before committing. An n8n export can carry more than expected.

## Idempotency is assumed broken until proven

**Assume every webhook fires twice**, because eventually one will — a retry, a
duplicate click, a network timeout that succeeded anyway. Every workflow that
writes data needs a deduplication key or an idempotent operation.

This is the single most common production defect in automation-backed systems.

## Failure behaviour is part of the spec

For each workflow, define: what happens on a failed node, an unreachable service,
a malformed payload, a rate limit, and a partial completion. Silent failure is
the worst outcome — a workflow that stops without telling anyone looks identical
to one that had nothing to do.

## Rate limits are design constraints

State the limits of every external service the workflow touches and what the
workflow does on hitting one. Design for the limit rather than discovering it
during a client's busiest week.

## Mocks unblock QA

A script that fires realistic payloads at the application's endpoints, so
software QA proceeds without the live n8n instance running.

## Documentation for handover

For each workflow: its trigger, what it does, what it calls, its failure
behaviour, its credentials, and what a human should check when it misbehaves at
2am. This feeds the handover package via `tech-writer`.
