# LS-1.10 — Three-source machine-derived lexical benchmark integration

## Research question

Can DANTE join Wikidata Lexemes and Simple English Wiktionary/Wiktextract in a reproducible, source-stratified same/different-sense benchmark without hiding source imbalance, repeated templates, cross-source overlap, split leakage, or licensing differences?

## Inputs and provenance

- Wikidata Lexemes: CC0-1.0, explicit Lexeme Sense identifiers and usage examples.
- Simple English Wiktionary via Wiktextract: upstream CC BY-SA 4.0 and GFDL terms; contributor-created lexical content. Preserve attribution and source terms.
- DANTE / Foras na Gaeilge: CC BY 4.0. LS-1.9 maps EX examples through their containing FwkSenCnt and uses project-generated structural sense IDs, not upstream DANTE IDs. Wikidata sense URIs are retained; Wiktionary source sense IDs are retained when present, and LS-1.7's deterministic word/POS/sense-ordinal fallback is explicitly marked as project-generated.

Each acquisition snapshot, source commit/hash, normalized input, registry, and output is recorded. Pair records preserve the kind of sense identifier used for each example, so upstream IDs are not confused with structural fallbacks. The aggregate is not assigned a blanket license. Keep per-source license metadata and review CC BY-SA/GFDL obligations before redistributing combined data.

## Candidate construction

The phase normalizes LS-1.7 Wiktionary/Wikidata examples together with the LS-1.9 DANTE JSONL output. It does not change earlier phase artifacts or claim publishers are fully independent.

For each source, lemma, and POS:
- positive pairs use two distinct examples attached to the same explicit source sense ID;
- negative pairs use examples attached to different source sense IDs;
- deterministic hash selection caps per-sense and per-lemma contribution;
- a global lemma hash assigns each lemma to exactly one 80/10/10 split across all three sources.

Before pair generation:
- collapse exact duplicate records within the same sense;
- remove exact example strings reused across distinct sense/lemma contexts, including cross-source overlaps;
- exclude explicit placeholder templates (x/y/z/sth/sb/someone/something/ellipsis) from the primary usage-context candidate while reporting their count;
- remove cross-source high-overlap examples at word-set Jaccard >= 0.90 using trigram candidate generation.

Near-duplicate detection is not proof of full source independence. The report records high-frequency shingles skipped by the bounded candidate generator. Within-source near duplicates across different lemmas remain a stated limitation and are not silently claimed to be eliminated.

## Freeze gate

A candidate is not automatically frozen. Each source must independently contribute:
- both positive and negative pairs in train, validation, and held-out test;
- at least 30 held-out pairs per label;
- at least 10 distinct held-out test lemmas.

These are predeclared minimum yield gates, not observed performance results. If Wikidata remains too small, report the failure and preserve source-stratified counts rather than dilute it in a pooled score. The freeze script writes not_frozen with explicit reasons instead of manufacturing a complete benchmark.

## Machine-only labels and limitations

Labels are derived only from source sense identity. No project human annotation, adjudication, participant study, LLM label generation, or semantic model creates them. Upstream dictionaries are human-curated; this phase does not claim otherwise.

The task measures source-inventory same/different-sense discrimination. It does not establish compositional meaning, broad semantic understanding, or independence of underlying lexicographic evidence. DANTE structural IDs are project-generated and must not be described as native DANTE sense IDs.

## Local commands

    python -m unittest discover -s Phase_LS1_10/tests -v
    python Phase_LS1_10/normalize_three_sources.py --base-examples ls17/examples.jsonl --base-provenance ls17/examples.jsonl.provenance.json --dante-examples ls19/dante_examples.jsonl --dante-provenance ls19/dante_examples.provenance.json --output ls110/examples.jsonl
    python Phase_LS1_10/build_three_source_benchmark.py --input ls110/examples.jsonl --registry Phase_LS1_10/source_registry.json --provenance ls110/examples.jsonl.provenance.json --output ls110/candidate.jsonl --manifest ls110/candidate_manifest.json
    python Phase_LS1_10/freeze_three_source_benchmark.py --manifest ls110/candidate_manifest.json --output ls110/freeze_report.json

All tests use standard-library unittest, not pytest.


## CI validation

- LS-1.10 fixture tests: 9/9 passed (Actions run 53143230308).
- Repository-wide validation: 47/47 unittest suites passed, 158 Python files compiled, 35 manifests validated, and the frozen hard-test archive passed 140/140 (run 53143230377).
- Pull-request CI does not download the three live source archives. Production Actions run 53147688956 completed the full three-source build and uploaded artifact `LS-1.10-three-source-evidence` (artifact ID 18405243155; 239,179,848 bytes). The candidate has 874,850 pairs, but the freeze gate returned `candidate_not_frozen`: DANTE and Simple English Wiktionary meet the declared test minimums; Wikidata does not. See the LS-1.10 production audit in `docs/PHASE_STATUS.md` and the source-qualified follow-on phase LS-1.11.
