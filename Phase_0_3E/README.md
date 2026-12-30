# Phase 0.3E — Historical Development Frame Prototype

**Status:** historical development experiment; not an independently validated extractor.  
**Active successor:** the pattern-learning preflight described in the [authoritative roadmap](../documentation/ROADMAP.md).

## Purpose and actual result

Phase 0.3E introduced 14 experimental surface-frame regular expressions against 24 development sentences. The committed output reports 14 candidate matches and 10 abstentions. Each of the 14 frames matched exactly one sentence in that development corpus.

The rules were shaped after the sentences had been inspected. This result is development coverage, not unseen generalization, semantic accuracy, or evidence of automatic pattern learning. The frames do not resolve pronouns or reconstruct every coordinated proposition.

## Known implementation defect

The frame matcher copies slots only from actual named regex capture groups. Some constant slot values in a frame's mapping (for example, fixed modality or quantity-operator values whose keys are not capture groups) are never inserted. The current tests do not cover this case.

Consequently, the historical output must not be treated as complete for those qualifiers. A correction requires explicit tests for each constant field and regeneration of downstream frozen inputs/hashes that depend on this extractor. Do not edit a frozen downstream artifact without updating its provenance record.

## Scope and exclusions

- This phase is retained as a historical example of bounded, corpus-shaped rules.
- It is not the project's automatic template-learning system.
- No human annotation, adjudication, or manual correction is part of the active workflow.
- No LLM, embedding, or neural extraction is used or required.
- The `annotations/` templates in this directory are legacy unused artifacts. The phase runner does not read them; they are not an active evaluation protocol.
- A candidate match, exact evidence substring, or structural audit does not prove that the predicate and slots express the full sentence meaning.

## Connection to the Knowledge Compression objective

The experiment attempted to transform source sentences into structured proposition candidates. Such structures could later be reused as typed patterns, but the current implementation does not demonstrate learned reuse, natural-image pattern discovery, image encoding, independent semantic recovery, or compression.

## Reproduction

From the repository root, the manifest-backed execution is defined by `phase.json`. The current historical output remains in `output/`; any correction must produce a new, hash-linked report rather than silently replacing the recorded result.
