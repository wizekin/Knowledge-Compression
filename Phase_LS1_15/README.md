# LS-1.15 — Integrated lexical-semantic evaluation

## Research question

When the existing LS-1.12 lexical/contextual methods produce paired sense predictions, what additional diagnostic information is available from the typed OEWN semantic network exposed by LS-1.14? Does the combined inspection reveal where lexical predictions coincide, differ, or connect through recorded semantic relations?

## Method

LS-1.15 consumes, without changing:
- the frozen LS-1.11 primary benchmark and qualification report;
- the LS-1.12 prediction files for LS-1.2, LS-1.3 and LS-1.5;
- the pinned Open English WordNet 2026 SQLite database used by LS-1.14.

For every held-out pair and each existing system, it validates exact prediction-ID coverage and gold/source/POS/lemma agreement, then inspects the two predicted OEWN synset IDs against the typed graph. It reports same-synset identity, direct directed relation presence, and directed reachability within three recorded edges. It also reports graph-feature availability and source/POS strata. It writes per-system JSONL traces and a hash-bound report.

## Interpretation boundary

This is an integrated diagnostic, not a new classifier, training stage, or independent semantic-accuracy benchmark. It does not combine graph features into a new prediction, change abstentions, or use test labels to tune anything. The benchmark's source-sense equality labels remain unchanged. OEWN relation paths are resource-internal evidence; missing paths do not prove unrelatedness, and multi-hop paths are not transitive entailments. A 100% structural pointer lookup in LS-1.14 is not semantic accuracy.

No human annotation, adjudication, participant study, LLM-generated labels, embeddings, or neural models are used. The frozen benchmark still lacks licensed semantic-domain and grammatical-construction labels, so those capabilities remain unevaluated.

## Natural-image carrier connection

The integrated records preserve each predicted sense ID and typed graph path as distinct, traceable structures. These are candidate mathematical path records for later nature-image carrier research. LS-1.15 does not encode natural images, demonstrate pixel-level reversibility, or claim a visual storage advantage.

## Run

The production workflow acquires the frozen LS-1.11 artifact, rebuilds the pinned OEWN database, recreates the LS-1.12 predictions on the unchanged test split, and runs this integrated evaluator:

```bash
python -m unittest discover -s Phase_LS1_15/tests -v
python Phase_LS1_15/evaluate_integrated.py --benchmark PATH --qualification-report PATH --predictions-dir PATH --database Phase_LS1/output/lexicon.sqlite --output-dir PATH
```
