# CodeBigornia

CodeBigornia is a standards harness. It audits one service repository against the standards in [`standards/`](standards/README.md) and writes reviewable findings on disk.

A finding is one violated rule. It names a standard section, a file and line, a fingerprint of the root cause, and the check that confirms or rejects it. A large architecture change is not a finding. It is a later rollup of the confirmed findings filed under one fingerprint. The agent files gaps. It does not file redesigns.

CodeBigornia is derived from [CodeCome](https://codecome.ai) at commit `89a185c`. It reuses CodeCome's phase machine and `itemdb/` layout and replaces the security-specific parts. Agent rules: [`AGENTS.md`](AGENTS.md).

## Status

Milestone 1 is the contract, not the tooling.

| Part | State |
| --- | --- |
| Product statement, goal labels, phase map | This file |
| Finding format, statuses, evidence rules | [`AGENTS.md`](AGENTS.md) |
| Finding template | [`templates/finding.md`](templates/finding.md) |
| Worked examples | [`examples/`](#examples) |
| Standards | [`standards/`](standards/README.md), copied from the source it names |
| Tools, prompts, agents, skills, other templates | Still CodeCome's. Open work: [`TODO-bloat-baker-goal.md`](TODO-bloat-baker-goal.md) |

Do not run `make phase-*` yet. The prompts and agents behind those targets still run CodeCome's security audit, and `make frontmatter` still enforces CodeCome's finding schema. [`TODO-bloat-baker-goal.md`](TODO-bloat-baker-goal.md) lists every file that must change and the tests that currently fail.

## Goal labels

Every finding carries exactly one label. The label comes from the standard section that is broken, not from the author's preference. The table that maps sections to labels is in [`AGENTS.md`](AGENTS.md#goal-labels).

| Label | Covers |
| --- | --- |
| `easier to maintain` | One owner per fact, one backlog, links that resolve, a current standards pin, one source per setting |
| `easier to understand` | Names that state what the caller gets, access tiers written in the contract, decision records |
| `more scalable` | Shared state off the process, one-off work as its own process |
| `cheaper to run` | The finding cites the extra thing by name: tooling the runtime image never runs, host images nothing prunes |
| `safe to change` | One implementation, an outcome test, a compatible contract, gates that run before merge, one deploy at a time |
| `operable when it fails` | Deadlines, cause logs, the startup config snapshot, shutdown, logged fallbacks |
| `same shape across services` | Vocabulary, tier names, error shape and codes, the config module, deploy layout, funnel events |
| `smaller surface` | Unused code, exports, flags, direct dependencies, read-only check workflows |
| `reproducible artifact` | Lockfile, toolchain, pinned actions, image tags, build provenance |
| `secure and private` | Secret, dependency, and image scans that block; redacted logs; privileged routes; no stored visitor ids |

Out of scope: vulnerability research, exploit development, CVSS or a capability taxonomy, product features, and any proposal whose only support is that the code would be cleaner, more modern, or probably faster. Those are rejected in Phase 3. The `secure and private` label reports a broken rule in the standard sections listed for it. It does not search for flaws beyond them.

## Phase map

Each phase is a `make` target and writes to disk. Phases 1 to 3 and 6 are batch runs. Phases 4 and 5 run once per finding.

| Phase | Command | What it does | Writes |
| --- | --- | --- | --- |
| 1. Profile and applicability | `make phase-1` | Profiles the target, records the standards source commit, and scores the target with the applicability matrix. Records which standards apply and which are N/A | `itemdb/notes/` |
| 2. Gap hypotheses | `make phase-2` | Files one `PENDING` finding per violated rule: standard section, location, fingerprint, goal label, check | `itemdb/findings/PENDING/` |
| 3. Counter-analysis | `make phase-3` | Tries to disprove each finding. Rejects it when an allowed fallback permits the second path, the symbol is generated, or a named consumer exists. Merges findings with one fingerprint. Parks what needs deployed-tier data or a measurement | `REJECTED/`, `DUPLICATE/`, `NEEDS_VALIDATION/` |
| 4. Validation | `make phase-4 FINDING=CB-0001` | Confirms or rejects one finding with the check the standard or its decision names. When no check exists, the confirmed output is a `TODO-bloat-baker-goal.md` row that names the missing gate | `CONFIRMED/` or `REJECTED/`, `itemdb/evidence/<id>/` |
| 5. Remediation planning | `make phase-5 FINDING=CB-0001` | Plans the smallest change that restores the invariant for one confirmed finding. A human accepts any change that crosses module boundaries. Nothing under `src/` is edited | `itemdb/evidence/<id>/plan/`, `PLANNED/` |
| 6. Reporting | `make phase-6` | Groups confirmed findings by fingerprint. Writes `TODO-bloat-baker-goal.md` rows for open gaps, and a `decisions/` draft only when a cluster is a new architectural choice | `itemdb/reports/` |

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> CONFIRMED : check shows the violation
    PENDING --> REJECTED : disproved
    PENDING --> DUPLICATE : same fingerprint
    PENDING --> NEEDS_VALIDATION : needs deployed-tier data or a measurement
    NEEDS_VALIDATION --> PENDING : fact supplied
    NEEDS_VALIDATION --> REJECTED : disproved
    CONFIRMED --> PLANNED : remediation accepted
```

## Layout

The layout is CodeCome's. `itemdb/findings/PLANNED/` replaces `EXPLOITED/`.

    src/                          target service (never edited)
    standards/                    the standards the target is judged against
    itemdb/notes/                 target profile and applicability
    itemdb/findings/<STATUS>/     one Markdown file per finding
    itemdb/evidence/<id>/         check output; plan/ holds the remediation plan
    itemdb/reports/               report, TODO.md rows, decision drafts
    templates/finding.md          finding skeleton
    examples/                     worked examples

A citation such as `standards/coding-standard.md` § One implementation is a file in this repository plus a heading. The set under `standards/` is a starting template: [`standards/README.md`](standards/README.md) says where it came from and how to replace or evolve it. The `docs/` directory is the harness manual inherited from CodeCome.

## Examples

Both examples describe `sample-api`, a service that does not exist. Paths, line numbers, and command output are invented to show the shape. In the examples, `examples/` stands in for `itemdb/`.

| File | Shows |
| --- | --- |
| [`examples/findings/CONFIRMED/CB-0001-request-process-keeps-sweep-timer.md`](examples/findings/CONFIRMED/CB-0001-request-process-keeps-sweep-timer.md) | A confirmed gap whose standard names no automated check |
| [`examples/evidence/CB-0001/README.md`](examples/evidence/CB-0001/README.md) | Its evidence and the `TODO-bloat-baker-goal.md` row that names the missing gate |
| [`examples/findings/REJECTED/CB-0002-rpc-provider-abstraction.md`](examples/findings/REJECTED/CB-0002-rpc-provider-abstraction.md) | A redesign rejected in Phase 3 because an allowed fallback permits the second path |

## License

CodeBigornia is a modified version of CodeCome, changed from commit `89a185cdee3ff583109d1b0b42b6684352d09355` starting 2026-11-12. It is not affiliated with or endorsed by CodeCome's author.

Licensed under the GNU General Public License version 3 or later (`GPL-3.0-or-later`).

SPDX expression: `GPL-3.0-or-later`.

Exceptions:

- The files under `templates/sandboxes/` are licensed under the MIT License.
- The files under `standards/` are also `GPL-3.0-or-later`. See [`standards/LICENSE`](standards/LICENSE).

See `LICENSE`, `templates/sandboxes/LICENSE`, `standards/LICENSE`, and `NOTICE`.

CodeCome is Copyright (C) 2025-2026 Pablo Ruiz García &lt;pablo.ruiz@gmail.com&gt;.

The modifications that make CodeBigornia are Copyright (C) 2026 Discernible IO.
