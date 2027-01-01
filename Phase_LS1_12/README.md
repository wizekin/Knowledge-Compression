# LS-1.12 — Primary machine-labelled lexical-semantic evaluation

## Research question

How well do the existing LS-1.2, LS-1.3 and LS-1.5 methods transfer to the untouched test split of the LS-1.11 primary benchmark, whose labels are derived from source sense-identity relations?

This is the first evaluation of the qualified multi-source primary benchmark. It does not modify or tune the evaluated methods.

## Inputs and gating

The production workflow downloads the `LS-1.11-source-qualified-benchmark` artifact from the completed LS-1.11 Actions run. The evaluator refuses to proceed unless:

- the qualification report has format `KC-LS111-SOURCE-QUALIFIED-BENCHMARK` and status `frozen`;
- at least two source families are included;
- every row belongs to a qualified source and carries that source's registered license;
- the primary JSONL SHA-256 matches the qualification report;
- IDs are unique, labels agree with the two explicit source sense IDs, and lemma split isolation holds;
- train, validation and test rows are present for each primary source.

No supplementary LS-1.11 candidate is pooled into the primary score.

## Prediction protocol

1. Preserve LS-1.11's global lemma train/validation/test assignments.
2. Resolve a target occurrence only when exactly one token in the sentence matches the row lemma using the pinned OEWN lemmatizer. Source POS labels are normalized to OEWN's `n/v/a/r` codes; unrecognized source labels use an unconstrained lookup and are explicitly counted as `unique_target_pos_unconstrained` when a unique target is found. Missing or repeated target occurrences are not guessed; they count as abstentions.
3. Run LS-1.2 lexical overlap, LS-1.3 role-weighted overlap and LS-1.5 candidate-contrastive overlap with their existing fixed thresholds and weights.
4. Each method predicts SAME only when both occurrences are selected and their predicted OEWN synset IDs are equal; it predicts DIFFERENT when both are selected and the IDs differ. If either occurrence abstains, the pair abstains.
5. Use validation labels only to estimate global-majority and per-source-majority baselines. Do not tune or select methods using test labels.

This is a cross-inventory transfer test: gold labels express equality of source-specific sense IDs, while predictions express equality of OEWN synset IDs. There is no direct cross-inventory sense-ID alignment. The task therefore tests whether OEWN-based contextual decisions preserve same/different distinctions on external lexicographic examples; it is not fine-grained source-sense identification.

## Metrics

For every method and baseline, report:
- test count, selected count, abstentions and coverage;
- selective accuracy and Wilson 95% interval;
- all-instance accuracy with abstentions counted wrong and Wilson 95% interval;
- precision, recall, specificity, F1 and balanced accuracy (abstentions count as errors);
- per-source and per-POS metrics;
- paired exact two-sided McNemar comparisons across all methods and baselines;
- target-span resolution counts and SHA-256 hashes of benchmark, OEWN database and prediction files.

Pooled scores never replace per-source scores. The benchmark has no independently verified semantic-domain or ambiguity strata; this phase does not invent them. Confidence intervals reflect binomial sampling uncertainty, not uncertainty about source construction or label validity.

## Interpretation limits

- The benchmark is machine-labelled by deterministic equality/inequality of source sense IDs; upstream lexicographic content may itself have human origins.
- Different source publishers do not prove independent underlying evidence.
- A same/different-sense result is not broad semantic understanding, full WSD, compositional semantic correctness or factual verification.
- OEWN sense predictions are not aligned directly to DANTE, Wiktionary or Wikidata sense IDs.
- No project human annotation, adjudication, LLM-generated labels or human studies are used.
- No test-set tuning is permitted.

## Local validation

```bash
python -m py_compile Phase_LS1_12/evaluate_primary.py
python -m unittest discover -s Phase_LS1_12/tests -v
```

## Natural-image carrier connection

Meaning evaluation is upstream of the nature-image carrier objective. A carrier should not encode a word-sense distinction that the semantic system has not reliably resolved. LS-1.12 evaluates only binary lexical-sense discrimination; it does not encode or decode information in forest images or establish a visual storage advantage.
