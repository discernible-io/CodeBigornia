# Test Constitution

**Created:** 2026-05-16  
**Last reviewed:** 2026-10-27

Rules for the deployment-time API suite. It runs once per deployment, inside the API container, and does not replace the outcome tests in [`coding-standard.md`](coding-standard.md).

Outcomes are only `passed` or `not-passed`. The suite checks that the API does what `@target-swagger.json` requires and does not do what the spec forbids. Error bodies follow [`error-handling-standard.md`](error-handling-standard.md).

## Every run

1. Start from logs: `podman logs <service>-container` (the workflow’s `APP_CONTAINER_NAME`). **Example (sample-webhook):** `podman logs sample-webhook-container`. Search for the latest `not-passed` lines.
2. For each `not-passed` test, record what happened (status, body, headers, timing), what `@target-swagger.json` requires or forbids, and what must change in the suite or the API.
3. If the required behavior is unclear, fix the test against the spec, then verify on the next run.
4. If the observed behavior is unclear, add logging and verify on the next run.

Diagnose from logs. Do not hide, mock away, or fall back around an error in a way that hides the cause.

## SDK first

Use `/sdk` for calls a real HTTP client would make, including valid JWT flows: `client.request()`, with JWT auth preserved. When passing custom headers, include the bearer token if the SDK would otherwise drop it.

Use direct HTTP (`fetch` or equivalent) for cases the SDK will not produce: malformed JWTs, impossible `Authorization` values, login payloads with invalid or missing signatures, rate-limit probes, a wrong `Content-Type`, and truncated payloads. Those calls still hit real middleware.

Shared utilities and SDK internals are fine for diagnosis when the protocol rules below stay intact.

## Protocol and signatures

Do not change these while debugging: ISO timestamp format, HOLA field order, delimiters, signed-message construction, checksum algorithm, or signature encoding. A change invalidates signatures and yields a misleading `not-passed`.

Use real Ed25519 signatures from SDK-compatible keys. Placeholder signatures do not count. Key handling follows `/sdk`.

## What a result means

`passed` — the API did what the spec requires, including a correct rejection of invalid input.

`not-passed` — the API did something the spec forbids, omitted something the spec requires, or returned the wrong status, payload, or error contract.

Logs and published results state findings. A negative probe that correctly rejects input is `passed`: say "API returned 400 with `checksum_invalid`". Do not write "not-passed as expected" or "failed as expected". In structured sub-results, `expected` / `actual` mean per-spec versus observed.

When the API is wrong, record: endpoint, test function, what happened, what the spec requires, log excerpts, and the code or config change.

## Disabling and exceptions

Passed suites may move from `ENABLED_TEST_SUITES` to `EXCLUDED_TESTS` in `@config/default.json`. Do not delete tests. Only a passed test may be disabled by the test system. A `not-passed` test may be disabled only by a person.

Webhook delivery (`/webhook`, `/hooks/wake`, `/hooks/agent`) is a required exception when swagger does not describe the side effect. It uses the real delivery path, keeps the protocol and signature rules, and reports findings the same way. When swagger and an exceptional test disagree, update this constitution. Do not weaken the assertion in silence.

## Credentials

Two Ed25519 key pairs cover self-HOLA and peer/subagent HOLA. Both are base64-encoded NEAR credential JSON and are never committed. Tests convert that JSON to tweetnacl for signing.

| | Primary | Peer |
| --- | --- | --- |
| Env | `NEAR_CREDENTIALS_JSON_B64` in host `secrets/secrets.env` ([`configuration-standard.md`](configuration-standard.md)) | `NEAR_TEST_PEER_CREDENTIALS_JSON_B64` in host `secrets/testing.env` |
| Loader | SDK config + `src/test-utils/near-test-credentials.js` → `loadPrimaryNearCredentials()` | `loadPeerNearCredentials()` reads `process.env` only. Not mapped in `config/custom-environment-variables.json`. Loaded by `src/test-utils/load-testing-env.js` |
| Used for | JWT login, `/api/testhola`, parent delegated-signer signatures (`sampleproduct-api`, `hola-verification-coverage`, `testMultipleDelegatedSigners`, `testDelegatedSignerAuthorization`) | Peer HOLA, subagent HOLA, `testSubagentHolaVerification`, subagent side of `testDelegatedSignerAuthorization` |

Deploy passes `--env-file secrets/secrets.env` and, when present, `--env-file secrets/testing.env`. Tests that need the peer key set `skipped: true` when `testing.env` or the variable is missing.
