# TODO

Open work for CodeBigornia.
This file is the change list for milestone 2: the CodeCome files that must change before `make phase-*` matches the contract in `AGENTS.md`.

The tree is CodeCome at commit `89a185cdee3ff583109d1b0b42b6684352d09355` with these changes, none committed yet:

- The contract is replaced: `README.md`, `AGENTS.md`, `templates/finding.md`, and `examples/` and this file are added.
- The word "vulnerability" is replaced by "finding" in every live tool, test, prompt, template, agent, and non-security skill.
- The decisions under "Decisions made" are applied to the contract and legal files, and `standards/` is added.

Finding schema and status is done. Phase tooling is only partly updated (`PLANNED` / `CB-` / plan completion). Unticked rows below are still open.

## State of the gates on 2026-12-04

Updated after the Finding schema and status work landed (uncommitted). Earlier snapshot from 2026-11-12 is superseded.

| Check | Result | What it tells you |
| --- | --- | --- |
| Schema/gate related pytest (261 tests) | 261 passed | Findings, create/move/list/render, frontmatter, id scheme, gate-check, phase completion, and example validation match the new contract. |
| Full `pytest -q tests` | 954 passed, 7 failed | Failures are only `tests/test_mock_llm_parity.py` (`opencode run` timeouts). Not schema/gates. |
| `tools/check-frontmatter.py` | exit 0 | `itemdb/` has no findings yet, so nothing was validated. |
| `validate_finding()` on both `examples/findings/**/CB-*.md` | 0 errors | Validator accepts the new template. |
| `FINGERPRINT_RE` on both example fingerprints | match | Unchanged. |
| `STATUSES` / `LIVE_STATUSES` | `PLANNED` present, `EXPLOITED` gone | Schema status rename is done. |

Finding schema and status is done. Phase gates still keep CodeCome Phase 1 notes (`attack-surface.md`, `threat-model.md`) and CodeQL/recording paths; do not treat `make phase-*` as matching `AGENTS.md` until the "Phase gates and completion" section is finished.

## Decisions made

Recorded on 2026-11-13 by the owner. This fork will not pull further changes from upstream CodeCome, so diff size against upstream is not a cost.
The name, the id prefix, the standards copy, the goal labels, the terminology, and the legal text are applied to the contract and legal files. Everything that touches tools, prompts, agents, skills, or tests is still work in the sections below.

