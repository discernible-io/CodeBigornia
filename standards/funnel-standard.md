# Funnel standard

**Created:** 2026-09-21  
**Last reviewed:** 2026-10-27

Cookieless enrollment / activation funnel instrumentation for SampleProduct and sibling surfaces. Chart **product steps**, not hosts. Join across hops with `tokenIdHash` / `accountId` (and optional `funnel_id` only before a Passport exists)—**not cookies**.

**Related:** [`logging-standard.md`](logging-standard.md) (structured `infoWithContext` / Loki), [`vocabulary-standard.md`](vocabulary-standard.md) (`result` and deployment tiers). Channel and growth narrative lives in the home-API repo’s `content/developer-growth-plan.md` (metric targets only). When that plan disagrees with this file on emit contract, privacy, or LogQL, this file wins.

## Goals

- Make **land → mint → verify → play → complete** measurable as adjacent step ratios.
- Keep attribution privacy-safe: query string, JSON body, and headers only.
- Emit the same `funnel.*` event names into the **same Loki tenant** from every surface.

## Scope

Applies to:

- Home API funnel emitters (`src/lib/funnel.js` in the home-API service)
- Purchase and verify SPAs that forward attribution and emit `funnel.land` via cookieless `GET /api/funnel/land` (sample-spa `funnelAttribution.js`; purchase and verify origins still need home-API CORS, tracked in the service `TODO.md`)
- Sibling products that emit `funnel.play` / `funnel.complete` (for example Play Surface)—BE emits `funnel.play` on join/sit paths; `funnel.complete` still sparse / confirm Loki tenant alignment
- Optional marketing lands (for example `www.example.org`) that preserve UTMs on CTAs

Does **not** require browser analytics SDKs for stitching. Plausible / gtag (or similar) are optional on marketing or game sites only when cookieless or behind an explicit consent gate—and are **not** substitutes for `funnel.*` ladder events.

## Privacy / cookies (hard rule)

Do **not** plant cookies, cookie-sync pixels, or cookie-like identifiers (`document.cookie`, `localStorage` / `sessionStorage` visitor ids) for funnel stitching without prior user permission on that surface.

| Allowed | Forbidden for stitching |
| --- | --- |
| Query params (`utm_*`, `funnel_id` / `vid`) | `Set-Cookie` / `document.cookie` visitor ids |
| JSON body fields on mint / verify / login | `localStorage` / `sessionStorage` visitor ids |
| Headers `X-Campaign-*` / `X-Utm-*` / `X-Funnel-Id` (when CORS allowlist permits) | Cookie-sync pixels, third-party ID graphs |
| In-memory attribution for the current page lifetime | Persisting `funnel_id` in a cookie “for convenience” |

No cookie consent banner is required when the surface plants **zero** stitching cookies.

Surfaces that still store `funnel_id` or UTMs in `sessionStorage` record that gap in the service `TODO.md`. Plausible and gtag are not `funnel.*` evidence.

## Product step ladder

Primary conversion ladder to chart:

`land` → `mint_success` → `verify` (or `identity_confirmed`) → `play` → `complete`

| Step | Event | Typical emit site |
| --- | --- | --- |
| **land** | `funnel.land` (SPA / marketing) · `funnel.discovery` (API, `step=land`) | Purchase + verify SPAs (`emitFunnelLandOnce` → `GET /api/funnel/land`), sample-play FE, homepage · home API `GET /`, `/.well-known/*`, optional `GET\|POST /api/funnel/land` (not on game API) |
| **mint** | `funnel.mint_attempt` / `funnel.mint_success` / `funnel.mint_failed` | Home API `POST /api/signclient` · purchase UI forwards UTMs |
| **verify** | `funnel.verify_result` | Home API `POST /api/identity/verify` (server-side) · verify UI forwards UTMs in body/query via `funnelAttribution.js` |
| **play** | `funnel.play` | Play Surface first cradle sit / successful join / skill arm (`sample-play-api` emits into the same Loki tenant as the home API) |
| **complete** | `funnel.complete` | Play Surface eligible finish (define “eligible completer” at the emit site). Confirm the emit site in that service’s `TODO.md` |

Supporting (not ladder rungs—keep for diagnostics; chart ladder on `step`): `funnel.mcp_resource`, `funnel.login_challenge`, `funnel.login_result`, `funnel.identity_confirmed`.

Guard against distraction: the largest known product leak is **mint → play**, not cross-domain cookie gaps. If Play Surface BE does not emit `funnel.play` / `funnel.complete` into the **same Loki tenant**, that gap is the largest ladder hole—larger than purchase land or CORS allowlist misses.

### Domain is metadata

