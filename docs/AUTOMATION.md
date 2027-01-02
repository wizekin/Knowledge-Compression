# GitHub Actions — Actual Phase Runner Contract

This file describes the current implementation of `.github/workflows/run-phase.yml`. It also records gaps that must be addressed before treating CI as repository-wide validation.

## 1. Triggers

The workflow currently runs for:
- manual `workflow_dispatch` with one phase identifier; or
- a push to `main` that changes a path matching `phases/**/phase.json` or `Phase_*/phase.json`.

Ordinary source/test/documentation changes do **not** trigger the workflow unless a matching phase manifest also changes. There is no `pull_request` trigger in this workflow.

On a push, the selector runs only when exactly one phase manifest changed. If zero or multiple manifests changed, it records a successful skip rather than failing an unrelated multi-phase merge; manual dispatch still requires one explicit phase identifier.

## 2. Supported directory layouts

The selector supports both:
- `phases/<ID>/phase.json`; and
- root-level `Phase_<ID>/phase.json`.

The current Knowledge-Compression repository uses the root-level `Phase_*` layout. A phase manifest declares:
- `tests_dir`: exact tests folder;
- `run_command`: a non-empty array of command tokens;
- optional phase/revision metadata, which the current workflow does not include in run metadata.

The workflow validates that the tests directory exists and rejects commands containing `pytest` or `py.test`. The approved test runner is Python's standard-library `unittest`.

## 3. Execution

For the selected phase the workflow:
1. Sets up Python 3.12.
2. Runs `python -m unittest discover -s <tests_dir> -v`.
3. Creates `outputs/<Phase_ID>/` and stores test/execution logs there.
4. Executes the command declared in `phase.json`.
5. Uploads `outputs/<Phase_ID>/` and the selected phase's `output/` folder as a GitHub Actions artifact.

The workflow does not currently perform a generic compile/lint/test pass over every phase folder.

## 4. Generated-output behavior

The workflow has `contents: write`. After a successful phase command it stages `<phase_dir>/output/` and commits changed generated files directly to the checked-out branch. For runs on `main`, this means the automation bot can push generated outputs directly to `main`.

The run metadata file is written later under `outputs/<Phase_ID>/run_metadata.json` and is uploaded as an artifact. It is not part of the phase output commit. The current metadata hashes files in the run's `outputs/<Phase_ID>/` directory; it does not hash declared upstream input files or record the manifest revision/command as structured metadata.

## 5. Security and reproducibility gaps

The following are known limitations of the current workflow, not intended features:
- **No PR validation:** code and test changes alone do not run this workflow.
- **Direct main writes:** `contents: write` and automatic output commits mix experiment execution with source-branch mutation.
- **Single-manifest constraint:** a push touching multiple manifests is rejected.
- **Dispatch input interpolation:** the selected phase is interpolated into a shell script before the later identifier validation. Pass it through an environment variable and validate before using it as a path.
- **Input hashes missing:** the artifact metadata does not include hashes of all declared inputs.
- **Manifest revision/command record missing:** the artifact metadata does not fully identify the contract that ran.
- **No explicit undeclared-input/output mutation check:** the current workflow does not prove that an implementation left upstream files untouched.

These should be addressed in a separate workflow-hardening change. Until then, treat the Actions workflow as a convenient selected-phase execution runner, not as complete CI assurance.

## 6. Current manifest coverage

As of 2 January 2027, there are 42 phase manifests:
- `Phase_0_3/`, `Phase_0_3B/` through `Phase_0_3F/`
- `Phase_0_3N/` through `Phase_0_3T/`, `Phase_0_3V_K/`, `Phase_0_3W/`, and `Phase_0_3X/`
- `Phase_1/` through `Phase_7/`
- `Phase_LS0/` and `Phase_LS1/` through `Phase_LS1_15/`

Phases 0 and 0.2 are historical/manual baselines and are not manifest-backed. Phases 0.3G–0.3M retain historical phase-local runners without activation manifests. A missing manifest does not imply that a phase has no files or historical test result; it means this workflow does not automatically select it.

## 7. Safe future workflow split

The target should separate:
1. read-only pull-request validation (changed code/manifests/tests, compile, tests, input immutability, and output validation);
2. manual phase execution producing artifacts and complete run metadata;
3. a reviewed promotion step for generated outputs that are intentionally frozen into the repository.

Do not claim this separation is implemented until the workflow files and their actual run behavior have been changed and verified.

Additional workflows present in this repository include ls0.yml, ls1.yml, ls1_1.yml, ls1_6.yml, ls1_7.yml, ls1_8.yml, ls1_9.yml, ls1_10.yml, ls1_11.yml, ls1_12.yml, ls1_13.yml, ls1_14.yml, ls1_15.yml, ls1_16.yml, ls1_17.yml, phase6.yml, phase7.yml, repository-tests.yml, and phase03j-n.yml; they are separate from the selected-phase runner described above. The LS-1.6 workflow runs its standard-library tests and compilation checks. The LS-1.7 workflow compiles its source and runs standard-library tests on pull requests; live source acquisition is available only through manual dispatch with an explicit opt-in input. LS-1.8 performs DANTE XML structural inspection on pushes to main. LS-1.9 compiles its extractor and runs standard-library fixture tests on pull requests; DANTE Git LFS acquisition and sense-example extraction run on pushes to main. LS-1.10 compiles and tests three-source normalization, duplicate filtering, candidate construction, and the three-source freeze gate on pull requests; its production run uploaded the source-stratified candidate and audit, but correctly did not freeze because Wikidata lacked held-out yield. LS-1.11 compiles and tests source qualification on pull requests; pushes to main reacquire the licensed snapshots, rebuild the LS-1.10 candidate, include only sources independently meeting the existing minimums in the primary benchmark, and retain underqualified sources in separate supplementary files. LS-1.12 tests the primary evaluator on pull requests. Production evaluation runs after a successful LS-1.11 push workflow and also on a main-branch push that changes the LS-1.12 workflow or phase files. For main pushes and manual dispatches without an explicit source run ID, it selects the latest successful LS-1.11 push run on main, validates that run's event/branch/conclusion, downloads its frozen benchmark artifact, rebuilds the pinned OEWN database, evaluates the untouched primary test split, and uploads predictions and source-aware metrics. This direct main-push fallback prevents an LS-1.11 path-filtered workflow skip from silently leaving production evaluation unstarted. The LS workflow also downloads the registered WiC/MCL-WiC archives, builds and freezes the external-reference benchmark, runs LS-1.2/1.3/1.5 predictions, and uploads the evaluation report.

