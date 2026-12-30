# Knowledge Compression — Phase 0.3H
## Context and Proposition Refinement

### Purpose
Phase 0.3H adds deterministic, source-traced refinements to the actual Phase 0.3E development records, using the review targets identified by the Phase 0.3G audit. It does not replace the Phase 0.3E extractor or rewrite its predictions.

### What it does
- Preserves each original Phase 0.3E prediction verbatim as a JSON object inside the H output.
- Uses source-manifest provenance to constrain contextual links to adjacent records from the same source and exact source locator.
- Marks D08's “The facility” antecedent as a **resolved contextual candidate**, linked to D07's “first commercial cavern storage facility for hydrogen in Europe”.
- Marks D17's “This” as an **event-reference candidate requiring review**, linked to D16; it does not assert a unique referent.
- Leaves D01's “They” unresolved because its antecedent is absent from the supplied corpus.
- Leaves D18's “which” attachment unresolved because the deterministic evidence does not settle its antecedent.
- Separates selected destination, purpose, operator, and explanatory clauses (D01, D09, D16).
- Preserves quantitative and temporal operators, including around/approximately, from, at the end of, mid-year, more than, and up to.
- Checks that every newly added source span is an exact substring at its recorded character offsets.
- Keeps all Phase 0.3E `UNSUPPORTED` statuses unchanged.

### What it does not do
- It is not a general coreference resolver or general English semantic parser.
- It does not prove the contextual candidates are correct; they are labelled candidates and trace back to the cited source sentence.
- It does not validate the truth of the source claims, independently corroborate sources, or establish extraction accuracy.
- It does not turn the 24-sentence development set into held-out test data.
- It does not encode propositions into natural images, discover image paths, or demonstrate compression.

### Input layout
The ZIP contains the exact Phase 0.3E input artifacts copied from the corrected Phase 0.3G package:

```text
inputs/Phase_0_3G/Phase_0_3E/
  development/development_sentences.json
  docs/source_manifest_for_development.json
  output/predictions.json
  output/unsupported.json
  output/run_summary.json
```

`docs/phase03g_input_basis.json` is a compact snapshot of the Phase 0.3G report retrieved from Google Drive. The complete G reports remain in Drive.

### Requirements
- Python 3.10 or newer
- Standard library only; no pip installation required

### Run on Windows / VS Code
Open a terminal in the extracted `Phase_0_3H` directory:

```powershell
python -m unittest discover -s tests -v
python phase03h_refine.py
```

To choose custom input/output directories:

```powershell
python phase03h_refine.py --input-dir .\inputs\Phase_0_3G\Phase_0_3E --output-dir .\output
```

### Output files
- `output/phase03h_refinements.json` — full machine-readable results, original predictions, refinements, contextual links, evidence spans, and limitations.
- `output/phase03h_report.md` — human-readable summary.

### Expected JSON structure
Top-level fields include `phase`, `input_sha256`, `input_sentence_count`, `phase03e_status_counts`, `context_reference_status_counts`, `new_evidence_spans`, `new_evidence_spans_exact`, `new_evidence_spans_not_found`, and `records`.

Each record contains the unchanged original prediction, refinements, context references, review flags, and trace-check counts.

### Relationship to the main Knowledge Compression idea
Refined propositions and typed relations may eventually provide semantic graph nodes and edges. Those structures could later be investigated as meaningful landmarks and paths in natural images. Phase 0.3H only improves text-side proposition structure and traceability; it does not yet map knowledge onto natural-image patterns.

### Execution status
Source code, test cases, documentation, and bundled inputs have been prepared. The tests have **not** been run in the user's environment. Do not treat this package as tested until the user runs the commands above and shares the output.