Every emit carries `domain` as **where the event was emitted** (for example `purchase.example.com`, `verify.example.com`, `api.example.com`, `api.play.example.com`). Manage conversion by **`step`**, not by host. Use `step × domain` only to see which surface fires each rung.

## Required fields on every emit

Minimum structured fields (drop null / empty before log):

| Field | Required | Notes |
| --- | --- | --- |
| `funnel` | yes | Always `true` |
| `event` | yes | Canonical name, for example `funnel.land` |
| `step` | yes on ladder rungs | `land` \| `mint` \| `verify` \| `play` \| `complete` |
| `domain` | yes | Emitting surface host |
| `result` | yes when applicable | `success`, `failure`, `error`, or `source_error` ([`vocabulary-standard.md`](vocabulary-standard.md)). `funnel.mint_attempt` is an event name, not a `result` |
| `path` / `uri` | when known | Request path or MCP uri |
| `tokenIdHash` | after mint when token id known | Hash only—never log raw Passport / facial token ids in funnel fields |
| `accountId` | when known | NEAR account from body keys the home API already accepts |
| `funnel_id` | optional pre-mint | Opaque ULID/UUID hop stitch; drop reliance after `mint_success` |
| `utm_source` … `utm_term` | when present | Forward inbound attribution |
| `requestId` | when available | Correlate within a hop |
| `errorCode` | on failures | For *why* drop-off analysis |
| `durationMs` | optional | Operation timing |

Log message shape for Loki searchability: prefer `funnel:<event>` (for example `funnel:funnel.land`) via `logger.infoWithContext`, with the fields above in context. Align with [`logging-standard.md`](logging-standard.md).

## Attribution

### UTM keys

Forward consistently on every paid and owned funnel link (land → purchase → enroll) and on mint / verify / login requests:

```text
?utm_source=<channel>&utm_medium=<paid|email|social>&utm_campaign=<kit-slug>&utm_content=<creative-variant>
```

Optional pre-Passport stitch (still not a cookie):

```text
&funnel_id=<opaque-id>
```

(`funnel_id` alias `vid` on inbound query/body only—normalize to `funnel_id` in logs.)

| Parameter | Examples |
| --- | --- |
| `utm_source` | `newsletter-latent-space`, `reddit`, `substack`, `devto`, `telegram`, `discord`, `x`, `linkedin` |
| `utm_medium` | `paid`, `email`, `social`, `organic` |
| `utm_campaign` | `verify-before-execute`, `onboarding-agent`, `agent-hive`, `passport-vs-secrets`, `wave_a` |
| `utm_content` | `hook-a`, `thread-3`, `sponsor-cta`, `purchase-cta` |
| `funnel_id` | opaque ULID/UUID minted at land; drop after `mint_success` when `tokenIdHash` exists |

### Landing pages by funnel step

| Step | URL |
| --- | --- |
| land | https://www.example.org or https://play.example.com/enroll |
| mint | https://purchase.example.com → `POST https://api.example.com/api/signclient` |
| verify | https://verify.example.com / `POST /api/identity/verify` |
| play / complete | https://play.example.com/enroll → https://api.play.example.com |

### How surfaces may send attribution

Home API collectors accept attribution from, in practice:

1. Query string
2. JSON body fields (`utm_*`, `funnel_id` / `vid`)
3. Headers: `X-Campaign-*`, `X-Utm-*`, `X-Funnel-Id` (and `X-Visitor-Id` as `funnel_id` alias)

SPA browser clients must only send custom headers when the API CORS allowlist includes them. Prefer **JSON body** (and query on GET beacons) when headers would break preflight.

**Live CORS:** Home-API nginx (main + development) allowlists `www.example.org`, `example.org`, `play.example.com`, and `www.play.example.com`, and Allow-Headers includes funnel attribution headers. Marketing lands can beacon successfully. **Purchase / verify SPA origins** (`purchase.example.com`, `verify.example.com`) still need ACAO on the home-API edge for browser `GET /api/funnel/land`—that nginx change lives in the home-API repo, not sample-spa. Prefer query/body when a surface cannot rely on the allowlist yet.

### Account id body keys (mint / login)

When forwarding NEAR account id, use a field the home API already resolves, for example:

`accountid` · `account_id` · `accountId` · `owneraccount_id` · `owner_id` · `implicit_account_id`

### Lifecycle of `funnel_id`

1. On land, if absent: mint an opaque ULID/UUID **in memory and the URL** only.
2. Preserve across internal hops (page → page, wallet → mint, verify → purchase CTAs).
3. Forward on `POST /api/signclient`, verify, and login when present.
4. After `mint_success`, **stop relying on `funnel_id`**—`tokenIdHash` / `accountId` take over. Remove it from the URL when convenient; never persist it in a cookie.

