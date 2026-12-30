# Knowledge Compression — Phase 0.3E
## Generalization development prototype and independent-validation gate

### Why this phase exists
Phase 0.3D ran the unchanged Phase 0.3C extractor against 24 source-derived sentences and observed 0 matches. The 24 sentences are now known to the development process, so they must **not** continue to be called a blind test set once used to design new extraction frames.

Phase 0.3E creates a separate experimental frame extractor and an annotation/validation workflow. It does not claim independently verified improvement because independent gold annotations do not yet exist.

### What was implemented
- 14 experimental surface-frame patterns for recurring relation types such as transport, scheduled operation, pipeline conversion/completion/building, storage activity, production rate, and route composition.
- Captured source-text spans (`start`, `end`, and exact text) for every variable captured by a frame.
- Conservative quantity normalization for numeric values, including comma-separated values.
- Explicit abstention when no frame matches.
- A development runner that reads only `development/development_sentences.json`.
- Two separate human annotation templates for independent annotators A and B.
- Seven automated tests.

### Actual run result
The development corpus contains 24 sentences. The experimental matcher found a surface frame in 14 and abstained on 10. This is **development-set frame coverage only**. The 14 patterns were designed after the sentences had been inspected; the matches are not independent evaluation, not accuracy, and not evidence that the captured slots are semantically complete or correct.

Run summary: `output/run_summary.json`.
Candidate matches: `output/predictions.json`.
Abstentions: `output/unsupported.json`.

### Important examples of limitations
- D01 begins with “They”. The extractor preserves the pronoun and does not identify its referent from prior context.
- D18's phrase about connecting Salzgitter is only a partial match; the matcher does not reconstruct the complete coordinated sentence or identify every pipeline/operator detail.
- D21 has multiple route components. It is captured as a single structured frame, but the relationships and arithmetic consistency among the components have not been independently validated.
- D03, D11–D15 and several other inputs remain unsupported. The matcher does not invent interpretations for them.

A matched substring is not necessarily a complete proposition. Review `evidence` spans and `limitations` in every prediction before treating it as a knowledge record.

### Optional human-annotation extension (not required)
1. Freeze `development/development_sentences.json` and record its SHA-256.
2. Give the sentence file and `annotations/annotator_A_template.json` to annotator A. Give the same sentence file and `annotations/annotator_B_template.json` to annotator B. Neither annotator should see Phase 0.3C/0.3E predictions or extraction rules.
3. Annotate each sentence literally. Split coordinated clauses into separate `proposition_units`. Record unresolved pronouns or missing context as unresolved; do not resolve them using the source page or world knowledge.
4. Adjudicate disagreements while still blind to predictions. Keep both original annotations and the adjudicated file.
5. Only after annotations are frozen, compare the candidate outputs with the adjudicated annotations. The current Phase 0.3D scorer is not a validated multi-proposition scorer for these Phase 0.3E outputs; do not use it as if it were.
6. For a true held-out evaluation, collect a **new** set of source sentences after freezing the rules. Do not reuse this development set as the final test set.

Independent annotation is not a required project step. Phase 0.3F now provides the primary automated structural/provenance audit without claiming semantic accuracy. If this optional annotation experiment is ever conducted, label its provenance honestly; do not call developer-authored labels independent.

### What would be needed for a future semantic-accuracy claim
- A separate reference oracle must be defined and its provenance documented. Independent human annotation is optional, not a required project gate; a machine-generated oracle must be limited to cases it can genuinely validate and must not be described as independent.
- Every extracted slot must be checked against that reference, including missing and extra slots.
- Compound sentences must be scored at proposition-unit level.
- Report precision, recall and F1 for slot types and proposition extraction, not just match coverage.
- A new unseen corpus must be evaluated after rules are frozen.
- False merges, false splits, unresolved references, and incorrect normalization must be reported separately.

### Connection to the main Knowledge Compression idea
A future semantic graph could use validated propositions as nodes and relations. Those structures may later serve as semantic landmarks for mathematical paths/patterns in natural images. Phase 0.3E only experiments with converting source sentences into candidate structured records. It does not discover patterns in natural images, assign semantic meaning to image paths, encode information into images, or demonstrate compression.

```mermaid
flowchart TD
  A[Source sentence] --> B[Experimental frame matcher]
  B --> C[Candidate slot spans]
  B --> D[Abstention]
  C --> E[Independent annotation and adjudication]
  D --> E
  E --> F[Error analysis]
  F --> G[Revise frame library]
  G --> H[Freeze rules]
  H --> I[New unseen test corpus]
  I --> J[Measure generalization]
  J -. future dependency .-> K[Validated semantic graph]
  K -. research hypothesis .-> L[Mathematical patterns in natural images]
```

### Reproduction
From this folder:

```bash
python run_phase03e.py
python -m unittest -v
```

The runner does not read annotation templates, source manifests, or previous predictions.
