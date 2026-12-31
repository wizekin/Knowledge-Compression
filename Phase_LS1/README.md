# LS-1 — Versioned lexical foundation

**Status:** complete for the implemented WNDB lexical-index scope; source-count reconciliation remains open. See [verified results](RESULTS.md).

## Goal

Add a reusable, deterministic English lexical layer backed by Open English WordNet (OEWN) 2026 core. This is lexical infrastructure, not a sentence parser, POS tagger, word-sense disambiguator, or semantic reasoner.

## Source and licensing

- Resource: Open English WordNet 2026 core, release tag `2026-edition`.
- Asset: `english-wordnet-2026.zip` (WNDB format).
- Release asset SHA-256: `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`.
- Publisher-reported core coverage: 136,018 words, 107,535 synsets, 348,517 relations.
- OEWN is CC BY 4.0 and incorporates Princeton WordNet material; retain attribution to both Princeton WordNet and the Open English WordNet team. See `SOURCES.md`.

The 9.6 MB archive is downloaded only when building the local SQLite database. It is not committed to this repository. A local copy can be supplied with `--source-zip` to avoid a download. The actual import reproduced the published synset count, but its lemma/POS and pointer counts did not match all publisher-reported totals; see [RESULTS.md](RESULTS.md).

## Capabilities

- Unicode NFKC + casefold lookup normalization; original input is preserved in returned records.
- Lemma lookup across noun, verb, adjective and adverb categories.
- WordNet Morphy-style suffix detachment, validated against known lemmas, plus source-provided irregular exception lists.
- Possible lexical parts of speech and all recorded senses; no contextual POS selection.
- Sense-specific definitions, examples (as contained in the gloss), same-synset members and typed synset pointers.
- Exact source release, archive digest, and database metadata.

## Important boundaries

- WordNet's same-synset members are lexical alternatives for a particular sense, not universally interchangeable words.
- A word with several senses remains ambiguous. LS-1 returns all recorded senses and does not choose one from sentence context.
- Lexical POS availability is not grammatical POS tagging.
- The resource is not exhaustive of English, domain-specific terminology, names, slang, inflections or every usage.
- The Morphy-style lemmatizer is candidate generation, not full morphological parsing; all candidates must exist in the imported lexicon.
- No factual truth, sentence meaning, semantic equivalence, or downstream acquisition improvement is claimed in LS-1.

## Run

From repository root (Python 3.12, standard library only):

```bash
python -m unittest discover -s Phase_LS1/tests -v
python Phase_LS1/run_ls1.py
```

To use an already downloaded OEWN WNDB archive:

```bash
python Phase_LS1/run_ls1.py --source-zip path/to/english-wordnet-2026.zip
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
