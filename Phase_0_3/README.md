# Phase 0.3 — Qualifier-aware proposition identity stress test

## Purpose
Compare the legacy proposition key (predicate + arguments) with a stricter key that also includes qualifiers. The 12 paired cases are manually structured test fixtures. This phase tests matching after annotation; it does not parse the sentences or demonstrate natural-language understanding.

## Input
The runner reads the Phase 0.2 capsule from the repository-relative path:
\`../Phase_0_2/capsule_phase02.json\`.
No machine-specific absolute paths are required.

## Run
From the repository root:

\`\`\`bash
python Phase_0_3/run_phase03.py
python -m unittest discover -s Phase_0_3/tests -v
\`\`\`

## Outputs
- \`output/phase03_report.json\`: machine-readable comparison and limitations.
- \`output/phase03_test_cases.json\`: per-case decisions.

## Interpretation
The controlled test set contains three equivalent pairs and nine non-equivalent pairs. The old matcher correctly decides 5/12; the qualifier-aware matcher correctly decides 12/12 on these manually authored fixtures. This is a narrow regression result, not a general accuracy estimate. Strict qualifier equality can also cause false splits when equivalent facts use different qualifier representations.

The phase exposes a real capsule collision between CL006 and CL023 under the old key. It recommends atomizing compound claims and preserving provenance before deduplication.

## Limits
- The sentence-to-proposition annotations are human-authored fixtures.
- No parser, extractor, source verification, or independent annotation is evaluated.
- The 12/12 result is not a natural-language accuracy score.
- No natural-image processing, image encoding, decoding, lossless recovery, or compression is demonstrated.
