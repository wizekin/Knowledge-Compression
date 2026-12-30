# Phase 0.3C — Deterministic Sentence Extraction

## Purpose
Convert the Phase 0.3B sentence-only input into traceable structured propositions using a small, explicit Python rule set.

## Important boundary
This is a bounded pattern extractor, not a general language-understanding model. It does not verify facts against sources, reconcile propositions with a knowledge capsule, or establish semantic understanding. Unsupported inputs are reported without guessing.

## Input isolation and development-set boundary
`run_phase03c.py` reads only the canonical sibling input `../Phase_0_3B/blind_sentences.json` (or the path passed with `--input`). The duplicate nested copy has been removed. It does not open `gold_annotations.json`, `interpretations.json`, or `evaluation.json`. The SHA-256 of the exact input bytes is written to `output/run_summary.json`.

## Run

```bash
python run_phase03c.py
```

Optional paths:

```bash
python run_phase03c.py --input path/to/sentences.json --output path/to/output
```

## Outputs
- `output/predictions.json`: extracted proposition, matched rule ID, source text offsets for captured slots, and limitations.
- `output/unsupported_patterns.json`: inputs for which no implemented pattern matched.
- `output/run_summary.json`: counts, input hash, and explicit leakage/evidence-verification flags.

## Rule coverage
The initial rule set targets the 15 sentence forms in the supplied Phase 0.3B development set. The rules were authored for these forms; the set is not held out from development and is not a representative benchmark of English.

## Evaluation
Gold annotations must be evaluated separately and only after predictions are frozen. A comparison against the Phase 0.3B gold file is a diagnostic compatibility check only: the old gold was authored in the same development exercise as the old interpretations, so it is not independent ground truth.
