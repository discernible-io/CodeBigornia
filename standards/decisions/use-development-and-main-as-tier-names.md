# Use development and main as tier names

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the vocabulary standard (created 2026-05-16).

## Context

The same deployment needs one name on the branch, the host, the server, the credentials, the runtime, and identifiers. A second tier word splits that name. `production`, `prod`, and `live` also collide with tool and ecosystem names that are not tiers: `npm ci --production`, `.env.production.local`, and NEAR **mainnet**.

## Decision

**development** and **main** are the only deployment-tier names. Use them on every surface listed in the vocabulary standard. GitHub Actions secret suffixes are `_DEVELOPMENT` and `_MAIN`. Local Podman deploys use `TARGET=development` or `TARGET=main`.

## Consequences

Enforced by [vocabulary-standard.md](../vocabulary-standard.md) and by the tier-word rule in [Names](../coding-standard.md#names).

Checked by the review checklist in the coding standard. This repository has no automated ban on a third tier word. A service that still uses one records that gap in its `TODO.md`.
