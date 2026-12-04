# Keep shared state on the host data mount

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the coding standard (created 2026-10-27).

## Context

A later request may land on another instance. Session data, rate-limit counts, and any other fact that request must see are then gone if they lived in process memory, or on disk that is not a named mount. Container filesystems that are not mounted do not survive replacement of the container.

## Decision

That fact lives in a store every instance reads. On a containerized API the store is the host `data/` mount. Process memory, and disk that is not a named mount, are not that store. Other consumer types use a store every instance reads; they do not invent a host `data/` mount the deployment standard does not give them.

## Consequences

Enforced by [State a second instance must see](../coding-standard.md#state-a-second-instance-must-see). The mount layout is in [Host runtime: secrets and TLS certificates](../cicd-deployment-standard.md#host-runtime-secrets-and-tls-certificates). **Reference** layout: `~/<app-dir>/data/` mounted writable, as on the SampleApi and sample-webhook host trees in that section.

Checked by the review checklist in the coding standard. This repository has no automated check that a new in-memory session or counter is rejected. A service that still keeps such state in the process records that gap in its `TODO.md`.
