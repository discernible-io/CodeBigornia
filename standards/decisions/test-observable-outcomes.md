# Test observable outcomes

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the coding standard (created 2026-10-27).

## Context

Callers observe a return value, a state change, an error code, an emitted event, or a rejected transaction. A line-coverage percentage does not name those outcomes, and no single floor is meaningful across frontend, mobile, and contract repositories. Copying one repository’s coverage command as a universal percentage would pretend that comparison exists.

## Decision

Every essential behavior has tests for the outcomes a caller can observe, including the failure outcomes the caller can see. Assert the outcome. Keep the production steps in the implementation. This standards repository does not set a universal coverage percentage. A repository that already runs a coverage tool records its floor in that repository and keeps the floor. A repository without a floor still tests each outcome above.

The A2A plugin’s `bun test --coverage` is a reference for how to record a floor, not a percentage to copy. **Reference (sample-plugin).**

## Consequences

Enforced by [Tests](../coding-standard.md#tests). Deployment-time API suites follow [test-constitution.md](../test-constitution.md) and do not replace these tests. Where a repository defines lint or typecheck, CI runs it. **Reference (sample-plugin):** `ci.yml` runs `bun run check` and `bun run typecheck`. **Reference (sample-mint-api):** `npm run test:mint-args-golden` checks committed bytes and CI does not pass `--write`.

Checked by those CI tasks when the repository defines them, and by the review checklist. A repository with no coverage floor records that gap in its root `TODO.md` and still tests each outcome.
