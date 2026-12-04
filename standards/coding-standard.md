# Coding Standard

**Created:** 2026-10-27  
**Last reviewed:** 2026-11-11

Rules for names, one implementation per behavior, unused code, outbound deadlines, shared contracts, HTTP API access documentation, state outside the process, shutdown, one-off work, tests, pinned toolchains, and the CI gates that keep those properties. Audience: authors of frontend, backend, API, mobile, smart-contract, and agent code. Operational configuration, log shape, tier words, and GHCR deploy permissions stay in the standards linked below.

**Related:** [`vocabulary-standard.md`](vocabulary-standard.md) (one term per concept), [`configuration-standard.md`](configuration-standard.md) (how settings are loaded and shown), [`documentation-standard.md`](documentation-standard.md) (OpenAPI as the endpoint contract), [`logging-standard.md`](logging-standard.md) (cause fields and verbosity), [`allowed-fallback-standard.md`](allowed-fallback-standard.md) (the only allowed overlapping paths), [`test-constitution.md`](test-constitution.md) (additional deployment-time API suite), [`cicd-deployment-standard.md`](cicd-deployment-standard.md#supply-chain-and-workflow-gates) (action pins, audit, image scan, PR verification).

New code complies in the same change. When you touch existing code, bring that code into compliance in the same change. Record a whole-repository gap in the service root `TODO.md`. The operator rollup of those files is `docs/<hostname>-TODO.md`.

---

## Names

Names use the registered term for the concept ([`vocabulary-standard.md`](vocabulary-standard.md)) and state what the caller gets.

| Kind | Shape | Example already used in these standards |
| --- | --- | --- |
| Function or method | Verb or verb phrase | `validateConfig`, `sendError`, `loadPrimaryNearCredentials` |
| Boolean, predicate, flag | Reads as a question or state | `WEBHOOK_TEST_ENABLED` |
| Constant | `SCREAMING_SNAKE_CASE` | `LOG_LEVEL`, `NEAR_CONTRACT_ID` |
| Type, component, or screen | Noun phrase | Use the vocabulary term. This repo does not register one shared type name |
| Correlation id | `requestId` | Logs and API error bodies |

- Match the tier words `development` and `main` in identifiers. The words `production`, `prod`, and `live` are not tier names.
- Abbreviations stay limited to terms the standards already use: `API`, `HOLA`, `Id` (as in `requestId`), `JWT`, `RPC`, `SDK`, `URI`, `URL`.
- A name is long enough to distinguish the behavior from its neighbors. Loop indexes may be `i`. Coordinates may be short.
- Encode the value in the name (`userObj`, `dataArray`, `configStr`) only when the domain word itself needs that distinction.

---

## One implementation

One essential behavior has one implementation inside a repository. Why: [`use-one-implementation-per-behavior.md`](decisions/use-one-implementation-per-behavior.md).

Essential behavior means the same outcome for the same inputs. Two copies that differ only by caller, log text, argument order, or a thin wrapper are the same behavior.

1. Search the repository for that outcome before adding a function, method, or contract entry point.
2. Extend the existing implementation. Pass the real difference as an argument.
3. Put shared behavior in one module that frontend, backend, API, mobile, and contract code call. A second copy in the same repository is a gap.
4. Two mechanisms may produce one outcome only when [`allowed-fallback-standard.md`](allowed-fallback-standard.md) allows them.
5. Generated output (for example `METHOD_PERMISSION_MAP` from swagger) is the generator’s result. Edit the generator input, not a handwritten twin.

---

## Calls, contracts, and process lifetime

### Deadlines

An outbound RPC, HTTP, or chain call has a deadline. The duration is configuration ([`configuration-standard.md`](configuration-standard.md)), read through the same module as every other setting. When the deadline passes, the call ends. Log that failure with `result` `source_error` ([`logging-standard.md`](logging-standard.md#cause-fields)). A second path runs only when [`allowed-fallback-standard.md`](allowed-fallback-standard.md) allows that alternate, and the switch is logged.

### Shared contracts

The contract is the API spec ([`documentation-standard.md`](documentation-standard.md#service-relative-links)), the ABI, or the golden bytes under [Tests](#tests). An added optional field keeps an old consumer working. Removing a field, renaming it, or changing its meaning is a break. A break ships in the same change as its consumers, or as a new operation. The old operation stays until those consumers have moved.

HTTP APIs document each operation’s access tier in that OpenAPI contract. See [HTTP API access documentation](#http-api-access-documentation).

### State a second instance must see

Session data, rate-limit counts, and any other fact a later request must see live in a store every instance reads. Why: [`keep-shared-state-on-the-host-data-mount.md`](decisions/keep-shared-state-on-the-host-data-mount.md). On a containerized API that store is the host `data/` mount ([`cicd-deployment-standard.md`](cicd-deployment-standard.md#host-runtime-secrets-and-tls-certificates)). Process memory, and disk that is not a named mount, are not that store.

### Shutdown

On `SIGTERM`, or the platform stop signal, the process stops accepting new work, finishes or fails in-flight work, and exits. The exit is logged. Host linger ([`cicd-deployment-standard.md`](cicd-deployment-standard.md#h-systemd-linger-containers-survive-session-logout)) keeps a rootless pod alive across SSH logout. This section is what the process does when a stop arrives.

### One-off work

A migration, a backfill, or a scheduled sweep is another run of this same codebase and this same configuration. It does the job once and exits. Why: [`run-one-off-work-as-a-separate-process.md`](decisions/run-one-off-work-as-a-separate-process.md).

The request process serves requests. It does not also keep a timer that performs that job. A second instance would run the timer too, and the job would happen twice. A command typed on the host is a different program: it is not reviewed with the service, and it sees whatever files happen to be on that machine.

Both runs read settings through the configuration module. The one-off run uses the same build as the running service.

---

## HTTP API access documentation

A containerized HTTP API states, per operation, whether the route is **public**, **authenticated**, or **authenticated and authorized**. Why: [`document-http-access-in-openapi.md`](decisions/document-http-access-in-openapi.md). Prose in a description is not enough. The OpenAPI document ([`api-docs/swagger.json`](../api-docs/swagger.json) in the consuming service) is the machine-readable contract ([`documentation-standard.md`](documentation-standard.md#service-relative-links)).

### Three tiers

| Tier | Runtime meaning | OpenAPI marking |
| --- | --- | --- |
| **Public** | No caller credential | No operation `security`, or explicit `security: []` when a global default would otherwise require auth |
| **Authenticated** | Valid identity credential only (for HTTP APIs: JWT via `authenticate`) | Security scheme for that credential with an **empty** scope list (for example `BearerAuth: []`) |
| **Authenticated + authorized** (privileged) | Valid credential **and** a capability grant for that route (for HTTP APIs: `authenticate` then `authorize` against `permissioned_routes`) | Same credential scheme **and** named authorization scopes on a second scheme (or on an OAuth2/OIDC scheme whose scopes are those grants) |

Use the words **public**, **authenticated**, and **privileged** (or **authenticated + authorized**) consistently in code comments, discovery catalogs, and OpenAPI extensions such as `x-access-level`. Do not label a JWT-only route “admin” or “privileged.”

### How to document

1. Declare security schemes under `components.securitySchemes`. One scheme proves identity. A separate scheme (commonly OAuth2 `clientCredentials` used **only** as an OpenAPI scope container) names authorization grants when the wire protocol is not OAuth.
2. Default the document to public (`security: []` at the root) unless every route requires a credential; then set a global default and opt public routes out with `security: []`.
3. On each operation, set `security` to match the middleware actually mounted for that path. Auth-only and privileged must not share the same empty-scope marking.
4. Prefer an operation extension such as `x-access-level` (`public` \| `authenticated` \| `privileged`) so generators and humans can filter without parsing compound `security` objects.
5. Document HTTP **401** (missing or invalid credential) and **403** (authenticated but missing grant) separately on privileged operations.
6. When the service exposes a discovery catalog (`endpoints.public` / `authenticated` / `privileged`), keep those lists equal to the OpenAPI markings in the same change.

### Authorization scopes ≡ route grants

Authorization **scope names in OpenAPI are the documented form of the runtime grant keys**.

| Surface | What it names | What it is not |
| --- | --- | --- |
| OpenAPI authorization scopes | Exact capability keys the authorize step checks (for HTTP APIs: request path keys under `permissioned_routes.entities.methods`, for example `/api/metrics`) | A second login protocol |
| Host `METHOD_PERMISSION_MAP` / operation `x-permission-scopes` | Which claim **prefixes** (`+` / `-` / bare) are allowed for the last path segment when a grant value such as `"+0"` is parsed | The privileged route list |

Edit swagger first. Regenerate `METHOD_PERMISSION_MAP` in the same change when authenticated paths change ([`configuration-standard.md`](configuration-standard.md#generated-method_permission_map)). Add or remove OpenAPI authorization scopes in the same change that adds or removes `authorize` (or equivalent) on the route.

**Reference (sample-id-api):** `BearerAuth` (JWT / `authenticate`) and `PermissionedRoutes` (path scopes / `authorize`); privileged mounts under `src/routes/*.privileged.routes.js`.

### When a route must be privileged

A write, admin, meter-gated, or cross-tenant capability that should not be available to every holder of a valid credential mounts authorize (or equivalent) and gains an OpenAPI authorization scope. JWT-only is for self, session teardown, and other routes every authenticated caller needs. Record intentional gaps (auth-only today, privileged later) in the service root `TODO.md`.

---

## Unused code

Remove code that nothing runs. Why: [`remove-code-that-nothing-runs.md`](decisions/remove-code-that-nothing-runs.md).

### What to delete

Delete functions, methods, constants, classes, files, and exports that production code, tests, scripts, and documented external consumers do not call. That includes:

| Form | Delete when |
| --- | --- |
| **Unreachable file** | No path from a package entry (`package.json` `main`, `exports`, or `bin`), application entry, or required script reaches the file. Example-only or demo modules that nothing requires are unreachable. |
| **Orphan duplicate** | A second copy of a live module sits beside the real one (for example a package-root `utils.js` when `services/utils.js` is what every caller loads) and nothing requires the copy. |
| **Local-only symbol** | A function or constant is defined, never called inside the package, and is not re-exported from the package entry. |
| **Module export with no consumer** | The symbol is listed in `module.exports` / `export` only so it can be imported, and no in-repo caller and no named out-of-repo consumer exists. |
| **Feature flag** | The flag is off on both `development` and `main` and no caller sets it. Remove the flag and the branch that reads it in the same change. |

### What to keep

- A public package export that another repository imports. Name that consumer in the export’s doc comment or in the service `README.md`.
- A documented deep import (for example `require('@scope/pkg/lib/…')` shown in the package `README.md`) under the same naming rule.
- Generated output that a generator still emits. Edit the generator input when the symbol should disappear.

### Published packages

For an npm package in the repository:

1. Treat `main`, `exports`, and `bin` as the reachability roots. A file under `files` that no root requires is dead and must leave the tree (or leave `files`) in the same change that finds it.
2. Prefer deleting the implementation and the export together. Do not leave a stub export “for compatibility” without a named consumer.
3. When scrubbing, search sibling packages in the same repository and the package’s own tests before treating a symbol as unused.

### When discovered

- Unused code introduced or found in the touched area is removed in the same change.
- A whole-repository unused inventory stays a row in that repository’s root `TODO.md` until scrubbed.

Unused direct npm dependencies follow [Unused direct dependencies](cicd-deployment-standard.md#unused-direct-dependencies). This section covers source. That section covers image contents.

---

## Tests

Every essential behavior has tests for the outcomes a caller can observe. Why there is no universal coverage floor: [`test-observable-outcomes.md`](decisions/test-observable-outcomes.md).

An outcome is a distinct result: a return value, a state change, an error code, an emitted event, or a rejected transaction. Include the failure outcomes the caller can see (invalid input, denied auth, unavailable dependency, deadline expiry).

- The test fails when that outcome changes.
- Assert the outcome. Keep the production steps in the implementation.
- Test code calls the behavior. It does not reimplement it.
- Replace a boundary the test is not about (clock, network, chain RPC) with a stand-in. The behavior under test runs for real.
- APIs also run the deployment-time suite in [`test-constitution.md`](test-constitution.md). That suite does not replace these tests. Its outcomes stay `passed` and `not-passed`.
- A serialized protocol payload (transaction args, ABI, signed bytes) keeps a golden file of the expected bytes or canonical JSON. The test fails when the encoding drifts. Refresh the golden file only with the repository’s explicit write flag, and review that diff. **Reference (sample-mint-api):** `npm run test:mint-args-golden` runs `scripts/verify-mint-args-golden.mjs` against `src/wallets/fixtures/`. CI uses the check path, not `--write`.
- When the repository defines a lint or typecheck task, CI runs it and fails on violations. **Reference (sample-plugin):** `ci.yml` runs `bun run check` and `bun run typecheck`. Pin the `uses:` lines in that workflow to commit SHAs when it is next edited ([pin rule](cicd-deployment-standard.md#pin-third-party-actions)).

This repository does not set a universal coverage percentage. No single floor is proven across frontend, mobile, and contract repositories. A repository that already runs a coverage tool records its floor in that repository and keeps the floor. The A2A plugin runs `bun test --coverage`; that command is the reference for recording a floor, not a percentage to copy. A repository without a floor records that gap in root `TODO.md` and still tests each outcome above.

---

## Pinned build inputs

The lockfile and toolchain file are the build. CI installs from them and does not resolve a newer tree.

| Surface | Commit these | CI install | Reference on this host |
| --- | --- | --- | --- |
| Node API, frontend, backend | `package-lock.json` | `npm ci`. `node-version` matches the image patch in [`cicd-deployment-standard.md`](cicd-deployment-standard.md#pin-third-party-actions) | SamplePortal `setup-node` `22.23.4` |
| Bun library or plugin | the Bun lockfile | `bun install --frozen-lockfile` | `sample-plugin` `ci.yml` |
| NEAR contract | `rust-toolchain.toml` (channel, components, `wasm32-unknown-unknown`) and `Cargo.lock` | the toolchain file’s channel | `mintcontract-idc` channel `1.86.0` |
| Rust service or workspace | `rust-toolchain.toml` (channel, `clippy`, `rustfmt`) and `Cargo.lock` | the toolchain file’s channel | `sample-rust-agents` channel `1.98.0` |

A contract repository documents one build command and uses that command in CI and in the deploy script. `mintcontract-idc` still has more than one build path (`cargo near build non-reproducible-wasm` in `deploy.sh` versus other documented commands). That split is a gap in the contract `TODO.md`, not a pattern to copy. The toolchain file and `Cargo.lock` are the pattern to copy.

---

## Deterministic test process

The default CI test job is repeatable on a clean runner.

- Set `TZ=UTC` and `LANG=C.UTF-8` on that job so date and number formatting stays on one locale. **Reference (sample-rust-agents):** the `env` block in `.github/workflows/code_style.yml`.
- Point host credential stores at a stand-in for the whole job. **Reference (sample-rust-agents):** `SAMPLE_DISABLE_OS_KEYCHAIN=1` in that same block. Clock, network, and chain RPC still use the stand-in in [Tests](#tests).
- Keep a live network, chain, or second product in its own job. The default command runs the in-process suites. **Reference (sample-plugin):** `bun test` is the default; `.github/workflows/e2e-pr.yml` sets `RUN_E2E=1` and names the `e2e-manual` environment, which has a required reviewer. **Reference (sample-agents):** `.github/workflows/test-unit.yml` runs `node scripts/test-unit-all.mjs`.
- A Rust test that changes process environment takes the process env lock and restores the previous values before it returns. **Reference (sample-rust-agents):** `scripts/ci/check-hermetic-env.sh` accepts `lock_env`, `lock_runtime_env`, `ENV_MUTEX`, or `EnvGuard` in the same function. A startup shim that runs before any thread exists carries `// env-hermetic: <reason>` on the mutating line.

---

## Rust quality gates

CI installs the channel in `rust-toolchain.toml` and runs these gates on that channel. **Reference (sample-rust-agents):** channel `1.98.0`, components `clippy` and `rustfmt`. A NEAR contract keeps the channel in [Pinned build inputs](#pinned-build-inputs) and adopts the same three commands.

| Gate | Command | CI fails when |
| --- | --- | --- |
| Format | `cargo fmt --all -- --check` | Formatting differs |
| Clippy | `cargo clippy --all --all-targets -- -D warnings`, and the same command with `--all-features` | Clippy reports a warning |
| Dependencies | `cargo deny check` | Advisories, bans, licenses, or sources fail |

**Reference (sample-rust-agents):** `.github/workflows/code_style.yml` jobs `fast-checks` and `clippy`. The deny step uses `EmbarkStudios/cargo-deny-action@3c6349835b2b7b196a839186cb8b78e02f7b5f25` (`v2`). `deny.toml` sets `yanked = "deny"`, `wildcards = "deny"`, `unknown-registry = "deny"`, `unknown-git = "deny"`, and an explicit `licenses.allow` list. `multiple-versions` stays `warn`. Each `ignore` entry names the advisory id, why this repository is unaffected, and which change removes the exception.

A large workspace may run clippy on the packages a pull request touches. A push to the default branch runs the full clippy matrix in the table. **Reference (sample-rust-agents):** `scripts/ci/changed_workspace_packages.py` sets `clippy_scope`; the push path sets `full`.

Production Rust added in a change has no `.unwrap(`, `.expect(`, `panic!`, `unreachable!`, `unimplemented!`, `todo!`, or `assert!`. Test code may use them. Existing production call sites stay listed in a baseline file, and CI fails when the diff adds one. **Reference (sample-rust-agents):** `scripts/check_no_panics.py` (`--base`, `--head`, and `--reborn-baseline`).

Every `include_str!("...")` path exists in the tree and is copied into each Dockerfile that compiles that crate. **Reference (sample-rust-agents):** `scripts/ci/check-include-str-paths.sh`.

A dependency that runs in-process and can read secrets uses an exact requirement (`=x.y.z`), `default-features = false`, and an explicit feature list. A test fails when the locked version, `.crate` checksum, registry source, or resolved feature set changes. The Dependabot config ignores that crate so a bump edits the manifest and the test in one change. **Reference (sample-rust-agents):** ``tests/supply_chain_pin.rs` in the sample Rust workspace` and the `grammers-*` ignore in `.github/dependabot.yml`.

A committed WebAssembly artifact whose bytes differ across honest rebuilds records a digest of the source tree that produced it. CI fails when that source digest changes and the record does not. Run the script’s `--update` after the documented rebuild, and commit the new artifact in the same change. **Reference (sample-rust-agents):** `scripts/ci/check-wasm-artifact-freshness.py` (verify, then `--update`). When the contract build is reproducible, CI compares the committed bytes to a fresh run of the command in [Pinned build inputs](#pinned-build-inputs).

---

## TypeScript and published packages

A TypeScript repository sets `strict`, `verbatimModuleSyntax`, `isolatedModules`, and `forceConsistentCasingInFileNames`. **Reference (sample-plugin):** `tsconfig.json`.

That repository defines `check` (`biome check .`) and `typecheck` (`tsc --noEmit`). CI runs both. **Reference (sample-plugin):** `biome.json` (`$schema` `https://biomejs.dev/schemas/1.9.0/schema.json`, `linter.rules.recommended`) and the `lint` and `typecheck` jobs cited under [Tests](#tests).

A package other repositories install has a dry-run pack check in CI. The plugin manifest version equals `package.json` `version`. The pack listing includes the install entry files and excludes `src/` and `tests/`. **Reference (sample-plugin):** `npm run prepare:publish` runs `scripts/verify-pack.mjs` (`npm pack --dry-run --ignore-scripts`). Required listing entries: `dist/index.js`, `sample.plugin.json`, `package.json`, `README.md`, `LICENSE`.

A library publish job selects Node with `node-version-file: .nvmrc`. **Reference (sample-plugin):** the `prepare-publish` job and `.nvmrc` (`24`). An image-producing repository keeps the image patch in [Pinned build inputs](#pinned-build-inputs).

---

## Code workflow gates

A workflow that lints, typechecks, or tests sets a read-only token and a job timeout. Image publish and SSH deploy keep the permissions in [`cicd-deployment-standard.md`](cicd-deployment-standard.md#supply-chain-and-workflow-gates).

```yaml
permissions:
  contents: read
```

The checkout step sets `persist-credentials: false`. Each job sets `timeout-minutes`. **Reference (sample-rust-agents):** `.github/workflows/history-check.yml` uses 10 minutes and checkout `3d3c42e5aac5ba805825da76410c181273ba90b1`; `code_style.yml` job `fast-checks` uses 30 minutes and `persist-credentials: false`. **Reference (sample-plugin):** `e2e-pr.yml` uses `contents: read` and 15 minutes.

`git ls-files -ci --exclude-standard` is empty. **Reference (sample-rust-agents):** the step “Reject tracked files that match .gitignore” in `code_style.yml`.

A pull request into the default branch shares an ancestor with that branch. Check out `github.event.pull_request.head.sha` with `fetch-depth: 0`, fetch the default branch, and require `git merge-base` to print a commit. **Reference (sample-rust-agents):** `.github/workflows/history-check.yml`.

Action SHA pins, and the weekly Dependabot update that refreshes them, stay in [`cicd-deployment-standard.md`](cicd-deployment-standard.md#pin-third-party-actions).

---

## Review checklist

- New identifiers use the vocabulary term and the shape table in this standard.
- The change extends an existing implementation when the outcome already exists.
- Outbound calls keep a configured deadline. Contract changes follow [Shared contracts](#shared-contracts). State a later request must see is outside the process. Shutdown stops accepting work and then exits. A migration, backfill, or sweep is a [one-off run](#one-off-work) of the same code and config.
- HTTP API operations document **public** / **authenticated** / **privileged** in OpenAPI `security` (and `x-access-level` when used). Privileged routes name authorization scopes that match runtime grant keys. Discovery catalogs and `METHOD_PERMISSION_MAP` regeneration stay in the same change ([HTTP API access documentation](#http-api-access-documentation)).
- Unused functions, constants, files, and exports introduced or discovered in the touched area are removed ([Unused code](#unused-code)). Unreachable package files and orphan duplicates are removed, not left beside the live module.
- Each new or changed outcome has a test that fails when the outcome changes. Serialized protocol changes update the golden file in the same change.
- A defined lint or typecheck task runs in CI. TypeScript changes keep the compiler flags and Biome check in [TypeScript and published packages](#typescript-and-published-packages).
- The default test job sets `TZ` and `LANG`, and leaves live network, chain, and host keychain calls in a separate job ([Deterministic test process](#deterministic-test-process)).
- Rust changes pass fmt, clippy `-D warnings`, and `cargo deny check` ([Rust quality gates](#rust-quality-gates)).
- Lockfiles and toolchain files stay pinned as in [Pinned build inputs](#pinned-build-inputs). A published package’s dry-run pack listing matches its required files.
- Lint and test workflows set `contents: read`, `persist-credentials: false`, and `timeout-minutes`. The pull request shares history with the default branch, and no tracked path matches `.gitignore`.
- API changes that affect deployed behavior also satisfy [`test-constitution.md`](test-constitution.md) when that suite covers the route.
- A new or replaced architectural choice for this service is a file in root `decisions/`, linked from the code or docs that enforce it. Open follow-up stays in `TODO.md` ([Decisions](documentation-standard.md#decisions)).
