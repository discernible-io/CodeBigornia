# Standards

These are the standards a CodeBigornia audit judges a service against. A finding cites one of these files by path and heading, for example `standards/coding-standard.md` § One implementation, and does not restate the rule.

This set is a starting template. Replace it with your own standards, or change it as your practice changes.

## Source

| Fact | Value |
| --- | --- |
| Origin | Private standards tree (org-internal). Repo name omitted from this public harness. |
| Directory | `docs/` in that tree |
| Commit | `1c6ed12322f651728bc32235f003882f3770d9b8` |
| Copied on | 2026-11-13 |
| Local edits | 2026-12-04: examples generalized; private service, host, and sibling-repo names removed |

The files started as a byte-for-byte copy of that commit, then were scrubbed for private references.

| Copied | Files |
| --- | --- |
| Standards | The nine `*-standard.md` files and `test-constitution.md` |
| Decisions | Every file under `decisions/` |
| Notes the standards link to | `frontend-branch-env-migration.md`, `node-alpine-cve-patch-plan.md` |

Three files in the source directory were not copied: the two host backlog summaries (`host-b-TODO.md`, `host-c-TODO.md`), which describe one operator's machines, and `rpc-configuration.md`, which no standard links to.

## Links that do not resolve here

The standards link into a service with paths such as `../src/app.js` and `../api-docs/swagger.json`. Those links are written for a copy that sits at `docs/` in a service root, so they do not resolve in this repository. Illustrative sibling paths use generic names only. `documentation-standard.md` § Service-relative links owns the rule for how consumers link into their own trees.

## Replace the set

1. Delete the files here and add your own. Keep one rule per heading, because a finding cites exactly one heading.
2. Rewrite the table in [`AGENTS.md`](../AGENTS.md#goal-labels). A section that is missing from that table has no goal label and cannot be filed.
3. Replace `LICENSE` in this directory with the licence of your standards, and update the `standards/` section of [`NOTICE`](../NOTICE).
4. Update the Source table above, or remove it when the set has no upstream.

## Evolve the set

1. Edit the standard here. It is the only owner of the rule's text.
2. Record why in a file under `decisions/` when a future reader needs the reason. `documentation-standard.md` § Decisions says when and how.
3. When you rename, add, or remove a heading, update the table in [`AGENTS.md`](../AGENTS.md#goal-labels) in the same change. A renamed heading also breaks the citation in every finding already filed against it.
4. To take a newer version from the source repository, copy the files again at the new commit and update the Source table in the same change.

## Licence

[`LICENSE`](LICENSE) in this directory covers these files under
`GPL-3.0-or-later`, the same as the rest of CodeBigornia (except
`templates/sandboxes/`, which stays MIT).
