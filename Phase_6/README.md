# Main Phase 6 — Automated Knowledge Retrieval and Visual Navigation

## Research question
Can an address space derived from natural-image structure improve deterministic machine retrieval of linked knowledge claims and their supporting evidence compared with simpler representations?

## Evaluation mode
Machine-only. No human participants, annotations, ratings, or manual adjudication are used. The retrieval agent is a deterministic program so the run is reproducible. This is not human-usability evidence and is not an LLM benchmark.

## Compared strategies
1. Numeric-ID lookup.
2. Knowledge-graph adjacency traversal.
3. Flat synthetic row-major canvas.
4. Flat seeded-random spatial address space.
5. Hierarchical quadtree forest over the synthetic canvas.
6. Hierarchical quadtree forest over the seeded-random layout.
7. Flat natural-image-derived patch address space (only when a natural photograph is supplied).
8. Hierarchical quadtree forest over natural-image-derived patch addresses (only when a natural photograph is supplied).

Each supported two-entity claim produces one positive exact-structure query and one negative query with an incorrect target entity. The query is \`(source_entity_id, predicate_id, target_entity_id)\`. A positive result counts as correct only if the exact claim and its linked evidence IDs are both returned. Evidence excerpts remain linked to their source claim; this phase does not judge factual truth.

The natural-image strategy extracts deterministic per-tile RGB/luminance/edge statistics from a non-interlaced 8-bit PNG or a JPEG decoded to RGB. Entity IDs are assigned to patch locations by feature ordering. Image pixels are used as spatial addresses only; no semantic image recognition or text-in-image decoding is claimed. The hierarchical variants build a deterministic quadtree over the occupied coordinates. Each entity address is represented by a quadrant path from the root to a leaf; query navigation visits the source and target paths before checking the exact claim index. Synthetic and random forests are controls for the same hierarchy, so any natural-image comparison does not confuse image input with tree structure.

## Run

From the repository root:

\`\`\`bash
python -m unittest discover -s Phase_6/tests -v
python Phase_6/run_phase6.py
\`\`\`

To include a natural photograph:

\`\`\`bash
python Phase_6/run_phase6.py --natural-image path/to/photo.png --repeats 25
\`\`\`

Supported image input: non-interlaced 8-bit PNG (RGB, RGBA, grayscale, or grayscale+alpha) or JPEG. PNG decoding uses the Python standard library; JPEG decoding uses pinned Pillow 11.1.0 (installed by the Phase 6 and repository-wide CI workflows). At least one 16×16 tile per entity is required. The complete image file and address map are included in the reported natural-image storage cost.

## Measurements
- Exact positive-query recall and negative-query specificity.
- Overall exact retrieval accuracy.
- Navigation operations (candidate edges, flat spatial cells, or quadtree nodes visited).
- Forest depth, node count, and complete serialized forest/index size.
- Mean per-query elapsed time over the declared repeats.
- Per-strategy index construction time and spatial-layout construction time.
- Serialized index/address-map bytes; the natural-image file bytes are added to its cost. Common source-capsule bytes are excluded from every strategy.

Timing is descriptive and can vary by machine. Operation counts and correctness are deterministic. The checked-in Phase 3 fixtures are small synthetic inputs, not a representative corpus.

## Interpretation and limits
- With no \`--natural-image\`, the natural-image arm is explicitly \`NOT_RUN_NO_NATURAL_IMAGE_INPUT\`; the report is partial.
- A supplied photograph enables an image-derived address-space comparison, not semantic image understanding.
- The forest is a deterministic spatial quadtree, not a learned semantic hierarchy. Entity-to-coordinate assignment is supplied by the layout policy; the tree does not discover concepts or interpret image content.
- CI run 21 passed 7/7 tests. On the six-claim synthetic fixture, the flat canvas and random layouts each used 3.17 mean spatial operations/query and 900 bytes; both quadtree variants used 6 mean node visits/query and 1,464 bytes. This is a negative result for the tested quadtree design on this fixture.
- Queries are already structured IDs; no natural-language parsing, open-domain search, or semantic inference is evaluated.
- Exact retrieval does not establish source truth, semantic fidelity, compression advantage, or human usability.
- This phase tests whether natural-image spatial structure is useful as a machine navigation/address layer for linked knowledge, not whether a photograph itself losslessly carries text.

## External-source follow-up\n\nThe external run uses the official NASA Science Apollo 8 Earthrise resource rather than the previously rate-limited Wikimedia Commons asset. NASA identifies the photograph credit as NASA/Bill Anders and provides original and highest-resolution JPEG downloads. The benchmark uses the official NASA asset-host URL, records its exact SHA-256 and byte size, and reports the NASA media-use guidance URL with the attribution. Page-specific third-party notices, if any, take precedence over general NASA guidance.\n\n## Connection to the main objective
The experiment tests whether natural-image patch addresses combined with hierarchical navigation help machine retrieval of source-linked knowledge. It separately measures whether hierarchy itself helps by comparing forest variants with flat layouts. If the natural-image forest does not outperform the synthetic and random forest controls after full image/index cost, that negative result should stop further investment in this navigation route unless a different measurable task is proposed.
