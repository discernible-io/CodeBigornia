# Remove code that nothing runs

**Status:** accepted  
**Created:** 2026-11-11  
**Last reviewed:** 2026-11-11

## Context

Published packages and multi-module services accumulate files and exports that nothing loads: orphan copies of a live utils module, example middleware that only requires itself, RPC helpers never wired to the package entry, and `module.exports` entries kept “just in case.” Callers cannot discover the live path when a dead twin sits beside it, and pack listings grow without benefit.

## Decision

Code that production callers, tests, scripts, and documented external consumers do not run is deleted in the same change that finds it in the touched area. Package `main` / `exports` / `bin` are the reachability roots for published packages. A public export or deep import stays only when a named consumer is recorded in the export’s doc comment or the package `README.md`.

## Consequences

Enforced by [Unused code](../coding-standard.md#unused-code).

Checked by the review checklist in the coding standard. This repository has no automated unused-export detector. A whole-repository inventory that is not yet scrubbed is a gap in that repository’s `TODO.md`.
