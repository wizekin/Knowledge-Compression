# Phase 0.3O — Visual Structure Specification

## Objective
Transform the provenance-preserving Phase 0.3N spatial model into a deterministic abstract 2-D scene specification. This is a visual-grammar bridge, not an image encoder.

## Input and output
Input: Phase_0_3N/output/phase03n_refined_model.json, schema 0.3N-1, with a valid canonical SHA-256 digest.
Outputs:
- output/phase03o_visual_spec.json
- output/phase03o_report.md

The JSON defines location markers, directed relation arrows, measurement callouts, qualifier glyphs, incomplete-path callouts, context-reference callouts, a separate provenance ledger, and a verbatim snapshot of the complete input model. The snapshot permits exact recovery of the Phase 0.3N input from this specification.

## Deterministic layout
1. Build weakly connected components from explicit directed edges.
2. Within each component, use deterministic topological layers.
3. For cyclic components, retain every edge and use a deterministic fallback; do not delete or reverse edges.
4. Assign abstract canvas coordinates. They are not geographic coordinates and encode no distance, bearing, or scale.
5. Place measurements and qualifiers in a separate panel. Do not attach them to routes unless the source model explicitly binds them.

## Visual grammar
| Source structure | Abstract primitive |
|---|---|
| Location | Circle marker; verbatim source label retained |
| Directed spatial relation | Directed arrow; original predicate and evidence references retained |
| Approximate numeric value | ~ annotation |
| Greater-than threshold | > annotation |
| Other numeric source value | Numeric annotation with unit-binding status |
| Bound qualifier | Solid operator mark |
| Unresolved qualifier | Dashed review callout |
| Incomplete path | Open-endpoint callout; no edge is created |
| Context reference | Dashed callout retaining its resolution status |
| Unsupported context sentence | Provenance ledger only; never promoted to a graph fact |

## Acceptance criteria
- Reject wrong phase/schema, bad input digest, duplicate IDs, missing evidence references, and dangling edge/qualifier references.
- Repeated builds produce identical coordinates and specification digest.
- Preserve source IDs, evidence IDs, verbatim labels/phrases, uncertainty roles, and unresolved states.
- Embed the complete Phase 0.3N input object unchanged so no input fields are lost.
- Distinguish approximate values from lower-bound thresholds.
- Do not turn ambiguous units into certain assignments.
- Do not infer missing endpoints or attach measurements to edges without explicit binding.
- Keep unsupported context-only sentences and review items outside the asserted graph.
- Declare the non-geographic coordinate space and interpretation limits.

## Connection to the natural-image objective
The scene specification provides a controlled, traceable geometric reference grammar. A later phase can render it as a reference representation and investigate whether related structural patterns can be located or represented in natural-image content. Phase 0.3O does not load images, detect image features, create a raster, encode text into a photograph, decode a carrier, or demonstrate compression or semantic accuracy.

## Reproducibility
Python 3.12 in GitHub Actions; standard-library unittest; no third-party packages.
