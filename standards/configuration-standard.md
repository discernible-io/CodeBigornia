# Configuration Standard

**Created:** 2026-05-16  
**Last reviewed:** 2026-10-29

How a service loads, checks, and logs configuration. Audience: contributors and operators.

Service-relative paths below resolve in the consuming service ([`documentation-standard.md`](documentation-standard.md#service-relative-links)). Logging of `LOG_LEVEL` and transports: [`logging-standard.md`](logging-standard.md). Host `secrets/secrets.env` and TLS: [`cicd-deployment-standard.md`](cicd-deployment-standard.md#runtime-secrets-secretsenv). Frontend env files: [`frontend-branch-env-migration.md`](frontend-branch-env-migration.md). Names and tests for the reader: [`coding-standard.md`](coding-standard.md).

**Reference (API):** [`src/app.js`](../src/app.js) uses `config.get` from `@example/auth-be`. Tier files: [`config/development.json`](../config/development.json), [`config/main.json`](../config/main.json), [`config/custom-environment-variables.json`](../config/custom-environment-variables.json). Startup snapshot: SampleApi `src/utils/configLogging.js`; sample-play-api `src/services/startup-config.service.js`.

## Portable rules (every surface)

1. **One reader.** Call sites ask the configuration module (or the contract deploy manifest). They do not read environment variables, bundled env files, or transaction arguments themselves.
2. **Written priority.** Record the order next to that module. Use `??` when a missing value should fall through. `||` replaces intentional `""`, `0`, and `false`.
3. **Validate before use.** Check required keys, types, and tier-specific values before serving traffic, opening a screen, or submitting a transaction. Invalid configuration stops startup or the deploy.
4. **Show the effective configuration.** Log it once at startup or deploy. Each key has `value` and `source`. `reason` is optional. Redact secrets ([Resolved startup snapshot](#resolved-startup-snapshot-required)).
5. **One store per secret.** A credential has one store. Client bundles, contract source, and mobile binaries do not contain secrets. Runtime secrets stay in host `secrets/secrets.env`. CI-only credentials (`GHCR_PULL_TOKEN`, SSH keys) stay in GitHub Actions. The same key is not in both, in a vault and `secrets.env`, or in committed JSON.
6. **Tier values stay on their tier.** Keys that differ between `development` and `main` are edited on that tier. A merge does not copy the other tier’s value over them.

| `source` | Meaning |
| --- | --- |
| `environment` | Process environment, host `secrets/secrets.env`, or the platform secret store |
| `tier file` | `config/{NODE_ENV}.json`, `.env.development`, `.env.main`, or the tier deploy manifest |
| `sdk default` | SDK `FALLBACK_DEFAULTS` |
| `call default` | Optional `defaultValue` on the read. APIs avoid this for normal keys |

| Surface | Where settings live | Proven reference |
| --- | --- | --- |
| **API and Node backend** | This document’s sources, priority, and `config.get` | SampleApi `src/utils/configLogging.js`; sample-play-api `src/services/startup-config.service.js` |
| **Frontend SPA** | `.env.development` and `.env.main` per [`frontend-branch-env-migration.md`](frontend-branch-env-migration.md). The build logs the file it copied and each public key and value | Service-local key lists stay in the service’s `docs/frontend-configuration.md` |
| **Mobile** | One non-secret file per tier. Secrets stay in the platform secret store. Startup logs the effective public config with `source` per key | No proven mobile reference. Record the gap in the service `TODO.md` |
| **Smart contract** | One deploy manifest per tier for constructor and init arguments. Signing keys stay in host `secrets/secrets.env`. The deploy log lists each argument with `source` | `mintcontract-idc` commits `rust-toolchain.toml` and `Cargo.lock`. One build command is still a gap in that repo’s `TODO.md`. Toolchain pin: [`coding-standard.md`](coding-standard.md#pinned-build-inputs) |

A Node backend that does not serve HTTP uses the API row. It does not invent a second resolver. Score a SPA against these rules and the frontend env guide, not against the Node file table. Sidecar secrets, if any, stay on the host.

## Priority order (effective value per key)

`config.get(pathStr, defaultValue)` in `@example/auth-be` (`configsdk.js`):

1. **Environment variable.** The path becomes an env name: uppercase, dots to underscores (`SECURITY_OPTIONS.LOGIN_MODE` → `SECURITY_OPTIONS_LOGIN_MODE`). A set variable is parsed as that key’s type.
2. **Host `node-config`.** `config/{NODE_ENV}.json` after the `config` package merge, including `config/custom-environment-variables.json`. Do not add tunable keys to `config/default.json`. Each tier file is complete for that image.
3. **SDK `FALLBACK_DEFAULTS`.** Only when (1) and (2) have no value.
4. **`defaultValue`.** Only when the key is still undefined.

`NODE_ENV` is `development` or `main`, set by CI or the container, not by a key inside the JSON. It selects `config/{NODE_ENV}.json`. Application code imports `config.get` and does not read `process.env` (including the Loki bootstrap in `src/app.js`).

In `sdk/utils.js` the compatibility path is `process.env[key] || null`, so an empty string is missing. Do not rely on empty-string values on that path.

### Boolean values

Boolean configuration is the string `"true"` or `"false"` in env and in `config/*.json`. JSON literals `true` / `false` and `1` / `0` are invalid; the resolver falls back to the SDK default when it has one. Numbers (fees, ports, TTLs) stay numbers.

Repos still on JSON literals: rewrite both tier files to `"true"` / `"false"` without flipping the meaning, then remove dual parsers. Do not change a security-sensitive default in that same change.

### Nullish fallback

Runtime path selection (auth source, route, signing input) uses `??`. Use `||` only for presentation or log text where replacing `""`, `0`, or `false` is the point. See [`allowed-fallback-standard.md`](allowed-fallback-standard.md).

## Secrets and environment variables

| Source | Role |
| --- | --- |
| `secrets/secrets.env` on the host | Runtime secrets. Never committed. One line per `KEY=value` |
| `config/{NODE_ENV}.json` | Non-secret tier settings, committed on that branch |
| `config/custom-environment-variables.json` | Maps env names onto config keys. Update it when operators gain a new secret knob |
| SDK `FALLBACK_DEFAULTS` | Value when the host sets nothing |

**Example (sample-id-api)** runtime keys: `LOKI_BASIC_AUTH`, `NEAR_CREDENTIALS_JSON_B64`, `NEAR_RPC_URL`, `VAULT_ROLE_ID`, `VAULT_SECRET_ID`. `SECURITY_OPTIONS.SESSION_SECRET` may be committed as the placeholder `HMAC-session-secret-is-not-set` and overridden on main with `SECURITY_OPTIONS_SESSION_SECRET`. Product copy under `src/config/` in that service is not tunable deployment config.

### Tier files

`development` loads `config/development.json`. `main` loads `config/main.json`. Merging branches does not overwrite the other tier’s values. Keys that are the same on both tiers are still copied into both files so each image is complete.

**Example (sample-id-api)** — these keys differ by tier. Authoritative values are the JSON files:

| Key | `development` | `main` |
| --- | --- | --- |
| `SERVICE_NAME` | `api.example.dev` | `api.example.com` |
| `PORTAL_API_URL` | portal.example.dev | portal.example.net |
| `NEAR_CONTRACT_ID` | `2026v2-sampleproduct-com.near` | `2026v1-sampleproduct-com.near` |
| `MINTING_FEE` | `0.4` | `0.28` |
| `LOG_LEVEL` | `debug` | `info` |
| `WEBHOOK_TEST_ENABLED` | `true` | `false` |
| `LOKI_URL` | in JSON | `secrets/secrets.env` |
| `SECURITY_OPTIONS.WEBHOOK_TLS_SKIP_VERIFY` | `"true"` | `"false"` |

`NEAR_CONTRACT_ID` is embedded in token ids and signatures. The wrong id fails validation on that tier. `LOGIN_TOKEN_PATH` defaults to `/api/login` in SDK fallbacks.

## Generated `METHOD_PERMISSION_MAP`

Generated from [`api-docs/swagger.json`](../api-docs/swagger.json) into the active tier file by [`scripts/update-permissionsmap.js`](../scripts/update-permissionsmap.js). Edit swagger, not a handwritten map ([`coding-standard.md`](coding-standard.md#one-implementation)).

| Context | Command |
| --- | --- |
| CI / deploy (one branch) | `NODE_ENV` from the workflow updates `config/${NODE_ENV}.json` before the image build |
| Local / both files | `npm run update:permissions` (`--all-environments`) |
| Validate | `npm run validate:permissions` |

The generator uses the last path segment of each authenticated swagger path (`/api/me/identity` → `identity`). Unauthenticated routes are omitted. Commit swagger and map changes together.

`METHOD_PERMISSION_MAP` (and operation `x-permission-scopes`) is the allow-list of claim **prefixes** (`+` / `-` / bare) for that last segment when `authorize` parses a grant value such as `"+0"`. It is **not** the privileged route list. OpenAPI authorization scopes (path keys under `permissioned_routes.entities.methods`) are documented separately per [HTTP API access documentation](coding-standard.md#http-api-access-documentation).

## Validation

Before listen, `validateConfig(logger)` (`config.validate`) applies `VALIDATION_RULES` (required keys, types, `NEAR_RPC_URL` shape, non-empty `NEAR_CONTRACT_ID`, allowed `LOG_LEVEL`). Failure aborts startup. Fix the env or `config/` file. New mandatory main settings get a rule.

## Resolved startup snapshot (required)

Every API logs effective configuration at container start (`podman logs <api-container>`). The same redaction applies to frontend build logs, mobile startup logs, and contract deploy logs. A service without the snapshot records that gap in its `TODO.md`. The snapshot line includes `Resolved configuration at startup`.

| Event | When | Include | Exclude |
| --- | --- | --- | --- |
| **Validation** | Before listen | Pass or fail; missing or invalid key names | Raw secrets |
| **Resolved snapshot** | After listen (delay ~15s when a remote sink such as Loki would drop an immediate line) | Sorted keys with `value`, `source`, optional `reason`; a count such as `configKeyCount` | Passwords, tokens, private keys, basic auth, credential blobs, URLs that embed API keys |

| Value state | Logged `value` for sensitive keys |
| --- | --- |
| Set and non-empty | `PRESENT-REDACTED` |
| Missing or empty | `ABSENT` |

Treat a path as sensitive when it contains `password`, `secret`, `token`, `private`, `basic_auth`, `credential`, `api_key`, `privkey`, or `authorization`. Allowlist a false positive such as a credential source-mode string. Non-sensitive keys (ports, service names, contract ids, flags) log real values. Use this redaction for validation, the snapshot, and `debug` per-key lines. Log the size or count of a large blob (the permission map), not the blob.

| Level | Content |
| --- | --- |
| `info` | Validation result, server started, redacted snapshot |
| `debug` | Per-key lines, values already redacted |
| `error` | Validation failures with key names |

On **main**, a required secret logged as `ABSENT` fails startup or fails `/health`. On **development**, an absent optional secret may warn, with the same redaction. `GET /health` returns `{ status, timestamp }` and does not return configuration. Deploy checks: [`cicd-deployment-standard.md`](cicd-deployment-standard.md#startup-configuration-logging-requirements).

## Review checklist

- API and Node backend code reads settings with `config.get`, not `process.env`.
- Runtime path selection uses `??` unless the `||` reason is written down.
- New secrets follow [Secrets and environment variables](#secrets-and-environment-variables), including `custom-environment-variables.json`.
- Startup logs the snapshot with `source` per key.
- Frontend, mobile, and contract changes follow [Portable rules](#portable-rules-every-surface).
- New mandatory main settings are in `VALIDATION_RULES`.
- Swagger auth changes regenerate `METHOD_PERMISSION_MAP` in the same change. Privileged-route scope changes follow [HTTP API access documentation](coding-standard.md#http-api-access-documentation) and stay distinct from this map.
