# LS-1 — Versioned lexical foundation

**Status:** lexical lookup remains as implemented; a stable OEWN synset-ID alias layer is being added to prevent WNDB storage offsets from being mistaken for source synset identifiers. Source-count reconciliation remains open. See [verified results](RESULTS.md).

## Goal

Add a reusable, deterministic English lexical layer backed by Open English WordNet (OEWN) 2026 core. This is lexical infrastructure, not a sentence parser, POS tagger, word-sense disambiguator, or semantic reasoner.

## Source and licensing

- Resource: Open English WordNet 2026 core, release tag `2026-edition`.
- WNDB asset: `english-wordnet-2026.zip`; SHA-256: `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`.
- Matching source asset: `english-wordnet-2026-yaml.zip`; SHA-256: `3b235f5ab39737a4cd9d6decf70369744ebaea66a674db823cc904cdaacf469a`.
- Publisher-reported core coverage: 136,018 words, 107,535 synsets, 348,517 relations.
- OEWN is CC BY 4.0 and incorporates Princeton WordNet material; retain attribution to both Princeton WordNet and the Open English WordNet team. See `SOURCES.md`.

The two pinned archives are downloaded only when building the local SQLite database. They are not committed to this repository. A local WNDB copy can be supplied with `--source-zip`; supply the matching YAML archive with `--synset-yaml-zip`. The actual import reproduced the published synset count, but its lemma/POS and pointer counts did not match all publisher-reported totals; see [RESULTS.md](RESULTS.md).

## Capabilities

- Unicode NFKC + casefold lookup normalization; original input is preserved in returned records.
- Lemma lookup across noun, verb, adjective and adverb categories.
- WordNet Morphy-style suffix detachment, validated against known lemmas, plus source-provided irregular exception lists.
- Possible lexical parts of speech and all recorded senses; no contextual POS selection.
- Sense-specific definitions, examples (as contained in the gloss), same-synset members and typed synset pointers.
- Exact source release, archive digest, and database metadata.

## Stable synset identifiers

The numeric identifier in an OEWN YAML synset key (for example `00031563-n`) is not interchangeable with the byte offset used internally by a WNDB `data.*` file. The SQLite lexical graph retains WNDB offsets as its internal keys, but also builds a source-versioned `synset_aliases` table. It pairs each YAML lexical entry's ordered sense list with the corresponding WNDB `index.*` offset list, checks the list lengths and targets, and rejects conflicting mappings. Downstream datasets such as SemCor must resolve their stable `oewn-...` IDs through this table; direct numeric substitution is invalid.

The alias mapping records the YAML release URL and SHA-256 in database metadata. The builder reports lexical senses that have no corresponding core WNDB index entry separately rather than silently inventing a target.

## Important boundaries

- WordNet's same-synset members are lexical alternatives for a particular sense, not universally interchangeable words.
- A word with several senses remains ambiguous. LS-1 returns all recorded senses and does not choose one from sentence context.
- Lexical POS availability is not grammatical POS tagging.
- The resource is not exhaustive of English, domain-specific terminology, names, slang, inflections or every usage.
- The Morphy-style lemmatizer is candidate generation, not full morphological parsing; all candidates must exist in the imported lexicon.
- No factual truth, sentence meaning, semantic equivalence, or downstream acquisition improvement is claimed in LS-1.

## Run

From repository root (Python 3.12; PyYAML 6.0.2 is installed from the phase manifest):

```bash
python -m unittest discover -s Phase_LS1/tests -v
python Phase_LS1/run_ls1.py
```

To use already downloaded archives:

```bash
python Phase_LS1/run_ls1.py --source-zip path/to/english-wordnet-2026.zip --synset-yaml-zip path/to/english-wordnet-2026-yaml.zip
```

The generated database is `Phase_LS1/output/lexicon.sqlite` and the report is `Phase_LS1/output/ls1_report.json`. The database is intentionally ignored by Git and is suitable for the phase-runner Actions artifact rather than a repository commit.

## API

```python
from Phase_LS1.lexicon import Lexicon

with Lexicon("Phase_LS1/output/lexicon.sqlite") as lexicon:
    lemmas = lexicon.lemmatize("went", pos="v")
    senses = lexicon.lookup("bank")
```

## Connection to the visual-carrier objective

LS-1 supplies normalized lexical units, distinct senses and typed lexical relations as better upstream knowledge candidates. These structures can later be mapped to mathematical visual structures without collapsing different meanings into one symbol. This phase does not modify PBM/image code or claim that a visual carrier can decode lexical meaning.
