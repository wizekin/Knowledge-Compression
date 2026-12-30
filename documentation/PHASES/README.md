# Phase Index

The phase folders are the implementation record. The [roadmap](../ROADMAP.md) defines intended order; the [status ledger](../../docs/PHASE_STATUS.md) provides the concise repository-wide status.

## Status legend

- **Complete for bounded scope:** the declared experiment ran and recorded checks; the larger project objective may remain open.
- **Partial / historical:** useful artefacts exist but the main objective remains open or evidence is incomplete.
- **Planned:** documentation only; no implementation or result is implied.
- **Conditional:** continue only when earlier controlled evidence justifies it.

## Implemented and historical phases

| Phase | Scope | Recorded status | Entry |
|---|---|---|---|
| 0 | Source-linked capsule, numeric serialization, PBM bitstream, fixed queries | Partial pass; exact carrier/canonical round-trip, but compressed numeric stream larger than compressed text baseline | [README](../../Phase_0/README_PHASE0.md) · [report](../../Phase_0/Phase%200%20Execution%20Report.md) |
| 0.2 | Incremental fourth-source integration | Pass for structural integration only; no storage advantage | [README](../../Phase_0_2/README.md) |
| 0.3 | Qualifier-aware proposition identity | Complete for 12 manually structured pairs; not an NLP test | [README](../../Phase_0_3/README.md) |
| 0.3B | Same-author sentence/slot agreement fixture | Development consistency only; not independent accuracy | [README](../../Phase_0_3B/README.md) |
| 0.3C | Bounded deterministic extraction | Complete for supplied development forms only | [README](../../Phase_0_3C/README.md) |
| 0.3D | Negative coverage/generalization probe | 0/24 matches, 24/24 abstentions; not an accuracy score | [README](../../Phase_0_3D/README.md) |
| 0.3E | Experimental proposition frames | Development prototype; no generalization claim | [README](../../Phase_0_3E/README.md) |
| 0.3F | Structural/provenance audit | 52 source spans checked; not semantic truth | [README](../../Phase_0_3F/README.md) |
| 0.3G | Structural audit extension | Historical audit; no accuracy claim | [folder](../../Phase_0_3G/) |
| 0.3H | Referent, slot, and qualifier refinement | Historical user-reported tests | [folder](../../Phase_0_3H/) |
| 0.3I | Expanded structural audit | Historical user-reported tests | [folder](../../Phase_0_3I/) |
| 0.3J | Candidate proposition graph | Historical graph artefact; not semantic validation | [folder](../../Phase_0_3J/) |
| 0.3K | Graph structural validation | Historical structural validation | [folder](../../Phase_0_3K/) |
| 0.3L | Proposition decomposition | Historical user-reported tests; artefacts retained | [folder](../../Phase_0_3L/) |
| 0.3M | Spatial model | Historical user-reported tests; artefacts retained | [folder](../../Phase_0_3M/) |
| 0.3N | Corrected spatial refinement | 14/14 CI tests; regenerated output and digest checked | [folder](../../Phase_0_3N/) |
| 0.3O | Abstract visual specification | 18/18 CI tests; 6 locations, 3 relations, 6 measurements, 8 qualifiers, other callouts | [design](../../Phase_0_3O/docs/phase03o_design.md) · [report](../../Phase_0_3O/output/phase03o_report.md) |
| 0.3P | Synthetic PBM P4 reference rendering | 21/21 CI tests; 28 primitives rendered | [design](../../Phase_0_3P/docs/phase03p_design.md) · [report](../../Phase_0_3P/output/phase03p_report.md) |
| 0.3Q | Pixel-only statistics and multi-scale occupancy | 19/19 CI tests; 595 connected components | [design](../../Phase_0_3Q/docs/phase03q_design.md) · [report](../../Phase_0_3Q/output/phase03q_report.md) |
| 0.3R | Pixel-only Hough line candidates | 11/11 CI tests; peak cap reached and candidate set truncated | [design](../../Phase_0_3R/docs/phase03r_design.md) · [report](../../Phase_0_3R/output/phase03r_report.md) |

## Visual prototype branch: O–R

```mermaid
flowchart TD
  N["0.3N: spatial model"] --> O["0.3O: visual specification"]
  O --> P["0.3P: synthetic PBM"]
  P --> Q["0.3Q: pixel statistics"]
  P --> R["0.3R: Hough line candidates"]
```

Q and R are sibling analyses of P. R does not use Q's report; it reads the P PBM directly. Its peak limit was reached.

## Planned phases after 0.3R

See [0.3S–0.3X specifications](PLANNED/README.md). The sequence is: S schema, T source provenance, U mathematical paths, V pattern reuse benchmark, W independent decoder, X integrated Phase 0 exit gate. These are not executable yet.

## Inspecting a phase

For any implemented phase, inspect its design/README, manifest when present, tests, generated outputs, and execution report. Do not infer success from a folder existing. User-reported test results remain labelled as such in [Phase status](../../docs/PHASE_STATUS.md).
