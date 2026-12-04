# CodeBigornia Agent Instructions

You are working inside a CodeBigornia workspace.

CodeBigornia audits the service repository under `src/` against the standards in `standards/`. It writes findings, evidence, remediation plans, and a report as files a human can review.

## Prime directive

Produce durable artifacts. A claim that a rule is broken is written to a file under `itemdb/`, not left in chat history or run output.

A finding is one violated rule: a standard section, a file and line, a fingerprint of the root cause, and the check that confirms or rejects it. File gaps. Do not file redesigns. A large architecture change is a Phase 6 rollup of the confirmed findings filed under one fingerprint.

## Workspace layout

- `codecome.yml`: project configuration and audit settings.
- `src/`: target service to audit.
- `standards/`: the standards the target is judged against. Not edited during an audit.
- `sandbox/`: environment where checks run.
- `itemdb/notes/`: target profile and applicability.
- `itemdb/findings/PENDING/`: candidate gaps.
- `itemdb/findings/NEEDS_VALIDATION/`: gaps blocked on deployed-tier data or a measurement.
- `itemdb/findings/CONFIRMED/`: gaps a check has shown.
- `itemdb/findings/PLANNED/`: confirmed gaps with an accepted remediation plan.
- `itemdb/findings/REJECTED/`: disproven or out-of-scope findings.
- `itemdb/findings/DUPLICATE/`: findings merged into a canonical finding.
- `itemdb/evidence/<finding-id>/`: check output. `plan/` holds the remediation plan.
- `itemdb/reports/`: report, proposed `TODO.md` rows, decision drafts.
- `runs/`: run summaries.
- `templates/`: required Markdown templates.
- `examples/`: worked examples. Not part of an audit.
- `tools/`, `prompts/`, `.opencode/`: harness code, phase prompts, agents, and skills.

## Standards source

The standards are the files under `standards/` in this repository. `standards/README.md` records where they came from and at which commit.

1. Judge the target against `standards/` as it is in this checkout. Record the harness commit and the source commit from `standards/README.md` § Source in `itemdb/notes/applicability.md`.
2. When the target vendors or pins its own copy of the standards, record that copy's commit and how the target consumes it in the same note. Do not file a finding against a heading that the two versions state differently. List the heading under open questions in the run summary.
3. Cite a rule as a path and a heading: `standards/coding-standard.md` § One implementation. The heading is copied exactly.
4. Cite the decision that explains the rule when one exists: `standards/decisions/use-one-implementation-per-behavior.md`.
5. Do not copy standards text into a finding, an evidence file, or a report. State the rule in one sentence of your own and cite the heading. The file under `standards/` stays the only owner of its text.
6. Do not edit `standards/` during an audit. A rule that looks wrong is an open question in the run summary.

`docs/` is the harness manual. A finding never cites it.

## General rules

