# LS-1.13 — Cross-source generalization and adversarial lexical-semantic evaluation

## Research question

Do the existing lexical-semantic methods retain performance on source-held-out lexicographic examples and on difficult contexts where surface overlap is misleading?

LS-1.13 reuses the frozen LS-1.11 benchmark and the untouched LS-1.12 predictions. It does not retrain, retune, or select a method using test labels.

## Production result and evidence boundary

The production report (Actions run 53275923162; artifact `LS-1.13-generalization-evaluation`) evaluated 83,894 held-out pairs. LS-1.2 coverage was 3.08% with 62.62% selective accuracy; LS-1.3 coverage was 40.60% with 51.47% selective accuracy; LS-1.5 coverage was 3.05% with 62.59% selective accuracy. Counting abstentions as wrong, all-instance accuracy was 1.93%, 20.89%, and 1.91%, respectively. The validation majority baselines achieved 50% overall accuracy at full coverage. These results describe the binary source-sense equality task only.

The rare-sense proxy selected all 83,894 test pairs, so it does not separate rare from frequent cases. The polysemous-lemma slice contained zero rows, so no polysemy comparison is available. Per-source reports are source-stratified results for zero-shot lexical methods; because the methods are not trained on benchmark sources, these are not supervised source-held-out transfer experiments. Semantic-domain and grammatical-construction labels are absent. The high-/low-overlap slices are lexical stress subsets, not newly authored adversarial contexts.

## Implemented evaluation slices

- **Source-stratified zero-shot:** report each primary source separately. The LS methods are not trained on benchmark sources; these are source-wise performance strata, not supervised transfer learning or a training-source holdout.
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
