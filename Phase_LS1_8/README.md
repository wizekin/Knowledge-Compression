# LS-1.8 — Independent lexical-source expansion: DANTE qualification

## Research question

Can a separately developed, openly licensed English lexicographic resource supply enough sense-linked usage examples to address the severe source imbalance in LS-1.7?

## Candidate source

DANTE (Database of ANalysed Texts of English) is published by Foras na Gaeilge and released under CC BY 4.0. Its repository describes a lexicographic resource built from a custom 1.7-billion-word corpus, with sense-specific linguistic records supported by unedited corpus examples. The public repository stores the XML dataset using Git LFS.

- Repository: https://github.com/lexicalcomputing/dante
- License declaration: https://github.com/lexicalcomputing/dante/blob/main/CITATION.cff
- License: https://creativecommons.org/licenses/by/4.0/
- Source family: DANTE / Foras na Gaeilge (distinct from Wikidata and Wiktionary).
- Attribution must be preserved in any derived dataset and documentation.

DANTE is a lexicographic work created by human lexicographers. LS-1.8 does not claim otherwise. The intended benchmark labels would be generated mechanically from the source's explicit sense membership, with no new project human annotation or adjudication. The examples are source evidence, not AI-generated text.

## Implemented in this stage

The inspect_dante_xml.py utility performs streaming XML structural reconnaissance. It records the exact input byte count and SHA-256, element/path counts, a small sample of attributes and text per path, and paths containing ID-like attributes. It does not assume a schema and does not generate benchmark labels.

This is deliberate: the dataset is a large XML LFS object, and the actual element/attribute structure must be inspected before writing an extractor. Guessing XML paths would risk silently attaching examples to the wrong sense.

## Workflow

On pushes to main, GitHub Actions:
1. clones the public DANTE repository;
2. retrieves its Git LFS object;
3. records the LFS source hash and license metadata;
4. runs the streaming structure inspector;
5. uploads the structural report and source provenance as an artifact.

Pull-request CI runs standard-library unit tests only and does not download the 139 MB external dataset.

## Exit criteria

This is a source-qualification stage, not yet a benchmark freeze. It passes only when:
1. the actual XML schema is inspected from the pinned LFS object;
2. sense identifiers, lemma/POS fields, and example spans can be linked without ambiguity;
3. attribution and CC BY 4.0 provenance are retained;
4. an adapter can demonstrate correct mapping on source-grounded fixtures;
5. exact and near-duplicate checks run against LS-1.7 sources and across all splits;
6. the resulting DANTE source contributes enough independent test cases to support a separate source-level evaluation.

If the XML cannot support reliable sense-to-example mapping, DANTE will be rejected rather than coerced into the benchmark.

## Run locally

    python -m unittest discover -s Phase_LS1_8/tests -v
    python Phase_LS1_8/inspect_dante_xml.py --input dante.xml --output dante_structure.json

Only Python's standard-library unittest is used; pytest is not used.
