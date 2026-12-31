# Development Workflow

## Repository layout

- `Phase_0/`, `Phase_0_2/`, `Phase_0_3/`, and `Phase_0_3B/` onward contain phase-specific source, fixtures, tests, reports, and outputs.
- `documentation/` contains the hub, overview, roadmap, architecture, governance, evidence, and planned-phase specifications.
- `docs/` retains concise operational records such as the phase status ledger and automation contract.
- `.github/workflows/run-phase.yml` runs a selected phase.

The workflow supports `phases/<ID>/` and root-level `Phase_<ID>/` folders. Phases 0 and 0.2 are historical manually reproducible baselines and are not currently manifest-backed.

## Executable phase contract

A new root-level phase should contain implementation source, standard-library tests under `tests/`, a design/README, generated outputs under `output/`, and a `phase.json` that declares the exact tests directory and implementation command.

Do not create an executable manifest for a merely planned phase. The manifest activates automation and must be committed only after the source, tests, inputs, and documentation are ready.

## Test policy

The approved automated runner is Python's standard-library `unittest`; pytest is not approved for this workflow.

```bash
python -m unittest discover -s "Phase_<ID>/tests" -v
```

Only the selected phase's tests run. Failure blocks implementation execution.

Only the selected phase's tests run. Failure blocks implementation execution.

### Cross-phase documented-claims adversarial suite

The repository also carries a separate, manually run cross-phase contract suite at `tests/test_documented_claims.py`. It checks adversarial cases across acquisition, provenance, pattern reconstruction, retrieval, and the PBM/PNG carriers; it is not a replacement for phase-specific tests and is not currently part of phase CI.

Run it from the repository root with the standard-library test runner:

```bash
python -m unittest discover -s tests -v
```

The suite contains 19 tests. The current verified baseline is **19 passed, 0 failures, 0 expected failures**. When a new adversarial gap is fixed, remove its `unittest.expectedFailure` marker and keep the regression as a normal test. Do not mark a test as expected failure merely to make the suite green.

The archive-level claim-conformance runner is available as `scripts/run_hard_tests.py`; it writes JSON and Markdown reports and returns a non-zero process exit status whenever any test fails or errors. Skips do not by themselves fail the run.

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

## Reproducibility

Use deterministic ordering and canonical serialization where required. Avoid committing bytecode, local environments, or temporary test folders. Preserve historical outputs with a clear change record. Complete and review one phase before starting the next.


### Full adversarial archive runner

When the separate hard-test archive is available, run it from the repository root with:

    python scripts/run_hard_tests.py /path/to/kc_hard_tests hard-results.json hard-results.md

The runner writes both reports and exits non-zero if any case fails or errors. A skipped test is reported separately; it is not counted as a pass. The archive is a supplemental adversarial suite, not a substitute for the phase manifests or the documented cross-phase suite.
