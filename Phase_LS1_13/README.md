# LS-1.13 — Cross-source generalization and adversarial lexical-semantic evaluation

## Research question

Do the existing lexical-semantic methods retain performance on source-held-out lexicographic examples and on difficult contexts where surface overlap is misleading?

LS-1.13 reuses the frozen LS-1.11 benchmark and the untouched LS-1.12 predictions. It does not retrain, retune, or select a method using test labels.

## Implemented evaluation slices

- **Source-held-out:** report each primary source separately. The LS methods are zero-shot lexical methods, not models trained on one source and fine-tuned on another; the report therefore calls this source-stratified zero-shot transfer, not supervised transfer learning.
- **Rare sense:** mark a test pair rare when at least one source sense ID has no more than five occurrences in the LS-1.11 training pairs for that source and lemma. This is a benchmark-frequency proxy, not a claim about true publisher frequency.
- **Polysemous lemma:** use more than one distinct source sense ID for the lemma in training. This is lexical polysemy, not grammatical-construction ambiguity.
- **High-overlap different-sense:** select the upper 10% by token-set Jaccard overlap among negative (different-source-sense) test pairs.
- **Low-overlap same-sense:** select the lower 10% by token-set Jaccard overlap among positive (same-source-sense) test pairs.

The stress-slice selection is deterministic, uses stable ID tie-breaking, and never changes gold labels. Existing LS-1.12 prediction files are required to cover exactly the frozen test IDs. Metrics include coverage, selective and all-instance accuracy, intervals, source strata, and paired exact McNemar comparisons.

## Cross-domain limitation — not measured yet

The LS-1.11 primary benchmark has source-family and POS labels but no licensed, source-attributed semantic-domain metadata. POS and source family are not semantic domains, so this phase explicitly reports cross-domain evaluation as unavailable rather than inventing domain labels. A future domain extension requires a separately qualified licensed dataset with documented domain labels, stable record identifiers, provenance, and a license permitting the intended benchmark use.

Likewise, the current benchmark does not encode grammatical-construction ambiguity. Polysemous lemmas and lexical-overlap stress slices must not be described as tests of syntactic ambiguity or compositional adversarial understanding.

## Inputs and provenance

- Frozen LS-1.11 primary benchmark and qualification report, with the original row-level source licenses and hashes.
- LS-1.12 prediction artifact for LS-1.2, LS-1.3, LS-1.5, and validation-only majority baselines.
- The phase verifies exact prediction-ID coverage and records SHA-256 hashes for the benchmark and every prediction file.

No new semantic labels are generated. The source sense-ID equality labels remain unchanged. No project human annotation, adjudication, participant study, LLM-generated labels, or human evaluation is used.

## Local validation

```bash
python -m py_compile Phase_LS1_13/build_generalization_report.py
python -m unittest discover -s Phase_LS1_13/tests -v
```

## Production workflow

After a successful LS-1.12 production workflow on `main`, `.github/workflows/ls1_13.yml` downloads its predictions and the frozen LS-1.11 benchmark, builds the stratified report, and uploads `LS-1.13-generalization-evaluation`. Pull requests run fixture tests only.

## Natural-image carrier connection

A nature-image carrier must preserve distinctions the semantic system can actually resolve. Source-held-out and difficult-context evaluations test some of the upstream reliability required before encoding lexical meaning into forest-image paths. This phase does not encode or decode forest images and cannot establish a visual storage advantage.