- **Product name: CodeBigornia. Finding id prefix: `CB-`.** Checked unused on 2026-11-13: no web result for the exact name; no package on PyPI, npm, or crates.io; no GitHub account or repository; no DNS record for the .com, .io, .dev, .org, or .net domain. No trademark search was done. The owner confirmed the name; the capital B and the `CB-` prefix were proposed with it and not objected to. CodeGym and CodeAnvil were dropped because other projects use them. `CC-` is hardcoded in 20 tool files (`rg -l 'CC-' tools --glob '*.py'` lists them); `ID_SCHEME` (`tools/findings/scheme.py`, `tools/record-id-scheme.py`) is half wired. Applied on 2026-11-13 to `README.md`, `AGENTS.md`, `NOTICE`, `CONTRIBUTING.md`, `templates/finding.md`, and `examples/`, and the repository directory is now `codebigornia`. The tools still accept and create only `CC-` ids until the rows below are done.
- **Names: keep identifiers, change what a user reads.** The package `tools/codecome/`, `codecome.yml`, and the `CODECOME_*` environment variables keep their names. The banner, help text, and report headers say CodeBigornia.
- **Terminology: finding, not vulnerability.** No prompt, agent, skill, template, tool message, or report calls a result a vulnerability. Applied on 2026-11-13 to every live file: the word is replaced by "finding" ("affected" for the adjective), the required section "Vulnerability hypothesis" is now "Finding hypothesis", and two identifiers are renamed (`suggested_finding_classes`, `historical_finding_density`). The word remains in four places, each on purpose: the out-of-scope statements in `README.md` and `AGENTS.md`, which must name what the harness does not do; `NOTICE` and `CONTRIBUTING.md`, which describe CodeCome itself and change with the legal text; the 14 security skills that contain it, which are deleted rather than reworded; and `.project/`, which is CodeCome's design history. The words exploit, attack, and threat are not yet replaced. They belong to the Phase 5 and threat-model material that the sections below remove.
- **Standards: a local copy at `standards/`.** The repository carries a copy of the standards directory (`../docs/docs` as seen from a service), with instructions that tell practitioners to replace it or evolve it. Findings cite `standards/<file>.md` § heading and do not restate the rule. The harness's own manual stays at `docs/`; the earlier decision to rename it is withdrawn because the collision is gone. Copied on 2026-11-13 from the private standards source tree commit `1c6ed12322f651728bc32235f003882f3770d9b8`, byte for byte: the ten standards, `decisions/`, and the two notes the standards link to. The two host backlog summaries and `rpc-configuration.md` were left out. `standards/README.md` owns the source record and the replace-or-evolve instructions.
- **Distribution: private first, published later.**
- **Legal text: accepted as recommended.** It is a working proposal, not legal advice.
  - Copyright: keep every existing CodeCome line. Add a second line for Discernible IO as holder of the modifications in `NOTICE`, `README.md`, `AGENTS.md`, and the SPDX header of each file this fork changes. Applied. The ten changed tool files that carry an SPDX header have the second line; the changed test and YAML files carry no header and got none.
  - `NOTICE`: retitle to CodeBigornia. State that it is a modified version of CodeCome from commit `89a185c`, changed from 2026-11-12, and not affiliated with or endorsed by CodeCome's author. Keep the `templates/sandboxes/` MIT section. Project license is `GPL-3.0-or-later` only (AGPL dual choice dropped). `standards/` is also `GPL-3.0-or-later`. Remove the Cloudflare section in the same change that deletes those skills. Applied, except that the Cloudflare section stays until those skills are deleted.
  - `CONTRIBUTING.md`: remove the relicensing grant to CodeCome's author. Accept contributions under the licence of the file they change, with a `Signed-off-by` line. Replace the project name and the contact address. Applied. The contact address is `github@discernible.io`, taken from the commit identity of the standards repository; the owner has not confirmed it.
  - `standards/`: its own `LICENSE` file and a `NOTICE` section. Licensed `GPL-3.0-or-later` (was all-rights-reserved; relicensed 2026-12-04).
  - `LICENSE`: GPL-3.0 text kept. `AGPL-LICENSE` removed when the project dropped the AGPL dual choice.
- **CodeQL: remove.** Delete `tools/codeql.py`, `tools/codeql/`, their 12 test files, the two CodeQL templates, the install step in `make init`, and the CI steps.
- **Security skills: delete.** Delete the 20 security checklist skills and `third_party/cloudflare-security-audit-skill/`, and remove their `NOTICE` entry.
- **Goal labels: ten labels, one label per standard section.** Decided 2026-11-13 and written into `AGENTS.md` § Goal labels and the `README.md` summary. Each section appears in one row, a sub-section that is not listed carries its parent's label, and a section outside the table still cannot be filed. A tenth label, `secure and private`, carries the six security and privacy rules: the Gitleaks, production dependency audit, and Trivy sections, log redaction, privileged routes, and funnel privacy. It reports a broken rule in those sections only. Of the close calls, § Unused direct dependencies moved to `smaller surface` and § Rust quality gates moved to `safe to change`; § Deadlines stays under `operable when it fails` and § Code workflow gates under `smaller surface`. The owner's first definition of `cheaper to run` named the extra dependency, the duplicate work, and the second build path. With one label per section those three now sit under `smaller surface`, `more scalable`, and `reproducible artifact`, and `cheaper to run` keeps the runtime image and host image rules. Two sections that are partly about security stay where the mapping put them: § Minimum package age (`reproducible artifact`) and § Maintenance (`cheaper to run`).
- **Fingerprint: keep the current rule.** One live finding per fingerprint, every site in `locations`. A Phase 6 cluster is the canonical finding plus its merged duplicates. `AGENTS.md` already says this.
- **Example fixtures: deferred.** `examples/` stays illustrative until Phase 4 tooling exists. The schema test in the Tests section covers drift in the meantime.

