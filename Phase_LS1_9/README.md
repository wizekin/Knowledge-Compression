# LS-1.9 — DANTE schema mapping and sense-example extraction

## Research question

Can DANTE's actual XML hierarchy associate usage examples with one lexical sense without guessing or relying on nonexistent upstream sense-ID attributes?

## Source evidence inspected

The LS-1.8 acquisition artifact records the DANTE snapshot:
- Repository: https://github.com/lexicalcomputing/dante
- License: CC BY 4.0; preserve DANTE/Foras na Gaeilge attribution and source CITATION.cff.
- XML: 138,822,981 bytes; SHA-256 f10ad12d0543a136ab63e86e8f6ade350f05cd5b22fb3bda5ade0715e669785b.
- Root: dps-data; 3,373,013 elements and 1,047 distinct XML paths.
- Observed counts: 41,776 Entry, 40,298 Entry/DEnt, 102,401 FwkSenCnt, 101,284 MEANING, and 101,256 POS elements.

The observed hierarchy supports this mapping:
- dps-data/Entry/DEnt/HwdGp/HWD: headword;
- DEnt/FwkSenCnt: sense-container candidate;
- FwkSenCnt/POS @code: part of speech;
- FwkSenCnt/MEANING: meaning/context description;
- EX elements below an ExCnt within the same FwkSenCnt: examples structurally contained by that sense.

The inspected XML exposes no explicit sense/example ID attributes. LS-1.9 therefore creates reproducible project-local IDs from the exact source SHA-256 and structural ordinals (Entry, DEnt, FwkSenCnt, example). These are not DANTE IDs. The relationship is based on XML containment, not text-similarity inference.

## Extraction policy

The streaming ElementTree adapter processes one Entry at a time and writes JSONL plus provenance. It retains source commit/hash, license, XML path, structural coordinates, lemma, POS, meaning, grammar codes, example text, and explicit b spans as offsets. It emits only a sense with exactly one non-empty headword, POS code, and meaning; ambiguous/incomplete senses are rejected. Examples in nested syntactic/collocation structures are retained with their path. Duplicates are preserved for later leakage auditing.

No benchmark labels, source-independence claim, or semantic-accuracy claim is produced by this phase.

## Validation

Fixture tests cover adjacent senses with distinct examples, marked spans, nested ExCnt paths, ambiguity rejection, deterministic structural IDs, and malformed XML. Tests use standard-library unittest; pytest is not used.

## Run locally

~~~bash
python -m unittest discover -s Phase_LS1_9/tests -v
python Phase_LS1_9/extract_dante_examples.py --input dante.xml --output dante_examples.jsonl --source-commit DANTE_COMMIT
~~~

## Exit criteria and remaining limits

The live extraction workflow must report exact source commit/hash and attribution; accepted/rejected sense/example counts; non-empty extraction; deterministic output hashes; retained structural paths and marked spans; and a source-level duplicate/leakage audit before LS-1.10 benchmark integration.

All five fixture tests passed in GitHub Actions run 53139270195. Repository-wide run 53139270067 also passed 46/46 unittest suites, compiled 153 Python files, validated 34 manifests, and passed 140/140 frozen hard tests. Fixture tests verify the adapter's declared rules, not every production XML edge case. The full extraction must be reviewed before claiming that all DANTE records are correctly represented. DANTE content is human-lexicographer source content; only this project's transformation and any derived labels are machine-generated.
