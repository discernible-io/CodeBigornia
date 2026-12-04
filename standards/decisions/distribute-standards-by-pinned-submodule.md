# Distribute standards by a pinned submodule

**Status:** accepted  
**Created:** 2026-11-04  
**Last reviewed:** 2026-11-04

Recorded on 2026-11-04 for a choice already enforced by the documentation standard (created 2026-05-24).

## Context

Several services apply one set of standards. A plain file copy diverges, and a later audit cannot tell which text is the rule. A floating branch name changes the rule without a review of that change. Light consumers still need a way to read the standards without vendoring the tree.

## Decision

This repository is the authoritative tree. The preferred consume path is a git submodule pinned to a commit SHA, with that pin stated in the consumer README. Git subtree is the same rule when submodule tooling is awkward: pin or merge, and state the last merge SHA. A consumer that should not vendor `docs/` is reference-only and points its README at a commit or tag of this repository, or at `main` when it chooses to follow `main`. A plain copy is temporary and is not the standard.

## Consequences

Enforced by [Consuming standards distribution](../documentation-standard.md#consuming-standards-distribution). Audits judge the pinned docs commit named in the consumer README, or `main` of this repository when the consumer is reference-only. A stale vendored copy that disagrees with its pin is a consumer gap.

Checked by that conformance rule when a host summary is refreshed. This repository has no CI job that fails a consumer whose pin is stale. The consumer records that gap in its `TODO.md`, and the host summary repeats it.
