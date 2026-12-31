# LS-1.6 — Relation-aware lexical evidence

## Research question
Can typed lexical-network relations add useful, traceable evidence to LS-1.5's conservative candidate-contrastive scorer without replacing its abstention policy or confusing graph association with contextual truth?

## Fixed method
- Preserve LS-1.5's base definition and same-synset-member signatures and candidate-discrimination weighting.
- Add terms from directly linked OEWN synsets for a fixed allowlist of semantic relation symbols.
- Remove quoted examples from related glosses to avoid leaking source examples.
- Deduplicate relation terms per target candidate.
- Apply a fixed 0.5 multiplier to relation-neighbour evidence, then candidate-contrastive weighting. Terms shared across all candidate neighbourhoods contribute zero.
- Keep LS-1.5 minimum score and margin thresholds unchanged (1.0 each).
- Do not use LS-1.3 grammatical-role hypotheses as score weights.
- Evaluate against the exact LS-1.4 benchmark digest; no threshold tuning.

## Why this is the next experiment
LS-1.5 improved selective accuracy on the polysemous subset but covered only 8.75%. Its candidate signatures use definitions and same-synset members only. LS-1.6 tests whether explicit lexical-network neighbourhoods provide additional evidence while discounting their weaker, indirect relationship to the target context.

## Run
```bash
python -m unittest discover -s Phase_LS1_6/tests -v
python Phase_LS1_6/evaluate_ls16.py --database Phase_LS1_1/output/lexicon.sqlite --benchmark Phase_LS1_4/output/benchmark.jsonl --output Phase_LS1_6/output/evaluation.json
```

## Limits
OEWN relations are lexical-network links, not contextual entailments. A related concept may be topically associated but irrelevant in a particular sentence. Relation neighbourhoods can introduce noise; this is why evidence is discounted and must remain discriminative. Results are intrinsic to an OEWN-derived benchmark, not independent real-world WSD. No human annotation, LLM labels, embeddings or compression/visual-carrier claims.

## Results

The full-resource evaluation and comparative results are recorded in [RESULTS.md](RESULTS.md). On the 400 polysemous LS-1.4 cases, LS-1.6 selected 34 (20 correct, 14 incorrect), giving 58.82% selective accuracy at 8.50% coverage. The difference from LS-1.5 is descriptive, confidence intervals overlap, and coverage remains low.
