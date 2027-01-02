# LS-1.16 — Context-sensitive word-sense evaluation

## Research question

Can the OEWN-backed lexical system select a context-appropriate sense for an individual annotated word occurrence, rather than only comparing two pre-labelled occurrences for same/different sense?

This phase evaluates two deterministic baselines:
- Most-frequent sense (MFS) from training documents.
- Gloss-overlap Lesk, using the held-out sentence context and OEWN synset glosses.

## Dataset and provenance

LS-1.6 already evaluated WiC v1.0 and MCL-WiC as secondary external references. LS-1.16 does not repeat those pairwise tasks. It uses the Global WordNet SemCor reannotation, whose token-level OEWN annotations align directly to OEWN synset IDs and provide explicit sentence/token offsets.

Source: https://github.com/globalwordnet/semcor  
Pinned commit: 8512d600358e22e383a777d22872b42f4487bcaf  
License: CC BY 4.0. Attribution to Princeton WordNet and the Open English Wordnet team is required.

Labels are inherited upstream. This project creates no labels and performs no human annotation or adjudication. This is one source family and therefore a secondary external-reference evaluation, not a multi-source machine-labelled primary benchmark.

The source annotations identify senses by stable OEWN synset IDs such as `oewn-00031563-n`. These are **not WNDB byte offsets**. The LS-1 importer now builds a versioned `synset_aliases` table from the matching OEWN YAML release: for each lemma/POS, it joins each YAML sense key to the WNDB `index.sense` mapping, checks the lemma, POS and target existence, and rejects conflicting aliases. LS-1.16 resolves SemCor IDs through this table before candidate matching or training-frequency counting. It does not convert the numeric suffix directly. Both WNDB and YAML release digests are recorded. Gold IDs with no alias remain explicitly unmapped and are excluded rather than guessed. Some tokens carry more than one semicolon-separated OEWN key; all alternatives are retained, and an occurrence is excluded if any gold alternative cannot be mapped. A prediction is correct if it matches any fully mapped gold alternative.

## Split and leakage policy

All sentences from a Brown Corpus document remain in one split. A fixed SHA-256 hash of the document path and declared seed assigns documents to 80% train, 10% validation and 10% test. This split is deterministic and is not an official SemCor split. Test labels are never used to build training sense frequencies. Candidate senses and glosses come from the pinned OEWN database, not test annotations. The validation documents are reserved and unused in this fixed-baseline phase; no tuning or model selection is performed.

Only ambiguous lemma/POS occurrences with a matching OEWN inventory and an in-inventory gold synset enter the primary accuracy denominator. Unambiguous and out-of-inventory counts are reported separately. The report audits source-alias completeness separately from database presence and lemma/POS association. An annotation with an unmapped alias is classified as unresolved due to that alias, not falsely counted as an ID absent from the database; unmapped alias frequencies are retained for diagnosis. This is necessary because a non-zero matched count alone does not establish adequate inventory alignment.

## Methods and metrics

- MFS: highest training count for lemma/POS; deterministic tie-break by OEWN sense order and synset ID.
- Gloss Lesk: maximum overlap between context lemmas excluding the target and OEWN gloss; ties use training frequency, sense order, then synset ID.
- Accuracy with Wilson 95% interval, coverage, known/unknown gold senses, per-POS and per-Brown-genre results.
- Exact paired two-sided McNemar comparison of MFS and Lesk.

No embeddings, neural models, LLMs, generated labels, or test-set tuning are used.

## Local run

```bash
python -m pip install PyYAML==6.0.2
python -m unittest discover -s Phase_LS1_16/tests -v
python Phase_LS1_16/evaluate_semcor.py --database Phase_LS1/output/lexicon.sqlite --semcor-root data/semcor/data --output-dir Phase_LS1_16/output
```

## Natural-image carrier connection

The output maps a word occurrence and its sentence context to an OEWN synset, with candidate inventory and scoring evidence. These structured records may later be represented as mathematical paths for the natural-image carrier research. This phase does not encode images or claim visual reversibility.

## Production results — 2 January 2027

Production Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/53288819786  
Artifact: `LS-1.16-contextual-wsd-evaluation` (artifact ID `18461129843`).

The full-resource evaluation completed successfully using the pinned SemCor commit and the OEWN 2026 lexical database. The deterministic document-level split contains 174,904 training annotations across 278 documents, 28,356 validation annotations across 39 documents, and 26,311 test annotations across 35 documents. Test documents were held out from training.

| Held-out test measure | Result |
|---|---:|
| Test annotations | 26,311 |
| Ambiguous, in-inventory evaluated occurrences | 21,489 |
| Coverage of test annotations | 81.67% |
| MFS accuracy | 64.78% (13,920/21,489; Wilson 95% CI 64.14–65.41%) |
| Gloss-Lesk accuracy | 52.34% (11,247/21,489; Wilson 95% CI 51.67–53.01%) |
| Gold senses seen in training | 19,531 |
| Gold senses unseen in training | 1,958 |

The paired comparison recorded 3,698 MFS-only correct cases and 1,025 Lesk-only correct cases. The original floating-point McNemar field underflowed to 0.0; the follow-up evaluator repair now preserves the exact rational probability and its base-10 logarithm instead of reporting an underflowed zero. MFS is the stronger of these two baselines on this split; this is not evidence that a learned contextual model has been developed.

The stable-ID alignment audit found all gold aliases mapped for 26,108/26,311 test annotations (99.23%); 203 annotations had at least one unmapped gold alias and were excluded. Seven annotations had a mapped gold synset absent from the OEWN inventory and six had no matching lemma/POS inventory. A further 16 annotations had at least one mapped gold ID not associated with the annotated lemma/POS; multi-gold alternatives and candidate matching are handled by the evaluator. The full report retains POS- and Brown-genre breakdowns, source hashes, exclusion counts, and the frequency of each unmapped source alias. The validation split is recorded for reproducibility but is not used by either fixed baseline.

SemCor source tree SHA-256: `52b286a7d96cc64ea437b0a2d510fb557cb1cf1cbbc144d95983f3ae032b68ea`.  
OEWN database SHA-256: `43af28d173ca974c4a7c5bee79e68a8bc3d103b48fbb6ddac91ab5e56e84ddf6`.  
Stable synset-alias map source SHA-256: `3b235f5ab39737a4cd9d6decf70369744ebaea66a674db823cc904cdaacf469a`.

## Interpretation limits

SemCor is one corpus and one source family. Its upstream annotations are curated sense labels, not machine-generated labels. Results characterize these deterministic baselines on this corpus only; they do not establish broad language understanding, compositional inference, or general-domain WSD.
