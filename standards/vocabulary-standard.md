# Vocabulary Standard

**Created:** 2026-05-16  
**Last reviewed:** 2026-11-04

Frontend, backend, API, mobile, and smart-contract code share one word per concept. Identifier shape is in [`coding-standard.md`](coding-standard.md).

| Term | Branch | `NODE_ENV` | Config file | Nginx config |
| --- | --- | --- | --- | --- |
| **development** | `development` | `development` | `config/development.json` | `nginx/nginx.development.conf` |
| **main** | `main` | `main` | `config/main.json` | `nginx/nginx.main.conf` |

**development** and **main** are the only deployment-tier names. Use them for the branch, host, server, credentials, runtime, and identifiers. Why: [`use-development-and-main-as-tier-names.md`](decisions/use-development-and-main-as-tier-names.md). GitHub Actions secrets use the `_MAIN` and `_DEVELOPMENT` suffixes (for example `SSH_HOST_MAIN`). Local Podman deploys use `TARGET=development` (default) or `TARGET=main`.

These are tool or ecosystem names, not tiers: `npm ci --production`, `.env.production.local`, and NEAR **mainnet**.

## One term across surfaces

Use the registered word in UI copy, logs, comments, and identifiers. When a second surface needs a concept that has no term yet, add it here if every service shares it, or in that service’s docs if only that product uses it. Use the new term in the same change. A second word for a registered concept is a conformance gap.

| Term | Use for |
| --- | --- |
| `requestId` | Correlation id on logs and API error bodies |
| `passed`, `not-passed` | Test outcomes ([`test-constitution.md`](test-constitution.md), [`coding-standard.md`](coding-standard.md)) |
| `error.code`, `error.message` | Machine-readable and human-readable API error fields ([`error-handling-standard.md`](error-handling-standard.md)) |
| `result` | Log and funnel outcome: `success`, `failure`, `error`, `source_error` ([`logging-standard.md`](logging-standard.md), [`funnel-standard.md`](funnel-standard.md)). `funnel.mint_attempt` is an event name, not a `result` |
| `sourceId` | Origin of a logged action (caller, upstream, screen, or contract method) |
| `source` | Layer that supplied a configuration value: `environment`, `tier file`, `sdk default`, `call default` ([`configuration-standard.md`](configuration-standard.md)) |

`result` is not a test outcome. Test runs use `passed` and `not-passed`.
