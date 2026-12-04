# Use one implementation per behavior

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the coding standard (created 2026-10-27).

## Context

Frontend, backend, API, mobile, contract, and agent code in one repository often grow a second copy of the same outcome. The copies differ by caller, log text, argument order, or a thin wrapper, then drift. A handwritten twin of generated output drifts the same way.

## Decision

One essential behavior has one implementation inside a repository. Extend that implementation and pass the real difference as an argument. Two mechanisms may produce one outcome only when the allowed-fallback standard allows them. Edit generator input, not a second handwritten copy.

## Consequences

Enforced by [One implementation](../coding-standard.md#one-implementation). The only overlapping paths are those named in [allowed-fallback-standard.md](../allowed-fallback-standard.md).

Checked by the review checklist in the coding standard. This repository has no automated duplicate detector. A second copy found in a service is a gap in that service’s `TODO.md`.
