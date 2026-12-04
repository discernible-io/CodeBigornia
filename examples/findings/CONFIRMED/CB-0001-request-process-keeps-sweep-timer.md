---
id: "CB-0001"
title: "Request process keeps the expired-hold sweep timer"
fingerprint: "coding/one-off-work:src/app.js#sweepExpiredHolds"
status: "CONFIRMED"
confidence: "CONFIRMED"
goal: "more scalable"
standard:
  doc: "standards/coding-standard.md"
  heading: "One-off work"
  decision: "standards/decisions/run-one-off-work-as-a-separate-process.md"
locations:
  - "src/app.js:41"
symbols:
  - "sweepExpiredHolds"
allowance:
  fallback: "Does not apply. The timer is not a second path to an outcome, and standards/allowed-fallback-standard.md lists only the config and RPC fallbacks."
  generator: "Handwritten. itemdb/notes/allowances.md lists no generator that emits src/app.js."
  named_consumer: "Does not apply. The rule is about which process runs the job, not about an export. src/app.js is the only importer of sweepExpiredHolds."
check:
  kind: "search"
  named_by: "none"
  command: "rg -n 'setInterval\\(|node-cron|node-schedule|cron\\.schedule' src --glob '!**/*.test.js'"
  confirms_when: "A match is in a file reachable from the entry that calls listen(, and its callback does a job that should run once per interval for the whole service."
  rejects_when: "No match is reachable from the request entry, or every match is scoped to one request."
needs_validation:
  blockers: []
  local_check: ""
  owner_check: ""
validation:
  status: "CONFIRMED"
  methods:
    - "search"
  evidence_dir: "itemdb/evidence/CB-0001"
  missing_gate: "Nothing fails CI when a request-process entry starts a timer."
  summary: "The only scheduler call under src/ is src/app.js:41, in the file that calls listen( at line 38."
remediation:
  status: "NOT_STARTED"
  crosses_module_boundary: null
  accepted_by: ""
  accepted_at: ""
  plan_dir: "itemdb/evidence/CB-0001/plan"
  summary: ""
created_at: "2026-11-12"
updated_at: "2026-11-12"
---

> Illustrative example. `sample-api` does not exist. Paths, line numbers, commits of the target, and command output are invented to show the shape of a confirmed gap. `examples/` stands in for `itemdb/`.

# Summary

`src/app.js:41` starts `sweepExpiredHolds` on a timer in the same process that serves requests. Each running instance repeats the sweep. This breaks `standards/coding-standard.md` § One-off work.

# Standard section

`standards/coding-standard.md` § One-off work. Decision: `standards/decisions/run-one-off-work-as-a-separate-process.md`.

The rule, restated: a scheduled sweep is its own run of the same build and configuration, and the process that serves requests does not also keep the timer for it.

Applicability: `itemdb/notes/applicability.md` scores `sample-api` as the Containerized API row, where the coding standard applies.

# Location

Primary: `src/app.js:41`, symbol `sweepExpiredHolds` (defined at `src/services/holds.js:22`).

```javascript
// src/app.js
38  const server = app.listen(config.get("PORT"));
39
40  // Release holds that were never paid for.
41  setInterval(sweepExpiredHolds, config.get("HOLD_SWEEP_INTERVAL_MS"));
```

No other location has this root cause.

# What is wrong

The runtime fact: the sweep is tied to the lifetime and count of request processes.

Shown by the code:

- The timer is registered unconditionally in the entry that calls `listen(`.
- `package.json` has one runnable entry, `start`. There is no separate command that runs the sweep once and exits.

Follows from the code:

- With two instances, each one runs the sweep every interval, so an expired hold is released twice and `hold.released` is emitted twice.
- With no instance running, the sweep does not run.

Not needed: the current instance count on `main`. The section does not make the rule depend on it.

# Allowance check

- Fallback: does not apply. The timer is not a second way to reach an outcome. `standards/allowed-fallback-standard.md` lists the config fallback and the RPC fallback only.
- Generator: `src/app.js` is handwritten. `itemdb/notes/allowances.md` lists one generator, `scripts/generate-route-map.js`, and it writes `config/*.json`.
- Named consumer: does not apply. The rule concerns the process that runs the job. A named consumer of `sweepExpiredHolds` would not excuse the timer.

# Goal

`more scalable`. In the goal table of `AGENTS.md`, `standards/coding-standard.md` § One-off work carries this label when the finding shows the job a second instance repeats.

# Check

No check exists. The section names no command. The decision's Consequences name the review checklist and state that no automated check exists. `itemdb/notes/validation-model.md` lists no script, test, or CI job in `sample-api` that covers the rule.

Observation that a reviewer can repeat:

    rg -n 'setInterval\(|node-cron|node-schedule|cron\.schedule' src --glob '!**/*.test.js'
    rg -n 'listen\(' src

- Confirms: a scheduler call sits in a file reachable from the entry that calls `listen(`, and its callback is a service-wide job.
- Rejects: no scheduler call is reachable from that entry, or every match is scoped to one request.

Missing gate: nothing fails CI when a request-process entry starts a timer.

# Counter-analysis

Reviewer conclusion: keep. The gap survives every disproof attempt.

Evidence reviewed: `src/app.js:30-45`, `src/services/holds.js:22-40`, `package.json` `scripts`, `itemdb/notes/applicability.md`, `itemdb/notes/allowances.md`.

Disproof attempts:

- Applicability: the Containerized API row applies the coding standard. Not N/A.
- Citation: the heading `One-off work` exists at standards commit `1c6ed12` and covers a scheduled sweep kept by the request process.
- Allowed fallback: does not apply (see Allowance check).
- Generator: none.
- Named consumer: does not apply.
- Request-scoped timer: no. The callback takes no request and the interval is a configuration value.
- Scope: the finding asks for the sweep to leave the request process. It does not ask for a queue, a scheduler product, or a rewrite of `holds.js`.
- Deployed-tier data: none needed, so this is not `NEEDS_VALIDATION`.

Fingerprint search: no finding in any status directory carries `coding/one-off-work:src/app.js#sweepExpiredHolds`.

Remaining assumptions: none.

Confidence adjustment: `MEDIUM` to `HIGH`.

Recommended next action: Phase 4 with the search above.

# Validation result

- Date: 2026-11-12
- Target commit: `a1b2c3d` (invented)
- Standards commit: `1c6ed12`
- Check run: `search`, named by nothing (no check exists)
- Observed: one scheduler call under `src/`, at `src/app.js:41`. The same file calls `listen(` at line 38.
- Outcome: `CONFIRMED`
- Confirmed output: the `TODO.md` row in `itemdb/evidence/CB-0001/todo-row.md`, which names the missing gate.
- Limitations: the search matches the scheduler names listed in the command. A scheduler started through another package would not match.

# Evidence

- `itemdb/evidence/CB-0001/README.md`
- `itemdb/evidence/CB-0001/check-output.txt`
- `itemdb/evidence/CB-0001/todo-row.md`

In this repository the example keeps all three in [`examples/evidence/CB-0001/README.md`](../../evidence/CB-0001/README.md).

# Remediation plan

Pending. Phase 5 has not run.

# Notes

None.
