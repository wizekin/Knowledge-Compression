# LS-1.5 — Candidate-contrastive lexical evidence

## Research question

Can LS-1.3's increased coverage be made more selective by distinguishing evidence that separates candidate senses from terms shared by every candidate, without trusting shallow role weights?

LS-1.4 measured LS-1.3 at 37.25% coverage and 56.38% selective accuracy, versus LS-1.2 at 12.50% coverage and 64.00% selective accuracy. Polysemous-target selective accuracy for LS-1.3 was 30.22%. LS-1.5 tests one isolated hypothesis; it does not tune weights against the benchmark.

## Method fixed before evaluation

1. Build candidate signatures from definition glosses and same-synset members. The evaluator reuses the LS-1.4 cached lexicon wrapper, which removes quoted source examples from candidate glosses.
2. Collect unique normalized context terms, excluding the target and LS-1.2 stopwords.
3. For each term, count candidate signatures containing it.
4. Weight a term by (candidate count - candidate frequency) / (candidate count - 1). Terms shared by every candidate receive zero; terms unique to one candidate receive one. With one candidate, ordinary lexical support receives weight one.
5. Sum candidate weights. Select only at minimum score 1 and minimum margin 1; otherwise abstain.
6. Preserve LS-1.3 role hypotheses for diagnostic breakdowns, but do not use them to alter scores.

Repeated terms are deduplicated. Thresholds and weights are fixed before running the frozen benchmark.

## Run

After the LS-1.4 workflow has built the pinned lexical database and benchmark:

    python -m unittest discover -s Phase_LS1_5/tests -v
    python Phase_LS1_5/evaluate_ls15.py --database Phase_LS1_1/output/lexicon.sqlite --benchmark Phase_LS1_4/output/benchmark.jsonl --output Phase_LS1_5/output/evaluation.json

## Limits

This remains an intrinsic experiment on OEWN-derived examples and inherited synset labels, not an independent natural-language evaluation. It does not establish general semantic understanding, broad real-world WSD accuracy, compositional correctness, factual truth, compression benefit or visual-carrier usefulness. No human annotation, correction, adjudication, LLM labels or embeddings are used. Tests use standard-library unittest only.

## Results

The full-resource evaluation and comparative results are recorded in [RESULTS.md](RESULTS.md). On the 400 polysemous LS-1.4 cases, LS-1.5 selected 35 (18 correct, 17 incorrect), giving 51.43% selective accuracy at 8.75% coverage. This is a conservative result on an intrinsic OEWN-derived benchmark, not an independent general-WSD result.
