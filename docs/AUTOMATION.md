# Phase automation

## Trigger

The workflow is started by either:
- a manual `workflow_dispatch` with a phase identifier; or
- a commit that adds or updates `phases/<Phase_ID>/phase.json`.

For automatic execution on push, commit all source, tests, and documentation first, then commit `phase.json` last. This manifest is the phase activation marker and prevents partial multi-file uploads from starting prematurely.

## Per-phase execution contract

Each phase directory contains:
- `tests/`: tests for this phase only;
- `run.py`: phase implementation entry point (unless another command is declared);
- `phase.json`: execution manifest.

The workflow runs:

```bash
python -m unittest discover -s "phases/<Phase_ID>/tests" -v
```

Only the selected phase's tests run. After tests pass, the workflow executes the command in `phase.json`. A test failure blocks execution.

## Inputs and outputs

Upstream outputs required by a phase must be versioned in the repository under `outputs/<Upstream_Phase_ID>/`. The manifest declares input paths and the implementation must validate their schema and SHA-256 digests. Generated files go under `outputs/<Phase_ID>/`.

The workflow uploads the test log, execution log, generated outputs/reports, and run metadata containing phase ID, commit SHA, Python version, input hashes, output hashes, and workflow run ID.

Artifacts are evidence of execution, not proof of semantic correctness.

## Status gates

A phase is not complete merely because its tests pass. Completion requires successful execution, output integrity checks, and inspection of actual outputs. Structural consistency and semantic correctness must be reported separately.

## Public repository and Actions

This public repository uses GitHub-hosted Ubuntu runners. Public repositories have free standard GitHub-hosted runner usage under GitHub's applicable limits and policies. Artifact retention and other platform limits still apply.


## Test framework policy: pytest disabled

Pytest is not an approved test runner in this repository. GitHub Actions must not install, invoke, or auto-discover pytest tests. The phase workflow runs only Python's standard-library `unittest` command for the selected phase:

```bash
python -m unittest discover -s "phases/<Phase_ID>/tests" -v
```

The workflow validates the phase manifest and rejects a declared implementation command that invokes `pytest` or `py.test`. Do not add pytest workflows, pytest dependencies, pytest configuration, or pytest-based test commands. This policy applies to automated repository execution; it cannot prevent a person with repository access from manually running arbitrary commands on their own machine.


## Existing root-level phase folders

The workflow supports both `phases/<Phase_ID>/` and existing root-level folders such as `Phase_0_3N/`. A root-level phase folder must contain `phase.json`; its manifest declares the exact `tests_dir` and `run_command`. Commit the manifest last so its push triggers the run only after the implementation and tests are present. The workflow runs only the selected phase's standard-library `unittest` suite.

The workflow commits regenerated files under the selected phase's `output/` directory after its tests and implementation execution succeed. This keeps downstream phases consuming the latest verified output rather than a stale checked-in result. Run logs and metadata remain available in the Actions artifact.
