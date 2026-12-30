# Phase 0.3L — Semantic Graph Decomposition

- Schema: `0.3L-1`
- Source corpus SHA-256: `86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583`
- Input graph SHA-256: `6eec16fc68ca0ce7f8ef5a5b024e1c34d0af093866e9452380ad8718e3e5ba8c`
- Decomposition SHA-256: `48acc5c05c032ca2f82e8e30b489baf7fe97f0e04b43a41cdd872d9f47c07291`

## Summary

| Measure | Count |
|---|---:|
| source sentences | 24 |
| candidate propositions | 14 |
| context only sentences | 10 |
| components | 55 |
| candidate landmarks | 20 |
| candidate directed paths | 3 |
| incomplete paths | 1 |
| qualifier links | 8 |
| evidence span links | 74 |
| context reference nodes | 4 |
| derived check nodes | 1 |
| review items | 25 |

## Component role counts

- ACTION_ATTRIBUTE: 1
- ENTITY_ROLE: 13
- LOCATION_ROLE: 7
- OTHER_ATTRIBUTE: 10
- QUANTITY_ATTRIBUTE: 9
- TIME_ATTRIBUTE: 4
- UNIT_ATTRIBUTE: 11

## Candidate paths

- D01: INCOMPLETE_PATH — origins=[]; destinations=['Evonik’s Marl Chemical Park where the hydrogen is available for industrial production processes']
- D09: CANDIDATE_DIRECTED_PATH — origins=['Legden']; destinations=['Dorsten']
- D10: CANDIDATE_DIRECTED_PATH — origins=['SYNEQT’s Marl Chemical Park']; destinations=['the refinery in Gelsenkirchen-Scholven']
- D16: CANDIDATE_DIRECTED_PATH — origins=['Dorsten']; destinations=['Hamborn']

## Limitations

- Slot classification uses explicit slot keys, not semantic inference from values.
- Candidate landmarks are structural role candidates, not verified real-world entities.
- Candidate paths are emitted only when explicit origin and destination slots exist.
- Missing path endpoints are never inferred.
- Evidence links preserve provenance; they do not prove factual truth.
- Unsupported sentences remain context-only and are not promoted to propositions.
- This phase does not detect natural-image patterns or encode text into images.
- No compression ratio or generalization performance is claimed.

## Natural-image connection

This decomposition creates explicit abstract components and candidate relations that a later phase may investigate as possible counterparts to landmarks and paths in natural images. No image correspondence is established in this phase.
