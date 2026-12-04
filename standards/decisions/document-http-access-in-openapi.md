# Document HTTP access in OpenAPI

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the coding standard (created 2026-10-27).

## Context

A containerized HTTP API has three access tiers: **public**, **authenticated**, and **privileged** (authenticated and authorized). Prose in a description, a code comment, or a README drifts from the middleware mounted on the route. Calling a JWT-only route `admin` or `privileged` hides the missing authorization grant.

## Decision

The OpenAPI document is the contract for each operation’s access tier. `security` matches the middleware on that path. Prefer `x-access-level` so a reader can filter without parsing a compound `security` object. Authorization scope names are the runtime grant keys. A discovery catalog, when the service has one, matches those markings in the same change.

**Reference (sample-id-api):** `BearerAuth` for identity and `PermissionedRoutes` for path scopes.

## Consequences

Enforced by [HTTP API access documentation](../coding-standard.md#http-api-access-documentation). The OpenAPI file remains the endpoint authority under [Service-relative links](../documentation-standard.md#service-relative-links).

Checked by the review checklist in the coding standard. This repository has no OpenAPI lint that fails a pull request when `security` and the mounted middleware disagree. An intentional auth-only gap on a route that should become privileged stays in the service `TODO.md`.