## Decisions needed first

None. Every decision the change list depends on is recorded above.

## Apply the decisions to the contract

Applied on 2026-11-13: the name, the `CB-` prefix, the `standards/` copy, the `standards/<file>.md` citations, `AGENTS.md` § Standards source, and the legal text. These rows remain.

- [ ] Confirm the contact address in `CONTRIBUTING.md` (`github@discernible.io`).
- [ ] Confirm the rule in `AGENTS.md` § Standards source for a target that pins a different version of the standards: no finding is filed against a heading the two versions state differently.
- [ ] Remove the Cloudflare section from `NOTICE` in the change that deletes the security skills.
- [ ] Before publication: run a trademark search on the name.

## Finding schema and status

- [x] `tools/findings/constants.py`: replace `EXPLOITED` with `PLANNED` in `STATUSES` (line 31) and `LIVE_STATUSES` (line 56). Replace `REQUIRED_FIELDS` with the fields in `templates/finding.md`. Delete `REQUIRED_CAPABILITY_FIELDS`, `REQUIRED_EXPLOITATION_FIELDS`, `REQUIRED_EXPLOITED_SECTIONS`, and `exploits_dir_for`. Add the goal labels, check kinds, and `plan_dir_for`. Id regexes (lines 41 to 43) follow the prefix decision.
- [x] `tools/findings/checks.py`: delete `validate_capability`, the CWE checks, the exploitation checks, and the `Remediation idea` requirement. Add: `goal` is one of ten labels; `standard.doc` and `standard.heading` are set; `check.kind` is valid; `check.named_by: none` requires `validation.missing_gate` and `todo-row.md` at `CONFIRMED`; `PLANNED` requires `plan/README.md` and, when `crosses_module_boundary` is true, `accepted_by`. Keep `validate_fingerprint`, `validate_needs_validation`, `find_duplicate_fingerprints`.
- [x] `tools/findings/checks.py`: add a check that `standard.doc` exists under `standards/` and contains `standard.heading`.
- [x] `tools/findings/quality.py`: replace `PHASE2_CORE_SECTIONS`, `_TEMPLATE_MARKERS`, and the required populated fields with the sections and fields of the new template.
- [x] `tools/findings/create.py`: stop replacing `category`, `language`, `target_area`. Point `artifacts_dir` at `plan/`. Update the placeholder sentence it replaces.
- [x] `tools/findings/move.py`: lines 45 and 70 handle `EXPLOITED`. Make them handle `PLANNED`, and refuse `PLANNED` without an accepted plan.
- [x] `tools/findings/listing.py`: drop the `findings.capability.classify` import, the capability column, and `--eligible-for-exploit`. Add `--eligible-for-plan`, goal and standard columns.
- [x] `tools/findings/capability/__init__.py`, `classify.py`, `taxonomy.py`: delete.
- [x] `tools/findings/render_index.py`: replace capability and exploited columns with goal, standard section, and fingerprint.
- [x] `tools/findings/render_report.py`: replace capability class, CWE, exploitation, "Exploited findings", "Attack surface", and recordings with fingerprint clusters, TODO rows, and decision drafts.
- [x] `tools/findings/evidence.py`, `ids.py`, `scheme.py`, `package.py`: `CC-` literals and globs. Follow the prefix decision. The same literal also appears in `checks.py`, `create.py`, `listing.py`, `move.py`, and `render_report.py` above.
- [x] `tools/_colors.py`: delete `capability_color` and `severity_color`. Rename the `EXPLOITED` colour (line 118) to `PLANNED`.
- [x] `tools/confluence_export.py`: `EXPLOITED` glob (line 40) and capability fields.
- [x] `tools/rendering/utils.py`: finding filename regex (line 54). Follows the prefix decision.

