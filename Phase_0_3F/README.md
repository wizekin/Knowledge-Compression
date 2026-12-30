# Knowledge Compression — Phase 0.3F
## Automated structural and provenance audit

### Purpose
Phase 0.3F replaces an independent-human-annotation gate with an automated, reproducible audit of the frozen Phase 0.3E development outputs. The audit checks input integrity, record alignment, exact sentence preservation, and evidence-span offsets.

**This is not a semantic accuracy benchmark.** It does not decide whether an extracted predicate or slot correctly represents sentence meaning, and it does not verify whether a source statement is true.

### Required workflow
Run from the repository root:

\`\`\`bash
python Phase_0_3F/audit_phase03f.py
python -m unittest discover -s Phase_0_3F/tests -v
\`\`\`

The audit reads only the frozen files under \`inputs/\`, verifies their recorded SHA-256 hashes, and writes:
- \`output/phase03f_automated_audit.json\`
- \`output/phase03f_automated_audit.md\`

The audit fails closed if a frozen file changes, IDs or order do not match, prediction text differs from the source sentence, candidate evidence offsets do not point to the exact source substring, or an unsupported record contains a guessed proposition/evidence.

### Frozen inputs
- \`inputs/development_sentences.json\`: the 24-sentence Phase 0.3E development corpus.
- \`inputs/phase03e_predictions.json\`: the frozen Phase 0.3E candidate predictions.
- \`inputs/phase03e_extractor.py\`: the frozen extractor source.
- \`inputs/phase03e_run_summary.json\`: the frozen development-run summary.

The input manifest records the expected hashes and byte sizes. These files are retained as the exact inputs to this audit.

### Actual Phase 0.3E facts retained
- 24 development sentences.
- 14 candidate frame matches.
- 10 explicit abstentions.
- The frames were designed after the corpus had been inspected.
- No independent gold labels exist and no accuracy score was calculated.

Phase 0.3F does not reinterpret the 14 matches as correct. It verifies that their reported text spans are anchored to the original sentence bytes and that the frozen run is internally consistent.

### Automated checks
1. SHA-256 and byte-level identity of the frozen sentence file, prediction file, extractor and run summary.
2. Unique sentence IDs and exact source/prediction ID order.
3. Exact equality between each prediction's sentence and the source sentence.
4. Candidate records have a frame, predicate, slots object and at least one evidence span.
5. Every candidate evidence span has valid integer offsets and equals the exact source substring.
6. Unsupported records have no frame, predicate, slots or evidence.
7. Regression tests mutate text, offsets and predicates to confirm invalid records are rejected.

### Results and interpretation
The audit reports structural/provenance checks only. It deliberately reports:
- \`semantic_correctness_assessed: false\`
- \`factual_truth_assessed: false\`
- \`accuracy_scored: false\`
- \`independent_annotation_required: false\`

Automated consistency checks cannot substitute for a semantic ground truth. The honest conclusion is that the candidate outputs are structurally traceable, not that they are semantically correct.

### Optional legacy annotation materials
The earlier blank annotator templates and exact-match scorer are retained as optional research materials only. They are **not required** to run, pass, or advance this phase. Their existence does not make their annotations independent or establish accuracy. `docs/gate_rejection.txt` records the expected fail-closed rejection of blank templates by that optional scorer; it is not a failure of the automated audit.

### Connection to the Knowledge Compression objective
Traceable propositions could later form candidate semantic nodes and relations for mathematical structures in natural images. This phase audits the text-derived records that might feed that later work. It does not detect patterns in natural photographs, encode knowledge into image structures, decode text from images, or demonstrate compression.
