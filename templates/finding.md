---
id: "CB-0000"
title: "The violated rule at the location"
fingerprint: ""
status: "PENDING"
confidence: "LOW"
goal: ""
standard:
  doc: ""
  heading: ""
  decision: ""
locations: []
symbols: []
allowance:
  fallback: ""
  generator: ""
  named_consumer: ""
check:
  kind: ""
  named_by: ""
  command: ""
  confirms_when: ""
  rejects_when: ""
needs_validation:
  blockers: []
  local_check: ""
  owner_check: ""
validation:
  status: "NOT_STARTED"
  methods: []
  evidence_dir: "itemdb/evidence/CB-0000"
  missing_gate: ""
  summary: ""
remediation:
  status: "NOT_STARTED"
  crosses_module_boundary: null
  accepted_by: ""
  accepted_at: ""
  plan_dir: "itemdb/evidence/CB-0000/plan"
  summary: ""
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
---

# Summary

State the gap in one or two sentences: the location, what the code does, and the section it breaks.

# Standard section

Cite the section by path and exact heading, for example `standards/coding-standard.md` § One-off work. Cite the decision when one exists.

State the rule in one sentence of your own. Do not copy standards text.

Name the row of `itemdb/notes/applicability.md` that makes this standard apply to the target.

# Location

Give the primary location as `path:line` and the symbol. Show the few lines that matter.

List every other location with the same root cause.

# What is wrong

Name the essential behavior, contract, or runtime fact that is wrong, and the input or event that shows it.

Separate what the code shows from what is assumed.

# Allowance check

Answer all three. A finding that cannot answer them stays `LOW`.

- Fallback: does `standards/allowed-fallback-standard.md` permit this path? Why not?
- Generator: does a generator emit this symbol? Which one, or where was none found?
- Named consumer: is a consumer named in a doc comment or the README? Where was it searched?

# Goal

Give the one label from `AGENTS.md` § Goal labels and the table row that assigns it to this section.

For `cheaper to run`, name the extra thing that is paid for and never used: the tooling the runtime image never runs, or the host images that nothing prunes.

# Check

Name the check and where it comes from: the standard section, its decision, or a script already in the target. Write `none` when no check exists and say which gate is missing.

Give the exact command, the result that confirms the finding, and the result that rejects it.

# Counter-analysis

Pending. This finding has not yet received an independent counter-analysis pass.

When reviewed, record:

- Reviewer conclusion:
- Evidence reviewed:
- Disproof attempts: applicability, citation, allowed fallback, generator, named consumer, scope.
- Fingerprint search:
- Remaining assumptions:
- Confidence adjustment:
- Recommended next action:

# Validation result

Pending.

When validated, record the date, the target commit, the standards commit, the check run, the observed result, the outcome, and the limitations.

# Evidence

Pending.

List the files under `itemdb/evidence/<finding-id>/`.

# Remediation plan

Pending.

Phase 5 fills this section: the invariant to restore, the smallest change, each file touched, whether the change crosses a module boundary, who accepted it, and the check that passes afterward. The full plan is in `itemdb/evidence/<finding-id>/plan/README.md`.

# Notes

Reviewer notes, merged finding ids, and related findings.