## Phase gates and completion

Partial: `PLANNED`, `CB-` globs, and Phase 5 plan-dir completion are in. Phase 1 notes, headers, CodeQL, and recording still match CodeCome.

- [ ] `tools/phases/gates.py`: `REQUIRED_NOTES` (lines 31 and 32) becomes `target-profile.md` and `applicability.md`. Rename the phase headers "Finding Hypothesis Generation" and "Exploit Development". Update `EVIDENCE_TEMPLATE_MARKERS`. (`FINDING_STATUS_DIRS` already includes `PLANNED`; globs use `CB-`.)
- [ ] `tools/phases/completion.py`: replace the Phase 1 required notes with the set in `AGENTS.md` § Phase 1. Rewrite the remaining resume prompt strings that still name threat-model. (Exploitation completion already became plan completion with `plan_dir_for` / `PLANNED`.)
- [ ] `tools/phases/artifact_checks.py`: delete the threat model heading checks (about lines 26 to 241). Add an `applicability.md` check: every standard has a verdict, and every N/A has a reason.
- [ ] `tools/phases/phase_1_gates.py`: drop attack-surface and threat-model notes. Remove the CodeQL imports. (`EXPLOITED` already replaced by `PLANNED`.)
- [ ] `tools/codecome.py`: `REQUIRED_PATHS` still lists `templates/threat-model.md`. Remove the recording tool checks (asciinema, agg, ffmpeg, Xvfb). (`FINDING_STATUS_DIRS` / counts already use `PLANNED` and `CB-`.)
- [ ] `tools/codecome/config.py`: phase name map, `"5": "exploit_development"` becomes `remediation_planning`.
- [x] `tools/codecome/harness.py`, `tools/gate-check.py`, `tools/codecome/run_summary_questions.py`, `tools/record-id-scheme.py`: `CC-` literals. Follow the prefix decision. The same literal also appears in `gates.py` (line 71), `completion.py`, `artifact_checks.py`, `phase_1_gates.py`, and `tools/codecome.py` (lines 326 and 345) above.
- [ ] `tools/codecome/phase_1.py`: prompt file names. Remove the CodeQL calls.
- [ ] `tools/codeql.py`, `tools/codeql/`: delete. Remove the CodeQL parts of `tools/sandbox/recipe.py` and of the `check` command in `tools/codecome.py`.
- [ ] `tools/codecome/recording.py`, `tools/script-to-asciinema.py`: exploit recording. Delete unless a plan needs a recording.

## Orchestration and config

- [ ] `Makefile`: phase 5 runs agent `exploiter` with `prompts/phase-5-exploit.md`; rename both. Rename `exploit-all` to `plan-all`. `itemdb-reset` (lines 307 to 323) names `EXPLOITED`. The Confluence title template (line 358) uses `{severity}`. `init` installs CodeQL.
- [ ] `codecome.yml`: status list (line 173) names `EXPLOITED`. Phase names, exploit settings, CodeQL settings.
- [ ] `opencode.json`: agent list, when `exploiter` is renamed.
- [ ] `.gitignore`: lines 261 and 262 name `itemdb/findings/EXPLOITED`.
- [x] `itemdb/findings/EXPLOITED/.gitkeep`: move to `itemdb/findings/PLANNED/.gitkeep`.
- [ ] `itemdb/README.md`: statuses, evidence layout, capability text.
- [ ] `.github/workflows/tests.yml`: remove the CodeQL steps.
- [ ] The product name a user reads: the banner, help text, and report headers still say CodeCome. "CodeCome" appears 83 times in 29 files under `tools/`, and in the prompts, agents, skills, templates, and `docs/`. Change the strings and keep the identifiers.

## Prompts

