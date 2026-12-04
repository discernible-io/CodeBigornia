# Documentation Standard

**Created:** 2026-05-24  
**Last reviewed:** 2026-11-04

Rules for documents in this repository and for docs in a consuming service.

## One owner per fact

A fact lives in one document. Other documents link to that section. Duplicate a fact only inside a `*-howto.md` that cites each owner and states that edits land in the owner first.

Say each fact once in that document. Link to another file only when the reader needs it to finish the task.

`README.md` is the only index. Every markdown file under `docs/` is linked from the repository `README.md`. Do not add a second index or "start here" for the same audience.

File names use one type:

| Type | Use for | File name |
| --- | --- | --- |
| **standard** | Rules for authors and maintainers | `*-standard.md` |
| **policy** | Rules a reader must follow | `*-policy.md` |
| **howto** | One procedure, end to end | `*-howto.md` |
| **plan** | Time-bound remediation with a validity window | `*-plan.md` |
| **todo** | Open work for one repository | `TODO.md` at that repository root |
| **decision** | Why one architectural choice was made | [`decisions/<verb-phrase>.md`](#decisions) |

A plan is not a permanent standard after its validity date. Open work for a service lives in that repository’s `TODO.md`. A standards gap that spans services is summarized in `docs/<hostname>-TODO.md` on the operator machine. Standards name that pattern, not a particular host. An accepted choice lives in a decision file. The standard that enforces it remains the only owner of the rule.

When a pattern is documented, name a working service and pin a package version, image tag, or git ref. Label it *Reference (service)*. In this repository, *this repo* means the consuming service, not the standards distribution. If no implementation exists, say so and point at the tracked gap. Do not retarget a named reference to a different service unless asked. Prefer a service that runs on **main** or **development**.

Use **development** and **main** for deployment tiers ([`vocabulary-standard.md`](vocabulary-standard.md)).

## Decisions

A decision records why a choice was made. Write one when a future reader needs that why, and the why is not already the standard. Skip a choice the standard already specifies in full, and skip a change that is small, local, and easy to reverse.

The standard section stays the only owner of the rule. The decision links to that section. It does not restate the procedure. A decision does not override a standard. To change the rule, edit the standard and supersede the decision in the same change.

| Place | What belongs there |
| --- | --- |
| `docs/decisions/<verb-phrase>.md` in this repository | One choice that a standard here enforces for consumers |
| `decisions/<verb-phrase>.md` at a consuming service root, beside `TODO.md` | One choice that applies only to that service |
| `TODO.md` | Open work. A row may link a decision. Closing the row leaves the decision in place |

Do not put a service decision inside a submodule or vendored copy of this repository. Absence of a `decisions/` directory is not a conformance gap.

File name: lowercase, dashes, and a present-tense imperative verb phrase, as in `use-one-implementation-per-behavior.md`. One choice per file. No number prefix. `README.md` is the index. Do not add a second index under `decisions/`.

Each file has **Status**, **Created**, and **Last reviewed**, then Context, Decision, and Consequences. Status is `proposed`, `accepted`, or `superseded by <file>`.

A replacement is a new file. Set the old status to `superseded by` that file, and leave the old Context and Decision text in place. A later fact that does not change the choice is a dated note under Consequences.

Consequences name the standard section that enforces the choice and the check that keeps it (a CI gate, a review checklist line, or the statement that no automated gate exists yet). A missing check for one service is a row in that service’s `TODO.md`.

## Service-relative links

Paths such as `../src/app.js`, `../config/main.json`, `../api-docs/swagger.json`, `../.github/workflows/deploy.yml`, and `../scripts/*.sh` are written for `docs/` at the root of a consuming service. In a docs-only clone those targets are absent. Sibling links to an ops repository are optional and local to the operator machine.

- Inside `docs/`, link by file name (`configuration-standard.md`).
- From `docs/decisions/`, link a standard as `../<file>.md#section`.
- Into application code, use `../` from `docs/`.
- Do not rewrite those links to GitHub URLs to satisfy a checker in a docs-only clone.

[`api-docs/swagger.json`](../api-docs/swagger.json) is authoritative for endpoints in each consuming service. A change to that contract follows [Shared contracts](coding-standard.md#shared-contracts). Each operation’s access tier (**public** / **authenticated** / **privileged**) is documented in OpenAPI `security` as required by [HTTP API access documentation](coding-standard.md#http-api-access-documentation).

## Applicability matrix

[`coding-standard.md`](coding-standard.md), [`vocabulary-standard.md`](vocabulary-standard.md), and the portable sections of [`configuration-standard.md`](configuration-standard.md) and [`logging-standard.md`](logging-standard.md) apply to every consumer below. Sections that name `src/app.js`, `config/{NODE_ENV}.json`, Express, or Podman apply to the containerized API (and a Node backend that uses that topology). Score audits with this matrix before marking a repo non-conformant.

| Consumer type | Examples | Applies | N/A or alternate |
| --- | --- | --- | --- |
| **Containerized API** | `sample-api`, `sample-portal`, `sample-play-api` | coding, vocabulary, configuration, logging, error-handling, allowed-fallback, cicd-deployment, test-constitution, documentation | — |
| **Node backend (no HTTP API)** | No named reference service in this repo yet | coding, vocabulary, configuration (API binding), logging (API binding), documentation | error-handling envelope, test-constitution, nginx/Podman cicd until the service is deployed that way |
| **API / peer template (not a deployed service)** | `api-scaffold-federated-idc` (and similar scaffolds) | documentation patterns shown in the template; coding for template source; optional root `TODO.md` for template maintenance only | Do **not** score as a live API: no required `deploy.yml`, host secrets/TLS, dual-tier `config/{development,main}.json`, or main-tier cicd gates until someone forks it into a real service |
| **Browser SPA (mint / purchase / verify)** | `sample-spa` | coding, vocabulary, configuration (frontend binding), logging (frontend binding), documentation, funnel (land/mint surfaces), cicd **image** hygiene where GHCR/Podman is used | Node `config/` files → [`frontend-branch-env-migration.md`](frontend-branch-env-migration.md) + service `docs/frontend-configuration.md`; error-handling / test-constitution API suites N/A |
| **Mobile app** | No named reference app in this repo yet | coding, vocabulary, configuration (mobile binding), logging (mobile binding), documentation | Express error envelope, nginx/Podman cicd, test-constitution. Record the missing reference in the service `TODO.md` |
| **Static marketing site** | `sample-marketing-site` | documentation, vocabulary (tier wording), funnel (land), coding for any maintained scripts | cicd GHCR/Podman N/A (Pages/Apache); configuration / logging N/A when the site has no runtime settings or logger |
| **NEAR contracts** | `mintcontract-idc` (typically on other hosts) | coding, vocabulary, configuration (contract binding), logging (contract binding), documentation | Node `config/`, Express error envelope, nginx/Podman cicd as written. Record a missing deploy-manifest reference in the service `TODO.md` |
| **Agents / plugins** | `sample-agent-*` | documentation if they ship `docs/`; coding and vocabulary when they contain application code | Full API cicd/config stack only when the plugin embeds that topology |
| **Infra / monitoring** | `infra`, `grafanaloki-app` | companion to cicd/configuration (host secrets, scans); coding for maintained scripts | Not a consuming API; no root `TODO.md` required unless brought into host rollups |

When a standard’s body assumes `src/app.js` + `config/{NODE_ENV}.json`, treat that as the **API row** unless the standard itself points at an alternate (for example the portable rules and surface bindings).

## Consuming standards distribution

**Authoritative tree:** the standards set this consumer pins (this `standards/` tree in CodeBigornia, or the consumer's own pin). Service-relative links assume `docs/` at the consuming repo root. Why the pin is the authority: [`distribute-standards-by-pinned-submodule.md`](decisions/distribute-standards-by-pinned-submodule.md).

| Method | Authority | When to use |
| --- | --- | --- |
| **Git submodule** (preferred) | Pin a docs **commit SHA** in the consumer; README states the pin | Continuous sync with an explicit upgrade PR |
| **Git subtree** | Same—pin/merge from docs; README states last merge SHA | Prefer when submodule tooling is awkward |
| **Reference-only** | Consumer has **no** vendored `docs/`; README links to this repo (commit or tag) | Light consumers (static sites, plugins) that only need a few guides |
| **Plain file copy** | **Non-authoritative** | Allowed only as a temporary convenience. Divergent copies must not be cited as “the standard.” Re-sync or replace with submodule/subtree |

**Conformance rule:** Audits judge against the **pinned docs commit** named in the consumer README (or against `main` of this repo when the consumer is reference-only). A stale vendored copy that disagrees with its pin is a **consumer gap**, not a license to invent a third variant.

## Per-repository TODO and host summaries

Every consuming service keeps one backlog at the repository root, named exactly `TODO.md`, and links it from that repo’s `README.md`.

| Rule | Action |
| --- | --- |
| Branches | **main** and **development** carry the same `TODO.md` blob (`git rev-parse <branch>:TODO.md` matches). No tier-specific todo lists |
| Not for | Time-bound `*-plan.md` files, and accepted choices ([Decisions](#decisions)) |
| Host summary | This repo holds `docs/<hostname>-TODO.md`, one file per operator machine. It reads sibling `TODO.md` files and never writes back. Refresh it and set **Collected**. Standards cite the `<hostname>-TODO.md` pattern, not one machine’s filename |
| Discovery | Look for root `TODO.md` beside `~/docs`. Do not add a second index for the same rollup |

The host summary is a table of sources plus open items, not a full copy of each backlog.
