# Frontend Branch Env Migration

**Created:** 2026-05-18  
**Last reviewed:** 2026-10-27

**Related:** [`configuration-standard.md`](configuration-standard.md#portable-rules-every-surface) — one reader, validation, and a log of the effective public configuration. [`logging-standard.md`](logging-standard.md#other-surfaces) — one frontend logger and `LOG_LEVEL` in these env files. [`coding-standard.md`](coding-standard.md) — names, single implementation, unused code, and tests. Image and action pins: [`cicd-deployment-standard.md`](cicd-deployment-standard.md#production-container-images-slim-node-runtimes).

React/Parcel frontends that deploy from both `development` and `main` keep public build values in branch env files. A `development` build calls development APIs (for example `https://api.example.dev:8443`). A `main` build calls main-tier APIs (for example `https://api.example.com:8443`). Do not track a single `.env`. A local `.env` must not override the branch file selected inside Docker. Do not log form values or private keys such as `base58spprivateKey`.

## Env Files

Replace the single tracked `.env` with checked-in, non-secret branch files:

```text
.env.development
.env.main
```

Keep only public frontend build values in these files. In Create React App/Parcel style frontends, every `REACT_APP_*` value is bundled into the browser and must not be treated as a secret.

Example difference:

```dotenv
# .env.development
REACT_APP_SIGNAPIENDPOINT="https://api.example.dev:8443"
```

```dotenv
# .env.main
REACT_APP_SIGNAPIENDPOINT="https://api.example.com:8443"
```

Remove the tracked `.env` file. Keep `.env` ignored so local development can still copy one of the branch files:

```bash
cp .env.development .env
npm run build
```

## Git Ignore And Docker Ignore

Keep local env files ignored:

```gitignore
.env
.env.local
.env.development.local
.env.main.local
```

Allow the branch env files into the Docker build context, while excluding local `.env`:

```dockerignore
.env
.env.local
.env.*
!.env.development
!.env.main
!.env.example
```

## GitHub Actions

Derive `NODE_ENV` from the branch and copy the selected env before the frontend build:

```yaml
env:
  NODE_ENV: ${{ github.ref == 'refs/heads/main' && 'main' || 'development' }}

steps:
  - name: Install and build
    run: |
      cp ".env.${NODE_ENV}" .env
      npm ci
      npm run build
```

Pass the same `NODE_ENV` into the app image build:

```yaml
- name: Build and push app image
  uses: docker/build-push-action@10e90e3645eae34f1e60eeb005ba3a3d33f178e8 # v6.19.2
  with:
    context: .
    file: ./react.Dockerfile
    push: true
    build-args: |
      NODE_ENV=${{ env.NODE_ENV }}
```

## React Dockerfile

Make the app image select the branch env during the image build:

```dockerfile
FROM node:22.23.4-alpine@sha256:fe4f6d74e20370acb04ad889077d14d0f64a9c8ea6a42bc60cddf1e844699914 AS builder
WORKDIR /app
ARG NODE_ENV=development

COPY package*.json ./
COPY scripts ./scripts
COPY .env.development .env.main ./
RUN npm ci

COPY . .
RUN cp ".env.${NODE_ENV}" .env && npm run build
```

Copying `.env` immediately before `npm run build` ensures any later `COPY . .` does not accidentally override the selected branch config.

## Local Deploy Scripts

If a local deploy script mirrors CI, it should use the same branch target:

```bash
cp ".env.${NODE_ENV}" .env
npm ci
npm run build

podman build -f react.Dockerfile \
  --build-arg "NODE_ENV=${NODE_ENV}" \
  -t "$APP_IMAGE_LOCAL" \
  "$REPO_ROOT"
```

## Helper Scripts

Any script that mutates frontend env values should stop writing only `.env`. Prefer either:

- update both `.env.development` and `.env.main` by default, or
- accept a target argument such as `development` or `main`.

For example:

```bash
node scripts/update-permissioned-routes.js all
node scripts/update-permissioned-routes.js development
node scripts/update-permissioned-routes.js main
```

## Effective configuration at build

The build logs the tier file it copied (`.env.development` or `.env.main`) and each public key with its value and `source` (`tier file`). These files hold only public values, so the log shows real values. Include `LOG_LEVEL` (`debug` on development, `info` on main) so detail can be raised by editing the tier file and rebuilding. No reference frontend in this repo emits that build log yet. Record that gap in the service `TODO.md`.

Validate required public keys before `npm run build` finishes. A missing required key fails the build.

Application code reads frontend settings through one module. Screens do not read `process.env` on their own.

## Sensitive Logging Cleanup

Remove form-level debug logging that dumps full values:

```javascript
console.log("Form values being submitted:", values);
console.log("JSON string being validated:", JSON.stringify(values, null, 2));
console.log("Validating values:", JSON.stringify(values, null, 2));
```

Also remove schema test helpers that log every field value. These can expose private keys during validation, including values such as `base58spprivateKey`.

If a private key has already appeared in browser logs, treat it as exposed and rotate it.

## Verification Checklist

- `development` build includes the development API endpoint.
- `main` build includes the main-tier API endpoint.
- `npm run build` succeeds after `cp .env.development .env`.
- `npm run build` succeeds after `cp .env.main .env`.
- No tracked `.env` remains.
- Local `.env` is ignored and not included in the Docker context.
- No console logs print private keys or full form payloads.
- The build log names the tier file and each public key, value, and `source`, including `LOG_LEVEL`.
- A missing required public key fails the build.
- Runtime logs go through one frontend logger ([`logging-standard.md`](logging-standard.md#other-surfaces)).