- [ ] `prompts/phase-1a-profile.md`: profile the service and record the standards commit.
- [ ] `prompts/phase-1b-sandbox.md`: keep the sandbox bootstrap; drop capability wording.
- [ ] `prompts/phase-1c-recon.md`: replace attack surface and threat model with the applicability matrix, contracts, and allowances notes.
- [ ] `prompts/phase-2-audit.md`, `phase-2-sweep.md`, `phase-2-sweep-summary.md`: one violated rule per finding, goal label from the table, no redesigns.
- [ ] `prompts/phase-3-review.md`: the rejection grounds in `AGENTS.md` § Phase 3, the merge rule, and the `NEEDS_VALIDATION` rule.
- [ ] `prompts/phase-4-validate.md`: run the check the standard or decision names; write the missing gate row when none exists.
- [ ] `prompts/phase-5-exploit.md`: replace with `prompts/phase-5-plan.md`.
- [ ] `prompts/phase-6-report.md`: clusters, TODO rows, decision drafts.
- [ ] `prompts/chat-initial.md`, `prompts/README.md`: product description and phase list.

## Agents

- [ ] `.opencode/agents/recon.md`, `auditor.md`, `reviewer.md`, `validator.md`, `reporter.md`, `chat.md`: role text, skills loaded, finding fields.
- [ ] `.opencode/agents/exploiter.md`: replace with `planner.md`. It may not write to `src/`.

## Skills

- [ ] `.opencode/skills/finding-format/SKILL.md`: rewrite to the new frontmatter, fingerprint, and sections.
- [ ] `.opencode/skills/counter-analysis/SKILL.md`: rewrite to the three allowances and the out-of-scope rule.
- [ ] `.opencode/skills/report-writing/SKILL.md`: rewrite to the Phase 6 outputs.
- [ ] `.opencode/skills/source-recon/SKILL.md` and `references/security-controls-and-assets.md`, `references/threat-model-checklist.md`: rewrite as service profiling; delete the two references.
- [ ] `.opencode/skills/sandbox-bootstrap/SKILL.md`, `sandbox-validation/SKILL.md`: keep; remove capability and exploit wording.
- [ ] `.opencode/skills/exploit-development/`, `exploit-recording/`, `exploit-validation/`: delete. Add a `remediation-planning` skill.
- [ ] Delete the security skills: `ai-llm-security`, `c-cpp-security`, `client-side-security`, `cloud-deployment-security`, `core-attack-classes`, `data-isolation-lifecycle`, `desktop-mobile-ipc`, `dotnet-security`, `erlang-security`, `iac-security`, `juliet-benchmark`, `memory-safety-binary`, `php-security`, `protocols-messaging-security`, `rabbitmq-security`, `resource-exhaustion`, `sql-injection`, `supply-chain-security`, `web-protocol-auth`, `web-security`.
- [ ] New skill, one per standard that has checks worth scripting. It holds search patterns and commands, and cites the standard by path and heading. It does not restate the rule.

## Templates

- [ ] `templates/evidence-readme.md`: match `examples/evidence/CB-0001/README.md`.
- [ ] `templates/exploit-readme.md`: replace with `templates/plan-readme.md`.
- [ ] `templates/report.md`: clusters by fingerprint, TODO rows, decision drafts.
- [ ] `templates/run-summary.md`: drop exploit fields; add "sections with no goal label".
- [ ] `templates/target-recon.md`: service profile.
- [ ] `templates/threat-model.md`: replace with `templates/applicability.md`.
- [ ] `templates/file-risk-index.yml`: risk here means likelihood of a standards gap, not attack exposure.
- [ ] `templates/codeql-packs.yml`, `codeql-plan.yml`, `sandbox-recipe.yml.example`: delete the first two; remove the CodeQL keys from the third.

## Harness manual (`docs/`)

- [ ] `docs/workflow.md`: phases, statuses, commands.
- [ ] `docs/sandbox.md`, `docs/development.md`, `docs/file-risk-sweeps.md`, `docs/target-setup.md`, `docs/confluence-export.md`: wording and examples.
- [ ] `docs/images/screenshots/*`, `CodeCome.png`: show CodeCome. Remove or replace.
- [ ] `tools/AGENTS.md`: one exploit reference and one CodeQL reference.

