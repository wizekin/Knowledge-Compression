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

## Corrected production results — 2 January 2027

Corrected production Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/53295429595  
Artifact: `LS-1.16-contextual-wsd-evaluation` (artifact ID `18465302242`; SHA-256 `de8a77ca91fce7174f5f4ac790fc9528cfdf591a01c1f373aeb19a921629ed95`).

The corrected full-resource evaluation completed successfully on the pinned SemCor snapshot and OEWN 2026 database. The deterministic document-level split remains 174,904 training annotations across 278 documents, 28,356 reserved validation annotations across 39 documents, and 26,311 test annotations across 35 documents. Validation was not used for tuning or model selection.

| Held-out test measure | Result |
|---|---:|
| Test annotations | 26,311 |
| Ambiguous, in-inventory evaluated occurrences | 21,489 |
| Coverage of all test annotations | 81.67% |
| MFS accuracy | 64.78% (13,920/21,489; Wilson 95% CI 64.14–65.41%) |
| Gloss-Lesk accuracy | 52.34% (11,247/21,489; Wilson 95% CI 51.67–53.01%) |
| Gold senses seen in training | 19,531 |
| Gold senses unseen in training | 1,958 |

MFS produced 3,698 correct predictions that Lesk missed; Lesk produced 1,025 correct predictions that MFS missed. The exact two-sided McNemar probability is retained as an exact rational in the report; its base-10 logarithm is -350.1763862348762. The ordinary floating-point value underflows and is therefore represented as `null` with `float_p_value_underflow=true`, not as a false literal zero. MFS is the stronger of these two deterministic baselines on this split; this does not establish a learned contextual model.

### Corrected gold-alignment audit

| Audit outcome | Count |
|---|---:|
| Test annotations with every gold alias mapped | 26,108 |
| Test annotations with at least one unmapped alias | 203 |
| Gold aliases mapped / unmapped | 26,189 / 203 |
| Gold IDs found somewhere in OEWN database | 26,108 |
| Gold IDs confirmed absent from database | 0 |
| Gold IDs unresolved because an alias was unmapped | 203 |
| Gold IDs found globally but not associated with annotated lemma/POS | 16 |
| Distinct unmapped source aliases | 85 |

The 203 unresolved annotations are no longer misreported as database-absent IDs. The 16 global-ID/lemma-POS mismatches remain a separate diagnostic category. Seven test annotations had a mapped gold synset absent from the OEWN candidate inventory, and six had no matching lemma/POS inventory; these remain separately reported exclusions. POS-level counts and the frequency of each unmapped alias are retained in the JSON artifact.

SemCor source tree SHA-256: `52b286a7d96cc64ea437b0a2d510fb557cb1cf1cbbc144d95983f3ae032b68ea`.  
OEWN database SHA-256: `43af28d173ca974c4a7c5bee79e68a8bc3d103b48fbb6ddac91ab5e56e84ddf6`.  
Stable synset-alias map source SHA-256: `3b235f5ab39737a4cd9d6decf70369744ebaea66a674db823cc904cdaacf469a`.

## Interpretation limits

SemCor is one corpus and one source family. Its upstream annotations are curated sense labels, not machine-generated labels. Results characterize these deterministic baselines on this corpus only; they do not establish broad language understanding, compositional inference, or general-domain WSD.
