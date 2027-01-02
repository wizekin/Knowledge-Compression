# LS-1.17 — Grammatical roles and argument structure

## Research question
Can the lexical-semantic pipeline represent local predicate–argument structure more explicitly while retaining uncertainty and traceable source spans?

## Scope
A deterministic Penn-POS-guided candidate extractor over the pinned Global WordNet SemCor reannotation identifies clause segments, predicates, nearby nominal subjects and objects, copular nominal complements, candidate passive patients and by-phrase agents, prepositional objects, and local modal/negation scope. The production-output audit added guards for prepositions carrying anomalous verb tags and for common have/do/be auxiliary patterns. Every role records its generating rule and is marked as a heuristic candidate. It is not a dependency parser, semantic-role labeller, or learned model.

## Provenance and evaluation
- Source: https://github.com/globalwordnet/semcor
- Pinned commit: 8512d600358e22e383a777d22872b42f4487bcaf
- License: CC BY 4.0; attribution to Princeton WordNet and the Open English Wordnet team.
- Labels are inherited. No human annotation, adjudication, participants, or LLM labels are used.
- The production report records the source-tree digest, per-file hashes, corpus sentence/token/frame/role counts, and traceable examples.
- No role gold labels are available in this source configuration; no precision, recall, F-score, or semantic accuracy is claimed.

## Tests and run
```bash
python -m unittest discover -s Phase_LS1_17/tests -v
python Phase_LS1_17/argument_structure.py --semcor-root semcor/data --output-dir ls117
```

## Natural-image carrier connection
The output is a typed graph-like structure: predicate nodes reference candidate argument token indices; token nodes retain source offsets, clause identity, role hypotheses, and rule provenance. These structures may later be tested as mathematical paths and layered topology for the natural-image carrier. This phase does not encode images or demonstrate visual reversibility.

## Limitations
Nearest-nominal attachment is fragile for nested clauses, control, raising, ellipsis, long-distance dependencies, and complex noun phrases. Passive morphology can confuse adjectival participles. Modal and negation indices are local scope candidates only. No inference, factual validation, or broad semantic understanding is established.
