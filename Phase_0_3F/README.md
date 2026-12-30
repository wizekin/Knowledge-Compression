# Knowledge Compression — Phase 0.3F
## Independent annotation and semantic evaluation gate

### Purpose
Phase 0.3F provides a reproducible protocol and scorer for evaluating the Phase 0.3E experimental extractor against independently annotated propositions. It does not invent gold labels. The 24 Phase 0.3E sentences have already been used to design extraction frames, so any score on them is a **development-set evaluation**, not a held-out generalization result.

### Included artifacts
- `inputs/development_sentences.json`: frozen 24-sentence corpus, SHA-256 recorded in report.
- `inputs/phase03e_predictions.json`: frozen candidate output from Phase 0.3E.
- `annotations/annotator_A_blind_template.json` and `annotator_B_blind_template.json`: separate annotation copies containing only sentence text and schema/instructions.
- `annotations/adjudicated_gold_template.json`: independent adjudication file; blank by design.
- `annotations/annotation_worksheet.csv`: printable/workable annotation sheet.
- `scoring/score_phase03f.py`: fail-closed scorer for slot-level and exact proposition-level precision/recall/F1, with field breakdown and inter-annotator agreement.
- `scoring/hash_frozen_annotations.py`: prints SHA-256 values to record after the two annotation files are frozen.

### Annotation protocol
1. Give annotator A only `annotator_A_blind_template.json`; give annotator B only `annotator_B_blind_template.json`. Do not share the rules or predictions.
2. Each annotator fills every sentence, splits compound sentences into distinct proposition units, and uses `predicate` plus a `slots` object. Preserve literal assertion, modality, polarity, time, scope, attribution, quantities, and unresolved references where expressed. Do not verify factual truth or use source webpages.
3. Each annotator sets top-level `annotation_status` to `FROZEN_INDEPENDENT`, sets `independent_of_extractor=true`, `predictions_seen=false`, `rules_seen=false`, and each sentence `annotation_status=ANNOTATED`. Use distinct annotator IDs.
4. Do not change the frozen files after hashing. Run `hash_frozen_annotations.py` and copy the hashes into `adjudicated_gold_template.json`.
5. A third adjudicator resolves disagreements using only the sentences and the two annotations. The adjudicator must not inspect predictions or rules. Complete all proposition units; set sentence statuses to `ADJUDICATED`, top-level status to `FROZEN_INDEPENDENT`, and `predictions_unseen_until_adjudication_frozen=true`.
6. Only after the adjudicated file is frozen may the scorer be run. The scorer checks file hashes and declarations, but cannot prove human blinding; this remains a procedural requirement.

### Annotation representation
Example shape only (not a label for any project sentence):
```json
{
  "predicate": "TRANSPORT_TO",
  "slots": {"subject": "hydrogen", "destination": "Marl", "distance": 120, "distance_unit": "kilometres"}
}
```
Use stable, concise predicate labels. Record only roles actually expressed. Distinguish a stated quantity from a derived calculation. If a sentence asserts two relations, create two proposition units. If it is genuinely uninterpretable without context, preserve an unresolved reference and explain it in notes rather than guessing.

### Run the tests
```bash
python -m unittest discover -s tests -v
```

### Run the scorer after annotation is complete
```bash
python scoring/score_phase03f.py \
  --predictions inputs/phase03e_predictions.json \
  --sentences inputs/development_sentences.json \
  --annotator-a annotations/annotator_A_blind_template.json \
  --annotator-b annotations/annotator_B_blind_template.json \
  --gold annotations/adjudicated_gold_template.json \
  --out output/development_score.json
```
The templates intentionally fail the scorer until completed and frozen. Do not edit the frozen annotator files after recording their hashes.

### Metrics
- **Slot-level micro P/R/F1:** exact `(sentence, predicate, role, normalized value)` matches; extra slots count as false positives and missing slots as false negatives.
- **Per-role metrics:** same calculation for each role.
- **Exact proposition P/R/F1:** a proposition matches only when its predicate and complete set of populated slots match exactly.
- **Inter-annotator agreement:** exact set F1 for slots and propositions. It is not chance-corrected Cohen's kappa.

This strict scorer does not perform fuzzy semantic matching. Canonicalization guidance must be followed consistently. A score is a measure of agreement with the adjudicated annotation under this schema, not proof of factual correctness or full natural-language understanding.

### Actual execution status
The annotation templates remain unfilled. Therefore no human gold exists, no accuracy or F1 score is reported, and the evaluation gate is intentionally closed. The only executed checks are seven software tests of metric calculations, schema validation, sentence integrity, and an end-to-end synthetic scoring fixture. The synthetic fixture validates scorer mechanics; it is not project evaluation data.

### Connection to natural-image Knowledge Compression
Validated propositions and their roles could later form candidate semantic graph nodes and edges. Those may become semantic landmarks for mathematical paths/patterns in natural images. Phase 0.3F only builds an independent evaluation path for the text-to-proposition layer. It does not encode propositions into images, establish image-path semantics, or demonstrate compression.
