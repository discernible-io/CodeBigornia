# CI/CD Deployment Standard

**Created:** 2026-05-14  
**Last reviewed:** 2026-10-27

Containerized services build in GitHub Actions, publish to GHCR, and deploy with rootless Podman. *This repo* means the consuming service, where `docs/` sits beside `src/`, `config/`, and `.github/`. Static sites on GitHub Pages are out of scope. Placeholders (`<app-dir>`, `<service>`, `<port>`) come first; **Example** values are reference services. Service-relative links: [`documentation-standard.md`](documentation-standard.md#service-relative-links).

## Current deployment topology

One workflow, `.github/workflows/deploy.yml`, selects the SSH target from the branch.

| Environment | Branch | Host path | Pod | External port | `NODE_ENV` |
| --- | --- | --- | --- | --- | --- |
| Development | `development` | `/home/<SSH_USER_DEVELOPMENT>/<app-dir>` | `<service>-pod` | `<port>` | `development` |
| Main | `main` | `/home/<SSH_USER_MAIN>/<app-dir>` | `<service>-pod` | `<port>` | `main` |

`APP_DIR` is derived from `SSH_USER`. Do not hardcode a home directory per branch. See [Application directory (`APP_DIR`)](#application-directory-app_dir).

**Example (sample-webhook):** `~/sample-webhook-app`, pod `sample-webhook-pod`, port `7443`. **Example (SampleApi):** `~/sample-api-app`, pod `sample-api-pod`, port `1443`. Dev and main may be different machines. The `<app-dir>` name is the same on both.

CI pulls images and fixes certificate ownership. It does not create secrets or issue certificates. Provision TLS and `secrets/secrets.env` on the host first ([Host runtime](#host-runtime-secrets-and-tls-certificates)).

Nginx listens on `<APP_PORT>` and proxies to the API container on pod-local `8080` (`SERVERPORT`). `APP_PORT` matches nginx `listen` and `nginx.Dockerfile` `EXPOSE`. `APP_CONTAINER_NAME` is the hostname in `proxy_pass`. **Example (sample-webhook):** `7443` → `sample-webhook-container:8080`. **Example (SamplePortal):** `14443` → `sample-portal-container:8080`.

Ship `nginx/nginx.development.conf` and `nginx/nginx.main.conf`. The image build selects one:

```dockerfile
ARG NODE_ENV=main
COPY nginx/nginx.${NODE_ENV}.conf /etc/nginx/nginx.conf
```

Workflow `DOMAIN` matches `server_name` in that file. Change nginx, `DOMAIN`, and DNS together. The Dockerfile stage named `production` is the runtime image stage, not the **main** tier.

## Workflow env

```yaml
on:
  push:
    branches: [ main, development ]

concurrency:
  group: deploy-${{ github.ref }}
  cancel-in-progress: false

env:
  SSH_HOST: ${{ github.ref == 'refs/heads/main' && secrets.SSH_HOST_MAIN || secrets.SSH_HOST_DEVELOPMENT }}
  SSH_USER: ${{ github.ref == 'refs/heads/main' && secrets.SSH_USER_MAIN || secrets.SSH_USER_DEVELOPMENT }}
  SSH_PRIVATE_KEY: ${{ github.ref == 'refs/heads/main' && secrets.SSH_PRIVATE_KEY_MAIN || secrets.SSH_PRIVATE_KEY_DEVELOPMENT }}
SSH_KNOWN_HOSTS: ${{ github.ref == 'refs/heads/main' && secrets.SSH_KNOWN_HOSTS_MAIN || secrets.SSH_KNOWN_HOSTS_DEVELOPMENT }}
  APP_DIR: /home/${{ github.ref == 'refs/heads/main' && secrets.SSH_USER_MAIN || secrets.SSH_USER_DEVELOPMENT }}/<app-dir>
  DOMAIN: ${{ github.ref == 'refs/heads/main' && '<main-host>' || '<dev-host>' }}
  APP_PORT: <port>
```

`SSH_KNOWN_HOSTS` is a workflow `env` alias. Do not create a GitHub secret with that name. Populate `SSH_KNOWN_HOSTS_*` with `ssh-keyscan -H <same host string as SSH_HOST_*>`.

| GitHub secret | Used when |
| --- | --- |
| `SSH_HOST_MAIN`, `SSH_USER_MAIN`, `SSH_PRIVATE_KEY_MAIN`, `SSH_KNOWN_HOSTS_MAIN` | `main` |
| `SSH_HOST_DEVELOPMENT`, `SSH_USER_DEVELOPMENT`, `SSH_PRIVATE_KEY_DEVELOPMENT`, `SSH_KNOWN_HOSTS_DEVELOPMENT` | `development` |
| `GHCR_PULL_TOKEN` | Host `podman login` on both branches |

`${{ secrets.GITHUB_TOKEN }}` pushes images in CI. `GHCR_PULL_TOKEN` is a classic PAT with `read:packages`, used only on the host to pull. Rotate it on a 90-day cadence ([Maintenance](#maintenance)).

**Example (sample-webhook):** `APP_DIR` ends in `/sample-webhook-app`, `DOMAIN` is `webhook.example.org` or `webhook.example.dev`, `APP_PORT` is `7443`. **Example (SamplePortal):** `/sample-portal-app`, `sample-portal.example.org` / `portal.example.dev`, port `14443`, `SSH_USER_MAIN=host-a`, `SSH_USER_DEVELOPMENT=host-b`.

`build-images` order:

1. Checkout with `fetch-depth: 0`.
2. Gitleaks ([Secret scanning with Gitleaks](#secret-scanning-with-gitleaks)).
3. `node scripts/enforce-minimum-package-age.js` before install.
4. `npm ci`, then `npm audit` ([Audit production dependencies](#audit-production-dependencies)).
5. Permission-map validation and repository tests.
6. Build and push with [SBOM and build provenance](#sbom-and-build-provenance), then [Trivy](#scan-pushed-images-with-trivy), then `test-and-deploy`.

`test-and-deploy` checks out `scripts/ensure-podman-linger.sh`, enables linger, creates host directories, logs into GHCR, pulls the SHA tag, recreates the pod, and runs an advisory health check ([Deployment-time API test suite](#deployment-time-api-test-suite)).

### Application directory (`APP_DIR`)

One workflow serves both branches. The deploy users often differ (`host-a` on main, `host-b` on development). Build `APP_DIR` from the same `SSH_USER_*` expression as `SSH_USER`. Usernames stay in GitHub secrets.

In a workflow, job, or step `env:` block, `${{ env.VAR }}` cannot refer to another key in that same block. This fails validation with `Unrecognized named-value: 'env'`:

```yaml
env:
  SSH_USER: ${{ github.ref == 'refs/heads/main' && secrets.SSH_USER_MAIN || secrets.SSH_USER_DEVELOPMENT }}
  APP_DIR: /home/${{ env.SSH_USER }}/<app-dir>
```

Repeat the secret expression, as in the workflow env above. **Example (SamplePortal):**

```yaml
env:
  SSH_USER: ${{ github.ref == 'refs/heads/main' && secrets.SSH_USER_MAIN || secrets.SSH_USER_DEVELOPMENT }}
  APP_DIR: /home/${{ github.ref == 'refs/heads/main' && secrets.SSH_USER_MAIN || secrets.SSH_USER_DEVELOPMENT }}/sample-portal-app
```

To avoid repeating the expression, set `APP_DIR` in a step after `env.SSH_USER` exists (`echo "APP_DIR=/home/${SSH_USER}/<app-dir>" >> "$GITHUB_ENV"`). Local scripts use `APP_DIR="${APP_DIR:-$HOME/<app-dir>}"`.

If `APP_DIR` names the wrong user, `mkdir` returns `Permission denied` on `/home/<wrong-user>` and `cd` then returns `No such file or directory` even when `~/sample-portal-app` exists for someone else.

## Host runtime: secrets and TLS certificates

Operators provision secrets and TLS on the host. Actions does not copy PEM files or secret values over SSH.

| Layer | Generic | Example (sample-webhook) | Example (SampleApi) |
| --- | --- | --- | --- |
| Git checkout | `<service>` repository | `sample-webhook-checkout` | `sample-api-checkout` |
| Host runtime | `~/<app-dir>/` | `~/sample-webhook-app/` | `~/sample-api-app/` |

`certs/`, `logs/`, `data/`, and `secrets/` exist only under `~/<app-dir>/`. Do not commit PEMs or `secrets.env` (`.gitignore`: `*.pem`, `secrets.env`).

```
~/<app-dir>/
├── certs/          # fullchain.pem, privkey.pem — mounted read-only
├── logs/           # mounted writable
├── data/           # mounted writable
├── nginx/          # reference only; the live config is in the image
└── secrets/
    └── secrets.env # --env-file; not a bind mount
```

| Directory | Mounted | Writable |
| --- | --- | --- |
| `certs/` | read-only | no |
| `logs/` | yes | yes |
| `data/` | yes | yes |
| `nginx/` | no | no |
| `secrets/` | no (`--env-file`) | no |

State a later request must see is stored on `data/` or another store every instance reads ([`coding-standard.md`](coding-standard.md#state-a-second-instance-must-see)).

| Item | CI | Operator on the host |
| --- | --- | --- |
| Images | GHCR pull | — |
| `config/{NODE_ENV}.json` | Baked into the image | — |
| `certs/*.pem` | `podman unshare` ownership each deploy | Issue and install first |
| `secrets/secrets.env` | — | Create |
| logind linger | `scripts/ensure-podman-linger.sh` each deploy | `sudo loginctl enable-linger <user>` if SSH cannot self-enable |

### TLS certificates

1. Point the hostname’s DNS at that environment’s host.
2. Issue a certificate (for example Let’s Encrypt) for that hostname.
3. Install `fullchain.pem` and `privkey.pem` in `~/<app-dir>/certs/`.
4. Align nginx `server_name`, workflow `DOMAIN`, and the certificate CN/SAN.
5. Before nginx starts, `podman unshare chown 101:101` on the PEMs, mode **600** on the private key, **644** on the chain, **711** on `certs/`. Details: [Rootless Podman, TLS, and env-file](#rootless-podman-tls-and-env-file).

On hosts that use a sibling ops repository:

   ```bash
cd /path/to/ops
sudo ./generate_letsencrypt_cert.sh <hostname> <contact-email>
sudo ./install-certs-to-apps.sh
./verify-certs-in-apps.sh
```

| Host directory | Certificate hostname | Reference |
| --- | --- | --- |
| `~/sample-webhook-app` | `webhook.example.dev` (development) / `webhook.example.org` (main) | Example (sample-webhook) |
| `~/sample-api-app` | `api-dev.example.dev` / `api.example.org` | Example (SampleApi) |

Further detail: the ops repository certificate guide.

### Runtime secrets (`secrets.env`)

1. Create `~/<app-dir>/secrets/secrets.env` on that environment’s host.
2. Runtime secrets only. Non-secret settings belong in `config/{NODE_ENV}.json` ([`configuration-standard.md`](configuration-standard.md#secrets-and-environment-variables)). One store per secret: that section is the rule. CI credentials stay in GitHub Actions secrets.
3. Map keys in `config/custom-environment-variables.json` so the API reads them with `config.get`.
4. Deploy with `podman run --env-file ~/<app-dir>/secrets/secrets.env`.
5. One line per `KEY=value`, including `*_JSON_B64` (`base64 -w0` on GNU).

| Path | Mode | Notes |
| --- | --- | --- |
| `~/<app-dir>/secrets/` | `750` | Workflow creates it. If the container user cannot traverse, use `755` ([Permission denied on secrets.env](#permission-denied-on-secretsenv)) |
| `secrets.env` | `644` | The API user must read it via `--env-file`. Avoid `640` `root:root` unless you have confirmed the container can read it |
| Private key | `600` after `podman unshare chown 101:101` | Before nginx starts |
| Certificate chain | `644` after the same `chown` | |

**Example (sample-webhook)** keys: `LOKI_BASIC_AUTH`, `NEAR_CREDENTIALS_JSON_B64`, `NEAR_RPC_URL`, `VAULT_ROLE_ID`, `VAULT_SECRET_ID`. Use development credentials on the development host and main credentials on the main host. The workflow never copies this file from GitHub.

### H. systemd linger (containers survive session logout)

Rootless Podman runs under `user@<uid>.service`. With `Linger=no`, the last login session ending stops `user@` and SIGTERMs every container (often exit code 0). `--restart=unless-stopped` does not help after the user manager is gone. Enable linger for the deploy user. This is host logind configuration. Dockerfiles cannot fix it.

  ```bash
loginctl enable-linger "$(whoami)"
  # or: sudo loginctl enable-linger <deploy-user>
loginctl show-user <deploy-user> -p Linger   # Linger=yes
```

Run [`scripts/ensure-podman-linger.sh`](../scripts/ensure-podman-linger.sh) over SSH before `podman pull`. **Example (sample-webhook)** and **Example (SampleApi)** call it from `deploy.yml` and from `scripts/deploy-local-podman.sh`. The script exits 0 when linger is already `yes`. Set `SKIP_LINGER=1` only for rootful Podman or another supervisor that does not use `user@`.

```yaml
- name: Checkout deploy scripts
  uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4.4.0
  with:
    ref: ${{ github.event.inputs.commit_sha || github.sha }}
    sparse-checkout: |
      scripts/ensure-podman-linger.sh

- name: Enable systemd linger for rootless Podman
  run: |
    ssh ${{ env.SSH_USER }}@${{ env.SSH_HOST }} "DEPLOY_USER=${{ env.SSH_USER }} bash -s" \
      < scripts/ensure-podman-linger.sh
```

A green deploy can still die later: the Actions SSH session ends, another session (an IDE, a manual SSH) keeps `user@` alive, and the last session’s close stops the pod. Symptoms and the restart command: [Containers exit after deploy with exit code 0](#containers-exit-after-deploy-with-exit-code-0-sigterm).

## Secret scanning with Gitleaks

[Gitleaks](https://github.com/gitleaks/gitleaks) scans git content for committed secrets. It is a blocking step in `build-images`, after checkout and before `npm ci` or image publish.

| Control | Role |
| --- | --- |
| Host `secrets/secrets.env` | Runtime secrets never in git |
| `.gitignore` | Keeps local material out of commits |
| `enforce-minimum-package-age.js` | Supply-chain freshness |
| Gitleaks | Secrets already in tracked files or history |

| Trigger | Scope |
| --- | --- |
| Push to `development` or `main` | Checked-out tree plus full history (`fetch-depth: 0`) |
| Pull request | Diff-only scan is enough. Any finding fails the job |
| Local pre-push | Same command as CI |

```yaml
- uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4.4.0
  with:
    fetch-depth: 0

- name: Secret scan (Gitleaks)
  uses: gitleaks/gitleaks-action@ff98106e4c7b2bc287b24eaf42907196329070c7 # v2.3.9
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

A non-zero exit fails `build-images` and stops `test-and-deploy`. No `continue-on-error: true`.

Commit `.gitleaks.toml` with narrow allowlists for documented non-secrets ([`configuration-standard.md`](configuration-standard.md)). Do not allowlist a real credential. Rotate it and remove it from history. Do not commit `.gitleaksignore` entries for real credentials.

Gitleaks does not read host `secrets.env`, does not check Actions secret scope, and does not replace the package-age or TLS checks.

**Example (sample-id-api):** add the step and `.gitleaks.toml` in `build-images` when adopting this standard.

### Minimum package age

`node scripts/enforce-minimum-package-age.js` runs before `npm ci`, image build, and publish. A non-zero exit stops the workflow. Do not rely on an npm lifecycle hook or a Dockerfile `RUN` to be the only copy of this gate.

## Adoption checklist (score Aligned vs Partial)

**Aligned** means every must is present and fails the job on violation. **Partial** means a must is missing or non-blocking. **Gap** means Gitleaks or the minimum-age gate is absent on a containerized API.

| # | Must | Evidence |
| --- | --- | --- |
| 1 | `.gitleaks.toml` at repo root (narrow allowlists only) | File present; reviewed allowlist entries |
| 2 | Gitleaks step after checkout (`fetch-depth: 0`) and before `npm ci` / image build | `deploy.yml` step order |
| 3 | Gitleaks failure is blocking | No `continue-on-error: true` on the scan |
| 4 | Minimum package age gate before install/publish | `enforce-minimum-package-age.js` or `.sh` in `build-images` |
| 5 | Deploy pulls GHCR images by immutable SHA tag | `test-and-deploy` uses `${{ github.sha }}` (not `:latest` alone) |
| 6 | Host secrets via `--env-file` / mapped env, not workflow `-e` for runtime secrets | Deploy SSH script |
| 7 | Linger enabled for the rootless Podman deploy user | `ensure-podman-linger.sh` (or equivalent) |
| 8 | Slim / pinned runtime images ([Production container images](#production-container-images-slim-node-runtimes)) | Digest-pinned `FROM`; npm stripped from the API runtime stage |
| 9 | SBOM + provenance on image push ([SBOM and build provenance](#sbom-and-build-provenance)) | `sbom: true`, `provenance: mode=max`, attestation permissions |
| 10 | Every `uses:` is a full commit SHA with a version comment ([Pin third-party actions](#pin-third-party-actions)) | No floating `@v4` / `@v2` |
| 11 | `npm audit --omit=dev` fails the job at **high** or stricter before image push | Audit step after `npm ci` |
| 12 | Trivy scans each image just pushed; **CRITICAL** and **HIGH** with a fix fail the job before deploy | Trivy step in `build-images`, `exit-code: 1` |
| 13 | One deploy per branch at a time | `concurrency.group: deploy-${{ github.ref }}` |
| 14 | `actions/setup-node` `node-version` matches the digest-pinned `FROM` | Today `22.23.4` ([Production container images](#production-container-images-slim-node-runtimes)) |
| 15 | A `:latest` tag is published only from `main`. Deploy still pulls the SHA | Tag step |
| 16 | A `pull_request` run verifies install, audit, tests, and build, and does not SSH or push images | Separate job from `test-and-deploy` |

## Deployment-time API test suite

When the API test suite runs inside the API container after deploy, the workflow’s HTTPS health check stays non-blocking. The runner often cannot reach the host TLS endpoint even when the pod is healthy.

| Concern | Required behavior |
| --- | --- |
| Health check step | `continue-on-error: true`; exit 0 after a warning when the probe fails |
| Failed health check | Does not fail `test-and-deploy`, roll back, or stop the job |
| Test suite | Runs after the new API container starts, whether or not the runner reached `https://${DOMAIN}:${APP_PORT}/health` |
| Test outcomes | Logged only. They do not fail the workflow or roll back the deploy |

Treat a red health-check step as a signal to read `podman logs <app-container-name>` on the host. Suite rules: [`test-constitution.md`](test-constitution.md).

## SBOM and build provenance

On `build-images`, grant `contents: read`, `packages: write`, `id-token: write`, and `attestations: write`. Each pushing `docker/build-push-action` sets `provenance: mode=max` and `sbom: true`. Confirm attestation artifacts on the GHCR package after the first publish.

```yaml
permissions:
  contents: read
  packages: write
  id-token: write
  attestations: write

# inside each build-push step:
with:
  push: true
  provenance: mode=max
  sbom: true
  tags: |
    ${{ env.REGISTRY }}/${{ env.APP_IMAGE_NAME }}:${{ github.sha }}
```

**Reference (SampleApi):** `deploy.yml` sets both flags on the API and nginx pushes. Deploy still pulls only the SHA tag.

## Supply-chain and workflow gates

These sit beside Gitleaks, minimum package age, and SBOM. Lint, typecheck, and test jobs use the read-only token and the history gates in [`coding-standard.md`](coding-standard.md#code-workflow-gates).

### Pin third-party actions

Every `uses:` value is a 40-character commit SHA plus a trailing version comment (`# v4.4.0`). A floating tag moves without a commit in the service repo. Bump the SHA and the comment together.

**Reference (sample-id-api):** checkout `11d5960a326750d5838078e36cf38b85af677262` (`v4.4.0`), setup-node `49933ea5288caeca8642d1e84afbd3f7d6820020` (`v4.4.0`), Gitleaks `ff98106e4c7b2bc287b24eaf42907196329070c7` (`v2.3.9`), build-push `10e90e3645eae34f1e60eeb005ba3a3d33f178e8` (`v6.19.2`). **Reference (SamplePortal):** Buildx, GHCR login, Trivy, and the SSH key action are pinned the same way.

Open a weekly Dependabot update for `package-ecosystem: github-actions` so each SHA bump is its own pull request. Cap open pull requests (the reference uses 5).

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
    open-pull-requests-limit: 5
```

**Reference (sample-play-api):** `.github/dependabot.yml`.

`actions/setup-node` `node-version` is the patch in the digest-pinned `FROM` (today `22.23.4`).

### One deploy at a time

```yaml
concurrency:
  group: deploy-${{ github.ref }}
  cancel-in-progress: false
```

`cancel-in-progress: false` lets the running SSH deploy finish. **Reference (mintroot-idc):** `group: deploy-mintroot-${{ github.ref }}` with `false`. **Reference (SamplePortal):** `cancel-in-progress: true`, which aborts the in-flight run. That `true` is a gap until the workflow is edited.

### Audit production dependencies

After `npm ci` and before image push:

```yaml
- name: Audit production dependencies
  run: npm audit --omit=dev --audit-level=high
```

**high** is the minimum failing level. **Reference (SampleApi):** `--audit-level=high`. **Reference (SamplePortal):** `--audit-level=moderate`, which is the level to use when the tree is clean. A job that fails only on `critical` is partial: name the high advisories in the service `TODO.md` and keep a failing level. **Reference (sample-mint-api):** critical fails the PR `verify` job; high is a warning until the wallet-selector upgrade.

### Scan pushed images with Trivy

After each push and before `test-and-deploy`:

```yaml
- name: Trivy scan API image
  uses: aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25 # v0.36.0
  env:
    TRIVY_USERNAME: ${{ github.actor }}
    TRIVY_PASSWORD: ${{ secrets.GITHUB_TOKEN }}
  with:
    image-ref: ${{ env.REGISTRY }}/${{ env.APP_IMAGE_NAME }}:${{ github.sha }}
    severity: CRITICAL,HIGH
    exit-code: "1"
    ignore-unfixed: true
```

Scan the nginx image the same way. `ignore-unfixed: true` fails the deploy when a fix exists. Unfixed findings stay on the weekly infra scan (`container-vulnerability-scan.yml`), which does not set `ignore-unfixed`. **Reference (SamplePortal)** and **Reference (SampleApi):** this severity and exit code.

Pass a GitHub Actions cache into Buildx (`cache-from: type=gha`, `cache-to: type=gha,mode=max`). The image still follows the pinned Dockerfile and lockfile. **Reference (SamplePortal, SampleApi).**

### Image tags

Push `${{ github.sha }}` on every branch that deploys. Add `:latest` only when `github.ref` is `refs/heads/main`. Deploy pulls the SHA tag. **Reference (sample-mint-api):** the tag step emits `:latest` only for `main`.

### Pull request verification

```yaml
verify:
  if: github.event_name == 'pull_request'
build-images:
  if: github.event_name != 'pull_request'
```

`verify` checks out the PR and runs the minimum-age gate, `npm ci`, `npm audit`, repository tests, and the production build. It does not log in to GHCR and does not SSH. If the repo has a lint or typecheck task, this job runs it. **Reference (sample-mint-api):** `test:fees`, `test:mint-args-golden`, and `npm run build`. **Reference (sample-plugin):** `ci.yml` runs `bun run check` and `bun run typecheck` after `bun install --frozen-lockfile`.

### Libraries published to npm

`npm publish --provenance --access public` records the commit that built the package. Install with `npm ci` or `bun install --frozen-lockfile`. **Reference (sample-plugin):** `release-please.yml`.

## Unused direct dependencies

Unused functions, constants, files, and exports are removed under [`coding-standard.md`](coding-standard.md#unused-code). This section is the image rule for npm packages.

`build-images` runs `npm ci`. API Dockerfiles run `npm ci --omit=dev`, so every direct `dependencies` entry is copied into the runtime image. SPA builder stages install `devDependencies` as well. Remove a direct dependency when this service never resolves it.

Confirm the name is absent from all of the following before removing it:

1. Application, test, and script sources (`require`, `import`, and dynamic `import()`), including vendored trees loaded by path.
2. `package.json` `scripts` and `alias`, plus bundler config (Parcel alias, `.postcssrc`, Tailwind, Vite).
3. `.github/workflows/deploy.yml`, `deploy.sh` when present, and Dockerfiles (`CMD`, `RUN`, and copied CLIs such as `serve`).
4. Peer dependencies and dynamic imports of libraries this service loads. For `@example/auth-be`, keep peers `borsh`, `bs58`, `config`, `express`, `express-rate-limit`, `express-session`, `node-vault`, and `winston`, and keep `jose` and `tweetnacl-util` because the SDK loads them. Framework peers (Expo Router, Reanimated, `zod-to-json-schema`) stay for the same reason.
5. Exact version pins. When the name exists only to force a floor (for example `qs` at `6.16.1`), move that floor to `overrides` instead of deleting it.

A Node builtin import such as `import { fileURLToPath } from "url"` or a `process.env` read does not use the npm packages `url` and `process`.

Refresh the lockfile in the same change with `npm uninstall <name>` (`-D` for devDependencies). Commit `package.json` and `package-lock.json` together. When both **main** and **development** exist, land the same removal on each branch.

**Reference (SampleApi, SamplePortal):** removed `base64-url`, `express-throttle`, `tldts`, and `winston-daily-rotate-file`. Kept `base64url` (routes require it) and `winston` plus `winston-loki` (`src/app.js` builds those transports).

**Reference (sample-play):** removed `winston-daily-rotate-file`. `nodemon` stays because `npm start` invokes it.

**Reference (sample-spa):** removed devDependencies that are neither in the Parcel `alias` map nor loaded by `src/.postcssrc`: `autoprefixer`, `os-browserify`, `string_decoder`, `vm-browserify`, `process`, `url`, `util`. Kept the aliased polyfills (`buffer`, `crypto-browserify`, `https-browserify`, `stream-browserify`, `stream-http`) and `postcss`. Kept `serve` because [`react.Dockerfile`](`react.Dockerfile` in the SPA repository) runs `./node_modules/.bin/serve`.

**Reference (A2A plugin):** removed `@types/ws`. Kept `zod` because `zod-to-json-schema` declares it as a peer.

## Production container images: slim Node runtimes

Ship the runtime image with `node`, the app tree, and runtime `node_modules` only. Official `node:*-alpine` includes npm, npx, and often yarn. Trivy reports HIGH findings on that tooling (`glob`, `tar`, `cross-spawn`, `minimatch`) even when `app/node_modules` is clean.

Weekly host scans live in a sibling ops repository (`scan-containers-vulnerabilities-weekly.sh`, `container-vulnerability-scan.yml`). Rebuild and redeploy after a Dockerfile change so the GHCR tag matches.

| Trivy symptom | Cause | What to do |
| --- | --- | --- |
| `Node.js (node-pkg)` lists `cross-spawn`, `glob`, `tar` | Bundled npm | Remove npm from the runtime stage |
| `app/node_modules` clean, aggregate block still HIGH | Scanner rolls up npm’s tree | Fix the image, not only the lockfile |
| `serve` or npm in an SPA image | Global static server in the final stage | Serve `dist/` from nginx |
| Extra packages under `app/node_modules` | Unused direct dependency | [Unused direct dependencies](#unused-direct-dependencies) |

### API images

Multi-stage build. The Dockerfile stage is named `production`. That is the runtime stage, not the **main** tier.

| Stage | Base | Actions |
| --- | --- | --- |
| **builder** | Pinned `node:<patch>-alpine@sha256:…` | `npm ci` (or `npm ci --omit=dev` when nothing compiles) |
| **production** | The same pin | apk upgrade, OpenSSL floor, `tini`, non-root user, copy from builder, delete npm and npx, `CMD ["node", "src/app.js"]` |

Alpine OpenSSL (`libcrypto3` / `libssl3`) is not Node’s bundled OpenSSL. The apk floor clears Alpine scanner hits. Node’s OpenSSL moves only when the base pin moves. Node 20 has no fix for CVE-2026-111497. `22.23.4` is the fixed 22.x line.

```dockerfile
RUN apk update && apk upgrade --no-cache \
 && apk add --no-cache tini 'libcrypto3>=3.5.8-r0' 'libssl3>=3.5.8-r0'
```

Raise that floor only with a deliberate rebuild. Historical record: [`node-alpine-cve-patch-plan.md`](node-alpine-cve-patch-plan.md).

Floating tags (`node:20-alpine`, `nginx:alpine`, `latest`) are not pins. Every Node and nginx `FROM` is a patch tag plus the multi-arch index digest.

| Image | Pin |
| --- | --- |
| Node (API and SPA builder) | `node:22.23.4-alpine@sha256:fe4f6d74e20370acb04ad889077d14d0f64a9c8ea6a42bc60cddf1e844699914` |
| Nginx | `nginx:1.31.7-alpine@sha256:…` (resolve the current index digest when bumping) |

Resolve the Hub index digest, not only the local platform manifest. Use the same `FROM` on builder and runtime. Bump on a rebuild schedule and smoke-test **development** and **main**. Prefer `npm ci`. Install `tini` from apk. Do not download a static `/tini` binary.

**Reference (SampleApi):** [`api.Dockerfile`](../api.Dockerfile) and [`nginx.Dockerfile`](../nginx.Dockerfile). Refresh the digests in those files when bumping. Do not treat the sha256 values as permanent.

```dockerfile
# Node 20 has no CVE-2026-111497 fix. 22.23.4 is the fixed 22.x line.
FROM node:22.23.4-alpine@sha256:fe4f6d74e20370acb04ad889077d14d0f64a9c8ea6a42bc60cddf1e844699914 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY . .

FROM node:22.23.4-alpine@sha256:fe4f6d74e20370acb04ad889077d14d0f64a9c8ea6a42bc60cddf1e844699914 AS production
RUN apk update && apk upgrade --no-cache \
    && apk add --no-cache tini 'libcrypto3>=3.5.8-r0' 'libssl3>=3.5.8-r0' \
    && adduser -D -H -s /sbin/nologin nodeuser \
    && rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx
WORKDIR /app
COPY --from=builder --chown=nodeuser:nodeuser /app ./
USER nodeuser
EXPOSE 8080
ENTRYPOINT ["/sbin/tini", "--"]
CMD ["node", "src/app.js"]
```

```dockerfile
FROM docker.io/nginx:1.31.7-alpine@sha256:892bb2152464f0c5d8972593a5f5afaf8054552580b699d95f8ff4af08c2d33d
ARG NODE_ENV=main
# openssl floor, COPY nginx/nginx.${NODE_ENV}.conf, non-root USER nginx
```

**Example (SamplePortal)** and **Example (sample-webhook)** historically used one floating `FROM node:20-alpine` and left npm in the image. Port them to the two-stage pin above.

### Lockfile overrides

Set these in `package.json` `overrides` and refresh the lockfile when the scanner hits them:

| Package | Floor | Note |
| --- | --- | --- |
| `path-to-regexp` | `0.1.13` | Express 4. On Express 5 / 8.x use `>=8.4.0`. Do not force `0.1.13` onto an 8.x tree |
| `hono` | `>=4.12.34` | Where `@hono/*` is present, often via `@modelcontextprotocol/sdk` |
| `tar` | `>=7.5.19` | App lockfile only. An override does not clear the image finding while npm remains in the runtime stage |

### Static SPAs

Build in a pinned Node stage. Serve `dist/` from the nginx sidecar. Do not `npm install -g serve` in the runtime image.

**Example (sample-spa):** [`react.Dockerfile`](`react.Dockerfile` in the SPA repository) still runs `npm ci --omit=dev` and `npm install -g serve` in the runtime stage. Move Node to the builder and serve through nginx. Frontend env selection: [`frontend-branch-env-migration.md`](frontend-branch-env-migration.md).

Do not use `gcr.io/distroless/nodejs20-debian12` (no CVE-2026-111497 fix). A distroless Node 22 or 24 image has no shell and no npm. Use it when the app needs only `node` and compiled assets and you accept the harder debug path.

| Check | Pass when |
| --- | --- |
| Runtime stage | No `/usr/local/lib/node_modules/npm` |
| API `CMD` | `node` and the entry file, not `npm start` |
| SPA runtime | No `serve`, no global npm |
| `FROM` | Patch tag plus `@sha256:` on Node and nginx. Builder and runtime share the Node pin |
| After the bump | Image pushed and deployed so the running tag matches the Dockerfile |

| Symptom | Check |
| --- | --- |
| Trivy clean on `app/node_modules`, noisy `Node.js (node-pkg)` | Remove npm from the runtime stage |
| Works locally via `npm start`, fails in the container | `CMD` must be `node` plus the entry file |
| Native module fails after slimming | Compile in the builder and copy `node_modules` |

## Startup configuration logging (requirements)

The validation event, redacted snapshot, `source`, and `PRESENT-REDACTED` / `ABSENT` rules are in [`configuration-standard.md`](configuration-standard.md#resolved-startup-snapshot-required).

```bash
podman logs <api-container> 2>&1 | rg 'Running startup checks|Configuration validation passed|Resolved configuration at startup'
```

Validation is immediate. The resolved snapshot follows listen (and any configured delay).

## Troubleshooting

### Minimum package age gate fails

`[minimum-package-age] Install blocked` or `Failed to evaluate` means a resolved version is newer than the policy window, or npm metadata could not be read. Wait for the window, pin an older approved version, or add a deliberate exception in `scripts/enforce-minimum-package-age.js`. Do not skip the step in `deploy.yml`.

### Gitleaks secret scan fails

`leaks detected` means a rule matched a tracked file or, with full history, an old commit. Remove the value, move it to host `secrets/secrets.env`, and rotate it. Allowlist only a confirmed false positive in `.gitleaks.toml`. Do not disable the step.

### Deploy job fails

Confirm `GHCR_PULL_TOKEN`, the SSH key, and that the SHA tag exists in GHCR. `Permission denied` on `mkdir /home/...` followed by `No such file or directory` means `APP_DIR` does not match `SSH_USER_*` ([Application directory (`APP_DIR`)](#application-directory-app_dir)). `Unrecognized named-value: 'env'` means `APP_DIR` used `${{ env.SSH_USER }}` inside the same `env:` block.

### Permission denied on secrets.env

The container user cannot read the file or traverse the directory. `chmod 755 ~/<app-dir>/secrets` and `chmod 644 ~/<app-dir>/secrets/secrets.env`. Mode `750` is the default when the deploy user’s containers can already traverse it.

### Containers exit after deploy with exit code 0 (SIGTERM)

`podman ps -a` shows **Exited (0)**, API logs contain `Shutting down gracefully` / `SIGTERM`, and nothing listens on `<APP_PORT>`. The process is required to stop accepting work and exit on `SIGTERM` ([`coding-standard.md`](coding-standard.md#shutdown)). Logout is not that stop: enable [linger](#h-systemd-linger-containers-survive-session-logout), then `podman pod start <service>-pod`.

### Health checks

A non-empty body is not success. Nginx can return a 502 HTML page while the API is still starting. Treat `/health` as healthy only when the body matches the expected payload (for example it contains `healthy`). The workflow probe is advisory ([Deployment-time API test suite](#deployment-time-api-test-suite)). The first requests after start may 502 until RPC and SDK init finish. The workflow tries at most 5 times, 5 seconds apart.

Wrong `NODE_ENV`, a missing `config/{NODE_ENV}.json` on the built branch, or a missing host `secrets.env` shows up as configuration that never applied. The workflow sets `NODE_ENV` to `development` or `main`. See [`configuration-standard.md`](configuration-standard.md).

### Rootless Podman, TLS, and env-file

The deploy user runs rootless Podman. The nginx image runs as uid **101**. TLS is terminated in the nginx sidecar. PEMs are bind-mounted from `~/<app-dir>/certs/`.

**Credential blobs.** Any large `KEY=value` passed with `--env-file` is one line. A wrapped `NEAR_CREDENTIALS_JSON_B64` makes the API log `Unterminated string in JSON`. Encode with `base64 -w0`.

**No host group named `nginx`.** `chgrp nginx` fails on RHEL-style hosts. `podman unshare chown 101:101` on the PEMs matches container uid 101. Host `ls` may show a subordinate id such as `524388`.

**Modes.** After that `chown`, private keys are `600`, the chain is `644`, and `certs/` is `711` (or `755`). Apply this in the workflow before nginx starts. **Example (sample-webhook):** `deploy.yml` and [`scripts/deploy-local-podman.sh`](../scripts/deploy-local-podman.sh). **Example (SampleApi):** the same steps under `~/sample-api-app`.

`nginx: [emerg] cannot load certificate key ".../privkey.pem": Permission denied` is fixed with that `chown` and mode, not with a host `nginx` group.

**Log directory chmod.** An earlier `podman unshare chown` can leave `logs/` owned by a subordinate uid so a later `chmod` prints `Operation not permitted`. If the pod is **Running** and `/health` succeeds, the message is noise.

**Local loop.** `./scripts/deploy-local-podman.sh` builds on the deploy host with the same pod and volume flags (`--skip-build`, `TARGET=main`). It does not replace the GHCR path for a real deploy.

## Maintenance

Rotate `GHCR_PULL_TOKEN`: create a new `read:packages` PAT, update the Actions secret, revoke the old token, and confirm the next deploy pulls.

Prune host images older than 30 days with `podman image prune -a --filter until=720h`, or set a GHCR retention policy.