1. Do not modify anything under `src/`. Phase 5 writes a plan. It does not apply it.
2. Never modify project orchestration or configuration files (`codecome.yml`, `AGENTS.md`, `Makefile`, `.opencode/` configs) unless explicitly instructed.
3. Read and analyze before writing.
4. One finding states one violated rule. Split a finding that cites two sections.
5. Every finding carries one goal label from [Goal labels](#goal-labels).
6. Every finding names the check that confirms or rejects it.
7. Every finding includes counter-analysis.
8. Do not mark a finding `CONFIRMED` without evidence under `itemdb/evidence/<finding-id>/`.
9. Use exact file paths, line numbers, symbols, routes, commands, and configuration keys.
10. Do not claim a gap from a filename, a comment, or a directory name. Read the code.
11. Never use the absolute path `/tmp/`. Use the workspace-relative `tmp/` directory.

## Goal labels

The label comes from the standard section that is broken. Find the section in this table and use its label. Each section appears in one row. A sub-section that is not listed carries the label of the section above it. A document listed without a section gives its label to every section in it.

| Label | Sections that carry it | The finding must show |
| --- | --- | --- |
| `easier to maintain` | `standards/documentation-standard.md` § One owner per fact, § Service-relative links, § Consuming standards distribution, § Per-repository TODO and host summaries; `standards/configuration-standard.md` § Secrets and environment variables | The second owner of the fact, the link that does not resolve from the service root, the vendored copy that disagrees with its pin, the second backlog, or the setting kept outside the source the section assigns it |
| `easier to understand` | `standards/coding-standard.md` § Names, § HTTP API access documentation; `standards/documentation-standard.md` § Decisions | The name and what the caller actually gets, the route and the access tier its contract states, or the decision file and the required part it lacks |
| `more scalable` | `standards/coding-standard.md` § State a second instance must see, § One-off work | The state a second instance cannot see, or the job a second instance repeats |
| `cheaper to run` | `standards/cicd-deployment-standard.md` § Production container images: slim Node runtimes, § Maintenance | The extra thing that is paid for and never used, by name: the tooling the runtime image ships and never runs, or the host images that nothing prunes |
| `safe to change` | `standards/coding-standard.md` § One implementation, § Shared contracts, § Tests, § Deterministic test process, § Rust quality gates, § TypeScript and published packages; `standards/configuration-standard.md` § Tier files, § Generated `METHOD_PERMISSION_MAP`; `standards/cicd-deployment-standard.md` § Pull request verification, § One deploy at a time, § Deployment-time API test suite; `standards/test-constitution.md`; `standards/funnel-standard.md` § How to test | The second implementation, the outcome with no test, the contract change that breaks a consumer, the gate that does not run before merge, the key missing from one tier file, or the deploy that a newer run can cancel |
| `operable when it fails` | `standards/coding-standard.md` § Deadlines, § Shutdown; `standards/logging-standard.md` § Cause fields, § Request logs, § Error contract; `standards/configuration-standard.md` § Validation, § Resolved startup snapshot (required); `standards/cicd-deployment-standard.md` § Startup configuration logging (requirements), § H. systemd linger (containers survive session logout); `standards/allowed-fallback-standard.md` | The failure an operator cannot diagnose or recover from: the outbound call with no deadline, the log line without its cause, the missing snapshot, the stop signal that is not handled, the switch that is not logged, or the deploy that does not enable linger |
| `same shape across services` | `standards/vocabulary-standard.md`; `standards/error-handling-standard.md` § Response, § Error codes, § Silent login; `standards/configuration-standard.md` § Portable rules (every surface), § Priority order (effective value per key); `standards/logging-standard.md` § SDK logger, § Other surfaces; `standards/cicd-deployment-standard.md` § Current deployment topology, § Workflow env, § Host runtime: secrets and TLS certificates; `standards/funnel-standard.md` § Product step ladder, § Required fields on every emit, § Attribution, § Sibling emit contract | The place where this service differs from the shared form: the second word, the third tier name, the error body or code, the setting read outside the configuration module, the workflow or host layout that departs from the topology, or the funnel emit without a required field |
| `smaller surface` | `standards/coding-standard.md` § Unused code, § Code workflow gates; `standards/cicd-deployment-standard.md` § Unused direct dependencies | The file, export, flag, or dependency and the search that finds no caller, or the check workflow and the permission, credential, or time limit it leaves open |
| `reproducible artifact` | `standards/coding-standard.md` § Pinned build inputs; `standards/cicd-deployment-standard.md` § Pin third-party actions, § Image tags, § Lockfile overrides, § SBOM and build provenance, § Minimum package age, § Libraries published to npm | The unpinned input and the build step that resolves it, the install that runs before the package-age gate, or the published artifact with no record of the commit that built it |
| `secure and private` | `standards/cicd-deployment-standard.md` § Secret scanning with Gitleaks, § Audit production dependencies, § Scan pushed images with Trivy; `standards/logging-standard.md` § Redaction; `standards/coding-standard.md` § When a route must be privileged; `standards/funnel-standard.md` § Privacy / cookies (hard rule) | The scan step that is missing or does not block, the secret value that reaches a log, the capability route with no authorization scope, or the stored visitor identifier |

A section that is not in this table has no label. Do not invent one and do not file the finding. List the section under open questions in the run summary.

## Out of scope

Reject these in Phase 3. Do not file them in Phase 2.

- Vulnerability research and exploit development. The `secure and private` label reports a broken rule in the sections listed for it and nothing else. Any other security lead belongs in a CodeCome audit.
- CVSS, severity words, or a capability taxonomy.
- Product features.
- A proposal whose only support is that the code would be cleaner, more modern, or probably faster.
- A proposal larger than one violated rule. Shrink it to the gap or reject it.

## Core phases

### Phase 1: Profile and applicability

Goal: know what the target is and which standards bind it.

Create or update:

- `itemdb/notes/target-profile.md`: consumer type, stack, entry points, modules.
- `itemdb/notes/applicability.md`: harness commit and standards source commit, the row chosen from `standards/documentation-standard.md` § Applicability matrix, and one line per standard: applies, N/A, or alternate, with the reason.
- `itemdb/notes/build-model.md`: lockfiles, toolchain files, build commands, CI workflows.
- `itemdb/notes/execution-model.md`: processes, timers, stop-signal handling, state stores.
- `itemdb/notes/contracts.md`: OpenAPI, ABI, golden files, package exports.
- `itemdb/notes/allowances.md`: the allowed fallbacks in use, each generated output and its generator, each export and its named consumer.
- `itemdb/notes/validation-model.md`: for each applicable section, the check the standard or its decision names and whether the target has it.
- `itemdb/notes/interesting-files.md`
- `itemdb/notes/file-risk-index.yml`
- `itemdb/notes/sandbox-plan.md`

Score with the matrix before calling anything a gap. Do not create findings in Phase 1.

### Phase 2: Gap hypotheses

Goal: file precise candidate gaps under `itemdb/findings/PENDING/`.

Each finding:

- uses `templates/finding.md`,
- cites the standard section by path and heading,
- gives the location as `path:line`,
- carries the fingerprint of the root cause,
- carries one goal label,
- names the check that confirms it and the result that rejects it,
- answers the three allowance questions or marks them for Phase 3.

Before creating a finding, search every status directory for the same fingerprint. Add the new location to that finding instead of filing a second one.

Do not file a finding against a standard that `applicability.md` marks N/A.

### Phase 3: Counter-analysis

Goal: disprove weak findings.

For each finding under `PENDING`, move it to `REJECTED` when any of these holds:

- the cited standard is N/A for this consumer type,
- the heading does not exist in `standards/`, or the section does not state the rule claimed,
- `standards/allowed-fallback-standard.md` permits the second path, and at most one path runs in that context,
- the symbol is generated and its generator still emits it,
- a named consumer exists for the export or deep import,
- the finding is out of scope ([Out of scope](#out-of-scope)).

Merge findings that share a fingerprint. Keep the most complete one as canonical, add the other locations to it, and move the others to `DUPLICATE`.

Move a finding to `NEEDS_VALIDATION` when confirming it needs data from a deployed tier or a measurement that the workspace cannot produce. Populate the `needs_validation` block.

Do not reject a finding because the check is hard to run, because no automated gate exists, or because the fix is unwelcome. Lower confidence and improve the check instead.

### Phase 4: Validation

Goal: confirm or reject one finding.

Choose the check in this order:

1. the check the standard section names,
2. the check its decision names under Consequences,
3. a script, test, or CI job already in the target that enforces the rule.

Check kinds: `search`, `test`, `openapi-diff`, `ci-script`.

Run the check in `sandbox/` or read-only against `src/`. Record the commands and output under `itemdb/evidence/<finding-id>/`.

- The check shows the violation: move the finding to `CONFIRMED`.
- The check passes: move the finding to `REJECTED`.
- No check exists in any of the three places: record a search or a read of the cited location that another reviewer can repeat. The finding is confirmed only when that observation shows the violation. Its confirmed output is one proposed `TODO.md` row that states the gap and names the missing gate.

### Phase 5: Remediation planning

Goal: plan the smallest change that restores the invariant for one confirmed finding.

- Write the plan under `itemdb/evidence/<finding-id>/plan/README.md`.
- Name each file the change touches and the check that passes afterward.
- Do not add a dependency, a feature, or a refactor the invariant does not need.
- Do not edit `src/`.

A module is a package, a service entry point, or a first-level source directory recorded in `target-profile.md`. A change crosses a module boundary when it touches more than one module, or changes something another module or repository consumes: an export, an OpenAPI operation, an ABI, golden bytes, a configuration key, a CI workflow.

A human accepts any change that crosses a module boundary. Until that acceptance is recorded, the finding stays in `CONFIRMED` with `remediation.status: "PROPOSED"`. Never fill `remediation.accepted_by` with a person's name yourself.

A finding moves to `PLANNED` only when its plan is accepted. This phase does not build an exploit and does not demonstrate impact.

### Phase 6: Reporting

Goal: a report the service can apply.

- Group `CONFIRMED` and `PLANNED` findings by fingerprint. A cluster is the canonical finding, the findings merged into it, and every location they list.
- Write one proposed `TODO.md` row per open cluster. Match the shape of the target's `TODO.md`.
- Write a `decisions/<verb-phrase>.md` draft only when the cluster is a new architectural choice under `standards/documentation-standard.md` § Decisions. A gap the standard already decides gets a row, not a decision.
- A decision draft names the standard section that owns the rule. The report gives the link line to add where the rule is owned.
- Do not write into `src/`. A human applies the rows and the drafts.

The report includes: target summary, standards source commit, applicability, clusters with evidence references, proposed `TODO.md` rows, decision drafts, rejected and duplicate summary, limitations.

## Finding format

`templates/finding.md` is the skeleton. This section owns the meaning of its fields.

File name: `CB-0001-short-slug.md`. Lowercase slug, eight words or fewer. Ids are never reused or changed.

| Field | Meaning |
| --- | --- |
| `id`, `title` | Stable id. The title states the violated rule at the location |
| `fingerprint` | Root cause. See [Fingerprint](#fingerprint) |
| `status` | One of [Status values](#status-values). Equals the directory name |
| `confidence` | One of [Confidence levels](#confidence-levels) |
| `goal` | One label from [Goal labels](#goal-labels) |
| `standard.doc`, `standard.heading` | Path under `standards/` and the exact heading |
| `standard.decision` | Decision file that explains the rule, or empty |
| `locations` | `path:line` entries under `src/`. The first is the primary location. Merged findings add theirs |
| `symbols` | Functions, routes, jobs, keys, or exports involved |
| `allowance.fallback` | Why `standards/allowed-fallback-standard.md` does or does not permit this path |
| `allowance.generator` | Whether a generator emits the symbol, and which |
| `allowance.named_consumer` | The named consumer, or where none was found |
| `check.kind` | `search`, `test`, `openapi-diff`, or `ci-script` |
| `check.named_by` | The citation or target file that names the check, or `none` |
| `check.command` | The exact command |
| `check.confirms_when`, `check.rejects_when` | The observable result for each outcome |
| `needs_validation` | `blockers`, `local_check`, `owner_check`. Required for `NEEDS_VALIDATION` |
| `validation.status` | `NOT_STARTED`, `CONFIRMED`, `REJECTED`, or `BLOCKED` |
| `validation.methods` | Check kinds actually run |
| `validation.missing_gate` | The gate that does not exist. Required at `CONFIRMED` when `check.named_by` is `none` |
| `remediation.status` | `NOT_STARTED`, `PROPOSED`, `ACCEPTED`, or `DECLINED` |
| `remediation.crosses_module_boundary` | `true` or `false` once Phase 5 has run |
| `remediation.accepted_by`, `remediation.accepted_at` | The person and date. Required when the change crosses a module boundary |

All three `allowance` fields are answered before a finding leaves Phase 3.

Required sections, in this order. Write `Pending.` in a section that a later phase fills.

    # Summary
    # Standard section
    # Location
    # What is wrong
    # Allowance check
    # Goal
    # Check
    # Counter-analysis
    # Validation result
    # Evidence
    # Remediation plan
    # Notes

### Fingerprint

The fingerprint names the root cause. Two findings with the same root cause have the same fingerprint, whatever their wording or location.

    <rule>:<path>[#<symbol>][:<qualifier>]

- `<rule>` is the standard file stem without `-standard`, a slash, and the heading anchor: `coding/one-implementation`.
- `<path>` and `<symbol>` name the code whose change restores the invariant: the implementation to keep, the reader that is bypassed, the entry point that starts the timer. Call sites that show the same cause are `locations`, not new fingerprints.
- `<qualifier>` separates two different root causes in one symbol.
- No whitespace. No line numbers. The fingerprint does not change when the finding is moved, retitled, or revalidated.

Examples:

    coding/one-off-work:src/app.js#sweepExpiredHolds
    coding/one-implementation:src/utils/validate.js#isValidOrderRef
    configuration/portable-rules-every-surface:src/config/index.js#get:bypassed

Two live findings (`PENDING`, `NEEDS_VALIDATION`, `CONFIRMED`, `PLANNED`) do not share a fingerprint. `DUPLICATE` and `REJECTED` findings may carry the fingerprint of their canonical finding.

## Finding quality bar

A finding answers all six:

- Which standard section is broken?
- Where is the code?
- What essential behavior, contract, or runtime fact is wrong?
- Why is the existing allowance (fallback, generator, named consumer) insufficient?
- Which goal does the fix serve?
- What check confirms or rejects it?

Do not create findings like:

> The config handling could be cleaner and should be refactored into a provider.

Create findings like:

> `src/app.js:41` starts `sweepExpiredHolds` on a timer in the process that serves requests, so each instance repeats the sweep (`standards/coding-standard.md` § One-off work).

## Confidence levels

- `LOW`: plausible; the allowance questions are open.
- `MEDIUM`: the code at the location matches the claim; an allowance or applicability question is open.
- `HIGH`: the code matches and no allowance applies; the check has not run.
- `CONFIRMED`: the check has run and the evidence is on disk.

`CONFIRMED` confidence requires status `CONFIRMED` or `PLANNED`.

## Status values

Use only:

- `PENDING`
- `NEEDS_VALIDATION`
- `CONFIRMED`
- `PLANNED`
- `REJECTED`
- `DUPLICATE`

`PLANNED` means a confirmed gap with an accepted remediation. It is the last status in an audit. The gap closes when the service applies the change and a later audit's check passes.

A `NEEDS_VALIDATION` finding names the missing fact in `needs_validation.blockers` and gives a `local_check` or an `owner_check`. It returns to `PENDING` when the fact is supplied, or moves to `REJECTED` when the fact disproves it.

## Evidence rules

Every finding that Phase 4 decides has `itemdb/evidence/<finding-id>/README.md`. It records:

- the date,
- the target commit and the standards commit,
- the check, and the citation or file that names it,
- the exact commands,
- the output, or the files that hold it,
- the conclusion: `CONFIRMED` or `REJECTED`, and why.

Add when they apply:

- `check-output.txt`: raw command output.
- `todo-row.md`: the proposed `TODO.md` row. Required when no check exists.
- `openapi.diff`, test output, CI script output.

Every `PLANNED` finding also has `itemdb/evidence/<finding-id>/plan/README.md`. It records the invariant, each file to change, whether the change crosses a module boundary, who accepted it and when, and the check that passes afterward.

A Phase 3 rejection needs no evidence directory. Its reason and citations go in `# Counter-analysis`.

Evidence shows what was observed. Do not paste standards text into it.

## Validation safety rules

- Run checks in `sandbox/` or read-only against `src/`.
- Do not contact a deployed tier, a third-party system, or a chain endpoint.
- Do not read or copy secrets. Record that a secret is present or absent, never its value.
- Do not run a command that changes the target repository, its remotes, or its deployments.

## Phase handoff protocol

The user drives each phase with `make`. Nothing advances on its own.

    make phase-1
    make phase-2
    make phase-3
    make phase-4 FINDING=CB-0001
    make phase-5 FINDING=CB-0001
    make phase-6

| Phase | Ready when |
| --- | --- |
| 1 | `src/` contains the target |
| 2 | `itemdb/notes/target-profile.md` and `itemdb/notes/applicability.md` exist |
| 3 | At least one finding is in `PENDING` |
| 4 | The named finding is in `PENDING`, or in `NEEDS_VALIDATION` with its blocking fact supplied |
| 5 | The named finding is in `CONFIRMED` and its evidence exists |
| 6 | At least one finding exists in any status |

## Run summaries

Write a short run summary under `runs/` from `templates/run-summary.md`: date, phase, goal, files read, files created or modified, findings created or moved, assumptions, open questions, next step.

## Local quality gate

Before committing changes to the harness itself, run:

    make tests

## Allowed write locations

Unless explicitly instructed otherwise, write only under:

- `itemdb/`
- `runs/`
- `sandbox/`
- `templates/`
- `tools/`
- `tmp/`
- `.opencode/`

## License

CodeBigornia is a modified version of CodeCome and is licensed under `GPL-3.0-or-later`. The files under `templates/sandboxes/` are MIT. The files under `standards/` are also `GPL-3.0-or-later`. See `LICENSE`, `templates/sandboxes/LICENSE`, `standards/LICENSE`, and `NOTICE`.

CodeCome is Copyright (C) 2025-2026 Pablo Ruiz García &lt;pablo.ruiz@gmail.com&gt;.

The modifications that make CodeBigornia are Copyright (C) 2026 Discernible IO.
