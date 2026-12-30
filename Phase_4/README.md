# Main Phase 4 — Automatic Pattern Discovery and Reusable Knowledge Structures

## Research question
Can a deterministic learner discover recurring canonical claim structure in the Phase 3 capsules, reuse it on held-out claims, preserve exact reconstruction and provenance references, and reduce complete representation cost?

## Method
- The two Phase 3 capsules are measured separately; their acquisition tracks are not pooled.
- Training and held-out claim IDs are predeclared in \`run_phase4.py\`. Held-out claims do not contribute to model construction.
- A pattern is a canonical claim skeleton. Claim IDs, entity target IDs, context/evidence references and source relation IDs are slots. Predicate identity, ordered roles, qualifier structure/values, polarity and modality remain invariant.
- Only skeletons occurring at least twice in training are learned. Singletons and unseen structures remain explicit residuals.
- The decoder reconstructs complete claim objects and exact canonical-byte equality is mandatory.
- Candidate patterns are written to the Phase 1 PATTERN collection with status \`proposed\`; this phase does not promote them to \`validated\`.
- Complete held-out codec cost includes the shared model, payload, IDs, slots, residuals and framing. Baselines include raw canonical claims, XZ, optional Zstandard, and a deterministic byte-pair grammar baseline.

## Run
\`\`\`bash
python -m unittest discover -s Phase_4/tests -v
python Phase_4/run_phase4.py
\`\`\`

Python 3.12 standard library is sufficient. Zstandard is measured only if the optional \`zstandard\` package is installed; otherwise the report records it as unavailable. The byte-pair grammar is a small in-repository Re-Pair-style baseline, not the reference Re-Pair implementation.

## Interpretation
A repeated skeleton is not semantic equivalence. A held-out match within these same synthetic fixtures is not independent-domain generalization. Exact reconstruction is not a storage win. The Phase 0.3V-K negative result remains part of the evidence and is not overwritten.

## Visual-carrier connection
An accepted pattern could later receive a mathematical visual symbol while its slot bindings preserve entity and provenance references. Phase 4 tests symbolic structure only; it does not render images, encode PBM, or measure visual usefulness.
