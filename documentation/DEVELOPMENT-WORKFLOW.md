# Development Workflow

## Repository layout

- `Phase_0/`, `Phase_0_2/`, `Phase_0_3/`, and `Phase_0_3B/` onward contain phase-specific source, fixtures, tests, reports, and outputs.
- `documentation/` contains the hub, overview, roadmap, architecture, governance, evidence, and planned-phase specifications.
- `docs/` retains concise operational records such as the phase status ledger and automation contract.
- `.github/workflows/run-phase.yml` runs a selected manifest-backed phase.
- Dedicated workflows validate LS-0, LS-1 and the integrated LS-1.1–LS-1.6/LS-EVAL-1 track; see [the automation contract](../docs/AUTOMATION.md).

The workflow supports `phases/<ID>/` and root-level `Phase_<ID>/` folders. Phases 0 and 0.2 are historical manually reproducible baselines and are not currently manifest-backed.

## Executable phase contract

A new root-level phase should contain implementation source, standard-library tests under `tests/`, a design/README, generated outputs under `output/`, and a `phase.json` that declares the exact tests directory and implementation command.

Do not create an executable manifest for a merely planned phase. The manifest activates automation and must be committed only after the source, tests, inputs, and documentation are ready.

## Test policy

The approved automated runner is Python's standard-library `unittest`; pytest is not approved for this workflow.

```bash
python -m unittest discover -s "Phase_<ID>/tests" -v
```

Only the selected phase's tests run in the generic runner. Dedicated LS workflows run their explicitly listed suites and, where configured, full-resource import/audit/evaluation steps. Neither mechanism is a universal test of every repository folder.

## Input/output rules

- Declare upstream inputs explicitly.
- Keep required frozen input files in the repository.
- Validate schema and SHA-256 where applicable.
- Do not silently mutate upstream inputs.
- Write generated files beneath the phase's `output/`.
- Record input and output hashes in the report.
- Avoid machine-specific absolute paths.

## GitHub Actions lifecycle

1. Commit phase source, tests, fixtures, and documentation.
2. Review exact workflow inputs and commands.
3. Commit `phase.json` last as the activation marker.
4. Inspect test logs, implementation logs, Python version, outputs, hashes, and the uploaded artefact.
5. Inspect outputs before marking the phase complete.
6. Update the phase ledger and documentation hub.

An Actions artefact proves that a workflow packaged files; it does not prove semantic correctness.

## Lexical-semantic phase workflow

The LS track is implemented as a sequence of separately documented phase folders:
- LS-0 baseline audit;
- LS-1 lexical foundation and LS-1.1 WNDB audit/Phase 3 lexical sidecar;
- LS-1.2 contextual lexical-overlap ranking;
- LS-1.3 shallow grammatical-role hypotheses;
- LS-1.4 frozen OEWN-derived WSD benchmark;
- LS-1.5 candidate-contrastive scoring;
- LS-1.6 relation-aware evidence;
- LS-EVAL-1 diversified benchmark foundation and Wikipedia entity-disambiguation capture.

The integrated `ls1_1.yml` workflow runs the relevant test suites, rebuilds the pinned OEWN lexical database, audits WNDB against SQLite, rebuilds the frozen LS-1.4 benchmark, evaluates the compatible LS scorers, runs the Phase 3 lexical/compositional sidecars, and uploads reports/artifacts. The separate `ls-eval-foundation.yml` workflow runs compileall and LS-EVAL-1 tests on PR/push; it captures Wikipedia only after an explicit manual dispatch with `capture_wikipedia=true`.

The first Wikipedia benchmark is a frozen entity-disambiguation task, not WSD. Reuse its exact artifact for reproduction. Do not recapture the live source and describe it as the same benchmark.

As of 31 December 2026, PRs #11–#16 containing LS-1.2–LS-EVAL-1 remain open and unmerged. The consolidated branch documentation distinguishes these from the merged `main` baseline.

## Reproducibility

Use deterministic ordering and canonical serialization where required. Avoid committing bytecode, local environments, or temporary test folders. Preserve historical outputs with a clear change record. Complete and review one phase before starting the next.
