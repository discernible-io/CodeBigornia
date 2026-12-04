# Run one-off work as a separate process

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the coding standard (created 2026-10-27).

## Context

A migration, a backfill, or a scheduled sweep has to run once. A timer inside the request process runs again on every instance, so the job happens twice. A command typed on the host is a different program: it is not reviewed with the service, and it sees whatever files happen to be on that machine.

## Decision

The one-off is another run of the same codebase and the same configuration. It does the job once and exits. The request process serves requests and does not also keep that timer. Both runs read settings through the configuration module. The one-off uses the same build as the running service.

## Consequences

Enforced by [One-off work](../coding-standard.md#one-off-work).

Checked by the review checklist in the coding standard. This repository has no automated check that a request process is free of a sweep timer. A service that still embeds one records that gap in its `TODO.md`.
