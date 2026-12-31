# GitHub Actions — Workflow Inventory and Execution Contract

**Last reviewed:** 31 December 2026  
**Scope:** this document distinguishes the generic phase runner from the dedicated lexical-semantic workflows. It describes the consolidated `phase-ls-eval-foundation` branch; LS PRs #11–#16 remain open and unmerged, so those workflow additions are not yet on `main`.

## 1. Generic selected-phase runner — `.github/workflows/run-phase.yml`

The generic workflow is a selected-phase execution runner, not repository-wide CI.

### Triggers
- Manual `workflow_dispatch` with one phase identifier.
- Push to `main` when a root-level `Phase_*/phase.json` (or supported `phases/<ID>/phase.json`) changes.

It has no pull-request trigger. Ordinary code, test or documentation changes do not trigger this workflow unless a matching manifest also changes. The push selector expects exactly one changed manifest; a commit changing multiple manifests is rejected rather than expanded into a matrix.

### Phase contract
The runner supports:
- `phases/<ID>/phase.json`
- `Phase_<ID>/phase.json`

A manifest declares a tests directory and a non-empty command token array. The workflow uses Python 3.12 and the standard-library `unittest` runner, rejects pytest commands, executes the phase command, and uploads logs and phase outputs.

### Limitations
- It does not run all repository tests.
- It does not validate arbitrary code/test/documentation changes on PRs.
- The legacy workflow writes generated outputs to the checked-out branch and has `contents: write`; successful runs on main may commit outputs directly.
- The one-manifest push constraint remains.
- Run metadata does not fully bind the manifest revision, command and all declared input hashes.
- There is no general undeclared-input/output mutation check.

Treat it as a convenience phase runner, not complete CI assurance.

## 2. Dedicated lexical-semantic workflows

These workflows provide separate validation for the LS track.

| Workflow | Triggers | What it runs |
|---|---|---|
| `.github/workflows/ls0.yml` | Push/PR paths for `Phase_LS0/**`; manual dispatch | Python 3.12, LS-0 standard-library tests, LS-0 report generation and artifact upload. |
| `.github/workflows/ls1.yml` | PR paths for `Phase_LS1/**`; manual dispatch | LS-1 tests, pinned OEWN 2026 download/verification/import and lexical database/report artifact upload. |
| `.github/workflows/ls1_1.yml` | Push to main and PR paths covering Phase 3, LS-1 and LS-1.1–LS-1.6, LS-EVAL-1; manual dispatch | Integrated test suites, pinned OEWN import, WNDB audit, frozen LS-1.4 benchmark rebuild, LS-1.2/1.3/1.5/1.6 evaluations, Phase 3 sidecar integration and artifact upload. |
| `.github/workflows/ls-eval-foundation.yml` | PR/push paths for `Phase_LS_EVAL_1/**`; manual dispatch | Compileall and LS-EVAL-1 standard-library tests. The external capture job runs only on manual dispatch with `capture_wikipedia=true`, after tests pass. |

### LS-EVAL-1 capture behavior

Pull-request and push runs execute deterministic tests only; they do not recapture Wikipedia. A new source capture requires an explicit manual workflow dispatch with the boolean `capture_wikipedia` enabled. The capture records exact page revision IDs, timestamps, attribution and a snapshot digest, then builds the derived weakly labelled entity-disambiguation dataset and uploads the outputs as an artifact.

For reproducing the first frozen benchmark, reuse the recorded artifact/snapshot rather than querying current Wikipedia revisions. A new capture is a new dataset version, not a byte-identical reproduction.

### Consolidated integration run

The consolidated workflow runs [52919801897](https://github.com/wizekin/Knowledge-Compression/actions/runs/52919801897), [52923552121](https://github.com/wizekin/Knowledge-Compression/actions/runs/52923552121), [52923743749](https://github.com/wizekin/Knowledge-Compression/actions/runs/52923743749) and [52923885213](https://github.com/wizekin/Knowledge-Compression/actions/runs/52923885213) succeeded on the LS-EVAL-1 branch. Both latest reruns passed 115 standard-library tests across Phase 3, LS-1.1–LS-1.6, LS-EVAL-1 and LS-1, and completed the pinned OEWN import/audit, benchmark rebuild/evaluations, Phase 3 sidecar integration and artifact upload. The later integrated lexical artifact ID is `18312733093`. The LS-EVAL-1 test-only workflow run [52923743804](https://github.com/wizekin/Knowledge-Compression/actions/runs/52923743804) also passed compileall and 19/19 tests.

The standalone LS-EVAL-1 run [52919562889](https://github.com/wizekin/Knowledge-Compression/actions/runs/52919562889) passed compileall and 19/19 standard-library tests, and produced the frozen Wikipedia benchmark artifact.

## 3. Test policy

The active LS workflows use Python's standard-library `unittest`; pytest is not used.

Examples:

```bash
python -m unittest discover -s Phase_LS1_6/tests -v
python -m compileall -q Phase_LS_EVAL_1
python -m unittest discover -s Phase_LS_EVAL_1/tests -v
```

The integrated workflow also downloads and verifies the pinned OEWN 2026 source, builds the local SQLite lexical database, audits WNDB records against SQLite, and runs the compatible benchmark/evaluation commands. These tests and machine-labelled evaluations do not provide human usability evidence.

## 4. Branch and artifact policy

- PRs #11–#16 are stacked and remain open/unmerged as of 31 December 2026. The LS-1.2–LS-EVAL-1 code and workflows described here are present on `phase-ls-eval-foundation`, not yet on `main`.
- GitHub Actions artifacts are temporary; record artifact IDs, hashes and expiry dates in phase results.
- The LS-EVAL-1 frozen artifact ID is `18310418635`, with retention through 31 March 2027. It contains the exact captured source revisions and derived benchmark.
- Do not commit large generated lexical databases; the LS-1 SQLite database is generated in CI and uploaded as an artifact.
- Do not treat a passing test suite or uploaded artifact as proof of semantic correctness, source truth, cross-source generalization, compression advantage or visual usefulness.

## 5. Remaining automation gaps

The generic runner still has the limitations listed above. The dedicated LS workflows do not turn it into repository-wide CI. In particular:
- Documentation-only changes are not validated by a general Markdown/link checker.
- Not every historical phase has a dedicated current workflow or manifest-backed run.
- The generic runner's direct output commit behavior remains separate from the read-only LS workflows.
- A source capture is deliberately not repeated on every PR; explicit manual capture and frozen-artifact reuse are required for reproducibility.

A future hardening change should add repository-wide read-only PR validation, Markdown/link checks, manifest/input provenance, and reviewed artifact promotion. Do not claim those features until implemented and verified.