## 8. Repository-wide pull-request validation

The repository-wide workflow is implemented in `.github/workflows/repository-tests.yml` and its standard-library runner is `scripts/run_repository_tests.py`.

It runs on every pull request, pushes to `main`, and manual dispatch. It performs three independent checks:
1. Compiles every repository Python source file in memory (no bytecode output).
2. Validates every present `phase.json`: JSON shape, in-repository tests directory, non-empty command, and the repository's unittest-only policy.
3. Discovers every directory containing `test*.py` and runs each directory's tests in a separate Python process with `unittest discover`. Separate processes prevent same-named test modules in different phases from contaminating one another.

The workflow uploads JSON and Markdown reports even when checks fail. Each suite has a 10-minute default timeout; the workflow has a 60-minute overall timeout. Reports are written to the ignored `output_test/repository-tests/` directory. A second CI step decodes the frozen user-supplied hard-test archive, applies only documented compatibility corrections to stale assertions/fixtures, regenerates the dependent Phase 0.2, 0.3J–0.3N and Phase 7 reports, and runs the full archive through `scripts/run_hard_tests.py`. The archive results are uploaded separately under `output_test/kc-hard-tests/`; expected failures are not used to suppress defects. See [HARD-TESTS-REVIEW.md](HARD-TESTS-REVIEW.md) for the frozen archive provenance and the exact stale-test corrections.

This is software regression validation, not a semantic-accuracy evaluation. Network-dependent research experiments are deliberately not launched by this workflow; their deterministic unit tests are included, while live external-source availability remains in the phase-specific workflows. A suite failure, timeout, syntax error, or invalid manifest fails the repository-wide check. The workflow does not automatically fix or suppress failures.

## 9. Fully automatic pull-request branch update and merge

The `.github/workflows/auto-enable-pr-automerge.yml` workflow is the trusted automation entry point. It:
- processes non-draft PRs targeting `main` when opened, reopened, synchronized, or marked ready;
- scans all open non-draft PRs after every push to `main` and every 15 minutes, so a later base-branch update cannot leave an auto-merge request stranded;
- uses the GitHub update-branch API to merge the current `main` into a stale PR branch;
- waits for GitHub to recalculate the merge state and explicitly dispatches the repository-wide test workflow against the updated PR head;
- waits for that test run to pass before enabling native **Squash Auto-merge**;
- leaves conflicted PRs open without bypassing checks; and
- never checks out or executes PR code.

GitHub branch protection and required checks remain enabled. The repository setting **Allow auto-merge** must remain enabled. The workflow uses the default `GITHUB_TOKEN` with `contents: write`, `pull-requests: write`, and `actions: write`. GitHub suppresses follow-on workflow runs for most events caused by `GITHUB_TOKEN`, so after an automated branch update the workflow explicitly invokes `workflow_dispatch` for `repository-tests.yml`; this event is permitted and runs the required repository-wide check on the updated branch. No personal access token or per-PR manual action is required.


LS-1.13 production evaluation succeeded on main after its package import path was fixed in PR #38. Its report records 83,894 test pairs, source-stratified results, a rare-sense proxy that selected all test pairs, an empty polysemous-lemma slice, and unavailable semantic-domain labels. LS-1.14 runs fixture tests on pull requests; main pushes and manual dispatch build the checksum-pinned OEWN 2026 SQLite resource, run typed relation retrieval probes, and upload the semantic-network report.


LS-1.14 production run 53276398411 completed successfully and uploaded artifact `LS-1.14-semantic-network-evaluation` (ID 18457276629). The report records 107,535 synsets, 185,181 lexeme-sense links, 185,133 memberships, 337,692 typed relation edges, zero dangling targets, and 1,500/1,500 exact sampled pointer-retrieval matches. The 100% figure is same-resource structural conformance, not independent semantic accuracy.


The LS-1.16 workflow runs fixture tests on pull requests and, on pushes to main or manual dispatch, clones the pinned Global WordNet SemCor reannotation, rebuilds the pinned OEWN database, evaluates deterministic MFS and gloss-overlap Lesk baselines on a document-level split, and uploads a provenance-bound report. SemCor labels are inherited upstream; this is a single-source external reference, not a machine-labelled primary benchmark. The LS-1.17 workflow runs eight deterministic fixture tests and compilation checks on pull requests; after a push to main or manual dispatch it acquires the pinned SemCor snapshot and produces a provenance-bound grammatical-role/argument-structure candidate report. Role assignments are heuristic candidates, not gold semantic-role labels; no role accuracy is claimed.
