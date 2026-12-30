# Knowledge Compression — Phase 0.3D
## Held-out Generalization Probe (Coverage Only)

### Purpose
Phase 0.3D tests the unchanged Phase 0.3C extractor on a held-out set of source sentences whose grammatical forms were not used to write the 0.3C rules. It separates three things that were previously easy to confuse:

1. **Coverage:** did an implemented rule match?
2. **Interpretation accuracy:** did the extracted proposition match independently annotated sentence meaning?
3. **Evidence verification:** does a cited source support the proposition?

This phase measures only (1) until independent human annotations are completed. It does not verify claims against their sources.

### Main result from this run
- Held-out source sentences: **24**
- Extracted by unchanged 0.3C rules: **0**
- Abstained as unsupported: **24**
- Gold annotations read by the runner: **no**
- Accuracy score: **not calculated**

This is a negative generalization result, not a failure of the test. It demonstrates that the 0.3C rule set does not cover these other source sentence forms. Abstention is preferable to silently guessing.

### Data provenance
`blind/heldout_sentences.json` contains exact sentence text copied from public project pages. `docs/source_manifest.json` records the source and location for each sentence. The source manifest is deliberately not read by the extractor. See the source URLs and line locators in that file.

The set contains statements about:
- hydrogen transport and pipeline operators;
- scheduled operation, commissioning and storage;
- infrastructure connections and project partners;
- capacity, output rate and pipeline lengths;
- conversion of existing gas infrastructure.

Some inputs contain coordinated clauses or pronouns whose referents depend on surrounding text. Those are intentional evaluation challenges; annotators must record ambiguity rather than silently resolve it using outside knowledge.

### Leakage controls
- The runner reads only `blind/heldout_sentences.json`.
- It imports the unchanged Phase 0.3C `extract_one` function. No rules are added or edited in Phase 0.3D.
- It does not read `annotations/`, `docs/source_manifest.json`, or prior gold/prediction files.
- The exact blind input bytes are SHA-256 hashed in `output/run_summary.json`.
- Predictions are written separately to `output/predictions.json`.

### Optional annotation extension (not required)
1. Freeze `blind/heldout_sentences.json` and record its SHA-256.
2. Give an annotator **only** the blind sentence file and `annotations/gold_annotations_template.json`. Do not show Phase 0.3C rules or Phase 0.3D predictions.
3. Annotate every sentence literally. Capture actor, subject, predicate, objects, origin/destination/location, quantities/units, time, modality, polarity, attribution, scope and temporal status when expressed.
4. Split coordinated or compound statements into separate `proposition_units`. Use `null` for a slot not expressed; do not fill missing information from other sentences or world knowledge.
5. Have a second annotator independently annotate the same inputs. Adjudicate disagreements while both annotations are still blind to model predictions.
6. Freeze the adjudicated file as `annotations/gold_annotations.json`, set top-level `annotation_status` to `FROZEN_INDEPENDENT`, and each completed sentence's status to `ANNOTATED`.
7. Only then reveal the predictions and run the scorer.

Independent annotation is not a required project step. The primary automated follow-up is the Phase 0.3F structural/provenance audit; it does not calculate semantic accuracy. If a human annotation experiment is ever run separately, it must be labelled according to its actual provenance.

### Scoring
Run:

```bash
python run_phase03d.py
python -m unittest -v
python score_phase03d.py
```

The legacy optional scorer refuses to run unless the gold file is explicitly marked `FROZEN_INDEPENDENT` and every sentence is annotated. This scorer is not required for the phase's coverage result or for the current automated workflow. It checks IDs and computes exact field-value agreement for single-proposition sentences. Multi-proposition sentences are marked unscorable by the current exact-match scorer rather than being incorrectly compared with only the first proposition.

The current scorer is deliberately conservative. It does not yet compute proposition-level precision/recall across multiple propositions, nor does it normalize semantically equivalent but differently represented values. Any normalization policy must be specified before inspecting model errors.

### Interpretation limits
- A match is not evidence verification.
- A failure to match is not proof that the sentence is incomprehensible; it may simply be outside the rule set.
- This corpus is a small, project-domain sample, not a representative sample of English.
- Several sentences contain pronouns or context-dependent phrases. A single sentence may not provide enough information to resolve them.
- The source text is evidence for what the publisher states, not necessarily proof that the statement is factually true.

### Connection to the Knowledge Compression goal
The extracted propositions are potential semantic nodes and relations for a later knowledge structure. This phase tests whether those structures can be obtained reliably from source language before attempting to map them onto mathematical patterns in natural images. **No natural-image encoding, pattern discovery, or compression is performed in Phase 0.3D.** A trustworthy semantic representation is a prerequisite, not a result already achieved.

### Visual position in the full system

```mermaid
flowchart TD
    A[Published information source] --> B[Verbatim sentence]
    B --> C[Blind held-out input]
    C --> D[Phase 0.3C extractor]
    D --> E[Candidate structured proposition]
    D --> F[Explicit abstention]
    E --> G[Independent annotation and scoring]
    F --> G
    G --> H[Later semantic nodes and relations]
    H -. future research only .-> I[Mathematical patterns in natural images]
```

Phase 0.3D tests the middle of this chain: whether source sentences can be turned into defensible candidate propositions. The final natural-image mapping remains a later, conditional research step; no image pixels are used or encoded here.
