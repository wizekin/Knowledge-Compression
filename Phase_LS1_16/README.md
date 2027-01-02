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

The source annotations identify senses by stable OEWN synset IDs such as `oewn-00031563-n`. These are **not WNDB byte offsets**. The LS-1 importer now builds a versioned `synset_aliases` table from the matching OEWN YAML release: for each lemma/POS, it pairs the ordered YAML sense IDs with the corresponding WNDB `index.*` offsets, checks cardinality and target existence, and rejects conflicting aliases. LS-1.16 resolves SemCor IDs through this table before candidate matching or training-frequency counting. It does not convert the numeric suffix directly. Both WNDB and YAML release digests are recorded. Gold IDs with no alias remain explicitly unmapped and are excluded rather than guessed. Some tokens carry more than one semicolon-separated OEWN key; all alternatives are retained, and an occurrence is excluded if any gold alternative cannot be mapped. A prediction is correct if it matches any fully mapped gold alternative.

## Split and leakage policy

All sentences from a Brown Corpus document remain in one split. A fixed SHA-256 hash of the document path and declared seed assigns documents to 80% train, 10% validation and 10% test. This split is deterministic and is not an official SemCor split. Test labels are never used to build training sense frequencies. Candidate senses and glosses come from the pinned OEWN database, not test annotations.

Only ambiguous lemma/POS occurrences with a matching OEWN inventory and an in-inventory gold synset enter the primary accuracy denominator. Unambiguous and out-of-inventory counts are reported separately. The report also audits every test gold ID against the complete database synset table, distinguishing IDs absent globally from IDs present globally but not linked to the annotated lemma/POS. This is necessary because a non-zero matched count alone does not establish adequate inventory alignment.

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

## Interpretation limits

SemCor is one corpus and one source family. Its upstream annotations are curated sense labels, not machine-generated labels. Results characterize these deterministic baselines on this corpus only; they do not establish broad language understanding, compositional inference, or general-domain WSD.
