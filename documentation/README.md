# Knowledge Compression Documentation Hub

> **The central navigation page for the Knowledge Compression repository.** This hub connects the project definition, architecture, current roadmap, implementation phases, evidence, planned work, research gates, and execution instructions. Detailed phase artifacts remain in their phase folders.

**Repository:** [wizekin/Knowledge-Compression](https://github.com/wizekin/Knowledge-Compression) · **Primary branch:** `main` · **Hub established:** 30 December 2026

## Start here

1. [Main repository README](../README.md) — purpose, boundaries, automation, and current state.
2. [Project overview](PROJECT-OVERVIEW.md) — objectives, non-goals, reconstruction targets, and success dimensions.
3. [Authoritative roadmap](ROADMAP.md) — revised seven-phase programme and planned phases 0.3S–0.3X after Phase 0.3R.
4. [Architecture and data flow](ARCHITECTURE.md) — canonical knowledge objects, evidence, mathematical structures, PBM carrier, and decoder boundaries.
5. [Phase index](PHASES/README.md) — completed/historical phase status and links to source artifacts.
7. [Planned phase branch](PHASES/PLANNED/README.md) — detailed specifications for the next phases. These are plans, not implementations.
8. [Research gates](RESEARCH-GATES.md) — acceptance rules and limits on claims.
9. [Development workflow](DEVELOPMENT-WORKFLOW.md) — phase folders, tests, manifests, outputs, and GitHub Actions.
10. [Evidence and results](EVIDENCE-AND-RESULTS.md) — actual measurements and their limitations.
11. [Phase status ledger](../docs/PHASE_STATUS.md) · [Automation guide](../docs/AUTOMATION.md).

## Navigation

| Area | Coverage |
|---|---|
| [Project definition](PROJECT-OVERVIEW.md) | Research objective, natural-image motivation, scope, and non-goals |
| [Architecture](ARCHITECTURE.md) | Knowledge Capsule records, serialization, PBM P4, visual representation, and independent decoding |
| [Roadmap](ROADMAP.md) | Authoritative main phases, current position, and S–X dependency plan |
| [Implemented phases](PHASES/README.md) | Phase 0 through Phase 0.3R, recorded evidence, and phase links |
| [Planned phases](PHASES/PLANNED/README.md) | Scope, inputs, outputs, tests, dependencies, and gates for 0.3S–0.3X |
| [Governance](RESEARCH-GATES.md) | Fidelity, learning, visual usefulness, storage, provenance, and stop/go discipline |
| [Execution](DEVELOPMENT-WORKFLOW.md) | Local/GitHub Actions execution contract and manifest lifecycle |
| [Evidence](EVIDENCE-AND-RESULTS.md) | Measured results, run records, and outstanding evidence gaps |

## Project progression and branches

The 0.3O–0.3R visual experiments form a branch: Phase 0.3P produces a synthetic PBM, then 0.3Q and 0.3R analyse that same raster independently. They are not a natural-image semantic pipeline.

```mermaid
flowchart TD
    A["Phase 0: source-linked capsule"] --> B["0.2: incremental source integration"]
    B --> C["0.3: qualifier-aware proposition identity"]
    C --> D["0.3B–0.3F: bounded extraction and audits"]
    D --> E["0.3G–0.3N: refinement, graph, decomposition, spatial model"]
    E --> F["0.3O: abstract visual specification"]
    F --> G["0.3P: synthetic PBM"]
    G --> H["0.3Q: pixel statistics"]
    G --> I["0.3R: Hough line candidates"]
    A --> S["Planned 0.3S: capsule schema"]
    S --> T["Planned 0.3T: source provenance"]
    T --> U["Planned 0.3U: mathematical paths"]
    F --> U
    G --> U
    I --> U
    U --> V["Planned 0.3V: pattern reuse"]
    V --> W["Planned 0.3W: independent decoding"]
    W --> X["Planned 0.3X: Phase 0 exit gate"]
    X --> P1["Main Phase 1"]
    P1 --> P2["Phase 2"]
    P2 --> P3["Phase 3"]
    P3 --> P4["Phase 4"]
    P4 --> P5["Phase 5"]
    P5 --> P6["Phase 6 — conditional"]
    P5 --> P7["Phase 7"]
```

**Branch detail:** 0.3Q and 0.3R are siblings. Phase 0.3R reads PBM pixels directly; it does not consume the 0.3Q feature report. Its configured peak cap was reached, so the candidate list is truncated.

## How to use this hub

- Use the [roadmap](ROADMAP.md) for dependency order and the [phase index](PHASES/README.md) for actual execution evidence.
- Use each phase's design document for its contract, source code for implementation details, tests for executable checks, and output report for observed results.
- A planned page does not imply that a phase folder, `phase.json`, tests, generated outputs, or test results exist.
- The revised roadmap in [Phase 0's implementation review](../Phase_0/Roadmap%20Implementation%20Review.md) is the origin of the seven main phases. This hub adds the current execution overlay and planned next packets without silently replacing those goals.
- Distinguish structural validity from semantic correctness, semantic reconstruction from exact source-text recovery, and a PBM data carrier from a natural-image representation.
- Update the hub and phase ledger whenever a phase changes.

## Documentation map

### Project-wide
- [Project overview](PROJECT-OVERVIEW.md)
- [Architecture](ARCHITECTURE.md)
- [Authoritative roadmap](ROADMAP.md)
- [Research gates](RESEARCH-GATES.md)
- [Development workflow](DEVELOPMENT-WORKFLOW.md)
- [Evidence and results](EVIDENCE-AND-RESULTS.md)

### Phase documentation
- [Phase index](PHASES/README.md)
- [Planned phases 0.3S–0.3X](PHASES/PLANNED/README.md)
- [Phase 0 README](../Phase_0/README_PHASE0.md) · [Phase 0 execution report](../Phase_0/Phase%200%20Execution%20Report.md)
- [Phase 0.2](../Phase_0_2/README.md) · [Phase 0.3](../Phase_0_3/README.md)
- [Phase 0.3B](../Phase_0_3B/README.md) · [0.3C](../Phase_0_3C/README.md) · [0.3D](../Phase_0_3D/README.md) · [0.3E](../Phase_0_3E/README.md) · [0.3F](../Phase_0_3F/README.md)
- [Phase 0.3G](../Phase_0_3G/) through [0.3N](../Phase_0_3N/)
- [Phase 0.3O design/report](../Phase_0_3O/docs/phase03o_design.md) · [output](../Phase_0_3O/output/phase03o_report.md)
- [Phase 0.3P design/report](../Phase_0_3P/docs/phase03p_design.md) · [output](../Phase_0_3P/output/phase03p_report.md)
- [Phase 0.3Q design/report](../Phase_0_3Q/docs/phase03q_design.md) · [output](../Phase_0_3Q/output/phase03q_report.md)
- [Phase 0.3R design/report](../Phase_0_3R/docs/phase03r_design.md) · [output](../Phase_0_3R/output/phase03r_report.md)
- [Phase status](../docs/PHASE_STATUS.md) · [Automation](../docs/AUTOMATION.md)

## Maintenance rules

1. Roadmap pages describe intended work; phase reports describe executed work.
2. Do not infer completion from a folder existing or a test passing alone.
3. Every planned phase must state objective, inputs, outputs, tests, dependencies, risks, and exit criteria.
4. Commit a phase manifest only after its implementation, tests, and documentation are ready.
5. Do not claim natural-image semantics, lossless recovery, or compression without a direct controlled measurement.