## Sibling emit contract

Every sibling surface (purchase, verify, sample-play, optional homepage) that emits into the shared Loki tenant must:

1. Use the same `funnel.*` event names and `step` values from this standard.
2. Include at least `funnel: true`, `event`, `step`, `domain`, `result`.
3. Join with `tokenIdHash` and/or `accountId` after mint; use `funnel_id` only as a hop param before mint.
4. Forward inbound UTMs + `funnel_id` on every outbound funnel link and on mint / verify / login API calls.
5. Prefer a cookieless land path into the home API (discovery `GET /`, dedicated `GET|POST /api/funnel/land`, or equivalent) so SPA lands appear in the same tenant—query/body attribution only.

Do **not** set a stitching cookie unless the user has consented on that surface.

## Operator queries (LogQL sketches)

Adjust label selectors to the Loki tenant (`app`, etc.):

```logql
# Count by product step
sum by (step) (count_over_time({app="sample-id-api"} |= "funnel:" | json | funnel="true" | step!="" [7d]))

# Count by event (includes supporting mid-funnel)
sum by (event) (count_over_time({app="sample-id-api"} |= "funnel:" | json | funnel="true" [7d]))

# Step × domain (where each step fires — metadata only)
sum by (step, domain) (count_over_time({app="sample-id-api"} |= "funnel:" | json | funnel="true" | step!="" [7d]))

# Mid-funnel: which MCP uris are fetched
sum by (uri) (count_over_time({app="sample-id-api"} |= "funnel.mcp_resource" | json [7d]))

# Mint failures by HTTP status / error
sum by (errorCode) (count_over_time({app="sample-id-api"} |= "funnel.mint_failed" | json [7d]))

# Login failures
sum by (errorCode) (count_over_time({app="sample-id-api"} |= "funnel.login_result" | json | result="failure" [7d]))
```

*Where* drop-off = ratio between adjacent **steps**. *Why* = `errorCode` / `failureReasons` on failed events (plus purchase-portal wallet errors when present).

## How to test

### Unit (home API)

```bash
node scripts/funnel-smoke.js
```

Passes locally. Wired as `npm run funnel:smoke` in the home-API `package.json`.

### Land beacon

```bash
curl -i "https://api.example.com/api/funnel/land?domain=www.example.org&utm_source=manual&utm_campaign=probe&funnel_id=$(uuidgen)"
```

Expect **204**.

### End-to-end hop

1. Land with UTMs (and optional `funnel_id`).
2. Purchase → mint.
3. Confirm Loki lines share `funnel_id`, then `tokenIdHash` / `accountId` after mint.

### Mint attribution

Ensure `POST /api/signclient` carries UTMs / `funnel_id` in the **JSON body** (preferred). Nginx CORS allow-headers on the home API include `X-Funnel-Id`, `X-Visitor-Id`, `X-Funnel-Domain`, `X-Utm-*`, and `X-Campaign-*` (plus the prior auth headers). Prefer body/query when older edges or sibling proxies have not picked up the allowlist yet.

## How to monitor

LogQL sketches live in this file ([Operator queries](#operator-queries-logql-sketches)) and in the home-API `content/developer-growth-plan.md`, against:

```logql
{app="sample-id-api"} |= "funnel:" | json | funnel="true"
```

- **Primary chart:** adjacent step ratios, especially **mint → play**.
- **Why drop-off:** `errorCode` on `funnel.mint_failed` and login failures (`funnel.login_result` with `result="failure"`).

## Proven reference implementations

| Reference | Role |
| --- | --- |
| Reference (home API / sample-id-api) | `src/lib/funnel.js` — `track`, `extractAttribution`, `appendAttribution`, `resolveAccountId`, `STEPS` / `EVENTS`; optional land beacon `GET\|POST /api/funnel/land`. Pin to the funnel-steps PR / merge commit when citing. |
| Reference (sample-spa) | `src/utils/funnelAttribution.js` — cookieless land on `purchase.example.com` and `verify.example.com` via `GET {SIGNAPIENDPOINT}/api/funnel/land` (Parcel must inline `process.env.REACT_APP_SIGNAPIENDPOINT` directly—no `typeof process` guard); forward on `POST /api/signclient` and `POST /api/identity/verify`; URL/memory only. Loki path is the home-API beacon (not the SPA `logger.infoWithContext`). SPA-origin CORS stays in that service’s `TODO.md` until the home-API allowlist includes those origins. |

When adding a new surface, follow [Sibling emit contract](#sibling-emit-contract). Do not invent parallel event names or cookie-based visitor ids. Document the emit in the service README with a link to this file. Open adoption is recorded in the service `TODO.md` and rolled up in `docs/<hostname>-TODO.md`.
