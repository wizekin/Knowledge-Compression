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
