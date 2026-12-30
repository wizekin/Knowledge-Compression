# Phase 0.3B — Sentence-only Development Set

This folder contains 15 sentence-only inputs, a first structured interpretation pass, same-author target annotations, and a deterministic slot-comparison script.

## Purpose
Provide a small development fixture for the Phase 0.3C bounded rule extractor. The input file \`blind_sentences.json\` separates the sentence text from the structured annotations, so the extractor can be run without reading those annotation files.

## Evaluation boundary
The interpretations and target annotations were authored in the same development exercise. The included 15/15 sentence and 114/114 slot comparisons are reproducibility/consistency checks only—not independent accuracy, blind evaluation, or held-out generalization results.

## Files
- \`blind_sentences.json\`: 15 sentence-only records.
- \`interpretations.json\`: developer-authored interpretation pass.
- \`gold_annotations.json\`: developer-authored target annotations.
- \`score_phase03b.py\` and \`output/evaluation.json\`: deterministic same-author comparison.
- \`BLIND_INPUT_SHA256.txt\`: frozen input hash.
- \`Phase 0.3B Execution Report.md\`: full methodology, results and limitations.

Phase 0.3C uses only the sentence-only file. It does not read the interpretations or gold annotations at runtime.