## Tests

Finding-schema tests match the new contract. Gate tests accept `CB-` / `PLANNED` / plan dirs but still assert CodeCome Phase 1 threat-model notes until that section is rewritten.

- [ ] Delete with the code: `tests/test_phase_1_gates_threat_model.py`, `test_phase_1_threat_model_templates.py`, `test_phase_completion_threat_model.py`, `test_prompts_threat_model.py`. (`tests/test_capability_classify.py` already deleted.)
- [x] Rewrite to the new schema: `tests/test_check_frontmatter.py`, `test_findings_constants.py`, `test_findings_quality.py`, `test_create_finding.py`, `test_move_and_evidence.py`, `test_needs_validation_and_fingerprint.py`, `test_list_findings.py`, `test_render_index.py`, `test_confluence_export.py`, `test_package_finding.py`.
- [x] Rewrite for `CB-` / `PLANNED` / plan dirs: `tests/test_gate_check.py`, `test_phases_completion.py`, `test_phase_artifacts_cli.py`, `test_phase_1_gates.py`, `test_phase_graceful_completion_subphases.py`, `test_phase_failure_state_reset.py`, `test_codecome.py`, `test_run_summary_questions.py`, `test_run_sweep.py`. (Still open: `test_prompts.py`, and rewrites that drop threat-model once Phase gates finish.)
- [x] Follow the prefix decision: `tests/test_id_scheme.py`.
- [ ] Delete with CodeQL: `tests/test_codeql_*.py` (11 files), `test_codecome_check_codeql.py`. Remove the CodeQL cases from `test_sandbox_recipe.py` and `test_rendering_output.py`.
- [ ] Add a test that fails when "vulnerab", "exploit", "attack", or "threat" appears outside the out-of-scope statements in `README.md` and `AGENTS.md`.
- [x] Add a test that loads the real `templates/finding.md` and both files under `examples/findings/` through the validator. (`tests/test_example_findings_validate.py`.)
- [ ] Add a test that every `standards/<file>.md` § heading cited in `AGENTS.md`, `templates/`, and `examples/` exists under `standards/`, and that no section appears in two rows of the goal table. A one-off script checked this on 2026-11-13: all 66 entries of the goal table resolve and each appears once.

## History and scratch files

- [ ] `.project/*.md` and `.project/spikes/`: CodeCome design history. Keep as history or delete. They do not affect behaviour.
- [ ] `diff.txt`: a tracked scratch file from CodeCome. Delete.

## Files that need no change

Identifiers named `codecome` stay, per the naming decision. Files in this list that print the product name to a user change only in that string.

- `LICENSE`, `templates/sandboxes/**` (MIT, kept as is).
- `tools/rendering/**` except `tools/rendering/utils.py`.
- `tools/events/**`, `tools/chat/**`, `tools/opencode/**`, `tools/common/**`, `tools/mock-llm-*`.
- `tools/sandbox-bootstrap.py`, `tools/sandbox/__init__.py`. These, the sandbox bootstrap interceptor under `tools/rendering/`, and `tests/test_command_interceptors.py` use "capability" for sandbox capabilities, not the security taxonomy.
- `tools/codecome/cli.py`, `console.py`, `runner.py`, `session.py`, `status.py`, `transcript.py`, `version.py`.
- `tools/findings/frontmatter.py`, `checks_entry.py`, and the thin entry scripts (`tools/check-frontmatter.py`, `create-finding.py`, `create-evidence.py`, `move-finding.py`, `list-findings.py`, `list-risk-files.py`, `render-index.py`, `render-report.py`, `package-finding.py`, `run-agent.py`, `run-sweep.py`, `record-source-version.py`).
- `.opencode/plugins/status-forwarder.ts`, `pytest.ini`, `requirements.txt`, `.env.example`.
- The 21 files under `tests/` (including `conftest.py`) that cover rendering, events, chat, session, runner, and sandbox bootstrap. None of them mentions a security term, CodeQL, or a finding id. This is a search result, not a review of each file.
