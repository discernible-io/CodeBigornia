---
id: "CB-0002"
title: "callRpc has two endpoint paths; replace them with a provider abstraction"
fingerprint: "coding/one-implementation:src/chain/rpc.js#callRpc"
status: "REJECTED"
confidence: "LOW"
goal: "easier to maintain"
standard:
  doc: "standards/coding-standard.md"
  heading: "One implementation"
  decision: "standards/decisions/use-one-implementation-per-behavior.md"
locations:
  - "src/chain/rpc.js:21"
  - "src/chain/rpc.js:27"
symbols:
  - "callRpc"
allowance:
  fallback: "Permitted. standards/allowed-fallback-standard.md lists the RPC fallback. src/chain/rpc.js:21-27 has one primary and one alternate, the alternate runs only after the primary fails, and the switch is logged at line 23."
  generator: "Not generated."
  named_consumer: "Does not apply. The finding is not about an export."
check:
  kind: "search"
  named_by: "standards/coding-standard.md § One implementation"
  command: "rg -n 'RPC_URL|RPC_ALTERNATE_URL' src --glob '!**/*.test.js'"
  confirms_when: "More than one function outside tests produces the RPC result, and standards/allowed-fallback-standard.md does not list the second one."
  rejects_when: "One function produces the result, or the second path is a listed fallback."
needs_validation:
  blockers: []
  local_check: ""
  owner_check: ""
validation:
  status: "REJECTED"
  methods: []
  evidence_dir: "itemdb/evidence/CB-0002"
  missing_gate: ""
  summary: "Rejected in Phase 3. The second path is the RPC fallback the standards allow, and the rest of the proposal cites no rule."
remediation:
  status: "NOT_STARTED"
  crosses_module_boundary: null
  accepted_by: ""
  accepted_at: ""
  plan_dir: "itemdb/evidence/CB-0002/plan"
  summary: ""
created_at: "2026-11-12"
updated_at: "2026-11-12"
---

> Illustrative example. `sample-api` does not exist. Paths and line numbers are invented to show the shape of a rejected redesign. `examples/` stands in for `itemdb/`. The sections down to `# Check` are the finding as Phase 2 filed it. `# Counter-analysis` is the Phase 3 review that rejected it.

# Summary

`callRpc` in `src/chain/rpc.js` reaches the chain through two code paths, at lines 21 and 27. The finding claims this breaks `standards/coding-standard.md` § One implementation and proposes an `RpcProvider` interface with a `PrimaryProvider`, an `AlternateProvider`, and a `ProviderChain` that adds retry with backoff.

# Standard section

`standards/coding-standard.md` § One implementation. Decision: `standards/decisions/use-one-implementation-per-behavior.md`.

The rule, restated: one essential behavior has one implementation inside a repository.

Applicability: Containerized API row. The coding standard applies.

# Location

`src/chain/rpc.js:21` and `src/chain/rpc.js:27`, symbol `callRpc`.

```javascript
// src/chain/rpc.js
18  async function callRpc(method, params) {
19    const deadline = config.get("RPC_TIMEOUT_MS");
20    try {
21      return await post(config.get("RPC_URL"), method, params, deadline);
22    } catch (error) {
23      logger.warn("RPC primary failed, alternate used", {
24        component: "chain", operation: "chain.callRpc", sourceId: "rpc.primary",
25        result: "source_error", error: { message: error.message },
26      });
27      return post(config.get("RPC_ALTERNATE_URL"), method, params, deadline);
28    }
29  }
```

# What is wrong

As filed: two calls produce the same RPC result, so the behavior has two implementations. A provider abstraction would be cleaner, more modern, and probably faster under load.

# Allowance check

As filed, all three were left for Phase 3. The frontmatter holds the Phase 3 answers.

# Goal

As filed: `easier to maintain`.

# Check

As filed: search for the two endpoint keys and count the functions that produce the RPC result.

    rg -n 'RPC_URL|RPC_ALTERNATE_URL' src --glob '!**/*.test.js'

# Counter-analysis

Reviewer conclusion: reject. No rule is broken, and what remains is a redesign.

Evidence reviewed: `src/chain/rpc.js:18-29`, `standards/coding-standard.md` § One implementation, `standards/allowed-fallback-standard.md`, `itemdb/notes/allowances.md`.

Disproof attempts:

- Allowed fallback: this disproves the finding. § One implementation permits two mechanisms for one outcome where `standards/allowed-fallback-standard.md` lists them, and that standard lists the RPC fallback. The code matches it: one primary at line 21, one alternate at line 27, the alternate runs only inside the `catch`, and the switch is logged at lines 23 to 26 with the cause fields. `itemdb/notes/allowances.md` already records this fallback.
- Redesign: the `RpcProvider` interface, the two provider classes, and the `ProviderChain` cite no standard section. Their support is that the code would be cleaner, more modern, and probably faster. That is out of scope under `AGENTS.md` § Out of scope.
- Size: the proposal is larger than one violated rule, and there is no violated rule to shrink it to.
- Goal label: `easier to maintain` was not taken from the cited section. The row for § One implementation assigns `safe to change`.
- Side effect: retry with backoff would add paths that `standards/allowed-fallback-standard.md` does not list. The proposal would create a gap.
- Measurement: "probably faster" could be measured, but no rule depends on the result, so this is not `NEEDS_VALIDATION`.

Fingerprint search: no other finding carries `coding/one-implementation:src/chain/rpc.js#callRpc`.

Remaining assumptions: none.

Confidence adjustment: `MEDIUM` to `LOW`.

Recommended next action: none. If a third endpoint or an unlogged switch appears in `callRpc`, file that as a new gap against `standards/allowed-fallback-standard.md`.

# Validation result

Rejected in Phase 3 on 2026-11-12 at standards commit `1c6ed12`. Phase 4 did not run. The check was not executed because the allowance decides the finding.

# Evidence

None. A Phase 3 rejection keeps its reason and citations in `# Counter-analysis`.

# Remediation plan

Not applicable. The finding is rejected.

# Notes

None.
