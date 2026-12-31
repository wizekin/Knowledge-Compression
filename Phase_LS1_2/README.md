# LS-1.2 — Context-Sensitive Word-Sense Analysis

## Purpose

LS-1.2 adds a deterministic, inspectable word-sense ranking baseline to the lexical foundation. It uses sentence context to compare candidate WordNet senses, and abstains when lexical evidence is absent or tied.

## Method

For each word token:
1. Retrieve all lexical senses from LS-1.
2. Build a context set from other word tokens in the same punctuation-delimited sentence.
3. Normalize context terms using LS-1 lemma candidates.
4. Build each sense signature from its definition gloss and same-synset member names.
5. Count the unique normalized terms shared by context and sense signature.
6. Rank by overlap count. Select only if the top score is at least 1 and exceeds the runner-up by at least 1; otherwise abstain.

The output includes candidate sense IDs, scores, exact overlapping terms, context tokens, thresholds and the selected/abstained status. Scores are not probabilities.

## Important boundary

This is a Lesk-style lexical-overlap baseline, not a complete semantic model. It does not parse syntax, resolve coreference, model negation, infer relations, or establish truth. The method can fail when the relevant context words do not occur in a dictionary gloss/member signature. A selected sense is not automatically a knowledge claim.

## Evaluation

Seven deterministic tests use a synthetic lexicon fixture to check financial and river senses of “bank”, ties, absent evidence, unknown words, sentence boundaries and determinism. These are algorithm conformance tests, not a real-resource accuracy benchmark. The full-resource comparison was subsequently run through LS-1.4 on the frozen 800-example OEWN-derived benchmark; see [LS-1.4 results](../Phase_LS1_4/RESULTS.md). This remains intrinsic evaluation with source-inherited labels, not independent external WSD validation.

## Project connection

Contextual sense ranking can reduce ambiguity before lexical units are mapped into typed knowledge structures. Those structures are the prospective mathematical units for later natural-image visual carriers. LS-1.2 does not create a visual encoding, decode photographs, or demonstrate visual usefulness.
