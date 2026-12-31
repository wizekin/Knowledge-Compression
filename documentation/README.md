# Knowledge Compression Documentation Hub

> **The central navigation page for the Knowledge Compression repository.** Use this hub to reach the project definition, current roadmap, implementation phases, evidence, planned work, research gates, and execution instructions. Detailed phase artifacts remain in their phase folders.

**Repository:** [wizekin/Knowledge-Compression](https://github.com/wizekin/Knowledge-Compression) · **Primary branch:** `main` · **Hub established:** 30 December 2026

## Start here

1. [Main repository README](../README.md) — project purpose, current status, and research boundaries.
2. [Project overview](PROJECT-OVERVIEW.md) — objectives, non-goals, reconstruction targets, and success dimensions.
3. [Comparative recommendation assessment](RECOMMENDATION-ASSESSMENT.md) — optional proposals weighed against actual code and roadmap.
4. [Preliminary review alignment](REVIEW-ALIGNMENT.md) — earlier reconciliation; where it conflicts, the comparative assessment takes precedence.
5. [Authoritative roadmap](ROADMAP.md) — the revised seven-phase programme, E001, and the aligned 0.3S–0.3X closure sequence.
6. [Architecture and data flow](ARCHITECTURE.md) — canonical knowledge objects, pattern learning, provenance, PBM carrier, and decoder boundaries.
7. [Phase index](PHASES/README.md) — implemented and historical phases, evidence grades, and source links.
8. [Planned phase branch](PHASES/PLANNED/README.md) — detailed specifications for E001 and 0.3S–0.3X. These are plans, not implementations.
9. [Research gates](RESEARCH-GATES.md) — acceptance rules and limits on claims.
10. [Development workflow](DEVELOPMENT-WORKFLOW.md) — phase folders, tests, manifests, outputs, and GitHub Actions.
11. [Evidence and results](EVIDENCE-AND-RESULTS.md) — actual measurements and their limitations.
12. [Phase status ledger](../docs/PHASE_STATUS.md) · [Automation runbook](../docs/AUTOMATION.md).
13. [Current lexical-semantic track](LEXICAL-SEMANTIC-TRACK.md) — LS-0 through LS-1.6, benchmark evidence, limitations, and the gate before LS-1.7.

## Navigation

| Area | Coverage |
|---|---|
| [Project definition](PROJECT-OVERVIEW.md) | Research objective, natural-image motivation, scope, and non-goals |
| [Review alignment](REVIEW-ALIGNMENT.md) | Confirmed defects, unverified hypotheses, rejected recommendations, and reconciled next steps |
| [Architecture](ARCHITECTURE.md) | Knowledge Capsule, automatic patterns, PBM P4, visual representation, and independent decoding |
| [Roadmap](ROADMAP.md) | Current evidence, E001, 0.3S–0.3X, and the seven main phases |
| [Implemented phases](PHASES/README.md) | Main Phases 0–7, Phase 0.3 closure work, and the active LS lexical-semantic subtrack |
| [Planned phases](PHASES/PLANNED/README.md) | E001 and the dependencies, scope, and gates for 0.3S–0.3X |
| [Governance](RESEARCH-GATES.md) | Field fidelity, exact decoding, automatic reuse, storage, visual usefulness, and stop/go rules |
| [Execution](DEVELOPMENT-WORKFLOW.md) | Local/GitHub Actions execution contract and manifest lifecycle |
| [Evidence](EVIDENCE-AND-RESULTS.md) | Measured results, run records, and outstanding evidence gaps |
| [Lexical-semantic track](LEXICAL-SEMANTIC-TRACK.md) | LS-0, LS-1.1–LS-1.6, LS-EVAL-1, benchmark results and next gate |

## Current repository state — 31 December 2026

The consolidated branch `phase-ls-eval-foundation` contains LS-1.2, LS-1.3, LS-1.4, LS-1.5, LS-1.6 and LS-EVAL-1. Their stacked PRs #11–#16 are open and unmerged. These changes are documented as implemented and validated on that branch, not as already merged into `main`. LS-EVAL-1 has frozen a 2,897-example Wikipedia **entity-disambiguation** benchmark; it is not a WordNet WSD benchmark, and no model score has been produced on it. An independent WSD-compatible source remains the next gate before LS-1.7.

## Project progression and branches

E001 is a text-pattern preflight and does not replace the Knowledge Capsule. S/T provide the minimal canonical and provenance contracts. V-K measures knowledge-record pattern reuse independently of geometry. U-G is optional; W and X close the Phase 0 conformance and decision gates.

```mermaid
flowchart TD
    A["Phase 0: source-linked capsule"] --> B["0.2: incremental source integration"]
    B --> C["0.3: proposition identity"]
    C --> D["0.3B–0.3F: bounded extraction and audits"]
    D --> E["0.3G–0.3N: graph, decomposition and spatial refinement"]
    E --> F["0.3O: abstract visual specification"]
    F --> G["0.3P: synthetic PBM"]
    G --> H["0.3Q: pixel statistics"]
    G --> I["0.3R: Hough hypotheses"]
    J["E001: template induction preflight"] --> K["0.3S: schema + parser"]
    K --> L["0.3T: source provenance"]
    K --> M["0.3V-K: knowledge pattern reuse"]
    L --> M
    F -. "optional source-known geometry" .-> N["0.3U-G: path experiment"]
    G -. "optional carrier fixture" .-> N
    I -. "hypotheses only" .-> N
    K --> O["0.3W: independent decoder"]
    L --> O
    M --> O
    N -. "if implemented" .-> O
    O --> P["0.3X: Phase 0 decision"]
    P --> Q["Main Phase 1"]
    Q --> R["Phases 2–5"]
    R --> S["Phase 6: conditional"]
    R --> T["Phase 7"]
```

**Visual branch detail:** 0.3Q and 0.3R are sibling analyses of the 0.3P PBM. Phase 0.3R reads pixels directly and does not consume the Q report. The current cap flag only shows that the selected peak count reached its configured maximum; omitted-peak accounting still needs correction before any completeness claim.

## How to use this hub

- Use the [roadmap](ROADMAP.md) for dependency order and the [phase index](PHASES/README.md) for actual execution evidence.
- Use the [review alignment](REVIEW-ALIGNMENT.md) to distinguish confirmed implementation gaps from reviewer-reported numbers that have not been reproduced.
- Use each phase's design document for its contract, source code for implementation details, tests for executable checks, and output report for observations.
- A planned page does not imply a phase folder, `phase.json`, tests, generated outputs, or results.
- The opening roadmap in [Phase 0's historical implementation review](../Phase_0/Roadmap%20Implementation%20Review.md) is retained as the original December 2026 design snapshot. The sole active roadmap is [documentation/ROADMAP.md](ROADMAP.md).
- Distinguish structural validity from source-field fidelity, semantic reconstruction from exact source-text recovery, and a PBM data carrier from a natural-image representation.
- Update the hub and phase ledger whenever a phase changes.

## Repository documentation map

### Project-wide documents

- [Project overview](PROJECT-OVERVIEW.md)
- [Review alignment](REVIEW-ALIGNMENT.md)
- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Research gates](RESEARCH-GATES.md)
- [Development workflow](DEVELOPMENT-WORKFLOW.md)
- [Evidence and results](EVIDENCE-AND-RESULTS.md)

### Phase documentation

- [Phase index](PHASES/README.md)
- [Lexical-semantic track](LEXICAL-SEMANTIC-TRACK.md)
- [Planned E001 and 0.3S–0.3X work](PHASES/PLANNED/README.md)
- [Phase 0 README and execution report](../Phase_0/README_PHASE0.md) · [report](../Phase_0/Phase%200%20Execution%20Report.md)
- [Phase 0.2](../Phase_0_2/README.md) · [Phase 0.3](../Phase_0_3/README.md)
- [Phase 0.3B](../Phase_0_3B/README.md) · [0.3C](../Phase_0_3C/README.md) · [0.3D](../Phase_0_3D/README.md) · [0.3E](../Phase_0_3E/README.md) · [0.3F](../Phase_0_3F/README.md)
- [Phase 0.3G](../Phase_0_3G/) through [0.3N](../Phase_0_3N/)
- [Phase 0.3O design/report](../Phase_0_3O/docs/phase03o_design.md) · [output](../Phase_0_3O/output/phase03o_report.md)
- [Phase 0.3P design/report](../Phase_0_3P/docs/phase03p_design.md) · [output](../Phase_0_3P/output/phase03p_report.md)
- [Phase 0.3Q design/report](../Phase_0_3Q/docs/phase03q_design.md) · [output](../Phase_0_3Q/output/phase03q_report.md)
- [Phase 0.3R design/report](../Phase_0_3R/docs/phase03r_design.md) · [output](../Phase_0_3R/output/phase03r_report.md)

### Operational references

- [Phase status](../docs/PHASE_STATUS.md)
- [Actual Actions workflow contract](../docs/AUTOMATION.md)
- [GitHub Actions workflow](../.github/workflows/run-phase.yml)
- [Main repository README](../README.md)
- [Related research projects](../RELATED.md)

## Maintenance rules

1. Roadmap pages describe intended work; phase reports describe executed work.
2. Do not infer completion from a folder existing or a test passing alone.
3. Every planned phase must state objective, inputs, outputs, tests, dependencies, risks, and exit criteria.
4. Commit a phase manifest only after implementation, tests, and documentation are ready.
5. Do not claim natural-image semantics, lossless knowledge recovery, or compression without a direct, controlled measurement.
