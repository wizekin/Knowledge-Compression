# Knowledge Compression — Phase 0.3G
## Artifact integrity and evidence-trace audit

### Purpose
Phase 0.3G audits the **actual Phase 0.3E archive structure**. It does not assume a file named `phase03e_predictions.json`.

The runner reads these exact paths beneath `inputs/Phase_0_3E/`:

```text
inputs/Phase_0_3E/
├── development/
│   └── development_sentences.json
└── output/
    ├── predictions.json
    ├── unsupported.json
    └── run_summary.json
```

These files were copied from `Knowledge_Compression_Phase_0_3E.zip` without renaming their internal paths.

### What the audit checks
1. Input/prediction correspondence and ID integrity. In the real Phase 0.3E schema, `predictions.json` contains all 24 records, including both `CANDIDATE_MATCH` and `UNSUPPORTED` statuses; `unsupported.json` is a secondary list of the 10 unsupported records. The audit checks that this secondary list exactly mirrors the prediction statuses.
2. Prediction sentence text against the canonical input sentence.
3. Run-summary sentence/status counts and input SHA-256, counting statuses inside `predictions.json` rather than assuming that file contains only successful matches.
4. Evidence offsets: integer offsets, bounds, and exact equality between `sentence[start:end]` and the stored evidence text.
5. Evidence-slot correspondence: evidence slots must exist in `proposition.slots`.
6. Slot grounding: flags slots that have no direct source span and values that do not match their linked evidence text. These are review flags, not automatic proof of error; some values are rule-supplied constants or normalized forms.
7. Overlapping or repeated evidence spans.
8. Heuristic review prompts for pronouns/demonstratives, compound/qualified sentences, and approximate/bounded quantities or dates.
9. A narrow arithmetic check for route-composition slots, preserving the distinction between an exact total and a lower bound such as “more than 50 km”.

### What it cannot establish
- Whether a captured slot has the correct meaning.
- Whether the extractor omitted an important slot or an entire proposition.
- Whether pronouns are correctly resolved from preceding context.
- Whether source claims are factually true or supported by the original webpages.
- Whether extraction generalizes to unseen English sentences.

A valid character span only establishes that the quoted characters occur at the recorded offsets. It does not establish semantic correctness. The 24 Phase 0.3E sentences remain development data because the frame rules were designed after inspecting them. The 14/24 match count is development coverage, not accuracy or generalization.

### Run on Windows
Requires Python 3.10+; standard library only.

Open a terminal in the `Phase_0_3G` folder and run:

```powershell
python audit_phase03g.py
```

Optional custom paths:

```powershell
python audit_phase03g.py --input-dir .\inputs\Phase_0_3E --output-dir .\output
```

### Outputs
- `output/phase03g_audit.json` — machine-readable audit report.
- `output/phase03g_audit.md` — human-readable issue summary.

Each issue includes a stable code, severity, sentence ID when applicable, and details. Severity meanings:
- `ERROR`: artifact inconsistency or invalid trace structure.
- `WARNING`: potentially problematic slot grounding or a condition requiring human review.
- `INFO`: a review prompt; not necessarily an error.

### Automated tests
Run from this folder:

```powershell
python -m unittest discover -s tests -v
```

Tests are supplied but have **not been run by the assistant**. Run them locally and share the output before treating the phase as verified.

### Connection to the main Knowledge Compression idea
If propositions and their relations are eventually validated, they may form candidate semantic graph nodes and edges. Those structures could later be explored as semantic landmarks for mathematical paths and patterns in natural images. Phase 0.3G only audits text-derived records and source traces; it does not discover image patterns, assign semantics to image paths, encode text into images, or demonstrate compression.
