# Contributing to CodeBigornia

Thanks for your interest in contributing.

## How to contribute

1. Open an issue describing the change before sending substantial
   pull requests, so we can agree on scope.
2. Fork the repository, create a feature branch, and commit your
   changes with descriptive messages. Sign off each commit
   (`git commit -s`).
3. Run the workspace checks before opening the PR:

       make check
       make frontmatter

4. If you touched `tools/*.py`, ensure the file still compiles:

       .venv/bin/python3 -m py_compile tools/<file>.py

5. Open a pull request with a clear description of what changes,
   why, and how to verify it.

## Coding conventions

- Python: standard library first; keep dependencies in
  `requirements.txt`.
- Bash scripts under `sandbox/` and `templates/sandboxes/`: start
  with `#!/usr/bin/env bash` and `set -euo pipefail`.
- Follow the SPDX header conventions (see "License headers"
  below).
- Markdown should keep a `## License` section at the bottom for
  user-facing documents.

## Plan files

Non-trivial changes use a plan file under `.project/<topic>-plan.md`
that is reviewed and approved before implementation. Plan files
follow the existing style in `.project/`.

## License headers

Every authored source file must carry a short SPDX header. Two
variants apply, depending on which subtree the file lives in.

**Project-licensed files** (most of the repo):

    # Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
    # SPDX-License-Identifier: GPL-3.0-or-later

**MIT-licensed files** (everything under `templates/sandboxes/`):

    # Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
    # SPDX-License-Identifier: MIT

The first line is CodeCome's copyright and stays. When you change a
file that came from CodeCome, add this line under it. A new file
carries only this line and the SPDX line:

    # Copyright (C) 2026 Discernible IO

Files under `standards/` carry no header. `standards/LICENSE` covers
them.

For Python and bash, place the header immediately after the
shebang. For Makefiles, Dockerfiles, and YAML, place it at the
very top.

## Licence of contributions

By submitting a contribution to this project (a commit, pull
request, patch, suggestion, or any other authored material), you
agree to the following:

1. **Inbound equals outbound.** Your contribution is licensed under
   the same terms as the file(s) it modifies:

   * `GPL-3.0-or-later` for files outside `templates/sandboxes/`
     (including `standards/`),
   * `MIT` for files inside `templates/sandboxes/`.

   You keep the copyright in your contribution. There is no
   relicensing grant.

2. **Sign-off.** Every commit carries a `Signed-off-by` line with
   your name and email (`git commit -s`). The line certifies the
   Developer Certificate of Origin 1.1
   (https://developercertificate.org): you wrote the contribution,
   or you have the right to submit it under these terms.

3. **No warranty.** Contributions are provided as-is. The project
   maintainers assume no liability for your contribution.

## Scope of contributions

Welcome:

- bug fixes,
- documentation improvements,
- new sandbox seed templates under `templates/sandboxes/`,
- new validation tier scripts,
- skill / agent improvements,
- workflow ergonomics.

Out of scope (for now):

- changes to the legal text of `LICENSE` (other than a fresh
  upstream pull from FSF),
- changes that introduce non-free dependencies or telemetry,
- changes that bypass the Phase 2 sandbox gate without a clear
  override path.

## Communication

Open an issue or comment on an existing one. For a sensitive report
about CodeBigornia itself (for example a security problem in the
harness, not in a service it audits), email github@discernible.io
directly. Do not send reports about CodeBigornia to CodeCome's author.

## License

By contributing you also accept that the contribution will be
distributed under the license of the file it changes, as described
above. See `LICENSE`, `templates/sandboxes/LICENSE`,
`standards/LICENSE`, and `NOTICE` for the canonical license text and
subtree split.
