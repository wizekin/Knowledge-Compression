# Phase 0.3B — Sentence-only Development Set Execution Report

## Purpose

Test the conversion of ordinary sentences into structured propositions while preserving:
- entities and their argument roles;
- predicates / relationships;
- quantities and units;
- time and deadlines;
- polarity (positive / negative);
- modality and epistemic status (asserted, planned, potential, available);
- scope and attribution.

## Dataset

15 sentence-only inputs based on the GET H2 source set. The input file contains only sentence IDs and sentences; it does not expose capsule claim IDs or predicate IDs. Cases include straightforward relations, quantities, approximate distances, time-qualified plans, historical status, negation, post-FID timing, multiple actors, potential outcomes, and claims that conflict with available source evidence.

## Critical distinction: three separate tasks

1. **Sentence interpretation:** What does the sentence literally assert?
2. **Knowledge reconciliation:** Does that proposition match, refine, contradict, or differ from existing capsule claims?
3. **Evidence verification:** Is the proposition supported by the cited source(s)?

A correct interpretation of a false sentence is still a correct interpretation. The system must preserve what the sentence says and separately flag a conflict with evidence. B13 and B15 are deliberate traps:
- B13 asserts that the Lingen plant is already operating at full capacity. Available project material describes full capacity as planned for 2027, not as an achieved current state.
- B15 converts a project-wide potential reduction into an achieved result attributed to one pipeline segment. That changes both epistemic status and scope.

## Development result and its limits

The package contains:
- `blind_sentences.json`: the sentence-only input;
- `interpretations.json`: a first structured interpretation pass;
- `gold_annotations.json`: target annotations;
- `score_phase03b.py`: a reproducible slot-comparison runner;
- `output/output/evaluation.json`: per-sentence comparison output.

The runner is executable and its output is reproducible. **However, the predictions and target annotations were authored in the same development exercise.** Therefore, any exact-match score is only an internal consistency check; it is not an independent accuracy estimate, and it must not be presented as proof that an automated system can interpret sentences.

The runner does not perform NLP or extract meaning. It scores the supplied structured interpretations. No autonomous parser, trained extractor, or independently evaluated model was built in this phase.

## Required independent validation

To turn this into a genuine blind evaluation:
1. Freeze `blind_sentences.json` and its SHA-256 hash.
2. Give only that file to an independent annotator who has not seen the existing annotations.
3. Have the annotator independently label entities, relations, roles, quantities, units, time, polarity, modality, scope, and attribution.
4. Adjudicate disagreements and freeze the gold file.
5. Run a specified parser/model using only the sentence input.
6. Score entity, relation, argument-role, quantity, unit, time, polarity, modality, scope, and attribution separately.
7. Include ambiguous and out-of-domain examples.
8. Report precision, recall, exact proposition accuracy, and error categories.

## Reproduction

```bash
python score_phase03b.py
```

This reproduces the comparison from the included annotation files. It does not run a sentence extractor.
